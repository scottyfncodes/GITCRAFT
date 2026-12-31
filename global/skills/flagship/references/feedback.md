# From a feeling to a change you can see

Someone says how it feels. That is evidence about the product, and not yet a fix. Go across the row: find the frame where it
happens, confirm the cause in the code, change that, film the same seconds again. If the first cause isn't there, try the next;
don't change both. If the cause turns out to be the rules (the same choice every time, nothing at stake), that is the
`gameplay-review` skill's question, not a look to fix; its `references/experiments.md` shows how to find out.

| They say | Usually means | Look for in the code | A change you can see |
|---|---|---|---|
| flat, dull | no value range, no key light | ambient near the key's strength; one fog colour everywhere | drop ambient, one warm key and a cool shade, the subject the lightest or darkest thing in frame |
| cheap, like a prototype | default shapes and default materials | raw boxes, one roughness, no contact shadow | bevel or break the silhouette, ground it with contact shade, two surfaces that answer light differently |
| empty | no cause, no owner, or nothing on the way | props scattered at random; a long gap with no change of view | one inhabited spot; a landmark visible at the start of the gap |
| cluttered | everything shouts | many accents, many sizes, all moving | cut a third, keep one accent for things you can use |
| generic | could be any game of its kind | stock palette, stock icons, copy with no names | one specific object from this world, used where a stock one is |
| lifeless | nothing moves unless the player does | no idle loops, no wind, no reaction to passing | sway, a swinging thing, something that notices the player |
| floaty | slow start, slow stop, long hang | low acceleration, symmetric gravity, camera easing twice | faster start and stop, heavier fall, a camera that trails once |
| weightless, no impact | effect with no before and after | damage applied on the same frame with one particle burst | anticipation, a short hold on contact, the target recoils, a mark stays |
| stiff, laggy | input waits for something | action on key up, animation blocks input, easing on the hand | act on touch down, buffer the next input, let it cancel |
| different on my phone, too fast, too slow | movement tied to the frame rate | no `dt`, or a `dt` cap that slows the game below 30 fps | a fixed step; the same input lands in the same place at 30, 60 and 120 |
| confusing, "where do I go?" | the goal can't be seen or read | HUD or a dialogue over the horizon; marker without a landmark | clear the view first, then make the place itself readable |
| slow, boring to get there | nothing changes on the way | constant speed, constant view | something new to see or decide by the middle, or a shorter route (never filler) |
| pointless, "why bother?" | reward is only a number | `score += n` and nothing else | the world changes where the player can see it, and stays changed |
| unfair | the warning isn't seen in time | hazard on screen for less than a reaction; hidden by a thumb | show it earlier and higher; make the safe side obvious |
| samey to look at | the same view repeats | one light, one layout, one tempo of events | a quiet stretch and a loud one, a place that breaks the pattern |
| messy, doesn't match | styles from different places | mixed outlines, scales, shading models, icon weights | choose the best one already there and bring the rest to it |
| too dark, too much | the effect hides the thing | bloom, vignette or fog on the subject | take the effect off the subject, leave it round the edges |

**Two rules.** When a word has come back after an earlier fix, it is not on this table's right-hand column: it is a ceiling
(`SKILL.md`, step 3). And keep the person's own word in the write-up: "you said *empty*; frames 6 to 11 had nothing in them; now…"
