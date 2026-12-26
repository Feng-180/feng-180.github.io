/* 风の魔法禁书录 - 共享动画控制 v6.0
   统一处理：标签页切到后台时暂停动画、尊重系统「减少动态效果」设置。 */
(function () {
  'use strict';

  var reducedMotionQuery = window.matchMedia('(prefers-reduced-motion: reduce)');

  function prefersReducedMotion() {
    return reducedMotionQuery.matches;
  }

  /* 以 requestAnimationFrame 循环调用 draw()；
     页面隐藏时暂停，恢复可见时继续；
     用户开启减少动态效果时只绘制一帧静态画面。 */
  function loop(draw) {
    var rafId = null;
    var running = false;

    function frame() {
      if (!running) return;
      draw();
      rafId = window.requestAnimationFrame(frame);
    }

    function start() {
      if (running) return;
      if (prefersReducedMotion()) {
        draw();
        return;
      }
      running = true;
      rafId = window.requestAnimationFrame(frame);
    }

    function stop() {
      running = false;
      if (rafId !== null) {
        window.cancelAnimationFrame(rafId);
        rafId = null;
      }
    }

    document.addEventListener('visibilitychange', function () {
      if (document.hidden) {
        stop();
      } else {
        start();
      }
    });

    if (typeof reducedMotionQuery.addEventListener === 'function') {
      reducedMotionQuery.addEventListener('change', function () {
        stop();
        start();
      });
    }

    start();
    return { start: start, stop: stop };
  }

  window.FengFX = {
    prefersReducedMotion: prefersReducedMotion,
    loop: loop
  };
})();
