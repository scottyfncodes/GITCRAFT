// The Kite Line fixture's driver: gusts come faster and faster, and each player reads them with its own reaction time.
import { writeFileSync } from 'node:fs';
const { PT_STRATEGY: who = 'practised', PT_SEED = '1', PT_SECONDS = '600', PT_OUT } = process.env, slow = { idle: 9, new: 0.6, practised: 0.25 }[who];
let r = Number(PT_SEED); const rnd = () => (r = (r * 48271) % 2147483647) / 2147483647;
const out = [{ type: 'run', game: 'Kite Line', strategy: who, seed: Number(PT_SEED), limit_s: Number(PT_SECONDS) }, { type: 'stage', t: 0, stage: 'breeze', index: 0 }];
let t = 0, gusts = 0;
for (;;) { t += Math.max(0.4, 2.5 - gusts * 0.05); const read = slow * (0.6 + rnd() * 0.8); if (read > Math.max(0.3, 1.6 - gusts * 0.03)) break; gusts += 1; out.push({ type: 'event', t: Number(t.toFixed(2)), kind: 'ribbon' }); }
out.push({ type: 'end', t: Number(t.toFixed(2)), outcome: 'died', cause: 'a gust', score: gusts });
writeFileSync(PT_OUT, out.map((l) => JSON.stringify(l)).join('\n') + '\n');
