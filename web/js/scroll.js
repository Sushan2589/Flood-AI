/* One rAF-throttled scroll loop: parallax, reveals, chapter colour themes, scene progress. */
(function (F) {
  const scenes = [];
  F.onScene = (id, fn) => scenes.push({ el: F.$(`[data-scene="${id}"]`), fn, last: -1 });

  F.initScroll = function () {
    const nav = F.$('#nav');
    const layers = F.$$('#landscape .layer');
    const heroCopy = F.$('.hero-copy');
    const hero = F.$('#hero');
    const sections = F.$$('section[data-bg]');

    const io = new IntersectionObserver((es) => es.forEach((e) => e.isIntersecting && (e.target.classList.add('in'), io.unobserve(e.target))), { threshold: 0.15 });
    F.$$('.reveal:not(.in)').forEach((el) => io.observe(el));

    let activeSection = null;
    const applyTheme = (s) => {
      if (s === activeSection) return;
      activeSection = s;
      const st = document.documentElement.style;
      st.setProperty('--bg', s.dataset.bg); st.setProperty('--fg', s.dataset.fg);
      st.setProperty('--navfg', s.dataset.nav || s.dataset.fg);
      F.$$('.nav li a').forEach((a) => a.removeAttribute('aria-current'));
      const link = F.$(`.nav li a[href="#${s.id}"]`);
      if (link) link.setAttribute('aria-current', 'true');
    };

    let ticking = false;
    const frame = () => {
      ticking = false;
      const y = window.scrollY, vh = window.innerHeight;
      nav.classList.toggle('solid', y > hero.offsetHeight - 80);
      if (!F.reduced && y < hero.offsetHeight + 200) {
        layers.forEach((l) => { l.style.transform = `translate3d(0, ${(y * l.dataset.speed).toFixed(1)}px, 0)`; });
        heroCopy.style.transform = `translate3d(0, ${(y * 0.28).toFixed(1)}px, 0)`;
        heroCopy.style.opacity = F.clamp(1 - y / (vh * 0.7));
      }
      F.$$('.bloom').forEach((b) => {
        if (F.reduced) return;
        const r = b.parentElement.getBoundingClientRect();
        b.style.transform = `translateY(${((r.top + r.height / 2 - vh / 2) * -0.08).toFixed(1)}px)`;
      });
      const mid = y + vh * 0.5;
      const cur = sections.find((s) => mid >= s.offsetTop && mid < s.offsetTop + s.offsetHeight) || sections[0];
      applyTheme(cur);
      scenes.forEach((s) => {
        const range = s.el.offsetHeight - vh;
        const p = F.clamp((y - s.el.offsetTop) / Math.max(range, 1));
        if (Math.abs(p - s.last) > 0.001) { s.last = p; s.fn(p); }
      });
      F.updateRiver(y);
    };
    const req = () => { if (!ticking) { ticking = true; requestAnimationFrame(frame); } };
    window.addEventListener('scroll', req, { passive: true });
    window.addEventListener('resize', () => { F.layoutRiver(); req(); });
    frame();
  };
})(window.Flood);
