# Build: seven outside sources, and when one earns its place

Read this only when a screen needs something the project does not have and that is slow to get right by hand: a data chart, an
agent's tool calls, a gesture, a shader. Most screens need none of it. Everything here is a **parts bin, never a look**: the
project's identity (SKILL.md §0) decides how a part appears, and a part that cannot be made to match is not used.

## 1. Pick by the job, then by the stack

| The screen needs | Look at | Stack it needs | Free to use | Measured cost (gzip, without React) |
|---|---|---|---|---|
| A menu, dialog, sheet, tab, toast, copy button or number that changes state well | **transitions.dev** | any: plain CSS, a little JS | 51 of 66 recipes | ~0: CSS only |
| One gesture or tactile control (slide to confirm, scrubber, swipe, one-time code), or a synthesised interface sound | **bencho.dev** | React + CSS file | 44 blocks, 30 sounds, MIT | 3 KB (label input, counter); 48 KB when it uses Motion |
| Product controls and light charts (line, bar, donut, heat map, sortable table, bottom sheet) | **uiarc.dev** (Arc) | React + CSS modules; no Tailwind needed | 124 components, 15 blocks, MIT | 71 KB for the first, then little: chart + sheet + table is 101 KB |
| A desk tool: dense tables, filters, an app shell; also a full chat with an agent | **boardui.com** | React + Tailwind v4 + React Aria | 90 registry items, MIT | 31 KB stat cards, 126 KB data table, 137 KB chart card (Recharts) |
| What an agent is doing: a tool call, thinking, a decision to approve, a draft to review | **affectui.com** | React 19, one file per item, no packages | 75 items, MIT; most agent views are Pro | not measured |
| One living object or surface (fire, plasma, an elastic sheet) that *means* something here | **horizonx.so** Drops | any for the engines; React wrapper | 5 Drops; the rest is a subscription | 8–11 KB raw WebGL; 196 KB with three.js |
| A finished gradient or grain picture | **grainient.supply** | an image file | the Freebies page only | the image |

- **No React in the project?** Only transitions.dev, the HorizonX engines, Bencho's `sounds.ts` and an image apply. Never add React, Tailwind
  or a component library to get one part.
- **The project already has a component set** (shadcn, its own, any): extend that. A second set beside it is a second visual language.
- **Two sources fit?** Take the one whose dependencies the project already has. Never take two that do the same job.
- **Games:** at most a transitions.dev recipe in the HTML menus. The world's fire, smoke and materials are FXCraft's and MaterialCraft's, in the
  art direction. An app control on a HUD is a website laid over a game.
- **Gradients and grain:** make them first (CSS gradients in the project's palette, PhotoCraft, MaterialCraft). A stock gradient belongs to nobody.
- **Phones:** one WebGL surface per screen, paused off screen and in hidden tabs, still under reduced motion, resolution capped (the Drops do
  all four: keep that). If the first screen's added script passes about 100 KB, load the part when it is needed or draw a simpler one.

## 2. Take one part, as source

1. Read the licence line below. If the part is Pro, stop: use a free one or build it. Never rebuild a paid item from its preview, buy a plan, or
   create an account for the person.
2. Fetch the item and read it before it goes in: `curl -s https://<site>/r/<name>.json` lists its files, packages and `registryDependencies`
   (`uiarc.dev`, `bencho.dev`, `www.boardui.com`, `www.affectui.com`, `horizonx.so`). A transitions.dev recipe is at
   `https://transitions.dev/transitions/<name>.md`. Then, in a project with `components.json`,
   `npx shadcn@latest add https://<site>/r/<name>.json`; otherwise copy the files.
3. Take the item, not the system. **Never run** `boardui init`, `boardui skill`, `skills add` or an Arc skill install in a project with an identity: they write
   their own design rules into `AGENTS.md`, `.cursor/rules` or `.claude/skills`, and later sessions follow those over the project's.
4. No MCP server is registered for these. The same files come from the registry; HorizonX's, Bencho's and the transitions.dev Builder's
   need an account or a plan.

If a cloud session's network refuses a site, transitions.dev, uiarc, boardui and bencho are also public GitHub repositories
(`Jakubantalik/transitions.dev`, `kuratlielia/uiarc`, `BoardUI/boardui`, `cabralorenzo/bencho`). Otherwise build it by hand and say so.

## 3. Make it belong (every part, every time)

- **Tokens:** list the variables it reads (`grep -oh "var(--[a-z0-9-]*" <files> | sort -u`) and answer each from the project's own tokens. Do not import
  its foundation or theme file: that brings its greys, radii and fonts. Arc's chart needs 24 names; its foundation sets far more.
- **One motion library:** Bencho imports `framer-motion`, Arc and BoardUI `motion`. They are the same code, and at different versions both ship.
  Change the import to `motion/react` in the file you now own (120 → 75 KB measured for one Arc chart and one Bencho slider).
- **Wire it:** many showcase blocks are demos. Bencho's slide-to-confirm has no callback and resets itself. Add the event, show success only when
  the work really succeeded, and remove the self-reset.
- **Keyboard and touch:** operate it without a pointer (that same slider ignored Enter); 44 px targets (Arc's legend toggles are 32); a horizontal
  drag must leave vertical scrolling alone (`touch-action: pan-y`).
- **Honest data:** check gaps, zero, negative and one point. Arc's line chart draws a missing value as zero, so a live reading needs its line
  to stop at now, in the tooltip and the screen-reader table too.
- **Then the usual floor:** `craft.md`, `motion.md`, 320 and 390 px, reduced motion, and the refuse-by-default list. Violet gradients, glows and
  orbs stay refused when they arrive inside someone's component.
- **Cover it:** if the outside part is the first thing anyone would notice, it has replaced the design. Restyle it or drop it.

## 4. Licences (read 27 December 2026; check again before shipping)

| Source | You may | You may not | Keep |
|---|---|---|---|
| uiarc, boardui, bencho, affectui: free items | anything MIT allows, commercial included | use Pro items without a licence | the MIT notice with the copied files |
| transitions.dev | use and change free recipes in any product | republish the collection; put recipes in a template, theme or starter kit without a paid plan | a comment naming the source |
| HorizonX Drops (Elastic Mesh is MIT) | use and change them in a finished product, sold or not | publish them in a library, template, starter kit or code generator | the notice at the top of each file |
| HorizonX, everything else | nothing commercial without a subscription | — | — |
| Grainient Freebies | use and change them in personal and commercial work | share the files on their own (an untouched file in a public repository does that) | a note of where it came from |

Bundlers strip these comments: check the built files, and put lost notices back as a `/*!` comment or a licences file that ships with the build.

So nothing from transitions.dev, HorizonX or Grainient goes into a GITCRAFT starter, kit or atlas look: only into the product being built. Record each
part taken (source, licence, what changed) where the project keeps its credits.
