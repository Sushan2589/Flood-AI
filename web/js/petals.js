/* Falling rhododendron petals for the hero. Decorative, deterministic, skipped under reduced motion. */
(function (F) {
  F.initPetals = function (host) {
    if (!host || F.reduced) return;
    const rnd = F.rng ? F.rng(7) : Math.random;
    for (let i = 0; i < 14; i++) {
      const p = document.createElement('i');
      p.style.setProperty('--x', (rnd() * 100).toFixed(1) + '%');
      p.style.setProperty('--s', (10 + rnd() * 14).toFixed(1) + 'px');
      p.style.setProperty('--t', (14 + rnd() * 14).toFixed(1) + 's');
      p.style.setProperty('--d', (-rnd() * 24).toFixed(1) + 's');
      p.style.setProperty('--sway', ((rnd() - 0.5) * 160).toFixed(0) + 'px');
      host.appendChild(p);
    }
  };
})(window.Flood);
