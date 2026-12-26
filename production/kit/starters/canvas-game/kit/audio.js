// Sound that is ready on the first touch and never late. Files are decoded up front; a sound with no file yet plays a placeholder
// tone, so the game is audible (and tunable) before the real assets arrive. Every play varies its pitch a little.
import { save } from './save.js';
export function audio(key) {
  let ac = null, out, sfx, tune, wide; const raw = {}, buf = {}, last = {}, log = [], loops = {};
  let muted = save.get(key + '_muted') === '1', level = 0;
  const decode = (n) => raw[n] && ac && !buf[n] && raw[n].then((b) => b && ac.decodeAudioData(b.slice(0))).then((b) => { if (b) buf[n] = b; }).catch(() => {});
  const wake = () => {
    if (!ac) {
      const AC = window.AudioContext || window.webkitAudioContext; if (!AC) return;
      ac = new AC(); out = ac.createDynamicsCompressor(); out.connect(ac.destination);
      sfx = ac.createGain(); sfx.connect(out); tune = ac.createGain(); wide = ac.createBiquadFilter(); wide.type = 'lowpass'; wide.connect(tune); tune.connect(out); tune.gain.value = 0.4;
      apply(); Object.keys(raw).forEach(decode);
    }
    if (ac.state === 'suspended' && !document.hidden) ac.resume();
  };
  const apply = () => { if (!ac) return; sfx.gain.value = muted ? 0 : 0.8; tune.gain.setTargetAtTime(muted ? 0 : 0.4, ac.currentTime, 0.05); wide.frequency.setTargetAtTime(700 * 26 ** level, ac.currentTime, 0.6); };
  for (const e of ['pointerdown', 'keydown', 'touchend']) addEventListener(e, wake, { capture: true });
  document.addEventListener('visibilitychange', () => { if (ac) document.hidden ? ac.suspend() : ac.resume(); });
  return {
    load(files) { for (const [n, url] of Object.entries(files)) { raw[n] = fetch(url).then((r) => (r.ok ? r.arrayBuffer() : null)).catch(() => null); decode(n); } },
    play(name, { vol = 1, rate = 1, vary = 0.06, pan = 0 } = {}) {
      log.push(name); if (log.length > 60) log.shift();                          // window.__game.sounds: proof that an event was heard
      if (!ac || muted || ac.currentTime - (last[name] || -1) < 0.03) return; last[name] = ac.currentTime;
      const g = ac.createGain(), p = ac.createStereoPanner ? ac.createStereoPanner() : null, r = rate * (1 + (Math.random() - 0.5) * 2 * vary), t = ac.currentTime;
      g.gain.value = vol; if (p) { p.pan.value = Math.max(-0.7, Math.min(0.7, pan)); g.connect(p); p.connect(sfx); } else g.connect(sfx);
      if (buf[name]) { const s = ac.createBufferSource(); s.buffer = buf[name]; s.playbackRate.value = r; s.connect(g); s.start(); return; }
      let h = 0; for (const c of name) h = (h * 31 + c.charCodeAt(0)) % 24; const o = ac.createOscillator(); o.type = 'triangle'; o.frequency.setValueAtTime(220 * 2 ** (h / 12) * r, t);
      g.gain.setValueAtTime(vol * 0.35, t); g.gain.exponentialRampToValueAtTime(0.001, t + 0.18); o.connect(g); o.start(t); o.stop(t + 0.2);
    },
    // call it once for the music and once for each ambience: every name loops on its own from the first input
    music(name) { const go = () => { if (loops[name] || !raw[name]) return; if (!ac || !buf[name]) { setTimeout(go, 250); return; } const l = loops[name] = ac.createBufferSource(); l.buffer = buf[name]; l.loop = true; l.connect(wide); l.start(); }; go(); },
    intensity(v) { const n = Math.max(0, Math.min(1, v)); if (Math.abs(n - level) > 0.01) { level = n; apply(); } },   // 0 muffled (menus) … 1 wide open
    mute(v = !muted) { muted = v; save.set(key + '_muted', v ? '1' : '0'); wake(); apply(); return muted; },
    get muted() { return muted; }, log,
  };
}
