/* Chapter 05 — discharge forecast with an uncertainty band. Reads Flood.api (mock by default). */
(function (F) {
  const W = 800, H = 380, M = { l: 62, r: 24, t: 24, b: 46 };
  let current = 'tamakoshi', fc, idx = 4, parts = {};

  F.initForecast = function () {
    const tabs = F.$('#fcTabs');
    Object.entries(F.BASINS).forEach(([id, b]) => {
      const t = F.el(`<button role="tab" type="button" data-basin="${id}">${b.name}</button>`);
      t.addEventListener('click', () => set(id));
      tabs.appendChild(t);
    });
    const svg = F.$('#fcChart');
    const move = (e) => {
      const r = svg.getBoundingClientRect();
      const x = ((e.clientX - r.left) / r.width) * W;
      idx = F.clamp(Math.round(((x - M.l) / (W - M.l - M.r)) * 6), 0, 6); draw();
    };
    svg.addEventListener('pointermove', move); svg.addEventListener('pointerdown', move);
    svg.addEventListener('keydown', (e) => {
      if (e.key === 'ArrowRight') idx = Math.min(6, idx + 1); else if (e.key === 'ArrowLeft') idx = Math.max(0, idx - 1); else return;
      e.preventDefault(); draw();
    });
    ['basin', 'basin-quiet'].forEach((n) => document.addEventListener(n, (e) => set(e.detail)));
    set('tamakoshi');
  };

  function set(id) {
    current = id; fc = F.api.getForecast(id);
    idx = fc.days.reduce((a, d, i) => (d.prob > fc.days[a].prob ? i : a), 0); // start on the riskiest day
    F.$$('#fcTabs button').forEach((t) => { const on = t.dataset.basin === id; t.setAttribute('aria-selected', on); t.tabIndex = on ? 0 : -1; });
    F.$('#fcTable').innerHTML = `<table><caption>${F.BASINS[id].river} — mock forecast (${fc.unit})</caption><thead><tr><th>Day</th><th>Median</th><th>10%</th><th>90%</th><th>Chance above threshold</th></tr></thead><tbody>${fc.days.map((d) => `<tr><td>${d.label}</td><td>${Math.round(d.median)}</td><td>${Math.round(d.lower)}</td><td>${Math.round(d.upper)}</td><td>${Math.round(d.prob * 100)}%</td></tr>`).join('')}</tbody></table>`;
    draw(true);
  }

  function draw(full) {
    const svg = F.$('#fcChart'), S = F.svg;
    const days = fc.days;
    const maxY = Math.max(...days.map((d) => d.upper), fc.threshold) * 1.08;
    const minY = Math.min(...days.map((d) => d.lower)) * 0.8;
    const X = (i) => M.l + (i / 6) * (W - M.l - M.r);
    const Y = (v) => H - M.b - ((v - minY) / (maxY - minY)) * (H - M.t - M.b);
    svg.innerHTML = '';
    // grid + axes
    for (let i = 0; i <= 4; i++) {
      const v = minY + ((maxY - minY) * i) / 4, y = Y(v);
      S('line', { x1: M.l, x2: W - M.r, y1: y, y2: y, class: 'grid' }, svg);
      S('text', { x: M.l - 10, y: y + 4, class: 'ax', 'text-anchor': 'end' }, svg).textContent = Math.round(v / 10) * 10;
    }
    S('text', { x: 0, y: 14, class: 'ax' }, svg).textContent = 'Discharge (' + fc.unit + ')';
    days.forEach((d, i) => S('text', { x: X(i), y: H - 16, class: 'ax' + (i === idx ? ' on' : ''), 'text-anchor': 'middle' }, svg).textContent = i === 0 ? 'Today' : '+' + i + 'd');
    // band
    const up = days.map((d, i) => `${X(i)} ${Y(d.upper)}`).join('L');
    const lo = days.map((d, i) => `${X(i)} ${Y(d.lower)}`).reverse().join('L');
    S('path', { d: `M${up}L${lo}Z`, fill: 'url(#bandfill)', class: 'band' }, svg);
    // threshold
    S('line', { x1: M.l, x2: W - M.r, y1: Y(fc.threshold), y2: Y(fc.threshold), class: 'thr' }, svg);
    S('text', { x: W - M.r, y: Y(fc.threshold) - 8, class: 'ax thr-l', 'text-anchor': 'end' }, svg).textContent = `Watch threshold (illustrative) ${fc.threshold}`;
    // median
    const med = S('path', { d: 'M' + days.map((d, i) => `${X(i)} ${Y(d.median)}`).join('L'), class: 'median' }, svg);
    if (full && !F.reduced) {
      const l = med.getTotalLength(); med.style.strokeDasharray = l; med.style.strokeDashoffset = l;
      med.getBoundingClientRect(); med.style.transition = 'stroke-dashoffset 1.4s cubic-bezier(.22,.7,.2,1)'; med.style.strokeDashoffset = 0;
    }
    // cursor
    const d = days[idx], lvl = F.levelFor(d.prob);
    S('line', { x1: X(idx), x2: X(idx), y1: M.t, y2: H - M.b, class: 'cursor' }, svg);
    S('circle', { cx: X(idx), cy: Y(d.median), r: 6, fill: lvl.color, stroke: '#fff', 'stroke-width': 2 }, svg);
    svg.setAttribute('aria-label', `${F.BASINS[current].river} forecast, mock data. ${d.label}: median ${Math.round(d.median)} cubic metres per second, ${Math.round(d.prob * 100)} percent chance of exceeding the watch threshold.`);
    readout(d, lvl);
  }

  function readout(d, lvl) {
    const pct = Math.round(d.prob * 100);
    F.$('#fcGauge').innerHTML = `
      <div class="ring" style="--p:${pct}; --c:${lvl.color}"><b>${pct}%</b><span>chance of exceeding the watch threshold · ${d.label.toLowerCase()}</span></div>
      <p class="lvl" style="--c:${lvl.color}"><span aria-hidden="true">${lvl.icon}</span> ${lvl.name}</p>`;
    F.$('#fcSummary').textContent = `${F.BASINS[current].name}, ${d.label.toLowerCase()}: most likely about ${Math.round(d.median)} ${fc.unit}, and very likely between ${Math.round(d.lower)} and ${Math.round(d.upper)}. ${lvl.text}`;
    const widthPct = Math.round(((d.upper - d.lower) / d.median) * 100);
    F.$('#fcWhy').textContent = `The range is ${widthPct}% of the median. Forecasts get wider further ahead, because small errors in rainfall compound as water travels downstream.`;
  }
})(window.Flood);
