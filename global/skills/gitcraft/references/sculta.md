# Sculta: hard-surface 3D models from a text file

[Sculta](https://github.com/wrong-nebula/sculta) turns a short text file into a GLB and a four-view picture in about a
second. There is nothing to install: it runs through `npx` (Node 18+), offline from the game, and the game ships only the GLB.
It is optional. No project has to use it, and it adds no check of its own.

## When to use it

| The model | Use |
|---|---|
| A one-off hard-surface object with its own idea: vehicle, boat, machine, building, sign, furniture, weapon, prop | **Sculta** |
| Something a MeshCraft template already makes (chest, crate, lantern, island, lighthouse, boat, deckhand…) | MeshCraft template |
| Characters, creatures, cloth, foliage, anything soft or sculpted | MeshCraft / ForgeCraft |
| Rigs, animation clips, `socket_*` attachment points, baked PBR textures | MeshCraft |
| Voxel or Blockbench style | MeshCraft `blockbench_build` |
| From a photo or concept image | ForgeCraft |
| A realistic everyday object that already exists as CC0 | `worldcraft_fetch_model` |
| A few boxes and cylinders | the game's own three.js code |

**Strengths.** No Blender to install (~400 MB, minutes) or start. Look, change one line, look again. Edits are readable
diffs. Every part is checked watertight. Low triangle counts, because you choose every segment.

**Limits.** No rigs, clips or baked textures. Soft shapes are possible but not worth the effort here. Built-in 3D text is
heavy (840 triangles for one word in SCRAP TIDE): cut big letters from boxes. It exports one node per part, so merge
before shipping (step 3). It is new (first npm release December 2026): keep the version pinned, and commit the GLB
as well as the source so a game never depends on Sculta still existing.

## How

**1. Write `<name>.sculta`** beside the project's other model sources. Z is up, units are metres, the front faces −Y; the
GLB comes out Y up, facing +Z. Colours are ordinary display values, so use the game's palette as `r/255`. The whole language
is one page: `npx -y sculta-3d@0.5.1 spec` (more: `spec --topic patterns`, `curves`, `uv`, `scene`).

```
# Roadside fuel pump
red = (184/255, 58/255, 45/255)
cream = (232/255, 214/255, 170/255)
steel = (120/255, 128/255, 128/255)
dark = (34/255, 38/255, 42/255)

plinth = box(0.78, 0.56, 0.12, z0=0) | bevel(top_rim, 0.03) | mat("steel", color=steel)
_front = fillet2d([(-0.32,0.12,0), (0.32,0.12,0), (0.32,1.42,0.10), (-0.32,1.42,0.10)], segs=4)
cabinet = extrude2d(_front, -0.21, 0.21, plane="xz") | cut(box(0.44, 0.10, 0.34, at=(0,-0.21,1.13))) | mat("red", color=red)
band = box(0.66, 0.44, 0.10, at=(0,0,0.80)) | mat("cream", color=cream)
dial = box(0.42, 0.02, 0.32, at=(0,-0.165,1.13)) | mat("cream", color=cream)
digits = box(0.07, 0.02, 0.10, at=[(x,-0.18,z) for x in [-0.12,-0.02,0.08] for z in [1.06,1.20]]) | mat("dark", color=dark)
neck = cyl(0.05, 0.16, segs=10, at=(0,0,1.49)) | mat("steel", color=steel)
globe = sphere(0.20, segs=14, rings=8) | scale(1, 0.6, 1) | move(0,0,1.74) | mat("glow", color=(1,0.9,0.7), emissive=(1,0.8,0.55))
holster = box(0.08, 0.20, 0.26, at=(0.36,0,1.00)) | mat("steel", color=steel)
hose = tube([(0.38,0.10,0.92), (0.50,0.12,0.50), (0.56,0.04,0.28), (0.54,-0.08,0.46), (0.42,-0.10,1.02)], r=0.022, segs=6) | mat("dark", color=dark)
```

**2. Build and look.** `--scene` keeps every part; without it only the last one is exported.

```bash
npx -y sculta-3d@0.5.1 eval --strict --scene --out raw.glb --render look.png --view quad --size 1024 fuel_pump.sculta
```

Open `look.png` and refine: silhouette first, then proportions, then the two or three details that say what it is. Expect
several passes; one pass of primitives is a blockout, not a model.

**3. Merge for the game.** Usually one or two draw calls instead of one per part.

```bash
npx -y @gltf-transform/cli@4.1.1 optimize raw.glb fuel_pump.glb --compress false --texture-compress false --simplify false
```

- Use `--compress meshopt` (about a fifth of the size) only if the game's loader already sets a `MeshoptDecoder`.
- **Parts the game moves** (wheel, door, propeller): give the part `| pivot((x,y,z))` at its hinge and add `--join false`,
  which keeps every node by name; or build moving parts as their own file.
- **Games drawn with vertex colours** (toon ramps, no textures): write
  `mat("paint", color=(1,1,1)) | vcolor(color=red)` on each part. The white matters: without it Sculta's default grey tints
  everything. The merge then keeps `COLOR_0` and adds no texture.

**4. Look at it in the game**, at play distance and in the game's own light. That is the test that counts.

`eval --critique` prints optional geometry hints. Overlapping parts are normal in a game prop, so ignore
`PART_INTERSECTION` and `FLOATING_SHELL`. The npm build has only `eval` and `spec`; `convert`, `inspect` and `lint` need the
native binary from Sculta's GitHub releases, which models for games do not need.

**Licence.** Sculta is GPL-3.0-or-later. That covers the program, not the models you write, so the GLB belongs to the
project. Never vendor Sculta into a game or import it in game code. (An engineering reading, not legal advice.)

## What it has done

SCRAP TIDE's rival boat, the Butcher (a delivery van on oil drums under a shop awning): one 132-line file, 6,028 triangles,
25.7 KB shipped. It replaced a generic hull that had failed the vessel audit, and held up against the game's best boat on
silhouette and first read; the Blender-made boat stayed richer close up, with working parts. Rebuilt with step 3, the same
file goes from 65 draw calls to 2 with no project script. Not checked there: a real phone.
