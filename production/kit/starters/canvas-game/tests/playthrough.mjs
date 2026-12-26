// One life of this game, played by a bot against rules.js, written as a playthrough trace (v1) for TestCraft `playthroughs`.
//   node tests/playthrough.mjs                  a summary of 20 lives per player: run it after every tuning change
//   PT_OUT=… PT_STRATEGY=… PT_SEED=… node …     one trace (how TestCraft runs it)
import { writeFileSync } from 'node:fs';
import { create, step, BOTS, STAGES, HZ } from '../rules.js';

function life(strategy, seed, limit) {
  const w = create(seed), bot = BOTS[strategy](seed), dt = 1 / HZ, out = [{ type: 'run', game: '{{TITLE}}', strategy, seed, limit_s: limit }, { type: 'stage', t: 0, stage: STAGES[0].name, index: 0 }];
  let stage = 0, tick = 0;
  const now = () => Number(w.t.toFixed(3));
  while (!w.over && !w.won && w.t < limit) {
    step(w, bot(w, dt), dt);
    if (w.stage !== stage) out.push({ type: 'stage', t: now(), stage: STAGES[stage = w.stage].name, index: stage });
    for (const e of w.events) if (e.type !== 'stage') out.push({ type: 'event', t: now(), kind: e.type });
    if (w.t >= tick) { tick += 1; out.push({ type: 'sample', t: now(), resources: { score: w.score }, alive: !w.over }); }
  }
  out.push({ type: 'end', t: now(), outcome: w.won ? 'completed' : w.over ? 'died' : 'timeout', ...(w.cause ? { cause: w.cause } : {}), score: w.score });
  return out;
}

const env = process.env, limit = Number(env.PT_SECONDS || 600);
if (env.PT_OUT) writeFileSync(env.PT_OUT, life(env.PT_STRATEGY || 'practised', Number(env.PT_SEED || 1), limit).map((l) => JSON.stringify(l)).join('\n') + '\n');
else for (const s of Object.keys(BOTS)) {
  const ends = Array.from({ length: 20 }, (_, i) => life(s, i + 1, limit).at(-1)), mid = (k) => ends.map((e) => e[k]).sort((a, b) => a - b), at = (l, q) => l[Math.floor((l.length - 1) * q)];
  const t = mid('t'), sc = mid('score');
  console.log(`${s.padEnd(10)} life ${at(t, 0.5).toFixed(0)} s (from ${t[0].toFixed(0)} to ${t.at(-1).toFixed(0)}), score ${at(sc, 0.5)} (up to ${sc.at(-1)}), ends: ${[...new Set(ends.map((e) => e.cause || e.outcome))].join(', ')}`);
}
