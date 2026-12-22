"""THE MERGE GATE: a pull request is merged only when every check on it has passed.

    python3 -m production merge-gate <project folder | owner/repo> <pr> [--merge] [--wait SECONDS] [--method squash|merge|rebase]

Run by the agent from its own shell (it has network; the tool sandbox does not). This is how a project gets a required
pre-merge gate without anyone configuring the repository: no branch protection, ruleset, environment or permission is
needed or asked for. The gate reads GitHub's own record of the pull request's head commit and refuses unless:

  * the pull request is open, not a draft, and has no conflict with its base;
  * GitHub has at least one check on the head commit, none failed, and none is still running;
  * every check that ran on the last pull request merged into the same base is on this one too (so a hardware GPU job,
    or any other slow or separately hosted check, cannot be skipped by merging before it reports). A check this pull
    request deliberately removes is named with --removed, and the result says so.

--merge merges through GitHub's API pinned to the head commit that was checked: if anything is pushed in between, GitHub
refuses the merge. --wait polls until the checks settle (a failure ends the wait at once). Nothing here can be told to
merge a pull request whose checks failed: there is no override for a failed or missing check.

What this is not: a control on other people. Someone with write access can still merge a red pull request in GitHub's
own interface; only repository settings stop that, and those are the owner's choice, never a prerequisite. That case is
caught after the fact: the default branch's own checks fail, and verify-live refuses to record the release.
"""
import json, os, re, shutil, subprocess, time, urllib.error, urllib.request
from . import approvals


def _slug(project):
    if re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", project or "") and not os.path.isdir(project): return project
    return approvals.project_repo(project)


def check(project, number, fetch=None, removed=()):
    """{ok, waiting, why, repository, pr, head, base, title, checks, expected, removed}. `waiting`: nothing has failed, the
    answer is just not in yet (checks running, or GitHub still working out whether it can merge)."""
    fetch = fetch or approvals._fetch
    slug = _slug(project)
    out = {"ok": False, "waiting": False, "why": [], "repository": slug, "pr": int(number), "head": None, "base": None, "removed": sorted(removed or ())}
    if not slug: out["why"].append("the project has no GitHub remote (origin)"); return out
    try:
        pr = fetch(f"/repos/{slug}/pulls/{int(number)}")
        out.update(head=(pr.get("head") or {}).get("sha"), base=(pr.get("base") or {}).get("ref"), title=pr.get("title"))
        hard, soft = [], []
        if pr.get("merged"): hard.append("it is already merged")
        elif pr.get("state") != "open": hard.append(f"it is {pr.get('state')}, not open")
        if pr.get("draft"): hard.append("it is a draft")
        if pr.get("mergeable") is False: hard.append("it conflicts with " + str(out["base"]))
        elif pr.get("mergeable") is None and not hard: soft.append("GitHub has not finished working out whether it can be merged")
        c = approvals.commit_checks(slug, out["head"], fetch)
        out["checks"] = {k: c[k] for k in ("failed", "pending", "passed")}
        if c["failed"]: hard.append("checks failed: " + ", ".join(c["failed"][:10]))
        if c["pending"]: soft.append("checks still running: " + ", ".join(c["pending"][:10]))
        if not c["names"]: soft.append("GitHub has no check on the head commit yet")
        want = _expected(slug, out["base"], int(number), fetch)
        out["expected"] = want
        missing = sorted(set(want["checks"]) - set(c["names"]) - set(removed or ()))
        if missing: soft.append(f"not reported yet: {', '.join(missing)} (ran on #{want['from']}, the last pull request merged into {out['base']})")
        unknown = sorted(set(removed or ()) - set(want["checks"]))
        if unknown: hard.append("--removed names a check the last merged pull request did not have: " + ", ".join(unknown))
    except urllib.error.HTTPError as e:
        out["why"].append(f"GitHub answered {e.code}" + (" (a private repository needs GITHUB_TOKEN)" if e.code in (401, 403, 404) else "")); return out
    except Exception as e:
        out["why"].append(f"GitHub's API could not be reached ({type(e).__name__})"); return out
    out["why"] = hard + soft
    out["waiting"] = bool(soft) and not hard
    out["ok"] = not hard and not soft
    return out


def _expected(slug, base, number, fetch):
    """{from, checks}: the jobs GitHub ran for the last pull request merged into this base (its pull_request workflow runs:
    a job that ran on that commit for another reason, such as a push to its branch, is not something a pull request owes).
    Commit statuses are left out: hosts name them per deployment, and their failure is caught on this pull request's own head."""
    for pr in fetch(f"/repos/{slug}/pulls?state=closed&base={base}&sort=updated&direction=desc&per_page=30") or []:
        if pr.get("merged_at") and pr.get("number") != number:
            names = set()
            for run in fetch(f"/repos/{slug}/actions/runs?head_sha={pr['head']['sha']}&event=pull_request&per_page=100").get("workflow_runs") or []:
                for job in fetch(f"/repos/{slug}/actions/runs/{run['id']}/jobs?per_page=100").get("jobs") or []: names.add(job.get("name"))
            return {"from": pr["number"], "checks": sorted(names)}
    return {"from": None, "checks": []}


def _put(path, body, token=None):
    """A write to GitHub's API with the credentials the session already has: the gh CLI when it is installed, else
    GITHUB_TOKEN / GH_TOKEN. Returns (ok, answer)."""
    if shutil.which("gh"):
        r = subprocess.run(["gh", "api", "-X", "PUT", path.lstrip("/"), "--input", "-"], input=json.dumps(body), capture_output=True, text=True, timeout=60)
        try: ans = json.loads(r.stdout or "{}")
        except ValueError: ans = {"message": (r.stdout or r.stderr)[:300]}
        return r.returncode == 0, ans if r.returncode == 0 else {"message": ans.get("message") or r.stderr[:300]}
    tok = token or os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not tok: return False, {"message": "no GitHub credentials here (no gh CLI, no GITHUB_TOKEN)"}
    req = urllib.request.Request(approvals.API + path, data=json.dumps(body).encode(), method="PUT",
                                 headers={"Accept": "application/vnd.github+json", "Authorization": f"Bearer {tok}", "User-Agent": "gitcraft-merge-gate"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r: return True, json.load(r)
    except urllib.error.HTTPError as e:
        try: return False, json.load(e)
        except ValueError: return False, {"message": f"GitHub answered {e.code}"}


def run(project, number, merge=False, wait=0, method="squash", removed=(), fetch=None, put=None, sleep=time.sleep, every=20):
    """The gate, optionally waiting for the checks and merging. Merges only a pull request that check() accepts, at the
    commit it accepted."""
    t0 = time.time()
    while True:
        g = check(project, number, fetch, removed)
        if g["ok"] or not g["waiting"] or time.time() - t0 >= wait: break
        sleep(every)
    g["waited_s"] = round(time.time() - t0)
    if not g["ok"]:
        g["merged"] = False
        g["next"] = ("the checks have not all reported: run it again, or pass --wait" if g["waiting"] else "fix what failed and push; the gate has no override") 
        return g
    if not merge:
        g["merged"] = False; g["next"] = "every check passed: run it again with --merge"; return g
    ok, ans = (put or _put)(f"/repos/{g['repository']}/pulls/{g['pr']}/merge", {"merge_method": method, "sha": g["head"]})
    g["merged"] = bool(ok and ans.get("merged", True))
    if g["merged"]: g["merge_commit"] = ans.get("sha"); g["next"] = "merged at the commit that was checked"
    else: g["ok"] = False; g["why"] = ["GitHub refused the merge: " + str(ans.get("message"))]; g["next"] = "nothing was merged"
    return g
