# An existing project

It was read without being changed: `maturity` (partial / nearly complete / finished), `kind` (game / app / site / tool), `confidence` and the
evidence. `understanding` names the **assignment** and the words that decided it, what is preserved, what "done" means and how it is
proven. Say that reading back to the person in a line, with the Discovery Report's state and inventory in a few more.

| Assignment | Asked like | What happens |
|---|---|---|
| **continue** | "keep going", or nothing asked of a partial project | finish the unfinished features, most important first; never rebuild what works |
| **complete** | "finish it", or nothing asked of a nearly complete one | genuine blockers and completion criteria, then final verification |
| **feature** | "add dark mode" | only the named change and the fixes it needs (a finished project with nothing asked gets one question) |
| **repair** | "it's broken", "the player falls through the floor" | the defect and a regression check; nothing else |
| **redesign** | "redesign it", "it looks dated" | the look only. PIXELCRAFT measures before; `design.direction` decides the new look; it must not regress against the baseline |
| **gameplay** | "it's boring", "the controls feel floaty", "too easy" | the play only. PLAYCRAFT plays it before the change; `design.direction` names the cause; the same probe verifies after |
| **polish** | "polish it", "make it better" | the same product executed better: both comparisons, no new features, no redesign. If the same complaint outlived an earlier polish pass, the `flagship` skill finds the ceiling (optional) |
| **integrate** | "make an explosion sound and put it in the game" | the department makes the asset, it is wired in beside what exists |
| **audit** | "review it", or any question ("is this any good?") | measured and reported; nothing changes, no work order |
| **rebuild** | "start over", "rewrite it in Phaser" | nothing until the person answers what may be thrown away and what carries over |

- Saves, levels, assets and engine stay as they are in every assignment unless the Decision Room approves otherwise.
- **No** scaffolding, redesign, migration, rebranding, HaveAnApp credit or new icon unless the person approves it in the Decision Room.
  `qa.preserve` measures this after the build (nothing deleted, secrets / CI / deploy untouched, game assets unchanged, every save key still used).
  Approved exceptions: `production_revise {overrides: {mode: {allow: [paths]}}}`.
- An existing identity with no new look asked for skips both visual picks; a redesign starts with them.
- When you can read the repository's open issues, pass them: `production_start {text, project, issues: [{number, title, labels}]}`.
- A tool (CLI, library, script) gets no icon, credit or interface audit; `qa.tests` runs its own tests.
- Readiness gaps you notice outside the assignment (`~/.gitcraft/runtime/docs/app-standards.md`, "Production readiness") are reported, not built. The exception is what your
  own change touches: a new payment, account or data feature ships with its row done.
- Deliver in the project's own way: its branch and PR conventions, its CI, its deployment.

## "Run GITCRAFT report"

`status: "report"`: one read-only report from the latest analysis of every department, saved as report.json / .md / .html. Direct tool:
`production_project_report {project, refresh: quick|full|none}`. Show the summary and the report.html path. Lead with `evaluation.state`: **VALID** has an overall
score; **PARTIAL** and **INVALID** have none, so quote none (no mean, no earlier number) and say what was not evaluated and why. A failed evaluator
(`evaluation.evaluator_failures`) is a fault in GITCRAFT's tooling, never a problem with the project. Never present a department with no data as measured. `docs/report.md`.
