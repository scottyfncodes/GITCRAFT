// WHAT HAPPENS. No DOM, no drawing, no sound, no Date.now, no Math.random: only the world, the input and dt.
// Kept apart so that tests/playthrough.mjs can play hundreds of lives in a second: that is how the balance is tuned.
// The toy below (catch the lights, dodge the rocks) only proves the wiring. Replace all of it with this game.
export const W = 360, H = 640, HZ = 120;          // world units (view.js scales them to the screen) and steps per second

export const TUNE = {                              // every number that decides how it plays, in one place, with units
  follow: 16,                                      // 1/s: how fast the player closes on the finger or cursor
  keySpeed: 420,                                   // units/s on the keyboard
  fall: [190, 430],                                // units/s at the first and the last stage
  gap: [0.95, 0.34],                               // seconds between things at the first and the last stage
  rocks: [0.25, 0.62],                             // share of things that are rocks
  near: 16,                                        // units: how close a dodge must be to count as a near miss
};
export const STAGES = [                            // the curve: what is new, and when (seconds)
  { name: 'calm', at: 0 }, { name: 'drift', at: 15 }, { name: 'squall', at: 35 }, { name: 'storm', at: 65 },
];

export function create(seed = 1) {
  let a = seed >>> 0 || 1;                         // a seeded generator: the same seed is the same run
  const rand = () => { a = (a + 0x6d2b79f5) >>> 0; let t = Math.imul(a ^ (a >>> 15), a | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  return { rand, t: 0, score: 0, streak: 0, stage: 0, over: false, won: false, cause: null, next: 0.6, things: [], events: [], player: { x: W / 2, y: H - 90, r: 18, target: W / 2 } };
}

// input: { x: pointer position or null, dx: drag since the last step, axis: -1..1, pressed, down }
export function step(w, input, dt) {
  w.events.length = 0;                             // what happened in this step; game.js answers every one on screen and in sound
  if (w.over) return w;
  w.t += dt;
  const p = w.player, clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
  while (STAGES[w.stage + 1] && w.t >= STAGES[w.stage + 1].at) { w.stage++; w.events.push({ type: 'stage', name: STAGES[w.stage].name }); }
  const k = Math.min(1, w.t / STAGES[STAGES.length - 1].at), at = ([lo, hi]) => lo + (hi - lo) * k;

  if (input.x != null) p.target = input.x;
  p.target = clamp(p.target + (input.dx || 0) + (input.axis || 0) * TUNE.keySpeed * dt, p.r, W - p.r);
  p.x += (p.target - p.x) * (1 - Math.exp(-TUNE.follow * dt));

  if ((w.next -= dt) <= 0) {
    w.next = at(TUNE.gap);
    const rock = w.t > 3 && w.rand() < at(TUNE.rocks);     // nothing can kill in the first three seconds
    // rocks aim near the player, so standing still is never safe; lights land where a move is needed
    const x = rock ? clamp(p.x + (w.rand() - 0.5) * 150, 20, W - 20) : 24 + w.rand() * (W - 48);
    w.things.push({ x, y: -20, r: rock ? 17 : 11, rock, passed: false });
  }
  for (const o of w.things) {
    o.y += at(TUNE.fall) * dt;
    const d = Math.hypot(o.x - p.x, o.y - p.y) - o.r - p.r;
    if (d < 0 && o.rock) { w.over = true; w.cause = 'rock'; w.events.push({ type: 'fail', x: p.x, y: p.y }); return w; }
    if (d < 0) { w.streak++; const n = Math.min(5, w.streak); w.score += n; o.y = H * 2; w.events.push({ type: 'catch', x: o.x, y: p.y - 20, points: n, streak: w.streak }); }
    else if (o.rock && !o.passed && o.y > p.y) { o.passed = true; if (Math.abs(o.x - p.x) - o.r - p.r < TUNE.near) { w.score += 2; w.events.push({ type: 'near', x: o.x, y: p.y }); } }
    else if (!o.rock && o.y > H && o.y < H * 1.5) { w.streak = 0; o.y = H * 2; }
  }
  w.things = w.things.filter((o) => o.y < H + 30);
  return w;
}

// PLAYERS for tests/playthrough.mjs and for watching (?bot=practised). Each is made fresh for a life and returns inputs.
// Keep them honest: the bots see only what a person sees, and `new` reacts late and imprecisely, as a first-time player does.
const steer = (w, lookahead, greedy) => {
  const p = w.player, near = w.things.filter((o) => o.y < p.y + 20 && o.y > p.y - lookahead);
  let best = p.x, top = -Infinity;
  for (let x = p.r; x <= W - p.r; x += 12) {
    let s = -Math.abs(x - p.x) * 0.02;
    for (const o of near) { const d = Math.abs(o.x - x); if (o.rock && d < o.r + p.r + 14) s -= 40 - d * 0.5; if (!o.rock && greedy) s += Math.max(0, 14 - d * 0.12); }
    if (s > top) { top = s; best = x; }
  }
  return best;
};
export const BOTS = {
  idle: () => () => ({ x: null }),
  new: (seed) => { let hold = 0, x = null; const r = create(seed * 7 + 3).rand; return (w, dt) => { if ((hold -= dt) <= 0) { hold = 0.34 + r() * 0.2; x = steer(w, 210, true) + (r() - 0.5) * 46; } return { x }; }; },
  practised: () => { let hold = 0, x = null; return (w, dt) => { if ((hold -= dt) <= 0) { hold = 0.12; x = steer(w, 380, true); } return { x }; }; },
};
