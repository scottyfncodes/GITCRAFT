// THE WIRING: states, input, the clock, and one answer for every event. rules.js says what happens, view.js draws it.
import { create, step, BOTS, STAGES, HZ, W } from './rules.js';
import { view, C } from './view.js';
import { loop } from './kit/loop.js';
import { input } from './kit/input.js';
import { feel } from './kit/feel.js';
import { audio } from './kit/audio.js';
import { save } from './kit/save.js';

const $ = (id) => document.getElementById(id), KEY = '{{SLUG}}';
addEventListener('error', (e) => { $('error').textContent = `Something went wrong: ${e.message}`; $('error').hidden = false; });
const canvas = $('game'), scene = view(canvas), hands = input(canvas, scene.toWorld), fx = feel(), snd = audio(KEY), query = new URLSearchParams(location.search);
snd.load({ /* name: 'assets/audio/name.ogg' for every sound in the asset hand-off; music: 'assets/audio/music.ogg' */ });

// Every event in rules.js gets an answer here, in the same step: what is seen, what is heard, and whether time stops for it.
const ANSWERS = {
  catch: (e) => { fx.burst(e.x, e.y, { n: 8 + e.points * 2, color: C.accent, up: 90 }); fx.pop(e.x, e.y - 14, `+${e.points}`, C.text, 16 + e.points * 2); fx.kick(0.5); snd.play('catch', { rate: 1 + Math.min(e.streak, 12) / 12, vary: 0, pan: e.x / W * 2 - 1 }); },
  near: (e) => { fx.pop(e.x, e.y - 30, 'close! +2', C.primary, 18); fx.shake(0.18); snd.play('near', { pan: e.x / W * 2 - 1 }); },
  stage: (e) => { fx.pop(W / 2, 200, e.name, C.text, 34); snd.play('stage'); },
  fail: (e) => { time.freeze(90); fx.shake(0.9); fx.flash(C.danger); fx.burst(e.x, e.y, { n: 46, color: C.primary, speed: 340, life: 0.9, size: 6 }); snd.play('fail', { vary: 0 }); navigator.vibrate?.(60); },
};

let world = create(1), bot = null, seed = 0, best = Number(save.get(KEY + '_best') || 0), until = 0, paused = false, state = 'title';
const show = () => { $('title').hidden = state !== 'title'; $('over').hidden = state !== 'over'; $('paused').hidden = !paused; $('pause').hidden = state !== 'playing'; $('score').hidden = state === 'title' || state === 'over'; };
// start() plays. start('practised', 7, (w) => w.t > 40) lets a bot play a seed up to a moment, at once: rules.js is pure, so any moment
// is one call away. The shot list and the play pass use it as window.__game.watch(...).
function start(who = query.get('bot'), n = Number(query.get('seed')) || (Date.now() % 1e6) + ++seed, until) {
  world = create(n); bot = BOTS[who]?.(n) || null;
  if (bot && until) for (let i = 0; i < 600 * HZ && !world.over && !until(world); i++) step(world, bot(world, 1 / HZ), 1 / HZ);
  state = 'playing'; paused = false; time.scale = 1; hands.read(); snd.play('start'); snd.music('music'); show();
}
function finish() {
  const record = world.score > best; if (record) save.set(KEY + '_best', best = world.score);
  state = 'over'; until = performance.now() + 350;                               // a tap meant for the game never skips the result
  $('final').textContent = world.score; $('best').textContent = record ? 'New best' : `Best ${best}`; $('over').classList.toggle('record', record); if (record) snd.play('best'); show();
}
const pause = (v = !paused) => { if (state === 'playing') { paused = v; show(); } };
const go = () => { if (paused) pause(false); else if (state === 'title' || (state === 'over' && performance.now() > until)) start(); };

const time = loop({
  hz: HZ,
  step(dt) {
    if (paused || state === 'title' || state === 'over') return;
    if (state === 'playing') { step(world, bot ? bot(world, dt) : hands.read(), dt); for (const e of world.events) ANSWERS[e.type]?.(e); if (world.over) { state = 'failing'; until = performance.now() + 650; time.scale = 0.3; show(); } }
    else if (performance.now() > until) finish();
  },
  draw(real) {
    if (!paused) fx.update(real * time.scale); if (state === 'playing' && $('score').textContent !== String(world.score)) $('score').textContent = world.score;
    snd.intensity(paused || state !== 'playing' ? 0.15 : 0.55 + 0.45 * world.stage / (STAGES.length - 1)); scene.draw(world, fx);
  },
});

addEventListener('keydown', (e) => { if (e.code === 'Escape' || e.code === 'KeyP') pause(); else if (e.code === 'KeyM') mute(); else if ((e.code === 'Space' || e.code === 'Enter') && !e.repeat && e.target.tagName !== 'BUTTON') go(); });
for (const el of [canvas, $('title'), $('over'), $('paused')]) el.addEventListener('pointerdown', (e) => { if (!e.target.closest('a')) go(); });
$('pause').onclick = () => pause();
const mute = (v) => { const m = snd.mute(v); $('mute').setAttribute('aria-pressed', m); $('mute').setAttribute('aria-label', m ? 'Turn sound on' : 'Turn sound off'); };
$('mute').onclick = () => mute(); mute(snd.muted);
document.addEventListener('visibilitychange', () => { if (document.hidden) pause(true); });
// Read by TestCraft, PLAYCRAFT and the shot list. state: title | playing | failing (the instant of the loss) | over
window.__game = { get state() { return state; }, get paused() { return paused; }, get score() { return world.score; }, get time() { return world.t; }, get stage() { return world.stage; }, get best() { return best; }, get sounds() { return snd.log; }, get world() { return world; }, watch: start };
show();
if (query.has('bot')) start();
