# Changing the plan

- `production_revise {overrides, reason}` before approval simply re-plans, e.g. `{"assets": {"levels": {"kind": "dungeon", "count": 4, "by_levelcraft": true}}}`, `{"quality": {"playcraft_min": 60}}`,
  `{"extra_tasks": [{id, department, action, params, depends_on, ship}]}`, `{"skip_tasks": ["qa.perf"]}`. After approval a material change pauses the build until the person approves
  it; the pending revision shows `would_lose` / `would_measure`: say what it does to the acceptance criteria when you ask.
- A plan with `problems` cannot be approved. A criterion in `unmeasured_criteria` reports NOT PLANNED, and the production cannot be READY.
- A planned check that cannot run as planned is replaced, not skipped: an `extra_tasks` entry with `"replaces": "<task id>"` (same department and action) keeps its criterion.
- **Retry** `production_run {retry: [task], retry_reason}`: a check that failed without measuring anything, one left "verification incomplete" once the build or the machine changed, or
  one whose GITCRAFT evaluator has since been corrected. A measured quality failure is fixed, never retried.
- **New assets inside a production** are `extra_tasks`, so they are gated, recorded and integrated like everything else.

# Exploring an idea first (optional, only when asked)

`production_idea {text}` saves it; nothing is built. `production_recon {production, depth: quick|deep}` gives a bounded research order: do it with your own web tools, then submit
`{production, findings}`. Every claim cites the URL you opened or says `assumption`; never call a domain available without a lookup; never invent a competitor, price or
statistic. Then `production_promote`, or `production_discard {park: true}`. Never delay a build that was asked for with it.

# A backend

Hosted Postgres is set up only after the person approves `backend.provision`. Use the connected Neon account with separate development and production environments, secrets
only in the hosting env vars and a git-ignored `.env`, and a `backend.json` with names only.
Prefer migrations that only add; before one that drops or rewrites data, tell the person how it would be restored.

# Standards

A personal app stays simple; public and sensitive ones get validation, error handling, pinned dependencies, auth and rate limits. `qa.standards` lists what it could not decide as review
items: address them or say so. Wire in `icons.snippet.json` exactly and remove old icon references. What no file check can see (record-level access, vulnerable
dependencies, backups, payments, privacy) is in "Production readiness, by what the project does" in `~/.gitcraft/runtime/docs/app-standards.md`: read only the rows
true of this project. A standalone game needs almost none of it, and a recommendation never holds a release.
