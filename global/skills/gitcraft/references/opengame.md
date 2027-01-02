# OpenGame characters: stand-ins and reference, not our cast

The [OpenGame Game Character Database](https://opengame.io/gcd) has about 2,400 original rigged characters and 168 animations
that play on any of them. It is a free third-party service with no key, connected as the MCP server `opengame-characters`.
**Use it to prototype and to learn from, not as the source of a game's characters**: borrow the technology, never the identity. These are
somebody else's people, and any other game can have the same ones.
It is optional: nothing in GITCRAFT depends on it, and it adds no check. If it cannot be reached, use the other routes below.

## When to use it

| The game needs | Use |
|---|---|
| A stand-in, to find out whether an idea plays before anyone designs the real character | **OpenGame** |
| To see how a good rig, its proportions or a clip set is put together | **OpenGame**, looked at and not shipped |
| A character players will meet in a finished game | One of our own: MeshCraft / ForgeCraft, rigged with `animcraft_autorig`. Ship an OpenGame one only if the person chooses that, knowing it is not theirs alone |
| A character it already has, or one with its own established design | Keep it. **Never replace a custom character unless the person asked for that** |
| Better motion for a custom character | Keep the character, and fit the motion to it: `motion.md`. OpenGame's clips fit as they are only if its bones have Mixamo names (`mixamorig:Hips`…); otherwise `animcraft_retarget` |
| A character in the game's own signature style, or many on screen at once | MeshCraft / ForgeCraft |
| Animals, vehicles, props | MeshCraft, or Sculta (`sculta.md`) |

## 1. Find one that belongs in this game

Read the game's art direction first, then map it to a `style`: `stylized-3d`, `anime`, `storybook`, `retro-low-poly`, `painterly`,
`photoreal`. Use one style per game. `list_types` has every filter value.

- `search_characters` with `style` plus `role`, `genre` or `body`. Free words match tags and names literally ("fisherman" finds
  nothing), so filter first and then look at the pictures. A `not_understood` in the answer means that filter was ignored.
- `get_character` shows a picture. Compare it with a screenshot of the game: proportions, palette, level of detail, outline.
  If nothing fits, say so and build one instead; a near miss looks worse than a simple character in the right style.
- Mark a stand-in as one where the game keeps its notes, so nobody mistakes it for the design.
- If the person wants to ship one, offer two or three with their `page` links.

To bring it closer: draw it with the game's own material (`new MeshToonMaterial({ map: old.map, gradientMap: ramp })` in a toon
game) and recolour the texture to the palette. The licence allows changes made for your game.

The tools are missing in a session that started before the server was registered. The same calls work over HTTP:

```bash
curl -s https://characters.opengame.io/mcp -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"search_characters","arguments":{"style":["storybook"],"role":["hero"],"limit":8}}}'
```

A 403 from the proxy means that the environment's network settings need `characters.opengame.io`.

## 2. Make it light enough for a phone

As downloaded, a character is about 190,000 triangles, 11–13 MB, and 130 MB of texture memory. The `small` download has just as
many triangles. Always start from `model`, and never ship `model_with_animations` (24 MB) to a browser.

```bash
curl -fsSL -o raw.glb "<model.glb from get_character>"
npx -y @gltf-transform/cli@4.1.1 optimize raw.glb hero.glb --flatten false --join false \
  --simplify-ratio 0.08 --simplify-error 0.01 --texture-compress webp --texture-size 1024 --compress meshopt
```

| Measured | Before | After |
|---|---|---|
| Cel-shaded soldier | 13.2 MB, 185k triangles | 1.6 MB, 63k |
| Retro low poly ranger | 12.9 MB, 197k | 1.4 MB, 58k |
| Chibi in a cape | 10.7 MB, 191k | 0.8 MB, 37k |

- **`--flatten false` matters.** Without it the skeleton loses its upright rotation and every clip plays lying on its back.
- `--compress meshopt` needs the decoder that ships with three.js (below). For a loader without it use `--compress quantize`
  (about twice the size, no decoder).
- Use `--texture-size 512` for characters that stay small on screen.
- **This is near the floor.** The meshes are cut into thousands of texture islands, so pushing further (`gltfpack -sa`, or
  MeshCraft `process_mesh` at 15k) scrambles the face and clothes even though every validator passes. Fine for a hero and a few
  others; for a crowd, use characters built light. Not measured on a real phone.

## 3. Animate

`list_animations` by name ("run") or group (`Locomotion`, `Idle & stance`, `Melee & sword`, `Hit & death`…). Take only the clips
the game plays, 40–290 KB each; they match by bone name.

```js
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const [hero, idle, run] = await Promise.all(['hero.glb', 'breathing_idle.glb', 'standard_run.glb'].map((f) => loader.loadAsync(f)));
const mixer = new THREE.AnimationMixer(hero.scene);
const play = Object.fromEntries([idle, run].map((g) => [g.animations[0].name, mixer.clipAction(g.animations[0])]));
play.breathing_idle.play();
// start running: play.standard_run.reset().play(); play.breathing_idle.crossFadeTo(play.standard_run, 0.2);
```

Characters are 1.8 m tall and face +Z. Looping clips stay on the spot: the game moves the character, so match the clip's speed
(`action.timeScale`) to the ground speed or the feet slide. Two copies of one character need `SkeletonUtils.clone`.

Then look at it in the game, at play distance, moving.

## 4. Licence: the files must not be published on their own

Free in any game, paid ones included, with no credit. A browser game may serve the files to its players. **Redistributing them is
not allowed, changed or not, even for free**, and neither is putting them in a template, starter, library or asset pack.
([Licence](https://github.com/opengamehq/game-character-database/blob/main/LICENSE.md), in force 26 December 2026, read
29 December 2026; an engineering reading, not legal advice.)

So **do not commit the GLBs to a public repository**; it publishes the files. The licence does not mention repositories, so this is
the careful reading. Check with `gh api repos/<owner>/<name> -q .visibility`.

- **Private repository:** commit them like any other asset.
- **Public repository:** add the files to `.gitignore` and have the game's build run the commands from step 2 before bundling.
  Download addresses contain a content hash and never change, so the build is repeatable. Never make a repository private, or
  public, to get round this; that is the person's decision.
- Never put them in GITCRAFT, or in a starter.

**Record it** in the game's `LICENSE.assets.json` (project root, never in `public/`), which AssetCraft's licence report reads:

```json
{ "public/models/hero.glb": { "license": "LicenseRef-OpenGame-GCD", "source": "https://opengame.io/gcd/<id>",
  "note": "OpenGame Game Character Database. Free in games, no credit needed. Do not redistribute the file." } }
```
