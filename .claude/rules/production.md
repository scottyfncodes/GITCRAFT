---
paths:
  - "production/**"
  - "studio/core/routing.py"
  - "studio/core/netclass.py"
  - "tests/*production*"
  - "tests/test_visual.py"
---

# Production Director

- `tests/test_lifecycle.py` must pass after any change under `production/` (the lifecycle, Recon, the Decision Room and blueprint,
  revisions, the App Icon Studio, HaveAnApp attribution, engineering standards); never let `run` build without an approved blueprint,
  never select an icon without a person's choice (in plan v3 that choice is made on the design pick page), and never set the HaveAnApp URL to an address that has not been verified
  (`production/kit/haveanapp/attribution.json`). Standards: docs/app-standards.md.
- `tests/test_entry.py` must pass after any change to `production/entry.py`, `maturity.py`, the existing-project paths of the
  planner/intake/lifecycle, or the "Run GITCRAFT" wording in `global/`; Discovery stays read-only, and an existing project never gets
  scaffolding, rebranding, a new icon or a redesign without the Decision Room's approval.
- `tests/test_understanding.py` must pass after any change to `production/understanding.py`, `production/direction.py`, the assignment/focus
  parts of `entry.py`, `intake.py`, `lifecycle.py` or `planner.py` (briefs, `design.direction`, `baseline.*`, the tool build path) or
  `builtins.check_tests`. A question is an audit and never issues a work order; a rebuild is never approved before its question is answered;
  assets alone never get a production; the direction gate checks only what it can measure and never names a style; a release never claims
  fun (the direction's playtest questions are listed as open, under "Needs a person"); v1 plans get no direction or baseline task
  (`docs/direction.md`, `acceptance/assignments/`).
- `tests/test_merge_gate.py` must pass after any change to `production/mergegate.py` or `approvals.commit_checks`: the gate never merges a
  pull request with a failed, queued, running, missing or unexpectedly skipped check, has no override, merges pinned to the commit it checked, and never requires or asks
  for a repository setting (branch protection, rulesets, environments); guidance in `global/` must keep telling the agent to merge only through it.
- `tests/test_gaps.py` must pass after any change to `production/live.py`, `production/web/`, the starters (`production/kit/starters`),
  feature checks, backend/analytics/native decisions or the native icon sets; `verify-live` never records a deployment live
  without measuring this exact build at the URL, and never disables TLS verification.
- `tests/test_evaluation.py` must pass after any change to change detection, the production store location, evaluation targets or
  verdicts (`production/artifacts.py`, `engine.py`, `report.py`, `planner.py` targets): evaluation output is never source, never lives
  in the evaluated project, every browser check measures one `$target`, and every run ends READY, NOT READY or INCOMPLETE (`docs/production.md`).
- `tests/test_orchestration.py` must pass after any change to the dependency graph (`planner.build`/`_graph_v2`), integration
  (`builtins.integrate*`), the engine's scheduling, hand-offs, ownership checks, `replace_assets` approval or recovery: v1 records keep the v1
  graph, every v2 integration is transactional, integration alone owns `gitcraft.assets.json`, the replace_assets approval is one request for
  an exact file set, no required criterion is dropped, and the review-only plan is identical in both versions (`docs/production.md`).
  Only an implied extra becomes optional, and only by the Decision Room; an optional criterion never blocks READY and is always listed; an
  unavailable department makes a required criterion INCOMPLETE, never a pass; a failure goes to the department that owns it, at most two
  re-runs per owner, then a person (required) or a recorded "not delivered" (optional).
- `tests/test_layered_qa.py` must pass after any change to `production/qa.py`, the `deliverables` gate, `qa.request`/`check_request`, `planner._layered_qa`,
  the `routed` records in `engine._remediate`/`_department_rework`, or the QA section of the reports: the three layers are a view, never a second
  verdict or routing path; a required QA failure prevents READY, an optional or advisory one never does; a missing tool is unavailable (INCOMPLETE),
  never a defect; a suggestion or unrequested addition is never a blocker; only stated requests are checked; v1 records get no layered QA tasks.
- `tests/test_production.py` must pass after any change under `production/` (and `tests/acceptance_production.py`, the
  master-prompt acceptance run, after any change to the engine, planner, gates or the `production_*` tools); never weaken a
  gate or substitute a mocked department result to make it pass.
- `tests/test_evaluator_correction.py` must pass after any change to `production/evaluator.py`, `engine.retry`, `_reevaluable`,
  `_close_for_reevaluation` or the remediation ids: a quality failure runs again only when the evaluator that measured it has changed
  (never the same evaluator on the same project), a retry never sets a result, and the earlier result, attempts and closed fix chain stay
  on the record. Add a module to `evaluator.BUILTIN` when a built-in check starts reading the project through it.
- `tests/test_linkage.py` must pass after any change to how departments hand work to each other: `production/maturity.py`'s project
  kind, `planner.py` (what a request schedules, `$from` hand-offs, gates), `builtins.integrate`, `gates.remediation`, PLAYCRAFT's
  not-a-game refusal, `studio/core/routing.py` or `scripts/register.sh`. A project that reads as an app is never scored as a game unless
  the person says so, and a requested asset (trailer, ocean, animation) is planned or reported NOT PLANNED, never dropped.
- `tests/test_release_verification.py` must pass after any change to `production/verification.py`, `production/live.py`, the
  verdict/acceptance logic in `production/report.py`, unverified handling in `gates.py`/`engine.py`, `studio/core/netclass.py`, the
  TestCraft smoke console policy, or the CORS/analytics/accepted-decision checks in `production/standards.py` (POW NOW PR #40):
  BLOCKER, UNVERIFIED, ADVISORY and PASS stay distinct; never READY with a mandatory check unverified, never NOT READY for an
  advisory alone, never a sandbox-network failure as an app defect, never a global console-error ignore (`docs/release-verification.md`).
