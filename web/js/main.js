(function (F) {
  function start() {
    F.buildLandscape(F.$('#landscape'));
    F.initWater(); F.initThreat(); F.initMap(); F.initForecast(); F.initPipeline();
    F.layoutRiver(); F.initScroll();
    // Layout shifts (fonts, images, resizes of content) move chapters, so re-trace the river.
    if ('ResizeObserver' in window) new ResizeObserver(() => F.layoutRiver()).observe(document.body);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})(window.Flood);
