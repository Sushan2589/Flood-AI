/* Early-warning page: deliberately static, no scroll effects or decorative animation. */
(function (F) {
  const lvlIndex = (p) => F.LEVELS.indexOf(F.levelFor(p));
  const state = { id: new URLSearchParams(location.search).get('basin') || 'tamakoshi' };
  if (!F.BASINS[state.id]) state.id = 'tamakoshi';

  function render() {
    const b = F.BASINS[state.id], fc = F.api.getForecast(state.id);
    const peak = fc.days.reduce((a, d) => (d.prob > a.prob ? d : a), fc.days[0]);
    const li = lvlIndex(peak.prob), lvl = F.LEVELS[li];
    F.$$('#choose button').forEach((x) => x.setAttribute('aria-checked', x.dataset.id === state.id));
    F.$('#level').style.setProperty('--c', lvl.color);
    F.$('#level').innerHTML = `<p class="kicker">${b.river} · ${peak.label === 'Today' ? 'today' : 'peak risk ' + peak.label}</p>
      <h2 id="levelName"><span aria-hidden="true">${lvl.icon}</span> ${lvl.name.toUpperCase()}</h2><p class="big">${lvl.text}</p>`;
    F.$('#doList').innerHTML = F.PRECAUTIONS[lvl.id].map((t) => `<li>${t}</li>`).join('');
    F.$('#where').innerHTML = b.villages.map((v, i) => {
      const l = F.LEVELS[Math.max(0, li - (i === 0 ? 0 : i === 1 ? 0 : 1))];
      return `<li style="--c:${l.color}"><span class="chip"><span aria-hidden="true">${l.icon}</span> ${l.name}</span> ${v}</li>`;
    }).join('');
    F.$('#facts').innerHTML = `<div><dt>Highest risk</dt><dd>${peak.label}</dd></div>
      <div><dt>Chance of exceeding threshold</dt><dd>${Math.round(peak.prob * 100)}%</dd></div>
      <div><dt>Likely flow at peak</dt><dd>${Math.round(peak.median)} ${fc.unit}</dd></div>
      <div><dt>Likely range (10–90%)</dt><dd>${Math.round(peak.lower)}–${Math.round(peak.upper)} ${fc.unit}</dd></div>`;
    history.replaceState(null, '', '?basin=' + state.id);
  }

  const choose = F.$('#choose');
  Object.entries(F.BASINS).forEach(([id, b]) => {
    const btn = F.el(`<button type="button" role="radio" data-id="${id}">${b.name}</button>`);
    btn.addEventListener('click', () => { state.id = id; render(); });
    choose.appendChild(btn);
  });
  F.$('#legend').innerHTML = F.LEVELS.map((l) => `<li style="--c:${l.color}"><span class="chip"><span aria-hidden="true">${l.icon}</span> ${l.name}</span> ${l.text}</li>`).join('');
  render();
})(window.Flood);
