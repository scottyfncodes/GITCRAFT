# GITCRAFT

This repo gives Claude Code seven creative tools from the ArtCraft suite
(github.com/storytold) plus the two servers of its 3D Department: ForgeCraft
(the orchestrator: routes across MeshCraft templates, Blockbench, Mixamo,
Meshroom, TripoSR and Hunyuan3D, then engine-checks, records and hands off) and
MeshCraft (the specialist: headless Blender for every modelling, cleanup, bake,
rig, export and validation step), each running as a headless MCP server. When this repo is
attached to a session, a SessionStart hook installs them into `~/.gitcraft/bin` (the 3D tools are registered but
installed on demand: a session that needs 3D runs `scripts/install-3d.sh`; setup never downloads them);
`scripts/install-global.sh` (run by install.sh, the hook and `scripts/setup-env.sh`)
copies the launcher and tool code to `~/.gitcraft/runtime`, registers every
server at user scope from there, and installs a GITCRAFT block in
`~/.claude/CLAUDE.md` plus the `gitcraft` skill, so the tools work in every
project without this repo attached. Sources: `global/`.

## The tools

| MCP server    | What it is                                  | Use it for |
|---------------|---------------------------------------------|------------|
| `photocraft`  | Raster image editor (Photoshop-style), reads/writes PSD | Editing images, layers, masks, adjustments, text on images, exporting PNG/JPG/PSD |
| `vectorcraft` | Vector illustration (Illustrator-style)     | Logos, icons, SVG work, vector art |
| `designcraft` | Page layout and desktop publishing          | Flyers, posters, multi-page layouts, print-ready PDF/X |
| `pdfcraft`    | PDF workbench (repo name: printcraft)       | Merge, split, reorder, inspect, secure, and render PDFs |
| `lightcraft`  | Photo library and raw developer (Lightroom-style) | Batch photo grading, raw development, exports |
| `filmcraft`   | Non-linear video editor                     | Cutting, trimming, color, audio, exporting video |
| `effectcraft` | Motion graphics and compositing (After Effects-style) | Animated titles, keyframes, effects, render queue |
| `meshcraft`   | 3D production: Blender 5.2 headless (`meshcraft/`) | Game-ready 3D assets from a brief: model, palette materials, previews, validation, GLB/FBX/OBJ/STL export (toon or baked PBR), Three.js engine check, Blockbench and Mixamo hand-offs, the shared versioned asset library (`$GITCRAFT_3D_LIBRARY`, default `~/.gitcraft/3d-library`) and job records. The 3D Department's specialist: does every Blender step |
| `forgecraft`  | 3D Department orchestrator (`forgecraft/`)  | Any 3D request: routes to MeshCraft templates, Blockbench, Mixamo, Meshroom, TripoSR or Hunyuan3D, has MeshCraft do the Blender work, engine-checks, records licence/provenance, hands off; same library and jobs as MeshCraft. Also discovers/routes/runs the Studio departments (`departments`, `department_route`, `department_run`) |
| `studiocraft` | The Studio departments (`studio/`)          | AudioCraft, AnimCraft, WorldCraft, FXCraft, MaterialCraft, LevelCraft, CinematicCraft, TestCraft, AssetCraft, PLAYCRAFT (game design + gameplay quality, `docs/playcraft.md`), PIXELCRAFT (visual quality + UI/UX of rendered apps, `docs/pixelcraft.md`): one `<department>_<action>` tool per action, plus `studio_status`, `department_describe`, `route`, `run`. See `docs/studio.md` |

## How to use them

- Every app exposes its full command registry (hundreds of commands) through
  MCP. Start by listing or describing commands instead of guessing ids.
- They run headless: there's no window, so check results by exporting
  (PNG/PDF/MP4) and looking at the file.
- Every tool runs inside a kernel sandbox (Landlock) started by `scripts/mcp.sh`:
  it can read and write only the folders in `$GITCRAFT_ROOTS` (default
  `$GITCRAFT_ROOT`: `$HOME`, or the session workspace when that is outside
  `$HOME`, as in cloud sessions where repos live in `/home/user`), plus its own
  state folder, and it has no network. Keep inputs and outputs under the roots.
  A refused call says `GITCRAFT policy: …`; copy the file into the workspace
  rather than widening the roots. Details: `docs/security.md`.
- Every call is logged with the hashes of the files it touched in
  `~/.gitcraft/logs/audit.jsonl`. `scripts/doctor.sh` summarises health.
- lightcraft keeps a persistent library at `~/.gitcraft/lightcraft-library`.
- lightcraft and pdfcraft run in compact mode: a short list of helper tools,
  with every other command reachable through their list/run command tools.
- These projects are young. If a command fails, say so plainly and try another
  route rather than faking a result.

## 3D work (MeshCraft)

- Start with `meshcraft_status` and `list_templates`. `run_pipeline` takes a
  brief (template, params, palette from the project's brand package, 2D
  references, out_dir, export profiles, manifest) and produces the .blend,
  previews, validation report and exports. See `meshcraft/README.md`.
- Use the project's own palette file and 2D references as the source of truth;
  never redesign a game to fit what a template can make. Extend a template or
  use `run_script` (custom Blender Python in the workspace) instead.
- Always look at the contact sheet and run `engine_check` on GLBs before
  calling an asset game-ready. Never write exports into a game's source or
  public folders without being asked.

## 3D Department (ForgeCraft)

- Not installed by setup: when a task needs 3D and the servers list only a status tool, run `scripts/install-3d.sh`
  (`~/.gitcraft/runtime/scripts/install-3d.sh` outside this repo); `meshroom` / `ai weights` only when the task needs them.
- Call `hardware_probe` or `route` first. `generate` runs the whole pipeline
  and returns real files; `library_export` hands assets to other tools or a game
  repo. ForgeCraft orchestrates and MeshCraft does every Blender step (as a
  child job of the ForgeCraft job); both write one library and job store
  (`gitcraft3d/`, `$GITCRAFT_3D_LIBRARY`). Ownership matrix: `docs/3d-department.md`.
- A `blocked` job means no tool here can honour the request: report its reason
  and alternatives, and never substitute a 2D image. TripoSR and Hunyuan3D need
  a GPU or network access to huggingface.co (blocked in default cloud sessions).
- Mixamo has no API: a person uploads/downloads at mixamo.com; MeshCraft
  prepares and merges the files (ForgeCraft's `mixamo_*` tools delegate to it).
- Details: `docs/3d-department.md`; licences: `docs/3d-licensing.md`.
- Never add Blender code to `forgecraft/`: it belongs in `meshcraft/engine/`.
  Shared library/jobs/probe/routing code belongs in `gitcraft3d/`.

## Studio departments (StudioCraft)

- Start with `studio_status` (what can run here, and why not) or `route`. Every action
  validates its request, reports `blocked` with the install command when a runtime is
  missing (never a substitute), validates + hashes every output, writes
  `<out_dir>/<name>.studio.json` (tools, licences, outputs) and registers outputs in the
  AssetCraft catalogue (`$GITCRAFT_ASSET_CATALOG`).
- One department = `studio/departments/<name>/manifest.json` + `dept.py`; the contract is
  `studio/core/contract.py`. Blender work runs in MeshCraft's venv (`bpy_*.py` scripts);
  never add a second Blender. Browser checks use `studio/core/web/*.mjs`.
- Runtimes live in `~/.gitcraft/studio` (`scripts/install-studio.sh [voice|mocap|music|unirig|all]`); nothing
  large is committed. Choices, scores, licences and deferrals: `docs/studio-acquisition.md`.

## Production Director (production/)

- One master prompt → a production: `production_plan` → `production_decide` (a person approves the blueprint) → `production_run`
  (studiocraft tools; CLI `python3 -m production`). Ideas: `production_idea` → optional `production_recon` → `production_promote`.
  intake → discovery → planner → engine (parallel, gated, resumable) → acceptance report. Guide: `docs/production.md`.
- It coordinates departments and never re-implements one: Studio actions through `studio/cli.py --call`, 3D through
  `forgecraft/cli.py call`, DESIGNCRAFT through `gamedesign`, the agent through work orders. Standard library only.
- A tool returning `ok` makes a task `complete`; only its gate makes it `passed`. Never mark a gate passed without a measurement.

## API Discovery (apidiscovery/)

- A toolbox utility, not a department: find, compare and integrate external APIs from the public-apis catalogue (MIT). Tools:
  studiocraft `api_discovery_search` / `_compare` / `_guide` / `_recommend` / `_status`; CLI `python3 -m apidiscovery`; page `/apis/`.
  Guide: `docs/api-discovery.md`. Standard library only; the tools use the committed snapshot (`apidiscovery/data/catalog.json`) and no network.
- Three bases, never mixed: `catalogue` (public-apis' claim, unverified), `checked` (our own documentation-link check, dated),
  `unknown` (pricing, limits, reliability, licence: never guessed). No scores.

## Control room (local web UI)

`scripts/ui.sh` serves a phone-friendly UI for every GITCRAFT tool on 127.0.0.1
(token-protected). Every action it takes is an MCP call through `scripts/mcp.sh`,
so the guard and sandbox apply unchanged. See `docs/ui.md`.

## If a tool won't connect

0. `scripts/doctor.sh` shows what's missing, unregistered or failing.
1. `cat ~/.gitcraft/logs/install.log` to see whether the install is still
   running or failed.
2. `scripts/install.sh` to install anything missing, then `/mcp` to reconnect.
3. In a session with several repos attached, the session starts in their
   parent folder, so this repo's SessionStart hook never runs and nothing is
   installed. Run `scripts/install.sh` from this repo, then `/mcp` (or start a
   new session). To avoid this entirely, use `scripts/setup-env.sh` as the
   environment's setup script (`docs/install.md`).
4. If the `bin` branch doesn't exist yet, the "Build ArtCraft CLIs" GitHub
   Action hasn't finished. Run it from the Actions tab.

## Working on this repo

- `tests/test_policy.py` must pass after any change to the launcher, guard or
  sandbox.
- `tests/test_stdio_isolation.py` must pass after any change to an MCP server's main loop (`studio/server.py`,
  `forgecraft/server.py`, `meshcraft/server.py`): the JSON-RPC pipes stay private to the server (fd 0 = /dev/null,
  fd 1 = stderr for every child), or a child process can end the server mid-request (#45).
- `tests/test_long_calls.py` must pass after any change to `gitcraft3d/calls.py`, an MCP server's tools/call handling or a client
  that calls GITCRAFT tools (`tests/mcp_client.py`, `ui/server.py`): a call longer than the client's timeout (MCP_TOOL_TIMEOUT) is
  answered with a call_id and keeps running; `call_result` returns exactly what the tool returns inline, never a second answer.
- `tests/test_setup_guard.py` must pass after any change to `scripts/install.sh`, `install-3d.sh`, `install-studio.sh`, `setup-env.sh`,
  `session-start.sh`, `register.sh`, `doctor.sh` or the setup guard in `scripts/tools.sh` (`--timed` for a clean run of the real setup,
  which must stay under a minute): setup installs no 3D component and runs no capability probe or report; 3D is on demand
  (`scripts/install-3d.sh`, run by the session that needs it); during setup nothing over `GITCRAFT_SETUP_MAX_MB` is downloaded (one
  line, exit 0, never a failed setup); never add a download to setup without a `gitcraft_setup_allows` size (docs/install.md).
- `tests/test_global.sh` must pass after any change to install, registration,
  `global/` or the launcher (it installs into a fresh HOME and uses the tools
  from a separate project; it tests the committed branch).
- Tool list lives in `scripts/tools.sh`; the workflow matrix and
  `scripts/mcp.sh` need updating to match if you add one.
- `tests/test_studio.py` must pass after any change under `studio/` (`--quick` skips the Blender actions).
- `tests/test_asset_ownership.py` must pass after any change to AssetCraft's licence records or `license_report` (`studio/core/catalog.py`,
  `studio/departments/assetcraft/`): a project's own declared artwork is never restricted by its own licence (proprietary included), a
  third-party NC/ND/proprietary asset always is, and ownership is only ever declared (`"first_party": true` or LicenseRef-Project-Owned), never inferred.
- `tests/test_playcraft_history.py` must pass after any change to `studio/departments/playcraft/history.py`, its `ui/` or the
  history actions; never rewrite or delete runs in `history/playcraft/` (the committed Game Quality History).
- `tests/test_pixelcraft.py` must pass after any change under `studio/departments/pixelcraft/` (`--quick` for the short cycle);
  PIXELCRAFT never edits an audited app, never reports a check it did not run, and never lets a score rise through lost
  coverage; never rewrite or delete runs in `history/pixelcraft/` (`docs/pixelcraft.md`). Generic design tells (`tells.py`) are
  advisory: never a metric, finding, plan item, score change or verify regression, and a project's `accept_tells` is always honoured.
- Design guidance lives in the on-demand `ui-design` skill (`global/skills/ui-design/`, `docs/design.md`); the project's own art
  direction always outranks it. Keep its SKILL.md short and its phase guidance in `references/` (loaded only when used).
- `tests/test_playcraft.py` must pass after any change under `studio/departments/playcraft/` or `studio/core/web/gamepage.mjs`;
  PLAYCRAFT never edits a game and never reports a score, test or regression it did not measure (`docs/playcraft.md`).
- `tests/test_designcraft.py` must pass after any change under `gamedesign/` (`--quick` skips the browser); DESIGNCRAFT never
  writes to or runs an assessed game, never labels an inferred judgement as observed play; never rewrite runs in `history/designcraft/` (`docs/designcraft.md`).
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
  pull request with a failed, running or missing check, has no override, merges pinned to the commit it checked, and never requires or asks
  for a repository setting (branch protection, rulesets, environments); guidance in `global/` must keep telling the agent to merge only through it.
- `tests/test_gaps.py` must pass after any change to `production/live.py`, `production/web/`, the starters (`production/kit/starters`),
  feature checks, backend/analytics/native decisions or the native icon sets; `verify-live` never records a deployment live
  without measuring this exact build at the URL, and never disables TLS verification.
- `tests/test_hardening.py` must pass after any change to `scripts/guard.py` or `ui/server.py` (docs/tech-debt.md).
- `tests/test_security_hardening.py` must pass after any change to `scripts/install.sh`, `scripts/update.sh`, `scripts/session-start.sh`, `scripts/setup-env.sh`, `scripts/setup-pin.sh`,
  `scripts/tools.sh` (roots, upstream pins), `scripts/bin.sha256`, `scripts/mcp.sh`, `scripts/guard.py`, `gitcraft3d/policy.py`, `gitcraft3d/landlock.py`,
  MeshCraft's `run_script`, `production/approvals.py` or the approval paths of `production/engine.py`, or any workflow (docs/security.md):
  no unreviewed update ever runs (the hook only fetches; `update.sh` needs `--yes` and a commit on main); a prebuilt is installed only when its
  SHA-256 is pinned in `scripts/bin.sha256` (never a source build to cover a mismatch); `bin` is published only by `publish-bin.yml` from a pinned,
  gated main build; no root may be `$HOME`, `/` or expose GITCRAFT's runtime or the home's config (no override); no tool writes a repository control
  file (`.git/`, `.claude/`, hook scripts...: guard refusal + tripwire, run_script's write layer); deployment and infrastructure approvals come only
  from a GitHub environment approval verified through the API, never from `production_approve`, the blueprint's `authorisations` or the agent; the one
  deployment that needs no approval is a routine release (`approvals.routine`: deployments automatic in the approved blueprint, the project's own
  pipeline, no infrastructure, no changed deployment setting, secret or schema), which is never recorded as approved and is accepted only on
  verify-live's record that the released commit is merged with every check passed and the live URL serves it; a blueprint that does not say keeps the person's gate; every third-party action
  stays pinned to a commit SHA; a GITCRAFT_REF commit pin installs exactly that commit, only if it is on main, and installs nothing otherwise.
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
- `tests/test_forgecraft.py` must pass after any change under `forgecraft/` or `gitcraft3d/`
  (and `tests/test_meshcraft.py` after any change under `meshcraft/`).
- `tests/test_engine_check_deps.py` must pass after any change to `meshcraft/engine/nodemods.py`, the engine check scripts, the
  MeshCraft engine-check install in `scripts/install.sh`/`tools.sh`/`session-start.sh`, or `scripts/install-later.sh`/`run-later.sh`:
  the Node packages live in `$GITCRAFT_HOME/meshcraft/engine_check` (never only inside a runtime copy), only the pinned versions are
  used, and only install-3d.sh / install-studio.sh can be queued.
- Never commit model weights or Meshroom: they install into
  `~/.gitcraft/forgecraft` (`scripts/install-3d.sh`).
- Don't commit binaries to `main`. The workflow owns the `bin` branch.
- Release safety (`.github/workflows/build.yml` builds and gates, `.github/workflows/publish-bin.yml` publishes, docs/install.md "Releases"):
  `bin` changes only when a reviewed `scripts/bin.sha256` naming a green main build lands on main. The seven CLIs are published to `bin` only after `scripts/release-gate.sh`
  passes on exactly those binaries (all seven built, glibc ≤ 2.39, and a fresh install of them by `tests/test_global.sh` with
  every check passing and the installed binaries byte-identical to the candidates); only from `main`, and anything else leaves
  `bin` untouched. Never weaken the gate, carry an older binary into a release, or publish from a pull request. Prove a gate
  change with its self-test (`gate_selftest: glibc | broken-binary`). Heavier suites not in `tests.yml` run in `nightly.yml`.
- `tests/test_linkage.py` must pass after any change to how departments hand work to each other: `production/maturity.py`'s project
  kind, `planner.py` (what a request schedules, `$from` hand-offs, gates), `builtins.integrate`, `gates.remediation`, PLAYCRAFT's
  not-a-game refusal, `studio/core/routing.py` or `scripts/register.sh`. A project that reads as an app is never scored as a game unless
  the person says so, and a requested asset (trailer, ocean, animation) is planned or reported NOT PLANNED, never dropped.
- `tests/test_release_verification.py` must pass after any change to `production/verification.py`, `production/live.py`, the
  verdict/acceptance logic in `production/report.py`, unverified handling in `gates.py`/`engine.py`, `studio/core/netclass.py`, the
  TestCraft smoke console policy, or the CORS/analytics/accepted-decision checks in `production/standards.py` (POW NOW PR #40):
  BLOCKER, UNVERIFIED, ADVISORY and PASS stay distinct; never READY with a mandatory check unverified, never NOT READY for an
  advisory alone, never a sandbox-network failure as an app defect, never a global console-error ignore (`docs/release-verification.md`).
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
- `tests/test_api_discovery.py` must pass after any change under `apidiscovery/`, its tools in `studio/server.py`, its sandbox grant in `scripts/mcp.sh`,
  `forgecraft/ui_server._publish_apis` or `.github/workflows/api-catalog.yml`. API Discovery never states pricing, limits, reliability or licence
  terms as facts and never shows a numeric score; a link check is "answered on this date", never reliability, and a refusal is never "down"; a failed
  or implausible upstream fetch never replaces the working catalogue, and a missing catalogue never fails a tool or the site build; generated guidance
  keeps credentials in server-side environment variables (never client code, never a client-exposed name), states no endpoint the catalogue does
  not have, and lets catalogue text reach code only as letters, digits and `. _ -`; it reads projects read-only and never reads secret files; the page's
  search, statements and guides stay identical to the Python ones (the parity checks). It is never a department: no manifest, rubric, finding, P0/P1,
  score or readiness effect, and it never changes the scoring-integrity rules.
- `tests/test_report_coverage.py` must pass after any change to the report's refresh (`project_report.c_playcraft`/`c_testcraft`/`c_assetcraft`,
  `_studio_call`, `_dept_env`, `_why`, report ordering): a department a full report measured is scored from that measurement (never "No data"), never
  recorded in its history; every refresh writes only into the report's run folder (never the project or the shared catalogue); the departments it runs
  get exactly the project and the run folder added to the roots (never the whole workspace: project isolation); a failed refresh gives its actual reason.
- `tests/test_report_trust.py` must pass after any change to the report's store location, `maturity` missing-file/stub detection,
  `c_records` (staleness, latest-run-per-check, de-duplication), the finding contract, `scoring.overall`, TestCraft's `findings.py`,
  perf/console/visual-diff checks or `studio/core/contract.measured_subject`, `register.sh`, `doctor.sh`'s server lines or ForgeCraft's tool
  list: a report never needs an env var to save outside the project; a stale or environment-limited result is never a failure, a P0/P1 or a
  Top-3 item; every finding has a human title, the measured value, a Do line and its evidence path; file validity is never averaged with quality.
- `tests/test_visual.py` must pass after any change to `production/visual.py`, `production/atlas.py`, `production/kit/atlas/`, the
  plan v3 graph (`planner._visual_v3`), the visual builtins (`style_pick`, `design_pick`, `visual_moments`, `visual_pack`, `visual_gaps`,
  `visual_look`), `engine._expand`, the shot list (`studio/core/shots.py`, `studio/core/web/shots.mjs`, TestCraft `shots`, PIXELCRAFT and
  PLAYCRAFT `shots`) or `acceptance/visual/` (docs/visual-direction.md). The person makes exactly two visual picks (style, design) and the
  build waits for the design pick; the app icon is chosen on the design pick page with the look (never a third approval, never chosen
  silently); three designs differ in composition AND type AND palette and no two titles or play frames read as the same picture at 120 px
  in grayscale (`visual.same_picture`; never loosen `SAME_PICTURE` to let a set through); every design is also drawn at the real phone
  browser size (390x664); a pick is never made silently; the atlas is a menu, never a house style; a shot that was not reached is
  never judged or cited; a signature moment is captured and judged as a sequence (before, peak, after), and one that does not read as an
  event is a work order; the fail shot is the instant of failing, never the results screen; the review answers its four checks for every
  shot every round, and after fixes answers every earlier gap; the automatic visual review runs in every production with an art direction and its gaps become work orders (at most
  two rounds, then listed for the person with the screenshots), but no visual task ever carries a criterion, a release gate or a score, and
  no existing score's method changes; v1 and v2 records keep their graphs.
- `tests/test_creative.py` must pass after any change to `production/creative.py`, `production/vision.py`, the Creative Review parts of
  `project_report.py`, the `production_vision`/`production_creative` tools or `global/skills/creative-review/`. A Creative Review is advisory
  judgement: it never changes a department score, the overall score or confidence, a release gate, the Director's verdict, P0–P3, the technical
  top three or a trend; the person-asked review is run only when a person asks (the automatic in-production visual review of plan v3 runs by
  itself and turns gaps into work orders: tests/test_visual.py); "observed" needs a cited capture; fun or engagement is only ever a playtest hypothesis;
  a review is current only for its commit, vision version and evidence fingerprints; never rewrite `history/vision/` or `history/creative/` (`docs/creative-review.md`).
