// Mounts the Peak Chart on the History page. Reads window.CHART_DATA = [{id, goal, score}], oldest first.
(function () {
  var stage = document.getElementById("score-stage");
  var empty = document.getElementById("score-empty");
  if (!stage || !window.PeakChart) return;

  var rows = window.CHART_DATA || [];
  var by = {};
  rows.forEach(function (r) { (by[r.goal] = by[r.goal] || []).push(r); });
  var goals = Object.keys(by)
    .filter(function (g) { return by[g].length >= 2; })
    .sort(function (a, b) { return by[b].length - by[a].length; });

  if (!goals.length) {
    stage.style.display = "none";
    if (empty) empty.hidden = false;
    return;
  }

  var current = goals[0];
  var chart = null;
  var bodyFont = getComputedStyle(document.body).fontFamily;

  function view(goal) {
    var list = by[goal];
    var scores = list.map(function (r) { return r.score; });
    var first = scores[0], last = scores[scores.length - 1], prev = scores[scores.length - 2];
    var diff = last - first;
    var caption = diff > 0 ? "Up " + diff + " since your first report"
                : diff < 0 ? "Down " + Math.abs(diff) + " since your first report"
                : "Same as your first report";
    return {
      data: scores,
      labels: list.map(function (r) { return "Report #" + r.id; }),
      value: last,
      caption: caption,
      trend: last > prev ? "up" : last < prev ? "down" : "none",
      updatedText: scores.length + " reports",
      ariaLabel: "Match score for " + goal + " across " + scores.length + " reports: " + scores.join(", ")
    };
  }

  function mount() {
    if (chart) chart.destroy();
    var w = Math.max(260, Math.min(420, stage.clientWidth - 32));
    var v = view(current);
    chart = new PeakChart(stage, {
      width: w, data: v.data, labels: v.labels, value: v.value, valueSuffix: "/100", decimals: 0,
      title: "Match score", caption: v.caption, updatedText: v.updatedText, trend: v.trend,
      periods: goals, period: current, font: bodyFont, ariaLabel: v.ariaLabel,
      formatValue: function (x) { return String(Math.round(x)); },
      onPeriodChange: function (g) { current = g; chart.update(view(g)); }
    });
  }

  mount();
  var timer = null, lastW = stage.clientWidth;
  window.addEventListener("resize", function () {
    clearTimeout(timer);
    timer = setTimeout(function () {
      if (Math.abs(stage.clientWidth - lastW) < 8) return;
      lastW = stage.clientWidth;
      mount();
    }, 150);
  });
})();
