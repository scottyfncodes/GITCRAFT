#!/usr/bin/env python3
"""The merge gate (production/mergegate.py): a pull request merges only when every check on it has passed, with no
repository setting behind it. GitHub is a local fixture; nothing here contacts it or merges anything.

    python3 tests/test_merge_gate.py"""
import base64, os, re, sys, time, urllib.error
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
sys.path.insert(0, REPO)
from production import mergegate
results = []


def check(label, cond, detail=""):
    results.append((label, bool(cond)))
    print(("PASS " if cond else "FAIL ") + label + (f"  [{str(detail)[:500]}]" if detail and not cond else ""), flush=True)


SLUG, HEAD, PREV = "owner/game", "a" * 40, "b" * 40
CR = lambda name, status="completed", conclusion="success", id=1, suite=1: {"id": id, "name": name, "status": status, "conclusion": conclusion, "app": {"slug": "github-actions"}, "check_suite": {"id": suite}}
GREEN = [CR("test"), CR("test (hardware GPU)", id=2), CR("test (live site)", conclusion="skipped", id=3)]


class GitHub:
    """One open pull request (#7) on main; #6 was the last one merged, and ran test, the GPU job and the live-site job."""
    def __init__(self, runs=None, statuses=None, pr=None, fail=None, previous=("test", "test (hardware GPU)", "test (live site)"),
                 build=None, started=(1,), age=3600, ran=None, flows=()):
        # build: the text of a second workflow, build.yml, which ran on #6 (None: there is none; "" : this pull request deletes it)
        # ran: the check runs of #6's commit; flows: more workflow runs on this pull request's commit
        self.build, self.started, self.age, self.ran, self.flows = build, started, age, GREEN if ran is None else ran, list(flows)
        self.runs = GREEN if runs is None else runs
        self.statuses = [{"context": "Vercel", "state": "success"}] if statuses is None else statuses
        self.pr = {"number": 7, "state": "open", "draft": False, "merged": False, "mergeable": True, "title": "Fix", "head": {"sha": HEAD}, "base": {"ref": "main"}, **(pr or {})}
        self.fail, self.previous, self.merges = fail, previous, []

    def fetch(self, path, token=None):
        if self.fail == "network": raise OSError("no route")
        self.pr["updated_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - self.age))
        if self.fail == "404": raise urllib.error.HTTPError(path, 404, "Not Found", {}, None)
        if path == f"/repos/{SLUG}/pulls/7": return self.pr
        if path.startswith(f"/repos/{SLUG}/pulls?state=closed"):
            return [{"number": 7, "merged_at": None, "head": {"sha": HEAD}}, {"number": 5, "merged_at": None, "head": {"sha": "c" * 40}},
                    {"number": 6, "merged_at": "2026-01-01T00:00:00Z", "head": {"sha": PREV}}] if self.previous is not None else []
        if path.startswith(f"/repos/{SLUG}/commits/{HEAD}/check-runs"): return {"check_runs": self.runs if path.endswith("page=1") else []}
        if path.startswith(f"/repos/{SLUG}/commits/{PREV}/check-runs"): return {"check_runs": self.ran if path.endswith("page=1") else []}
        if path == f"/repos/{SLUG}/commits/{PREV}/status": return {"statuses": []}
        if path == f"/repos/{SLUG}/commits/{HEAD}/status": return {"statuses": self.statuses}
        if path.startswith(f"/repos/{SLUG}/actions/runs?head_sha={PREV}&event=pull_request"): 
            return {"workflow_runs": [{"id": 70, "workflow_id": 1, "path": ".github/workflows/tests.yml"}]
                    + ([{"id": 71, "workflow_id": 2, "path": ".github/workflows/build.yml"}] if self.build is not None else [])}
        if path.startswith(f"/repos/{SLUG}/actions/runs/71/jobs"): return {"jobs": [{"name": "photocraft"}, {"name": "release gate"}]}
        if path.startswith(f"/repos/{SLUG}/actions/runs?head_sha={HEAD}&per_page"): return {"workflow_runs": [{"id": 80 + w, "workflow_id": w, "name": f"w{w}", "status": "completed"} for w in self.started] + self.flows}
        if path.startswith(f"/repos/{SLUG}/actions/runs?head_sha={PREV}&per_page"): return {"workflow_runs": []}
        text = {"tests": "on: [push, pull_request]\njobs: {}\n", "build": self.build}.get(path.split("/")[-1].split(".yml?ref=" + HEAD)[0])
        if text: return {"content": base64.encodebytes(text.encode()).decode()}
        if path.startswith(f"/repos/{SLUG}/actions/runs/70/jobs"): return {"jobs": [{"name": n} for n in self.previous]}
        raise urllib.error.HTTPError(path, 404, "Not Found", {}, None)

    def put(self, path, body):
        self.merges.append((path, body)); return True, {"merged": True, "sha": "d" * 40}


def gate(merge=True, wait=0, removed=(), **kw):
    gh = GitHub(**kw)
    return mergegate.run(SLUG, 7, merge=merge, wait=wait, removed=removed, fetch=gh.fetch, put=gh.put, sleep=lambda s: None), gh


g, gh = gate()
check("green: every check passed, so it merges, pinned to the commit that was checked",
      g["ok"] and g["merged"] and gh.merges == [(f"/repos/{SLUG}/pulls/7/merge", {"merge_method": "squash", "sha": HEAD})], (g, gh.merges))
g, gh = gate(merge=False)
check("green without --merge: reported ready, nothing merged", g["ok"] and not g["merged"] and not gh.merges, g)

refused = {
    "a failed test": dict(runs=[CR("test", conclusion="failure"), GREEN[1], GREEN[2]]),
    "a failed hardware GPU job": dict(runs=[GREEN[0], CR("test (hardware GPU)", conclusion="failure", id=2), GREEN[2]]),
    "a cancelled check": dict(runs=[GREEN[0], CR("test (hardware GPU)", conclusion="cancelled", id=2), GREEN[2]]),
    "a timed-out check": dict(runs=[CR("test", conclusion="timed_out"), GREEN[1], GREEN[2]]),
    "a check still running": dict(runs=[GREEN[0], CR("test (hardware GPU)", status="in_progress", conclusion=None, id=2), GREEN[2]]),
    "a queued check": dict(runs=[GREEN[0], CR("test (hardware GPU)", status="queued", conclusion=None, id=2), GREEN[2]]),
    "the hardware GPU job not reported at all": dict(runs=[GREEN[0], GREEN[2]]),
    "no checks yet (just pushed)": dict(runs=[], statuses=[]),
    "a failed deployment status": dict(statuses=[{"context": "Vercel", "state": "failure"}]),
    "a pending deployment status": dict(statuses=[{"context": "Vercel", "state": "pending"}]),
    "a draft": dict(pr={"draft": True}), "a closed pull request": dict(pr={"state": "closed"}), "an already merged one": dict(pr={"merged": True, "state": "closed"}),
    "a conflict with main": dict(pr={"mergeable": False}), "mergeability not known yet": dict(pr={"mergeable": None}),
    "GitHub unreachable": dict(fail="network"), "a repository GitHub will not show": dict(fail="404"),
}
out = {k: gate(**kw) for k, kw in refused.items()}
check("refused, and nothing merged: " + ", ".join(refused), all(not g["ok"] and not g["merged"] and not gh.merges and g["why"] for g, gh in out.values()),
      {k: g for k, (g, gh) in out.items() if g["ok"] or gh.merges})
waits = ["a check still running", "a queued check", "the hardware GPU job not reported at all", "no checks yet (just pushed)", "a pending deployment status", "mergeability not known yet"]
check("only an answer that is not in yet is worth waiting for; a failure, a conflict or a draft is final",
      all(out[k][0]["waiting"] for k in waits) and not any(out[k][0]["waiting"] for k in refused if k not in waits), {k: out[k][0]["waiting"] for k in refused})
check("the reason names the check", "test (hardware GPU)" in " ".join(out["a failed hardware GPU job"][0]["why"])
      and "test (hardware GPU)" in " ".join(out["the hardware GPU job not reported at all"][0]["why"]), out["the hardware GPU job not reported at all"][0]["why"])

rerun, gh = gate(runs=[CR("test", conclusion="failure", id=1), CR("test", id=9), GREEN[1], GREEN[2]])
check("a check that was run again is judged by its latest run", rerun["ok"] and rerun["merged"], rerun)

# SNOW PATROL #68: the push's long jobs were still running while the pull request's copies of them, skipped, had newer ids
twin = [GREEN[0], GREEN[1], CR("play", status="in_progress", conclusion=None, id=5, suite=1), CR("play", conclusion="skipped", id=9, suite=2)]
g, gh = gate(runs=twin, previous=("test",))
check("a skipped job in one workflow run never hides the same job still running in another", not g["ok"] and g["waiting"] and not gh.merges and "play" in " ".join(g["why"]), g)
g, gh = gate(runs=[GREEN[0], GREEN[1], CR("play", conclusion="failure", id=5, suite=1), CR("play", conclusion="skipped", id=9, suite=2)], previous=("test",))
check("nor the same job failed in another", not g["ok"] and not g["waiting"] and not gh.merges, g)

# SNOW PATROL #79: the push's run was still queued with no jobs listed, so all GitHub showed of play was the pull request's
# skipped copy, and the gate merged on it 48 seconds after the push
OWED = ("test", "test (hardware GPU)", "play")
SIX = [*GREEN[:2], CR("play", id=5, suite=1), CR("play", conclusion="skipped", id=9, suite=2)]      # #6: it ran on the push
SEEN = [*GREEN[:2], CR("play", conclusion="skipped", id=19, suite=12)]                              # #7: only the skipped copy
QUEUED = {"id": 99, "workflow_id": 3, "name": "qa", "status": "pending", "check_suite_id": 11}
g, gh = gate(runs=SEEN, previous=OWED, ran=SIX, flows=[QUEUED])
check("a workflow run that is queued and has no jobs yet is waited for, not hidden by its skipped copy",
      not g["ok"] and g["waiting"] and not gh.merges and "qa" in " ".join(g["checks"]["pending"]), g)
g, gh = gate(runs=SEEN, previous=OWED, ran=SIX)
check("before GitHub lists that run at all: a check that ran on the last merged pull request and is only skipped here has not passed",
      not g["ok"] and g["waiting"] and not gh.merges and "only skipped here, not passed: play" in " ".join(g["why"]) and g["checks"]["passed"] == 3, g)
g, gh = gate(runs=SEEN, previous=None, flows=[QUEUED])
check("the queued run is waited for in a repository's first pull request too", not g["ok"] and g["waiting"] and not gh.merges, g)
g, gh = gate(runs=[*SEEN, CR("play", id=15, suite=11)], previous=OWED, ran=SIX)
check("once it has really passed in one run, its skipped copy in the other does not matter: green merges", g["ok"] and g["merged"], g)
g, gh = gate(runs=[*SEEN, CR("play", conclusion="failure", id=15, suite=11)], previous=OWED, ran=SIX)
check("and when it failed there, the refusal is final", not g["ok"] and not g["waiting"] and not gh.merges, g)
gh = GitHub(runs=SEEN, previous=OWED, ran=SIX, flows=[QUEUED]); polls = []
def goes_on(s):   # the queued run starts, then passes
    polls.append(s); done = len(polls) > 1
    gh.flows = [{**QUEUED, "status": "completed" if done else "in_progress"}]
    gh.runs = SEEN + [CR("play", id=15, suite=11, **({} if done else {"status": "in_progress", "conclusion": None}))]
g = mergegate.run(SLUG, 7, merge=True, wait=600, fetch=gh.fetch, put=gh.put, sleep=goes_on)
check("--wait: queued, then running, then passed: it merges by itself, and only then", g["merged"] and len(polls) == 2 and len(gh.merges) == 1, (g, polls))
gh = GitHub(runs=[*GREEN[:2], CR("play", status="in_progress", conclusion=None, id=15, suite=11)], flows=[{**QUEUED, "status": "in_progress"}])
g = mergegate.check(SLUG, 7, gh.fetch)
check("a run whose jobs are listed is named by them, once", g["checks"]["pending"] == ["play"], g["checks"])
g, gh = gate()
check("a check skipped on the last merged pull request too does not block, and is not counted as passed",
      g["merged"] and g["checks"]["passed"] == 3 and g["checks"]["skipped"] == ["test (live site)"], g)

# waiting: the checks finish while the gate polls
gh = GitHub(runs=[GREEN[0], CR("test (hardware GPU)", status="in_progress", conclusion=None, id=2), GREEN[2]])
polls = []
def finish(s): polls.append(s); gh.runs = GREEN
g = mergegate.run(SLUG, 7, merge=True, wait=600, fetch=gh.fetch, put=gh.put, sleep=finish)
check("--wait: it polls while a check runs and merges when it passes", g["merged"] and len(polls) == 1 and len(gh.merges) == 1, (g, polls))
gh = GitHub(runs=[GREEN[0], CR("test (hardware GPU)", status="in_progress", conclusion=None, id=2), GREEN[2]])
def breaks(s): gh.runs = [GREEN[0], CR("test (hardware GPU)", conclusion="failure", id=2), GREEN[2]]
g = mergegate.run(SLUG, 7, merge=True, wait=600, fetch=gh.fetch, put=gh.put, sleep=breaks)
check("--wait: a check that fails while it waits ends the wait, and nothing merges", not g["ok"] and not g["waiting"] and not gh.merges, g)

# a pull request that removes a check on purpose
g, gh = gate(runs=[GREEN[0], GREEN[2]], removed=["test (hardware GPU)"])
check("--removed: a check the pull request deliberately removes is not waited for, and the result records it", g["merged"] and g["removed"] == ["test (hardware GPU)"], g)
g, gh = gate(removed=["lint"])
check("--removed cannot name a check that was never there", not g["ok"] and not gh.merges, g)
g, gh = gate(runs=[CR("test", conclusion="failure"), GREEN[1], GREEN[2]], removed=["test"])
check("--removed is not an override: a check that ran and failed still refuses", not g["ok"] and not gh.merges, g)
g, gh = gate(previous=None, runs=[CR("test")])
check("a repository's first pull request has nothing to compare with: its own checks decide", g["merged"], g)

# GITCRAFT #109: the last merged pull request triggered a path-filtered workflow that this one does not
PATHS = 'on:\n  push:\n    branches: [main]\n  pull_request:   # never publishes\n    # what it builds\n    paths: ["scripts/**"]\npermissions: {}\njobs: {}\n'
OPEN = 'on:\n  push:\n    paths: ["scripts/**"]\n  pull_request:\n    branches: [main]\n  workflow_dispatch:\njobs: {}\n'
TYPES = "on:\n  pull_request:\n    types: [labeled]\njobs: {}\n"
g, gh = gate(build=PATHS)
check("a workflow whose path filter leaves this pull request out is not waited for, and is listed",
      g["merged"] and g["expected"]["not_triggered"] == ["photocraft", "release gate"] and "photocraft" not in g["expected"]["checks"], g)
check("nor one that runs only on a label, nor one this pull request deletes or stops running on pull requests",
      all(gate(build=b)[0]["merged"] for b in (TYPES, "", "on:\n  workflow_dispatch:\njobs: {}\n")))
g, gh = gate(build=PATHS, age=5)
check("just pushed: GitHub may still be starting it, so the gate waits", not g["ok"] and g["waiting"] and not gh.merges and "photocraft" in " ".join(g["why"]), g)
g, gh = gate(build=PATHS, started=(1, 2), runs=GREEN + [CR("photocraft", id=4)])
check("once it has started here, every job it ran before is required", not g["ok"] and g["waiting"] and not gh.merges and "release gate" in " ".join(g["why"]), g)
g, gh = gate(build=PATHS, started=(1, 2), runs=GREEN + [CR("photocraft", conclusion="failure", id=4)])
check("and one that fails here refuses for good", not g["ok"] and not g["waiting"] and not gh.merges, g)
g, gh = gate(build=OPEN)
check("a workflow with no filter on pull requests always applies: its absence still blocks", not g["ok"] and not gh.merges and "photocraft" in " ".join(g["why"]), g)
g, gh = gate(runs=[], started=())
check("so does every check of a [skip ci] commit, even beside a green deployment", not g["ok"] and not gh.merges and "test" in g["expected"]["checks"], g)
g, gh = gate(build="", removed=["photocraft"])
check("--removed may still name a check whose workflow is gone", g["merged"], g)

# GitHub has the last word on the pinned commit
gh = GitHub(); moved = lambda path, body: (False, {"message": "Head branch was modified. Review and try the merge again."})
g = mergegate.run(SLUG, 7, merge=True, fetch=gh.fetch, put=moved, sleep=lambda s: None)
check("a push between the check and the merge: GitHub refuses the pinned merge, and the gate reports nothing merged", not g["ok"] and not g["merged"] and "modified" in g["why"][0], g)
import inspect
src = inspect.getsource(mergegate)
check("the gate asks for no repository setting and has no override for a failed check", "--force" not in src and "branch protection" in mergegate.__doc__)
g = mergegate.run(os.path.join(HERE, "no-such-project"), 7, fetch=GitHub().fetch, put=GitHub().put)
check("a project with no GitHub remote is refused", not g["ok"] and not g.get("merged"), g)

guide = {f: open(os.path.join(REPO, f)).read() for f in ("global/CLAUDE.md", "global/skills/produce/SKILL.md")}
check("the agent's instructions say to merge only through the gate, and never to make repository settings a prerequisite",
      all("merge-gate" in t and "branch protection" in t and "never" in t.lower() for t in guide.values()))

import glob
every = {f: open(f).read() for f in [os.path.join(REPO, "global", "CLAUDE.md")] + glob.glob(os.path.join(REPO, "global", "skills", "*", "SKILL.md"))}
stale = [os.path.relpath(f, REPO) for f, t in every.items() if re.search(r"(do not|don't|never|no) merge[s]?\b[^.\n]*without (the person|permission)|no merges", t, re.I)]
check("no instruction still tells the agent to wait for permission before a routine merge (the gate is the permission)", not stale, stale)
check("the instructions say routine work needs no check-in and that the agent adds no gate of its own",
      "no check-in" in every[os.path.join(REPO, "global", "CLAUDE.md")] and "Add no gate or approval" in every[os.path.join(REPO, "global", "CLAUDE.md")])

bad = [l for l, ok in results if not ok]
print(f"\n{len(results) - len(bad)}/{len(results)} checks passed" + (f"; FAILED: {bad}" if bad else ""))
sys.exit(1 if bad else 0)
