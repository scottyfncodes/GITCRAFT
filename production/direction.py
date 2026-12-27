"""CREATIVE DIRECTION: decided before anything is built, and held to.

A build work order that says "implement a complete game" gets a game that runs. What makes it worth playing or
looking at (one idea for the look, one loop that is satisfying to repeat, feedback for every action, a curve) has
to be decided first and built to, not scored afterwards. So a production that builds or reshapes a product starts
with `design.direction`: the agent writes direction.json for THIS product, a gate checks it is complete, specific
and legible, the build depends on it, and the release lists the questions only a person can answer by playing.

  scope(spec)            which parts this production needs: art, play, interaction (or None: no direction task)
  work_order(spec)       the agent's brief, instructions and expected file
  game_lines / validate_game   what a NEW game's direction also decides: its sounds, its music, how long a run lasts
  tune_work_order        the play pass: after the build the agent plays it, measures it and improves it (plan v3)
  validate(path, base)   the gate: measurable checks only (completeness, placeholder text, contrast, numbers).
                         It cannot judge taste and does not pretend to: a passing direction is a decided one, not
                         a good one. PIXELCRAFT, PLAYCRAFT and a person judge the result.
  build_lines(spec)      what the build work order says about building to it
  human_checks(d)        the questions the release hands to a person (fun is never claimed from automation)

There is no house style: nothing here names a palette, a typeface or a genre. docs/direction.md."""
import json, re

PLACEHOLDER = re.compile(r"^\s*(todo|tbd|n/?a|none|\.\.\.|lorem\b.*|placeholder|example|string|text)\s*$", re.I)
# a look described only in these words has not been decided: it describes every product, so it directs none
GENERIC = re.compile(r"^\W*(?:(?:a|an|the|very|and|with|but|yet|feel|look|design|style|aesthetic|ui|interface|simple|clean|modern|sleek|minimal|minimalist|"
                     r"minimalistic|professional|elegant|beautiful|polished|intuitive|user[- ]friendly|fresh|nice|cool|fun|engaging|vibrant|colou?rful|"
                     r"stylish|slick|crisp|smooth|contemporary|premium|high[- ]quality|visually appealing|appealing)\W*)+$", re.I)
HEX = re.compile(r"^#[0-9a-fA-F]{6}$")


def scope(spec):
    """→ sorted list of parts, or None. New games, apps and sites get a full direction; an existing project gets one only
    for the part the person asked to reshape (a redesign decides the look again; a gameplay pass decides the play)."""
    d, mode = spec.get("deliverable"), spec.get("mode") or {}
    if d not in ("game", "app", "site"): return None
    if mode.get("existing"):
        f = mode.get("focus")
        if mode.get("workflow") != "update": return None
        if f == "visual": return ["art"]
        if f == "gameplay" and d == "game": return ["play"]
        if f == "polish": return ["art", "play"] if d == "game" else ["art"]
        return None
    return ["art", "play"] if d == "game" else ["art", "interaction"]


def work_order(spec):
    parts, d, mode = scope(spec), spec["deliverable"], spec.get("mode") or {}
    existing = bool(mode.get("existing"))
    ins = ["Write direction.json for THIS product before any code. Every choice must follow from what the product is, who uses it and where; "
           "a sentence that would fit any other product is not a decision. Every field is listed below (GITCRAFT's docs/direction.md has a worked example)."]
    if existing:
        ins.append("This project exists. Read it first (its screens or a play session, its tokens, art bible, README). State what is kept and what changes: "
                   "`keeps` lists what stays exactly as it is, and the direction changes only what was asked"
                   + (f" ({mode['request']})." if mode.get("request") else "."))
    ins.append("product: {promise, audience, context}: what it gives someone, who they are, and the moment they use it (on a phone on a train, "
               "at a desk all day, five minutes between things).")
    if "art" in parts:
        ins += ["art.concept: ONE idea the whole look comes from, taken from the product's own world (a harbour chart at night; a baker's order pad). "
                "Not adjectives: 'clean and modern' is refused.",
                "art.palette: background, surface, primary, accent, text as #rrggbb, each with a job; text on background ≥ 4.5:1 and primary on background ≥ 3:1 "
                "(checked). art.type: {display, body, why}: the two faces and why they suit it. art.shape: the shape language (radii, line weight, silhouettes). "
                "art.motion: what moves, how fast, and what never moves. art.avoid: at least two things this must never look like.",
                "Use the ui-design skill's Explore phase (three genuinely different directions, pick one and say why) when the project has no look yet"
                + ("; keep the established identity where the request does not change it." if existing else ".")]
    if "play" in parts:
        ins += ["play.pillars: two to four things this game is about; every mechanic must serve one, and a feature that serves none is cut.",
                "play.loop: {verb, challenge, feedback, reward, seconds}: what the player does, what resists, what they see/hear/feel the instant they act, "
                "what they earn, and how many seconds one turn of the loop takes (≤ 60; the first turn must be reachable within 10 s of loading).",
                "play.controls: {desktop, touch}: the inputs, sized for a thumb on a phone. play.feel: the numbers that make it feel "
                "right (speeds, accelerations, jump height and time, input buffering, coyote time, hit-stop, shake) with units; tune them by playing, then record the values kept.",
                "play.feedback: at least four {event, response} pairs: every player action and every outcome answers on screen and in sound within a frame. "
                "play.curve: at least three {at_seconds, introduces} steps: what gets harder or new, and when. play.fail: why losing feels fair (telegraphed, readable) "
                "and how fast the retry is. play.mastery: what a skilled player does that a new one cannot.",
                "play.playtest: at least three questions a person must answer by playing (\"did you want another go?\"). Automation cannot answer these; "
                "they are handed to a person at release and never reported as passed."]
    if "interaction" in parts:
        ins += ["interaction.primary_task: the one thing most visits are for, and interaction.taps_to_value: how many taps from opening to having done it "
                "(design for the smallest honest number). interaction.screens: every screen, each with its one job.",
                "interaction.states: what empty, loading, error and success look like (at least three), designed, not left to defaults. "
                "interaction.feedback: at least three {event, response} pairs: what the person sees the instant they act."]
    ins.append("done_when: at least three observable statements that would make you call this finished, beyond 'it runs'.")
    keys = ["product", "done_when"] + [p for p in ("art", "play", "interaction") if p in parts]
    return {"brief": ("The creative direction for " + spec["title"] + ": " + spec["prompt"][:400]) if not existing else
                     (f"The direction for this change to {spec['title']}: " + (mode.get("request") or spec["prompt"])[:400]),
            "tools": (["the ui-design skill (Explore; references/games.md for a game's interface)", "vectorcraft / photocraft for look tests, when a sketch settles a choice"]
                      if "art" in parts else [])
                     + (["the playcraft skill and docs/playcraft.md (what each category measures)"] if "play" in parts else [])
                     + (["the baseline in the hand-off (PIXELCRAFT / PLAYCRAFT report and contact sheet): what was measured before any change"] if existing else []),
            "instructions": ins,
            "expected": [{"path": "direction.json", "format": "json", "keys": keys, "validate": "direction", "role": "direction"}],
            "license": "owned by the project"}


def _lum(h):
    v = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    v = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in v]
    return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]


def contrast(a, b):
    la, lb = sorted((_lum(a), _lum(b)), reverse=True)
    return round((la + 0.05) / (lb + 0.05), 2)


def _said(v, n=12):
    return isinstance(v, str) and len(v.strip()) >= n and not PLACEHOLDER.match(v)


def _pairs(v, a, b):
    return [x for x in v or [] if isinstance(x, dict) and _said(x.get(a), 3) and _said(x.get(b), 6)] if isinstance(v, list) else []


def validate(path, base=None):
    """→ [{name, ok, detail}]. Only what can be measured; the same file always gets the same answer."""
    try: D = json.load(open(path))
    except (OSError, ValueError) as e: return [{"name": "direction.json opens as JSON", "ok": False, "detail": str(e)}]
    out = []
    add = lambda name, ok, detail=None: out.append({"name": name, "ok": bool(ok), "detail": detail})
    P = D.get("product") if isinstance(D.get("product"), dict) else {}
    add("product: promise, audience and context are stated", all(_said(P.get(k)) for k in ("promise", "audience", "context")),
        [k for k in ("promise", "audience", "context") if not _said(P.get(k))] or None)
    dw = [x for x in D.get("done_when") or [] if _said(x)] if isinstance(D.get("done_when"), list) else []
    add("done_when: at least three observable statements", len(dw) >= 3, f"{len(dw)} found")
    if "art" in D:
        A = D["art"] if isinstance(D["art"], dict) else {}
        c = A.get("concept")
        add("art.concept: one idea from this product's world, not adjectives", _said(c, 16) and not GENERIC.match(c or ""),
            "missing" if not _said(c, 16) else f"'{c}' describes any product" if GENERIC.match(c) else None)
        pal = A.get("palette") if isinstance(A.get("palette"), dict) else {}
        need = ("background", "surface", "primary", "accent", "text")
        bad = [k for k in need if not HEX.match(str(pal.get(k) or ""))]
        add("art.palette: background, surface, primary, accent and text as #rrggbb", not bad, bad or None)
        if not bad:
            ct, cp = contrast(pal["text"], pal["background"]), contrast(pal["primary"], pal["background"])
            add("art.palette: text on background is legible (≥ 4.5:1)", ct >= 4.5, f"{ct}:1")
            add("art.palette: primary stands out from the background (≥ 3:1)", cp >= 3, f"{cp}:1")
            add("art.palette: accent is not the primary again", pal["accent"].lower() != pal["primary"].lower() and len({pal[k].lower() for k in need}) >= 4,
                "fewer than four distinct colours" if len({pal[k].lower() for k in need}) < 4 else None)
        ty = A.get("type") if isinstance(A.get("type"), dict) else {}
        add("art.type: display and body faces, with why", _said(ty.get("display"), 3) and _said(ty.get("body"), 3) and _said(ty.get("why")), None)
        add("art.shape and art.motion are decided", _said(A.get("shape")) and _said(A.get("motion")), None)
        av = [x for x in A.get("avoid") or [] if _said(x, 4)] if isinstance(A.get("avoid"), list) else []
        add("art.avoid: at least two things it must never look like", len(av) >= 2, f"{len(av)} found")
    if "play" in D:
        Y = D["play"] if isinstance(D["play"], dict) else {}
        pl = [x for x in Y.get("pillars") or [] if _said(x, 6)] if isinstance(Y.get("pillars"), list) else []
        add("play.pillars: two to four", 2 <= len(pl) <= 4, f"{len(pl)} found")
        L = Y.get("loop") if isinstance(Y.get("loop"), dict) else {}
        add("play.loop: verb, challenge, feedback and reward", all(_said(L.get(k), 4) for k in ("verb", "challenge", "feedback", "reward")),
            [k for k in ("verb", "challenge", "feedback", "reward") if not _said(L.get(k), 4)] or None)
        sec = L.get("seconds")
        add("play.loop.seconds: one turn of the loop takes ≤ 60 s", isinstance(sec, (int, float)) and not isinstance(sec, bool) and 0 < sec <= 60, sec)
        C = Y.get("controls") if isinstance(Y.get("controls"), dict) else {}
        add("play.controls: the inputs are named", any(_said(v, 4) for v in C.values()), None)
        F = Y.get("feel") if isinstance(Y.get("feel"), dict) else {}
        nums = [k for k, v in F.items() if isinstance(v, (int, float)) and not isinstance(v, bool) or isinstance(v, str) and re.search(r"\d", v)]
        add("play.feel: at least three tuned numbers (with units)", len(nums) >= 3, f"{len(nums)} found")
        fb = _pairs(Y.get("feedback"), "event", "response")
        add("play.feedback: at least four event → response pairs", len(fb) >= 4, f"{len(fb)} found")
        cv = [x for x in Y.get("curve") or [] if isinstance(x, dict) and isinstance(x.get("at_seconds"), (int, float)) and _said(x.get("introduces"), 6)] if isinstance(Y.get("curve"), list) else []
        ts = [x["at_seconds"] for x in cv]
        add("play.curve: at least three steps, later each time", len(cv) >= 3 and ts == sorted(ts) and len(set(ts)) == len(ts), ts or "none")
        add("play.fail and play.mastery are decided", _said(Y.get("fail")) and _said(Y.get("mastery")), None)
        pt = [x for x in Y.get("playtest") or [] if _said(x) and x.strip().endswith("?")] if isinstance(Y.get("playtest"), list) else []
        add("play.playtest: at least three questions for a person who plays it", len(pt) >= 3, f"{len(pt)} found")
    if "interaction" in D:
        I = D["interaction"] if isinstance(D["interaction"], dict) else {}
        add("interaction.primary_task is stated", _said(I.get("primary_task")), None)
        n = I.get("taps_to_value")
        add("interaction.taps_to_value: a number", isinstance(n, int) and not isinstance(n, bool) and 0 <= n <= 12, n)
        sc = [x for x in I.get("screens") or [] if isinstance(x, dict) and _said(x.get("name"), 2) and _said(x.get("job"), 8)] if isinstance(I.get("screens"), list) else []
        add("interaction.screens: every screen has its one job", len(sc) >= 1 and len(sc) == len(I.get("screens") or []), f"{len(sc)} of {len(I.get('screens') or [])}")
        st = I.get("states") if isinstance(I.get("states"), dict) else {}
        add("interaction.states: at least three designed states (empty, loading, error, success)", len([k for k, v in st.items() if _said(v)]) >= 3, sorted(st) or "none")
        add("interaction.feedback: at least three event → response pairs", len(_pairs(I.get("feedback"), "event", "response")) >= 3, None)
    if "keeps" in D:
        add("keeps: what stays exactly as it is", isinstance(D["keeps"], list) and any(_said(x, 6) for x in D["keeps"]), None)
    return out


MOODS = ("heroic", "calm", "tense", "playful", "mysterious", "sad", "adventure")
SOUND_PRESETS = ("coin", "jump", "laser", "explosion", "hit", "powerup", "blip", "footstep", "whoosh", "splash", "magic", "click", "alarm", "thud")   # AudioCraft's sfx presets
SOUND_SHAPE = {"pitch": (0.25, 4), "length": (0.25, 4), "bright": (0.1, 3), "reverb": (0, 0.8)}
KEYS = ("C", "C#", "Db", "D", "D#", "Eb", "E", "F", "F#", "Gb", "G", "G#", "Ab", "A", "A#", "Bb", "B")
PLAYERS = ["idle", "new", "practised"]   # the bots a new game brings (BOTS in the starter's rules.js)


def new_game(spec):
    """A new game gets the whole play loop (plan v3): its sound comes from its feedback table, and its balance is played and tuned."""
    return spec.get("deliverable") == "game" and not (spec.get("mode") or {}).get("existing")


def game_lines(spec):
    """What a new game's direction also decides: how it sounds and how long a run lasts. The departments and the bots take them from here."""
    a = spec.get("assets") or {}
    stated = not any(x.startswith("music mood not named") for x in spec.get("assumptions") or [])
    L = ["play.runs: {\"new\": [min, max], \"practised\": [min, max]}: how many seconds one run lasts (start to win or lose, median) for a first-time player and for one "
         "who has played for an hour. Choose them for this game and its moment of use; tests/playthrough.mjs plays both, and the balance is tuned to them."]
    if a.get("sfx"):
        L.append("play.sounds: 4 to 14 sounds, one for each play.feedback event that should be heard, so the game sounds like its own world instead of a stock arcade: "
                 "{name (file name, a-z0-9_-), event, preset, pitch?, length?, wave?, bright?, reverb?}. preset is the gesture (" + ", ".join(SOUND_PRESETS) + "); the rest is the "
                 "material: pitch and length multiply (0.25 to 4), wave is sine (soft), triangle (woody), square (retro) or saw (harsh), bright 0.1 to 3, reverb 0 to 0.8. Keep one family "
                 "of materials across the set; the reward is the most pleasant sound and the most frequent sound is the shortest and quietest in character."
                 + (" The request's own words suggest: " + ", ".join(a["sfx"]) + "." if not any(x.startswith("sound effects not listed") for x in spec.get("assumptions") or []) else ""))
    if a.get("music"):
        L.append("play.music: {mood (" + ", ".join(MOODS) + "), key?, tempo?, why}: " + (f"the request asks for {a['music']['mood']} music." if stated else
                 "nobody named a mood, so choose the one this world and this pace need."))
    return L


def validate_game(D, sfx=True, music=True):
    """The checks for what game_lines asks. Shape only: whether it sounds right is listened to, whether it plays right is played."""
    out, Y = [], D.get("play") if isinstance(D.get("play"), dict) else {}
    add = lambda name, ok, detail=None: out.append({"name": name, "ok": bool(ok), "detail": detail})
    num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)
    R = Y.get("runs") if isinstance(Y.get("runs"), dict) else {}
    band = lambda k: isinstance(R.get(k), list) and len(R[k]) == 2 and all(num(x) for x in R[k]) and 0 < R[k][0] < R[k][1]
    add("play.runs: how long a run lasts for a new and a practised player, [min, max] seconds each", band("new") and band("practised"), Y.get("runs"))
    if sfx:
        S = Y.get("sounds") if isinstance(Y.get("sounds"), list) else []
        bad = [str((x or {}).get("name") if isinstance(x, dict) else x) for x in S if not (isinstance(x, dict) and re.fullmatch(r"[a-z0-9][a-z0-9_-]*", str(x.get("name") or ""))
               and _said(x.get("event"), 3) and x.get("preset") in SOUND_PRESETS and x.get("wave") in (None, "sine", "triangle", "square", "saw")
               and all(x.get(k) is None or num(x[k]) and lo <= x[k] <= hi for k, (lo, hi) in SOUND_SHAPE.items()) and set(x) <= {"name", "event", "preset", "wave", *SOUND_SHAPE})]
        names = [x.get("name") for x in S if isinstance(x, dict)]
        add("play.sounds: 4 to 14 sounds, each with its own name, event and preset, shapes in range", 4 <= len(S) <= 14 and not bad and len(set(names)) == len(names), bad or f"{len(S)} found")
    if music:
        M = Y.get("music") if isinstance(Y.get("music"), dict) else {}
        add("play.music: a mood AudioCraft plays, and why", M.get("mood") in MOODS and _said(M.get("why"), 8) and M.get("key") in (None, *KEYS)
            and (M.get("tempo") is None or isinstance(M["tempo"], int) and 40 <= M["tempo"] <= 220), M or None)
    return out


# ---------------------------------------------------------------- the play pass: what the visual review is to the look, for the play
PLAY_CHECKS = {
    "first-ten": "A first-time player acts within three seconds and earns something within ten, without reading more than a line.",
    "answers": "Every action and every outcome is answered in the same step, seen and heard (frames around the event, and window.__game.sounds).",
    "no-dead-time": "There is always a decision to make: no stretch over about three seconds where doing nothing is right.",
    "new-things": "Each step of the curve asks for something new, not only faster; most new players see at least the second one.",
    "fair-fail": "Every loss could be seen coming and named afterwards; the shortest runs are mistakes, not bad luck. Count it over 40 runs: "
                 "losses whose warning showed for under a second are the rules' fault, so change the rules.",
    "practice-pays": "A practised player lasts longer or scores more by doing something a new one does not, not by waiting.",
    "risk": "A tempting risk keeps coming back: a safe choice and a better-paid dangerous one.",
    "another-go": "The result names what to beat, retry is one input and under a second, and the second run differs from the first.",
}


def tune_work_order(spec):
    return {"brief": f"Play {spec['title']}, measure it, and make it better to play. The checks after this one ask whether it works and how it looks; this pass decides whether anyone wants a second go.",
            "tools": ["node tests/playthrough.mjs (20 runs per player in about a second)", "Playwright + Chromium with ?bot=new and ?bot=practised: the real build, played",
                      "the playcraft skill, for the vocabulary"],
            "instructions": [
                "Read the runs already measured (the play.runs report in the hand-off) beside the direction: play.runs, play.curve, play.feel, play.mastery. Look at the shortest runs first, then the "
                "medians, where runs end and what ends them, and which steps of the curve new players never reach. If it could not run, repair tests/playthrough.mjs first.",
                "Watch it: open the real build at phone size with ?bot=new, then ?bot=practised, and save a frame every 100 ms around what matters (the first input, a reward, a near miss, a new step, the "
                "fail, the retry). Open the frames in order and look: does the eye know what happened, does the hit land, is the next threat readable? Then play it with scripted input of your own.",
                "Answer every check in play.json: " + " ".join(f"{k}: {v}" for k, v in PLAY_CHECKS.items()),
                "Change what is wrong, the most noticeable first: the numbers in one place (TUNE), then the rules (a step that only gets faster gets a new idea; a dominant strategy gets a counter; a dull "
                "stretch gets a risk worth taking), then the answers (particles, sound, hit-stop, camera). Cut what serves no pillar. Run the playthrough again after every change.",
                "Never tune the bots to reach the numbers: `new` stays late and imprecise, `practised` sees only what a person sees. If the target in play.runs turns out wrong for this game, change it in "
                "direction.json and say why.",
                "Stop when every check is yes or fixed, or after three rounds of changes; what is left goes in `left`, honestly. Better to play is not a claim of fun: a person answers play.playtest.",
                'Write play.json: {"checks": [{"id": "first-ten", "verdict": "yes|fixed|no", "evidence": "what the frames or the runs showed"}, …one per check], "changes": [{"what": "…", "why": "…"}], '
                '"runs": {"before": {"new": s, "practised": s}, "after": {"new": s, "practised": s}}, "left": ["…"]}. Submit it with the files you changed.'],
            "expected": [{"path": "play.json", "format": "json", "keys": ["checks", "changes", "runs"], "validate": "play_pass", "role": "play_pass"}],
            "license": "owned by the project"}


def validate_play(path, base=None):
    try: D = json.load(open(path))
    except (OSError, ValueError) as e: return [{"name": "play.json opens as JSON", "ok": False, "detail": str(e)}]
    out = []
    add = lambda name, ok, detail=None: out.append({"name": name, "ok": bool(ok), "detail": detail})
    C = {c.get("id"): c for c in D.get("checks") or [] if isinstance(c, dict)}
    short = [k for k in PLAY_CHECKS if (C.get(k) or {}).get("verdict") not in ("yes", "fixed", "no") or not _said((C.get(k) or {}).get("evidence"), 15)]
    add("every play check is answered (yes, fixed or no) with what was seen or measured", not short, short or None)
    no, left = [k for k, c in C.items() if c.get("verdict") == "no"], [x for x in D.get("left") or [] if _said(x, 6)]
    add("what is still wrong is listed in `left`", len(left) >= len(no), no or None)
    ch = [c for c in D.get("changes") or [] if isinstance(c, dict) and _said(c.get("what"), 6) and _said(c.get("why"), 6)]
    fixed = [k for k, c in C.items() if c.get("verdict") == "fixed"]
    add("every change says what and why, and a check marked fixed has a change behind it", len(ch) == len(D.get("changes") or []) and (ch or not fixed), fixed or None)
    R = D.get("runs") if isinstance(D.get("runs"), dict) else {}
    add("runs: the medians before and after, for a new and a practised player",
        all(isinstance((R.get(w) or {}).get(p), (int, float)) for w in ("before", "after") for p in ("new", "practised")), R or None)
    return out


def validate_playthrough(path, base=None, project=None):
    """The game's driver plays THIS game: the starter's toy rules are not it."""
    import os
    from . import builtins
    rules, toy = os.path.join(project or "", "rules.js"), os.path.join(builtins.STARTERS, "canvas-game", "rules.js")
    same = os.path.isfile(rules) and os.path.isfile(toy) and open(rules, encoding="utf-8").read() == open(toy, encoding="utf-8").read() and "'../rules.js'" in open(path, encoding="utf-8").read()
    return [{"name": "tests/playthrough.mjs plays this game (rules.js is no longer the starter's toy)", "ok": not same, "detail": "rules.js is still the starter's example" if same else None}]


validate_playthrough.wants_project = True
VALIDATORS = {"direction": validate, "play_pass": validate_play, "playthrough": validate_playthrough}


def structure_lines(starter):
    """How a new game's code is laid out, so that it can be played by the hundred and looked at frame by frame."""
    if starter:
        return ["The scaffold is a working game to build on, not a blank page: rules.js (what happens: pure, seeded, no DOM), view.js (the only file that draws), game.js (states and one answer per "
                "event), kit/ (fixed timestep with hit-stop and slow motion, mouse/touch/keyboard input, shake, particles and squash, sound that is ready on the first tap). Keep that split and the kit, "
                "extend them freely, and replace the toy in rules.js, view.js and ANSWERS completely. A 3D game replaces view.js with a three.js renderer (vendored into the project, no CDN) and keeps the rest.",
                "Write this game's own BOTS (idle, new, practised) in rules.js and keep tests/playthrough.mjs running: `node tests/playthrough.mjs` plays 60 runs in a second. Use it while you build."]
    return ["Keep the rules apart from the drawing (a module with no DOM, a seeded generator, a fixed timestep), so that tests/playthrough.mjs can play whole runs without a browser: it writes one trace per "
            "run for the players idle, new and practised (PT_STRATEGY, PT_SEED, PT_SECONDS, PT_OUT; the format, with a score on the last line, is in docs/studio.md, TestCraft). GITCRAFT's own example is "
            "production/kit/starters/canvas-game."]


def build_lines(spec):
    """What the build is told. The floor below is how a game feels responsive and an interface feels made; the direction
    decides everything above the floor."""
    parts = scope(spec)
    if not parts: return []
    d = spec["deliverable"]
    L = ["Build to the approved creative direction (direction.json from design.direction, in the hand-off). It is the specification for how this looks"
         + (" and plays" if "play" in parts else " and behaves") + ": use its palette as named tokens (CSS custom properties or one constants module), its type, shape "
         "and motion rules, and nothing from art.avoid. A deliberate departure goes in your submission notes with the reason."]
    if "play" in parts:
        L += ["Game feel is built in, not added later: implement every play.feedback pair (the action answers on screen and in sound in the same frame), "
              "the play.feel numbers as named constants in one place, and the play.curve steps at their times. Input is read every frame and never dropped; "
              "a fail is telegraphed before it lands; retry is one input and under a second.",
              "The first ten seconds teach by play: the player acts within three seconds of starting, with at most one line of instruction. No tutorial wall.",
              "Expose the run's state for measurement: window.__game = {state: 'title'|'playing'|'failing'|'over', score, time, ...numbers that change during play}. "
              "PLAYCRAFT reads it; without it the play session is scored from pixels alone.",
              "Play it yourself at phone and desktop size before submitting, and tune play.feel by playing. Record the values you kept in direction.json's play.feel "
              "if they changed. Fun is not claimed: the play.playtest questions go to a person at release."]
    if "interaction" in parts:
        L += ["Design every state in interaction.states (empty, loading, error, success): none is left to a browser default or a blank screen.",
              "The primary task takes interaction.taps_to_value taps from opening the app; each interaction.feedback pair answers within 100 ms "
              "(pressed states, optimistic updates, focus that stays where the person is)."]
    if d in ("app", "site") or "art" in parts:
        L.append("Craft floor (ui-design skill, references/craft.md): one type scale, one spacing scale, touch targets ≥ 44 px, safe areas, visible focus, "
                 "reduced-motion respected, no layout shift on load. Look at it at iPhone and desktop size before submitting.")
        L.append("A chart, gesture, agent view or shader that is slow to build well by hand may come from an outside source, restyled to this direction: "
                 "references/resources.md in the same skill says which fits the stack, its cost on a phone and its licence. Optional.")
    return L


def human_checks(D):
    """What only a person can answer. Listed at release under 'Needs a person'; never counted as passed."""
    out = []
    for q in ((D.get("play") or {}).get("playtest") or []):
        if isinstance(q, str) and q.strip(): out.append({"kind": "playtest", "question": q.strip()})
    if D.get("art"): out.append({"kind": "look", "question": "Does it look like the direction's concept (" + str((D["art"] or {}).get("concept"))[:90] + "), and like nothing in its avoid list?"})
    for x in D.get("done_when") or []:
        if isinstance(x, str) and x.strip(): out.append({"kind": "done", "question": x.strip()})
    return out
