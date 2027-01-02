// motionfit (the gitcraft skill's optional motion converter): node tests/test_motionfit.mjs
// Everything here is made in the test: a stand-in motion and a stand-in rig, no third-party data and no character.
import { execFileSync, spawnSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const TOOL = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', 'global', 'skills', 'gitcraft', 'scripts', 'motionfit.mjs');
const { player, readGLB, role } = await import(TOOL);
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'motionfit-'));
let bad = 0;
const check = (what, ok, detail = '') => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${what}${ok ? '' : `  ${detail}`}`); if (!ok) bad++; };
const run = (...a) => JSON.parse(execFileSync('node', [TOOL, ...a], { encoding: 'utf8' }));

// ---- a motion: arms hang in an A-pose at rest. `side` is where the actor's left is (-1: mirrored, as Ajian Motion writes it)
const LIMB = (s, x) => [`${s}Shoulder`, [x * 0.05, 0.1, 0], [[`${s}Arm`, [x * 0.12, 0, 0], [[`${s}ForeArm`, [x * 0.18, -0.2, 0], [[`${s}Hand`, [x * 0.17, -0.18, 0], []]]]]]]];
const LEG = (s, x) => [`${s}UpLeg`, [x * 0.09, -0.05, 0], [[`${s}Leg`, [0, -0.42, 0.01], [[`${s}Foot`, [0, -0.42, -0.01], [[`${s}ToeBase`, [0, -0.06, 0.13], []]]]]]]];
function bvh({ unit = 100, side = -1, n = 61, pose, root }) {
  const tree = ['Hips', [0, 0, 0], [['Spine', [0, 0.1, 0], [['Spine1', [0, 0.15, 0], [['Neck', [0, 0.2, 0], [['Head', [0, 0.1, 0], []]]], LIMB('Left', side), LIMB('Right', -side)]]]], LEG('Left', side), LEG('Right', -side)]];
  const names = [], lines = [];
  const out = ([name, off, kids], d) => {
    const p = '  '.repeat(d); names.push(name);
    lines.push(`${p}${d ? 'JOINT' : 'ROOT'} ${name}`, `${p}{`, `${p}  OFFSET ${off.map((v) => v * unit).join(' ')}`, `${p}  CHANNELS ${d ? '3' : '6 Xposition Yposition Zposition'} Zrotation Xrotation Yrotation`);
    kids.forEach((k) => out(k, d + 1)); if (!kids.length) lines.push(`${p}  End Site`, `${p}  {`, `${p}    OFFSET 0 0 0`, `${p}  }`); lines.push(`${p}}`);
  };
  out(tree, 0);
  const rows = Array.from({ length: n }, (_, f) => { const t = f / (n - 1), r = pose(t); return [...(root?.(t) ?? [0, 0.97, 0]).map((v) => v * unit), ...names.flatMap((k) => r[k] ?? [0, 0, 0])].join(' '); });
  return ['HIERARCHY', ...lines, 'MOTION', `Frames: ${n}`, `Frame Time: ${1 / 30}`, ...rows].join('\n');
}
// ---- a character: half the size, T-pose, Mixamo names, under a scaled armature, with a coat tail no motion knows about
function glb(file, { names = (n) => `mixamorig:${n}` } = {}) {
  const nodes = [], add = (name, t, kids = [], extra) => { const i = nodes.push({ name, translation: t, ...extra }) - 1; if (kids.length) nodes[i].children = kids.map((k) => add(...k)); return i; };
  const B = (n, t, k) => [names(n), t, k], arm = (s, x) => B(`${s}Shoulder`, [x * 3, 5, 0], [B(`${s}Arm`, [x * 6, 0, 0], [B(`${s}ForeArm`, [x * 13, 0, 0], [B(`${s}Hand`, [x * 13, 0, 0], [])])])]);
  const leg = (s, x) => B(`${s}UpLeg`, [x * 5, -3, 0], [B(`${s}Leg`, [0, -19, 0.5], [B(`${s}Foot`, [0, -19, -0.5], [B(`${s}ToeBase`, [0, -2.5, 7], [])])])]);
  add('rig', [0, 0, 0], [B('Hips', [0, 45, 0], [B('Spine', [0, 6, 0], [B('Spine1', [0, 8, 0], [B('Neck', [0, 10, 0], [B('Head', [0, 5, 0], [])]), arm('Left', 1), arm('Right', -1)])]), leg('Left', 1), leg('Right', -1), ['dangle_coat', [0, -2, -4]]])], { scale: [0.01, 0.01, 0.01] });
  const json = Buffer.from(JSON.stringify({ asset: { version: '2.0' }, scene: 0, scenes: [{ nodes: [0] }], nodes, skins: [{ joints: nodes.map((_, i) => i).slice(1) }] }));
  const body = Buffer.concat([json, Buffer.alloc((4 - (json.length % 4)) % 4, 32)]), h = Buffer.alloc(20);
  h.write('glTF'); h.writeUInt32LE(2, 4); h.writeUInt32LE(20 + body.length, 8); h.writeUInt32LE(body.length, 12); h.write('JSON', 16);
  fs.writeFileSync(file, Buffer.concat([h, body]));
}
const F = (n) => path.join(tmp, n), WHO = F('who.glb'), save = (n, o) => (fs.writeFileSync(F(n), bvh(o)), F(n));
const play = (f) => { const p = player(fs.readFileSync(f)), i = (n) => p.json.nodes.findIndex((x) => x.name === `mixamorig:${n}`); return { ...p, at: (n, t) => p.pose(t)[i(n)].p }; };
const near = (a, b, e) => Math.hypot(...a.map((v, i) => v - b[i])) <= e;
glb(WHO); const before = fs.readFileSync(WHO);

// the actor's LEFT arm goes up while the whole body drifts 3 cm sideways on feet that are meant to be standing still
const wave = (side) => ({ side, pose: (t) => ({ LeftArm: [side * 130 * Math.min(1, t * 2), 0, 0] }), root: (t) => [side * 0.03 * t, 0.97, 0] });
const r1 = run(save('wave.bvh', wave(-1)), '--to', WHO, '--out', F('wave.glb'), '--name', 'Wave'), W = play(F('wave.glb'));
check('a mirrored motion is noticed, and the left arm stays the left arm', r1.mirrored_source && W.at('LeftHand', 2)[1] > W.at('Head', 2)[1] && W.at('RightHand', 2)[1] < W.at('Hips', 2)[1] + 0.1 && W.at('LeftHand', 2)[0] > 0, JSON.stringify(r1));
check('centimetres and a smaller body: the hips stay where a half-size body has them', near(W.at('Hips', 0), [0, 0.45, 0], 0.02), W.at('Hips', 0));
check('planted feet: a 3 cm drift in the source is not a slide', r1.foot_slide_mm <= 3 && near(W.at('LeftFoot', 0), W.at('LeftFoot', 2), 0.003), JSON.stringify(r1));
check('feet stay out of the floor', r1.floor_dip_mm <= 2, r1.floor_dip_mm);
check('the clip is motion only: no mesh, no skin, and it moves only bones that carry a part in it', !W.json.meshes && !W.json.skins && W.json.animations[0].name === 'Wave' && W.json.animations[0].channels.every((c) => role(W.json.nodes[c.target.node].name) || /Spine/.test(W.json.nodes[c.target.node].name)));
check('it stays small (under 12 KB here)', fs.statSync(F('wave.glb')).size < 12000, fs.statSync(F('wave.glb')).size);
const r2 = run(save('plain.bvh', { ...wave(1), unit: 1 }), '--to', WHO, '--out', F('plain.glb')), P = play(F('plain.glb'));
check('the same motion in metres with left at +X comes out the same', !r2.mirrored_source && ['LeftHand', 'RightHand', 'Head', 'LeftFoot'].every((b) => [0, 0.7, 1.4, 2].every((t) => near(P.at(b, t), W.at(b, t), 0.004))));

// work: both hands hold something in front of the body
const job = save('job.bvh', { pose: (t) => ({ LeftArm: [0, -25 + 8 * Math.sin(t * 6), 0], RightArm: [0, -25 + 8 * Math.sin(t * 6), 0], LeftForeArm: [0, -75, 0], RightForeArm: [0, -75, 0] }) });
const r3 = run(job, '--to', WHO, '--out', F('job.glb'), '--hands', 'work'); run(job, '--to', WHO, '--out', F('far.glb'), '--hands', 'work', '--clear', '0.05');
check('work: both hands reach the job, scaled to the body', r3.hand_miss_mm <= 1, JSON.stringify(r3));
check('a job out of reach is reported, not hidden', run(job, '--to', WHO, '--out', F('no.glb'), '--hands', 'work', '--clear', '0.5').hand_miss_mm > 50);
const [a, b] = [play(F('job.glb')).at('LeftHand', 1), play(F('far.glb')).at('LeftHand', 1)];
check('--clear holds the job further out and nowhere else', Math.abs(b[2] - a[2] - 0.05) < 0.004 && Math.abs(b[0] - a[0]) < 0.004 && Math.abs(b[1] - a[1]) < 0.004, `${a} ${b}`);

// direction: the same motion, a different person
run(F('wave.bvh'), '--to', WHO, '--out', F('bent.glb'), '--stoop', '25');
check('--stoop bends the back and leaves the feet', play(F('bent.glb')).at('Head', 0)[2] > W.at('Head', 0)[2] + 0.03 && near(play(F('bent.glb')).at('LeftFoot', 1), W.at('LeftFoot', 1), 0.003));
const sway = save('sway.bvh', { pose: (t) => ({ Spine: [12 * Math.sin(t * 12.57), 0, 0] }) }), reach = (e) => { run(sway, '--to', WHO, '--out', F('sway.glb'), '--energy', e); const s = play(F('sway.glb')), xs = Array.from({ length: 30 }, (_, i) => s.at('Head', i / 15)[0]); return Math.max(...xs) - Math.min(...xs); };
const [calm, big] = [reach('0.6'), reach('1.4')]; check('--energy makes the acting smaller or bigger', calm < big * 0.55 && calm > 0.002, `${calm} ${big}`);

// loops and travel
run(save('open.bvh', { pose: (t) => ({ Spine: [20 * t, 0, 0] }), root: (t) => [0, 0.97, 0.02 * t] }), '--to', WHO, '--out', F('loop.glb'), '--loop');
const L = play(F('loop.glb')); check('--loop closes the seam', ['Head', 'LeftHand', 'Hips'].every((k) => near(L.at(k, 0), L.at(k, 2), 0.002)), `${L.at('Head', 0)} ${L.at('Head', 2)}`);
const r4 = run(save('go.bvh', { pose: () => ({}), root: (t) => [0, 0.97, 2 * t] }), '--to', WHO, '--out', F('go.glb'), '--in-place'), G = play(F('go.glb'));
check('--in-place takes out the travel and says how fast the game must move', near(G.at('Hips', 0), G.at('Hips', 2), 0.01) && r4.speed_m_s > 0.4 && r4.speed_m_s < 0.6, JSON.stringify(r4));

// flat: joints for a 2D puppet
run(F('wave.bvh'), '--flat', F('wave.json'), '--view', 'front', '--fps', '12');
const flat = JSON.parse(fs.readFileSync(F('wave.json'))), J = (f, n) => flat.frames[f].slice(flat.joints.indexOf(n) * 2, flat.joints.indexOf(n) * 2 + 2);
check('--flat needs no character: 12 drawings a second, head above hips above feet', flat.frames.length === 25 && J(0, 'head')[1] < J(0, 'hips')[1] && J(0, 'hips')[1] < J(0, 'Lfoot')[1] && J(24, 'Lhand')[1] < J(24, 'head')[1], JSON.stringify(flat).slice(0, 200));

// other rigs, and plain answers when it cannot
check('bone names: Mixamo, VRM, Unreal and Blender styles', role('mixamorig:LeftForeArm') === 'Lforearm' && role('leftUpperArm') === 'Larm' && role('thigh_r') === 'Rupleg' && role('hand.L') === 'Lhand' && role('dangle_coat') === null);
const fails = (...x) => { const r = spawnSync('node', [TOOL, ...x], { encoding: 'utf8' }); return r.status === 1 && r.stderr.startsWith('motionfit: ') && !/\n\s+at /.test(r.stderr) ? r.stderr : ''; };
fs.writeFileSync(F('cut.bvh'), fs.readFileSync(F('wave.bvh'), 'utf8').slice(0, -900)); glb(F('crab.glb'), { names: (n) => `b_${n.length}_${n.slice(0, 1)}` });
check('a cut-off motion, a file that is not a model, a rig with no human bones and a typo each get one sentence', /incomplete|complete BVH/.test(fails(F('cut.bvh'), '--to', WHO, '--out', F('x.glb'))) && /not a GLB/.test(fails(F('wave.bvh'), '--to', F('wave.bvh'), '--out', F('x.glb')))
  && /no bone found/.test(fails(F('wave.bvh'), '--to', F('crab.glb'), '--out', F('x.glb'))) && /unknown option/.test(fails(F('wave.bvh'), '--too', WHO)) && !fs.existsSync(F('x.glb')));
check('the character file is never written to', before.equals(fs.readFileSync(WHO)));
check('no dependency: only Node itself is imported', [...fs.readFileSync(TOOL, 'utf8').matchAll(/^import .* from '(.*)'/gm)].every((m) => m[1].startsWith('node:')));

fs.rmSync(tmp, { recursive: true });
console.log(bad ? `${bad} failed` : 'all passed');
process.exit(bad ? 1 : 0);
