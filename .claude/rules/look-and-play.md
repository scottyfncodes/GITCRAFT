---
paths:
  - "production/visual.py"
  - "production/atlas.py"
  - "production/direction.py"
  - "production/planner.py"
  - "production/builtins.py"
  - "production/kit/**"
  - "production/creative.py"
  - "production/vision.py"
  - "studio/core/shots.py"
  - "studio/core/web/**"
  - "studio/departments/testcraft/**"
  - "acceptance/visual/**"
  - "global/CLAUDE.md"
  - "global/skills/**"
---

# Visual direction, the play pass, Creative Review, design guidance

- `tests/test_visual.py` must pass after any change to `production/visual.py`, `production/atlas.py`, `production/kit/atlas/`, the
  plan v3 graph (`planner._visual_v3`), the visual builtins (`style_pick`, `design_pick`, `visual_moments`, `visual_pack`, `visual_gaps`,
  `visual_look`), `engine._expand`, the shot list (`studio/core/shots.py`, `studio/core/web/shots.mjs`, TestCraft `shots`, PIXELCRAFT and
  PLAYCRAFT `shots`) or `acceptance/visual/` (docs/visual-direction.md). The person makes exactly two visual picks (style, design), or hands both over in
  so many words in the request ("you decide", "surprise me": `intake.DELEGATED`; the pages are still made and the pick is recorded with those words), and the
  build waits for the design pick; the app icon is chosen on the design pick page with the look (never a third approval, never chosen
  silently); three designs differ in composition AND type AND palette and no two titles or play frames read as the same picture at 120 px
  in grayscale (`visual.same_picture`; never loosen `SAME_PICTURE` to let a set through); every design is also drawn at the real phone
  browser size (390x664); a pick is never made silently; the atlas is a menu, never a house style; a shot that was not reached is
  never judged or cited; a signature moment is captured and judged as a sequence (before, peak, after), and one that does not read as an
  event is a work order; the fail shot is the instant of failing, never the results screen; the review answers its four checks for every
  shot every round, and after fixes answers every earlier gap; the automatic visual review runs in every production with an art direction and its gaps become work orders (at most
  two rounds, then listed for the person with the screenshots), but no visual task ever carries a criterion, a release gate or a score, and
  no existing score's method changes; v1 and v2 records keep their graphs.
- The play pass (plan v3, new games only: `play.runs` → `play.tune` → `qa.runs`) must keep passing `tests/test_visual.py` and `node tests/playthrough.mjs` in a fresh copy of
  `production/kit/starters/canvas-game` (`tests/test_gaps.py` plays it): its numbers are advisory, carry no criterion and never claim fun; bots are never tuned to reach a target;
  the starter's rules.js is a toy that a build must replace; a new game's sounds and music come from its direction (`play.sounds`, `play.music`), never from genre defaults;
  an unnamed product never shares another unnamed product's folder, and it is named with the design pick. Existing games and v1/v2 records get none of this.
- `tests/test_creative.py` must pass after any change to `production/creative.py`, `production/vision.py`, the Creative Review parts of
  `project_report.py`, the `production_vision`/`production_creative` tools or `global/skills/creative-review/`. A Creative Review is advisory
  judgement: it never changes a department score, the overall score or confidence, a release gate, the Director's verdict, P0–P3, the technical
  top three or a trend; the person-asked review is run only when a person asks (the automatic in-production visual review of plan v3 runs by
  itself and turns gaps into work orders: tests/test_visual.py); "observed" needs a cited capture; fun or engagement is only ever a playtest hypothesis;
  a review is current only for its commit, vision version and evidence fingerprints; never rewrite `history/vision/` or `history/creative/` (`docs/creative-review.md`).
- The Gameplay Design Review (`global/skills/gameplay-review/`, `docs/gameplay-review.md`) is optional advice in one short file plus a drawer of experiments: only when a
  person asks, played before judged, at most three changes and often none, never a score, criterion, gate, production task or edit to a game. Its
  text is GITCRAFT's own: nothing copied from the unlicensed references it was inspired by (docs/toolchain-evaluation.md).
- The experiments (`gameplay-review/references/experiments.md`, also used by `playcraft` and `flagship`) are chosen by the session from what one game made it
  suspect, usually one or two and often none. They never become a checklist, a genre-to-test table a tool runs, a criterion, a gate or a production task;
  a bot's result is never written up as what people can do or enjoy.
- Neither ever recommends progression, an economy, a longer loop or replay because a game lacks one. Those questions are for games that already promise
  them; a game that ends, a story and a cozy place are whole without.
- Creative Intention opens `global/CLAUDE.md`, ahead of the tools, so every project has it. It is the person's own text: change its words only when
  they ask. It is a philosophy: no checklist, criterion, score, gate, work order or skill is ever made from it.
- Design guidance lives in the on-demand `ui-design` skill (`global/skills/ui-design/`, `docs/design.md`); the project's own art
  direction always outranks it. Keep its SKILL.md short and its phase guidance in `references/` (loaded only when used).
- The `flagship` skill (`global/skills/flagship/`) is optional craft guidance a session chooses: no production task, gate, criterion, score or
  agent may ever depend on it, and it is measured by its films, not by its rules (docs/toolchain-evaluation.md).
