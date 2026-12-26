/* Chapter 04 — interactive schematic map of the three basins. */
(function (F) {
  const px = (lon, lat) => [(lon - 79.9) * 88.3, (30.5 - lat) * 100];
  const pathOf = (pts) => 'M' + pts.map(([lo, la]) => px(lo, la).map((v) => v.toFixed(1)).join(' ')).join('L');
  const state = { current: 'tamakoshi', nodes: {} };

  F.initMap = function () {
    const svg = F.$('#nepalMap'), S = F.svg;
    S('path', { d: pathOf(F.NEPAL_OUTLINE) + 'Z', class: 'outline' }, svg);
    const rivers = S('g', {}, svg), pins = S('g', {}, svg);
    Object.entries(F.BASINS).forEach(([id, b]) => {
      const g = S('g', { class: 'basin', 'data-basin': id }, rivers);
      [b.course, ...(b.extra || [])].forEach((c) => {
        S('path', { d: pathOf(c), class: 'rv', stroke: b.accent }, g);
        S('path', { d: pathOf(c), class: 'rv-flow' }, g);
      });
      const [lx, ly] = px(...b.label);
      S('text', { x: lx, y: ly, class: 'basin-label' }, g).textContent = b.name;
      b.stations.forEach((s) => {
        const [x, y] = px(s.lon, s.lat);
        const pin = S('g', { class: 'pin', tabindex: 0, role: 'button', 'aria-label': `${s.name} station, ${b.name} basin` }, pins);
        if (b.level > 0) S('circle', { cx: x, cy: y, r: 9, class: 'pulse', fill: F.LEVELS[b.level].color }, pin);
        S('circle', { cx: x, cy: y, r: 5.5, fill: F.LEVELS[b.level].color, stroke: '#fff', 'stroke-width': 2 }, pin);
        const pick = () => select(id, true);
        pin.addEventListener('click', pick);
        pin.addEventListener('keydown', (e) => (e.key === 'Enter' || e.key === ' ') && (e.preventDefault(), pick()));
      });
      g.addEventListener('click', () => select(id, true));
      state.nodes[id] = g;
    });

    const tabs = F.$('#basinTabs');
    Object.entries(F.BASINS).forEach(([id, b]) => {
      const t = F.el(`<button role="tab" type="button" data-basin="${id}">${b.name}</button>`);
      t.addEventListener('click', () => select(id, true));
      tabs.appendChild(t);
    });
    select('tamakoshi', false);
  };

  function select(id, announce) {
    const b = F.BASINS[id], lvl = F.LEVELS[b.level];
    state.current = id;
    Object.entries(state.nodes).forEach(([k, g]) => g.classList.toggle('active', k === id));
    F.$$('#basinTabs button').forEach((t) => { const on = t.dataset.basin === id; t.setAttribute('aria-selected', on); t.tabIndex = on ? 0 : -1; });
    F.$('#basinStory').innerHTML = `
      <h3>${b.river}</h3>
      <p class="status" style="--c:${lvl.color}"><span aria-hidden="true">${lvl.icon}</span> ${b.status} <span class="mock-tag">Mock</span></p>
      <p class="lead">${b.story}</p>
      <p><strong>${b.focus}</strong></p>
      <p class="muted">${b.why}</p>
      <p class="muted small">Communities downstream: ${b.villages.join(' · ')}</p>
      <p><a class="btn" href="#forecast" data-go="${id}">See the forecast →</a></p>`;
    F.$('#basinStory [data-go]').addEventListener('click', () => document.dispatchEvent(new CustomEvent('basin', { detail: id })));
    if (announce) document.dispatchEvent(new CustomEvent('basin-quiet', { detail: id }));
  }
  F.selectBasin = select;
})(window.Flood);
