{%- comment -%}
Business model — Osterwalder and Pigneur's nine blocks, in their canonical
places (Michel, 2026-11-29: "This visual layout is essential for the canvas.
Make the component compliant visually. On the phone in portrait, find an
elegant solution").

  ```yaml
  title: Bootcamps — the beachhead
  designed_for: KarmicSoft
  designed_by: Michel
  date: 2026-11-29
  version: 1
  key_partners: [The bootcamp itself]
  value_propositions:
    - A turnkey AI Builder Bootcamp {H2}
  customer_segments:
    - "@Betty — owners with paying cohorts"
  …
  ```
  {: .business_model #bootcamp personas="personas" hypotheses="hypotheses" }

Nine block keys: key_partners, key_activities, key_resources,
value_propositions, customer_relationships, channels, customer_segments,
cost_structure, revenue_streams — one line or a list each. Header fields:
title, designed_for, designed_by, date, version.

Two links, both to a dataset by id (a fence on the page, or a relative file
link `[x](personas.yml){: .dataset #personas }`, so one file feeds every page):
  {H2}    a hypothesis: its row's status (⚪ 🟡 🔵 🟢 ⚫) shows beside the id,
          its claim on hover/tap; an id nobody answers is marked ❔ and counted
  @Betty  a persona: its row's photo and name; tap walks to the persona card
          when it is on the page

Wide (≥ 720 px): the canonical grid — ten columns, three rows, one thick frame,
thin rules. Narrow (a phone held upright): a map of the canvas on top (tap a
block to go to it), then the nine blocks in the order the canvas is told —
segments, value, channels, relationships, revenue, resources, activities,
partners, costs — each wearing a small locator of its place in the grid.

Each block carries an id `<canvas id>_<block key>`, so Doc can stop on it.
The data registers under the canvas id (lcSetDataset, data-lc-value) for
cells, agents and proofs. Auto-included by docs/_layouts/default.html.
{%- endcomment -%}

<style>
.lc-bmc { --bm-ink: #111827; --bm-rule: #1f2937; --bm-paper: #fff; --bm-page: #ececec;
  background: var(--bm-page); border-radius: 10px; padding: 14px 14px 16px; margin: 1em 0;
  color: var(--bm-ink); container-type: inline-size; }
.lc-bmc-head { display: flex; flex-wrap: wrap; align-items: flex-end; gap: 8px 10px; margin-bottom: 10px; }
.lc-bmc-title { flex: 1 1 260px; font-size: 1.45em; font-weight: 500; letter-spacing: -0.01em; line-height: 1.15; }
.lc-bmc-field { background: var(--bm-paper); padding: 3px 8px 5px; min-width: 92px; font-size: 0.86em; line-height: 1.3; }
.lc-bmc-field small { display: block; font-size: 0.72em; color: #4b5563; }
.lc-bmc-grid { display: grid; grid-template-columns: repeat(10, minmax(0, 1fr));
  grid-template-rows: minmax(120px, auto) minmax(120px, auto) minmax(96px, auto);
  grid-template-areas:
    "kp kp ka ka vp vp cr cr cs cs"
    "kp kp kr kr vp vp ch ch cs cs"
    "co co co co co rv rv rv rv rv";
  gap: 1px; background: var(--bm-rule); border: 3px solid var(--bm-ink); }
.lc-bmc-block { background: var(--bm-paper); padding: 8px 10px 10px; min-width: 0; scroll-margin-top: 80px; }
.lc-bmc-block[data-block="key_partners"] { grid-area: kp; }
.lc-bmc-block[data-block="key_activities"] { grid-area: ka; }
.lc-bmc-block[data-block="key_resources"] { grid-area: kr; }
.lc-bmc-block[data-block="value_propositions"] { grid-area: vp; }
.lc-bmc-block[data-block="customer_relationships"] { grid-area: cr; }
.lc-bmc-block[data-block="channels"] { grid-area: ch; }
.lc-bmc-block[data-block="customer_segments"] { grid-area: cs; }
.lc-bmc-block[data-block="cost_structure"] { grid-area: co; }
.lc-bmc-block[data-block="revenue_streams"] { grid-area: rv; }
.lc-bmc-bhead { display: flex; align-items: flex-start; gap: 6px; margin-bottom: 6px; }
.lc-bmc-bname { flex: 1; font-size: 0.92em; font-weight: 500; line-height: 1.2; overflow-wrap: anywhere; }
.lc-bmc-icon { flex: none; width: 22px; height: 22px; color: var(--bm-ink); }
.lc-bmc-num, .lc-bmc-loc { display: none; }
.lc-bmc-block ul { list-style: none; margin: 0; padding: 0; }
.lc-bmc-block li { font-size: 0.84em; line-height: 1.35; margin: 0 0 5px; padding-left: 0.8em; text-indent: -0.8em; overflow-wrap: anywhere; }
.lc-bmc-block li::before { content: "· "; color: #6b7280; }
.lc-bmc-empty { font-size: 0.8em; color: #9ca3af; font-style: italic; }
.lc-bmc-h { display: inline-block; text-indent: 0; font-size: 0.82em; white-space: nowrap; padding: 0 5px;
  border: 1px solid #d1d5db; border-radius: 9px; background: #f9fafb; cursor: help; }
.lc-bmc-h[data-missing] { border-style: dashed; color: #6b7280; }
.lc-bmc-p { display: inline-flex; align-items: center; gap: 4px; text-indent: 0; font-weight: 600; white-space: nowrap; cursor: pointer; }
.lc-bmc-p img, .lc-bmc-p .lc-bmc-face { width: 22px; height: 22px; border-radius: 50%; object-fit: cover; background: #eef2f7;
  display: inline-flex; align-items: center; justify-content: center; font-size: 0.8em; }
.lc-bmc-tip { display: block; font-size: 0.78em; color: #374151; background: #fffbeb; border-left: 3px solid #f59e0b;
  padding: 3px 6px; margin: 3px 0 0; text-indent: 0; }
.lc-bmc-map, .lc-bmc-turn { display: none; }

/* A PHONE HELD UPRIGHT. Nine columns of a 10-wide grid squeeze every word
   into a letter or two (Michel's iPhone, 2026-11-29). The canvas keeps its
   geography as a map, and the blocks are read one under the other in the
   order the canvas is told. */
@container (max-width: 719px) {
  .lc-bmc { padding: 10px; }
  .lc-bmc-title { font-size: 1.2em; }
  .lc-bmc-field { flex: 1 1 40%; }
  .lc-bmc-map { display: grid; grid-template-columns: repeat(10, minmax(0, 1fr)); grid-template-rows: 30px 30px 26px;
    grid-template-areas:
      "kp kp ka ka vp vp cr cr cs cs"
      "kp kp kr kr vp vp ch ch cs cs"
      "co co co co co rv rv rv rv rv";
    gap: 1px; background: var(--bm-rule); border: 2px solid var(--bm-ink); margin-bottom: 4px; }
  .lc-bmc-map button { all: unset; background: var(--bm-paper); display: flex; align-items: center; justify-content: center;
    gap: 2px; font-size: 0.72em; color: var(--bm-ink); cursor: pointer; }
  .lc-bmc-map button svg { width: 16px; height: 16px; }
  .lc-bmc-map button b { font-size: 0.95em; font-weight: 700; }
  .lc-bmc-map button:active, .lc-bmc-map button:focus-visible { background: #fde68a; }
  .lc-bmc-turn { display: block; font-size: 0.75em; color: #4b5563; text-align: center; margin: 0 0 10px; }
  .lc-bmc-grid { display: flex; flex-direction: column; gap: 10px; background: none; border: 0; }
  .lc-bmc-block { border: 2px solid var(--bm-ink); padding: 10px 12px 12px; }
  .lc-bmc-block[data-block="customer_segments"]      { order: 1; }
  .lc-bmc-block[data-block="value_propositions"]     { order: 2; }
  .lc-bmc-block[data-block="channels"]               { order: 3; }
  .lc-bmc-block[data-block="customer_relationships"] { order: 4; }
  .lc-bmc-block[data-block="revenue_streams"]        { order: 5; }
  .lc-bmc-block[data-block="key_resources"]          { order: 6; }
  .lc-bmc-block[data-block="key_activities"]         { order: 7; }
  .lc-bmc-block[data-block="key_partners"]           { order: 8; }
  .lc-bmc-block[data-block="cost_structure"]         { order: 9; }
  .lc-bmc-bhead { align-items: center; }
  .lc-bmc-bname { font-size: 1em; }
  .lc-bmc-num { display: inline-flex; align-items: center; justify-content: center; flex: none; width: 20px; height: 20px;
    border-radius: 50%; background: var(--bm-ink); color: #fff; font-size: 0.72em; font-weight: 700; }
  .lc-bmc-loc { display: grid; flex: none; width: 40px; height: 16px; grid-template-columns: repeat(10, 1fr); grid-template-rows: repeat(3, 1fr);
    grid-template-areas:
      "kp kp ka ka vp vp cr cr cs cs"
      "kp kp kr kr vp vp ch ch cs cs"
      "co co co co co rv rv rv rv rv";
    gap: 1px; background: #9ca3af; border: 1px solid #6b7280; }
  .lc-bmc-loc span { background: #fff; }
  .lc-bmc-loc span.on { background: var(--bm-ink); }
  .lc-bmc-block li { font-size: 0.92em; }
}
.lc-bmc-flash { animation: lc-bmc-flash 1.2s ease-out; }
@keyframes lc-bmc-flash { from { box-shadow: inset 0 0 0 3px #f59e0b; } to { box-shadow: inset 0 0 0 3px transparent; } }
</style>

<script>
(function () {
  if (window._lcBusinessModelReady) return;
  window._lcBusinessModelReady = true;

  var esc = function (s) { return window.lcEscapeHtml ? window.lcEscapeHtml(String(s)) : String(s).replace(/[&<>"']/g, function (c) { return "&#" + c.charCodeAt(0) + ";"; }); };

  /* the nine, in the grid's order; area = the CSS grid area; story = the order
     the canvas is told (and read on a phone) */
  var BLOCKS = [
    ["key_partners", "Key Partners", "kp", 8],
    ["key_activities", "Key Activities", "ka", 7],
    ["key_resources", "Key Resources", "kr", 6],
    ["value_propositions", "Value Propositions", "vp", 2],
    ["customer_relationships", "Customer Relationships", "cr", 4],
    ["channels", "Channels", "ch", 3],
    ["customer_segments", "Customer Segments", "cs", 1],
    ["cost_structure", "Cost Structure", "co", 9],
    ["revenue_streams", "Revenue Streams", "rv", 5]
  ];
  var AREAS = ["kp", "ka", "kr", "vp", "cr", "ch", "cs", "co", "rv"];
  var S = "<svg viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='1.5' stroke-linecap='round' stroke-linejoin='round' aria-hidden='true'>";
  /* our own line drawings, one per block */
  var ICONS = {
    key_partners: S + "<circle cx='9' cy='12' r='5.5'/><circle cx='15' cy='12' r='5.5'/></svg>",
    key_activities: S + "<path d='M13.5 2 5 13.5h6L10 22l9-12h-6.5z'/></svg>",
    key_resources: S + "<path d='M3 21V10l5 3V10l5 3V6l8 4v11z'/><path d='M3 21h18'/></svg>",
    value_propositions: S + "<rect x='3.5' y='9' width='17' height='12'/><path d='M2.5 9h19V6h-19zM12 6v15'/><path d='M12 6C10 2 6.5 3 8 6M12 6c2-4 5.5-3 4 0'/></svg>",
    customer_relationships: S + "<path d='M12 20s-8-5.2-8-10.5A4.5 4.5 0 0 1 12 7a4.5 4.5 0 0 1 8 2.5C20 14.8 12 20 12 20z'/></svg>",
    channels: S + "<path d='M2.5 6.5h11v10h-11zM13.5 10h4l3 3.5v3h-7z'/><circle cx='6.5' cy='17.5' r='1.8'/><circle cx='17' cy='17.5' r='1.8'/></svg>",
    customer_segments: S + "<circle cx='12' cy='12' r='9'/><path d='M9 10.5h.01M15 10.5h.01M9 15c1.7 1.4 4.3 1.4 6 0'/></svg>",
    cost_structure: S + "<path d='M3 12.5 11.5 4H20v8.5L11.5 21z'/><circle cx='15.5' cy='8.5' r='1.5'/></svg>",
    revenue_streams: S + "<path d='M9 4h6l-2 3c4 1.5 7 5 7 9 0 3-2.5 5-8 5s-8-2-8-5c0-4 3-7.5 7-9z'/><path d='M14 11.5c-.5-.8-1.2-1-2-1-1.2 0-2 .6-2 1.5 0 2 4 1 4 3 0 .9-.8 1.5-2 1.5-.8 0-1.6-.3-2-1M12 9.5v1M12 17v1'/></svg>"
  };

  /* YAML reads 2026-11-29 as a date: print it as written, not as a timestamp */
  function fmt(v) {
    if (v instanceof Date && !isNaN(v)) return v.toISOString().slice(0, 10);
    return String(v);
  }
  function asList(v) {
    if (v == null || v === "") return [];
    return Array.isArray(v) ? v : [v];
  }
  function rowsOf(id) {
    if (!id) return [];
    var d = (window.lcDatasets || {})[id];
    if (!d) return [];
    if (Array.isArray(d)) return d;
    if (d.rows && Array.isArray(d.rows)) return d.rows;
    return [];
  }
  function findRow(rows, key, val) {
    var v = String(val).toLowerCase();
    for (var i = 0; i < rows.length; i++) {
      var r = rows[i];
      if (r && r[key] != null && String(r[key]).toLowerCase() === v) return r;
    }
    return null;
  }

  /* one item → html: text escaped, then {H2} and @Name become chips */
  function itemHtml(text, ctx) {
    var h = esc(text);
    h = h.replace(/\{([A-Za-z][\w-]*)\}/g, function (_, hid) {
      var row = findRow(ctx.hyps, "id", hid);
      if (!row) {
        ctx.missing.push(hid);
        return "<span class='lc-bmc-h' data-missing='1' data-h='" + esc(hid) + "' title='" + esc(hid) + ": no such hypothesis'>❔ " + esc(hid) + "</span>";
      }
      ctx.cites.push(hid);
      var st = String(row.status || "⚪");
      return "<span class='lc-bmc-h' role='button' tabindex='0' data-h='" + esc(hid) + "' data-status='" + esc(st) +
        "' title='" + esc(hid + " · " + (row.claim || "")) + "'>" + esc(st) + " " + esc(hid) + "</span>";
    });
    h = h.replace(/(^|[\s(])@([A-Za-zÀ-ÿ][\w-]*)/g, function (_, pre, name) {
      var row = findRow(ctx.people, "name", name);
      if (!row) { ctx.missing.push("@" + name); }
      else ctx.people_cited.push(name);
      var face = row && row.photo
        ? "<img src='" + esc(row.photo) + "' alt=''>"
        : "<span class='lc-bmc-face'>👤</span>";
      return pre + "<span class='lc-bmc-p' role='button' tabindex='0' data-person='" + esc(name) + "' title='" +
        esc(row ? (row.name + (row.role ? " · " + row.role : "")) : name + ": no such persona") + "'>" + face + esc(name) + "</span>";
    });
    return h;
  }

  function locHtml(area) {
    return "<span class='lc-bmc-loc' aria-hidden='true'>" + AREAS.map(function (a) {
      return "<span style='grid-area:" + a + "'" + (a === area ? " class='on'" : "") + "></span>";
    }).join("") + "</span>";
  }

  function render(box, data, opts) {
    var id = box.getAttribute("data-lc-id");
    var ctx = { hyps: rowsOf(opts.hypotheses), people: rowsOf(opts.personas), missing: [], cites: [], people_cited: [] };
    var head = "<div class='lc-bmc-head'><div class='lc-bmc-title'>" + esc(data.title || "The Business Model Canvas") + "</div>";
    [["designed_for", "Designed for"], ["designed_by", "Designed by"], ["date", "Date"], ["version", "Version"]].forEach(function (f) {
      if (data[f[0]] != null && data[f[0]] !== "")
        head += "<div class='lc-bmc-field'><small>" + f[1] + ":</small>" + esc(fmt(data[f[0]])) + "</div>";
    });
    head += "</div>";
    var map = "<div class='lc-bmc-map' role='navigation' aria-label='The canvas, block by block'>" + BLOCKS.map(function (b) {
      return "<button type='button' style='grid-area:" + b[2] + "' data-go='" + b[0] + "' aria-label='" + b[3] + " · " + b[1] + "'><b>" + b[3] + "</b>" + ICONS[b[0]] + "</button>";
    }).join("") + "</div><div class='lc-bmc-turn'>Tap a number to go to its block · turn the phone for the whole canvas ↻</div>";
    var grid = "<div class='lc-bmc-grid'>" + BLOCKS.map(function (b) {
      var items = asList(data[b[0]]).filter(function (v) { return String(v == null ? "" : v).trim(); });
      return "<section class='lc-bmc-block' data-block='" + b[0] + "' id='" + esc(id + "_" + b[0]) + "'>" +
        "<div class='lc-bmc-bhead'><span class='lc-bmc-num'>" + b[3] + "</span><span class='lc-bmc-bname'>" + b[1] + "</span>" +
        locHtml(b[2]) + "<span class='lc-bmc-icon'>" + ICONS[b[0]] + "</span></div>" +
        (items.length ? "<ul>" + items.map(function (v) { return "<li>" + itemHtml(v, ctx) + "</li>"; }).join("") + "</ul>"
                      : "<div class='lc-bmc-empty'>nothing yet</div>") + "</section>";
    }).join("") + "</div>";
    box.innerHTML = head + map + grid;
    box.setAttribute("data-missing", ctx.missing.join(","));
    box.setAttribute("data-cites", ctx.cites.join(","));
    box.setAttribute("data-people", ctx.people_cited.join(","));
    box.setAttribute("data-lc-value", JSON.stringify(data));
  }

  function onTap(box, ev) {
    var go = ev.target.closest && ev.target.closest("[data-go]");
    if (go) {
      var t = box.querySelector(".lc-bmc-block[data-block='" + go.getAttribute("data-go") + "']");
      if (t) {
        t.scrollIntoView({ behavior: "smooth", block: "start" });
        t.classList.remove("lc-bmc-flash"); void t.offsetWidth; t.classList.add("lc-bmc-flash");
      }
      return;
    }
    var p = ev.target.closest && ev.target.closest("[data-person]");
    if (p) {
      var card = document.querySelector("[data-lc-id='" + p.getAttribute("data-person").toLowerCase() + "']");
      if (card) {
        var fold = card.closest && card.closest("details");
        if (fold && !fold.open) fold.open = true;
        card.scrollIntoView({ behavior: "smooth", block: "center" });
        return;
      }
      tipFor(p, "@" + p.getAttribute("data-person"));   /* the card lives on another page: say who it is */
      return;
    }
    var h = ev.target.closest && ev.target.closest(".lc-bmc-h");
    if (h) tipFor(h, h.getAttribute("data-h"));
  }
  /* a tap shows the chip's whole text under its line; a second tap folds it —
     a phone has no hover */
  function tipFor(chip, key) {
    var li = chip.closest("li");
    if (!li) return;
    var tip = li.querySelector(".lc-bmc-tip[data-for='" + key + "']");
    if (tip) { tip.remove(); return; }
    tip = document.createElement("span");
    tip.className = "lc-bmc-tip";
    tip.setAttribute("data-for", key);
    tip.textContent = chip.getAttribute("title");
    li.appendChild(tip);
  }

  function upgrade(el) {
    if (el.dataset.lcUpgraded) return;
    el.dataset.lcUpgraded = "1";
    var raw = (el.querySelector("code") || {}).textContent || "";
    var opts = { personas: el.getAttribute("personas") || "", hypotheses: el.getAttribute("hypotheses") || "" };
    var parse = window.lcParseDataText ? window.lcParseDataText(raw, "yaml") : Promise.resolve(window.jsyaml ? window.jsyaml.load(raw) : null);
    Promise.resolve(parse).then(function (data) {
      data = (data && typeof data === "object") ? data : {};
      var box = document.createElement("div");
      box.className = "lc-bmc";
      var id = el.id || "canvas";
      box.id = id;
      box.setAttribute("data-lc-id", id);
      if (opts.personas) box.setAttribute("personas", opts.personas);
      if (opts.hypotheses) box.setAttribute("hypotheses", opts.hypotheses);
      el.parentNode.replaceChild(box, el);
      var paint = function () { render(box, data, opts); };
      paint._lcEl = box;
      paint();
      if (window.lcSetDataset) window.lcSetDataset(id, data);
      box.addEventListener("click", function (ev) { onTap(box, ev); });
      box.addEventListener("keydown", function (ev) { if (ev.key === "Enter") onTap(box, ev); });
      /* the datasets it reads may land after it (a file fetched, a page's
         fence upgraded later): repaint when either says it changed */
      var L = window.lcDatasetListeners = window.lcDatasetListeners || {};
      [opts.personas, opts.hypotheses].forEach(function (ds) {
        if (ds) (L[ds] = L[ds] || []).push(paint);
      });
      var tries = 0;
      (function again() {
        var want = (opts.personas && !rowsOf(opts.personas).length) || (opts.hypotheses && !rowsOf(opts.hypotheses).length);
        if (!want || ++tries > 10) return;
        setTimeout(function () { paint(); again(); }, 600);
      })();
    }).catch(function (e) {
      var d = document.createElement("div");
      d.className = "lc-bmc";
      d.innerHTML = "<div style='color:#b91c1c'>" + esc(e.message || String(e)) + "</div>";
      el.parentNode.replaceChild(d, el);
    });
  }

  if (window.lcRegisterUpgrader)
    window.lcRegisterUpgrader(".highlighter-rouge.business_model, pre.business_model", upgrade);
})();
</script>
