"""Approvals the acting agent cannot grant itself: infrastructure, and any deployment that is not routine.

Every other approval (the app icon, the style and design picks, replacing assets, an escalated re-run) is a person's
choice relayed through production_approve. Creating infrastructure (a database, hosting) and deploying to production
change live systems with the session's credentials, so the session must not be able to say yes on the person's behalf.

A ROUTINE RELEASE needs no approval at all, a person's or the agent's (routine(), below). It is a release that the
project's own pipeline deploys when a pull request merges, in a production whose blueprint says deployments are
automatic (deploy.approval: "automatic", a decision the person approves with the blueprint), that sets up no
infrastructure and changes no deployment setting, secret or database schema. Nothing is approved in its place: the
person's gate is replaced by measurements, and a release that fails one is not deployed-and-verified:

  * every release gate passed (release.deploy depends on release.report, as before);
  * verify-live (production/live.py) proves from GitHub's API that the released commit is on the repository's default
    branch and that every check GitHub ran on it passed, and from the live URL that it serves this exact build;
  * the engine accepts the deployment only with that record (engine.submit).

Anything else is CONSEQUENTIAL and keeps the person's gate:

  * production_approve, engine.approve and the blueprint's `authorisations` are refused (fail closed);
  * the only way through is approve_external(): a GitHub Actions run of the project's `gitcraft-approval.yml` workflow
    (production/kit/release/gitcraft-approval.yml) whose job uses a GitHub environment with REQUIRED REVIEWERS, which a
    person approved in GitHub (web or mobile). verify() checks that through GitHub's REST API: the run is that workflow
    in this project's repository, names this production and task, finished successfully, the environment requires
    reviewers, and a GitHub *user* (not an app or bot) approved this run for that environment;
  * anything it cannot verify (no network, a private repository without a token, a run that was not approved) is a
    refusal, never an approval.

What GitHub enforces is the independent part: the agent can start the workflow but cannot approve its own run, as long
as its GitHub credentials cannot review deployments (check the Claude GitHub App's permissions) and administrators may
not bypass the environment's protection (docs/security.md, "Approvals"). For a routine release the independent part
is the repository itself: who may merge to the branch that deploys, and the checks that branch requires. GITCRAFT's
own records are not a security boundary against code with shell access; they make sure GITCRAFT never treats the
agent's word as the approval, and never records an approval nobody gave.
"""
import json, os, re, subprocess, urllib.error, urllib.request

EXTERNAL = {"deploy": "production", "infrastructure": "infrastructure"}   # approval kind -> required GitHub environment
WORKFLOW = ".github/workflows/gitcraft-approval.yml"
TEMPLATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "kit", "release", "gitcraft-approval.yml")
API = "https://api.github.com"
RUN_URL = re.compile(r"^https://github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)/actions/runs/(\d+)(?:/attempts/\d+)?/?$")


class NotApproved(PermissionError):
    pass


def kind(task):
    return ((task or {}).get("work_order") or {}).get("approval")


def external(task):
    return kind(task) in EXTERNAL


def policy(spec):
    """"automatic" or "person". A blueprint that does not say (every record made before the policy existed) keeps the
    person's gate: what a person approved is never widened for them."""
    return "automatic" if ((spec or {}).get("deploy") or {}).get("approval") == "automatic" else "person"


def routine(prod, task, changes=None):
    """(True, []) when this deployment may go ahead on measurements alone; (False, [why a person decides]) otherwise.
    `changes` is maturity.consequential() for the project against its Discovery baseline (None: not measured)."""
    if kind(task) != "deploy": return False, [f"{kind(task)} always needs a person"]
    spec = prod.get("spec") or {}
    why = []
    if policy(spec) != "automatic": why.append("the approved blueprint keeps deployments for a person (deploy.approval is not \"automatic\")")
    target = (spec.get("deploy") or {}).get("target")
    if target != "existing":
        why.append(f"the deployment target ({target or 'none'}) is not the project's own pipeline: hosting is set up or deployed to with the session's credentials")
    infra = sorted(i for i, t in (prod.get("tasks") or {}).items() if kind(t) == "infrastructure")
    if infra: why.append("this production sets up infrastructure (" + ", ".join(infra) + ")")
    if (spec.get("backend") or {}).get("provider") not in (None, "local"): why.append("the release has a hosted backend (its data and schema change with it)")
    if (spec.get("engineering") or {}).get("profile") == "sensitive": why.append("the engineering standard is 'sensitive'")
    if changes is None: why.append("no Discovery baseline to compare the project against, so what the release changes was not measured")
    else: why += changes
    return not why, why


def title(pid, task_id):
    """The run name the workflow gives itself (run-name), which verify() requires: ties the run to one decision."""
    return f"GITCRAFT approval: {pid} {task_id}"


def how(prod, task, why=None):
    env = EXTERNAL[kind(task)]
    because = (" This is not a routine release: " + "; ".join(why) + ".") if why else ""
    return (f"{kind(task)} needs a person's approval in GitHub; the agent cannot grant it.{because} 1) Once per repository: add {WORKFLOW} "
            f"(copy {os.path.relpath(TEMPLATE, os.path.dirname(os.path.dirname(TEMPLATE)))}) and create the GitHub environment '{env}' with "
            f"Required reviewers (the person) and administrators NOT allowed to bypass. 2) Run the workflow with production={prod['id']} "
            f"task={task['id']} environment={env}. 3) The person approves the run in GitHub. 4) Record it: "
            f"python3 -m production approve-external {prod['id']} {task['id']} --run <the run's URL> (verified against GitHub's API).")


REFUSAL = ("{kind} approval cannot be given through production_approve: the agent that would carry it out must not approve it. "
           "A person approves it in GitHub (an environment with required reviewers), then `python3 -m production approve-external` "
           "verifies that approval. A decline is accepted here.")


def project_repo(path):
    """owner/name of the project's GitHub remote (origin), or None."""
    if not path: return None
    try:
        url = subprocess.run(["git", "-C", path, "remote", "get-url", "origin"], capture_output=True, text=True, timeout=10).stdout.strip()
    except Exception:
        return None
    m = re.search(r"github\.com[:/]+([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+?)(?:\.git)?/?$", url)
    return f"{m.group(1)}/{m.group(2)}" if m else None


def _fetch(path, token=None):
    req = urllib.request.Request(API + path, headers={"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28",
                                                     "User-Agent": "gitcraft-approvals"})
    tok = token or os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if tok: req.add_header("Authorization", f"Bearer {tok}")
    with urllib.request.urlopen(req, timeout=20) as r:   # default TLS verification, never disabled
        return json.load(r)


def verify(run_url, pid, task_id, approval_kind, repo=None, fetch=None):
    """Evidence that a person approved this decision in GitHub, or NotApproved with the reason."""
    fetch = fetch or _fetch
    env = EXTERNAL.get(approval_kind)
    if not env: raise NotApproved(f"{approval_kind!r} is not an externally approved kind")
    m = RUN_URL.match(run_url or "")
    if not m: raise NotApproved("not a GitHub Actions run URL (https://github.com/<owner>/<repo>/actions/runs/<id>)")
    owner, name, rid = m.groups()
    slug = f"{owner}/{name}"
    if not repo: raise NotApproved("the project has no GitHub remote (origin), so the approval cannot be tied to it")
    if slug.lower() != repo.lower(): raise NotApproved(f"the run is in {slug}, not in this project's repository {repo}")
    try:
        run = fetch(f"/repos/{slug}/actions/runs/{rid}")
        approvals = fetch(f"/repos/{slug}/actions/runs/{rid}/approvals")
        envinfo = fetch(f"/repos/{slug}/environments/{env}")
    except urllib.error.HTTPError as e:
        raise NotApproved(f"UNVERIFIED: GitHub answered {e.code} ({'a private repository needs GITHUB_TOKEN' if e.code in (401, 403, 404) else 'error'})")
    except Exception as e:
        raise NotApproved(f"UNVERIFIED: GitHub's API could not be reached ({type(e).__name__}); nothing was approved")
    if (run.get("path") or "").split("@")[0] != WORKFLOW:
        raise NotApproved(f"the run is of {run.get('path')!r}, not {WORKFLOW}")
    if (run.get("display_title") or run.get("name")) != title(pid, task_id):
        raise NotApproved(f"the run is named {run.get('display_title')!r}, not {title(pid, task_id)!r} (it approves a different decision)")
    if run.get("status") != "completed" or run.get("conclusion") != "success":
        raise NotApproved(f"the run has not finished successfully (status {run.get('status')}, conclusion {run.get('conclusion')}): it is approved when its job ran")
    rules = envinfo.get("protection_rules") or []
    reviewers = [r for rule in rules if rule.get("type") == "required_reviewers" for r in (rule.get("reviewers") or [])]
    if not reviewers:
        raise NotApproved(f"the GitHub environment '{env}' has no required reviewers, so its runs are not a person's approval")
    ok = [a for a in approvals if isinstance(a, dict) and a.get("state") == "approved" and (a.get("user") or {}).get("type") == "User"
          and any((e or {}).get("name") == env for e in a.get("environments") or [])]
    if not ok:
        raise NotApproved(f"no GitHub user approved this run for the '{env}' environment")
    warnings = []
    if envinfo.get("can_admins_bypass") is True:
        warnings.append("administrators may bypass this environment's protection (turn that off: Settings > Environments)")
    approvers = sorted({(a.get("user") or {}).get("login") for a in ok})
    trigger = (run.get("triggering_actor") or run.get("actor") or {}).get("login")
    self_review = any(rule.get("prevent_self_review") for rule in rules if rule.get("type") == "required_reviewers")
    same = trigger in approvers
    if same:
        warnings.append(f"the approver ({trigger}) is the account that started the run: GitHub cannot tell a person from an agent using that "
                        "account's token, so this is independent only if the agent's GitHub credentials cannot review deployments. "
                        "Use a separate reviewer account and turn on 'Prevent self-review' to make it independent")
    return {"run": run_url, "run_id": int(rid), "repository": slug, "environment": env, "head_sha": run.get("head_sha"),
            "approved_by": approvers, "comments": [a.get("comment") for a in ok if a.get("comment")],
            "triggered_by": trigger, "same_identity": same, "prevent_self_review": self_review,
            "required_reviewers": sorted({(r.get("reviewer") or {}).get("login") or (r.get("reviewer") or {}).get("slug") or "?" for r in reviewers}),
            "warnings": warnings, "verified_via": "GitHub REST API"}


# ---------------------------------------------------------------- a routine release: the pipeline's own evidence
BAD = ("failure", "timed_out", "cancelled", "action_required", "startup_failure", "stale")


def commit_checks(slug, sha, fetch=None):
    """{failed, pending, passed, skipped, names}: every check run and commit status GitHub has for a commit. A check that was
    run again is judged by its latest run. `skipped`: the checks that did nothing here but be skipped; they never count as
    passed. A workflow run GitHub has started whose jobs it has not listed yet (queued behind another run, say) is pending
    under the workflow's name. Raises what fetch raises."""
    fetch = fetch or _fetch
    out = {"failed": [], "pending": [], "passed": 0, "skipped": [], "names": []}
    runs, page = [], 1
    while page <= 10:
        got = fetch(f"/repos/{slug}/commits/{sha}/check-runs?per_page=100&page={page}").get("check_runs") or []
        runs += got; page += 1
        if len(got) < 100: break
    latest = {}
    # one answer per job per check suite: a job run again replaces its earlier run in that suite, but the same job name
    # in another suite (the push's run beside the pull request's) is its own check, and a skipped one never hides it
    for r in sorted(runs, key=lambda r: r.get("id") or 0): latest[(((r.get("app") or {}).get("slug")), r.get("name"), (r.get("check_suite") or {}).get("id"))] = r
    for r in latest.values():
        out["names"].append(r.get("name"))
        if r.get("status") != "completed": out["pending"].append(r.get("name"))
        elif r.get("conclusion") in BAD: out["failed"].append(f"{r.get('name')}: {r.get('conclusion')}")
        elif r.get("conclusion") != "skipped": out["passed"] += 1
    ran = {r.get("name") for r in latest.values() if r.get("conclusion") != "skipped"}
    out["skipped"] = sorted({r.get("name") for r in latest.values()} - ran)
    listed = {(r.get("check_suite") or {}).get("id") for r in latest.values() if r.get("status") != "completed"}
    for run in fetch(f"/repos/{slug}/actions/runs?head_sha={sha}&per_page=100").get("workflow_runs") or []:
        if run.get("status") != "completed" and run.get("check_suite_id") not in listed: out["pending"].append(f"{run.get('name')} (workflow)")
    for st in fetch(f"/repos/{slug}/commits/{sha}/status").get("statuses") or []:
        out["names"].append(st.get("context"))
        if st.get("state") in ("failure", "error"): out["failed"].append(f"{st.get('context')}: {st.get('state')}")
        elif st.get("state") == "pending": out["pending"].append(st.get("context"))
        else: out["passed"] += 1
    return out


def pipeline(project, fetch=None):
    """What GitHub says about the commit being released, for verify-live: {repository, commit, default_branch, merged,
    failed, pending, passed, error}. `merged`: the commit is on the default branch (True/False), or None when it could
    not be established. Read-only, through GitHub's REST API; nothing is inferred from local state except HEAD."""
    fetch = fetch or _fetch
    slug = project_repo(project)
    if not slug: return None
    try: head = subprocess.run(["git", "-C", project, "rev-parse", "HEAD"], capture_output=True, text=True, timeout=10).stdout.strip()
    except Exception: head = ""
    out = {"repository": slug, "commit": head or None, "default_branch": None, "merged": None, "failed": [], "pending": [], "passed": 0,
           "error": None, "verified_via": "GitHub REST API"}
    if not re.fullmatch(r"[0-9a-f]{40}", head): out["error"] = "the project has no commit to release"; return out
    try:
        out["default_branch"] = branch = fetch(f"/repos/{slug}").get("default_branch")
        cmp_ = fetch(f"/repos/{slug}/compare/{branch}...{head}")
        out["merged"] = cmp_.get("status") in ("identical", "behind")   # nothing on the commit that the default branch lacks
        c = commit_checks(slug, head, fetch)
        out.update(failed=c["failed"], pending=c["pending"], passed=c["passed"])
    except urllib.error.HTTPError as e:
        out["error"] = f"GitHub answered {e.code}" + (" (a private repository needs GITHUB_TOKEN)" if e.code in (401, 403, 404) else "")
    except Exception as e:
        out["error"] = f"GitHub's API could not be reached ({type(e).__name__})"
    return out


def pipeline_ok(p):
    """The record a routine release is accepted on: merged, nothing failed, nothing still running, read without error."""
    return bool(p) and p.get("merged") is True and not p.get("failed") and not p.get("pending") and not p.get("error")

