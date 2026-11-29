// A toy game's playthrough driver for TestCraft `playthroughs` (trace v1). The game's own rules and autopilot
// live here, never in GITCRAFT. Three stages; each strategy plays them differently:
//   sprinter  fast everywhere, but the open sea's predators kill it on odd seeds
//   grazer    slow in the reef (a real bottleneck: ~4× the sprinter's time there)
//   wanderer  stops making progress in the reef and never leaves it (a behavioural stall)
// Deterministic: the only randomness is a PRNG seeded from PT_SEED.
import { writeFileSync } from "node:fs";
const strategy = process.env.PT_STRATEGY || "sprinter", seed = Number(process.env.PT_SEED || 1);
const limit = Number(process.env.PT_SECONDS || 3600), out = process.env.PT_OUT;
if (!out) { console.error("PT_OUT is required"); process.exit(2); }
let a = seed >>> 0 || 1;
const rand = () => { a = (a + 0x6d2b79f5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const stages = ["shallows", "reef", "open"];
const pace = { sprinter: [1, 1, 1], grazer: [1.1, 4, 1.2], wanderer: [1, 1, 1] }[strategy] || [1, 1, 1];
const lines = [{ type: "run", game: "toy-sea", strategy, seed, limit_s: limit }];
let t = 0, outcome = "completed", cause;
done: for (let i = 0; i < stages.length; i++) {
  lines.push({ type: "stage", t, stage: stages[i], index: i });
  const need = 200 * pace[i] * (0.9 + 0.2 * rand());
  let p = 0, food = 1;
  while (p < 1) {
    t += 10;
    if (t >= limit) { outcome = "timeout"; break done; }
    const stalled = strategy === "wanderer" && i === 1 && p >= 0.5;   // the bot circles a wall it cannot pass
    if (!stalled) p = Math.min(1, p + 10 / need);
    food = Math.max(0, Math.min(1, food + (stalled ? -0.02 : 0.01) - 0.005));
    lines.push({ type: "gain", t, resource: "food", amount: stalled ? 0 : 3, source: i === 1 ? "grazing" : "hunting" });
    lines.push({ type: "sample", t, progress: Number(p.toFixed(4)), resources: { food: Number(food.toFixed(3)) }, alive: true });
    if (strategy === "sprinter" && i === 2 && seed % 2 === 1 && p > 0.6) { outcome = "died"; cause = "predator"; break done; }
  }
  lines.push({ type: "event", t, kind: "milestone", id: stages[i] });
}
lines.push({ type: "end", t, outcome, ...(cause ? { cause } : {}) });
writeFileSync(out, lines.map((l) => JSON.stringify(l)).join("\n") + "\n");
