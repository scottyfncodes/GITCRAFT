# GITCRAFT

Seven open-source creative apps from [ArtCraft](https://github.com/storytold), wired into Claude Code as MCP tools:

PhotoCraft · VectorCraft · DesignCraft · PdfCraft · LightCraft · FilmCraft · EffectCraft · **MeshCraft** (3D, Blender) · **ForgeCraft** (3D Department orchestrator) · **StudioCraft** (nine production departments: AudioCraft, AnimCraft, WorldCraft, FXCraft, MaterialCraft, LevelCraft, CinematicCraft, TestCraft, AssetCraft)

## Live site

**https://meshcraft-vert.vercel.app** is deployed from `main` by Vercel on every merge (`vercel.json`). It shows only what
GITCRAFT publishes from the committed archives:

| Page | What it shows |
|------|---------------|
| [/](https://meshcraft-vert.vercel.app/) | 3D Department: the asset library and pipeline |
| [/reports/](https://meshcraft-vert.vercel.app/reports/) | Production Reports: department scores, trends, release gates and next actions per project ("Run GITCRAFT report" and every production run; archive `history/reports`) |
| [/games/](https://meshcraft-vert.vercel.app/games/) | PLAYCRAFT Game Quality History (`history/playcraft`) |
| [/pixelcraft/](https://meshcraft-vert.vercel.app/pixelcraft/) | PIXELCRAFT audits (`history/pixelcraft`) |
| [/designcraft/](https://meshcraft-vert.vercel.app/designcraft/) | DESIGNCRAFT and the Design Lab (`history/designcraft`) |
| [/atlas/](https://meshcraft-vert.vercel.app/atlas/) | Style atlas: the looks GITCRAFT can produce, each as the same game scene and phone screen, and a production that went picture-first (KITE LINE: style pick, design pick, look page) (`production/kit/atlas`, `acceptance/visual`; docs/visual-direction.md) |

Changes to the toolchain itself (installer, sandbox, MCP servers, the Production Director) do not appear on this site. Check
them on the project they were made for: re-run GITCRAFT there and look at that project's live URL and its new report (see the
checklist in `.github/pull_request_template.md`). Other `*.vercel.app` aliases of this project sit behind Vercel login; use the
URL above.

## One master prompt → a finished production

Say **"Run GITCRAFT"** with an idea, a pasted prompt, a GitHub repository URL, or inside an existing project. GITCRAFT reads
what state the project is in (new, partially built, nearly complete, finished; game, app, site or tool) and picks the workflow:
build it, continue it, finish it, change only what you asked, fix it, redesign how it looks, improve how it plays, or
just review it. A request for assets alone goes straight to the department that makes them. Before anything is built or
reshaped, the look and the play are decided in a creative direction the build is held to ([docs/direction.md](docs/direction.md)). Existing work, games' saves and
assets included, is preserved unless you approve a change. Examples are in [docs/production.md](docs/production.md#run-gitcraft).

Or give Claude Code the whole request, and GITCRAFT does the rest:

> "Build a polished, mobile-first, original platformer game called Lantern Drift with a complete gameplay loop, progression, an original visual identity, sound, music, three levels, sparks and dust effects, responsive touch controls and production-ready deployment."

The **Production Director** (`production/`, served as studiocraft's `production_*` tools; the `produce` skill) works through the request in order:

0. (Optional) An idea can be saved and researched first. **Recon** is quick or deep and evidence-bound: a Reality Check, Competition Radar, Identity Check, The Zag, and a Build / Pivot / Park recommendation.
1. It interprets the prompt: the deliverable, platform, features, a quality bar, measurable acceptance criteria, its assumptions, and only the essential questions.
2. It inspects the project, read-only, and checks what can really run on this machine. The result is a **Discovery Report**.
3. It plans every department's work as a dependency graph with parallel waves, structured hand-offs and quality gates.
4. It opens the **Decision Room**: only the material choices (scope, architecture, design and icon direction, engineering standard, cost, deployment), each with a recommendation. Nothing is built until a person approves the blueprint, and a material change later needs approval again.
5. It runs the graph:
   - Department tasks execute concurrently, with retries and honest `blocked` states.
   - Work only Claude can do (code, wiring the assets in, VectorCraft art) goes out as validated work orders.
   - A failed QA gate (TestCraft, PLAYCRAFT, PIXELCRAFT, asset integrity, licences) becomes a fix work order, followed by a re-verification of the modified build.
   - New apps start from a **starter** with the standards already wired in; each planned feature gets a **browser check**; shared data gets an approved **hosted Postgres** with separate development and production; going live is **verified**: the live URL must serve this exact build (`verify-live`).
   - Every web app gets the **App Icon Studio**: concepts → a person's choice → a 1024 master → the PWA, Apple and favicon set, wired in and verified. It also gets the quiet **"by HaveAnApp"** maker's credit and **proportionate engineering checks** ([docs/app-standards.md](docs/app-standards.md)).
6. It releases only when every criterion is measured on the exact build being released, and never treats a deployment as live without a check against it.

Productions persist and resume. The usage guide is [docs/production.md](docs/production.md) and the audit behind the design is [docs/orchestration-audit.md](docs/orchestration-audit.md). The acceptance run is `tests/acceptance_production.py`.

## How it works

1. A GitHub Action builds each app's CLI (which includes its MCP server) and publishes them to the `bin` branch. It reruns weekly to pick up upstream changes, or on demand from the Actions tab.
2. One setup script installs the tools and makes them **global**: every Claude Code project can use them, without GITCRAFT being attached, cloned or opened there (see below).
3. Claude considers them by itself for creative work in any project (a global instruction and skill tell it to), or you ask directly: "make a poster in DesignCraft", "merge these PDFs", "cut this clip down to 30 seconds".

## 3D: MeshCraft

MeshCraft runs Blender 5.2 headless as an MCP server: creative brief + brand palette + 2D references → modelled, coloured, previewed, validated assets exported as GLB / FBX / OBJ, with a Three.js engine check. See [meshcraft/README.md](meshcraft/README.md).

## 3D Department: ForgeCraft

ForgeCraft orchestrates the 3D Department. It routes each request to the best available method (a MeshCraft template, Blockbench, Mixamo, Meshroom photogrammetry, TripoSR, Hunyuan3D), with fallbacks, and has **MeshCraft** do every Blender step: modelling or import, cleanup, materials and baked textures, rigging and animation, previews, export per engine profile and validation. ForgeCraft then checks the deliverable in three.js r170, records routing, licence and provenance, and hands it off. Both servers share one versioned asset library and job store (`gitcraft3d/`). It never substitutes a 2D image for a 3D model.

- Docs: [docs/3d-department.md](docs/3d-department.md) (architecture, ownership matrix, pipeline); [docs/3d-licensing.md](docs/3d-licensing.md) (dependency and licensing audit); [docs/3d-consolidation.md](docs/3d-consolidation.md) (consolidation report).
- The TIDEBREAKERS 3D package is in `acceptance/tidebreakers-3d/`.
- 3D is installed on demand, never by setup: a session that needs it runs `scripts/install-3d.sh` (MeshCraft's Blender, shared with ForgeCraft); `scripts/install-3d.sh [meshroom|ai|all]` adds photogrammetry and the AI runtimes.

## Studio departments: StudioCraft

Ten departments built from free, local tools (FFmpeg, Kokoro-82M, Blender, three.js, Phaser, Playwright, numpy) behind one contract: validated requests, honest `blocked` results when a runtime is missing, validated and hashed outputs, a provenance + licence record per run, and automatic registration in a cross-project asset catalogue.

| | |
|---|---|
| **AudioCraft** | SFX, seamless ambiences, adaptive music stems + MIDI, voice lines (54 voices, CPU), opt-in ACE-Step songs, loop points, loudness, conversion |
| **AnimCraft** | auto-rig with heat weights, procedural clips, retargeting, mocap from video (MediaPipe → BVH), physics, sprite sheets |
| **WorldCraft** | eroded terrains with biomes, heightmaps/splatmaps, scatter, caves, physical skies + cubemaps, looping FFT oceans, CC0 HDRIs and models from Poly Haven |
| **FXCraft** | flipbook effects (exact loops), three.js emitters, three.quarks systems, Voronoi destruction |
| **MaterialCraft** | seamless PBR materials with weathering, CC0 scanned materials from Poly Haven and ambientCG, glTF material spheres, toon ramps |
| **LevelCraft** | dungeons, caves, completable platformers, overworlds, towns → Tiled + LDtk + blockout GLB, checked in Phaser |
| **CinematicCraft** | camera moves rendered in Cycles + engine camera paths, storyboards, title cards, teasers, gameplay capture |
| **TestCraft** | smoke, gameplay, FPS, visual regression, asset integrity, animation and silhouette-distinctness tests in Chromium |
| **AssetCraft** | catalogue, versions, duplicates, unused assets, licences + ATTRIBUTION.md, safe integration |
| **PLAYCRAFT** | game design and gameplay quality: plays the built game on desktop + phone, scores 10 categories with evidence levels, ranks improvements by genre (15 profiles), verifies changes with guardrails. "Run PLAYCRAFT on this game" — [docs/playcraft.md](docs/playcraft.md). Every run is kept in the **Game Quality History** (portfolio, baselines, measured progress, deployments): [docs/playcraft-history.md](docs/playcraft-history.md), page at `/games/` |
| **PIXELCRAFT** | visual quality, UI/UX and interface efficiency of any rendered app (React, Vite, Next.js, static, browser-game UIs): iPhone 17 / iPhone 13 / desktop (+ narrow, tablet, landscape) screenshots, measured spacing, alignment, typography, touch targets, safe areas, states, axe-core, user journeys; Visual Quality, Usability and Consistency scored from evidence with coverage and confidence; verify replays the same routes and diffs screenshots; lists generic design tells (advisory, unscored). "Run PIXELCRAFT on this app" — [docs/pixelcraft.md](docs/pixelcraft.md), page at `/pixelcraft/` |

Designing or refining an interface (directions to choose from, a craft floor, motion, game HUDs inside their art direction) follows the on-demand `ui-design` skill, which always defers to the project's own art direction: [docs/design.md](docs/design.md).

For an opinion on a game's design, ask for a **Gameplay Design Review** (the on-demand `gameplay-review` skill): it plays the game, says what is fun, what repeats and what only that game has, and recommends one to three changes, or none when the game is done. When playing leaves a question (is one move always best, can the money be farmed, does the choice survive the shop, does the first minute teach?) it runs a small experiment on that game to find out. Advice only, never a required step ([docs/gameplay-review.md](docs/gameplay-review.md)).

What we borrow and what we make ourselves, with the optional tool that fits everyday motion to a game's own characters: [original art, shared foundations](docs/original-art.md).

When something works but isn't special, say so ("it feels flat", "make it a real leap"): the optional `flagship` skill films one real route through it, finds the one thing holding it back, makes one bold change there, and proves it on the same route ([what it did for SCRAP TIDE](docs/toolchain-evaluation.md#game-dev-skills-2026-12-creative-direction-adapted)).

ForgeCraft discovers and routes to them (`departments`, `department_route`, `department_run`). Docs: [docs/studio.md](docs/studio.md); how each tool was chosen, licensed and verified: [docs/studio-acquisition.md](docs/studio-acquisition.md). Proofs: `acceptance/studio/`. Test: `tests/test_studio.py`.

## One report across every department: "Run GITCRAFT report"

`Run GITCRAFT report` (or studiocraft `production_project_report`, or `python3 -m production project-report <project>`) builds one
report for a project from the latest results of every department: executive summary and health, department scorecards, blockers,
cross-department findings (corroborated, conflicts, dependencies, gaps), a P0–P3 action plan, changes since the previous report and
next actions. It is read-only, it refreshes the read-only analyses, and it never presents a department with no data as measured.
Reports are saved with a timestamp so later runs measure progress. Archived reports are published at `/reports/`. Docs:
[docs/report.md](docs/report.md). Test: `tests/test_report.py`.

## Game design intelligence: DESIGNCRAFT

DESIGNCRAFT (`gamedesign/`, a standalone product) reads a game repository read-only and assesses its *design*: levels, missions, story, progression and the combined player experience. Five departments do the analysis: LEVELCRAFT, MISSIONCRAFT, STORYCRAFT, PROGRESSIONCRAFT and EXPERIENCECRAFT. For every significant weakness DESIGNCRAFT writes three alternatives (conservative, ambitious, wild card), each grounded in the game's own content. It scores the design out of 100 with evidence levels, coverage and confidence, reuses PLAYCRAFT's play evidence, and keeps an append-only history. The web app, including a Design Lab, is at `/designcraft/`. `python3 -m gamedesign assess <repo> --record`. Docs: [docs/designcraft.md](docs/designcraft.md). Test: `tests/test_designcraft.py`.

## API Discovery

Describe a need, discover APIs, compare what is actually known about them, and get integration guidance: on the site at
`/apis/`, in Claude Code as studiocraft's `api_discovery_*` tools, or `python3 -m apidiscovery search "a free weather API for a mobile hiking app"`.
Built on the [public-apis](https://github.com/public-apis/public-apis) catalogue (MIT). Catalogue claims, checked facts and
unknowns (pricing, limits, reliability, licence) are kept apart, and there are no scores. See `docs/api-discovery.md`.

## Control room

`scripts/ui.sh` opens a local, phone-friendly web UI for every tool: health, discovery, MeshCraft pipelines, jobs with their retries, the versioned 3D library with fingerprints and verified exports, and routing advice. It listens on 127.0.0.1 only, needs its one-time link, and acts only through `scripts/mcp.sh`, so the sandbox and guard apply. See [docs/ui.md](docs/ui.md).

## Use GITCRAFT in every project (global install)

### Fresh cloud environment (recommended)

Paste this one line into the environment's **Setup script** (cloud environment menu in the session's title bar ▸ Edit ▸ Setup script). It is the whole script: nothing else belongs after it.

```
curl -fsSL https://raw.githubusercontent.com/scottyfncodes/GITCRAFT/main/scripts/setup-env.sh | bash
```

Every new container in that environment runs it before Claude Code starts, so **every session, in any repo (or none), starts with all ten servers connected** and the GITCRAFT instructions loaded. Nothing has to be attached.

**Setup always finishes fast.** A setup script that runs past its time limit is stopped mid-step (exit code -1) and everything after that step never runs, so setup is kept small on purpose. Measured on a new container with cold caches: **about 30 seconds** (28–33 s over three runs) (`python3 tests/test_setup_guard.py --timed` fails above 60).

| During setup | |
|---|---|
| Installed | the seven ArtCraft tools (prebuilt, checksum-pinned, 17–40 MB each: one 204 MB fetch, about 8 s), the Studio core runtime, the runtime copy, registration of all ten servers, the instructions, skills and session hook |
| Never installed | any 3D component: Blender (MeshCraft, ForgeCraft), Meshroom, TripoSR, Hunyuan3D. No 3D capability probe or report runs |
| Size guard | nothing over ~100 MB is downloaded (`GITCRAFT_SETUP_MAX_MB`). A step over the limit is skipped with one line (`gitcraft: setup skipped …`, also in `~/.gitcraft/logs/setup-skipped.log`) and setup carries on |
| Left to the first session | the Studio voice model (~130 MB): the session hook installs it in the background, and `audiocraft_voice` sees it on its next call |

The guard also covers lines a setup script runs *after* this one (for example an old `install-3d.sh meshroom` or `install-studio.sh music`): until the first session starts they print their one line and exit 0 instead of downloading. `GITCRAFT_SETUP=0` in front of a command turns the guard off for it.

**3D is on demand.** MeshCraft and ForgeCraft are registered by setup and connect in every session, each listing one status tool. A session whose work needs 3D installs it itself, when it needs it (the global instructions tell Claude to):

```
~/.gitcraft/runtime/scripts/install-3d.sh             # Blender for MeshCraft + ForgeCraft (~400 MB, a few minutes)
~/.gitcraft/runtime/scripts/install-3d.sh meshroom    # + photogrammetry (~1.2 GB), only when a task needs it
~/.gitcraft/runtime/scripts/install-3d.sh ai weights  # + TripoSR / Hunyuan3D runtimes and weights, only when a task needs them
```

When the install finishes, the two servers announce their full tool lists (`tools/list_changed`) and the running session picks them up, with no `/mcp`. It prints a one-line capability summary once (`gitcraft-3d: ready: …`); the full table is in `doctor.sh`. A container is new each time, so a session that never touches 3D never pays for it.

| `GITCRAFT_MESHCRAFT` | Blender installed | 3D servers registered |
|---|---|---|
| `0` (default) | on demand: `scripts/install-3d.sh` in the session that needs it | yes (they wait for the install) |
| `later` | in the background when a session starts (`GITCRAFT_GLOBAL_HOOK=0` leaves the hook out) | yes |
| `1` | with `scripts/install.sh` (CI, a workstation); skipped by the size guard inside a setup script | yes |
| `none` | no | no |

`tests/test_mcp_deferred_session.py` proves the hand-over with real Claude Code sessions: a session that starts without Blender connects both servers, gains MeshCraft's tools when Blender lands mid-session and runs a Blender tool, and a fresh session runs everything in-process. `tests/test_global.sh` runs the whole path in a fresh HOME: fast setup with no 3D, then the on-demand install, then real 3D work from another project.

**Studio departments in setup.** StudioCraft installs after the seven 2D tools are registered, so a slow or cut-off Studio install never leaves them out; the user-level SessionStart hook finishes an interrupted Studio install and the voice model in the background at the next session. Each Studio download step has a time limit (`GITCRAFT_STUDIO_STEP_TIMEOUT`, default 120 s), since one run lost 5.5 minutes to a stalled pip download; a step that hits it is retried by the hook and doesn't fail the setup.

| Variable | Effect |
|---|---|
| `GITCRAFT_STUDIO=0` | no Studio departments |
| `GITCRAFT_STUDIO_VOICE=0` | no voice model (`audiocraft_voice` reports blocked) |
| `GITCRAFT_OPENGAME=0` | leaves out the `opengame-characters` server (OpenGame's free rigged 3D characters, for prototypes and reference; a remote third-party MCP) |

Other large runtimes are on demand in the same way, in the session that needs them: `install-studio.sh mocap` (`animcraft_mocap`, ~440 MB), `install-studio.sh music` (ACE-Step, ~10 GB). An action that needs one reports `blocked` with the command.

**Staying current, deliberately.** New code never runs on its own. At session start the user-level hook only
*fetches* `~/.gitcraft/repo` in the background and, when `main` has moved, says so ("an update is available");
nothing is checked out or run. A person applies it with `~/.gitcraft/gitcraft-update`, which lists the new
commits and the security-relevant files they change and installs only with `--yes` (only commits on `main`;
`--rollback --yes` goes back; `~/.gitcraft/logs/update.log`). For a fixed version in a cloud environment, pin both the bootstrap and the
installed commit with the line `scripts/setup-pin.sh <commit>` prints (docs/install.md, "Pinning a cloud environment"). `GITCRAFT_AUTO_UPDATE=1` restores the old
unreviewed pull-and-run at session start (not recommended: docs/security.md, "Updates and binaries"). The hook
also finishes a mocap install that stopped part-way.

### Workstation

Run the same line once in a terminal. `~/.claude.json` and `~/.claude/` persist, so every later session in every project inherits it; run it again to update. Requirements: Linux x86_64 (prebuilt binaries), Python 3 (3.11/3.13 for MeshCraft), Node/npm (optional, for the 3D engine check), Linux 5.13+ for the kernel sandbox.

### What the setup installs, and how Claude Code finds it

| Piece | Where | Purpose |
|---|---|---|
| GITCRAFT clone | `~/.gitcraft/repo` | Source the setup installs from (`GITCRAFT_REF=<branch>` for another branch, `GITCRAFT_REPO_URL` for a fork) |
| Tool binaries, Studio runtime | `~/.gitcraft/bin`, `~/.gitcraft/studio` | The servers setup installs (Blender goes to `~/.gitcraft/meshcraft` when a session installs 3D) |
| **Runtime** | `~/.gitcraft/runtime` | Copy of the launcher, guard, sandbox and tool code. The servers start from here, never from a checkout, so they work when no GITCRAFT checkout exists |
| **MCP registration** | `~/.claude.json` → `mcpServers` (user scope) | Claude Code connects user-scope servers in **every** project. Each entry runs `~/.gitcraft/runtime/scripts/mcp.sh <tool>` |
| **Global instructions** | a managed block in `~/.claude/CLAUDE.md` | Loaded in every project: opens with Creative Intention (what the work is for, before which tool makes it), then: consider GITCRAFT for creative work, pick tools that fit, hand files between them, integrate into the current project, validate, keep projects isolated. Your own text in that file is kept |
| **`gitcraft` skill** | `~/.claude/skills/gitcraft/` | The tool-selection guide Claude loads on demand |

Project configuration still wins: a project's `.mcp.json`, `.claude/settings.json` and `CLAUDE.md` work as before, and a project-scope server with the same name overrides the user-scope one. GITCRAFT adds nothing to your projects.

**Project isolation:** each tool's kernel sandbox is limited to the session's workspace (in cloud sessions, the project folder; in multi-repo sessions, their parent folder; on a workstation `$HOME` unless you set `GITCRAFT_ROOTS`), so it cannot write into GITCRAFT or other folders. GITCRAFT registers the tools with no environment variables of their own and the sandbox gives them no network, so they cannot send a project's files or secrets anywhere; the instructions also tell Claude never to pass one project's secrets or private paths into work for another. The global instructions tell Claude to land outputs in the current project's asset folders, never overwrite assets without a reason, and follow the project's art direction.

### Verify

```
~/.gitcraft/runtime/scripts/doctor.sh      # tools, registration (all from the runtime?), instructions, skill, sandbox
cd <any project> && claude mcp list         # ten *craft servers: Connected
tests/test_global.sh                        # full cross-repository acceptance test (fresh HOME + separate project)
```

In a session, `/mcp` lists the servers; asking Claude "which GITCRAFT tools and skills do you have?" should name the ten servers and the `gitcraft` skill.

### Troubleshooting

| Symptom | Fix |
|---|---|
| No `*craft` tools in a session | `~/.gitcraft/runtime/scripts/doctor.sh`. Not installed: run the setup line. Installed but the session started first: `/mcp` to reconnect, or a new session |
| Cloud: tools gone in a new session | The container is new; the setup script isn't set for that environment. Add the line above to its Setup script |
| `doctor` says registrations are not from the runtime | They point at an old checkout: `~/.gitcraft/runtime/scripts/install-global.sh` (or any checkout's `scripts/install-global.sh`) |
| One tool missing | `~/.gitcraft/repo/scripts/install.sh <tool>`, then `/mcp`. `cat ~/.gitcraft/logs/install.log` shows why it failed |
| `GITCRAFT policy:` refusal | The file is outside the workspace: copy it into the project rather than widening `GITCRAFT_ROOTS` |
| LightCraft says its library is open elsewhere | Another session holds the shared library; the launcher now gives this project its own (`~/.gitcraft/lightcraft-libraries/`). Set `GITCRAFT_LIGHTCRAFT_LIBRARY` to choose one |
| Don't want the global instructions | `GITCRAFT_GLOBAL_INSTRUCTIONS=0` when running the setup, and delete the GITCRAFT block from `~/.claude/CLAUDE.md` and `~/.claude/skills/gitcraft` |
| Setup script timed out (exit code -1) | Something large ran inside it. Replace the whole script with the one line above: it never downloads 3D or anything over ~100 MB, and finishes in about half a minute |
| MeshCraft or ForgeCraft lists only a status tool | 3D is on demand: `~/.gitcraft/runtime/scripts/install-3d.sh` in that session |
| Setup script failed when the container was built | Its output is in `~/.gitcraft/logs/install.log`; fix the cause and edit the environment's Setup script. New sessions run the fixed script |

## Security

Every tool runs in a Landlock kernel sandbox: it can only read and write your workspace roots and its own state folder, and has no network. A guard in front of each server gives readable refusals and keeps an audit log with file hashes of every handoff. See [docs/security.md](docs/security.md).

## Cost

Every tool GITCRAFT installs or calls is free, with licences that allow commercial use of what you make; paid or
restricted options (GPU tools, Hunyuan3D, a paid Claude session in CI) are opt-in. The audit and the watch list
of places where free could turn into paid: [docs/costs.md](docs/costs.md).

## Manual commands

```
scripts/install.sh            # install anything missing
scripts/install.sh --update   # pull the latest builds
scripts/install.sh --source   # compile from source instead (slow, needs crates.io)
scripts/mcp.sh photocraft     # start one server by hand (sandboxed)
scripts/doctor.sh             # health report
tests/test_policy.py          # end-to-end security test
tests/test_meshcraft.py       # MeshCraft pipeline + sandbox test
tests/test_forgecraft.py      # ForgeCraft: routing, delegation to MeshCraft, jobs, library, refusals
tests/test_global.sh          # global install used from a separate project
scripts/install-global.sh     # refresh the runtime, user-scope registration and global instructions
scripts/ui.sh                     # the GITCRAFT control room (all tools, incl. ForgeCraft) on 127.0.0.1
```

Files are limited to `$GITCRAFT_ROOTS` (default `$GITCRAFT_ROOT`: `$HOME`, or the session workspace when it is outside `$HOME`), enforced by the kernel sandbox. Set them before starting a session to narrow or widen that.

When this repo is the session's only repo, its SessionStart hook also installs anything missing and refreshes the runtime, registration and instructions from this checkout. With several repos attached the hook doesn't run (the session starts in their parent folder); the global install above covers that case.

## Credits

All seven apps are by the ArtCraft team, MIT or Apache-2.0. This repo only builds and wires them up.

## Licence

The source code is MIT ([LICENSE](LICENSE), © 2026 scottyfncodes). The MIT licence does not cover the generated and
captured asset files in this repository (acceptance outputs, run evidence and screenshots). Those were audited for
provenance and are **not licensed for redistribution** until their rights holder records a licence; the audit and the
per-file inventory are in [docs/licensing.md](docs/licensing.md). Third-party components keep their own licences.
