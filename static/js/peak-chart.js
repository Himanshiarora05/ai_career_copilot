// Peak Chart by Louis Studios (https://studios.lou15.com/?ref=21st-code).
// Plain JavaScript port of the React component: no React, no build step.
// Usage: var chart = new PeakChart(containerEl, { width, data, labels, value, ... });
//        chart.update({ data, labels, value, caption, trend, updatedText });  chart.destroy();
(function () {
  "use strict";

  /* Card geometry, in card units (the card is 540 units wide, 696 tall). */
  var CW = 540, CH = 696, CR = 56, HN = CH / CW, RN = CR / CW, BX = 0.32 * CW, BY = 0.16 * CW;

  var FIELD_FILL = "#1678ff";
  var FIELD_SHADES = [
    { shape: [0.4748, 0.8152, 0.7509, 0.8801, 0.7026], color: "#000000", opacity: 1.0 },
    { shape: [0.3741, 0.2723, 0.7371, 0.3009, 0.1168], color: "#020000", opacity: 1.0 },
    { shape: [0.7846, 0.0251, 0.3833, 0.1301, -0.5566], color: "#2e85ff", opacity: 0.4756 },
    { shape: [0.6206, -0.2018, 0.1282, 0.5909, 0.2754], color: "#3584ff", opacity: 0.3146 },
    { shape: [0.6, 1.2391, 0.827, 0.2111, -1.6357], color: "#000d1e", opacity: 1.0 },
    { shape: [0.0964, 0.5388, 1000.0, 0.1285, 0.5421], color: "#000005", opacity: 0.2298 }
  ];
  var FIELD_RIMS = [
    { shape: [0.1207, -0.0365, 0.0492], color: "#2667ff", opacity: 1.0 },
    { shape: [0.0667, -0.0166, 0.0176], color: "#467dff", opacity: 1.0 },
    { shape: [0.037, -0.0134, 0.0154], color: "#c2ffff", opacity: 0.8091 }
  ];
  var HALO = { cx: 0.4996, cy: 0.6438, sx: 0.2498, sy: 0.2433, opacity: 0.845, color: "#0e50ff" };
  var BREATH_GAIN = 0.42, GRAIN = 1.7;

  var PLOT_X0 = 20.29, PLOT_X1 = 503.69, PLOT_TOP = 158.49, PLOT_BOTTOM = 385.28;
  var LINE_W = 7.1, LINE_COLOR = "#6496e2", LINE_FALLOFF = 108, LINE_POWER = 1.44, LINE_CENTER = 12;
  var DOT_R = 13, DOT_DX = 8, DOT_DY = 2.6;
  var GRID_DX = 40.64, GRID_DY = 40.07, GRID_Y0 = 468.7, GRID_COLOR = "#5a87e1", GRID_ALPHA = 0.23;

  var T_GRID = 0.9, T_DRAW0 = 0.25, T_DRAW = 2.1, T_NUM0 = 1.0, T_NUM = 1.7, T_ARROW = 2.65, T_REST = 3.3, T_BREATH = 4.6, T_MORPH = 0.75;

  var BASE_ACCENT = "#4f8ef7";
  var DOT_TOP = "#2680ff", DOT_MID = "#75aafa", DOT_BOTTOM = "#d0e4fd", DOT_GLOW = "#287dff", PULSE_COLOR = "#78afff";
  var DEFAULT_FONT = 'system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif';

  /* The chart's own pill and menu buttons must not pick up the site-wide glossy button style. */
  (function injectReset() {
    if (typeof document === "undefined" || document.getElementById("peak-chart-reset")) return;
    var st = document.createElement("style");
    st.id = "peak-chart-reset";
    st.textContent =
      ".peak-card button.pc-plain,.peak-card button.pc-plain:hover,.peak-card button.pc-plain:active{all:unset;box-sizing:border-box;cursor:pointer}" +
      ".peak-card button.pc-plain::before,.peak-card button.pc-plain::after{content:none!important;display:none!important}" +
      ".peak-card button.pc-plain:focus-visible{outline:2px solid #9fc0ff;outline-offset:2px}";
    (document.head || document.documentElement).appendChild(st);
  })();

  /* ---------- maths ---------- */
  function clamp01(x) { return x < 0 ? 0 : x > 1 ? 1 : x; }
  function smooth(x) { var t = clamp01(x); return t * t * (3 - 2 * t); }
  function easeInOut(x) { var t = clamp01(x); return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; }
  function easeOut(x) { return 1 - Math.pow(1 - clamp01(x), 3); }
  function backOut(x) { var t = clamp01(x), c = 1.9; return 1 + (c + 1) * Math.pow(t - 1, 3) + c * Math.pow(t - 1, 2); }
  function erf(x) {
    var s = x < 0 ? -1 : 1, a = Math.abs(x), t = 1 / (1 + 0.3275911 * a);
    var y = 1 - ((((1.061405429 * t - 1.453152027) * t + 1.421413741) * t - 0.284496736) * t + 0.254829592) * t * Math.exp(-a * a);
    return s * y;
  }
  function phi(x) { return 0.5 * (1 + erf(x / Math.SQRT2)); }
  function sdf(u, v) {
    var qx = Math.abs(u - 0.5) - (0.5 - RN), qy = Math.abs(v - HN / 2) - (HN / 2 - RN);
    var ox = Math.max(qx, 0), oy = Math.max(qy, 0);
    return Math.sqrt(ox * ox + oy * oy) + Math.min(Math.max(qx, qy), 0) - RN;
  }
  function rng(seed) {
    var s = seed >>> 0;
    return function () {
      s = (s + 0x6d2b79f5) >>> 0;
      var t = s;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  function rgbOf(color) {
    var c = String(color).trim();
    var hex = /^#([0-9a-f]{6}|[0-9a-f]{3})(?![0-9a-f])/i.exec(c);
    if (hex) {
      var h = hex[1].length === 3 ? hex[1].split("").map(function (d) { return d + d; }).join("") : hex[1];
      return [parseInt(h.slice(0, 2), 16), parseInt(h.slice(2, 4), 16), parseInt(h.slice(4, 6), 16)];
    }
    var m = /^rgba?\(\s*([\d.]+)[\s,]+([\d.]+)[\s,]+([\d.]+)/i.exec(c);
    return m ? [+m[1], +m[2], +m[3]] : [0, 0, 0];
  }
  function rgba(color, a) { return "rgba(" + rgbOf(color).join(",") + "," + a.toFixed(4) + ")"; }
  function hslOf(color) {
    if (!/^\s*(#|rgb)/i.test(color)) return null;
    var c = rgbOf(color).map(function (v) { return v / 255; });
    var r = c[0], g = c[1], b = c[2];
    var mx = Math.max(r, g, b), mn = Math.min(r, g, b), l = (mx + mn) / 2, d = mx - mn;
    if (d === 0) return [0, 0];
    var sat = d / (1 - Math.abs(2 * l - 1));
    var h = mx === r ? ((g - b) / d) % 6 : mx === g ? (b - r) / d + 2 : (r - g) / d + 4;
    return [(h * 60 + 360) % 360, sat];
  }

  /* ---------- static layers ---------- */
  function makeCanvas(w, h) {
    var c = document.createElement("canvas");
    c.width = Math.max(1, Math.round(w));
    c.height = Math.max(1, Math.round(h));
    return c;
  }

  function buildField(px, seed) {
    var w = Math.round(px), h = Math.round(px * HN);
    var rest = makeCanvas(w, h), lift = makeCanvas(w, h);
    var c1 = rest.getContext("2d"), c2 = lift.getContext("2d");
    var i1 = c1.createImageData(w, h), i2 = c2.createImageData(w, h);
    var d1 = i1.data, d2 = i2.data;
    var rand = rng(seed);
    var fill = rgbOf(FIELD_FILL);
    var shades = FIELD_SHADES.map(function (o) {
      var s = o.shape;
      return { cx: s[0], cy: s[1], isx: 1 / Math.abs(s[2]), isy: 1 / Math.abs(s[3]), c: Math.cos(s[4]), s: Math.sin(s[4]), rgb: rgbOf(o.color), a: o.opacity };
    });
    var rims = FIELD_RIMS.map(function (o) {
      return { off: o.shape[0], sp: o.shape[1], sg: o.shape[2], rgb: rgbOf(o.color), a: o.opacity };
    });
    var k2 = 1 + BREATH_GAIN;
    for (var j = 0; j < h; j++) {
      var v = (j + 0.5) / w;
      for (var i = 0; i < w; i++) {
        var u = (i + 0.5) / w;
        var r = fill[0], g = fill[1], b = fill[2];
        for (var si = 0; si < shades.length; si++) {
          var o = shades[si];
          var du = u - o.cx, dv = v - o.cy;
          var x = (o.c * du + o.s * dv) * o.isx;
          var y = (-o.s * du + o.c * dv) * o.isy;
          var m = o.a * Math.exp(-0.5 * (x * x + y * y));
          r += m * (o.rgb[0] - r); g += m * (o.rgb[1] - g); b += m * (o.rgb[2] - b);
        }
        var r2 = r, g2 = g, b2 = b;
        for (var ri = 0; ri < rims.length; ri++) {
          var q = rims[ri];
          var vs = v + q.off;
          var dx = Math.min(u, 1 - u), dy = Math.min(vs, HN - vs);
          var ratio = Math.min(1, phi((-sdf(u, vs) - q.sp) / q.sg) / Math.max(1e-9, phi((Math.min(dx, dy) - q.sp) / q.sg)));
          var k = 1 - phi((dx - q.sp) / q.sg) * phi((dy - q.sp) / q.sg) * ratio;
          var mm = q.a * k;
          r += mm * (q.rgb[0] - r); g += mm * (q.rgb[1] - g); b += mm * (q.rgb[2] - b);
          var m2 = Math.min(1, mm * k2);
          r2 += m2 * (q.rgb[0] - r2); g2 += m2 * (q.rgb[1] - g2); b2 += m2 * (q.rgb[2] - b2);
        }
        var n = (rand() + rand() + rand() - 1.5) * 2 * GRAIN;
        var p = (j * w + i) * 4;
        d1[p] = r + n; d1[p + 1] = g + n; d1[p + 2] = b + n; d1[p + 3] = 255;
        d2[p] = r2 + n; d2[p + 1] = g2 + n; d2[p + 2] = b2 + n; d2[p + 3] = 255;
      }
    }
    c1.putImageData(i1, 0, 0);
    c2.putImageData(i2, 0, 0);
    return { rest: rest, lift: lift };
  }

  function buildHalo(px) {
    var s = 0.25;
    var w = Math.max(8, Math.round((CW + 2 * BX) * px * s / CW));
    var h = Math.max(8, Math.round((CH + 2 * BY) * px * s / CW));
    var c = makeCanvas(w, h), ctx = c.getContext("2d"), img = ctx.createImageData(w, h);
    var hc = rgbOf(HALO.color);
    for (var j = 0; j < h; j++) {
      var v = ((j + 0.5) / h * (CH + 2 * BY) - BY) / CW;
      for (var i = 0; i < w; i++) {
        var u = ((i + 0.5) / w * (CW + 2 * BX) - BX) / CW;
        var a = (u - HALO.cx) / HALO.sx, e = (v - HALO.cy) / HALO.sy;
        var k = Math.exp(-0.5 * (a * a + e * e)) * HALO.opacity;
        var p = (j * w + i) * 4;
        img.data[p] = hc[0]; img.data[p + 1] = hc[1]; img.data[p + 2] = hc[2]; img.data[p + 3] = Math.min(255, k * 255);
      }
    }
    ctx.putImageData(img, 0, 0);
    return c;
  }

  function buildGrid(px) {
    var w = Math.round(px), h = Math.round(px * HN);
    var c = makeCanvas(w, h), ctx = c.getContext("2d"), s = px / CW;
    ctx.scale(s, s);
    ctx.strokeStyle = GRID_COLOR;
    ctx.lineWidth = 1;
    ctx.beginPath();
    var k, x, y;
    for (k = -6; k <= 6; k++) { x = CW / 2 + GRID_DX * k; ctx.moveTo(x, 250); ctx.lineTo(x, CH); }
    for (k = -6; k <= 6; k++) {
      y = GRID_Y0 + GRID_DY * k;
      if (y < 250 || y > CH) continue;
      ctx.moveTo(0, y); ctx.lineTo(CW, y);
    }
    ctx.stroke();
    var mw = 64, mh = Math.round(64 * HN);
    var m = makeCanvas(mw, mh), mc = m.getContext("2d"), img = mc.createImageData(mw, mh);
    for (var j = 0; j < mh; j++) {
      var yy = (j + 0.5) / mh * CH;
      var my = smooth((yy - 350) / 230);
      for (var i = 0; i < mw; i++) {
        var xx = (i + 0.5) / mw * CW;
        var mx = Math.exp(-0.5 * Math.pow((xx - CW / 2) / 92, 2));
        img.data[(j * mw + i) * 4 + 3] = Math.round(255 * GRID_ALPHA * mx * my);
      }
    }
    mc.putImageData(img, 0, 0);
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.globalCompositeOperation = "destination-in";
    ctx.imageSmoothingEnabled = true;
    ctx.drawImage(m, 0, 0, w, h);
    return c;
  }

  /* ---------- curve ---------- */
  function buildCurve(data) {
    var vals = data.length >= 2 ? data : data.length === 1 ? [data[0], data[0]] : [0, 0];
    var n = vals.length, lo = Infinity, hi = -Infinity, pk = 0, i;
    for (i = 0; i < n; i++) {
      if (vals[i] < lo) lo = vals[i];
      if (vals[i] > hi) { hi = vals[i]; pk = i; }
    }
    var span = hi - lo || 1;
    var yv = vals.map(function (v) { return hi === lo ? (PLOT_TOP + PLOT_BOTTOM) / 2 : PLOT_TOP + (1 - (v - lo) / span) * (PLOT_BOTTOM - PLOT_TOP); });
    var h = (PLOT_X1 - PLOT_X0) / (n - 1);
    var sl = [];
    for (i = 0; i < n - 1; i++) sl.push((yv[i + 1] - yv[i]) / h);
    var m = [sl[0]];
    for (i = 1; i < n - 1; i++) {
      var a = sl[i - 1], b = sl[i];
      m.push((Math.sign(a) + Math.sign(b)) * Math.min(Math.abs(a), Math.abs(b), 0.25 * Math.abs(a + b)));
    }
    m.push(sl[n - 2]);
    var ys = new Float32Array(CW + 1);
    for (var x = 0; x <= CW; x++) {
      var y;
      if (x <= PLOT_X0) y = yv[0] + (x - PLOT_X0) * m[0];
      else if (x >= PLOT_X1) y = yv[n - 1] + (x - PLOT_X1) * m[n - 1];
      else {
        var t = (x - PLOT_X0) / h;
        var ii = Math.min(n - 2, Math.floor(t));
        var f = t - ii, f2 = f * f, f3 = f2 * f;
        y = (2 * f3 - 3 * f2 + 1) * yv[ii] + (f3 - 2 * f2 + f) * h * m[ii] + (-2 * f3 + 3 * f2) * yv[ii + 1] + (f3 - f2) * h * m[ii + 1];
      }
      ys[x] = y;
    }
    return { ys: ys, peakX: PLOT_X0 + pk * h, lo: lo, hi: hi, n: n };
  }
  function curveY(ys, x) {
    var xc = Math.max(0, Math.min(CW, x));
    var i = Math.min(CW - 1, Math.floor(xc)), f = xc - i;
    return ys[i] * (1 - f) + ys[i + 1] * f;
  }
  function lineAlpha(d) { return Math.exp(-Math.pow(Math.abs(d) / LINE_FALLOFF, LINE_POWER)); }

  /* ---------- timeline ---------- */
  function inverseEase(target) {
    var lo = 0, hi = 1;
    for (var i = 0; i < 24; i++) {
      var m = (lo + hi) / 2;
      if (easeInOut(m) < target) lo = m; else hi = m;
    }
    return (lo + hi) / 2;
  }
  function frameAt(t, loop) {
    var f = {
      grid: smooth(t / T_GRID), draw: easeInOut((t - T_DRAW0) / T_DRAW), erase: 0,
      dotS: backOut((t - T_DRAW0) / 0.4), dotA: smooth((t - T_DRAW0) / 0.2),
      num: easeOut((t - T_NUM0) / T_NUM), numA: smooth((t - T_NUM0) / 0.45), numY: 1 - easeOut((t - T_NUM0) / 0.7),
      arrow: backOut((t - T_ARROW) / 0.45), arrowA: smooth((t - T_ARROW) / 0.18), breath: 0
    };
    if (loop > 0) {
      var L = loop;
      var out = function (a, d) { return 1 - smooth((t - (L - a)) / d); };
      f.erase = easeInOut((t - (L - 1.4)) / 1.15);
      var dk = out(1.05, 0.45);
      f.dotA *= dk; f.dotS *= 0.6 + 0.4 * dk;
      var nk = out(1.3, 0.55);
      f.numA *= nk; f.arrowA *= nk; f.numY -= (1 - nk) * 0.7;
      f.grid *= out(1.1, 0.85);
      var s = (((t - (L - 2.2)) % L) + L) % L;
      f.breath = s < T_BREATH ? Math.pow(Math.sin((Math.PI * s) / T_BREATH), 2) : 0;
    } else if (t > T_REST) {
      f.breath = 0.6 * Math.pow(Math.sin((Math.PI * (t - T_REST)) / 7), 2);
    }
    return f;
  }

  /* ---------- the component ---------- */
  function PeakChart(container, opts) {
    var o = opts || {};
    var self = this;
    this.o = {
      data: o.data || [60, 75, 91, 110, 120, 122, 116, 106, 96, 89],
      labels: o.labels, value: o.value == null ? 400 : o.value, valueSuffix: o.valueSuffix == null ? "%" : o.valueSuffix,
      decimals: o.decimals || 0, title: o.title || "", caption: o.caption || "", updatedText: o.updatedText || "",
      trend: o.trend || "up", periods: o.periods || [], period: o.period, onPeriodChange: o.onPeriodChange,
      accent: o.accent || BASE_ACCENT, width: o.width || 420, loop: o.loop || 0, formatValue: o.formatValue,
      font: o.font || DEFAULT_FONT, ariaLabel: o.ariaLabel
    };
    this.container = container;
    this.u = this.o.width / CW;
    this.open = false;
    this.dead = false;
    this.L = {
      curve: buildCurve(this.o.data), from: null, morph: 1, labels: this.o.labels, value: this.o.value, shownValue: 0,
      valueFrom: 0, valueT: 1, hover: null, hoverX: 0, hoverMix: 0, fmt: this.o.formatValue, suffix: this.o.valueSuffix,
      decimals: this.o.decimals, loop: this.o.loop, kick: function () {}
    };
    this._buildDom();
    if (this.o.ariaLabel) { container.setAttribute("role", "img"); container.setAttribute("aria-label", this.o.ariaLabel); }
    // heavy pixel painting runs after first paint so the page never blocks
    this._startTimer = setTimeout(function () { requestAnimationFrame(function () { if (!self.dead) self._start(); }); }, 30);
  }

  PeakChart.prototype._px = function (n) { return (n * this.u).toFixed(3) + "px"; };

  PeakChart.prototype._el = function (tag, style, parent) {
    var e = document.createElement(tag);
    if (style) Object.assign(e.style, style);
    if (parent) parent.appendChild(e);
    return e;
  };

  PeakChart.prototype._textStyle = function (extra) {
    return Object.assign({ position: "absolute", whiteSpace: "nowrap", fontFamily: this.o.font, fontStretch: "110%", fontWeight: "300", margin: "0", lineHeight: "1" }, extra);
  };

  PeakChart.prototype._buildDom = function () {
    var self = this, px = this._px.bind(this), o = this.o, el = this._el.bind(this), W = o.width;
    this.root = el("div", { display: "inline-block" }, this.container);
    this.root.className = "peak-card";
    this.card = el("div", { position: "relative", width: W + "px", height: (W * HN) + "px", borderRadius: px(CR), flex: "none", fontFamily: o.font, color: "#fff", userSelect: "none", webkitUserSelect: "none" }, this.root);
    this.canvas = el("canvas", { position: "absolute", left: "0", top: "0", pointerEvents: "none" }, this.card);
    this.canvas.setAttribute("aria-hidden", "true");

    this.surface = el("div", { position: "absolute", left: "0", top: px(96), width: "100%", height: px(330), touchAction: "pan-y", cursor: "crosshair" }, this.card);
    var move = function (e) { self._onMove(e); };
    var leave = function () { self.L.hover = null; self.L.kick(); };
    this.surface.addEventListener("pointermove", move);
    this.surface.addEventListener("pointerdown", move);
    this.surface.addEventListener("pointerleave", leave);
    this.surface.addEventListener("pointercancel", leave);

    this.updatedEl = el("p", this._textStyle({ left: px(45.6), top: px(43.6), fontSize: px(18.6), fontStretch: "107.7%", fontWeight: "200", color: "#99a3b6" }), this.card);
    this.updatedEl.textContent = o.updatedText;

    // period pill + menu
    this.pill = el("button", {
      position: "absolute", right: px(46), top: px(35), height: px(37), borderRadius: px(18.5), border: "0", padding: "0 " + px(19.8) + " 0 " + px(19.4),
      display: "flex", alignItems: "flex-start", gap: px(6.72), background: "rgba(255,255,255,0.13)", cursor: "pointer", color: "#b9cdf2", fontFamily: o.font, outlineOffset: "2px", boxShadow: "none"
    }, this.card);
    this.pill.type = "button";
    this.pill.setAttribute("aria-haspopup", "listbox");
    this.pill.setAttribute("aria-expanded", "false");
    this.pill.className = "pc-plain";
    this.periodEl = el("span", this._textStyle({ position: "relative", display: "block", marginTop: px(10.6), fontSize: px(17.2), fontStretch: "115%", fontWeight: "200", color: "#acc1e7" }), this.pill);
    var NS = "http://www.w3.org/2000/svg";
    this.chev = document.createElementNS(NS, "svg");
    this.chev.setAttribute("viewBox", "0 0 12 7");
    this.chev.setAttribute("aria-hidden", "true");
    Object.assign(this.chev.style, { flex: "none", marginTop: px(15.9), width: px(12), height: px(7), overflow: "visible", transition: "transform .2s ease" });
    var cp = document.createElementNS(NS, "path");
    cp.setAttribute("d", "M0.8 0.8 L6 6 L11.2 0.8");
    cp.setAttribute("fill", "none"); cp.setAttribute("stroke", "#9fb7e0"); cp.setAttribute("stroke-width", "1.25");
    cp.setAttribute("stroke-linecap", "round"); cp.setAttribute("stroke-linejoin", "round"); cp.setAttribute("vector-effect", "non-scaling-stroke");
    this.chev.appendChild(cp);
    this.pill.appendChild(this.chev);
    this.pill.addEventListener("click", function () { self._setOpen(!self.open); });

    this.menu = el("div", {
      position: "absolute", right: px(46), top: px(80), minWidth: px(150), padding: px(6), borderRadius: px(16), zIndex: "3",
      background: "rgba(20,34,64,0.55)", border: "1px solid rgba(255,255,255,0.12)",
      boxShadow: "0 18px 40px -12px rgba(0,0,0,0.6), inset 0 1px 0 rgba(255,255,255,0.08)",
      backdropFilter: "blur(18px) saturate(150%)", webkitBackdropFilter: "blur(18px) saturate(150%)",
      transformOrigin: "top right", transition: "opacity .18s ease, transform .22s cubic-bezier(.2,.9,.3,1.2), visibility .22s"
    }, this.card);
    this.menu.setAttribute("role", "listbox");
    this.menu.setAttribute("aria-label", "Role");
    this._applyMenuState();

    // hover readout
    this.read = el("div", {
      position: "absolute", left: "0", top: "0", opacity: "0", pointerEvents: "none", zIndex: "2", display: "flex", alignItems: "baseline", gap: px(7),
      padding: px(7) + " " + px(11), borderRadius: px(11), background: "rgba(18,36,72,0.55)", border: "1px solid rgba(160,195,255,0.18)",
      backdropFilter: "blur(10px)", webkitBackdropFilter: "blur(10px)", whiteSpace: "nowrap", fontFamily: o.font, fontStretch: "116%"
    }, this.card);
    this.read.setAttribute("aria-hidden", "true");
    this.readVal = el("span", { fontSize: px(16), fontWeight: "600", color: "#fff" }, this.read);
    this.readLab = el("span", { fontSize: px(12.5), color: "#9fb0cc" }, this.read);

    this.titleEl = el("p", this._textStyle({ left: "0", right: "0", textAlign: "center", top: px(441.4), fontSize: px(20.2), fontStretch: "115%", fontWeight: "200", color: "#9298a5" }), this.card);
    this.titleEl.textContent = o.title;

    this.numEl = el("div", { position: "absolute", left: "0", right: "0", top: px(469), display: "flex", justifyContent: "center", opacity: "0" }, this.card);
    var val = el("div", { position: "relative", fontFamily: o.font, fontWeight: "500", fontSize: px(89.2), lineHeight: "1", letterSpacing: px(-0.5), whiteSpace: "nowrap", marginLeft: px(-8.5) }, this.numEl);
    var box = el("span", { position: "relative", display: "inline-block", fontVariantNumeric: "tabular-nums", fontStretch: "106%" }, val);
    this.ghost = el("span", { visibility: "hidden" }, box);
    this.digits = el("span", { position: "absolute", right: "0", top: "0" }, box);
    this.suffixEl = el("span", { display: "inline-block", fontStretch: "76%", marginLeft: px(1.5), marginRight: px(-4), transform: "scaleX(0.93)", transformOrigin: "0 50%" }, val);
    this.arrow = document.createElementNS(NS, "svg");
    this.arrow.setAttribute("viewBox", "0 0 8 8");
    this.arrow.setAttribute("aria-hidden", "true");
    Object.assign(this.arrow.style, { position: "absolute", left: "100%", marginLeft: px(5.5), top: px(16.4), width: px(7), height: px(7), overflow: "visible", transformOrigin: "0% 100%", opacity: "0" });
    this.arrowPath = document.createElementNS(NS, "path");
    this.arrowPath.setAttribute("d", "M0.6 7.4 L7.2 0.8 M2 0.6 L7.4 0.6 L7.4 6");
    this.arrowPath.setAttribute("fill", "none"); this.arrowPath.setAttribute("stroke-width", "1.1");
    this.arrowPath.setAttribute("stroke-linecap", "round"); this.arrowPath.setAttribute("stroke-linejoin", "round"); this.arrowPath.setAttribute("vector-effect", "non-scaling-stroke");
    this.arrow.appendChild(this.arrowPath);
    val.appendChild(this.arrow);

    this.captionEl = el("p", this._textStyle({ left: "0", right: "0", textAlign: "center", top: px(560.9), fontSize: px(11.6), fontStretch: "108%", fontWeight: "250", color: "#9299a8" }), this.card);
    this.captionEl.textContent = o.caption;

    this._applyText();
    this._applyTint();
    this._renderMenu();
  };

  PeakChart.prototype._applyText = function () {
    var o = this.o, L = this.L;
    var fin = o.value.toLocaleString("en-US", { minimumFractionDigits: o.decimals, maximumFractionDigits: o.decimals });
    this.ghost.textContent = fin;
    this.digits.textContent = fin;
    this.suffixEl.textContent = o.valueSuffix;
    this.updatedEl.textContent = o.updatedText;
    this.titleEl.textContent = o.title;
    this.captionEl.textContent = o.caption;
    this.periodEl.textContent = o.period == null ? "" : o.period;
    this.pill.style.display = o.periods.length ? "flex" : "none";
    this.arrow.style.display = o.trend === "none" ? "none" : "";
    this.arrow.style.rotate = o.trend === "down" ? "90deg" : "";
    this.arrowPath.setAttribute("stroke", o.trend === "down" ? "#f08a8a" : "#93cfa2");
    L.labels = o.labels; L.fmt = o.formatValue; L.suffix = o.valueSuffix; L.decimals = o.decimals; L.loop = o.loop;
  };

  PeakChart.prototype._applyTint = function () {
    var a = hslOf(this.o.accent), b = hslOf(BASE_ACCENT), f = "";
    if (a && b) {
      var d = a[0] - b[0];
      if (d > 180) d -= 360;
      if (d < -180) d += 360;
      var k = b[1] > 0 ? a[1] / b[1] : 1;
      if (!(Math.abs(d) < 0.5 && Math.abs(k - 1) < 0.02)) f = "hue-rotate(" + d.toFixed(1) + "deg) saturate(" + k.toFixed(3) + ")";
    }
    this.canvas.style.filter = f;
  };

  PeakChart.prototype._applyMenuState = function () {
    var px = this._px.bind(this), open = this.open;
    this.menu.style.opacity = open ? "1" : "0";
    this.menu.style.transform = open ? "none" : "translateY(" + px(-6) + ") scale(0.96)";
    this.menu.style.visibility = open ? "visible" : "hidden";
    this.chev.style.transform = open ? "rotate(180deg)" : "none";
    this.pill.setAttribute("aria-expanded", open ? "true" : "false");
  };

  PeakChart.prototype._renderMenu = function () {
    var self = this, px = this._px.bind(this), o = this.o;
    this.menu.innerHTML = "";
    o.periods.forEach(function (p) {
      var cur = p === o.period;
      var b = document.createElement("button");
      b.type = "button"; b.className = "pc-plain";
      b.setAttribute("role", "option"); b.setAttribute("aria-selected", cur ? "true" : "false");
      Object.assign(b.style, {
        display: "flex", alignItems: "center", justifyContent: "space-between", width: "100%", height: px(36), padding: "0 " + px(12),
        border: "0", borderRadius: px(10), background: cur ? "rgba(255,255,255,0.09)" : "transparent", cursor: "pointer", boxShadow: "none",
        color: cur ? "#e6eeff" : "#aebcd6", fontFamily: o.font, fontStretch: "116%", fontSize: px(15.5), textAlign: "left", whiteSpace: "nowrap"
      });
      var span = document.createElement("span"); span.textContent = p; b.appendChild(span);
      if (cur) {
        var NS = "http://www.w3.org/2000/svg";
        var svg = document.createElementNS(NS, "svg");
        svg.setAttribute("viewBox", "0 0 12 9"); svg.setAttribute("aria-hidden", "true");
        Object.assign(svg.style, { width: px(12), height: px(9), marginLeft: px(12), flex: "none" });
        var path = document.createElementNS(NS, "path");
        path.setAttribute("d", "M1 4.6 L4.4 8 L11 1"); path.setAttribute("fill", "none"); path.setAttribute("stroke", "#9fc0ff");
        path.setAttribute("stroke-width", "1.6"); path.setAttribute("stroke-linecap", "round"); path.setAttribute("stroke-linejoin", "round");
        path.setAttribute("vector-effect", "non-scaling-stroke");
        svg.appendChild(path); b.appendChild(svg);
      }
      b.addEventListener("pointerenter", function () { if (!cur) b.style.background = "rgba(255,255,255,0.06)"; });
      b.addEventListener("pointerleave", function () { if (!cur) b.style.background = "transparent"; });
      b.addEventListener("click", function () {
        self._setOpen(false);
        if (p === o.period) return;
        o.period = p;
        self.periodEl.textContent = p;
        self._renderMenu();
        if (o.onPeriodChange) o.onPeriodChange(p);
      });
      self.menu.appendChild(b);
    });
  };

  PeakChart.prototype._setOpen = function (v) {
    var self = this;
    this.open = v;
    this._applyMenuState();
    if (v) {
      this._down = function (e) { if (self.menu.contains(e.target) || self.pill.contains(e.target)) return; self._setOpen(false); };
      this._key = function (e) { if (e.key === "Escape") { self._setOpen(false); self.pill.focus(); } };
      window.addEventListener("pointerdown", this._down);
      window.addEventListener("keydown", this._key);
    } else {
      if (this._down) window.removeEventListener("pointerdown", this._down);
      if (this._key) window.removeEventListener("keydown", this._key);
      this._down = this._key = null;
    }
  };

  PeakChart.prototype._onMove = function (e) {
    var r = this.card.getBoundingClientRect();
    var x = ((e.clientX - r.left) / r.width) * CW;
    var L = this.L, nx = Math.max(PLOT_X0, Math.min(PLOT_X1, x));
    if (L.hover === null && L.hoverMix < 0.02) L.hoverX = nx;
    L.hover = nx;
    L.kick();
  };

  PeakChart.prototype.update = function (next) {
    var o = this.o, L = this.L, n = next || {};
    var dataChanged = n.data && n.data.join(",") !== o.data.join(",");
    ["labels", "valueSuffix", "decimals", "title", "caption", "updatedText", "trend", "periods", "period", "formatValue"].forEach(function (k) {
      if (n[k] !== undefined) o[k] = n[k];
    });
    if (n.ariaLabel) { o.ariaLabel = n.ariaLabel; this.container.setAttribute("aria-label", n.ariaLabel); }
    if (dataChanged) {
      var nextCurve = buildCurve(n.data);
      var t = easeInOut(L.morph);
      if (L.from && L.morph < 1) {
        var ys = new Float32Array(CW + 1);
        for (var x = 0; x <= CW; x++) ys[x] = L.from.ys[x] + (L.curve.ys[x] - L.from.ys[x]) * t;
        L.from = { ys: ys, peakX: L.from.peakX + (L.curve.peakX - L.from.peakX) * t, lo: L.curve.lo, hi: L.curve.hi, n: L.curve.n };
      } else L.from = L.curve;
      L.curve = nextCurve;
      L.morph = 0;
      o.data = n.data.slice();
    }
    if (n.value !== undefined && n.value !== L.value) {
      L.valueFrom = L.shownValue; L.value = n.value; L.valueT = 0; o.value = n.value;
    }
    this._applyText();
    this._renderMenu();
    L.kick();
  };

  PeakChart.prototype.destroy = function () {
    this.dead = true;
    clearTimeout(this._startTimer);
    if (this._raf) cancelAnimationFrame(this._raf);
    if (this._io) this._io.disconnect();
    if (this._vis) document.removeEventListener("visibilitychange", this._vis);
    if (this._down) window.removeEventListener("pointerdown", this._down);
    if (this._key) window.removeEventListener("keydown", this._key);
    this.L.kick = function () {};
    if (this.root && this.root.parentNode) this.root.parentNode.removeChild(this.root);
  };

  PeakChart.prototype._start = function () {
    var self = this, L = this.L, o = this.o, u = this.u, W = o.width, canvas = this.canvas, card = this.card;
    var ctx = canvas.getContext("2d");
    if (!ctx) return;
    var reduce = typeof matchMedia !== "undefined" && matchMedia("(prefers-reduced-motion: reduce)").matches;
    var dpr = Math.min(2, Math.max(1, window.devicePixelRatio || 1));
    var bxc = Math.ceil(BX * u), byc = Math.ceil(BY * u), bx = bxc * dpr, by = byc * dpr;
    canvas.width = Math.ceil(CW * u * dpr + 2 * bx);
    canvas.height = Math.ceil(CH * u * dpr + 2 * by);
    canvas.style.left = -bxc + "px";
    canvas.style.top = -byc + "px";
    canvas.style.width = (canvas.width / dpr) + "px";
    canvas.style.height = (canvas.height / dpr) + "px";
    var fieldPx = Math.min(W * dpr, Math.max(W, 700));
    var _t0 = performance.now();
    var layers = buildField(fieldPx, 11), field = layers.rest, bright = layers.lift;
    var grid = buildGrid(W * dpr);
    var halo = buildHalo(W);
    window.__PEAK_CHART_INIT_TIME__ = performance.now() - _t0;
    var tLand = function (frac) { return T_DRAW0 + T_DRAW * inverseEase(frac); };

    var clock = reduce ? T_REST + 0.01 : 0, started = reduce, visible = true, raf = 0, last = performance.now();

    var roundRect = function () {
      ctx.beginPath();
      ctx.moveTo(CR, 0);
      ctx.arcTo(CW, 0, CW, CH, CR);
      ctx.arcTo(CW, CH, 0, CH, CR);
      ctx.arcTo(0, CH, 0, 0, CR);
      ctx.arcTo(0, 0, CW, 0, CR);
      ctx.closePath();
    };

    var draw = function (dt) {
      var loopS = L.loop > 0 ? Math.max(6, L.loop) : 0;
      var hovering = L.hover !== null;
      if (started && !reduce) {
        var tl = loopS ? clock % loopS : clock;
        var frozen = hovering && tl >= T_REST && (!loopS || tl < loopS - 2.2);
        if (!frozen) clock += dt;
      }
      var t = loopS ? clock % loopS : clock;
      var F = started ? frameAt(t, loopS) : frameAt(0, 0);
      if (reduce) F.breath = 0;

      if (L.morph < 1) L.morph = reduce ? 1 : Math.min(1, L.morph + dt / T_MORPH);
      var mk = easeInOut(L.morph), C = L.curve, morphing = !!(L.from && L.morph < 1);
      var ys = morphing ? new Float32Array(CW + 1) : C.ys;
      if (morphing) for (var xx = 0; xx <= CW; xx++) ys[xx] = L.from.ys[xx] + (C.ys[xx] - L.from.ys[xx]) * mk;
      var peakX = morphing ? L.from.peakX + (C.peakX - L.from.peakX) * mk : C.peakX;
      var lo = morphing ? L.from.lo + (C.lo - L.from.lo) * mk : C.lo;
      var hi = morphing ? L.from.hi + (C.hi - L.from.hi) * mk : C.hi;

      var landed = t >= tLand((peakX + DOT_DX) / CW) && F.erase <= 0 && F.dotA > 0.99;
      var wantHover = hovering && (landed || reduce);
      if (L.hover !== null) L.hoverX = reduce ? L.hover : L.hoverX + (L.hover - L.hoverX) * (1 - Math.exp(-dt * 14));
      L.hoverMix = reduce ? (wantHover ? 1 : 0) : L.hoverMix + ((wantHover ? 1 : 0) - L.hoverMix) * (1 - Math.exp(-dt * 10));

      if (L.valueT < 1) L.valueT = reduce ? 1 : Math.min(1, L.valueT + dt / 0.9);
      var target = L.valueFrom + (L.value - L.valueFrom) * easeOut(L.valueT);
      var shown = target * F.num;
      L.shownValue = shown;
      var txt = shown.toLocaleString("en-US", { minimumFractionDigits: L.decimals, maximumFractionDigits: L.decimals });
      if (self.digits.textContent !== txt) self.digits.textContent = txt;
      self.numEl.style.opacity = String(F.numA);
      self.numEl.style.transform = "translateY(" + (F.numY * 5 * u).toFixed(2) + "px)";
      var blur = Math.abs(F.numY) * 6 * u;
      self.numEl.style.filter = blur > 0.05 ? "blur(" + blur.toFixed(2) + "px)" : "";
      self.arrow.style.opacity = String(F.arrowA);
      self.arrow.style.transform = "scale(" + Math.max(0, F.arrow).toFixed(3) + ")";

      ctx.setTransform(1, 0, 0, 1, 0, 0);
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      var s = dpr * u;
      ctx.setTransform(s, 0, 0, s, bx, by);
      ctx.imageSmoothingEnabled = true;
      ctx.imageSmoothingQuality = "high";
      ctx.drawImage(halo, -BX, -BY, CW + 2 * BX, CH + 2 * BY);
      ctx.save();
      roundRect();
      ctx.clip();
      ctx.drawImage(field, 0, 0, CW, CH);
      if (F.breath > 0.001) { ctx.globalAlpha = F.breath; ctx.drawImage(bright, 0, 0, CW, CH); }
      if (F.grid > 0.001) { ctx.globalAlpha = F.grid; ctx.drawImage(grid, 0, 0, CW, CH); }
      ctx.globalAlpha = 1;

      var x0 = F.erase * CW, x1 = F.draw * CW;
      if (x1 - x0 > 0.5) {
        var g = ctx.createLinearGradient(0, 0, CW, 0);
        var head = 0.95 * (1 - smooth((F.draw - 0.8) / 0.2));
        for (var i = 0; i <= 54; i++) {
          var x = (i / 54) * CW;
          var al = lineAlpha(x - peakX - LINE_CENTER);
          if (head > 0.001 && x <= x1 + 10) al = Math.max(al, head * Math.exp(-Math.max(0, x1 - x) / 70));
          if (F.erase > 0) al *= smooth((x - x0) / 60);
          g.addColorStop(i / 54, rgba(LINE_COLOR, al));
        }
        ctx.strokeStyle = g;
        ctx.lineWidth = LINE_W;
        ctx.lineCap = "round";
        ctx.lineJoin = "round";
        ctx.beginPath();
        var a0 = Math.floor(x0);
        ctx.moveTo(x0, curveY(ys, x0));
        for (var px2 = a0 + 1; px2 < x1; px2++) ctx.lineTo(px2, ys[px2]);
        ctx.lineTo(x1, curveY(ys, x1));
        ctx.stroke();
      }

      if (F.dotA > 0.001) {
        var restX = peakX + DOT_DX;
        var baseX = Math.min(x1, restX);
        var dx = baseX + (L.hoverX - baseX) * L.hoverMix;
        var dy = curveY(ys, dx) + DOT_DY * (1 - L.hoverMix) * clamp01(baseX / restX);
        var sinceLand = t - tLand(restX / CW);
        var pulse = sinceLand > 0 && sinceLand < 1.1 && !reduce ? sinceLand / 1.1 : -1;
        ctx.globalAlpha = F.dotA;
        ctx.translate(dx, dy);
        ctx.scale(F.dotS, F.dotS);
        var boost = pulse >= 0 ? Math.sin(Math.PI * Math.min(1, pulse * 1.6)) : 0;
        var hg = ctx.createRadialGradient(0, 0, 0, 0, 0, 30);
        var ha = function (al2) { return rgba(DOT_GLOW, Math.min(1, al2 * (1 + 0.9 * boost))); };
        hg.addColorStop(0, ha(0.47)); hg.addColorStop(15 / 30, ha(0.47)); hg.addColorStop(17 / 30, ha(0.41));
        hg.addColorStop(19 / 30, ha(0.31)); hg.addColorStop(21 / 30, ha(0.17)); hg.addColorStop(23 / 30, ha(0.1));
        hg.addColorStop(25 / 30, ha(0.06)); hg.addColorStop(27 / 30, ha(0.03)); hg.addColorStop(1, ha(0));
        ctx.fillStyle = hg;
        ctx.beginPath(); ctx.arc(0, 0, 30, 0, Math.PI * 2); ctx.fill();
        if (pulse >= 0) {
          var rr = DOT_R + 26 * easeOut(pulse);
          ctx.strokeStyle = rgba(PULSE_COLOR, 0.55 * (1 - pulse) * (1 - pulse));
          ctx.lineWidth = 2.2 * (1 - pulse) + 0.6;
          ctx.beginPath(); ctx.arc(0, 0, rr, 0, Math.PI * 2); ctx.stroke();
        }
        var bg = ctx.createLinearGradient(0, -DOT_R, 0, DOT_R);
        bg.addColorStop(0, DOT_TOP); bg.addColorStop(0.45, DOT_MID); bg.addColorStop(1, DOT_BOTTOM);
        ctx.fillStyle = bg;
        ctx.beginPath(); ctx.arc(0, 0, DOT_R, 0, Math.PI * 2); ctx.fill();
        ctx.setTransform(s, 0, 0, s, bx, by);
        ctx.globalAlpha = 1;

        var rd = self.read;
        rd.style.opacity = L.hoverMix.toFixed(3);
        rd.style.transform = "translate(" + (dx * u).toFixed(1) + "px, " + ((dy - 26) * u).toFixed(1) + "px) translate(-50%, -100%) scale(" + (0.92 + 0.08 * L.hoverMix).toFixed(3) + ")";
        if (L.hoverMix > 0.01) {
          var v = lo + ((PLOT_BOTTOM - curveY(ys, dx)) / (PLOT_BOTTOM - PLOT_TOP)) * (hi - lo);
          var vt = L.fmt ? L.fmt(v) : Math.round(v).toLocaleString("en-US") + L.suffix;
          if (self.readVal.textContent !== vt) self.readVal.textContent = vt;
          var idx = Math.round(((Math.max(PLOT_X0, Math.min(PLOT_X1, dx)) - PLOT_X0) / (PLOT_X1 - PLOT_X0)) * (C.n - 1));
          var lab = (L.labels && L.labels[idx]) || "";
          if (self.readLab.textContent !== lab) self.readLab.textContent = lab;
          self.readLab.style.display = lab ? "" : "none";
        }
      }
      ctx.restore();
    };

    var busy = function () {
      if (!started) return false;
      if (reduce) return L.morph < 1 || Math.abs(L.hoverMix - (L.hover !== null ? 1 : 0)) > 0.001;
      return true;
    };
    var tick = function () {
      raf = 0; self._raf = 0;
      var now = performance.now();
      var dt = Math.min(0.1, Math.max(0, (now - last) / 1000));
      last = now;
      draw(dt);
      if (visible && !document.hidden && busy() && !self.dead) { raf = requestAnimationFrame(tick); self._raf = raf; }
    };
    var kick = function () {
      if (!raf && visible && !document.hidden && !self.dead) {
        last = performance.now();
        raf = requestAnimationFrame(tick);
        self._raf = raf;
      }
    };
    L.kick = kick;
    draw(0);
    this._io = new IntersectionObserver(function (entries) {
      visible = entries[0].isIntersecting;
      if (visible) { started = true; kick(); }
      else if (raf) { cancelAnimationFrame(raf); raf = 0; }
    });
    this._io.observe(card);
    this._vis = function () { if (!document.hidden) kick(); };
    document.addEventListener("visibilitychange", this._vis);
  };

  window.PeakChart = PeakChart;
})();
