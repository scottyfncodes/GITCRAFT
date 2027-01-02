# Borrowed motion on our own characters

Body motion can come from anywhere. The character never does. `scripts/motionfit.mjs` in this skill takes a skeletal motion (BVH), fits
it offline to a character the game already has, and writes a clip with no mesh and no texture in it: 16-36 KB, about half that
gzipped. One file, Node only, nothing to install, and the game ships no new code. Optional: no project has to use it and it adds no check.

## When to use it

| The game needs | Use |
|---|---|
| Everyday work with weight in it: mopping, turning a valve, hammering, lifting, carrying, leaning on a rail, catching your balance | **This** |
| A busy place: several people each doing a job | **This**, one job each, directed per person (step 3) |
| A named character's idle, entrance, joke or grief | Hand-made (`animcraft_animate`, or posed in Blender). That motion is who they are |
| Walking and running | Code that locks the steps to the ground speed. Use a clip only for a walk with a reason (a limp, a heavy load) |
| Looking at things, breathing, standing on a rolling deck | Code on top of any clip |
| Mixamo or GLB motion between two rigs | `animcraft_retarget`. Not for BVH in centimetres: it reads them as metres and throws the character out of frame |
| A 2D figure with real joints (cut-out, puppet, silhouette) | **This**, with `--flat` |
| A 2D character painted as one stiff body | Its own code. Tried on one of our 2D games: the borrowed rake looked no better than the sine wave already there |

## 1. Get a motion

[Ajian Motion](https://github.com/Ajian-Motion/ajian-motion) (read at 6.5.1, commit `2d329f2`) has 500 finished motions, 180 of them
everyday jobs and gestures. `Motions/index.csv` lists them in English. Take the one file you need:

```bash
A=https://raw.githubusercontent.com/Ajian-Motion/ajian-motion/2d329f2ec9a47d89b6d7850d6c161ccfe47b88ab
curl -fsSL -O $A/Motions/BVH/yard/Mop.bvh        # the body; the same path under JSON/ with .json also has the tool's path
```

To change the act itself rather than its style, generate one: clone the repository outside the game, give it its own Python
environment with its `requirements.txt`, then `python motion.py --show yard/Mop` and
`python motion.py --preset yard/Mop --set tempo=0.8 --set cycles=2 --set seed=7 --out mop.bvh` (a few seconds, no GPU).
`--check <file.json>` names the moments that are out of balance or sliding.

Any other BVH works if you have the right to use it, and so does a person filmed doing it (`animcraft_mocap`).

## 2. Fit it

```bash
FIT=~/.claude/skills/gitcraft/scripts/motionfit.mjs
node $FIT Mop.bvh --to public/models/bosun.glb --out public/models/clips/bosun_swab.glb --name Swab --hands work --loop
```

It prints what it measured on the file it wrote: `foot_slide_mm`, `floor_dip_mm`, `hand_miss_mm`, keys and bytes. Expect a slide under
about 7 mm. The character must face +Z with human bone names (Mixamo, VRM, Unreal or Blender style); its file is only read.

- `--hands work` when the hands hold something: both keep their place in the world. The default lets arms swing at the body's own length
  and holds a hand near the face (shouting, shading the eyes) to *this* face; `--head 1.25` for a big stylised head.
- `--clear 0.14` holds the job further out for a broad chest. Move the prop by the same amount.
- A large `hand_miss_mm` means that the arms are too short for the job. Raise the prop, or choose another motion.

## 3. Direct it

The same clip on everyone makes different people move alike, which loses the thing the characters were drawn for. Before shipping it,
say who this is and how *they* would do it: `--energy` (0.7 a big calm man, 1.3 a child), `--stoop` (degrees), a part of the clip
(`--from`, `--to-time`), playback speed in the game. Mix it with the character's own idle between jobs. If two people share a screen, give them different jobs.

## 4. Play it

Clips bind by bone name, to the mixer the character already has:

```js
const { animations: [swab] } = await loader.loadAsync('models/clips/bosun_swab.glb');
mixer.clipAction(swab).fadeIn(0.3).play();
```

Tools are the game's own. Put a mop's shaft on the line between the two hands, down to the floor. Parent a hammer to the hand bone. For
a wheel, read `props.<name>.xyz_xyzw` in Ajian's JSON (60 a second, metres): its left is at −X, so use `(-x, y, z)` and
`(qx, -qy, -qz, qw)`, and multiply positions by the `scale` that motionfit printed.

`--flat swab.json --view side --fps 12` writes joints for a 2D figure instead (no character needed): `frames[i]` holds x, y for each of
`joints`, in thousandths of the height up to the head joint, feet at 0, y down. About 3 KB gzipped for five seconds.

Then look at it in the game, at play distance, next to the character's own animation.

## Limits

- No fingers are written. Flat or mitten hands look fine on a mop and stiff on a small wheel.
- Long coats and aprons follow the bones they are skinned to, so a deep bend can split them.
- One person at a time. Nothing here knows about a partner, a slope or a stair in your level.
- Not measured on a real iPhone. The cost at run time is that of any other clip.

## Licence

- **Motion data, generator and its parameters: MIT**, commercial use included. Keep the notice with the game's licences
  (`{ "license": "MIT", "source": "https://github.com/Ajian-Motion/ajian-motion", "note": "Motion data. Copyright (c) 2026 Ajian Motion contributors" }` per clip in `LICENSE.assets.json`).
- **The Ajian AC02 character is not ours to use**: non-commercial, no changes, no redistribution. Never download the Full Kit or `Start.html`
  (the character is inside), never open it in a pipeline, never show it. The repository's `index.html` has no character in it.
- The project says its original training data is not distributed, and not where it came from. The licence covers what they publish; that
  question stays open, and a person should know it before a big commercial release.

An engineering reading on 2 January 2027, not legal advice.
