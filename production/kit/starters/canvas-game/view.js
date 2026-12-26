// WHAT IT LOOKS LIKE. The only file that draws the world: replace it with this game's own art, to direction.json.
// For a 3D game, replace it with a three.js renderer behind the same function and leave the other files as they are.
import { W, H } from './rules.js';

const css = getComputedStyle(document.documentElement);
export const C = Object.fromEntries(['bg', 'surface', 'primary', 'accent', 'text', 'danger'].map((k) => [k, css.getPropertyValue('--' + k).trim()]));

export function view(canvas) {
  const cx = canvas.getContext('2d'); let s = 1, ox = 0, oy = 0;
  const fit = () => {
    const d = Math.min(2, devicePixelRatio || 1);  // above 2x costs fill rate and shows nothing
    canvas.width = innerWidth * d; canvas.height = innerHeight * d;
    s = Math.min(canvas.width / W, canvas.height / H); ox = (canvas.width - W * s) / 2; oy = (canvas.height - H * s) / 2;
  };
  addEventListener('resize', fit); fit();
  const dot = (x, y, r, fill) => { cx.fillStyle = fill; cx.beginPath(); cx.arc(x, y, Math.max(0, r), 0, 7); cx.fill(); };
  return {
    toWorld: (px, py) => { const d = canvas.width / innerWidth; return { x: (px * d - ox) / s, y: (py * d - oy) / s, k: d / s }; },
    draw(w, feel) {
      cx.setTransform(1, 0, 0, 1, 0, 0); cx.fillStyle = C.bg; cx.fillRect(0, 0, canvas.width, canvas.height);
      const j = feel.offset(); cx.setTransform(s, 0, 0, s, ox + j.x * s, oy + j.y * s);
      cx.globalAlpha = 0.25; for (let i = 0; i < 26; i++) dot((i * 97) % W, ((i * 173 + w.t * (24 + (i % 3) * 18)) % (H + 40)) - 20, 1 + (i % 3) * 0.6, C.text); cx.globalAlpha = 1;
      for (const o of w.things) { if (o.rock) { cx.fillStyle = C.danger; cx.save(); cx.translate(o.x, o.y); cx.rotate(w.t * 2 + o.x); cx.fillRect(-o.r * 0.85, -o.r * 0.85, o.r * 1.7, o.r * 1.7); cx.restore(); } else { cx.globalAlpha = 0.25; dot(o.x, o.y, o.r * 1.9, C.accent); cx.globalAlpha = 1; dot(o.x, o.y, o.r, C.accent); } }
      const p = w.player, q = feel.squash(), lean = Math.max(-0.35, Math.min(0.35, (p.target - p.x) * 0.012));
      if (!w.over) { cx.save(); cx.translate(p.x, p.y); cx.rotate(lean); cx.scale(1 + q, 1 - q); dot(0, 0, p.r, C.primary); dot(-6, -4, 3, C.bg); dot(6, -4, 3, C.bg); cx.restore(); }
      feel.draw(cx);
      const f = feel.flashing(); if (f) { cx.setTransform(1, 0, 0, 1, 0, 0); cx.globalAlpha = f.a; cx.fillStyle = f.color; cx.fillRect(0, 0, canvas.width, canvas.height); cx.globalAlpha = 1; }
    },
  };
}
