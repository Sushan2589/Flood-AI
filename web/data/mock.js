/* MOCK DATA — every number below is fictional and exists only to demonstrate the interface.
   Backend integration point: replace `Flood.api` methods with fetch() calls that return the same
   shapes (see docs/FRONTEND.md). Nothing in this file is an observation or an official forecast. */
(function (F) {
  F.MOCK = true;

  // Station coordinates come from the DHM site records in services/basins.py.
  F.BASINS = {
    tamakoshi: {
      name: 'Tamakoshi', river: 'Tamakoshi River', accent: '#4fa3c7',
      stations: [
        { name: 'Gongar', lat: 27.820186, lon: 86.226 },
        { name: 'Singati', lat: 27.756831, lon: 86.193569 },
        { name: 'Busti', lat: 27.6361, lon: 86.0846 },
      ],
      course: [[86.35, 27.98], [86.226, 27.82], [86.19, 27.76], [86.08, 27.64], [86.1, 27.42]],
      label: [86.45, 27.85],
      status: 'Rising', level: 2,
      story: 'A rainfall pulse is moving down the narrow Tamakoshi gorge. Snowmelt is adding a steady background flow, and soils in the upper catchment are already wet.',
      focus: 'Flow at Busti is about 1.3× its seasonal norm (mock), the fastest rise of the three basins.',
      why: 'Steep gorge, quick response: water reaches the lower stations within hours.',
      villages: ['Singati', 'Busti', 'Lamabagar'],
    },
    koshi: {
      name: 'Koshi', river: 'Saptakoshi (Koshi)', accent: '#2f6f93',
      stations: [{ name: 'Chatara', lat: 26.855192, lon: 87.152283 }],
      course: [[85.95, 28.1], [86.05, 27.7], [86.1, 27.42], [86.5, 27.2], [86.95, 27.0], [87.15, 26.86], [87.15, 26.4]],
      extra: [[[87.3, 28.1], [87.2, 27.6], [87.15, 27.2], [87.15, 26.86]]],
      label: [87.45, 27.45],
      status: 'Elevated', level: 1,
      story: 'Seven tributaries meet before Chatara, so the Koshi answers slowly but carries enormous volume. Upstream gauges show a swell still travelling south.',
      focus: 'Discharge at Chatara is expected to keep climbing for about four days (mock).',
      why: 'A large basin integrates many storms; its peak arrives late and stays long.',
      villages: ['Chatara', 'Koshi Tappu', 'Sunsari lowlands'],
    },
    karnali: {
      name: 'Karnali', river: 'Karnali River', accent: '#1f7a63',
      stations: [{ name: 'Chisapani', lat: 28.65305556, lon: 81.28694444 }],
      course: [[82.0, 30.1], [81.7, 29.6], [81.5, 29.1], [81.29, 28.65], [81.2, 28.3]],
      label: [82.15, 29.1],
      status: 'Normal', level: 0,
      story: 'Western Nepal is calm. Snowmelt is steady, rainfall has been light and soils can still absorb a storm. We keep watching the headwaters.',
      focus: 'Flow at Chisapani is close to its seasonal norm (mock).',
      why: 'Calm today does not mean calm tomorrow — the forecast looks ahead for a reason.',
      villages: ['Chisapani', 'Bardiya', 'Kailali floodplain'],
    },
  };

  // Seven-day median discharge in m³/s, illustrative watch threshold, and relative spread per day.
  F.FORECASTS = {
    tamakoshi: { unit: 'm³/s', threshold: 380, median: [182, 196, 240, 318, 402, 356, 290] },
    koshi:     { unit: 'm³/s', threshold: 2200, median: [1450, 1520, 1610, 1780, 1910, 1840, 1700] },
    karnali:   { unit: 'm³/s', threshold: 1900, median: [980, 1010, 1100, 1330, 1520, 1460, 1250] },
  };
  F.DAY_LABELS = ['Today', '+1 day', '+2 days', '+3 days', '+4 days', '+5 days', '+6 days'];

  F.LEVELS = [
    { id: 'normal',  name: 'Normal',  color: '#2e7d4f', icon: '●', min: 0,    text: 'No flood risk expected.' },
    { id: 'watch',   name: 'Watch',   color: '#b27a00', icon: '▲', min: 0.15, text: 'Conditions could become dangerous. Stay informed.' },
    { id: 'warning', name: 'Warning', color: '#c2530a', icon: '◆', min: 0.40, text: 'Flooding is likely. Prepare to move.' },
    { id: 'danger',  name: 'Danger',  color: '#b3261e', icon: '■', min: 0.70, text: 'Severe flooding expected. Move to safety now.' },
  ];

  F.levelFor = (p) => F.LEVELS.slice().reverse().find((l) => p >= l.min);

  // Builds the forecast bands and exceedance probabilities from the median series.
  F.api = {
    getForecast(id) {
      const f = F.FORECASTS[id];
      const days = f.median.map((m, i) => {
        const sigma = m * (0.06 + 0.035 * i);
        const p = 1 - F.normalCdf((f.threshold - m) / sigma);
        return { label: F.DAY_LABELS[i], median: m, lower: m - 1.2816 * sigma, upper: m + 1.2816 * sigma, prob: p };
      });
      return { id, unit: f.unit, threshold: f.threshold, days, mock: true };
    },
    getBasins: () => F.BASINS,
  };

  F.PRECAUTIONS = {
    normal:  ['Nothing to do right now.', 'Know your nearest safe high ground and your family meeting point.', 'Check the forecast again tomorrow.'],
    watch:   ['Keep a radio or phone nearby and check updates every few hours.', 'Move valuables, documents and animals away from the riverbank.', 'Prepare a go-bag: water, food, medicine, torch, phone charger.'],
    warning: ['Move children, elderly people and livestock to higher ground now.', 'Avoid riverbanks and low crossings. Do not wait to see the water rise.', 'Tell neighbours. Follow instructions from local authorities.'],
    danger:  ['Leave low-lying areas immediately. Go to the nearest designated shelter.', 'Never walk or drive through flood water.', 'Call emergency services if someone is trapped.'],
  };
})(window.Flood);
