---
name: produce
description: "Run GITCRAFT": the one entry point for any project. Use when the person says "Run GITCRAFT" (or "run gitcraft on …"), pastes a prompt or idea, describes an app/game/site to build, links a GitHub repository (github.com/owner/repo), or points at an existing project and wants it continued, finished, updated, fixed or reviewed; for a whole game, app, site or asset pack from one request ("build a polished mobile-first game with sound, levels and deployment"); for "run the production", "continue the production"; and for "Run GITCRAFT report". It reads the project's state, picks the workflow, preserves existing work, plans and gates every department and writes the acceptance report. Not for a single asset (use the gitcraft skill).
---

# One request → a finished product

The person should not have to pick tools, order them or coordinate departments. The Production Director does that. You do the
work only you can do (the ideas, the code, the looking and the playing), and you never claim anything that was not measured.

**The bar.** Every check passing means it works. It does not mean it is good. The time you save on process goes into the look and
the play: open what you made, at phone size, and play it until you would send it to someone. Generic is a defect.

## "Run GITCRAFT" (start here, always)

`production_start {text: <exactly what the person said>, project: <the session's repository folder, if any>}` works out the rest.

| It returns | You do |
|---|---|
| a new idea at `decisions` | the loop below |
| an existing project, with `understanding` | read [references/existing.md](references/existing.md) before anything else |
| `status: "report"` | the read-only report ("Run GITCRAFT report"): [references/existing.md](references/existing.md) |
| `status: "direct"` | one step per named asset: call each tool, look at or listen to the output, hand the files over. No production around an asset |
| `needs_checkout` | attach (`add_repo`) and clone the repository where it says, call again with `project`. Never ask the person to clone |
| `needs_input` | ask its one question |

## The loop

1. **Decide.** Show the Decision Room in plain words: each question, your recommendation, the trade-off. Record answers with
   `production_decide {answers}` and approve with `{approve: true}` **only when the person has approved**. A complete master prompt that
   says to proceed is approval of the recommended defaults: say which ones. If the reading is wrong, `production_revise {overrides, reason}`.
2. **Run.** `production_run {production}` runs everything that is ready, in parallel, and stops when it needs you (`awaiting_agent`), a
   person (`needs_approval`), or is done.
3. **Work orders.** For each `awaiting_agent` task open its `WORK_ORDER.md` (path in `production_status`): what to make, the inputs, the
   expected files. Do it in the project, commit on a feature branch, then `production_submit {production, task, files: [absolute paths], notes}`.
   A rejected submission says why and stays open. Do all the open orders you can before running again.
4. **Report.** `production_report`: every criterion with its evidence. Say READY only when it says READY. Finish with the live link (or how to
   open it), what is still weak, and the questions listed under **Needs a person**.

Productions persist (`production_list`). After an interruption, `production_run` again; never start a second production for the same work.

## Making a game (or an app) that is worth having

1. **Pictures first.** `design.styles`: six to eight atlas looks rendered as THIS product's key scene. The person picks (one, two as "a,b", or
   "surprise"). `design.designs`: three designs of the real first screen at 390x664, full screen and desktop, a play frame for a game, app icon options from each.
   They must be three compositions, not three colourways: compare them at 120 px in grayscale
   (`python3 -m production same-picture a.png b.png`). The person picks the look and its icon together (`choice: "a:<icon>"`, `note`: what they liked
   in the others, or "call it Dusk" to name it). Record picks with `production_approve {task, choice, note}`. Show the pick page as a published page or
   attached images, never a local path. Ask exactly these two visual questions and no third. Never pick for them, unless the request itself hands the choices over
   ("you decide", "surprise me"): then the Director takes the recommendation, records whose words allowed it, and goes on; show the pages anyway.
2. **Direction.** `design.direction`: `direction.json` before any code: one idea the look comes from, a palette with jobs, and for a game the loop, feel numbers, a
   response for every event, the curve, how long a run should last for a new and a practised player, and its own sounds and music.
3. **Build.** A new game starts from a working one: `rules.js` (pure, seeded), `view.js` (drawing), `game.js` (states and answers), `kit/` (fixed
   timestep, input, feel, audio). Keep the split, replace the toy completely, write its own bots. Run `node tests/playthrough.mjs` while you build.
   Write `tests/gitcraft.features.json`: one check per planned feature, ending in what a person sees.
4. **The play pass** (`play.tune`). The bots have already played the build: read how long lives last and what ends them. Then watch it
   (`?bot=new`, `?bot=practised`), look at the frames around the first input, a reward, a near miss, the fail and the retry, and change what is dull, unfair or unanswered.
   Change the rules before the numbers. Never bend the bots to reach a number, and never call it fun: that is a person's to say.
5. **Moments and the visual review.** Each signature moment is its own work order. `review.creative`: open every capture of every shot, every round; answer the
   four checks; judge each moment from its before, peak and after frames at phone size. Gaps become work orders, at most two rounds.
6. **Checks.** A failed check becomes a `fix.<check>.r<n>` order with what was measured; fix the cause, and the check runs again. Never weaken a gate, edit a measurement or skip a
   check to get green. After the last round it stays failed and the report says NOT READY: tell the person what remains.

**Pasted images:** save them yourself (`python3 -m production reference <project> <image> --note "<what they said>"`) and say where; if there is no file to
copy, ask for it.

## Shipping

Routine work runs to the end without check-ins: PR, merge, deploy, verify, report. Read [references/shipping.md](references/shipping.md) before the first
merge or deployment. In short: merge only with `python3 -m production merge-gate <project> <pr> --merge --wait 1800` (never a bare merge call, no override); never make branch protection or
any other repository setting a prerequisite; prove a deployment with `python3 -m production verify-live <production> <url> --commit <deployed sha> --submit`. You can never approve
infrastructure or a non-routine deployment.

## Rules

- The person's words go into `production_start` whole. Don't run departments by hand for work the production covers; add an `extra_tasks` entry.
- The approved blueprint is settled. A material change (scope, platform, features, icon, standard) goes through `production_revise` and waits for the person.
- Never write assets into another project, and never overwrite a different existing file without approval.
- The app icon is distinctive at 32 px, has no tiny text or screenshots, and is this product's own. The quiet "by HaveAnApp" byline (`data-haveanapp`) sits in a footer, About,
  title or pause screen, never in the icon.
- Add no gate or approval step of your own. Bring the person genuine risks and consequential decisions, not operational detail.

Changing the plan, retrying a check, Recon, a backend: [references/plan.md](references/plan.md).
