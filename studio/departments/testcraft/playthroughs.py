"""Playthrough traces (v1): what automated lives of a game did, stage by stage, and what that says about pacing.

A game's own driver (its autopilot, its rules, its strategies) writes one JSONL trace per life; this module only
reads traces. Times are simulated seconds. Records:

  {"type": "run",    "game": str, "strategy": str, "seed": int, "limit_s"?: number}       first line
  {"type": "stage",  "t": s, "stage": str, "index"?: number}                              a stage (era, level...) begins
  {"type": "sample", "t": s, "progress"?: 0..1, "resources"?: {name: number}, "alive"?: bool}
  {"type": "gain",   "t": s, "resource": str, "amount": number, "source"?: str}          a resource came in (batched is fine)
  {"type": "event",  "t": s, "kind": str, "id"?: str}                                      purchases, milestones, revives...
  {"type": "end",    "t": s, "outcome": "died" | "completed" | "timeout", "cause"?: str, "score"?: number}  last line

Unknown record types and fields are ignored. Nothing here judges whether a game is good: it describes what the
autopilot lives did, and flags only against thresholds the game itself supplies.
"""
import json, math
from collections import defaultdict

OUTCOMES = ("died", "completed", "timeout")


def read_trace(path):
    """(records, problems). A trace is valid when it starts with `run`, ends with `end` and its time never goes back."""
    recs, problems = [], []
    with open(path, encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            line = line.strip()
            if not line: continue
            try: recs.append(json.loads(line))
            except ValueError: problems.append(f"line {n}: not JSON")
    if not recs or recs[0].get("type") != "run": problems.append("does not start with a `run` record")
    if not recs or recs[-1].get("type") != "end": problems.append("does not end with an `end` record (the driver stopped early?)")
    elif recs[-1].get("outcome") not in OUTCOMES: problems.append(f"`end` outcome must be one of {OUTCOMES}")
    last = -math.inf
    for r in recs[1:]:
        t = r.get("t")
        if not isinstance(t, (int, float)): problems.append(f"{r.get('type')} record without a time `t`"); break
        if t < last - 1e-9: problems.append(f"time goes back at t={t}"); break
        last = t
    return recs, problems


def analyse_run(recs, stall_s=300.0, low=None):
    """One life, stage by stage: duration, completion, resource gains by source, low-resource time, stalls."""
    run, end = recs[0], recs[-1]
    stages, cur = [], None
    for r in recs[1:]:
        ty = r.get("type")
        if ty == "stage":
            if cur: cur["leave"] = r["t"]; cur["completed"] = True
            cur = {"stage": str(r["stage"]), "index": r.get("index"), "enter": r["t"], "leave": None, "completed": False,
                   "gains": defaultdict(lambda: defaultdict(float)), "low_s": defaultdict(float), "stalls": [], "events": defaultdict(int),
                   "_best": -1.0, "_since": r["t"], "_last": None}
            stages.append(cur)
        elif cur is None:
            continue
        elif ty == "gain":
            cur["gains"][str(r.get("resource"))][str(r.get("source") or "other")] += float(r.get("amount") or 0)
        elif ty == "event":
            cur["events"][str(r.get("kind"))] += 1
        elif ty == "sample":
            t = r["t"]
            if cur["_last"] is not None and low:
                dt = t - cur["_last"]
                for name, level in low.items():
                    v = (r.get("resources") or {}).get(name)
                    if isinstance(v, (int, float)) and v < level: cur["low_s"][name] += dt
            cur["_last"] = t
            p = r.get("progress")
            alive = r.get("alive", True)
            if isinstance(p, (int, float)):
                if p > cur["_best"] + 1e-6:
                    if alive and t - cur["_since"] >= stall_s: cur["stalls"].append([round(cur["_since"], 1), round(t, 1)])
                    cur["_best"], cur["_since"] = p, t
    t_end = end.get("t", 0)
    if cur:
        cur["leave"] = t_end
        if end.get("outcome") == "completed": cur["completed"] = True
        # a life that ends (or dies) after a long stretch without progress was stalled for that stretch too
        if t_end - cur["_since"] >= stall_s and cur["_best"] >= 0: cur["stalls"].append([round(cur["_since"], 1), round(t_end, 1)])
    for s in stages:
        for k in ("_best", "_since", "_last"): s.pop(k, None)
        s["duration"] = round((s["leave"] or t_end) - s["enter"], 2)
        s["gains"] = {k: dict(v) for k, v in s["gains"].items()}; s["low_s"] = dict(s["low_s"]); s["events"] = dict(s["events"])
    return {"game": run.get("game"), "strategy": str(run.get("strategy")), "seed": run.get("seed"), "time": t_end,
            "outcome": end.get("outcome"), "cause": end.get("cause"), "score": end.get("score") if isinstance(end.get("score"), (int, float)) else None, "final_stage": stages[-1]["stage"] if stages else None, "stages": stages}


def _q(xs, p):
    xs = sorted(xs)
    if not xs: return None
    k = (len(xs) - 1) * p; f = math.floor(k); c = min(len(xs) - 1, f + 1)
    return round(xs[f] + (xs[c] - xs[f]) * (k - f), 2)


def summarise(runs, outlier_k=3.0):
    """Across lives: per strategy and stage, how far they get, how long it takes, what feeds them, what kills them;
    where strategies diverge most; and which lives sat in a stage far longer than is usual for it."""
    order, seen = [], set()
    for r in runs:
        for s in r["stages"]:
            if s["stage"] not in seen: seen.add(s["stage"]); order.append((s.get("index") if s.get("index") is not None else len(order), s["stage"]))
    stages = [s for _, s in sorted(order, key=lambda x: (x[0], x[1]))]
    by = defaultdict(list)
    for r in runs: by[r["strategy"]].append(r)
    strategies = {}
    for st, rs in sorted(by.items()):
        table = {}
        for name in stages:
            visits = [(r, s) for r in rs for s in r["stages"] if s["stage"] == name]
            if not visits: continue
            done = [s for _, s in visits if s["completed"]]
            secs = sum(s["duration"] for _, s in visits) or 1e-9
            gains = defaultdict(lambda: defaultdict(float))
            for _, s in visits:
                for res, src in s["gains"].items():
                    for k, v in src.items(): gains[res][k] += v
            economy = {}
            for res, src in gains.items():
                tot = sum(src.values())
                economy[res] = {"per_min": round(tot / secs * 60, 2), "sources": {k: round(v / tot, 3) for k, v in sorted(src.items(), key=lambda x: -x[1])} if tot else {}}
            low = defaultdict(float)
            for _, s in visits:
                for k, v in s["low_s"].items(): low[k] += v
            table[name] = {"reached": len(visits), "of": len(rs), "completed": len(done),
                           "reached_at_s": {"median": _q([s["enter"] for _, s in visits], 0.5), "p90": _q([s["enter"] for _, s in visits], 0.9)},
                           "duration_s": {"median": _q([s["duration"] for s in done], 0.5), "p90": _q([s["duration"] for s in done], 0.9)} if done else None,
                           "economy": economy, "low_resource_share": {k: round(v / secs, 3) for k, v in low.items()},
                           "stall_s": round(sum(b - a for _, s in visits for a, b in s["stalls"]), 1),
                           "deaths": sum(1 for r, s in visits if r["outcome"] == "died" and r["final_stage"] == name and s is r["stages"][-1])}
        deaths = defaultdict(lambda: defaultdict(int))
        for r in rs:
            if r["outcome"] == "died": deaths[r["final_stage"]][r["cause"] or "unknown"] += 1
        lives, scores = [r["time"] for r in rs], [r["score"] for r in rs if r["score"] is not None]
        strategies[st] = {"runs": len(rs), "life_s": {"shortest": _q(lives, 0), "median": _q(lives, 0.5), "longest": _q(lives, 1)},
                          "score": {"median": _q(scores, 0.5), "best": _q(scores, 1)} if scores else None, "outcomes": {o: sum(1 for r in rs if r["outcome"] == o) for o in OUTCOMES},
                          "final_stages": [r["final_stage"] for r in rs], "stages": table,
                          "deaths": {k: dict(v) for k, v in deaths.items()}}
    # bottlenecks: per stage, completion and how differently long it takes each strategy (only lives that finished it)
    bottlenecks = []
    for name in stages:
        med = {st: d["stages"][name]["duration_s"]["median"] for st, d in strategies.items() if name in d["stages"] and d["stages"][name]["duration_s"]}
        reached = sum(d["stages"].get(name, {}).get("reached", 0) for d in strategies.values())
        completed = sum(d["stages"].get(name, {}).get("completed", 0) for d in strategies.values())
        if not reached: continue
        fast = min(med.values()) if med else None
        bottlenecks.append({"stage": name, "reached": reached, "completed": completed, "completion_rate": round(completed / reached, 3),
                            "median_s_by_strategy": med, "spread": round(max(med.values()) / fast, 2) if med and fast else None,
                            "deaths": sum(d["stages"].get(name, {}).get("deaths", 0) for d in strategies.values())})
    # behavioural stalls: lives that sat in a stage far longer than that stage usually takes
    stuck = []
    for name in stages:
        ds = [s["duration"] for r in runs for s in r["stages"] if s["stage"] == name and s["completed"]]
        typical = _q(ds, 0.5)
        if not typical: continue
        for r in runs:
            for s in r["stages"]:
                if s["stage"] == name and s["duration"] > outlier_k * typical and not s["completed"]:
                    stuck.append({"strategy": r["strategy"], "seed": r["seed"], "stage": name, "seconds": s["duration"], "typical_s": typical, "outcome": r["outcome"]})
    stalls = [{"strategy": r["strategy"], "seed": r["seed"], "stage": s["stage"], "windows": s["stalls"]} for r in runs for s in r["stages"] if s["stalls"]]
    return {"stages": stages, "strategies": strategies, "bottlenecks": bottlenecks, "stuck": stuck, "stalls": stalls}


def threshold_checks(summary, th):
    """Checks only against thresholds the game supplies (none by default): balance is the game's call."""
    checks = []
    if not th: return checks
    for b in summary["bottlenecks"]:
        lim = th.get("max_stage_median_s")
        lim = lim.get(b["stage"]) if isinstance(lim, dict) else lim
        if lim:
            worst = max(b["median_s_by_strategy"].values()) if b["median_s_by_strategy"] else None
            checks.append({"name": f"stage {b['stage']}: slowest strategy's median ≤ {lim} s", "ok": worst is None or worst <= lim, "detail": b["median_s_by_strategy"]})
        if th.get("min_completion_rate") is not None and b["reached"]:
            checks.append({"name": f"stage {b['stage']}: ≥ {th['min_completion_rate']:.0%} of lives that reach it complete it", "ok": b["completion_rate"] >= th["min_completion_rate"],
                           "detail": {"reached": b["reached"], "completed": b["completed"]}})
        if th.get("max_strategy_spread") and b["spread"] is not None:
            checks.append({"name": f"stage {b['stage']}: slowest/fastest strategy ≤ {th['max_strategy_spread']}×", "ok": b["spread"] <= th["max_strategy_spread"], "detail": b["median_s_by_strategy"]})
    S = summary["strategies"]
    for st, band in (th.get("life_s") or {}).items():   # how long a life lasts for this kind of player (median, simulated seconds)
        got = S.get(st, {}).get("life_s", {}).get("median")
        checks.append({"name": f"a {st} player's life lasts {band[0]}–{band[1]} s (median)", "ok": got is not None and band[0] <= got <= band[1], "detail": S.get(st, {}).get("life_s") or "not played"})
    if th.get("min_skill_ratio"):   # practice must pay: the practised player lasts longer, scores more, or finishes more often than the new one
        n, p = S.get("new"), S.get("practised")
        ratio = lambda a, b: round(b / a, 2) if a and b else None
        got = {"life": ratio(n["life_s"]["median"], p["life_s"]["median"]), "score": ratio((n["score"] or {}).get("median"), (p["score"] or {}).get("median")),
               "finished": [n["outcomes"]["completed"], p["outcomes"]["completed"]]} if n and p else None
        checks.append({"name": f"practice pays: a practised player does ≥ {th['min_skill_ratio']}× as well as a new one", "detail": got or "needs the strategies `new` and `practised`",
                       "ok": bool(got) and (max(got["life"] or 0, got["score"] or 0) >= th["min_skill_ratio"] or got["finished"][1] > got["finished"][0] * th["min_skill_ratio"])})
    if th.get("max_stuck_lives") is not None:
        checks.append({"name": f"at most {th['max_stuck_lives']} lives stuck in a stage", "ok": len(summary["stuck"]) <= th["max_stuck_lives"], "detail": summary["stuck"][:10]})
    return checks
