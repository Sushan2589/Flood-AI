/* Shared helpers. Scripts are classic (non-module) and share the `Flood` namespace so the
   page can also be inlined into a Streamlit component. */
window.Flood = window.Flood || {};
(function (F) {
  F.$ = (s, r = document) => r.querySelector(s);
  F.$$ = (s, r = document) => Array.from(r.querySelectorAll(s));
  F.clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  F.lerp = (a, b, t) => a + (b - a) * t;
  F.reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  F.NS = 'http://www.w3.org/2000/svg';
  F.svg = (tag, attrs = {}, parent) => {
    const el = document.createElementNS(F.NS, tag);
    for (const k in attrs) el.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(el);
    return el;
  };
  // Small deterministic PRNG so landscapes look identical on every load.
  F.rng = (seed) => () => {
    seed |= 0; seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  F.erf = (x) => {
    const s = Math.sign(x); x = Math.abs(x);
    const t = 1 / (1 + 0.3275911 * x);
    const y = 1 - (((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t - 0.284496736) * t + 0.254829592) * t * Math.exp(-x * x);
    return s * y;
  };
  F.normalCdf = (z) => 0.5 * (1 + F.erf(z / Math.SQRT2));
  F.el = (html) => { const t = document.createElement('template'); t.innerHTML = html.trim(); return t.content.firstChild; };
})(window.Flood);
