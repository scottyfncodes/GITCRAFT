# Gameplay Design Review

An optional opinion on one game's design, given when a person asks: what is fun, what repeats, what is missing, what only
this game has, and one to three changes, or none when the game is done. It is a single on-demand skill,
`global/skills/gameplay-review/SKILL.md`, installed with the others, with a drawer of [experiments](#experiments-find-out-instead-of-supposing)
it opens only when playing leaves a question. No code, tool, dependency, score or gate; no
production ever runs it by itself, and it never edits a game.

Ask for it in any game's repository: "gameplay design review", "what would make this more fun?", "is this game done?".

| | Answers | Output |
|---|---|---|
| **Gameplay Design Review** | Does the *design* need anything, and what? | A page of advice |
| PLAYCRAFT | How does it *measure*, and did the change work? | Scores, a plan, before/after |
| DESIGNCRAFT (`gamedesign/`) | Are the missions, story, systems and balance sound? | A scored assessment |
| Creative Review | Does the *product* deliver its vision? | Advisory findings with captures |

A change the creator picks is built the project's usual way, or through PLAYCRAFT when they want it measured.

## Where the framework comes from

The idea of a game-design skill for an agent was prompted by
[luisMDev/game-mechanics-skill](https://github.com/luisMDev/game-mechanics-skill), a catalogue of mechanics. That repository has no licence and
says its texts belong to their original author, so none of its text, names, examples or prompts are used, and this skill is built the other way
round: it starts from the game in front of it and has no list of mechanics to pick from.

The thinking behind the questions is established design literature, in our own words: Sid Meier (a game is a series of interesting
decisions), Raph Koster (fun as learning, and what happens when learning stops), Salen and Zimmerman (choices that are
discernible and matter), Hunicke, LeBlanc and Zubek's MDA (work back from the feeling to the rule), Csikszentmihalyi (challenge matched to
skill), and self-determination theory as applied to games by Ryan, Rigby and Przybylski (autonomy and competence rather than compulsion).

## Experiments: find out, instead of supposing

`global/skills/gameplay-review/references/experiments.md` holds eight short experiments. A session picks one or two from what *this* game made it
suspect, and only if the answer would change the advice; none is a normal answer. PLAYCRAFT uses the same file to replace a guess (`inferred`) with
something seen, and Flagship points to it when a feeling turns out to be about the rules. It adds no tool, score, gate or production task.

| Question | Experiment |
|---|---|
| Is it a choice? | Same spot, ten times |
| How deep is it? | One move only, and the smallest change that still counts as variety |
| Does this system earn its place? | Take it out |
| Is it fair? | Seen coming |
| Can it be farmed? | Round the loop, the laziest day, and quitting halfway |
| Does it teach itself? | Cold minute |
| Does it hold together on another phone? | Same thumb, other phone |
| Is it the right size? | Second use, and what an addition multiplies |

The PLAYCRAFT report also prints the play tests each genre profile always had ("Worth testing in play"); until now they sat in the JSON where nobody read them.

### Tried on four games (31 December 2026)

Run against each game's own code in throwaway copies. Nothing was changed in any of them. These are bots and one filmed session, not people.

| Game | Suspicion | What happened |
|---|---|---|
| KNUCKLE HUCK (`b313c9e`) | One trick can carry a Full Send run | **Found.** The game halves a trick it has "seen", but it compares the grab too. One cork 540, swapping only the grab, scored about 3.1M in 20 knuckles; the game's own six varied tricks scored 2.0M, and the same cork with the same grab 1.3M (medians of 8 seeds). Tried: call the same rotation a repeat whatever the grab. The one-trick line fell to 1.2M and varied play did not move. Answering the judges' calls was already worth more than either (3.6M) |
| KNUCKLE HUCK | The hop before the knuckle may be decoration | **It earns its place**: without it the same riders score 12 to 28% less. The first try reported no difference to the last digit, because the switch never removed the hop. That is where "prove the switch worked" comes from |
| KNUCKLE HUCK | A first-timer who only taps the big button | **Found.** They can land jumps, but never a trick: the chain stayed at ×1. The judges moved on from "Any grab" to "720 or bigger" to "Tweak it" all the same, because calls advance with attempts, not with what has been landed. A tapping script saw this; whether a person feels left behind needs a person |
| SCRAP TIDE (`e4875e1`) | Buy at one port, craft, sell at another | **Nothing.** At the best discount, both sale bonuses and the right port, every material on a shelf costs more than twice what it sells for, and the only recipe that can be made from bought parts loses more than half. Prices from the game's own data and functions, not a played voyage |
| GROUNDS CREW (`f505d76`) | Skip the work, or get paid twice | **Nothing.** Over a 12-day season, opening the gates and doing nothing earned 390, one job a day 785, a full day's work 2,065. A finished job reloaded from its save paid nothing more. Seen on the way: leave during a job and the cut grass is kept, but the groundskeeper has forgotten the job |
| Fart Flight (`223160a`) | The flight changes with the frame rate | **Nothing that matters.** The same tap rises 47.4, 48.2 and 48.6 px at 30, 60 and 120 frames a second; the tightest gap is 150 px. Below 30 the game runs in slow motion |

Four of the six suspicions were wrong, which is worth knowing: those parts can be left alone. The other two were questions PLAYCRAFT had left open. On the same
KNUCKLE HUCK build it scored 77 with low confidence, passed "Onboarding teaches by doing" from the source alone, and listed "What is the dominant strategy or
exploit?" for somebody to answer by playing. Neither finding has been built: they are the creator's call.

Not yet tried on a game: Same spot, ten times; Seen coming; Second use; and the thin wall and seed parts of Same thumb.

## Tried on four games (December 2026)

Four games that want opposite things, played at 390 px wide in Chromium and then run with bots. Nothing was changed in any of them; experiments ran in
throwaway copies. What is fun is this review's reading of the build, its rules and its documents, not something a bot can report. These are records of one day's builds and bots, not verdicts to reuse, and no person's playtest is included.

### Fart Flight (`273799f`): sharpen it, one change

- **The 1%**: dignity is a wardrobe. Everything else is a well-made one-button flyer.
- **Fun**: the press answers at once; CLOSE ONE slow motion; the outfit coming off in front of you.
- **What repeats**: getting dressed again never pays. A bot that chases clothes and snacks flew about 92 m (median of 24 runs); the
  same bot ignoring them was still flying at 347 m when the 90 s cap stopped it, bare, with dignity at zero for over half the run. The better you get, the more you ignore the best joke in the game.
- **Do this**: replace the end card's DIGNITY %, which is often zero after a good run, with **metres flown with his undies on**, and keep a best for it. On the
  measured runs the two lines come out about level (roughly 63 to 77 m chasing, 66 m ignoring), so greed for clothes becomes a real choice. No new rule, button or
  difficulty change. Estimated from the runs, not yet built. It could spoil the simplicity of one number; it works if good players start detouring.
- **Considered**: clothes as armour that eats a crash. Tried: chasing rose to 103–136 m, still nowhere near 347 m. Dropped.
- **Ask a player**: do you try to get his trousers back, or just fly?

### FOWL PLAY (`6e73684`): leave it

- **The 1%**: you breed the key, then walk through the lock as it.
- **Fun**: the forecast shows exactly what a pair will hatch, so every clutch is a decision; the kept chick is the one you then play.
- **What repeats**: nothing within a run. Obstacles three to eight cost one clutch or less each while the pen fills; the last stretch (wall, bridge,
  boulder) is where the plan is tested, about 14 of the 20 clutches.
- **Do this**: nothing. Thinking pays (random pairs take 32 clutches, planned ones 20) and nothing dominates.
- **Considered**: showing more of the course. Tried with the game's own bot: one obstacle ahead takes 24 clutches, two (what the pen shows) 21, four 20.
  The screen already gives a player what they need, and a longer list would break "one screen".
- **Ask a player**: does the Flooded Wall arrive as the climax or as a wall?

### CATCH (`0ab5267`): leave it

- **The 1%**: throwing and catching are two views of one unbroken shot, and a good POP needs both people.
- **Fun**: the ring is honest, the grade is a sound, and you walk further apart because it is going well.
- **What repeats**: everything, on purpose. The promise is the pleasure of throwing a ball back and forth.
- **Do this**: nothing. A glove left where it was caught up to seven in a row from Coach with Step back on, then the distance beat it; in a competitive game that
  would be a fault, here it is kindness. The four optional rules already hold the tension for whoever wants it.
- **Considered**: scoring, levels, an opponent. Each contradicts "nobody is ever out".
- **Not reached**: a room with several people; only Coach was played, and drawing was mostly off.
- **Ask a player**: do two friends keep talking while they play?

### MURDERS & ACQUISITIONS (`f5dc9e8`): sharpen it, one change

- **The 1%**: the battlefield is a sleeping man, and he hits back. The game's own tip says to fight near an itchy limb and "let him do the layoffs".
- **Fun**: three readable counters, two different ways to win, and a hand that does not check lanyards.
- **What repeats**: the hand stops mattering as rivals improve. In eight matches a level it caused 47% of deaths between Trainees, 12% between Associates, 1% between Partners and
  1% between Hostiles, because rivals call a free, instant Scatter faster than the hand can fall. Slowing only that
  reaction at Partner, from 1.0 to 2.2 seconds, took it from 1% to 41%.
- **Do this**: give a rival's Scatter a cooldown, so its second itchy limb lands. Tried at 45 s: 24% of deaths between Partners and 18% between Hostiles, with matches still ending in about 5 to 10 minutes. It could make hard rivals
  too soft in the opening. Whether the player's Scatter gets the same cooldown is the creator's call.
- **Considered**: rivals keep fighting under the hand and only pull their interns. Tried: still 1%, because it is nearly always interns under it. Dropped.
- **Not reached**: a whole match by touch; the phone session was the opening of Orientation, the rest is the game's own AI against itself.
- **Ask a player**: have you ever overcrowded a bite on purpose?

### What the trial changed in the skill

- A bot that ignores a system says nothing about it. The first Fart Flight bot never touched a pickup and would have condemned the wardrobe unfairly.
- Try the recommendation first. Three of the four ideas tried failed, each the first one that came to mind.
- "Does a good player use the 1% more than a beginner?" was the question that found something both times there was something to find.
- Two of the four answers were "leave it", and both survived an attempt to find something.
