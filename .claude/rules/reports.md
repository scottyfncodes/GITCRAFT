---
paths:
  - "production/project_report.py"
  - "production/scoring.py"
  - "production/evalhealth.py"
  - "production/report.py"
  - "production/entry.py"
  - "production/maturity.py"
  - "studio/departments/testcraft/**"
  - "studio/core/contract.py"
  - "tests/test_report*"
  - "tests/certify_report.py"
---

# Reports and scoring

- `tests/test_report.py` must pass after any change to `production/project_report.py`, `production/scoring.py` (the Production Report's rubrics),
  `engine.production_report`, the report path in `production/entry.py` or the
  `production_project_report` tool; "Run GITCRAFT report" is read-only (never writes inside the project, builds, merges or deploys), never
  reports a department result that was not recorded or measured, and never rewrites archived reports in `history/reports/` (`docs/report.md`).
  A Not Evaluated department never gets a score or weight, release gates never enter a quality score, and a delta is shown only under the same
  rubric and method; every production run ends with a Production Report that never fails the run.
- `tests/test_scoring_integrity.py` must pass after any change to `production/scoring.py` (`validity`, `MANDATORY`, `MIN_COVERAGE`, `overall`),
  `production/evalhealth.py`, or how `project_report.py` classifies a refresh (`_refresh_failed`, `outcome`, `evaluator_failure`); and
  `tests/certify_report.py` (the real evaluators through the sandboxed launcher: healthy, defect, broken evaluator, unavailable runtime, partial,
  repeat, recovery) after any change to the report, the scoring or an evaluator it runs. Only a VALID evaluation (every mandatory evaluator
  measured the current build, none failed) has an overall score; PARTIAL and INVALID never do. An evaluator failure is never a score, a
  finding, a P0/P1 or a regression of the project; missing evidence (an untested rubric, an unplayed game) is never a number; never make a
  report VALID by removing an evaluator from `MANDATORY`, and never certify a scenario that was not run (it is NOT VERIFIED).
- `tests/test_report_coverage.py` must pass after any change to the report's refresh (`project_report.c_playcraft`/`c_testcraft`/`c_assetcraft`,
  `_studio_call`, `_dept_env`, `_why`, report ordering): a department a full report measured is scored from that measurement (never "No data"), never
  recorded in its history; every refresh writes only into the report's run folder (never the project or the shared catalogue); the departments it runs
  get exactly the project and the run folder added to the roots (never the whole workspace: project isolation); a failed refresh gives its actual reason.
- `tests/test_report_trust.py` must pass after any change to the report's store location, `maturity` missing-file/stub detection,
  `c_records` (staleness, latest-run-per-check, de-duplication), the finding contract, `scoring.overall`, TestCraft's `findings.py`,
  perf/console/visual-diff checks or `studio/core/contract.measured_subject`, `register.sh`, `doctor.sh`'s server lines or ForgeCraft's tool
  list: a report never needs an env var to save outside the project; a stale or environment-limited result is never a failure, a P0/P1 or a
  Top-3 item; every finding has a human title, the measured value, a Do line and its evidence path; file validity is never averaged with quality.
