---
paths:
  - "scripts/**"
  - ".github/**"
  - "global/**"
  - "ui/**"
  - "gitcraft3d/**"
  - "studio/server.py"
  - "forgecraft/server.py"
  - "meshcraft/server.py"
  - "production/approvals.py"
  - "tests/test_*setup*"
  - "tests/test_global.sh"
---

# Launcher, install, servers, security, releases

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
- `node tests/test_motionfit.mjs` must pass after any change to `global/skills/gitcraft/scripts/motionfit.mjs` (docs/original-art.md): Node only, no dependency, it never
  writes to the character, and it stays optional: no server, gate, score, criterion or production task uses it. Never commit a motion library, a clip made from one, or any
  third-party character (the Ajian AC02 character never enters this repo or a pipeline at all).
- Tool list lives in `scripts/tools.sh`; the workflow matrix and
  `scripts/mcp.sh` need updating to match if you add one.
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
- Don't commit binaries to `main`. The workflow owns the `bin` branch.
- Release safety (`.github/workflows/build.yml` builds and gates, `.github/workflows/publish-bin.yml` publishes, docs/install.md "Releases"):
  `bin` changes only when a reviewed `scripts/bin.sha256` naming a green main build lands on main. The seven CLIs are published to `bin` only after `scripts/release-gate.sh`
  passes on exactly those binaries (all seven built, glibc ≤ 2.39, and a fresh install of them by `tests/test_global.sh` with
  every check passing and the installed binaries byte-identical to the candidates); only from `main`, and anything else leaves
  `bin` untouched. Never weaken the gate, carry an older binary into a release, or publish from a pull request. Prove a gate
  change with its self-test (`gate_selftest: glibc | broken-binary`). Heavier suites not in `tests.yml` run in `nightly.yml`.
