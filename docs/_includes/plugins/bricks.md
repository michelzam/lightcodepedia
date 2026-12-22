{%- comment -%}
🧱 Bricks — a PLUGIN on the pad's tools= pattern (Michel, 2026-11-30, "go
bricks" → "I want this as a private plugin … limiting it to the mdpad").

The pad's blocks as coloured bricks, on the pad's LEFT panel (its other face:
✏️ Text / 🧱 Bricks), the preview staying live on the right. One truth: the
pad's markdown. The board edits it only through the pad's own operations
(mdpad.md, wrap._lcBricks), so every move is one ⌘Z and the text is always in
the board's order.

- Drag and drop (or ▲ ▼) moves bricks UP OR DOWN ONLY: the board is the
  text's own sequence (Michel: "the drag and drop mainly/only drives the
  vertical order, compatible with the md text sequence").
- Each brick's ⚙ opens three checkboxes: beside the previous · behind the
  previous (the pad's existing layout="beside|behind") · fed by the previous
  (source="<the previous block's id>").
- A brick and the ones beside or behind it are ONE GROUP with one handle: the
  group moves as one run of text (Michel: "they will move together?").
- A pipe follows by id; a source placed after its consumer turns amber, and
  nothing is rewired silently.
- Colours are the legend, shown under the board; green is never a component —
  green is the page (the baseplate).

PUBLIC since 2026-12-02 (Michel: "go bricks to pedia"): the one plugin the
gate sends (the others stay listed in .github/rsync-excludes/docs.txt); the
layout includes it on both sites. Its demo pages (/lab/bricks…) and
bricks.feature stay in the lab. Switched on by the
pad's knob: tools="bricks" (":on" to open it). The camera (the laptop's own,
bricks on a green plate) feeds the same board — next step.
{%- endcomment -%}
<style>
.lc-bricks { font-size: .92em; }
/* ONE PITCH, 12 px (Michel: "the alignment between blocks and green board dots is
   not that clear"): the plate's studs, the bricks' height (3 studs), the gaps
   and the padding are all multiples of it, so every brick sits on the studs */
.lc-bricks-board { --p: 12px; display: flex; flex-direction: column; gap: var(--p); padding: var(--p); padding-top: calc(3 * var(--p)); /* the pad's own corner buttons sit above */
  /* an old baseplate (Michel: "board should be vintage too"): faded green, a worn sheen, darker edges */
  background-color: #cfe0c3; border: 2px solid #5b7f4a; border-radius: 8px; min-height: 120px; box-sizing: border-box;
  box-shadow: inset 0 0 24px rgba(60,80,40,.25), inset 0 1px 0 rgba(255,255,255,.4);
  background-image: radial-gradient(circle at 45% 40%, rgba(255,255,255,.45) 0 1px, rgba(70,100,50,.45) 1.5px 2.6px, transparent 3px); background-size: var(--p) var(--p); background-position: calc(var(--p) / 2) calc(var(--p) / 2);
  background-attachment: local; /* the dots scroll WITH the bricks (Michel: "studs are closer to the upper border") */ padding-left: calc(3 * var(--p)); /* the gutter: room for the pipes */ }
.lc-bricks-group { display: flex; gap: var(--p); align-items: flex-start; position: relative; }
.lc-bricks-group.lc-drag { opacity: .35; filter: grayscale(.4); }
/* THE GHOST IN FLIGHT (Michel, fifth round: "an elegant ghost flying during drag? beyond just the
   landing horizontal line"): a copy of the group, lifted off the plate — tilted a little, a long
   soft shadow — follows the pointer up and down (never sideways: the board is the text's order) */
.lc-bricks-ghost { position: fixed; z-index: 10040; pointer-events: none; opacity: .93; transform: rotate(-1.2deg) scale(1.02);
  filter: drop-shadow(0 10px 14px rgba(40,25,10,.35)); transition: transform .12s ease, opacity .15s ease; }
.lc-bricks-ghost.lc-landing { opacity: 0; transform: rotate(0) scale(1); }
.lc-bricks-group.lc-over-up::before, .lc-bricks-group.lc-over-dn::after { content: ""; position: absolute; left: 0; right: 0; height: 4px; border-radius: 2px; background: #1b5e20; box-shadow: 0 0 6px rgba(27,94,32,.6); }
.lc-bricks-group.lc-over-up::before { top: calc(-1 * var(--p) / 2 - 2px); }
.lc-bricks-group.lc-over-dn::after { bottom: calc(-1 * var(--p) / 2 - 2px); }
/* a SLOT is one place of the row: its front brick, and below it the bricks
   behind it, indented like tabs (Michel: "should the form be beside the chart
   or the grid?" — the order says: behind the brick just before it) */
.lc-bricks-group > * { flex: 1 1 0; min-width: 0; }
.lc-bricks-row { display: flex; gap: var(--p); align-items: flex-start; min-width: 0; }
.lc-bricks-row > .lc-bricks-cell { flex: 1 1 0; min-width: 0; }
.lc-bricks-slot { display: flex; flex-direction: column; gap: var(--p); min-width: 0; }
.lc-bricks-cell { min-width: 0; display: flex; flex-direction: column; }
.lc-bricks-cell[data-behind] { margin-left: var(--p); }
/* VINTAGE (Michel: "something a bit more rusty/vintage … semi realistic"): a worn plastic face —
   a light from above, a faint grain, a darker lip, a shadow on the plate; the colour muted */
.lc-brick { box-sizing: border-box; height: calc(3 * var(--p)); min-width: 0; display: flex; align-items: center; gap: 6px; padding: 5px 6px 0 4px; border-radius: 4px; color: #1c1917;
  background-color: var(--c, #eee); filter: saturate(.78) sepia(.12);
  background-image: linear-gradient(180deg, rgba(255,255,255,.30), rgba(255,255,255,0) 40%, rgba(0,0,0,.10)),
    repeating-linear-gradient(112deg, rgba(60,40,20,.035) 0 2px, transparent 2px 6px);
  border: 1px solid rgba(60,40,20,.45);
  box-shadow: inset 0 1px 0 rgba(255,255,255,.55), inset 0 -4px 0 rgba(0,0,0,.20), 0 2px 0 rgba(60,40,20,.35), 0 3px 5px rgba(0,0,0,.22); position: relative; }
.lc-bricks-cell[data-behind] { margin-left: var(--p); }
.lc-bricks-cell[data-behind] > .lc-brick::before { content: "⧉"; font-size: .85em; opacity: .7; padding-left: 4px; }
.lc-brick-icon { flex: 0 0 auto; }
/* A NARROW BRICK KEEPS ITS GEAR (Michel, fifth round: "when the block is too narrow … the ref to
   the source is overloaded and we can't have the gear anymore"): the buttons never shrink, the
   words go first — the kind, then the id chip and the pipe's name (the pipe is drawn anyway),
   then ▲ ▼ / ◀ ▶ — the ⠿ and the ⚙ always stay */
.lc-brick { container-type: inline-size; }
.lc-brick > button, .lc-brick-icon { flex-shrink: 0; }
.lc-brick-pipe, .lc-brick-id, .lc-brick-kind { flex: 0 1 auto; min-width: 0; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
@container (max-width: 300px) { .lc-brick-kind { display: none; } }
@container (max-width: 250px) { .lc-brick-id, .lc-brick-pipe .lc-pipe-name { display: none; } }
@container (max-width: 190px) { .lc-brick > button[data-up], .lc-brick > button[data-dn] { display: none; } }
.lc-brick-handle { cursor: grab; touch-action: none; padding: 0 4px; font-size: 1.1em; opacity: .7; background: none; border: 0; color: inherit; }
.lc-brick-label { flex: 1; min-width: 0; padding-left: 2px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.lc-brick-kind { font-size: .8em; opacity: .8; }
.lc-brick button.lc-brick-btn { border: 0; background: rgba(255,255,255,.55); border-radius: 4px; cursor: pointer; font: inherit; padding: 1px 5px; color: #111; }
/* QUIET CHROME (Michel, sixth round: "the arrows and gears should not be displayed all the time,
   but only on hovering. And the gear can stay faint all the time"): ▲ ▼ / ◀ ▶ appear on hover or
   keyboard focus; the ⚙ stays faint, full when the brick is hovered or its inspector open; a
   screen without hover (a phone) shows them all */
.lc-brick > button[data-up], .lc-brick > button[data-dn] { opacity: 0; transition: opacity .15s ease; }
.lc-brick > button[data-gear] { opacity: .35; transition: opacity .15s ease; }
.lc-brick:hover > button[data-up], .lc-brick:hover > button[data-dn], .lc-brick:focus-within > button[data-up], .lc-brick:focus-within > button[data-dn],
.lc-brick:hover > button[data-gear], .lc-brick:focus-within > button[data-gear], .lc-brick > button[data-gear][aria-expanded="true"] { opacity: 1; }
@media (hover: none) { .lc-brick > button[data-up], .lc-brick > button[data-dn], .lc-brick > button[data-gear] { opacity: 1; } }
.lc-brick-pipe { font-size: .78em; padding: 0 5px; border-radius: 4px; background: rgba(255,255,255,.7); }
.lc-brick-pipe[data-broken] { background: #fde68a; color: #7c2d12; }
.lc-brick-pop { background: #fff; color: #111; border: 1px solid #d0d7de; border-radius: 8px;
  box-shadow: 0 6px 18px rgba(0,0,0,.18); padding: 8px 10px; display: flex; flex-direction: column; gap: 4px; min-width: 210px; }
.lc-brick-pop label { display: flex; gap: 6px; align-items: center; white-space: nowrap; }
.lc-brick-pop label[aria-disabled="true"] { opacity: .5; }
.lc-bricks-legend, .lc-bricks-palette { display: flex; flex-wrap: wrap; gap: 6px; margin: 8px 0 0; align-items: center; }
.lc-bricks-chip { display: inline-flex; align-items: center; gap: 4px; padding: 2px 8px; border-radius: 12px; border: 1px solid rgba(0,0,0,.2); color: #111; font-size: .85em; }
.lc-bricks-palette button { font: inherit; font-size: .85em; padding: 3px 9px; border-radius: 12px; border: 1px solid rgba(0,0,0,.25); cursor: pointer; color: #111; }
.lc-bricks-face { font: inherit; font-size: .85em; padding: 3px 10px; border-radius: 12px; border: 1px solid #2e7d32; background: #fff; color: #1b5e20; cursor: pointer; }
.lc-bricks-note { color: #57606a; font-size: .85em; margin: 6px 0 0; }
.lc-mdpad-bricks-left { margin: 0; }
/* the board INSIDE the source pane (Michel: "when the board is on the right side, the folding/
   unfolding doesn't work, nor the resizing handle"): the pane keeps its box, so the pad's
   drawer and split handle work as with the text */
.lc-mdpad-src[data-lc-bricks="replace"] > :not(.lc-bricks-board):not(.lc-bricks-faces) { display: none !important; }
.lc-mdpad-src[data-lc-bricks] { display: flex; flex-direction: column; }
.lc-mdpad-src[data-lc-bricks="both"] > .lc-bricks-board { flex: 0 0 auto; max-height: 55%; overflow: auto; border-bottom-left-radius: 0; border-bottom-right-radius: 0; }
.lc-mdpad-src[data-lc-bricks="replace"] > .lc-bricks-board { flex: 1 1 auto; overflow: auto; }
.lc-bricks-faces { display: inline-flex; gap: 0; border: 1px solid #2e7d32; border-radius: 12px; overflow: hidden; }
.lc-bricks-faces button { font: inherit; font-size: .8em; padding: 3px 9px; border: 0; background: #fff; color: #1b5e20; cursor: pointer; }
.lc-bricks-faces button[aria-pressed="true"] { background: #2e7d32; color: #fff; }
/* studs on every brick, the plate's own pitch (Michel: "it would be great for the blocks to have studs too") */
.lc-brick::after { content: ""; position: absolute; left: 4px; right: 4px; top: 2px; height: 6px; pointer-events: none;
  /* STUDS on the face, one per pitch (Michel: "I see no studs on blocks") */
  background-image: radial-gradient(circle at 50% 45%, rgba(255,255,255,.65) 0 1.2px, rgba(0,0,0,.18) 1.6px 2.6px, transparent 3px);
  background-size: var(--p) 6px; background-repeat: repeat-x; }
.lc-brick-gate { font-size: .78em; padding: 0 6px; border-radius: 10px; background: #fde68a; color: #7c2d12; border: 1px solid #d97706; white-space: nowrap; }
.lc-brick-id { font-size: .78em; padding: 0 6px; border-radius: 10px; background: rgba(255,255,255,.75); color: #1f2937; border: 1px solid rgba(0,0,0,.15); }
.lc-bricks-board { position: relative; }
.lc-bricks-pipes { position: absolute; inset: 0; pointer-events: none; overflow: visible; }
.lc-bricks-pipes path { fill: none; stroke-linejoin: round; }
/* A PIPE, VINTAGE (Michel, fifth round: "dataflow in pipes should be more oily, brown … you know
   vintage"): a dark leather rim, a brown oiled tube with a worn sheen along it, amber drops of oil
   flowing source → consumer */
.lc-bricks-pipes path.lc-pipe-rim { stroke: #2b1a0e; stroke-width: 11; opacity: .9; }
.lc-bricks-pipes path.lc-pipe-body { stroke: #6b4226; stroke-width: 7; }
.lc-bricks-pipes path.lc-pipe-sheen { stroke: rgba(255,214,160,.28); stroke-width: 1.6; }
.lc-bricks-pipes path.lc-pipe-dots { stroke: #d9a441; stroke-width: 3.8; stroke-linecap: round; stroke-dasharray: 0 13; opacity: .95; animation: lc-bricks-flow 1.1s linear infinite; }
.lc-bricks-pipes g[data-on] .lc-pipe-body { stroke: #84532f; }
.lc-bricks-pipes g[data-on] .lc-pipe-dots { stroke: #f0bd55; }
.lc-bricks-pipes g[data-on] .lc-pipe-dots { animation-duration: .5s; }
.lc-bricks-pipes g[data-broken] .lc-pipe-body { stroke: #f59e0b; }
.lc-bricks-pipes g[data-broken] .lc-pipe-dots { stroke: #fff7e0; }
@keyframes lc-bricks-flow { to { stroke-dashoffset: -26; } }
@media (prefers-reduced-motion: reduce) { .lc-bricks-pipes path.lc-pipe-dots { animation: none; } }
.lc-bricks-split { height: 8px; cursor: ns-resize; background: #c8e6c9; border-top: 1px solid #43a047; touch-action: none; flex: 0 0 auto; }
.lc-bricks-split:hover { background: #81c784; }
.lc-bricks-top { display: flex; justify-content: flex-start; margin: calc(-2 * var(--p)) 0 0; height: calc(2 * var(--p)); }
.lc-bricks-top button, .lc-brick-pop .lc-insp-row button { font: inherit; font-size: .8em; border: 1px solid #2e7d32; background: #fff; color: #1b5e20; border-radius: 10px; padding: 1px 8px; cursor: pointer; }
.lc-brick-pop { position: fixed; z-index: 10050; }
.lc-insp-row { display: flex; gap: 6px; align-items: center; flex-wrap: wrap; }
.lc-insp-more { border-top: 1px solid #e5e7eb; margin-top: 4px; padding-top: 6px; display: grid; grid-template-columns: auto 1fr; gap: 4px 8px; max-height: 40vh; overflow: auto; }
.lc-insp-more input[type=text] { font: inherit; font-size: .85em; min-width: 0; }
.lc-insp-warn { background: #fef3c7; color: #7c2d12; border-radius: 6px; padding: 4px 6px; font-size: .85em; }
.lc-insp-pin[aria-pressed="true"] { background: #2e7d32 !important; color: #fff !important; }
/* A PIPE BY HAND (round 4a: "pipes by dragging knob to knob, only with Shift so drag and drop
   stays as it is"): Shift held, the bricks take a crosshair; the wire being drawn is a dashed
   brown line, the brick under the pointer rings in amber */
.lc-bricks-board.lc-shift .lc-brick { cursor: crosshair; }
.lc-bricks-pipes path.lc-pipe-wire { stroke: #6b4226; stroke-width: 4; stroke-dasharray: 6 5; stroke-linecap: round; }
/* a brick Doc just acted on flashes once, so the eye follows the story */
.lc-brick.lc-brick-acted { animation: lc-brick-acted 0.9s ease-out; }
@keyframes lc-brick-acted { 0% { box-shadow: 0 0 0 0 rgba(217,164,65,.9); transform: translateY(-3px); } 100% { box-shadow: 0 0 0 10px rgba(217,164,65,0); transform: none; } }
@media (prefers-reduced-motion: reduce) { .lc-brick.lc-brick-acted { animation: none; outline: 3px solid #d9a441; } }
.lc-brick.lc-pipe-target { outline: 3px solid #d9a441; outline-offset: 2px; }
.lc-bricks-pipes path[data-broken] { stroke: #d97706; opacity: .9; }
.lc-brick-pop select { font: inherit; }
/* both: the bricks over the text, the text's colours (the piano, laid over the whole pane) start below them */
.lc-mdpad-src[data-lc-bricks="both"] > .lc-mdpad-piano { top: var(--lc-bricks-top, 0px); }
</style>
<script>
(function () {
  if (window._lcBricksReady) return; window._lcBricksReady = true;
  /* THE LEGEND — a component's class → its brick colour (Michel: red chart,
     blue map, yellow form, white text, black proof; green is the page) */
  var LEGEND = [
    { kind: "chart",    color: "#ef5350", label: "chart",  match: /\.chart\b/ },
    { kind: "map",      color: "#42a5f5", label: "map",    match: /\.map\b/ },
    { kind: "form",     color: "#ffee58", label: "form",   match: /\.form\b/ },
    { kind: "datagrid", color: "#ffa726", label: "grid",   match: /\.(datagrid|datagrid_file)\b/ },
    { kind: "dataset",  color: "#bdbdbd", label: "data",   match: /\.dataset\b/ },
    { kind: "feature",  color: "#37474f", label: "proof",  match: /\.feature\b/, ink: "#fff" },
    { kind: "other",    color: "#ab47bc", label: "part",   match: /\{:[^}]*\.[a-z_]+/, ink: "#fff" },
    { kind: "heading",  color: "#ffffff", label: "title",  match: null },
    { kind: "text",     color: "#fafafa", label: "text",   match: null }
  ];
  /* the islands' own icons (component-model.json): the ones the x-ray and the
     editor's gutter show — never a second set (Michel: "should use icons from the islands") */
  var ICONS = {}, iconsAsked = false;
  function classOf(deco) { var m = deco.match(/\.([A-Za-z_][\w-]*)/); return m ? m[1].toLowerCase() : ""; }
  function iconOf(b) {
    var c = classOf(b.deco);
    if (c && ICONS[c]) return ICONS[c];
    return /^\s*#{1,6}\s/.test(b.head) ? "🔤" : (/^\s*[-*+]\s/.test(b.head) ? "☰" : "¶");
  }
  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function kindOf(b) {
    for (var i = 0; i < LEGEND.length; i++) if (LEGEND[i].match && LEGEND[i].match.test(b.deco)) return LEGEND[i];
    return /^\s*#{1,6}\s/.test(b.head) ? LEGEND[7] : LEGEND[8];
  }
  function layoutOf(deco) {
    var m = deco.match(/\blayout="?([\w-]+)/);
    return m ? m[1].toLowerCase() : (/\bbeside=("?true"?)/.test(deco) ? "beside" : "");
  }
  function idOf(deco) { var m = deco.match(/(?:^|\s|\{:)#([A-Za-z_][\w-]*)/); return m ? m[1] : ""; }
  function sourceOf(deco) { var m = deco.match(/\bsource="?([\w.-]+)/); return m ? m[1] : ""; }
  function attrOf(deco, n) { var m = deco.match(new RegExp("(?:\\s|\\{:)" + n + "=\"?([\\w.:-]+)")); return m ? m[1] : ""; }
  /* A PIPE IS A LINK THE PART DECLARES (Michel, sixth round: "a pipe from a grid to a form should
     use master not source … the pipe should ask the form which knobs are compatible with the pipe's
     start"): the component model's assoc — Form: master → a grid, source → a dataset; Chart and Grid
     the same; Map: source → a dataset, bind → a form. A text or a title takes a dataset too (its cells
     read it as self.source). Until the model is read, every part takes source from a dataset. */
  var LINKS = null, BRICK_CLASSES = ["dataset", "datagrid", "form", "chart", "map"];
  var TEXT_LINKS = [{ n: "source", target: "dataset", hint: "the dataset its cells read as self.source" }];
  function linksOfClass(cls) {
    if (!cls) return TEXT_LINKS;
    if (!LINKS) return cls === "dataset" ? [] : [{ n: "source", target: "dataset", hint: "the rows it reads" }];
    return LINKS[cls] || [];
  }
  function bClass(b) { var c = classOf(b.deco); return c === "datagrid_file" ? "datagrid" : c; }
  /* what a brick is, as a link's target: its class ("" for a text, which nothing points to) */
  function linksOf(b) { return linksOfClass(bClass(b)).map(function (l) { return { n: l.n, target: l.target, hint: l.hint || "", value: attrOf(b.deco, l.n) }; }); }
  /* GATE 2 on the board: a brick's source (its own, else its master grid's) and that source's columns —
     a class's fields, else the rows' keys; null while its data is not in */
  function srcOfBrick(list, b) {
    var s0 = attrOf(b.deco, "source"); if (s0) return s0;
    var m = attrOf(b.deco, "master"); if (!m) return "";
    var g = list.filter(function (x) { return idOf(x.deco) === m; })[0];
    return g ? attrOf(g.deco, "source") : "";
  }
  function colsOfSource(src) {
    if (!src) return null;
    var m = (window.lcModels || {})[src]; if (m && m.fields) return Object.keys(m.fields).concat(["id"]);
    var arr = (window.lcDatasets || {})[src]; if (!Array.isArray(arr) || !arr.length) return null;
    var out = []; arr.slice(0, 50).forEach(function (r) { if (r && typeof r === "object") Object.keys(r).forEach(function (k) { if (out.indexOf(k) < 0) out.push(k); }); });
    return out;
  }
  function colKnobs(cls) { return ((MODEL && MODEL[cls]) || []).filter(function (a) { return a.of; }); }
  /* the literal column names a brick names that its source lacks (an "= …" expression is judged by the page, when drawn) */
  function badCols(list, b) {
    var cls = bClass(b), cols = colsOfSource(srcOfBrick(list, b)); if (!cls || !cols) return [];
    var have = {}; cols.forEach(function (c) { have[c.toLowerCase()] = 1; });
    var comp = ((b.deco.match(/\bcompute="([^"]*)"/) || [])[1] || "").split(/[;\n]/).map(function (x) { return x.split("=")[0].trim().toLowerCase(); });
    comp.forEach(function (c) { if (c) have[c] = 1; });
    var bad = [];
    colKnobs(cls).forEach(function (a) {
      var v = (b.deco.match(new RegExp("(?:\\s|\\{:)" + a.attr + "=\"([^\"]*)\"")) || [])[1];
      if (!v || v.trim().charAt(0) === "=") return;
      v.split(/[,;]/).map(function (x) { return x.replace(/:.*$/, "").trim().replace(/^-\s*/, ""); }).filter(Boolean).forEach(function (n) { if (!have[n.toLowerCase()] && !(window.lcColumnThrough && window.lcColumnThrough(srcOfBrick(list, b), n))) bad.push(a.attr + "=" + n); });
    });
    return bad;
  }
  /* a pipe into a chart whose x or y are missing or name no column of its new source: the first text
     column along the bottom, the first number drawn (gate 2's bonus) */
  function autoXY(api, i) {
    var list = api.list(), b = list[i]; if (bClass(b) !== "chart") return;
    var src = srcOfBrick(list, b), arr = (window.lcDatasets || {})[src]; if (!Array.isArray(arr) || !arr.length) return;
    var cols = colsOfSource(src) || [], num = function (c) { return arr.slice(0, 20).every(function (r) { return r[c] === "" || r[c] == null || !isNaN(parseFloat(r[c])); }); };
    var x = cols.filter(function (c) { return !num(c); })[0] || cols[0], y = cols.filter(function (c) { return num(c) && c !== x; })[0];
    var fits = function (v) { return v && v.charAt(0) !== "=" && cols.indexOf(v) >= 0; };   /* an expression is the author's: kept */
    var cx = attrOf(b.deco, "x"), cy = attrOf(b.deco, "y");
    if (x && !fits(cx) && !(cx && cx.charAt(0) === "=")) api.attr(i, "x", x);
    if (y && !fits(cy) && !(cy && cy.charAt(0) === "=")) api.attr(i, "y", y);
  }
  /* the knobs of `to` that can point at `from` */
  function compat(from, to) { var c = bClass(from); return c ? linksOf(to).filter(function (l) { return l.target === c; }) : []; }
  function labelOf(b) {
    var t = b.head.trim();
    var named = (b.deco.match(/\btitle="([^"]+)"/) || [])[1];
    if (named) return named;
    /* a part written as a link line, [Dogs](#): its words, never the brackets */
    var link = t.match(/^\[([^\]]*)\]\([^)]*\)\s*$/);
    if (link) return link[1] || "…";
    if (/^#{1,6}\s/.test(t)) return t.replace(/^#+\s*/, "");
    if (/^(`{3,}|~{3,})/.test(t)) {
      var title = (b.deco.match(/\btitle="([^"]+)"/) || [])[1];
      if (title) return title;
      /* no name: its first line of data says what it holds (a csv header, a first key) */
      var first = (b.text.split("\n")[1] || "").trim().replace(/^-\s*/, "").replace(/:.*$/, "").replace(/,/g, ", ");
      return first || t.replace(/^[`~]+/, "") || "fence";
    }
    return t.replace(/[*_`>#-]+/g, " ").trim() || "…";
  }
  /* a brick and the ones beside or behind it, read in the text's order */
  function groupsOf(list) {
    var gs = [];
    list.forEach(function (b, i) {
      var lay = layoutOf(b.deco);
      if (i > 0 && (lay === "beside" || lay === "behind") && gs.length) gs[gs.length - 1].to = i;
      else gs.push({ from: i, to: i });
    });
    return gs;
  }
  /* TWO NEIGHBOURS OF ONE ROW TRADE PLACES. A member keeps its own layout as it moves (round one:
     "the order chooses"); only when it takes the LEAD's place do the two exchange layouts, so the
     group stays one group (sixth round, from Doc's "the chart goes first in its row") */
  function swapInGroup(api, i, lead) {   /* i and i + 1; lead: i is the group's first */
    var list = api.list(); if (!list[i] || !list[i + 1]) return false;
    var la = layoutOf(list[i].deco), lb = layoutOf(list[i + 1].deco);
    if (!api.swap(i, i, i + 1, i + 1)) return false;
    if (lead && la !== lb) { api.layout(i, la); api.layout(i + 1, lb); }
    return true;
  }
  var TYPES = [["chart", "📈 chart"], ["map", "🗺️ map"], ["form", "☷ form"], ["datagrid", "▦ grid"], ["dataset", "🛢️ data"]];
  /* the islands' knobs, from the one component model (the x-ray's own) */
  var MODEL = null, modelAsked = false;
  function loadModel() {
    if (modelAsked) return; modelAsked = true;
    fetch("{{ "/assets/component-model.json" | relative_url }}").then(function (r) { return r.json(); }).then(function (d) {
      var m = (d && d.model) || {}, out = {};
      Object.keys(m).forEach(function (name) {
        var seen = {}, attrs = [];
        (function walk(n) { var c = m[n]; if (!c) return; (c.attrs || []).forEach(function (a) { if (a.data && a.attr && !seen[a.attr] && a.attr !== "layout" && a.attr !== "beside" && a.attr !== "source" && a.attr !== "master" && a.attr !== "bind") { seen[a.attr] = 1; attrs.push(a); } }); (c.bases || []).forEach(walk); })(name);
        out[name.toLowerCase()] = attrs;
      });
      MODEL = out;
      var links = {};
      BRICK_CLASSES.forEach(function (cls) {
        var key = Object.keys(m).filter(function (k) { return k.toLowerCase() === cls; })[0], seen = {}, ls = [];
        (function walk(n) { var c = m[n]; if (!c) return; (c.assoc || []).forEach(function (a) { var t = String(a.target || "").toLowerCase(); if (!a.list && !seen[a.n] && BRICK_CLASSES.indexOf(t) >= 0) { seen[a.n] = 1; ls.push({ n: a.n, target: t, hint: a.hint || "" }); } }); (c.bases || []).forEach(walk); })(key);
        links[cls] = ls;
      });
      LINKS = links;
      if (typeof window._lcBricksRedraw === "function") window._lcBricksRedraw();
    }).catch(function () { MODEL = {}; });
  }
  var PALETTE = [
    { label: "＋ title",  kind: 7, text: "## A new section" },
    { label: "＋ text",   kind: 8, text: "A sentence, in your own words." },
    { label: "＋ data",   kind: 4, text: "```csv\nName,Age\nMax,2\nBella,4\n```\n{: .dataset }" },
    { label: "＋ grid",   kind: 3, text: "```yaml\n- name: Max\n  age: 2\n- name: Bella\n  age: 4\n```\n{: .datagrid title=\"Rows\" }" },
    { label: "＋ chart",  kind: 0, text: "```csv\nName,Value\nA,3\nB,5\nC,2\n```\n{: .chart type=\"bar\" x=\"Name\" y=\"Value\" height=\"240\" title=\"Values\" }" },
    { label: "＋ map",    kind: 1, text: "```csv\nname,lat,lng\nUWM Lubar Hall,43.0766,-87.8815\n```\n{: .map zoom=\"14\" height=\"280\" }" },   /* one place, the map centred on it (Michel, 2026-11-30: "centered around the location") */
    { label: "＋ form",   kind: 2, text: "```yaml\nname: Camille\nrole: buyer\n```\n{: .form }" }
  ];

  function board(host, sec, tries) {
    var api = host._lcBricks;
    /* a tool ticked from memory opens while the pad is still being built */
    if (!api) {
      if ((tries || 0) < 40) { sec.innerHTML = "<p class='lc-bricks-note'>⏳ the pad is getting ready…</p>"; setTimeout(function () { board(host, sec, (tries || 0) + 1); }, 100); }
      else sec.innerHTML = "<p class='lc-bricks-note'>This pad cannot show bricks.</p>";
      return;
    }
    /* ONE BOARD PER PAD (Michel: "when I refresh 'recalculate the open ones' it creates a new
       block"): drawn again, the old one goes first */
    if (host._lcBricksTeardown) host._lcBricksTeardown();
    var srcPane = host.querySelector(".lc-mdpad-src");
    var root = document.createElement("div"); root.className = "lc-bricks";
    var brd = document.createElement("div"); brd.className = "lc-bricks-board"; brd.setAttribute("role", "list"); brd.setAttribute("aria-label", "The page's blocks, as bricks");
    var legend = document.createElement("div"); legend.className = "lc-bricks-legend";
    legend.innerHTML = "<b>Legend</b>" + LEGEND.map(function (k) {
      return "<span class='lc-bricks-chip' style='background:" + k.color + ";color:" + (k.ink || "#111") + "'>" + esc(k.label) + "</span>"; }).join("") +
      "<span class='lc-bricks-chip' style='background:#43a047;color:#fff'>the page</span>";
    var pal = document.createElement("div"); pal.className = "lc-bricks-palette";
    pal.innerHTML = "<b>Add</b>";
    PALETTE.forEach(function (p) {
      var b = document.createElement("button"); b.type = "button"; b.textContent = p.label;
      b.style.background = LEGEND[p.kind].color; if (LEGEND[p.kind].ink) b.style.color = LEGEND[p.kind].ink;
      b.addEventListener("click", function () { api.add(p.text); draw(); });
      pal.appendChild(b);
    });
    var note = document.createElement("p"); note.className = "lc-bricks-note";
    var NOTE = "Drag a group by ⠿ (or ▲ ▼); inside a group, ◀ ▶ change a brick's place. ⚙ sets beside, behind, fed by. Shift-drag from a data brick to a part: a pipe. Hover a brick: its part lights up in the preview.";
    note.textContent = NOTE; note.setAttribute("aria-live", "polite");
    var sayT = null;
    function say(msg, ok) { note.textContent = (ok ? "🔗 " : "⚠ ") + msg; note.setAttribute("data-said", "1"); clearTimeout(sayT); sayT = setTimeout(function () { note.textContent = NOTE; note.removeAttribute("data-said"); }, 5000); }
    /* WHERE THE BOARD STANDS (Michel: "i like the board below too … an option to have both
       right and below layouts"; "3 panels (preview, blocks and md) … as a progression"):
       ✏️ the text alone · 🧱 the bricks in its place · 🧱+✏️ both, bricks over the text ·
       ⬇ the bricks below the pad */
    var FACES = [["text", "✏️ Text"], ["replace", "🧱 Bricks"], ["both", "🧱 + ✏️"], ["below", "⬇ Below"]];
    var faces = document.createElement("div"); faces.className = "lc-bricks-faces"; faces.setAttribute("role", "group"); faces.setAttribute("aria-label", "Where the bricks stand");
    FACES.forEach(function (f) {
      var b = document.createElement("button"); b.type = "button"; b.textContent = f[1]; b.setAttribute("data-face", f[0]);
      b.addEventListener("click", function () { setFace(f[0]); draw(); });
      faces.appendChild(b);
    });
    root.appendChild(faces);
    sec.innerHTML = ""; sec.appendChild(root);
    var face = "replace", want = "replace";
    try { want = localStorage.getItem("lc_bricks_face") || "replace"; } catch (e) {}
    function setFace(f, keep) {
      face = f; if (!keep) { want = f; try { localStorage.setItem("lc_bricks_face", f); } catch (e) {} }
      var inPane = (f === "replace" || f === "both") && srcPane;
      if (srcPane) { if (inPane) srcPane.setAttribute("data-lc-bricks", f); else srcPane.removeAttribute("data-lc-bricks"); }
      if (inPane) srcPane.insertBefore(brd, srcPane.firstChild);
      else if (f === "below") root.insertBefore(brd, faces.nextSibling);
      else if (brd.parentNode) brd.parentNode.removeChild(brd);
      if (f === "both" && srcPane) srcPane.insertBefore(split, brd.nextSibling);
      else if (split.parentNode) split.parentNode.removeChild(split);
      root.appendChild(legend); root.appendChild(pal); root.appendChild(note);
      [].forEach.call(faces.children, function (b) { b.setAttribute("aria-pressed", b.getAttribute("data-face") === f ? "true" : "false"); });
      host.setAttribute("data-lc-bricks", f === "replace" ? "left" : f);
    }

    var popOpen = -1, hoverI = -1;
    /* BOTH: a splitter between the bricks and the text (Michel: "if text and board are both
       present on the right, we need a splitter") */
    var split = document.createElement("div"); split.className = "lc-bricks-split"; split.setAttribute("role", "separator"); split.setAttribute("aria-orientation", "horizontal");
    split.title = "Drag to share the height between the bricks and the text";
    split.addEventListener("pointerdown", function (e) {
      e.preventDefault(); var y0 = e.clientY, h0 = brd.offsetHeight; split.setPointerCapture(e.pointerId);
      function mv(e2) { var h = Math.max(60, h0 + e2.clientY - y0); brd.style.height = h + "px"; brd.style.maxHeight = "none"; srcPane.style.setProperty("--lc-bricks-top", (h + split.offsetHeight) + "px"); }
      function up() { split.removeEventListener("pointermove", mv); split.removeEventListener("pointerup", up); }
      split.addEventListener("pointermove", mv); split.addEventListener("pointerup", up);
    });
    function treeOf(list, g) {
      var items = [];
      for (var i = g.from; i <= g.to; i++) {
        var lay = layoutOf(list[i].deco), leaf = { leaf: i };
        if ((lay === "beside" || lay === "behind") && items.length) {
          var last = items.pop(), kind = lay === "beside" ? "row" : "stack";
          if (last[kind]) last[kind].push(leaf); else { var n = {}; n[kind] = [last, leaf]; last = n; }
          items.push(last);
        } else items.push(leaf);
      }
      return items[0];
    }
    /* THE ENGINE'S OWN FOLD (code_chrome.md, layout=): beside joins or extends a row, behind
       stacks with — or extends — what stands before it; the board draws that tree */
    function draw() {
      if (!iconsAsked && window.lcComponentIcons) { iconsAsked = true; window.lcComponentIcons().then(function (m) { ICONS = m || {}; draw(); }); }
      var list = api.list(), gs = groupsOf(list), ids = list.map(function (b) { return idOf(b.deco); });
      drawnSig = list.map(function (b) { return b.head + "\u0001" + b.deco; }).join("\u0002");
      brd.innerHTML = "";
      /* ＋ ON TOP (Michel: "a '+' on top of the board to add a new one on top") */
      var top = document.createElement("div"); top.className = "lc-bricks-top";
      var plus = document.createElement("button"); plus.type = "button"; plus.textContent = "＋"; plus.title = "Add one on top"; plus.setAttribute("aria-label", "Add one on top");
      plus.addEventListener("click", function (e) { e.stopPropagation(); menu(plus, 0); });
      top.appendChild(plus); brd.appendChild(top);
      gs.forEach(function (g, gi) {
        var row = document.createElement("div"); row.className = "lc-bricks-group"; row.setAttribute("role", "listitem");
        row.setAttribute("data-from", g.from); row.setAttribute("data-to", g.to);
        (function put(node, into) {
          if (node.leaf != null) { into.appendChild(brick(list, ids, node.leaf, node.leaf === g.from, gi, gs)); return; }
          var box = document.createElement("div");
          box.className = node.row ? "lc-bricks-row" : "lc-bricks-slot";
          (node.row || node.stack).forEach(function (kid, k) {
            var cell = document.createElement("div"); cell.className = "lc-bricks-cell";
            if (node.stack && k > 0) cell.setAttribute("data-behind", "1");
            box.appendChild(cell); put(kid, cell);
          });
          into.appendChild(box);
        })(treeOf(list, g), row);
        brd.appendChild(row);
      });
      if (!gs.length) brd.insertAdjacentHTML("beforeend", "<p class='lc-bricks-note'>An empty page — ＋ on top adds the first brick.</p>");
      pipes(list, ids);
      /* the open inspector follows the board — but never while one of its fields is being typed in */
      var openP = [].filter.call(document.querySelectorAll(".lc-brick-pop[data-lc-bricks-pop]"), function (p) { return p._lcHost === host; })[0];
      var typing = openP && openP.contains(document.activeElement) && /INPUT|SELECT/.test(document.activeElement.tagName) && document.activeElement.type === "text";
      /* THE PIN THAT STAYED (Michel, fifth round: "remains pinned even after unpinning it. why?"):
         unpinned, a tick closed the inspector in the board's memory, but the redraw never took the
         old one off the page — a closed inspector is now always removed */
      if (popOpen < 0 && openP && openP.hasAttribute("data-insp")) openP.remove();
      if (popOpen >= 0 && !typing) { var pel = brd.querySelector(".lc-brick[data-i='" + popOpen + "']"); if (pel) pop(pel, list, ids, popOpen); else popOpen = -1; }
      if (srcPane && face === "both") srcPane.style.setProperty("--lc-bricks-top", (brd.offsetHeight + split.offsetHeight) + "px");
    }
    /* PIPES, DRAWN (Michel: "should at least show the pipe (either always or just when we hover)"):
       a faint dashed line from the source brick to the brick it feeds, always; bold when either
       end is hovered; amber when the source comes after */
    function pipes(list, ids) {
      var old = brd.querySelector(".lc-bricks-pipes"); if (old) old.remove();
      var links = [], lanes = [];
      list.forEach(function (b, i) { linksOf(b).forEach(function (l) { if (l.value && ids.indexOf(l.value) >= 0) links.push([ids.indexOf(l.value), i, l.n]); }); });
      if (!links.length) return;
      var ns = "http://www.w3.org/2000/svg", svg = document.createElementNS(ns, "svg"); svg.setAttribute("class", "lc-bricks-pipes");
      var B = brd.getBoundingClientRect(), sx = brd.scrollLeft, sy = brd.scrollTop;
      /* STRAIGHT PIPES IN THE GUTTER (Michel: "keep on the left gutter space room for vertical
         pipes (not curved, but straight)"): each source has its lane; out of the source's left
         edge, along the lane, into the consumer's left edge */
      links.forEach(function (l) {
        var a = brd.querySelector(".lc-brick[data-i='" + l[0] + "']"), z = brd.querySelector(".lc-brick[data-i='" + l[1] + "']");
        if (!a || !z) return;
        var lane = lanes.indexOf(l[0]); if (lane < 0) { lanes.push(l[0]); lane = lanes.length - 1; }
        var ra = a.getBoundingClientRect(), rz = z.getBoundingClientRect();
        var gx = 10 + (lane % 3) * 12;
        var y1 = ra.top - B.top + sy + ra.height / 2, y2 = rz.top - B.top + sy + rz.height / 2;
        var x1 = ra.left - B.left + sx, x2 = rz.left - B.left + sx;
        var d = "M" + x1 + "," + y1 + " H" + gx + " V" + y2 + " H" + x2;
        /* a consumer that is not first in its row: the pipe runs in the gap above the row and drops
           into its top, never across its neighbour (seen on Michel's fifth-round snapshot) */
        var row = z.closest(".lc-bricks-group"), lead = row && row.querySelector(".lc-brick");
        if (lead && lead !== z && rz.left - lead.getBoundingClientRect().left > 4) {
          var yGap = rz.top - B.top + sy - 6, xIn = x2 + 18;
          d = "M" + x1 + "," + y1 + " H" + gx + " V" + yGap + " H" + xIn + " V" + (yGap + 6);
        }
        var g = document.createElementNS(ns, "g");
        ["lc-pipe-rim", "lc-pipe-body", "lc-pipe-sheen", "lc-pipe-dots"].forEach(function (c) {
          var p = document.createElementNS(ns, "path"); p.setAttribute("d", d); p.setAttribute("class", c);
          p.setAttribute("data-from", l[0]); p.setAttribute("data-to", l[1]); g.appendChild(p);
        });
        if (l[0] > l[1]) g.setAttribute("data-broken", "1");
        if (hoverI === l[0] || hoverI === l[1]) g.setAttribute("data-on", "1");
        g.setAttribute("data-from", l[0]); g.setAttribute("data-to", l[1]); g.setAttribute("data-knob", l[2]);
        svg.appendChild(g);
      });
      svg.style.height = brd.scrollHeight + "px";
      brd.appendChild(svg);
    }
    function brick(list, ids, i, first, gi, gs) {
      var b = list[i], k = kindOf(b), id = idOf(b.deco), lk = linksOf(b).filter(function (l) { return l.value; })[0], src = lk ? lk.value : "";
      var el = document.createElement("div"); el.className = "lc-brick";
      el.style.setProperty("--c", k.color); if (k.ink) el.style.color = k.ink;
      el.setAttribute("data-kind", k.kind); el.setAttribute("data-i", i);
      var html = "";
      if (first) html += "<button type='button' class='lc-brick-handle' aria-label='Move this group' title='Drag up or down'>⠿</button>";
      html += "<span class='lc-brick-icon' aria-hidden='true'>" + esc(iconOf(b)) + "</span><span class='lc-brick-label' title='" + esc(labelOf(b)) + "'>" + esc(labelOf(b)) + "</span>";
      /* an #id is a chip, without its '#' (Michel: "they should appear in the blocks as chips") */
      if (id) html += "<span class='lc-brick-id' title='its id'>" + esc(id) + "</span>";
      html += "<span class='lc-brick-kind'>" + esc(k.label) + "</span>";
      var bad = badCols(list, b);
      if (bad.length) html += "<span class='lc-brick-gate' title='" + esc("not a column of its source: " + bad.join(", ")) + "'>⚠ " + esc(bad[0].split("=")[1]) + (bad.length > 1 ? " +" + (bad.length - 1) : "") + "</span>";
      if (src) {
        var at = ids.indexOf(src), broken = at < 0 || at > i;
        html += "<span class='lc-brick-pipe' title='" + (broken ? (at < 0 ? "no block has this id" : "its source comes after it — move it above") : lk.n + ": " + esc(src)) + "'" + (broken ? " data-broken='1'" : "") + ">⤷<span class='lc-pipe-name'> " + esc(src) + "</span></span>";
      }
      /* a group's first brick moves the group up or down; a member changes its place inside
         the group, earlier or later — ◀ ▶ (Michel: "I don't understand how the up/down arrow can
         work for a block that does not lead a group") */
      if (first) html += "<button type='button' class='lc-brick-btn' data-up aria-label='Move the group up'>▲</button><button type='button' class='lc-brick-btn' data-dn aria-label='Move the group down'>▼</button>";
      else html += "<button type='button' class='lc-brick-btn' data-up aria-label='Earlier in its group'>◀</button><button type='button' class='lc-brick-btn' data-dn aria-label='Later in its group'>▶</button>";
      html += "<button type='button' class='lc-brick-btn' data-gear aria-label='Options' aria-expanded='false'>⚙</button>";
      el.innerHTML = html;
      if (first) {
        el.querySelector("[data-up]").addEventListener("click", function () { move(gi, -1); });
        el.querySelector("[data-dn]").addEventListener("click", function () { move(gi, 1); });
        dragOn(el.querySelector(".lc-brick-handle"), gi);
      } else {
        var g = gs[gi];
        el.querySelector("[data-up]").addEventListener("click", function () { if (i - 1 >= g.from) { swapInGroup(api, i - 1, i - 1 === g.from); popOpen = -1; draw(); } });
        el.querySelector("[data-dn]").addEventListener("click", function () { if (i + 1 <= g.to) { swapInGroup(api, i, false); popOpen = -1; draw(); } });
      }
      el.addEventListener("pointerdown", function (e) { if (e.shiftKey && !(e.target.closest("button") && !e.target.closest(".lc-brick-handle"))) wire(i, e); });
      el.addEventListener("mouseenter", function () { hoverI = i; if (api.peek) api.peek(i); lightPipes(); });
      el.addEventListener("mouseleave", function () { if (hoverI === i) { hoverI = -1; if (api.peek) api.peek(-1); lightPipes(); } });
      el.querySelector("[data-gear]").addEventListener("click", function (e) { e.stopPropagation(); popOpen = popOpen === i ? -1 : i; pop(el, list, ids, i); });
      return el;
    }
    /* SHIFT-DRAG, ONE BRICK TO ANOTHER: a pipe. The data brick is the source whichever end the
       drag starts from; the other one gets source="<its id>", as the inspector's "fed by" writes */
    function wire(i0, e) {
      e.preventDefault(); e.stopPropagation();
      var a = brd.querySelector(".lc-brick[data-i='" + i0 + "']"); if (!a) return;
      var ns = "http://www.w3.org/2000/svg", svg = document.createElementNS(ns, "svg"); svg.setAttribute("class", "lc-bricks-pipes");
      svg.style.height = brd.scrollHeight + "px";
      var path = document.createElementNS(ns, "path"); path.setAttribute("class", "lc-pipe-wire"); svg.appendChild(path); brd.appendChild(svg);
      var ra = a.getBoundingClientRect(), x0 = ra.left + ra.width / 2, y0 = ra.top + ra.height / 2, hit = -1;
      function local(x, y) { var B = brd.getBoundingClientRect(); return (x - B.left + brd.scrollLeft) + "," + (y - B.top + brd.scrollTop); }
      function mv(e2) {
        path.setAttribute("d", "M" + local(x0, y0) + " L" + local(e2.clientX, e2.clientY));
        var t = document.elementFromPoint(e2.clientX, e2.clientY), z = t && t.closest ? t.closest(".lc-brick") : null;
        hit = z && brd.contains(z) && +z.getAttribute("data-i") !== i0 ? +z.getAttribute("data-i") : -1;
        [].forEach.call(brd.querySelectorAll(".lc-pipe-target"), function (x) { if (x !== z) x.classList.remove("lc-pipe-target"); });
        if (hit >= 0) z.classList.add("lc-pipe-target");
      }
      function up() {
        document.removeEventListener("pointermove", mv); document.removeEventListener("pointerup", up);
        svg.remove(); [].forEach.call(brd.querySelectorAll(".lc-pipe-target"), function (x) { x.classList.remove("lc-pipe-target"); });
        if (hit >= 0) link(i0, hit);
      }
      mv(e);
      document.addEventListener("pointermove", mv); document.addEventListener("pointerup", up);
    }
    /* the receiving part says which of its knobs takes what the drag started from; one → it is
       set; several → the first, and its inspector opens so the hand can change it; none either way
       round → the board says so. A start without an id gets one. */
    function link(a, z) {
      var list = api.list(), ks = compat(list[a], list[z]), src = a, to = z;
      if (!ks.length) { ks = compat(list[z], list[a]); src = z; to = a; }
      if (!ks.length) { say("A " + kindOf(list[z]).label + " takes no pipe from a " + kindOf(list[a]).label + " (nor the other way)."); return; }
      var sid = ensureId(src); list = api.list();
      if (attrOf(list[to].deco, ks[0].n) !== sid) api.attr(to, ks[0].n, sid);
      autoXY(api, to);
      popOpen = ks.length > 1 ? to : -1; draw();
      if (ks.length > 1) say("Piped through " + ks[0].n + " — ⚙ offers " + ks.slice(1).map(function (k) { return k.n; }).join(", ") + " too.", true);
      else if (src > to) say("Piped through " + ks[0].n + " — but its start comes after it: move it above (the pipe is amber).");
      else say("Piped through " + ks[0].n + ".", true);
    }
    /* A BRICK GETS AN ID WHEN A PIPE NEEDS ONE: its words in snake_case, its kind added when the
       name is taken ("Dogs" → dogs_grid beside a dataset #dogs) */
    function ensureId(i) { return ensureIdOn(api, i); }
    function onShift(e) { if (e.key === "Shift") brd.classList.toggle("lc-shift", e.type === "keydown"); }
    document.addEventListener("keydown", onShift); document.addEventListener("keyup", onShift);
    function lightPipes() {
      [].forEach.call(brd.querySelectorAll(".lc-bricks-pipes g"), function (p) {
        var on = hoverI >= 0 && (+p.getAttribute("data-from") === hoverI || +p.getAttribute("data-to") === hoverI);
        if (on) p.setAttribute("data-on", "1"); else p.removeAttribute("data-on");
      });
    }
    /* THE INSPECTOR (Michel: "an inspector with all properties and available values … a pin to stay
       open (off by default)"; "unfold the second layer … when needed"): on <body>, so no pane ever
       cuts it; first layer = the type, the layout, the pipe, add and delete; "More ▾" = every knob
       of that island, from the component model the x-ray reads */
    var pinned = false, more = false, pendingType = null;
    /* UNDO ON THE BOARD (Michel: "cmd-Z does not work here"): the text behind the bricks keeps no
       browser history, so the board keeps its own — each edit snapshots the text first; ⌘Z / Ctrl+Z
       steps back, ⇧⌘Z / Ctrl+Y forward, while the board (or its inspector) was the last touched */
    var past = host._lcBricksPast || (host._lcBricksPast = []), future = host._lcBricksFuture || (host._lcBricksFuture = []), boardActive = false;   /* kept on the pad: a redrawn board keeps its history */
    function snap() { var v = host.querySelector("textarea.lc-mdpad-in").value; if (past[past.length - 1] !== v) past.push(v); if (past.length > 100) past.shift(); future.length = 0; }
    function restore(v) { if (host._lcApply) host._lcApply(v); popOpen = -1; draw(); }
    ["swap", "layout", "attr", "insert", "remove", "deco", "add"].forEach(function (k) {
      var raw = api[k]; if (!raw || raw._lcSnapped) return;
      api[k] = function () { if (k !== "remove") snap(); return raw.apply(this, arguments); };
      api[k]._lcSnapped = true;
    });
    function onUndo(e) {
      if (!boardActive || !(e.metaKey || e.ctrlKey)) return;
      var key = e.key.toLowerCase(), ta2 = host.querySelector("textarea.lc-mdpad-in");
      if (key === "z" && !e.shiftKey && past.length) { e.preventDefault(); future.push(ta2.value); restore(past.pop()); }
      else if ((key === "z" && e.shiftKey) || key === "y") { if (future.length) { e.preventDefault(); past.push(ta2.value); restore(future.pop()); } }
    }
    document.addEventListener("keydown", onUndo, true);
    function touch(e) { var inBoard = brd.contains(e.target) || !!(e.target.closest && e.target.closest(".lc-brick-pop[data-lc-bricks-pop]")); boardActive = inBoard || (boardActive && !(srcPane && srcPane.contains(e.target) && e.target.tagName === "TEXTAREA")); if (!inBoard && !(e.target.closest && e.target.closest(".lc-bricks"))) boardActive = false; }
    document.addEventListener("pointerdown", touch, true);
    function pop(el, list, ids, i) {
      Array.prototype.forEach.call(document.querySelectorAll(".lc-brick-pop[data-lc-bricks-pop]"), function (p) { if (p._lcHost === host) p.remove(); });
      if (popOpen !== i || !list[i]) return;
      var b = list[i], lay = layoutOf(b.deco), src = sourceOf(b.deco), k = kindOf(b), cls = classOf(b.deco);
      var p = document.createElement("div"); p.className = "lc-brick-pop"; p.setAttribute("data-lc-bricks-pop", "1"); p.setAttribute("data-insp", "1"); p._lcHost = host;
      p.setAttribute("role", "dialog"); p.setAttribute("aria-label", "This brick: " + labelOf(b));
      function row(name, label, on, dis, why) {
        return "<label" + (dis ? " aria-disabled='true' title='" + esc(why) + "'" : "") + "><input type='checkbox' data-" + name + (on ? " checked" : "") + (dis ? " disabled" : "") + "> " + label + "</label>";
      }
      /* CONNECTED (Michel, sixth round: "not sure we need fed by the previous anymore … for a grid,
         check connected"): one line per link the part declares, ☐ connected · to which brick — the
         bricks of the right kind on the page, nearest above first; one without an id gets one */
      var conn = linksOf(b).map(function (l) {
        var cands = [];
        list.forEach(function (x, n) { if (n !== i && bClass(x) === l.target) cands.push(n); });
        cands.sort(function (p, q) { var dp = p < i ? i - p : 1000 + p, dq = q < i ? i - q : 1000 + q; return dp - dq; });
        return { l: l, cands: cands };
      }).filter(function (c) { return c.cands.length || c.l.value; });
      var typed = TYPES.some(function (ty) { return ty[0] === cls; }) || !cls;
      var html = "<div class='lc-insp-row'><b>" + esc(iconOf(b)) + " " + esc(labelOf(b)) + "</b><span style='flex:1'></span>" +
        "<button type='button' class='lc-insp-pin' aria-pressed='" + pinned + "' title='Keep it open'>📌</button></div>";
      var types = cls ? TYPES : [["", kindOf(b).kind === "heading" ? "🔤 title" : "¶ text"]].concat(TYPES.filter(function (ty) { return ty[0] !== "dataset"; }));
      if (typed) html += "<label>type <select data-type>" + types.map(function (ty) { return "<option value='" + ty[0] + "'" + (ty[0] === cls ? " selected" : "") + ">" + esc(ty[1]) + "</option>"; }).join("") + "</select></label>";
      if (pendingType) html += "<div class='lc-insp-warn'>" + esc(pendingType.why) + " <button type='button' data-type-anyway>Change anyway</button></div>";
      html += row("beside", "beside the previous", lay === "beside", i === 0, "the first brick has nothing above") +
              row("behind", "behind the previous", lay === "behind", i === 0, "the first brick has nothing above") +
              conn.map(function (c) {
                var cur = c.l.value, opts = c.cands.map(function (n) { var x = list[n], d = idOf(x.deco); return "<option value='" + (d ? esc(d) : "@" + n) + "'" + (d && d === cur ? " selected" : "") + ">" + esc(d || labelOf(x)) + (d ? "" : " (gets an id)") + " · " + esc(kindOf(x).label) + "</option>"; }).join("");
                if (cur && !c.cands.some(function (n) { return idOf(list[n].deco) === cur; })) opts += "<option value='" + esc(cur) + "' selected>" + esc(cur) + " (not a brick here)</option>";
                return "<label class='lc-insp-link' title='" + esc(c.l.hint) + "'><input type='checkbox' data-linked='" + esc(c.l.n) + "'" + (cur ? " checked" : "") + "> 🔗 " + esc(c.l.n) + " <select data-link='" + esc(c.l.n) + "'>" + opts + "</select></label>";
              }).join("") +
              "<div class='lc-insp-row'><button type='button' data-add-below title='Add a part below — the ones that can connect to this one'>＋</button><button type='button' data-del>🗑 delete</button>" +
              (cls ? "<button type='button' data-more aria-expanded='" + more + "'>More ▾</button>" : "") + "</div>";
      p.innerHTML = html;
      if (more && cls) p.appendChild(knobs(i, b, cls));
      p.addEventListener("click", function (e) { e.stopPropagation(); });
      function done() { if (!pinned) popOpen = -1; draw(); }
      p.querySelector(".lc-insp-pin").addEventListener("click", function () { pinned = !pinned; this.setAttribute("aria-pressed", pinned); });
      p.querySelector("[data-beside]").addEventListener("change", function (e) { api.layout(i, e.target.checked ? "beside" : ""); done(); });
      p.querySelector("[data-behind]").addEventListener("change", function (e) { api.layout(i, e.target.checked ? "behind" : ""); done(); });
      function target(v) { return v.charAt(0) === "@" ? ensureId(+v.slice(1)) : v; }
      [].forEach.call(p.querySelectorAll("[data-linked]"), function (cb) {
        cb.addEventListener("change", function () { var n = cb.getAttribute("data-linked"), sel = p.querySelector("select[data-link='" + n + "']"); api.attr(i, n, cb.checked && sel && sel.value ? target(sel.value) : null); done(); });
      });
      [].forEach.call(p.querySelectorAll("select[data-link]"), function (sel) {
        sel.addEventListener("change", function () { api.attr(i, sel.getAttribute("data-link"), target(sel.value)); done(); });
      });
      /* DELETE ASKS (Michel: "delete should ask confirmation"): the first press arms it, the second deletes */
      p.querySelector("[data-del]").addEventListener("click", function () {
        if (!this.hasAttribute("data-armed")) { this.setAttribute("data-armed", "1"); this.textContent = "🗑 Sure? Press again"; var me = this; setTimeout(function () { if (me.isConnected) { me.removeAttribute("data-armed"); me.textContent = "🗑 delete"; } }, 4000); return; }
        snap(); api.remove(i); popOpen = -1; pendingType = null; draw();
      });
      p.querySelector("[data-add-below]").addEventListener("click", function () { menu(this, i + 1, i); });
      var mb = p.querySelector("[data-more]"); if (mb) mb.addEventListener("click", function () { more = !more; pop(el, api.list(), ids, i); });
      var ts = p.querySelector("[data-type]");
      if (ts) ts.addEventListener("change", function (e) { retype(i, b, cls, e.target.value, false); });
      var any = p.querySelector("[data-type-anyway]");
      if (any) any.addEventListener("click", function () { retype(i, b, cls, pendingType.to, true); });
      document.body.appendChild(p);
      /* placed by the gear, inside the window: below it, else above it */
      var g = el.querySelector("[data-gear]"), r = (g || el).getBoundingClientRect(), pr = p.getBoundingClientRect();
      var top = r.bottom + 4; if (top + pr.height > innerHeight - 8) top = Math.max(8, r.top - pr.height - 4);
      p.style.top = top + "px"; p.style.left = Math.max(8, Math.min(innerWidth - pr.width - 8, r.right - pr.width)) + "px";
      if (g) g.setAttribute("aria-expanded", "true");
    }
    /* the second layer: each knob of the island, its current value, its hint */
    function knobs(i, b, cls) {
      var box = document.createElement("div"); box.className = "lc-insp-more";
      var model = MODEL && MODEL[cls];
      if (!model) { box.textContent = "Reading the model…"; loadModel(); return box; }
      var cols = colsOfSource(srcOfBrick(api.list(), b));
      model.forEach(function (a) {
        var cur = (b.deco.match(new RegExp("\\b" + a.attr + "=\"([^\"]*)\"")) || [])[1];
        /* GATE 2: a column setting picks from the source's real columns; ƒ opens an expression */
        if (a.of && cols && !(cur && (cur.indexOf(",") >= 0 || cur.trim().charAt(0) === "="))) {
          var lab0 = document.createElement("label"); lab0.textContent = a.attr; lab0.title = a.hint || "";
          var sel = document.createElement("select"); sel.setAttribute("data-col", a.attr); sel.title = a.hint || "";
          sel.innerHTML = "<option value=''>—</option>" + cols.map(function (c) { return "<option" + (c === cur ? " selected" : "") + ">" + esc(c) + "</option>"; }).join("") +
            (cur && cols.indexOf(cur) < 0 ? "<option selected>" + esc(cur) + " ⚠ not a column</option>" : "") + "<option value='ƒ'>ƒ an expression…</option>";
          sel.addEventListener("change", function () {
            if (sel.value === "ƒ") { api.attr(i, a.attr, "= self.source.columns[0]"); draw(); return; }
            api.attr(i, a.attr, sel.value === "" ? null : sel.value.replace(/ ⚠ not a column$/, "")); draw();
          });
          box.appendChild(lab0); box.appendChild(sel); return;
        }
        var lab = document.createElement("label"); lab.textContent = a.attr; lab.title = a.hint || "";
        var inp = document.createElement("input");
        if (a.t === "bool") { inp.type = "checkbox"; inp.checked = cur === "true"; }
        else { inp.type = "text"; inp.value = cur == null ? "" : cur; inp.placeholder = a.d != null ? String(a.d) : ""; }
        inp.title = a.hint || "";
        inp.addEventListener("change", function () {
          var v = a.t === "bool" ? (inp.checked ? "true" : null) : (inp.value.trim() === "" ? null : inp.value.trim());
          api.attr(i, a.attr, v); draw();
        });
        box.appendChild(lab); box.appendChild(inp);
      });
      return box;
    }
    /* A TYPE MIGRATION (Michel: "changing the type of a brick … with or without lost data (with
       warnings if needed)"): the class changes, the data stays; a warning first when the new
       island will not read what the block holds */
    function retype(i, b, from, to, forced) {
      if (to === from) return;
      if (!from) {   /* a text or a title becomes a part: its words name it, its knobs stay (source="dogs") */
        var words = labelOf(b).replace(/\{=[^}]*\}/g, "").replace(/\s+/g, " ").replace(/[\s,.;:]+$/, "").trim() || to;
        if (!forced) { pendingType = { to: to, why: "The sentence becomes the " + to + "'s name: \u201c" + words.slice(0, 40) + "\u201d — its cells go." }; pop(brd.querySelector(".lc-brick[data-i='" + i + "']"), api.list(), api.list().map(function (x) { return idOf(x.deco); }), i); return; }
        pendingType = null;
        var deco = b.deco ? b.deco.replace(/^(\s*\{:)\s*/, "$1 ." + to + " ") : "{: ." + to + " }";
        snap(); api.remove(i); api.insert(i, "[" + words + "](#)\n" + deco);
        draw(); return;
      }
      var fence = (b.head.match(/^\s*(?:`{3,}|~{3,})\s*(\w+)/) || [])[1] || "";
      var why = "";
      if (to === "form" && /csv/.test(fence)) why = "A form reads yaml; this block holds csv rows — it may show nothing.";
      else if (to === "map" && !/\blat\b|latitude/i.test(b.text)) why = "A map needs lat and lng columns; this data has none.";
      else if ((to === "chart") && /^\s*\[/.test(b.head) && !sourceOf(b.deco)) why = "A chart needs data: feed it from a data brick.";
      if (why && !forced) { pendingType = { to: to, why: why }; pop(brd.querySelector(".lc-brick[data-i='" + i + "']"), api.list(), api.list().map(function (x) { return idOf(x.deco); }), i); return; }
      pendingType = null;
      api.deco(i, b.deco.replace(new RegExp("\\." + from + "\\b"), "." + to));
      draw();
    }
    /* ＋: the palette, as a small menu by the button; the new brick lands before block `at` */
    /* ＋ (Michel, sixth round: "the + below should only be + and should filter only component types
       having attributes of type compatible with the current one (ex grid can filter form and chart and
       grid)"): from a brick, the parts that declare a link to its kind — and the new one arrives
       connected through that link; from the top, or from a brick nothing links to, the whole palette */
    function menu(btn, at, from) {
      var m = document.createElement("div"); m.className = "lc-brick-pop"; m.setAttribute("data-lc-bricks-pop", "1"); m._lcHost = host;
      m.innerHTML = "<div class='lc-insp-row'></div>";
      var src = from != null ? api.list()[from] : null, sc = src ? bClass(src) : "";
      var fits = PALETTE.map(function (pt) {
        var cls = classOf(pt.text.split("\n").pop()), ks = sc ? linksOfClass(cls).filter(function (l) { return l.target === sc; }) : [];
        return { pt: pt, knob: ks.length ? ks[0].n : "" };
      });
      var only = fits.filter(function (f) { return f.knob; });
      (only.length ? only : fits).forEach(function (f) {
        var pt = f.pt, x = document.createElement("button"); x.type = "button"; x.textContent = pt.label + (f.knob ? " · " + f.knob : "");
        x.style.background = LEGEND[pt.kind].color; if (LEGEND[pt.kind].ink) x.style.color = LEGEND[pt.kind].ink;
        x.title = f.knob ? "a new " + pt.label.replace(/^＋\s*/, "") + ", connected to this one through " + f.knob : "";
        x.addEventListener("click", function (e) {
          e.stopPropagation();
          var sid = f.knob ? ensureId(from) : "";
          api.insert(at, pt.text);
          if (f.knob) { api.attr(at, f.knob, sid); autoXY(api, at); }
          m.remove(); popOpen = -1; draw();
        });
        m.firstChild.appendChild(x);
      });
      if (sc && !only.length) m.insertAdjacentHTML("beforeend", "<p class='lc-bricks-note'>Nothing connects to a " + esc(kindOf(src).label) + ": any part, unconnected.</p>");
      m.addEventListener("click", function (e) { e.stopPropagation(); });
      document.body.appendChild(m);
      var r = btn.getBoundingClientRect(); m.style.top = Math.min(innerHeight - 60, r.bottom + 4) + "px"; m.style.left = Math.max(8, r.left) + "px";
    }
    function move(gi, dir) {
      var gs = groupsOf(api.list()), g = gs[gi], n = gs[gi + dir];
      if (!g || !n) return false;
      var ok = dir < 0 ? api.swap(n.from, n.to, g.from, g.to) : api.swap(g.from, g.to, n.from, n.to);
      popOpen = -1; draw();
      var h = brd.querySelectorAll(".lc-bricks-group")[gi + dir]; if (h) { var hb = h.querySelector(".lc-brick-handle"); if (hb) hb.focus(); }
      return ok;
    }
    function dragOn(handle, gi) {
      handle.addEventListener("keydown", function (e) {
        if (e.key === "ArrowUp") { e.preventDefault(); move(gi, -1); }
        else if (e.key === "ArrowDown") { e.preventDefault(); move(gi, 1); }
      });
      handle.addEventListener("pointerdown", function (e) {
        e.preventDefault();
        if (e.shiftKey) return;   /* Shift: a pipe, not a move (the brick's own listener) */
        var rows = [].slice.call(brd.querySelectorAll(".lc-bricks-group")), me = rows[gi], target = gi;
        var r0 = me.getBoundingClientRect(), dy = e.clientY - r0.top;
        var ghost = me.cloneNode(true); ghost.className = "lc-bricks-group lc-bricks-ghost"; ghost.setAttribute("aria-hidden", "true");
        ghost.style.left = r0.left + "px"; ghost.style.top = r0.top + "px"; ghost.style.width = r0.width + "px";
        ghost.style.setProperty("--p", getComputedStyle(brd).getPropertyValue("--p") || "12px");
        document.body.appendChild(ghost);
        me.classList.add("lc-drag");
        function at(y) {
          var t2 = gi;
          rows.forEach(function (r, k) { var bx = r.getBoundingClientRect(); if (y > bx.top + bx.height / 2) t2 = k >= gi ? k : k + 1; });
          if (y < rows[0].getBoundingClientRect().top) t2 = 0;
          return Math.max(0, Math.min(rows.length - 1, t2));
        }
        function over(e2) {
          ghost.style.top = (e2.clientY - dy) + "px";
          target = at(e2.clientY);
          rows.forEach(function (r, k) { r.classList.toggle("lc-over-up", k === target && target < gi); r.classList.toggle("lc-over-dn", k === target && target > gi); });
        }
        function up() {
          document.removeEventListener("pointermove", over); document.removeEventListener("pointerup", up);
          rows.forEach(function (r) { r.classList.remove("lc-over-up", "lc-over-dn", "lc-drag"); });
          ghost.classList.add("lc-landing"); setTimeout(function () { ghost.remove(); }, 160);
          var cur = gi, step = target > gi ? 1 : -1;
          while (cur !== target) { if (!move(cur, step)) break; cur += step; }
        }
        document.addEventListener("pointermove", over); document.addEventListener("pointerup", up);
      });
    }
    function closePop() {
      [].forEach.call(document.querySelectorAll(".lc-brick-pop[data-lc-bricks-pop]"), function (p) { if (p._lcHost === host && popOpen < 0) p.remove(); });
      if (popOpen >= 0 && !pinned) { popOpen = -1; pendingType = null; more = false; [].forEach.call(document.querySelectorAll(".lc-brick-pop[data-lc-bricks-pop]"), function (p) { if (p._lcHost === host) p.remove(); }); }
    }
    function onKey(e) { if (e.key === "Escape") { pinned = false; closePop(); } }
    document.addEventListener("click", closePop);
    document.addEventListener("keydown", onKey);
    var ta = host.querySelector("textarea.lc-mdpad-in"), t0 = null;
    /* TYPING STAYS LIGHT WITH THE BOARD ON (Michel, 2026-12-03, module 10 page 4:
       "slow when both md editor and blocks are on … flashes in the editor … more
       async, less blocking each other, and with the preview"): a keystroke redraws
       the board only when its bricks changed (a head, a decoration); it waits for
       the preview to finish drawing, then for an idle moment; and with 🧱 + ✏️ the
       board keeps its height while typing — a new brick scrolls in it, the text
       under the caret never jumps. */
    var drawnSig;   /* no initial value: the first draw may run before this line, and must not be forgotten */
    function sigOf() { return api.list().map(function (b) { return b.head + "\u0001" + b.deco; }).join("\u0002"); }
    function onInput(e, force) {
      var typed = !!(e && e.type === "input");   /* a keystroke waits a little longer than a text that arrived */
      clearTimeout(t0);
      t0 = setTimeout(function later() {
        if (host.hasAttribute("data-lc-busy")) { t0 = setTimeout(later, 150); return; }   /* the preview first */
        if (!force && sigOf() === drawnSig) return;
        var go = function () {
          if (host.hasAttribute("data-lc-busy")) { t0 = setTimeout(later, 150); return; }   /* typed again meanwhile */
          if (!force && face === "both" && !brd.style.height && brd.querySelector(".lc-brick") && brd.offsetHeight) brd.style.height = brd.offsetHeight + "px";
          draw();
        };
        if (window.requestIdleCallback) window.requestIdleCallback(go, { timeout: 800 }); else go();
      }, typed ? 300 : 60);
    }
    if (ta) ta.addEventListener("input", onInput);
    /* THE TEXT THAT ARRIVES WITHOUT A KEYSTROKE (Michel, 2026-12-03, page 4 opened with the
       bricks on: an empty board, a line across the text, until he typed): the learner's
       file lands after the board was drawn, and a button or a version writes the text too —
       none of them is an input. The preview draws after each of them: once it has, the board
       follows if its bricks changed. And a pad unfolded draws its board again, now that it
       has a size. */
    var outBody = host.querySelector(".lc-mdpad-appbody"), bo = null;
    if (outBody && window.MutationObserver) {
      bo = new MutationObserver(function (ms) {
        if (ms.some(function (m) { return m.type === "attributes"; })) { if (!host.classList.contains("lc-mdpad-folded")) onInput(null, true); return; }
        if (sigOf() !== drawnSig) onInput(null);
      });
      bo.observe(outBody, { childList: true });
      bo.observe(host, { attributes: true, attributeFilter: ["data-lc-folded"] });
    }
    /* the tool unticked: the pane gets its text back; ticked again: the reader's face */
    var shell = sec.parentElement, mo = null;
    if (shell && window.MutationObserver) {
      mo = new MutationObserver(function () {
        if (shell.hidden && face !== "text") setFace("text", true);
        else if (!shell.hidden && face !== want) { setFace(want, true); draw(); }
      });
      mo.observe(shell, { attributes: true, attributeFilter: ["hidden"] });
    }
    host._lcBricksTeardown = function () {
      document.removeEventListener("click", closePop); document.removeEventListener("keydown", onKey);
      document.removeEventListener("keydown", onUndo, true); document.removeEventListener("keydown", onShift); document.removeEventListener("keyup", onShift); document.removeEventListener("pointerdown", touch, true);
      if (ta) ta.removeEventListener("input", onInput);
      if (mo) mo.disconnect();
      if (bo) bo.disconnect();
      if (srcPane) srcPane.removeAttribute("data-lc-bricks");
      if (brd.parentNode) brd.parentNode.removeChild(brd);
      if (split.parentNode) split.parentNode.removeChild(split);
      [].forEach.call(document.querySelectorAll(".lc-brick-pop[data-lc-bricks-pop]"), function (p) { if (p._lcHost === host) p.remove(); });
      host._lcBricksTeardown = null;
    };
    setFace(want, true);
    draw();
    host._lcBricksDraw = draw;
    host._lcBricksSay = function (m, ok) { if (m) say(m, ok); };
    window._lcBricksRedraw = draw;
    loadModel();
  }

  function vPad(el) {
    var p = el && el.closest ? el.closest(".lc-mdpad") : null;
    if (p && p._lcBricks) return p;
    return [].filter.call(document.querySelectorAll(".lc-mdpad"), function (x) { return !!x._lcBricks; })[0] || null;
  }
  function vFind(list, name) {
    var n = String(name || "").trim().toLowerCase(); if (!n) return -1;
    var by = [function (b) { return idOf(b.deco).toLowerCase() === n; },
              function (b) { return labelOf(b).toLowerCase() === n; },
              function (b) { return kindOf(b).label === n || classOf(b.deco) === n; },
              function (b) { return labelOf(b).toLowerCase().indexOf(n) >= 0; }];
    for (var k = 0; k < by.length; k++) for (var i = 0; i < list.length; i++) if (by[k](list[i])) return i;
    return -1;
  }
  /* DOC WRITES PYTHON (Michel, 2026-11-30: "Doc's verbs look too specific. They should be generic. If
     a component has an attribute, Doc should be able to assign a value to it: existing or new of that
     type or any available subtype. Same for methods … if it's a list, append, change order" → "I
     thought python is generic" → "go python"). A story line `do: python` + `with:` runs plain Python
     on the pad's page — the same objects a learner writes:
         page.append(Chart(source=dogs, y="Age", title="Ages"))
         ages.layout = "beside";  ages.move(before=dogs_grid);  form.master = dogs_grid
         ages.type = Map;  page.remove(form);  dogs_grid.select("Bella")
     Every part of the pad is an object: by its id (dogs, dogs_grid), and the first of each kind by
     its kind (title, text, data, grid, chart, map, form). A setting is checked against the component
     model: its type (text, number, yes/no), and a link takes a part of the right class or a subclass —
     or a NEW one (Chart(...), Dataset(...)), which lands just above and is linked. A method the part
     declares, or a page verb (select, open…), is called on its live view. The page is a list: len,
     [i], for, append, insert, remove, index, move. Each change is the pad's own edit — one ⌘Z — and a
     mistake stops the line with a sentence the board shows, never a silent guess. Python here is the
     page's own MicroPython, so nothing is new to learn; the eight brick_* verbs of round 4e retired. */
  var RAW = null, modelP = null;
  function modelReady() {
    if (MODEL && RAW) return Promise.resolve();
    if (!modelP) modelP = fetch("{{ "/assets/component-model.json" | relative_url }}").then(function (r) { return r.json(); }).then(function (d) { RAW = (d && d.model) || {}; modelAsked = false; loadModel(); });
    return modelP.then(function () { return new Promise(function (ok) { (function wait(n) { if ((MODEL && LINKS) || n > 50) ok(); else setTimeout(function () { wait(n + 1); }, 40); })(0); }); });
  }
  function ensureIdOn(api, i) {
    var list = api.list(), b = list[i], have = idOf(b.deco); if (have) return have;
    var taken = {}; list.forEach(function (x) { var d = idOf(x.deco); if (d) taken[d] = 1; });
    var base = labelOf(b).toLowerCase().replace(/\{=[^}]*\}/g, "").normalize("NFD").replace(/[^\w\s]/g, "").trim().replace(/\s+/g, "_").slice(0, 24) || kindOf(b).label;
    if (/^\d/.test(base)) base = "_" + base;
    var id = base; if (taken[id]) id = base + "_" + kindOf(b).label;
    for (var n = 2; taken[id]; n++) id = base + "_" + n;
    var d = b.deco;
    api.deco(i, d ? d.replace(/\s*\}\s*$/, " #" + id + " }") : "{: #" + id + " }");
    return id;
  }
  /* a block's class as Python sees it: the island's, or title / text for prose */
  function pyClass(b) { var c = bClass(b); return c || (kindOf(b).kind === "heading" ? "title" : "text"); }
  var PY_PAD = null;
  function pyApi() { if (!PY_PAD || !PY_PAD._lcBricks) throw new Error("no pad"); return PY_PAD._lcBricks; }
  window.lcPadPy = {
    count: function () { return pyApi().list().length; },
    info: function (i) { var b = pyApi().list()[i]; return JSON.stringify(b ? { cls: pyClass(b), kind: kindOf(b).label, id: idOf(b.deco), label: labelOf(b) } : null); },
    ids: function () { return JSON.stringify(pyApi().list().map(function (b) { return [idOf(b.deco), pyClass(b), kindOf(b).label]; })); },
    get: function (i, n) {
      var b = pyApi().list()[i]; if (!b) return "null";
      if (n === "id") return JSON.stringify(idOf(b.deco) || null);
      if (n === "layout") return JSON.stringify(layoutOf(b.deco) || null);
      var v = attrOf(b.deco, n) || ((b.deco.match(new RegExp("(?:\\s|\\{:)" + n + "=\"([^\"]*)\"")) || [])[1]);
      return JSON.stringify(v == null || v === "" ? null : v);
    },
    set: function (i, n, v) { var api = pyApi(); if (n === "layout") api.layout(i, v || ""); else api.attr(i, n, v == null ? null : String(v)); return ""; },
    ensure_id: function (i) { return ensureIdOn(pyApi(), i); },
    /* gate 2: the columns of part i's source (null while unknown), and that source's name */
    columns: function (i) { var l = pyApi().list(), b = l[i], src = b ? srcOfBrick(l, b) : ""; return JSON.stringify({ source: src, columns: colsOfSource(src) }); },
    /* a title's or a text's words, its decoration kept */
    set_text: function (i, t) {
      var api = pyApi(), b = api.list()[i]; if (!b) return "";
      var head = kindOf(b).kind === "heading" ? (b.head.match(/^\s*#{1,6}/) || ["##"])[0] + " " + t : t;
      api.remove(i); api.insert(i, head + (b.deco ? "\n" + b.deco : "")); return "";
    },
    add: function (cls, at, text) {
      var api = pyApi(), t;
      if (cls === "title") t = "## " + (text || "A new section");
      else if (cls === "text") t = text || "A sentence, in your own words.";
      else { var pal = PALETTE.filter(function (p) { return classOf(p.text.split("\n").pop()) === cls; })[0]; if (!pal) return -1; t = pal.text; }
      var n = api.list().length; at = Math.max(0, Math.min(n, at));
      if (at >= n) api.add(t); else api.insert(at, t);
      return at;
    },
    move: function (a, b) { var api = pyApi(), n = api.list().length; b = Math.max(0, Math.min(n - 1, b)); while (a < b) { api.swap(a, a, a + 1, a + 1); a++; } while (a > b) { api.swap(a - 1, a - 1, a, a); a--; } return b; },
    remove: function (i) { pyApi().remove(i); return ""; },
    retype: function (i, cls) {
      var api = pyApi(), b = api.list()[i], from = bClass(b);
      if (cls === "title" || cls === "text") return from ? "a part becomes prose by hand, in the text" : "";
      if (!from) {
        var words = labelOf(b).replace(/\{=[^}]*\}/g, "").replace(/\s+/g, " ").replace(/[\s,.;:]+$/, "").trim() || cls;
        var deco = b.deco ? b.deco.replace(/^(\s*\{:)\s*/, "$1 ." + cls + " ") : "{: ." + cls + " }";
        api.remove(i); api.insert(i, "[" + words + "](#)\n" + deco); return "";
      }
      api.deco(i, b.deco.replace(new RegExp("\\." + from + "\\b"), "." + cls)); return "";
    },
    has_verb: function (n) { return !!(window.lcVerbs && window.lcVerbs.has(n)); },
    call: function (i, n, args) {
      var a = []; try { a = JSON.parse(args) || []; } catch (e) {}
      var el = pyApi().view ? pyApi().view(i) : null;
      if (!el) return "its view is not drawn yet";
      if (!window.lcVerbs || !window.lcVerbs.has(n)) return "no verb " + n + " on the page";
      return window.lcVerbs.act(n, el, a.length ? a[0] : null) ? "" : n + "(" + a.join(", ") + ") did nothing here";
    },
    /* the model, as the Python side checks it: settings with their types, links with their target, methods, bases */
    schema: function () {
      var out = {}, m = RAW || {};
      function key(c) { return Object.keys(m).filter(function (k) { return k.toLowerCase() === c; })[0]; }
      function walk(k, f, seen) { seen = seen || {}; if (!k || seen[k] || !m[k]) return; seen[k] = 1; f(m[k], k); (m[k].bases || []).forEach(function (b) { walk(b, f, seen); }); }
      BRICK_CLASSES.concat(["title", "text"]).forEach(function (c) {
        var k = c === "title" || c === "text" ? "Block" : key(c), s = { attrs: {}, links: {}, methods: [], bases: [], cols: [] };
        walk(k, function (cl) {
          (cl.attrs || []).forEach(function (a) { if (a.data && a.attr && !(a.attr in s.attrs)) { s.attrs[a.attr] = a.t; if (a.of) s.cols.push(a.attr); } });
          (cl.methods || []).forEach(function (mm) { if (s.methods.indexOf(mm.n) < 0) s.methods.push(mm.n); });
        });
        linksOfClass(c === "title" || c === "text" ? "" : c).forEach(function (l) { s.links[l.n] = l.target; });
        s.attrs.title = s.attrs.title || "str";
        out[c] = s;
      });
      return JSON.stringify(out);
    }
  };
  var PY_READY = false;
  function runPython(pad, code) {
    PY_PAD = pad;
    /* the preview catches up a moment after each edit (the pad's ⟳, data-lc-busy): a line waits
       for it, so a method called after a change acts on the new view, never the old one */
    var settled = new Promise(function (ok) { (function wait(n) { if (!pad.hasAttribute("data-lc-busy") || n > 60) setTimeout(ok, 120); else setTimeout(function () { wait(n + 1); }, 50); })(0); });
    return Promise.all([modelReady(), settled]).then(function () { return window.lcPageRuntime(); }).then(function (m) {
      var run = (m.runPython || m.exec || m.run).bind(m);
      if (!PY_READY) { run(document.getElementById("lc-padpy").textContent); PY_READY = true; }
      window._lcPadPyCode = String(code == null ? "" : code);
      run("_lc_run()");
      var err = String(window._lcPadPyErr || "");
      if (typeof pad._lcBricksDraw === "function") pad._lcBricksDraw();
      if (typeof pad._lcBricksSay === "function") pad._lcBricksSay(err ? "🐍 " + err : "", !err);
      if (err) throw new Error(err);
      return true;
    });
  }
  window.lcPadPython = function (code, el) { var pad = vPad(el); if (!pad) return Promise.reject(new Error("no pad with bricks")); return runPython(pad, code); };
  if (window.lcVerbs) window.lcVerbs.register("python", function (el, arg) {
    var pad = vPad(el); if (!pad) return false;
    runPython(pad, arg).catch(function (e) { try { console.warn("🐍 Doc:", e.message); } catch (x) {} });
    return true;
  }, function (el) { var pad = vPad(el); return pad ? (pad.querySelector(".lc-bricks-board") || pad) : null; });


  /* THE CAMERA'S ONE DOOR (plugins/camera.md, round 4f): a plan read off the table — rows of named
     bricks, left to right — laid on the pad. Each name finds its brick (id, words, kind; never the
     same brick twice) or, when it names a kind of the palette, adds one. The bricks seen take the
     places the seen bricks held, in the table's order; the others stay where they are (the camera
     edits only what it sees). The first of a row stands alone, the next ones beside it. Each step is
     the pad's own swap or layout, so ⌘Z walks it back. Returns what it could not place. */
  window.lcBricksLay = function (pad, rows) {
    var api = pad && pad._lcBricks; if (!api) return { missing: ["(no pad)"] };
    var used = {}, plan = [], missing = [];
    function find(name) {
      var list = api.list(), n = String(name || "").trim().toLowerCase(); if (!n) return -1;
      var tests = [function (b) { return idOf(b.deco).toLowerCase() === n; }, function (b) { return labelOf(b).toLowerCase() === n; },
                   function (b) { return kindOf(b).label === n || classOf(b.deco) === n; }];
      for (var k = 0; k < tests.length; k++) for (var i = 0; i < list.length; i++) if (!used[i] && tests[k](list[i])) return i;
      return -1;
    }
    rows.forEach(function (row, r) {
      row.forEach(function (name, c) {
        var i = find(name);
        if (i < 0) {
          var pal = PALETTE.filter(function (p) { var l = p.label.replace(/^＋\s*/, ""); return l === String(name).toLowerCase() || LEGEND[p.kind].kind === String(name).toLowerCase(); })[0];
          if (!pal) { missing.push(name); return; }
          api.add(pal.text); i = api.list().length - 1;
        }
        used[i] = true; plan.push({ i: i, beside: c > 0 });
      });
    });
    /* the seen bricks' places, in the text's order, receive the plan's bricks in the table's order */
    var n = api.list().length, slots = plan.map(function (p) { return p.i; }).sort(function (a, b) { return a - b; });
    var want = []; for (var k = 0; k < n; k++) want.push(k);
    slots.forEach(function (s, k) { want[s] = plan[k].i; });
    var cur = []; for (k = 0; k < n; k++) cur.push(k);
    for (k = 0; k < n; k++) {   /* bubble each wanted block into its place, one neighbour swap at a time */
      var j = cur.indexOf(want[k]);
      while (j > k) { api.swap(j - 1, j - 1, j, j); var t = cur[j - 1]; cur[j - 1] = cur[j]; cur[j] = t; j--; }
    }
    plan.forEach(function (p) {
      var at = cur.indexOf(p.i), lay = layoutOf(api.list()[at].deco), w = p.beside ? "beside" : "";
      if (lay !== w && !(at === 0 && w)) api.layout(at, w);
    });
    if (typeof pad._lcBricksDraw === "function") pad._lcBricksDraw();
    return { missing: missing, laid: plan.length };
  };

  window.lcToolPlugins = window.lcToolPlugins || {};
  window.lcToolPlugins.bricks = {
    tab: "🧱 Bricks", scopes: ["page"],
    draw: function (sec, ctx) { board(ctx.host, sec); }
  };
})();
</script>
<script type="text/plain" id="lc-padpy">
{% raw %}import js, json
_B = js.window.lcPadPy
_S = json.loads(str(_B.schema()))
_H = []          # every part handed to Python, kept in step with the page

class DocError(Exception):
    pass

def _isa(cls, target):
    todo, seen = [cls], []
    while todo:
        c = todo.pop()
        if c == target:
            return True
        seen.append(c)
        for b in _S.get(c, {}).get("bases", []):
            if b not in seen:
                todo.append(b)
    return False

def _cast(t, v):
    if v is None:
        return None
    try:
        if t == "int":
            return int(v)
        if t == "float":
            return float(v)
        if t == "bool":
            return str(v).lower() == "true"
    except Exception:
        return v
    return v

def _word(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    return str(v)

class Part:
    def __init__(self, cls, text=None, **kw):
        object.__setattr__(self, "_i", None)
        object.__setattr__(self, "_cls", cls)
        object.__setattr__(self, "_kw", kw)
        object.__setattr__(self, "_text", text)

    def _need(self):
        if self._i is None:
            raise DocError("this " + self._cls + " is not on the page yet: page.append(it) first")

    def __getattr__(self, n):
        if n.startswith("_"):
            raise AttributeError(n)
        sch = _S.get(self._cls, {})
        if n in sch.get("methods", []) or _B.has_verb(n):
            part = self
            def call(*args):
                part._need()
                r = str(_B.call(part._i, n, json.dumps([a.id if isinstance(a, Part) else str(a) for a in args])))
                if r:
                    raise DocError(part._cls + "." + n + ": " + r)
            return call
        if self._i is None:
            return self._kw.get(n)
        if n == "id":
            return str(_B.ensure_id(self._i))
        if n == "type":
            return self._cls
        if n == "text" and self._cls in ("title", "text"):
            return str(json.loads(str(_B.info(self._i)))["label"])
        if n == "index":
            return self._i
        v = json.loads(str(_B.get(self._i, n)))
        if n in sch.get("links", {}) and v is not None:
            return _byid(v) or v
        return _cast(sch.get("attrs", {}).get(n), v)

    def __setattr__(self, n, v):
        if self._i is None:
            self._kw[n] = v
            return
        _set(self, n, v)

    def move(self, to=None, before=None, after=None):
        self._need()
        if before is not None:
            b = before._i if isinstance(before, Part) else int(before)
            to = b if b < self._i else b - 1
        elif after is not None:
            a = after._i if isinstance(after, Part) else int(after)
            to = a + 1 if a < self._i else a
        elif to is None:
            raise DocError("move where? move(2), move(before=grid) or move(after=grid)")
        page.move(self, int(to))

    def up(self):
        self.move(self._i - 1)

    def down(self):
        self.move(self._i + 1)

    def remove(self):
        page.remove(self)

    def __repr__(self):
        if self._i is None:
            return "<new " + self._cls + ">"
        info = json.loads(str(_B.info(self._i)))
        return "<" + self._cls + " " + (info["id"] or repr(info["label"])) + " at " + str(self._i) + ">"

    def __eq__(self, o):
        return isinstance(o, Part) and o._i is not None and o._i == self._i

def _set(p, n, v):
    p._need()
    sch = _S.get(p._cls, {})
    if n == "text" and p._cls in ("title", "text"):
        _B.set_text(p._i, str(v))
        return
    if n == "type":
        cls = _CTOR.get(v) if callable(v) else str(v).lower()
        cls = cls or str(v).lower()
        cls = {"grid": "datagrid", "data": "dataset", "chart": "chart"}.get(cls, cls)
        if cls not in _S:
            raise DocError("no part of type " + str(v) + " — one of: " + ", ".join(sorted(_S)))
        r = str(_B.retype(p._i, cls))
        if r:
            raise DocError(r)
        object.__setattr__(p, "_cls", cls)
        return
    links, attrs = sch.get("links", {}), sch.get("attrs", {})
    if n in links:
        target = links[n]
        if v is None:
            _B.set(p._i, n, None)
            return
        if isinstance(v, str):
            v = _byid(v) or v
        if isinstance(v, Part):
            if not _isa(v._cls, target):
                raise DocError(p._cls + "." + n + " takes a " + target + ", not a " + v._cls)
            if v._i is None:
                page.insert(p._i, v)          # a new one lands just above, then the link
            v = str(_B.ensure_id(v._i))
        _B.set(p._i, n, str(v))
        return
    if n == "layout":
        if v not in (None, "", "beside", "behind"):
            raise DocError("layout is beside, behind or None")
        _B.set(p._i, "layout", v or "")
        return
    if n in attrs or n == "title":
        t = attrs.get(n, "str")
        if v is None:
            _B.set(p._i, n, None)
            return
        if n in sch.get("cols", []):
            _gate2(p, n, v)
        if t in ("int", "float"):
            try:
                float(v)
            except Exception:
                raise DocError(p._cls + "." + n + " is a number, not " + repr(v))
        if t == "bool" and not isinstance(v, bool) and str(v).lower() not in ("true", "false"):
            raise DocError(p._cls + "." + n + " is yes or no (True / False), not " + repr(v))
        _B.set(p._i, n, _word(v))
        return
    have = []
    for k in list(attrs) + list(links) + ["layout", "type"] + (["text"] if p._cls in ("title", "text") else []):
        if k not in have and k not in ("beside", "bound-to", "bind") or k in links:
            if k not in have:
                have.append(k)
    have.sort()
    raise DocError("a " + p._cls + " has no setting '" + n + "' — it has: " + ", ".join(have))

def _gate2(p, n, v):
    # gate 2: a column setting names columns of the part's source; an "= …" expression must parse
    # (what it computes is judged when the page draws it)
    if isinstance(v, (list, tuple)):
        v = ", ".join(str(x) for x in v)
    v = str(v)
    if v.strip().startswith("="):
        try:
            compile(v.strip()[1:].strip(), "<" + n + ">", "eval")
        except Exception as e:
            raise DocError(p._cls + "." + n + " = " + v + ": " + type(e).__name__ + " " + str(e))
        return
    info = json.loads(str(_B.columns(p._i)))
    cols = info["columns"]
    if cols is None:
        return
    low = [c.lower() for c in cols]
    for name in [x.split(":")[0].strip() for x in v.replace(";", ",").split(",")]:
        if name and name.lower() not in low:
            near = [c for c in cols if c.lower().startswith(name.lower()[:2])]
            raise DocError(p._cls + "." + n + " = " + name + ": " + info["source"] + " has " + ", ".join(cols) + (" — did you mean " + near[0] + "?" if near else ""))

def _handle(i):
    for h in _H:
        if h._i == i:
            return h
    info = json.loads(str(_B.info(i)))
    if info is None:
        raise IndexError(i)
    h = Part(info["cls"])
    object.__setattr__(h, "_i", i)
    _H.append(h)
    return h

def _byid(name):
    for i, row in enumerate(json.loads(str(_B.ids()))):
        if row[0] == name:
            return _handle(i)
    return None

class _Page:
    def __len__(self):
        return int(_B.count())
    def __getitem__(self, i):
        n = len(self)
        if i < 0:
            i += n
        if not 0 <= i < n:
            raise IndexError("the page has " + str(n) + " parts")
        return _handle(i)
    def __iter__(self):
        return iter([self[i] for i in range(len(self))])
    def index(self, p):
        p._need()
        return p._i
    def append(self, p):
        self.insert(len(self), p)
    def insert(self, i, p):
        if not isinstance(p, Part):
            raise DocError("page.insert takes a part: Chart(...), Form(...), Text('…')")
        if p._i is not None:
            raise DocError("already on the page: move it instead")
        at = int(_B.add(p._cls, i, p._text))
        if at < 0:
            raise DocError("no brick for a " + p._cls)
        for h in _H:
            if h._i is not None and h._i >= at:
                object.__setattr__(h, "_i", h._i + 1)
        object.__setattr__(p, "_i", at)
        _H.append(p)
        kw = p._kw
        object.__setattr__(p, "_kw", {})
        for k in kw:
            _set(p, k, kw[k])
    def remove(self, p):
        p._need()
        k = p._i
        _B.remove(k)
        for h in _H:
            if h._i == k:
                object.__setattr__(h, "_i", None)
            elif h._i is not None and h._i > k:
                object.__setattr__(h, "_i", h._i - 1)
    def move(self, p, to):
        p._need()
        a = p._i
        b = int(_B.move(a, int(to)))
        for h in _H:
            if h._i is None:
                continue
            if h._i == a:
                object.__setattr__(h, "_i", b)
            elif a < b and a < h._i <= b:
                object.__setattr__(h, "_i", h._i - 1)
            elif b < a and b <= h._i < a:
                object.__setattr__(h, "_i", h._i + 1)
    def __repr__(self):
        return "page" + repr([h for h in self])

page = _Page()

def Title(text="A new section", **kw):
    return Part("title", text, **kw)
def Text(text="A sentence.", **kw):
    return Part("text", text, **kw)
def Dataset(**kw):
    return Part("dataset", **kw)
def Datagrid(**kw):
    return Part("datagrid", **kw)
def Chart(**kw):
    return Part("chart", **kw)
def Map(**kw):
    return Part("map", **kw)
def Form(**kw):
    return Part("form", **kw)
Data, Grid = Dataset, Datagrid
_CTOR = {Title: "title", Text: "text", Dataset: "dataset", Datagrid: "datagrid", Chart: "chart", Map: "map", Form: "form"}

_KIND_NAMES = {"title": "title", "text": "text", "data": "data", "grid": "grid", "chart": "chart", "map": "map", "form": "form"}

def _lc_run():
    global _H
    _H = []
    g = {}
    for k, v in globals().items():
        if not k.startswith("_") or k in ("_B", "_S"):
            g[k] = v
    for i, row in enumerate(json.loads(str(_B.ids()))):
        if row[0] and row[0] not in g:
            g[row[0]] = _handle(i)
        kn = _KIND_NAMES.get(row[2])
        if kn and kn not in g:
            g[kn] = _handle(i)
    js.window._lcPadPyErr = ""
    try:
        exec(str(js.window._lcPadPyCode), g)
    except Exception as e:
        js.window._lcPadPyErr = (str(e) if isinstance(e, DocError) else type(e).__name__ + ": " + str(e))
{% endraw %}</script>
