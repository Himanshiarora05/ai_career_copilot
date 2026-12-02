/** AI Career Copilot — First-Load Video Intro */
(function () {
  'use strict';
  var overlay = document.getElementById('intro');
  if (!overlay) return;

  if (!document.documentElement.classList.contains('intro-on')) {
    if (overlay.parentNode) overlay.parentNode.removeChild(overlay);
    return;
  }

  var video = document.getElementById('intro-video');
  var starCanvas = document.getElementById('intro-stars');
  var isDismissing = false, rafId = null, stars = [];
  var starWidth = 0, starHeight = 0, dpr = 1;
  var starCtx = starCanvas ? starCanvas.getContext('2d') : null;

  function initStars() {
    if (!starCtx) return;
    dpr = Math.min(window.devicePixelRatio || 1, 1.5);
    var rect = overlay.getBoundingClientRect();
    starWidth = rect.width || window.innerWidth;
    starHeight = rect.height || window.innerHeight;
    starCanvas.width = Math.floor(starWidth * dpr);
    starCanvas.height = Math.floor(starHeight * dpr);

    var count = starWidth < 600 ? 60 : 120;
    stars = [];
    for (var i = 0; i < count; i++) {
      var drift = Math.random() < 0.22;
      stars.push({
        x: Math.random() * starWidth,
        y: Math.random() * starHeight,
        r: 0.5 + Math.random() * 1.3,
        alpha: 0.3 + Math.random() * 0.7,
        phase: Math.random() * Math.PI * 2,
        speed: 0.0015 + Math.random() * 0.003,
        vx: drift ? (Math.random() - 0.5) * 0.08 : 0,
        vy: drift ? (Math.random() - 0.5) * 0.08 : 0
      });
    }
  }

  function renderStars(time) {
    if (isDismissing || !starCtx) return;
    starCtx.clearRect(0, 0, starCanvas.width, starCanvas.height);
    starCtx.save();
    starCtx.scale(dpr, dpr);
    var now = time || performance.now();
    for (var i = 0; i < stars.length; i++) {
      var s = stars[i];
      var tw = Math.sin(now * s.speed + s.phase);
      var a = Math.max(0.12, Math.min(1, s.alpha + tw * 0.35));
      if (s.vx || s.vy) {
        s.x += s.vx; s.y += s.vy;
        if (s.x < 0) s.x = starWidth; if (s.x > starWidth) s.x = 0;
        if (s.y < 0) s.y = starHeight; if (s.y > starHeight) s.y = 0;
      }
      starCtx.fillStyle = 'rgba(215, 230, 255, ' + a.toFixed(3) + ')';
      starCtx.beginPath();
      starCtx.arc(s.x, s.y, s.r, 0, Math.PI * 2);
      starCtx.fill();
    }
    starCtx.restore();
    rafId = requestAnimationFrame(renderStars);
  }

  function startStars() {
    initStars();
    if (starCtx) rafId = requestAnimationFrame(renderStars);
  }

  function stopStars() {
    if (rafId) { cancelAnimationFrame(rafId); rafId = null; }
    if (starCtx && starCanvas) starCtx.clearRect(0, 0, starCanvas.width, starCanvas.height);
  }

  function onResize() { if (!isDismissing) initStars(); }
  function onVisibility() {
    if (isDismissing) return;
    if (document.visibilityState === 'hidden') {
      if (rafId) { cancelAnimationFrame(rafId); rafId = null; }
    } else if (!rafId && starCtx) {
      rafId = requestAnimationFrame(renderStars);
    }
  }

  window.addEventListener('resize', onResize);
  document.addEventListener('visibilitychange', onVisibility);
  startStars();

  function endIntro() {
    if (isDismissing) return;
    isDismissing = true;

    clearTimeout(startCheck);
    clearTimeout(hardLimit);
    window.removeEventListener('keydown', onKeyDown);
    window.removeEventListener('resize', onResize);
    document.removeEventListener('visibilitychange', onVisibility);
    overlay.removeEventListener('click', endIntro);
    stopStars();

    overlay.classList.add('intro-fade-out');
    setTimeout(function () {
      if (video) {
        try {
          video.pause();
          video.removeAttribute('src');
          var srcEls = video.querySelectorAll('source');
          for (var i = 0; i < srcEls.length; i++) srcEls[i].removeAttribute('src');
          video.load();
        } catch (e) {}
      }
      document.documentElement.classList.remove('intro-on');
      if (overlay.parentNode) overlay.parentNode.removeChild(overlay);
    }, 700);
  }

  var hardLimit = setTimeout(endIntro, 6500);
  var startCheck = setTimeout(function () {
    if (!video || video.paused || video.currentTime === 0) endIntro();
  }, 2500);

  if (video) {
    video.addEventListener('ended', endIntro);
    video.addEventListener('timeupdate', function () {
      if (video.currentTime > 0) clearTimeout(startCheck);
    });
    try {
      var p = video.play();
      if (p !== undefined) p.catch(function () { endIntro(); });
    } catch (e) {
      endIntro();
    }
  }

  overlay.addEventListener('click', endIntro);
  function onKeyDown(e) {
    if (e.key === 'Enter' || e.key === ' ' || e.key === 'Escape') {
      e.preventDefault();
      endIntro();
    }
  }
  window.addEventListener('keydown', onKeyDown);
})();
