/* 风の魔法书 - 共享动画控制 v6.1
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


  /* 星空背景：闪烁星点 + 少量十字星芒 + 偶发流星。
     画布自动注入到 body 最前面，固定定位、z-index 0、不拦截点击，
     永远在正文/卡片/弹窗/加载层之下。切后台暂停、减少动态效果时静态一帧，
     都复用上面的 loop()。 */
  function starfield() {
    if (document.getElementById('starfield')) return;
    var canvas = document.createElement('canvas');
    canvas.id = 'starfield';
    canvas.setAttribute('aria-hidden', 'true');
    document.body.insertBefore(canvas, document.body.firstChild);
    var ctx = canvas.getContext('2d');
    var w = 0, h = 0, stars = [];
    var meteor = null;
    var nextMeteorAt = performance.now() + 3500 + Math.random() * 5000;

    function build() {
      var dpr = Math.min(window.devicePixelRatio || 1, 2);
      w = window.innerWidth;
      h = window.innerHeight;
      canvas.width = Math.round(w * dpr);
      canvas.height = Math.round(h * dpr);
      canvas.style.width = w + 'px';
      canvas.style.height = h + 'px';
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      var count = Math.max(90, Math.min(230, Math.round(w * h / 9000)));
      stars = [];
      for (var i = 0; i < count; i++) {
        var roll = Math.random();
        stars.push({
          x: Math.random() * w,
          y: Math.random() * h,
          r: 0.4 + Math.random() * 1.2,
          base: 0.35 + Math.random() * 0.6,
          phase: Math.random() * Math.PI * 2,
          speed: 0.4 + Math.random() * 1.4,
          color: roll < 0.72 ? '255,255,255' : (roll < 0.92 ? '160,240,255' : '255,190,220'),
          flare: Math.random() < 0.045
        });
      }
    }

    function draw() {
      var now = performance.now();
      var t = now / 1000;
      ctx.clearRect(0, 0, w, h);
      for (var i = 0; i < stars.length; i++) {
        var s = stars[i];
        var alpha = s.base * (0.62 + 0.38 * Math.sin(t * s.speed + s.phase));
        ctx.beginPath();
        ctx.arc(s.x, s.y, s.r, 0, Math.PI * 2);
        ctx.fillStyle = 'rgba(' + s.color + ',' + alpha.toFixed(3) + ')';
        ctx.fill();
        if (s.flare) {
          var len = s.r * 7;
          ctx.strokeStyle = 'rgba(' + s.color + ',' + (alpha * 0.55).toFixed(3) + ')';
          ctx.lineWidth = 0.7;
          ctx.beginPath();
          ctx.moveTo(s.x - len, s.y);
          ctx.lineTo(s.x + len, s.y);
          ctx.moveTo(s.x, s.y - len);
          ctx.lineTo(s.x, s.y + len);
          ctx.stroke();
        }
      }
      /* 流星：每隔几秒划过一颗，减少动态效果时 loop 只画一帧、不会触发 */
      if (!meteor && now >= nextMeteorAt && !prefersReducedMotion()) {
        meteor = {
          x: w * (0.25 + Math.random() * 0.65),
          y: h * Math.random() * 0.35,
          vx: -(5 + Math.random() * 3),
          vy: 3 + Math.random() * 2,
          born: now,
          life: 900
        };
      }
      if (meteor) {
        var age = (now - meteor.born) / meteor.life;
        if (age >= 1) {
          meteor = null;
          nextMeteorAt = now + 4500 + Math.random() * 6500;
        } else {
          var mx = meteor.x + meteor.vx * age * 55;
          var my = meteor.y + meteor.vy * age * 55;
          var tail = 90;
          var grad = ctx.createLinearGradient(mx, my, mx - meteor.vx / 6 * tail, my - meteor.vy / 6 * tail);
          var fade = Math.sin(age * Math.PI);
          grad.addColorStop(0, 'rgba(255,255,255,' + (0.9 * fade).toFixed(3) + ')');
          grad.addColorStop(1, 'rgba(160,240,255,0)');
          ctx.strokeStyle = grad;
          ctx.lineWidth = 1.6;
          ctx.lineCap = 'round';
          ctx.beginPath();
          ctx.moveTo(mx, my);
          ctx.lineTo(mx - meteor.vx / 6 * tail, my - meteor.vy / 6 * tail);
          ctx.stroke();
        }
      }
    }

    build();
    window.addEventListener('resize', function () {
      build();
      if (prefersReducedMotion()) draw();
    });
    loop(draw);
  }

  if (document.body) {
    starfield();
  } else {
    document.addEventListener('DOMContentLoaded', starfield);
  }

  window.FengFX = {
    prefersReducedMotion: prefersReducedMotion,
    loop: loop,
    starfield: starfield
  };
})();
