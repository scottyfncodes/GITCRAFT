# Starters

Copied by `foundation.scaffold` into a **new, empty** project only (never into an existing one, never over a file).
`{{TITLE}}`, `{{SHORT}}` and `{{SLUG}}` are filled from the spec. Each starter already meets the app standards
(docs/app-standards.md): lang, viewport, title, a visible error path, the HaveAnApp byline, a manifest and the icon
links the App Icon Studio fills, 44 px touch targets, light/dark tokens, reduced motion, and a feature-check file.

| Starter | Chosen for |
|---|---|
| `static-app` | apps and sites with no framework (the default) |
| `canvas-game` | games: canvas as it is; a three.js game replaces `view.js` only |
| `vite-react` | apps that asked for React (the build installs and commits the lockfile) |

## `canvas-game`

A small working game rather than an empty page, so a build starts from good feel and can be played by the hundred:

- `rules.js`: what happens. Pure, seeded, no DOM. `TUNE` (the numbers), `STAGES` (the curve), `create` / `step`, and `BOTS` (idle, new, practised).
- `view.js`: the only file that draws. `game.js`: the states (title, playing, failing, over) and one answer (sound, shake, particles, hit-stop) per event.
- `kit/`: fixed timestep with hit-stop and slow motion, mouse / touch / keyboard as one input, camera and particle feel, sound that is ready on the first tap, saving that survives a browser that refuses storage.
- `node tests/playthrough.mjs`: twenty runs per bot in well under a second, with how long they last and what ends them. `?bot=new&seed=3` plays in the browser; `window.__game.watch('practised', 7, (w) => w.t > 40)` jumps a seeded run to any moment at once (shot lists use it as an `eval` step).

The game in it (catch lights, dodge rocks) is a toy. The build replaces its rules, its look and its answers; shipping it is refused.
