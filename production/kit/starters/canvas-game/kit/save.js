// What is remembered between visits. Some browsers refuse storage (private windows, embedded pages): the game then plays on and forgets.
const kept = {};
export const save = {
  get(k) { try { return localStorage.getItem(k) ?? kept[k] ?? null; } catch { return kept[k] ?? null; } },
  set(k, v) { kept[k] = String(v); try { localStorage.setItem(k, v); } catch { /* remembered until the page closes */ } },
};
