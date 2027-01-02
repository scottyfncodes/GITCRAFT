# Original art, shared foundations

**Borrow the technology, never the identity.**

Nobody remembers a game for its inverse kinematics. They remember the captain's hat. So GITCRAFT takes its foundations from anywhere
they are good and properly licensed, and makes everything a player would recognise: the people, the places, the shapes, the colours,
the voices, and the way the important characters move.

| Borrow freely | Make ourselves |
|---|---|
| Skeletons, skinning, retargeting, inverse kinematics | Who the character is: silhouette, face, clothes, age, attitude |
| Motion data for everyday acts | The signature: an idle, an entrance, how *this* person does the everyday act |
| Physics, cloth, procedural sway | What is loose on them, and why |
| Noise, erosion, scatter, terrain generation | The place: its landmarks, its history, where you can go |
| Shaders, lighting models, compression | The palette, the light, the hour of day |
| Libraries with a clear licence | Names, words, music, story |

A test that usually settles it: take the borrowed part away. If the game loses quality, it was technology. If it loses its face, it was identity.

This is a way of choosing, not a rule anything checks. A game already finished does not get redrawn because of it.

## What is in the workshop

| Foundation | Where |
|---|---|
| Rigging one of our models | `animcraft_autorig`; MeshCraft templates come rigged |
| Motion fitted to our characters | `motionfit` ([guide](../global/skills/gitcraft/references/motion.md)), `animcraft_retarget`, `animcraft_mocap` |
| Procedural clips, cloth and physics | `animcraft_animate`, `animcraft_physics` |
| Planted feet, gaze, steps locked to ground speed, sea legs | Game code. SCRAP TIDE's `player/life.ts` and `player/gait.ts` are ours, and the best example to start from |
| Terrain, caves, scatter, sky, sea | `worldcraft_*` |
| Toon ramps, materials, weathering | `materialcraft_*` |
| Destruction, particles | `fxcraft_*` |

[OpenGame](../global/skills/gitcraft/references/opengame.md) is here for reference and prototypes: a stand-in to find out whether an idea
plays, and a good look at how a rig is built. Its characters are somebody else's, so they are not where a HaveAnApp character comes from.

## Ajian Motion, tried on SCRAP TIDE (January 2027)

Five of the game's own crew (captain, Sprat, Bram, Juno, Mara) each did a job on a raft with its own sea and sky, in an isolated scene.
The game was not changed.

| Question | Found |
|---|---|
| Does it add something we did not have? | Yes, for everyday work. A mop, a valve, a hammer on one knee and a stagger read as effort, and each is one command. SCRAP TIDE's own pose-to-pose idles have more character, and stay |
| Locomotion? | No. The game's own gait follows the ground speed exactly; a clip cannot |
| What did a plain copy get wrong? | Left and right swapped, centimetres read as metres, hands off the tool, feet through the deck. That is what `motionfit` is for |
| Feet, floor, hands (10 motions on the captain) | 2-7 mm slide, under 2 mm into the floor, hands within 0.3 mm of the tool |
| Short arms | Sprat is a child: on the mop the hands miss by up to 25 mm, so the pole is drawn through the hands |
| Different bodies | Bram's broad chest swallowed the valve wheel. `--clear` came from that |
| Size | 16-23 KB a job, 36 KB a walk, about half gzipped; 250-800 keys from about 6,000. No runtime library |
| 2D | Good on a jointed figure, about 3 KB gzipped for five seconds. No gain on the stiff-bodied characters of one of our 2D games |
| Licence | Code, generator and motion MIT. The Ajian character is non-commercial and excluded. The source of the training data is not stated |

**Decision: adopted as an optional tool**, a guide and one script in the `gitcraft` skill. No server, dependency, gate, score or production
task. Left out: the Ajian character, its viewer, its VRM skirt solver (experimental), and a copy of its library.
