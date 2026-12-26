/* Chapter 02 — scroll-driven explanation of rain, snowmelt and upstream conditions. */
(function (F) {
  F.initWater = function () {
    const sec = F.$('#water');
    const rain = F.$('#rainLines'), melt = F.$('#meltDrops');
    const r = F.rng(7);
    for (let i = 0; i < 60; i++) {
      const x = 20 + r() * 600, y = 20 + r() * 220;
      F.svg('line', { x1: x, y1: y, x2: x - 6, y2: y + 20, style: `animation-delay:${(-r() * 1.2).toFixed(2)}s` }, rain);
    }
    for (let i = 0; i < 22; i++) {
      const x = 80 + r() * 480, y = 150 + r() * 120;
      F.svg('circle', { cx: x, cy: y, r: 2 + r() * 2.5, style: `animation-delay:${(-r() * 3).toFixed(2)}s` }, melt);
    }
    const items = F.$$('#waterSteps li');
    F.onScene('water', (p) => {
      const step = Math.min(2, Math.floor(p * 3));
      sec.dataset.step = step;
      items.forEach((li, i) => li.classList.toggle('active', i === step));
    });
    sec.dataset.step = 0; items[0].classList.add('active');
  };
})(window.Flood);
