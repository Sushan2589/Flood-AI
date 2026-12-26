/* Chapter 03 — interactive floodplain. Illustrative only: not a hydraulic model. */
(function (F) {
  const PROFILE = [[0, 150], [80, 215], [150, 255], [220, 284], [300, 290], [330, 330], [360, 338], [390, 330], [420, 290], [500, 286], [560, 255], [620, 200], [640, 185]];
  const HOUSES = [150, 235, 275, 440, 485, 560];
  const ground = (x) => {
    for (let i = 1; i < PROFILE.length; i++) {
      if (x <= PROFILE[i][0]) {
        const [x0, y0] = PROFILE[i - 1], [x1, y1] = PROFILE[i];
        return F.lerp(y0, y1, (x - x0) / (x1 - x0));
      }
    }
    return PROFILE[PROFILE.length - 1][1];
  };

  F.initThreat = function () {
    const svg = F.$('#threatArt'), S = F.svg;
    const defs = S('defs', {}, svg);
    const sg = S('linearGradient', { id: 'tSky', x1: 0, x2: 0, y1: 0, y2: 1 }, defs);
    S('stop', { offset: 0, 'stop-color': '#27414c' }, sg); S('stop', { offset: 1, 'stop-color': '#5d7f8c' }, sg);
    S('rect', { width: 640, height: 380, rx: 18, fill: 'url(#tSky)' }, svg);
    S('path', { d: 'M0 150' + PROFILE.map((p) => `L${p[0]} ${p[1]}`).join('') + 'L640 380L0 380Z', fill: '#2f4f3e' }, svg);
    const houses = HOUSES.map((x) => {
      const y = ground(x);
      const g = S('g', { transform: `translate(${x} ${y})`, class: 'house' }, svg);
      S('rect', { x: -14, y: -18, width: 28, height: 18, fill: '#d9d2c3' }, g);
      S('path', { d: 'M-18 -18L0 -34L18 -18Z', fill: '#8c4a35' }, g);
      S('rect', { x: -3, y: -11, width: 6, height: 11, fill: '#4d3b2c' }, g);
      return { g, y };
    });
    const water = S('path', { fill: '#4fa3c7', 'fill-opacity': .82 }, svg);
    const surface = S('path', { fill: 'none', stroke: '#e7f6fb', 'stroke-width': 2, 'stroke-opacity': .8, 'stroke-dasharray': '10 8', class: 'waves' }, svg);
    const marker = S('text', { x: 20, y: 30, fill: '#dbeaf0', 'font-size': 14, 'font-family': 'sans-serif' }, svg);

    const input = F.$('#rain'), out = F.$('#rainOut'), read = F.$('#threatRead');
    const update = () => {
      const mm = +input.value;
      out.textContent = mm + ' mm';
      const wy = 318 - (mm / 300) * 118;
      const runs = [];
      for (let x = 0, s = null; x <= 644; x += 4) {
        const wet = x <= 640 && ground(x) > wy + 1;
        if (wet && s === null) s = x;
        if (!wet && s !== null) { runs.push([s, x - 4]); s = null; }
      }
      let d = '', sd = '';
      runs.forEach(([a, b]) => {
        d += `M${a} ${wy}L${b} ${wy}`; sd += `M${a} ${wy}L${b} ${wy}`;
        for (let x = b; x >= a; x -= 4) d += `L${x} ${ground(x)}`;
        d += 'Z';
      });
      water.setAttribute('d', d); surface.setAttribute('d', sd);
      let n = 0;
      houses.forEach((h) => { const f = h.y - 6 > wy; h.g.classList.toggle('flooded', f); n += f; });
      marker.textContent = `River ≈ ${(mm / 300 * 4.5).toFixed(1)} m above normal (illustrative)`;
      read.textContent = n === 0
        ? (mm < 60 ? 'The river stays calmly within its channel.' : 'The river is high and fast but still inside its banks. Low ground is at risk if rain continues.')
        : `${n} of 6 homes on this floodplain are under water. Higher homes remain dry — for now.`;
    };
    input.addEventListener('input', update);
    input.value = 110; update();

    // The whole chapter floods as you scroll through it.
    const sec = F.$('#threat'), rise = F.$('#floodRise');
    const setRise = () => {
      const r = sec.getBoundingClientRect(), vh = window.innerHeight;
      const p = F.reduced ? 0.5 : F.clamp((vh - r.top) / (r.height + vh * 0.2));
      rise.style.setProperty('--rise', (p * p * (3 - 2 * p)).toFixed(3));
    };
    let tick = false;
    window.addEventListener('scroll', () => { if (!tick) { tick = true; requestAnimationFrame(() => { tick = false; setRise(); }); } }, { passive: true });
    setRise();
  };
})(window.Flood);
