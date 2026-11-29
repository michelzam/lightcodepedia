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
.lc-bmc-p { vertical-align: middle; }
.lc-bmc-p span:last-child, .lc-bmc-p { line-height: 22px; }
.lc-bmc-obj { cursor: pointer; border-radius: 4px; }
.lc-bmc-obj:hover, .lc-bmc-p:hover, .lc-bmc-h:hover { background: #f3f4f6; }
.lc-bmc-sel { background: #fef3c7 !important; outline: 2px solid #f59e0b; outline-offset: 1px; }
.lc-bmc-role { color: #6b7280; }
.lc-bmc-tag { display: inline-block; text-indent: 0; font-size: 0.74em; white-space: nowrap; padding: 0 5px; border-radius: 9px;
  border: 1px dashed #9ca3af; color: #4b5563; }
.lc-bmc-tag[data-st="established"] { border-style: solid; border-color: #111827; color: #111827; }
.lc-bmc-more { color: #9ca3af; }
.lc-bmc-detail { background: var(--bm-paper); border: 3px solid var(--bm-ink); border-top-width: 0; padding: 10px 12px 12px; }
.lc-bmc-detail[hidden] { display: none; }
.lc-bmc-dhead { display: flex; align-items: center; justify-content: space-between; font-weight: 600; margin-bottom: 8px; }
.lc-bmc-close { all: unset; cursor: pointer; padding: 2px 8px; border-radius: 6px; color: #4b5563; }
.lc-bmc-close:hover, .lc-bmc-close:focus-visible { background: #f3f4f6; }
.lc-bmc-fields { border-collapse: collapse; font-size: 0.86em; margin: 0 0 8px; }
.lc-bmc-fields th { text-align: left; color: #4b5563; font-weight: 500; padding: 3px 12px 3px 0; vertical-align: top; white-space: nowrap; }
.lc-bmc-fields td { padding: 3px 0; }
.lc-bmc-nested-note { font-size: 0.8em; color: #4b5563; margin: 4px 0; }
.lc-bmc-dbody .lc-persona { margin: 0; max-width: 560px; }
.lc-bmc-dbody .lc-bmc { margin: 6px 0 0; }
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
  .lc-bmc-detail { border-top-width: 3px; }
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

  /* AN ITEM MAY BE AN OBJECT (Michel, 2026-11-29: "each Key Partner
     specifies its contribution, strategic importance, relationship type,
     and status"). Its name (or text) is the line; status shows as a tag —
     prospective is never drawn like established; every other field waits
     in the detail panel; canvas: names another canvas, embedded there. */
  function labelOf(v) { return String(v.name || v.text || ""); }
  var STATUS = { prospective: "◌ prospective", established: "● established" };
  function liHtml(v, i, key, ctx) {
    if (!v || typeof v !== "object") return "<li>" + itemHtml(v, ctx) + "</li>";
    var st = String(v.status || "").toLowerCase();
    var tag = st ? "<span class='lc-bmc-tag' data-st='" + esc(st) + "'>" + esc(STATUS[st] || st) + "</span>" : "";
    var cites = v.cites ? " " + itemHtml(String(v.cites), ctx) : "";
    var more = (v.canvas ? " <span class='lc-bmc-more' aria-hidden='true'>📐</span>" : "") + " <span class='lc-bmc-more' aria-hidden='true'>›</span>";
    return "<li class='lc-bmc-obj' role='button' tabindex='0' data-item='" + key + ":" + i + "'>" +
      itemHtml(labelOf(v), ctx) + (v.role ? " <span class='lc-bmc-role'>— " + esc(v.role) + "</span>" : "") +
      " " + tag + cites + more + "</li>";
  }
  function pretty(k) { k = String(k).replace(/_/g, " "); return k.charAt(0).toUpperCase() + k.slice(1); }
  function fieldsHtml(o, skip) {
    var rows = Object.keys(o).filter(function (k) { return skip.indexOf(k) < 0 && o[k] != null && o[k] !== ""; });
    if (!rows.length) return "";
    return "<table class='lc-bmc-fields'>" + rows.map(function (k) {
      var v = o[k];
      if (k === "status" && STATUS[String(v).toLowerCase()]) v = STATUS[String(v).toLowerCase()];
      return "<tr><th>" + esc(pretty(k)) + "</th><td>" + esc(Array.isArray(v) ? v.join(" · ") : fmt(v)) + "</td></tr>";
    }).join("") + "</table>";
  }

  /* THE DETAIL PANEL — the canvas as a master, the panel as its detail
     (Michel, 2026-11-29: "embed in the current component lower panel the
     selected/clicked/tapped personae … a bit like grid-master/detail-form").
     A face shows the persona's card, an id the hypothesis, an entry its
     fields — and the canvas it names, moved in (one element, never a copy)
     and put back when the panel closes. Wide: under the canvas. A phone:
     right under the block that was tapped. */
  function restoreMoved(box) {
    var m = box._lcMoved;
    if (m && m.ph.parentNode) m.ph.parentNode.replaceChild(m.el, m.ph);
    box._lcMoved = null;
  }
  function closeDetail(box) {
    var d = box.querySelector(":scope > .lc-bmc-detail, :scope > .lc-bmc-grid > .lc-bmc-detail");
    restoreMoved(box);
    box.querySelectorAll(".lc-bmc-sel").forEach(function (e) { e.classList.remove("lc-bmc-sel"); });
    if (d) { d.hidden = true; d.innerHTML = ""; box.appendChild(d); }
    box.removeAttribute("data-detail");
  }
  function showDetail(box, kind, key, title, html, from, canvasId) {
    if (box.getAttribute("data-detail") === kind + ":" + key) { closeDetail(box); return; }
    closeDetail(box);
    var d = box.querySelector(".lc-bmc-detail");
    if (!d) return;
    d.innerHTML = "<div class='lc-bmc-dhead'><span>" + title + "</span><button type='button' class='lc-bmc-close' aria-label='Close'>✕</button></div>" +
      "<div class='lc-bmc-dbody'>" + html + "</div>";
    var blk = from.closest(".lc-bmc-block");
    if (box.clientWidth < 720 && blk) {
      d.style.order = getComputedStyle(blk).order;
      blk.parentNode.insertBefore(d, blk.nextSibling);
    } else { d.style.order = ""; box.appendChild(d); }
    if (canvasId) {
      var other = document.getElementById(canvasId);
      if (other && other !== box && !other.contains(box)) {
        var ph = document.createComment("lc-bmc " + canvasId);
        other.parentNode.replaceChild(ph, other);
        d.querySelector(".lc-bmc-dbody").appendChild(other);
        box._lcMoved = { el: other, ph: ph };
      }
    }
    from.classList.add("lc-bmc-sel");
    d.hidden = false;
    box.setAttribute("data-detail", kind + ":" + key);
    d.scrollIntoView({ behavior: "smooth", block: "nearest" });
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
    box._lcItems = {};
    var grid = "<div class='lc-bmc-grid'>" + BLOCKS.map(function (b) {
      var items = asList(data[b[0]]).filter(function (v) { return v && typeof v === "object" ? labelOf(v) : String(v == null ? "" : v).trim(); });
      box._lcItems[b[0]] = items;
      return "<section class='lc-bmc-block' data-block='" + b[0] + "' id='" + esc(id + "_" + b[0]) + "'>" +
        "<div class='lc-bmc-bhead'><span class='lc-bmc-num'>" + b[3] + "</span><span class='lc-bmc-bname'>" + b[1] + "</span>" +
        locHtml(b[2]) + "<span class='lc-bmc-icon'>" + ICONS[b[0]] + "</span></div>" +
        (items.length ? "<ul>" + items.map(function (v, i) { return liHtml(v, i, b[0], ctx); }).join("") + "</ul>"
                      : "<div class='lc-bmc-empty'>nothing yet</div>") + "</section>";
    }).join("") + "</div>";
    box.innerHTML = head + map + grid + "<div class='lc-bmc-detail' hidden></div>";
    box.setAttribute("data-missing", ctx.missing.join(","));
    box.setAttribute("data-cites", ctx.cites.join(","));
    box.setAttribute("data-people", ctx.people_cited.join(","));
    box.setAttribute("data-lc-value", JSON.stringify(data));
  }

  function onTap(box, ev) {
    /* a canvas embedded in this one's panel answers its own taps */
    if (!ev.target.closest || ev.target.closest(".lc-bmc") !== box) return;
    var go = ev.target.closest && ev.target.closest("[data-go]");
    if (go) {
      var t = box.querySelector(".lc-bmc-block[data-block='" + go.getAttribute("data-go") + "']");
      if (t) {
        t.scrollIntoView({ behavior: "smooth", block: "start" });
        t.classList.remove("lc-bmc-flash"); void t.offsetWidth; t.classList.add("lc-bmc-flash");
      }
      return;
    }
    if (ev.target.closest && ev.target.closest(".lc-bmc-close")) { closeDetail(box); return; }
    if (ev.target.closest && ev.target.closest(".lc-bmc-detail")) return;   /* inside the panel: its own content */
    var opts = box._lcOpts || {};
    var p = ev.target.closest && ev.target.closest("[data-person]");
    if (p) {
      var name = p.getAttribute("data-person");
      var row = findRow(rowsOf(opts.personas), "name", name);
      var card = row && window.lcPersonaHtml ? "<div class='lc-persona'>" + window.lcPersonaHtml(row) + "</div>"
                                             : "<p>" + esc(p.getAttribute("title")) + "</p>";
      showDetail(box, "person", name, "👤 " + esc(name), card, p);
      return;
    }
    var h = ev.target.closest && ev.target.closest(".lc-bmc-h");
    if (h) {
      var hid = h.getAttribute("data-h");
      var hrow = findRow(rowsOf(opts.hypotheses), "id", hid);
      showDetail(box, "hyp", hid, esc((hrow && hrow.status ? hrow.status + " " : "❔ ") + hid),
                 hrow ? fieldsHtml(hrow, ["id"]) : "<p>No hypothesis named " + esc(hid) + ".</p>", h);
      return;
    }
    var li = ev.target.closest && ev.target.closest("[data-item]");
    if (li) {
      var at = li.getAttribute("data-item").split(":");
      var it = ((box._lcItems || {})[at[0]] || [])[+at[1]];
      if (!it) return;
      var nested = it.canvas && document.getElementById(it.canvas) && !document.getElementById(it.canvas).contains(box)
        ? "<div class='lc-bmc-nested-note'>📐 its own canvas</div>" : "";
      showDetail(box, "item", li.getAttribute("data-item"), esc(labelOf(it)),
                 fieldsHtml(it, ["name", "text", "canvas", "cites"]) + nested, li, it.canvas || "");
    }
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
      box._lcOpts = opts;
      el.parentNode.replaceChild(box, el);
      var paint = function () { if (box.getAttribute("data-detail")) return; render(box, data, opts); };
      paint._lcEl = box;
      paint();
      if (window.lcSetDataset) window.lcSetDataset(id, data);
      box.addEventListener("click", function (ev) { onTap(box, ev); });
      box.addEventListener("keydown", function (ev) { if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); onTap(box, ev); } });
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
