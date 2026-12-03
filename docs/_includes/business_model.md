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
.lc-bmc-tag[data-st="signed"] { border-style: solid; border-color: #111827; color: #111827; }
.lc-bmc-tag[data-st="plain"] { border-style: solid; border-color: #d1d5db; color: #4b5563; }
.lc-bmc-back { all: unset; cursor: pointer; padding: 2px 8px; margin-right: 6px; border-radius: 6px; color: #111827; font-weight: 700; }
.lc-bmc-back:hover, .lc-bmc-back:focus-visible { background: #f3f4f6; }
.lc-bmc-dtitle { flex: 1; }
.lc-bmc-rels { margin-top: 10px; border-top: 1px solid #e5e7eb; padding-top: 8px; font-size: 0.86em; }
.lc-bmc-rel { margin: 4px 0 6px; line-height: 1.9; }
.lc-bmc-rel b { font-weight: 600; color: #374151; margin-right: 4px; }
.lc-bmc-row { display: inline-block; padding: 0 8px; margin: 0 4px 2px 0; border: 1px solid #d1d5db; border-radius: 9px; background: #f9fafb; cursor: pointer; line-height: 1.6; }
.lc-bmc-row:hover, .lc-bmc-row:focus-visible { background: #fef3c7; }
.lc-bmc-fields td .lc-bmc-p img { width: 18px; height: 18px; }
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
  /* RELATIONSHIP TYPE, NOT A VERDICT (Michel, 2026-11-29: "Using GitHub,
     Canvas or an AI provider does not establish a formal partnership").
     type: operational supplier · technical integration · referral source ·
     prospective commercial partner · contracted commercial partner ·
     strategic partner — drawn dashed while prospective, solid and dark once
     contracted or strategic, plain grey for the rest. status: (older
     canvases) still reads. */
  var STATUS = { prospective: "◌ prospective", established: "● established" };
  function tagOf(v) {
    var t = String(v.type || "").trim(), st = String(v.status || "").toLowerCase();
    if (t) {
      var lt = t.toLowerCase();
      var kind = /contracted|strategic/.test(lt) ? "signed" : /prospective/.test(lt) ? "prospective" : "plain";
      return "<span class='lc-bmc-tag' data-st='" + kind + "'>" + (kind === "prospective" ? "◌ " : kind === "signed" ? "● " : "") + esc(t) + "</span>";
    }
    return st ? "<span class='lc-bmc-tag' data-st='" + esc(st) + "'>" + esc(STATUS[st] || st) + "</span>" : "";
  }
  function liHtml(v, i, key, ctx) {
    if (!v || typeof v !== "object") return "<li>" + itemHtml(v, ctx) + "</li>";
    var cites = v.cites ? " " + itemHtml(String(v.cites), ctx) : "";
    var more = (v.canvas ? " <span class='lc-bmc-more' aria-hidden='true'>📐</span>" : "") + " <span class='lc-bmc-more' aria-hidden='true'>›</span>";
    return "<li class='lc-bmc-obj' role='button' tabindex='0' data-item='" + key + ":" + i + "'>" +
      itemHtml(labelOf(v), ctx) + (v.role ? " <span class='lc-bmc-role'>— " + esc(v.role) + "</span>" : "") +
      " " + tagOf(v) + cites + more + "</li>";
  }
  function pretty(k) { k = String(k).replace(/_/g, " "); return k.charAt(0).toUpperCase() + k.slice(1); }

  /* EVERY NAME AND EVERY ID IN THE PANEL IS A DOOR (Michel, 2026-11-29: "I
     like when the info is navigable even if the original appears on
     different pages … resonate and check with simple taps while having the
     info nearby, without changing the page"). In any value, a persona's
     name becomes her face, a hypothesis id its coloured chip. */
  /* replace only in text, never inside a tag or a chip already made */
  function inText(html, re, fn) {
    var depth = 0;
    return html.split(/(<[^>]+>)/).map(function (part) {
      if (part.charAt(0) === "<") {
        if (/^<span\b/.test(part) && (depth || /^<span class='lc-bmc-(p|h)'/.test(part))) depth++;
        else if (depth && part === "</span>") depth--;
        return part;
      }
      return depth ? part : part.replace(re, fn);
    }).join("");
  }
  function chips(box, text) {
    var o = box._lcOpts || {}, people = rowsOf(o.personas), hyps = rowsOf(o.hypotheses);
    var h = esc(fmt(text));
    people.forEach(function (r) {
      var n = String(r.name || "");
      if (!n) return;
      h = inText(h, new RegExp("(^|[^\\w])(" + n.replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + ")(?![\\w])", "g"), function (_, pre, nm) {
        var face = r.photo ? "<img src='" + esc(r.photo) + "' alt=''>" : "<span class='lc-bmc-face'>👤</span>";
        return pre + "<span class='lc-bmc-p' role='button' tabindex='0' data-person='" + esc(n) + "' title='" + esc(n + (r.role ? " · " + r.role : "")) + "'>" + face + esc(nm) + "</span>";
      });
    });
    if (hyps.length)
      h = inText(h, /\b([A-Z]{1,3}\d{1,3})\b/g, function (m, id) {
        var r = findRow(hyps, "id", id);
        return r ? "<span class='lc-bmc-h' role='button' tabindex='0' data-h='" + esc(id) + "' title='" + esc(id + " · " + (r.claim || "")) + "'>" + esc(String(r.status || "⚪")) + " " + esc(id) + "</span>" : m;
      });
    return h;
  }
  function fieldsHtml(box, o, skip) {
    var rows = Object.keys(o).filter(function (k) { return skip.indexOf(k) < 0 && o[k] != null && o[k] !== ""; });
    if (!rows.length) return "";
    return "<table class='lc-bmc-fields'>" + rows.map(function (k) {
      var v = o[k];
      if (k === "status" && STATUS[String(v).toLowerCase()]) v = STATUS[String(v).toLowerCase()];
      return "<tr><th>" + esc(pretty(k)) + "</th><td>" + chips(box, Array.isArray(v) ? v.join(" · ") : v) + "</td></tr>";
    }).join("") + "</table>";
  }
  /* the related lists (related="opportunities, segments"): the rows of each
     that mention a name or an id — the backlinks nobody has to write */
  function relLabel(r) { return String(r.name || r.organisation || r.segment || r.title || r.id || "row"); }
  function mentions(r, word) {
    var re = new RegExp("(^|[^\\w])" + word.replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + "(?![\\w])");
    return Object.keys(r).some(function (k) { return re.test(String(r[k] == null ? "" : r[k])); });
  }
  function relatedHtml(box, word, skipHyps) {
    var o = box._lcOpts || {}, out = "";
    if (!skipHyps) {
      var hs = rowsOf(o.hypotheses).filter(function (r) { return mentions(r, word); });
      if (hs.length) out += "<div class='lc-bmc-rel'><b>Hypotheses</b> " + hs.map(function (r) { return chips(box, r.id); }).join(" ") + "</div>";
    }
    /* …and the rows the tapped one points at by id, the other way round (Michel,
       2026-12-02, the CRM: "the persona should be under segment" — Betty names her
       segment, the segment no longer names Betty) */
    var own = rowsOf(o.personas).filter(function (r) { return String(r.name) === word; })[0]
           || rowsOf(o.hypotheses).filter(function (r) { return String(r.id) === word; })[0];
    var points = own ? Object.keys(own).map(function (k) { return String(own[k] == null ? "" : own[k]); }).filter(Boolean) : [];
    (o.related || []).forEach(function (ds) {
      var rows = rowsOf(ds), hits = [];
      rows.forEach(function (r, i) {
        if (mentions(r, word) || (r.id != null && r.id !== "" && points.indexOf(String(r.id)) >= 0)) hits.push([r, i]);
      });
      if (hits.length) out += "<div class='lc-bmc-rel'><b>" + esc(pretty(ds)) + "</b> " + hits.map(function (x) {
        return "<span class='lc-bmc-row' role='button' tabindex='0' data-row='" + esc(ds) + ":" + x[1] + "'>" + esc(relLabel(x[0])) +
          (x[0].stage ? " · " + esc(x[0].stage) : "") + " ›</span>";
      }).join(" ") + "</div>";
    });
    var here = [];
    Object.keys(box._lcItems || {}).forEach(function (key) {
      (box._lcItems[key] || []).forEach(function (v, i) {
        var txt = typeof v === "object" ? JSON.stringify(v) : String(v);
        if (mentions({ t: txt.replace(/[@{}]/g, " ") }, word)) here.push([key, i, v]);
      });
    });
    if (here.length) out += "<div class='lc-bmc-rel'><b>On this canvas</b> " + here.map(function (x) {
      var lab = typeof x[2] === "object" ? labelOf(x[2]) : String(x[2]).replace(/[@{}]/g, "").replace(/\s+/g, " ");
      return "<span class='lc-bmc-row' role='button' tabindex='0' data-goto='" + x[0] + ":" + x[1] + "'>" + esc(pretty(x[0])) + ": " + esc(lab.length > 48 ? lab.slice(0, 46) + "…" : lab) + "</span>";
    }).join(" ") + "</div>";
    return out ? "<div class='lc-bmc-rels'>" + out + "</div>" : "";
  }

  /* THE DETAIL PANEL — the canvas as a master, the panel as its detail
     (Michel, 2026-11-29: "embed in the current component lower panel the
     selected/clicked/tapped personae … a bit like grid-master/detail-form").
     A small browser: a face shows the persona's card, an id the hypothesis,
     an entry its fields, a related row its fields — and, under each, what
     relates to it; every chip in it opens the next view, ← goes back. An
     entry's canvas: is moved in (one element, never a copy) and put back
     when the view changes. Wide: under the canvas; a phone: under the block
     that was tapped. */
  function restoreMoved(box) {
    var m = box._lcMoved;
    if (m && m.ph.parentNode) m.ph.parentNode.replaceChild(m.el, m.ph);
    box._lcMoved = null;
  }
  function panelEl(box) {
    return box.querySelector(":scope > .lc-bmc-detail, :scope > .lc-bmc-grid > .lc-bmc-detail");
  }
  function closeDetail(box) {
    var d = panelEl(box);
    restoreMoved(box);
    box.querySelectorAll(".lc-bmc-sel").forEach(function (e) { e.classList.remove("lc-bmc-sel"); });
    if (d) { d.hidden = true; d.innerHTML = ""; box.appendChild(d); }
    box._lcStack = [];
    box.removeAttribute("data-detail");
  }
  function viewOf(box, v) {
    var o = box._lcOpts || {};
    if (v.kind === "person") {
      var row = findRow(rowsOf(o.personas), "name", v.key);
      return { title: "👤 " + esc(v.key),
               html: (row && window.lcPersonaHtml ? "<div class='lc-persona'>" + window.lcPersonaHtml(row) + "</div>" : "<p>No persona named " + esc(v.key) + ".</p>") +
                     relatedHtml(box, v.key) };
    }
    if (v.kind === "hyp") {
      var h = findRow(rowsOf(o.hypotheses), "id", v.key);
      return { title: esc((h && h.status ? h.status + " " : "❔ ") + v.key),
               html: (h ? fieldsHtml(box, h, ["id"]) : "<p>No hypothesis named " + esc(v.key) + ".</p>") + relatedHtml(box, v.key, true) };
    }
    if (v.kind === "row") {
      var at = v.key.split(":"), r = rowsOf(at[0])[+at[1]];
      return { title: esc(r ? relLabel(r) : v.key), html: r ? fieldsHtml(box, r, []) : "" };
    }
    var it = v.key.split(":"), item = ((box._lcItems || {})[it[0]] || [])[+it[1]];
    if (item == null) return { title: "", html: "" };
    if (typeof item !== "object") {
      /* a plain entry: its block's name, its text with faces and ids alive */
      var plain = String(item).replace(/\{([A-Za-z][\w-]*)\}/g, "$1").replace(/(^|[\s(])@/g, "$1");
      return { title: esc(pretty(it[0])), html: "<p class='lc-bmc-plain'>" + chips(box, plain) + "</p>" };
    }
    var nested = item.canvas && document.getElementById(item.canvas) && !document.getElementById(item.canvas).contains(box)
      ? "<div class='lc-bmc-nested-note'>📐 its own canvas</div>" : "";
    return { title: esc(labelOf(item)), html: fieldsHtml(box, item, ["name", "text", "canvas"]) + nested, canvas: item.canvas || "" };
  }
  function paintView(box) {
    var d = panelEl(box), st = box._lcStack || [];
    if (!d || !st.length) return;
    restoreMoved(box);
    var v = st[st.length - 1], w = viewOf(box, v);
    d.innerHTML = "<div class='lc-bmc-dhead'>" + (st.length > 1 ? "<button type='button' class='lc-bmc-back' aria-label='Back'>←</button>" : "") +
      "<span class='lc-bmc-dtitle'>" + w.title + "</span><button type='button' class='lc-bmc-close' aria-label='Close'>✕</button></div>" +
      "<div class='lc-bmc-dbody'>" + w.html + "</div>";
    if (w.canvas) {
      var other = document.getElementById(w.canvas);
      if (other && other !== box && !other.contains(box)) {
        var ph = document.createComment("lc-bmc " + w.canvas);
        other.parentNode.replaceChild(ph, other);
        d.querySelector(".lc-bmc-dbody").appendChild(other);
        box._lcMoved = { el: other, ph: ph };
      }
    }
    box.setAttribute("data-detail", v.kind + ":" + v.key);
    d.hidden = false;
  }
  function showDetail(box, kind, key, from) {
    if (box.getAttribute("data-detail") === kind + ":" + key && (box._lcStack || []).length === 1) { closeDetail(box); return; }
    closeDetail(box);
    var d = panelEl(box);
    if (!d) return;
    var blk = from.closest(".lc-bmc-block");
    if (box.clientWidth < 720 && blk) {
      d.style.order = getComputedStyle(blk).order;
      blk.parentNode.insertBefore(d, blk.nextSibling);
    } else { d.style.order = ""; box.appendChild(d); }
    from.classList.add("lc-bmc-sel");
    box._lcStack = [{ kind: kind, key: key }];
    paintView(box);
    d.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }
  function pushView(box, kind, key) {
    box._lcStack = (box._lcStack || []).concat([{ kind: kind, key: key }]);
    paintView(box);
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
    var t = ev.target;
    var go = t.closest("[data-go]");
    if (go) {
      var g = box.querySelector(".lc-bmc-block[data-block='" + go.getAttribute("data-go") + "']");
      if (g) {
        g.scrollIntoView({ behavior: "smooth", block: "start" });
        g.classList.remove("lc-bmc-flash"); void g.offsetWidth; g.classList.add("lc-bmc-flash");
      }
      return;
    }
    if (t.closest(".lc-bmc-close")) { closeDetail(box); return; }
    var inPanel = !!t.closest(".lc-bmc-detail");
    if (inPanel && t.closest(".lc-bmc-back")) { box._lcStack.pop(); paintView(box); return; }
    var p = t.closest("[data-person]"), h = t.closest(".lc-bmc-h"), row = t.closest("[data-row]"),
        gt = t.closest("[data-goto]"), li = t.closest("[data-item]");
    var kind = p ? "person" : h ? "hyp" : row ? "row" : (gt || li) ? "item" : "";
    if (!kind) return;
    var key = p ? p.getAttribute("data-person") : h ? h.getAttribute("data-h") : row ? row.getAttribute("data-row")
            : (gt || li).getAttribute(gt ? "data-goto" : "data-item");
    if (inPanel) pushView(box, kind, key);
    else showDetail(box, kind, key, p || h || li);
  }

  function upgrade(el) {
    if (el.dataset.lcUpgraded) return;
    el.dataset.lcUpgraded = "1";
    var raw = (el.querySelector("code") || {}).textContent || "";
    var opts = { personas: el.getAttribute("personas") || "", hypotheses: el.getAttribute("hypotheses") || "",
                 related: (el.getAttribute("related") || "").split(",").map(function (x) { return x.trim(); }).filter(Boolean) };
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
      if (opts.related.length) box.setAttribute("related", opts.related.join(", "));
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
