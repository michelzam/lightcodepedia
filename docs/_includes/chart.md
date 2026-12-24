{%- comment -%}
Chart — every chart variant, activated from md + IAL.

Inline (Chart.js), data in the code block:
  ```
  month,sales
  Jan,100
  Feb,150
  ```
  {: .chart type="bar" x="month" y="sales" }

Master/detail (Chart.js) — renders the row a bound datagrid publishes:
  [Chart](#)
  {: .chart bound-to="grid-id" type="bar" }

Dataset-bound (SVG) — re-renders on every dataset update:
  [Sales](#)
  {: .chart bind="sales" type="bar" x="month" y="sales" }

  Follows a grid, like a detail grid does — master="grid-id" filter="col=col";
  a line can carry more (2026-09-15, the desk's activity chart):
    series="col"  one line per value; with a master, the selected one in
                  blue and the others grey (hover a line for its name)
    bars="col"    a second measure as bars behind the line, its own scale;
                  bars="a, b" sets two bars side by side on one scale, the
                  second lighter (the desk's map: minutes at the pad, and
                  minutes the page was in view — doing beside reading)
    marks="col"   rows whose value is set become diamonds — a key point,
                  its text on hover
    hover="col"   extra text on every point's hover
    labels="col"  the row's short text printed above its point — read
                  without a hover (a note's emoji)
    top="col"     a band of text above the plot, one cell per column (a stage's title)
    bottom="col"  a band of text under the x labels, one cell per column (the touchpoints)
    color="col"   the row's own colour for its point (a CSS colour)
    dips="col"    the valley before the point: when the row's value is above zero
                  the line first dives to minus that value (a red ✗), then climbs
                  to the point — the customer journey map's negative experiences
    trail="col"   the row's beats in time order, a string of ✗ ✓ ? ⇣ ⇢ (? asked, ⇣ ⇢ pasted from elsewhere / the page, on the axis): beads across
                  the column — ✗ below the axis (deeper with each red in a row), ✓
                  above, ? on the axis (a question asked) — the line threading them
                  to the point; replaces dips for the rows that carry one
    play="true"   (10 s) or play="20" (seconds): the plot starts empty under ▶ Play: the lines draw left to right, each
                  legend name shows when its line starts; ↺ plays it again (once played, a
                  live redraw shows it whole)
    title="… [col] …"   a title may hold [col] placeholders, filled from the first row drawn
    hints="y: … | bars: … | x: … | top: … | bottom: … | dips: … | trail: …"
                  what a hover says about each part of the chart — the grid's
                  hints= word and syntax, so an axis explains itself in the page's words
  and several measures (2026-10-25, the desk's attempts):
    y="a, b"      one line per column, each its own colour, one scale
    bars="col"    then reads on its own scale, at the right; a legend
                  names every line and the bars

upgradeChartInline owns the first two; upgradeChartBound the third — they
were the duplicate `upgradeChart` pair split across code_chrome.md and
dataset.md (audit A2), now co-located here.

Auto-included by docs/_layouts/default.html.
{%- endcomment -%}

<style>
.lc-chart { margin: 1em 0; position: relative; }
.lc-chart svg { display: block; width: 100%; height: auto; }
.lc-cv-bar { cursor: pointer; outline: none; }
.lc-cv-mark { transition: y .22s ease, height .22s ease, cy .22s ease; }
.lc-cv-bar:hover .lc-cv-hit, .lc-cv-bar:focus-visible .lc-cv-hit { fill: rgba(0,102,204,.07); }
.lc-cv-bar:focus-visible .lc-cv-hit { stroke: #0066cc; stroke-width: 1.5; }
.lc-cv-lit .lc-cv-mark { stroke: #0b3a75; stroke-width: 2.5; }
@media (prefers-reduced-motion: reduce) { .lc-cv-mark { transition: none; } }
.lc-chart-play { position: absolute; left: 50%; top: 45%; transform: translate(-50%, -50%); font: inherit; font-size: .95em; font-weight: 600;
  padding: .55em 1.3em; border-radius: 99px; border: 0; background: #0066cc; color: #fff; cursor: pointer; box-shadow: 0 2px 8px rgba(0,0,0,.18); }
.lc-chart-play:hover { background: #0052a3; }
.lc-chart-play.lc-chart-replay { left: auto; right: .4em; top: auto; bottom: .3em; transform: none; padding: .2em .55em; font-size: .85em; font-weight: normal;
  background: #fff; color: #475569; border: 1px solid #cbd5e1; box-shadow: none; }
.lc-chart-legend { display: flex; flex-wrap: wrap; gap: 0.4em 1.1em; font-size: 0.8em; color: #374151; margin-top: 0.3em; }
.lc-chart-legend span { display: inline-flex; align-items: center; gap: 0.35em; }
.lc-chart-legend i { display: inline-block; width: 16px; border-radius: 2px; }
.lc-chart-title { font-size: 0.82em; font-weight: 600; color: #374151; margin-bottom: 0.3em; }
/* THE GRID'S HEADER, ON A CHART (Michel, 2026-11-30: "the chart's native top title with 📈
   by default, like the grid's ▦ header"): a titled chart is a card like the grid — the same
   bar (.lc-datagrid-title, one look), 📈 then its words: title="…", else the link's own words */
.lc-chart.lc-chart-titled { border: 1px solid #d0d0d0; border-radius: 8px; overflow: hidden; background: white; padding: 0 0.75em 0.5em; }
.lc-chart .lc-chart-bar { margin: 0 -0.75em 0.5em; font-size: 0.966em; }
.lc-chart .lc-chart-bar .lc-chart-title { font-size: inherit; color: #222; margin: 0; }
/* the hover legend: a browser's own <title> bubble is slow, and on some
   browsers never comes for a transparent hit circle (Michel, 2026-09-17:
   "nothing visible when I hover") — so the chart draws its own */
.lc-chart-tip { position: absolute; pointer-events: none; display: none; z-index: 5;
  background: #111827; color: #fff; font-size: 0.78em; line-height: 1.35; padding: 0.3em 0.55em;
  border-radius: 4px; white-space: pre; max-width: 260px; box-shadow: 0 2px 8px rgba(0,0,0,0.25); }
</style>

<script>
(function () {
  if (window._lcChartReady) return;
  window._lcChartReady = true;

  /* ── Chart.js loader ─────────────────────────────────── */
  var _chartJsQ = null;
  function loadChartJs(cb) {
    if (window.Chart) { cb(); return; }
    if (_chartJsQ) { _chartJsQ.push(cb); return; }
    _chartJsQ = [cb];
    var s = document.createElement("script");
    s.src = "https://cdn.jsdelivr.net/npm/chart.js@4/dist/chart.umd.min.js";
    s.onload = function() { var q = _chartJsQ; _chartJsQ = null; q.forEach(function(f){ f(); }); };
    document.head.appendChild(s);
  }

  /* the titled card's bar: 📈, then the words — .lc-chart-title holds the words alone */
  function chartBar(wrap, text) {
    var bar = document.createElement("div"); bar.className = "lc-datagrid-title lc-chart-bar";
    /* decoration, as the grid's ▦ — unless the author's words already open with their own emoji ("🚗 …") */
    var own = false; try { own = /^\p{Extended_Pictographic}/u.test(text); } catch (e) {}
    if (!own) { var glyph = document.createElement("span"); glyph.setAttribute("aria-hidden", "true"); glyph.textContent = "📈 "; bar.appendChild(glyph); }
    var name = document.createElement("span"); name.className = "lc-chart-title"; name.textContent = text; bar.appendChild(name);
    wrap.classList.add("lc-chart-titled");
    return bar;
  }

  /* ── inline + master/detail variants (Chart.js) ──────── */
  function upgradeChartInline(el) {
    /* dataset-bound — upgradeChartBound below. The knob's PRESENCE decides,
       not its value: source="" (a learner cleared the name in the ⚙️ and
       kept) must stay a bound chart with a box and a gear, never fall
       through to an inline chart with no rows — which drew nothing and
       took the gear with it (Michel, 2026-09-28: "the bug arrives only if
       the source of the chart is empty"). */
    if (el.hasAttribute("source") || el.hasAttribute("bind")) return;
    var code = el.querySelector("code");
    var raw = (code ? code.textContent : el.textContent).trim();
    var lines = raw.split("\n").map(function(l){ return l.trim(); }).filter(Boolean);
    var type = el.getAttribute("type") || "bar";
    var h = parseInt(el.getAttribute("height") || "300", 10);
    var bound = el.getAttribute("master") || el.getAttribute("bound-to");
    var gid = "lc-chart-" + Math.random().toString(36).slice(2, 7);
    var wrap = document.createElement("div");
    wrap.className = "lc-chart";
    /* carry the declared knobs + associations so the x-ray lens (which
       reads data-* off the upgraded element) sees what the IAL declared */
    wrap.setAttribute("data-type", type);
    if (el.getAttribute("x")) wrap.setAttribute("data-x", el.getAttribute("x"));
    if (el.getAttribute("y")) wrap.setAttribute("data-y", el.getAttribute("y"));
    if (bound) wrap.setAttribute("data-bound-to", bound);
    if (el.id) wrap.setAttribute("data-lc-id", el.id);
    el.parentNode.replaceChild(wrap, el);

    function chartColors(data) {
      var mn = Math.min.apply(null, data), mx = Math.max.apply(null, data), rng = mx - mn || 1;
      return data.map(function(v) {
        var t = (v - mn) / rng;
        return "rgb(" + Math.round(173 - 173*t) + "," + Math.round(216 - 160*t) + "," + Math.round(230 - 91*t) + ")";
      });
    }

    if (bound) {
      var xAttr = el.getAttribute("x") || (lines.length > 0 ? lines[0].split(",")[0].trim() : "");
      var placeholder = document.createElement("div");
      placeholder.style.cssText = "min-height:" + h + "px;display:flex;align-items:center;justify-content:center;color:#767676;border:2px dashed #e0e0e0;border-radius:8px;font-style:italic;padding:1em;text-align:center";
      placeholder.textContent = "Select a row to visualize";
      wrap.appendChild(placeholder);
      loadChartJs(function() {
        var instance = null;
        if (window.lcRegisterCleanup) window.lcRegisterCleanup(wrap, function() { if (instance) { try { instance.destroy(); } catch(e) {} instance = null; } });
        window.lcMasterDetail.subscribe(bound, function(row) {
          if (!row) return;
          var title = String(row[xAttr] || "");
          var newLabels = [], newData = [];
          Object.keys(row).forEach(function(k) {
            if (k === xAttr) return;
            var v = parseFloat(row[k]);
            if (!isNaN(v)) { newLabels.push(k); newData.push(v); }
          });
          if (!newLabels.length) return;
          var colors = chartColors(newData);
          wrap.setAttribute("data-lc-bars", newData.length);
          if (!instance) {
            placeholder.style.display = "none";
            var canvas = document.createElement("canvas");
            canvas.id = gid;
            wrap.appendChild(canvas);
            instance = new Chart(canvas, {
              type: type,
              data: { labels: newLabels, datasets: [{ label: title, data: newData, backgroundColor: colors, borderColor: colors, borderWidth: 1 }] },
              options: {
                responsive: true,
                plugins: { legend: { display: false }, title: { display: !!title, text: title } },
                scales: type === "pie" || type === "doughnut" ? {} : { y: { beginAtZero: true } }
              }
            });
          } else {
            instance.data.labels = newLabels;
            instance.data.datasets[0].data = newData;
            instance.data.datasets[0].label = title;
            instance.data.datasets[0].backgroundColor = colors;
            instance.data.datasets[0].borderColor = colors;
            if (instance.options.plugins.title) { instance.options.plugins.title.text = title; instance.options.plugins.title.display = !!title; }
            instance.update();
          }
        });
      });
      return;
    }

    // Static CSV mode
    if (lines.length < 2) return;
    var headers = lines[0].split(",").map(function(v){ return v.trim(); });
    var xAttrS = el.getAttribute("x") || headers[0];
    var yAttr = el.getAttribute("y") || headers[1];
    var xIdx = headers.indexOf(xAttrS); if (xIdx < 0) xIdx = 0;
    var yIdx = headers.indexOf(yAttr); if (yIdx < 0) yIdx = 1;
    var rows = lines.slice(1).map(function(l){ return l.split(",").map(function(v){ return v.trim(); }); });
    var labels = rows.map(function(r){ return r[xIdx] || ""; });
    var data = rows.map(function(r){ return parseFloat(r[yIdx]) || 0; });
    var colors = chartColors(data);
    wrap.innerHTML = "<canvas id=\"" + gid + "\"></canvas>";
    var inTitle = el.getAttribute("title") || "";
    if (inTitle) wrap.insertBefore(chartBar(wrap, inTitle), wrap.firstChild);
    loadChartJs(function() {
      var ch = new Chart(document.getElementById(gid), {
        type: type,
        data: { labels: labels, datasets: [{ label: yAttr, data: data, backgroundColor: colors, borderColor: colors, borderWidth: 1 }] },
        options: {
          responsive: true,
          plugins: { legend: { display: false } },
          scales: type === "pie" || type === "doughnut" ? {} : {
            x: { title: { display: true, text: xAttrS } },
            y: { beginAtZero: true, title: { display: true, text: yAttr } }
          }
        }
      });
      /* A CANVAS HAS NO RECTS. The bound variant draws SVG, so a proof can
         count its bars; an inline Chart.js chart drew the same bars into a
         canvas and reported ZERO — a page's own check then failed on a chart
         everyone could see (Michel, 2026-08-13, module 06). So the count is
         recorded where the model can read it either way. */
      wrap.setAttribute("data-lc-bars", data.length);
      if (window.lcRegisterCleanup) window.lcRegisterCleanup(wrap, function() { try { ch.destroy(); } catch(e) {} });
    });
  }

  /* ── dataset-bound variant (SVG) ─────────────────────── */
  function upgradeChartBound(el) {
    if (el.dataset.lcChDone) return;
    if (!el.hasAttribute("source") && !el.hasAttribute("bind")) return; /* inline/master-detail — upgradeChartInline above */
    var bindId = el.getAttribute("source") || el.getAttribute("bind") || "";
    el.dataset.lcChDone = "1";
    var type  = el.getAttribute("type") || "bar";
    var xCol  = el.getAttribute("x");
    var yCol  = el.getAttribute("y");
    var link = el.querySelector ? el.querySelector("a") : null;
    var title = el.getAttribute("title") || (link ? (link.textContent || "").trim() : "");   /* [Ages](#) → "Ages", as the grid */
    /* empty=: what to say when the bind never resolves. Without it a chart
       whose source names a part that does not exist sits on "⏳ Loading…"
       for ever — which reads as "the page is slow" rather than "this wire is
       broken", and for a lesson about wiring that is exactly backwards
       (Michel, 2026-08-05). Same knob and same grace as the datagrid. */
    var emptyMsg = el.getAttribute("empty") || "";

    var lcId2 = el.getAttribute("id") || "";
    var masterId = el.getAttribute("master") || "", filterExpr = el.getAttribute("filter") || "";
    var fm = filterExpr.match(/^\s*([\w-]+)\s*=\s*([\w-]+)\s*$/);
    var knobs = { series: el.getAttribute("series") || "", bars: el.getAttribute("bars") || "",
                  marks: el.getAttribute("marks") || "", hover: el.getAttribute("hover") || "", labels: el.getAttribute("labels") || "",
                  top: el.getAttribute("top") || "", bottom: el.getAttribute("bottom") || "", color: el.getAttribute("color") || "",
                  dips: el.getAttribute("dips") || "", trail: el.getAttribute("trail") || "",
                  /* play="true": 10 seconds; play="20": that many (Michel, 2026-12-10: "it should play slower") */
                  play: (function (v) { v = String(v || "").trim(); return /^(true|on|yes)$/i.test(v) ? 10 : /^\d+(\.\d+)?$/.test(v) && +v > 0 ? +v : 0; })(el.getAttribute("play")),
                  hints: parseHints(el.getAttribute("hints") || ""), focus: null };
    var masterRow = null;
    var wrap = document.createElement("div");
    wrap.className = "lc-chart";
    wrap.setAttribute("data-bind", bindId);
    wrap.setAttribute("data-type", type);
    if (xCol)  wrap.setAttribute("data-x", xCol);
    if (yCol)  wrap.setAttribute("data-y", yCol);
    if (title) wrap.setAttribute("data-title", title);
    if (lcId2) wrap.setAttribute("data-lc-id", lcId2);
    /* GATE 2 — the column settings this part declares, for the page's one check (cells.md) */
    (function () { var c = {}; ["x", "y", "bars", "series", "marks", "hover", "labels", "top", "bottom", "color", "dips", "trail"].forEach(function (k) { var v = el.getAttribute(k); if (v) c[k] = v; }); if (Object.keys(c).length) wrap.setAttribute("data-lc-cols", JSON.stringify(c)); })();
    el.parentNode.replaceChild(wrap, el);

    /* the TITLE belongs to the frame, not to the data: an author who wrote
       one is telling the reader what should appear here, and that promise is
       most useful precisely when nothing has appeared yet */
    /* [col] in a title is filled from the first row drawn — the module's name
       over its map (Michel, 2026-11-10: "add the module name as a title for the
       chart, so you can have labels for my snapshots"). Square brackets, not
       braces: kramdown closes an attribute list at the first "}" */
    function paintTitle(rows) {
      if (!title) return;
      var first = rows && rows.length ? rows[0] : null;
      var text = title.replace(/\[(\w+)\]/g, function (m, k) { return first && first[k] != null ? String(first[k]) : ""; })
        .replace(/\s*[·—–-]\s*(?=[·—–-]|$)/g, "").trim();
      wrap.appendChild(chartBar(wrap, text));
    }
    function note(text) {
      wrap.innerHTML = "";
      paintTitle();
      var p = document.createElement("p");
      p.style.cssText = "color:var(--lc-ink-mute,#616161);font-size:.85em;padding:.5em 0";
      p.textContent = text;
      wrap.appendChild(p);
    }

    var painted = false;
    /* THE ESCAPE DOOR (gate 2, Michel, 2026-12-02: "flexibility for expressions that might calculate those
       values, including structurally"): a column setting that starts with "=" is computed in the page's
       Python before each drawing — self.source is this chart's rows, .columns their names — and what it
       computes is what the gate judges (wrap._lcResolved) */
    var EXPR = {};
    [["x", "x"], ["y", "y"], ["bars", "bars"], ["series", "series"], ["marks", "marks"], ["hover", "hover"], ["labels", "labels"],
     ["top", "top"], ["bottom", "bottom"], ["color", "color"], ["dips", "dips"], ["trail", "trail"]].forEach(function (p) {
      var v = el.getAttribute(p[0]); if (v && v.trim().charAt(0) === "=") EXPR[p[0]] = v;
    });
    function render(data) {
      var ks = Object.keys(EXPR);
      if (!ks.length || !window.lcKnobEval) { draw(data); return; }
      Promise.all(ks.map(function (k) { return window.lcKnobEval(EXPR[k], bindId).then(function (v) { return [k, v]; }, function (e) { return [k, null, e]; }); }))
        .then(function (got) {
          var r = {}, err = null;
          got.forEach(function (g) {
            if (g[2]) { err = err || (g[0] + " = " + EXPR[g[0]] + ": " + g[2].message); return; }
            var v = Array.isArray(g[1]) ? g[1].join(", ") : (g[1] == null ? "" : String(g[1]));
            r[g[0]] = v;
            if (g[0] === "x") xCol = v; else if (g[0] === "y") yCol = v; else knobs[g[0]] = v;
          });
          wrap._lcResolved = r;
          if (err) { note("⚠ " + err); return; }
          draw(data);
          if (window.lcColumnsGate) window.lcColumnsGate();
        });
    }
    function draw(data) {
      wrap.innerHTML = "";
      if (!xCol || !yCol) {
        paintTitle();
        var w = document.createElement("p");
        w.style.cssText = "color:var(--lc-ink-mute,#616161);font-size:.85em";
        w.textContent = "⚠ Chart needs bind, x, y";
        wrap.appendChild(w);
        return;
      }
      var rows = (data || []).slice();
      knobs.focus = null;
      if (masterId && fm) {
        /* the master's row narrows the data (filter) — or, with series,
           only picks which line is the blue one */
        if (masterRow) {
          var want = String(masterRow[fm[2]]);
          if (knobs.series) knobs.focus = want;
          else rows = rows.filter(function (r) { return String(r[fm[1]]) === want; });
        } else if (!knobs.series) {
          note(emptyMsg || "Select a row above."); return;
        }
      }
      if (!rows.length) { if (data && data.length === 0 && !painted) return; note(emptyMsg || "Nothing to draw yet."); return; }
      painted = true;
      paintTitle(rows);
      if (type === "line" || yCol.indexOf(",") >= 0) renderLine(wrap, rows, xCol, yCol, knobs);
      else                 renderBar(wrap, rows, xCol, yCol);
    }

    /* an EMPTY name: the box stands, says what is missing, and keeps its
       gear — the repair is one knob away, not a lost fence */
    if (!bindId) { paintTitle(); note(emptyMsg || "This chart names no source — open ⚙️ and set source to the part it should read."); return; }
    window.lcDatasetListeners[bindId] = window.lcDatasetListeners[bindId] || [];
    render._lcEl = wrap;
    window.lcDatasetListeners[bindId].push(render);
    if (masterId && window.lcMasterDetail)
      window.lcMasterDetail.subscribe(masterId, function (row) { masterRow = row || null; render(window.lcDatasets[bindId] || []); });

    if (window.lcDatasets[bindId]) render(window.lcDatasets[bindId]);
    else {
      note("⏳ Loading…");
      /* a dataset that is merely slow arrives inside the grace; one that will
         never arrive stops pretending to load. Shared knob with the datagrid
         so a test can shorten both. */
      var grace = window.lcDatagridBindGrace;
      if (grace == null) grace = 4000;
      setTimeout(function () {
        if (!painted) note(emptyMsg || "Nothing arrives here yet.");
      }, grace);
    }
  }

  /* tick labels: integers collide when the axis range is narrow
     (e.g. a 4-7 MB heap) — show one decimal once steps drop below 2 */
  function tickLabel(v, span) {
    return span < 8 ? (Math.round(v * 10) / 10).toFixed(1).replace(/\.0$/, "") : String(Math.round(v));
  }

  function chartSVG(el, W, H) {
    var NS = "http://www.w3.org/2000/svg";
    var svg = document.createElementNS(NS, "svg");
    svg.setAttribute("width", W); svg.setAttribute("height", H);
    svg.setAttribute("viewBox", "0 0 " + W + " " + H);
    el.appendChild(svg);
    wireTip(el, svg);
    return { svg: svg, NS: NS };
  }
  /* every shape carries a <title>: on a mouse the browser's own bubble says it
     (one bubble, never two — Michel, 2026-11-09: "double bubbles … I prefer the
     gray ones"); on a touch screen, where no title ever shows, a tap opens the
     chart's own tip */
  function wireTip(el, svg) {
    var touch = false;
    try { touch = window.matchMedia("(hover: none)").matches; } catch (e) {}
    if (!touch) return;
    var tip = el.querySelector(".lc-chart-tip");
    if (!tip) { tip = document.createElement("div"); tip.className = "lc-chart-tip"; el.appendChild(tip); }
    function titled(t) {
      while (t && t !== svg) { var c = t.querySelector && t.querySelector(":scope > title"); if (c) return c.textContent; t = t.parentNode; }
      return "";
    }
    function place(e) {
      var r = el.getBoundingClientRect(), x = e.clientX - r.left + 12, y = e.clientY - r.top + 12;
      if (x + tip.offsetWidth > r.width) x = Math.max(0, e.clientX - r.left - tip.offsetWidth - 12);
      tip.style.left = x + "px"; tip.style.top = y + "px";
    }
    svg.addEventListener("pointerdown", function (e) {
      var text = titled(e.target);
      if (!text) { tip.style.display = "none"; return; }
      tip.textContent = text; tip.style.display = "block"; place(e);
    });
    document.addEventListener("pointerdown", function (e) { if (!svg.contains(e.target)) tip.style.display = "none"; });
  }
  /* hints="part: words | part: words" — the same word and syntax as the grid's
     header hints (Michel, 2026-11-09: "tooltips to explain axis, scales and
     different parts of the chart specifically, not globally") */
  function parseHints(str) {
    var h = {};
    String(str || "").split("|").forEach(function (part) {
      var i = part.indexOf(":");
      if (i > 0) h[part.slice(0, i).trim()] = part.slice(i + 1).trim();
    });
    return h;
  }
  function svgEl(c, NS, tag, attrs) {
    var el = document.createElementNS(NS, tag);
    Object.keys(attrs).forEach(function (k) { el.setAttribute(k, attrs[k]); });
    c.appendChild(el); return el;
  }

  /* AN HOUR READS AS AN HOUR (Michel, 2026-10-16: "chart: show just hours
     on the x axis"): an x value that is a date-time (2026-10-16T14:00) is
     labelled by its time, 14:00; a plain date or a word is cut as before */
  function xText(v, cut) {
    var s = String(v), m = /^\d{4}-\d\d-\d\d[T ](\d\d:\d\d)/.exec(s);
    return m ? m[1] : s.substring(0, cut);
  }
  function renderBar(el, data, xCol, yCol) {
    var W = Math.max(el.offsetWidth || 0, 300), H = 220;
    var pL = 44, pB = 36, pT = 14, pR = 10;
    var cW = W - pL - pR, cH = H - pT - pB;
    var vals = data.map(function (d) { return +d[yCol] || 0; });
    var maxV = Math.max.apply(null, vals) || 1;
    var barW = Math.max(4, cW / data.length * 0.6);
    var gap  = cW / data.length;
    var s = chartSVG(el, W, H), svg = s.svg, NS = s.NS;

    /* y-axis ticks */
    [0, 0.25, 0.5, 0.75, 1].forEach(function (f) {
      var v = maxV * f, y = pT + cH - f * cH;
      svgEl(svg, NS, "line", { x1: pL - 4, y1: y, x2: pL + cW, y2: y, stroke: f === 0 ? "#9ca3af" : "#f3f4f6", "stroke-width": 1 });
      svgEl(svg, NS, "text", { x: pL - 6, y: y + 4, "text-anchor": "end", "font-size": 9, fill: "#9ca3af" }).textContent = tickLabel(v, maxV);
    });

    /* bars */
    data.forEach(function (d, i) {
      var val = +d[yCol] || 0;
      var bH  = (val / maxV) * cH, bX = pL + i * gap + (gap - barW) / 2, bY = pT + cH - bH;
      var bar = svgEl(svg, NS, "rect", { x: bX, y: bY, width: barW, height: Math.max(bH, 1), fill: "#0066cc", rx: 2, opacity: 0.82, "data-value": val });
      svgEl(bar, NS, "title", {}).textContent = d[xCol] + " — " + yCol + ": " + val;
      /* x label */
      svgEl(svg, NS, "text", { x: bX + barW / 2, y: pT + cH + 14, "text-anchor": "middle", "font-size": 9, fill: "#6b7280" })
        .textContent = xText(d[xCol], 7);
    });

    /* y-axis label */
    svgEl(svg, NS, "text", { x: 8, y: pT + cH / 2, "text-anchor": "middle", "font-size": 9, fill: "#9ca3af",
      transform: "rotate(-90,8," + (pT + cH / 2) + ")" }).textContent = yCol;
  }

  /* several measures on one scale: the colours, in y= order */
  var LINE_COLORS = ["#0066cc", "#059669", "#b45309", "#7c3aed"], BAR_COLOR = "#f9a8d4";
  /* series= with no master to focus one: every line its own colour, a legend names them
     (Michel, 2026-12-10, the knowledge race: five traders, five blue lines, no name) */
  var SERIES_COLORS = ["#0066cc", "#059669", "#b45309", "#7c3aed", "#db2777", "#0e7490", "#4d7c0f", "#b91c1c"];

  function renderLine(el, data, xCol, yCol, o) {
    o = o || {};
    var ys = String(yCol).split(",").map(function (c) { return c.trim(); }).filter(Boolean);
    var multi = ys.length > 1;
    var W = Math.max(el.offsetWidth || 0, 300), H = 220;
    var pL = 44, pB = 36, pT = 14, pR = o.bars ? 40 : 10;
    /* top="col" / bottom="col": a band of text per column — the journey map's
       stages above the line, its touchpoints below (Michel, 2026-11-10, "go
       bands": the page's title on top, the tools and concepts underneath) */
    /* the title band sits higher when labels ride the points, or a note's emoji
       lands on a title (Michel, 2026-11-09: "title band should be a bit higher") */
    if (o.top) pT += o.labels ? 30 : 18;
    /* the bottom band is chips, one per line: a cell's " · " items each get a
       line, so three tools are three chips, all legible (Michel, 2026-11-09) */
    /* chips flow: as many on a line as the column holds, the rest wrap
       (Michel, 2026-11-10: "if there is enough room, tags can stay on the same
       line"); an underscore in a tag reads as a space */
    var chipText = function (it) { return String(it).replace(/_/g, " "); };
    var chipW = function (it) { return chipText(it).length * 5.4 + 10; };
    function chipRows(items, colW) {
      var lines = [], cur = [], w = 0;
      items.forEach(function (it) {
        var cw = chipW(it);
        if (cur.length && w + 4 + cw > colW) { lines.push(cur); cur = []; w = 0; }
        cur.push(it); w += (w ? 4 : 0) + cw;
      });
      if (cur.length) lines.push(cur);
      return lines.slice(0, 4);
    }
    var chipLines = 0, colW0 = 0;
    if (o.bottom) {
      var nx = {}; data.forEach(function (d) { nx[String(d[xCol])] = 1; });
      colW0 = Math.max(40, (W - pL - pR) / Math.max(Object.keys(nx).length, 1) * 0.95);
      data.forEach(function (d) { var n = chipRows(String(d[o.bottom] || "").split(" · ").filter(Boolean), colW0).length; if (n > chipLines) chipLines = n; });
      pB += chipLines * 15 + 4;
      H += Math.max(0, chipLines - 1) * 15;
    }
    var cW = W - pL - pR, cH = H - pT - pB;
    var hints = o.hints || {};
    /* one x axis shared by every series: the sorted set of x values —
       numbers in number order (run 10 after run 9, not after run 1) */
    var xs = [];
    data.forEach(function (d) { var x = String(d[xCol]); if (xs.indexOf(x) < 0) xs.push(x); });
    var numeric = xs.every(function (x) { return x !== "" && !isNaN(+x); });
    var cmp = function (a, b) { return numeric ? +a - +b : (a < b ? -1 : a > b ? 1 : 0); };
    xs.sort(cmp);
    var xi = {}; xs.forEach(function (x, i) { xi[x] = i; });
    var groups = {};
    data.forEach(function (d) { var g = o.series ? String(d[o.series]) : ""; (groups[g] = groups[g] || []).push(d); });
    var vals = [];
    data.forEach(function (d) { ys.forEach(function (c) { vals.push(+d[c] || 0); }); });
    var maxV = Math.max.apply(null, vals), minV = Math.min.apply(null, vals);
    if (o.bars || o.series || multi) minV = Math.min(0, minV);
    /* trail="col": a row's runs as beads — ✗ below, each red in a row one deeper,
       ✓ above at the row's own height (Michel, 2026-11-10, "go trail": three reds
       alternating with three greens read as a sawtooth, not as one dip) */
    /* beats ON THE AXIS, in their moment: ? a question to a page agent; ⇣ a paste
       from elsewhere and ⇢ a paste from a part of the page (the paste trace,
       2026-11-19, Michel: "present it in classroom 4 desk") — never the point */
    var AXIS = { "?": ["#2563eb", "? asked"], "⇣": ["#7c3aed", "⇣ pasted from elsewhere"], "⇢": ["#64748b", "⇢ pasted from the page"] };
    var beadsOf = function (d) { return o.trail && d[o.trail] ? Array.from(String(d[o.trail]).replace(/[^✗✓?⇣⇢]/g, "")) : []; };
    var trailMax = 0;
    if (o.dips || o.trail) {
      var deepest = Math.max.apply(null, data.map(function (d) {
        var beads = beadsOf(d), run = 0, deep = 0;
        beads.forEach(function (b) { if (b === "✗") { run++; if (run > deep) deep = run; } else run = 0; });
        if (beads.length > trailMax) trailMax = beads.length;
        return beads.length ? deep : (o.dips ? (+d[o.dips] || 0) : 0);
      }).concat([0]));
      minV = Math.min(minV, -deepest, 0); maxV = Math.max(maxV, 0);
    }
    if (maxV === minV) { maxV += 1; if (!o.bars && !o.series && !multi) minV -= 1; }
    /* bars need room at both ends, or the first and last sit on the axes */
    var inset = o.bars ? 14 : 0;
    if (o.dips) inset = Math.max(inset, 24);      /* the first valley needs room left of its point */
    if (o.trail && trailMax > 1) inset = Math.max(inset, Math.min(90, 12 * Math.min(trailMax - 1, 7) + 8));
    var range = maxV - minV, step = (cW - 2 * inset) / Math.max(xs.length - 1, 1);
    var s = chartSVG(el, W, H), svg = s.svg, NS = s.NS;
    /* a column's title and its chips carry ids — <chart>__top__<x>, <chart>__chips__<x> —
       so a guide can walk the map page by page (Michel, 2026-11-10: "smaller steps
       inside the chart, to see it jump from page to page") */
    var chartId = el.getAttribute("data-lc-id") || "";
    var colId = function (part, x) { return chartId ? chartId + "__" + part + "__" + String(x).replace(/[^\w-]/g, "_") : ""; };
    function X(d) { return pL + inset + xi[String(d[xCol])] * step; }
    function Y(v) { return pT + cH - ((v - minV) / range) * cH; }

    /* grid lines */
    /* a short integer scale (a signed story, a count) ticks on the integers, not on quarters */
    var fracs = [0, 0.25, 0.5, 0.75, 1];
    if (range <= 8 && minV % 1 === 0 && vals.every(function (v) { return v % 1 === 0; })) {
      fracs = []; for (var iv = minV; iv <= maxV; iv++) fracs.push((iv - minV) / range);
    }
    fracs.forEach(function (f) {
      var v = minV + range * f, y = pT + cH - f * cH;
      svgEl(svg, NS, "line", { x1: pL, y1: y, x2: pL + cW, y2: y, stroke: f === 0 ? "#9ca3af" : "#f3f4f6", "stroke-width": 1 });
      var tk = svgEl(svg, NS, "text", { x: pL - 6, y: y + 4, "text-anchor": "end", "font-size": 9, fill: "#9ca3af" });
      tk.textContent = tickLabel(v, range);
      if (hints.y) svgEl(tk, NS, "title", {}).textContent = hints.y;
    });
    /* a signed scale: the zero line is the axis the story crosses */
    if (minV < 0 && maxV > 0) svgEl(svg, NS, "line", { x1: pL, y1: Y(0), x2: pL + cW, y2: Y(0), stroke: "#6b7280", "stroke-width": 1, "data-zero": "1" });

    var layer0 = svg.childNodes.length;   /* ▶ play: what is drawn from here to the x labels is the data */
    /* bars behind the line: a second measure on its own scale (its ticks at
       the right), for the focused series only */
    if (o.bars) {
      var bcols = String(o.bars).split(",").map(function (c) { return c.trim(); }).filter(Boolean).slice(0, 2);
      var bmax = Math.max.apply(null, [].concat.apply([], data.map(function (d) { return bcols.map(function (c) { return +d[c] || 0; }); }))) || 1;
      /* the right scale tops at a round number, the tallest bar near 60–80 % */
      var btop = bmax / 0.6, mag = Math.pow(10, Math.floor(Math.log10(btop)));
      btop = [1, 2, 2.5, 5, 10].map(function (k) { return k * mag; }).filter(function (v) { return v >= bmax / 0.8; })[0] || btop;
      var bw = Math.max(3, Math.min(18, step * 0.5)) / (bcols.length > 1 ? 1.6 : 1);
      [0, 0.5, 1].forEach(function (f) {
        var rt = svgEl(svg, NS, "text", { x: pL + cW + 4, y: pT + cH - f * cH + 4, "text-anchor": "start", "font-size": 9, fill: multi ? "#be185d" : "#3b82f6", "data-axis": "bars" });
        rt.textContent = tickLabel(btop * f, btop);
        if (hints.bars) svgEl(rt, NS, "title", {}).textContent = hints.bars;
      });
      data.forEach(function (d) {
        if (o.series && o.focus != null && String(d[o.series]) !== o.focus) return;
        bcols.forEach(function (bc, bi) {
          var v = +d[bc] || 0; if (!v) return;
          var h = v / btop * cH, dx = bcols.length > 1 ? (bi ? 0.05 : -1.05) * bw : -bw / 2;
          var r = svgEl(svg, NS, "rect", { x: X(d) + dx, y: pT + cH - h, width: bw, height: h,
            fill: multi ? BAR_COLOR : bi ? "#dbeafe" : "#93c5fd", opacity: bi ? 0.8 : 0.6, rx: 2, "data-bar": v, "data-bar-col": bc });
          svgEl(r, NS, "title", {}).textContent = d[xCol] + " — " + bc + ": " + v + (hints.bars ? "\n" + hints.bars : "") + (o.hover && d[o.hover] ? "\n" + d[o.hover] : "");
        });
      });
    }

    var eachOwn = !!o.series && o.focus == null && !multi, seriesSeen = [];
    ys.forEach(function (yc, yi) {
      Object.keys(groups).sort().forEach(function (g, gi) {
        var rows = groups[g].slice().sort(function (a, b) { return cmp(String(a[xCol]), String(b[xCol])); });
        var focused = !o.series || o.focus == null || g === o.focus;
        var color = !focused ? "#c7d2e0" : eachOwn ? SERIES_COLORS[gi % SERIES_COLORS.length] : LINE_COLORS[yi % LINE_COLORS.length];
        if (eachOwn) seriesSeen.push([g, color]);
        /* dips="col": the valley before the summit — the line dives to minus the
           row's dips value just before its point, then climbs (Michel, 2026-11-09:
           "catch the green/red story … so we can see how the red was productive") */
        var dipOf = function (d) { if (beadsOf(d).length) return 0; var v = o.dips ? (+d[o.dips] || 0) : 0; return v > 0 && (+d[yc] || 0) >= 0 ? v : 0; };
        /* the beads before a point: every run but the last, the last being the point itself */
        /* the last RUN is the point itself; every other beat is a bead — ✗ below,
           ✓ above, ? on the axis (a question asked of a page agent, in its moment);
           beats after the last run stand to the right of the point */
        var beadPts = function (d) {
          var beads = beadsOf(d), out = [], run = 0, n = beads.length, last = -1;
          beads.forEach(function (b, i) { if (!AXIS[b]) last = i; });
          if (n < 2 || last < 0) return out;
          var bw = Math.min(12, (step * 0.75) / Math.max(n - 1, 1)), top = +d[yc] || 1;
          beads.forEach(function (b, i) {
            if (b === "✗") run++; else if (b === "✓") run = 0;
            if (i !== last) out.push({ x: X(d) + (i - last) * bw, y: Y(b === "✗" ? -run : AXIS[b] ? 0 : (top > 0 ? top : 1)), kind: b, i: i + 1, n: n });
          });
          return out;
        };
        var pts = [];
        rows.forEach(function (d) {
          beadPts(d).forEach(function (b) { pts.push(b.x + "," + b.y); });
          var dv = dipOf(d);
          if (dv) pts.push((X(d) - Math.min(step, 60) * 0.3) + "," + Y(-dv));
          pts.push(X(d) + "," + Y(+d[yc] || 0));
        });
        var pl = svgEl(svg, NS, "polyline", { points: pts.join(" "), stroke: color, fill: "none",
          "stroke-width": focused ? 2 : 1.2, "stroke-linejoin": "round", "data-series": o.series ? g : (multi ? yc : g) });
        if (o.series) svgEl(pl, NS, "title", {}).textContent = g;
        if (!focused) return;
        /* dots (hover for the exact value); a key point is a diamond */
        rows.forEach(function (d) {
          var val = +d[yc] || 0, x = X(d), y = Y(val);
          var mark = o.marks ? String(d[o.marks] || "") : "";
          /* color="col": the row's own colour for its point — the journey's tone,
             light green at once, dark green after reds, red still red (Michel,
             2026-11-10: "those diamonds could be green, clear then darker") */
          var tone = o.color && d[o.color] ? String(d[o.color]) : "";
          beadPts(d).forEach(function (b) {
            var fill = b.kind === "✗" ? "#dc2626" : AXIS[b.kind] ? AXIS[b.kind][0] : "#86efac";
            var bd = svgEl(svg, NS, "circle", { cx: b.x, cy: b.y, r: 4, fill: fill, "data-bead": b.kind, "data-x": String(d[xCol]) });
            if (AXIS[b.kind]) svgEl(svg, NS, "text", { x: b.x, y: b.y + 2.5, "text-anchor": "middle", "font-size": 7, fill: "#fff", "pointer-events": "none" }).textContent = b.kind;
            svgEl(bd, NS, "title", {}).textContent = d[xCol] + " — beat " + b.i + " of " + b.n + ": " + (b.kind === "✗" ? "✗ red" : AXIS[b.kind] ? AXIS[b.kind][1] : "✓ green") + (hints.trail ? "\n" + hints.trail : "");
          });
          var dv = dipOf(d);
          if (dv) {
            var dx = x - Math.min(step, 60) * 0.3, dy = Y(-dv);
            var dp = svgEl(svg, NS, "circle", { cx: dx, cy: dy, r: 5, fill: "#dc2626", "data-dip": dv, "data-x": String(d[xCol]) });
            svgEl(svg, NS, "text", { x: dx, y: dy + 3, "text-anchor": "middle", "font-size": 8, fill: "#fff", "pointer-events": "none" }).textContent = "✗";
            svgEl(dp, NS, "title", {}).textContent = d[xCol] + " — " + o.dips + ": " + dv + (hints.dips ? "\n" + hints.dips : "");
          }
          if (mark) svgEl(svg, NS, "path", { d: "M" + x + "," + (y - 6) + " l6,6 l-6,6 l-6,-6 z", fill: tone || "#b45309", "data-mark": mark, "data-tone": tone });
          else svgEl(svg, NS, "circle", { cx: x, cy: y, r: tone ? 4 : 3, fill: tone || color, "data-tone": tone, "data-x": String(d[xCol]) });
          /* labels="col": the row's short text printed above its point — a note's
             emoji on the learning journey reads without a hover, which a phone
             has none of (Michel, 2026-11-10: "not clear how notes and values are
             used in the visual journey") */
          var label = o.labels ? String(d[o.labels] || "") : "";
          if (label) svgEl(svg, NS, "text", { x: x, y: y - 10, "text-anchor": "middle", "font-size": 12, "data-label": label }).textContent = label.length > 12 ? label.slice(0, 11) + "…" : label;
          var hit = svgEl(svg, NS, "circle", { cx: x, cy: y, r: 9, fill: "transparent", "pointer-events": "all", "data-x": String(d[xCol]) });
          svgEl(hit, NS, "title", {}).textContent = xCol + " " + d[xCol] + " — " + yc + ": " + val
            + (mark ? "\n" + mark : "") + (o.hover && d[o.hover] ? "\n" + d[o.hover] : "") + (hints.y ? "\n" + hints.y : "");
        });
      });
    });

    var layer1 = svg.childNodes.length;
    /* x labels, thinned when dense */
    var lblEvery = Math.max(1, Math.ceil(xs.length / Math.max(2, Math.floor(cW / 40))));
    xs.forEach(function (x, i) {
      if (i % lblEvery === 0 || i === xs.length - 1) {
        /* an x value is a name: underscores read as spaces, and under a title
           band only its number stays — the title above already says the rest
           (Michel, 2026-11-09: "file name is truncated … keep the page number") */
        var lx = String(x).replace(/_/g, " ");
        if (o.top) lx = lx.split(" ")[0];
        /* the last label ends at the plot's edge instead of running off it */
        var xl = svgEl(svg, NS, "text", { x: pL + inset + i * step, y: pT + cH + 14, "text-anchor": i > 0 && i === xs.length - 1 && !inset ? "end" : "middle", "font-size": 9, fill: "#6b7280", "data-axis": "x" });
        /* ten letters when the columns are tight; as many as the room between two labels holds when
           it is wide (2026-12-10, the knowledge race: "12-03 11:2" with half the plot empty) */
        xl.textContent = xText(lx, Math.max(10, Math.floor(step * lblEvery / 6)));
        if (hints.x) svgEl(xl, NS, "title", {}).textContent = x + "\n" + hints.x;
      }
    });
    /* the bands: one cell per column, the first row of that column speaks; the
       cell holds what fits and says it all on hover */
    if (o.top || o.bottom) {
      var perCol = Math.max(6, Math.floor((step || cW) / 6.5));
      var firstOf = {};
      data.forEach(function (d) { var k = String(d[xCol]); if (!(k in firstOf)) firstOf[k] = d; });
      xs.forEach(function (x, i) {
        var d = firstOf[String(x)] || {}, cx = pL + inset + i * step;
        if (o.top && d[o.top]) {
          var t = svgEl(svg, NS, "text", { x: cx, y: 12, "text-anchor": "middle", "font-size": 10, "font-weight": 600, fill: "#1e293b", "data-band": "top" });
          if (colId("top", x)) t.setAttribute("id", colId("top", x));
          t.textContent = String(d[o.top]).length > perCol ? String(d[o.top]).slice(0, perCol - 1) + "…" : String(d[o.top]);
          svgEl(t, NS, "title", {}).textContent = String(d[o.top]) + (hints.top ? "\n" + hints.top : "");
        }
        if (o.bottom && d[o.bottom]) {
          /* chips, one per line, in the cell's order; what does not fit says itself on hover */
          var lines = chipRows(String(d[o.bottom]).split(" · ").filter(Boolean), colW0);
          var y0 = pT + cH + 24;
          var group = svgEl(svg, NS, "g", colId("chips", x) ? { id: colId("chips", x), "data-chips": String(x) } : { "data-chips": String(x) });
          lines.forEach(function (line, li) {
            var widths = line.map(chipW), total = widths.reduce(function (a, b) { return a + b; }, 0) + 4 * (line.length - 1);
            var lx = cx - total / 2, cy = y0 + li * 15;
            line.forEach(function (it, ci) {
              var cw = widths[ci], txt = chipText(it);
              svgEl(group, NS, "rect", { x: lx, y: cy, width: cw, height: 13, rx: 6.5, fill: "#eef2ff", stroke: "#c7d2fe", "stroke-width": 1, "data-chip": txt });
              var b = svgEl(group, NS, "text", { x: lx + cw / 2, y: cy + 10, "text-anchor": "middle", "font-size": 9, fill: "#3730a3", "data-band": "bottom", "data-x": String(x) });
              b.textContent = txt;
              svgEl(b, NS, "title", {}).textContent = txt + (hints.bottom ? "\n" + hints.bottom : "");
              lx += cw + 4;
            });
          });
        }
      });
    }

    if (!multi) {
      var yl = svgEl(svg, NS, "text", { x: 8, y: pT + cH / 2, "text-anchor": "middle", "font-size": 9, fill: "#9ca3af", "data-axis": "y",
        transform: "rotate(-90,8," + (pT + cH / 2) + ")" });
      yl.textContent = yCol;
      if (hints.y) svgEl(yl, NS, "title", {}).textContent = hints.y;
    }

    /* the legend: what each colour is — the lines on the left scale, the
       bars on the right one */
    /* ▶ play: the legend in the order the lines start, left to right */
    var firstX = {};
    Object.keys(groups).forEach(function (g) { firstX[g] = Math.min.apply(null, groups[g].map(function (d) { return X(d); })); });
    if (o.play) seriesSeen.sort(function (a, b) { return firstX[a[0]] - firstX[b[0]] || (a[0] < b[0] ? -1 : 1); });
    if (eachOwn && seriesSeen.length > 1) {
      var sl = document.createElement("div");
      sl.className = "lc-chart-legend";
      sl.innerHTML = seriesSeen.map(function (p) {
        return "<span data-legend='" + String(p[0]).replace(/'/g, "") + "' data-first='" + Math.round(firstX[p[0]]) + "'><i style='background:" + p[1] + ";height:3px'></i>" + String(p[0]).replace(/</g, "&lt;") + "</span>";
      }).join("");
      el.appendChild(sl);
    }
    if (multi) {
      var lg = document.createElement("div");
      lg.className = "lc-chart-legend";
      var item = function (color, name, bar) {
        return "<span data-legend='" + name.replace(/'/g, "") + "'><i style='background:" + color + ";" +
          (bar ? "height:10px;opacity:.6" : "height:3px") + "'></i>" + name.replace(/</g, "&lt;") + "</span>";
      };
      lg.innerHTML = ys.map(function (c, i) { return item(LINE_COLORS[i % LINE_COLORS.length], c + " (left)"); }).join("") +
        (o.bars ? String(o.bars).split(",").map(function (c, i) { return item(i ? "#dbeafe" : BAR_COLOR, c.trim() + " (right)", true); }).join("") : "");
      el.appendChild(lg);
    }
    if (o.play) playable(el, svg, NS, Array.prototype.slice.call(svg.childNodes, layer0, layer1), pL, pL + cW + pR, W, H, o.play);
  }

  /* ▶ PLAY (Michel, 2026-12-10: "a play button in the line chart (knob play=true) so that the
     lines are drawn from left to right and the legend appears in the order of those lines. So at
     start, the chart is empty and invites to play"). The data layer sits behind a curtain that
     opens left to right; each legend name shows when its line starts. Once played, a redraw (a
     live change) shows it whole; ↺ plays it again. */
  var playN = 0;
  function playable(el, svg, NS, nodes, x0, x1, W, H, secs) {
    x0 -= 10;   /* a first point sits on the axis: its dot's radius must start hidden too */
    var id = "lc-play-" + (++playN);
    var defs = svgEl(svg, NS, "defs", {}), cp = svgEl(defs, NS, "clipPath", { id: id });
    var curtain = svgEl(cp, NS, "rect", { x: 0, y: 0, height: H, width: el._lcPlayed ? W : x0 });
    nodes.forEach(function (n) { if (n.setAttribute) n.setAttribute("clip-path", "url(#" + id + ")"); });
    var names = Array.prototype.slice.call(el.querySelectorAll(".lc-chart-legend [data-first]"));
    var show = function (edge) { names.forEach(function (n) { n.style.visibility = +n.getAttribute("data-first") <= edge + 1 ? "" : "hidden"; }); };
    el.style.position = "relative";
    el.setAttribute("data-play", el._lcPlayed ? "played" : "ready");
    el.setAttribute("data-play-secs", String(secs));
    var btn = document.createElement("button");
    btn.type = "button";
    btn.className = "lc-chart-play" + (el._lcPlayed ? " lc-chart-replay" : "");
    btn.textContent = el._lcPlayed ? "↺" : "▶ Play";
    btn.title = el._lcPlayed ? "play it again" : "draw the lines, left to right";
    btn.setAttribute("aria-label", btn.title);
    el.appendChild(btn);
    show(el._lcPlayed ? W : -1);
    btn.addEventListener("click", function (e) {
      e.stopPropagation();
      btn.hidden = true;
      el.setAttribute("data-play", "playing");
      var t0 = null, dur = (window.lcChartPlayScale || 1) * secs * 1000;   /* a test may shorten the show */
      var step = function (t) {
        if (!el.isConnected || !curtain.isConnected) return;
        if (t0 === null) t0 = t;
        var k = Math.min(1, (t - t0) / dur), edge = x0 + (x1 - x0) * k;
        curtain.setAttribute("width", k >= 1 ? W : edge);
        show(k >= 1 ? W : edge);
        if (k < 1) { requestAnimationFrame(step); return; }
        el._lcPlayed = true;
        el.setAttribute("data-play", "played");
        btn.textContent = "↺"; btn.title = "play it again"; btn.setAttribute("aria-label", btn.title);
        btn.className = "lc-chart-play lc-chart-replay"; btn.hidden = false;
      };
      curtain.setAttribute("width", x0); show(-1);
      requestAnimationFrame(step);
    });
  }

  /* 📊 A GRID AS A CHART (Michel, 2026-12-24: "How about a new dynamic vue: chart?"): the grid counts
     or adds up its rows, this draws the answer — bars, or a line over them. bars: {id, label, val
     (null: nothing there), said, color, say}. top/low fix the scale, so a play moves the bars and
     never the axis. Returns {set(bars), light(id)}. */
  window.lcChartView = function (el, bars, o) {
    el.textContent = "";
    var W = Math.max(el.clientWidth || 0, 280), H = o.height || 260, n = bars.length || 1;
    var hi = Math.max(0, o.top || 0), lo = Math.min(0, o.low || 0);
    if (hi === lo) hi = 1;
    var raw = (hi - lo) / 4, mag = Math.pow(10, Math.floor(Math.log(raw) / Math.LN10));
    var step = [1, 2, 2.5, 5, 10].map(function (k) { return k * mag; }).filter(function (v) { return v >= raw * 0.999; })[0];
    if (o.whole && step < 1) step = 1; else if (o.whole) step = Math.ceil(step);
    hi = Math.ceil(hi / step - 1e-9) * step; lo = Math.floor(lo / step + 1e-9) * step;
    var num = function (v) { return Math.abs(v) >= 1e6 ? +(v / 1e6).toFixed(1) + "M" : Math.abs(v) >= 1e4 ? +(v / 1e3).toFixed(1) + "k" : String(+v.toFixed(2)); };
    var pL = 12 + 6.5 * Math.max(num(hi).length, num(lo).length), pR = 8, pT = 20, gap = (W - pL - pR) / n;
    /* a name too long for its bar leans; past thirty points, one name in so many */
    var cut = function (t, k) { t = String(t); return t.length > k ? t.slice(0, k - 1) + "…" : t; };
    var longest = Math.max.apply(null, bars.map(function (b) { return Array.from(String(b.label)).length; }).concat(1));
    var every = o.dates ? Math.max(1, Math.ceil((longest * 6.6 + 6) / gap)) : 1, lean = !o.dates && longest * 6.6 + 4 > gap;
    var pB = lean ? 22 + Math.min(16, longest) * 4.4 : 26, cH = H - pT - pB;
    var s = chartSVG(el, W, H), svg = s.svg, NS = s.NS;
    svg.setAttribute("role", "group"); svg.setAttribute("aria-label", o.say || "chart");
    var Y = function (v) { return pT + (hi - v) / (hi - lo) * cH; };
    for (var v = lo; v <= hi + step / 2; v += step) {
      svgEl(svg, NS, "line", { x1: pL, x2: W - pR, y1: Y(v), y2: Y(v), stroke: Math.abs(v) < step / 1e3 ? "#94a3b8" : "#e8edf3", "stroke-width": 1 });
      svgEl(svg, NS, "text", { x: pL - 6, y: Y(v) + 4, "text-anchor": "end", "font-size": 11, fill: "#64748b" }).textContent = num(v);
    }
    var bw = Math.max(3, Math.min(54, gap * 0.66)), line = o.type === "line" ? svgEl(svg, NS, "path", { fill: "none", stroke: "#0066cc", "stroke-width": 2, "stroke-linejoin": "round" }) : null;
    var values = n <= 16 && gap > 26, parts = {};
    bars.forEach(function (b, i) {
      var cx = pL + gap * (i + 0.5), g = svgEl(svg, NS, "g", { "class": "lc-cv-bar", tabindex: 0, role: "button", "data-bar": b.id });
      svgEl(g, NS, "rect", { "class": "lc-cv-hit", x: pL + gap * i, y: pT - 14, width: gap, height: cH + pB + 10, fill: "transparent" });
      var m = line ? svgEl(g, NS, "circle", { "class": "lc-cv-mark", cx: cx, r: n > 40 ? 2.5 : 4.5, fill: b.color || "#0066cc", stroke: "#fff", "stroke-width": 1.5 })
        : svgEl(g, NS, "rect", { "class": "lc-cv-mark", x: cx - bw / 2, width: bw, rx: 3, fill: b.color || "#0066cc" });
      var t = values ? svgEl(g, NS, "text", { "class": "lc-cv-num", x: cx, "text-anchor": "middle", "font-size": 12, "font-weight": 600, fill: "#1f2937" }) : null;
      if (i % every === 0) svgEl(g, NS, "text", lean ? { x: cx + 4, y: H - pB + 14, "text-anchor": "end", "font-size": 11.5, fill: "#475569", transform: "rotate(-32," + (cx + 4) + "," + (H - pB + 14) + ")" }
        : { x: cx, y: H - pB + 17, "text-anchor": "middle", "font-size": 11.5, fill: "#475569" }).textContent = lean ? cut(b.label, 16) : b.label;
      var tip = svgEl(g, NS, "title", {});
      g.addEventListener("click", function () { o.onPick(b.id); });
      g.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); o.onPick(b.id); } });
      parts[b.id] = { g: g, m: m, t: t, tip: tip, cx: cx };
    });
    var api = {
      set: function (bs) {
        var d = "", pen = false;
        bs.forEach(function (b) {
          var p = parts[b.id], none = b.val == null, y = Y(none ? 0 : b.val), z = Y(0);
          if (line) { p.m.setAttribute("cy", y); d += none ? "" : (pen ? "L" : "M") + p.cx + "," + y; pen = !none; }
          else { p.m.setAttribute("y", Math.min(y, z)); p.m.setAttribute("height", none ? 0 : Math.max(Math.abs(z - y), b.val ? 1 : 0)); }
          p.m.style.display = none ? "none" : "";
          if (p.t) { p.t.setAttribute("y", (b.val < 0 ? Math.max(y, z) + 14 : Math.min(y, z) - 6 - (line ? 3 : 0))); p.t.textContent = none ? "" : b.said; }
          p.tip.textContent = b.say; p.g.setAttribute("aria-label", b.say); p.g.setAttribute("data-value", none ? "" : b.said);
        });
        if (line) line.setAttribute("d", d);
      },
      light: function (id) { Object.keys(parts).forEach(function (k) { parts[k].g.classList.toggle("lc-cv-lit", k === id); }); }
    };
    api.set(bars);
    return api;
  };

  /* ── boot ────────────────────────────────────────────── */
  /* code_chrome.md (loaded first, via topbar) provides the scan registry.
     Inline registers before bound, preserving the historical scan order. */

  if (window.lcRegisterUpgrader) {
    window.lcRegisterUpgrader(".highlighter-rouge.chart, pre.chart, p.chart", upgradeChartInline);
    window.lcRegisterUpgrader(".chart", upgradeChartBound);
  }

})();
</script>
