{%- comment -%}
Dataset / Datagrid — data binding primitives.

.dataset  — hidden block that parses + registers data
.datagrid — sortable paginated table bound to a dataset
(.chart — bound and inline variants — lives in chart.md)

Usage:
  ```json
  [{"month":"Jan","sales":100},{"month":"Feb","sales":150}]
  ```
  {: .dataset #sales }

  [Sales Table](#)
  {: .datagrid bind="sales" rows="5" }

Formats: JSON (default) or CSV are auto-detected; add format="yaml" to parse a
YAML block. Arrays register as rows; a plain object (e.g. a schema/index) is
registered as-is, so components like .record can read structured config.

Auto-included by docs/_layouts/default.html.
{%- endcomment -%}

<style>
/* ── dataset (invisible) ───────────────────────────── */
.highlighter-rouge.dataset, .dataset { display: none !important; }

/* ── datagrid ──────────────────────────────────────── */
.lc-datagrid { margin: 1em 0; font-size: 0.88em; overflow-x: auto;
  /* iPhone Safari enlarges the text of wide content it judges "too small" —
     a long-text column read in a bigger font than its neighbours (Michel,
     2026-10-23, the crew's members and log on his phone): one size for all */
  -webkit-text-size-adjust: 100%; text-size-adjust: 100%; }
/* a titled grid: the form's bar at the form's size (the grid's text is 0.88em) */
.lc-datagrid .lc-dg-titlebar { font-size: 0.966em; }
.lc-datagrid .lc-dg-titlebar .lc-datagrid-name { color: #222; font-weight: 600; }
.lc-dg-table { width: 100%; border-collapse: collapse; }
.lc-dg-table th, .lc-dg-table td { padding: 0.4em 0.75em; border: 1px solid #e5e7eb; text-align: left; white-space: nowrap; }
.lc-dg-table th { background: #f9fafb; font-weight: 600; color: #374151; cursor: pointer; user-select: none; }
.lc-dg-table th.lc-th-hint { text-decoration: underline dotted #9ca3af; text-underline-offset: 3px; cursor: help; }
.lc-dg-table th:hover { background: #f3f4f6; }
/* an editable cell has to LOOK editable — a dotted underline and a caret,
   so a reader sees where the page invites them to type */
.lc-dg-table td.lc-dg-edit { cursor: text; background: #fcfdff;
  border-bottom: 1px dashed #9db6d0; }
.lc-dg-table td.lc-dg-edit:focus { outline: 2px solid #0066cc; outline-offset: -2px;
  background: #fff; }
.lc-dg-table tr:nth-child(even) td { background: #fafafa; }
.lc-dg-table td { color: #111827; user-select: text; }
.lc-dg-scroll { overflow: auto; }
.lc-dg-scroll .lc-dg-table thead th { position: sticky; top: 0; z-index: 1; }
.lc-dg-pages { display: flex; align-items: center; gap: 0.5em; margin-top: 0.5em; font-size: 0.82em; color: #6b7280; }
.lc-dg-pages button { background: none; border: 1px solid #d1d5db; border-radius: 4px; padding: 0.15em 0.55em; cursor: pointer; color: #374151; }
.lc-dg-pages button:hover { background: #f3f4f6; }
.lc-dg-table tbody tr { cursor: pointer; }
.lc-dg-table tr.lc-dg-selected td { background-color: #e8f0fe !important; }
/* ▮ a databar keeps its bar on the picked row: the row tints, the bar stays (2026-12-10) */
/* A CLASS IS A DATASET (Michel, 2026-10-15): a grid on a class dresses the
   rows — the state cell wears a chip, the gutter ⋯ drops the row's verbs,
   legal ones live and the others grey; typed cells; ➕ New under the list. */
.lc-datagrid { position: relative; }
.lc-dg-table td.lc-dg-typed { border-bottom: 1px dashed #9db6d0; }
/* a required value left blank: the row waits, unsaved */
.lc-dg-table td[data-lc-missing] { background: #fff7ed; box-shadow: inset 3px 0 #f59e0b; }
.lc-dg-table td.lc-dg-typed:focus { outline: 2px solid #0066cc; outline-offset: -2px; background: #fff; }
.lc-dg-table td.lc-dg-state { white-space: nowrap; }
/* wrap="true" — LONG CELLS WRAP, THE TABLE FITS THE PAGE (Michel, 2026-12-04:
   "all the data fully visible without horizontal scroll … a cell, word wrap"):
   text breaks at words, a long link anywhere, the row grows instead */
.lc-datagrid.lc-dg-wrap .lc-dg-table td,
.lc-datagrid.lc-dg-wrap .lc-dg-table th { white-space: normal; overflow-wrap: break-word; -webkit-hyphens: auto; hyphens: auto;
  vertical-align: top; padding: 0.4em 0.5em; }
.lc-datagrid.lc-dg-wrap .lc-dg-table th { vertical-align: bottom; }
.lc-datagrid.lc-dg-wrap .lc-dg-table .lc-dg-chip { min-width: 0 !important; }
/* the chip and the ⌄ sit on the row's own text line: an inline chip (its
   padding never lifts the line), the ⌄ nudged up to the x-height — a block
   chip rode high and a floated ⌄ sank (Michel, 2026-10-16) */
.lc-dg-chip { display: inline-block; vertical-align: baseline; background: #eef2ff; color: #3730a3; border-radius: 1em; padding: 0 .6em; line-height: 1.45; }
/* every stage's chip as wide as the longest stage: the ⌄ line up in one column (Michel, 2026-10-16) */
.lc-dg-state .lc-dg-chip { box-sizing: content-box; }
.lc-dg-caret { display: inline-block; margin-left: .45em; color: #6b7280; position: relative; top: -.22em; line-height: 1; }
.lc-dg-state .lc-dg-chip { text-align: center; }
.lc-dg-table th { position: relative; }
/* the grip SHOWS (Michel, 2026-10-16: "why can't the columns be resized?" —
   an invisible 7 px strip, and a click beside it sorted instead): a thin bar
   on every header's right edge, blue under the pointer, 10 px to grab */
.lc-dg-grip { position: absolute; top: 15%; right: 0; width: 10px; height: 70%; cursor: col-resize; z-index: 2; touch-action: none;
  background: linear-gradient(90deg, transparent 4px, #cbd5e1 4px, #cbd5e1 6px, transparent 6px); }
.lc-dg-grip:hover, .lc-dg-grip:active { background: linear-gradient(90deg, transparent 3px, #0066cc 3px, #0066cc 7px, transparent 7px); }
/* ⋯ THE GUTTER (Michel, 2026-10-17: "when there is no state, a gutter with
   a simple discrete/light but intuitive way to open the method picklist") */
.lc-dg-table th.lc-dg-gut, .lc-dg-table td.lc-dg-gut { width: 1.7em; min-width: 1.7em; padding: 0 .15em; text-align: center; }
.lc-dg-table td.lc-dg-gut .lc-dg-rowmenu { border: 0; background: none; cursor: pointer; font: inherit; font-size: 1.05em; line-height: 1;
  padding: .15em .3em; border-radius: 6px; color: #94a3b8; opacity: .45; transition: opacity .12s; }
.lc-dg-table tr:hover td.lc-dg-gut .lc-dg-rowmenu, .lc-dg-table tr.lc-dg-selected td.lc-dg-gut .lc-dg-rowmenu,
.lc-dg-table td.lc-dg-gut .lc-dg-rowmenu:focus-visible { opacity: 1; color: #0066cc; }
.lc-dg-table td.lc-dg-gut .lc-dg-rowmenu:hover { background: #eff6ff; }
.lc-dg-table td.lc-dg-gut .lc-dg-rowmenu.lc-dg-kindmark { opacity: 1; color: inherit; }
/* THE CORNER (Michel, 2026-10-17: "a delicate refresh spiral arrow on top
   right, better visible on hovering, a similar more stable one for save, and
   a + round little button"): + always, ↻ on hover, the save state always */
.lc-datagrid { position: relative; }
.lc-dg-corner { position: absolute; top: .3em; right: .4em; z-index: 2; display: flex; gap: .3em; align-items: center; }
/* a column on the move: the header lifts, a thin line says where it lands */
.lc-dg-th-held, .lc-dg-th-drag { background: color-mix(in srgb, #0066cc 10%, transparent); cursor: grabbing; }
.lc-dg-colmark { position: absolute; width: 2px; background: #0066cc; z-index: 50; pointer-events: none; }
.lc-datagrid th[data-col] { touch-action: pan-y; }
.lc-dg-cbtn { width: 1.65em; height: 1.65em; border-radius: 50%; border: 1px solid #c7d2e0; background: #fff; color: #475569;
  font: inherit; font-size: .9em; line-height: 1; padding: 0; cursor: pointer; display: inline-flex; align-items: center; justify-content: center; }
.lc-dg-cbtn:hover, .lc-dg-cbtn:focus-visible { border-color: #0066cc; color: #0066cc; background: #eff6ff; }
.lc-dg-cbtn.lc-dg-new { background: #0066cc; border-color: #0066cc; color: #fff; font-size: 1em; }
.lc-dg-cbtn.lc-dg-new:hover { background: #0052a3; color: #fff; }
.lc-dg-cbtn.lc-dg-refresh { opacity: 0; transition: opacity .15s; }
.lc-datagrid:hover .lc-dg-cbtn.lc-dg-refresh, .lc-dg-cbtn.lc-dg-refresh:focus-visible { opacity: 1; }
@media (hover: none) { .lc-dg-cbtn.lc-dg-refresh { opacity: .6; } }
.lc-dg-cbtn.lc-dg-save[disabled] { cursor: default; }
.lc-dg-cbtn.lc-dg-refresh.lc-dg-pending { opacity: 1; position: relative; color: #0066cc; border-color: #93c5fd; }
.lc-dg-cbtn.lc-dg-refresh.lc-dg-pending::after { content: ""; position: absolute; top: -2px; right: -2px; width: 7px; height: 7px; border-radius: 50%; background: #f59e0b; }
.lc-dg-cbtn.lc-dg-findbtn { opacity: .35; width: auto; min-width: 1.65em; padding: 0 .3em; border-radius: 1em; }
.lc-datagrid:hover .lc-dg-cbtn.lc-dg-findbtn, .lc-dg-cbtn.lc-dg-findbtn:focus-visible, .lc-dg-cbtn.lc-dg-find-on { opacity: 1; }
.lc-dg-cbtn.lc-dg-find-on { border-color: #0066cc; color: #0066cc; background: #eff6ff; }
.lc-dg-cbtn.lc-dg-findbtn b { font-size: .8em; margin-left: .2em; }
.lc-dg-cbtn.lc-dg-cardbtn { opacity: .35; }
.lc-datagrid:hover .lc-dg-cbtn.lc-dg-cardbtn, .lc-dg-cbtn.lc-dg-cardbtn:focus-visible, .lc-dg-cbtn.lc-dg-card-on { opacity: 1; }
.lc-dg-cbtn.lc-dg-card-on { border-color: #0066cc; color: #0066cc; background: #eff6ff; }
@media (hover: none) { .lc-dg-cbtn.lc-dg-cardbtn { opacity: .6; } }
.lc-dg-pair > .lc-dg-ondemand { margin-top: .5em; }
.lc-dg-pair-beside { position: relative; align-items: start; }
.lc-dg-pair-beside > .lc-dg-ondemand, .lc-dg-pair-beside > .lc-datagrid { margin-top: 0; min-width: 0; }
/* beside: the card's top meets the grid's (Michel, 2026-12-07: "why … not aligned on top?" — the form's own 1em) */
.lc-dg-pair-beside > .lc-dg-ondemand .lc-form:first-child, .lc-dg-pair-beside > .lc-dg-ondemand > :first-child { margin-top: 0; }
/* ▥ a grid as columns (2026-12-06) */
.lc-dg-cbtn.lc-dg-viewbtn { opacity: .35; }
.lc-datagrid:hover .lc-dg-cbtn.lc-dg-viewbtn, .lc-dg-cbtn.lc-dg-viewbtn:focus-visible, .lc-dg-cbtn.lc-dg-view-on { opacity: 1; }
.lc-dg-cbtn.lc-dg-view-on { border-color: #0066cc; color: #0066cc; background: #eff6ff; }
@media (hover: none) { .lc-dg-cbtn.lc-dg-viewbtn { opacity: .6; } }
.lc-dg-cfind { padding: .2em 0 .5em; } .lc-dg-cfind .lc-dg-finput { max-width: 20em; }
.lc-dg-cols { display: flex; gap: .6em; overflow-x: auto; align-items: flex-start; padding: 2.2em .1em .5em; scroll-snap-type: x proximity; }
.lc-dg-titled .lc-dg-cols { padding-top: .4em; }
.lc-dg-col { flex: 0 0 var(--lc-col-w, 15.5em); background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 10px; scroll-snap-align: start;
  transition: background .15s, border-color .15s, opacity .15s; }
.lc-dg-col-head { display: flex; align-items: center; justify-content: space-between; gap: .4em; padding: .45em .55em .35em; }
.lc-dg-col-n { font-size: .8em; color: #64748b; font-weight: 600; }
.lc-dg-col-body { display: flex; flex-direction: column; gap: .4em; padding: .1em .45em .5em; min-height: 2.5em; overflow-y: auto; }
.lc-dg-card { background: #fff; border: 1px solid #e2e8f0; border-radius: 8px; padding: .4em .55em .3em; cursor: grab;
  box-shadow: 0 1px 2px rgba(15,23,42,.08); font-size: .9em; line-height: 1.35; transition: box-shadow .15s, border-color .15s; }
.lc-dg-card:hover { box-shadow: 0 3px 10px rgba(15,23,42,.12); }
.lc-dg-card.lc-dg-selected { border-color: #0066cc; box-shadow: 0 0 0 2px color-mix(in srgb, #0066cc 25%, transparent); }
.lc-dg-card-top { display: flex; justify-content: space-between; gap: .4em; align-items: flex-start; }
.lc-dg-card-top b { overflow-wrap: anywhere; }
.lc-dg-cmenu { cursor: pointer; color: #64748b; padding: 0 .25em; border-radius: 4px; line-height: 1.1; }
.lc-dg-cmenu:hover, .lc-dg-cmenu:focus-visible { background: #eff6ff; color: #0066cc; }
.lc-dg-card-line { color: #475569; font-size: .92em; overflow-wrap: anywhere; }
.lc-dg-card-chips { display: flex; flex-wrap: wrap; gap: .25em; margin: .15em 0 .2em; }
.lc-dg-card-chips .lc-dg-chip { font-size: .85em; }
.lc-dg-card-moves .lc-dg-card-chips { flex: 1; justify-content: flex-start; margin: 0 .2em; align-items: center; }
.lc-dg-ctogrow { display: flex; flex-wrap: wrap; gap: .3em .8em; margin-top: .4em; }
.lc-dg-ctogs { display: inline-flex; flex-wrap: wrap; gap: .25em; }
.lc-dg-ctog { border: 1px solid transparent; font: inherit; font-size: .85em; cursor: pointer; }
.lc-dg-ctog:focus-visible { outline: 2px solid #0066cc; outline-offset: 1px; }
.lc-dg-ctog-off { background: #f1f5f9 !important; color: #94a3b8; text-decoration: line-through; border-color: #e2e8f0; }
.lc-dg-card-line span { color: #64748b; }
.lc-dg-card-verbs { display: flex; flex-wrap: wrap; gap: .3em; margin-top: .35em; }
.lc-dg-cverb { border: 1px solid #bfdbfe; background: #eff6ff; color: #0b4f99; font: inherit; font-size: .88em; padding: .15em .55em;
  border-radius: 999px; cursor: pointer; }
.lc-dg-cverb:hover, .lc-dg-cverb:focus-visible { background: #dbeafe; border-color: #0066cc; outline: 2px solid #0066cc; outline-offset: 1px; }
.lc-dg-cverb.lc-dg-off { color: #64748b; background: #f8fafc; border-color: #e2e8f0; cursor: not-allowed; }
.lc-dg-card-fold { margin-top: .25em; font-size: .92em; }
.lc-dg-card-fold > summary { cursor: pointer; color: #0b4f99; width: max-content; border-radius: 4px; }
.lc-dg-card-fold > summary:focus-visible { outline: 2px solid #0066cc; outline-offset: 1px; }
.lc-dg-card-fold a { color: #0b4f99; }
@keyframes lc-dg-colflash { 0% { box-shadow: 0 0 0 4px color-mix(in srgb, #0066cc 45%, transparent); } 100% { box-shadow: none; } }
.lc-dg-col-flash { animation: lc-dg-colflash 1.4s ease-out; }
.lc-dg-card-moves { display: flex; justify-content: space-between; margin-top: .2em; }
.lc-dg-cmove { border: 1px solid transparent; background: none; color: #0066cc; font: inherit; font-size: 1.15em; line-height: 1; padding: 0 .4em .1em;
  border-radius: 6px; cursor: pointer; }
.lc-dg-cmove:hover, .lc-dg-cmove:focus-visible { background: #eff6ff; border-color: #bfdbfe; }
.lc-dg-cmove.lc-dg-off { color: #cbd5e1; }
.lc-dg-cmove-none { display: inline-block; width: 1em; }
.lc-dg-card-dragging { opacity: .4; }
/* 🕸 A GRID AS A GRAPH (Michel, 2026-12-24, "Go elastic graph"): each row a link */
.lc-dg-graph { position: relative; border: 1px solid #e2e8f0; border-radius: 10px; background: #fafafa; overflow: hidden; }
.lc-dg-graph svg { display: block; width: 100%; }
.lc-dg-graph .lc-sm-edge { stroke: #9ca3af; }
.lc-dg-gcap { display: block; border: 0; background: none; color: #475569; font: inherit; font-size: .85em; text-align: left; margin: 0; padding: 2.4em .1em .4em; }
button.lc-dg-gcap { cursor: pointer; border-radius: 4px; }
button.lc-dg-gcap:hover, button.lc-dg-gcap:focus-visible { color: #0b4f99; text-decoration: underline; }
.lc-dg-titled .lc-dg-gcap { padding-top: .5em; }
/* 📅 the calendar: a month, or a typical week; in a narrow box a day is its number and dots.
   LIGHT, AS OPPOSED TO HEAVY (Michel, 2026-12-27): one hairline between weeks, no boxes, a row is
   a dot and its name, the buttons are words; the picked day is a tint */
.lc-dg-gcap.lc-dg-cnav { display: flex; flex-wrap: wrap; align-items: center; gap: .15em; }
.lc-dg-cnav b { min-width: 5.2em; color: #1f2937; font-size: 1.15em; font-weight: 600; }
.lc-dg-cnav button { border: 0; border-radius: 6px; background: none; color: #475569; font: inherit; min-width: 28px; min-height: 28px; padding: 0 .5em; cursor: pointer; }
.lc-dg-cnav button:hover { background: #f1f5f9; }
.lc-dg-cnav button:focus-visible, .lc-dg-cday button:focus-visible { outline: 2px solid #0066cc; outline-offset: -1px; }
.lc-dg-czones { margin-left: auto; }
.lc-dg-czones button[aria-pressed="true"] { color: #0b4f99; font-weight: 600; }
.lc-dg-cal { container-type: inline-size; }
.lc-dg-cgrid { display: grid; grid-template-columns: repeat(7, minmax(0, 1fr)); }
.lc-dg-chead { color: #64748b; font-size: .78em; padding: .2em .55em; }
.lc-dg-cday { position: relative; border-top: 1px solid #eef2f6; min-height: 3.4em; padding: .15em .1em .3em; display: flex; flex-direction: column; min-width: 0; }
.lc-dg-cdn { align-self: flex-start; border: 0; background: none; font: inherit; font-size: .8em; color: #64748b; min-width: 24px; min-height: 24px; padding: 0 .4em; border-radius: 999px; line-height: 24px; text-align: center; box-sizing: border-box; }
button.lc-dg-cdn { cursor: pointer; color: #1f2937; font-weight: 600; }
.lc-dg-cday[aria-current] .lc-dg-cdn { background: #0066cc; color: #fff; }
.lc-dg-cday.lc-dg-con { background: #f5f9ff; border-radius: 6px; }
.lc-dg-cchip { display: block; width: 100%; box-sizing: border-box; border: 0; background: none; border-radius: 4px; color: #1f2937; font: inherit; font-size: .8em; line-height: 24px; text-align: left; padding: 0 .3em; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; cursor: pointer; min-height: 24px; flex: none; }
.lc-dg-cchip::before { content: ""; display: inline-block; width: 6px; height: 6px; border-radius: 50%; margin-right: .4em; vertical-align: middle; background: var(--lc-day, #94a3b8); }
.lc-dg-cchip small { color: #64748b; font-size: 1em; }
.lc-dg-cchip:hover, .lc-dg-cmore:hover { background: #f1f5f9; }
.lc-dg-cchip[aria-pressed="true"] { color: #0b4f99; font-weight: 600; }
.lc-dg-cmore { border: 0; border-radius: 4px; background: none; color: #64748b; font: inherit; font-size: .78em; text-align: left; padding: 0 .3em 0 1.3em; min-height: 24px; cursor: pointer; }
.lc-dg-cal ~ .lc-dg-glist .lc-dg-gitem { border-color: transparent; margin: 0; padding: .35em .5em; box-shadow: none; }
.lc-dg-cal ~ .lc-dg-glist .lc-dg-gitem.lc-dg-selected { background: #f5f9ff; }
.lc-dg-cal ~ .lc-dg-glist .lc-dg-gitem:hover, .lc-dg-cal ~ .lc-dg-glist .lc-dg-gitem:focus-visible { border-color: #0066cc; }
.lc-dg-cal ~ .lc-dg-ghead { padding-left: .55em; }
/* 📅 by the hour: a column per day, the hours down the side; the month beside it when both are shown */
.lc-dg-cboth { display: flex; gap: .9em; align-items: flex-start; }
.lc-dg-cboth > .lc-dg-cgrid { flex: 1.5; min-width: 0; }
.lc-dg-cboth > .lc-dg-chbox { flex: 1; min-width: 0; }
.lc-dg-chbox { position: relative; }
.lc-dg-chours { overflow: auto; border: 1px solid #e2e8f0; border-radius: 8px; background: #fff; position: relative; overscroll-behavior: contain; }
.lc-dg-chrow { display: grid; grid-template-columns: 3.1em repeat(var(--lc-days, 1), minmax(0, 1fr)); min-width: calc(3.1em + var(--lc-days, 1) * 5.2em); }   /* one width for the names and the hours, whatever they hold */
.lc-dg-chtop { position: sticky; top: 0; z-index: 3; background: #fff; border-bottom: 1px solid #e2e8f0; }
.lc-dg-chtop > div { padding: .25em .3em; min-width: 0; font-size: .85em; border-left: 1px solid #eef2f6; }
.lc-dg-chtop > div[aria-current] b { color: #0066cc; }
.lc-dg-chtop > div:first-child, .lc-dg-chside { position: sticky; left: 0; z-index: 2; background: #fff; border: 0; }
.lc-dg-chside i { display: block; height: 40px; box-sizing: border-box; font: normal .72em/1 system-ui, sans-serif; color: #64748b; text-align: right; padding-right: .5em; }
.lc-dg-chside i span { position: relative; top: -.5em; }
.lc-dg-chday { position: relative; height: 960px; border-left: 1px solid #eef2f6; background: repeating-linear-gradient(#eef2f6 0 1px, transparent 1px 40px); }
.lc-dg-cev { position: absolute; box-sizing: border-box; overflow: hidden; border: 1px solid #fff; border-left: 4px solid var(--lc-day, #94a3b8); border-radius: 5px; background: color-mix(in srgb, var(--lc-day, #94a3b8) 14%, #fff); color: #1f2937; font: inherit; font-size: .78em; line-height: 1.25; text-align: left; padding: .15em .3em; cursor: pointer; min-height: 24px; display: flex; flex-direction: column; align-items: flex-start; justify-content: flex-start; }
.lc-dg-cev small { color: #475569; font-size: .95em; }
.lc-dg-cev.lc-dg-cthin { flex-direction: row; gap: .4em; align-items: center; padding: 0 .3em; white-space: nowrap; }
.lc-dg-cev[aria-pressed="true"] { outline: 2px solid #0066cc; outline-offset: -1px; z-index: 1; }
.lc-dg-cev:focus-visible { outline: 3px solid #0066cc; z-index: 1; }
/* what the hours in sight leave out: how many rows above, below or beside; a tap goes there */
.lc-dg-cfar { position: absolute; z-index: 4; transform: translateX(-50%); min-width: 32px; height: 24px; box-sizing: border-box; padding: 0 .5em; border: 1px solid #fff; border-radius: 12px; background: #0b4f99; color: #fff; font: 600 12px/1 system-ui, sans-serif; white-space: nowrap; cursor: pointer; }
.lc-dg-cfar[data-far="left"] { transform: none; }
.lc-dg-cfar[data-far="right"] { transform: translateX(-100%); }
.lc-dg-cfar:focus-visible { outline: 3px solid #0066cc; outline-offset: 2px; }
.lc-dg-cmoving .lc-dg-cfar { pointer-events: none; }
/* a row being moved from a day to another */
.lc-dg-cal [data-grab] { cursor: grab; -webkit-touch-callout: none; -webkit-user-select: none; user-select: none; }
.lc-dg-cal.lc-dg-cmoving { cursor: grabbing; }
.lc-dg-cal .lc-dg-cgrabbed { opacity: .4; }
.lc-dg-cal .lc-dg-cover { background-color: #dbeafe; border-radius: 6px; }
/* ➰ the arrows between days: faint until their row is picked; back in time is red and dashed */
.lc-dg-cal { position: relative; }
.lc-dg-carrows { position: absolute; left: 0; top: 0; z-index: 3; pointer-events: none; overflow: visible; }
.lc-dg-carrows g { color: #0b4f99; opacity: .6; }
.lc-dg-carrows path { fill: none; stroke: currentColor; stroke-width: 1.8; }
.lc-dg-carrows path.lc-dg-chalo { stroke: #fff; stroke-width: 5; }
.lc-dg-carrows polygon { fill: currentColor; }
.lc-dg-carrows g[data-back] { color: #b91c1c !important; opacity: 1; }
.lc-dg-carrows g[data-back] path:not(.lc-dg-chalo) { stroke-dasharray: 5 4; stroke-width: 2.4; }
.lc-dg-csome g:not([data-back]) { opacity: .22; }
.lc-dg-csome g.lc-dg-clit { opacity: 1; }
.lc-dg-csome g.lc-dg-clit path:not(.lc-dg-chalo) { stroke-width: 2.8; }
.lc-dg-chint { position: absolute; left: 2px; right: 2px; z-index: 2; box-sizing: border-box; border: 2px dashed #0066cc; border-radius: 5px; background: rgba(219, 234, 254, .7); color: #0b4f99; font: 600 .75em/1.2 system-ui, sans-serif; padding: .1em .3em; pointer-events: none; }
.lc-dg-cnav button[aria-disabled="true"] { opacity: .35; cursor: default; }
/* ☷ a row as the page's own form, one at a time: the grid already frames it */
.lc-dg-fview .lc-form { margin: 0; border: 0; border-radius: 0; }
.lc-datagrid.lc-dg-titled .lc-dg-fview .lc-form-title { display: none; }
.lc-dg-fview .ag-root-wrapper { border-width: 1px 0 0; border-color: #eef2f6; }
.lc-dg-fview ~ .lc-dg-ghead { display: none; }
/* ▶ the show's own hands, there while it plays: pause, a slider, the pace */
.lc-dg-pbar { position: sticky; bottom: 0; z-index: 3; display: flex; align-items: center; gap: .3em; padding: .2em .4em; background: #fff; border-top: 1px solid #eef2f6; }
.lc-dg-pbar button { border: 0; border-radius: 6px; background: none; color: #475569; font: inherit; font-size: .85em; min-width: 2.6em; min-height: 28px; cursor: pointer; }
.lc-dg-pbar button:hover { background: #f1f5f9; }
.lc-dg-pbar button:focus-visible, .lc-dg-pbar input:focus-visible { outline: 2px solid #0066cc; outline-offset: -1px; }
.lc-dg-pbar input { flex: 1; min-width: 0; height: 24px; margin: 0; accent-color: #0066cc; }
.lc-dg-pbar .lc-dg-wide { font-size: 1.1em; }
/* 🎬 THE IMMERSIVE WALK: the map takes the whole screen, each stop's picture and words beside it,
   or under it on a phone */
.lc-datagrid.lc-dg-immersed { position: fixed; inset: 0; z-index: 3000; width: 100vw; height: 100vh; height: 100dvh; max-width: none; max-height: none; margin: 0; padding: 0; border: 0; border-radius: 0; background: #0f172a; overflow: hidden; }
.lc-dg-immersed > .lc-datagrid-title { display: none; }
.lc-datagrid.lc-dg-immersed > .lc-dg-body, .lc-datagrid.lc-dg-immersed:not(.lc-dg-titled) { display: flex; flex-direction: column; height: 100%; min-height: 0 !important; margin: 0; padding: 0; position: relative; box-sizing: border-box; }
.lc-datagrid.lc-dg-immersed:not(.lc-dg-titled) { position: fixed; }
.lc-dg-immersed .lc-dg-corner, .lc-dg-immersed .lc-dg-gcap, .lc-dg-immersed .lc-dg-vgrip, .lc-dg-immersed .lc-dg-ghead, .lc-dg-immersed .lc-dg-glist, .lc-dg-immersed .lc-dg-gnote { display: none; }
.lc-dg-immersed .lc-dg-map { flex: 1; height: auto !important; min-height: 0; border: 0; border-radius: 0; }
.lc-dg-immersed .lc-dg-pbar { position: relative; padding: .4em .8em calc(.4em + env(safe-area-inset-bottom)); border: 0; }
.lc-dg-immersed .lc-dg-pbar button { min-width: 44px; min-height: 44px; }
.lc-dg-story { position: absolute; z-index: 4; right: 20px; top: 50%; transform: translateY(-50%); width: min(380px, 38vw); touch-action: pan-y; }
.lc-dg-story article { max-height: calc(100vh - 140px); overflow: auto; background: #fff; border-radius: 14px; box-shadow: 0 10px 36px rgba(15,23,42,.35); color: #1f2937; animation: lc-dg-tell .7s cubic-bezier(.2,.8,.2,1) both; animation-delay: .5s; }
.lc-dg-story figure { margin: 0; }
.lc-dg-story img { display: block; width: 100%; max-height: 42vh; object-fit: cover; }
.lc-dg-story figcaption { font-size: .72em; color: #64748b; padding: .35em 1.4em 0; }
.lc-dg-story .lc-dg-told { padding: 1em 1.2em 1.1em; }
.lc-dg-story h3 { margin: 0; font-size: 1.25em; line-height: 1.25; border: 0; padding: 0; }
.lc-dg-story time { display: block; color: #64748b; font-size: .85em; margin: 0 0 .2em; }
.lc-dg-story p { margin: .6em 0 0; line-height: 1.5; }
@keyframes lc-dg-tell { from { opacity: 0; transform: translateX(40px); } to { opacity: 1; transform: none; } }
@media (max-width: 700px) {
  .lc-dg-story { left: 8px; right: 8px; top: auto; bottom: calc(66px + env(safe-area-inset-bottom)); transform: none; width: auto; }
  .lc-dg-immersed .lc-dg-map .maplibregl-ctrl-bottom-right { top: 0; left: 0; right: 52px; bottom: auto; display: flex; }   /* the map's credits, never under the card */
  .lc-dg-immersed .lc-dg-map:has(.lc-map-years) .maplibregl-ctrl-bottom-right { top: 40px; }
  .lc-dg-story article { max-height: 46vh; max-height: 46dvh; }
  .lc-dg-story img { max-height: 20vh; }
  .lc-dg-story .lc-dg-told { padding: .7em 1em .9em; }
  @keyframes lc-dg-tell { from { opacity: 0; transform: translateY(40px); } to { opacity: 1; transform: none; } }
}
@media (prefers-reduced-motion: reduce) { .lc-dg-story article { animation: none; } }
/* 🕰 THEN AND NOW: the old picture over the place it shows, melting into today's */
.lc-dg-thennow { position: absolute; z-index: 3; overflow: hidden; border-radius: 10px; background: #0f172a; box-shadow: 0 10px 40px rgba(15,23,42,.45); opacity: 0; transform: scale(.94); transition: opacity .9s, transform .9s cubic-bezier(.2,.8,.2,1); pointer-events: none; }
.lc-dg-thennow.lc-dg-seen { opacity: 1; transform: none; }
.lc-dg-thennow img { position: absolute; left: 0; top: 0; width: 100%; height: 100%; object-fit: cover; max-width: none; margin: 0; transform-origin: 0 0; }
.lc-dg-melt { display: flex; align-items: center; gap: .6em; margin: .7em 0 0; font-size: .85em; color: #475569; }
.lc-dg-melt input { flex: 1; min-width: 0; height: 28px; margin: 0; accent-color: #0066cc; }
.lc-dg-told small { display: block; margin: .5em 0 0; font-size: .72em; color: #64748b; }
@media (prefers-reduced-motion: reduce) { .lc-dg-thennow { transform: none; transition: none; } }
/* a row on its way from one view to the next */
.lc-dg-ghost { position: fixed; z-index: 900; box-sizing: border-box; pointer-events: none; overflow: hidden; background: #fff; border: 1px solid #cbd5e1; border-left: 4px solid var(--lc-day, #94a3b8); border-radius: 6px; color: #1f2937; font: 600 12px/20px system-ui, sans-serif; padding: 0 .4em; white-space: nowrap; box-shadow: 0 2px 8px rgba(15,23,42,.14); }
.lc-dg-cdots { display: none; gap: 3px; justify-content: center; pointer-events: none; }
.lc-dg-cdots i { width: 5px; height: 5px; border-radius: 50%; background: var(--lc-day, #94a3b8); }
@container (max-width: 560px) {
  .lc-dg-cboth { flex-direction: column; align-items: stretch; }
  .lc-dg-cday { min-height: 2.7em; align-items: center; }
  .lc-dg-chead { text-align: center; padding: .2em 0; }
  .lc-dg-cday .lc-dg-cchip, .lc-dg-cday .lc-dg-cmore { display: none; }
  .lc-dg-cdn { align-self: center; }
  button.lc-dg-cdn::after { content: ""; position: absolute; inset: 0; }   /* the whole day is the finger's */
  .lc-dg-cdots { display: flex; }
}
/* THE VIEW'S PANEL (Michel, 2026-12-24, "Go view button"): the four ways to see the rows, and what each stands on */
.lc-dg-menu.lc-dg-viewpanel { background: rgba(255, 255, 255, .8); backdrop-filter: blur(2px); -webkit-backdrop-filter: blur(2px); padding: .6em; width: max-content; max-width: calc(100vw - 16px); font-size: .9rem; }
.lc-dg-vrow { display: flex; flex-wrap: wrap; gap: .3em; }
.lc-dg-vrow button { flex: 1; display: flex; flex-direction: column; align-items: center; gap: .1em; border: 1px solid #cbd5e1; border-radius: 8px; background: rgba(255, 255, 255, .7); color: #334155; font: inherit; font-size: .85em; padding: .35em .6em; min-height: 3.2em; cursor: pointer; }
.lc-dg-vrow button i { font-style: normal; font-size: 1.35em; line-height: 1.1; }
.lc-dg-vrow button:hover, .lc-dg-viewpanel button:focus-visible, .lc-dg-viewpanel select:focus-visible { border-color: #0066cc; outline: 2px solid #0066cc; outline-offset: 1px; }
.lc-dg-vrow button[aria-pressed="true"] { border-color: #0066cc; background: #eff6ff; color: #0b4f99; font-weight: 600; }
.lc-dg-vset { display: grid; grid-template-columns: auto 1fr; gap: .4em .6em; align-items: center; margin-top: .6em; color: #334155; }
.lc-dg-vset select { font: inherit; padding: .3em .4em; border: 1px solid #cbd5e1; border-radius: 6px; background: #fff; color: #1f2937; min-width: 0; max-width: 17em; min-height: 2.2em; }
.lc-dg-vswap { grid-column: 2; justify-self: start; border: 1px solid #cbd5e1; border-radius: 999px; background: #fff; color: #0b4f99; font: inherit; padding: .2em .8em; min-height: 2em; cursor: pointer; }
/* ▥ stacked layers at most lines= high: the rest is reached sideways */
.lc-dg-stack.lc-dg-lined .lc-dg-col-body { display: block; overflow-x: auto; }
.lc-dg-lane { display: grid; gap: .45em; grid-template-columns: repeat(auto-fill, minmax(var(--lc-col-w, 13em), 1fr)); min-width: 100%; width: calc(var(--lc-per, 1) * (var(--lc-col-w, 13em) + .45em)); }
/* ▶ play: a row not there yet; one that just came */
.lc-dg-table tr.lc-dg-later { visibility: collapse; }
.lc-dg-card.lc-dg-later, .lc-dg-gitem.lc-dg-later { display: none; }
.lc-dg-mx .lc-dg-card.lc-dg-later { display: inline-block; visibility: hidden; }
.lc-dg-mx div.lc-dg-card.lc-dg-later { display: block; }
@keyframes lc-dg-come { from { background: #bfdbfe; opacity: .3; } }
.lc-dg-came { animation: lc-dg-come .6s ease-out; }
.lc-dg-cbtn.lc-dg-playbtn { opacity: .35; }
.lc-datagrid:hover .lc-dg-cbtn.lc-dg-playbtn, .lc-dg-cbtn.lc-dg-playbtn:focus-visible, .lc-dg-cbtn.lc-dg-playing { opacity: 1; }
.lc-dg-cbtn.lc-dg-playing { width: auto; border-radius: 999px; padding: 0 .7em; white-space: nowrap; border-color: #0066cc; background: #0066cc; color: #fff; font-weight: 600; font-variant-numeric: tabular-nums; }
@media (hover: none) { .lc-dg-cbtn.lc-dg-playbtn:not(.lc-dg-playing) { opacity: .6; } }
@media (prefers-reduced-motion: reduce) { .lc-dg-came { animation: none; } }
.lc-dg-cview { border: 1px solid #e2e8f0; border-radius: 10px; background: #fff; padding: .3em; }
.lc-dg-gnote { color: #64748b; font-size: .85em; margin: .4em 0 0; }
.lc-dg-ghead { font-weight: 600; margin: .6em 0 .3em; font-size: .9em; }
.lc-dg-glist { max-height: 13em; overflow-y: auto; padding: 2px; }
.lc-dg-gitem { display: flex; flex-wrap: wrap; align-items: baseline; gap: .15em .7em; width: 100%; text-align: left; font: inherit; font-size: .9em; color: inherit;
  background: #fff; border: 1px solid #e2e8f0; border-radius: 8px; padding: .4em .6em; margin-bottom: .3em; cursor: pointer; }
.lc-dg-gitem[hidden] { display: none; }
.lc-dg-gitem small { color: #64748b; font-size: .92em; }
.lc-dg-gitem:hover, .lc-dg-gitem:focus-visible { border-color: #0066cc; outline: none; }
.lc-dg-gitem.lc-dg-selected { border-color: #0066cc; box-shadow: 0 0 0 1px #0066cc; }
/* EMPTY COLUMNS FOLD (Michel, 2026-12-22: "[multiple] empty columns could be folded by default and
   unfolded on hovering, so we can see data", "Go folded columns"): while another column holds
   cards, each empty one is a thin strip, its name upright; hover, a tap, the keyboard or a card
   dragged onto it opens it. Never on a board with no card at all, nor in stacked rows. */
.lc-dg-col.lc-dg-col-empty { transition: flex-basis .16s ease .09s; overflow: hidden; }
.lc-dg-col-empty:focus-visible { outline: 2px solid #0066cc; outline-offset: 1px; }
.lc-dg-col-empty:not(:hover):not(:focus):not(.lc-dg-col-peek) { flex-basis: 2.5em; }
.lc-dg-col-empty:not(:hover):not(:focus):not(.lc-dg-col-peek) .lc-dg-col-n,
.lc-dg-col-empty:not(:hover):not(:focus):not(.lc-dg-col-peek) .lc-dg-col-body { display: none; }
.lc-dg-col-empty:not(:hover):not(:focus):not(.lc-dg-col-peek) .lc-dg-col-head { justify-content: center; padding: .45em 0; }
.lc-dg-col-empty:not(:hover):not(:focus):not(.lc-dg-col-peek) .lc-dg-chip { writing-mode: vertical-rl; padding: .6em 0; white-space: nowrap; max-height: 14em; overflow: hidden; text-overflow: ellipsis; }
@media (prefers-reduced-motion: reduce) { .lc-dg-col.lc-dg-col-empty { transition: none; } }
.lc-dg-col-ok { background: #eff6ff; border-color: #93c5fd; }
.lc-dg-col-over { background: #dbeafe; border-color: #0066cc; }
.lc-dg-col-no { opacity: .45; }
@keyframes lc-dg-land { 0% { box-shadow: 0 0 0 3px color-mix(in srgb, #0066cc 35%, transparent); } 100% { box-shadow: 0 1px 2px rgba(15,23,42,.08); } }
.lc-dg-card-landed { animation: lc-dg-land 1.1s ease-out; }
/* ▥ THE COLUMNS STACKED (stack=): each one a full-width row, its cards side by side; indent= steps the rows in */
.lc-dg-cols.lc-dg-stack { flex-direction: column; align-items: stretch; overflow-x: visible; scroll-snap-type: none; }
.lc-dg-stack > .lc-dg-col { flex: 0 0 auto; }
.lc-dg-stack > .lc-dg-col { margin-left: calc(var(--lc-in-l, 0%) * var(--lc-squeeze, 1)); margin-right: calc(var(--lc-in-r, 0%) * var(--lc-squeeze, 1)); }
.lc-dg-stack .lc-dg-col-body { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, var(--lc-col-w, 13em)), 1fr)); overflow-y: visible; }
@media (max-width: 640px) { .lc-dg-stack { --lc-squeeze: .35; } }
/* ▦ THE MATRIX (Michel, 2026-12-22: "a matrix view as an extension of the columns view, where the
   dimensions can also be chosen dynamically … criterion x company = rating"): by="criterion, company"
   — the first field makes the columns, the second the rows, a cell holds the cards at the crossing.
   One field left to show = a small mark instead of a card. Heads stay in sight; an empty cell shows. */
.lc-dg-mxbox { overflow: auto; padding: 0 .1em .4em; margin-top: 2.2em; }
.lc-dg-titled .lc-dg-mxbox { margin-top: .4em; }
.lc-dg-mx { border-collapse: separate; border-spacing: 3px; }
.lc-dg-mx th { position: sticky; background: #fff; z-index: 1; font-weight: 600; font-size: .92em; text-align: left; vertical-align: bottom; padding: .25em .35em; }
.lc-dg-mx thead th { top: 0; }
.lc-dg-mx tbody th { left: 0; vertical-align: middle; min-width: 7em; max-width: 13em; }
.lc-dg-mx thead th:first-child { left: 0; z-index: 2; }
.lc-dg-mx .lc-dg-col-n { margin-left: .4em; }
.lc-dg-mx .lc-dg-mcell { background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 8px; padding: .3em; vertical-align: top; min-width: var(--lc-col-w, 13em); }
.lc-dg-mx .lc-dg-mcell.lc-dg-mnone { background: #fff7ed; border: 1px dashed #fdba74; }
.lc-dg-mx .lc-dg-mcell .lc-dg-card + .lc-dg-card { margin-top: .4em; }
.lc-dg-mx.lc-dg-marks thead th { max-width: 8em; min-width: 3.6em; font-size: .82em; overflow-wrap: break-word; text-align: center; }
.lc-dg-mx.lc-dg-marks thead th:first-child { text-align: left; }
.lc-dg-mx.lc-dg-marks .lc-dg-mcell { min-width: var(--lc-col-w, 3.6em); text-align: center; vertical-align: middle; padding: .15em; }
.lc-dg-mark { display: inline-block; min-width: 2.4em; padding: .15em .4em; border-radius: 6px; border: 1px solid transparent; cursor: pointer; }
.lc-dg-mark:focus-visible { outline: 2px solid #0066cc; outline-offset: 1px; }
@media (max-width: 640px) { .lc-dg-mx tbody th { min-width: 5.5em; max-width: 7.5em; overflow-wrap: anywhere; } }
.lc-dg-mcell.lc-dg-col-ok { background: #eff6ff; border: 1px solid #93c5fd; }
.lc-dg-mcell.lc-dg-col-over { background: #dbeafe; border-color: #0066cc; }
@media (max-width: 640px) { .lc-dg-col { flex-basis: 85%; } .lc-dg-cols { scroll-snap-type: x mandatory; } }
@media (prefers-reduced-motion: reduce) { .lc-dg-card-landed { animation: none; } }
@media (hover: none) { .lc-dg-cbtn.lc-dg-findbtn { opacity: .6; } }
.lc-dg-frow th { padding: 2px 4px; background: #f8fafc; }
.lc-dg-fbar { display: flex; align-items: center; gap: .25em; }
.lc-dg-barbtn { flex: none; font: inherit; font-size: .8em; line-height: 1; padding: .2em .35em; border: 1px solid #cbd5e1; border-radius: 5px; background: #fff; color: #94a3b8; cursor: pointer; }
.lc-dg-barbtn[aria-pressed="true"] { background: #dbeafe; border-color: #2563eb; color: #1d4ed8; }
@media (pointer: coarse) { .lc-dg-barbtn { min-width: 32px; min-height: 32px; } }
.lc-dg-finput { width: 100%; min-width: 3em; box-sizing: border-box; font: inherit; font-size: .85em; font-weight: normal; padding: .15em .35em; border: 1px solid #cbd5e1; border-radius: 5px; }
.lc-dg-cbtn.lc-dg-filesave.lc-dg-saving { opacity: .6; cursor: progress; }
.lc-dg-cbtn.lc-dg-filesave[disabled]:not(.lc-dg-saving), .lc-dg-cbtn.lc-dg-filesave[disabled]:not(.lc-dg-saving):hover { opacity: .35; cursor: default; border-color: #c7d2e0; color: #475569; background: #fff; }
.lc-dg-cbtn.lc-dg-filesave.lc-dg-saved { border-color: #bbf7d0; color: #16a34a; }
.lc-dg-cbtn.lc-dg-filesave.lc-dg-pending { position: relative; border-color: #f59e0b; background: #fffbeb; }
.lc-dg-cbtn.lc-dg-filesave.lc-dg-pending::after { content: ""; position: absolute; top: -2px; right: -2px; width: 7px; height: 7px; border-radius: 50%; background: #f59e0b; }
.lc-dg-cbtn.lc-dg-st-ok { color: #16a34a; border-color: #bbf7d0; }
/* live tables: the line's mark, always shown — green holds, grey is down (Michel, 2026-10-20) */
.lc-dg-cbtn.lc-dg-live { border: 0; background: transparent; cursor: default; font-size: .8em; }
.lc-dg-cbtn.lc-dg-live.lc-dg-live-on { color: #16a34a; }
.lc-dg-cbtn.lc-dg-live.lc-dg-live-off { color: #9ca3af; }
.lc-dg-cbtn.lc-dg-st-dirty { color: #b45309; border-color: #fcd34d; }
.lc-dg-cbtn.lc-dg-st-saving { color: #0066cc; }
.lc-dg-cbtn.lc-dg-st-saving span { display: inline-block; animation: lc-dg-spin 1s linear infinite; }
.lc-dg-cbtn.lc-dg-st-error { color: #b91c1c; border-color: #fca5a5; background: #fef2f2; }
@keyframes lc-dg-spin { to { transform: rotate(360deg); } }
.lc-datagrid.lc-dg-cornered:not(.lc-dg-titled) .lc-dg-body, .lc-datagrid.lc-dg-cornered:not(.lc-dg-titled) > .lc-dg-scroll,
.lc-datagrid.lc-dg-cornered:not(.lc-dg-titled) > table { margin-top: 2.1em; }
.lc-dg-table td.lc-dg-typed.lc-dg-typing { background: #fff; outline: 2px solid #0066cc; outline-offset: -2px; cursor: text; }
.lc-dg-table td.lc-dg-refcell { cursor: pointer; white-space: nowrap; position: relative; padding-right: 1.6em; }
.lc-dg-table td.lc-dg-refcell .lc-dg-caret { position: absolute; right: .55em; top: 50%; transform: translateY(-62%); margin: 0; }
.lc-dg-table td.lc-dg-refcell:hover .lc-dg-caret { color: #0066cc; }
/* ☷ a referenced object's card (2026-12-07) */
.lc-dg-refopen { font: inherit; font-size: .8em; line-height: 1; margin-left: .35em; padding: .1em .3em; border: 1px solid #c7d2e0; border-radius: .5em; background: #fff; color: #475569; cursor: pointer; opacity: .35; vertical-align: middle; }
tr:hover .lc-dg-refopen, .lc-dg-card:hover .lc-dg-refopen, .lc-dg-refopen:focus-visible { opacity: 1; }
.lc-dg-refopen:hover { border-color: #0066cc; color: #0066cc; background: #eff6ff; }
@media (hover: none) { .lc-dg-refopen { opacity: .6; } }
.lc-refcard { margin: .5em 0 0 1.2em; border-left: 3px solid #bfdbfe; padding-left: .6em; }
.lc-refcard .lc-form { margin: 0; }
.lc-form-close { margin-left: auto; font: inherit; font-size: 1em; line-height: 1; padding: .15em .4em; border: 1px solid transparent; border-radius: .4em; background: none; color: #64748b; cursor: pointer; }
.lc-form-meta + .lc-form-close { margin-left: .3em; }
.lc-form-close:hover, .lc-form-close:focus-visible { border-color: #c7d2e0; color: #0f172a; background: #fff; }
.lc-dg-refmenu { max-height: 16em; overflow-y: auto; }
.lc-dg-refmenu .lc-dg-cur { background: #eff6ff; font-weight: 600; }
.lc-dg-refsearch { display: block; width: calc(100% - .8em); margin: .3em .4em; font: inherit; padding: .25em .45em; border: 1px solid #cbd5e1; border-radius: 6px; box-sizing: border-box; }
.lc-dg-pick { font: inherit; font-size: .95em; border: 1px solid #d1d5db; border-radius: 4px; background: #fff; padding: .1em .3em; }
.lc-dg-menu { position: absolute; z-index: 1000; background: #fff; border: 1px solid #d1d5db; border-radius: 8px; box-shadow: 0 6px 18px rgba(0,0,0,.14); padding: .25em; min-width: 11em; }
.lc-dg-verb { display: flex; justify-content: space-between; gap: 1em; width: 100%; text-align: left; background: none; border: 0; padding: .4em .7em; cursor: pointer; font: inherit; color: #111827; border-radius: 5px; }
.lc-dg-verb:hover { background: #f3f4f6; }
.lc-dg-verb small { color: #6b7280; }
.lc-dg-verb.lc-dg-off { color: #9ca3af; }
.lc-dg-verb.lc-dg-off small { color: #c4c7cc; }
.lc-dg-verb.lc-dg-danger { color: #b91c1c; border-top: 1px solid #eee; border-radius: 0 0 5px 5px; }
.lc-dg-btn { font: inherit; font-size: .85em; font-weight: 500; padding: .35em 1em; border-radius: 6px; border: 1px solid #0066cc; background: #fff; color: #0066cc; cursor: pointer; }
.lc-dg-btn:hover:not(:disabled) { background: #eff6ff; }
.lc-dg-btn:disabled { opacity: .45; cursor: default; }
.lc-dg-reload { float: right; font: inherit; font-size: 1em; line-height: 1; padding: .1em .45em; border-radius: 6px;
  border: 1px solid #cbd5e1; background: #fff; color: #0066cc; cursor: pointer; }
.lc-dg-reload:hover { background: #eff6ff; border-color: #0066cc; }
.lc-ds-key { display: flex; flex-wrap: wrap; gap: .5em; align-items: center; margin: .6em 0; padding: .55em .8em;
  border: 1px dashed #93c5fd; border-radius: 8px; background: #f8fbff; font-size: .9em; color: #1e3a8a; }
.lc-ds-key input { flex: 1 1 16em; font: inherit; padding: .3em .5em; border: 1px solid #cbd5e1; border-radius: 6px; }
.lc-ds-key button { font: inherit; font-weight: 500; padding: .3em 1em; border-radius: 6px; border: 1px solid #0066cc; background: #0066cc; color: #fff; cursor: pointer; }
.lc-dg-unl { display: flex; flex-wrap: wrap; align-items: center; gap: .4em .6em; margin-top: .4em; font-size: .9em; }
.lc-dg-unl textarea.lc-dg-unl-sql { flex: 1 1 100%; font: .8em ui-monospace, SFMono-Regular, Menlo, monospace; border: 1px solid #c7d2e0; border-radius: 6px; padding: .4em; }
.lc-dg-unl code { user-select: all; }
.lc-dg-unl input { font: inherit; padding: .2em .4em; border: 1px solid #cbd5e1; border-radius: 4px; min-width: 12em; }
.lc-dg-unl-me { background: none; border: 0; color: #2563eb; cursor: pointer; font: inherit; padding: 0; text-decoration: underline; }
.lc-dg-unl-note { color: #64748b; }
.lc-dg-struct { color: #b45309 !important; opacity: 1 !important; }
.lc-dg-struct b, .lc-dg-tidy b { font-size: .7em; margin-left: 1px; }
.lc-struct-btn.lc-struct-tidyonly { background: #e2e8f0; color: #334155; }
.lc-struct-btn.lc-struct-idle { background: transparent; color: #94a3b8; padding: .1em .4em; }
.lc-struct-btn.lc-struct-idle:hover { color: #f8fafc; }
.lc-struct-panel .lc-struct-tidy { list-style: none; margin-left: 0; }
.lc-struct-btn { margin-left: auto; border: 0; border-radius: 999px; padding: .15em .7em; font: inherit; font-size: .85em; cursor: pointer; background: #fef3c7; color: #92400e; }
.lc-struct-btn.lc-struct-many { background: #fde68a; }
.lc-struct-panel { position: fixed; z-index: 1000; left: 50%; top: 18%; transform: translateX(-50%); width: min(440px, calc(100vw - 32px)); max-height: 70vh; overflow: auto;
  background: #fff; color: #1e293b; border: 1px solid #cbd5e1; border-radius: 12px; box-shadow: 0 18px 50px rgba(15,23,42,.25); padding: 1em 1.2em; font-size: .95em; }
.lc-struct-panel h4 { margin: 0 0 .6em; }
.lc-struct-panel ol, .lc-struct-panel ul { margin: .2em 0 .8em 1.2em; padding: 0; }
.lc-struct-nudge { color: #92400e; }
.lc-struct-note { color: #475569; font-size: .9em; }
.lc-struct-btns { display: flex; gap: .6em; justify-content: flex-end; }
.lc-struct-btns button { border-radius: 8px; padding: .4em .9em; font: inherit; cursor: pointer; border: 1px solid #cbd5e1; background: #fff; }
.lc-struct-btns .lc-struct-apply { background: #0066cc; border-color: #0066cc; color: #fff; }
.lc-dg-say { margin-top: .4em; padding: .35em .7em; border-radius: 6px; background: #fff7ed; color: #9a3412; border: 1px solid #fed7aa; font-size: .9em; }

/* ── button ─────────────────────────────────────────── */
.lc-button { display: inline-block; background: #0066cc; color: #fff; border: none; border-radius: 6px; padding: 0.4em 1.1em; font-size: 0.88em; font-weight: 500; cursor: pointer; margin: 0.5em 0; }
.lc-button:hover { background: #0052a3; }
.lc-button[data-color="muted"]   { background: #9ca3af; }
.lc-button[data-color="danger"]  { background: #ef4444; }
.lc-button[data-color="success"] { background: #22c55e; }
.lc-dbx { font-size: 0.85em; color: #6b7280; border: 1px dashed #d1d5db; border-radius: 8px; padding: 6px 10px; margin: 6px 0 10px; display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }
.lc-dbx input { flex: 1 1 220px; font-family: monospace; font-size: 0.95em; padding: 4px 6px; border: 1px solid #cbd5e1; border-radius: 6px; }
.lc-dbx button { font-size: 0.9em; padding: 3px 10px; border: 1px solid #cbd5e1; border-radius: 6px; background: #fff; cursor: pointer; }
.lc-dbx .lc-dbx-ok { color: #166534; }
.lc-dbx .lc-dbx-err { color: #b91c1c; }
</style>

<script>
(function () {

  var _lcSiteRepo = {{ site.github.repository_nwo | default: "" | jsonify }};
  window.lcDerivedClass = window.lcDerivedClass || function (m) {
    return !!(m && m.src && (window.lcQueryOut || {})[m.src]);
  };
  window.lcDatasets = window.lcDatasets || {};
  window.lcDatasetListeners = window.lcDatasetListeners || {};

  /* ── async dataset registration ─────────────────── */
  if (!window.lcSetDataset) {
    window.lcSetDataset = function (id, data) {
      window.lcDatasets[id] = data;
      /* A LISTENER DIES WITH ITS PART. A pad re-renders its preview on every
         pause in typing; each new grid, chart or class added a listener and
         the replaced ones kept repainting off-screen — one more per pause, the
         freeze growing with it (Michel, 2026-10-16: "typing is slow"). A
         listener tagged with its element (_lcEl) is dropped once that element
         has left the page. */
      var L = window.lcDatasetListeners[id] || [];
      var live = L.filter(function (fn) {
        var e = fn._lcEl;
        if (!e) return true;
        if (e.isConnected) { fn._lcSeen = 1; return true; }
        return !fn._lcSeen;
      });
      if (live.length !== L.length) window.lcDatasetListeners[id] = live;
      live.forEach(function (fn) { try { fn(data); } catch (e) {} });
    };
  }
  /* what a class's grid says when a verb or an edit is refused: one line
     under every grid bound to that class, gone after a few seconds */
  /* ONE PICKLIST (Michel, 2026-10-18: "in the form, the picklist for dogs
     is the old style"): the grid's reference cells and the form's use the
     same roomy list — a — to clear, a 🔍 when long, the current one marked */
  window.lcPickMenu = function (anchor, items, onPick, onClose) {
    var open = document.querySelector(".lc-dg-refmenu");
    if (open) { var same = open._lcFor === anchor; open._lcClose(); if (same) return; }
    var esc2 = function (t) { return String(t == null ? "" : t).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); };
    var menu = document.createElement("div");
    menu.className = "lc-dg-menu lc-dg-refmenu";
    menu._lcFor = anchor;
    menu.setAttribute("role", "listbox");
    menu.innerHTML = (items.length > 8 ? "<input class='lc-dg-refsearch' type='search' placeholder='🔍 find' aria-label='find'>" : "")
      + "<button type='button' class='lc-dg-verb' data-obj=''><span>—</span></button>"
      + items.map(function (it) {
          return "<button type='button' class='lc-dg-verb" + (it.cur ? " lc-dg-cur" : "") + "' role='option' data-obj='" + esc2(it.v) + "'>"
            + "<span>" + esc2(it.label) + "</span></button>";
        }).join("");
    var rc = anchor.getBoundingClientRect();
    menu.style.minWidth = Math.max(rc.width, 180) + "px";
    menu.style.left = (Math.max(4, Math.min(rc.left, window.innerWidth - Math.max(rc.width, 180) - 8)) + window.scrollX) + "px";
    menu.style.top = (rc.bottom + window.scrollY) + "px";
    var closed = false;
    menu._lcClose = function () {
      if (closed) return; closed = true;
      if (menu.parentNode) menu.parentNode.removeChild(menu);
      document.removeEventListener("click", outside, true);
      if (onClose) onClose();
    };
    var outside = function (e) { if (!menu.contains(e.target)) menu._lcClose(); };
    document.body.appendChild(menu);
    var find = menu.querySelector(".lc-dg-refsearch");
    if (find) {
      find.addEventListener("input", function () {
        var q = find.value.toLowerCase();
        menu.querySelectorAll("button[data-obj]").forEach(function (b) { b.hidden = q && b.textContent.toLowerCase().indexOf(q) < 0; });
      });
      find.focus();
    }
    menu.querySelectorAll("button[data-obj]").forEach(function (b) {
      b.addEventListener("click", function (ev) {
        ev.stopPropagation();
        var v = b.getAttribute("data-obj");
        menu._lcClose();
        onPick(v);
      });
    });
    setTimeout(function () { document.addEventListener("click", outside, true); }, 0);
    return menu;
  };
  /* ☷ A REFERENCED OBJECT'S CARD, UNDER (Michel, 2026-12-07: "go ref card and for the grid
     too, for all referenced columns, regardless if it's the current master or not … flexible,
     open, and let's us learn"). The same card a page writes, fed ONE object on its own
     channel: it follows the row its opener follows, repaints when its class moves, and
     its own references open the next one under it — a chain, never a tree. One per
     opener; the same ☷ again closes it. */
  var _lcRefN = 0;
  /* ✕ ON A CARD THAT WAS OPENED, NOT WRITTEN (Michel, 2026-12-07: "a form open this way
     (dynamically) should be able to be closed also directly instead of having necessarily
     to look how and where it was open") — the ☷ card and a referenced object's card */
  window.lcCardClose = function (hold, onClose) {
    var bar = hold.querySelector(".lc-form-title");
    if (!bar || bar.querySelector(":scope > .lc-form-close")) return;
    var x = document.createElement("button");
    x.type = "button"; x.className = "lc-form-close"; x.textContent = "✕";
    x.title = "close this card"; x.setAttribute("aria-label", "close this card");
    x.addEventListener("click", function (e) { e.stopPropagation(); onClose(); });
    bar.appendChild(x);
  };
  window.lcRefCard = function (after, s) {
    var open = after._lcRefCard;
    if (open && open.isConnected) {
      var same = open._lcCol === s.col && open._lcObj === String(s.id);
      open.remove(); after._lcRefCard = null;
      if (same) return null;
    }
    var chan = "_lcref" + (++_lcRefN);
    var hold = document.createElement("div");
    hold.className = "lc-refcard";
    hold.setAttribute("data-ref", s.refCls);
    hold.setAttribute("data-col", s.col);
    hold._lcCol = s.col;
    var p = document.createElement("p");
    p.className = "form";
    p.setAttribute("master", chan);
    p.setAttribute("source", s.refCls);
    var a = document.createElement("a");
    a.href = "#"; a.textContent = s.refCls;
    p.appendChild(a); hold.appendChild(p);
    after.parentNode.insertBefore(hold, after.nextSibling);
    after._lcRefCard = hold;
    if (window.lcScanElement) window.lcScanElement(hold);
    window.lcCardClose(hold, function () { hold.remove(); if (after._lcRefCard === hold) after._lcRefCard = null; });
    var plural = function (w) { w = (window.lcPrettifyKey ? window.lcPrettifyKey(w) : w).toLowerCase();
      var odd = { criterion: "criteria", person: "people", child: "children", analysis: "analyses" };
      return odd[w] || (/[^aeiou]y$/.test(w) ? w.slice(0, -1) + "ies" : /(s|x|ch|sh)$/.test(w) ? w + "es" : w + "s"); };
    var show = function (id) {
      id = id == null ? "" : String(id);
      hold._lcObj = id;
      var r = ((window.lcDatasets || {})[s.refCls] || []).filter(function (x) { return String(x.obj) === id; })[0] || null;
      window.lcMasterDetail.publish(chan, r);
      /* its name, and how many point at it: an edit here moves them all */
      var lab = window.lcRefLabel ? window.lcRefLabel(s.refCls) : "obj";
      var n = s.cls ? ((window.lcDatasets || {})[s.cls] || []).filter(function (x) { return x && String(x[s.col]) === id; }).length : 0;
      var nm = hold.querySelector(".lc-form-name");
      if (nm && r) nm.textContent = s.refCls + " " + (r[lab] != null && r[lab] !== "" ? r[lab] : r.obj) + (n > 1 ? " · used by " + n + " " + plural(s.cls) : "");
    };
    show(s.id);
    /* it follows the row its opener follows (a replay of the last pick is not news) */
    var armed = false;
    if (s.chan) window.lcMasterDetail.subscribe(s.chan, function (row) {
      if (!armed || !hold.isConnected || after._lcRefCard !== hold) return;
      if (row && row[s.col] != null && row[s.col] !== "") show(row[s.col]);
    });
    armed = true;
    var moved = function () { if (hold.isConnected) show(hold._lcObj); };
    moved._lcEl = hold;
    (window.lcDatasetListeners[s.refCls] = window.lcDatasetListeners[s.refCls] || []).push(moved);
    return hold;
  };
  /* ONE DOOR for New, an edit and a verb: the page's runtime — or, when the
     class came through a link (lc://), the channel to the page that owns it
     (Michel, 2026-10-20). The grid and the form never knew the difference. */
  /* a class's transitions in the order they are declared (Michel, 2026-11-01:
     "the buttons and methods should appear in the order of their declaration")
     — the spec's torder; a dict's keys only when an older spec has none */
  /* A DRESSED STATE (Michel, 2026-11-01): State("sold:green:🏷️") — the chip
     wears the icon and a tint of the colour; the stored value stays "sold" */
  /* A DRESSED ENUM (Michel, 2026-12-06, "go enums"): the field's own dress, as a state's */
  /* 📏 A RULE'S PICK (Michel, 2026-12-06, "go rule"): Rule("contact.company ==
     pitch.company") on a class — the class's spec carries the rule's tree; a
     reference's pick list keeps a choice when the rule still holds with it
     picked. Paths walk the page's lists by their links; a side not known yet
     holds, as in Python (steps_runtime.md, _lc_rule_eval). */
  var lcRulePath = function (model, row, p) {
    var segs = String(p).split("."), m = model, cur = row;
    if (segs[0] === "self") segs.shift();
    for (var i = 0; i < segs.length; i++) {
      if (cur == null) return null;
      var f = m && m.fields ? m.fields[segs[i]] : null, v = cur[segs[i]];
      if (v == null || (f && f.ref && v === "")) return null;
      if (i === segs.length - 1) return v;
      if (!f || !f.ref || f.part) return null;
      var rows = (window.lcDatasets || {})[f.ref] || [];
      cur = null;
      for (var j = 0; j < rows.length; j++) if (rows[j] && String(rows[j].obj) === String(v)) { cur = rows[j]; break; }
      m = (cur && cur._kind && (window.lcModels || {})[cur._kind]) || (window.lcModels || {})[f.ref];
    }
    return null;
  };
  var lcRuleEval = function (t, model, row) {
    var k = t[0];
    if (k === "lit") return t[1];
    if (k === "list") return t[1].map(function (x) { return lcRuleEval(x, model, row); });
    if (k === "path") return lcRulePath(model, row, t[1]);
    if (k === "not") { var nv = lcRuleEval(t[1], model, row); return nv == null ? null : !nv; }
    if (k === "and" || k === "or") {
      var a = lcRuleEval(t[1], model, row), b = lcRuleEval(t[2], model, row);
      a = a == null ? true : !!a; b = b == null ? true : !!b;
      return k === "and" ? a && b : a || b;
    }
    var op = t[1], l = lcRuleEval(t[2], model, row), r = lcRuleEval(t[3], model, row);
    if (l == null || r == null) return null;
    var same = function (x, y) { return x === y || String(x) === String(y); };
    if (op === "==") return same(l, r);
    if (op === "!=") return !same(l, r);
    if (op === "in" || op === "not in") {
      var has = Array.isArray(r) ? r.some(function (x) { return same(x, l); }) : String(r).indexOf(String(l)) >= 0;
      return op === "in" ? has : !has;
    }
    if (op === "<") return l < r;
    if (op === "<=") return l <= r;
    if (op === ">") return l > r;
    if (op === ">=") return l >= r;
    return null;
  };
  window.lcRuleOk = function (model, row, col, v) {
    var rules = (model && model.rules) || [];
    if (!rules.length || !row) return true;
    var r2 = Object.assign({}, row);
    r2[col] = v;
    for (var i = 0; i < rules.length; i++)
      if ((rules[i].heads || []).indexOf(col) >= 0 && lcRuleEval(rules[i].tree, model, r2) === false) return false;
    return true;
  };
  window.lcEnumLook = function (f, v) {
    var d = (f && f.dress && f.dress[String(v)]) || null, out = { icon: "", style: "", label: String(v == null ? "" : v) };
    if (!d) return out;
    out.icon = d.icon || "";
    if (out.icon) out.label = out.icon + " " + out.label;
    var c = d.color || "";
    if (c && window.CSS && CSS.supports && CSS.supports("color", c))
      out.style = "background:color-mix(in srgb, " + c + " 16%, #fff)";
    return out;
  };
  window.lcStateLook = function (m, v) {
    var d = (m && m.sdress && m.sdress[v]) || null, out = { icon: "", style: "", label: String(v == null ? "" : v) };
    if (!d) return out;
    out.icon = d.icon || "";
    if (out.icon) out.label = out.icon + " " + out.label;
    var c = d.color || "";
    if (c && window.CSS && CSS.supports && CSS.supports("color", c))
      /* a pastel tint, no border (Michel, 2026-11-01: "more discreet") */
      out.style = "background:color-mix(in srgb, " + c + " 16%, transparent);color:inherit";
    return out;
  };
  /* NOT MINE, NOT TYPED IN (Michel, 2026-12-02, Build-AI Module 10: "as a
     user, I should NOT be able to change another person's offer … only hit
     a button"): a class with write="own" shows another's saved row as
     plain cells, in the grid and in the card; its verbs stay, each one with
     its own rules. A new row is the maker's; signed out, no saved row is. */
  window.lcNotMine = function (model, row) {
    if (!model || model.write !== "own" || !row || row.id == null || row.id === "") return false;
    /* a door says no itself, with its reason; the unlisted path has no one
       else to say it */
    var rr = (window.lcRemote || {})[model.src];
    if (!rr || !rr.unl) return false;
    var of = Object.keys(model.fields || {}).filter(function (f) { return (model.fields[f] || {}).col === "_owner"; })[0];
    var owner = String((of && row[of]) || row.owner || row._owner || "").toLowerCase();
    var me = window.lcMeNow();
    return !me || owner !== me ? (owner || "someone") : false;
  };
  /* the login this device already knows, at once (Python's mine reads it) */
  window.lcMeNow = function () {
    try { var u = JSON.parse(localStorage.getItem("lc_gh_user") || "null"); return u && u.login ? String(u.login).toLowerCase() : ""; } catch (e) { return ""; }
  };
  /* who holds this device's GitHub key: asked once, kept as lc_gh_user */
  window.lcMyLogin = function () {
    try { var u = JSON.parse(localStorage.getItem("lc_gh_user") || "null"); if (u && u.login) return Promise.resolve(String(u.login).toLowerCase()); } catch (e) {}
    var pat = ""; try { pat = localStorage.getItem("lc_ed_pat") || ""; } catch (e) {}
    if (!pat) return Promise.resolve("");
    return fetch("https://api.github.com/user", { headers: { Authorization: "Bearer " + pat } })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (u) {
        if (!u || !u.login) return "";
        try { localStorage.setItem("lc_gh_user", JSON.stringify({ login: u.login, name: u.name || "", avatar_url: u.avatar_url || "" })); } catch (e) {}
        return String(u.login).toLowerCase();
      }, function () { return ""; });
  };
  window.lcTransOrder = function (m) {
    var t = (m && m.transitions) || {}, o = (m && m.torder) || [];
    return o.filter(function (n) { return t[n]; }).concat(Object.keys(t).filter(function (n) { return o.indexOf(n) < 0; }));
  };
  /* A LIST'S ROWS AS ITS FILE KEEPS THEM — no engine marks, no empty fields */
  window.lcFileRowsOf = function (id) {
    return (window.lcDatasets[id] || []).map(function (r) {
      var o = {};
      Object.keys(r || {}).forEach(function (k) { if (k !== "obj" && k !== "⚠️" && k.charAt(0) !== "_" && r[k] !== "" && r[k] != null) o[k] = r[k]; });
      return o;
    });
  };
  /* UNSAVED = CHANGED SINCE THE READER FIRST ACTED (Michel, 2026-12-05, "go save"):
     just before the first edit, button or ＋ of the page, every list with save=
     keeps what it holds; 💾 turns amber while a list differs from that (or from
     its last save). A knock-on change counts too: a pitch marked Sent writes a
     touch, and the touches' 💾 turns amber. */
  window.lcSaveMark = function () {
    Array.prototype.forEach.call(document.querySelectorAll(".lc-dataset[save], [save][data-lc-id], [id][save]"), function (f) {
      var id = f.getAttribute("data-lc-id") || f.id;
      if (id && f._lcSavedSig == null && window.lcDatasets && window.lcDatasets[id]) f._lcSavedSig = JSON.stringify(window.lcFileRowsOf(id));
    });
  };
  window.lcModelOp = function (cls, op, code) {
    try { window.lcSaveMark(); } catch (e) {}
    var m = (window.lcModels || {})[cls], ops = m && m.remote && (window.lcRemoteOps || {})[m.remote.prefix];
    if (ops) { op.cls = m.remote.cls; ops.send(op); return; }
    if (window.lcPySend) window.lcPySend(code);
  };
  window.lcGridSay = function (cls, msg) {
    /* …and under a grid of its base class (a Sprint in the walks), and under
       a form showing one (Michel, 2026-10-18: "when I click run in the form,
       there is no error message!") */
    var at = [].slice.call(document.querySelectorAll(".lc-datagrid[data-bind], [data-lc-say]")).filter(function (g) {
      var b = g.getAttribute("data-lc-say") || g.getAttribute("data-bind"), m = (window.lcModels || {})[b];
      return b === cls || !!(m && (m.subs || []).indexOf(cls) >= 0);
    });
    at.forEach(function (g) {
      var s = g.querySelector(".lc-dg-say");
      if (!s) { s = document.createElement("div"); s.className = "lc-dg-say"; g.appendChild(s); }
      s.textContent = msg;
      clearTimeout(s._t);
      s._t = setTimeout(function () { if (s.parentNode) s.parentNode.removeChild(s); }, 4500);
    });
  };

  /* ONE MORE ROW (Michel, 2026-10-16: "an API where data is read but also
     written"). dataset.append(row) from Python lands here: the row shows at
     once; a list read from a sheet that takes writes (a key: link) also gets
     it POSTed — a simple request, so no preflight — then is read back, the
     sheet's truth replacing the guess. */
  window.lcRemote = window.lcRemote || {};
  window.lcIsDb = function (id) { var r = window.lcRemote[id]; return !!(r && r.db); };
  /* COLUMNS REACH THE TABLE WHEN IT IS SAFE (Michel, 2026-10-17, register P5):
     on load and on save already; and when the author saves the pad — never
     while typing, or "name" would leave n, na, nam behind */
  if (!window._lcEnsureOnSave) {
    window._lcEnsureOnSave = 1;
    document.addEventListener("lc-saved", function () {
      Object.keys(window.lcRemote).forEach(function (id) {
        var r = window.lcRemote[id], U = r && r.unl;
        if (!U || !U.rpc || !lsGet(U.akey) || ST.frozen(id)) return;   /* a changed structure waits for 🔄 */
        window.lcRemoteReload(id, { ensure: true });
      });
    });
  }
  /* A LIST THAT LIVES ELSEWHERE IS READ AGAIN (Michel, 2026-10-16: "how to
     refresh the grid after a change made directly in the sheet?"): coming
     back to the page — from the sheet's tab — re-reads every such list once
     (not more often than every 5 s); its grid's ↻ re-reads it on demand;
     refresh="30" on the dataset re-reads it every 30 s. */
  window.lcRemoteReload = function (id, opts) {
    var r = window.lcRemote[id];
    if (!r) return false;
    r.at = performance.now();
    r.pull(opts);
    return true;
  };
  /* A STRUCTURE CHANGE FREEZES, THE OWNER RECONCILES (Michel, 2026-10-18,
     after a Sprint(Walk2) typed for two seconds emptied the walk table:
     "data structure changes should freeze the data refresh… and wait for
     the explicit refresh with reconciliation… trace the intermediate
     changes one by one… encourage small changes"). Each database table
     keeps the structure its classes had when it was last read (the base);
     every settled difference since is a step in a log; while the code
     differs from the base the table neither saves nor reads, and the app's
     title says 🔄 N. Back to the base: the freeze lifts by itself. */
  var ST = window.lcStruct = window.lcStruct || { types: {}, seen: {}, log: {}, settle: {} };
  function stColsOf(id) {
    var M = window.lcModels || {}, cols = {}, subs = [];
    (unlCols(id) || []).forEach(function (c) { cols[c.n] = { t: c.t, was: c.was || "", req: !!c.req }; });
    Object.keys(M).forEach(function (n) { var m = M[n]; if (m && m.src === id) (m.subs || []).forEach(function (k) { if (subs.indexOf(k) < 0) subs.push(k); }); });
    subs.sort();
    return { cols: cols, subs: subs };
  }
  function stSig(x) {
    return JSON.stringify([Object.keys(x.cols).sort().map(function (k) { return k + ":" + x.cols[k].t + ":" + x.cols[k].was + (x.cols[k].req ? ":req" : ""); }), x.subs]);
  }
  function stDiff(a, b) {
    var out = [];
    Object.keys(b.cols).forEach(function (k) {
      var c = b.cols[k], o = a.cols[k];
      if (k === "_sub") { if (!o) out.push("🏷 the rows will say which subclass they are"); return; }
      if (!o && c.was && a.cols[c.was]) out.push("🔁 " + c.was + " → " + k + " (renamed, its data kept)");
      else if (!o) out.push("➕ " + k + " (" + c.t + ")");
      else if (o.t !== c.t) out.push("✏️ " + k + ": " + o.t + " → " + c.t);
      if (o && !o.req !== !c.req) out.push(c.req ? "🔒 " + k + ": required" : "🔓 " + k + ": no longer required");
    });
    Object.keys(a.cols).forEach(function (k) {
      if (b.cols[k] || k === "_sub") return;
      if (!Object.keys(b.cols).some(function (n) { return b.cols[n].was === k; })) out.push("➖ " + k + " (its column and data stay)");
    });
    b.subs.forEach(function (k) { if (a.subs.indexOf(k) < 0) out.push("➕ class " + k); });
    a.subs.forEach(function (k) { if (b.subs.indexOf(k) < 0) out.push("➖ class " + k + " (its rows stay)"); });
    return out;
  }
  /* TIME TRAVEL COMPARES NOTHING (Michel, 2026-10-18: "in timetravel,
     since the editor is in R/O, that feature should be deactivated… we only
     have 1 current updatable version: the topmost"): while a pad replays an
     old version, no plan, no leftovers, no log — the database is not
     versioned (yet: parked, Michel's Postgres recipe) */
  ST.travelling = function () { return !!document.querySelector(".lc-mdpad[data-lc-replay]"); };
  /* what the table lacks for the code as it stands: the plan 🔄 applies */
  ST.plan = function (id) {
    var r = window.lcRemote[id], U = r && r.unl;
    if (!U || !U.read || !U.tcols || ST.travelling()) return [];
    var cur = stColsOf(id), tc = U.tcols, ty = ST.types[id] || {}, rq = (ST.reqs || {})[id] || null, out = [];
    Object.keys(cur.cols).forEach(function (k) {
      var c = cur.cols[k];
      if (tc[k]) {
        if (ty[k] && ty[k] !== c.t) out.push({ k: "retype", n: k, t: c.t, from: ty[k], say: "✏️ " + k + ": " + ty[k] + " → " + c.t });
        /* required, or no longer: the table refuses blanks once every row has one */
        if (rq && !rq[k] !== !c.req) out.push({ k: "require", n: k, req: !!c.req,
          say: c.req ? "🔒 " + k + ": required — a row without one waits on the page, unsaved" : "🔓 " + k + ": no longer required" });
        return;
      }
      if (k === "_sub") { out.push({ k: "add", n: k, say: "🏷 a column that says which subclass each row is" }); return; }
      if (c.was && tc[c.was]) out.push({ k: "rename", n: k, from: c.was, say: "🔁 " + c.was + " → " + k + " (its data kept)" });
      else out.push({ k: "add", n: k, t: c.t, say: "➕ " + k + " (" + c.t + ")" });
    });
    return out;
  };
  ST.frozen = function (id) { return ST.plan(id).length > 0; };
  /* 🧹 IN THE SAME PANEL (Michel, 2026-10-18): on the owner's device, the
     columns no class on the page declares and the class names no class
     (nor a was=) answers to — offered unticked, never by themselves */
  ST.tidy = function (id) {
    var r = window.lcRemote[id], U = r && r.unl, out = { orphans: [], stale: [] };
    if (!U || !U.read || !lsGet(U.akey) || ST.travelling()) return out;
    var rows = window.lcDatasets[id] || [], row0 = rows[0] || {}, M = window.lcModels || {}, declared = {};
    (unlCols(id) || []).forEach(function (c) { declared[c.n] = 1; });
    out.orphans = Object.keys(row0).filter(function (k) {
      return k !== "id" && k !== "obj" && k.charAt(0) !== "_" && k !== "⚠️" && !declared[k] && !lcDeclaredAnywhere(k);
    });
    var wases = Object.keys(M).map(function (n) { return M[n] && M[n].was; }).filter(Boolean);
    rows.forEach(function (x) {
      var k = x && x._sub;
      if (k && !M[k] && wases.indexOf(k) < 0 && out.stale.indexOf(k) < 0) out.stale.push(k);
    });
    return out;
  };
  ST.tidyCount = function (id) { var t = ST.tidy(id); return t.orphans.length + t.stale.length; };
  /* the table is as the code says (a read after 🔄, or a first read that
     needed nothing): the types it now has, and a clean log */
  ST.settled = function (id) {
    var cur = stColsOf(id), ty = {}, rq = {};
    Object.keys(cur.cols).forEach(function (k) { ty[k] = cur.cols[k].t; if (cur.cols[k].req) rq[k] = 1; });
    var U = (window.lcRemote[id] || {}).unl;
    ST.reqs = ST.reqs || {};
    if (!ST.types[id] || !ST.plan(id).length) { ST.types[id] = ty; ST.reqs[id] = rq; }
    ST.seen[id] = cur; ST.log[id] = [];
    ST.settle[id] = performance.now();
    document.dispatchEvent(new CustomEvent("lc-struct", { detail: id }));
  };
  ST.check = function () {
    Object.keys(window.lcRemote || {}).forEach(function (id) {
      var r = window.lcRemote[id];
      if (!r || !r.unl || !ST.seen[id]) return;
      var cur = stColsOf(id);
      if (stSig(cur) === stSig(ST.seen[id])) return;
      /* the page's classes still arriving (a pad's after the page's), or an
         old version replayed: no step */
      var quiet = performance.now() - (ST.settle[id] || 0) < 4000 || ST.travelling();
      if (!quiet) stDiff(ST.seen[id], cur).forEach(function (t) { ST.log[id].push(t); });
      ST.seen[id] = cur;
      if (!ST.plan(id).length) ST.log[id] = [];      /* the code and the table agree again */
      document.dispatchEvent(new CustomEvent("lc-struct", { detail: id }));
      if (window.lcSetDataset) window.lcSetDataset(id, window.lcDatasets[id] || []);   /* the grids repaint their state */
    });
  };
  /* the review: what you changed, step by step; what 🔄 does to the table;
     the owner applies, anyone else is told to undo */
  window.lcStructPanel = function (id) {
    var old = document.querySelector(".lc-struct-panel");
    if (old) old.parentNode.removeChild(old);
    var r = window.lcRemote[id], U = r && r.unl, plan = ST.plan(id), log = ST.log[id] || [], tidy = ST.tidy(id);
    var owner = !!(U && lsGet(U.akey));
    var M = window.lcModels || {}, base = Object.keys(M).filter(function (n) { return M[n].src === id && (M[n].subs || []).length; })[0]
      || Object.keys(M).filter(function (n) { return M[n].src === id; })[0] || id;
    var e = function (t) { return String(t).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); };
    var box = document.createElement("div");
    box.className = "lc-struct-panel";
    box.setAttribute("role", "dialog");
    box.setAttribute("aria-label", "the table and your code");
    var leftovers = tidy.orphans.map(function (c) {
        return "<li><label><input type='checkbox' data-drop='" + e(c) + "'> drop the column <code>" + e(c) + "</code>, no class uses it (its data is lost)</label></li>"; })
      .concat(tidy.stale.map(function (k) {
        return "<li><label><input type='checkbox' data-clear='" + e(k) + "'> clear the old class name <code>" + e(k) + "</code> (those rows become " + e(base) + ")</label></li>"; }));
    box.innerHTML = "<h4>" + (plan.length ? "🔄" : "🧹") + " The table <code>" + e(U ? U.tbl : id) + "</code> and your code</h4>"
      + (log.length ? "<p>What you changed, step by step:</p><ol class='lc-struct-log'>" + log.map(function (t) { return "<li>" + e(t) + "</li>"; }).join("") + "</ol>" : "")
      + (plan.length ? "<p>What the table needs now:</p><ul class='lc-struct-plan'>" + plan.map(function (x) { return "<li>" + e(x.say) + "</li>"; }).join("") + "</ul>"
                     : "<p class='lc-struct-agree'>The table has what your code declares. Changed the database itself? Reconcile: the table is checked against the code again, then read.</p>")
      + (log.length > 3 ? "<p class='lc-struct-nudge'>Many steps at once. Small steps, applied one by one, keep the data easy to follow.</p>" : "")
      + (owner && leftovers.length ? "<p>Leftovers, only if you tick them:</p><ul class='lc-struct-tidy'>" + leftovers.join("") + "</ul>" : "")
      + (owner ? (plan.length ? "<p class='lc-struct-note'>Rows wait meanwhile: nothing is saved or read until the table matches.</p>" : "")
               : "<p class='lc-struct-note'>Only the database's owner changes its structure. Undo these changes in your code and your rows save again.</p>")
      + "<div class='lc-struct-btns'>" + (owner ? "<button type='button' class='lc-struct-apply'>" + (plan.length ? "Apply to the table" : "Reconcile with the table") + "</button>" : "")
      + "<button type='button' class='lc-struct-later'>" + (owner ? "Not yet" : "Close") + "</button></div>";
    document.body.appendChild(box);
    var close = function () { if (box.parentNode) box.parentNode.removeChild(box); };
    box.querySelector(".lc-struct-later").addEventListener("click", close);
    var ap = box.querySelector(".lc-struct-apply");
    var ticks = function (a) { return [].slice.call(box.querySelectorAll("input[" + a + "]:checked")).map(function (x) { return x.getAttribute(a); }); };
    var arm = function () {
      if (!ap) return;
      var t = ticks("data-drop").length + ticks("data-clear").length;
      ap.textContent = plan.length || t ? "Apply to the table" : "Reconcile with the table";
    };
    box.querySelectorAll("input[type=checkbox]").forEach(function (x) { x.addEventListener("change", arm); });
    arm();
    if (ap) ap.addEventListener("click", function () {
      var drop = ticks("data-drop"), clear = ticks("data-clear");
      ap.disabled = true; ap.textContent = "Applying…";
      var author = lsGet(U.akey);
      /* the structure first, then the leftovers ticked, then the rows that waited */
      var go = U.rpc("lc_ensure", { token: author, tbl: U.tbl, cols: unlCols(id) || [] }).then(function () {
            ST.reqs = ST.reqs || {}; ST.reqs[id] = {};
            (unlCols(id) || []).forEach(function (c) { U.tcols[c.n] = 1; (ST.types[id] = ST.types[id] || {})[c.n] = c.t; if (c.req) ST.reqs[id][c.n] = 1; });
          });
      go.then(function () { return drop.length ? U.rpc("lc_drop", { token: author, tbl: U.tbl, cols: drop }) : null; })
        .then(function () {
          var rows = (window.lcDatasets[id] || []).filter(function (x) { return x && x.id != null && clear.indexOf(x._sub) >= 0; })
            .map(function (x) { return { id: x.id, _sub: null }; });
          return rows.length ? U.rpc("lc_save", { share: U.share, tbl: U.tbl, ins: [], upd: rows, del: [] }) : null;
        })
        .then(function () { drop.forEach(function (c) { delete U.tcols[c]; }); return r.pull({ ensure: true, keep: true }); })
        .then(function () {
          close();
          if (ST.frozen(id) && window.lcGridSay) window.lcGridSay(base, "⚠️ the table did not take every change: " + ST.plan(id).map(function (x) { return x.n; }).join(", "));
        })
        .catch(function (err) { ap.disabled = false; ap.textContent = "Apply to the table"; if (window.lcGridSay) window.lcGridSay(base, "⚠️ " + err.message); });
    });
    return box;
  };
  /* THE APP'S TITLE SAYS IT (Michel, 2026-10-18: "a button in the app's
     title to reconcile"): 🔄 N over every table its grids show */
  function stPaintHeads() {
    document.querySelectorAll(".lc-mdpad-app").forEach(function (app) {
      var head = app.querySelector(".lc-mdpad-apphead");
      if (!head) return;
      var ids = [];
      app.querySelectorAll(".lc-datagrid[data-bind]").forEach(function (g) {
        var m = (window.lcModels || {})[g.getAttribute("data-bind")], sid = m && m.src;
        if (sid && ids.indexOf(sid) < 0 && window.lcRemote[sid] && window.lcRemote[sid].unl) ids.push(sid);
      });
      var hot = ids.filter(function (sid) { return ST.frozen(sid); });
      var n = hot.reduce(function (a, sid) { return a + ST.plan(sid).length; }, 0);
      var tidyIds = ids.filter(function (sid) { return ST.tidyCount(sid) > 0; });
      var m = tidyIds.reduce(function (a, sid) { return a + ST.tidyCount(sid); }, 0);
      var btn = head.querySelector(".lc-struct-btn");
      /* the owner always has it (Michel, 2026-10-18: "always available,
         including when I changed the db directly") — faint when all agrees */
      var mine = ST.travelling() ? [] : ids.filter(function (sid) { var U2 = window.lcRemote[sid].unl; return U2 && U2.read && lsGet(U2.akey); });
      if (!n && !m && !mine.length) { if (btn) btn.parentNode.removeChild(btn); return; }
      if (!btn) {
        btn = document.createElement("button");
        btn.type = "button"; btn.className = "lc-struct-btn";
        head.appendChild(btn);
        btn.addEventListener("click", function (ev) { ev.stopPropagation(); window.lcStructPanel(btn._lcId); });
      }
      btn._lcId = n ? hot[0] : m ? tidyIds[0] : mine[0];
      btn.classList.toggle("lc-struct-idle", !n && !m);
      var steps = hot.reduce(function (a, sid) { return a + (ST.log[sid] || []).length; }, 0);
      btn.classList.toggle("lc-struct-many", steps > 3);
      btn.classList.toggle("lc-struct-tidyonly", !n);
      btn.textContent = n ? "🔄 " + n + (n > 1 ? " changes" : " change") : m ? "🧹 " + m + " to tidy" : "🔄";
      btn.title = n ? "the code changed a table's structure — review and apply" : m ? "leftovers in a table — review, tick what goes"
        : "the table and the code agree — reconcile anyway (after a change made in the database itself)";
      btn.setAttribute("aria-label", btn.title);
    });
  }
  document.addEventListener("lc-struct", stPaintHeads);
  /* into an old version and back: the corners and the title repaint; coming
     back to the topmost version is not a change of yours */
  document.addEventListener("lc-travel", function () {
    setTimeout(function () {
      Object.keys(window.lcRemote || {}).forEach(function (id) {
        var r = window.lcRemote[id];
        if (!r || !r.unl) return;
        /* the pad redraws the topmost code after this: a quiet moment, no step */
        if (!ST.travelling() && ST.seen[id]) { ST.seen[id] = stColsOf(id); ST.settle[id] = performance.now(); }
        if (window.lcSetDataset && window.lcDatasets[id]) window.lcSetDataset(id, window.lcDatasets[id]);
      });
      stPaintHeads();
    }, 0);
  });
  document.addEventListener("lc-remote-state", stPaintHeads);
  if (!window._lcStructWired) {
    window._lcStructWired = 1;
    var stT = null;
    /* a step is what the code says once typing pauses — not every letter */
    document.addEventListener("lc-model-changed", function () { clearTimeout(stT); stT = setTimeout(ST.check, 1200); });
  }
  if (!window._lcRemoteVis) {
    window._lcRemoteVis = 1;
    document.addEventListener("visibilitychange", function () {
      if (document.visibilityState !== "visible") return;
      Object.keys(window.lcRemote).forEach(function (id) {
        var r = window.lcRemote[id];
        if (r && performance.now() - (r.at || 0) > 5000) window.lcRemoteReload(id);
      });
    });
  }
  /* a row as the table would hold it: no page-only fields, keys in order */
  function dbRow(r) {
    var o = {};
    Object.keys(r || {}).sort().forEach(function (k) { if (k !== "obj" && (k.charAt(0) !== "_" || k === "_sub") && k !== "⚠️") o[k] = r[k]; });
    return o;
  }
  /* empty is empty: the table's null and the page's "" are the same blank */
  function dbSame(r) {
    var o = dbRow(r);
    /* a text column holding an id ("2") and the page's 2 are the same value */
    for (var k in o) o[k] = (o[k] === null || o[k] === undefined) ? "" : (typeof o[k] === "number" ? String(o[k]) : o[k]);
    return o;
  }
  function dbKeyOf(r) { return JSON.stringify(dbSame(r)); }
  /* ONE .database, ANY SOURCE (Michel, 2026-10-17, register P3): the link's
     scheme says the kind — [the shelter](supabase://shelter)
     {: .database #shelter unlisted="…" } — and the page holds no key: the
     address and public key come from a databases.yml in the course folder
     (or above it), name → {url, key}, read once per folder. A model on it
     ({: .model source="shelter" }) gets a table per class; a lone dataset
     may name its table itself: [walks](supabase://shelter/walk). */
  window.lcDatabases = window.lcDatabases || {};
  /* the attribute that names a class's objects: its first text attribute */
  function refLabel(cls) {
    var m = (window.lcModels || {})[cls];
    if (!m) return "obj";
    var n = (m.order || Object.keys(m.fields || {})).filter(function (k) {
      var f = m.fields[k]; return f && f.t === "str" && !f.hidden && !f.state;
    })[0];
    return n || "obj";
  }
  window.lcRefLabel = refLabel;
  /* A REFERENCE TO A PAGE PART (Attr(Feature)): the page's own parts of that
     kind, by their titles, kept by their ids — ONE list for the grid and the
     form (Michel, 2026-11-17, Module 09 page 1: "cannot pick a feature in the
     grid. But I have 2 in the form. And when I pick the good one, the grid
     shows nothing"). A check that grades the learner's work (grades=) is the
     lesson's, not a part of the learner's: it is never offered. */
  window.lcPartRefs = function (ref) {
    return Array.prototype.filter.call(document.querySelectorAll(".lc-" + String(ref).toLowerCase() + "[data-lc-id]"),
      function (p) { return !p.hasAttribute("data-grades"); })
      .map(function (p) {
        var t = p.getAttribute("data-title") || "", id = p.getAttribute("data-lc-id");
        return { obj: id, title: t && t !== id ? t + " · " + id : id };
      });
  };
  var _dbYml = {};
  function ghText(repo, path) {
    var pat = ""; try { pat = localStorage.getItem("lc_ed_pat") || ""; } catch (e) {}
    var h = { Accept: "application/vnd.github.v3.raw" };
    if (pat) h.Authorization = "Bearer " + pat;
    return fetch("https://api.github.com/repos/" + repo + "/contents/" + path, { headers: h })
      .then(function (r) { return r.ok ? r.text() : null; }, function () { return null; });
  }
  function yamlOf(text) {
    return new Promise(function (res) {
      if (!text || !window.lcYaml) return res(null);
      window.lcYaml.ready(function () { try { res(window.lcYaml.load(text)); } catch (e) { res(null); } });
    });
  }
  function dbConf(name, el) {
    var roots = [el.closest("[data-lc-src-path]"), document.querySelector(".lc-run[data-lc-src-path]")];
    var tries = [];
    roots.forEach(function (r) {
      if (!r) return;
      var repo = r.getAttribute("data-lc-src-repo") || _lcSiteRepo;
      var parts = (r.getAttribute("data-lc-src-path") || "").split("/");
      parts.pop();
      for (;;) {
        var p = (parts.length ? parts.join("/") + "/" : "") + "databases.yml";
        if (!tries.some(function (t) { return t.repo === repo && t.path === p; })) tries.push({ repo: repo, path: p });
        if (!parts.length) break;
        parts.pop();
      }
    });
    return (function next(i) {
      if (i >= tries.length) return Promise.reject(new Error("no databases.yml names \"" + name + "\" — add it to the course folder"));
      var k = tries[i].repo + ":" + tries[i].path;
      var got = _dbYml[k] || (_dbYml[k] = ghText(tries[i].repo, tries[i].path).then(yamlOf));
      return got.then(function (y) {
        var c = y && y[name];
        if (!c) return next(i + 1);
        if (!c.url || !/^(https:\/\/|\/)/.test(c.url)) throw new Error("databases.yml: \"" + name + "\" has no https (or /proxy) url");
        return { url: String(c.url).replace(/\/+$/, ""), key: c.key || "" };
      });
    })(0);
  }
  function upgradeDatabase(el) {
    if (el.dataset.lcDbDone) return; el.dataset.lcDbDone = "1";
    var id = el.id || el.getAttribute("id");
    var a = el.querySelector("a[href]");
    var m = /^(\w+):\/\/([\w-]+)/.exec(a ? a.getAttribute("href") || "" : "");
    if (!id) return;
    el.classList.add("lc-database");
    el.hidden = true;
    /* the viewer's login, for mine = Mine(): asked once, then the classes republish */
    if (!window.lcMeNow() && window.lcMyLogin && !window._lcMeAsked) {
      window._lcMeAsked = true;
      window.lcMyLogin().then(function (me) { if (me && window.lcPySend) window.lcPySend("_lc_publish_all()"); });
    }
    window.lcDatabases[id] = { el: el, kind: m ? m[1] : "", name: m ? m[2] : "",
                               unlisted: el.getAttribute("unlisted") || "", title: a ? (a.textContent || "").trim() : id,
                               live: el.getAttribute("live") === "true" };
    /* the line changed its mind (live on, live off): the socket follows —
       on, the tables already read start listening now, not at the next ↻
       (Michel, 2026-10-21: "if I add a live="true", there is no instant
       activation. why?") */
    if (!window.lcDatabases[id].live && window._lcLive && window._lcLive[id]) window._lcLive[id].stop();
    if (window.lcDatabases[id].live) Object.keys(window.lcRemote || {}).forEach(function (dsid) {
      var r = window.lcRemote[dsid], u = r && r.unl;
      if (u && u.db === id && u.share) liveFollow(u, dsid, u.base, u.key, u.share);
    });
    /* THE LINE CHANGED, ITS TABLES FOLLOW (Michel, 2026-10-17: "did that,
       but the grid is dirty with the key!"): a pad redraws only the block
       that changed — the class's tables were read with the old line. Each
       table of this database whose name differs is read again with the new. */
    var nm = el.getAttribute("unlisted") || "true";
    document.querySelectorAll("p.lc-db-table[data-db='" + id + "']").forEach(function (p) {
      if ((p.getAttribute("unlisted") || "true") === nm) return;
      var pa = p.querySelector("a");
      if (pa) pa.setAttribute("href", "db://" + id + "/" + p.getAttribute("data-tbl"));
      p.removeAttribute("unlisted");
      delete p.dataset.lcDsDone;
      upgradeDataset(p);
    });
    document.dispatchEvent(new CustomEvent("lc-database", { detail: id }));
  }
  /* a class's table on a database: a hidden dataset beside the model, named
     <database>_<table>, read and written like any table of that database */
  window.lcDatabaseTable = function (dbId, table, near) {
    var dsid = dbId + "_" + table;
    var ex = document.getElementById(dsid);
    if (ex && ex.isConnected) return dsid;
    /* ONE LINK PER TABLE PER VISIT (Michel, 2026-10-17: "rows are twice!"):
       a pad redraws the class block on every pause; a rebuilt link sent a
       walk still being saved a second, a third time. The same link is put
       back where the class now stands, its save in flight and all. */
    var keep = (window._lcDbTableEls = window._lcDbTableEls || {})[dsid];
    /* PER VISIT MEANS PER LESSON (Michel, 2026-12-03: «a refresh would make
       it work, but not a navigation from page 1»): Next ▶ swaps the lesson
       in place — page 1's link, already read, came back on page 2 empty and
       never read again. A link kept from another lesson is let go: this
       lesson builds its own and reads the table. */
    if (keep && keep._lcVisit !== (window._lcVisit || 0)) { delete window._lcDbTableEls[dsid]; keep = null; }
    if (keep) {
      if (near && near.parentNode) near.parentNode.insertBefore(keep, near.nextSibling); else document.body.appendChild(keep);
      return dsid;
    }
    var p = document.createElement("p");
    p.className = "dataset lc-db-table"; p.id = dsid; p.hidden = true;
    p.setAttribute("data-db", dbId); p.setAttribute("data-tbl", table);
    var a = document.createElement("a");
    a.setAttribute("href", "db://" + dbId + "/" + table);
    a.textContent = table;
    p.appendChild(a);
    if (near && near.parentNode) near.parentNode.insertBefore(p, near.nextSibling); else document.body.appendChild(p);
    p._lcVisit = window._lcVisit || 0;
    window._lcDbTableEls[dsid] = p;
    upgradeDataset(p);
    return dsid;
  };
  /* LIVE TABLES (Michel, 2026-10-20: "live is the table's business, no server
     or client line; live="true" on the database line, default off; the
     trigger always on"). One socket per database line, to the platform's
     realtime door, joined to the topic the setup SQL broadcasts on — "lc-"
     and the unlisted name, the name is the secret. A change arriving names
     its table: every list of that table reads itself again, through the
     same door ↻ uses, so the rows, the counts and the forms follow with no
     second code path. Nothing is applied while a version replays, while a
     structure change waits for 🔄, or while a cell is open: it comes a beat
     later. The socket dropped says so in the grid's corner and under it,
     the broken-wire style; back, every table of the line is read again. */
  window._lcLive = window._lcLive || {};
  function liveFollow(U, dsId, base, key, share) {
    var dbId = U.db, d = window.lcDatabases[dbId];
    if (!dbId || !d || !d.live || !share) return;
    var L = window._lcLive[dbId];
    if (L && (L.share !== share || L.base !== base)) { L.stop(); L = null; }
    if (!L) {
      L = window._lcLive[dbId] = { share: share, base: base, key: key, lists: {}, on: false, ws: null, tries: 0, stopped: false, ref: 0 };
      L.say = function (on) {
        if (L.on === on) return;
        L.on = on;
        Object.keys(L.lists).forEach(function (id) { document.dispatchEvent(new CustomEvent("lc-remote-state", { detail: id })); });
      };
      L.stop = function () {
        L.stopped = true; clearInterval(L.beat); clearTimeout(L.again);
        try { if (L.ws) L.ws.close(); } catch (e) {}
        L.ws = null; L.say(false); delete window._lcLive[dbId];
      };
      L.reread = function (table) {
        Object.keys(L.lists).forEach(function (id) {
          var r = window.lcRemote[id];
          if (!r || !r.unl || (table && r.unl.tbl !== table)) return;
          (function later(n) {
            if (ST.travelling() || ST.frozen(id)) return;            /* the next ↻ or 🔄 reads it */
            var busy = document.querySelector(".lc-datagrid .lc-dg-typing, .lc-form .lc-dg-typing");
            if (busy && n > 0) { setTimeout(function () { later(n - 1); }, 1500); return; }
            r.pull();
          })(20);
        });
      };
      L.open = function () {
        if (L.stopped || L.ws) return;
        var host = base.replace(/^https:/, "wss:").split("/rest/v1")[0];
        var ws;
        try { ws = new WebSocket(host + "/realtime/v1/websocket?apikey=" + encodeURIComponent(key) + "&vsn=1.0.0"); }
        catch (e) { L.again = setTimeout(L.open, 5000); return; }
        L.ws = ws;
        var topic = "realtime:lc-" + share;
        var send = function (t, ev, payload) { try { ws.send(JSON.stringify({ topic: t, event: ev, payload: payload || {}, ref: String(++L.ref) })); } catch (e) {} };
        ws.onopen = function () {
          send(topic, "phx_join", { config: { broadcast: { self: false }, presence: { key: "" }, postgres_changes: [], private: false } });
          clearInterval(L.beat);
          L.beat = setInterval(function () { send("phoenix", "heartbeat", {}); }, 30000);
        };
        ws.onmessage = function (m) {
          var f; try { f = JSON.parse(m.data); } catch (e) { return; }
          if (f.event === "phx_reply" && f.topic === topic) {
            var okJoin = f.payload && f.payload.status === "ok";
            if (okJoin) { var back = L.tries > 0; L.tries = 0; L.say(true); if (back) L.reread(); }
            return;
          }
          if (f.event === "broadcast" && f.topic === topic) {
            var p = f.payload && f.payload.payload;
            if (!p || !p.table) return;
            document.dispatchEvent(new CustomEvent("lc-live", { detail: { db: dbId, table: p.table, op: p.op, id: p.id } }));
            clearTimeout(L.soon);
            L.soon = setTimeout(function () { L.reread(p.table); }, 250);
          }
        };
        ws.onclose = ws.onerror = function () {
          if (L.ws !== ws) return;
          L.ws = null; clearInterval(L.beat); L.say(false);
          if (L.stopped) return;
          L.tries++;
          L.again = setTimeout(L.open, Math.min(30000, 1000 * Math.pow(2, Math.min(L.tries, 5))));
        };
      };
      L.open();
    }
    L.lists[dsId] = 1;
  }
  window.lcLiveOf = function (dsId) {
    var r = window.lcRemote[dsId], U = r && r.unl, L = U && U.db && window._lcLive[U.db];
    return L && L.lists[dsId] ? L : null;
  };
  function dbWhen(dbId, tries) {
    return new Promise(function (res, rej) {
      (function look(n) {
        var d = window.lcDatabases[dbId];
        if (d) return res(d);
        if (n <= 0) return rej(new Error("no database #" + dbId + " on this page"));
        setTimeout(function () { look(n - 1); }, 100);
      })(tries);
    });
  }

  /* AN UNLISTED TABLE — the device's two secrets: the author key (makes
     tables) and each list's unlisted name (reads and writes it) */
  function lsGet(k) { try { return localStorage.getItem(k) || ""; } catch (e) { return ""; } }
  function lsSet(k, v) { try { if (v) localStorage.setItem(k, v); else localStorage.removeItem(k); } catch (e) {} }
  /* the columns a list's class declares, in its order, for the table it
     makes: str, int, float, bool (a state is a str) — the columns the table
     brought are not the class's to make */
  /* a column is never offered for dropping while any class on the page
     declares an attribute of that name (Michel, 2026-10-18: laps declared
     in the pad's Sprint, 🧹 still offered to drop it) */
  function lcDeclaredAnywhere(k) {
    var M = window.lcModels || {};
    return Object.keys(M).some(function (n) { var m = M[n]; var f = m && m.fields && m.fields[k]; return !!(f && !f.computed && !f.src); });
  }
  function unlCols(id) {
    var M = window.lcModels || {}, out = null;
    Object.keys(M).forEach(function (n) {
      var m = M[n];
      if (!m || m.src !== id) return;
      out = out || [];
      (m.order || Object.keys(m.fields || {})).forEach(function (f) {
        var d = (m.fields || {})[f];
        if (!d || d.src || d.computed || f === "id" || f.charAt(0) === "_" || !/^[a-z][a-z0-9_]{0,40}$/.test(f)) return;
        /* column="…": the table's own name; a _note (_owner) is never made by a class */
        var cn = d.col || f;
        if (cn.charAt(0) === "_") return;
        if (!out.some(function (c) { return c.n === cn; })) {
          var col = { n: cn, t: d.state ? "str" : (d.t || "str") };
          if (d.was) col.was = d.was;
          if (d.req) col.req = true;
          out.push(col);
        }
      });
      /* a class with subclasses keeps, per row, which one it is */
      if ((m.subs || []).length && !out.some(function (c) { return c.n === "_sub"; })) out.push({ n: "_sub", t: "str" });
    });
    return out;
  }
  /* the class may not be read yet when the list is: wait for it a little */
  function unlColsSoon(id, tries) {
    return new Promise(function (res) {
      (function look(n) {
        var c = unlCols(id);
        if ((c && c.length) || n <= 0) return res(c);   /* a class not yet run has no attributes to send */
        setTimeout(function () { look(n - 1); }, 250);
      })(tries);
    });
  }
  /* what changed since the table was read: new rows (no id yet), changed
     rows, rows that are gone */
  window.lcDeleteOk = function (id, rowId) {
    var m = window._lcDelOk = window._lcDelOk || {};
    (m[id] = m[id] || {})[String(rowId)] = 1;
  };
  /* the class field worn over the table's _owner (by = Attr(str, column="_owner")) */
  function ownerField(id) {
    var M = window.lcModels || {}, out = "";
    Object.keys(M).forEach(function (n) {
      var m = M[n]; if (!m || m.src !== id || out) return;
      Object.keys(m.fields || {}).forEach(function (f) { if ((m.fields[f] || {}).col === "_owner" && !out) out = f; });
    });
    return out;
  }
  window.lcDatasetChanges = function (id) {
    var r = window.lcRemote[id], arr = window.lcDatasets[id];
    if (!r || !r.db || !Array.isArray(arr)) return null;
    var snap = r.snap || {}, seen = {}, ins = [], upd = [];
    /* only the columns the table has: an attribute still being typed is not
       a change to send (it reaches the table with ↻ or 🧹) */
    var keep = r.unl && r.unl.tcols && Object.keys(r.unl.tcols).length ? r.unl.tcols : null;
    var cut = function (o) { if (!keep) return o; var x = {}; for (var k in o) if (keep[k]) x[k] = o[k]; return x; };
    var keyOf = function (row) { return JSON.stringify(dbSame(cut(dbRow(row)))); };
    /* A ROW MISSING A REQUIRED VALUE WAITS (Michel, 2026-10-24: "go required"):
       on the page, marked, unsaved — the table never gets it blank */
    var reqCols = (unlCols(id) || []).filter(function (c) { return c.req; }).map(function (c) { return c.n; });
    var wait = 0, waitCols = [];
    var waits = function (row) {
      var miss = reqCols.filter(function (k) { return row[k] == null || String(row[k]).trim() === ""; });
      miss.forEach(function (k) { if (waitCols.indexOf(k) < 0) waitCols.push(k); });
      if (miss.length) wait++;
      return miss.length > 0;
    };
    arr.forEach(function (row) {
      if (row["⚠️"]) return;
      if (row.id == null || row.id === "") {
        /* new — no id yet: the table gives one */
        if (waits(row)) return;
        var c = cut(dbRow(row)); delete c.id;
        /* the name a new row was given in its owner's column (by= over
           _owner): only the author's save keeps it — see 💾 below */
        var of = ownerField(id); if (of && row[of]) c._lc_by = String(row[of]);
        ins.push(c); return;
      }
      /* a row with an id came from the table: never inserted again, even
         when this page's picture of the table is not read yet (Michel,
         2026-10-17: "rows are twice!" — a fresh link's empty picture made
         every row look new) */
      if (!(String(row.id) in snap)) return;
      seen[String(row.id)] = 1;
      if (snap[String(row.id)] !== keyOf(row) && !waits(row)) upd.push(cut(dbRow(row)));
    });
    /* a row leaves the table only when it was deleted (obj.delete(), the
       🗑 verb) — a row that merely vanished from the page (a redraw, a page
       left, a class re-run) is never sent as a deletion (Michel, 2026-10-18:
       "no data at all in the grid") */
    var okDel = (window._lcDelOk || {})[id] || {};
    var del = Object.keys(snap).filter(function (k) { return !seen[k] && okDel[k]; });
    return { ins: ins, upd: upd, del: del, n: ins.length + upd.length + del.length, wait: wait, waitCols: waitCols };
  };
  /* 💾 SAVE: the new rows in one insert, each changed row by its id, the
     gone ones by theirs — then the table is read again, its truth (ids,
     defaults) replacing the page's guess */
  window.lcDatasetSave = function (id) {
    var r = window.lcRemote[id];
    if (r && r.unl && ST.frozen(id)) return Promise.reject(new Error("the structure changed — 🔄 applies it first, then the rows save"));
    /* a subclass's row needs _sub (Michel, 2026-10-17: a Sprint made from the
       pad's class came back a Walk) — no name typed letter by letter, so the
       author's save may add it */
    var u0 = r && r.unl, a0 = u0 && lsGet(u0.akey);
    if (a0 && u0.share && u0.tcols && !u0.tcols._sub && !u0._subTried
        && (window.lcDatasets[id] || []).some(function (x) { return x && x._sub; })) {
      u0._subTried = true;
      return u0.rpc("lc_ensure", { token: a0, tbl: u0.tbl, cols: [{ n: "_sub", t: "str" }] })
        .then(function () { u0.tcols._sub = 1; }, function () {})
        .then(function () { return window.lcDatasetSave(id); });
    }
    var ch = window.lcDatasetChanges(id);
    if (!r || !ch) return Promise.resolve(null);
    /* a blank cell is the table's null (Michel, 2026-10-17: a new Sprint with
       its speed still blank sent "" to a number column — refused, and the
       Walk saved with it failed too) */
    var blank = function (row) { var o = {}; for (var k in row) o[k] = row[k] === "" ? null : row[k]; return o; };
    ch = { n: ch.n, ins: ch.ins.map(blank), upd: ch.upd.map(blank), del: ch.del, wait: ch.wait, waitCols: ch.waitCols };
    var bys = ch.ins.map(function (o) { var b = o._lc_by || ""; delete o._lc_by; return b; });
    if (r.unl) {
      var u = r.unl, author = lsGet(u.akey);
      if (!u.share) return Promise.reject(new Error("paste the list's unlisted name first"));
      /* a save never changes the table's columns (Michel, 2026-10-17: typing
         "speed" left s, sp, spe… behind): ↻, 🧹 and the pad's save do */
      /* the author's own new rows are the author's (Michel, 2026-11-01: "show
         ownership") — a class with read=/write= rules stamps _owner with the
         signed-in login, as the door does for its clients (setup v4 keeps it) */
      var ruledM = Object.keys(window.lcModels || {}).some(function (k) { var mm = window.lcModels[k]; return mm && mm.src === id && ((mm.read && mm.read !== "all") || (mm.write && mm.write !== "all")); });
      var send = function (me) {
        /* POSTING FOR SOMEONE ELSE (Michel, 2026-12-02, Module 10's zims):
           a new row's owner is the one who saves it — except on the author's
           device, where a name given in the owner's column stays. Anyone
           else naming another owner is refused, never silently restamped. */
        if (me && !author && bys.some(function (b) { return b && b !== me; }))
          return Promise.reject(new Error("only the database's author posts in someone else's name"));
        if (me) ch.ins = ch.ins.map(function (row, i) { var o = {}; for (var k in row) o[k] = row[k]; if (author && bys[i]) o._owner = bys[i]; else if (!o._owner) o._owner = me; return o; });
        return u.rpc("lc_save", { share: u.share, tbl: u.tbl, ins: ch.ins, upd: ch.upd, del: ch.del.map(Number) });
      };
      /* unruled, the save leaves at once, as it always did */
      return (ruledM && ch.ins.length ? window.lcMyLogin().then(send) : send(""))
        .then(function () { r.pull(); return ch; });
    }
    var H = r.db.headers({ "Content-Type": "application/json", Prefer: "return=minimal" });
    var ok = function (x) { if (!x.ok) return x.text().then(function (t) { throw new Error("HTTP " + x.status + " " + t.slice(0, 160)); }); return x; };
    var calls = [];
    if (ch.ins.length) calls.push(fetch(r.db.base, { method: "POST", headers: H, body: JSON.stringify(ch.ins) }).then(ok));
    ch.upd.forEach(function (row) {
      var body = {}; for (var k in row) if (k !== "id") body[k] = row[k];
      calls.push(fetch(r.db.base + "?id=eq." + encodeURIComponent(row.id), { method: "PATCH", headers: H, body: JSON.stringify(body) }).then(ok));
    });
    if (ch.del.length) calls.push(fetch(r.db.base + "?id=in.(" + ch.del.map(encodeURIComponent).join(",") + ")", { method: "DELETE", headers: H }).then(ok));
    return Promise.all(calls).then(function () { r.pull(); return ch; });
  };
  /* put: the row whose key matches takes the fields, or the row is added —
     a button's way to write a list it walks by name (Michel, 2026-10-31) */
  window.lcDatasetPut = function (id, rowJson, key) {
    var row = typeof rowJson === "string" ? JSON.parse(rowJson) : rowJson;
    var arr = Array.isArray(window.lcDatasets[id]) ? window.lcDatasets[id].filter(function (r) { return !r["⚠️"]; }) : [];
    var k = key || "id", want = String(row[k] == null ? "" : row[k]).trim().toLowerCase(), hit = null;
    arr.forEach(function (r) { if (!hit && String(r[k] == null ? "" : r[k]).trim().toLowerCase() === want) hit = r; });
    if (hit) Object.keys(row).forEach(function (f) { if (f !== k) hit[f] = row[f]; });   /* the key keeps its own spelling */
    else arr.push(row);
    window.lcSetDataset(id, arr);
    return !!hit;
  };
  /* replace: the list becomes exactly these rows (Dataset.replace) */
  window.lcDatasetReplace = function (id, rowsJson) {
    var rows = typeof rowsJson === "string" ? JSON.parse(rowsJson) : rowsJson;
    window.lcSetDataset(id, Array.isArray(rows) ? rows : []);
    return true;
  };
  window.lcDatasetAppend = function (id, rowJson) {
    var row = typeof rowJson === "string" ? JSON.parse(rowJson) : rowJson;
    var arr = Array.isArray(window.lcDatasets[id]) ? window.lcDatasets[id].filter(function (r) { return !r["⚠️"]; }) : [];
    arr.push(row);
    window.lcSetDataset(id, arr);
    var r = window.lcRemote[id];
    if (!r || !r.write) return;
    fetch(r.href, { method: "POST", mode: "no-cors", headers: { "Content-Type": "text/plain;charset=utf-8" },
                    body: JSON.stringify({ append: row }) })
      .then(function () { setTimeout(r.pull, 1200); })
      .catch(function (e) {
        if (window.lcGridSay) window.lcGridSay(id, "⚠️ the sheet did not take the row: " + e.message);
      });
  };
  /* A LINK THAT IS A KEY. [the walk sheet](key:walk_sheet) — the address of a
     sheet that takes writes is a key: it lives on the device, never in the
     page or the repo (the keys-in-browser ruling). Missing, the page asks
     for it once, in a small field under where the list would be. */
  function linkKey(name) { try { return localStorage.getItem("lc_link_" + name) || ""; } catch (e) { return ""; } }
  function askLink(el, id, name, label) {
    var box = document.createElement("div");
    box.className = "lc-ds-key";
    box.setAttribute("data-lc-key", name);
    box.innerHTML = "<span>🔑 " + (label || name).replace(/</g, "&lt;") + " — paste its link (kept on this device only)</span>"
      + "<input type='url' placeholder='https://…' aria-label='the link of " + (label || name).replace(/'/g, "") + "'>"
      + "<button type='button'>Connect</button>";
    el.parentNode.insertBefore(box, el.nextSibling);
    var inp = box.querySelector("input"), go = box.querySelector("button");
    var done = function () {
      var v = (inp.value || "").trim();
      if (!/^https:\/\//.test(v)) { inp.focus(); return; }
      try { localStorage.setItem("lc_link_" + name, v); } catch (e) {}
      box.parentNode.removeChild(box);
      delete el.dataset.lcDsDone;
      upgradeDataset(el);
    };
    go.addEventListener("click", done);
    inp.addEventListener("keydown", function (e) { if (e.key === "Enter") { e.preventDefault(); done(); } });
    window.lcSetDataset(id, []);
  }

  /* ── CSV parser ─────────────────────────────────── */
  function parseCSV(text) {
    var lines = text.trim().split(/\r?\n/);
    if (lines.length < 2) return [];
    var headers = splitCSVRow(lines[0]);
    return lines.slice(1).filter(function (l) { return l.trim(); }).map(function (l) {
      var vals = splitCSVRow(l);
      var row = {};
      headers.forEach(function (h, i) {
        var v = vals[i] !== undefined ? vals[i] : "";
        row[h] = v !== "" && !isNaN(v) ? +v : v;
      });
      return row;
    });
  }
  function splitCSVRow(line) {
    var out = [], cur = "", inQ = false;
    for (var i = 0; i < line.length; i++) {
      var ch = line[i];
      if (ch === '"') { inQ = !inQ; }
      else if (ch === ',' && !inQ) { out.push(cur.trim()); cur = ""; }
      else cur += ch;
    }
    out.push(cur.trim());
    return out;
  }

  /* extract a nested array (path="a.b") and turn an object-of-equal-length-
     arrays (e.g. Open-Meteo's daily/hourly) into rows — so live APIs that nest
     or columnarise their data still bind to grids and charts. */
  function shapeData(data, el) {
    var path = el.getAttribute("path");
    if (path) {
      path.split(".").forEach(function (k) {
        if (data && typeof data === "object" && data[k] != null) data = data[k];
      });
    }
    if (data && !Array.isArray(data) && typeof data === "object") {
      var keys = Object.keys(data);
      if (keys.length && keys.every(function (k) { return Array.isArray(data[k]); })) {
        var n = data[keys[0]].length;
        if (keys.every(function (k) { return data[k].length === n; })) {
          var rows = [];
          for (var i = 0; i < n; i++) {
            var row = {};
            keys.forEach(function (k) { row[k] = data[k][i]; });
            rows.push(row);
          }
          return rows;
        }
      }
    }
    if (Array.isArray(data)) return data;
    if (data && typeof data === "object") return data;   // a plain object (e.g. a schema index) is kept as-is, not wrapped
    return [data];
  }

  /* parse inline/remote text as JSON, YAML (format="yaml"), or CSV, then register */
  function setFromText(text, fmt, el, id) {
    if ((fmt === "yaml" || fmt === "yml") && window.lcYaml) {
      window.lcYaml.ready(function () {
        var data; try { data = window.lcYaml.load(text); } catch (e) { data = [{ "⚠️": "YAML: " + e.message }]; }
        window.lcSetDataset(id, shapeData(data, el));
      });
      return;
    }
    var data;
    try { data = JSON.parse(text); } catch (e) { data = parseCSV(text); }
    window.lcSetDataset(id, shapeData(data, el));
  }

  /* ── .dataset upgrade ───────────────────────────── */
  function upgradeDataset(el) {
    if (el.dataset.lcDsDone) return; el.dataset.lcDsDone = "1";
    /* of="SomeModel": the rows are ADOPTED by a model class — same fence,
       one grammar (Michel, 2026-08-22: "KISS that"). The model machinery
       owns the hydration; retry briefly if its include has not parsed yet. */
    if (el.getAttribute("of")) {
      (function adopt(tries) {
        if (window.lcAdoptRows) { delete el.dataset.lcRowsDone; window.lcAdoptRows(el); return; }
        if (tries < 50) setTimeout(function () { adopt(tries + 1); }, 200);
      })(0);
      return;
    }
    var id = el.id || el.getAttribute("id");
    if (!id) return;

    /* remote variant: apply {: .dataset #x } to a link → fetch its href */
    var link = el.querySelector("a[href]");
    if (link) {
      var href = link.getAttribute("href");
      /* forgiving: authors often write the URL as the visible link text
         with a dummy "#" href — use the text when it looks like a URL */
      if (!/^(https?:\/\/|\/)/.test(href) && /^https?:\/\//.test((link.textContent || "").trim())) {
        href = link.textContent.trim();
      }
      /* a file beside the page (data/sales.csv) on a page read from an http
         source — a host serving its files: it resolves against that source,
         not against the site the page is based on (Michel, 2026-10-22) */
      var srcRoot = el.closest ? el.closest("[data-lc-src]") : null, srcBase = srcRoot ? srcRoot.dataset.lcSrc || "" : "";
      if (/^https?:\/\//.test(srcBase) && href && !/^[\w+.-]+:/.test(href) && href.charAt(0) !== "/" && href.charAt(0) !== "#") {
        try { href = new URL(href, srcBase).href; } catch (e) {}
      }
      /* A MAILBOX AS A LIST (Michel, 2026-12-05, "go step 2": "the mailbox as a md
         link … as a model, with the Message class … Gmail first"): gmail://me?q=…
         reads the reader's own Gmail, READ ONLY, in this browser — a Google
         sign-in, its token kept in this tab only (an hour), the messages' heads as
         rows (id, thread, at, sender, to, subject, snippet, direction). Nothing of a
         mail is ever stored: the rows live in the page; a class over them decides
         what becomes a trace. The OAuth client is the site's (_data/gmail_door.yml). */
      if (/^gmail:\/\//.test(href)) { gmailDataset(el, id, href); return; }
      /* a table of a .database (db://<database>/<table>, made for a model's
         class) or a lone dataset naming its database (supabase://<name>/<table>):
         the address and key arrive from databases.yml, then the link is a
         table like any other */
      var dbm = /^db:\/\/([\w-]+)\/([\w-]+)$/.exec(href), sbm = /^supabase:\/\/([\w-]+)\/([\w-]+)$/.exec(href);
      if (dbm || sbm) {
        (dbm ? dbWhen(dbm[1], 50) : Promise.resolve({ kind: "supabase", name: sbm[1], unlisted: el.getAttribute("unlisted") || "" }))
          .then(function (d) {
            if (d.kind !== "supabase") throw new Error("a " + (d.kind || "?") + ":// database holds no tables here yet");
            return dbConf(d.name, el).then(function (c) {
              link.setAttribute("href", c.url + "/rest/v1/" + (dbm ? dbm[2] : sbm[2]));
              if (c.key) el.setAttribute("apikey", c.key);
              el.setAttribute("unlisted", d.unlisted || "true");
              if (dbm) el.setAttribute("data-db", dbm[1]);
              delete el.dataset.lcDsDone;
              upgradeDataset(el);
            });
          })
          .catch(function (e) { window.lcSetDataset(id, [{ "⚠️": e.message }]); });
        return;
      }
      var keyName = (/^key:([A-Za-z_][\w-]*)$/.exec(href) || [])[1] || "";
      if (keyName) {
        href = linkKey(keyName);
        if (!href) { askLink(el, id, keyName, (link.textContent || "").trim()); return; }
      }
      /* A GOOGLE SHEET'S OWN LINK READS AS ROWS (Michel, 2026-10-16: the grid
         stayed empty on a …/edit?usp=sharing link — that address sends the
         editor's web page, which a page may not read). Its CSV door does,
         for a sheet shared "anyone with the link can view"; #gid= keeps the tab. */
      var gsh = /^https:\/\/docs\.google\.com\/spreadsheets\/d\/([\w-]+)/.exec(href);
      if (gsh && !/\/gviz\/|\/export|output=csv|\/pub/.test(href)) {
        var gid = (/[#&?]gid=(\d+)/.exec(href) || [])[1];
        href = "https://docs.google.com/spreadsheets/d/" + gsh[1] + "/gviz/tq?tqx=out:csv" + (gid ? "&gid=" + gid : "");
      }
      /* sheet="Sheet1" — WHICH TAB (Michel, 2026-10-16: "why don't you use the
         Sheet1 name anywhere?"): a sheet with no tab named sends its first
         one; sheet= names it, for the CSV door and for the sheet's script
         (both read ?sheet=, the script writes there too) */
      var tab = el.getAttribute("sheet");
      if (tab && /^https:\/\//.test(href) && !/[?&]sheet=/.test(href))
        href += (href.indexOf("?") < 0 ? "?" : "&") + "sheet=" + encodeURIComponent(tab);
      if (/^(https?:\/\/|\/)/.test(href)) {
        var fmt = (el.getAttribute("format") || "").toLowerCase();
        if (!fmt && /\.ya?ml($|\?)/i.test(href)) fmt = "yaml";
        var tick = 0;
        /* A DATABASE TABLE (Michel, 2026-10-17: "I create the db myself, the
           class reads it, students add objects, then save and refresh"):
           a Supabase table's address, …supabase.co/rest/v1/<table>, with the
           project's public key in apikey="…" — read here, written by
           💾 Save (lcDatasetSave), only what changed since this read */
        var dbKey = el.getAttribute("apikey") || "";
        var isDb = /\.supabase\.co\/rest\/v1\/[\w-]+/.test(href);
        var dbHeaders = function (extra) {
          var h = { Accept: "application/json" };
          if (dbKey) { h.apikey = dbKey; if (/^eyJ/.test(dbKey)) h.Authorization = "Bearer " + dbKey; }
          for (var k in (extra || {})) h[k] = extra[k];
          return h;
        };
        /* AN UNLISTED TABLE (Michel, 2026-10-17: "my class creates the table
           if not exists, even with a token in my browser, while others read
           or write just by sharing a special unlisted name"): unlisted="true".
           The tables sit in the database's private schema, no rule opens
           them; four functions are the only door (the setup SQL, pasted once).
           The author's device holds the author key: its class makes the table
           and adds the columns it gains, and the table's unlisted name shows
           under the grid, to share. Everyone else pastes that name once. Both
           stay on the device, never in the page. */
        var unl = isDb && !!el.getAttribute("unlisted");
        /* unlisted="<name>": the name is in the page, everyone reads and writes
           with it, nothing to paste (Michel, 2026-10-17); "true": pasted once */
        var unlFixed = unl && el.getAttribute("unlisted") !== "true" ? el.getAttribute("unlisted") : "";
        var unlPull = null;
        if (unl) {
          var uProj = (/^https:\/\/([\w-]+)\./.exec(href) || [])[1] || "";
          var uTbl = (/\/rest\/v1\/([\w-]+)/.exec(href) || [])[1] || "";
          var uBase = href.split("/rest/v1/")[0] + "/rest/v1";
          var U = { tbl: uTbl, akey: "lc_author_" + uProj, skey: "lc_unlisted_" + uProj + "_" + uTbl,
                    share: "", author: false, need: false, newKey: "", fixed: unlFixed, hint: "",
                    db: el.getAttribute("data-db") || "", proj: uProj, base: uBase, key: dbKey };
          U.rpc = function (fn, body) {
            return fetch(uBase + "/rpc/" + fn, { method: "POST", cache: "no-store",
                                                 headers: dbHeaders({ "Content-Type": "application/json" }), body: JSON.stringify(body) })
              .then(function (x) {
                return x.text().then(function (t) {
                  var j = null; try { j = JSON.parse(t); } catch (e) {}
                  if (x.ok) return j;
                  if (x.status === 404) { U.setup = "none"; throw new Error("this database has no Lightcode setup yet — 📋 the setup SQL below, pasted once in the project's SQL Editor"); }
                  if (x.status === 401 || x.status === 403) throw new Error("the database refused the key — check apikey=\"…\"");
                  throw new Error(((j && j.message) || ("HTTP " + x.status)).replace(/^lc: /, ""));
                });
              });
          };
          unlPull = function (opts) {
            var r = window.lcRemote[id], author = lsGet(U.akey);
            /* a structure that changed waits for 🔄: no read meanwhile */
            if (U.read && ST.frozen(id) && !(opts && opts.ensure)) return Promise.resolve();
            /* the table's columns change on the first read and when asked
               (↻, 🧹, the pad's save) — never on a save or a re-read */
            /* "first" is per visit, not per drawing: a pad redraws the class
               block on every pause and rebuilds its table's link */
            var seen = window._lcTblSeen = window._lcTblSeen || {};
            if (!U.tcols && seen[id]) U.tcols = seen[id];
            var ensure = author && (!seen[id] || (opts && opts.ensure));
            /* THE SETUP HAS A VERSION (Michel, 2026-10-20: "where to run it? not
               clear"): the author's device asks once per visit; older than the
               engine's, or missing, the grid offers the script to copy */
            /* a class with a required attribute needs setup v3 (the table's blank check) */
            /* a class with read=/write= rules needs setup v4 (the door's _owner, 2026-11-01) */
            var ruled = Object.keys(window.lcModels || {}).some(function (k) { var mm = window.lcModels[k]; return mm && mm.src === id && ((mm.read && mm.read !== "all") || (mm.write && mm.write !== "all")); });
            var want = window.lcSetupVersion || (ruled ? 4 : (unlCols(id) || []).some(function (c) { return c.req; }) ? 3 : 2), vk = window._lcSetupSeen = window._lcSetupSeen || {};
            if (author && !vk[uProj]) {
              /* the answer is the project's, kept per project: a pad redraws
                 the class block and rebuilds the table's link, so the record
                 asked is not always the record drawn */
              vk[uProj] = { setup: "" };
              U.rpc("lc_version", {}).then(function (v) {
                vk[uProj].setup = (+v || 0) < want ? "old" : "";
                if (vk[uProj].setup) document.dispatchEvent(new CustomEvent("lc-remote-state", { detail: id }));
              }).catch(function () { vk[uProj].setup = "old"; document.dispatchEvent(new CustomEvent("lc-remote-state", { detail: id })); });
            }
            var step = ensure
              ? unlColsSoon(id, 40).then(function (cols) {
                  /* a database set up before _sub refuses it: the rest of the class still goes in */
                  return U.rpc("lc_ensure", { token: author, tbl: U.tbl, cols: cols || [] })
                    .catch(function (e) {
                      if (!/"_sub"/.test(e.message || "")) throw e;
                      cols = (cols || []).filter(function (c) { return c.n !== "_sub"; });
                      return U.rpc("lc_ensure", { token: author, tbl: U.tbl, cols: cols });
                    })
                    .then(function (sh) {
                      U.tcols = { id: 1 };
                      (cols || []).forEach(function (c) { U.tcols[c.n] = 1; });
                      seen[id] = U.tcols;
                      /* the table now has the code's types too */
                      var ty = {}; (cols || []).forEach(function (c) { ty[c.n] = c.t; });
                      ST.types[id] = ty;
                      U.author = true;
                      /* the page's name is not the database's: the author is told the right one */
                      U.hint = sh && sh !== U.fixed ? sh : "";
                      if (sh && !U.fixed) lsSet(U.skey, sh);
                      return sh;
                    });
                })
              : Promise.resolve(U.fixed || lsGet(U.skey) || U.share);
            if (author && !ensure) U.author = true;
            return step.then(function (sh) {
              U.share = sh || "";
              U.need = !sh && !U.fixed;
              if (!sh) { r.snap = {}; r.error = ""; window.lcSetDataset(id, []); return; }
              /* 🔄 applied: the rows that waited save now, then the table is read */
              var waiting = opts && opts.keep && window.lcDatasetChanges(id);
              if (waiting && waiting.n && !ST.frozen(id)) {
                return window.lcDatasetSave(id).then(function () { ST.settled(id); });
              }
              return U.rpc("lc_read", { share: sh, tbl: U.tbl }).then(function (rows) {
                rows = Array.isArray(rows) ? rows : [];
                var snap = {};
                U.read = true;
                U.tcols = U.tcols || {};
                seen[id] = U.tcols;
                rows.forEach(function (x) { if (x) Object.keys(x).forEach(function (k) { U.tcols[k] = 1; }); });
                var keep = Object.keys(U.tcols).length ? U.tcols : null;
                rows.forEach(function (x) {
                  if (!x || x.id == null) return;
                  var o = dbRow(x), y = {};
                  for (var k in o) if (!keep || keep[k]) y[k] = o[k];
                  snap[String(x.id)] = JSON.stringify(dbSame(y));
                });
                r.snap = snap; r.error = "";
                if (ensure || !ST.seen[id]) ST.settled(id);
                window.lcSetDataset(id, shapeData(rows, el));
                /* same rows, other state (a name now known, a hint gone): the grids repaint */
                document.dispatchEvent(new CustomEvent("lc-remote-state", { detail: id }));
                liveFollow(U, id, uBase, dbKey, sh);
              });
            }).catch(function (e) {
              if (/no list by that name/.test(e.message || "")) U.need = true;
              fail(e);
            });
          };
        }
        var pull = function (opts) {
          if (unlPull) return unlPull(opts);
          /* cache-bust so a just-landed file (results, fleet) is seen now,
             not from the 60s API/Pages cache — this is the whole point of
             refresh= (a counter, since Date is engine-blocked); a database
             reads every column it is not told to filter, so no _t there */
          (isDb ? fetch(href + (href.indexOf("?") < 0 ? "?select=*&order=id" : ""), { cache: "no-store", headers: dbHeaders() })
                : fetch(href + (href.indexOf("?") < 0 ? "?" : "&") + "_t=" + (tick++), { cache: "no-store" }))
            .then(function (r) {
              /* 404 is not a fault — it means this node carries no such data.
                 The fleet board and the backlog are lab-only instruments the
                 gate never publishes, so on pedia they are simply absent, and
                 the page already promises "an empty board". Showing ⚠️ HTTP 404
                 turned a by-design absence into what looks like a broken site.
                 Every other status stays an error, because those ARE faults. */
              if (r.status === 404 && !isDb) { window.lcSetDataset(id, []); return null; }
              if (!r.ok) {
                if (isDb && (r.status === 401 || r.status === 403)) throw new Error("the table refused the key (HTTP " + r.status + ") — check apikey=\"…\" and the table's read rule");
                if (isDb && r.status === 404) throw new Error("no such table (HTTP 404) — check the name after /rest/v1/");
                throw new Error("HTTP " + r.status);
              }
              return r.text();
            })
            .then(function (text) {
              if (text === null) return;
              /* a web page is not rows: say so, instead of an empty table */
              if (/^\s*<(!doctype|html|head|body)/i.test(text))
                throw new Error("this link sends a web page, not rows — use the sheet's data link");
              if (isDb) {
                /* what the table held when read: 💾 Save sends the difference */
                var rows0 = []; try { rows0 = JSON.parse(text); } catch (e) {}
                var snap = {};
                (Array.isArray(rows0) ? rows0 : []).forEach(function (r) { if (r && r.id != null) snap[String(r.id)] = dbKeyOf(r); });
                window.lcRemote[id].snap = snap;
              }
              setFromText(text, fmt, el, id);
            })
            .catch(fail);
        };
        var fail = function (e) {
              var cur = window.lcDatasets[id];
              /* Chrome says "Failed to fetch", Safari "Load failed", Firefox
                 "NetworkError…": the same refusal, said one way */
              var refused = e instanceof TypeError || /failed to fetch|load failed|networkerror/i.test(e.message || "");
              var why = refused
                ? (isDb ? "the database cannot be reached — check its address (…supabase.co/rest/v1/<table>)"
                        : "this link cannot be read from a page (not shared, or not a data link)")
                : e.message;
              if (isDb && window.lcRemote[id]) window.lcRemote[id].error = why;
              if (!cur || !cur.length) window.lcSetDataset(id, [{ "⚠️": why }]);
              else if (unl) window.lcSetDataset(id, cur);   /* the grid says why, under the rows */
        };
        /* AN ADDRESS THAT FOLLOWS A SELECTION (Michel, 2026-10-18, module 06
           page 2: the sky over the shelter picked): {campus_grid.row.lat} in
           the link is the grid's selected row — its first row until a pick —
           written like a Python f-string; a new pick asks again */
        var tplRe = /\{\s*(\w+)\.row\.(\w+)\s*\}/g, tpl = null;
        try { if (/\{\s*\w+\.row\.\w+\s*\}/.test(decodeURI(href))) tpl = decodeURI(href); } catch (e) {}
        var rowOfGrid = function (gidn) {
          var md = window.lcMasterDetail, g = document.querySelector(".lc-datagrid[data-lc-id='" + gidn + "']");
          var r = md && md._last && md._last[gidn];
          if (!r && g) { var rr = (window.lcDatasets || {})[g.getAttribute("data-bind")]; r = Array.isArray(rr) ? rr[0] : null; }
          return r;
        };
        var resolveHref = function () {
          var ok = true;
          var u = tpl.replace(tplRe, function (_, gn, col) {
            var r = rowOfGrid(gn);
            if (!r || r[col] == null || r[col] === "") { ok = false; return ""; }
            return encodeURIComponent(String(r[col]));
          });
          return ok ? u : null;
        };
        window.lcRemote[id] = { href: href, pull: pull, write: !!keyName || el.getAttribute("write") === "true", at: performance.now(),
                                db: isDb ? { base: href.split("?")[0], headers: dbHeaders } : null, snap: {}, unl: unl ? U : null };
        if (tpl && !isDb) {
          var grids = [], m0;
          tplRe.lastIndex = 0;
          while ((m0 = tplRe.exec(tpl))) if (grids.indexOf(m0[1]) < 0) grids.push(m0[1]);
          var askAgain = function () {
            var u = resolveHref();
            if (!u || u === href) return !!u;
            href = u; window.lcRemote[id].href = u; pull(); return true;
          };
          (function first(tries) {
            if (askAgain() || tries > 75) return;
            setTimeout(function () { first(tries + 1); }, 200);
          })(0);
          grids.forEach(function (gn) { if (window.lcMasterDetail) window.lcMasterDetail.subscribe(gn, askAgain); });
        } else pull();
        /* refresh="30" → live mode: re-pull every N seconds. Republishing to
           the bus repaints every bound grid/stat/chart with no page reload —
           the generic auto-refresh, not a dashboard special-case. */
        var every = parseInt(el.getAttribute("refresh") || "0", 10);
        if (every > 0) setInterval(pull, Math.max(10, every) * 1000);
        return;
      }
      /* RELATIVE LINK — a pile that LIVES IN A FILE (Michel, 2026-10-03:
         "why is there a yaml if we use the dogs yaml file?"). The fence was
         a second truth for the same rows, so a dataset can now be declared
         by its file alone: [dogs](../module_00/dogs.yaml) + {: .dataset #dogs }.
         The learner's bench copy wins when there is one; otherwise the
         lesson's own copy, read from the course repo beside the page. */
      if (href && href !== "#") {
        var rfmt = (el.getAttribute("format") || "").toLowerCase();
        if (window.lcInferFormat) rfmt = window.lcInferFormat(href, rfmt);
        var fromSource = function () {
          var srcEl = el.closest ? el.closest("[data-lc-src-path]") : null;
          if (!srcEl) srcEl = document.querySelector(".lc-run[data-lc-src-path]");
          var srcPath = srcEl ? (srcEl.getAttribute("data-lc-src-path") || "") : "";
          var dir = srcPath.indexOf("/") >= 0 ? srcPath.replace(/\/[^\/]*$/, "") : "";
          var parts = [];
          (dir ? dir + "/" + href : href).split("/").forEach(function (p) {
            if (!p || p === ".") return;
            if (p === "..") parts.pop(); else parts.push(p);
          });
          var repo = (srcEl && srcEl.getAttribute("data-lc-src-repo")) || _lcSiteRepo;
          var pat = ""; try { pat = localStorage.getItem("lc_ed_pat") || ""; } catch (e) {}
          var h = { Accept: "application/vnd.github.v3.raw" };
          if (pat) h.Authorization = "Bearer " + pat;
          return fetch("https://api.github.com/repos/" + repo + "/contents/" + parts.join("/"), { headers: h })
            .then(function (r) {
              if (r.status === 404) return null;
              if (!r.ok) throw new Error("HTTP " + r.status);
              return r.text();
            });
        };
        var bench = window.lcBench
          ? window.lcBench.read(href, el).then(function (f) { return f ? f.text : null; })
          : Promise.resolve(null);
        bench.catch(function () { return null; })
          .then(function (text) {
            if (text !== null) { el.setAttribute("data-lc-mine", "1"); return text; }
            return fromSource();
          })
          .then(function (text) {
            if (text === null) { window.lcSetDataset(id, []); return; }
            setFromText(text, rfmt, el, id);
          })
          .catch(function (e) { if (!window.lcDatasets[id]) window.lcSetDataset(id, [{ "⚠️": e.message }]); });
        return;
      }
    }

    /* Databricks variant: the fence is SQL, dbx="<warehouse id>" names the
       warehouse. The statement goes through a same-origin proxy (host=,
       default /dbx) that forwards the browser's OWN token and stores nothing
       — the key lives on this device like every other key here, and no
       server ever holds it (Michel, 2026-09-26: "the perfect match with
       the CFO's need to not share strategic data with anyone else"). */
    if (el.getAttribute("dbx")) { dbxDataset(el, id); return; }
    /* A SQL FENCE ON A .database (Michel, 2026-10-17, register P3): the fence
       holds the statement, source="warehouse" says where it runs, the
       database's scheme says how — databricks://<name>/<warehouse id>; its
       proxy root comes from databases.yml (url: /dbx by default) */
    if (el.getAttribute("source")) {
      dbWhen(el.getAttribute("source"), 50).then(function (d) {
        var m = /^databricks:\/\/[\w.-]+\/([\w-]+)/.exec((d.el.querySelector("a[href]") || { getAttribute: function () { return ""; } }).getAttribute("href") || "");
        if (d.kind !== "databricks" || !m) throw new Error("a SQL fence runs on a databricks://<name>/<warehouse> database — #" + el.getAttribute("source") + " is " + (d.kind || "?") + "://");
        return dbConf(d.name, el).catch(function () { return { url: "/dbx" }; }).then(function (c) {
          el.setAttribute("dbx", m[1]);
          el.setAttribute("host", c.url || "/dbx");
          dbxDataset(el, id);
        });
      }).catch(function (e) { window.lcSetDataset(id, [{ "⚠️": e.message }]); });
      return;
    }

    /* inline code block variant */
    var code = el.querySelector("code") || el;
    var seed = code.textContent.trim();
    var fmt = (el.getAttribute("format") || window.lcFenceFormat(el) || "").toLowerCase();

    /* save="…" — the same contract every other component with a save= knob
       already follows: the fence is the AUTHOR'S seed, the learner's file is
       the truth. A dataset could not read a bench until now, so a lesson had
       no way to feed today's screen from the file the reader repaired
       yesterday — and "watch your own fix land somewhere new" is the whole
       reason the second lesson is worth sitting through.
       Seed FIRST, then replace: a bench read is a network round trip and a
       page that starts blank teaches nothing while it waits. lcSetDataset
       notifies every listener, so the swap re-derives each bound view. */
    var savePath = el.getAttribute("save") || "";
    if (savePath && window.lcBench) {
      setFromText(seed, fmt, el, id);
      window.lcBench.read(savePath, el).then(function (f) {
        if (!f) return;
        el.setAttribute("data-lc-mine", "1");
        setFromText(f.text, window.lcInferFormat
          ? window.lcInferFormat(savePath, fmt) : fmt, el, id);
      }).catch(function () {});
      return;
    }
    setFromText(seed, fmt, el, id);
  }

  /* ── Gmail, read only, in this browser (gmail://me?q=…&max=…) ── */
  var GMAIL_CLIENT = {{ site.data.gmail_door.client_id | default: "" | jsonify }};
  var GMAIL_SCOPE = "https://www.googleapis.com/auth/gmail.readonly";
  var GMAIL_TOK = "lc_gmail_token";
  function gmailToken() {
    try { var t = JSON.parse(sessionStorage.getItem(GMAIL_TOK) || "null"); return t && t.exp > Date.now() + 30000 ? t.t : ""; } catch (e) { return ""; }
  }
  function gmailWhen(ms) {          /* the reader's own clock, to the second: 2026-12-06 14:32:05 */
    var d = new Date(parseInt(ms || "0", 10)); if (isNaN(d)) return "";
    var z = function (n) { return (n < 10 ? "0" : "") + n; };
    return d.getFullYear() + "-" + z(d.getMonth() + 1) + "-" + z(d.getDate()) + " " + z(d.getHours()) + ":" + z(d.getMinutes()) + ":" + z(d.getSeconds());
  }
  function gmailAddr(h) {          /* "Ann Lee <Ann@X.org>, b@y.com" → "ann@x.org, b@y.com" */
    return String(h || "").split(",").map(function (p) { var m = /<([^>]+)>/.exec(p); return (m ? m[1] : p).trim().toLowerCase(); }).filter(Boolean).join(", ");
  }
  function gmailDataset(el, id, href) {
    var m = /^gmail:\/\/([\w.@-]+)\/?(?:\?(.*))?$/.exec(href) || [];
    var params = {}; String(m[2] || "").split("&").forEach(function (kv) { var p = kv.split("="); if (p[0]) params[p[0]] = decodeURIComponent((p[1] || "").replace(/\+/g, " ")); });
    /* bulk mail never holds a CRM's thread: skipped unless the page asks for it */
    var q = params.q || "newer_than:60d", max = Math.min(500, parseInt(params.max || "100", 10) || 100);
    if (!/category:/.test(q)) q += " -category:promotions -category:social -category:updates -category:forums";
    /* READ ONCE PER TEN MINUTES (Michel, 2026-12-05: "gmail answered 403 … maybe there are
       too many implicit requests?" — a page read 200 messages at every load, Gmail's
       per-user rate said no): what was read stays in this tab; ↻ reads again */
    var CACHE = "lc_gmail_rows:" + href, FRESH = 10 * 60 * 1000;
    var bar = document.createElement("div");
    bar.className = "lc-dbx lc-gmail"; bar.setAttribute("data-lc-gmail", id);
    bar.innerHTML = '<span class="lc-dbx-status"></span>'
      + '<button type="button" class="lc-gmail-connect">🔑 Connect Gmail (read only)</button>'
      + '<button type="button" class="lc-gmail-pull" hidden title="read the mailbox again">↻</button>';
    el.parentNode.insertBefore(bar, el.nextSibling);
    var status = bar.querySelector(".lc-dbx-status"), cb = bar.querySelector(".lc-gmail-connect"), rb = bar.querySelector(".lc-gmail-pull");
    function say(s) { status.textContent = s; }
    function show() { var on = !!gmailToken(); cb.hidden = on; rb.hidden = !on; }
    function api(path, tok, tries) {
      tries = tries || 0;
      return fetch("https://gmail.googleapis.com/gmail/v1/users/" + encodeURIComponent(m[1] || "me") + "/" + path, { headers: { Authorization: "Bearer " + tok } })
        .then(function (r) {
          if (r.status === 401) { try { sessionStorage.removeItem(GMAIL_TOK); } catch (e) {} show(); throw new Error("the Gmail sign-in expired — connect again"); }
          if (r.ok) return r.json();
          return r.json().catch(function () { return {}; }).then(function (j) {
            var err = j.error || {}, why = ((err.errors || [])[0] || {}).reason || err.status || "", msg = err.message || "";
            /* Gmail's "slow down" (403 rate limit, 429): wait, then once more — three times at most */
            if ((r.status === 429 || /rate|quota/i.test(why + msg)) && tries < 3)
              return new Promise(function (ok) { setTimeout(ok, 1500 * Math.pow(2, tries)); }).then(function () { return api(path, tok, tries + 1); });
            throw new Error("Gmail answered " + r.status + (why ? " — " + why : "") + (msg ? ": " + msg.slice(0, 120) : ""));
          });
        });
    }
    function pull(force) {
      var tok = gmailToken();
      show();
      if (!tok) { say("📬 not connected — your mail stays in Gmail until you connect"); if (!window.lcDatasets[id]) window.lcSetDataset(id, []); return Promise.resolve([]); }
      if (!force) {
        try {
          var kept = JSON.parse(sessionStorage.getItem(CACHE) || "null");
          if (kept && Date.now() - kept.at < FRESH) {
            window.lcSetDataset(id, kept.rows);
            say("📬 " + kept.rows.length + " messages, read " + Math.max(1, Math.round((Date.now() - kept.at) / 60000)) + " min ago — ↻ reads again");
            return Promise.resolve(kept.rows);
          }
        } catch (e) {}
      }
      say("📬 reading…");
      var ids = [], page = function (pt) {
        return api("messages?q=" + encodeURIComponent(q) + "&maxResults=" + Math.min(100, max - ids.length) + (pt ? "&pageToken=" + pt : ""), tok).then(function (j) {
          (j.messages || []).forEach(function (x) { ids.push(x.id); });
          return j.nextPageToken && ids.length < max ? page(j.nextPageToken) : ids;
        });
      };
      return whoAmI(tok).then(function () { return page(""); }).then(function (all) {
        var rows = new Array(all.length), i = 0;
        function next() {
          if (i >= all.length) return Promise.resolve();
          var k = i++;
          return api("messages/" + all[k] + "?format=metadata&metadataHeaders=From&metadataHeaders=To&metadataHeaders=Cc&metadataHeaders=Subject&metadataHeaders=Message-ID", tok).then(function (g) {
            rows[k] = rowOf(g);
          }).then(next);
        }
        var lanes = []; for (var n = 0; n < 3; n++) lanes.push(next());
        return Promise.all(lanes).then(function () {
          rows = rows.filter(Boolean);
          try { sessionStorage.setItem(CACHE, JSON.stringify({ at: Date.now(), rows: rows })); } catch (e) {}
          window.lcSetDataset(id, rows);
          say("📬 " + rows.length + " message" + (rows.length === 1 ? "" : "s") + " read (" + q + ") — kept in this page only");
          return rows;
        });
      }).catch(function (e) { say("⚠ " + (e.message || e)); show(); });
    }
    /* EVERY WAY A SIGN-IN FAILS IS SAID (Michel, 2026-12-22: "the email connection fails. why?"):
       a blocked window, a closed one and a refused account all ended in silence, the button as
       if never tapped. The library loads with the bar, so the window opens on the tap itself —
       Safari blocks one that opens later. */
    var GSI = "https://accounts.google.com/gsi/client";
    function loadGsi(then, fail) {
      if (window.google && window.google.accounts && window.google.accounts.oauth2) { if (then) then(); return; }
      var s = document.createElement("script"); s.src = GSI; s.async = true;
      if (then) s.onload = then;
      if (fail) s.onerror = fail;
      document.head.appendChild(s);
    }
    var WHY = {
      popup_failed_to_open: "the browser blocked Google's window — allow pop-ups for this site, then tap 🔑 again",
      popup_closed: "Google's window closed before the end — if it said “access blocked”, sign in with the account this mailbox was set up for: another one is refused",
      access_denied: "Google was told no — tap 🔑 again and allow reading"
    };
    function failed(code) { say("⚠ not connected — " + (WHY[code] || code || "Google gave no reason")); }
    function connect() {
      var client = window.lcGmailClient || GMAIL_CLIENT;   /* a page (or a test) may bring its own */
      if (!client) { say("⚠ no Gmail client on this site yet (_data/gmail_door.yml)"); return; }
      var go = function () {
        var tc = window.google.accounts.oauth2.initTokenClient({ client_id: client, scope: GMAIL_SCOPE,
          callback: function (r) {
            if (!r || !r.access_token) { failed(r && r.error); return; }
            try { sessionStorage.setItem(GMAIL_TOK, JSON.stringify({ t: r.access_token, exp: Date.now() + (parseInt(r.expires_in || "3600", 10) * 1000) })); } catch (e) {}
            pull(true);
          },
          error_callback: function (e) { failed(e && e.type); } });
        say("📬 waiting for Google's window…");
        tc.requestAccessToken();
      };
      loadGsi(go, function () { say("⚠ Google's sign-in could not load"); });
    }
    if ((window.lcGmailClient || GMAIL_CLIENT) && !gmailToken()) {   /* once the page is in: it never waits for Google */
      if (document.readyState === "complete") loadGsi();
      else window.addEventListener("load", function () { setTimeout(loadGsi, 0); });
    }
    cb.addEventListener("click", connect);
    rb.addEventListener("click", function () { pull(true); });
    /* ONE QUESTION, FRESH (Michel, 2026-12-06: "i only see a drafted touch … not detected by
       sync button … no hourglass"): a page asks Gmail one search (a pitch's subject, its
       addresses), reads the whole conversations it finds, adds them to the list, says what it
       found, then runs the page's Python `then` — a few requests, never the cache */
    /* a mail is SENT when it comes from the connected mailbox itself — not only when Gmail
       labels it so: a phone's mail app leaves a copy of its own (Michel, 2026-12-06: "The reply
       depends on the receiver not on the sender"); mid = the mail's own Message-ID, the same
       on every copy, so one mail is one touch */
    var owner = "";
    function rowOf(g) {
      var h = {}; ((g.payload || {}).headers || []).forEach(function (x) { h[String(x.name).toLowerCase()] = x.value; });
      var sender = gmailAddr(h.from);
      return { id: g.id, mid: String(h["message-id"] || g.id).replace(/[<>]/g, ""), thread: g.threadId, at: gmailWhen(g.internalDate),
               sender: sender, to: gmailAddr([h.to, h.cc].filter(Boolean).join(",")), subject: h.subject || "",
               snippet: String(g.snippet || "").slice(0, 160),
               direction: (g.labelIds || []).indexOf("SENT") >= 0 || (owner && sender === owner) ? "sent" : "received" };
    }
    function whoAmI(tok) {
      if (owner) return Promise.resolve(owner);
      return api("profile", tok).then(function (j) { owner = String(j.emailAddress || "").toLowerCase(); return owner; }).catch(function () { return ""; });
    }
    function search(qq, then) {
      var tok = gmailToken(), back = function (n) { if (then && window.lcPySend) window.lcPySend(String(then).replace("{n}", String(n))); };
      show();
      if (!tok) { say("📬 connect Gmail first (🔑 above)"); if (window.lcxToast) window.lcxToast("📬 Connect Gmail first — 🔑 in section 4", false); back(-1); return; }
      say("⏳ asking Gmail: " + qq);
      if (window.lcxToast) window.lcxToast("⏳ Reading Gmail…", true);
      var rows = [];
      whoAmI(tok).then(function () { return api("messages?q=" + encodeURIComponent(qq) + "&maxResults=50", tok); }).then(function (j) {
        var th = [];
        (j.messages || []).forEach(function (x) { if (th.indexOf(x.threadId) < 0) th.push(x.threadId); });
        return th.slice(0, 12).reduce(function (p, tid, k) {
          return p.then(function () {
            say("⏳ reading conversation " + (k + 1) + " of " + Math.min(th.length, 12) + "…");
            return api("threads/" + tid + "?format=metadata&metadataHeaders=From&metadataHeaders=To&metadataHeaders=Cc&metadataHeaders=Subject&metadataHeaders=Message-ID", tok)
              .then(function (g) { (g.messages || []).forEach(function (msg) { rows.push(rowOf(msg)); }); });
          });
        }, Promise.resolve());
      }).then(function () {
        var cur = (window.lcDatasets[id] || []).slice(), at = {};
        cur.forEach(function (r, i) { at[r.id] = i; });
        rows.forEach(function (r) { if (at[r.id] != null) cur[at[r.id]] = r; else { at[r.id] = cur.length; cur.push(r); } });
        window.lcSetDataset(id, cur);
        say("📬 " + rows.length + " message" + (rows.length === 1 ? "" : "s") + " found for this question — " + cur.length + " in this page");
        back(rows.length);
      }).catch(function (e) { say("⚠ " + (e.message || e)); if (window.lcxToast) window.lcxToast("⚠ " + (e.message || e), false); back(-1); });
    }
    window.lcGmailPull = window.lcGmailPull || {};
    window.lcGmailPull[id] = pull;
    window.lcGmailSearch = window.lcGmailSearch || {};
    window.lcGmailSearch[id] = search;
    pull();
  }

  /* ── Databricks: a SQL statement on a warehouse, with this device's token ── */
  var DBX_KEY = "lc_key_dbx";
  function dbxToken() { try { return localStorage.getItem(DBX_KEY) || ""; } catch (e) { return ""; } }
  function dbxKeep(v) { try { if (v) localStorage.setItem(DBX_KEY, v); else localStorage.removeItem(DBX_KEY); } catch (e) {} }
  var DBX_NUM = /^(INT|LONG|SHORT|BYTE|FLOAT|DOUBLE|DECIMAL)/i;
  function dbxDataset(el, id) {
    var code = el.querySelector("code") || el;
    var sql = code.textContent.trim();
    var wh = el.getAttribute("dbx");
    var host = (el.getAttribute("host") || "/dbx").replace(/\/$/, "");
    var every = parseInt(el.getAttribute("refresh") || "0", 10);
    /* the fence is invisible, as every dataset is; the bar beside it is
       where the token is pasted once and where the run reports */
    var bar = document.createElement("div");
    bar.className = "lc-dbx"; bar.setAttribute("data-lc-dbx", id);
    bar.innerHTML = '<span class="lc-dbx-status"></span>' +
      '<input type="password" class="lc-dbx-token" placeholder="Databricks token — stays in this browser" aria-label="Databricks token" hidden>' +
      '<button type="button" class="lc-dbx-save" hidden>Save</button>' +
      '<button type="button" class="lc-dbx-change">🔑 token</button>';
    el.parentNode.insertBefore(bar, el.nextSibling);
    var status = bar.querySelector(".lc-dbx-status"), input = bar.querySelector(".lc-dbx-token"),
        save = bar.querySelector(".lc-dbx-save"), change = bar.querySelector(".lc-dbx-change");
    function say(t, cls) { status.textContent = t; status.className = "lc-dbx-status" + (cls ? " " + cls : ""); }
    function ask(open) { input.hidden = save.hidden = !open; if (open) input.focus(); }
    change.addEventListener("click", function () { ask(input.hidden); });
    save.addEventListener("click", function () { dbxKeep(input.value.trim()); input.value = ""; ask(false); run(); });
    input.addEventListener("keydown", function (e) { if (e.key === "Enter") save.click(); });
    function headers(tok) { var h = { "Content-Type": "application/json", Accept: "application/json" }; if (tok) h.Authorization = "Bearer " + tok; return h; }
    function asJson(r) { return r.json().catch(function () { return {}; }).then(function (j) { return { ok: r.ok, status: r.status, j: j }; }); }
    function run() {
      /* NO TOKEN ON THIS DEVICE: ask the host once without one — a host that
         signs its users in (Entra at Sodexo, 2026-11-15) forwards their own
         token; a plain pass-through refuses, and only then the bar asks */
      var tok = dbxToken();
      say("⏳ running on warehouse " + wh + "…");
      var H = headers(tok);
      fetch(host + "/api/2.0/sql/statements", { method: "POST", headers: H, cache: "no-store",
        body: JSON.stringify({ warehouse_id: wh, statement: sql, wait_timeout: "30s", disposition: "INLINE", format: "JSON_ARRAY" }) })
        .then(asJson)
        .then(function step(d) {
          if (!d.ok && !tok && (d.status === 401 || d.status === 403)) { var no = new Error("no token"); no.ask = true; throw no; }
          if (!d.ok) throw new Error(d.status === 401 || d.status === 403 ? "token refused — paste a fresh one" : ("HTTP " + d.status + (d.j && d.j.message ? " — " + d.j.message : "")));
          var st = d.j.status && d.j.status.state;
          if (st === "PENDING" || st === "RUNNING")
            return new Promise(function (res) { setTimeout(res, 1000); })
              .then(function () { return fetch(host + "/api/2.0/sql/statements/" + d.j.statement_id, { headers: H, cache: "no-store" }); })
              .then(asJson).then(step);
          if (st !== "SUCCEEDED") throw new Error((d.j.status && d.j.status.error && d.j.status.error.message) || ("statement " + (st || "failed")));
          var cols = ((d.j.manifest || {}).schema || {}).columns || [];
          var rows = [];
          var take = function (arr) {
            (arr || []).forEach(function (a) {
              var o = {};
              cols.forEach(function (c, i) {
                var v = a[i];
                o[c.name] = (v !== null && v !== undefined && DBX_NUM.test(c.type_name || "") && v !== "" && !isNaN(v)) ? Number(v) : v;
              });
              rows.push(o);
            });
          };
          take((d.j.result || {}).data_array);
          /* a large result comes in chunks — follow them to the end */
          var more = function (link) {
            if (!link) return rows;
            return fetch(host + link, { headers: H, cache: "no-store" }).then(asJson).then(function (c) {
              if (!c.ok) throw new Error("HTTP " + c.status + " on a result chunk");
              take(c.j.data_array); return more(c.j.next_chunk_internal_link);
            });
          };
          return more((d.j.result || {}).next_chunk_internal_link);
        })
        .then(function (rows) { window.lcSetDataset(id, rows); say("✓ " + rows.length + " row" + (rows.length === 1 ? "" : "s") + " from warehouse " + wh, "lc-dbx-ok"); })
        .catch(function (e) {
          if (e.ask) { window.lcSetDataset(id, []); say("🔑 paste your Databricks token to run this query", "lc-dbx-err"); ask(true); return; }
          window.lcSetDataset(id, [{ "⚠️": e.message }]); say("⚠️ " + e.message, "lc-dbx-err");
        });
    }
    run();
    if (every > 0) setInterval(run, Math.max(10, every) * 1000);
  }

  /* ── .datagrid upgrade ──────────────────────────── */
  function upgradeDatagridBound(el) {
    if (el.dataset.lcDgDone || el.dataset.lcUpgraded) return;
    var bindId = el.getAttribute("source") || el.getAttribute("bind");
    if (!bindId) return; /* skip old-style code-block datagrids */
    /* source="file:path" loads a repo file (read format now — el is replaced below) */
    var fileRef = bindId.indexOf("file:") === 0 ? bindId.slice(5).trim() : "";
    var fileFmt = fileRef && window.lcInferFormat ? window.lcInferFormat(fileRef, el.getAttribute("format")) : "yaml";
    el.dataset.lcDgDone = "1";
    var perPage = parseInt(el.getAttribute("rows") || "0", 10) || 0;
    /* height="…" — a SCROLLING table with a sticky header, never pages: a
       roster of a class is read in one glance, not in pages of eight with
       the last one half empty (Michel, 2026-09-04). height wins over rows. */
    var height = parseInt(el.getAttribute("height") || "0", 10) || 0;
    if (height) perPage = 0;
    /* hints="col: explanation | col2: ..." → header tooltips. Read from the
       declaration HERE — below, el is reassigned to the fresh wrapper and
       the original attributes are gone with the replaced element. */
    var hints = {};
    (el.getAttribute("hints") || "").split("|").forEach(function (h) {
      var i = h.indexOf(":");
      if (i > 0) hints[h.slice(0, i).trim()] = h.slice(i + 1).trim();
    });

    /* empty="…" — what to say when the dataset is legitimately empty. The
       default reads like a fault, which is wrong for a grid that is simply
       waiting on a choice made elsewhere (pick a course → see its pages). */
    var emptyMsg = el.getAttribute("empty") || "";
    /* EDITABLE WAS SILENTLY IGNORED HERE. A grid bound to a dataset is
       rendered by this light table, not by the AG path in datagrid.md — so
       `editable="true"` looked like a knob and did nothing at all: "the grid
       looks r/o", and on iPhone "double tap did not work" while tutorial-01
       (an AG grid) was fine (Michel, 2026-08-20).

       Editing lands here instead of borrowing AG, and it is BETTER on the
       device this course is read on: a contenteditable cell takes ONE tap,
       where AG needs a double-click that phones barely deliver. */
    var editable = el.getAttribute("editable") === "true";
    /* locked="a, b": on an editable grid these columns stay plain cells — the
       form's word, the datagrid's too (Michel, 2026-11-09: the journey's lanes
       are facts, the notes column is the pen) */
    var lockedSet = {};
    String(el.getAttribute("locked") || "").split(",").map(function (c) { return c.trim(); }).filter(Boolean).forEach(function (c) { lockedSet[c] = 1; });
    /* a grid on a CLASS edits by default — a double click (or a second tap
       on the selected row) opens a cell; editable="false" says otherwise
       (Michel, 2026-10-16) */
    var editSaid = el.getAttribute("editable") || "";
    var pendingNew = null, typeNew = null;   /* the objects before ➕ New: the one that is not among them gets selected */
    var lcId = el.getAttribute("id") || "";
    var masterId = el.getAttribute("master") || el.getAttribute("detail-of") || "";
    var filterExpr = el.getAttribute("filter") || "";
    /* sort="<column>": the order the table opens in — a roster by name
       (Canvas writes "Last, First", so that is by last name), a work
       table by module (Michel, 2026-09-11). A header click still re-sorts. */
    var sortAttr = el.getAttribute("sort") || null;
    /* ▥ AS COLUMNS (Michel, 2026-12-06: "a new potential view for a grid: 'as columns',
       based on a given state or enum … A bit like in Trello" → "go columns, with the
       corner toggle"): view="columns" by="stage" — read before the wrap replaces el */
    var viewAttr = (el.getAttribute("view") || "").trim().toLowerCase();
    var byBoth = (el.getAttribute("by") || "").split(",").map(function (x) { return x.trim(); });
    var byAttr = byBoth[0] || "", rowsAttr = byBoth[1] || "";   /* by="columns, rows": a second field makes the matrix */
    /* 🕸 AS A GRAPH (Michel, 2026-12-24: "a new view kind to a data grid: graph, where each row can be
       a link between 2 nodes", "collapse the links with their count or other configurable aggregate"):
       view="graph" by="start, end"; measure= what an arrow says: count (the default), sum(price),
       avg, min, max, or rows — one arrow per row. A chart's bars say the same measure */
    var viewsSaid = (el.getAttribute("views") || "").toLowerCase().split(",").map(function (x) { return x.trim(); }).filter(Boolean);
    var graphSaid = viewAttr === "graph", chartSaid = viewAttr === "chart", mapSaid = viewAttr === "map", calSaid = viewAttr === "calendar", formSaid = viewAttr === "form", pastAttr = el.getAttribute("past") || "", showAttr = el.getAttribute("show") || "", overAttr = /^(true|1|on|yes)$/i.test(el.getAttribute("flyover") || ""), measureAttr = (el.getAttribute("measure") || "count").trim(), towerSaid = mapSaid && !!el.getAttribute("measure");
    var typeAttr = (el.getAttribute("type") || "").trim().toLowerCase();   /* 📊 a chart's bars or line */
    /* ▶ PLAY (Michel, 2026-12-24: "add a play button when there is a timestamp or date column to animate
       it … in all views, including the graph one"): the rows come in one after another, by a date they
       hold, in whatever view is on. play="day" names the column, play="20" the seconds, "false" none */
    var playSaid = { on: true, col: "", secs: 0 }, playing = null;
    (el.getAttribute("play") || "").split(",").map(function (x) { return x.trim(); }).filter(Boolean).forEach(function (x) {
      if (/^(false|0|off|no)$/i.test(x)) playSaid.on = false;
      else if (/^\d+(\.\d+)?$/.test(x)) playSaid.secs = +x;
      else if (!/^(true|on|yes)$/i.test(x)) playSaid.col = x;
    });
    /* 🕑 ONE CALENDAR, SEVERAL CLOCKS (Michel, 2026-12-27: "multiple timezones (ex mke & paris)
       configurables"): timezones="Milwaukee: America/Chicago, Paris: Europe/Paris" — a time written
       without a zone is the first one's; a zone's own city alone will do ("Paris") */
    var zones = [], zonesOdd = [];
    (el.getAttribute("timezones") || "").split(",").map(function (x) { return x.trim(); }).filter(Boolean).forEach(function (x) {
      var i = x.indexOf(":"), name = i < 0 ? "" : x.slice(0, i).trim(), z = (i < 0 ? x : x.slice(i + 1)).trim();
      if (z.indexOf("/") < 0 && Intl.supportedValuesOf) z = Intl.supportedValuesOf("timeZone").filter(function (k) { return k.split("/").pop().replace(/_/g, " ").toLowerCase() === z.toLowerCase(); })[0] || z;
      try { new Intl.DateTimeFormat("en-US", { timeZone: z }); zones.push({ z: z, name: name || z.split("/").pop().replace(/_/g, " ") }); } catch (e) { zonesOdd.push(x); }
    });
    /* what the clocks of a zone say at an instant (no zone: the reader's own) */
    var clocks = {}, clockAt = function (ms, zone) {
      var p = {}, f = clocks[zone || ""] = clocks[zone || ""] || new Intl.DateTimeFormat("en-US", { timeZone: zone || undefined, year: "numeric", month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit", hourCycle: "h23" });
      f.formatToParts(new Date(ms)).forEach(function (x) { p[x.type] = x.value; });
      return { day: p.year + "-" + p.month + "-" + p.day, t: p.hour + ":" + p.minute };
    };
    var instantOf = function (day, t, zone) {   /* the instant a zone's clocks say this, summer time included */
      var want = Date.parse(day + "T" + t + ":00Z"), ms = want;
      for (var k = 0; k < 2; k++) { var c = clockAt(ms, zone); ms += want - Date.parse(c.day + "T" + c.t + ":00Z"); }
      return ms;
    };
    var linkSum = function (t) {
      var m = /^(sum|avg|min|max)\s*\(\s*([\w-]+)\s*\)$/i.exec(t);
      return m ? { fn: m[1].toLowerCase(), col: m[2] } : { fn: /^rows$/i.test(t) ? "rows" : "count", col: "", odd: !/^(rows|count(\s*\(\s*\*?\s*\))?)$/i.test(t) };
    };
    /* ▥ A CARD'S OWN BUTTONS AND FOLD (Michel, 2026-12-09, the Spring 2027 teaser: "a
       one-click + Add to my résumé", "expandable details", "no separate oversized form"):
       verbs="add:➕ Add to my résumé, drop:✕ Remove" — a verb of the class's state, a
       button on the card while its pre holds (grey with what it needs when its guard says
       no, absent otherwise); fold="you_do, evidence" — those fields behind ▸ on the card */
    var cardVerbs = (el.getAttribute("verbs") || "").split(",").map(function (x) {
      var i = x.indexOf(":"), n = (i < 0 ? x : x.slice(0, i)).trim();
      return n ? { n: n, label: i < 0 ? "" : x.slice(i + 1).trim() } : null;
    }).filter(Boolean);
    var colWidth = (el.getAttribute("col_width") || "").trim();   /* ▥ a narrower column: col_width="10.5em" */
    var foldCols = (el.getAttribute("fold") || "").split(",").map(function (x) { return x.trim(); }).filter(Boolean);
    var bareLines = el.getAttribute("labels") === "false";   /* ▥ the value alone on a card's lines: labels="false" */
    /* ▥ THE COLUMNS AS ROWS (Michel, 2026-12-22, the AERS board: "looks like a funnel … attraction
       on top, success on bottom", "rows with indent left, and/or right to cover both cases"):
       stack="true" lays each column as a full-width row, the first on top; indent="6, 6" steps
       the rows in, left and right, in % of the width a row ("go numbers", same day): positive
       narrows downwards (a funnel), negative widens downwards (a Christmas tree, the last row
       the widest), 0 stays; one number is both sides */
    var stackOn = /^(true|1|on|yes)$/i.test((el.getAttribute("stack") || "").trim());
    /* lines="2": a stacked layer is at most two cards high, the rest sideways (Michel, 2026-12-24:
       "Maybe lines="1" could also enter in this dynamic customization?") — his to start, the reader's to change */
    var linesOn = Math.max(0, parseInt(el.getAttribute("lines") || "", 10) || 0);
    var indents = (el.getAttribute("indent") || "").split(",").map(function (x) { return parseFloat(x) || 0; });
    if (indents.length < 2) indents[1] = indents[0];
    /* the two insets of row i of n; past 60 % in all, every step shrinks alike: the narrowest row stays readable */
    var insets = function (i, n) {
      var at = function (k) { return indents.slice(0, 2).map(function (d) { return Math.abs(d) * (d < 0 ? n - 1 - k : k); }); };
      var most = Math.max.apply(null, [at(0), at(n - 1)].map(function (p) { return p[0] + p[1]; })), f = most > 60 ? 60 / most : 1;
      return at(i).map(function (x) { return (x * f).toFixed(2) + "%"; });
    };
    /* columns="topic, title": the table SHOWS these, in this order, and still
       PUBLISHES the whole row — a narrow list on the left of a bound card that
       reads every field (Michel, 2026-10-04, the stories example). */
    var reorderOk = el.getAttribute("reorder") !== "false";   /* read before the wrap replaces el */
    /* resize= (Michel, 2026-12-03): a scrolling grid (height=) wears the grip
       under it — drag it taller or shorter; resize="false" keeps it fixed */
    var resizeOk = !/^(false|0|off|no)$/i.test(el.getAttribute("resize") || "");
    /* ▮ DATABARS (Michel, 2026-12-10: "a generic databar inside numeric datagrid cells to
       visually show Jessey's the best in the trader's grid"): databars="knowledge, trades" —
       each number of those columns sits on a light bar, as long as its share of the
       column's largest; a negative one red, leftward from zero. The value still reads. */
    var barAll = /^(true|1|on|yes)$/i.test((el.getAttribute("databars") || "").trim());
    var barNamed = barAll ? [] : (el.getAttribute("databars") || "").split(",").map(function (c) { return c.trim(); }).filter(Boolean);
    var barCols = barNamed.slice();
    var shownCols = (el.getAttribute("columns") || "").split(",")
      .map(function (c) { return c.trim(); }).filter(Boolean);
    /* dates="time": those columns print as a date and an hour, "Oct 23 12:00 PM" — a time
       written without a zone (a service's local hours) as written, one with a zone on the
       reader's clock (Michel, 2026-10-22: "the time should displayed in local time just like:
       Oct 23 12:00 PM") */
    /* city_time@tz: that column in the zone the row's tz column names (Europe/London) —
       the city's own clock beside the reader's (Michel, 2026-10-22: "both") */
    var dateCols = [], dateZone = {};
    (el.getAttribute("dates") || "").split(",").forEach(function (c) {
      var p = c.trim().split("@"); if (!p[0]) return;
      dateCols.push(p[0].trim()); if (p[1]) dateZone[p[0].trim()] = p[1].trim();
    });
    var dateText = function (v, zone) {
      var s = String(v == null ? "" : v), m = /^(\d{4})-(\d\d)-(\d\d)[T ](\d\d):(\d\d)(?::\d\d(?:\.\d+)?)?(Z|[+-]\d\d:?\d\d)?$/.exec(s);
      if (!m) return null;
      var mo = +m[2], d = +m[3], h = +m[4], mi = m[5];
      if (m[6]) {
        var t = new Date(s); if (isNaN(t.getTime())) return null;
        if (zone) {
          try {
            var at = clockAt(+t, zone);
            mo = +at.day.slice(5, 7); d = +at.day.slice(8); h = +at.t.slice(0, 2); mi = at.t.slice(3);
          } catch (e) { return null; }   /* a zone the browser does not know: the raw value shows */
        } else { mo = t.getMonth() + 1; d = t.getDate(); h = t.getHours(); mi = ("0" + t.getMinutes()).slice(-2); }
      }
      var mon = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"][mo - 1];
      return mon + " " + d + " " + ((h % 12) || 12) + ":" + mi + " " + (h < 12 ? "AM" : "PM");
    };
    /* A TITLE BAR LIKE THE FORM'S (Michel, 2026-10-10: "the grid's header
       should be as big as the Form one"): ▦ and the words of the link that
       declared it — [The dogs](#) — or title="…". The table goes under it. */
    var link = el.querySelector ? el.querySelector("a") : null;
    var gridTitle = el.getAttribute("title") || (link ? (link.textContent || "").trim() : "");
    var wrap = document.createElement("div");
    wrap.className = "lc-datagrid" + (/^(true|1|on|yes)$/i.test(el.getAttribute("wrap") || "") ? " lc-dg-wrap" : "");
    wrap.setAttribute("data-bind", bindId);
    if (lcId) wrap.setAttribute("data-lc-id", lcId);
    /* a gate the author wrote on the grid stays the grid's: visible="= quiz.passed"
       (Michel, 2026-12-09, the bootcamp landing's offer opens on the fourth answer) */
    if (el.getAttribute("visible")) wrap.setAttribute("visible", el.getAttribute("visible"));
    if (el.getAttribute("chips")) wrap.setAttribute("chips", el.getAttribute("chips"));
    /* GATE 2 — the column settings this part declares, for the page's one check (cells.md) */
    (function () { var c = {}; ["sort", "columns", "dates", "locked", "compute", "databars"].forEach(function (k) { var v = el.getAttribute(k); if (v && !(k === "databars" && /^(true|1|on|yes)$/i.test(v.trim()))) c[k] = v; }); if (viewAttr === "graph") { if (el.getAttribute("by")) c.by = el.getAttribute("by"); var lk = linkSum(measureAttr); if (lk.col) c.measure = lk.col; } if (Object.keys(c).length) wrap.setAttribute("data-lc-cols", JSON.stringify(c)); })();

    el.parentNode.replaceChild(wrap, el);
    el = wrap;
    var bodyEl = el;
    if (gridTitle) {
      var bar = document.createElement("div");
      bar.className = "lc-datagrid-title lc-dg-titlebar";
      var glyph = document.createElement("span"); glyph.setAttribute("aria-hidden", "true"); glyph.textContent = "▦ "; bar.appendChild(glyph);   /* decoration, not text (♿, 2026-11-08) */
      var tn = document.createElement("span");
      tn.className = "lc-datagrid-name";
      tn.textContent = gridTitle;
      bar.appendChild(tn);
      bodyEl = document.createElement("div");
      bodyEl.className = "lc-dg-body";
      el.appendChild(bar);
      el.appendChild(bodyEl);
      el.classList.add("lc-dg-titled");
    }

    /* sort="-knowledge": a leading minus opens the table highest first — a
       ranking (Michel, 2026-12-02, the marketplace's traders) */
    var sortAsc = !(sortAttr && sortAttr.charAt(0) === "-");
    var sortCol = sortAttr ? sortAttr.replace(/^-\s*/, "") : null, page = 0;
    /* 🔎 THE QUIET FILTER (Michel, 2026-12-02: "a generic way to filter
       interactively a grid? like in excel? without too much noise when we
       don't need that"): one box under each header while 🔎 is on — text
       keeps the rows that contain it, >60 <=3 =exact !not compare; 🔎 again
       clears it. The reader's own view: nothing written, nothing published. */
    var fOn = false, fVals = {}, fFocus = null, fTimer = null;
    /* the reader's own choice of view, per page and grid, wins over the author's */
    var cardLayout = function () { try { var v = localStorage.getItem(viewKey + ":card"); return v === "beside" || v === "behind" ? v : "below"; } catch (e) { return "below"; } };
    var viewKey = "lc_view:" + location.pathname + "#" + (el.getAttribute("data-lc-id") || el.getAttribute("data-bind") || "");
    var colView = viewAttr === "columns" || viewAttr === "crossref", graphView = graphSaid, chartView = chartSaid, mapView = mapSaid, calView = calSaid, formView = formSaid;
    /* ONE BUTTON FOR EVERY VIEW (Michel, 2026-12-24: "grid, columns, matrix and graph are alternative
       views. A single discrete button should be able to offer the switch by default … the view switch
       should be available"): each view the rows can take is offered on every bound grid; the author's
       view= and by= say where it starts, views="rows, columns" narrows the offer, one alone locks it */
    var viewBorn = graphSaid ? "graph" : chartSaid ? "chart" : mapSaid ? "map" : calSaid ? "calendar" : formSaid ? "form" : colView ? (rowsAttr ? "crossref" : "columns") : "rows";
    var mayView = function (v) { return !viewsSaid.length || viewsSaid.indexOf(v) >= 0 || v === viewBorn; };
    var mine = function (k) { try { return localStorage.getItem(viewKey + k); } catch (e) { return null; } };
    var vk = mine("");
    if (vk && (mayView(vk) || vk === "columns" && mayView("crossref"))) { colView = vk === "columns"; graphView = vk === "graph"; chartView = vk === "chart"; mapView = vk === "map"; calView = vk === "calendar"; formView = vk === "form"; }
    /* the reader's own start and end, a chart's own field and look, a stack's layout: kept beside the view */
    var mineObj = function (k) { try { return JSON.parse(mine(k) || "{}") || {}; } catch (e) { return {}; } };
    var gMine = mineObj(":graph"), cMine = mineObj(":chart"), lMine = mineObj(":layout"), dMine = mineObj(":calendar"), pMine = mineObj(":map"), measureMine = mine(":measure") || "", playMine = mine(":play") || "";
    if (mayView("columns")) { if ("stack" in lMine) stackOn = !!lMine.stack; if ("lines" in lMine) linesOn = +lMine.lines || 0; }
    var chartDraw = null, chartWatch = null;
    var calDay = null, calScroll = null, calLeft = 0;   /* 📅 the day in sight, how far down its hours, and what it shows: a month, a month and a day, a week, some days */
    var calAt = null, calBack = null, calTall = [0, 0];   /* 📅 the month in sight; the one to come back to after a play; the tallest month so far */
    var placesAsked = false, placesKnown = null;   /* the towns' names: null not asked yet, true here, false out of reach */
    var mPin = null;   /* the pin whose arrows are all listed */
    var mBox = null, mDraw = null;   /* 🗺 the map outlives a repaint too; it leaves with its view */
    if (window.lcRegisterCleanup) window.lcRegisterCleanup(el, function () { if (mDraw) mDraw.remove(); mDraw = mBox = null; });
    var fBox = null, fChan = "", fSubs = [], fSaid = null;   /* ☷ the form, its channel, what it was last handed */
    var pBar = null, playSpeed = 1, flyFrom = null;   /* ▶ its hands and its pace; where each row stood before the view changed */
    var gBox = null, gDraw = null, gNode = null;   /* the drawing outlives a repaint: nodes glide, never jump */
    var keepRow = null;   /* the row picked before the view changed: the same one after */
    var dragKey = null;
    /* WHICH FIELD, when the class has several (Michel, 2026-12-06: "when a grid has multiple
       states and enums, a long press/tap on that button should offer to choose between which.
       Example: Touches") — the reader's pick, kept beside the view */
    var byChoice = "";
    try { byChoice = localStorage.getItem(viewKey + ":by") || ""; } catch (e) {}
    var rowsChoice = null;   /* the reader's rows: a field, "" for none, null = the author's by= */
    if (mayView("crossref")) rowsChoice = mine(":rows");
    /* CARDS BY THEIR CHIPS (Michel, 2026-12-09: "a filter for chips … so we can choose which
       cards to show based on the chips"): 🔎 in columns shows every chip value as a toggle;
       a value switched off hides its cards. The reader's choice is kept beside the view; the
       author may open the grid already filtered — chips="built: built" (only those values). */
    var chipOnly = {};
    String(el.getAttribute("chips") || "").split(";").forEach(function (part) {
      var m = /^\s*([\w-]+)\s*:\s*(.+)$/.exec(part);
      if (m) chipOnly[m[1]] = m[2].split(",").map(function (x) { return x.trim(); }).filter(Boolean);
    });
    var chipOff = null;
    try { chipOff = JSON.parse(localStorage.getItem(viewKey + ":chips") || "null"); } catch (e) {}
    var colW = {};   /* a column's width the reader dragged, kept across repaints */
    /* COLUMNS IN THE READER'S ORDER (Michel, 2026-11-01: "the end user should
       be able to change the columns' order with d&d"): dragged by the header,
       kept on this device for this grid; columns= stays the default; ↺ in
       the corner puts it back; reorder="false" keeps a grid fixed */
    var orderKey = "lc_colorder:" + location.pathname + location.hash + ":" + (lcId || bindId);
    var colOrder = null;
    try { colOrder = JSON.parse(localStorage.getItem(orderKey) || "null"); } catch (e) { colOrder = null; }
    var saveOrder = function (o) {
      colOrder = o;
      try { if (o) localStorage.setItem(orderKey, JSON.stringify(o)); else localStorage.removeItem(orderKey); } catch (e) {}
    };

    /* grid-to-grid master/detail, the light-table half: the AG road had
       master= + filter="local=masterKey" and this road silently ignored
       both, so on a runner page the detail grid showed everything and a
       click upstream changed nothing (Michel, 2026-08-21). Same contract,
       same attributes — one selection bus for both roads. */
    var masterRow = null, lastData = null, publishedFirst = false;
    var lastPubJson = null;   /* the selected row as last re-published after a repaint */
    var selKey = null;   /* the selected row's identity (obj name, else its index) */
    /* THE ROW YOU WERE ON, FOUND AGAIN BY WHAT IT HOLDS (Michel, 2026-10-20:
       "after inserting a line in a datagrid, the newly created line should
       remain the selected one"): a new row is saved, the table is read
       again and its objects are born anew with the table's ids — the old
       identity is gone, the content is not. Its signature: the values,
       without id, obj and the table's own notes. */
    var selSig = null;
    var sigOf = function (r) {
      if (!r) return null;
      var o = {};
      Object.keys(r).sort().forEach(function (k) { if (k !== "obj" && k !== "id" && k.charAt(0) !== "_") o[k] = String(r[k] == null ? "" : r[k]); });
      return JSON.stringify(o);
    };
    var touched = null;  /* the row a button just wrote — next() walks on from it */
    /* THROUGH A REFERENCE (2026-12-22, the ratings' matrix): filter="company.segment=obj" and
       sort="company.rank" read the field on the object the row points at — nothing recomputed
       per row (two computed columns over 729 ratings cost the CRM's opening 3 seconds) */
    var byObj = new Map();
    var through = function (row, path) {
      if (!path || path.indexOf(".") < 0) return row[path];
      var cls = bindId, o = row, names = path.split(".");
      for (var i = 0; i < names.length; i++) {
        if (!o) return undefined;
        if (i === names.length - 1) return o[names[i]];
        var f = (((window.lcModels || {})[cls] || {}).fields || {})[names[i]];
        if (!f || !f.ref) return undefined;
        var list = (window.lcDatasets || {})[f.ref] || [], idx = byObj.get(f.ref);
        if (!idx || idx.list !== list || idx.n !== list.length) {
          idx = { list: list, n: list.length, at: {} };
          list.forEach(function (r) { idx.at[String(r.obj)] = r; });
          byObj.set(f.ref, idx);
        }
        o = idx.at[String(o[names[i]])]; cls = f.ref;
      }
    };
    var filterKeys = null;
    if (masterId && filterExpr) {
      var fm = filterExpr.match(/^\s*([\w.-]+)\s*=\s*([\w-]+)\s*$/);
      if (fm) filterKeys = { local: fm[1], master: fm[2] };
    }
    if (filterKeys && window.lcMasterDetail) {
      /* THE PICK KEPT UNDER ITS MASTER (Michel, 2026-12-06, the CRM's waterfall: "if we
         select another Segment … a new waterfall with the first options open all
         along?"): this grid remembers the row picked under each master row; back on
         that master, the same row is lit again — the first one only when nothing was
         picked there, or the pick is gone */
      var pickUnder = {}, masterKey = null;
      window.lcMasterDetail.subscribe(masterId, function (row) {
        var mk = row && row[filterKeys.master] != null ? String(row[filterKeys.master]) : "";
        if (mk !== masterKey) {
          if (masterKey !== null && selKey) pickUnder[masterKey] = [selKey, selSig];
          var back = pickUnder[mk];
          selKey = back ? back[0] : null;
          selSig = back ? back[1] : null;
          masterKey = mk;
        }
        masterRow = row;
        /* the master moved: this grid's own detail (a bound form) must not
           keep showing a row that just got filtered away */
        publishedFirst = false;
        if (lastData) render(lastData);
      });
    }

    var liveSrc = null;   /* the live table a worked-out list follows, found at each paint */
    var onRemoteState = function (e) {
      if (!el.isConnected) { document.removeEventListener("lc-remote-state", onRemoteState); return; }
      var m = (window.lcModels || {})[bindId];
      if (lastData && (e.detail === (m ? m.src : bindId) || (liveSrc && e.detail === liveSrc))) render(lastData);
    };
    document.addEventListener("lc-remote-state", onRemoteState);

    var refWatch = {};
    function watchRefs(m) {
      if (!m) return;
      Object.keys(m.fields || {}).forEach(function (k) {
        var r = m.fields[k] && m.fields[k].ref;
        if (!r || refWatch[r]) return;
        refWatch[r] = 1;
        var L = window.lcDatasetListeners = window.lcDatasetListeners || {};
        var fn = function () { if (lastData) render(lastData); };
        fn._lcEl = el;
        (L[r] = L[r] || []).push(fn);
      });
    }

    /* DOC SHOWS THE ROWS ANOTHER WAY (Michel, 2026-12-25: "include a meaningful quick demo of the graph,
       chart and play"): a view borrowed for a moment, never kept — "graph: segment → stage",
       "chart: avg(chance) by segment", "map", "map: city", "map: start → finish", "calendar: due", "calendar: due, week", "columns: stage", "crossref: stage, priority", "rows"; "back"
       gives the reader's own view again. A view the author does not offer is not shown */
    var held = null;
    el._lcViewAs = function (spec) {
      var V = el._lcViews, m = /^\s*(\w+)\s*(?::\s*(.*?))?\s*$/.exec(String(spec || "back")), v = m ? m[1].toLowerCase() : "", rest = m && m[2] || "";
      if (!V) return false;
      if (v === "back") {
        if (!held) return false;
        playStop();
        graphView = held.g; chartView = held.c; mapView = held.mp; calView = held.cv; formView = held.f; dMine = held.dm; pMine = held.pm; calAt = calDay = null; colView = held.k; byChoice = held.by; rowsChoice = held.rows; gMine = held.gm; cMine = held.cm; measureMine = held.m;
        held = null;
      } else {
        if (!VIEWS[v] || V.list().indexOf(v) < 0 && !(v === "map" && V.mayMap())) return false;
        var two = rest.split(/\s*(?:→|->|,)\s*/).filter(Boolean), bar = /^(.*?)\s*\bby\s+([\w.]+)$/.exec(rest);
        if (v === "graph" && two.length !== 2) return false;
        playStop();
        if (!held) held = { g: graphView, c: chartView, mp: mapView, cv: calView, f: formView, dm: dMine, pm: pMine, k: colView, by: byChoice, rows: rowsChoice, gm: gMine, cm: cMine, m: measureMine };
        graphView = v === "graph"; chartView = v === "chart"; mapView = v === "map"; calView = v === "calendar"; formView = v === "form"; colView = v === "columns" || v === "crossref";
        if (v === "graph") gMine = { from: two[0], to: two[1] };
        if (v === "chart") { cMine = bar ? { by: bar[2] } : {}; measureMine = bar && bar[1] || "count"; }
        if (v === "map") pMine = two[0] ? { by: two } : {};
        if (v === "calendar") { var ends2 = two[1] && data.length && two[1] in data[0] ? two.splice(1, 1)[0] : ""; dMine = two[0] ? { by: two[0], to: ends2, show: two.slice(1).join(", ") } : {}; calAt = calDay = null; }
        if (v === "columns") { rowsChoice = ""; if (two[0]) byChoice = two[0]; }
        if (v === "crossref" && two.length === 2) { byChoice = two[0]; rowsChoice = two[1]; }
      }
      keepRow = el._lcRow ? el._lcRow.current() : null; gNode = null; flyFrom = el._lcSpots ? el._lcSpots() : null;
      render((window.lcDatasets || {})[bindId] || lastData);
      return true;
    };
    var VIEWS = { rows: ["▤", "Rows"], form: ["☷", "Form"], columns: ["▥", "Columns"], crossref: ["▦", "Crossref"], graph: ["🕸", "Graph"], chart: ["📊", "Chart"], map: ["🗺️", "Map"], calendar: ["📅", "Calendar"] };
    function viewPanel(anchor) {
      var old = document.querySelector(".lc-dg-viewpanel"), same = old && old._lcFor === el;
      document.querySelectorAll(".lc-dg-menu").forEach(function (m) { if (m._lcClose) m._lcClose(); else m.remove(); });
      if (same) return;
      var p = document.createElement("div"), pend = null;   /* pend: a graph asked for, its two ends not chosen yet */
      p.className = "lc-dg-menu lc-dg-viewpanel"; p._lcFor = el;
      p.setAttribute("role", "dialog"); p.setAttribute("aria-label", "how to see these rows");
      var escP = function (t) { return String(t == null ? "" : t).replace(/[&<>"']/g, function (c) { return "&#" + c.charCodeAt(0) + ";"; }); };
      var keep = function (k, v) { try { if (v == null) localStorage.removeItem(viewKey + k); else localStorage.setItem(viewKey + k, v); } catch (e) {} };
      var show = function () {   /* the choice made: kept for this reader on this device, and drawn */
        held = null;   /* Doc's borrowed view is the reader's now */
        keep("", graphView ? "graph" : chartView ? "chart" : mapView ? "map" : calView ? "calendar" : formView ? "form" : colView ? "columns" : "rows");
        keep(":by", byChoice || null); keep(":rows", rowsChoice); keep(":graph", JSON.stringify(gMine));
        keep(":chart", JSON.stringify(cMine)); keep(":calendar", JSON.stringify(dMine)); keep(":map", JSON.stringify(pMine)); keep(":layout", JSON.stringify(lMine)); keep(":measure", measureMine || null); keep(":play", playMine || null);
        keepRow = el._lcRow ? el._lcRow.current() : null; gNode = null; flyFrom = el._lcSpots ? el._lcSpots() : null;
        render((window.lcDatasets || {})[bindId] || lastData);
      };
      var to = function (v) {
        var V = el._lcViews; pend = null;
        if (v === "graph") {
          var a = gMine.from || (rowsAttr ? byAttr : ""), b = gMine.to || rowsAttr;
          if (!a || !b) { pend = { from: a, to: b }; return; }
        }
        graphView = v === "graph"; chartView = v === "chart"; mapView = v === "map"; calView = v === "calendar"; formView = v === "form"; colView = v === "columns" || v === "crossref";
        if (v === "columns") { rowsChoice = ""; if (V.byCands.indexOf(V.byF) < 0) byChoice = V.byCands[0]; }
        if (v === "crossref" && V.now !== "crossref") {
          var by = V.byF || V.dims[0];
          rowsChoice = rowsAttr && rowsAttr !== by && V.dims.indexOf(rowsAttr) >= 0 ? rowsAttr : V.dims.filter(function (c) { return c !== by; })[0];
        }
        show();
      };
      var set = function (k, v) {
        var V = el._lcViews;
        if (k === "by") { if (v === V.rowF) rowsChoice = V.byF; else if (V.rowF) rowsChoice = V.rowF; byChoice = v; show(); }
        else if (k === "rows") { byChoice = v === V.byF ? V.rowF : V.byF; rowsChoice = v; show(); }
        else if (k === "swap" && V.now === "crossref") { byChoice = V.rowF; rowsChoice = V.byF; show(); }
        else if (k === "stack") { stackOn = v === "1"; lMine.stack = stackOn ? 1 : 0; show(); }
        else if (k === "lines") { linesOn = +v; lMine.lines = linesOn; show(); }
        else if (k === "measure") { measureMine = v; show(); }
        else if (k === "bar") { cMine.by = v; delete cMine.type; show(); }
        else if (k === "cal") { dMine.by = v; calAt = calDay = null; show(); }
        else if (k === "show") { dMine.show = v; calScroll = null; show(); }
        else if (k === "map") { var was = V.M.at.k, end = V.M.to ? V.M.to.k : ""; pMine = { at: v, to: v === end ? was : end }; show(); }
        else if (k === "mapto") { pMine = { at: V.M.at.k, to: v }; show(); }
        else if (k === "swap" && V.now === "map") { pMine = { at: V.M.to.k, to: V.M.at.k }; show(); }
        else if (k === "type") { cMine.type = v; show(); }
        else if (k === "play") { playMine = v; playStop(); show(); }
        else {
          var o = pend || { from: V.G.from, to: V.G.to };
          if (k === "swap") { v = o.from; o.from = o.to; o.to = v; }
          else { var other = k === "from" ? "to" : "from"; if (o[other] === v) o[other] = o[k]; o[k] = v; }
          if (!o.from || !o.to) return;
          gMine.from = o.from; gMine.to = o.to; pend = null; graphView = true; colView = chartView = mapView = calView = formView = false; show();
        }
      };
      var paint = function () {
        var V = el._lcViews, now = pend ? "graph" : V.now;
        var opt = function (c, cur, more) { return "<option value='" + escP(c) + "'" + (c === cur ? " selected" : "") + ">" + escP(V.name(c) + (more || "")) + "</option>"; };
        var vals = function (c) {   /* a list of values shows its first ones */
          var f = V.model.fields[c] || {}, e = f.enum || [];
          return (f.state ? " (state)" : "") + (e.length ? " — " + e.slice(0, 3).map(function (v) { return f.state ? window.lcStateLook(V.model, v).label : f.dress ? window.lcEnumLook(f, v).label : v; }).join(" · ") + (e.length > 3 ? " …" : "") : "");
        };
        var field = function (k, label, inner) { return "<label for='lc-vp-" + k + "'>" + label + "</label><select id='lc-vp-" + k + "' data-k='" + k + "'>" + inner + "</select>"; };
        var dimsOf = function (list, cur) { return list.map(function (c) { return opt(c, cur, vals(c)); }).join(""); };
        var swap = "<button type='button' class='lc-dg-vswap' data-k='swap'>⇄ swap</button>", rest = "";
        var plain = function (list, cur) { return list.map(function (x) { return "<option value='" + escP(x[0]) + "'" + (String(x[0]) === String(cur) ? " selected" : "") + ">" + escP(x[1]) + "</option>"; }).join(""); };
        var measures = function (at, one) {   /* what an arrow or a bar says: how many, or a number column summed or averaged */
          var says = ["count"]; V.nums().forEach(function (c) { says.push("sum(" + c + ")", "avg(" + c + ")"); }); if (one) says.push("rows");
          if (says.indexOf(at) < 0) says.push(at);
          return plain(says.map(function (t) { return [t, V.said(t)]; }), at);
        };
        var asText = function (L) { return L.col ? L.fn + "(" + L.col + ")" : L.fn; };
        if (now === "columns") rest = (V.byCands.length > 1 ? field("by", "columns", dimsOf(V.byCands, V.byF)) : "")
          + field("stack", "laid out", plain([["0", "side by side"], ["1", "as stacked layers"]], stackOn ? 1 : 0))
          + (stackOn ? field("lines", "a layer shows", plain([["0", "all its cards"], ["1", "1 line of cards"], ["2", "2 lines of cards"], ["3", "3 lines of cards"]].concat(linesOn > 3 ? [[linesOn, linesOn + " lines of cards"]] : []), linesOn)) : "");
        if (now === "chart") rest = field("bar", V.C.date ? "one point per" : "one bar per", V.chartBy.map(function (c) { return opt(c, V.C.by, V.model && !V.dates[c] ? vals(c) : ""); }).join(""))
          + field("measure", "its height", measures(asText(V.C.L))) + field("type", "drawn as", plain([["bar", "bars"], ["line", "a line"]], V.C.type));
        /* what stands the rows somewhere, or on a day: said even when there is one, so the reader sees which */
        if (now === "map" && V.M) {
          var spots = V.mapBy(), at = V.M.at.k, end = V.M.to ? V.M.to.k : "", says = function (l) { return l.map(function (o) { return [o.k, o.name]; }); };
          rest = field("map", "each row stands at", plain(says(spots), at))
            + (spots.length > 1 ? field("mapto", "and goes to", plain([["", "nothing"]].concat(says(spots.filter(function (o) { return o.k !== at; }))), end)) : "")
            + (end ? swap + field("measure", "an arrow says", measures(asText(V.M.L), true)) : "");
        }
        if (now === "calendar") rest = field("cal", "each row stands on", V.calBy.map(function (c) { return opt(c, V.D.by); }).join("")) + field("show", "shows", plain(V.shows, V.D.show));
        if (now === "crossref") rest = field("by", "columns", dimsOf(V.dims, V.byF)) + field("rows", "rows", dimsOf(V.dims, V.rowF)) + swap;
        if (now === "graph") {
          var o = pend || V.G, ends = function (cur, other) {
            var g = V.pairs(other), all = function (l) { return l.map(function (c) { return opt(c, cur); }).join(""); };
            return (cur ? "" : "<option value='' selected>choose…</option>") + (g.likely.length && g.others.length ? "<optgroup label='likely'>" + all(g.likely) + "</optgroup><optgroup label='others'>" + all(g.others) + "</optgroup>" : all(g.likely.concat(g.others)));
          };
          rest = field("from", "each row starts at", ends(o.from, o.to)) + field("to", "and ends at", ends(o.to, o.from));
          if (!pend) {
            rest += swap + field("measure", "an arrow says", measures(asText(V.G.L), true));
          }
        }
        if (!pend && V.playWays.length > 1) rest += field("play", "▶ plays", plain(V.playWays, V.playWay));
        p.innerHTML = "<div class='lc-dg-vrow' role='group' aria-label='view'>" + V.list().map(function (v) {
          return "<button type='button' data-v='" + v + "' aria-pressed='" + (v === now) + "'><i aria-hidden='true'>" + VIEWS[v][0] + "</i>" + VIEWS[v][1] + "</button>";
        }).join("") + "</div>" + (rest ? "<div class='lc-dg-vset'>" + rest + "</div>" : "");
        p.querySelectorAll("[data-v]").forEach(function (b) {
          b.addEventListener("click", function (e) {
            e.stopPropagation(); to(b.getAttribute("data-v")); paint();
            /* it stays open whatever the view (Michel, 2026-12-28): a tap elsewhere, Escape or its button closes it */
            p.querySelector(pend ? "select" : "[aria-pressed='true']").focus();
          });
        });
        p.querySelectorAll("[data-k]").forEach(function (x) {
          var k = x.getAttribute("data-k");
          x.addEventListener(k === "swap" ? "click" : "change", function (e) {
            e.stopPropagation(); if (k !== "swap" && k !== "play" && k !== "mapto" && !x.value) return;
            set(k, x.value); paint();
            var again = p.querySelector("[data-k='" + k + "']"); if (again) again.focus();
          });
        });
        /* in sight, whatever the choice made it: under the button, never past an edge */
        var w = p.offsetWidth; p.style.left = (Math.max(8, Math.min(at0.right - w, window.innerWidth - w - 8)) + window.scrollX) + "px";
      };
      var at0 = anchor.getBoundingClientRect();
      if (anchor.classList.contains("lc-dg-gcap")) at0 = { right: at0.left + 300, bottom: at0.bottom };
      p.style.top = (at0.bottom + 4 + window.scrollY) + "px";
      var outside = function (e) {
        if (p.contains(e.target) || (el.contains(e.target) && e.target.closest(".lc-dg-viewbtn, .lc-dg-gcap"))) return;
        p._lcClose();
      };
      var esc1 = function (e) { if (e.key === "Escape") { e.stopPropagation(); p._lcClose(true); } };
      p._lcClose = function (back) {
        p.remove(); document.removeEventListener("click", outside, true); document.removeEventListener("keydown", esc1, true);
        var b = back && el.querySelector(".lc-dg-viewbtn"); if (b) b.focus();
      };
      document.body.appendChild(p); paint();
      document.addEventListener("click", outside, true); document.addEventListener("keydown", esc1, true);
      p.querySelector("[aria-pressed='true']").focus();
      /* the towns and countries are read the first time views are looked at: then the map joins them */
      if (el._lcViews.placesDue()) {
        p.setAttribute("aria-busy", "true");
        window.lcPlacesLoad(function (ok) {
          p.removeAttribute("aria-busy"); if (!ok || !p.isConnected) return;
          var a = document.activeElement, k = a && p.contains(a) && (a.getAttribute("data-v") ? "[data-v='" + a.getAttribute("data-v") + "']" : "[data-k='" + a.getAttribute("data-k") + "']");
          el._lcViews.afresh(); paint(); if (k && p.querySelector(k)) p.querySelector(k).focus();
        });
      }
    }

    /* 🎬 IMMERSIVE (Michel, 2026-12-27: "showing events with images and notes in an emersing way" → "Go
       immersive walk"): the walk takes the whole screen — flyover="true" at once, else ⛶ in the show's
       bar. The browser's top layer holds it (popover), so no frame, tab or column of the page cuts it */
    var immersed = false, story = null, storyRow = null, pair = null;
    /* 🕰 THEN AND NOW (Michel, 2026-12-27: "position the camera as the bearing and morph them, from past to
       present, then fly over the next photo"): a row with a `now` picture beside its `photo`. The map gets
       there first, looking the same way; the old picture comes over it, melts into today's, and leaves with
       the stop. `match` says four points seen on both, in % — "x y, x y, x y, x y = x y, x y, x y, x y",
       old first — and today's picture is laid on the old one by them */
    function pairFit(P, Q) {   /* the plane that carries the four points Q onto P, as CSS writes it */
      var M = [], i, j, k;
      for (i = 0; i < 4; i++) { var x = Q[i][0], y = Q[i][1], u = P[i][0], v = P[i][1]; M.push([x, y, 1, 0, 0, 0, -u * x, -u * y, u], [0, 0, 0, x, y, 1, -v * x, -v * y, v]); }
      for (i = 0; i < 8; i++) {
        for (k = i, j = i + 1; j < 8; j++) if (Math.abs(M[j][i]) > Math.abs(M[k][i])) k = j;
        var t = M[i]; M[i] = M[k]; M[k] = t; if (Math.abs(M[i][i]) < 1e-9) return "";   /* three of them in line: no plane */
        for (j = 0; j < 8; j++) if (j !== i) { var f = M[j][i] / M[i][i]; for (k = i; k < 9; k++) M[j][k] -= f * M[i][k]; }
      }
      var h = M.map(function (m, n) { return m[8] / m[n]; });
      return "matrix3d(" + [h[0], h[3], 0, h[6], h[1], h[4], 0, h[7], 0, 0, 1, 0, h[2], h[5], 0, 1].join(",") + ")";
    }
    function pairOf(r, pic, now, host, slide) {
      var box = document.createElement("div"), a = new Image(), b = new Image(), mine = { hand: false }, got = 0, timer = 0;
      box.className = "lc-dg-thennow"; box.setAttribute("aria-hidden", "true"); b.alt = a.alt = ""; box.appendChild(b); box.appendChild(a);
      var pts = String(r.match || "").split("=").map(function (h) { return h.split(",").map(function (q) { return q.trim().split(/\s+/).map(Number); }).filter(function (q) { return q.length === 2 && q.every(isFinite); }); });
      var four = pts.length === 2 && pts[0].length === 4 && pts[1].length === 4;
      function wide(P) { return Math.abs(P.reduce(function (t, q, k) { var n = P[(k + 1) % 4]; return t + q[0] * n[1] - n[0] * q[1]; }, 0)); }
      var far = four && wide(pts[1]) < wide(pts[0]);   /* the photo taken closer is the frame, so that the other fills it to the edges */
      function fit() {   /* as large as the place beside the card allows, the frame's own shape */
        if (got < 2 || !story) return;
        var f = four && !far ? b : a, g = f === a ? b : a, F = pts[f === a ? 0 : 1], G = pts[f === a ? 1 : 0];
        var phone = window.innerWidth <= 700, H = host.clientHeight - (pBar ? pBar.offsetHeight : 0), top = phone ? 58 : 20, w = phone ? host.clientWidth - 16 : host.clientWidth - story.offsetWidth - 60, h = (phone ? H - story.offsetHeight - 18 : H - 20) - top;
        var k = f.naturalWidth / f.naturalHeight, bw = Math.min(w, h * k), bh = bw / k;
        box.style.width = bw + "px"; box.style.height = bh + "px"; box.style.left = (phone ? 8 : 20) + (w - bw) / 2 + "px"; box.style.top = top + (h - bh) / 2 + "px";
        if (!four) return;
        var gh = bw * g.naturalHeight / g.naturalWidth, m = pairFit(F.map(function (q) { return [q[0] * bw / 100, q[1] * bh / 100]; }), G.map(function (q) { return [q[0] * bw / 100, q[1] * gh / 100]; }));
        if (m) { g.style.height = gh + "px"; g.style.transform = m; }
      }
      mine.melt = function (v) { v = Math.max(0, Math.min(1, v)); a.style.opacity = 1 - v; slide.value = Math.round(v * 100); slide.setAttribute("aria-valuetext", v < .5 ? "then" : "now"); };
      mine.show = function (on) { box.classList.toggle("lc-dg-seen", on && got === 2); };
      mine.at = function (u, last) {   /* the stop's own clock, 0 to 1: the flight, the old picture, the melt, today's, the way out */
        if (u > .34) mine.show(last || u < .95);
        if (!mine.hand) mine.melt((u - .5) / .28);
      };
      mine.soon = function (ms) { clearTimeout(timer); timer = setTimeout(function () { mine.show(true); }, ms); };   /* led by hand: it comes, and waits for the slider */
      mine.end = function () { clearTimeout(timer); window.removeEventListener("resize", fit); box.classList.remove("lc-dg-seen"); setTimeout(function () { box.remove(); }, 900); if (pair === mine) pair = null; };
      slide.addEventListener("input", function () { mine.hand = true; mine.melt(slide.value / 100); mine.show(true); });
      [a, b].forEach(function (x) { x.onload = function () { got++; fit(); }; x.onerror = function () { slide.parentNode.remove(); mine.end(); }; });
      a.src = r[pic]; b.src = r[now]; window.addEventListener("resize", fit); host.appendChild(box); mine.melt(0);
      return mine;
    }
    function immerse() {
      if (immersed) return; immersed = true;
      el.classList.add("lc-dg-immersed"); el.setAttribute("role", "dialog"); el.setAttribute("aria-modal", "true"); el.setAttribute("aria-label", gridTitle || bindId);
      try { if (el.showPopover) { el.setAttribute("popover", "manual"); el.showPopover(); } } catch (e) { el.removeAttribute("popover"); }
      document.documentElement.style.overflow = "hidden";
      document.addEventListener("keydown", wideKeys, true); document.addEventListener("focusin", wideFocus);
    }
    function emerge() {
      if (!immersed) return; immersed = false;
      if (el.hasAttribute("popover")) { try { el.hidePopover(); } catch (e) {} el.removeAttribute("popover"); }
      el.classList.remove("lc-dg-immersed"); ["role", "aria-modal", "aria-label"].forEach(function (k) { el.removeAttribute(k); });
      document.documentElement.style.overflow = "";
      document.removeEventListener("keydown", wideKeys, true); document.removeEventListener("focusin", wideFocus);
      if (story) story.remove(); story = storyRow = null; if (pair) pair.end();
      setTimeout(function () { var b = el.isConnected && el.querySelector(".lc-dg-playbtn"); if (b) { b.focus({ preventScroll: true }); el.scrollIntoView({ block: "nearest" }); } }, 0);
    }
    function wideKeys(e) {   /* ← → the stops, space holds, Escape leaves */
      if (!el.isConnected) { emerge(); return; }
      var k = e.key, d = k === "ArrowRight" || k === "PageDown" ? 1 : k === "ArrowLeft" || k === "PageUp" ? -1 : 0;
      if (k === "Escape") playStop();
      else if (d && playing && !(e.target.tagName === "INPUT")) { if (playing.k + d >= 0 && playing.k + d < playing.n) el._lcPlayTo(playing.k + d, true); }
      else if (k === " " && e.target.tagName !== "BUTTON" && pBar) pBar.firstChild.click();
      else return;
      e.preventDefault(); e.stopPropagation();
    }
    function wideFocus(e) { if (immersed && !el.contains(e.target) && pBar) pBar.firstChild.focus(); }
    var playEnd = function () {};   /* this paint's way back to every row */
    function playStop() { if (!playing) return; cancelAnimationFrame(playing.raf); playing = null; emerge(); el.removeAttribute("data-play"); bodyEl.style.minHeight = ""; playEnd(); }
    var owed = false;
    function render(data) {
      lastData = data;
      /* A CELL BEING TYPED IS NEVER REDRAWN UNDER THE FINGERS (2026-12-24: "Ana at 10:30" was saved as
         "10:" when the table's rows arrived mid-word — a classmate's change does the same): the
         redraw waits for the cell to close. Open with nothing typed yet, there is nothing to lose:
         it is redrawn, and the same cell opened again */
      var openTd = el.querySelector("td.lc-dg-typing"), reopen = null;
      if (openTd && openTd.textContent !== openTd._lcWas) { owed = true; return; }
      if (openTd) reopen = openTd._lcRowIs;
      owed = false;
      watchRefs((window.lcModels || {})[bindId]);
      /* the class's own icon and words on the grid's title (Michel, 2026-10-17:
         "replacing the grid generic emoji") */
      var cdoc = window.lcDocOf && (window.lcModels || {})[bindId] ? window.lcDocOf(bindId) : null;
      var tbar = el.querySelector(".lc-dg-titlebar");
      var glyphEl = tbar && tbar.firstChild && tbar.firstChild.nodeType === 1 && tbar.firstChild.getAttribute("aria-hidden") === "true" ? tbar.firstChild : null;
      if (glyphEl) {
        glyphEl.textContent = (cdoc && cdoc.icon ? cdoc.icon : "▦") + " ";
        if (cdoc && cdoc.text) tbar.title = cdoc.text; else tbar.removeAttribute("title");
      }
      /* a list read from elsewhere — itself, or behind the query it shows:
         the corner's ↻ reads it again (Michel, 2026-10-18: "keep the style
         defined page 3… when data is R/O, there is no + and it starts from
         right to left") */
      var roRemote = null;
      if (window.lcRemote && !(window.lcRemote[bindId] && window.lcRemote[bindId].db)) {
        if (window.lcRemote[bindId]) roRemote = bindId;
        else {
          var qEl = document.querySelector(".lc-query[data-lc-id='" + bindId + "']");
          ((qEl && qEl.getAttribute("data-bind")) || "").split(",").forEach(function (b) {
            b = b.trim(); if (!roRemote && window.lcRemote[b] && !window.lcRemote[b].db) roRemote = b;
          });
        }
      }
      /* ● ↻ A LIST WORKED OUT FROM A LIVE TABLE (Michel, 2026-12-10, the marketplace's
         traders: "why not having there a refresh button for the grid? It's a query, so
         R/O, but not live"): it was live all along — the table behind it reads itself
         again and the answer follows — but its corner said nothing. Now it wears the
         table's ● and ↻, and ↻ reads that table again. */
      liveSrc = null;
      if (!(window.lcRemote && window.lcRemote[bindId] && window.lcRemote[bindId].db) && window.lcLiveOf) {
        var behind = function (id) {
          var m = (window.lcModels || {})[id], out = [id];
          if (m && m.src && m.src !== id) out.push(m.src);
          return out;
        };
        behind(bindId).forEach(function (id) {
          var qEl = document.querySelector(".lc-query[data-lc-id='" + id + "']");
          ((qEl && qEl.getAttribute("data-bind")) || "").split(",").forEach(function (b) {
            b = b.trim(); if (!b || liveSrc) return;
            behind(b).forEach(function (x) { if (!liveSrc && window.lcLiveOf(x)) liveSrc = x; });
          });
        });
      }
      if (data && filterKeys && masterRow) {
        data = data.filter(function (r) {
          return through(r, filterKeys.local) === masterRow[filterKeys.master];
        });
      }
      /* AN EMPTY CLASS STILL HAS ITS COLUMNS (Michel, 2026-10-17: "read the
         empty grid with the class, let students add new objects"): a grid on
         a class whose list is empty shows the class's fields as headers and
         ➕ New, never "No data" */
      /* a class whose list failed to load: the list's own words, not a row */
      var mdl0 = (window.lcModels || {})[bindId];
      /* a class that came through a link (lc://): ↻ asks its server again (Michel, 2026-10-20) */
      if (!roRemote && mdl0 && mdl0.remote) roRemote = "lc:" + bindId;
      var srcErr = mdl0 && mdl0.src && (window.lcDatasets[mdl0.src] || [])[0] && window.lcDatasets[mdl0.src][0]["⚠️"];
      if (srcErr) data = [];
      var emptyModel = (!data || !data.length) && (window.lcModels || {})[bindId];
      if ((!data || !data.length) && !emptyModel) {
        if (selKey && lcId && window.lcMasterDetail) { selKey = null; window.lcMasterDetail.publish(lcId, null); }
        /* empty for a moment (a class publishes before its rows arrive):
           when rows come, the first one is selected AND announced again —
           the card said "(no data)" over a lit row (Michel, 2026-10-16) */
        publishedFirst = false; lastPubJson = null;
        bodyEl.innerHTML = emptyMsg
          ? "<p style='color:var(--lc-ink-mute,#616161);font-size:.85em;padding:.5em 0'>" + emptyMsg + "</p>"
          : "<p style='color:var(--lc-ink-mute,#616161);font-size:.85em'>⚠ No data: <code>" + bindId + "</code></p>";
        return;
      }
      if (emptyModel) {
        data = [];
        if (selKey && lcId && window.lcMasterDetail) { selKey = null; window.lcMasterDetail.publish(lcId, null); }
        publishedFirst = false; lastPubJson = null;
      }
      var allCols = data.length ? Object.keys(data[0])
        : (emptyModel.order || Object.keys(emptyModel.fields)).filter(function (c) { return !emptyModel.fields[c] || !emptyModel.fields[c].hidden; });
      /* a row with a url opens it — only on a plain grid: a grid that feeds a
         form or a detail (an id, a class) selects its row, the form's ↗ Open
         navigates when asked (Michel, 2026-12-02, the CRM's companies: "when I
         click a row, anywhere … it navigates to the website. So I can't even
         select the line") */
      var urlCol  = allCols.indexOf("url") >= 0 && !lcId && !model ? "url" : null;
      /* a grid on a CLASS (a class is a dataset): the model says which cell
         is the state, which are typed, which are locked; obj is the object's
         name, the grid's own business, never a column */
      var model = (window.lcModels || {})[bindId] || null;
      /* A CLASS BUILT ON A QUERY IS READ-ONLY BY NATURE (Michel, 2026-12-07, the
         marketplace's traders: "should not let delete available in the grid,
         since it's based on a query"): its rows are answers, not records — no
         ＋, no 🗑, no cell to type in; its properties and its verbs stay. */
      if (window.lcDerivedClass(model)) editSaid = "false";
      var cols    = allCols.filter(function (c) { return c !== "url" && !(model && (c === "obj" || c.charAt(0) === "_" || !model.fields[c] || model.fields[c].hidden)); });
      /* a class's columns in the class's order, whatever order the rows
         bring them in — a database hands them back alphabetically (Michel,
         2026-10-17: Dog, Hour, Walker for dog, walker, hour) */
      if (model && model.order) {
        var ord = model.order;
        cols.sort(function (a, b) {
          var i = ord.indexOf(a), j = ord.indexOf(b);
          return (i < 0 ? 1e6 : i) - (j < 0 ? 1e6 : j);
        });
      }
      if (shownCols.length) cols = shownCols.filter(function (c) { return allCols.indexOf(c) >= 0; });
      if (reorderOk && colOrder && colOrder.length) {
        var dflt = cols.slice();
        cols = colOrder.filter(function (c) { return dflt.indexOf(c) >= 0; })
          .concat(dflt.filter(function (c) { return colOrder.indexOf(c) < 0; }));
      }
      function esc(s) { return String(s == null ? "" : s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/'/g, "&#39;"); }
      /* ▮ databars="true": every column of numbers but id (Michel, 2026-12-10: "make that generic,
         but configurable") — a column is numeric when every value it holds reads as a number */
      var numCols = cols.filter(function (c) {
        if (c === "id" || c === "obj") return false;
        var seen = 0, ok = (data || []).every(function (r) {
          var v = r[c]; if (v === "" || v == null) return true;
          seen++; return typeof v === "number" || (typeof v === "string" && /^-?\d+(\.\d+)?$/.test(v.trim()));
        });
        return ok && seen > 0;
      });
      /* ▮ IN 🔎 (Michel, 2026-12-10: "make them active … on the research header, when it's open"):
         the reader's own bars — a ▮ beside each number column's filter box, on or off, kept on
         this device for this grid; the author's databars= is where it starts */
      var barPick = {};
      try { barPick = JSON.parse(localStorage.getItem(viewKey + ":bars") || "{}") || {}; } catch (e) { barPick = {}; }
      var barDefault = function (c) { return barAll ? numCols.indexOf(c) >= 0 : barNamed.indexOf(c) >= 0; };
      barCols = cols.filter(function (c) { return c in barPick ? !!barPick[c] && numCols.indexOf(c) >= 0 : barDefault(c); });
      /* ▮ the column's reach, over every row (not the page shown): its largest and its lowest */
      var barReach = {};
      barCols.forEach(function (c) {
        var hi = 0, lo = 0;
        (data || []).forEach(function (r) { var n = Number(r[c]); if (r[c] !== "" && r[c] != null && isFinite(n)) { hi = Math.max(hi, n); lo = Math.min(lo, n); } });
        barReach[c] = { hi: hi, lo: lo };
      });
      function barred(td, v, c) {
        var n = Number(v), R = barReach[c];
        if (v === "" || v == null || !isFinite(n) || !R || (R.hi - R.lo) <= 0) return td;
        var span = R.hi - R.lo, z = 100 * (-R.lo) / span;          /* where zero sits, in % of the cell */
        var a = n >= 0 ? z : z - 100 * (-n) / span, b = n >= 0 ? z + 100 * n / span : z;
        var tint = n >= 0 ? "rgba(37,99,235,.18)" : "rgba(220,38,38,.2)";
        var bg = "linear-gradient(90deg,transparent " + a.toFixed(1) + "%," + tint + " " + a.toFixed(1) + "%," + tint + " " + b.toFixed(1) + "%,transparent " + b.toFixed(1) + "%)";
        return td.replace(/^<td/, "<td data-lc-bar='" + Math.round(b - a) + "' style='background-image:" + bg + "'");
      }
      /* REQUIRED (Michel, 2026-10-24): a blank value of a required attribute is
         marked, and its row waits — never saved blank, never refused on sight */
      function dressedCell(row, c, idx) {
        var td = dressedCell0(row, c, idx), f = model.fields[c];
        if (!f || !f.req || !(row[c] == null || String(row[c]).trim() === "")) return td;
        return td.replace(/^<td/, "<td data-lc-missing='1' title='" + esc(c) + " is required'");
      }
      /* the gutter: ⋯ for a class with no state; a subclass's row wears its
         class's icon there (Michel, 2026-10-17) — a tap still opens its verbs */
      /* every class grid wears the gutter (Michel, 2026-10-18: "the grid in page 1 was not upgraded
         to follow the UX decided in page 3" — "Gutter?") — stages or not */
      var gut = !!model;
      /* not lcWhen (topbar.md): that one reads a UTC stamp with its zone; a
         datetime attribute is local, zoneless, and reads as "Oct 20 10:15" —
         its date always, today included: a column where one row says
         "15:35" and the next "Oct 19 10:15" reads as two formats
         (Michel, 2026-10-20, the walk log) */
      window.lcTimeShort = window.lcTimeShort || function (iso) {
        var s = String(iso == null ? "" : iso), m = /^(\d{4})-(\d\d)-(\d\d)[T ](\d\d):(\d\d)/.exec(s);
        if (!m) return s;
        var mon = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"][+m[2] - 1];
        return mon + " " + (+m[3]) + " " + m[4] + ":" + m[5];
      };
      var gutTd = function (idx) {
        var r = sorted[idx] || {}, kd = r._kind && window.lcDocOf ? window.lcDocOf(r._kind) : null;
        var mark = kd && kd.icon ? kd.icon : "⋯", tip = (r._kind ? "a " + r._kind + " — " : "") + "what this one can do";
        return "<td class='lc-dg-gut' data-row='" + idx + "'><button type='button' class='lc-dg-rowmenu" + (kd && kd.icon ? " lc-dg-kindmark" : "") + "'"
          + " title='" + esc(tip) + "' aria-label='" + esc(tip) + "'><span aria-hidden='true'>" + esc(mark) + "</span></button></td>";   /* the glyph is decoration: the label speaks, the ♿ contrast rule has no text to weigh (2026-11-08) */
      };
      function dressedCell0(row, c, idx) {
        var v = row[c] !== undefined && row[c] !== null ? row[c] : "";
        var f = model.fields[c];
        if (f && f.state) {
          var sm = (row._kind && (window.lcModels || {})[row._kind]) || model;
          var look = window.lcStateLook(sm, v);
          var wide = (f.enum || []).reduce(function (m, s) { return Math.max(m, window.lcStateLook(sm, s).label.length); }, look.label.length);
          /* the chip alone: the verbs live in the gutter, for every class
             (Michel, 2026-10-18: "we replaced this by the gutter already") */
          return "<td class='lc-dg-state' data-row='" + idx + "' data-state='" + esc(v) + "'>"
            + "<span class='lc-dg-chip' style='min-width:" + wide + "ch;" + look.style + "'>" + esc(look.label) + "</span></td>";
        }
        /* a tap on a row SELECTS it; cells open for typing only when the
           grid says editable="true" — the detail form is where one edits
           (Michel, 2026-10-16) */
        /* A REFERENCE (Michel, 2026-10-17: "a picklist in the grid"): the
           cell names the referenced object by its first text attribute and
           picks among the referenced class's objects */
        if (f && f.ref) {
          var rr = f.part ? window.lcPartRefs(f.ref) : (window.lcDatasets || {})[f.ref] || [], lab = f.part ? "title" : refLabel(f.ref);
          var nameOf = function (r) { return r ? String(r[lab] != null && r[lab] !== "" ? r[lab] : r.obj) : ""; };
          var curR = rr.filter(function (r) { return String(r.obj) === String(v); })[0];
          /* a part on another page keeps its id, shown as it is */
          var shown = curR ? nameOf(curR) : (f.part && v != null ? String(v) : "");   /* plain, like any other cell; the icon is the column's */
          /* ☷ beside the name: the referenced object's card, under the grid (2026-12-07) */
          var refOpen = !f.part && curR ? "<button class='lc-dg-refopen' type='button' data-col='" + c + "' data-row='" + idx + "' title='" + esc(f.ref + " " + shown) + " — its card, under the grid' aria-label='" + esc("open the card of " + f.ref + " " + shown) + "'>☷</button>" : "";
          if (f.ro || editSaid === "false" || window.lcNotMine(model, row)) return "<td class='lc-dg-refro'>" + esc(shown) + refOpen + "</td>";
          /* a rich pick, like AG Grid's (Michel, 2026-10-17: "the picklist is
             a bit narrow"): the value and its icon, a ▾, a roomy list */
          return "<td class='lc-dg-refcell' data-col='" + c + "' data-row='" + idx + "' data-ref='" + esc(f.ref) + "' title='pick a " + esc(f.ref) + "'>"
            + "<span class='lc-dg-refval'>" + esc(shown) + "</span>" + refOpen + "<span class='lc-dg-caret'>⌄</span></td>";
        }
        /* a datetime reads as Oct 18 13:15, its date always (Michel, 2026-10-20; time-only today until then) */
        if (f && f.t === "datetime") v = window.lcTimeShort(v);
        if (!f || f.ro || editSaid === "false" || window.lcNotMine(model, row)
            || (f.col === "_owner" && row.id != null && row.id !== "")) return "<td>" + esc(v) + "</td>";
        if (f.enum)
          /* a pick list names its column: a screen reader says what it picks (a11y scan, 2026-12-19) */
          return "<td><select class='lc-dg-pick' aria-label='" + esc(c) + "' data-col='" + c + "' data-row='" + idx + "'"
            + (f.dress && window.lcEnumLook(f, v).style ? " style='" + window.lcEnumLook(f, v).style + "'" : "") + ">"
            + [""].concat(f.enum).map(function (o) { return "<option value='" + esc(o) + "'" + (String(o) === String(v) ? " selected" : "") + ">" + esc(f.dress ? window.lcEnumLook(f, o).label : o) + "</option>"; }).join("")
            + "</select></td>";
        return "<td class='lc-dg-typed' title='double click to edit' data-col='" + c + "' data-row='" + idx + "'"
          + " inputmode='" + (f.t === "int" || f.t === "float" ? "decimal" : "text") + "'>" + esc(v) + "</td>";
      }

      var sorted = data.slice();
      var fText = function (row, c) {
        var v = row[c], f = model && model.fields && model.fields[c];
        if (f && f.ref && !f.part) {
          var rr = (window.lcDatasets || {})[f.ref] || [], lab = window.lcRefLabel ? window.lcRefLabel(f.ref) : "obj";
          for (var ri = 0; ri < rr.length; ri++) if (rr[ri] && String(rr[ri].obj) === String(v)) { v = rr[ri][lab]; break; }
        }
        return v == null ? "" : String(v);
      };
      var fPass = function (txt, q) {
        q = String(q || "").trim();
        if (!q) return true;
        var m = /^(>=|<=|>|<|=|!)\s*(.*)$/.exec(q), low = txt.toLowerCase();
        if (!m) return low.indexOf(q.toLowerCase()) >= 0;
        var w = m[2].toLowerCase();
        if (m[1] === "!") return !w || low.indexOf(w) < 0;
        if (m[1] === "=") return low === w;
        var a = parseFloat(txt), b = parseFloat(m[2]);
        if (isNaN(a) || isNaN(b)) return false;
        return m[1] === ">" ? a > b : m[1] === "<" ? a < b : m[1] === ">=" ? a >= b : a <= b;
      };
      var fShown = data.length;
      if (fOn) {
        sorted = sorted.filter(function (row) {
          return cols.every(function (c) { return fPass(fText(row, c), fVals[c]); })
            && (!fVals["*"] || cols.some(function (c) { return fPass(fText(row, c), fVals["*"]); }));
        });
        fShown = sorted.length;
      }
      if (sortCol !== null) {
        sorted.sort(function (a, b) {
          var va = through(a, sortCol), vb = through(b, sortCol);
          /* words compare as a reader would: "abeera" before "DWLERS" */
          var na = Number(va), nb = Number(vb), num = va !== "" && vb !== "" && va != null && vb != null && !isNaN(na) && !isNaN(nb);
          var diff = num ? na - nb
            : (typeof va === "string" && typeof vb === "string")
            ? va.localeCompare(vb, undefined, { sensitivity: "base" })
            : (va > vb ? 1 : va < vb ? -1 : 0);
          return sortAsc ? diff : -diff;
        });
      }
      /* THE ROWS AS THE TABLE HAS THEM: what a check, a cell and next() read, whatever view is on */
      var asRows = sorted.slice(), byCands = [];
      /* ▥ the field the columns stand on: by=, else the state, else the first enum shown */
      var byF = null, colVals = null, rowF = null, rowVals = null, dims = [];
      if (model) {
        /* every field the columns may stand on: the state, then every enum of the class, shown or not */
        byCands = (model.order || Object.keys(model.fields)).filter(function (c) {
          var f = model.fields[c]; return f && !f.hidden && f.enum && f.enum.length;
        });
        byCands.sort(function (a, b) { return (model.fields[b].state ? 1 : 0) - (model.fields[a].state ? 1 : 0); });
        /* a matrix may also stand on a reference: a criterion, a company */
        dims = byCands.concat((model.order || Object.keys(model.fields)).filter(function (c) {
          var f = model.fields[c]; return f && !f.hidden && f.ref && !f.part && byCands.indexOf(c) < 0;
        }));
        var byName = (byChoice && dims.indexOf(byChoice) >= 0 ? byChoice : "") || byAttr || model.state || byCands[0] || "";
        var rowName = rowsChoice != null ? rowsChoice : rowsAttr;
        /* the reader put on the columns what the author has on the rows: the two swap */
        if (rowName && rowName === byName) rowName = rowsChoice != null ? "" : byAttr;
        var bf = byName && model.fields[byName];
        if (bf && dims.indexOf(byName) >= 0) {
          byF = byName;
          if (dims.indexOf(rowName) >= 0 && rowName !== byName) rowF = rowName;
          colVals = bf.enum && bf.enum.length ? (bf.state || bf.req || rowF ? [] : [""]).concat(bf.enum.map(String)) : [];
        }
      }
      var colsOn = colView && !!byF;
      if (colsOn && model) {
        if (!chipOff) {          /* first paint: the author's default, as switched-off values */
          chipOff = {};
          Object.keys(chipOnly).forEach(function (c) {
            var f = model.fields[c]; if (!f) return;
            var all = f.state ? (model.states || []) : (f.enum || []);
            all.forEach(function (v) { if (chipOnly[c].indexOf(String(v)) < 0) (chipOff[c] = chipOff[c] || {})[String(v)] = 1; });
          });
        }
        sorted = sorted.filter(function (row) {
          return Object.keys(chipOff).every(function (c) { return !chipOff[c][row[c] == null ? "" : String(row[c])]; });
        });
        fShown = sorted.length;   /* 🔎's count says what the cards show */
      }
      if (colsOn) {
        /* a reference's heads follow the referenced list, only those met here — or the grid's
           sort= when it goes through that field (sort="company.rank": companies best first, on
           the rows or, swapped, on the columns); a plain sort orders the rows */
        var bySort = function (c) {
          if (!model.fields[c].ref || sortCol === null) return false;
          var p = String(sortCol).split(".");
          return p.length > 1 ? p[0] === c : c === rowF;
        };
        var inOrder = function (c) { var out = []; sorted.forEach(function (r) { var v = r[c] == null ? "" : String(r[c]); if (out.indexOf(v) < 0) out.push(v); }); return out; };
        var met = function (c) { var m = {}; sorted.forEach(function (r) { m[r[c] == null ? "" : String(r[c])] = 1; }); return m; };
        var inList = function (c) {
          var f = model.fields[c], m = met(c);
          return f.ref ? ((window.lcDatasets || {})[f.ref] || []).map(function (r) { return String(r.obj); }).filter(function (v) { return m[v]; }) : (f.enum || []).map(String);
        };
        if (model.fields[byF].ref) colVals = bySort(byF) ? inOrder(byF) : inList(byF);
        if (rowF) {
          rowVals = bySort(rowF) ? [] : inList(rowF);
          sorted.forEach(function (r) { var v = r[rowF] == null ? "" : String(r[rowF]); if (rowVals.indexOf(v) < 0) rowVals.push(v); });
        }
        /* a value the class does not list still gets its column, at the end */
        sorted.forEach(function (r) { var v = r[byF] == null ? "" : String(r[byF]); if (colVals.indexOf(v) < 0) colVals.push(v); });
        /* the cards in the order they are drawn, column after column (the selection walks this order) */
        var grouped = [];
        if (rowF) {   /* a matrix is drawn row after row, then column after column */
          var place = function (r) { return rowVals.indexOf(r[rowF] == null ? "" : String(r[rowF])) * colVals.length + colVals.indexOf(r[byF] == null ? "" : String(r[byF])); };
          grouped = sorted.map(function (r, i) { return [place(r), i, r]; }).sort(function (a, b) { return a[0] - b[0] || a[1] - b[1]; }).map(function (x) { return x[2]; });
        } else colVals.forEach(function (v) { sorted.forEach(function (r) { if ((r[byF] == null ? "" : String(r[byF])) === v) grouped.push(r); }); });
        sorted = grouped;
      }
      var G = graphView ? graphOf() : null, graphOn = !!G && !G.why;
      var C = chartView && data.length ? chartOf() : null, chartOn = !!C;
      var M = mapView && data.length ? mapOf() : null, mapOn = !!M;
      var D = calView && data.length ? calOf() : null, calOn = !!D, formOn = formView && data.length > 0, listed = graphOn || chartOn || mapOn || calOn || formOn;   /* a drawing, its rows listed under it */
      var picks = listed ? ".lc-dg-gitem" : colsOn ? ".lc-dg-card" : "tbody tr";   /* what shows a row here */
      var total = sorted.length, pp = colsOn || listed ? (total || 1) : (perPage || total || 1);
      var pages = Math.max(1, Math.ceil(total / pp));
      /* an empty list made 0 / 0 a page number that stuck, and no row ever
         showed again — the page is always a number, the first one at worst */
      page = Math.min(page || 0, pages - 1);
      var slice = sorted.slice(page * pp, (page + 1) * pp);

      var boxed = !colsOn && !listed && !!(height || el._lcH);   /* a grid without height= scrolls once the reader sized it */
      function vgripHtml() { return resizeOk ? "<div class='lc-dg-vgrip' title='drag to resize — double-click: back to its height'></div>" : ""; }
      function tableHtml() { return (boxed ? "<div class='lc-dg-scroll' style='max-height:" + (el._lcH || height) + "px'>" : "")
        + "<table class='lc-dg-table'><thead><tr>"
        + (gut ? "<th class='lc-dg-gut' aria-label='actions'></th>" : "")
        + cols.map(function (c) {
            var arrow = sortCol === c ? (sortAsc ? " ↑" : " ↓") : "";
            var hint = hints[c] ? " title='" + hints[c].replace(/'/g, "&#39;") + "' class='lc-th-hint'" : "";
            var label = window.lcPrettifyKey ? window.lcPrettifyKey(c) : c;
            /* a reference's column wears its class's icon (its docstring) */
            var rf = model && model.fields[c] && model.fields[c].ref;
            var rdoc = rf && window.lcDocOf ? window.lcDocOf(rf) : null;
            if (rdoc && rdoc.icon) label = rdoc.icon + " " + label;
            if (model && model.fields[c] && model.fields[c].req) label += " ✱";
            var cw = colW[c] ? " style='width:" + colW[c] + "px;min-width:" + colW[c] + "px'" : "";
            return "<th data-col='" + c + "'" + hint + cw + ">" + label + arrow + "<span class='lc-dg-grip' title='drag to resize'></span></th>";
          }).join("") + "</tr>"
        + (fOn ? "<tr class='lc-dg-frow'>" + (gut ? "<th class='lc-dg-gut'></th>" : "")
            + cols.map(function (c, ci) {
                /* a column with choices — an enum, a state, a link, or a dozen values at
                   most — offers them as a pick list; typing an expression still works
                   (Michel, 2026-12-02: "if the attribute/column is an enum or state, or
                   object, it should propose a picklist … even if a text based
                   expression is also already possible") */
                var f = model && model.fields && model.fields[c], ch = null;
                if (f && f.enum && f.enum.length) ch = f.enum.map(String);
                else if (f && f.ref && !f.part) {
                  var lab = window.lcRefLabel ? window.lcRefLabel(f.ref) : "obj";
                  ch = ((window.lcDatasets || {})[f.ref] || []).map(function (r) { return r ? String(r[lab] != null ? r[lab] : r.obj) : ""; });
                }
                if (!ch) {
                  var seen = {}, n = 0, words = false;   /* numbers compare (>500), they are not choices */
                  for (var di = 0; di < data.length && n <= 12; di++) { var tv = fText(data[di], c); if (tv && !seen[tv]) { seen[tv] = 1; n++; if (isNaN(Number(tv))) words = true; } }
                  if (n && n <= 12 && words) ch = Object.keys(seen);
                }
                var dl = ch && ch.length ? "lc-dl-" + (lcId || bindId || "g") + "-" + ci : "";
                var barOn = barCols.indexOf(c) >= 0, isNum = numCols.indexOf(c) >= 0;
                return "<th>" + (isNum ? "<span class='lc-dg-fbar'>" : "") + "<input class='lc-dg-finput' type='search' data-fcol='" + c + "' value='" + esc(fVals[c] || "") + "'"
                  + (dl ? " list='" + esc(dl) + "'" : "")
                  + " placeholder='" + (dl ? "pick or type" : "filter") + "' aria-label='filter " + esc(c) + "' title='text: contains · >60 <=3: compare · =exact · !not'>"
                  + (isNum ? "<button type='button' class='lc-dg-barbtn' data-bcol='" + esc(c) + "' aria-pressed='" + barOn + "' title='" + (barOn ? "hide the bars of " : "a bar behind each number of ") + esc(c) + "' aria-label='bars for " + esc(c) + "'>▮</button></span>" : "")
                  + (dl ? "<datalist id='" + esc(dl) + "'>" + ch.filter(function (v, i, a) { return v && a.indexOf(v) === i; }).sort().map(function (v) {
                        var shown = f && f.state && window.lcStateLook ? window.lcStateLook(model, v).label : v;   /* ⚪ none, matched as none */
                        return "<option value='=" + esc(v) + "' label='" + esc(shown) + "'></option>"; }).join("") + "</datalist>" : "")
                  + "</th>";
              }).join("") + "</tr>" : "")
        + "</thead><tbody>"
        + slice.map(function (row) {
            var urlVal = urlCol ? (row[urlCol] || "") : "";
            var cellOf = function (c, td) { return barCols.indexOf(c) >= 0 ? barred(td, row[c], c) : td; };
            var trAttrs = urlVal ? " data-url='" + urlVal.replace(/'/g, "&#39;") + "' style='cursor:pointer'" : "";
            return "<tr" + trAttrs + ">"
              + (gut ? gutTd(sorted.indexOf(row)) : "")
              + cols.map(function (c) { return cellOf(c, (function () {
                  if (model) return dressedCell(row, c, sorted.indexOf(row));
                  var v = row[c] !== undefined ? row[c] : "";
                  /* a UTC stamp prints on the reader's clock, UTC on hover;
                     an editable cell keeps the raw value it will write back */
                  var dt = !editable && dateCols.indexOf(c) >= 0 ? dateText(v, dateZone[c] ? row[dateZone[c]] : "") : null;
                  if (dt) return "<td title='" + v + "'>" + dt + "</td>";
                  var w = !editable && window.lcWhen ? window.lcWhen(v) : null;
                  if (w) return "<td title='" + w.utc + "'>" + w.text + "</td>";
                  if (!editable || lockedSet[c]) return "<td>" + v + "</td>";
                  /* the row is found again by its position in the CURRENT
                     sort, so an edit after sorting still lands on the row
                     the reader is looking at */
                  return "<td contenteditable='true' class='lc-dg-edit'" +
                         " data-col='" + c + "' data-row='" + sorted.indexOf(row) + "'" +
                         " inputmode='" + (typeof row[c] === "number" ? "decimal" : "text") +
                         "'>" + v + "</td>";
                })()); }).join("") + "</tr>";
          }).join("") + "</tbody></table>" + (boxed ? "</div>" : "")
        + vgripHtml();

      }
      /* the same table, off the page, when another view is on: a check that counts its rows or reads
         its heads gets what the reader of the table gets (2026-12-24) */
      el._lcAsTable = !colsOn && !listed ? null : function () {
        var keep = [sorted, slice], d = document.createElement("div");
        sorted = asRows; slice = asRows.slice(0, perPage || asRows.length);
        try { d.innerHTML = tableHtml(); } finally { sorted = keep[0]; slice = keep[1]; }
        return d;
      };
      var html = graphOn ? graphHtml() : chartOn ? chartHtml() : mapOn ? mapHtml() : calOn ? calHtml() : formOn ? formHtml() : colsOn ? (rowF ? matrixHtml() : boardHtml()) + vgripHtml() : tableHtml();
      if (G && G.why && (graphSaid || !data.length)) html = "<p class='lc-dg-say' role='status'>🕸 " + esc(G.why) + "</p>" + html;
      if (mapSaid && mapView && data.length && !M) html = "<p class='lc-dg-say' role='status'>🗺️ " + (placesKnown === false ? "the list of places could not be read" : "no row here holds a place: a lat and a lng, a town or a country") + "</p>" + html;
      if (calSaid && calView && data.length && !D) html = "<p class='lc-dg-say' role='status'>📅 no row here holds a date (2027-03-10) or a day of the week (Mon 18:00)</p>" + html;
      /* 🕸 THE GRAPH: a node per value met in the start or the end column, once (an object when the
         column is a reference), an arrow per pair and direction with its number; drawn by the
         elastic engine the sitemap uses. A row with no start or no end draws no arrow: it is counted under. */
      function gField(c) { return model && model.fields ? model.fields[c] : null; }
      function gName(c) { return window.lcPrettifyKey ? window.lcPrettifyKey(c) : c; }
      function gVal(row, c) { var v = row[c]; return v == null ? "" : String(v).trim(); }
      function gKey(c, v) { var f = gField(c); return f && f.ref && !f.part ? "o:" + f.ref + ":" + v : "v:" + v; }
      function gNums() {   /* the columns that can be added up */
        return gAll().filter(function (c) {
          if (c === "id" || c === "obj") return false;
          var f = gField(c); if (f && (f.ref || f.enum)) return false;
          if (f && f.t) return f.t === "int" || f.t === "float";
          var some = false;
          return data.every(function (r) { var v = r[c]; if (v == null || v === "") return true; some = true; return !isNaN(Number(v)); }) && some;
        });
      }
      function gAll() {
        return model ? (model.order || Object.keys(model.fields)).filter(function (c) { var f = model.fields[c]; return f && !f.hidden; })
          : Object.keys(data[0] || {}).filter(function (c) { return c.charAt(0) !== "_" && c !== "obj"; });
      }
      function gEnds(a, b) {   /* the columns that can be an end: a reference, a list of values, a text that comes back — or that
           meets another one: in a small market nobody took twice, and taken_by still holds by's names */
        var holds = {}, vals = function (c) { if (!holds[c]) { holds[c] = {}; data.forEach(function (r) { var v = gVal(r, c); if (v) holds[c][v] = 1; }); } return holds[c]; };
        var nums = gNums();
        return gAll().filter(function (c) {
          if (c === a || c === b) return true;
          if (c === "id" || nums.indexOf(c) >= 0 || dayCols().indexOf(c) >= 0) return false;
          var f = gField(c); if (f && f.part) return false;
          if (f && (f.ref || f.enum && f.enum.length)) return true;
          if (f && f.t && f.t !== "str") return false;
          var seen = {}, n = 0, d = 0;
          data.forEach(function (r) { var v = gVal(r, c); if (!v) return; n++; if (!seen[v]) { seen[v] = 1; d++; } });
          return d > 0 && (d < n || gAll().some(function (o) {
            var g = gField(o);
            return o !== c && o !== "id" && nums.indexOf(o) < 0 && dayCols().indexOf(o) < 0 && !(g && (g.part || g.ref || g.enum || g.t && g.t !== "str")) && Object.keys(seen).some(function (v) { return vals(o)[v]; });
          }));
        });
      }
      /* the columns that can be ends, the likely ones apart: they meet others — two references to
         one class, two texts that share names (by, taken_by) */
      function gPairs(other) {
        var ends = gEnds(G && G.from, G && G.to), vals = {};
        ends.forEach(function (c) {
          var f = gField(c); vals[c] = {};
          if (f && f.ref) vals[c]["\u0001" + f.ref] = 1; else data.forEach(function (r) { var v = gVal(r, c); if (v) vals[c][v] = 1; });
        });
        var meet = function (a, b) { return a !== b && Object.keys(vals[a]).some(function (v) { return vals[b][v]; }); };
        var likely = ends.filter(function (c) { return other && vals[other] ? meet(c, other) : ends.some(function (d) { return meet(c, d); }); });
        return { likely: likely, others: ends.filter(function (c) { return likely.indexOf(c) < 0; }) };
      }
      function viewList() {   /* the views these rows can take, less what views= leaves out */
        return viewList.is = viewList.is || ["rows"].concat(data.length ? ["form"] : [], byCands.length ? ["columns"] : [], dims.length > 1 ? ["crossref"] : [], data.length && mayView("graph") && (graphOn || gEnds().length > 1) ? ["graph"] : [], data.length && mayView("chart") && chartBys().length ? ["chart"] : [], mayView("map") && placeBys().length ? ["map"] : [], data.length && mayView("calendar") && calBys().length ? ["calendar"] : []).filter(mayView);
      }
      function graphOf() {
        var all = gAll(), has = function (c) { return c && all.indexOf(c) >= 0; };
        /* the author's pair, a graph's or a crossref's; else the reader's own: never guessed */
        var a = has(gMine.from) ? gMine.from : rowsAttr || graphSaid ? byAttr : "", b = has(gMine.to) ? gMine.to : rowsAttr;
        if (!data.length) return { why: "no row yet: nothing to draw" };
        if (!a || !b) return { why: "a graph needs two columns, where each row starts and where it ends: by=\"start, end\"" };
        if (!has(a) || !has(b)) return { why: "no column " + (has(a) ? b : a) + " here: the rows are shown as a table" };
        var L = linkSum(measureMine || measureAttr);
        if (L.col && !has(L.col)) L = { fn: "count", col: "" };
        var g = { from: a, to: b, L: L, links: [], nodes: {}, loose: { a: 0, b: 0 }, of: [] }, at = {};
        var node = function (c, v, i) {
          var k = gKey(c, v), n = g.nodes[k] || (g.nodes[k] = { id: k, c: c, v: v, rows: [], deg: 0 });
          if (n.rows[n.rows.length - 1] !== i) n.rows.push(i);
          return n;
        };
        /* the rows that draw an arrow come first: the one picked on opening is one of them */
        sorted = sorted.filter(function (r) { return gVal(r, a) && gVal(r, b); }).concat(sorted.filter(function (r) { return !gVal(r, a) || !gVal(r, b); }));
        sorted.forEach(function (r, i) {
          var va = gVal(r, a), vb = gVal(r, b), na = va && node(a, va, i), nb = vb && node(b, vb, i);
          if (!va || !vb) { g.loose[va ? "b" : "a"]++; return; }
          var k = JSON.stringify([na.id, nb.id].concat(L.fn === "rows" ? [i] : [])), l = at[k];
          if (!l) { l = at[k] = { id: k, s: na.id, t: nb.id, rows: [] }; g.links.push(l); }
          l.rows.push(i); na.deg++; nb.deg++; g.of[i] = l;
        });
        /* past 150 nodes nobody reads a graph and a phone struggles: the most linked are drawn, and it is said */
        var ids = Object.keys(g.nodes); g.all = ids.length;
        if (ids.length > 150) ids.sort(function (x, y) { return g.nodes[y].deg - g.nodes[x].deg; }).slice(150).forEach(function (k) { delete g.nodes[k]; });
        g.links = g.links.filter(function (l) { return g.nodes[l.s] && g.nodes[l.t]; });
        g.links.forEach(function (l) {
          l.val = measured(L, l.rows); l.said = saidNum(l.val);
        });
        return g;
      }
      function measured(L, rows) {
        var ns = !L.col ? [] : rows.map(function (i) { return sorted[i][L.col]; }).filter(function (v) { return v != null && v !== "" && !isNaN(Number(v)); }).map(Number);
        var sum = ns.reduce(function (x, y) { return x + y; }, 0);
        return !L.col ? rows.length : !ns.length ? null : L.fn === "sum" ? sum : L.fn === "avg" ? sum / ns.length : Math[L.fn].apply(null, ns);
      }
      function saidNum(v) { return v == null ? "–" : String(Math.round(v * 100) / 100); }
      function gLook(n) {   /* how a node looks: its object's name, or its value in its column's dress */
        var f = gField(n.c), out = { title: n.v, icon: "", color: "" };
        if (f && f.ref && !f.part) {
          var o = ((window.lcDatasets || {})[f.ref] || []).filter(function (r) { return String(r.obj) === n.v; })[0], rm = (window.lcModels || {})[f.ref];
          var name = o && (o.name || o[window.lcRefLabel(f.ref)]), doc = window.lcDocOf ? window.lcDocOf(f.ref) : null;
          if (name) out.title = String(name);
          out.icon = (doc && doc.icon) || "";
          if (o && rm && rm.state && rm.sdress && rm.sdress[o[rm.state]]) out.color = rm.sdress[o[rm.state]].color || "";
        } else {
          var d = f && (f.state ? model.sdress && model.sdress[n.v] : f.dress && f.dress[n.v]);
          if (d) { out.icon = d.icon || ""; out.color = d.color || ""; }
        }
        return out;
      }
      function gColor(l) { return colorOf(l.rows, [G.from, G.to]); }
      function colorOf(rows, but) {   /* the rows' own colour — their state, else a dressed value — when they all wear the same */
        var c = [model && model.state].concat(cols).filter(function (c) { var f = c && gField(c); return f && but.indexOf(c) < 0 && (f.state ? model.sdress : f.dress && Object.keys(f.dress).length); })[0];
        if (!c) return "";
        var dress = gField(c).state ? model.sdress : gField(c).dress, v = gVal(sorted[rows[0]], c);
        if (!rows.every(function (i) { return gVal(sorted[i], c) === v; })) return "";
        return inkOf(dress[v] && dress[v].color);
      }
      function inkOf(col) { return col && window.CSS && CSS.supports("color", col) ? "color-mix(in srgb, " + col + " 75%, #334155)" : ""; }
      function gSaid(L) { return L.fn === "rows" ? "one by one" : L.fn === "count" ? "how many" : { sum: "sum", avg: "average", min: "lowest", max: "highest" }[L.fn] + " of " + gName(L.col).toLowerCase(); }
      function graphHtml() {
        var say = gName(G.from) + " → " + gName(G.to) + " · " + gSaid(G.L);
        var n = G.loose, note = [];
        if (n.b) note.push(n.b + " with no " + gName(G.to).toLowerCase() + ", not drawn");
        if (n.a) note.push(n.a + " with no " + gName(G.from).toLowerCase() + ", not drawn");
        if (G.all > 150) note.push("the 150 most linked of " + G.all + " are drawn — 🔎 filter to see the others");
        if (!measureMine && linkSum(measureAttr).odd) note.push("⚠ measure=\"" + measureAttr + "\" is not count, rows, sum(…), avg(…), min(…) or max(…): counted");
        return (fOn ? "<div class='lc-dg-cfind'><input class='lc-dg-finput' type='search' data-fcol='*' value='" + esc(fVals["*"] || "") + "' placeholder='filter the links' aria-label='filter the links'></div>" : "")
          + (viewList().length > 1 ? "<button type='button' class='lc-dg-gcap' aria-haspopup='dialog' title='choose the start, the end and the number'>" + esc(say) + "</button>" : "<p class='lc-dg-gcap'>" + esc(say) + "</p>")
          + "<div class='lc-dg-gslot'></div>" + vgripHtml()
          + (note.length ? "<p class='lc-dg-gnote'>" + esc(note.join(" · ")) + "</p>" : "")
          + rowsUnder([G.from, G.to]);
      }
      function bitsOf(r, but) {   /* a row in a few words, its name first */
        return cols.filter(function (c) { return but.indexOf(c) < 0; }).map(function (c) {
          var f = gField(c), v = r[c];
          if (v == null || v === "" || window.lcIsPicture && window.lcIsPicture(c, v) || r.now && c === "match") return "";   /* a picture's address says nothing in a line of words */
          return f && f.state ? window.lcStateLook(model, v).label : f && f.ref && !f.part ? gLook({ c: c, v: gVal(r, c) }).title : f && f.dress ? window.lcEnumLook(f, v).label : f && f.t === "datetime" ? window.lcTimeShort(v) : fText(r, c);
        }).filter(Boolean);
      }
      function rowsUnder(but, lead) {   /* every row, hidden until its arrow or its bar is picked */
        return "<p class='lc-dg-ghead' aria-live='polite'></p><div class='lc-dg-glist'>" + sorted.map(function (r, i) {
              var bits = bitsOf(r, but);
              return "<button type='button' class='lc-dg-gitem' data-row='" + i + "' hidden><b>" + esc(bits[0] || r.obj || "row " + (i + 1)) + "</b>" + (lead && lead(i) ? "<small>" + esc(lead(i)) + "</small>" : "") + bits.slice(1, 6).map(function (b) { return "<small>" + esc(b) + "</small>"; }).join("") + "</button>";
            }).join("") + "</div>";
      }
      /* ▶ THE DATES THE ROWS HOLD: a datetime of the class, a column whose every value reads as an ISO
         date, or the table's own stamp of the last change — two different ones at least */
      function rawOf(r) {   /* a class's row as its table keeps it, stamps and all */
        var m = (window.lcModels || {})[bindId], src = m && m.src && (window.lcDatasets || {})[m.src];
        if (!src || r.id == null) return r;
        if (!rawOf.at) { rawOf.at = {}; src.forEach(function (x) { if (x.id != null) rawOf.at[x.id] = x; }); }
        return rawOf.at[r.id] || r;
      }
      function dayOf(r, c) { var v = r[c]; if (v == null && c.charAt(0) === "_") v = rawOf(r)[c]; return v == null ? "" : String(v).trim(); }
      function dayCols() {
        if (dayCols.is) return dayCols.is;
        return dayCols.is = gAll().concat(["_created_at", "_changed_at"]).filter(function (c) {
          var some = 0;
          return data.every(function (r) { var v = dayOf(r, c); if (!v) return true; some++; return /^\d{4}-\d\d-\d\d([T ]\d\d:\d\d.*)?$/.test(v) && !isNaN(msOf(v)); }) && some > 0;
        });
      }
      function msOf(v) { return Date.parse(v.length === 10 ? v + "T00:00" : v.replace(" ", "T")); }
      function dayName(ms, unit) {   /* on the reader's own clock */
        var d = new Date(ms), mon = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"][d.getMonth()], two = function (n) { return (n < 10 ? "0" : "") + n; };
        return unit === "year" ? String(d.getFullYear()) : unit === "month" ? mon + " " + d.getFullYear() : mon + " " + d.getDate() + (unit === "time" ? " " + two(d.getHours()) + ":" + two(d.getMinutes()) : "");
      }
      function dateName(c) { return c === "_changed_at" ? "last change" : c === "_created_at" ? "created" : window.lcPrettifyKey ? window.lcPrettifyKey(c) : c; }
      /* 📊 THE CHART: the rows gathered by one field — a bar each, in the class's order, wearing its
         value's color — or by day, month or year when that field is a date; its height is the measure */
      function chartBys() {
        if (chartBys.is) return chartBys.is;
        var all = gAll(), said = !graphSaid && all.indexOf(byAttr) >= 0 ? byAttr : "";
        var ends = gEnds(said).filter(function (c) { return dayCols().indexOf(c) < 0; });
        ends.sort(function (a, b) { return (gField(b) && gField(b).state ? 1 : 0) - (gField(a) && gField(a).state ? 1 : 0) || (gField(b) && gField(b).enum ? 1 : 0) - (gField(a) && gField(a).enum ? 1 : 0); });
        return chartBys.is = ends.concat(dayCols().filter(function (c) { return c.charAt(0) !== "_"; }));
      }
      function chartOf() {
        var can = chartBys(), first = [cMine.by, chartSaid ? byAttr : "", byChoice, byAttr].concat(can).filter(function (c) { return c && can.indexOf(c) >= 0; })[0];
        if (!first) return null;
        var L = linkSum(measureMine || measureAttr);
        if (L.fn === "rows" || L.col && gAll().indexOf(L.col) < 0) L = { fn: "count", col: "" };
        var c = { by: first, L: L, bars: [], of: [], date: dayCols().indexOf(first) >= 0, cut: 0 }, at = {};
        c.type = cMine.type || (/^(bar|line)$/.test(typeAttr) && first === byAttr ? typeAttr : c.date ? "line" : "bar");
        var bar = function (id, label, color) { return at[id] || (c.bars.push(at[id] = { id: id, label: label, color: color || "", rows: [] }), at[id]); };
        if (c.date) {
          var ms = sorted.map(function (r) { var v = dayOf(r, first); return v ? msOf(v) : null; }), some = ms.filter(function (x) { return x != null; });
          var a = new Date(Math.min.apply(null, some)), z = new Date(Math.max.apply(null, some)), days = (z - a) / 864e5;
          var unit = days <= 31 ? "day" : days <= 1100 ? "month" : "year", y = a.getFullYear(), m = unit === "year" ? 0 : a.getMonth(), d = unit === "day" ? a.getDate() : 1;
          var idOf = function (t) { return [t.getFullYear()].concat(unit === "year" ? [] : [t.getMonth()], unit === "day" ? [t.getDate()] : []).join("-"); };
          for (var t = new Date(y, m, d), g = 0; t <= z && g < 200; g++) {   /* every day between, an empty one too */
            bar("d:" + idOf(t), dayName(+t, unit)); t = unit === "day" ? new Date(y, m, d + g + 1) : unit === "month" ? new Date(y, m + g + 1, 1) : new Date(y + g + 1, 0, 1);
          }
          c.unit = unit; c.loose = 0;
          sorted.forEach(function (r, i) { if (ms[i] == null) { c.loose++; return; } var b = at["d:" + idOf(new Date(ms[i]))]; if (b) { b.rows.push(i); c.of[i] = b; } });
        } else {
          var f = gField(first), look = function (v) { return v === "" ? { title: "—", icon: "", color: "" } : gLook({ c: first, v: v }); };
          (f && (f.enum || f.state && model.states) || []).forEach(function (v) { v = String(v); var k = look(v); bar("v:" + v, (k.icon ? k.icon + " " : "") + k.title, inkOf(k.color)); });
          var known = c.bars.length;
          sorted.forEach(function (r, i) { var v = gVal(r, first), k = at["v:" + v] ? null : look(v), b = at["v:" + v] || bar("v:" + v, (known && k.icon ? k.icon + " " : "") + k.title, inkOf(k.color)); b.rows.push(i); c.of[i] = b; });
          if (!known) {   /* names in no order of their own: the highest first, thirty at most */
            c.bars.sort(function (p, q) { var x = measured(L, p.rows), y = measured(L, q.rows); return (y == null ? -Infinity : y) - (x == null ? -Infinity : x) || (p.label < q.label ? -1 : 1); });
            if (c.bars.length > 30) { c.cut = c.bars.length; c.bars = c.bars.slice(0, 30); }
          }
        }
        return c;
      }
      function chartSay(b, rows) {   /* one bar, its rows so far */
        var v = measured(C.L, rows); if (C.date && !rows.length && C.L.fn !== "count" && C.L.fn !== "sum") v = null; else if (v == null && C.L.fn === "sum") v = 0;
        return { id: b.id, label: b.label, color: b.color, val: v, said: saidNum(v), say: b.label + " — " + gSaid(C.L) + ": " + saidNum(v) + (C.L.col ? " (" + rows.length + (rows.length === 1 ? " row)" : " rows)") : "") };
      }
      function chartHtml() {
        var say = gSaid(C.L).replace(/^./, function (x) { return x.toUpperCase(); }) + " by " + (C.date ? C.unit : gName(C.by).toLowerCase()), note = [];
        if (C.loose) note.push(C.loose + " with no " + gName(C.by).toLowerCase() + ", not drawn");
        if (C.cut) note.push("the 30 highest of " + C.cut + " are drawn — 🔎 filter to see the others");
        if (chartSaid && byAttr && C.by !== byAttr && !cMine.by) note.push("⚠ by=\"" + byAttr + "\" cannot make bars here");
        if (!measureMine && (linkSum(measureAttr).odd || linkSum(measureAttr).col && gAll().indexOf(linkSum(measureAttr).col) < 0)) note.push("⚠ measure=\"" + measureAttr + "\" is not count, sum(…), avg(…), min(…) or max(…) of a column here: counted");
        return (fOn ? "<div class='lc-dg-cfind'><input class='lc-dg-finput' type='search' data-fcol='*' value='" + esc(fVals["*"] || "") + "' placeholder='filter the rows' aria-label='filter the rows'></div>" : "")
          + (viewList().length > 1 ? "<button type='button' class='lc-dg-gcap' aria-haspopup='dialog' title='choose the bars and their height'>" + esc(say) + "</button>" : "<p class='lc-dg-gcap'>" + esc(say) + "</p>")
          + "<div class='lc-dg-cview'></div>" + vgripHtml() + (note.length ? "<p class='lc-dg-gnote'>" + esc(note.join(" · ")) + "</p>" : "") + rowsUnder([C.by]);
      }
      function chartPaint() {
        var box = bodyEl.querySelector(".lc-dg-cview");
        var all = C.bars.map(function (b) { return chartSay(b, b.rows); }), vs = all.map(function (b) { return b.val || 0; });
        /* a play of averages may pass the final ones: the scale holds every moment */
        if (C.L.fn !== "count" && C.L.fn !== "sum") sorted.forEach(function (r) { var n = Number(r[C.L.col]); if (r[C.L.col] !== "" && r[C.L.col] != null && !isNaN(n)) vs.push(n); });
        else if (C.L.fn === "sum") C.bars.forEach(function (b) { var up = 0, dn = 0; b.rows.forEach(function (i) { var n = Number(sorted[i][C.L.col]) || 0; if (n > 0) up += n; else dn += n; }); if (dn) vs.push(up, dn); });
        chartDraw = window.lcChartView(box, all, { type: C.type, dates: C.date, whole: C.L.fn === "count", height: el._lcH || height || 260, say: "chart: " + gSaid(C.L) + " by " + gName(C.by),
          top: Math.max.apply(null, vs), low: Math.min.apply(null, vs),
          onPick: function (id) {
            var b = C.bars.filter(function (x) { return x.id === id; })[0], trs = bodyEl.querySelectorAll(".lc-dg-gitem"), sel = bodyEl.querySelector(".lc-dg-gitem.lc-dg-selected");
            if (b && b.rows.length && !(sel && b.rows.indexOf(+sel.getAttribute("data-row")) >= 0)) trs[b.rows[0]].click(); else chartSync();
          } });
        var w0 = box.clientWidth;
        if (chartWatch) chartWatch.disconnect();
        chartWatch = new ResizeObserver(function () { if (box.isConnected && box.clientWidth && box.clientWidth !== w0) { chartPaint(); chartSync(); if (playing) playPaint(); } });
        chartWatch.observe(box);
      }
      function chartSync() {   /* the picked row's bar is lit, its rows listed */
        var items = bodyEl.querySelectorAll(".lc-dg-gitem"), sel = bodyEl.querySelector(".lc-dg-gitem.lc-dg-selected"), i = sel ? +sel.getAttribute("data-row") : -1, b = C.of[i];
        items.forEach(function (x, k) { x.hidden = b ? b.rows.indexOf(k) < 0 : k !== i; });
        chartDraw.light(b ? b.id : "");
        bodyEl.querySelector(".lc-dg-ghead").textContent = b ? b.label + " · " + b.rows.length + (C.bars.indexOf(b) < 0 ? " · not drawn" : "") : i >= 0 ? "not drawn" : "";
      }
      /* 🗺 THE MAP (Michel, 2026-12-26: "a new view for the datagrids > maps, when gps coordinates are
         available"): a pin per place, wearing its rows' colour; rows at one spot share it, with their
         number. map.md reads the coordinates and draws; a row with none is counted under */
      /* or by a place's NAME (Michel, 2026-12-28: "fields that represent either lat/long or places (towns,
         countries, etc)"): a column most of whose values are known places — a town, a country, a US state,
         a city's code, "43.03, -87.90" in one cell — or a reference, by its object's own lat and lng or its name */
      function placeWords() {   /* the columns whose text may name a place */
        if (placeWords.is) return placeWords.is;
        var nums = gNums();
        return placeWords.is = !data.length ? [] : gAll().filter(function (c) {
          var f = gField(c);
          return c !== "id" && c !== "obj" && nums.indexOf(c) < 0 && dayCols().indexOf(c) < 0 && !(f && (f.state || f.part)) && data.some(function (r) { return gVal(r, c); });
        });
      }
      function placeSaid(c) {   /* c's reader: a value → where it is and how it is said, or null */
        var f = gField(c), known = Object.create(null), as = /(^|_)(country|nation)(_|$)/i.test(c) ? "country" : /(^|_)(state|province|region)(_|$)/i.test(c) ? "state" : "", codes = false, objs = null;
        if (f && f.ref) { objs = Object.create(null); ((window.lcDatasets || {})[f.ref] || []).forEach(function (r) { objs[String(r.obj)] = r; }); }
        var at = function (v) {
          if (v in known) return known[v];
          var o = objs && objs[v], name = o && (o.name || o[window.lcRefLabel(f.ref)]) || v;
          var p = o && window.lcPlaceOf(o) || window.lcPlaceNamed(name, as) || codes && window.lcPlaceCode(v);
          return known[v] = p ? { lat: p.lat, lon: p.lon, name: String(name) } : null;
        };
        var vs = {}; data.forEach(function (r) { var v = gVal(r, c); if (v) vs[v] = 1; }); vs = Object.keys(vs);
        /* three letters are a city's code only when every value reads as a place: "cat, dog" are not airports */
        if (vs.length > 1 && window.lcPlaceCode && vs.every(function (v) { return at(v) || /^[a-z]{3}$/i.test(v) && window.lcPlaceCode(v); })) { codes = true; known = Object.create(null); }
        at.share = vs.length ? vs.filter(at).length / vs.length : 0;
        at.hinted = !!as || /(^|_)(city|town|place|location|campus|village|capital|address|venue)(_|$)/i.test(c);
        return at;
      }
      function placeBys() {   /* what can say where: the pairs of coordinates first, then the columns of places */
        if (placeBys.is) return placeBys.is;
        if (!data.length || !window.lcPlaceNamed) return [];
        var out = window.lcPlacePairs(Object.keys(data[0]).concat(gAll()).filter(function (c, i, a) { return a.indexOf(c) === i; })).map(function (p) {
          return { k: p.join(", "), name: gName(p[0]) + ", " + gName(p[1]), cols: p, at: function (r) { return window.lcPlaceOf({ lat: r[p[0]], lng: r[p[1]] }); } };
        }).filter(function (o) { return data.some(o.at); });
        placeWords().forEach(function (c) {
          var at = placeSaid(c); if (!at.share || at.share < .6 && !at.hinted) return;
          out.push({ k: c, name: gName(c), cols: [], col: c, at: function (r) { var v = gVal(r, c); return v ? at(v) : null; } });
        });
        return placeBys.is = out;
      }
      function placesDue() { return mayView("map") && !placesKnown && !!window.lcPlacesLoad && placeWords().length > 0; }
      function mapOf() {
        /* by="city" · by="start, finish", an arrow between them · by="lat, lng", one place · two pairs, an arrow */
        var pairs = window.lcPlacePairs(Object.keys(data[0]).concat(gAll())).map(function (p) { return p.join(", "); });
        var ends = function (l) {
          var out = [], k = 0; l = (l || []).filter(Boolean);
          while (k < l.length) { var two = l[k] + ", " + l[k + 1]; if (pairs.indexOf(two) >= 0) { out.push(two); k += 2; } else out.push(l[k++]); }
          return out;
        };
        var said = mapSaid ? ends(byBoth) : [], mineTo = ends(pMine.by), want = [pMine.at || mineTo[0], said[0]].filter(Boolean);
        var wantTo = pMine.at ? pMine.to || "" : pMine.by ? mineTo[1] || "" : said[1] || "", to = null;
        var pick = function () {
          var can = placeBys(), named = function (k) { return can.filter(function (o) { return o.k === k; })[0]; };
          var a = want.concat(can.map(function (o) { return o.k; })).map(named).filter(Boolean)[0];
          to = a && wantTo && wantTo !== a.k && named(wantTo) || null;
          return a;
        };
        var at = pick();
        if (placesDue() && placesKnown !== false && (!at || want[0] && at.k !== want[0] || wantTo && !to)) {   /* the names are on their way: drawn when they are here */
          var here = true;
          if (!placesAsked) { placesAsked = true; window.lcPlacesLoad(function (ok) { placesKnown = ok; placesAsked = false; if (!here && el.isConnected && lastData) render(lastData); }); }
          here = false;
          if (placesKnown) { placeBys.is = null; at = pick(); }
          else if (placesKnown == null && !at) return { at: { k: "", cols: [] }, wait: true, pins: [], of: [], links: [], linkOf: [], all: 0, loose: 0, odd: [] };
        }
        if (!at) return null;
        var m = { at: at, to: to, pins: [], of: [], links: [], linkOf: [], loose: 0, odd: [] }, by = {}, arrow = {};
        m.miss = placesKnown == null || pMine.at || pMine.by || !mapSaid ? "" : at.k !== want[0] && want[0] || wantTo && !to && wantTo || "";
        var stand = function (end, r, i) {
          var p = end.at(r), v = end.col ? gVal(r, end.col) : "";
          if (!p) { if (v && m.odd.indexOf(v) < 0) m.odd.push(v); return null; }
          var id = p.lat.toFixed(5) + "," + p.lon.toFixed(5), n = by[id];
          if (!n) m.pins.push(n = by[id] = { id: id, lat: p.lat, lon: p.lon, name: p.name, rows: [] });
          if (n.rows[n.rows.length - 1] !== i) n.rows.push(i);
          return n;
        };
        if (to) {
          m.L = linkSum(measureMine || measureAttr); if (m.L.col && gAll().indexOf(m.L.col) < 0) m.L = { fn: "count", col: "" };
          sorted = sorted.filter(function (r) { return at.at(r) && to.at(r); }).concat(sorted.filter(function (r) { return !at.at(r) || !to.at(r); }));
        }
        sorted.forEach(function (r, i) {
          var a = stand(at, r, i), b = to && stand(to, r, i);
          m.of[i] = a || b || undefined;
          if (!a || to && !b) m.loose++;
          if (!a || !b) return;
          var k = JSON.stringify([a.id, b.id].concat(m.L.fn === "rows" ? [i] : [])), l = arrow[k];
          if (!l) m.links.push(l = arrow[k] = { id: k, s: a.id, t: b.id, rows: [] });
          l.rows.push(i); m.linkOf[i] = l;
        });
        m.links.forEach(function (l) { l.val = measured(m.L, l.rows); l.said = saidNum(l.val); });
        /* a map of more arrows than that is a hairball: the most travelled are drawn, and it is said */
        m.all = m.links.length;
        if (m.all > 60) { m.links = m.links.slice().sort(function (x, y) { return Math.abs(y.val || 0) - Math.abs(x.val || 0) || y.rows.length - x.rows.length; }).slice(0, 60); m.linkOf = m.linkOf.map(function (l) { return m.links.indexOf(l) >= 0 ? l : undefined; }); }
        return m;
      }
      function mapHtml() {
        var many = function (n, one) { return n + " " + one + (n === 1 ? "" : "s"); };
        return (fOn ? "<div class='lc-dg-cfind'><input class='lc-dg-finput' type='search' data-fcol='*' value='" + esc(fVals["*"] || "") + "' placeholder='filter the rows' aria-label='filter the rows'></div>" : "")
          + "<p class='lc-dg-gcap'>" + (M.wait ? "finding the places…" : many(sorted.length - M.loose, "row") + " in " + many(M.pins.length, "place") + (M.to ? " · " + esc(M.at.name + " → " + M.to.name + " · " + gSaid(M.L)) : M.at.col ? " · by " + esc(M.at.name.toLowerCase()) : "")) + "</p>"
          + "<div class='lc-dg-gslot'></div>" + vgripHtml()
          + (M.loose ? "<p class='lc-dg-gnote'>" + M.loose + (M.to ? " with a place missing, no arrow" : " with no place, not drawn") + (M.odd.length ? ": " + esc(M.odd.slice(0, 3).join(" · ") + (M.odd.length > 3 ? " …" : "")) : "") + "</p>" : "")
          + (M.all > M.links.length ? "<p class='lc-dg-gnote'>the " + M.links.length + " most travelled of " + M.all + " arrows are drawn — 🔎 filter to see the others</p>" : "")
          + (M.miss ? "<p class='lc-dg-gnote'>⚠ by=\"" + esc(M.miss) + "\" holds no place known here</p>" : "")
          + (M.at.col || M.to && M.to.col ? "<p class='lc-dg-gnote'>places: <a href='https://www.geonames.org/' target='_blank' rel='noopener'>GeoNames</a></p>" : "") + rowsUnder(M.at.cols);
      }
      function mapPaint() {
        if (!mBox) { mBox = document.createElement("div"); mBox.className = "lc-dg-map"; mBox.setAttribute("role", "group"); mBox.setAttribute("aria-label", "map: a pin per place"); }
        bodyEl.querySelector(".lc-dg-gslot").replaceWith(mBox);
        if (!mDraw || !mDraw.dead) mBox.style.height = (el._lcH || height || 340) + "px";
        if (!mDraw) mDraw = window.lcMapView(mBox, { past: pastAttr, tilt: towerSaid && !M.to ? 50 : 0, onPick: function (id) { mBox._lcPick(id); }, onArrow: function (id) { mBox._lcPick(null, id); }, onFail: function () { mBox._lcSync(); } });
        var most = Math.max.apply(null, [1].concat(M.links.map(function (l) { return Math.abs(l.val || 0); }))), named = {};
        M.pins.forEach(function (p) { named[p.id] = p.name || bitsOf(sorted[p.rows[0]], M.at.cols)[0] || ""; });
        /* 🏙 TOWERS (Michel, 2026-12-30: "our own 3D … charts on top of those map buildings"): measure= on a map with no
           arrows is what a place's tower says, as it is a bar's height on the chart */
        var tall = null;
        if (towerSaid && !M.to) {
          var TL = linkSum(measureMine || measureAttr); if (!TL.col || gAll().indexOf(TL.col) >= 0) { tall = {}; M.pins.forEach(function (p) { tall[p.id] = measured(TL, p.rows) || 0; }); }
        }
        var top = tall && Math.max.apply(null, [1e-9].concat(M.pins.map(function (p) { return tall[p.id]; })));
        mDraw.set(M.pins.map(function (p) {
          return { tower: tall ? Math.max(0, tall[p.id]) / top : null, said: tall ? saidNum(tall[p.id]) : "", id: p.id, lat: p.lat, lon: p.lon, n: p.rows.length, color: colorOf(p.rows, M.at.cols), label: named[p.id] || "row " + (p.rows[0] + 1) };
        }), M.links.map(function (l) {
          var one = M.L.fn === "rows";
          return { id: l.id, s: l.s, t: l.t, label: one ? "" : l.said, width: one ? 1.8 : 1.8 + 3.5 * Math.abs(l.val || 0) / most, color: colorOf(l.rows, M.at.cols), say: named[l.s] + " → " + named[l.t] + (one ? "" : ": " + gSaid(M.L) + " " + l.said) };
        }));
      }
      function mapSync() {   /* the picked row's pin is lit, the rows of its place listed */
        var items = bodyEl.querySelectorAll(".lc-dg-gitem"), sel = bodyEl.querySelector(".lc-dg-gitem.lc-dg-selected"), i = sel ? +sel.getAttribute("data-row") : -1, p = M.of[i];
        /* with arrows, as on the graph: the picked row's arrow and its rows; a pin tapped, all that leave it or reach it */
        var l = M.linkOf[i], n = M.to && mPin && M.pins.filter(function (x) { return x.id === mPin && x.rows.indexOf(i) >= 0; })[0], show = n || l || p;
        if (!n) mPin = null;
        items.forEach(function (x, k) { x.hidden = !mDraw.dead && (show ? show.rows.indexOf(k) < 0 : k !== i); });
        if (playing && playing.walk && p) {   /* the walk: the map goes there, seen as the row says — zoom, pitch, bearing */
          mDraw.light(l && !immersed ? [l.s, l.t] : p.id, true, l && !immersed ? [l.id] : []);
          if (immersed) tell(i);
          var phone = window.innerWidth <= 700;
          if (playing.flown !== playing.k + "|" + immersed) { playing.flown = playing.k + "|" + immersed;   /* the rows repainted: the camera is already on its way */
          if (l && !immersed) mDraw.along(l.id, { ms: playStop1() * 450 });
          else mDraw.fly(p.id, { over: immersed, still: function () { return !playing || playing.paused; }, pad: !immersed || !story ? null : phone ? { bottom: Math.round(story.offsetHeight) + 10 } : { right: story.offsetWidth + 20 }, zoom: +sorted[i].zoom || 0, pitch: +sorted[i].pitch || 0, bearing: +sorted[i].bearing || 0, ms: playStop1() * (pair ? 330 : 550) });
          mDraw.year(playYear(sorted[i])); }
        } else mDraw.light(n ? n.id : l ? [l.s, l.t] : p ? p.id : "", false, n ? M.links.filter(function (x) { return x.s === n.id || x.t === n.id; }).map(function (x) { return x.id; }) : l ? [l.id] : []);
        var nameOf = function (id) { return M.pins.filter(function (x) { return x.id === id; })[0].name || "here"; };
        bodyEl.querySelector(".lc-dg-ghead").textContent = n ? nameOf(n.id) + " · " + n.rows.length : l ? nameOf(l.s) + " → " + nameOf(l.t) + " · " + l.rows.length : p ? (p.rows.length > 1 ? p.rows.length + " rows here" : "") : i >= 0 ? "no place, not drawn" : "";
      }
      /* a stop's own card: its picture (a photo, image, pic… column, as the form reads it), the day, the
         name, the note — markdown, made safe as everywhere — and who took the picture (credit) */
      function tell(i) {
        var r = sorted[i], named = function (re) { return cols.concat(Object.keys(r)).filter(function (c) { return re.test(c) && r[c] != null && r[c] !== ""; })[0]; };
        if (!story) {
          story = document.createElement("div"); story.className = "lc-dg-story"; story.setAttribute("aria-live", "polite");
          var x0 = null;
          story.addEventListener("pointerdown", function (e) { x0 = e.target.tagName === "INPUT" ? null : [e.clientX, e.clientY]; });
          story.addEventListener("pointerup", function (e) {   /* a swipe on it: the next stop, or the one before */
            var dx = x0 ? e.clientX - x0[0] : 0, dy = x0 ? e.clientY - x0[1] : 0, k = playing && playing.k + (dx < 0 ? 1 : -1); x0 = null;
            if (playing && Math.abs(dx) > 50 && Math.abs(dx) > 2 * Math.abs(dy) && k >= 0 && k < playing.n) el._lcPlayTo(k, true);
          });
        }
        if (story.parentNode !== bodyEl) bodyEl.appendChild(story);
        if (storyRow === r) return; storyRow = r; if (pair) pair.end();
        var now = playNow(r), pic = Object.keys(r).filter(function (c) { return c !== now && window.lcIsPicture && window.lcIsPicture(c, r[c]); })[0], two = now && pic, day = dayCols()[0], title = named(/^(title|name|what|event)$/i) || cols[0], note = named(/^(note|notes|story|text|description|words)$/i), by = named(/^credits?$/i), alt = named(/^alt$/i);
        var a = document.createElement("article"), v = day && dayOf(r, day), when = !v && named(/^(year|when)$/i);
        a.innerHTML = (pic && !two ? "<figure><img src='" + esc(r[pic]) + "' alt='" + esc(alt ? r[alt] : "") + "' draggable='false'>" + (by ? "<figcaption>" + esc(r[by]) + "</figcaption>" : "") + "</figure>" : "")
          + "<div class='lc-dg-told'>" + (v ? "<time>" + esc(dayName(msOf(v), "day") + ", " + v.slice(0, 4)) + "</time>" : when ? "<time>" + esc(r[when]) + "</time>" : "") + "<h3>" + esc(r[title]) + "</h3>" + (note ? "<div class='lc-dg-note'></div>" : "")
          + (two ? "<div class='lc-dg-melt'><span>then</span><input type='range' min='0' max='100' value='0' aria-label='from then to now'><span>now</span></div>" + (by || r.now_credit ? "<small>" + [by && "Then: " + r[by], r.now_credit && "Now: " + r.now_credit].filter(Boolean).map(esc).join("<br>") + "</small>" : "") : "") + "</div>";
        if (note) {
          var n = a.querySelector(".lc-dg-note"), words = String(r[note]), say = function () { n.innerHTML = window.lcSafeWords(window.marked.parse(words)); };
          n.innerHTML = "<p></p>"; n.firstChild.textContent = words;
          if (window.marked) say(); else if (window.lcLoadMarked) window.lcLoadMarked(say);
        }
        var img = a.querySelector("img"); if (img) img.addEventListener("error", function () { img.closest("figure").remove(); });
        story.textContent = ""; story.appendChild(a);
        if (two) { pair = pairOf(r, pic, now, bodyEl, a.querySelector(".lc-dg-melt input")); if (playing && playing.paused) pair.soon(playStop1() * 340); }
        var nx = sorted[i + 1]; [pic, now].forEach(function (c) { if (nx && c && nx[c]) new Image().src = nx[c]; });   /* the next picture is already there when its turn comes */
      }
      function mapWire(trs) {
        mBox._lcSync = mapSync;
        mBox._lcPick = function (id, link) {
          var p = (link ? M.links : M.pins).filter(function (x) { return x.id === (link || id); })[0]; mPin = link || mPin === id ? null : id; if (p && playing && playing.walk) { playTo(p.rows[0], true); return; }
          var sel = bodyEl.querySelector(".lc-dg-gitem.lc-dg-selected");
          if (p && !(sel && p.rows.indexOf(+sel.getAttribute("data-row")) >= 0)) trs[p.rows[0]].click(); else mapSync();
        };
        trs.forEach(function (x) { x.addEventListener("click", mapSync); });
      }
      /* 📅 THE CALENDAR (Michel, 2026-12-27: "How about a calendar view?" → "go calendar view, with the
         typical week"): each row on its day, in its own colour. A column of dates makes a month; a column
         of weekdays (Mon 06:00, Saturday), as the students' marketplaces write them, makes a typical week.
         The picked day's rows are listed under it, which is how a phone reads them */
      function weekOf(v) {   /* "Mon 06:00", "Saturday", "tue 6 pm" → { d: 0 to 6 from Monday, t: "06:00" }, else null */
        var m = /^(?:(mon(?:day)?)|(tue(?:s|sday)?)|(wed(?:s|nesday)?)|(thu(?:r|rs|rsday)?)|(fri(?:day)?)|(sat(?:urday)?)|(sun(?:day)?))\.?,?(?:\s+(?:at\s+)?(\d{1,2})(?:[:h](\d\d)?)?\s*([ap]m)?)?$/i.exec(String(v == null ? "" : v).trim());
        if (!m) return null;
        var d = [1, 2, 3, 4, 5, 6, 7].filter(function (k) { return m[k]; })[0] - 1, h = m[8] == null ? null : +m[8];
        if (h != null && m[10]) h = h % 12 + (/p/i.test(m[10]) ? 12 : 0);
        return h == null ? { d: d, t: "" } : h > 23 ? null : { d: d, t: (h < 10 ? "0" : "") + h + ":" + (m[9] || "00") };
      }
      function calBys() {   /* the columns that say a day: dates first, then weekdays, when most of their values read as one */
        if (calBys.is) return calBys.is;
        var ds = dayCols().filter(function (c) { return c.charAt(0) !== "_"; });
        return calBys.is = ds.concat(gAll().filter(function (c) {
          if (ds.indexOf(c) >= 0) return false;
          var vs = data.map(function (r) { return gVal(r, c); }).filter(Boolean), n = vs.filter(weekOf).length;
          return n > 0 && n * 2 >= vs.length;
        }), dayCols().filter(function (c) { return c.charAt(0) === "_"; }));   /* a live table's own stamps last: created, last change */
      }
      /* ➰ ARROWS FROM DAY TO DAY (Michel, 2026-12-30: "if the dataset has both time and connections, then we
         should add arrows on the calendar too between slots"): by="leaves, lands", as on the map, a second column
         of days: each row's arrow goes there. by="day, after", a second column that names another row: the arrow
         comes from that row. One that goes back in time is red, dashed, and said in words */
      function calEnds(D) {
        var to = dMine.by ? dMine.to : calSaid ? rowsAttr : ""; D.to = ""; D.ends = null; D.after = null; D.odd = [];
        if (!to || to === D.by || gAll().indexOf(to) < 0 && !data.some(function (r) { return to in r; })) {   /* a first row with nothing before it does not hide the column */
          if (to && to !== D.by) D.badTo = to; return; }
        var read = function (r) {
          if (D.week) return weekOf(gVal(r, to));
          var v = dayOf(r, to); if (!/^\d{4}-\d\d-\d\d([T ]\d\d:\d\d.*)?$/.test(v) || isNaN(msOf(v))) return null; if (v.length === 10) return { day: v, t: "" };
          var at = zones.length && !/(Z|[+-]\d\d:?\d\d)$/.test(v) ? instantOf(v.slice(0, 10), v.slice(11, 16), zones[0].z) : msOf(v), c = clockAt(at, D.zone && D.zone.z);
          return { day: c.day, t: c.t, ms: at };
        };
        D.to = to;
        if (D.week ? sorted.some(function (r) { return weekOf(gVal(r, to)); }) : sorted.some(function (r) { return read(r); }) && sorted.every(function (r) { return !gVal(r, to) || read(r); })) {
          D.ends = sorted.map(function (r) { var o = read(r); return o && { day: o.d != null ? o.d : o.day, t: o.t }; }); return;
        }
        var names = ["id", "obj", "name", "title"].concat(cols.slice(0, 1)), at = Object.create(null);
        sorted.forEach(function (r, i) { names.forEach(function (c) { var k = String(r[c] == null ? "" : r[c]).trim().toLowerCase(); if (k && !(k in at)) at[k] = r; }); });
        D.after = sorted.map(function (r) {
          return gVal(r, to).split(/\s*[,;]\s*/).filter(Boolean).map(function (n) { var x = at[n.toLowerCase()]; if (!x && D.odd.indexOf(n) < 0) D.odd.push(n); return x; }).filter(function (x) { return x && x !== r; });
        });
      }
      function calKey(o) { return (D.week ? String(o.day) : o.day) + " " + (o.t || ""); }
      function calBackward(a, b) { return a.t && b.t ? calKey(b) < calKey(a) : String(b.day) < String(a.day); }
      function calWay(i) {   /* row i's arrow in words, for the list and for who sees no arrow */
        var o = D.of[i]; if (!o) return "";
        if (D.ends) { var e = D.ends[i]; return !e ? "" : " → " + dayWords(e) + (e.t ? " " + e.t : "") + (calBackward(o, e) ? " ⚠ before it starts" : ""); }
        return D.after && D.after[i].length ? " · after " + D.after[i].map(function (r) { var k = sorted.indexOf(r), p = D.of[k]; return (bitsOf(r, [D.by, D.to])[0] || "row " + (k + 1)) + (p && calBackward(p, o) ? " ⚠ which comes later" : ""); }).join(", ") : "";
      }
      function calArrows(box, has) {
        var old = box.querySelector(".lc-dg-carrows"); if (old) old.remove();
        if (!D.to || !box.clientWidth) return;
        var NS = "http://www.w3.org/2000/svg", hrs = box.querySelector(".lc-dg-chours"), home = hrs && !box.querySelector(".lc-dg-cboth") ? hrs : box, R = home.getBoundingClientRect(), svg = document.createElementNS(NS, "svg");
        var rect = function (x) { var r = x.getBoundingClientRect(); return { x: r.left - R.left + home.scrollLeft, y: r.top - R.top + home.scrollTop, w: r.width, h: r.height }; };
        var chip = function (i) { var x = [].filter.call(home.querySelectorAll("[data-pick='" + i + "']"), function (b) { return b.offsetWidth; })[0]; if (!x) return null;
          var r = rect(x); if (x.classList.contains("lc-dg-cchip")) { var g = document.createRange(); g.selectNodeContents(x); r.w = Math.min(r.w, g.getBoundingClientRect().right - x.getBoundingClientRect().left + 6); } return r; };
        var spot = function (o) {   /* a day, or an hour of it */
          var h = o.t && home.querySelector("[data-hours='" + o.day + "']"), d = h || home.querySelector("[data-day='" + o.day + "']"); if (!d) return null;
          var r = rect(d); return h ? { x: r.x, y: r.y + minsOf(o.t) / 60 * 40 - 1, w: r.w, h: 2 } : rect(d.querySelector(".lc-dg-cdn") || d);
        };
        svg.setAttribute("class", "lc-dg-carrows"); svg.setAttribute("aria-hidden", "true"); svg.setAttribute("width", home.scrollWidth); svg.setAttribute("height", home.scrollHeight);
        var draw = function (a, b, rows, bad, ink) {
          if (!a || !b) return;
          var A = { x: a.x + a.w / 2, y: a.y + a.h / 2 }, B = { x: b.x + b.w / 2, y: b.y + b.h / 2 }, dx = B.x - A.x, dy = B.y - A.y;
          if (Math.abs(dx) > a.w / 2) A.x += Math.sign(dx) * a.w / 2; else A.y += Math.sign(dy) * a.h / 2;
          if (Math.abs(dx) > b.w / 2) B.x -= Math.sign(dx) * (b.w / 2 + 2); else B.y -= Math.sign(dy) * (b.h / 2 + 2);
          dx = B.x - A.x; dy = B.y - A.y; var len = Math.hypot(dx, dy) || 1, lift = Math.min(34, len * .25), cx = A.x + dx / 2 + (Math.abs(dx) > 8 ? 0 : lift), cy = A.y + dy / 2 - (Math.abs(dx) > 8 ? lift : 0);
          cy = Math.max(4, cy); var u = Math.hypot(B.x - cx, B.y - cy) || 1, ux = (B.x - cx) / u, uy = (B.y - cy) / u, bx = B.x - ux * 8, by = B.y - uy * 8, g = document.createElementNS(NS, "g");
          g.setAttribute("data-rows", " " + rows.join(" ") + " "); if (bad) g.setAttribute("data-back", ""); if (ink) g.style.color = ink;
          var d = "M" + A.x + " " + A.y + "Q" + cx + " " + cy + " " + bx + " " + by;
          g.innerHTML = "<path class='lc-dg-chalo' d='" + d + "'></path><path d='" + d + "'></path><polygon points='" + [B.x, B.y, bx - uy * 5, by + ux * 5, bx + uy * 5, by - ux * 5].join(" ") + "'></polygon>";
          svg.appendChild(g);
        };
        sorted.forEach(function (r, i) {
          var o = D.of[i]; if (!o || has && !has[i]) return;
          var ink = colorOf([i], [D.by, D.to]);
          if (D.ends) { var e = D.ends[i]; if (e && (calKey(e) !== calKey(o)) && (String(e.day) !== String(o.day) || hrs)) draw(chip(i) || spot(o), spot(e), [i], calBackward(o, e), ink); }
          else D.after[i].forEach(function (p) { var k = sorted.indexOf(p), q = D.of[k]; if (q && !(has && !has[k])) draw(chip(k) || spot(q), chip(i) || spot(o), [k, i], calBackward(q, o), ink); });
        });
        home.appendChild(svg); calLit();
      }
      function calLit() {
        var i = calPicked(), svg = bodyEl.querySelector(".lc-dg-carrows"), some = false; if (!svg) return;
        [].forEach.call(svg.children, function (g) { var on = g.getAttribute("data-rows").indexOf(" " + i + " ") >= 0; some = some || on; g.classList.toggle("lc-dg-clit", on); });
        svg.classList.toggle("lc-dg-csome", some);
      }
      function monthOfDay(day) { return +day.slice(0, 4) * 12 + +day.slice(5, 7) - 1; }
      function calToday() { return clockAt(Date.now(), D && D.zone && D.zone.z || calZone().z).day; }
      function calZone() { return zones.filter(function (z) { return z.z === dMine.tz; })[0] || zones[0] || {}; }
      function calTimes(o) {   /* "10:00 Milwaukee · 17:00 Paris", the other day named when it is another day */
        if (!o || !o.t) return "";
        if (zones.length < 2) return o.t;
        return [D.zone].concat(zones.filter(function (z) { return z !== D.zone; })).map(function (z) {
          var c = clockAt(o.ms, z.z), d = (new Date(c.day + "T12:00Z").getUTCDay() + 6) % 7;
          return c.t + " " + z.name + (c.day !== clockAt(o.ms, D.zone.z).day ? " (" + ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"][d] + ")" : "");
        }).join(" · ");
      }
      function calOf() {
        var can = calBys(), by = [dMine.by, calSaid ? byAttr : ""].concat(can).filter(function (c) { return c && can.indexOf(c) >= 0; })[0];
        if (!by) return null;
        var D = { by: by, show: calShow(), week: dayCols().indexOf(by) < 0, of: [], loose: 0, zone: calZone() };
        D.of = sorted.map(function (r) {   /* where each row stands: its day, its time, its place among the others */
          var v = D.week ? gVal(r, by) : dayOf(r, by), w = D.week ? weekOf(v) : null;
          if (D.week ? !w : !v) { D.loose++; return null; }
          var first = zones[0] && zones[0].z, c;
          if (w) {   /* a weekday's hour in another zone: this week's difference */
            if (!w.t || !zones.length) return { day: w.d, t: w.t };
            var today = clockAt(Date.now(), first).day, gap = w.d - (new Date(today + "T12:00Z").getUTCDay() + 6) % 7;
            var ms = instantOf(new Date(Date.parse(today + "T12:00Z") + gap * 864e5).toISOString().slice(0, 10), w.t, first);
            c = clockAt(ms, D.zone && D.zone.z);
            return { day: (new Date(c.day + "T12:00Z").getUTCDay() + 6) % 7, t: c.t, ms: ms };
          }
          if (v.length === 10) return { day: v, t: "", month: monthOfDay(v) };   /* a day with no hour is the same day everywhere */
          var at = zones.length && !/(Z|[+-]\d\d:?\d\d)$/.test(v) ? instantOf(v.slice(0, 10), v.slice(11, 16), first) : msOf(v);
          c = clockAt(at, D.zone && D.zone.z);
          return { day: c.day, t: c.t, month: monthOfDay(c.day), ms: at };
        });
        D.timed = D.of.some(function (o) { return o && o.t; });
        /* the rows in the order the days show them, those with no day last: the list under it reads the same */
        var key = function (o) { return !o ? "~" : (D.week ? String(o.day) : o.day) + " " + o.t; };
        var line = sorted.map(function (r, i) { return { r: r, o: D.of[i], i: i, k: key(D.of[i]) }; }).sort(function (a, b) { return a.k < b.k ? -1 : a.k > b.k ? 1 : a.i - b.i; });
        sorted = line.map(function (x) { return x.r; }); D.of = line.map(function (x) { return x.o; });
        calEnds(D);   /* after the sort: an arrow is kept by its row's place */
        if (!D.week && calAt == null) {   /* it opens on today's month when that holds rows, else on the nearest that does */
          var now = monthOfDay(calToday());
          D.of.forEach(function (o) { if (o && (calAt == null || Math.abs(o.month - now) < Math.abs(calAt - now) || Math.abs(o.month - now) === Math.abs(calAt - now) && o.month > calAt)) calAt = o.month; });
          if (calAt == null) calAt = now;
        }
        if (D.show === "month") calDay = null;
        else if (!D.week && calDay == null) {   /* today when what is shown around it holds a row, else the nearest day that does, in the month in sight */
          var t0 = calToday(), span = calSpan(t0, D.show), far = function (day) { return Math.abs(Date.parse(day) - Date.parse(t0)); }, near = null;
          D.of.forEach(function (o) { if (o && o.month === calAt && (near == null || far(o.day) < far(near) || far(o.day) === far(near) && o.day > near)) near = o.day; });
          calDay = monthOfDay(t0) === calAt && D.of.some(function (o) { return o && span.indexOf(o.day) >= 0; }) ? t0 : near || Math.floor(calAt / 12) + "-" + (calAt % 12 < 9 ? "0" : "") + (calAt % 12 + 1) + "-01";
        }
        if (D.show !== "month" && !D.week && !(playing && !playing.walk && D.show === "month, day")) calAt = monthOfDay(calDay);
        return D;
      }
      /* WHAT IT SHOWS (Michel, 2026-12-28: "more calendar views (week, 2 days, month left + day right with d&d
         to move events, etc)"): show="month" · "month, day" · "week" · "2 days" — the reader's pick, else the author's */
      function calShow() {
        var one = function (t) {
          t = String(t || "").trim().toLowerCase(); var n = /^([1-7])\s*days?$/.exec(t);
          return /^month\s*[,+]\s*day$/.test(t) ? "month, day" : t === "week" || t === "month" ? t : t === "day" ? "1 day" : n ? n[1] + (n[1] === "1" ? " day" : " days") : "";
        };
        return one(dMine.show) || one(showAttr) || "month";
      }
      function calShows() {
        if (D && D.week) return [["month", "a list a day"], ["week", "by the hour"]];
        var l = [["month", "a month"], ["month, day", "a month and a day"], ["week", "a week, by the hour"], ["2 days", "2 days, by the hour"]], s = D ? D.show : "month";
        return l.some(function (x) { return x[0] === s; }) ? l : l.concat([[s, s + ", by the hour"]]);
      }
      function dayPlus(day, n) { return new Date(Date.parse(day + "T12:00Z") + n * 864e5).toISOString().slice(0, 10); }
      function calSpan(day, show) {   /* the days drawn by the hour */
        if (show === "month, day") return [day];
        var n = show === "week" ? 7 : parseInt(show, 10) || 1, from = show === "week" ? dayPlus(day, -((new Date(day + "T12:00Z").getUTCDay() + 6) % 7)) : day, out = [];
        for (var k = 0; k < n; k++) out.push(dayPlus(from, k));
        return out;
      }
      function minsOf(t) { return +t.slice(0, 2) * 60 + +t.slice(3, 5); }
      function timeOf(m) { m = Math.max(0, Math.min(1439, m)); return (m < 600 ? "0" : "") + Math.floor(m / 60) + ":" + (m % 60 < 10 ? "0" : "") + m % 60; }
      /* how long a row lasts: a column end (a date and time, or 14:30), minutes, or hours; an hour when none says it */
      function calEnd() { return gAll().filter(function (c) { return /^(end|ends|end_at|ends_at|until|finish|finishes)$/i.test(c) && c !== D.by; })[0] || ""; }
      function calLen(r) {
        var c = calEnd(), v = c && gVal(r, c), s = gVal(r, D.by), m = 0, w = D.week ? weekOf(s) : null, t = w ? w.t : s.slice(11, 16);
        if (v && /^\d{1,2}:\d\d$/.test(v) && t) m = (minsOf(v.length < 5 ? "0" + v : v) - minsOf(t) + 1440) % 1440;
        else if (v && !w && v.length > 10 && s.length > 10) m = (Date.parse(v.replace(" ", "T")) - Date.parse(s.replace(" ", "T"))) / 6e4;
        if (!(m > 0)) gAll().forEach(function (k) { var u = /^(minutes|mins|duration|duration_min)$/i.test(k) ? 1 : /^hours$/i.test(k) ? 60 : 0, n = u && Number(gVal(r, k)); if (n > 0 && !(m > 0)) m = n * u; });
        return m > 0 ? m : 60;
      }
      /* MOVED BY HAND: where the grid may be edited, a row dropped on a day takes that day and keeps its hour;
         dropped on an hour, it takes both. Written as the column writes it — its zone, its own spelling */
      function calMayMove(r, c) {
        c = c || D.by;
        if (c.charAt(0) === "_") return false;
        if (!model) return editable && !lockedSet[c];
        var f = gField(c);
        return !!f && !f.ro && !f.compute && !f.state && editSaid !== "false" && !lockedSet[c] && !window.lcDerivedClass(model) && !window.lcNotMine(model, r);
      }
      function calSaid(v, o, day, t) {   /* the same moment moved to that day and time, as v is written */
        if (D.week) {
          var w = weekOf(v), d = day, at = t && minsOf(t);
          if (w.t && t && o.t) { var all = (w.d * 1440 + minsOf(w.t) + (day - o.day) * 1440 + at - minsOf(o.t) + 10080 * 2) % 10080; d = Math.floor(all / 1440); at = all % 1440; }
          var name = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"][d], word = /^[a-z]+/i.exec(v)[0]; if (word.length < 6) name = name.slice(0, 3);
          if (word === word.toLowerCase()) name = name.toLowerCase();
          if (!t) return name;
          var pm = /[ap]m\s*$/i.test(v), h = Math.floor(at / 60);
          return name + " " + (pm ? (h % 12 || 12) + (at % 60 ? ":" + timeOf(at).slice(3) : "") + (h < 12 ? " am" : " pm") : timeOf(at));
        }
        if (!t) return day;
        var tail = /(Z|[+-]\d\d:?\d\d)$/.test(v), sep = v.charAt(10) || " ", sec = /^.{16}:\d\d/.test(v);
        if (!tail && !zones.length) return day + sep + t + (sec ? ":00" : "");
        var ms = instantOf(day, t, D.zone && D.zone.z);
        if (tail) return new Date(ms).toISOString().slice(0, sec ? 19 : 16).replace("T", sep) + "Z";
        var c = clockAt(ms, zones[0].z); return c.day + sep + c.t + (sec ? ":00" : "");
      }
      function calMove(i, day, mins) {
        var r = sorted[i], o = D.of[i], f = gField(D.by), t = mins == null || f && f.t === "date" ? o.t : timeOf(mins), was = gVal(r, D.by);
        if (String(day) === String(o.day) && t === o.t) return;
        var val = calSaid(was, o, day, t), end = calEnd(), e = end && gVal(r, end), sets = [[D.by, val]];
        if (e && calMayMove(r, end)) {   /* its end goes with it: it lasts as long as before */
          var wall = function (x) { return Date.parse(x.slice(0, 10) + "T" + (x.slice(11, 16) || "00:00") + ":00Z"); }, by = D.week ? 0 : wall(val) - wall(was);
          if (/^\d{1,2}:\d\d$/.test(e)) { if (t && o.t) sets.push([end, timeOf((minsOf(e.length < 5 ? "0" + e : e) + minsOf(t) - minsOf(o.t) + 2880) % 1440)]); }
          else if (/^\d{4}-\d\d-\d\d/.test(e) && !D.week) { var x = new Date(wall(e) + by).toISOString(); sets.push([end, x.slice(0, 10) + (e.length > 10 ? e.charAt(10) + x.slice(11, 16) + e.slice(16) : "")]); }
        }
        if (model) sets.forEach(function (s) {
          window.lcModelOp(bindId, { t: "set", obj: String(r.obj), col: s[0], val: s[1] }, "_lc_set(" + [bindId, String(r.obj), s[0], s[1]].map(function (x) { return JSON.stringify(x); }).join(",") + ")");
        });
        else { sets.forEach(function (s) { r[s[0]] = s[1]; }); window.lcSetDataset(bindId, (window.lcDatasets || {})[bindId] || data); }
      }
      function calGrab(box) {   /* the mouse after a few pixels; a finger after a short press, so that a swipe still scrolls */
        /* the page stays still under the finger that carries a row; said before the touch begins, or the phone does not ask */
        box.ontouchmove = function (e) { if (box._lcHeld && e.cancelable) e.preventDefault(); };
        box.onpointerdown = function (e) {
          var b = e.target.closest("[data-grab]"); if (!b || e.button > 0 || playing) return;
          var i = +b.getAttribute("data-pick"), x0 = e.clientX, y0 = e.clientY, touch = box._lcTouch = e.pointerType !== "mouse", on = false, ghost = null, hint = null, goal = null, late = null, top = y0 - b.getBoundingClientRect().top, timed = b.classList.contains("lc-dg-cev");
          var start = function () {
            on = box._lcHeld = true; roll = setInterval(edge, 24); box.classList.add("lc-dg-cmoving"); b.classList.add("lc-dg-cgrabbed");
            ghost = document.createElement("div"); ghost.className = "lc-dg-ghost"; ghost.textContent = bitsOf(sorted[i], [D.by])[0] || "row"; ghost.style.setProperty("--lc-day", b.style.getPropertyValue("--lc-day") || "#94a3b8");
            document.body.appendChild(ghost); if (touch && navigator.vibrate) try { navigator.vibrate(10); } catch (x) {}
          };
          var over = function (x, y) {
            box.querySelectorAll(".lc-dg-cover").forEach(function (q) { q.classList.remove("lc-dg-cover"); }); if (hint) hint.remove(); hint = goal = null;
            ghost.style.left = x + 10 + "px"; ghost.style.top = y + 8 + "px";
            var hours = box.querySelector(".lc-dg-chours"), at = document.elementFromPoint(x, y), hr = at && at.closest && box.contains(at) ? at.closest("[data-hours]") : null, day = !hr && at && at.closest && box.contains(at) ? at.closest("[data-day]") : null, r = hours && hours.getBoundingClientRect();
            if (hr) {
              var m = Math.max(0, Math.min(1425, Math.round(((y - hr.getBoundingClientRect().top) - (timed ? top : 0)) / 40 * 4) * 15)), len = Math.min(calLen(sorted[i]), 1440 - m);
              hint = document.createElement("div"); hint.className = "lc-dg-chint"; hint.style.top = m / 60 * 40 + "px"; hint.style.height = Math.max(24, len / 60 * 40) + "px"; hint.textContent = timeOf(m); hr.appendChild(hint);
              goal = [hr.getAttribute("data-hours"), m];
            } else if (day) { day.classList.add("lc-dg-cover"); goal = [day.getAttribute("data-day"), null]; }
          };
          /* near an edge, what lies beyond comes: the hours under their box, then the page itself */
          var last = [x0, y0], roll = null, edge = function () {
            var h = box.querySelector(".lc-dg-chours"), r = h && h.getBoundingClientRect(), top0 = h && h.querySelector(".lc-dg-chtop").getBoundingClientRect().bottom, x = last[0], y = last[1], inn = r && x > r.left && x < r.right && y > top0 && y < r.bottom, was = [h && h.scrollTop, window.scrollY, h && h.scrollLeft];
            if (inn && x > r.right - 24) h.scrollLeft += 6; else if (inn && x < r.left + h.querySelector(".lc-dg-chside").offsetWidth + 12) h.scrollLeft -= 6;
            if (inn && y < top0 + 18) h.scrollTop -= 8; else if (inn && y > r.bottom - 24) h.scrollTop += 8;
            if (y < 90) window.scrollBy({ top: -9, behavior: "instant" }); else if (y > window.innerHeight - 40) window.scrollBy({ top: 9, behavior: "instant" });
            if (was[0] !== (h && h.scrollTop) || was[1] !== window.scrollY || was[2] !== (h && h.scrollLeft)) over(x, y);
          };
          var move = function (v) {
            if (v.pointerId !== e.pointerId) return;
            var far = Math.abs(v.clientX - x0) + Math.abs(v.clientY - y0);
            if (!on) {
              if (touch && v.timeStamp - e.timeStamp < 380) { if (far > 10) stop(); return; }   /* the finger's own clock: a busy page may see the hold late */
              if (far < 5) return; clearTimeout(late); start();
            }
            last = [v.clientX, v.clientY]; over(v.clientX, v.clientY);
          };
          var stop = function () {
            clearTimeout(late); clearInterval(roll); window.removeEventListener("pointermove", move); window.removeEventListener("pointerup", up); window.removeEventListener("pointercancel", stop); window.removeEventListener("keydown", quit, true); box._lcHeld = false;
            if (ghost) ghost.remove(); if (hint) hint.remove(); box.classList.remove("lc-dg-cmoving"); b.classList.remove("lc-dg-cgrabbed");
            box.querySelectorAll(".lc-dg-cover").forEach(function (q) { q.classList.remove("lc-dg-cover"); });
          };
          var quit = function (k) { if (k.key === "Escape" && on) { k.stopPropagation(); box._lcDragged = true; goal = null; stop(); } };
          var up = function (v) {
            if (v.pointerId !== e.pointerId) return; var g = goal, was = on; stop(); if (!was) return;
            box._lcDragged = true; setTimeout(function () { box._lcDragged = false; }, 80);   /* the click that ends a drag picks nothing */
            if (g) calMove(i, D.week ? +g[0] : g[0], g[1]);
          };
          window.addEventListener("pointermove", move); window.addEventListener("pointerup", up); window.addEventListener("pointercancel", stop); window.addEventListener("keydown", quit, true);
          if (touch) late = setTimeout(function () { if (!on) { start(); over(x0, y0); } }, 380);
        };
        box.oncontextmenu = function (e) { if (box._lcTouch && e.target.closest("[data-grab]")) e.preventDefault(); };
      }
      function calHours(days, has, dot) {   /* the days by the hour: what has no hour on top, the others side by side when they meet */
        var now = D.week ? null : calToday(), short = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];
        var btn = function (i, cls, style, inner) {
          var o = D.of[i], what = bitsOf(sorted[i], [D.by])[0] || "row " + (i + 1), late = has && playing && !playing.first && playCol && dayOf(sorted[i], playCol) && msOf(dayOf(sorted[i], playCol)) === playing.at;
          return "<button type='button' class='" + cls + (late ? " lc-dg-came" : "") + "' data-pick='" + i + "'" + (calMayMove(sorted[i]) ? " data-grab" : "") + " style='" + style + dot(i) + "' title='" + esc((o.t ? calTimes(o) + " — " : "") + what) + "'>" + (inner ? "<small>" + o.t + "</small>" : "") + esc(what) + "</button>";
        };
        var head = "", cols = "", side = ""; for (var h = 0; h < 24; h++) side += "<i>" + (h ? "<span>" + timeOf(h * 60) + "</span>" : "") + "</i>";
        days.forEach(function (day) {
          var rs = calRows(day, has), free = rs.filter(function (i) { return !D.of[i].t; }), at = rs.filter(function (i) { return D.of[i].t; }).map(function (i) { var s = minsOf(D.of[i].t); return { i: i, s: s, e: Math.min(1440, s + Math.max(36, calLen(sorted[i]))) }; });
          head += "<div data-day='" + day + "' role='group' aria-label='" + esc(dayWords({ day: day })) + "'" + (day === now ? " aria-current='date'" : "") + "><b>" + (D.week ? short[day] : short[(new Date(day + "T12:00Z").getUTCDay() + 6) % 7] + " " + +day.slice(8)) + "</b>" + free.map(function (i) { return btn(i, "lc-dg-cchip", "", false); }).join("") + "</div>";
          /* rows that meet share the width: each group of them has as many lanes as it needs */
          var group = [], ends = 0, put = function () { var lanes = []; group.forEach(function (x) { var k = 0; while (lanes[k] > x.s) k++; lanes[k] = x.e; x.k = k; }); group.forEach(function (x) { x.n = lanes.length; }); group = []; };
          at.forEach(function (x) { if (group.length && x.s >= ends) put(); ends = group.length ? Math.max(ends, x.e) : x.e; group.push(x); }); put();
          cols += "<div class='lc-dg-chday' data-hours='" + day + "'>" + at.map(function (x) {
            return btn(x.i, "lc-dg-cev" + (x.e - x.s < 55 ? " lc-dg-cthin" : ""), "top:" + x.s / 60 * 40 + "px;height:" + (x.e - x.s) / 60 * 40 + "px;left:" + x.k / x.n * 100 + "%;width:" + 100 / x.n + "%;", true);
          }).join("") + "</div>";
        });
        return "<div class='lc-dg-chbox'><div class='lc-dg-chours' tabindex='-1' style='--lc-days:" + days.length + ";max-height:" + (height || 360) + "px'><div class='lc-dg-chrow lc-dg-chtop'><div></div>" + head + "</div><div class='lc-dg-chrow'><div class='lc-dg-chside' aria-hidden='true'>" + side + "</div>" + cols + "</div></div></div>";
      }
      /* NOTHING MISSED (Michel, 2026-12-28: "Out of sight events should be indicated as being up there or down... so
         the user won't miss them"): a day's rows above or below on its own column, whole days out of sight on the sides */
      function calFar(hrs) {
        var room = hrs.parentNode, r = hrs.getBoundingClientRect(); if (!room || !hrs.clientHeight) return;
        var head = hrs.querySelector(".lc-dg-chtop").offsetHeight, side = hrs.querySelector(".lc-dg-chside").offsetWidth, T = hrs.scrollTop, H = hrs.clientHeight - head, X = hrs.scrollLeft, W = hrs.clientWidth, out = [], left = [], right = [], goL = 0, goR = null;
        hrs.querySelectorAll(".lc-dg-chday").forEach(function (day) {
          var x = day.offsetLeft, w = day.offsetWidth, evs = [].slice.call(day.querySelectorAll("[data-pick]")), free = hrs.querySelector(".lc-dg-chtop > [data-day='" + day.getAttribute("data-hours") + "']").querySelectorAll("[data-pick]"), all = [].slice.call(free).concat(evs);
          if (x + w - X < side + w / 3) { if (all.length) { left = left.concat(all); goL = x - side; } return; }
          if (x - X > W - w / 3) { if (all.length) { right = right.concat(all); if (goR == null) goR = x + w - W; } return; }
          var mid = Math.max(side + 18, Math.min(W - 18, x - X + w / 2)), up = [], down = [];
          evs.forEach(function (b) { if (b.offsetTop + b.offsetHeight < T + 10) up.push(b); else if (b.offsetTop > T + H - 10) down.push(b); });
          if (up.length) out.push(["up", up, mid, head + 4, Math.max.apply(null, up.map(function (b) { return b.offsetTop; })) - 30, X]);
          if (down.length) out.push(["down", down, mid, head + H - 28, Math.min.apply(null, down.map(function (b) { return b.offsetTop + b.offsetHeight; })) - H + 30, X]);
        });
        if (left.length) out.push(["left", left, side + 4, head + H / 2 - 12, T, goL]);
        if (right.length) out.push(["right", right, W - 4, head + H / 2 - 12, T, goR]);
        var say = { up: ["▲ ", "earlier"], down: ["▼ ", "later"], left: ["◀ ", "on the days before"], right: ["▶ ", "on the days after"] }, had = document.activeElement, was = had && had.parentNode === room && had.getAttribute("data-far");
        room.querySelectorAll(".lc-dg-cfar").forEach(function (b) { b.remove(); });
        out.forEach(function (o) {
          var b = document.createElement("button"), n = o[1].length; b.type = "button"; b.className = "lc-dg-cfar"; b.setAttribute("data-far", o[0]);
          b.setAttribute("data-top", Math.max(0, o[4])); b.setAttribute("data-left", Math.max(0, o[5])); b.textContent = say[o[0]][0] + n;
          b.title = n + " " + say[o[0]][1] + ": " + o[1].map(function (e) { return e.title; }).join(", "); b.setAttribute("aria-label", b.title);
          b.style.left = o[2] + "px"; b.style.top = o[3] + "px"; room.appendChild(b);
        });
        if (was) { var again = room.querySelector("[data-far='" + was + "']") || hrs; again.focus({ preventScroll: true }); }   /* the keyboard keeps its place */
      }
      function calRows(day, has) {   /* the rows of one day, already by their time */
        return D.of.map(function (o, i) { return i; }).filter(function (i) { return D.of[i] && D.of[i].day === day && (!has || has[i]); });
      }
      function dayWords(o) {
        var names = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];
        if (D.week) return names[o.day];
        var d = new Date(o.day + "T12:00"); return names[(d.getDay() + 6) % 7] + ", " + dayName(+d, "day") + ", " + d.getFullYear();
      }
      function calUnit() { return /^month/.test(D.show) ? "month" : D.show === "week" ? "week" : D.show === "1 day" ? "day" : D.show; }
      function calGo(go) {   /* ‹ › one month, one week, or as many days as are shown */
        if (/^month/.test(D.show)) {
          calAt = go ? calAt + go : monthOfDay(calToday());
          if (D.show !== "month") { var y = Math.floor(calAt / 12), m = calAt % 12 + 1, a = y + "-" + (m < 10 ? "0" : "") + m, first = D.of.filter(function (o) { return o && o.month === calAt; })[0]; calDay = go ? first ? first.day : a + "-01" : calToday(); }
        } else { calDay = go ? dayPlus(calDay, go * (D.show === "week" ? 7 : parseInt(D.show, 10))) : calToday(); calAt = monthOfDay(calDay); }
      }
      function calHtml() {
        var note = [];
        if (D.loose) note.push(D.loose + (D.week ? " with no day of the week, not drawn" : " with no " + gName(D.by).toLowerCase() + ", not drawn"));
        if (D.badTo) note.push("⚠ by=: no column \"" + D.badTo + "\"");
        if (D.odd && D.odd.length) note.push("no row is named " + D.odd.slice(0, 3).join(" · ") + ", no arrow");
        if (zonesOdd.length) note.push("⚠ timezones: \"" + zonesOdd.join(", ") + "\" is no time zone — write America/Chicago, Europe/Paris…");
        if (calSaid && byAttr && D.by !== byAttr && !dMine.by) note.push("⚠ by=\"" + byAttr + "\" holds no date and no day of the week");
        return (fOn ? "<div class='lc-dg-cfind'><input class='lc-dg-finput' type='search' data-fcol='*' value='" + esc(fVals["*"] || "") + "' placeholder='filter the rows' aria-label='filter the rows'></div>" : "")
          + "<div class='lc-dg-gcap lc-dg-cnav'>" + (D.week ? "<span>A typical week</span>" : "<button type='button' data-go='-1' aria-label='the " + calUnit() + " before'>‹</button><button type='button' data-go='1' aria-label='the " + calUnit() + " after'>›</button><b aria-live='polite'></b><button type='button' data-go='0'>Today</button>")
          + (!zones.length || !D.timed ? "" : zones.length === 1 ? "<span class='lc-dg-czones'>" + esc(zones[0].name) + " time</span>"
            : "<span class='lc-dg-czones' role='group' aria-label='days and times in'>" + zones.map(function (z, i) { return "<button type='button' data-zone='" + i + "' aria-pressed='" + (z === D.zone) + "'>" + esc(z.name) + "</button>"; }).join("") + "</span>") + "</div>"
          + "<div class='lc-dg-cal' role='group' aria-label='calendar: " + (D.week ? "a typical week" : "a month") + "'></div>"
          + (note.length ? "<p class='lc-dg-gnote'>" + esc(note.join(" · ")) + "</p>" : "")
          + rowsUnder([D.by].concat(D.to || []), function (i) { return (calTimes(D.of[i]) + calWay(i)).replace(/^ · /, ""); });
      }
      function calPaint(has) {   /* has: during a play, the rows that had come */
        var box = bodyEl.querySelector(".lc-dg-cal"), short = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"], cells = [], most = D.week ? 10 : 3;
        var ink = function (i) { var c = colorOf([i], [D.by]); return c ? "--lc-day:" + esc(c) : ""; }, dot = function (i) { var c = ink(i); return c ? " style='" + c + "'" : ""; };
        var both = D.show === "month, day" && !D.week, byHour = D.show !== "month" && !both;
        var cell = function (day, name, say, today) {
          var rs = calRows(day, has), cut = rs.length > most + 1 ? rs.slice(0, most) : rs;   /* never "+1 more": that line holds the row itself */
          return "<div class='lc-dg-cday' role='group' data-day='" + day + "' aria-label='" + esc(say) + "'" + (today ? " aria-current='date'" : "") + ">"
            + (rs.length || both ? "<button type='button' class='lc-dg-cdn' data-open='" + day + "' aria-label='" + esc(say + ", " + rs.length + (rs.length === 1 ? " row" : " rows")) + "'>" + name + "</button>" : "<span class='lc-dg-cdn'>" + name + "</span>")
            + cut.map(function (i) {
                var o = D.of[i], what = bitsOf(sorted[i], [D.by])[0] || "row " + (i + 1);
                return "<button type='button' class='lc-dg-cchip" + (has && playing && !playing.first && dayOf(sorted[i], playCol) && msOf(dayOf(sorted[i], playCol)) === playing.at ? " lc-dg-came" : "") + "' data-pick='" + i + "'" + (calMayMove(sorted[i]) ? " data-grab" : "") + dot(i) + " title=''" + esc((o.t ? calTimes(o) + " — " : "") + what) + "'>" + (o.t ? "<small>" + o.t + "</small> " : "") + esc(what) + "</button>";
              }).join("")
            + (rs.length > cut.length ? "<button type='button' class='lc-dg-cmore' data-open='" + day + "'>+" + (rs.length - cut.length) + " more</button>" : "")
            + (rs.length ? "<span class='lc-dg-cdots' aria-hidden='true'>" + rs.slice(0, 4).map(function (i) { return "<i" + dot(i) + "></i>"; }).join("") + "</span>" : "") + "</div>";
        };
        if (byHour) { }
        else if (D.week) short.forEach(function (n, d) { cells.push(cell(d, n, dayWords({ day: d }))); });
        else {
          var y = Math.floor(calAt / 12), m = calAt % 12, lead = (new Date(y, m, 1).getDay() + 6) % 7, days = new Date(y, m + 1, 0).getDate(), now = calToday();
          var out = function () { return "<div class='lc-dg-cday lc-dg-cout'></div>"; }, two = function (n) { return (n < 10 ? "0" : "") + n; };
          short.forEach(function (n) { cells.push("<div class='lc-dg-chead' aria-hidden='true'>" + n + "</div>"); });
          for (var k = 0; k < lead; k++) cells.push(out());
          for (var d = 1; d <= days; d++) { var day = y + "-" + two(m + 1) + "-" + two(d); cells.push(cell(day, d, dayWords({ day: day }), day === now)); }
          while ((cells.length - 7) % 7) cells.push(out());
          bodyEl.querySelector(".lc-dg-cnav b").textContent = dayName(+new Date(y, m, 1), "month");
        }
        var span = byHour || both ? D.week ? [0, 1, 2, 3, 4, 5, 6] : calSpan(calDay, D.show) : [], grid = "<div class='lc-dg-cgrid'>" + cells.join("") + "</div>";
        box.innerHTML = byHour ? calHours(span, has, ink) : both ? "<div class='lc-dg-cboth'>" + grid + calHours(span, has, ink) + "</div>" : grid;
        if (byHour && !D.week) {
          var a = span[0], z = span[span.length - 1], pd = function (x) { return dayName(+new Date(x + "T12:00"), "day"); };
          bodyEl.querySelector(".lc-dg-cnav b").textContent = pd(a) + (a === z ? "" : " – " + (a.slice(0, 7) === z.slice(0, 7) ? +z.slice(8) : pd(z))) + ", " + z.slice(0, 4);
        }
        var hrs = box.querySelector(".lc-dg-chours");
        if (hrs) {   /* it opens on the first hour that holds something, and stays where the reader scrolled it */
          var first = D.of.filter(function (o) { return o && o.t && span.indexOf(o.day) >= 0; }).map(function (o) { return minsOf(o.t); }).sort(function (a, b) { return a - b; })[0];
          var hand = false, open = function () { if (!hand) hrs.scrollTop = calScroll != null ? calScroll : Math.max(0, ((first == null ? 540 : first) - 45) / 60 * 40); };
          open();
          /* again each time it comes into sight, until a hand scrolls it: drawn off screen, a phone may put it back to midnight */
          if (window.IntersectionObserver) new IntersectionObserver(function (es, io) { if (!hrs.isConnected || hand) io.disconnect(); else if (es[es.length - 1].isIntersecting) open(); }).observe(hrs);
          ["wheel", "touchstart", "pointerdown", "keydown"].forEach(function (k) { hrs.addEventListener(k, function () { hand = true; }, { passive: true }); });
          hrs.addEventListener("scroll", function () { if (hand && hrs.clientHeight) { calScroll = hrs.scrollTop; calLeft = hrs.scrollLeft; } calFar(hrs); }, { passive: true });
          if (calScroll != null) hrs.scrollLeft = calLeft;
          hrs.parentNode.onclick = function (e) {   /* a tap on ▲ ▼ ◀ ▶: the nearest of what it counts comes into sight */
            var b = e.target.closest(".lc-dg-cfar"); if (!b) return;
            hand = true; e.stopPropagation();
            hrs.scrollTo({ top: +b.getAttribute("data-top"), left: +b.getAttribute("data-left"), behavior: window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
          };
          calFar(hrs); if (window.ResizeObserver) new ResizeObserver(function () { calFar(hrs); }).observe(hrs);
        }
        calGrab(box);
        if (D.to) {   /* drawn once the days have their size, and again when it changes */
          requestAnimationFrame(function () { if (box.isConnected) calArrows(box, has); });
          if (window.ResizeObserver) { if (box._lcArrowRo) box._lcArrowRo.disconnect(); var seenW = box.clientWidth; (box._lcArrowRo = new ResizeObserver(function () { if (box.clientWidth !== seenW) { seenW = box.clientWidth; calArrows(box, has); } })).observe(box); }
        }
        /* from month to month the page under it never dances: the tallest one so far holds the room */
        var w = byHour ? 0 : box.clientWidth; box.style.minHeight = ""; if (w !== calTall[0]) calTall = [w, 0];
        calTall[1] = Math.max(calTall[1], box.offsetHeight); box.style.minHeight = calTall[1] + "px";
        box.onclick = function (e) {
          if (box._lcDragged) { box._lcDragged = false; return; }
          var b = e.target.closest("[data-pick], [data-open]"); if (!b) return;
          var items = bodyEl.querySelectorAll(".lc-dg-gitem"), sel = calPicked();
          if (b.hasAttribute("data-pick")) { items[+b.getAttribute("data-pick")].click(); return; }
          var day = b.getAttribute("data-open"), rs = calRows(D.week ? +day : day, has);
          if (both && day !== calDay) { calDay = day; calScroll = null; calPaint(has); }
          if (rs.length && rs.indexOf(sel) < 0) items[rs[0]].click(); else calSync();
        };
      }
      function calPicked() { var sel = bodyEl.querySelector(".lc-dg-gitem.lc-dg-selected"); return sel ? +sel.getAttribute("data-row") : -1; }
      function calSync() {   /* the picked row is lit on its day, that day's rows are listed */
        var i = calPicked(), o = D.of[i], rs = !o ? [] : D.show === "month" ? calRows(o.day) : [i];   /* by the hour the day is already read above: the picked row alone */
        bodyEl.querySelectorAll(".lc-dg-gitem").forEach(function (x, k) { x.hidden = o ? rs.indexOf(k) < 0 : k !== i; });
        bodyEl.querySelectorAll(".lc-dg-cal [data-pick]").forEach(function (x) { x.setAttribute("aria-pressed", String(+x.getAttribute("data-pick") === i)); });
        bodyEl.querySelectorAll(".lc-dg-cday").forEach(function (x) { x.classList.toggle("lc-dg-con", D.show === "month, day" && !D.week ? x.getAttribute("data-day") === calDay : !!o && x.getAttribute("data-day") === String(o.day)); });
        bodyEl.querySelector(".lc-dg-ghead").textContent = o ? dayWords(o) + (rs.length > 1 ? " · " + rs.length : "") : i >= 0 ? "no day, not drawn" : "";
        calLit();
      }
      function calFollow() {   /* a row picked, here or elsewhere: its month comes */
        var o = D.of[calPicked()];
        if (o && !D.week && !(playing && !playing.walk) && (D.show === "month" ? o.month !== calAt : calSpan(calDay, D.show).indexOf(o.day) < 0)) { calAt = o.month; calDay = o.day; calScroll = null; calPaint(); }
        calSync();
      }
      function calWire(trs) {
        trs.forEach(function (x) { x.addEventListener("click", calFollow); });
        bodyEl.querySelectorAll(".lc-dg-cnav [data-go]").forEach(function (b) {
          b.addEventListener("click", function (e) {
            e.stopPropagation(); if (playing) playStop();
            var go = +b.getAttribute("data-go"); calScroll = null; calGo(go); calPaint(); calSync();
          });
        });
        bodyEl.querySelectorAll(".lc-dg-cnav [data-zone]").forEach(function (b) {   /* the reader's clock, kept on this device */
          b.addEventListener("click", function (e) {
            e.stopPropagation(); if (playing) playStop();
            var k = b.getAttribute("data-zone"); dMine.tz = zones[+k].z;
            try { localStorage.setItem(viewKey + ":calendar", JSON.stringify(dMine)); } catch (x) {}
            keepRow = el._lcRow ? el._lcRow.current() : null;
            render((window.lcDatasets || {})[bindId] || lastData);
            var again = bodyEl.querySelector("[data-zone='" + k + "']"); if (again) again.focus();
          });
        });
      }
      /* ▶ ONE MOMENT OF THE PLAY, in the view that is on: the rows that had come by then — the others
         keep their place in the page and in what a check reads */
      function playPaint() {
        var now = playing ? playing.at : null, here = [], els = bodyEl.querySelectorAll(picks);
        slice.forEach(function (r, i) {
          var v = playCol ? dayOf(r, playCol) : "", on = now == null || !v || msOf(v) <= now, x = els[i];
          if (on) here.push(i);
          if (!x) return;
          if (on && playing && x.classList.contains("lc-dg-later") && !(playing.first)) x.classList.add("lc-dg-came");
          if (!playing) x.classList.remove("lc-dg-came");
          x.classList.toggle("lc-dg-later", !on);
        });
        var has = {}; here.forEach(function (i) { has[i] = 1; });
        var some = function (rows) { return rows.filter(function (i) { return has[i]; }); };
        if (graphOn) {
          var most = Math.max.apply(null, [1].concat(G.links.map(function (l) { return Math.abs(l.val || 0); }))), es = {}, ns = {};
          G.links.forEach(function (l) {
            var rs = some(l.rows); if (!rs.length) return;
            var v = measured(G.L, rs), one = G.L.fn === "rows";
            es[l.id] = { label: one ? "" : saidNum(v), width: one ? 1.6 : 1.5 + 4 * Math.min(1, Math.abs(v || 0) / most) };
          });
          Object.keys(G.nodes).forEach(function (k) { if (some(G.nodes[k].rows).length) ns[k] = 1; });
          if (playing) gDraw.only(Object.keys(ns), es); else gDraw.only();
        } else if (chartOn) {
          chartDraw.set(C.bars.map(function (b, k) {
            var s = chartSay(b, some(b.rows));
            if (playing && C.date && !some(b.rows).length && C.bars.slice(k).every(function (x) { return !some(x.rows).length; })) s.val = null;   /* a day not there yet: the line stops before it */
            return s;
          }));
        } else if (mapOn) {
          var come = {}; M.pins.forEach(function (p) { come[p.id] = some(p.rows).length; });
          if (M.to) {
            var tops = Math.max.apply(null, [1].concat(M.links.map(function (l) { return Math.abs(l.val || 0); }))); come.arrows = {};
            M.links.forEach(function (l) {
              var rs = some(l.rows), v = rs.length && measured(M.L, rs), one = M.L.fn === "rows"; if (!rs.length) return;
              come.arrows[l.id] = { label: one ? "" : saidNum(v), width: one ? 1.8 : 1.8 + 3.5 * Math.min(1, Math.abs(v || 0) / tops) };
            });
          }
          mDraw.only(playing && !playing.walk ? come : null);
          if (!playing) { mDraw.year(null); mDraw.home(); } else if (!playing.walk) mDraw.year(new Date(playing.at).getFullYear());
        } else if (calOn) {
          if (playing && !playing.walk) {   /* the month follows what comes, and the reader's own is back at the end */
            if (calBack == null) calBack = [calAt, calDay];
            here.forEach(function (i) { if (D.of[i] && !D.week && msOf(dayOf(slice[i], playCol) || "x") === now) { calAt = D.of[i].month; calDay = D.of[i].day; } });
            calPaint(has); calSync();
          } else if (calBack != null) { calAt = calBack[0]; calDay = calBack[1]; calBack = null; calPaint(); calSync(); }
        } else if (colsOn) {
          var n = function (c, v) { return here.filter(function (i) { return (slice[i][c] == null ? "" : String(slice[i][c])) === v; }).length; };
          bodyEl.querySelectorAll(".lc-dg-col, .lc-dg-mx th[data-val]").forEach(function (x) {
            var b = x.querySelector(".lc-dg-col-n"); if (b) b.textContent = n(x.getAttribute("scope") === "row" ? rowF : byF, x.getAttribute("data-val"));
          });
        }
        var btn = bodyEl.querySelector(".lc-dg-playbtn");
        if (btn) {
          btn.classList.toggle("lc-dg-playing", !!playing);
          btn.textContent = playing ? "■ " + playSay() : "▶";
          btn.title = playing ? "stop, and show every row" : playWalk ? "go through the rows, one after another" : "play the rows one after another, by " + dateName(playCol).toLowerCase() + (playLoose ? " — " + playLoose + " without one stay in sight" : "");
          btn.setAttribute("aria-label", btn.title);
        }
        playHands();
      }
      function playSay() { return playing.walk ? (playing.k + 1) + " / " + playing.n : dayName(playing.at, playing.unit); }
      function playNow(r) { return window.lcIsPicture && window.lcIsPicture("now", r.now) ? "now" : ""; }   /* the same view, today */
      function playStop1() { return playing.secs * (window.lcChartPlayScale || 1) / playSpeed / playing.n; }   /* the seconds of one stop */
      function playYear(r) { var v = playCols[0] ? dayOf(r, playCols[0]) : /^\d{4}$/.test(r.year) ? String(r.year) : ""; return v ? +v.slice(0, 4) : null; }   /* a map with past= shows each row's own year */
      function playTo(k, byHand) {   /* the show at its k-th moment; a hand on the slider holds it there */
        playing.k = k; playing.over = false; if (byHand) { playing.paused = true; playing.f = k / playing.n; }
        if (playing.walk) { if (el._lcPick) el._lcPick(k); } else playing.at = playing.ts[k];
        playEnd();
      }
      /* INTERACTIVE, TO TELL A STORY (Michel, 2026-12-27: "animations (play) whenever possible as
         interactive options"): pause to talk, slide to any moment, change the pace — there only while it plays */
      function playHands() {
        if (!playing) { if (pBar) pBar.remove(); return; }
        if (!pBar) {
          pBar = document.createElement("div"); pBar.className = "lc-dg-pbar"; pBar.setAttribute("role", "group"); pBar.setAttribute("aria-label", "the show");
          pBar.innerHTML = "<button type='button'></button><input type='range' min='0' step='1' aria-label='moment'><button type='button'></button><button type='button' class='lc-dg-wide'></button>";
          var hold = pBar.firstChild, at = pBar.children[1], pace = pBar.children[2], wide = pBar.lastChild;
          wide.addEventListener("click", function () { if (immersed) playStop(); else if (playing) { immerse(); el._lcPlayTo(playing.k); pBar.firstChild.focus(); } });
          pBar.addEventListener("click", function (e) { e.stopPropagation(); });
          hold.addEventListener("click", function () { if (!playing) return; playing.paused = !playing.paused; if (playing.over) { playing.f = 0; el.setAttribute("data-play", "playing"); el._lcPlayTo(0); } else playEnd(); });
          at.addEventListener("input", function () { if (playing) el._lcPlayTo(+at.value, true); });
          pace.addEventListener("click", function () { playSpeed = playSpeed === 1 ? 2 : playSpeed === 2 ? 0.5 : 1; playEnd(); });
        }
        if (pBar.parentNode !== bodyEl) bodyEl.appendChild(pBar);
        var b = pBar.children, say = playing.paused ? "go on" : "pause", p = playSpeed === 0.5 ? "½×" : playSpeed + "×";
        b[0].textContent = playing.paused ? "▶" : "❚❚"; b[0].title = say; b[0].setAttribute("aria-label", say);
        b[1].max = playing.n - 1; b[1].value = playing.k; b[1].setAttribute("aria-valuetext", playSay());
        b[2].textContent = p; b[2].title = "the pace"; b[2].setAttribute("aria-label", "pace " + p);
        b[3].hidden = !(mapOn && playing.walk); b[3].textContent = immersed ? "✕" : "⛶"; b[3].title = immersed ? "leave the full screen" : "the whole screen"; b[3].setAttribute("aria-label", b[3].title);
      }
      /* ☷ ONE ROW AT A TIME (Michel, 2026-12-27: "a form view for the datagrid (with navigation
         next/prev)"): the page's own form, following this grid's picked row — an edit, a verb, a
         class's shape are the form's, as everywhere */
      function formHtml() {
        return "<div class='lc-dg-gcap lc-dg-cnav'><button type='button' data-step='-1' aria-label='the row before'>‹</button><button type='button' data-step='1' aria-label='the row after'>›</button><b aria-live='polite'></b></div>"
          + "<div class='lc-dg-fview'></div>" + rowsUnder([]);
      }
      function formPaint() {
        var slot = bodyEl.querySelector(".lc-dg-fview"), md = window.lcMasterDetail;
        if (fBox) { slot.replaceWith(fBox); return; }
        fBox = slot; fSaid = null; fChan = lcId || fChan || "lc-form-of-" + (window._lcFormOf = (window._lcFormOf || 0) + 1);
        var p = document.createElement("p"), a = document.createElement("a"), n = (md._subs[fChan] || []).length;
        p.className = "form"; p.setAttribute("master", fChan); p.setAttribute("source", bindId);
        if (editSaid) p.setAttribute("editable", editSaid);
        if (Object.keys(lockedSet).length) p.setAttribute("locked", Object.keys(lockedSet).join(", "));
        a.href = "#"; a.textContent = bindId; p.appendChild(a); fBox.appendChild(p);
        window.lcScanElement(fBox);
        fSubs = (md._subs[fChan] || []).slice(n);
        var made = fBox.querySelector(".lc-form"); if (made) made.classList.add("lc-dg-ondemand-card");
      }
      function formGone() {   /* the view left: its form no longer listens */
        var md = window.lcMasterDetail; if (!fBox) return;
        md._subs[fChan] = (md._subs[fChan] || []).filter(function (f) { return fSubs.indexOf(f) < 0; });
        fBox = null; fSubs = [];
      }
      function formSync() {
        var sel = bodyEl.querySelector(".lc-dg-gitem.lc-dg-selected"), i = sel ? +sel.getAttribute("data-row") : 0, r = slice[i], js = JSON.stringify(r);
        bodyEl.querySelectorAll(".lc-dg-gitem").forEach(function (x) { x.hidden = true; });
        bodyEl.querySelector(".lc-dg-cnav b").textContent = (i + 1) + " of " + slice.length;
        bodyEl.querySelectorAll("[data-step]").forEach(function (b) { b.setAttribute("aria-disabled", String(!slice[i + +b.getAttribute("data-step")])); });
        if (!lcId && js !== fSaid) { fSaid = js; window.lcMasterDetail.publish(fChan, r || null); }
      }
      function formWire(trs) {
        trs.forEach(function (x) { x.addEventListener("click", formSync); });
        bodyEl.querySelectorAll("[data-step]").forEach(function (b) {
          b.addEventListener("click", function (e) {
            e.stopPropagation(); var i = calPicked() + +b.getAttribute("data-step"); if (!slice[i]) return;
            if (playing && playing.walk) playTo(i, true); else el._lcPick(i);
          });
        });
      }
      /* THE MORPH (Michel, 2026-12-27: "a morphing effect when the view changes"): where each row stands
         in the view that is on; the next one paints, and every row in sight in both travels there */
      function spots() {
        var out = new Map(), els = bodyEl.querySelectorAll(picks), sc = !listed && bodyEl.querySelector(".lc-dg-scroll"), frame = sc ? sc.getBoundingClientRect() : null, sel = listed ? calPicked() : -1;
        var links = {}; if (graphOn) G.links.forEach(function (l) { l.rows.forEach(function (i) { links[i] = l; }); });
        var one = function (q) { return bodyEl.querySelector(q); }, q = function (v) { return "\"" + String(v).replace(/["\\]/g, "\\$&") + "\""; };
        slice.some(function (r, i) {
          var x = !listed ? els[i] : mapOn ? M.of[i] && mDraw.at(M.of[i].id) : formOn ? (i === sel ? fBox : null)
            : chartOn ? C.of[i] && one(".lc-cv-bar[data-bar=" + q(C.of[i].id) + "] .lc-cv-mark")
            : graphOn ? links[i] && one(".lc-sm-node[data-node=" + q(links[i].s) + "] circle")
            : one(".lc-dg-cal [data-pick='" + i + "']"), b = x && x.getBoundingClientRect();
          if (calOn && D.of[i] && !(b && b.width)) { x = one(".lc-dg-cday[data-day='" + D.of[i].day + "'] .lc-dg-cdn"); b = x && x.getBoundingClientRect(); }
          if (!b || !b.width || b.bottom < 0 || b.top > window.innerHeight || frame && (b.bottom < frame.top || b.top > frame.bottom)) return false;
          out.set(r.obj != null ? "o:" + r.obj : r, { b: b, say: bitsOf(r, [])[0] || "", color: colorOf([i], []) });
          return out.size >= 60;
        });
        out.cards = colsOn;
        return out;
      }
      function morph(from) {
        var calm = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
        if (!from || calm || !bodyEl.animate || from.cards && colsOn) return;
        var go = function () {
          if (!el.isConnected) return;
          var to = spots(), n = 0, ms = 520;
          from.forEach(function (a, k) {
            var z = to.get(k); if (!z) return;
            var g = document.createElement("div"); g.className = "lc-dg-ghost"; g.setAttribute("aria-hidden", "true"); g.textContent = a.say;
            if (z.color || a.color) g.style.setProperty("--lc-day", z.color || a.color);
            document.body.appendChild(g);
            var at = function (b, o, off) { var f = { left: b.left + "px", top: b.top + "px", width: b.width + "px", height: b.height + "px", opacity: o }; if (off != null) f.offset = off; return f; };
            var end = function () { g.remove(); };
            g.animate([at(a.b, 1), at(z.b, 1, .8), at(z.b, 0)], { duration: ms, delay: Math.min(160, n * 12), easing: "cubic-bezier(.3,.7,.2,1)", fill: "both" }).onfinish = end;
            setTimeout(end, ms + 400); n++;
          });
          el.setAttribute("data-morph", n);
          Array.prototype.forEach.call(bodyEl.children, function (c) { if (!c.matches(".lc-dg-corner, .lc-dg-pbar")) c.animate([{ opacity: .1 }, { opacity: 1 }], { duration: ms, easing: "ease-in" }); });
        };
        if (mapOn) mDraw.ready(go); else go();
      }
      function playTimes() {
        var seen = {}; slice.forEach(function (r) { var v = dayOf(r, playCol); if (v) seen[msOf(v)] = v; });
        return Object.keys(seen).map(Number).sort(function (a, b) { return a - b; });
      }
      function graphPaint() {
        if (!gBox) {
          gBox = document.createElement("div"); gBox.className = "lc-dg-graph";
          gBox.setAttribute("role", "group");
        }
        gBox.setAttribute("aria-label", "graph: " + gName(G.from) + " to " + gName(G.to));
        bodyEl.querySelector(".lc-dg-gslot").replaceWith(gBox);
        if (!gDraw) gDraw = window.lcElastic(gBox, { height: el._lcH || height || 380, onePull: true, gather: true,
          onNode: function (n) { gBox._lcPick(n.id, null); }, onEdge: function (e) { gBox._lcPick(null, e.id); }, onBack: function () { gBox._lcPick(null, null); } });
        var most = Math.max.apply(null, [1].concat(G.links.map(function (l) { return Math.abs(l.val || 0); }))), pairs = {};
        G.looks = {};
        Object.keys(G.nodes).forEach(function (k) { G.looks[k] = gLook(G.nodes[k]); });
        G.links.forEach(function (l) { var p = [l.s, l.t].sort().join("\u0001"); (pairs[p] = pairs[p] || []).push(l); });
        Object.keys(pairs).forEach(function (p) {
          var ls = pairs[p], gap = Math.min(34, 120 / ls.length);
          ls.forEach(function (l, i) { l.bend = l.s === l.t ? i * 14 : (i - (ls.length - 1) / 2) * gap * (l.s < l.t ? 1 : -1); });
        });
        gDraw.set(Object.keys(G.nodes).map(function (k) {
          var n = G.nodes[k], lk = G.looks[k];
          return { id: k, title: lk.title, inner: lk.icon, r: 13 + Math.min(11, 2.4 * Math.sqrt(n.deg)),
            fill: lk.color && window.CSS && CSS.supports("color", lk.color) ? "color-mix(in srgb, " + lk.color + " 18%, #fff)" : "",
            say: lk.title + ", " + n.rows.length + (n.rows.length === 1 ? " row" : " rows"), tip: "<strong>" + esc(lk.title) + "</strong><br>" + n.rows.length + (n.rows.length === 1 ? " row" : " rows") };
        }), G.links.map(function (l) {
          var one = G.L.fn === "rows", pair = G.looks[l.s].title + " → " + G.looks[l.t].title;
          return { id: l.id, s: l.s, t: l.t, bend: l.bend, label: one ? "" : l.said, width: one ? 1.6 : 1.5 + 4 * Math.abs(l.val || 0) / most, color: gColor(l),
            say: pair + (one ? "" : ": " + gSaid(G.L) + " " + l.said), tip: esc(pair) + (one ? "" : "<br>" + esc(gSaid(G.L)) + ": <strong>" + esc(l.said) + "</strong>") };
        }));
      }
      /* the arrow of the picked row is lit and its rows are listed under; a node picked lists all of its own */
      function graphSync() {
        var items = bodyEl.querySelectorAll(".lc-dg-gitem"), sel = bodyEl.querySelector(".lc-dg-gitem.lc-dg-selected");
        var i = sel ? parseInt(sel.getAttribute("data-row"), 10) : -1, head = bodyEl.querySelector(".lc-dg-ghead");
        if (gNode && (!G.nodes[gNode] || G.nodes[gNode].rows.indexOf(i) < 0)) gNode = null;
        var l = G.of[i], n = gNode && G.nodes[gNode], show = n ? n.rows : l ? l.rows : i >= 0 ? [i] : [];
        items.forEach(function (x, k) { x.hidden = show.indexOf(k) < 0; });
        var near = !n ? [] : G.links.filter(function (x) { return x.s === gNode || x.t === gNode; });
        gDraw.light(n ? [gNode].concat(near.map(function (x) { return x.s === gNode ? x.t : x.s; })) : l ? [l.s, l.t] : [], n ? near.map(function (x) { return x.id; }) : l ? [l.id] : [], !!n);
        var lone = !n && !l && i >= 0 ? G.nodes[gKey(G.from, gVal(sorted[i], G.from))] || G.nodes[gKey(G.to, gVal(sorted[i], G.to))] : null;
        head.textContent = n ? G.looks[gNode].title + " · " + show.length : l && G.looks[l.s] && G.looks[l.t] ? G.looks[l.s].title + " → " + G.looks[l.t].title + " · " + show.length : lone ? G.looks[lone.id].title + " · not drawn" : "";
        var f = n && gField(n.c);
        if (f && f.ref && !f.part) {   /* the node is an object: its card, as from a cell */
          var b = document.createElement("button"); b.type = "button"; b.className = "lc-dg-refopen"; b.textContent = "☷";
          b.title = G.looks[gNode].title + " — its card, under the grid"; b.setAttribute("aria-label", b.title);
          b.addEventListener("click", function (e) {
            e.stopPropagation();
            var pr = el.closest(".lc-dg-pair");
            window.lcRefCard(pr && !pr.classList.contains("lc-behind") ? pr : el, { chan: lcId, cls: bindId, col: n.c, refCls: f.ref, id: n.v });
          });
          head.appendChild(document.createTextNode(" ")); head.appendChild(b);
        }
      }
      function graphWire(trs) {
        gBox._lcPick = function (node, link) {
          var l = link && G.links.filter(function (x) { return x.id === link; })[0], n = node && G.nodes[node];
          gNode = n && gNode !== node ? node : null;   /* the same node again: back to the arrow */
          var rows = gNode ? n.rows : l ? l.rows : null, sel = bodyEl.querySelector(".lc-dg-gitem.lc-dg-selected");
          if (rows && !(sel && rows.indexOf(parseInt(sel.getAttribute("data-row"), 10)) >= 0)) trs[rows[0]].click(); else graphSync();
        };
        trs.forEach(function (x) { x.addEventListener("click", function () { graphSync(); }); });
      }
      /* ▥ THE COLUMNS: one per value of byF, in the class's order, wearing its dress
         and its count; each row a card — the grid's columns, the first as its title;
         ‹ › move it one column (a state through its transition, an enum by value) */
      function moves(row, on) {
        on = on || byF;
        /* every column this row can go to, and how: {value: [{verb|set, ok, hint}]} */
        var rm = (row._kind && (window.lcModels || {})[row._kind]) || model, out = {};
        var cur = row[on] == null ? "" : String(row[on]);
        if (model.fields[on].ref) return out;   /* a rating never changes company by a drop */
        if (model.fields[on].state) {
          window.lcTransOrder(rm).forEach(function (n) {
            var t = rm.transitions[n];
            if (!t.post || String(t.post) === cur) return;
            if (t.pre.length && t.pre.indexOf(cur) < 0) return;
            var g = row._off && row._off[n];
            (out[String(t.post)] = out[String(t.post)] || []).push({ verb: n, ok: !g,
              hint: g ? "needs [" + (window.lcGuardSaid ? window.lcGuardSaid(row._kind || bindId, g) : g) + "]" : "" });
          });
        } else {
          var ro = model.fields[on].ro || window.lcNotMine(model, row) || editSaid === "false";
          (on === byF ? colVals : rowVals).forEach(function (v) { if (v !== cur && !ro) out[v] = [{ set: v, ok: true, hint: "" }]; });
        }
        return out;
      }
      function colLook(v, on) {
        var f = model.fields[on || byF];
        if (v === "") return { label: "—", style: "" };
        if (f.ref) {
          var o = ((window.lcDatasets || {})[f.ref] || []).filter(function (r) { return String(r.obj) === v; })[0];
          /* a head says the object's name when it has one ("Closed", not "K1"), else what a cell says */
          var n = o && (o.name || o[window.lcRefLabel(f.ref)]);
          return { label: n != null && n !== "" ? String(n) : v, style: "", plain: true };
        }
        if (f.state) return window.lcStateLook(model, v);
        return f.dress ? window.lcEnumLook(f, v) : { label: v, style: "" };
      }
      function cardButtons(row, idx) {
        if (!cardVerbs.length) return "";
        var rm = (row._kind && (window.lcModels || {})[row._kind]) || model;
        var cur = rm.state ? (row[rm.state] == null ? "" : String(row[rm.state])) : "";
        var out = cardVerbs.map(function (cv) {
          var t = rm.transitions && rm.transitions[cv.n];
          if (!t || (t.pre.length && t.pre.indexOf(cur) < 0) || (t.post && String(t.post) === cur)) return "";
          var g = row._off && row._off[cv.n], label = cv.label || (window.lcPrettifyKey ? window.lcPrettifyKey(cv.n) : cv.n);
          var hint = g ? label + " needs [" + (window.lcGuardSaid ? window.lcGuardSaid(row._kind || bindId, g) : g) + "]" : label;
          return "<button type='button' class='lc-dg-cverb" + (g ? " lc-dg-off" : "") + "' data-row='" + idx + "' data-verb='" + esc(cv.n) + "'"
            + " title='" + esc(hint) + "'" + (g ? " aria-disabled='true'" : "") + ">" + esc(label) + "</button>";
        }).join("");
        return out ? "<div class='lc-dg-card-verbs'>" + out + "</div>" : "";
      }
      function cardFold(row) {
        if (!foldCols.length) return "";
        var lines = foldCols.map(function (c) {
          var v = row[c] == null ? "" : String(row[c]);
          if (!v) return "";
          var name = esc(window.lcPrettifyKey ? window.lcPrettifyKey(c) : c);
          /* a web address, a page of this site (/path) or a mail (mailto:)
             is a link (Michel, 2026-12-22, the course catalog: a card's fold
             plays a page of its course, or asks for a pilot). A mail shows its
             subject, never an address; a page opens here, counted as a link. */
          var t = v.trim(), val;
          if (/^https?:\/\/\S+$/.test(t))
            val = "<a href='" + esc(t) + "' target='_blank' rel='noopener'>" + esc(t.replace(/^https?:\/\/(www\.)?/, "")) + " ↗</a>";
          else if (/^\/[^\/\s]\S*$/.test(t))
            val = "<a href='" + esc(t) + "'>▶ " + esc(t.split("#")[0]) + "</a>";
          else if (/^mailto:\S*$/.test(t)) {
            var subj = ""; try { subj = decodeURIComponent((/[?&]subject=([^&]*)/.exec(t) || [])[1] || ""); } catch (e) {}
            val = "<a href='" + esc(t) + "'>✉️ " + esc(subj || "write") + "</a>";
          } else val = esc(v);
          return "<div class='lc-dg-card-line'>" + (bareLines ? "" : "<span>" + name + "</span> ") + val + "</div>";
        }).join("");
        return lines ? "<details class='lc-dg-card-fold'><summary>details</summary>" + lines + "</details>" : "";
      }
      function matrixHtml() {
        var shown = cols.filter(function (c) { return c !== byF && c !== rowF; }), marks = shown.length === 1;
        var at = {}, cn = {}, rn = {};
        sorted.forEach(function (r, i) {
          var c = r[byF] == null ? "" : String(r[byF]), w = r[rowF] == null ? "" : String(r[rowF]), k = JSON.stringify([w, c]);
          (at[k] = at[k] || []).push(i); cn[c] = (cn[c] || 0) + 1; rn[w] = (rn[w] || 0) + 1;
        });
        var head = function (v, on, n, scope) {
          var lk = colLook(v, on);
          return "<th scope='" + scope + "' data-val='" + esc(v) + "'>" + (lk.plain ? esc(lk.label) : "<span class='lc-dg-chip' style='" + (lk.style || "") + "'>" + esc(lk.label) + "</span>")
            + (marks ? "" : "<b class='lc-dg-col-n'>" + (n || 0) + "</b>") + "</th>";
        };
        var mark = function (i, w, c) {
          var row = sorted[i], f = model.fields[shown[0]], v = row[shown[0]], blank = v == null || v === "";
          var lk = blank ? { label: "·", style: "" } : f && f.state ? window.lcStateLook(model, v) : f && f.dress ? window.lcEnumLook(f, v) : { label: fText(row, shown[0]), style: "" };
          var say = colLook(w, rowF).label + ", " + colLook(c).label + ": " + (blank ? "not said" : lk.label);
          return "<span class='lc-dg-card lc-dg-mark' data-row='" + i + "' data-key='" + esc(row.obj != null ? "o:" + row.obj : "i:" + i) + "' tabindex='0' role='button'"
            + (model.fields[byF].ref && model.fields[rowF].ref ? "" : " draggable='true'")
            + " style='" + (lk.style || "") + "' title='" + esc(say) + "' aria-label='" + esc(say) + "'>" + esc(lk.label) + "</span>";
        };
        var tall = height || el._lcH;
        return findHtml() + "<div class='lc-dg-mxbox' style='" + (/^[\d.]+(em|rem|px|%)$/.test(colWidth) ? "--lc-col-w:" + colWidth + ";" : "") + (tall ? "max-height:" + tall + "px" : "") + "'>"
          + "<table class='lc-dg-mx" + (marks ? " lc-dg-marks" : "") + "'><thead><tr><th scope='col'>"
          + esc([rowF, byF].map(function (c) { return window.lcPrettifyKey ? window.lcPrettifyKey(c) : c; }).join(" × ")) + "</th>"
          + colVals.map(function (c) { return head(c, byF, cn[c], "col"); }).join("") + "</tr></thead><tbody>"
          + rowVals.map(function (w) {
              return "<tr>" + head(w, rowF, rn[w], "row") + colVals.map(function (c) {
                var here = at[JSON.stringify([w, c])] || [];
                return "<td class='lc-dg-mcell" + (here.length ? "" : " lc-dg-mnone") + "' data-val='" + esc(c) + "' data-rval='" + esc(w) + "'>"
                  + here.map(function (i) { return marks ? mark(i, w, c) : cardOf(sorted[i], shown); }).join("") + "</td>";
              }).join("") + "</tr>";
            }).join("") + "</tbody></table></div>";
      }
      function boardHtml() {
        var shown = cols.filter(function (c) { return c !== byF; });
        var colH = height || el._lcH;
        return findHtml()
          + "<div class='lc-dg-cols" + (stackOn ? " lc-dg-stack" + (linesOn ? " lc-dg-lined" : "") : "") + "' role='list' style='"
            + (/^[\d.]+(em|rem|px|%)$/.test(colWidth) ? "--lc-col-w:" + colWidth + ";" : "")
            + (stackOn && colH ? "max-height:" + colH + "px;overflow-y:auto;" : "")
            + "'>" + colVals.map(function (v, nth) {
            var rows = sorted.filter(function (r) { return (r[byF] == null ? "" : String(r[byF])) === v; });
            var look = colLook(v);
            var none = !rows.length && !stackOn && sorted.length;   /* another column has the cards */
            return "<section class='lc-dg-col" + (none ? " lc-dg-col-empty' tabindex='0" : "") + "' data-val='" + esc(v) + "' role='listitem' aria-label='" + esc(look.label + ", " + rows.length) + "'" + (stackOn ? " style='--lc-in-l:" + insets(nth, colVals.length)[0] + ";--lc-in-r:" + insets(nth, colVals.length)[1] + "'" : "") + ">"
              + "<header class='lc-dg-col-head'><span class='lc-dg-chip' style='" + (look.style || "") + "'>" + esc(look.label) + "</span><b class='lc-dg-col-n'>" + rows.length + "</b></header>"
              + "<div class='lc-dg-col-body'" + (colH && !stackOn ? " style='max-height:" + colH + "px'" : "") + ">" + (stackOn && linesOn ? "<div class='lc-dg-lane' style='--lc-per:" + Math.max(1, Math.ceil(rows.length / linesOn)) + "'>" : "") + rows.map(function (r) { return cardOf(r, shown); }).join("") + (stackOn && linesOn ? "</div>" : "") + "</div></section>";
          }).join("") + "</div>";
      }
      function cardOf(row, shown) {
          var idx = sorted.indexOf(row), key = row.obj != null ? "o:" + row.obj : "i:" + idx;
          var mv = moves(row), cur = row[byF] == null ? "" : String(row[byF]), ci = colVals.indexOf(cur);
          var arrow = function (d) {
            var v = colVals[ci + d], m = v != null ? mv[v] : null, look = v != null ? colLook(v) : null;
            if (!m) return "<span class='lc-dg-cmove lc-dg-cmove-none' aria-hidden='true'></span>";
            var ok = m.some(function (x) { return x.ok; });
            var tip = (m[0].verb ? (window.lcPrettifyKey ? window.lcPrettifyKey(m[0].verb) : m[0].verb) + " → " : "→ ") + look.label + (ok ? "" : " — " + m[0].hint);
            return "<button type='button' class='lc-dg-cmove" + (ok ? "" : " lc-dg-off") + "' data-row='" + idx + "' data-to='" + esc(v) + "'"
              + " title='" + esc(tip) + "' aria-label='" + esc(tip) + "'>" + (stackOn && !rowF ? (d < 0 ? "↑" : "↓") : (d < 0 ? "‹" : "›")) + "</button>";
          };
          /* a state or a dressed enum is a chip, in one row under the title, as on the
             column's head (Michel, 2026-12-09, "chips: go"); the rest are lines */
          var chips = [];
          var vals = shown.map(function (c, i) {
            var f = model.fields[c], v = row[c], t = fText(row, c);
            if (i && f && (f.state || f.dress && Object.keys(f.dress).length) && v != null && v !== "") {
              var lk = f.state ? window.lcStateLook(model, v) : window.lcEnumLook(f, v);
              chips.push("<span class='lc-dg-chip' data-col='" + esc(c) + "' style='" + (lk.style || "") + "' title='"
                + esc(window.lcPrettifyKey ? window.lcPrettifyKey(c) : c) + "'>" + esc(lk.label) + "</span>");
              return [c, ""];
            }
            if (f && f.state) t = window.lcStateLook(model, v).label;
            else if (f && f.dress && v != null && v !== "") t = window.lcEnumLook(f, v).label;
            else if (f && f.t === "datetime") t = window.lcTimeShort(v);
            return [c, t];
          });
          var head = vals.length ? vals[0][1] : String(row.obj || "");
          return "<div class='lc-dg-card' data-row='" + idx + "' data-key='" + esc(key) + "' draggable='true' tabindex='0'>"
            + "<div class='lc-dg-card-top'><b>" + esc(head || "—") + "</b>"
            + "<span class='lc-dg-cmenu' data-row='" + idx + "' title='what this one can do' aria-label='what this one can do' role='button' tabindex='0'>⋯</span></div>"
            + vals.slice(1).filter(function (x) { return x[1] !== ""; }).map(function (x) {
                return "<div class='lc-dg-card-line'>" + (bareLines ? "" : "<span>" + esc(window.lcPrettifyKey ? window.lcPrettifyKey(x[0]) : x[0]) + "</span> ") + esc(x[1]) + "</div>";
              }).join("")
            + cardFold(row) + cardButtons(row, idx)
            /* the chips sit on the last line, between ‹ and › (Michel, 2026-12-09) */
            + "<div class='lc-dg-card-moves'>" + arrow(-1) + "<div class='lc-dg-card-chips'>" + chips.join("") + "</div>" + arrow(1) + "</div></div>";
        }
      function findHtml() {
        /* only a field the cards show gets toggles: an author's default on a field kept
           out of the columns stays fixed — a visitor cannot reopen what no chip names */
        var chipCols = cols.filter(function (c, i, a) {
          var f = model.fields[c]; return a.indexOf(c) === i && c !== byF && c !== rowF && f && !f.hidden && (f.state || f.enum && f.enum.length && f.dress && Object.keys(f.dress).length);
        });
        var toggles = chipCols.map(function (c) {
          var f = model.fields[c], all = f.state ? (model.states || []) : f.enum;
          return "<span class='lc-dg-ctogs' data-ccol='" + esc(c) + "'>" + all.map(function (v) {
            var lk = f.state ? window.lcStateLook(model, v) : window.lcEnumLook(f, v), off = chipOff && chipOff[c] && chipOff[c][String(v)];
            return "<button type='button' class='lc-dg-chip lc-dg-ctog" + (off ? " lc-dg-ctog-off" : "") + "' data-ccol='" + esc(c) + "' data-cval='" + esc(String(v)) + "'"
              + " aria-pressed='" + (off ? "false" : "true") + "' title='" + esc((off ? "show " : "hide ") + lk.label) + "' style='" + (lk.style || "") + "'>" + esc(lk.label) + "</button>";
          }).join("") + "</span>";
        }).join("");
        return (fOn ? "<div class='lc-dg-cfind'><input class='lc-dg-finput' type='search' data-fcol='*' value='" + esc(fVals["*"] || "") + "' placeholder='filter the cards' aria-label='filter the cards'>"
            + (toggles ? "<div class='lc-dg-ctogrow'>" + toggles + "</div>" : "") + "</div>" : "");
      }

      /* a list kept in a database: 💾 Save sends what changed, ↻ reads it again */
      var dbSrc = model ? model.src : bindId;
      /* A CLASS OVER A LEARNER'S FILE (Michel, 2026-11-15, Module 09: the
         backlog as a class, its card picking from the class's lists): the
         class's list is a .dataset save="…", read from the learner's bench —
         and the grid offered ＋ and ⋯ but no 💾, so a pick never reached the
         file. The same 💾 the plain grid wears, writing the objects' rows
         (their fields, not the engine's marks) back to that file. */
      var fileEl = !(window.lcRemote && window.lcRemote[dbSrc] && window.lcRemote[dbSrc].db) && model && model.src
        ? document.getElementById(model.src) : null;
      var filePath = fileEl && window.lcBench ? (fileEl.getAttribute("save") || "") : "";
      var fileRows = function () { return window.lcFileRowsOf((model && model.src) || bindId); };
      /* 💾 TURNS AMBER WHILE THE LIST HOLDS UNSAVED CHANGES, and the page asks before
         it is left (Holberton's Include, 2026-12-02, lost with the tab) — changed
         since the reader first acted (lcSaveMark), or since the last save */
      var fileDirty = false;
      if (filePath) {
        fileDirty = fileEl._lcSavedSig != null && JSON.stringify(fileRows()) !== fileEl._lcSavedSig;
        fileEl._lcDirty = fileDirty;
        /* AUTOSAVE (Michel, 2026-12-06: "not clear if the result should be autosaved … I would
           prefer autosave"): a list with save= and autosave="true" keeps itself, 2.5 s after the
           last change — for a reader whose key may write there (the author on the lab's HQ pages) */
        if (fileDirty && fileEl.getAttribute("autosave") === "true") {
          var canWrite = false;
          try { var tw = window.lcBench.target(fileEl, filePath); canWrite = !!(tw && tw.repo && tw.pat && !tw.frozen && !tw.readonly); } catch (e) {}
          if (canWrite) {
            clearTimeout(fileEl._lcAutoT);
            fileEl._lcAutoT = setTimeout(function () { if (fileEl._lcDirty && fileEl._lcSaveNow) fileEl._lcSaveNow(true); }, 2500);
          }
        }
        if (!window._lcUnsavedArmed) {
          window._lcUnsavedArmed = true;
          window.addEventListener("beforeunload", function (ev) {
            var any = Array.prototype.some.call(document.querySelectorAll("[save]"), function (x) { return x._lcDirty; });
            if (any) { ev.preventDefault(); ev.returnValue = ""; return ""; }
          });
        }
      }
      var dbR = window.lcRemote && window.lcRemote[dbSrc] && window.lcRemote[dbSrc].db ? window.lcRemote[dbSrc] : null;
      var dbCh = dbR && window.lcDatasetChanges ? window.lcDatasetChanges(dbSrc) : null;
      /* 🧹 lives in the structure panel now (Michel, 2026-10-18) */
      var tidyN = dbR && dbR.unl ? ST.tidyCount(dbSrc) : 0;
      var st = dbR ? (dbR.state || (dbCh && dbCh.n ? "dirty" : "ok")) : "";
      /* the code changed the table's structure: saving waits for 🔄 */
      var sPlan = dbR && dbR.unl ? ST.plan(dbSrc) : [], frozen = sPlan.length > 0;
      var stTip = { ok: "saved", dirty: (dbCh && dbCh.n) + (frozen ? " change(s) waiting: the structure changed — 🔄 applies it, then they save" : " change(s) to save — saving by itself, or tap"), saving: "saving…",
                    error: "not saved — " + (dbR && dbR.saveErr || "") + " — tap to try again" }[st] || "";
      /* columns the class has and the table not yet: ↻ adds them (author) */
      var pending = [];
      if (dbR && dbR.unl && dbR.unl.tcols && lsGet(dbR.unl.akey)) {
        pending = (unlCols(dbSrc) || []).map(function (c) { return c.n; }).filter(function (n) { return !dbR.unl.tcols[n]; });
      }
      var rfTip = pending.length ? "↻ adds the column" + (pending.length > 1 ? "s " : " ") + pending.join(", ") + " to the table, then reads it" : "read the database again";
      /* the corner, right to left (Michel, 2026-10-17): ＋, the save state
         (always there), ↻ (on hover) — so nothing leaves a hole */
      var liveL = dbR && dbR.unl && window.lcLiveOf ? window.lcLiveOf(dbSrc) : (!dbR && liveSrc ? window.lcLiveOf(liveSrc) : null);
      var liveMark = liveL ? "<span class='lc-dg-cbtn lc-dg-live " + (liveL.on ? "lc-dg-live-on" : "lc-dg-live-off") + "' title='"
        + (liveL.on ? "live — the others&#39; changes arrive by themselves" : "live, but the line is down — the others&#39; changes are not arriving") + "' aria-label='live'>●</span>" : "";
      var corner = liveMark + (dbR && !frozen && tidyN ? "<button class='lc-dg-cbtn lc-dg-tidy' type='button' title='" + esc(tidyN + " leftover(s) to tidy — tap to review") + "' aria-label='review the leftovers'>🧹<b>" + tidyN + "</b></button>" : "")
        + (dbR && frozen ? "<button class='lc-dg-cbtn lc-dg-refresh lc-dg-struct' type='button' title='" + esc("the code changed the table: " + sPlan.length + " step(s) — tap to review and apply") + "' aria-label='review the structure changes'>🔄<b>" + sPlan.length + "</b></button>"
           : dbR ? "<button class='lc-dg-cbtn lc-dg-refresh" + (pending.length ? " lc-dg-pending" : "") + "' type='button' title='" + esc(rfTip) + "' aria-label='" + esc(rfTip) + "'>↻</button>" : "")
        + (dbR ? ""
            + "<button class='lc-dg-cbtn lc-dg-save lc-dg-st-" + st + "' type='button'"
            + (st === "dirty" || st === "error" ? "" : " disabled") + " title='" + esc(stTip) + "' aria-label='" + esc(stTip) + "'>"
            + "<span>" + { ok: "✓", dirty: "●", saving: "⟳", error: "⚠" }[st] + "</span></button>" : "")
        + (!dbR && liveSrc ? "<button class='lc-dg-cbtn lc-dg-refresh lc-dg-livereload' type='button' title='read the table it is worked out from again' aria-label='read the table again'>↻</button>" : "")
        + (!dbR && !liveSrc && roRemote ? "<button class='lc-dg-cbtn lc-dg-refresh lc-dg-roreload' type='button' title='read it again — the list lives elsewhere' aria-label='read the list again'>↻</button>" : "")
        + (filePath ? "<button class='lc-dg-cbtn lc-dg-filesave" + (fileDirty ? " lc-dg-pending" : "") + "' type='button'" + (fileDirty || fileEl._lcSaving ? "" : " disabled")
           + " title='" + esc((fileDirty ? "changes not saved yet — keep these rows (" : "nothing new to save (") + filePath + ")") + "' aria-label='💾 save'>💾</button>" : "")
        /* editable="false" is a reading grid: no ＋ either (Michel, 2026-12-22:
           a visitor of the course catalog could add a course to the board) */
        + (model && !window.lcDerivedClass(model) && editSaid !== "false" ? "<button class='lc-dg-cbtn lc-dg-new' type='button' title='a new " + esc(bindId) + "' aria-label='a new " + esc(bindId) + "'>＋</button>" : "");
      /* ☷ THE CARD ON DEMAND (Michel, 2026-12-06: "I would start with a simple card
         (master/detail) under the grid"): a class grid with an id shows or hides,
         under itself, the card that follows its picked row — the page's own card
         (form.md, master=), nothing written in the page. A grid a card already
         follows needs none. */
      var viewNow = graphOn ? "graph" : chartOn ? "chart" : mapOn ? "map" : calOn ? "calendar" : formOn ? "form" : colsOn ? (rowF ? "crossref" : "columns") : "rows";
      var playCols = playSaid.on ? dayCols().filter(function (c) { var a = {}, n = 0; data.forEach(function (r) { var v = dayOf(r, c); if (v && !a[v]) { a[v] = 1; n++; } }); return n > 1; }) : [];
      /* ▶ WHENEVER POSSIBLE: by a date, or through the rows one by one — play="rows", or the reader's pick
         in the views; a form and a map with no date to follow go row by row by themselves */
      var canWalk = playSaid.on && slice.length > 1 && !(urlCol && !listed);
      var playWay = playMine || playSaid.col || (playCols.length ? "" : formOn || mapOn ? "rows" : ""), playWay = overAttr && mapOn && !playMine && !playSaid.col ? "rows" : playWay, playWalk = canWalk && playWay === "rows";
      var playCol = playWalk ? "" : [playMine, playSaid.col].concat(playCols).filter(function (c) { return c && playCols.indexOf(c) >= 0; })[0] || "";
      var playLoose = playCol ? slice.filter(function (r) { return !dayOf(r, playCol); }).length : 0;
      if (playing && playing.walk !== playWalk || !playCol && !playWalk) playStop();
      el._lcViews = { C: C, D: D, shows: calShows(), M: M, mapBy: placeBys, mayMap: function () { return mayView("map") && placeWords().length > 0; }, placesDue: placesDue, afresh: function () { placesKnown = true; placeBys.is = viewList.is = null; }, calBy: calBys(), chartBy: chartBys(), dates: dayCols().reduce(function (o, c) { o[c] = 1; return o; }, {}), playWay: playWalk ? "rows" : playCol,
        playWays: (playCols.length || formOn || mapOn || playSaid.col === "rows" ? [] : [["", "nothing"]]).concat(playSaid.on ? playCols.map(function (c) { return [c, "by " + (c.charAt(0) === "_" ? dateName(c) : gName(c)).toLowerCase()]; }) : [], canWalk ? [["rows", "row after row"]] : []), now: viewNow, list: viewList, byF: byF, rowF: rowF, byCands: byCands, dims: dims, G: graphOn ? G : null, model: model,
        pairs: gPairs, nums: gNums, said: function (t) { return gSaid(linkSum(t)); }, name: function (c) { return c.charAt(0) === "_" ? dateName(c) : gName(c); } };
      if (playCol || playWalk) corner = "<button class='lc-dg-cbtn lc-dg-playbtn' type='button'>▶</button>" + corner;
      if (viewList().length > 1) {
        var viewSay = "view: " + viewNow + (graphOn ? ", " + gName(G.from) + " → " + gName(G.to) : chartOn ? ", " + gSaid(C.L) + " by " + gName(C.by) : calOn ? ", by " + gName(D.by) : mapOn && M.to ? ", " + M.at.name + " → " + M.to.name : mapOn && M.at.col ? ", by " + M.at.name : colsOn ? ", by " + gName(byF) + (rowF ? " and " + gName(rowF) : "") : "") + " — tap to change";
        corner = "<button class='lc-dg-cbtn lc-dg-viewbtn" + (viewNow !== "rows" ? " lc-dg-view-on" : "") + "' type='button' aria-haspopup='dialog' title='" + esc(viewSay) + "' aria-label='" + esc(viewSay) + "'>" + VIEWS[viewNow][0] + "</button>" + corner;
      }
      var cardOn = !!(lcId && document.querySelector(".lc-dg-ondemand[data-for='" + lcId + "']"));
      var cardWritten = lcId && !cardOn && document.querySelector(".lc-form[data-bound='" + lcId + "']:not(.lc-dg-ondemand-card)");
      if (model && lcId && !cardWritten && !(formOn && !cardOn))
        corner = "<button class='lc-dg-cbtn lc-dg-cardbtn" + (cardOn ? " lc-dg-card-on" : "") + "' type='button' aria-pressed='" + cardOn + "'"
          + " title='" + (cardOn ? "hide the card" : "the picked row&#39;s card, " + ({ beside: "beside", behind: "behind" }[cardLayout()] || "under") + " the grid") + " — hold: below, beside or behind'"
          + " aria-label='" + (cardOn ? "hide the card" : "show the card") + "'>☷</button>" + corner;
      /* 🔎 where it helps: a list longer than ten rows (or a filter already on) */
      /* …and on cards that wear chips: 🔎 is where their toggles live */
      var chipsHere = colsOn && model && cols.some(function (c) { var f = model.fields[c]; return c !== byF && c !== rowF && f && (f.state || f.dress && Object.keys(f.dress).length); });
      if (fOn || data.length > 10 || chipsHere) corner = "<button class='lc-dg-cbtn lc-dg-findbtn" + (fOn ? " lc-dg-find-on" : "") + "' type='button' aria-pressed='" + fOn + "'"
        + " title='" + (fOn ? esc(fShown + " of " + data.length + " rows — tap to clear the filter") : "filter the rows") + "'"
        + " aria-label='" + (fOn ? "clear the filter" : "filter the rows") + "'>🔎" + (fOn ? "<b>" + fShown + "</b>" : "") + "</button>" + corner;
      if (reorderOk && colOrder) corner = "<button class='lc-dg-cbtn lc-dg-colreset' type='button' title='the columns in their first order' aria-label='the columns in their first order'>↺</button>" + corner;
      el.classList.toggle("lc-dg-cornered", !!corner);
      var dbBtns = "";
      /* an unlisted table: the name to paste, or — on the author's device —
         the name to share */
      var U = dbR && dbR.unl;
      if (U && !U.share) dbBtns = dbBtns.replace("lc-dg-save' type='button'", "lc-dg-save' type='button' disabled");
      var unlBar = "";
      if (U) {
        unlBar = "<div class='lc-dg-unl'>";
        /* compact (Michel, 2026-10-17: "too many keys still there!!!"): the
           author sees the name to share on one line; a new author key shows
           once and leaves when copied; a newcomer sees one field — the
           author's field takes its place, never sits beside it */
        if (U.hint && U.db)
          unlBar += "<span>✍️ put <code class='lc-dg-unl-show'>unlisted=\"" + esc(U.hint) + "\"</code> on the <b>" + esc(U.db) + "</b> database line</span>"
            + "<button class='lc-dg-btn lc-dg-unl-copy' type='button' data-copy='unlisted=\"" + esc(U.hint) + "\"'>📋 Copy</button>";
        else if (U.share && U.author && !U.fixed)
          unlBar += "<span>🔗 <code class='lc-dg-unl-show' title='the unlisted name — share it with the class'>" + esc(U.share) + "</code></span>"
            + "<button class='lc-dg-btn lc-dg-unl-copy' type='button' data-copy='" + esc(U.share) + "' title='copy the name, to share it with the class'>📋 Copy</button>";
        if (U.newKey)
          unlBar += "<span class='lc-dg-unl-key'>🔑 your author key, shown once — keep it: <code>" + esc(U.newKey) + "</code></span>"
            + "<button class='lc-dg-btn lc-dg-unl-copy lc-dg-unl-keycopy' type='button' data-copy='" + esc(U.newKey) + "'>📋 Copy</button>";
        var setupSt = U.setup || (((window._lcSetupSeen || {})[U.proj] || {}).setup) || "";
        if (setupSt && (U.author || lsGet(U.akey)))
          unlBar += "<span class='lc-dg-unl-setup'>🔧 " + (setupSt === "none" ? "no Lightcode setup in this project yet" : "this project's setup is older than the engine")
            + " — paste it in the project's SQL Editor, Run, then ↻</span>"
            + "<button class='lc-dg-btn lc-dg-unl-setupcopy' type='button' title='the setup SQL, to paste once in the SQL Editor'>📋 Copy the setup SQL</button>";
        if (U.need)
          unlBar += "<span class='lc-dg-unl-ask'><input class='lc-dg-unl-name' type='text' autocomplete='off' spellcheck='false' placeholder='🔗 the list&#39;s name' aria-label='the list&#39;s unlisted name'>"
            + "<button class='lc-dg-btn lc-dg-unl-ok' type='button'>OK</button></span>"
            + "<span class='lc-dg-unl-auth' hidden><input class='lc-dg-unl-akey' type='password' autocomplete='off' placeholder='🔑 author key — empty makes one' aria-label='author key'>"
            + "<button class='lc-dg-btn lc-dg-unl-claim' type='button'>OK</button></span>"
            + "<button class='lc-dg-unl-me' type='button'>✍️ I'm the author</button>";
        unlBar = unlBar === "<div class='lc-dg-unl'>" ? "" : unlBar + "</div>";   /* nothing to say, no bar */
      }
      if (srcErr) html += "<p class='lc-dg-say' role='status'>⚠️ " + esc(srcErr) + "</p>";
      else if (U && dbR.error) html += "<p class='lc-dg-say' role='status'>⚠️ " + esc(dbR.error) + "</p>";
      /* why ⚠ — said under the grid, not in a tooltip a finger never sees */
      else if (st === "error" && dbR.saveErr) html += "<p class='lc-dg-say' role='status'>⚠️ not saved: " + esc(dbR.saveErr) + "</p>";
      /* a row missing a required value: said under the grid as long as it waits */
      if (dbCh && dbCh.wait) html += "<p class='lc-dg-say lc-dg-wait-say' role='status'>⏳ " + dbCh.wait + " row" + (dbCh.wait === 1 ? " waits" : "s wait") +
        ", unsaved: " + esc(dbCh.waitCols.join(", ")) + " required</p>";
      if (liveL && !liveL.on && !srcErr && !(U && dbR.error)) html += "<p class='lc-dg-say lc-dg-live-say' role='status'>🔌 live, but the line is down — the others&#39; changes are not arriving; ↻ reads the table</p>";
      if (corner) html = "<div class='lc-dg-corner'>" + corner + "</div>" + html;
      html += unlBar;
      if (pages > 1) {
        html += "<div class='lc-dg-pages'>";
        if (page > 0)         html += "<button data-pg='" + (page - 1) + "'>←</button>";
        html += "<span>Page " + (page + 1) + " / " + pages + "</span>";
        if (page < pages - 1) html += "<button data-pg='" + (page + 1) + "'>→</button>";
        html += "</div>";
      }

      /* THE SCROLL SURVIVES A REPUBLISH. Picking a seat binds its card,
         the card republishes the class, and this table is rebuilt from
         the new rows: the selection was kept (below), the scroll was not —
         the box came back at the top and the picked row sat out of view
         (Michel, 2026-09-15, the desk's roster). Keep where the reader was. */
      var scrollBox = bodyEl.querySelector(".lc-dg-scroll");
      var keepTop = scrollBox ? scrollBox.scrollTop : 0;
      /* CARDS GLIDE (Michel, 2026-12-06: "maybe some animation during movements"): where
         each card stood before this paint, so a card that changed column slides there */
      var was = {};
      bodyEl.querySelectorAll(".lc-dg-card[data-key]").forEach(function (c) { was[c.getAttribute("data-key")] = c.getBoundingClientRect(); });
      bodyEl.innerHTML = html;
      if (graphOn) graphPaint();
      if (mapOn) mapPaint(); else if (mDraw) { mDraw.remove(); mDraw = mBox = null; }
      if (calOn) calPaint();
      if (formOn) formPaint(); else formGone();
      if (chartOn) chartPaint(); else if (chartWatch) { chartWatch.disconnect(); chartWatch = null; }
      playEnd = playPaint; el._lcSpots = spots; el._lcPlayTo = playTo;
      if (playCol || playWalk) {
        playPaint();   /* a repaint in the middle of a play stays at its moment */
        bodyEl.querySelector(".lc-dg-playbtn").addEventListener("click", function (e) {
          e.stopPropagation();
          if (playing) { playStop(); return; }
          var ts = playWalk ? [] : playTimes(), n = playWalk ? slice.length : ts.length; if (n < 2) return;
          bodyEl.style.minHeight = bodyEl.offsetHeight + "px";   /* the page under it never jumps */
          var secs = playSaid.secs || (playWalk ? n * (mapOn ? overAttr ? sorted.some(playNow) ? 14 : 10 : 4 : formOn ? 2.5 : 1.5) : Math.max(3, Math.min(10, n * 0.6)));
          var span = ts[ts.length - 1] - ts[0], timed = ts.some(function (t) { var d = new Date(t); return d.getHours() || d.getMinutes(); });
          playing = { walk: playWalk, n: n, ts: ts, k: 0, f: 0, secs: secs, paused: false, at: playWalk ? null : ts[0], first: true, unit: timed && span < 60 * 864e5 ? "time" : span > 330 * 864e5 ? "month" : "day" };
          el.setAttribute("data-play", "playing"); if (playWalk && mapOn && overAttr) immerse(); if (playWalk) el._lcPick(0); playPaint(); if (immersed) pBar.firstChild.focus(); playing.first = false;
          var step = function (t) {
            if (!playing || !el.isConnected) return;
            if (playing.t != null && !playing.paused) playing.f += (t - playing.t) * playSpeed / (playing.secs * 1000 * (window.lcChartPlayScale || 1));
            playing.t = t;
            var j = Math.floor(playing.f * playing.n + 1e-6);
            if (j >= playing.n && immersed) { playing.paused = playing.over = true; playing.f = (playing.n - .001) / playing.n; el.setAttribute("data-play", "played"); playEnd(); j = playing.k; }   /* the last stop stays until the reader leaves */
            if (j >= playing.n) { playStop(); el.setAttribute("data-play", "played"); return; }
            if (j !== playing.k) el._lcPlayTo(j);
            if (pair && !playing.paused) pair.at(playing.f * playing.n - playing.k, playing.k === playing.n - 1);
            playing.raf = requestAnimationFrame(step);
          };
          playing.raf = requestAnimationFrame(step);
        });
      }
      /* A SCROLLING BOX IS A TAB STOP (axe scrollable-region-focusable, WCAG 2.1.1; found
         2026-12-09 on the Spring 2027 teaser's progress strip): a light grid whose rows or
         columns overflow takes focus, names itself, and the arrow keys scroll it */
      (function armScroll() {
        var arm = function () {
          bodyEl.querySelectorAll(".lc-dg-scroll, .lc-dg-cols, .lc-dg-lined .lc-dg-col-body").forEach(function (sc) {
            var over = sc.scrollWidth > sc.clientWidth + 1 || sc.scrollHeight > sc.clientHeight + 1;
            if (over && !sc.hasAttribute("tabindex")) {
              sc.setAttribute("tabindex", "0");
              if (!sc.getAttribute("role")) sc.setAttribute("role", "region");
              if (!sc.getAttribute("aria-label")) sc.setAttribute("aria-label", ((bodyEl.closest && bodyEl.closest(".lc-datagrid") || bodyEl).querySelector(".lc-datagrid-name") || {}).textContent || "rows");
            } else if (!over && sc.getAttribute("tabindex") === "0" && sc.getAttribute("role") === "region") sc.removeAttribute("tabindex");
          });
        };
        if (window.requestAnimationFrame) requestAnimationFrame(arm); else arm();
      })();
      if (colsOn && Object.keys(was).length && !(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches)) {
        /* every card measured first, moved after: one by one, each move made the page lay
           itself out again (729 ratings in a matrix: 7 s of the CRM's opening, 2026-12-22) */
        Array.prototype.map.call(bodyEl.querySelectorAll(".lc-dg-card[data-key]"), function (c) {
          return [c, c.getBoundingClientRect()];
        }).forEach(function (m) {
          var c = m[0], n = m[1], w = was[c.getAttribute("data-key")];
          if (!w || !c.animate) return;
          var dx = w.left - n.left, dy = w.top - n.top;
          if (Math.abs(dx) < 2 && Math.abs(dy) < 2) return;
          c.animate([{ transform: "translate(" + dx + "px," + dy + "px)", boxShadow: "0 8px 20px rgba(15,23,42,.18)" },
                     { transform: "none", boxShadow: "0 1px 2px rgba(15,23,42,.08)" }],
                    { duration: 320, easing: "cubic-bezier(.2,.8,.2,1)" });
          if (Math.abs(dx) > 20) c.classList.add("lc-dg-card-landed");
        });
      }
      if (keepTop) { var nb = bodyEl.querySelector(".lc-dg-scroll"); if (nb) nb.scrollTop = keepTop; }
      var vg = bodyEl.querySelector(":scope > .lc-dg-vgrip");
      if (vg && window.lcDgVGrip) window.lcDgVGrip(el, vg, function () {
        /* the graph and the chart too (Michel, 2026-12-25: "add a resizer even when I have a chart"):
           they draw at a height they are given, so the grip hands them the new one */
        if (mapOn) return mDraw.dead ? null : { getBoundingClientRect: function () { return mBox.getBoundingClientRect(); },
          style: { set height(v) { el._lcH = parseInt(v, 10) || 0; mBox.style.height = (el._lcH || height || 340) + "px"; } } };
        if (graphOn || chartOn) {
          var drawn = bodyEl.querySelector(graphOn ? ".lc-dg-graph svg" : ".lc-dg-cview");
          if (!drawn) return null;
          return { getBoundingClientRect: function () { return drawn.getBoundingClientRect(); },
            style: { set height(v) {
              var h = parseInt(v, 10) || (graphOn ? height || 380 : height || 260);
              el._lcH = parseInt(v, 10) || 0;
              if (graphOn) { if (gDraw) gDraw.height(h); }
              else { chartPaint(); chartSync(); if (playing) playPaint(); }
            } } };
        }
        /* columns and a crossref too (Michel, 2026-12-24: "Column and crossref modes should also have the
           lower resize handle"): the crossref and stacked layers scroll as one box, side by side each column does */
        if (colsOn) {
          var one = bodyEl.querySelector(rowF ? ".lc-dg-mxbox" : ".lc-dg-stack");
          if (one) { one.style.overflowY = "auto"; return one; }
          var cs = [].slice.call(bodyEl.querySelectorAll(".lc-dg-col-body"));
          if (!cs.length) return null;
          return { getBoundingClientRect: function () { return cs.map(function (c) { return c.getBoundingClientRect(); }).sort(function (a, b) { return b.height - a.height; })[0]; },
            style: { set maxHeight(v) { cs.forEach(function (c) { c.style.maxHeight = v; }); } } };
        }
        var box = bodyEl.querySelector(":scope > .lc-dg-scroll"), tb = bodyEl.querySelector(":scope > .lc-dg-table");
        if (!box && tb) { box = document.createElement("div"); box.className = "lc-dg-scroll"; tb.parentNode.insertBefore(box, tb); box.appendChild(tb); }
        return box;
      }, listed ? "height" : "maxHeight", graphOn ? height || 380 : mapOn ? height || 340 : chartOn ? height || 260 : stackOn && colsOn && !rowF ? 0 : height);
      if (el._lcH && stackOn && colsOn && !rowF) { var lay = bodyEl.querySelector(".lc-dg-stack"); if (lay) { lay.style.overflowY = "auto"; lay.style.maxHeight = el._lcH + "px"; } }
      if (editable) {
        el.querySelectorAll("td.lc-dg-edit").forEach(function (td) {
          /* commit on blur and on Enter — never on every keystroke, or the
             chart would redraw under the finger mid-number */
          var commit = function () {
            var row = sorted[parseInt(td.getAttribute("data-row"), 10)];
            if (!row) return;
            var col = td.getAttribute("data-col");
            var was = row[col];
            var txt = (td.textContent || "").trim();
            /* a column that held numbers keeps holding numbers: a chart
               cannot plot "120 " and a blank must stay blank, not 0 */
            var val = txt;
            if (typeof was === "number" || (was === "" && txt !== "" && !isNaN(Number(txt))))
              val = txt === "" ? "" : Number(txt);
            if (val === was) return;
            row[col] = val;
            if (window.lcSetDataset)
              window.lcSetDataset(bindId, window.lcDatasets[bindId] || data);
          };
          td.addEventListener("blur", commit);
          td.addEventListener("keydown", function (e) {
            if (e.key === "Enter") { e.preventDefault(); td.blur(); }
          });
        });
      }
      if (model) {
        var py = function (code) { if (window.lcPySend) window.lcPySend(code); };
        var objOf = function (td) { var r = sorted[parseInt(td.getAttribute("data-row"), 10)]; return r ? String(r.obj) : ""; };
        /* a typed cell: the value goes through the object — type, enum and
           lock apply there, and a refused value says why under the grid */
        /* a tap SELECTS the row; a double click — or a second tap on the
           row already selected, which a phone can deliver — opens the cell,
           its text selected so typing replaces it; Enter or leaving commits,
           Escape gives up (Michel, 2026-10-16) */
        el.querySelectorAll("td.lc-dg-typed").forEach(function (td) {
          var was = "";
          var open = function () {
            if (td.isContentEditable) return;
            was = td._lcWas = td.textContent;
            var wr = sorted[parseInt(td.getAttribute("data-row"), 10)];
            td._lcRowIs = { obj: wr && wr.obj, sig: sigOf(wr), col: td.getAttribute("data-col") };
            td.setAttribute("contenteditable", "true");
            td.classList.add("lc-dg-typing");
            td.focus();
            try {
              var r = document.createRange(); r.selectNodeContents(td);
              var sl = window.getSelection(); sl.removeAllRanges(); sl.addRange(r);
            } catch (e) {}
          };
          var changing = false;
          var shut = function () {
            td.removeAttribute("contenteditable"); td.classList.remove("lc-dg-typing");
            /* the cell closes with nothing typed (Enter, Escape, a tap away): a
               row born with values (a stamped hour) still has its save to make,
               and the autosave only woke on a change (Michel, 2026-10-21:
               "given the default values, I do have data in that row, the row
               is not saved") — a change renders by itself */
            if (owed) setTimeout(function () { if (owed && lastData) render(lastData); }, 0);
            if (!changing && dbR) setTimeout(function () {
              var ch = window.lcDatasetChanges(dbSrc);
              if (ch && ch.n && !el.querySelector(".lc-dg-typing")) window.lcSetDataset(dbSrc, window.lcDatasets[dbSrc] || []);
            }, 0);
          };
          var commit = function () {
            if (!td.isContentEditable) return;
            var row = sorted[parseInt(td.getAttribute("data-row"), 10)];
            var col = td.getAttribute("data-col"), txt = (td.textContent || "").trim();
            /* rows read again while it was open: the same row among the new ones, by name, else by what it holds */
            if (row && owed && lastData && lastData.indexOf(row) < 0) {
              var held = sigOf(row);
              row = lastData.filter(function (r) { return row.obj != null && String(r.obj) === String(row.obj); })[0]
                || lastData.filter(function (r) { return sigOf(r) === held; })[0] || row;
            }
            changing = !!row && String(row[col] == null ? "" : row[col]) !== txt;
            shut();
            changing = false;
            if (!row) return;
            if (String(row[col] == null ? "" : row[col]) === txt) return;
            window.lcModelOp(bindId, { t: "set", obj: String(row.obj), col: col, val: txt },
              "_lc_set(" + JSON.stringify(bindId) + "," + JSON.stringify(String(row.obj)) + "," + JSON.stringify(col) + "," + JSON.stringify(txt) + ")");
          };
          td.addEventListener("click", function () {
            var tr = td.parentNode;
            if (tr && tr.classList.contains("lc-dg-selected")) open();
          });
          td.addEventListener("dblclick", open);
          td.addEventListener("blur", commit);
          td.addEventListener("keydown", function (e) {
            if (!td.isContentEditable) return;
            typeNew = null;   /* typing has begun: no repaint re-opens a fresh cell over it */
            if (e.key === "Enter") { e.preventDefault(); td.blur(); }
            else if (e.key === "Escape") { e.preventDefault(); td.textContent = was; shut(); }
          });
        });
        /* a click in a typed cell or a picklist still selects its row — the
           bound card follows the row being edited (a swallowed click left
           the first row selected, classroom 4's roster, 2026-10-16) */
        el.querySelectorAll(".lc-dg-refopen").forEach(function (b) {
          b.addEventListener("mousedown", function (e) { e.stopPropagation(); });
          b.addEventListener("dblclick", function (e) { e.stopPropagation(); });
          b.addEventListener("click", function (e) {
            e.stopPropagation();
            var row = sorted[parseInt(b.getAttribute("data-row"), 10)], col = b.getAttribute("data-col");
            if (!row) return;
            /* its row is the selection first, as a pick in it would be */
            var tr = b.closest("tr, .lc-dg-card"), key = row.obj != null ? "o:" + row.obj : "i:" + b.getAttribute("data-row");
            el.querySelectorAll(picks).forEach(function (x) { x.classList.remove("lc-dg-selected"); });
            if (tr) tr.classList.add("lc-dg-selected");
            if (key !== selKey && lcId && window.lcMasterDetail) { selKey = key; lastPubJson = JSON.stringify(row); window.lcMasterDetail.publish(lcId, row); }
            /* under the grid — under its card pair when below or beside, in its tab when behind */
            var pr = el.closest(".lc-dg-pair"), after = pr && !pr.classList.contains("lc-behind") ? pr : el;
            window.lcRefCard(after, { chan: lcId, cls: bindId, col: col, refCls: model.fields[col].ref, id: row[col] });
          });
        });
        el.querySelectorAll("td.lc-dg-refcell").forEach(function (cell) {
          cell.addEventListener("click", function (e) {
            e.stopPropagation();
            var open = document.querySelector(".lc-dg-refmenu");
            if (open && open._lcFor === cell) { open._lcClose(); return; }
            document.querySelectorAll(".lc-dg-menu").forEach(function (m) { if (m._lcClose) m._lcClose(); else m.remove(); });
            var row = sorted[parseInt(cell.getAttribute("data-row"), 10)];
            if (!row) return;
            var ref = cell.getAttribute("data-ref"), col = cell.getAttribute("data-col");
            var fp = model && model.fields[col] && model.fields[col].part;
            var rr = fp ? window.lcPartRefs(ref) : (window.lcDatasets || {})[ref] || [], lab = fp ? "title" : refLabel(ref);
            var nameOf = function (r) { return String(r[lab] != null && r[lab] !== "" ? r[lab] : r.obj); };
            /* the row a dog is picked for is the selection first (Michel,
               2026-10-18: "that row should be selected first before the
               picklist is open") — the form follows as the list closes */
            var tr = cell.parentNode, key = row.obj != null ? "o:" + row.obj : "i:" + cell.getAttribute("data-row");
            var pub = key !== selKey && lcId && window.lcMasterDetail ? row : null;
            el.querySelectorAll(picks).forEach(function (x) { x.classList.remove("lc-dg-selected"); });
            tr.classList.add("lc-dg-selected");
            selKey = key;
            /* only the choices that keep the class's rules (📏 Rule) — and the one held now */
            var rm = (row._kind && (window.lcModels || {})[row._kind]) || model;
            if (!fp) rr = rr.filter(function (r) { return String(r.obj) === String(row[col]) || window.lcRuleOk(rm, row, col, String(r.obj)); });
            window.lcPickMenu(cell, rr.map(function (r) { return { v: String(r.obj), label: nameOf(r), cur: String(r.obj) === String(row[col]) }; }),
              function (v) {
                window.lcModelOp(bindId, { t: "set", obj: String(row.obj), col: col, val: v },
                  "_lc_set(" + JSON.stringify(bindId) + "," + JSON.stringify(String(row.obj)) + "," + JSON.stringify(col) + "," + JSON.stringify(v) + ")");
              },
              function () { if (pub) window.lcMasterDetail.publish(lcId, pub); });
          });
        });
        el.querySelectorAll("select.lc-dg-pick").forEach(function (sel) {
          sel.addEventListener("change", function () {
            var row = sorted[parseInt(sel.getAttribute("data-row"), 10)];
            /* A PICK IN A ROW SELECTS ITS ROW (Michel, 2026-11-19, Module 09
               page 4: "if I change the effort of a feature in the grid -> the
               form is not refreshed") — as the reference menu does
               (2026-10-18); the repaint after the write tells the form */
            if (row) {
              var tr = sel.closest("tr");
              el.querySelectorAll(picks).forEach(function (x) { x.classList.remove("lc-dg-selected"); });
              if (tr) tr.classList.add("lc-dg-selected");
              var nk = row.obj != null ? "o:" + row.obj : "i:" + sel.getAttribute("data-row");
              if (nk !== selKey && lcId && window.lcMasterDetail) { selKey = nk; lastPubJson = JSON.stringify(row); window.lcMasterDetail.publish(lcId, row); }
              selKey = nk;
            }
            if (row) window.lcModelOp(bindId, { t: "set", obj: String(row.obj), col: sel.getAttribute("data-col"), val: sel.value },
              "_lc_set(" + JSON.stringify(bindId) + "," + JSON.stringify(String(row.obj)) + "," + JSON.stringify(sel.getAttribute("data-col")) + "," + JSON.stringify(sel.value) + ")");
          });
        });
        /* the ⌄: the row's verbs — a transition is live when the row's state
           is in its pre, grey otherwise (pressing a grey one says what it
           needs); plain verbs always; Delete last, born of Object */
        var closeMenu = function () {
          document.querySelectorAll(".lc-dg-menu").forEach(function (m) {
            m.parentNode.removeChild(m);
            if (m._lcPub && lcId && window.lcMasterDetail) window.lcMasterDetail.publish(lcId, m._lcPub);
          });
        };
        var verbsMenu = function (td, e) {
          {
            e.stopPropagation();
            var open = document.querySelector(".lc-dg-menu");
            closeMenu();
            if (open && open._lcFor === td) return;
            var row = sorted[parseInt(td.getAttribute("data-row"), 10)];
            if (!row) return;
            /* the row is marked as selected too (no publish: a follower's
               republish would repaint the table and take the menu with it) */
            var tr = (td.closest && td.closest(".lc-dg-card")) || td.parentNode;   /* a card's ⋯ marks its card */
            var key = row.obj != null ? "o:" + row.obj : "i:" + parseInt(td.getAttribute("data-row"), 10);
            /* A TAP IN THE GUTTER SELECTS FIRST (Michel, 2026-10-17) — and the
               form follows at once (2026-10-18: "the form remains on the old
               object"); the menu lives on the page, a repaint leaves it */
            var pub = key !== selKey && lcId && window.lcMasterDetail ? row : null;
            if (pub) { selKey = key; window.lcMasterDetail.publish(lcId, pub); pub = null; }
            el.querySelectorAll(picks).forEach(function (x) { x.classList.remove("lc-dg-selected"); });
            tr.classList.add("lc-dg-selected");
            selKey = key;
            /* a subclass's row wears its own verbs */
            var rm = (row._kind && (window.lcModels || {})[row._kind]) || model;
            var cur = String(row[rm.state] == null ? "" : row[rm.state]);
            var items = [];
            window.lcTransOrder(rm).forEach(function (n) {
              var tr = rm.transitions[n], ok = !tr.pre.length || tr.pre.indexOf(cur) >= 0;
              var sl = function (x) { return window.lcStateLook(rm, x).label; };
              var g = row._off && row._off[n];   /* its guard fails for this reader (form.md) */
              items.push({ n: n, ok: ok && !g, hint: !ok ? ("needs " + tr.pre.map(sl).join(" / ")) : g ? ("needs [" + (window.lcGuardSaid ? window.lcGuardSaid(row._kind || bindId, g) : g) + "]") : ("→ " + sl(tr.post || cur)) });
            });
            rm.verbs.forEach(function (n) { items.push({ n: n, ok: true, hint: "" }); });
            /* another's row (write="own"): 🗑 said, greyed — theirs to remove */
            var theirs = window.lcNotMine(rm, row);
            /* a class that declares its own delete — @transition("open",
               guard=…) — says when itself: its verb above stands for 🗑 */
            if (!(rm.transitions && rm.transitions["delete"]) && !window.lcDerivedClass(rm))
              items.push({ n: "delete", ok: !theirs, hint: theirs ? "not yours — " + theirs + "'s row" : "", label: "🗑 Delete", danger: true });
            var menu = document.createElement("div");
            menu.className = "lc-dg-menu";
            menu._lcFor = td;
            menu._lcPub = pub;
            menu.innerHTML = items.map(function (it) {
              var dd = !it.label && window.lcDocOf ? window.lcDocOf(row._kind || bindId, it.n) : null;
              var label = it.label || ((dd && dd.icon ? dd.icon + " " : "") + (window.lcPrettifyKey ? window.lcPrettifyKey(it.n) : it.n));
              return "<button type='button' class='lc-dg-verb" + (it.ok ? "" : " lc-dg-off") + (it.danger ? " lc-dg-danger" : "")
                + "' data-verb='" + it.n + "' data-ok='" + (it.ok ? 1 : 0) + "' data-hint='" + esc(it.hint) + "' title='" + esc((dd && dd.text) || it.hint) + "'>"
                + "<span>" + esc(label) + "</span>" + (it.hint ? "<small>" + esc(it.hint) + "</small>" : "") + "</button>";
            }).join("");
            /* on the body, fixed: a scrolling grid clipped the last row's
               menu under its frame (Michel, 2026-10-16) */
            var r = td.getBoundingClientRect();
            menu.style.left = (Math.max(4, Math.min(r.left, window.innerWidth - 200)) + window.scrollX) + "px";
            menu.style.top = (r.bottom + window.scrollY) + "px";
            document.body.appendChild(menu);
            var box = el.querySelector(".lc-dg-scroll");
            if (box) box.addEventListener("scroll", closeMenu, { once: true, passive: true });
            menu.querySelectorAll("button[data-verb]").forEach(function (b) {
              b.addEventListener("click", function (ev) {
                ev.stopPropagation();
                var verb = b.getAttribute("data-verb");
                if (b.getAttribute("data-ok") !== "1") { closeMenu(); window.lcGridSay(bindId, "⛔ " + verb + " " + (b.getAttribute("data-hint") || b.getAttribute("title"))); return; }   /* what it needs, never its docstring */
                if (verb === "delete") {
                  /* the row as the reader sees it (Michel, 2026-10-17: "Delete
                     dog_1?" — an internal name, and not even the walk's own):
                     the class's icon and name, then its first values, a
                     reference by its name */
                  var kind = row._kind || bindId, kdoc = window.lcDocOf ? window.lcDocOf(kind) : null;
                  var seen = cols.filter(function (c) { return c !== model.state; }).map(function (c) {
                    var f = model.fields[c], v = row[c];
                    if (f && f.ref && v != null && v !== "") {
                      var rr = ((window.lcDatasets || {})[f.ref] || []).filter(function (x) { return String(x.obj) === String(v); })[0];
                      var lab = refLabel(f.ref);
                      v = rr ? (rr[lab] != null && rr[lab] !== "" ? rr[lab] : "") : "";
                    }
                    return v == null ? "" : String(v);
                  }).filter(Boolean).slice(0, 3);
                  if (!window.confirm("Delete this " + (kdoc && kdoc.icon ? kdoc.icon + " " : "") + kind + (seen.length ? ": " + seen.join(" · ") : "") + "?")) return;
                }
                closeMenu();
                window.lcModelOp(bindId, { t: "verb", obj: String(row.obj), verb: verb },
                  "_lc_verb(" + JSON.stringify(bindId) + "," + JSON.stringify(String(row.obj)) + "," + JSON.stringify(verb) + ")");
              });
            });
            setTimeout(function () { document.addEventListener("click", closeMenu, { once: true }); }, 0);
          }
        };
        /* A CLASS WITH NO STATE STILL HAS VERBS (Michel, 2026-10-16) — and
           Delete always: a light ⋯ in the row's gutter opens them (2026-10-17) */
        el.querySelectorAll("td.lc-dg-gut").forEach(function (td) {
          td.addEventListener("click", function (e) { verbsMenu(td, e); });
        });
        /* ➕ New: the class itself, or — when the page declares subclasses —
           a pick of the class and each one; the new row gets selected
           (Michel, 2026-10-16) */
        var fsb = el.querySelector(".lc-dg-filesave");
        if (fsb && fileEl) fileEl._lcSaveNow = function (quiet) {
          if (fileEl._lcSaving) { fileEl._lcSaveAgain = true; return; }
          fileEl._lcSaving = true;
          var b = el.querySelector(".lc-dg-filesave");
          if (b) { b.disabled = true; b.classList.add("lc-dg-saving"); }
          var rows = fileRows(), text;
          try { text = /\.json$/i.test(filePath) ? JSON.stringify(rows, null, 2) + "\n" : window.jsyaml.dump(rows, { lineWidth: -1, noRefs: true }); }
          catch (e1) { fileEl._lcSaving = false; if (b) b.disabled = false; return; }
          /* ONE SAVE AT A TIME, page-wide (Michel, 2026-12-06: autosave's red toast — a sync
             changed three lists, three saves left at once, GitHub refuses simultaneous commits
             on one branch): each waits for the one before */
          var mine = (window._lcSaveChain || Promise.resolve()).catch(function () {}).then(function () {
            return window.lcBench.read(filePath, fileEl).catch(function () { return null; });
          }).then(function (cur) {
            var head = "";
            if (cur && cur.text && !/\.json$/i.test(filePath)) {
              var lines = String(cur.text).split("\n"), hl = [];
              for (var li = 0; li < lines.length && /^\s*#/.test(lines[li]); li++) hl.push(lines[li]);
              if (hl.length) head = hl.join("\n") + "\n";
            }
            return window.lcBench.write(filePath, head + text, "✍️ " + (lcId || bindId) + (quiet ? " (autosave)" : ""), cur ? cur.sha : (fileEl._lcBenchSha || null), fileEl);
          });
          window._lcSaveChain = mine;
          mine.then(function (sha) {
            fileEl._lcBenchSha = sha || fileEl._lcBenchSha;
            fileEl._lcSavedSig = JSON.stringify(rows);
            fileEl._lcDirty = JSON.stringify(fileRows()) !== fileEl._lcSavedSig;
            fileEl.setAttribute("data-lc-mine", "1");
            try { document.dispatchEvent(new CustomEvent("lc-saved", { detail: { id: lcId } })); } catch (e2) {}
            if (!quiet && window.lcxToast) window.lcxToast("Saved ✓ " + window.lcBench.resolve(filePath, fileEl), true);
            var b2 = el.querySelector(".lc-dg-filesave");
            if (b2 && !fileEl._lcDirty) { b2.classList.remove("lc-dg-pending"); b2.classList.add("lc-dg-saved"); b2.title = "saved ✓ " + filePath; }
          }).catch(function (e3) { if (window.lcxToast) window.lcxToast("Save failed: " + (e3.message || e3), false); })
            .then(function () {
              fileEl._lcSaving = false;
              var b3 = el.querySelector(".lc-dg-filesave");
              /* 💾 GREY WHILE NOTHING IS NEW (Michel, 2026-12-07) */
              if (b3) { b3.disabled = !fileEl._lcDirty; b3.classList.remove("lc-dg-saving"); }
              if (fileEl._lcSaveAgain) { fileEl._lcSaveAgain = false; fileEl._lcSaveNow(quiet); }
            });
        };
        if (fsb) fsb.addEventListener("click", function (e) {
          e.stopPropagation();
          if (fileEl._lcSaveNow) { fileEl._lcSaveNow(false); return; }
          /* the LIST's own rows — a class's view carries links by object name and its
             computed columns; the list keeps ids (Michel, 2026-12-05, "go save") */
          var rows = fileRows();
          var text;
          try { text = /\.json$/i.test(filePath) ? JSON.stringify(rows, null, 2) + "\n" : window.jsyaml.dump(rows, { lineWidth: -1, noRefs: true }); }
          catch (e1) { window.lcxToast && window.lcxToast("YAML writer not loaded yet — try again in a moment", false); return; }
          fsb.disabled = true;
          /* the file's own header comments stay on top, and its current version is
             what we write over (a save from another tab is never lost silently) */
          window.lcBench.read(filePath, fileEl).catch(function () { return null; }).then(function (cur) {
            var head = "";
            if (cur && cur.text && !/\.json$/i.test(filePath)) {
              var lines = String(cur.text).split("\n"), hl = [];
              for (var li = 0; li < lines.length && /^\s*#/.test(lines[li]); li++) hl.push(lines[li]);
              if (hl.length) head = hl.join("\n") + "\n";
            }
            return window.lcBench.write(filePath, head + text, "✍️ " + (lcId || bindId), cur ? cur.sha : (fileEl._lcBenchSha || null), fileEl);
          })
            .then(function (sha) {
              fileEl._lcBenchSha = sha || fileEl._lcBenchSha;
              fileEl._lcSavedSig = JSON.stringify(rows);
              fileEl.setAttribute("data-lc-mine", "1");
              try { document.dispatchEvent(new CustomEvent("lc-saved", { detail: { id: lcId } })); } catch (e2) {}
              window.lcxToast && window.lcxToast("Saved ✓ " + window.lcBench.resolve(filePath, fileEl), true);
              fsb.classList.remove("lc-dg-pending");
            })
            .catch(function (e3) { window.lcxToast && window.lcxToast("Save failed: " + (e3.message || e3), false); })
            .then(function () { fsb.disabled = JSON.stringify(fileRows()) === fileEl._lcSavedSig; });
        });
        var nb = el.querySelector(".lc-dg-new");
        var make = function (kind) {
          pendingNew = {};
          (window.lcDatasets[bindId] || []).forEach(function (r) { pendingNew[String(r.obj)] = 1; });
          /* ＋ WAITS ITS TURN (Michel, 2026-12-03, Canvas, Module 10 page 2: "a new
             row is created at the end, BUT the cursor gets on the first row"): a
             busy page runs ＋ late — the new row was looked for 4 s, then not at
             all. Now it is looked for until it comes (30 s at most) */
          var mark = pendingNew;
          setTimeout(function () { if (pendingNew === mark) pendingNew = null; }, 30000);
          /* under a master: the new object takes the picked master row in the
             field this grid filters on (filter="company=obj") */
          var under = filterKeys && filterKeys.local.indexOf(".") < 0 && masterRow && masterRow[filterKeys.master] != null ? [filterKeys.local, String(masterRow[filterKeys.master])] : null;
          window.lcModelOp(bindId, { t: "new", kind: kind && kind !== bindId ? kind : "", under: under },
            "_lc_new(" + JSON.stringify(bindId) + "," + (kind && kind !== bindId ? JSON.stringify(kind) : "None")
              + (under ? "," + JSON.stringify(under[0]) + "," + JSON.stringify(under[1]) : "") + ")");
        };
        if (nb) nb.addEventListener("click", function (e) {
          e.stopPropagation();
          var subs = model.subs || [];
          var open = document.querySelector(".lc-dg-menu");
          closeMenu();
          if (!subs.length) { make(bindId); return; }
          if (open && open._lcFor === nb) return;
          var menu = document.createElement("div");
          menu.className = "lc-dg-menu lc-dg-kinds";
          menu._lcFor = nb;
          menu.innerHTML = [bindId].concat(subs).map(function (k) {
            var kd = window.lcDocOf ? window.lcDocOf(k) : null;   /* each class wears its docstring's icon */
            return "<button type='button' class='lc-dg-verb' data-kind='" + esc(k) + "'><span>" + esc((kd && kd.icon ? kd.icon + " " : "") + k) + "</span></button>";
          }).join("");
          var r = nb.getBoundingClientRect();
          menu.style.left = (Math.max(4, Math.min(r.left, window.innerWidth - 200)) + window.scrollX) + "px";
          menu.style.top = (r.bottom + window.scrollY) + "px";
          document.body.appendChild(menu);
          menu.querySelectorAll("button[data-kind]").forEach(function (b) {
            b.addEventListener("click", function (ev) { ev.stopPropagation(); closeMenu(); make(b.getAttribute("data-kind")); });
          });
          setTimeout(function () { document.addEventListener("click", closeMenu, { once: true }); }, 0);
        });
      }
      /* COLUMNS RESIZE (Michel, 2026-10-16): drag the right edge of a header */
      var sv = el.querySelector(".lc-dg-save"), rf = el.querySelector(".lc-dg-refresh");
      /* ONE PRESS SAVES (Michel, 2026-10-17: "when I'm in a new line and
         click on save, it only gets the focus away"): the press itself left
         the open cell, its commit redrew the grid, and the click landed on
         a button that was gone. The save now starts on the press, before
         the focus moves; a keyboard's click still works, never twice. */
      var saveNow = function (typing) {
        if (!dbR || dbR.state === "saving") return;
        clearTimeout(dbR._auto);
        dbR.state = "saving"; dbR.saveErr = "";
        if (sv) { sv.disabled = true; sv.className = sv.className.replace(/lc-dg-st-\w+/, "lc-dg-st-saving"); sv.innerHTML = "<span>⟳</span>"; }
        if (window.lcDid && lcId) window.lcDid.mark(lcId, "save");   /* grid.saved — a proof reads it */
        /* a cell still open is committed first, and its value given a beat to
           reach the object — a click on 💾 right after typing saved the blank */
        if (typing) typing.blur();
        new Promise(function (res) { setTimeout(res, typing ? 400 : 0); }).then(function () {
          return window.lcDatasetSave(dbSrc);
        }).then(function () {
          dbR.state = "";                       /* the table is read again: the grid repaints ✓ */
        }).catch(function (err) {
          dbR.state = "error"; dbR.saveErr = err.message;
          window.lcSetDataset(dbSrc, window.lcDatasets[dbSrc] || []);
        });
      };
      var doSave = function (e) {
        e.stopPropagation();
        /* the click that ends a press already saving is that same press */
        if (e.type === "click" && sv._lcPressed) { sv._lcPressed = false; return; }
        if (e.type === "pointerdown") { e.preventDefault(); sv._lcPressed = true; }
        if (sv.disabled) return;
        var act = document.activeElement;
        saveNow(el.querySelector(".lc-dg-typing")
          || (act && act !== document.body && el.contains(act) && act.isContentEditable ? act : null));
      };
      /* AUTOSAVE (Michel, 2026-10-17: "autosave should work as soon as it
         looks reasonable"): a closed cell's change, a deletion, a new object
         once it holds a value — a beat after the grid settles, never while a
         cell is open; an empty new row waits for its first value */
      if (dbR && st === "dirty" && dbCh) {
        var act2 = document.activeElement;
        var open = el.querySelector(".lc-dg-typing") || (act2 && act2 !== document.body && el.contains(act2) && act2.isContentEditable);
        var blank = dbCh.ins.some(function (r) {
          return !Object.keys(r).some(function (k) {
            var f = model && model.fields[k];
            /* a default (0, False) is not a value typed: a new Sprint is blank until its first word */
            return !(f && f.state) && k !== "_kind" && k !== "_sub" && r[k] !== "" && r[k] != null && r[k] !== 0 && r[k] !== false;
          });
        });
        clearTimeout(dbR._auto);
        if (!open && !blank && !ST.frozen(dbSrc)) dbR._auto = setTimeout(function () {
          /* a cell opened since (the caret New puts in the first one) waits too */
          var a3 = document.activeElement;
          if (el.querySelector(".lc-dg-typing") || (a3 && a3 !== document.body && el.contains(a3) && a3.isContentEditable)) return;
          var c = window.lcDatasetChanges(dbSrc);
          if (c && c.n && dbR.state !== "saving") saveNow(null);
        }, 700);
      }
      if (sv) { sv.addEventListener("pointerdown", doSave); sv.addEventListener("click", doSave); }
      if (U) {
        var uOk = el.querySelector(".lc-dg-unl-ok"), uName = el.querySelector(".lc-dg-unl-name");
        var take = function () {
          var v = (uName.value || "").trim();
          if (!v) return;
          lsSet(U.skey, v); U.need = false;
          window.lcRemoteReload(dbSrc);
        };
        if (uOk) uOk.addEventListener("click", function (e) { e.stopPropagation(); take(); });
        if (uName) uName.addEventListener("keydown", function (e) { e.stopPropagation(); if (e.key === "Enter") take(); });
        var uMe = el.querySelector(".lc-dg-unl-me"), uAuth = el.querySelector(".lc-dg-unl-auth");
        var uAsk = el.querySelector(".lc-dg-unl-ask");
        if (uMe) uMe.addEventListener("click", function (e) {
          e.stopPropagation();
          var author = uAuth.hidden;
          uAuth.hidden = !author; uAsk.hidden = author;
          uMe.textContent = author ? "🔗 I have the list's name" : "✍️ I'm the author";
        });
        var uClaim = el.querySelector(".lc-dg-unl-claim"), uKey = el.querySelector(".lc-dg-unl-akey");
        if (uKey) uKey.addEventListener("keydown", function (e) { e.stopPropagation(); });
        if (uClaim) uClaim.addEventListener("click", function (e) {
          e.stopPropagation();
          var k = (uKey.value || "").trim(), made = !k;
          if (made) {
            var b = new Uint8Array(18); window.crypto.getRandomValues(b);
            k = "lca_" + Array.prototype.map.call(b, function (x) { return ("0" + x.toString(16)).slice(-2); }).join("");
          }
          U.rpc("lc_claim", { token: k }).then(function (ok) {
            if (!ok) throw new Error("this database already has an author — paste that author key");
            lsSet(U.akey, k);
            if (made) U.newKey = k;
            window.lcRemoteReload(dbSrc, { ensure: true });   /* the new author's class makes its table */
          }).catch(function (err) { if (window.lcGridSay) window.lcGridSay(bindId, "⚠️ " + err.message); });
        });
        el.querySelectorAll(".lc-dg-unl-setupcopy").forEach(function (b) {
          b.addEventListener("click", function (e) {
            e.stopPropagation();
            var url = "{{ '/assets/lc_setup.sql' | relative_url }}";
            b.textContent = "⏳";
            fetch(url, { cache: "no-store" }).then(function (r) { return r.ok ? r.text() : Promise.reject(new Error("HTTP " + r.status)); })
              .then(function (sql) {
                return (navigator.clipboard && navigator.clipboard.writeText ? navigator.clipboard.writeText(sql) : Promise.reject(new Error("no clipboard")))
                  .then(function () { b.textContent = "✓ Copied — paste it in the SQL Editor"; },
                        function () {
                          /* the clipboard refused (a frame, a phone): the script sits here, selected — ⌘C */
                          b.textContent = "select all, copy — paste it in the SQL Editor";
                          var ta = b.parentNode.querySelector("textarea.lc-dg-unl-sql");
                          if (!ta) { ta = document.createElement("textarea"); ta.className = "lc-dg-unl-sql"; ta.rows = 6; ta.setAttribute("aria-label", "the setup SQL"); b.parentNode.appendChild(ta); }
                          ta.value = sql; ta.focus(); ta.select();
                        });
              })
              .catch(function (err) { b.textContent = "⚠️ " + err.message; });
          });
        });
        el.querySelectorAll(".lc-dg-unl-copy").forEach(function (b) {
          b.addEventListener("click", function (e) {
            e.stopPropagation();
            var v = b.getAttribute("data-copy");
            var done = function () {
              b.textContent = "✓ Copied";
              /* the author key, once copied, leaves the screen */
              if (b.classList.contains("lc-dg-unl-keycopy")) setTimeout(function () {
                U.newKey = "";
                var k = el.querySelector(".lc-dg-unl-key");
                if (k) k.remove();
                b.remove();
              }, 900);
            };
            var pick = function () {
              var c = b.previousElementSibling && b.previousElementSibling.querySelector("code");
              if (c) { var rg = document.createRange(); rg.selectNodeContents(c); var sl = window.getSelection(); sl.removeAllRanges(); sl.addRange(rg); }
              b.textContent = "⌘C to copy";
            };
            if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(v).then(done, pick);
            else pick();
          });
        });
      }
      var roBtn = el.querySelector(".lc-dg-roreload");
      if (roBtn) roBtn.addEventListener("click", function (e) {
        e.stopPropagation();
        var mm = (window.lcModels || {})[bindId], ops = mm && mm.remote && (window.lcRemoteOps || {})[mm.remote.prefix];
        if (ops) ops.send({ t: "follow" }); else window.lcRemoteReload(roRemote);
      });
      var lvBtn = el.querySelector(".lc-dg-livereload");
      if (lvBtn) lvBtn.addEventListener("click", function (e) { e.stopPropagation(); window.lcRemoteReload(liveSrc); });
      var tidyBtn = el.querySelector(".lc-dg-tidy");
      if (tidyBtn) tidyBtn.addEventListener("click", function (e) { e.stopPropagation(); window.lcStructPanel(dbSrc); });
      if (rf) rf.addEventListener("click", function (e) {
        e.stopPropagation();
        if (ST.frozen(dbSrc)) { window.lcStructPanel(dbSrc); return; }
        var ch = window.lcDatasetChanges(dbSrc);
        if (ch && ch.n && !window.confirm(ch.n + " change(s) not saved — read the database again and lose them?")) return;
        window.lcRemoteReload(dbSrc, { ensure: true });
      });
      el.querySelectorAll("th[data-col] .lc-dg-grip").forEach(function (g) {
        g.addEventListener("click", function (e) { e.stopPropagation(); });
        g.addEventListener("pointerdown", function (e) {
          e.preventDefault(); e.stopPropagation();
          var th = g.parentNode, c = th.getAttribute("data-col"), x0 = e.clientX, w0 = th.getBoundingClientRect().width;
          try { g.setPointerCapture(e.pointerId); } catch (x) {}
          var move = function (ev) {
            var w = Math.max(40, Math.round(w0 + ev.clientX - x0));
            colW[c] = w; th.style.width = w + "px"; th.style.minWidth = w + "px";
          };
          var up = function () { g.removeEventListener("pointermove", move); g.removeEventListener("pointerup", up); g.removeEventListener("pointercancel", up); };
          g.addEventListener("pointermove", move);
          g.addEventListener("pointerup", up);
          g.addEventListener("pointercancel", up);
        });
      });
      /* the release after a hold sends a click: swallowed, or it would close the list it opened */
      var swallowNext = function () {
        var sw = function (e) { e.stopPropagation(); e.preventDefault(); window.removeEventListener("click", sw, true); };
        window.addEventListener("click", sw, true);
        setTimeout(function () { window.removeEventListener("click", sw, true); }, 900);
      };
      el.querySelectorAll(".lc-dg-viewbtn, button.lc-dg-gcap").forEach(function (b) {
        b.addEventListener("click", function (e) { e.stopPropagation(); viewPanel(b); });
      });
      if (colsOn) {
        var moveTo = function (row, to, anchor, on, then) {
          on = on || byF;
          var m = moves(row, on)[to];
          if (!m) { window.lcGridSay(bindId, "⛔ no way from " + colLook(row[on] == null ? "" : String(row[on]), on).label + " to " + colLook(to, on).label); return; }
          var go = function (x) {
            if (!x.ok) { window.lcGridSay(bindId, "⛔ " + x.verb + " " + x.hint); return; }
            if (x.verb) window.lcModelOp(bindId, { t: "verb", obj: String(row.obj), verb: x.verb },
              "_lc_verb(" + JSON.stringify(bindId) + "," + JSON.stringify(String(row.obj)) + "," + JSON.stringify(x.verb) + ")");
            else window.lcModelOp(bindId, { t: "set", obj: String(row.obj), col: on, val: x.set },
              "_lc_set(" + JSON.stringify(bindId) + "," + JSON.stringify(String(row.obj)) + "," + JSON.stringify(on) + "," + JSON.stringify(x.set) + ")");
            if (then) then();
          };
          /* two transitions lead there: the reader says which */
          if (m.length > 1 && window.lcPickMenu) window.lcPickMenu(anchor, m.map(function (x, i) {
            return { v: String(i), label: (window.lcPrettifyKey ? window.lcPrettifyKey(x.verb) : x.verb) + (x.ok ? "" : " — " + x.hint), cur: false };
          }), function (i) { go(m[+i]); });
          else go(m[0]);
        };
        el.querySelectorAll(".lc-dg-cmenu").forEach(function (sp) {
          sp.addEventListener("click", function (e) { verbsMenu(sp, e); });
          sp.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); verbsMenu(sp, e); } });
        });
        el.querySelectorAll(".lc-dg-cverb").forEach(function (b) {
          b.addEventListener("click", function (e) {
            e.stopPropagation();
            var row = sorted[parseInt(b.getAttribute("data-row"), 10)], v = b.getAttribute("data-verb");
            if (!row) return;
            if (b.classList.contains("lc-dg-off")) { window.lcGridSay(bindId, "⛔ " + b.getAttribute("title")); return; }
            window.lcModelOp(bindId, { t: "verb", obj: String(row.obj), verb: v },
              "_lc_verb(" + JSON.stringify(bindId) + "," + JSON.stringify(String(row.obj)) + "," + JSON.stringify(v) + ")");
          });
        });
        /* the fold opens without selecting, dragging or moving the card */
        el.querySelectorAll(".lc-dg-card-fold").forEach(function (d) {
          d.addEventListener("mousedown", function (e) { e.stopPropagation(); });
          d.addEventListener("click", function (e) { e.stopPropagation(); });
        });
        el.querySelectorAll(".lc-dg-cmove[data-to]").forEach(function (b) {
          b.addEventListener("click", function (e) {
            e.stopPropagation();
            var row = sorted[parseInt(b.getAttribute("data-row"), 10)];
            if (row) moveTo(row, b.getAttribute("data-to"), b);
          });
        });
        /* DRAG: only the columns a move reaches light up; a drop makes the move */
        var cols$ = el.querySelectorAll(".lc-dg-col");
        el.querySelectorAll(".lc-dg-card").forEach(function (cd) {
          cd.addEventListener("dragstart", function (e) {
            var row = sorted[parseInt(cd.getAttribute("data-row"), 10)];
            if (!row) return;
            dragKey = cd.getAttribute("data-row");
            try { e.dataTransfer.setData("text/plain", dragKey); e.dataTransfer.effectAllowed = "move"; } catch (e2) {}
            var mv = moves(row);
            cols$.forEach(function (c) {
              var v = c.getAttribute("data-val"), m = mv[v];
              c.classList.add(m && m.some(function (x) { return x.ok; }) ? "lc-dg-col-ok" : (String(row[byF] == null ? "" : row[byF]) === v ? "lc-dg-col-home" : "lc-dg-col-no"));
            });
            setTimeout(function () { cd.classList.add("lc-dg-card-dragging"); }, 0);
          });
          cd.addEventListener("dragend", function () {
            dragKey = null;
            cd.classList.remove("lc-dg-card-dragging");
            cols$.forEach(function (c) { c.classList.remove("lc-dg-col-ok", "lc-dg-col-no", "lc-dg-col-home", "lc-dg-col-over", "lc-dg-col-peek"); });
          });
        });
        /* A DROP IN A CELL changes the column's field, the row's, or both — each by its own
           rule; a cell lights only when every change it needs is allowed */
        var cells$ = el.querySelectorAll(".lc-dg-mcell");
        var cellMoves = function (row, cell) {
          var need = [];
          [[byF, "data-val"], [rowF, "data-rval"]].forEach(function (p) {
            var to = cell.getAttribute(p[1]);
            if ((row[p[0]] == null ? "" : String(row[p[0]])) !== to) need.push([p[0], to]);
          });
          return need;
        };
        if (cells$.length) {
          el.querySelectorAll(".lc-dg-card[draggable]").forEach(function (cd) {
            cd.addEventListener("dragstart", function () {
              var row = sorted[parseInt(cd.getAttribute("data-row"), 10)];
              if (!row) return;
              cells$.forEach(function (c) {
                var need = cellMoves(row, c);
                c.classList.toggle("lc-dg-col-ok", !!need.length && need.every(function (n) { var m = moves(row, n[0])[n[1]]; return m && m.some(function (x) { return x.ok; }); }));
              });
            });
            cd.addEventListener("dragend", function () { cells$.forEach(function (c) { c.classList.remove("lc-dg-col-ok", "lc-dg-col-over"); }); });
          });
          cells$.forEach(function (c) {
            c.addEventListener("dragover", function (e) { if (dragKey != null && c.classList.contains("lc-dg-col-ok")) { e.preventDefault(); c.classList.add("lc-dg-col-over"); } });
            c.addEventListener("dragleave", function () { c.classList.remove("lc-dg-col-over"); });
            c.addEventListener("drop", function (e) {
              e.preventDefault();
              var row = dragKey != null ? sorted[parseInt(dragKey, 10)] : null;
              if (!row || !c.classList.contains("lc-dg-col-ok")) return;
              var need = cellMoves(row, c);
              moveTo(row, need[0][1], c, need[0][0], need[1] ? function () { moveTo(row, need[1][1], c, need[1][0]); } : null);
            });
          });
        }
        cols$.forEach(function (c) {
          /* a folded column opens under the dragged card, and stays open until the drag ends */
          c.addEventListener("dragenter", function () { if (dragKey != null) c.classList.add("lc-dg-col-peek"); });
          c.addEventListener("dragover", function (e) { if (dragKey != null && c.classList.contains("lc-dg-col-ok")) { e.preventDefault(); c.classList.add("lc-dg-col-over"); } });
          c.addEventListener("dragleave", function () { c.classList.remove("lc-dg-col-over"); });
          c.addEventListener("drop", function (e) {
            e.preventDefault();
            var row = dragKey != null ? sorted[parseInt(dragKey, 10)] : null;
            if (row && c.classList.contains("lc-dg-col-ok")) moveTo(row, c.getAttribute("data-val"), c.querySelector(".lc-dg-col-head"));
          });
        });
      }
      var cb = el.querySelector(".lc-dg-cardbtn");
      var hideCard = function () {
        var hold = document.querySelector(".lc-dg-ondemand[data-for='" + lcId + "']");
        if (!hold) return;
        /* off: the card goes, the grid stands where the pair stood */
        var pair = el.closest(".lc-dg-pair");
        if (pair && pair.parentNode) { pair.parentNode.insertBefore(el, pair); pair.remove(); }
        else hold.remove();
      };
      /* ☷ BELOW, BESIDE OR BEHIND (Michel, 2026-12-07: "the button who creates a form, if
         pressed long, should offer 3 options: below, beside and behind") — the three words
         of the page's own layout=; behind wears the same tabs as a layout="behind" part */
      var showCard = function (how) {
        /* the grid and its card become one block, so a layout row or stack
           the grid sits in still counts one member */
        var pair2 = document.createElement("div");
        pair2.className = "lc-dg-pair" + (how === "beside" ? " lc-blocks lc-dg-pair-beside" : how === "behind" ? " lc-behind" : "");
        pair2.setAttribute("data-layout", how);
        el.parentNode.insertBefore(pair2, el);
        var hold = document.createElement("div");
        hold.className = "lc-dg-ondemand";
        hold.setAttribute("data-for", lcId);
        var p = document.createElement("p");
        p.className = "form";
        p.setAttribute("master", lcId);
        var a = document.createElement("a");
        a.href = "#";
        a.textContent = bindId;
        p.appendChild(a);
        hold.appendChild(p);
        if (how === "behind") {
          var pane = function (n, front, tab) {
            var d = document.createElement("div");
            d.className = "lc-behind-pane" + (front ? " lc-on" : "");
            d.setAttribute("role", "tabpanel");
            d._lcTab = tab;
            d.appendChild(n);
            pair2.appendChild(d);
          };
          var gt = el.querySelector(":scope > .lc-datagrid-title");
          pane(el, true, { text: (gt ? gt.textContent.replace(/^\W+/, "") : "") || bindId, kind: "datagrid" });
          pane(hold, false, { text: "card", kind: "form" });
          var bar = document.createElement("div");
          bar.className = "lc-behind-bar"; bar.setAttribute("role", "tablist");
          pair2.appendChild(bar);
          if (window.lcBehindTabs) window.lcBehindTabs(pair2);
        } else {
          pair2.appendChild(el);
          pair2.appendChild(hold);
          /* beside: the page's own beside row — equal columns, one on a phone, and the
             grip at the card's left border every beside part wears (Michel, 2026-12-07) */
          if (how === "beside") {
            pair2.style.gridTemplateColumns = "repeat(2, 1fr)";
            if (window.lcBesideGrip) window.lcBesideGrip(pair2, hold, 2);
          }
        }
        if (window.lcScanElement) window.lcScanElement(hold);
        var made = hold.querySelector(".lc-form");
        if (made) made.classList.add("lc-dg-ondemand-card");
        window.lcCardClose(hold, function () { hideCard(); render(window.lcDatasets[bindId] || data); });
      };
      if (cb) {
        var cardHeld = false, cardT = null;
        var chooseCard = function () {
          var on = !!document.querySelector(".lc-dg-ondemand[data-for='" + lcId + "']"), cur = cardLayout();
          window.lcPickMenu(cb, [["below", "☷ below the grid"], ["beside", "☷ beside the grid"], ["behind", "☷ behind the grid, as a tab"]].map(function (o) {
            return { v: o[0], label: o[1], cur: on && o[0] === cur };
          }), function (how) {
            hideCard();
            if (how) { try { localStorage.setItem(viewKey + ":card", how); } catch (e2) {} showCard(how); }
            render(window.lcDatasets[bindId] || data);
          });
        };
        cb.addEventListener("pointerdown", function () {
          cardHeld = false;
          cardT = setTimeout(function () { cardHeld = true; swallowNext(); chooseCard(); }, 450);
        });
        ["pointerup", "pointerleave", "pointercancel"].forEach(function (ev) { cb.addEventListener(ev, function () { clearTimeout(cardT); }); });
        cb.addEventListener("contextmenu", function (e) {
          e.preventDefault(); e.stopPropagation(); clearTimeout(cardT);
          if (!cardHeld) { cardHeld = true; swallowNext(); chooseCard(); }
        });
        cb.addEventListener("click", function (e) {
          e.stopPropagation();
          if (cardHeld) { cardHeld = false; return; }   /* the hold opened the list: the release is not a tap */
          if (document.querySelector(".lc-dg-ondemand[data-for='" + lcId + "']")) hideCard();
          else showCard(cardLayout());
          render(window.lcDatasets[bindId] || data);
        });
      }
      var fb = el.querySelector(".lc-dg-findbtn");
      if (fb) fb.addEventListener("click", function (e) {
        e.stopPropagation();
        fOn = !fOn; fVals = {}; page = 0;
        fFocus = fOn ? { c: cols[0], at: 0 } : null;
        render(window.lcDatasets[bindId] || data);
      });
      el.querySelectorAll(".lc-dg-ctog").forEach(function (b) {
        b.addEventListener("click", function (e) {
          e.stopPropagation();
          var c = b.getAttribute("data-ccol"), v = b.getAttribute("data-cval");
          chipOff = chipOff || {}; chipOff[c] = chipOff[c] || {};
          if (chipOff[c][v]) delete chipOff[c][v]; else chipOff[c][v] = 1;
          try { localStorage.setItem(viewKey + ":chips", JSON.stringify(chipOff)); } catch (e2) {}
          render(window.lcDatasets[bindId] || data);
        });
      });
      el.querySelectorAll(".lc-dg-barbtn").forEach(function (b) {
        ["pointerdown", "keydown"].forEach(function (ev) { b.addEventListener(ev, function (e) { e.stopPropagation(); }); });
        b.addEventListener("click", function (e) {
          e.stopPropagation();
          var c = b.getAttribute("data-bcol"), on = b.getAttribute("aria-pressed") !== "true", pick = {};
          try { pick = JSON.parse(localStorage.getItem(viewKey + ":bars") || "{}") || {}; } catch (e2) {}
          if (on === barDefault(c)) delete pick[c]; else pick[c] = on;   /* back to the author's: nothing kept */
          try { if (Object.keys(pick).length) localStorage.setItem(viewKey + ":bars", JSON.stringify(pick)); else localStorage.removeItem(viewKey + ":bars"); } catch (e2) {}
          render(window.lcDatasets[bindId] || data);
        });
      });
      el.querySelectorAll(".lc-dg-finput").forEach(function (inp) {
        ["click", "pointerdown", "keydown"].forEach(function (ev) { inp.addEventListener(ev, function (e) { e.stopPropagation(); }); });
        inp.addEventListener("input", function () {
          fVals[inp.getAttribute("data-fcol")] = inp.value;
          fFocus = { c: inp.getAttribute("data-fcol"), at: inp.selectionStart };
          page = 0;
          clearTimeout(fTimer);
          fTimer = setTimeout(function () { render(window.lcDatasets[bindId] || data); }, 180);
        });
      });
      if (fOn && fFocus) {
        var fi = el.querySelector(".lc-dg-finput[data-fcol='" + fFocus.c + "']");
        if (fi) { fi.focus(); try { fi.setSelectionRange(fFocus.at, fFocus.at); } catch (e) {} }
      }
      var cr = el.querySelector(".lc-dg-colreset");
      if (cr) cr.addEventListener("click", function (e) { e.stopPropagation(); saveOrder(null); colW = {}; render(window.lcDatasets[bindId] || data); });
      /* a header dragged sideways moves its column: a mouse at once, a finger
         after a short press (a quick swipe still scrolls the grid) */
      if (reorderOk) el.querySelectorAll("th[data-col]").forEach(function (th) {
        th.addEventListener("pointerdown", function (e) {
          if (e.button > 0 || (e.target && e.target.classList && e.target.classList.contains("lc-dg-grip"))) return;
          var x0 = e.clientX, y0 = e.clientY, touch = e.pointerType === "touch", armed = !touch, dragging = false, mark = null;
          var hold = touch ? setTimeout(function () { armed = true; th.classList.add("lc-dg-th-held"); }, 280) : null;
          var heads = [].slice.call(el.querySelectorAll("th[data-col]"));
          var target = function (x) {
            var i = heads.length;
            heads.some(function (h, k) { var r = h.getBoundingClientRect(); if (x < r.left + r.width / 2) { i = k; return true; } return false; });
            return i;
          };
          var move = function (ev) {
            var dx = ev.clientX - x0, dy = ev.clientY - y0;
            if (!armed) { if (Math.abs(dx) + Math.abs(dy) > 8) { clearTimeout(hold); end(); } return; }
            if (!dragging && Math.abs(dx) < 6) return;
            if (!dragging) {
              dragging = true; th.classList.add("lc-dg-th-drag");
              try { th.setPointerCapture(ev.pointerId); } catch (x) {}
              mark = document.createElement("div"); mark.className = "lc-dg-colmark"; document.body.appendChild(mark);
            }
            ev.preventDefault();
            var i = target(ev.clientX), ref = heads[Math.min(i, heads.length - 1)].getBoundingClientRect();
            var tb = el.querySelector("table").getBoundingClientRect();
            mark.style.left = ((i >= heads.length ? ref.right : ref.left) + window.scrollX - 1) + "px";
            mark.style.top = (tb.top + window.scrollY) + "px";
            mark.style.height = tb.height + "px";
          };
          var end = function () {
            clearTimeout(hold);
            th.removeEventListener("pointermove", move); th.removeEventListener("pointerup", up); th.removeEventListener("pointercancel", end);
            th.classList.remove("lc-dg-th-held", "lc-dg-th-drag");
            if (mark && mark.parentNode) mark.parentNode.removeChild(mark);
          };
          var up = function (ev) {
            var was = dragging;
            end();
            if (!was) return;
            th._lcDragged = true;   /* the click that ends a drag is no sort */
            var order = heads.map(function (h) { return h.getAttribute("data-col"); });
            var from = order.indexOf(th.getAttribute("data-col")), to = target(ev.clientX);
            order.splice(from, 1); order.splice(to > from ? to - 1 : to, 0, th.getAttribute("data-col"));
            saveOrder(order);
            render(window.lcDatasets[bindId] || data);
          };
          th.addEventListener("pointermove", move);
          th.addEventListener("pointerup", up);
          th.addEventListener("pointercancel", end);
        });
      });
      el.querySelectorAll("th[data-col]").forEach(function (th) {
        th.addEventListener("click", function () {
          if (th._lcDragged) { th._lcDragged = false; return; }
          var col = th.getAttribute("data-col");
          sortAsc = sortCol === col ? !sortAsc : true;
          sortCol = col; page = 0; render(window.lcDatasets[bindId] || data);
        });
      });
      el.querySelectorAll("[data-pg]").forEach(function (btn) {
        btn.addEventListener("click", function () {
          /* A NEW PAGE SELECTS ITS FIRST ROW, AND SAYS SO (Michel, 2026-10-10:
             "when the grid goes to the next page and the first line gets
             selected, any detail form should follow"): the selection is
             dropped and the first-row rule below picks and publishes again. */
          page = +btn.getAttribute("data-pg");
          selKey = null; publishedFirst = false;
          render(window.lcDatasets[bindId] || data);
        });
      });
      if (urlCol && !listed) {
        el.querySelectorAll("tr[data-url]").forEach(function (tr) {
          var u = tr.getAttribute("data-url");
          if (u) tr.addEventListener("click", function () { window.open(u, "_blank", "noopener"); });
        });
      } else {
        /* every bound grid: clicking a row selects it (visual highlight). If the
           grid has an id it also publishes, so bound-to charts and bound forms
           can hang off it (dataset → grid → detail). */
        var trs = el.querySelectorAll(picks);
        function keyOf(r) { return r && r.obj != null ? "o:" + r.obj : null; }
        if (keepRow) { var kr = slice.indexOf(keepRow); if (kr >= 0) selKey = keyOf(keepRow) || "i:" + kr; keepRow = null; }
        trs.forEach(function (tr, i) {
          tr.addEventListener("click", function () {
            pendingNew = null;   /* a row picked by hand: ＋'s row is no longer followed */
            trs.forEach(function (x) { x.classList.remove("lc-dg-selected"); });
            tr.classList.add("lc-dg-selected");
            selKey = keyOf(slice[i]) || "i:" + i;
            lastPubJson = slice[i] ? JSON.stringify(slice[i]) : null;
            if (lcId) window.lcMasterDetail.publish(lcId, slice[i] || null);
          });
        });
        /* THE GUIDE'S HANDS. A grid bound to a dataset is drawn by this
           light table, not by AG — so the select verb, which only knew the
           AG api, moved nothing here: on 410 module_01 Doc said "there is
           our winner: one row" over a table where nothing was ever picked
           (Michel, 2026-08-30, reading the quiz that claimed otherwise).
           Selection belongs to whoever draws the rows, so this table hands
           the verb its own door instead of letting anyone guess from
           outside. Same effect as a finger, minus a link row's navigation. */
        /* the grid's row exists now: a {= grid.row.x } written before it may read it */
        if (lcId && !el._lcSelSaid) {
          el._lcSelSaid = 1;
          setTimeout(function () { document.dispatchEvent(new CustomEvent("lc-selection", { detail: lcId })); }, 0);
        }
        el._lcSelectRow = function (text) {
          var t = String(text == null ? "" : text).toLowerCase();
          for (var i = 0; i < trs.length; i++) {
            /* a card or an arrow's line shows less than the row: the row's own words count */
            if ((trs[i].textContent + (el._lcAsTable ? " " + cols.map(function (c) { return fText(slice[i], c); }).join(" ") : "")).toLowerCase().indexOf(t) < 0) continue;
            trs.forEach(function (x) { x.classList.remove("lc-dg-selected"); });
            trs[i].classList.add("lc-dg-selected");
            selKey = keyOf(slice[i]) || "i:" + i;
            if (lcId && window.lcMasterDetail) window.lcMasterDetail.publish(lcId, slice[i] || null);
            try { trs[i].scrollIntoView({ block: "nearest" }); } catch (e) {}
            return trs[i];
          }
          return null;
        };
        /* A BUTTON'S HANDS (Michel, 2026-10-09, Module 05: "currentline.met
           = today's weekday, and select the next line"). current() is the
           selected row; set() writes one field into the DATASET this table
           shows — through a query, to the base row with the same values —
           and republishes it, so the query re-runs, this table repaints and
           every cell recounts, all in the same tick; next() selects the row
           after the one just written, or the row that slid into its place
           when the write took it out of the answer. */
        function curIndex() {
          if (!selKey) return 0;
          if (selKey.indexOf("i:") === 0) return parseInt(selKey.slice(2), 10) || 0;
          for (var i = 0; i < slice.length; i++) if (keyOf(slice[i]) === selKey) return i;
          return 0;
        }
        function sameRow(a, b) {
          if (!a || !b) return false;
          for (var k in a) if (Object.prototype.hasOwnProperty.call(b, k) && String(b[k]) !== String(a[k])) return false;
          return true;
        }
        var line = el._lcAsTable ? asRows.slice(0, perPage || asRows.length) : slice;   /* first, next: the table's order, in every view */
        function pickLine(k) { var r = line[k], i = slice.indexOf(r); if (i >= 0) return pick(i); selKey = keyOf(r) || selKey; if (lcId && window.lcMasterDetail) window.lcMasterDetail.publish(lcId, r); return r; }
        function pick(i) {
          trs.forEach(function (x) { x.classList.remove("lc-dg-selected"); });
          if (trs[i]) trs[i].classList.add("lc-dg-selected");
          selKey = keyOf(slice[i]) || "i:" + i;
          if (graphOn) graphSync(); else if (chartOn) chartSync(); else if (mapOn) mapSync(); else if (calOn) calFollow(); else if (formOn) formSync();
          else if (playing && trs[i]) trs[i].scrollIntoView({ block: "nearest" });
          if (lcId && window.lcMasterDetail) window.lcMasterDetail.publish(lcId, slice[i] || null);
          return slice[i] || null;
        }
        el._lcPick = pick;
        el._lcRow = {
          current: function () { return slice[curIndex()] || null; },
          set: function (field, value) {
            var cur = slice[curIndex()];
            if (!cur) return false;
            var baseId = bindId, target = cur;
            var q = document.querySelector(".lc-query[data-lc-id='" + bindId + "']");
            if (q) {
              baseId = (q.getAttribute("data-bind") || "").split(",")[0].trim();
              target = null;
              (window.lcDatasets[baseId] || []).forEach(function (b) { if (!target && sameRow(cur, b)) target = b; });
            }
            if (!target || !window.lcDatasets[baseId]) return false;
            touched = {};
            for (var k in cur) touched[k] = cur[k];
            touched[field] = value;
            target[field] = value;
            window.lcSetDataset(baseId, window.lcDatasets[baseId]);
            return true;
          },
          next: function () {
            var k = line.indexOf(slice[curIndex()]);
            if (touched) {
              var j = -1;
              for (var i = 0; i < line.length && j < 0; i++) if (sameRow(touched, line[i])) j = i;
              k = j >= 0 ? j + 1 : k;
              touched = null;
            } else k = k + 1;
            if (k >= line.length) return null;
            return pickLine(k);
          },
          at: function (k) { return line[k] ? pickLine(k) : null; }
        };
        /* ➕ New just made one: it is the row nobody had before — select it,
           show it, and the bound card follows */
        /* …and FOLLOWED a moment: the table gives the new row its id and it
           comes back as another object (Michel, 2026-12-03: "the cursor gets
           on the first row") — for 3 s after it shows, the row nobody had
           before ＋ stays the one selected; a click elsewhere ends it */
        if (pendingNew && pendingNew._at && Date.now() - pendingNew._at > 3000) pendingNew = null;
        if (pendingNew) {
          for (var ni = slice.length - 1; ni >= 0; ni--) {
            if (slice[ni].obj != null && !pendingNew[String(slice[ni].obj)]) {
              if (!pendingNew._at) pendingNew._at = Date.now();
              if (keyOf(slice[ni]) === selKey) break;   /* still the one selected: nothing to do (the caret stays where the typing is) */
              selKey = keyOf(slice[ni]);
              selSig = sigOf(slice[ni]);
              lastPubJson = JSON.stringify(slice[ni]);
              publishedFirst = true;
              trs.forEach(function (x) { x.classList.remove("lc-dg-selected"); });
              if (trs[ni]) { trs[ni].classList.add("lc-dg-selected"); try { trs[ni].scrollIntoView({ block: "nearest" }); } catch (e) {} }
              if (lcId && window.lcMasterDetail) window.lcMasterDetail.publish(lcId, slice[ni]);
              typeNew = { key: selKey, until: Date.now() + 1500 };
              break;
            }
          }
        }
        /* ➕ New leaves the caret in the new row's first cell, ready to type
           (Michel, 2026-10-16) — again after the repaints that follow it */
        if (typeNew && Date.now() < typeNew.until) {
          for (var ti = 0; ti < slice.length; ti++) {
            if (keyOf(slice[ti]) !== typeNew.key || !trs[ti]) continue;
            var first = trs[ti].querySelector("td.lc-dg-typed");
            if (first && !first.isContentEditable) first.dispatchEvent(new MouseEvent("dblclick", { bubbles: true }));
            break;
          }
        } else {
          typeNew = null;
          if (reopen) {
            var again = [].slice.call(el.querySelectorAll("td.lc-dg-typed")).filter(function (td) { return td.getAttribute("data-col") === reopen.col; });
            var isIt = function (td) { return sorted[parseInt(td.getAttribute("data-row"), 10)] || {}; };
            var same = again.filter(function (td) { return reopen.obj != null && String(isIt(td).obj) === String(reopen.obj); })[0]
              || again.filter(function (td) { return sigOf(isIt(td)) === reopen.sig; })[0];
            if (same && !same.isContentEditable) same.dispatchEvent(new MouseEvent("dblclick", { bubbles: true }));
          }
        }
        /* the selection survives a republish: a model's verb repaints the
           whole table, and the row you were on must stay lit (Michel,
           2026-08-22: "the datagrid does not show the selected row") */
        if (selKey) {
          var stillThere = false;
          slice.forEach(function (r, i) {
            if ((keyOf(r) || "i:" + i) === selKey && trs[i]) {
              stillThere = true;
              selSig = sigOf(r);
              trs[i].classList.add("lc-dg-selected");
              /* a verb moved the object and the table repainted: the bound
                 form must show the row as it is now, not as it was clicked.
                 Only when the row CHANGED — a follower that republishes the
                 class on every selection (classroom 4's inspector) would
                 otherwise chase this repaint forever (2026-10-16). */
              /* …and on a PLAIN list too (Michel, 2026-11-19, Module 09 page 3:
                 "the button would add my name in the grid, but this won't be
                 displayed in the form unless I navigate up and down") */
              if (lcId && window.lcMasterDetail) {
                var pj = JSON.stringify(r);
                if (pj !== lastPubJson) { lastPubJson = pj; window.lcMasterDetail.publish(lcId, r); }
              }
            }
          });
          /* the same row under a new identity (saved, read back): found by
             its content, it stays selected and the card follows */
          if (!stillThere && selSig) {
            for (var si = 0; si < slice.length; si++) {
              if (sigOf(slice[si]) === selSig && trs[si]) {
                stillThere = true;
                selKey = keyOf(slice[si]) || "i:" + si;
                trs[si].classList.add("lc-dg-selected");
                if (lcId && window.lcMasterDetail) {
                  var pj2 = JSON.stringify(slice[si]);
                  if (pj2 !== lastPubJson) { lastPubJson = pj2; window.lcMasterDetail.publish(lcId, slice[si]); }
                }
                break;
              }
            }
          }
          /* the selected row is gone (deleted): the first row takes the
             selection and the bound card follows, never a ghost */
          if (!stillThere) { selKey = null; selSig = null; publishedFirst = false; lastPubJson = null; }
        }
        /* a master with data selects its first row at once, like the AG
           road — a bound form should never sit empty waiting for a click */
        if (!publishedFirst && slice.length) {
          publishedFirst = true;
          if (!selKey) {
            selKey = keyOf(slice[0]) || "i:0";
            if (trs[0]) trs[0].classList.add("lc-dg-selected");
          }
          var firstRow = slice[curIndex()] || slice[0];   /* the lit row, which is not always the first */
          lastPubJson = JSON.stringify(firstRow);
          if (lcId && window.lcMasterDetail) window.lcMasterDetail.publish(lcId, firstRow);
        }
        /* never a grid with rows and nothing lit (Michel, 2026-10-16: "a
           line should always be selected, after a refresh, on opening") */
        if (slice.length && !el.querySelector(picks + ".lc-dg-selected") && trs[curIndex()])
          trs[curIndex()].classList.add("lc-dg-selected");
        if (graphOn) { graphWire(trs); graphSync(); }
        if (chartOn) { trs.forEach(function (x) { x.addEventListener("click", chartSync); }); chartSync(); }
        if (mapOn) { mapWire(trs); mapSync(); }
        if (calOn) { calWire(trs); calSync(); }
        if (formOn) { formWire(trs); formSync(); }
        if (flyFrom) { var ff = flyFrom; flyFrom = null; morph(ff); }
      }
    }

    /* repo-file source: fetch once and render (no dataset listener) */
    if (fileRef) {
      bodyEl.innerHTML = "<p style='color:var(--lc-ink-mute,#616161);font-size:.85em;padding:.5em 0'>⏳ Loading…</p>";
      var useCdn = window.lcUseCdn ? window.lcUseCdn() : false;
      var srcs = window.lcFileSrc(fileRef);
      fetch(useCdn ? srcs.cdn : srcs.raw)
        .then(function (r) { if (!r.ok) throw new Error("HTTP " + r.status + " fetching " + fileRef); return r.text(); })
        .then(function (text) { return window.lcParseDataText(text, fileFmt); })
        .then(function (data) { render(Array.isArray(data) ? data : [data]); })
        .catch(function (e) { bodyEl.innerHTML = "<p style='color:var(--lc-ink-mute,#616161);font-size:.85em'>⚠ " + e.message + "</p>"; });
      return;
    }

    /* register as persistent listener so auto-refresh re-renders */
    window.lcDatasetListeners[bindId] = window.lcDatasetListeners[bindId] || [];
    render._lcEl = el;
    window.lcDatasetListeners[bindId].push(render);

    if (window.lcDatasets[bindId]) render(window.lcDatasets[bindId]);
    else {
      bodyEl.innerHTML = "<p style='color:var(--lc-ink-mute,#616161);font-size:.85em;padding:.5em 0'>⏳ Loading…</p>";
      /* a source that is merely slow arrives inside the grace; one that will
         never arrive — a name that matches nothing, a query still waiting
         for ITS source — stops pretending to load and says what the author
         wrote for the case. Same knob as the datagrid and the chart. A late
         arrival still renders straight over this through the listener. */
      var grace = window.lcDatagridBindGrace;
      if (grace == null) grace = 4000;
      setTimeout(function () {
        if (window.lcDatasets[bindId] === undefined)
          bodyEl.innerHTML = "<p style='color:var(--lc-ink-mute,#616161);font-size:.85em;padding:.5em 0'>"
            + (emptyMsg || "Nothing arrives here yet.") + "</p>";
      }, grace);
    }
  }

  /* NOTE: .button upgrade (incl. optional Python on_click handler) lives in
     pyrun.md's upgradeButton — it owns p.button. Keeping the .lc-button CSS
     above; no upgrader here. */

  /* ── boot ─────────────────────────────────────── */
  /* code_chrome.md (loaded first, via topbar) provides the scan registry.
     Datasets register before grids so data is available when grids read
     it; the .chart variants live in chart.md. */

  if (window.lcRegisterUpgrader) {
    window.lcRegisterUpgrader(".database", upgradeDatabase);
    window.lcRegisterUpgrader(".dataset", upgradeDataset);
    window.lcRegisterUpgrader(".datagrid", upgradeDatagridBound);
  }

})();
</script>
