---
name: gameplay-review
description: Gameplay Design Review of a game, only when asked - "is this game done?", "what's missing?", "what would make it more fun or deeper?", "why does it get boring?", "should I add this mechanic?". Plays the game first, then says what is fun, what repeats and what makes it unlike any other game, and recommends one to three changes specific to it, or none when it is already complete. Advice only; never scores, gates or edits. To measure, score or fix how a game plays, use `playcraft`.
---

# Gameplay Design Review

An opinion worth having about one game: played first, short, specific, and willing to say "leave it alone".

It runs when a person asks and ends with advice. It changes no code, gives no score, is never a required step in a
production, and holds nothing up. PLAYCRAFT measures how a game plays and carries out improvements; this decides whether
the *design* needs any, and which.

## 1. Learn what the game is trying to be

Read the README, `CLAUDE.md`, design docs and the approved vision if there is one (`production_vision`). Write down:

- **The promise**: one sentence, in the creator's terms, of what playing it should be like.
- **The refusals**: what the game has decided not to be ("one button", "nobody is ever out", "no second screen"), and
  ideas already tried or turned down (docs, commit history). These are design decisions, not gaps.
- **The session**: how long one sitting is meant to last, on which device, in what mood.

Judge the game against this, never against its genre's usual feature list. A small game is not an unfinished big one.

## 2. Play before you have opinions

Run the real build at phone size, unless the game is not meant for phones. Read the rules in the source to explain what you saw, not instead of
seeing it. Three sittings, each with a different intention:

1. **Newcomer.** No reading ahead. Note when you first understood the goal, first made a choice, first failed, and
   whether you knew why.
2. **Trying hard.** Play for the best result you can get. Note what you got better at, and when you stopped learning.
3. **Trying to get away with it.** The laziest or safest line that still works. If it does as well as playing properly,
   the choices are decoration.

Drive it with whatever reaches real play: `playcraft_play` or `testcraft_play`, a short Playwright script, the game's own debug
hooks, bots or simulation. Look at the frames: a script that sat on a menu played nothing. Bots answer "how long does
a run last" and "which line wins", under two conditions: run enough to trust the answer, and **a bot says nothing about
a system it ignores**. One that never touches the pickups cannot show that pickups are pointless; send one that does.

Mark every claim **played** (you saw it), **simulated** (bots or numbers), or **read** (source only). You can observe
choices, pacing, variety and mastery; you cannot observe that a person enjoyed it. Say where you think the fun is and
why, and name the one thing only a person playing can settle. Say which parts of a long game you did not reach. If you
could not reach real play at all, say that and stop: no recommendations from source alone.

**Settle what you only suspect.** If a suspicion is left open and its answer would change your verdict, choose the experiment that fits this
game from `references/experiments.md`: a choice that isn't one, a move that beats everything, a cheap death, a money loop, upgrades that buy the choice away, a first minute that
doesn't teach, physics that shift between phones, a system that may not earn its place. Usually one or two; none when nothing is open.

## 3. Trace the loop

Describe it at three distances, one line each: **the moment** (seconds), **the run** (one sitting), **the return** (why open
it again; an ending that lands is a complete answer). For each: what the player decides, what they put at stake, and what is
different afterwards.

Then look at the joins. A game can be good at every distance and still not carry anyone from one to the next.

- **What does finishing hand you?** Take the last three things completed (a job, a wave, a room, a purchase). What could the player
  do, reach or wonder about afterwards that they could not before? A story answers with a question, a cozy game with a place
  that stays changed. The same list and a bigger number is the weak answer.
- **Where does the reward land?** Follow each kind of reward to the next decision it changes, in the rules, not in its description. One that
  changes none is a keepsake: lovely when it is offered as one, a broken promise when it is sold as help.

Then find the **flat stretch**: the first point where the next minute would be the same as the last. Give its time.
Some games never need a later minute to differ; the promise decides.

## 4. Ask what the promise depends on

Only those, never the whole table. A question that finds nothing gets no mention, and a "no" is only a problem when
the promise needed a "yes".

| About | Ask of this game | Weak when | Fine without it when |
|---|---|---|---|
| **The act itself** | Cover the score, the pay and the unlocks: does the main action still answer you, and does doing it well look or feel different from doing it badly? | The payout is the only part that notices you | It is a quiet ritual, or a kind game where every try comes out right |
| **Agency** | Could two players reach the same place and differ because of what they chose? | Outcomes would be the same if the player had not been there | It is a ride or a story, and says so |
| **Meaningful choice** | At the last three decisions, was the best answer different each time, and could you tell why? | One option is always right, or you are guessing | One perfect action is the whole point |
| **Risk and reward** | Can a player choose more danger for more gain, and back out? | Danger only happens *to* them, or the greedy line is free | The promise is calm |
| **Mastery** | What does run 20 do that run 1 could not, with nothing unlocked? | Numbers improve, the player does not | It is played once |
| **Progression** | What is new to *do*, not just to own, and is the game's main choice still a choice once everything is bought? | Rewards are bigger counts of the same thing, or they buy the best decision away | Skill, company or simply reaching the end is the progression |
| **Tension and release** | Where does it tighten, where does it let go, and does the player feel the difference? | One constant pitch, however loud | Stillness is the mood |
| **Replayability** | What makes the second run a different story? | Only the score changes, and nobody chases it | It has an ending and earns it |
| **Emergence** | Do two rules ever combine into something nobody scripted? | Each system works in its own lane | The design is authored, puzzle by puzzle |

## 5. Name the 1%

Most of any game is shared with its genre. The 1% is the part nobody else has, and it is where the best improvements come from.

- Finish "the game where you ___" with something the player **does**. If only the theme makes it unusual, look for the
  rule the theme almost became.
- Take it out in your head. If the game still works, it is a coat of paint so far; if it collapses, that is the identity.
- Follow it to the end. How much of a run touches it? Does it still matter late, and on the hardest setting? **Does a
  good player use it more than a beginner, or learn to ignore it?** A signature that fades as players improve is the most
  valuable thing a review can find.

## 6. Decide: leave it, sharpen it, or rethink it

- **Leave it.** The promise is kept, the loop holds for the session it was built for, and nothing the promise needs is
  weak. Say it is complete, say what to protect, recommend nothing. Zero is a real answer; never pad it with polish.
- **Sharpen it.** The core works and something specific holds it back. One to three changes, usually one.
- **Rethink it.** The moment-to-moment loop itself does not hold. Rare; needs evidence from play. One recommendation, about the core only.

## 7. Recommend, at most three

Start from the flat stretch and the 1%, and look for a change that uses rules the game already has. Prefer, in this order:
**connect** two existing systems, **retune** one, **replace** something weaker, **remove** something, and only then **add**
(count first what it multiplies: every character, level and screen it must work with).

**Try it before you say it.** When the game has a bot, a simulation or a config file, make the smallest version in a
throwaway copy outside the project, run the same experiment again and see whether the thing you complained about moves. If it does not, drop the idea
and say so; the obvious fix is often wrong. Never leave a change behind in the game. When it cannot be tried cheaply, call
the recommendation untested.

Drop any idea that fails one of these:

- **Only here.** If the sentence would suit another game unchanged, it is generic. Rewrite it from the 1% or drop it.
- **Deeper, not wider.** It makes existing choices matter more, without a new screen, currency, or thing to explain.
- **Worth it honestly.** The player would still like it if they knew why it was there. No streaks to protect, daily chores,
  waiting timers, paid luck, staged near-misses or guilt.
- **At home on a phone.** It keeps the game's own grip (one thumb or two), adds no button unless one goes, asks for no
  precision a finger hides, reads at arm's length and survives being put down mid-run.
- **Inside the refusals.** It breaks no decision from step 1. If the best idea does, present it as the creator's call, once.
- **Costs less than it gives.** Name what it could spoil.

## 8. Report, then stop

Half a page to a page, in the person's words rather than design vocabulary:

```
<GAME>: gameplay design review (<commit>, <what was played, how long, on what>)
Promise       one sentence
Verdict       leave it / sharpen it / rethink it, and why in one line
The 1%        what only this game has, and how much of a run touches it
What is fun   2-3 things, each with the moment it happened; protect these
What repeats  the flat stretch and when it starts, or "nothing within its session"
What's missing  only what the promise needs, or "nothing"
Do this       0-3 changes, best first. Each: what the player does differently · why here (evidence) · smallest
              version, and what happened when you tried it · what it could spoil · how you would know it worked
Tested       each experiment in one line, including any that found nothing wrong
Considered, not recommended   obvious ideas, including any you tried that failed, with the reason in a few words
Ask a player  the one question only a person can answer
```

Then stop: the creator picks, and nothing is built until they do. A chosen change is built the way the project already
works, or through PLAYCRAFT (baseline, implement, `playcraft_verify`) when they want it measured.
