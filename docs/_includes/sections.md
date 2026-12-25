{%- comment -%}
Section widgets — accordion, tabs, radio, grid, cards.

One family: each renders the `### `-delimited sections of a code block
(via the core parseSections/markdownBody helpers) into a different
layout, activated by IAL:

  ```
  ### First
  body…
  ### Second
  body…
  ```
  {: .accordion }   or  .tabs / .radio / .grid cols="2" / .cards

p.tabs (a link + {: .tabs }) renders the ### sections of another page,
fetched from the repository.

Auto-included by docs/_layouts/default.html.
{%- endcomment -%}

<style>
.lc-tabs { border: 1px solid #ddd; border-radius: 6px; margin: 1em 0; overflow: hidden; }
.lc-tabs .lc-tab-bar { display: flex; background: #f5f5f5; border-bottom: 1px solid #ddd; flex-wrap: wrap; }
.lc-tabs .lc-tab-btn { background: none; border: none; padding: 0.6em 1.2em; cursor: pointer; font-size: 0.95em; color: #555; border-right: 1px solid #ddd; }
.lc-tabs .lc-tab-btn:hover { background: #eaeaea; }
.lc-tabs .lc-tab-btn.active { background: white; color: #0066cc; font-weight: 600; box-shadow: inset 0 -3px 0 #0066cc; }
.lc-tabs .lc-tab-panel { display: none; padding: 1em 1.4em; }
.lc-tabs .lc-tab-panel.active { display: block; }
/* TABS INSIDE A TAB ARE LIGHTER (Michel, 2026-11-21: "go lighter inner tabs",
   on Demo's POC — the app's two tabs, then the brief's three): the outer row
   is the menu, the inner one a section's own choices — no box, no grey bar,
   smaller words, an underline for the open one. */
.lc-tabs .lc-tab-panel .lc-tabs { border: 0; border-radius: 0; margin: 0.4em 0; overflow: visible; }
.lc-tabs .lc-tab-panel .lc-tabs > .lc-tab-bar { background: none; border-bottom: 1px solid #e5e7eb; }
.lc-tabs .lc-tab-panel .lc-tabs > .lc-tab-bar .lc-tab-btn { padding: 0.3em 0.9em 0.35em; font-size: 0.85em; color: #6b7280; border-right: 0; }
.lc-tabs .lc-tab-panel .lc-tabs > .lc-tab-bar .lc-tab-btn:hover { background: none; color: #374151; }
.lc-tabs .lc-tab-panel .lc-tabs > .lc-tab-bar .lc-tab-btn.active { background: none; color: #0066cc; font-weight: 600; box-shadow: inset 0 -2px 0 #0066cc; }
.lc-tabs .lc-tab-panel .lc-tabs > .lc-tab-panel { padding: 0.8em 0 0.2em; }

.lc-accordion { margin: 1em 0; }
.lc-accordion details { border: 1px solid #ddd; border-radius: 6px; margin: 0.4em 0; overflow: hidden; }
.lc-accordion details summary { padding: 0.7em 1em; background: #fbfcfd; cursor: pointer; font-weight: 600; list-style: none; user-select: none; }
.lc-accordion details summary::-webkit-details-marker { display: none; }
/* THE CUE: a bar with no marker reads as a title, not a door. Who could
   guess "Markdown, in one page" unfolds? (Michel, 2026-09-07) — every
   accordion header wears ▸, turning ▾ when open. */
/* THE FOLD, SEEN (Michel, 2026-10-29: "make the accordion arrow more visible
   to show there is something folded there"): a blue triangle at text size,
   not a grey speck — a learner missed a quiz under one */
.lc-accordion > details > summary::before { content: "\25B6"; color: #0066cc; font-size: 0.85em; margin-right: 0.55em; display: inline-block; transition: transform 0.15s; }
.lc-accordion > details[open] > summary::before { transform: rotate(90deg); }
.lc-acc-live { float: right; font-weight: 400; font-size: 0.82em; color: #64748b; margin-left: 1em; }
.lc-accordion details[open] > summary { border-bottom: 1px solid #ddd; background: #f0f6ff; color: #0066cc; }
.lc-accordion details .lc-ac-body { padding: 0.8em 1.2em; }
/* THE QUIET FOLD (Michel, 2026-11-20: "short visible sentence … in gray", the
   rest "visible … only if clicked"): `quiet="true"` — a few grey words, no
   frame. Shut, its text takes no room but STAYS IN THE PAGE, so a reader
   that is not an eye — a screen reader, the learner's own AI assistant —
   still gets it (a shut panel's text is otherwise absent or unrendered:
   Gemini in Chrome saw only the title, same day). */
.lc-acc-quiet { margin: 0.3em 0 0.8em; }
.lc-acc-quiet > details { border: 0; margin: 0; overflow: visible; }
.lc-acc-quiet > details > summary,
.lc-acc-quiet > details[open] > summary { padding: 0; background: none; border: 0; font-weight: 400; font-size: 0.85em; color: #6b7280; display: inline-block; }
.lc-acc-quiet > details > summary::before { color: #6b7280; font-size: 0.7em; margin-right: 0.4em; }
.lc-acc-quiet > .lc-ac-body { color: #4b5563; font-size: 0.9em; padding: 0.3em 0 0.2em 1.1em; border-left: 2px solid #e5e7eb; margin: 0.3em 0; }
.lc-acc-quiet > details:not([open]) + .lc-ac-body { max-height: 0; overflow: hidden; padding-top: 0; padding-bottom: 0; margin: 0; border: 0; }
/* the course's assistance: its handle is a chip in the title line (runner.md) */
.lc-assistance-titled > .lc-acc-quiet { margin: 0; }
.lc-assistance-titled > .lc-acc-quiet > details { display: none; }
.lc-assistance-titled > .lc-acc-quiet > details[open] + .lc-ac-body { margin: 0.2em 0 1em; }
/* right-justified on the title line (Michel, 2026-11-20: "that I would right justify"). The chip
   is as tall as one line of the title, its words centred in it like the tags (2026-11-21: "not
   that well aligned vertically") */
.lc-title-assist { float: right; font-weight: 400; color: #6b7280; cursor: pointer; margin-left: 0.6em; white-space: nowrap; user-select: none; }
.lc-title-assist > span { font-size: 0.42em; vertical-align: middle; }
.lc-title-assist > span::before { content: "\25B8\00a0"; }
.lc-title-assist[aria-expanded="true"] > span::before { content: "\25BE\00a0"; }
.lc-title-assist:hover > span, .lc-title-assist:focus-visible > span { color: #374151; text-decoration: underline; }
@media print { .lc-acc-quiet > details:not([open]) + .lc-ac-body { max-height: none; overflow: visible; } }

/* the SAME accordion, sourced from a heading: the panel wears the heading
   itself, so a folded section keeps the page's typography */
.lc-acc-section > details > summary { display: flex; align-items: baseline; gap: 0.45em; }
.lc-acc-section > details > summary::before { margin-right: 0; }
.lc-acc-section > details > summary > h1, .lc-acc-section > details > summary > h2,
.lc-acc-section > details > summary > h3, .lc-acc-section > details > summary > h4 {
  margin: 0; border: 0; font-size: 1.15em; }

/* 🗂 THE PAGE'S OUTLINE (Michel, 2026-12-22: "the accordions are not that easy to navigate …
   a outline on the left margin, displayable on hover", "Go outline"): a page of three folded
   headings or more shows them as a strip of icons in the left margin, the names on hover, the
   one being read lit. A long page has one too, folded or not (Michel, 2026-12-24: "How about that
   index/navigator for pages?"): five sections or more. Without a mouse or without a margin it is a button above the mode pill. */
.lc-outline { position: fixed; z-index: 900; font-size: .88rem; line-height: 1.2; }
.lc-outline ul { list-style: none; margin: 0; padding: .3em; background: #fff; border: 1px solid #e2e8f0; border-radius: 12px; overflow: hidden auto; max-height: calc(100vh - 200px); }
.lc-outline li { margin: 0; padding: 0; }
.lc-outline li button { display: flex; align-items: center; gap: .55em; width: 100%; min-height: 2.3em; padding: 0 .45em; border: 0; border-radius: 8px; background: none; color: #475569; font: inherit; text-align: left; cursor: pointer; white-space: nowrap; }
.lc-outline li button:hover { background: #f1f5f9; color: #0f172a; }
.lc-outline li button[aria-current] { background: #e6f0ff; color: #0b4f99; font-weight: 600; box-shadow: inset 3px 0 #0066cc; }
.lc-outline button:focus-visible { outline: 2px solid #0066cc; outline-offset: -2px; }
.lc-ol-icon { flex: 0 0 1.5em; text-align: center; font-size: 1.1em; }
.lc-ol-name { overflow: hidden; text-overflow: ellipsis; max-width: 20em; }
.lc-ol-strip { left: .5rem; top: 50%; transform: translateY(-50%); }
.lc-ol-strip .lc-ol-open { display: none; }
.lc-ol-strip:not(:hover):not(:focus-within) .lc-ol-name { max-width: 0; margin-left: -.55em; }
.lc-ol-strip .lc-ol-name { transition: max-width .18s ease; }
.lc-ol-strip:hover ul, .lc-ol-strip:focus-within ul { box-shadow: 0 8px 26px rgba(15,23,42,.18); }
.lc-ol-button { left: .8em; bottom: calc(1.2rem + 56px); }
.lc-ol-button .lc-ol-open { width: 44px; height: 44px; border-radius: 50%; border: 1px solid #d0e3f5; background: #fff; font-size: 1.15em; cursor: pointer; box-shadow: 0 2px 8px rgba(0,0,0,.08); }
.lc-ol-button ul { display: none; position: absolute; left: 0; bottom: 52px; max-width: calc(100vw - 1.6em); box-shadow: 0 8px 26px rgba(15,23,42,.18); }
.lc-ol-button.lc-ol-shown ul { display: block; }
.lc-ol-button li button { min-height: 44px; }
.lc-ol-button .lc-ol-name { max-width: calc(100vw - 6em); }
body.lc-slides-active .lc-outline, body.lc-reel-active .lc-outline, .lc-embed-mode .lc-outline, html.lc-app-mode .lc-outline { display: none; }
.lc-acc-section, .lc-ol-at { scroll-margin-top: 64px; }
.lc-ol-at:focus { outline: none; }
@media print { .lc-outline { display: none; } }
@media (prefers-reduced-motion: reduce) { .lc-ol-strip .lc-ol-name { transition: none; } }

.lc-radio-group { margin: 1em 0; }
.lc-radio-options { margin-bottom: 1em; padding: 0.6em 1em; background: #f5f5f5; border-radius: 6px; display: flex; flex-wrap: wrap; gap: 0.2em 0; }
.lc-radio-options label { margin-right: 1.4em; cursor: pointer; font-weight: 500; }
.lc-radio-options input { margin-right: 0.4em; }
.lc-radio-body { padding: 1em 1.4em; background: white; border: 1px solid #eee; border-left: 3px solid #0066cc; border-radius: 0 6px 6px 0; }
.lc-radio-content { display: none; }
.lc-radio-content.active { display: block; }

.lc-grid { display: grid; gap: 18px; margin: 1em 0; }
.lc-grid .lc-grid-cell { min-width: 0; }
.lc-grid .lc-grid-cell > h3 { margin-top: 0; margin-bottom: 0.6em; font-size: 1em; color: #666; text-transform: uppercase; letter-spacing: 0.05em; }

.lc-cards { display: grid; gap: 18px; margin: 1em 0; }
.lc-cards .lc-card { border: 1px solid #e0e0e0; border-radius: 8px; padding: 1.2em 1.4em; background: white; transition: transform 0.15s, box-shadow 0.15s; }
.lc-cards .lc-card:hover { transform: translateY(-3px); box-shadow: 0 6px 20px rgba(0,0,0,0.08); border-color: #0066cc; }
.lc-cards .lc-card h3 { margin-top: 0; margin-bottom: 0.5em; font-size: 1.1em; color: #222; }
.lc-cards .lc-card p { margin: 0 0 0.6em; color: #555; line-height: 1.45; }
.lc-cards .lc-card p:last-child { margin-bottom: 0; }
.lc-cards .lc-card a { color: #0066cc; text-decoration: none; font-weight: 500; }
.lc-cards .lc-card a:hover { text-decoration: underline; }

@media (max-width: 700px) { .lc-cards { grid-template-columns: repeat(2, 1fr) !important; } }
@media (max-width: 480px) { .lc-cards { grid-template-columns: 1fr !important; } }
</style>

<script>
(function () {
  if (window._lcSectionsReady) return;
  window._lcSectionsReady = true;

  var _lcSiteRepo = {{ site.github.repository_nwo | default: "" | jsonify }};

  /* shared helpers from code_chrome.md (parsed earlier — topbar include) */
  var escapeHtml    = window.lcEscapeHtml;
  var loadMarked    = window.lcLoadMarked;
  var parseSections = window.lcParseSections;
  var markdownBody  = window.lcMarkdownBody;

  function upgradeAccordion(el) {
    var sections = parseSections(el);
    if (!sections.length) return;
    var wrap = document.createElement("div");
    wrap.className = "lc-accordion";
    /* AN ID THE AUTHOR GAVE IS AN ADDRESS (Michel, 2026-08-13: "you can
       define ids and use them in the avatar's script"). Without it a tour can
       only find a panel by matching the words in its summary — which breaks
       the day the wording changes. `{: .accordion #author }` + `at: author`
       now points at this group, and do: open/close acts on its panels. */
    if (el.id) { wrap.id = el.id; wrap.setAttribute("data-lc-id", el.id); }
    var quiet = String(el.getAttribute("quiet") || "").toLowerCase() === "true";
    if (quiet) wrap.className += " lc-acc-quiet";
    sections.forEach(function(s) {
      /* A PANEL IS LAZY UNLESS ITS AUTHOR SAYS OTHERWISE — and that is not
         an accident: this component page folds a Three.js hive away
         precisely so the page stays light, and eager-rendering everything
         built it at load (2026-09-02). A "!" on the label renders the body
         at once, still shut, for the sections that hold something the page
         must be able to reach — a form, a runner, a proof. Heading panels
         keep their content alive by nature: they ARE the page. */
      var eager = s.label.charAt(0) === "!";
      var label = eager ? s.label.slice(1).trim() : s.label;
      if (quiet) eager = true;   /* its text is in the page from the start */
      var d = document.createElement("details");
      var sum = document.createElement("summary");
      sum.textContent = label;
      var live = document.createElement("span");
      live.className = "lc-acc-live";
      sum.appendChild(live);
      var body = document.createElement("div");
      body.className = "lc-ac-body";
      if (eager) body.setAttribute("data-lc-eager", "1");   /* built with the page: its proofs tag the page (feature.md) */
      d.appendChild(sum);
      d.appendChild(body);
      function render() {
        if (body.dataset.lcReady) return;
        body.dataset.lcReady = "1";
        loadMarked(function() {
          body.innerHTML = markdownBody(s.body);
          window.lcScanElement(body); /* IAL + full upgrade pipeline */
          if (window.lcCellsRescan) window.lcCellsRescan();  /* its cells too */
          /* mirror live counters into the summary: any element in the body
             with data-acc-summary shows its value in the title, visible
             even when the section is shut */
          var sync = function() {
            var parts = [];
            body.querySelectorAll("[data-acc-summary]").forEach(function(n) {
              var v = n.getAttribute("data-acc-summary");
              if (v) parts.push(v);
            });
            live.textContent = parts.length ? parts.join("  ·  ") : "";
          };
          try {
            new MutationObserver(sync).observe(body, {
              subtree: true, childList: true,
              attributes: true, attributeFilter: ["data-acc-summary"]
            });
          } catch (e) {}
          sync();
        });
      }
      d.addEventListener("toggle", function() { if (d.open) render(); });
      if (eager) render();
      wrap.appendChild(d);
      if (quiet) {
        /* the body sits BESIDE the panel, not inside it: the browser does not
           render what a shut panel holds, and unrendered text reaches no reader */
        wrap.appendChild(body);
      }
    });
    el.parentNode.replaceChild(wrap, el);
  }

  /* THE SAME ACCORDION, SOURCED FROM A HEADING — `{: .accordion }` on the
     line under a `## Title` (Michel, 2026-08-31: "an accordion for each of
     the sections, keep the desk open" — and, the day after: no new component
     type for it, the accordion IS the instrument). Everything down to the
     next heading of the same or higher level moves into the panel; the
     heading itself becomes the summary, so the page keeps its typography,
     its id and its anchor. `open="true"` starts it unfolded. The content is
     MOVED, never re-rendered: what a section holds still exists — and still
     runs — while the panel is shut. */
  var HEAD_SEL = "h1.accordion, h2.accordion, h3.accordion, h4.accordion";

  function upgradeAccordionHeading(h) {
    if (h.dataset.lcSection) return;
    h.dataset.lcSection = "1";
    var level = parseInt(h.tagName.slice(1), 10);
    var wrap = document.createElement("div");
    wrap.className = "lc-accordion lc-acc-section";
    /* AN ID AN AUTHOR CHOSE IS AN ADDRESS; a slug kramdown made is not.
       Every heading carries an id, and those auto-slugs are hyphenated —
       publishing them as component ids broke the page's own rule that ids
       are Python identifiers (c4_gating, 2026-08-31). So the pythonistic
       ones — `{: .accordion #try_it }` — become the panel's component id,
       and a proof addresses it as self.page.try_it with no selector in
       sight (Michel, 2026-09-01: no JS in Python, features included). The
       rest stay plain furniture, addressable by their anchor. */
    if (h.id) {
      wrap.setAttribute("data-section", h.id);
      if (/^[A-Za-z_][A-Za-z0-9_]*$/.test(h.id)) {
        wrap.id = h.id;
        wrap.setAttribute("data-lc-id", h.id);
      }
    }
    var d = document.createElement("details");
    if (String(h.getAttribute("open") || "").toLowerCase() === "true") d.open = true;
    var sum = document.createElement("summary");
    var body = document.createElement("div");
    body.className = "lc-ac-body";
    d.appendChild(sum);
    d.appendChild(body);
    wrap.appendChild(d);
    h.parentNode.insertBefore(wrap, h);
    var n = wrap.nextSibling;
    while (n) {
      var nx = n.nextSibling;
      if (n !== h && n.nodeType === 1 && /^H[1-6]$/.test(n.tagName)
          && parseInt(n.tagName.slice(1), 10) <= level) break;
      (n === h ? sum : body).appendChild(n);
      n = nx;
    }
    outlineSoon();
  }

  /* 🗂 the outline: the page's own sections, folded headings and plain ## ones — not one inside
     another section, a tab, a pad's preview or a page shown in a window */
  var OL_MIN = 3, OL_LONG = 5, olH2 = document.getElementsByTagName("h2"), olCount = -1, olSaid = "", olT = null, olNav = null, olSecs = [], olTick = false;
  function outlineSoon() { clearTimeout(olT); olT = setTimeout(outline, 200); }
  function outlineSections() {
    var own = function (w) { return w.offsetParent !== null && !w.parentNode.closest(".lc-accordion, .lc-tabs, .lc-mdpad, .lc-runner-win, .lc-behind-pane"); };
    var folded = Array.prototype.filter.call(document.querySelectorAll("main .lc-acc-section"), own);
    /* the plain ones: the ## that stand side by side in the page's text, wherever its text is */
    var plain = Array.prototype.filter.call(document.querySelectorAll("main h2:not(.accordion)"), own), homes = [];
    plain.forEach(function (h) {
      var at = h.parentNode; while (at.classList.contains("lc-slide")) at = at.parentNode;   /* each ## is wrapped as a slide */
      var k = homes.filter(function (x) { return x.at === at; })[0]; if (k) k.of.push(h); else homes.push({ at: at, of: [h] });
    });
    homes.sort(function (a, b) { return b.of.length - a.of.length; });
    var all = folded.concat(homes.length ? homes[0].of : []);
    if (folded.length < OL_MIN && all.length < OL_LONG) return [];
    return all.sort(function (a, b) { return a.compareDocumentPosition(b) & 4 ? -1 : 1; });
  }
  function outline() {
    /* slides and the reel hide what is not on stage: the page is the same one after them */
    if (document.body.classList.contains("lc-slides-active") || document.body.classList.contains("lc-reel-active")) return;
    var secs = outlineSections(), said = secs.map(function (w) { return w.textContent.slice(0, 60); }).join("|");
    if (olNav && said === olSaid && secs.length === olSecs.length && secs.every(function (w, i) { return w === olSecs[i]; })) return;
    olSecs = secs; olSaid = said;
    if (olNav) { olNav.remove(); olNav = null; }
    if (!olSecs.length) return;
    olNav = document.createElement("nav");
    olNav.setAttribute("aria-label", "the page's sections");
    olNav.className = "lc-outline";
    var open = document.createElement("button");
    open.type = "button"; open.className = "lc-ol-open"; open.textContent = "🗂";
    open.title = "the page's sections"; open.setAttribute("aria-label", "the page's sections"); open.setAttribute("aria-expanded", "false");
    var ul = document.createElement("ul");
    olSecs.forEach(function (w, i) {
      var h = w.querySelector(":scope > details > summary > h1, :scope > details > summary > h2, :scope > details > summary > h3, :scope > details > summary > h4");
      if (/^H/.test(w.tagName)) { h = w; w.classList.add("lc-ol-at"); }
      var text = ((h || w.querySelector("summary")).textContent || "").replace(/\s+/g, " ").trim();
      /* its own emoji is its icon; else its number, else its first letter */
      var m = /\p{Extended_Pictographic}(?:\uFE0F|\p{Emoji_Modifier}|\u200D\p{Extended_Pictographic})*/u.exec(text) || /^[^\p{L}\p{N}\s"'“‘«(`]+(?=\s)/u.exec(text);   /* ☷ ▥ are icons too */
      var name = m ? (text.slice(0, m.index) + text.slice(m.index + m[0].length)).replace(/\s+/g, " ").trim() : text;
      var li = document.createElement("li"), b = document.createElement("button"), ic = document.createElement("span"), nm = document.createElement("span");
      ic.className = "lc-ol-icon"; ic.setAttribute("aria-hidden", "true"); ic.textContent = m ? m[0] : (/^\d+/.exec(text) || [text.charAt(0)])[0];
      nm.className = "lc-ol-name"; nm.textContent = name || text;
      b.type = "button"; b.setAttribute("aria-label", name || text); b.appendChild(ic); b.appendChild(nm);
      b.addEventListener("click", function () { goTo(w); });
      li.appendChild(b); ul.appendChild(li);
    });
    olNav.appendChild(open); olNav.appendChild(ul);
    open.addEventListener("click", function () { shown(!olNav.classList.contains("lc-ol-shown")); });
    olNav.addEventListener("keydown", function (e) { if (e.key === "Escape") { shown(false); if (document.activeElement) document.activeElement.blur(); } });
    document.body.appendChild(olNav);
    outlineShape(); outlineCurrent();
  }
  function shown(on) {
    if (!olNav) return;
    olNav.classList.toggle("lc-ol-shown", on);
    olNav.querySelector(".lc-ol-open").setAttribute("aria-expanded", String(on));
  }
  /* a strip where a mouse can hover it and the margin has room for it, a button elsewhere */
  function outlineShape() {
    if (!olNav || !olSecs[0]) return;
    var strip = olSecs[0].getBoundingClientRect().left >= 64 && (!window.matchMedia || window.matchMedia("(hover: hover)").matches);
    olNav.classList.toggle("lc-ol-strip", strip);
    olNav.classList.toggle("lc-ol-button", !strip);
  }
  function outlineCurrent() {
    olTick = false;
    if (!olNav) return;
    if (olSecs.some(function (w) { return !w.isConnected; })) { outlineSoon(); return; }
    var at = 0, line = window.innerHeight * 0.4;
    olSecs.forEach(function (w, i) { if (w.getBoundingClientRect().top <= line) at = i; });
    /* the foot of the page: a short last section never climbs to the line */
    if (window.scrollY > 0 && window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 4
        && olSecs[olSecs.length - 1].getBoundingClientRect().top < window.innerHeight) at = olSecs.length - 1;
    if (olAsked && olAsked.isConnected) at = olSecs.indexOf(olAsked);
    olNav.querySelectorAll("li button").forEach(function (b, i) {
      if (i === at) b.setAttribute("aria-current", "true"); else b.removeAttribute("aria-current");
    });
    /* a long list keeps the one being read in sight, unless the reader is in it */
    var ul = olNav.querySelector("ul"), on = ul.querySelector("[aria-current]");
    if (on && !olNav.matches(":hover") && ul.scrollHeight > ul.clientHeight) ul.scrollTop = on.offsetTop - ul.clientHeight / 2;
  }
  /* the section just asked for stays the lit one until the reader scrolls by themselves */
  var olAsked = null;
  function goTo(w) {
    if (!w.isConnected) { outlineSoon(); return; }
    var d = w.querySelector(":scope > details"), sum = d && d.querySelector("summary");
    if (d) d.open = true;
    shown(false);
    olAsked = w;
    if (!sum) { w.setAttribute("tabindex", "-1"); sum = w; }
    if (sum) sum.focus({ preventScroll: true });   /* the keyboard goes on from there, and the names fold back */
    w.scrollIntoView({ block: "start", behavior: window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
    outlineCurrent();
  }
  ["wheel", "touchmove", "keydown"].forEach(function (ev) {
    window.addEventListener(ev, function (e) { if (olAsked && !(olNav && olNav.contains(e.target))) olAsked = null; }, { passive: true });
  });
  window.addEventListener("scroll", function () { if (olNav && !olTick) { olTick = true; requestAnimationFrame(outlineCurrent); } }, { passive: true });
  window.addEventListener("resize", function () { outlineShape(); });
  document.addEventListener("click", function (e) { if (olNav && !olNav.contains(e.target)) shown(false); });
  outlineSoon();
  /* a page replaced by another (the runner): its outline goes with it */
  if (window.MutationObserver && document.querySelector("main"))
    new MutationObserver(function () {
      if (olSecs.length && !olSecs[0].isConnected) { olSecs = []; outlineSoon(); }
      else if (olH2.length !== olCount) { olCount = olH2.length; outlineSoon(); }
    })
      .observe(document.querySelector("main"), { childList: true, subtree: true });

  function upgradeTabsInline(el) {
    var sections = parseSections(el);
    if (!sections.length) return;
    var gid = el.id || ("lc-ti-" + Math.random().toString(36).slice(2, 7));
    loadMarked(function() {
      var bar = sections.map(function(s, i){
        return "<button class=\"lc-tab-btn" + (i===0?" active":"") + "\" data-tab=\"" + gid + "-" + i + "\">" + s.label + "</button>";
      }).join("");
      var panels = sections.map(function(s, i){
        return "<div id=\"" + gid + "-" + i + "\" class=\"lc-tab-panel" + (i===0?" active":"") + "\">" + markdownBody(s.body) + "</div>";
      }).join("");
      var wrap = document.createElement("div");
      wrap.className = "lc-tabs";
      /* an id the author gave is an address: a tour's at: and the open verb
         reach this menu by it ({: .tabs #menu }) */
      if (el.id) { wrap.id = el.id; wrap.setAttribute("data-lc-id", el.id); }
      wrap.innerHTML = "<div class=\"lc-tab-bar\">" + bar + "</div>" + panels;
      /* A PANEL'S COMPONENTS COME ALIVE WHEN IT OPENS (Michel, 2026-10-25:
         an app of three tabs, each embedding module 00's apps — the runner
         lines stayed text). Same pipeline as an accordion panel, and lazy
         like one: the first tab at once, the others on their first click,
         so a map or a chart is drawn at its real size, never while hidden. */
      var scanPanel = function (panel) {
        if (!panel || panel.dataset.lcReady || !window.lcScanElement) return;
        panel.dataset.lcReady = "1";
        window.lcScanElement(panel);
        if (window.lcCellsRescan) window.lcCellsRescan();
      };
      var panelOf = function (b) { return wrap.querySelector("#" + (window.CSS && CSS.escape ? CSS.escape(b.dataset.tab) : b.dataset.tab)); };
      /* the bar is held, not looked up: an app moves it into its own top
         bar (or a phone's thumb bar), and its buttons must still switch */
      var tabBar = wrap.querySelector(".lc-tab-bar");
      wrap._lcTabBar = tabBar;   /* the open verb finds the buttons wherever the bar went */
      tabBar.querySelectorAll(".lc-tab-btn").forEach(function(b){
        b.addEventListener("click", function(){
          tabBar.querySelectorAll(".lc-tab-btn").forEach(function(x){x.classList.remove("active");});
          wrap.querySelectorAll(".lc-tab-panel").forEach(function(x){x.classList.remove("active");});
          b.classList.add("active");
          var panel = panelOf(b);
          if (document.documentElement.classList.contains("lc-app-mode")) window.scrollTo(0, 0);
          panel.classList.add("active");
          scanPanel(panel);
        });
      });
      el.parentNode.replaceChild(wrap, el);
      scanPanel(wrap.querySelector(".lc-tab-panel.active"));
    });
  }

  function upgradeTabsFile(el) {
    if (el.dataset.lcUpgraded) return;
    el.dataset.lcUpgraded = "1";
    var a = el.querySelector("a");
    if (!a) return;
    /* repo path: strip any healed project base (lcRebase rewrites root-absolute
       hrefs for navigation — they are not repo paths under /lightcodelab) */
    var _tfRaw = el.getAttribute("path") || a.getAttribute("href") || "";
    if (window.lcBase && _tfRaw.indexOf(window.lcBase + "/") === 0) _tfRaw = _tfRaw.slice(window.lcBase.length);
    var filePath = _tfRaw.replace(/^\/+|\/+$/g, "");
    var gid = el.getAttribute("id") || ("lc-tf-" + Math.random().toString(36).slice(2, 7));
    var placeholder = document.createElement("div");
    placeholder.innerHTML = "<div style='padding:1em;color:#888'>⏳ Loading tabs…</div>";
    el.parentNode.replaceChild(placeholder, el);
    /* The Pages site serves every page's raw .md — works anonymously on the
       private lab, where raw.githubusercontent 404s without auth. Same-origin
       first; raw stays as a freshness fallback for public repos. */
    var localUrl = "/" + filePath + ".md";
    if (window.lcHref) localUrl = window.lcHref(localUrl);
    var rawUrl = "https://raw.githubusercontent.com/" + _lcSiteRepo + "/main/docs/" + filePath + ".md";
    fetch(localUrl)
      .then(function(r) {
        if (r.ok) return r.text();
        if (!_lcSiteRepo) throw new Error("File not found: " + filePath + ".md");
        return fetch(rawUrl).then(function(r2) { if (!r2.ok) throw new Error("File not found: " + filePath + ".md"); return r2.text(); });
      })
      .then(function(text) {
        var lines = text.split("\n");
        var i = 0;
        if (lines[0] && lines[0].trim() === "---") {
          i = 1;
          while (i < lines.length && lines[i].trim() !== "---") i++;
          i++;
        }
        var body = lines.slice(i).join("\n");
        var sections = body.split(/\n(?=### )/).map(function(s) {
          var sl = s.split("\n");
          return { label: sl[0].replace(/^###\s*/, "").trim(), body: sl.slice(1).join("\n").trim() };
        }).filter(function(s) { return s.label; });
        if (!sections.length) {
          placeholder.innerHTML = "<div class='lc-tabs' style='padding:1em;color:#c00'>⚠️ No ### sections found in " + escapeHtml(filePath) + ".md</div>";
          return;
        }
        loadMarked(function() {
          var bar = sections.map(function(s, i) {
            return "<button class=\"lc-tab-btn" + (i===0?" active":"") + "\" data-tab=\"" + gid + "-" + i + "\">" + escapeHtml(s.label) + "</button>";
          }).join("");
          var panels = sections.map(function(s, i) {
            return "<div id=\"" + gid + "-" + i + "\" class=\"lc-tab-panel" + (i===0?" active":"") + "\">" + (window.lcInlineIAL || function (h) { return h; })(marked.parse(s.body)) + "</div>";
          }).join("");
          var wrap = document.createElement("div");
          wrap.className = "lc-tabs";
          wrap.innerHTML = "<div class=\"lc-tab-bar\">" + bar + "</div>" + panels;
          wrap.querySelectorAll(".lc-tab-btn").forEach(function(b) {
            b.addEventListener("click", function() {
              wrap.querySelectorAll(".lc-tab-btn").forEach(function(x) { x.classList.remove("active"); });
              wrap.querySelectorAll(".lc-tab-panel").forEach(function(x) { x.classList.remove("active"); });
              b.classList.add("active");
              document.getElementById(b.dataset.tab).classList.add("active");
            });
          });
          placeholder.parentNode.replaceChild(wrap, placeholder);
        });
      })
      .catch(function(e) {
        placeholder.innerHTML = "<div class='lc-tabs' style='padding:1em;color:#c00'>⚠️ " + escapeHtml(e.message) + "</div>";
      });
  }

  function upgradeRadio(el) {
    var sections = parseSections(el);
    if (!sections.length) return;
    var gid = el.id || ("lc-rg-" + Math.random().toString(36).slice(2, 7));
    loadMarked(function() {
      var radios = sections.map(function(s, i){
        return "<label><input type=\"radio\" name=\"" + gid + "\" data-target=\"" + gid + "-" + i + "\"" + (i===0?" checked":"") + "> " + s.label + "</label>";
      }).join("");
      var panels = sections.map(function(s, i){
        return "<div id=\"" + gid + "-" + i + "\" class=\"lc-radio-content" + (i===0?" active":"") + "\">" + markdownBody(s.body) + "</div>";
      }).join("");
      var wrap = document.createElement("div");
      wrap.className = "lc-radio-group";
      wrap.innerHTML = "<div class=\"lc-radio-options\">" + radios + "</div><div class=\"lc-radio-body\">" + panels + "</div>";
      wrap.querySelectorAll("input[type=radio]").forEach(function(r){
        r.addEventListener("change", function(){
          wrap.querySelectorAll(".lc-radio-content").forEach(function(x){x.classList.remove("active");});
          document.getElementById(r.dataset.target).classList.add("active");
        });
      });
      el.parentNode.replaceChild(wrap, el);
    });
  }

  function upgradeGrid(el) {
    var sections = parseSections(el);
    if (!sections.length) return;
    var cols = el.getAttribute("cols") || "auto";
    var gap = el.getAttribute("gap") || "18";
    var hideHeadings = el.getAttribute("headings") === "hide";
    var tpl = cols === "auto" ? "repeat(auto-fit,minmax(280px,1fr))" : "repeat(" + cols + ",1fr)";
    loadMarked(function() {
      var cells = sections.map(function(s){
        var h = hideHeadings ? "" : "<h3>" + s.label + "</h3>";
        return "<div class=\"lc-grid-cell\">" + h + markdownBody(s.body) + "</div>";
      }).join("");
      var wrap = document.createElement("div");
      wrap.className = "lc-grid";
      wrap.style.gridTemplateColumns = tpl;
      wrap.style.gap = gap + "px";
      wrap.innerHTML = cells;
      el.parentNode.replaceChild(wrap, el);
    });
  }


  function upgradeCards(el) {
    var sections = parseSections(el);
    if (!sections.length) return;
    var cols = el.getAttribute("cols") || "auto";
    var gap = el.getAttribute("gap") || "18";
    var colStyle = cols === "auto"
      ? "repeat(auto-fit, minmax(240px, 1fr))"
      : "repeat(" + cols + ", 1fr)";
    var wrap = document.createElement("div");
    wrap.className = "lc-cards";
    wrap.style.gridTemplateColumns = colStyle;
    wrap.style.gap = gap + "px";
    el.parentNode.replaceChild(wrap, el);
    loadMarked(function() {
      wrap.innerHTML = sections.map(function(s) {
        return "<div class=\"lc-card\"><h3>" + s.label + "</h3>" + markdownBody(s.body) + "</div>";
      }).join("");
    });
  }

  /* ── boot ────────────────────────────────────────────── */
  /* code_chrome.md (loaded first, via topbar) provides the scan registry. */

  if (window.lcRegisterUpgrader) {
    window.lcRegisterUpgrader(".highlighter-rouge.accordion, pre.accordion", upgradeAccordion);
    window.lcRegisterUpgrader(".highlighter-rouge.tabs, pre.tabs", upgradeTabsInline);
    window.lcRegisterUpgrader("p.tabs", upgradeTabsFile);
    window.lcRegisterUpgrader(".highlighter-rouge.radio, pre.radio", upgradeRadio);
    window.lcRegisterUpgrader(".highlighter-rouge.grid, pre.grid", upgradeGrid);
    window.lcRegisterUpgrader(".highlighter-rouge.cards, pre.cards", upgradeCards);
    window.lcRegisterUpgrader(HEAD_SEL, upgradeAccordionHeading);
  }
  /* panel the sections BEFORE the heavy components paint — a diagram or a
     grid that first measures itself inside a shut panel measures zero. This
     include parses after <main>, so the page's headings are already here. */
  document.querySelectorAll(HEAD_SEL).forEach(function (h) {
    try { upgradeAccordionHeading(h); } catch (e) {}
  });

})();
</script>
