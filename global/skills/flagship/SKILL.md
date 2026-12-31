---
name: flagship
description: Break a creative ceiling in a game or visual product that already works but isn't special. Use when the person says it feels flat, generic, lifeless, samey, "fine but not wow", asks for a big leap or flagship quality, or when polish passes have stopped moving it. Films one real route through the product, names the one structural thing holding it back, makes one bold leap on one slice, proves it on the same route, then carries the bar outward. Optional craft guidance, never a gate or a score. Not for bugs, audits, routine features or a first build; for whether a game's rules need changing, use `gameplay-review`.
---

# Flagship: one leap, not twenty tweaks

A way of working, done by you in this session with the tools the project already has. It adds no step to a production, no
gate, no score, no agents. The project's own art direction outranks everything here; `playcraft`, `pixelcraft` and `ui-design`
keep their jobs, and `gameplay-review` decides whether a game's rules need changing: this is about what the journey shows. Skip it when the product is broken, unfinished or was only asked for a fix.

If the person has said how it feels ("flat", "empty", "cheap"), read `references/feedback.md` first: it turns the word into
a likely cause and a change you can see.

## 1. Film the route, don't visit the shots

Staged screenshots reach a state by script and often hide the HUD, so they show the scene the author imagined. Film what a
player gets: one uninterrupted route from the first control to the first payoff **and back** (the first 60 to 90 seconds is
usually the right one).

- Real input through the real controls, phone size (390x664), everything a player sees left on. No teleports, no hidden panels.
- A frame every 3 to 4 seconds on one contact sheet. Use the project's own harness if it has one (a virtual clock and a seed
  make the before and after line up frame for frame); otherwise TestCraft `play` with `record_video`.
- Add what nobody stages: the arrival, the look back, the place from behind, what is underfoot, the place after the reward.

Then read the sheet cold. In every frame: what am I going towards, can I see it, what is this place, who was here, what changed
because of me? Write down frame numbers, not impressions.

## 2. Set the bar in pictures

Pick the product's **own best frame** (it proves the bar is reachable in this engine, at this budget) and one or two peers, each
for one named thing it does ("the destination is readable from the start of the walk"). Say in words where the weak frames fall
short of it. No percentages, no marks out of ten.

## 3. Ceiling or knob?

A **knob** is a value: colour, strength, density, speed. A **ceiling** is a decision that no value can fix. Look in the git log:
if two or more past passes touched the same complaint, it is a ceiling. One ceiling usually explains several findings, so name the
one that explains the most.

| Looks like | Often really is | The leap |
|---|---|---|
| Places feel the same | sealed boxes with different textures | open one up: silhouette, see-through depth, a reason to exist |
| "Empty" | nothing has a cause or an owner | one place where someone clearly lives or works, not more props |
| Pretty but forgettable | no landmark, no moment | one thing legible from far off, that pays off on arrival |
| Rewards feel like numbers | the world never answers | the first reward changes something you can see from where you came from |
| Flat light | everything lit the same | one key light with a job; let the rest go quiet |
| Busy, cheap | many styles, one importance | remove first; one hero, one palette, one kind of line |
| Can't tell what matters | the interface sits on the view | move the interface, not the world |
| Weightless actions | effect without anticipation or aftermath | before, impact, after: something reacts and stays changed |

## 4. One leap, one slice

Choose the one slice every player sees. Write one sentence: "**Someone** did **this** here, so you can see **that**, and after you
act **this** is different." If you can't fill it in, the idea isn't ready. Then build it to the bar, completely, before touching
anything else.

- **Everything has a cause.** A lamp has a hook, a hook has a rope, a rope has someone who tied it. Wear comes from water, sun
  and hands. A line of copy the game already has is the best brief there is.
- **Tell it at both ends.** The strongest detail appears where the player starts and again where they arrive.
- **Take away before adding.** Cutting a wall open often beats modelling ten props, and costs less.
- **The payoff is physical, lasting and visible on the way home**, read from state the save already has.
- **Stage it from the real approach.** It must read against what is behind it (sky, not a dark wall) all along the path.
- **Count what it commits you to.** If the leap needs its own version for every place, character or language before it reads, choose one that
  holds when it is built once.
- **Leave quiet stretches quiet.** Space before a landmark is what makes it one. Never pad a distance.
- **Survive the phone:** a call mid-moment must not lose the reward or replay it. Stay inside the project's draw-call,
  triangle and download budget.

## 5. Prove it on the same route

Film again: same route, same seconds, same camera and light, then put the frames under the first ones. Expect the second film to
catch your own mistakes; fix and film again. Check what the first film complained of, frame by frame, and say plainly what did not
improve. Then run the project's own tests, and add one for the logic you added.

Whether it is more fun is a question for a person: offer one thing to try, and don't claim it.

## 6. Lock it, then spread it

Once the slice holds the bar, stop improving it: it is now the reference. Say which places are next and what they would need to
match it, and let the person choose. Don't scale a slice that hasn't been looked at in motion.

Adapted from "Ambitious Creative Direction" and the "AAA RPG Production Playbook" in stahura/game-dev-skills (MIT, © Riley Stahura),
with its Unreal, multi-agent and sign-off machinery left out: `docs/toolchain-evaluation.md` in the GITCRAFT repo.
