# Merge, deploy, verify

**Merge** only through the gate, from your shell, never a bare merge call:
`python3 -m production merge-gate <project> <pr> --merge --wait 1800`. It reads GitHub's record of the PR's head commit and merges, pinned to that commit, only when every
check has passed, none is running, and every check the last merged PR ran that applies to this one has reported (a workflow whose path filter leaves this PR out is not waited for). A refusal is final until the cause is fixed: there is no
override, and `--removed <check>` is only for a check the PR itself deliberately deletes. The gate needs no repository setting: never make branch protection, a ruleset, an environment
or a permission a prerequisite, and never hand the person a settings checklist for routine work. When a setting cannot be written, get the same protection another way.

**A routine release needs no approval from anyone.** When the blueprint says deployments are automatic and the project's own pipeline deploys what
merges, `release.deploy` arrives as a work order once every gate has passed. Merge with green checks, then
`python3 -m production verify-live <production> <url> --commit <deployed sha> --submit`. It is accepted only when GitHub shows that commit on the default branch with every check passed and the live URL serves that build (every
asset the page loads, icons, Pulse, phone and desktop in Chromium). Never ask the person to approve a routine release, and never call one approved.

- A login wall or an older deployment fails: fix the deployment, never the check.
- A host the sandbox cannot reach is UNVERIFIED, not a defect: say DEPLOYED · VERIFICATION INCOMPLETE, never READY and never NOT READY for it.
- Never say done or live without the report's evidence. Give the PR link, the live URL and the look page.

**When a live release is broken**, restore first and diagnose second: revert the pull request, merge the revert through the gate and run `verify-live` on it. That is a routine
release, unless the revert itself changes a schema or a deployment setting. A revert does not undo a database migration: when the previous code could not run on the new schema,
work out the way back before shipping. Restoring data, or promoting an older deployment by hand, is the person's decision: give them the exact step.

**Everything consequential waits for the person** (infrastructure, new hosting, `backend.provision`, a changed deployment setting, a secret, a database schema, paid
services). You can never approve these and `production_approve` refuses. The task's reason says how: start the project's `gitcraft-approval.yml` run, the person
approves it in GitHub, then `python3 -m production approve-external <production> <task> --run <url>` (verified against GitHub).

**Other approvals** (`needs_approval`: replacing an existing asset, `icon.select` in older plans) are the person's: show them what would change, or the comparison sheet with your
recommendation, and call `production_approve` only with their answer. Declining with their note asks for new options.
