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

`global/skills/gameplay-review/references/experiments.md` holds ten short experiments. A session picks one or two from what *this* game made it
suspect, and only if the answer would change the advice; none is a normal answer. PLAYCRAFT uses the same file to replace a guess (`inferred`) with
something seen, and Flagship points to it when a feeling turns out to be about the rules. It adds no tool, score, gate or production task.

| Question | Experiment |
|---|---|
| Is it a choice? | Same spot, ten times |
| How deep is it? | One move only, and the smallest change that still counts as variety |
| Does this system earn its place? | Take it out |
| Is it fair? | Seen coming |
| Can it be farmed? | Round the loop, the laziest day, and quitting halfway |
| Does progress keep the choice alive? | Same day, richer |
| Is the act any good without the pay? | Cover the counter |
| Does it teach itself? | Cold minute |
| Does it hold together on another phone? | Same thumb, other phone |
| Is it the right size? | Second use, and what an addition multiplies |

The PLAYCRAFT report also prints the play tests each genre profile always had ("Worth testing in play"); until now they sat in the JSON where nobody read them.

### After the reward: tried on four games (31 December 2026)

Added after a request to compare this review with a published loop framework ([what was taken and what was not](toolchain-evaluation.md#a-loop-framework-2026-12-what-a-reward-opens)).
The review already looked at the moment, the run and the return. It never asked what carries a player from one to the next, so it gained two
questions about the joins (what does finishing hand you, where does the reward land), one about the act itself, a sharper one about progression, and two experiments.

Tried on two games with a shop and two without. Bots, each game's own code and planner, and a read of the source; a short look at each build at phone size, no long
hand-played session, and no person's playtest. Nothing was changed in any game.

| Game | Question | What happened |
|---|---|---|
| GROUNDS CREW (`f505d76`) | Does the day still ask you to choose once the shop is bought? | **Found.** The README promises that "on most days something has to give". With nothing bought, and with the first seven purchases, the game's own planner says the work will not fit on 23 nights of 23. With thirteen, about the start of season two, it is 2 or 3 of 23, and doing the jobs in backwards order pays 325 against 338 for doing them well (it was 81 against 207 to 220). One purchase tips it: hiring Pearl. Most of the second and third seasons are played after the game's main question has been answered |
| GROUNDS CREW | Would a small change bring the choice back? | **Partly.** Tried: each new stand opens the evening gates an hour earlier, because more people need seating. The fully built park went back to 21 or 22 nights of 23, 412 for a good order against 305 to 313. It does nothing for the stretch between Pearl and the first stand. Easier days may also be what the player was meant to earn, so this is the creator's call |
| SNOW PATROL (`5204dc5`) | Where does each reward land? | **Found.** The thermal scanner (380, behind a 400 hangar) says it reads slopes from further away. Nothing uses it: the value is fetched and thrown away (`src/game/game.ts:2619`), and a slope 200 m off stays unread with or without it. The powder skis promise float; only their turning is used, and they turn worse than cheaper race skis. The heavy charge was never worse than the standard one in 51,495 loaded zones, so choosing a charge has one answer |
| SNOW PATROL | Is the job any good without the pay? | **A lead, not a verdict.** Four of its ten radio calls are "go there, hold the button", and they are 60% of a rookie's calls. One has you set the gates for a race that nobody then skis, on a run that already has a clock. Skiing your own course is the obvious last step; untested. Whether the riding between stops is enough is for a player |
| SNOW PATROL | Does finishing a job open something? | **Nothing wrong.** Each promotion usually brings a new kind of call within a day or two, and every story mission sets up the next |
| UNEARTH (`fad90ae`) | Does anything pull you on? | **Nothing wrong.** It is a story with an end. Something new arrived about every 7 actions over 717; the longest quiet walk, 58, leads to a locked well the player has been wondering about. Leave it alone |
| BONSAI (`483d895`) | Do the unlocks matter, and is it missing a goal? | **Nothing wrong.** Every unlock is used, the studio works without any of them, and nothing asks you to come back. It needs no economy, and the review suggests none |

**What we would have missed.** The earlier experiments ran on this same GROUNDS CREW build and reported nothing: they asked whether the money could be farmed, not what it
does to the day. PLAYCRAFT, run on both builds the same day, passed "Unlocks or upgrades that change play" for each, from finding the words in the source, and
its report asks "does it change how they play?" without answering. Its advice was screen shake and hit-stop for a cozy groundskeeping game (76, low confidence), and naming skill shots
and a faster start for SNOW PATROL (80, medium). An older report on SNOW PATROL, then called ROCKSLIDE, compared prices with pay and suggested paying more; following the money
shows that new things to *do* come with rank, so that would not have touched this.

Two of the four came back "leave it", which was the other half of the test: the new questions did not invent a missing economy for a game that never wanted one.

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

Not tried in this round: Same spot, ten times; Seen coming; Second use; and the thin wall and seed parts of Same thumb.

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
