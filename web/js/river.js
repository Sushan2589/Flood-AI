/* The river motif: one continuous path that connects every chapter and "flows" as you scroll. */
(function (F) {
  let flow, bed, shine, len = 0, startY = 0, endY = 1;

  function smooth(pts) {
    // Catmull-Rom to cubic Bézier
    let d = `M${pts[0][0]} ${pts[0][1]}`;
    for (let i = 0; i < pts.length - 1; i++) {
      const p0 = pts[i - 1] || pts[i], p1 = pts[i], p2 = pts[i + 1], p3 = pts[i + 2] || p2;
      const t = 0.9 / 3;
      d += `C${p1[0] + (p2[0] - p0[0]) * t} ${p1[1] + (p2[1] - p0[1]) * t},${p2[0] - (p3[0] - p1[0]) * t} ${p2[1] - (p3[1] - p1[1]) * t},${p2[0]} ${p2[1]}`;
    }
    return d;
  }

  F.layoutRiver = function () {
    const svg = F.$('#river');
    const W = document.documentElement.clientWidth;
    const H = document.documentElement.scrollHeight;
    const narrow = W < 800;
    svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
    svg.setAttribute('width', W); svg.setAttribute('height', H);
    const hero = F.$('#hero');
    const pts = [[W / 2, hero.offsetTop + hero.offsetHeight - 4]];
    F.$$('[data-river]').forEach((s, i) => {
      let x = (+s.dataset.river / 100) * W;
      if (narrow) x = x < W / 2 ? W * 0.05 : W * 0.95;
      const yy = s.offsetTop + s.offsetHeight * (s.classList.contains('scene') ? 0.2 : 0.5);
      pts.push([x, yy]);
      if (i % 2 === 0) pts.push([W - x * 0.8 - (narrow ? 0 : W * 0.04), s.offsetTop + s.offsetHeight * 0.95]);
    });
    const foot = F.$('#foot');
    pts.push([W * 0.5, foot.offsetTop + foot.offsetHeight * 0.4]);
    svg.innerHTML = '';
    const d = smooth(pts);
    const sw = narrow ? 8 : 14;
    bed = F.svg('path', { d, class: 'bed', 'stroke-width': sw * 1.8 }, svg);
    flow = F.svg('path', { d, class: 'flow', 'stroke-width': sw, 'stroke-opacity': 0.55 }, svg);
    shine = F.svg('path', { d, class: 'shine', 'stroke-width': Math.max(2, sw / 4) }, svg);
    len = flow.getTotalLength();
    flow.style.strokeDasharray = len;
    startY = pts[0][1]; endY = pts[pts.length - 1][1];
    F.updateRiver(window.scrollY);
  };

  F.updateRiver = function (scrollY) {
    if (!flow) return;
    const head = scrollY + window.innerHeight * 0.78;
    const p = F.reduced ? 1 : F.clamp((head - startY) / (endY - startY));
    flow.style.strokeDashoffset = len * (1 - p);
  };
})(window.Flood);
