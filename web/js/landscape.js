/* Procedural Himalayan landscape — original SVG art, deterministic per seed. */
(function (F) {
  function ridge(rand, n, base, amp, sharp, xmin, xmax) {
    // Tent-shaped peaks give recognisable summits; midpoint displacement adds rocky detail.
    const w = xmax - xmin, count = Math.max(3, Math.round(2 + amp / 40));
    const peaks = Array.from({ length: count }, (_, i) => ({ x: xmin + (w * (i + 0.2 + rand() * 0.6)) / count, h: 0.45 + rand() * 0.55, wd: (w / count) * (0.9 + rand() * 0.8) }));
    const noise = new Array(n + 1).fill(0);
    let step = n, disp = 1;
    while (step > 1) {
      const half = step / 2;
      for (let i = half; i < n; i += step) noise[i] = (noise[i - half] + noise[i + half]) / 2 + (rand() - 0.5) * disp;
      disp *= 0.55; step = half;
    }
    const nmax = Math.max(...noise.map(Math.abs)) || 1;
    return noise.map((v, i) => {
      const x = xmin + w * (i / n);
      const tent = Math.max(...peaks.map((p) => p.h * Math.pow(Math.max(0, 1 - Math.abs(x - p.x) / p.wd), sharp)));
      const t = F.clamp(0.1 + tent * 0.85 + (v / nmax) * 0.1);
      return [x, base - t * amp];
    });
  }  const line = (pts) => pts.map((p, i) => (i ? 'L' : 'M') + p[0].toFixed(1) + ' ' + p[1].toFixed(1)).join('');
  const poly = (pts, bottom) => line(pts) + `L${pts[pts.length - 1][0]} ${bottom}L${pts[0][0]} ${bottom}Z`;

  function trees(rand, pts, minH, maxH, gap) {
    let d = '';
    for (let x = pts[0][0]; x < pts[pts.length - 1][0]; x += gap * (0.6 + rand() * 0.8)) {
      const seg = pts.reduce((a, p) => (Math.abs(p[0] - x) < Math.abs(a[0] - x) ? p : a));
      const h = minH + rand() * (maxH - minH), w = h * 0.3, y = seg[1] + 6;
      d += `M${(x - w).toFixed(1)} ${y.toFixed(1)}L${x.toFixed(1)} ${(y - h).toFixed(1)}L${(x + w).toFixed(1)} ${y.toFixed(1)}Z`;
    }
    return d;
  }

  function ribbon(x0, y0, y1, w0, w1) {
    const L = [], R = [], N = 70;
    for (let i = 0; i <= N; i++) {
      const t = i / N;
      const cx = x0 + Math.sin(t * 6.5 + 0.4) * (14 + 90 * t) * (1 - t * 0.25);
      const cy = y0 + (y1 - y0) * t;
      const nx = Math.cos(t * 6.5 + 0.4); // approximate normal direction
      const w = (w0 + (w1 - w0) * Math.pow(t, 1.5)) / 2;
      const len = Math.hypot(nx * 1, 1) || 1;
      L.push([cx - w / len, cy]); R.push([cx + w / len, cy]);
    }
    return { d: line(L) + R.reverse().map((p) => 'L' + p[0].toFixed(1) + ' ' + p[1].toFixed(1)).join('') + 'Z', center: L.map((p, i) => [(p[0] + R[R.length - 1 - i][0]) / 2, p[1]]) };
  }

  F.buildLandscape = function (svg) {
    const r = F.rng(2026);
    const S = F.svg;
    const defs = S('defs', {}, svg);
    const grad = (id, stops, y1, y2) => {
      const g = S('linearGradient', { id, gradientUnits: 'userSpaceOnUse', x1: 0, x2: 0, y1, y2 }, defs);
      stops.forEach(([o, c, a]) => S('stop', { offset: o, 'stop-color': c, 'stop-opacity': a ?? 1 }, g));
    };
    grad('gSky', [[0, '#0b2233'], [.55, '#2c6a8c'], [.85, '#cfe3ea'], [1, '#f2d6b8']], 0, 620);
    grad('gL0', [[0, '#ffffff'], [.38, '#eef6fa'], [.5, '#a9cadb'], [1, '#6d97ae']], 120, 520);
    grad('gL1', [[0, '#f4fafc'], [.25, '#cfe2ec'], [.45, '#7ea4b8'], [1, '#52798c']], 300, 600);
    grad('gFog', [[0, '#e7f1f5', 0], [.6, '#e7f1f5', .5], [1, '#e7f1f5', 0]], 0, 1);
    const fogG = S('linearGradient', { id: 'gFogH', x1: 0, x2: 0, y1: 0, y2: 1 }, defs);
    [[0, 0], [.55, .55], [1, 0]].forEach(([o, a]) => S('stop', { offset: o, 'stop-color': '#eaf4f8', 'stop-opacity': a }, fogG));
    const glow = S('radialGradient', { id: 'gGlow', cx: '50%', cy: '60%', r: '55%' }, defs);
    S('stop', { offset: 0, 'stop-color': '#ffe2bd', 'stop-opacity': .55 }, glow);
    S('stop', { offset: 1, 'stop-color': '#ffe2bd', 'stop-opacity': 0 }, glow);

    S('rect', { width: 1600, height: 900, fill: 'url(#gSky)' }, svg);
    S('rect', { width: 1600, height: 900, fill: 'url(#gGlow)' }, svg);

    const layer = (speed) => S('g', { class: 'layer', 'data-speed': speed }, svg);
    const X0 = -80, X1 = 1680;

    // L0 — distant snow massif
    let g = layer(0.1);
    const p0 = ridge(r, 128, 520, 360, 1.15, X0, X1);
    S('path', { d: poly(p0, 920), fill: 'url(#gL0)' }, g);
    // L1 — blue-grey spurs
    g = layer(0.18);
    const p1 = ridge(r, 128, 600, 230, 1.1, X0, X1);
    S('path', { d: poly(p1, 920), fill: 'url(#gL1)' }, g);
    S('rect', { y: 470, width: 1600, height: 150, fill: 'url(#gFogH)', class: 'fog f1' }, g);
    // L2 — misty forested ridge
    g = layer(0.28);
    const p2 = ridge(r, 64, 700, 160, 1.1, X0, X1);
    S('path', { d: poly(p2, 920), fill: '#4d7a6b' }, g);
    S('path', { d: trees(r, p2, 12, 26, 12), fill: '#3f6a5a' }, g);
    S('rect', { y: 590, width: 1600, height: 150, fill: 'url(#gFogH)', class: 'fog f2' }, g);
    // L3 — forest with the river
    g = layer(0.4);
    const p3 = ridge(r, 64, 790, 120, 1.1, X0, X1);
    S('path', { d: poly(p3, 920), fill: '#2b5744' }, g);
    S('path', { d: trees(r, p3, 18, 40, 13), fill: '#204a38' }, g);
    const rb = ribbon(800, 470, 930, 3, 34);
    S('path', { d: rb.d, fill: '#8fcbe3', opacity: .95, class: 'hero-river' }, g);
    S('path', { d: 'M' + rb.center.map((p) => p[0].toFixed(1) + ' ' + p[1].toFixed(1)).join('L'), fill: 'none', stroke: '#fff', 'stroke-opacity': .7, 'stroke-width': 1.6, 'stroke-dasharray': '2 14', class: 'hero-shine' }, g);
    S('rect', { y: 700, width: 1600, height: 140, fill: 'url(#gFogH)', class: 'fog f3' }, g);
    // L4 — near slope with rhododendrons
    g = layer(0.55);
    const p4 = ridge(r, 64, 890, 90, 1.1, X0, X1);
    S('path', { d: poly(p4, 960), fill: '#143427' }, g);
    S('path', { d: trees(r, p4, 34, 70, 18), fill: '#0d2a1f' }, g);
    [[110, 120], [265, 88], [1330, 100], [1480, 130], [1190, 80], [430, 70]].forEach(([x, s]) => {
      const seg = p4.reduce((a, p) => (Math.abs(p[0] - x) < Math.abs(a[0] - x) ? p : a));
      const u = S('use', { href: '#rhodo', x: x - s / 2, y: seg[1] - s * 0.55, width: s, height: s, class: 'hero-bloom' }, g);
    });
    return svg;
  };
})(window.Flood);
