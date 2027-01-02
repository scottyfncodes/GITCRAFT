#!/usr/bin/env node
// motionfit: put a skeletal motion (BVH) on a character the game already has, without touching the character.
//
//   node motionfit.mjs <motion.bvh> --to <character.glb> --out <clip.glb> [--name Swab] [options]
//   node motionfit.mjs <motion.bvh> --flat <clip.json> [--view side|front|three] [--to <character.glb>]
//
// Offline, one file, Node only. The game gets a clip (usually 5-25 KB) that binds to its own rig by bone name, or joint
// positions for a 2D puppet. What a plain rotation copy gets wrong is solved here, on the target's own proportions:
//   mirrored sources   a rig whose left is on the other side is mirrored back, so a right hand stays a right hand
//   other rest poses   A-pose data on a T-pose rig
//   planted feet       a foot that is down in the source stays on one spot, flat on the floor; the pelvis gives the reach
//   working hands      --hands work: both hands keep their place in the world and to each other (a mop, a wheel, a rope)
//   big heads          a hand near the face stays that near to THIS face (--head 1.3 for a head 1.3 times human size)
// Then it throws away every key the eye can't miss, reads the written file back and measures it.
//
// options: --from s --to-time s   use part of the motion          --loop       close the seam
//          --hands free|work      (default free)                  --head n     head size against a human's (default 1)
//          --in-place             take out the travel; prints the speed the game must move at
//          --fps n                flat output only (default 12)   --view v     flat output only (default side, facing right)
//          --stoop deg            bend the back (style)           --energy n   scale the acting about its average (style)
//          --clear m              with --hands work: hold the job this much further out, for a big belly (move the prop too)
// Guide: references/motion.md in the gitcraft skill.
import fs from 'node:fs';
import { pathToFileURL } from 'node:url';

// ---- small maths: vectors [x,y,z], quaternions [x,y,z,w]
const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const mul = (a, k) => [a[0] * k, a[1] * k, a[2] * k];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const len = (a) => Math.hypot(...a);
const unit = (a) => mul(a, 1 / (len(a) || 1));
const mix = (a, b, t) => a.map((v, i) => v + (b[i] - v) * t);
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const ease = (t) => ((t = clamp(t, 0, 1)), t * t * (3 - 2 * t));
const I = [0, 0, 0, 1];
const qm = (a, b) => [
  a[3] * b[0] + a[0] * b[3] + a[1] * b[2] - a[2] * b[1], a[3] * b[1] - a[0] * b[2] + a[1] * b[3] + a[2] * b[0],
  a[3] * b[2] + a[0] * b[1] - a[1] * b[0] + a[2] * b[3], a[3] * b[3] - a[0] * b[0] - a[1] * b[1] - a[2] * b[2]];
const qi = (q) => [-q[0], -q[1], -q[2], q[3]];
const qn = (q) => { const l = Math.hypot(...q) || 1; return q.map((v) => v / l); };
const rot = (q, v) => { const t = mul(cross(q, v), 2); return add(add(v, mul(t, q[3])), cross(q, t)); };
const axis = (a, r) => [...mul(unit(a), Math.sin(r / 2)), Math.cos(r / 2)];
const angle = (a, b) => 2 * Math.acos(Math.min(1, Math.abs(a[0] * b[0] + a[1] * b[1] + a[2] * b[2] + a[3] * b[3])));
function between(a, b) { // the shortest turn from direction a to direction b
  a = unit(a); b = unit(b);
  const d = dot(a, b);
  if (d < -0.99999) return axis(Math.abs(a[0]) < 0.9 ? cross(a, [1, 0, 0]) : cross(a, [0, 1, 0]), Math.PI);
  return qn([...cross(a, b), 1 + d]);
}
function slerp(a, b, t) {
  let d = a[0] * b[0] + a[1] * b[1] + a[2] * b[2] + a[3] * b[3];
  if (d < 0) { b = b.map((v) => -v); d = -d; }
  if (d > 0.9995) return qn(a.map((v, i) => v + (b[i] - v) * t));
  const o = Math.acos(d), s = Math.sin(o), x = Math.sin((1 - t) * o) / s, y = Math.sin(t * o) / s;
  return a.map((v, i) => v * x + b[i] * y);
}

// ---- who is who: roles from bone names (Mixamo, VRM, Unreal, Blender .L/.R, common BVH)
const PART = [['shoulder', /^(shoulder|clavicle|collar)$/], ['arm', /^(arm|upperarm|uparm)$/], ['forearm', /^(forearm|lowerarm|lowarm)$/],
  ['hand', /^(hand|wrist)$/], ['upleg', /^(upleg|upperleg|thigh)$/], ['leg', /^(leg|lowerleg|calf|shin)$/],
  ['foot', /^(foot|ankle)$/], ['toe', /^(toebase|toes|toe|ball)$/]];
export function role(name) {
  let n = name.replace(/^.*mixamorig\d*[:_]?/i, '').replace(/^.*:/, '');
  if (/^(hips|pelvis|hip)$/i.test(n)) return 'hips';
  if (/^(neck|head)$/i.test(n)) return n.toLowerCase();
  let side = null;
  n = n.replace(/^(left|right)[_ .-]?/i, (_, s) => ((side = s[0].toUpperCase()), ''));
  if (!side) n = n.replace(/[_ .-](l|r)$/i, (_, s) => ((side = s.toUpperCase()), ''));
  if (!side) return null;
  n = n.toLowerCase().replace(/[^a-z]/g, '');
  const p = PART.find(([, re]) => re.test(n));
  return p ? side + p[0] : null;
}
const NEED = ['hips', 'head', ...['L', 'R'].flatMap((s) => ['arm', 'forearm', 'hand', 'upleg', 'leg', 'foot'].map((p) => s + p))];

/** joints: [{name, parent, pos (rest, world), rot (rest, world)}], parents first. Adds roles and the spine between hips and neck. */
function skeleton(joints, what) {
  const r = {};
  joints.forEach((j, i) => { const k = role(j.name); if (k && !(k in r)) r[k] = i; });
  const gone = NEED.filter((k) => !(k in r));
  if (gone.length) throw new Error(`${what}: no bone found for ${gone.join(', ')} (bones: ${joints.map((j) => j.name).slice(0, 30).join(', ')})`);
  const spine = [];
  for (let i = joints[r.neck ?? r.head].parent; i >= 0 && i !== r.hips; i = joints[i].parent) spine.unshift(i);
  return { joints, r, spine };
}

// ---- the motion
export function readBVH(text) {
  const tok = text.split(/\s+/).filter(Boolean);
  const joints = [], stack = [];
  let i = 0, ch = 0;
  for (; tok[i] !== 'MOTION'; i++) {
    if (i >= tok.length) throw new Error('not a BVH file: no MOTION section');
    if (tok[i] === 'ROOT' || tok[i] === 'JOINT') { joints.push({ name: tok[++i], parent: stack.at(-1) ?? -1, chan: [] }); stack.push(joints.length - 1); i++; }
    else if (tok[i] === 'End') { stack.push(-1); i += 2; }
    else if (tok[i] === '}') stack.pop();
    else if (tok[i] === 'OFFSET') { const o = [+tok[i + 1], +tok[i + 2], +tok[i + 3]]; if (stack.at(-1) >= 0) joints[stack.at(-1)].off = o; i += 3; }
    else if (tok[i] === 'CHANNELS') { const n = +tok[++i]; for (let k = 0; k < n; k++) joints[stack.at(-1)].chan.push([tok[++i], ch++]); }
  }
  const n = +tok[i + 2], dt = +tok[i + 5];
  const v = tok.slice(i + 6).map(Number);
  if (!(n > 1) || !(dt > 0) || v.length < n * ch || v.some(Number.isNaN)) throw new Error('not a complete BVH file: frames are missing or unreadable');
  const AX = { X: [1, 0, 0], Y: [0, 1, 0], Z: [0, 0, 1] };
  const frames = Array.from({ length: n }, (_, f) => {
    const at = f * ch, root = [0, 0, 0];
    const q = joints.map((j, k) => j.chan.reduce((a, [c, x]) => {
      if (c.endsWith('position')) { if (k === 0) root['XYZ'.indexOf(c[0])] = v[at + x]; return a; }
      return qm(a, axis(AX[c[0]], (v[at + x] * Math.PI) / 180));
    }, I));
    return { root, q };
  });
  joints.forEach((j) => { j.pos = add(j.parent < 0 ? [0, 0, 0] : joints[j.parent].pos, j.parent < 0 ? [0, 0, 0] : j.off); j.rot = I; });
  return { joints, frames, dt };
}

/** World rotation (from rest) and position of every source joint in every frame: metres, Y up, facing +Z, left at +X, rest feet on y=0. */
function sourceMotion(bvh, o) {
  const src = skeleton(bvh.joints, 'motion'), { joints: J, r } = src;
  const toe = r.Ltoe, at = (k) => J[r[k]].pos;
  const left = sub(at('Lupleg'), at('Rupleg'));
  const fwd = toe !== undefined ? sub(J[toe].pos, at('Lfoot')) : cross(left, [0, 1, 0]);
  const mirrored = dot(cross([0, 1, 0], fwd), left) < 0;
  const legs = len(sub(at('Lleg'), at('Lupleg'))) + len(sub(at('Lfoot'), at('Lleg')));
  const unitM = legs > 15 ? 0.01 : 1; // centimetres, or metres
  const M = (p) => mul(mirrored ? [-p[0], p[1], p[2]] : p, unitM);
  const f2 = M(fwd), yaw = axis([0, 1, 0], -Math.atan2(f2[0], f2[2]));
  const fixP = (p) => rot(yaw, M(p));
  const fixQ = (q) => qm(qm(yaw, mirrored ? [q[0], -q[1], -q[2], q[3]] : q), qi(yaw));
  let rest = J.map((j) => fixP(j.pos));
  const sole = Math.min(rest[r.Lfoot][1], rest[r.Rfoot][1]) - 0.085 * legs * unitM; // an ankle is about a tenth of a leg up
  const base = [rest[r.hips][0], sole, rest[r.hips][2]];
  rest = rest.map((p) => sub(p, base));

  const t0 = clamp(Math.round((o.from ?? 0) / bvh.dt), 0, bvh.frames.length - 2);
  const t1 = clamp(Math.round((o.toTime ?? Infinity) / bvh.dt), t0 + 1, bvh.frames.length - 1);
  let fr = bvh.frames.slice(t0, t1 + 1).map((f) => ({ root: fixP(f.root), q: f.q.map(fixQ) }));
  const n = fr.length, last = fr[n - 1], first = fr[0];
  if (o.loop) { // what is left of the seam is taken out over the last third
    const d = sub(first.root, last.root), turn = first.q.map((q, k) => qm(qi(last.q[k]), q).map((v, _, a) => (a[3] < 0 ? -v : v)));
    if (o.inPlace) d[0] = d[2] = 0;
    fr = fr.map((f, i) => { const u = ease((i / (n - 1) - 0.66) / 0.34); return u ? { root: add(f.root, mul(d, u)), q: f.q.map((q, k) => qm(q, slerp(I, turn[k], u))) } : f; });
  }
  if (o.energy !== 1) { // bigger or smaller acting, above the hips only: the feet and the weight stay true
    const up = [...src.spine, ...['neck', 'head', 'Lshoulder', 'Larm', 'Lforearm', 'Rshoulder', 'Rarm', 'Rforearm'].map((k) => r[k])].filter((k) => k !== undefined);
    for (const k of up) {
      const mean = qn(fr.reduce((a, f) => { const s = a[0] * f.q[k][0] + a[1] * f.q[k][1] + a[2] * f.q[k][2] + a[3] * f.q[k][3] < 0 ? -1 : 1; return a.map((v, c) => v + s * f.q[k][c]); }, [0, 0, 0, 0]));
      for (const f of fr) { const d = qm(qi(mean), f.q[k]), e = d[3] < 0 ? d.map((v) => -v) : d, a = 2 * Math.acos(clamp(e[3], -1, 1)); if (a > 1e-4) f.q[k] = qm(mean, axis(e, a * o.energy)); }
    }
  }
  const G = [], P = [];
  for (const f of fr) {
    const g = [], p = [];
    J.forEach((j, k) => {
      if (j.parent < 0) { g[k] = f.q[k]; p[k] = sub(f.root, base); return; }
      g[k] = qm(g[j.parent], f.q[k]);
      p[k] = add(p[j.parent], rot(g[j.parent], sub(rest[k], rest[j.parent])));
    });
    G.push(g); P.push(p);
  }
  // some captures stand above or below zero: the lowest the feet get is the floor
  const low = P.map((p) => Math.min(p[r.Lfoot][1] - rest[r.Lfoot][1], p[r.Rfoot][1] - rest[r.Rfoot][1])).sort((a, b) => a - b)[Math.floor(n * 0.02)];
  for (const p of P) for (const v of p) v[1] -= low;
  return { ...src, rest, G, P, n, dt: bvh.dt, mirrored, leg: legs * unitM };
}

// ---- the character
export function readGLB(buf) {
  if (buf.length < 20 || buf.toString('latin1', 0, 4) !== 'glTF') throw new Error('not a GLB file');
  const n = buf.readUInt32LE(12);
  const json = JSON.parse(buf.toString('utf8', 20, 20 + n));
  return { json, bin: buf.subarray(28 + n) };
}
function targetRig(file) {
  const { json } = readGLB(fs.readFileSync(file));
  if (!json.nodes?.length) throw new Error(`${file}: no nodes`);
  const parent = new Map();
  json.nodes.forEach((nd, i) => (nd.children ?? []).forEach((c) => parent.set(c, i)));
  const order = [], walk = (i) => { order.push(i); (json.nodes[i].children ?? []).forEach(walk); };
  json.nodes.forEach((_, i) => parent.has(i) || walk(i));
  // only the rig: the joints of the skin, and whatever they hang under
  const keep = new Set(json.skins?.[0]?.joints ?? order);
  for (const k of [...keep]) for (let p = parent.get(k); p !== undefined; p = parent.get(p)) keep.add(p);
  const ids = order.filter((i) => keep.has(i)), idx = new Map(ids.map((id, k) => [id, k]));
  const joints = [];
  for (const id of ids) {
    const nd = json.nodes[id], p = parent.has(id) ? idx.get(parent.get(id)) : -1, up = joints[p];
    if (nd.matrix) throw new Error(`${file}: node ${nd.name} uses a matrix; export with separate translation, rotation and scale`);
    const t = nd.translation ?? [0, 0, 0], q = nd.rotation ?? I, s = (up?.scale ?? 1) * (nd.scale?.[0] ?? 1);
    joints.push({ name: nd.name ?? `node${id}`, parent: p, t, q, s: nd.scale, scale: s,
      pos: up ? add(up.pos, rot(up.rot, mul(t, up.scale))) : t, rot: up ? qn(qm(up.rot, q)) : q });
  }
  return skeleton(joints, file);
}

// ---- the fit
function solve(S, T, o) {
  const { r: R, joints: TJ } = T, s0 = S.rest, tr = (k) => TJ[R[k]], sr = (k) => s0[S.r[k]];
  const face = sub(tr('Lupleg').pos, tr('Rupleg').pos);
  if (face[0] < Math.abs(face[2])) throw new Error('the character must face +Z in its rest pose (glTF forward)');
  const legT = len(sub(tr('Lleg').pos, tr('Lupleg').pos)) + len(sub(tr('Lfoot').pos, tr('Lleg').pos));
  const k = legT / S.leg, hipX = tr('hips').pos[0], hipZ = tr('hips').pos[2];
  const floor = Math.min(...['L', 'R'].map((s) => tr(s + 'foot').pos[1])) - 0.085 * legT;
  const place = (p) => add([hipX, floor, hipZ], mul(p, k)); // the source's world, at this character's size
  const work = (p) => add(place(p), [0, 0, o.clear]); // the job, held clear of a big belly
  const human = S.leg / 0.84;
  const n = S.n, fps = 1 / S.dt;

  // --- when each foot is down, and where it then has to stay
  const feet = {};
  for (const s of ['L', 'R']) {
    const fj = S.r[s + 'foot'], tj = S.r[s + 'toe'], ank = S.P.map((p) => p[fj]);
    const ballT = R[s + 'toe'] !== undefined ? sub(tr(s + 'toe').pos, tr(s + 'foot').pos) : [0, 0, 0.14 * legT];
    const ballS = tj !== undefined ? sub(sr(s + 'toe'), sr(s + 'foot')) : mul(ballT, 1 / k);
    const heelS = [0, -sr(s + 'foot')[1], 0], heelT = [0, floor - tr(s + 'foot').pos[1], 0];
    const ballY = tr(s + 'foot').pos[1] + ballT[1];
    const q = S.G.map((g) => g[fj]);
    const path = (off) => ank.map((a, i) => add(a, rot(q[i], off)));
    const bs = path(ballS), hs = path(heelS), b0 = sr(s + 'foot')[1] + ballS[1];
    const down = (pts, y0) => {
      const on = pts.map((p, i) => {
        const a = pts[Math.max(0, i - 1)], b = pts[Math.min(n - 1, i + 1)], v = (Math.hypot(b[0] - a[0], b[2] - a[2]) * fps) / (i && i < n - 1 ? 2 : 1);
        return p[1] - y0 < 0.022 * human && v < 0.22 * human;
      });
      for (let i = 1; i < n - 2; i++) if (!on[i] && on[i - 1] && (on[i + 1] || on[i + 2])) on[i] = true; // a flicker is not a step
      return on;
    };
    const ball = down(bs, b0), heel = down(hs, 0);
    const raw = ank.map((a) => add(tr(s + 'foot').pos, mul(sub(a, sr(s + 'foot')), k)));
    const pb = raw.map((a, i) => add(a, rot(q[i], ballT))), ph = raw.map((a, i) => add(a, rot(q[i], heelT)));
    const fix = raw.map(() => null);
    for (const [on, pts, y] of [[ball, pb, ballY], [heel, ph, floor]]) {
      for (let i = 0; i < n; i++) {
        if (!on[i] || (i && on[i - 1])) continue;
        let e = i;
        while (e + 1 < n && on[e + 1]) e++;
        // from where the other end of the foot already holds it, or else the middle of where it wanted to be
        const held = fix.slice(i, e + 1).findIndex(Boolean);
        const spot = held >= 0 ? add(pts[i + held], fix[i + held]) : pts.slice(i, e + 1).reduce((a, p) => add(a, mul(p, 1 / (e - i + 1))), [0, 0, 0]);
        for (let j = i; j <= e; j++) fix[j] ??= [spot[0] - pts[j][0], y - pts[j][1], spot[2] - pts[j][2]];
      }
    }
    // in the air, ease from one footprint to the next
    const known = fix.map((f, i) => (f ? i : -1)).filter((i) => i >= 0);
    const plant = fix.map(Boolean);
    const tgt = raw.map((a, i) => {
      let c = fix[i];
      if (!c) {
        const b = known.find((j) => j > i), a0 = known.findLast((j) => j < i);
        c = a0 === undefined && b === undefined ? [0, 0, 0] : a0 === undefined ? fix[b] : b === undefined ? fix[a0] : mix(fix[a0], fix[b], ease((i - a0) / (b - a0)));
        const p = add(a, c), dip = Math.max(0, ballY - add(p, rot(q[i], ballT))[1], floor - add(p, rot(q[i], heelT))[1]);
        c = [c[0], c[1] + dip, c[2]];
      }
      return add(a, c);
    });
    // a foot is a rigid thing: where one end is down and the other would go through the floor, lay it flat instead
    tgt.forEach((a, i) => {
      const b = add(a, rot(q[i], ballT)), h = add(a, rot(q[i], heelT)), dipB = ballY - b[1], dipH = floor - h[1];
      if (Math.max(dipB, dipH) < 1e-4) return;
      const [hold, low, y] = dipH > dipB ? [b, h, floor] : [h, b, ballY], v = sub(low, hold), L = len(v), vy = clamp(y - hold[1], -L, L);
      const fl = Math.hypot(v[0], v[2]) || 1, k2 = Math.sqrt(L * L - vy * vy) / fl, t = between(v, [v[0] * k2, vy, v[2] * k2]);
      q[i] = qm(t, q[i]);
      tgt[i] = add(hold, rot(t, sub(a, hold)));
    });
    feet[s] = { tgt, q, plant, ballT, heelT, ballY };
  }

  // --- the pelvis, low enough that both legs reach
  const hips = S.P.map((p) => add(tr('hips').pos, mul(sub(p[S.r.hips], sr('hips')), k)));
  const need = hips.map((h, i) => Math.max(0, ...['L', 'R'].map((s) => {
    const a = add(h, rot(S.G[i][S.r.hips], sub(tr(s + 'upleg').pos, tr('hips').pos))), t = feet[s].tgt[i], flat = Math.hypot(a[0] - t[0], a[2] - t[2]);
    return a[1] - t[1] - Math.sqrt(Math.max(0, (legT * 0.998) ** 2 - flat * flat));
  })));
  const w = Math.max(1, Math.round(fps * 0.1));
  const wide = need.map((_, i) => Math.max(...need.slice(Math.max(0, i - w), i + w + 1)));
  const drop = wide.map((_, i) => { const a = wide.slice(Math.max(0, i - w), i + w + 1); return a.reduce((x, y) => x + y, 0) / a.length; });

  // --- every frame, parents first
  const out = [];
  const toRest = (a, b, a2, b2) => between(sub(tr(b).pos, tr(a).pos), sub(sr(b2 ?? b), sr(a2 ?? a))); // this rig's rest direction → the source's
  const A = {};
  for (const s of ['L', 'R']) { A[s + 'arm'] = toRest(s + 'arm', s + 'forearm'); A[s + 'forearm'] = A[s + 'hand'] = toRest(s + 'forearm', s + 'hand'); A[s + 'upleg'] = toRest(s + 'upleg', s + 'leg'); A[s + 'leg'] = toRest(s + 'leg', s + 'foot'); }
  const roleAt = new Map(Object.entries(R).map(([a, i]) => [i, a]));
  for (let f = 0; f < n; f++) {
    const D = S.G[f], dS = (key) => D[S.r[key]], g = [], p = [];
    const back = [D[S.r.hips], ...S.spine.map((i) => D[i])];
    const stoop = (u) => (o.stoop ? qm(D[S.r.hips], qm(axis([1, 0, 0], (o.stoop * u * Math.PI) / 180), qi(D[S.r.hips]))) : I);
    const spineAt = (u) => { const x = u * (back.length - 1), i = Math.min(back.length - 2, Math.floor(x)); return back.length < 2 ? back[0] : slerp(back[i], back[i + 1], x - i); };
    TJ.forEach((j, i) => {
      const up = j.parent, key = roleAt.get(i), sp = T.spine.indexOf(i);
      p[i] = up < 0 ? j.pos : add(p[up], rot(qm(g[up], qi(TJ[up].rot)), sub(j.pos, TJ[up].pos)));
      if (key === 'hips') { p[i] = [hips[f][0], hips[f][1] - drop[f], hips[f][2]]; g[i] = qm(dS('hips'), j.rot); }
      else if (sp >= 0) { const u = (sp + 1) / T.spine.length; g[i] = qm(qm(stoop(u), spineAt(u)), j.rot); }
      else if (key && S.r[key] !== undefined) {
        const lift = /shoulder|arm|hand/.test(key) && o.stoop ? stoop(0.8) : key === 'neck' ? stoop(0.4) : I;
        g[i] = qm(qm(lift, dS(key)), A[key] ? qm(A[key], j.rot) : j.rot);
      } else g[i] = up < 0 ? j.rot : qm(g[up], qm(qi(TJ[up].rot), j.rot)); // toes without data, coat tails: as the parent carries them
    });
    const again = (from) => { // after a limb was turned: whatever hangs under it
      TJ.forEach((j, i) => {
        if (i <= from || j.parent < 0 || !under(i, from)) return;
        p[i] = add(p[j.parent], rot(qm(g[j.parent], qi(TJ[j.parent].rot)), sub(j.pos, TJ[j.parent].pos)));
        if (!roleAt.has(i)) g[i] = qm(g[j.parent], qm(qi(TJ[j.parent].rot), j.rot));
      });
    };
    const under = (i, a) => { for (; i >= 0; i = TJ[i].parent) if (i === a) return true; return false; };
    const reach = (ka, kb, kc, want) => { // two bones to a point, the joint kept on the side the motion had it
      const a = R[ka], b = R[kb], c = R[kc], la = len(sub(p[b], p[a])), lb = len(sub(p[c], p[b]));
      const v = sub(want, p[a]), d = clamp(len(v), Math.abs(la - lb) + 1e-4, (la + lb) * 0.9995), u = unit(v);
      let pole = sub(p[b], p[a]); pole = sub(pole, mul(u, dot(pole, u)));
      if (len(pole) < 1e-4) { pole = /leg/.test(ka) ? rot(dS('hips'), [0, 0, 1]) : rot(dS('hips'), [0, -0.3, -1]); pole = sub(pole, mul(u, dot(pole, u))); }
      const x = (la * la - lb * lb + d * d) / (2 * d), h = Math.sqrt(Math.max(0, la * la - x * x));
      const jt = add(p[a], add(mul(u, x), mul(unit(pole), h))), end = add(p[a], mul(u, d));
      g[a] = qm(between(sub(p[b], p[a]), sub(jt, p[a])), g[a]);
      const g0 = g[c];
      g[b] = qm(between(sub(p[c], p[b]), sub(end, jt)), g[b]);
      again(a); p[b] = jt; again(b); g[c] = g0; again(c);
    };
    for (const s of ['L', 'R']) {
      g[R[s + 'foot']] = qm(feet[s].q[f], tr(s + 'foot').rot);
      reach(s + 'upleg', s + 'leg', s + 'foot', feet[s].tgt[f]);
      const ws = S.P[f][S.r[s + 'hand']], hj = S.P[f][S.r.head], mouth = add(hj, rot(dS('head'), [0, 0.06 * human, 0.05 * human]));
      const near = o.hands === 'work' ? 0 : ease((0.36 - len(sub(ws, mouth)) / human) / 0.14);
      let want = o.hands === 'work' ? work(ws) : p[R[s + 'hand']];
      if (near) want = mix(want, add(p[R.head], rot(qm(g[R.head], qi(tr('head').rot)), mul(rot(qi(dS('head')), sub(ws, hj)), o.head))), near);
      if (o.hands === 'work' || near) reach(s + 'arm', s + 'forearm', s + 'hand', want);
    }
    out.push({ g, p, miss: o.hands === 'work' ? Math.max(...['L', 'R'].map((s) => len(sub(p[R[s + 'hand']], work(S.P[f][S.r[s + 'hand']]))))) : 0 });
  }
  return { out, feet, floor, k };
}

// ---- writing
/** Fewest keys that stay within `tol` of every frame. */
function thin(vals, err, tol, lerp) {
  const keep = [0];
  for (let a = 0; a < vals.length - 1;) {
    let b = a + 1;
    while (b + 1 < vals.length && vals.slice(a + 1, b + 1).every((v, i) => err(lerp(vals[a], vals[b + 1], (i + 1) / (b + 1 - a)), v) <= tol)) b++;
    keep.push((a = b));
  }
  return keep;
}
function writeClip(T, fit, S, name, o) {
  const J = T.joints, n = S.n, chunks = [], views = [], acc = [], channels = [], samplers = [];
  let size = 0;
  const put = (arr, type, comp, count, extra) => {
    const b = Buffer.from(arr.buffer, arr.byteOffset, arr.byteLength), pad = (4 - (b.length % 4)) % 4;
    views.push({ buffer: 0, byteOffset: size, byteLength: b.length }); chunks.push(b, Buffer.alloc(pad)); size += b.length + pad;
    acc.push({ bufferView: views.length - 1, componentType: comp, count, type, ...extra }); return acc.length - 1;
  };
  let travel = [0, 0];
  const hip = T.r.hips, first = fit.out[0].p[hip], last = fit.out[n - 1].p[hip];
  if (o.inPlace) travel = [last[0] - first[0], last[2] - first[2]];
  let keys = 0;
  const bones = [...new Set([...T.spine, ...Object.values(T.r)])].sort((a, b) => a - b);
  const clip = { bones: new Map(), hip: null };
  const time = (ks) => put(Float32Array.from(ks, (i) => i * S.dt), 'SCALAR', 5126, ks.length, { min: [0], max: [Math.fround(ks.at(-1) * S.dt)] });
  for (const b of bones) {
    const up = J[b].parent, key = Object.keys(T.r).find((x) => T.r[x] === b) ?? '';
    const q = fit.out.map((f) => qn(up < 0 ? f.g[b] : qm(qi(f.g[up]), f.g[b])));
    for (let i = 1; i < n; i++) if (q[i].reduce((a, v, c) => a + v * q[i - 1][c], 0) < 0) q[i] = q[i].map((v) => -v);
    const ks = thin(q, angle, /leg|foot|hips/.test(key) ? 0.0035 : 0.009, slerp); // 0.2° for what stands, 0.5° for the rest
    samplers.push({ input: time(ks), output: put(Int16Array.from(ks.flatMap((i) => q[i].map((v) => Math.round(v * 32767)))), 'VEC4', 5122, ks.length, { normalized: true }), interpolation: 'LINEAR' });
    channels.push({ sampler: samplers.length - 1, target: { node: b, path: 'rotation' } });
    keys += ks.length;
    if (b === hip) {
      const pr = up < 0 ? { pos: [0, 0, 0], rot: I, scale: 1 } : J[up];
      const t = fit.out.map((f, i) => { const u = i / (n - 1); return mul(rot(qi(pr.rot), sub([f.p[b][0] - travel[0] * u, f.p[b][1], f.p[b][2] - travel[1] * u], pr.pos)), 1 / pr.scale); });
      const kt = thin(t, (a, c) => len(sub(a, c)) * pr.scale, 0.0008, mix);
      samplers.push({ input: time(kt), output: put(Float32Array.from(kt.flatMap((i) => t[i])), 'VEC3', 5126, kt.length), interpolation: 'LINEAR' });
      channels.push({ sampler: samplers.length - 1, target: { node: b, path: 'translation' } });
      keys += kt.length;
    }
  }
  const nodes = J.map((j, i) => {
    const kids = J.flatMap((c, k) => (c.parent === i ? [k] : []));
    return { name: j.name, ...(kids.length && { children: kids }), translation: j.t, rotation: j.q, ...(j.s && { scale: j.s }) };
  });
  const json = { asset: { version: '2.0', generator: 'GITCRAFT motionfit' }, scene: 0, scenes: [{ nodes: J.flatMap((j, i) => (j.parent < 0 ? [i] : [])) }], nodes,
    animations: [{ name, channels, samplers }], accessors: acc, bufferViews: views, buffers: [{ byteLength: size }] };
  let head = Buffer.from(JSON.stringify(json)); head = Buffer.concat([head, Buffer.alloc((4 - (head.length % 4)) % 4, 32)]);
  const h = Buffer.alloc(20); h.write('glTF'); h.writeUInt32LE(2, 4); h.writeUInt32LE(28 + head.length + size, 8); h.writeUInt32LE(head.length, 12); h.write('JSON', 16);
  const bh = Buffer.alloc(8); bh.writeUInt32LE(size, 0); bh.write('BIN\0', 4);
  return { glb: Buffer.concat([h, head, bh, ...chunks]), keys, speed: o.inPlace ? Math.hypot(...travel) / ((n - 1) * S.dt) : 0 };
}

/** Play a written clip: joint positions and world rotations at time t (what a game's mixer will show). */
export function player(glb) {
  const { json, bin } = readGLB(glb), a = json.animations[0], parent = [], chan = [];
  json.nodes.forEach((nd, i) => (nd.children ?? []).forEach((c) => (parent[c] = i)));
  const read = (i) => {
    const c = json.accessors[i], v = json.bufferViews[c.bufferView], w = { SCALAR: 1, VEC3: 3, VEC4: 4 }[c.type], short = c.componentType === 5122;
    return Array.from({ length: c.count }, (_, k) => Array.from({ length: w }, (_, x) => short ? Math.max(-1, bin.readInt16LE(v.byteOffset + (k * w + x) * 2) / 32767) : bin.readFloatLE(v.byteOffset + (k * w + x) * 4)));
  };
  for (const c of a.channels) { const s = a.samplers[c.sampler]; (chan[c.target.node] ??= {})[c.target.path] = { t: read(s.input).flat(), v: read(s.output) }; }
  const duration = Math.max(...a.samplers.map((s) => json.accessors[s.input].max[0]));
  const at = (tr, t, f) => { let i = tr.t.findIndex((x) => x >= t); if (i < 0) return tr.v.at(-1); if (i === 0) return tr.v[0]; return f(tr.v[i - 1], tr.v[i], (t - tr.t[i - 1]) / (tr.t[i] - tr.t[i - 1])); };
  const pose = (t) => {
    const done = [], go = (i) => {
      if (done[i]) return done[i];
      const nd = json.nodes[i], up = parent[i] === undefined ? { p: [0, 0, 0], q: I, s: 1 } : go(parent[i]);
      const q = chan[i]?.rotation ? at(chan[i].rotation, t, slerp) : nd.rotation ?? I, tr = chan[i]?.translation ? at(chan[i].translation, t, mix) : nd.translation ?? [0, 0, 0];
      return (done[i] = { p: add(up.p, rot(up.q, mul(tr, up.s))), q: qm(up.q, q), s: up.s * (nd.scale?.[0] ?? 1) });
    };
    return json.nodes.map((_, i) => go(i));
  };
  return { json, duration, pose };
}

/** Measured on the file that ships: how far a planted foot slides, how deep a foot goes into the floor. */
function measure(glb, S, fit) {
  const pl = player(glb), R = skeleton(pl.json.nodes.map((nd) => ({ name: nd.name, parent: pl.json.nodes.findIndex((m) => m.children?.includes(pl.json.nodes.indexOf(nd))) })), 'clip').r;
  let slide = 0, sink = 0, plants = 0;
  const poses = Array.from({ length: S.n }, (_, i) => pl.pose(i * S.dt));
  for (const s of ['L', 'R']) {
    const F = fit.feet[s], rest = TREST(pl, R[s + 'foot']);
    const off = (pose, v) => add(pose[R[s + 'foot']].p, rot(qm(pose[R[s + 'foot']].q, qi(rest)), v));
    for (const [v, y] of [[F.ballT, F.ballY], [F.heelT, fit.floor]]) {
      let start = null, was = false;
      poses.forEach((ps, i) => {
        const q = off(ps, v);
        sink = Math.max(sink, y - q[1]);
        const on = F.plant[i] && q[1] - y < 0.004;
        if (on && !was) { start = q; plants++; }
        if (on) slide = Math.max(slide, Math.hypot(q[0] - start[0], q[2] - start[2]));
        was = on;
      });
    }
  }
  return { planted_points: plants, foot_slide_mm: +(slide * 1000).toFixed(1), floor_dip_mm: +(sink * 1000).toFixed(1) };
}
const TREST = (pl, i) => { const nodes = pl.json.nodes, up = nodes.findIndex((m) => m.children?.includes(i)); return up < 0 ? nodes[i].rotation ?? I : qm(TREST(pl, up), nodes[i].rotation ?? I); };

const FLAT = ['hips', 'chest', 'neck', 'head', ...['L', 'R'].flatMap((s) => ['arm', 'forearm', 'hand', 'upleg', 'leg', 'foot', 'toe'].map((p) => s + p))];
/** Joint positions for a 2D puppet: thousandths of the figure's height, feet at y 0, y down, facing right (side and three). */
function flat(pos, R, chest, n, dt, o) {
  const yaw = { side: Math.PI / 2, three: Math.PI / 4, front: 0 }[o.view];
  if (yaw === undefined) throw new Error('--view must be side, three or front');
  const c = Math.cos(yaw), s = Math.sin(yaw);
  const idx = FLAT.map((j) => (j === 'chest' ? chest : R[j])), names = FLAT.filter((_, i) => idx[i] !== undefined), ids = idx.filter((i) => i !== undefined);
  const tall = pos(0)[R.head][1] - Math.min(...ids.map((i) => pos(0)[i][1]));
  const N = Math.max(2, Math.round((n - 1) * dt * o.fps) + 1), x0 = pos(0)[R.hips];
  const frames = Array.from({ length: N }, (_, f) => {
    const p = pos(Math.min(n - 1, Math.round(f / o.fps / dt)));
    return ids.flatMap((i) => [(((p[i][0] - x0[0]) * c + (p[i][2] - x0[2]) * s) / tall) * 1000, (-p[i][1] / tall) * 1000].map(Math.round));
  });
  return { fps: o.fps, view: o.view, loop: !!o.loop, unit: 'hips-to-feet plus back: head joint is 1000 up', joints: names, frames };
}

export function fitMotion(bvhText, o) {
  o = { hands: 'free', clear: 0, head: 1, energy: 1, stoop: 0, fps: 12, view: 'side', name: 'Clip', ...o };
  if (!['free', 'work'].includes(o.hands)) throw new Error('--hands must be free or work');
  const S = sourceMotion(readBVH(bvhText), o), T = o.to ? targetRig(o.to) : null, res = { report: {} };
  const fit = T && solve(S, T, o);
  res.report = { motion_s: +((S.n - 1) * S.dt).toFixed(2), mirrored_source: S.mirrored };
  if (T) {
    const c = writeClip(T, fit, S, o.name, o);
    res.glb = c.glb;
    Object.assign(res.report, { clip: o.name, scale: +fit.k.toFixed(3), keys: c.keys, keys_before: S.n * (T.spine.length + Object.keys(T.r).length + 1), bytes: c.glb.length,
      ...(o.inPlace ? { speed_m_s: +c.speed.toFixed(2) } : measure(c.glb, S, fit)), ...(o.hands === 'work' && { hand_miss_mm: +(Math.max(...fit.out.map((f) => f.miss)) * 1000).toFixed(1) }) });
  }
  if (o.flat) res.flat = T ? flat((i) => fit.out[i].p, T.r, T.spine.at(-1), S.n, S.dt, o) : flat((i) => S.P[i], S.r, S.spine.at(-1), S.n, S.dt, o);
  return res;
}

if (process.argv[1] && import.meta.url === pathToFileURL(fs.realpathSync(process.argv[1])).href) {
  const a = process.argv.slice(2), o = {}, rest = [], FLAGS = { '--loop': 'loop', '--in-place': 'inPlace' };
  const VALUES = { '--to': 'to', '--out': 'out', '--name': 'name', '--flat': 'flat', '--view': 'view', '--hands': 'hands' };
  const NUMBERS = { '--from': 'from', '--to-time': 'toTime', '--head': 'head', '--fps': 'fps', '--stoop': 'stoop', '--energy': 'energy', '--clear': 'clear' };
  try {
    for (let i = 0; i < a.length; i++) {
      if (FLAGS[a[i]]) o[FLAGS[a[i]]] = true;
      else if (VALUES[a[i]] || NUMBERS[a[i]]) {
        const k = a[i], v = a[++i];
        if (v === undefined || (NUMBERS[k] && !Number.isFinite(+v))) throw new Error(`${k} needs a ${NUMBERS[k] ? 'number' : 'value'}`);
        o[VALUES[k] ?? NUMBERS[k]] = NUMBERS[k] ? +v : v;
      } else if (a[i].startsWith('--')) throw new Error(`unknown option ${a[i]}`);
      else rest.push(a[i]);
    }
    if (rest.length !== 1 || !(o.flat || (o.to && o.out))) throw new Error('usage: motionfit.mjs <motion.bvh> --to <character.glb> --out <clip.glb>   and/or   --flat <clip.json>');
    const r = fitMotion(fs.readFileSync(rest[0], 'utf8'), o);
    if (o.out && r.glb) fs.writeFileSync(o.out, r.glb);
    if (o.flat) fs.writeFileSync(o.flat, JSON.stringify(r.flat));
    console.log(JSON.stringify(r.report));
  } catch (e) { console.error(`motionfit: ${e.message}`); process.exit(1); }
}
