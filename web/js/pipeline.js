/* Chapter 06 — the Flood AI pipeline as an interactive, animated diagram. */
(function (F) {
  const STAGES = [
    { id: 'data', name: 'Observe', title: 'Collect what the mountain tells us',
      text: 'Rainfall, temperature and modelled river discharge are gathered for each station — currently from Open-Meteo feeds, with Nepal DHM station records as the reference for locations. Every source is validated before it is trusted.',
      art: () => `<g class="dots">${[[60, 50], [60, 120], [60, 190]].map(([x, y], i) => `<circle cx="${x}" cy="${y}" r="13" fill="#7fc4de"/><text x="${x + 24}" y="${y + 5}" class="t">${['Rain gauges', 'Weather models', 'River stations'][i]}</text>`).join('')}</g>
        ${[50, 120, 190].map((y, i) => `<path d="M73 ${y}C200 ${y} 230 120 330 120" class="wire" style="animation-delay:${i * .4}s"/>`).join('')}<circle cx="345" cy="120" r="22" fill="#e7f2ea"/><text x="345" y="125" text-anchor="middle" class="t dark">Data</text>` },
    { id: 'features', name: 'Understand', title: 'Turn raw numbers into hydrological features',
      text: 'A single day of rain says little. Flood AI builds features hydrologists rely on: accumulated rainfall, lagged flows, how fast the river is rising, and how wet the catchment already is.',
      art: () => `${[0, 1, 2, 3, 4, 5, 6].map((i) => `<rect x="${30 + i * 26}" y="${150 - [30, 45, 20, 70, 55, 90, 40][i]}" width="16" height="${[30, 45, 20, 70, 55, 90, 40][i]}" fill="#7fc4de" opacity=".7" class="bar" style="animation-delay:${i * .1}s"/>`).join('')}
        <path d="M38 140L64 112 90 118 116 80 142 62 168 40 194 30" class="curve"/><text x="30" y="185" class="t">Daily rain → accumulated, lagged, trending</text>
        <path d="M230 90h70" class="wire"/><path d="M296 82l12 8-12 8" fill="none" stroke="#e8f2ea"/>
        ${['Rain 3-day sum', 'Flow lag 1–3 d', 'Rise rate', 'Soil wetness'].map((t, i) => `<g class="chip" style="animation-delay:${i * .25}s"><rect x="318" y="${40 + i * 34}" width="96" height="26" rx="13"/><text x="366" y="${57 + i * 34}" text-anchor="middle">${t}</text></g>`).join('')}` },
    { id: 'models', name: 'Specialise', title: 'Several specialised models, each with a point of view',
      text: 'Instead of trusting one model, the research prototype compares tree-based learners — ExtraTrees, LightGBM, CatBoost and XGBoost — and we test them honestly against simply repeating yesterday’s flow.',
      art: () => ['ExtraTrees', 'LightGBM', 'CatBoost', 'XGBoost'].map((n, i) => `<g><text x="20" y="${44 + i * 48}" class="t">${n}</text><path d="M110 ${48 + i * 48}C170 ${20 + i * 48} 220 ${70 + i * 48 - (i % 2) * 40} 300 ${44 + i * 48 + (i % 2 ? 8 : -8)}S380 ${48 + i * 48} 410 ${44 + i * 48}" class="curve m${i}"/></g>`).join('') },
    { id: 'ensemble', name: 'Combine', title: 'An ensemble that knows what it doesn’t know',
      text: 'Where the models agree, confidence is high; where they diverge, the band widens. The result is a forecast with an honest range — not a single, falsely precise number.',
      art: () => `<path d="M20 150C120 150 160 60 260 60S360 90 410 80L410 130C360 150 300 160 240 140S100 170 20 150Z" fill="#7fc4de" opacity=".28" class="pulse-band"/><path d="M20 150C120 150 180 100 260 100S360 108 410 105" class="curve thick"/>${[0, 1, 2, 3].map((i) => `<path d="M20 ${150 + (i - 1.5) * 4}C130 ${150 - i * 12} 190 ${70 + i * 18} 260 ${96 + i * 8}S360 ${92 + i * 10} 410 ${100 + i * 6}" class="curve thin"/>`).join('')}<text x="20" y="195" class="t">Agreement → narrow band · Disagreement → wide band</text>` },
    { id: 'warn', name: 'Protect', title: 'A warning people can act on',
      text: 'The forecast is translated into four plain-language risk levels with clear actions. Flood AI is research software: it informs, and official agencies decide.',
      art: () => `<g transform="translate(200 70)"><path d="M0 -34C-22 -34 -30 -16 -30 4L-30 24L-40 34H40L30 24L30 4C30 -16 22 -34 0 -34Z" fill="#c2264b"/><circle cx="0" cy="46" r="7" fill="#c2264b"/></g>${[1, 2, 3].map((i) => `<circle cx="200" cy="85" r="${30 + i * 36}" class="ripple" style="animation-delay:${i * .5}s"/>`).join('')}${[70, 340, 120, 300].map((x, i) => `<g transform="translate(${x} ${160 + (i % 2) * 10})"><rect x="-11" y="-12" width="22" height="14" fill="#d9d2c3"/><path d="M-14 -12L0 -24L14 -12Z" fill="#8c4a35"/></g>`).join('')}` },
  ];

  F.initPipeline = function () {
    const track = F.$('#pipeTrack'), detail = F.$('#pipeDetail');
    const select = (i) => {
      F.$$('li button', track).forEach((b, k) => { b.setAttribute('aria-pressed', k === i); b.parentElement.classList.toggle('done', k < i); b.parentElement.classList.toggle('on', k === i); });
      const s = STAGES[i];
      detail.innerHTML = `<svg viewBox="0 0 430 210" class="pipe-art" role="img" aria-label="${s.name} stage illustration">${s.art()}</svg>
        <div><p class="eyebrow"><b>${String(i + 1).padStart(2, '0')}</b> ${s.name}</p><h3>${s.title}</h3><p>${s.text}</p>
        <p><button type="button" class="btn" data-next>${i < STAGES.length - 1 ? 'Next stage →' : 'Restart'}</button></p></div>`;
      F.$('[data-next]', detail).addEventListener('click', () => select((i + 1) % STAGES.length));
    };
    STAGES.forEach((s, i) => {
      const li = F.el(`<li><button type="button" aria-pressed="false"><span class="node" aria-hidden="true">${i + 1}</span><span>${s.name}</span></button></li>`);
      F.$('button', li).addEventListener('click', () => select(i));
      track.appendChild(li);
    });
    select(0);
  };
})(window.Flood);
