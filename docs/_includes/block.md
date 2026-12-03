{%- comment -%}
Block — card sections with optional lazy rendering and help badges.

Renders the ### sections of a code block as bordered cards, activated by
IAL: {: .block } or {: .blocks cols="2" lazy }. A section heading like
"Title [help text]" gets an (i) badge whose tooltip is body-anchored so
overflow:hidden cannot clip it. Lazy blocks render on first open and run
the full upgrade pipeline (lcScanElement) over their content, so nested
components work.

Auto-included by docs/_layouts/default.html.
{%- endcomment -%}

<style>
.lc-blocks { display: grid; gap: 18px; margin: 1em 0; }
/* the handle on a beside part's left: in the gap, the mdpad grip turned upright */
.lc-blocks[data-lc-beside] { position: relative; }
.lc-beside-grip { position: absolute; grid-row: 1; top: 0; bottom: 0; left: -13px; width: 8px; cursor: col-resize; z-index: 2; display: flex; align-items: center; justify-content: center; -webkit-user-select: none; user-select: none; -webkit-touch-callout: none; }
@media (pointer: coarse) { .lc-beside-grip { left: -21px; width: 24px; } }
/* while a grip drags, nothing on the page is selected */
html[data-lc-resizing], html[data-lc-resizing] * { -webkit-user-select: none !important; user-select: none !important; }
.lc-beside-grip::before { content: ""; width: 4px; height: 3.2em; border-radius: 3px; background: #c4c9d4; }
.lc-beside-grip:hover::before, .lc-blocks[data-lc-resizing] > .lc-beside-grip::before { background: #0066cc; }
/* layout="behind": the parts in one place, as tabs — every pane laid out in the
   same cell, so a part behind keeps its size and draws right when it comes front */
.lc-behind { display: grid; grid-template-columns: minmax(0, 1fr); margin: 1em 0; }
.lc-behind > .lc-behind-bar { grid-row: 1; display: flex; flex-wrap: wrap; gap: 2px; border-bottom: 1px solid #d0d7de; }
.lc-behind > .lc-behind-pane, .lc-behind > :not(.lc-behind-bar) { grid-row: 2; grid-column: 1; min-width: 0; }
.lc-behind > .lc-behind-pane:not(.lc-on) { visibility: hidden; pointer-events: none; }
.lc-behind > .lc-behind-pane > * { margin-top: .6em; }
.lc-behind-tab { font: inherit; font-size: .9em; padding: .4em .9em; border: 1px solid transparent; border-bottom: none; border-radius: 6px 6px 0 0; background: none; color: #57606a; cursor: pointer; margin-bottom: -1px; }
.lc-behind-tab[aria-selected="true"] { background: #fff; border-color: #d0d7de; color: #0066cc; font-weight: 600; }
.lc-block { border: 1px solid #ddd; border-radius: 8px; padding: 1.5em 2em; background: #fff; overflow: hidden; }
.lc-block > h3:first-child { margin-top: 0; margin-bottom: 0.6em; font-size: 1.1em; color: #222; display: flex; align-items: center; gap: 0.4em; }
.lc-block img { max-width: 100%; border-radius: 4px; display: block; margin: 0.6em auto; }
.lc-block p:last-child, .lc-block ul:last-child { margin-bottom: 0; }
.lc-help {
  display: inline-flex; align-items: center; justify-content: center;
  width: 15px; height: 15px; border-radius: 50%;
  /* the letter reads at AA (5:1) at rest; the circle keeps its light touch —
     the whole chip used to sit at 0.75 opacity, 2.65:1 (Michel, 2026-09-17) */
  border: 1.4px solid rgba(10, 132, 255, 0.6); color: #1a6fcc;
  font: italic 700 10px/1 Georgia, "Times New Roman", serif;
  cursor: help; vertical-align: super; user-select: none;
  position: relative; margin-left: 0.2em; flex-shrink: 0;
}
.lc-help:hover, .lc-help:focus { border-color: #0a84ff; color: #0a4f99; outline: none; }
/* Tooltip lives on <body> (position:fixed) so the block's overflow:hidden can't clip it. */
.lc-help-tip {
  position: fixed; display: none; z-index: 2147483600;
  max-width: 280px; background: #1e1e2e; color: #eee;
  font: 400 12px/1.45 -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  text-align: left; padding: 8px 11px; border-radius: 8px;
  box-shadow: 0 6px 22px rgba(0,0,0,.28); pointer-events: none;
  opacity: 0; transition: opacity .12s;
}
.lc-help-tip.show { opacity: 1; }
.lc-lazy-block { border: 1px solid #ddd; border-radius: 6px; margin: 0.5em 0; overflow: hidden; }
.lc-lazy-block > summary { padding: 0.65em 1em; background: #f5f5f5; cursor: pointer; font-weight: 600; list-style: none; user-select: none; }
.lc-lazy-block > summary::-webkit-details-marker { display: none; }
.lc-lazy-block[open] > summary { background: #e8f0fe; color: #0066cc; border-bottom: 1px solid #ddd; }
.lc-lazy-block .lc-lazy-content { padding: 0.3em 0 0; }
@media (max-width: 600px) { .lc-blocks { grid-template-columns: 1fr !important; } .lc-beside-grip { display: none; } }

/* ── tone: the register a card belongs to ─────────────────────────────────
   Three registers share a course page — the course talking, the app the
   learner acts in, the course's own tools — and the seam names them out
   loud. Tone is the SAME three, worn quietly by a card: the seam says it,
   the tone echoes it, so a reader who skipped the line still feels the
   change. Three values and no more; free gradients would drift into
   decoration nobody can read (Michel, 2026-08-14). */
/* inside the app WINDOW the frame is the border — the cards go bare, the
   content reads as one app screen (adoption-day look) */
.lc-block-win > .lc-blocks { padding: 1.1em 1.3em; margin: 0; }
.lc-block-win .lc-blocks .lc-block { border: none; background: transparent; padding: 0.4em 0; }
.lc-tone-paper > .lc-block { background: #fffdf8; border-color: #e8e2d5; }
.lc-tone-app   > .lc-block { background: #f6f9fe; border-color: #c9dcf5; box-shadow: inset 3px 0 0 #1565c0; }
.lc-tone-tool  > .lc-block { background: #fdfaf4; border-color: #e6d3ae; border-style: dashed; box-shadow: inset 3px 0 0 #b45309; }
@media print {
  /* ink is expensive and a tint that survives the printer is usually a
     smudge — the seam's label carries the register on paper */
  .lc-tone-paper > .lc-block, .lc-tone-app > .lc-block, .lc-tone-tool > .lc-block {
    background: #fff; box-shadow: none;
  }
}
</style>

<script>
(function () {
  if (window._lcBlockReady) return;
  window._lcBlockReady = true;

  /* shared helpers from code_chrome.md (parsed earlier — topbar include) */
  var escapeHtml    = window.lcEscapeHtml;
  var loadMarked    = window.lcLoadMarked;
  var parseSections = window.lcParseSections;
  var markdownBody  = window.lcMarkdownBody;

  function _renderAndScanBlock(wrap, sections) {
    wrap.innerHTML = sections.map(function(s) {
      var html = '<div class="lc-block">';
      if (s.label) {
        var helpMatch = s.label.match(/^(.*?)\s*\[([^\]]+)\]\s*$/);
        var title = helpMatch ? helpMatch[1].trim() : s.label;
        var help = helpMatch ? helpMatch[2] : null;
        html += '<h3>' + title;
        if (help) html += ' <span class="lc-help" tabindex="0" role="note" aria-label="' + escapeHtml(help) + '" data-help="' + escapeHtml(help) + '">i</span>';
        html += '</h3>';
      }
      html += markdownBody(s.body);
      return html + '</div>';
    }).join("");
    /* Full subtree pipeline (IAL + every registered upgrader) instead of a
       hand-picked subset — the registry covers components that live in other
       includes (chart, dataset-bound widgets, scene3d…) too. */
    window.lcScanElement(wrap);
    /* CONTENT INJECTED AFTER LOAD IS STILL THE PAGE. A block renders its
       markdown once the runtime is up, so any {= cell } or visible="= …" it
       carries was collected by nobody and stayed a literal on screen
       (Michel, 2026-09-01, the pitch elevator). The rescan is idempotent and
       document-wide — the same call the runner already makes. */
    if (window.lcCellsRescan) window.lcCellsRescan();
  }

  /* cols="3"    → three equal columns, as it always was
     cols="2;1"  → two columns, the first TWICE the second (Michel,
                   2026-08-13: *"their proportion … 2;1 should mean the first
                   column is twice as large"*). Any separator a keyboard
                   offers works — ; : , or a space — because the knob should
                   not be a spelling test. Zero, junk or a single number keeps
                   the old meaning, so nothing written before this changes. */
  function colTemplate(cols) {
    var raw = String(cols || "1").trim();
    if (/^\d+$/.test(raw)) return raw === "1" ? "1fr" : "repeat(" + raw + ", 1fr)";
    var parts = raw.split(/[;:,\s]+/).filter(Boolean)
      .map(function (n) { return parseFloat(n); })
      .filter(function (n) { return isFinite(n) && n > 0; });
    if (!parts.length) return "1fr";
    return parts.map(function (n) { return n + "fr"; }).join(" ");
  }

  /* tone="app" → lc-tone-app. An unknown word is not a crash and not a
     silent third look: it simply keeps the default card, so a typo costs a
     reader nothing. */
  var TONES = ["paper", "app", "tool"];
  function toneClass(el) {
    var t = (el.getAttribute("tone") || "").trim().toLowerCase();
    return TONES.indexOf(t) >= 0 ? " lc-tone-" + t : "";
  }

  function upgradeBlock(el) {
    if (el.dataset.lcUpgraded) return;
    el.dataset.lcUpgraded = "1";
    var lazy = el.classList.contains("lazy");
    var cols = el.getAttribute("cols") || "1";
    var colStyle = colTemplate(cols);
    var tone = toneClass(el);
    /* a title exists ONLY when authored — "### Title" (Michel, 2026-08-23:
       the first prose line was being promoted to a header; author's choice,
       not the engine's). No ### → the whole content is one plain card. */
    var code = el.querySelector("code");
    var raw = (code ? code.textContent : el.textContent).trim();
    var sections = /^###\s/m.test(raw) ? parseSections(el) : [];
    if (!sections.length) sections = [{ label: "", body: raw }];

    if (lazy) {
      var titles = sections.filter(function(s){ return s.label; }).map(function(s){
        var m = s.label.match(/^(.*?)\s*\[([^\]]+)\]\s*$/);
        return m ? m[1].trim() : s.label;
      });
      var summaryText = titles.length ? titles.join(" · ") : "Section";
      var details = document.createElement("details");
      details.className = "lc-lazy-block";
      if (el.id) details.setAttribute("data-lc-id", el.id);
      var sumEl = document.createElement("summary");
      sumEl.textContent = summaryText;
      var content = document.createElement("div");
      content.className = "lc-lazy-content";
      details.appendChild(sumEl);
      details.appendChild(content);
      el.parentNode.replaceChild(details, el);
      details.addEventListener("toggle", function() {
        if (!details.open || details.dataset.lcReady) return;
        details.dataset.lcReady = "1";
        var wrap = document.createElement("div");
        wrap.className = "lc-blocks" + tone;
        wrap.style.gridTemplateColumns = colStyle;
        content.appendChild(wrap);
        loadMarked(function() { _renderAndScanBlock(wrap, sections); });
      });
      return;
    }

    var wrap = document.createElement("div");
    wrap.className = "lc-blocks" + tone;
    wrap.style.gridTemplateColumns = colStyle;
    /* carry the source id so xray finds the pre-upgrade fence snapshot
       (lcSourceOf) and edits the verbatim source, not the rendered text */
    if (el.id) wrap.setAttribute("data-lc-id", el.id);
    /* title="…" → the APP WINDOW frame — the same dots-and-title chrome an
       adoption-day runner embed wears (Michel, 2026-08-24: "this is what I
       want here"). One look for "you are in an app now", wherever it shows. */
    var winTitle = el.getAttribute("title");
    if (winTitle != null && winTitle !== "") {
      var frame = document.createElement("div");
      frame.className = "lc-runner lc-runner-embed lc-runner-win lc-block-win";
      frame.innerHTML = '<div class="lc-win-bar"><span class="lc-win-dots" aria-hidden="true">' +
        '<i></i><i></i><i></i></span><span class="lc-win-title">' + escapeHtml(winTitle) + '</span></div>';
      if (el.id) { frame.setAttribute("data-lc-id", el.id); wrap.removeAttribute("data-lc-id"); }
      frame.appendChild(wrap);
      el.parentNode.replaceChild(frame, el);
    } else {
      el.parentNode.replaceChild(wrap, el);
    }
    loadMarked(function() { _renderAndScanBlock(wrap, sections); });
  }

  // ── Help tooltips (body-anchored, escapes any block's overflow:hidden) ──────
  (function setupHelpTips() {
    var tip = null;
    function ensure() {
      if (tip) return tip;
      tip = document.createElement("div");
      tip.className = "lc-help-tip";
      document.body.appendChild(tip);
      return tip;
    }
    function show(badge) {
      var text = badge.getAttribute("data-help");
      if (!text) return;
      var t = ensure();
      t.textContent = text;
      t.style.display = "block";
      var r = badge.getBoundingClientRect();
      var tw = t.offsetWidth, th = t.offsetHeight, pad = 8;
      var left = r.left + r.width / 2 - tw / 2;
      left = Math.max(pad, Math.min(window.innerWidth - tw - pad, left));
      var top = r.top - th - 8;                 // prefer above the badge…
      if (top < pad) top = r.bottom + 8;        // …flip below if no room
      t.style.left = Math.round(left) + "px";
      t.style.top  = Math.round(top) + "px";
      t.classList.add("show");
    }
    function hide() { if (tip) { tip.classList.remove("show"); tip.style.display = "none"; } }
    function badgeOf(e) { return e.target && e.target.closest ? e.target.closest(".lc-help") : null; }
    document.addEventListener("mouseover", function(e){ var b = badgeOf(e); if (b) show(b); });
    document.addEventListener("mouseout",  function(e){ if (badgeOf(e)) hide(); });
    document.addEventListener("focusin",   function(e){ var b = badgeOf(e); if (b) show(b); });
    document.addEventListener("focusout",  function(e){ if (badgeOf(e)) hide(); });
    document.addEventListener("click",     function(e){ var b = badgeOf(e); if (b) { (tip && tip.classList.contains("show")) ? hide() : show(b); } else hide(); });
    window.addEventListener("scroll", hide, true);
  })();

  /* ── boot ────────────────────────────────────────────── */
  /* code_chrome.md (loaded first, via topbar) provides the scan registry. */

  if (window.lcRegisterUpgrader) {
    window.lcRegisterUpgrader(".highlighter-rouge.block, .highlighter-rouge.blocks, pre.block, pre.blocks", upgradeBlock);
  }

})();
</script>
