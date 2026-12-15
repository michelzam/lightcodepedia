{%- comment -%}
X-ray edit — hover (or tap) any part of the page: its "ghost" outline appears
with a ⚙️ badge on the corner. Click the gear to edit that block in a modal.
Works for EVERY top-level markdown block (paragraphs, headings, lists, code)
and for components (knobs + content, re-rendered live). Nothing is saved —
"Keep changes" leads to account creation, which is the whole incentive; reload
loses everything. A component's editable source comes from window.lcSourceOf
(code_chrome); a plain block is edited in place. Auto-included by default.html.
{%- endcomment -%}

<style>
#lcx-ghost { position: fixed; z-index: 99995; display: none; pointer-events: none;
  border: 1.5px dashed rgba(0,102,204,.55); border-radius: 6px; background: rgba(0,102,204,.06); }
#lcx-gear { position: fixed; z-index: 100001; display: none; width: 26px; height: 26px; padding: 0;
  border-radius: 50%; border: 1px solid #0066cc; background: #fff;
  box-shadow: 0 2px 8px rgba(0,0,0,.22); cursor: pointer; font-size: 14px; line-height: 24px; text-align: center; }
#lcx-gear:hover { background: #eef4ff; }
/* resizable, and the CONTENT follows: drag the corner and the text field
   takes every pixel the header and the button bar do not need — a taller
   box that still showed a 120px slot was the wrong kind of resizable. */
#lcx-edit { width: min(560px, 92vw); height: 60vh; max-height: 90vh; max-width: 96vw;
  overflow: hidden; padding: 0;
  border: none; border-radius: 12px; box-shadow: 0 18px 60px rgba(0,0,0,.32);
  resize: both; min-width: 320px; min-height: 240px; }
#lcx-edit[open] { display: flex; flex-direction: column; }
#lcx-edit h4, #lcx-edit .lcx-bar { flex: none; }
#lcx-edit::backdrop { background: rgba(15,23,42,.35); }
#lcx-edit h4 { margin: 0; padding: .7em 1em; background: #f3f4f6; border-bottom: 1px solid #e5e7eb;
  font-family: ui-monospace, Menlo, monospace; font-size: .9em; }
#lcx-edit .lcx-body { padding: .8em 1em; flex: 1 1 auto; overflow: auto;
  display: flex; flex-direction: column; min-height: 0; }
#lcx-edit label { display: block; color: #555; font-size: .8em; margin: .7em 0 .18em; }
#lcx-edit input, #lcx-edit textarea { width: 100%; box-sizing: border-box; padding: .45em .6em;
  border: 1px solid #cbd5e1; border-radius: 6px; font: inherit; }
#lcx-edit input[type=checkbox] { width: auto; height: 1.35em; margin: .2em 0; }
/* the editable content is a dark "workshop" surface — same as the page
   editor's Content/Raw field, so every text editor reads consistently */
#lcx-edit textarea { font-family: ui-monospace, Menlo, monospace; min-height: 120px;
  flex: 1 1 auto; resize: none;      /* the DIALOG is the handle now */
  background: #1e1e2e; color: #cdd6f4; caret-color: #89b4fa; border-color: #45475a; }
#lcx-edit textarea::placeholder { color: #6c7086; }
#lcx-edit .lcx-bar { display: flex; gap: .55em; padding: .7em 1em; border-top: 1px solid #e5e7eb; background: #fafafa; }
#lcx-edit button { font: inherit; padding: .45em .9em; border-radius: 7px; border: 1px solid #cbd5e1; background: #fff; cursor: pointer; }
#lcx-edit .lcx-apply { background: #0066cc; color: #fff; border-color: #0066cc; }
#lcx-edit .lcx-keep { color: #166534; background: #dcfce7; border-color: #86efac; margin-left: auto; }
#lcx-edit .lcx-tabs { display: flex; gap: .4em; padding: .55em 1em 0; background: #f3f4f6; }
#lcx-edit .lcx-tabs[hidden] { display: none; }  /* display:flex must not out-rank hidden */
/* the panes must pass the body's flex column straight through, or the
   resize-corner contract breaks: a taller box must grow the text field */
#lcx-pane-edit, #lcx-pane-notes { display: flex; flex-direction: column; flex: 1 1 auto; min-height: 0; }
#lcx-pane-edit[hidden], #lcx-pane-notes[hidden] { display: none; }
#lcx-edit .lcx-tab { border: 1px solid #cbd5e1; border-bottom: none; border-radius: 7px 7px 0 0;
  background: #e5e7eb; padding: .35em .85em; font: inherit; cursor: pointer; }
#lcx-edit .lcx-tab-on { background: #fff; font-weight: 600; }
#lcx-pane-notes textarea { background: #fffbeb; color: #1f2937; caret-color: #92400e; border-color: #fcd34d; }
/* a block the reader has annotated wears its mark — but only while the
   x-ray is looking; the page reads clean otherwise.
   IN THE LEFT MARGIN (Michel, 2026-08-06): prose is left-justified, so the
   left edge is the one a reader's eye already follows down the page, and a
   mark there reads as a margin mark instead of decoration on the text.
   And the mark is 👁️‍🗨️ — "there is something to see here" — not a speech
   bubble, which suggested somebody had said something.

   HOW, without breaking the older rule. The mark must stay INSIDE the
   block's own box: at left:100% it vanished for a whole release, because a
   pseudo-element past the edge is clipped by any ancestor that scrolls
   (.markdown-body pre has overflow-x:auto) and runs off a narrow column.
   So the x-ray RESERVES a gutter on every top-level block while the deco is
   on, and the mark sits at left:0 inside that gutter — visually in the
   margin, structurally inside the box.
   The gutter goes on the ANNOTATED block, not on every block: a render wraps
   its content in slide sections, so "> *" reached the sections and padded
   nothing a reader sees. Only noted blocks shift, only in x-ray mode, and the
   shift is what makes room for the mark. */
/* VIOLET, and only in the margin (Michel, 2026-08-11). Amber is the
   platform's "the lesson's copy" colour and the notes pane already wears
   it; a violet gutter says "this is the margin, not the page" at a glance,
   and no other mark on a lesson uses it. */
body.lc-xray-deco .lc-noted { position: relative; padding-left: 1.5em;
  box-shadow: inset 2px 0 0 rgba(139, 92, 246, 0.45); border-radius: 2px; }
body.lc-xray-deco .lc-noted::after { content: "👁️‍🗨️"; position: absolute;
  top: 0.05em; left: 0.25em; font-size: .85em; opacity: .95;
  filter: drop-shadow(0 0 0.4px #7c3aed);
  pointer-events: none; }
/* the margin's lost property office: notes whose block is gone — the anchor
   is the block's first words, so rewriting the prose orphans its note. They
   would otherwise be invisible AND unreachable, with the text still sitting
   in the file (Michel, 2026-08-06). */
#lcx-lost { margin: 0 0 1.2em; border: 1px solid #fcd34d; background: #fffbeb;
  border-radius: 8px; padding: 0.7em 0.9em; font-size: 0.9em; }
#lcx-lost h4 { margin: 0 0 0.5em; font-size: 0.95em; color: #92400e; }
#lcx-lost details { margin: 0.35em 0; }
#lcx-lost summary { cursor: pointer; color: #92400e; }
#lcx-lost pre { white-space: pre-wrap; background: #fff; border: 1px solid #fde68a;
  border-radius: 6px; padding: 0.5em 0.7em; margin: 0.4em 0 0; font-size: 0.9em; }
#lcx-build { font: 500 0.72em ui-monospace, SFMono-Regular, Menlo, monospace;
  color: var(--lc-ink-mute, #6b7280); margin: -0.4em 0 0.6em; user-select: all; }
#lcx-toast { position: fixed; top: 1em; left: 50%; transform: translateX(-50%);
  padding: 0.55em 1.1em; border-radius: 6px; font-size: 0.88em; font-weight: 500; color: #fff;
  z-index: 100002; display: none; box-shadow: 0 3px 10px rgba(0,0,0,0.15); pointer-events: none; }
</style>

<div id="lcx-ghost"></div>
<button id="lcx-gear" title="Edit this ✎" aria-label="Edit this block">⚙️</button>
<dialog id="lcx-edit">
  <h4 id="lcx-edit-title">Edit</h4>
  {%- comment -%}
  The engine's build, where an AUTHOR can read it. Michel, 2026-08-06: "I never
  check the javascript!!!! Only md with IAL, python, yaml, csv" — and he was
  right to object. Twice now we have argued about whether a fix was live, and
  the only answer I had was "look in the page source", which is not an author's
  job and not an author's language. Now the panel he opens every day says which
  build he is looking at: if it does not match what was pushed, the site has not
  published yet or the browser is holding an old page, and nobody has to guess.
  build_revision is set by GitHub Pages; empty locally, hence "dev".
  {%- endcomment -%}
  <div id="lcx-build" title="Which engine build this page is running">⚙️ engine {{ site.github.build_revision | default: "dev" | slice: 0, 7 }}</div>
  <div class="lcx-tabs" id="lcx-tabs" hidden>
    <button type="button" class="lcx-tab lcx-tab-on" id="lcx-tab-edit">✏️ block</button>
    <button type="button" class="lcx-tab" id="lcx-tab-notes">👁️‍🗨️ my notes</button>
  </div>
  <div class="lcx-body" id="lcx-edit-body"></div>
  <div class="lcx-bar">
    <button type="button" class="lcx-apply" id="lcx-apply">Apply</button>
    <button type="button" id="lcx-close">Close</button>
    <button type="button" class="lcx-keep" id="lcx-keep" title="Save — commits to your repo when connected">💾 Save</button>
    <button type="button" class="lcx-keep" id="lcx-note-send" hidden title="Keep this note in your bench">💾 Keep note</button>
  </div>
</dialog>
<div id="lcx-toast"></div>

<script>
(function () {
  if (window._lcxEditReady) return; window._lcxEditReady = true;
  var MAIN, ghost, gear, dlg, hideT = null, ghostEl = null;
  var curEl = null, curId = "", curSnap = "", isComponent = false;

  var FRIENDLY = { P: "text", H1: "heading", H2: "heading", H3: "heading", H4: "heading", H5: "heading", H6: "heading",
    LI: "list item", PRE: "code", BLOCKQUOTE: "quote", FIGURE: "figure", TABLE: "table", DT: "term", DD: "definition" };

  function parseSrc(html) { var t = document.createElement("div"); t.innerHTML = html; return t.firstElementChild; }
  // Render a knob as the control its value implies: bool → checkbox,
  // int/float → number (step from the decimals), everything else → text.
  function knobInput(name, value) {
    var v = (value || "").trim(), inp;
    if (/^(true|false)$/i.test(v)) {
      inp = document.createElement("input"); inp.type = "checkbox"; inp.checked = /^true$/i.test(v);
    } else if (/^-?\d+$/.test(v)) {
      inp = document.createElement("input"); inp.type = "number"; inp.step = "1"; inp.value = v; inp.inputMode = "numeric";
    } else if (/^-?\d*\.\d+$/.test(v)) {
      inp = document.createElement("input"); inp.type = "number"; inp.value = v; inp.inputMode = "decimal";
      inp.step = String(1 / Math.pow(10, v.split(".")[1].length));
    } else {
      inp = document.createElement("input"); inp.type = "text"; inp.value = value;
    }
    inp.setAttribute("data-knob", name);
    inp.dataset.orig = v;   // remembered so Keep knows whether knobs changed
    return inp;
  }
  function openDlg() { if (dlg.open) return; if (dlg.showModal) dlg.showModal(); else dlg.setAttribute("open", ""); }
  function closeDlg() { if (dlg.close) dlg.close(); else dlg.removeAttribute("open"); }
  // Fire on pointerdown (not click): a tap that dismisses the on-screen keyboard
  // shifts the layout, so the follow-up click can miss the button entirely.
  function onTap(btn, fn) {
    var lock = false;
    function run(e) { if (lock) return; lock = true; setTimeout(function () { lock = false; }, 400);
      e.preventDefault(); e.stopPropagation(); fn(); }
    btn.addEventListener("pointerdown", run);
    btn.addEventListener("click", run);   // fallback for engines without pointer events
  }

  // The tightest editable block under a node: a component if we're inside one,
  // otherwise the nearest basic block (paragraph, heading, list item, code…).
  // NOT the coarse <section>/<div> container that wraps them.
  var BLOCK_SEL = "p,h1,h2,h3,h4,h5,h6,li,pre,blockquote,figure,table,dt,dd";
  function blockAt(node) {
    if (!MAIN || !node) return null;
    if (node === gear || node === ghost || (dlg && dlg.contains(node))) return null;
    var el = node.nodeType === 1 ? node : node.parentElement;
    if (!el || !el.closest) return null;
    /* Read-only no longer means NO gear — it means the gear is a 💬.
       The lesson is the vault's, but the margin is the reader's: a note or
       a question lands in THEIR bench and touches nothing here. The editor
       stays refused (open() branches on the same test); only the doorway
       changed. */
    /* DERIVED content (folder cards, unlocks…) is generated from other
       files — there is nothing here to edit. The gear offers the SLOT
       (the .folder line in the page source), never its derivatives. */
    if (el.closest("[data-lc-derived]")) return null;
    /* a read-only HOST's page: no bench, no key — no margin either */
    if (el.closest('.lc-run[data-lc-readonly="host"]')) return null;
    /* a shipped copy is frozen: nothing on it is edited or annotated */
    if (el.closest('.lc-run[data-lc-app]')) return null;
    var comp = el.closest("[data-lc-id]");
    if (comp && MAIN.contains(comp)) return comp;
    var blk = el.closest(BLOCK_SEL);
    if (!blk || !MAIN.contains(blk)) return null;
    var r = blk.getBoundingClientRect();
    if (r.width < 4 || r.height < 4) return null;   // skip collapsed/empty blocks
    return blk;
  }

  /* Read-only is NEAREST-WINS, not any-ancestor: a vault lesson can hold
     a bench slot ({: .embed save="…" }), and inside that slot the nearest
     source is the learner's own repo. "Uneditable" must mean "unless a
     nearer source says otherwise" — the nearest source is the truth about
     what you are actually editing. */
  function readonlyAt(el) {
    if (!el || !el.closest) return false;
    var near = el.closest(".lc-run[data-lc-src-path], .lc-run[data-lc-readonly]");
    if (near) return near.hasAttribute("data-lc-readonly");
    return !!el.closest(".lc-run[data-lc-readonly]");
  }

  function showGhost(el) {
    ghostEl = el;
    /* the badge says what the tap will do: repair a part you own, or leave
       a note in your margin about one you don't */
    gear.textContent = readonlyAt(el) ? "💬" : "⚙️";
    var r = el.getBoundingClientRect();
    ghost.style.left = (r.left - 3) + "px";
    ghost.style.top = (r.top - 3) + "px";
    ghost.style.width = (r.width + 6) + "px";
    ghost.style.height = (r.height + 6) + "px";
    ghost.style.display = "block";
    gear.style.left = Math.min(window.innerWidth - 30, r.right - 13) + "px";   // badge on the corner
    gear.style.top = Math.max(2, r.top - 13) + "px";
    gear.style.display = "block";
  }
  function hideGhost() { ghost.style.display = "none"; gear.style.display = "none"; ghostEl = null; }
  function keep() { if (hideT) { clearTimeout(hideT); hideT = null; } }
  function scheduleHide() { keep(); hideT = setTimeout(hideGhost, 320); }
  /* the guide's x-ray verb, given a part, also draws the ⚙️ on it (Michel,
     2026-09-18): Doc points at the door instead of describing where it
     is. Nothing opens, nothing is edited — the learner presses it. */
  window.lcxShowGear = function (el) {
    var blk = el ? blockAt(el) : null;
    if (!blk) return false;
    showGhost(blk); keep();
    return true;
  };

  // Edit affordance lives only inside X-ray mode: Option/Alt held (desktop) or
  // the X-ray toggle on (touch). Otherwise the page reads clean, no gears.
  function xrayActive(e) {
    if (e && e.altKey) return true;
    return !!(window.lcxIsActive && window.lcxIsActive());
  }
  /* ── the marks must not wait for a mouse ──────────────────────────────────
     decorate() used to be reachable ONLY from track(), an alt-pointermove. So
     turning the x-ray on with the ⚙️ pill loaded no notes and marked nothing:
     every mark appeared one at a time as the pointer swept over its paragraph,
     and on a touch screen it never appeared at all (Michel, 2026-08-06: "the
     old icon only appears when I hoven the mouse over the paragraph").
     The moment the mode changes, load the margin and mark the WHOLE page. */
  function syncDeco() {
    var on = !!(window.lcxIsActive && window.lcxIsActive());
    document.body.classList.toggle("lc-xray-deco", on);
    if (!on) return;
    loadNotes(notesRoot(MAIN)).then(function (n) { if (n) decorate(); });
  }
  document.addEventListener("lc-mode-changed", syncDeco);
  /* A RENDER IS A NEW PAGE. The runner calls this before it renders, so the
     margin is re-read for the file now on screen instead of the one before it,
     and the marks arrive with the page rather than waiting for a hover. */
  window.lcForgetNotes = function () {
    _notes = null;
    track._notesTried = null;
    var box = document.getElementById("lcx-lost");
    if (box) box.remove();
    if (window.lcxIsActive && window.lcxIsActive()) setTimeout(syncDeco, 300);
  };
  /* and once at boot, for a page that opens already in x-ray */
  if (document.readyState !== "loading") setTimeout(syncDeco, 300);
  else document.addEventListener("DOMContentLoaded", function () { setTimeout(syncDeco, 300); });

  function track(e) {
    if (dlg && dlg.open) return;
    var on = xrayActive(e);
    /* annotated blocks show their 💬 only while the x-ray is looking */
    document.body.classList.toggle("lc-xray-deco", on);
    if (!on) { if (e.target !== gear) hideGhost(); return; }   // stay if the pointer is on the gear
    /* latch only on SUCCESS, and PER LESSON. The old code latched before the
       attempt, so a bench that was not connected on the first hover meant
       "this page has no notes" for the rest of the visit. A plain boolean also
       outlived the page: walking from a module's index into a lesson kept the
       latch closed, so the new page never read its own margin. */
    var _root = notesRoot(e.target && e.target.nodeType === 1 ? e.target : MAIN);
    var _p = notesPathFor(_root);
    if (_p && track._notesTried !== _p.lesson) {
      track._notesTried = _p.lesson;
      loadNotes(_root).then(function (n) {
        if (n) decorate();
        else track._notesTried = null;      /* try again on the next hover */
      }, function () { track._notesTried = null; });
    }
    if (e.target === gear || e.target === ghost) { keep(); return; }
    var b = blockAt(e.target);
    if (b) { keep(); showGhost(b); } else scheduleHide();
  }

  function open(block) {
    if (!block) return;
    curEl = block;
    /* WHO OWNS THIS BLOCK IS DECIDED NOW, while it is still on the page.
       Apply rebuilds the part from its edited source, so by the time Save
       comes (Apply, then Save — Michel, 2026-09-29: "works every other
       time") curEl is a detached node and closest() finds no render root
       and no bench slot: the save then went to the wrong file and came
       back "Not Found". */
    curRunRoot = block.closest ? block.closest(".lc-run[data-lc-src-path]") : null;
    curSlot = window.lcBenchSlotOf ? window.lcBenchSlotOf(block) : null;
    curId = (block.getAttribute && (block.getAttribute("data-lc-id") || block.id)) || "";
    curSnap = (curId && window.lcSourceOf && window.lcSourceOf(curId)) || "";
    isComponent = !!curSnap;
    var srcEl = isComponent ? parseSrc(curSnap) : block;
    if (!srcEl) return;
    curName = isComponent
      ? "." + ((srcEl.className || "").split(" ").filter(function (c) { return c && c !== "highlighter-rouge" && c.indexOf("language-") !== 0; })[0] || curId)
      : (FRIENDLY[block.tagName] || block.tagName.toLowerCase());
    if (isComponent && curId) curName += "  #" + curId;

    curReadonly = readonlyAt(block);

    /* two panes, both built now, toggled by the tabs — switching must not
       lose a half-typed edit or a half-typed note */
    var host = document.getElementById("lcx-edit-body"); host.innerHTML = "";
    var paneEdit = document.createElement("div"); paneEdit.id = "lcx-pane-edit";
    var paneNotes = document.createElement("div"); paneNotes.id = "lcx-pane-notes";
    host.appendChild(paneEdit); host.appendChild(paneNotes);

    /* 💬 the margin — prefilled with what the reader wrote last time, so a
       note is a place they return to, not a message that vanished */
    var nlab = document.createElement("label");
    nlab.textContent = "my note on this block — kept in my bench, versioned";
    var nta = document.createElement("textarea"); nta.id = "lcx-note-text";
    paneNotes.appendChild(nlab); paneNotes.appendChild(nta);
    var myAnchor = anchorOf(block, curId);
    loadNotes(block).then(function (n) {
      if (!n) return;
      /* decorate() is what re-keys a note whose prose has since been edited,
         so run it FIRST or the composer opens blank on a block that visibly
         wears a 👁️‍🗨️ — and saving over that blank would file a second copy */
      decorate();
      if (n.map[myAnchor] != null) nta.value = n.map[myAnchor];
    });

    var ta = null;
    if (!curReadonly) {
      var body = paneEdit;
      if (isComponent) {
        Array.prototype.forEach.call(srcEl.attributes, function (a) {
          if (a.name === "id" || a.name === "class" || a.name.indexOf("data-") === 0) return;
          var lab = document.createElement("label"); lab.textContent = a.name;
          body.appendChild(lab); body.appendChild(knobInput(a.name, a.value));
        });
      }
      var clab = document.createElement("label"); clab.textContent = "content";
      ta = document.createElement("textarea"); ta.id = "lcx-content"; ta.setAttribute("autofocus", "");
      if (isComponent) {
        var codeEl = srcEl.querySelector("code") || srcEl;
        /* THE EDITOR SHOWS THE INSIDE OF THE FENCE. A snapshot can hold the
           whole fence — markers, the IAL line — when the block was rendered
           inside another (a bench slot in a lesson: Michel, 2026-09-16,
           "looked for «```yaml…», found it 0 time(s)"). The learner edits
           the yaml, never the backticks, and the file is anchored on the
           yaml too (see editTransform). */
        ta.value = fenceInner((codeEl.textContent || "").replace(/\n$/, ""));
      } else {
        ta.value = (block.textContent || "").trim();   // plain text — never raw HTML
      }
      /* THE FRAME'S OWN GEAR EDITS THE LEARNER'S FILE, NOT THE LESSON'S
         STARTER. A bench slot's ⚙️ opened on the seed fence and anchored
         its save on that seed — fine on the very first save, then never
         again: once the file differs from the starter (any earlier save,
         a NAME.count typed by mistake) the anchor was "found 0 time(s)"
         and the learner was locked out of their own file (Leo, Michel:
         Module 02's tally, 2026-09-29). The slot knows its file; the
         editor shows THAT, and Save writes THAT back, whole — a wrong
         cell name inside is the learner's to fix next, never a reason to
         refuse the edit. */
      /* Two doors lead there: the frame itself, and any plain line inside it
         — a list line renders its cells as values ("🐕 2 met a dog."), text
         no file holds, so an anchored save could never find it either. A
         component inside the slot (a grid, a chart) keeps its own fence
         and its own anchor. */
      curSlotFile = window.lcBenchSlotOf ? window.lcBenchSlotOf(block) : null;
      if (curSlotFile && isComponent && !(block.classList && block.classList.contains("lc-bench-slot"))) curSlotFile = null;
      if (curSlotFile) ta.value = curSlotFile.text();
      body.appendChild(clab); body.appendChild(ta);
      _origVal = ta.value;   // Keep's exact-match anchor into the page source
    } else {
      _origVal = null;       /* the vault's blocks open as a margin, never as an editor */
    }

    document.getElementById("lcx-tabs").hidden = curReadonly;
    document.getElementById("lcx-edit-title").textContent =
      (curReadonly ? "💬 " : "✏️ ") + curName;
    showTab(curReadonly ? "notes" : "edit");

    hideGhost();
    openDlg();                                     // modal top-layer → focus works, page handlers can't interfere
    setTimeout(function () { (curReadonly ? nta : ta).focus(); }, 0);
  }

  function apply() {
    try {
      var val = document.getElementById("lcx-content").value;
      if (curSlotFile) { curSlotFile.preview(val); return; }   /* the frame: repaint from the text, never rebuild the slot from the seed */
      if (isComponent) {
        var srcEl = parseSrc(curSnap);
        Array.prototype.forEach.call(document.querySelectorAll("#lcx-edit-body input[data-knob]"), function (inp) {
          var val = inp.type === "checkbox" ? (inp.checked ? "true" : "false") : inp.value;
          srcEl.setAttribute(inp.getAttribute("data-knob"), val);
        });
        var code = srcEl.querySelector("code");
        if (code) code.textContent = val + "\n"; else srcEl.textContent = val;
        var widget = document.querySelector("[data-lc-id='" + curId + "']") || document.getElementById(curId);
        if (widget && widget.parentNode) {
          widget.parentNode.replaceChild(srcEl, widget);
          if (window.lcScanElement) window.lcScanElement(srcEl.parentNode);
          /* the re-rendered block is a new node: its visible= and its
             {= cells } must be wired again, or a gate edited here stays
             shut for good (Module 02, 2026-09-24) */
          if (window.lcCellsRescan) window.lcCellsRescan();
        }
      } else if (curEl) {
        curEl.textContent = val;                  // plain block: edit its text in place
      }
    } catch (e) { if (window.console) console.warn("[lcx-edit]", e); }
  }

  var _origVal = null, curName = "", curReadonly = false, _notes = null;
  var curSlotFile = null;   /* the bench slot whose WHOLE file the frame's gear edits, else null */
  var curRunRoot = null, curSlot = null;   /* the block's render root and bench slot, taken at open() */

  /* ── 💬 the reader's margin ──────────────────────────────────────────────
     One markdown file per lesson, in the LEARNER'S bench, next to the work
     they already keep there: __03_broken_wire.notes.md.

     DUNDER, not a single underscore (Michel, 2026-08-06). The two prefixes
     mean different things and the difference matters:
       _x   hidden from the folder's cards — a READER'S view
       __x  never travels — lab only, never to a vault, never to pedia
     A margin is private in BOTH senses, so it takes the stronger prefix; and
     because "__x" also starts with "_", the shelf keeps hiding it for free.
     A single underscore never stopped anything from being published — the old
     name only escaped because one workflow happened to glob "*.notes.md".
     Inside, ONE `## <anchor>` section per block — the anchor is #id when
     the block has one, otherwise the block's first words in «guillemets».
     The margin is a PLACE, not a chute: reopening a block shows the note,
     editing rewrites its section, clearing deletes it — and git keeps the
     whole story, so nothing is ever really lost. The file itself stays a
     readable page for whoever opens it later (the learner, or the teacher
     through the roster, which already names every learner's bench). */
  function anchorOf(el, id) {
    return id ? "#" + id
      : "«" + ((((el && el.textContent) || "").trim().replace(/\s+/g, " ").slice(0, 60)) || "page") + "»";
  }
  /* WHICH element decides the margin's path? Not the one under the pointer.
     notesPathFor and lcBench.resolve both walk up with .closest() to find the
     render root, so an element OUTSIDE it — the topbar, a FAB, a chip bar the
     folder inserts beside the render — resolves to a different file entirely.
     The first hover after the x-ray came on decided which, and _notesTried
     latched, so one unlucky pointer position hid a page's notes for the whole
     visit and left no 💬 anywhere (Michel, 2026-08-06).
     The page has exactly one render root; ask IT, every time. */
  function notesRoot(fromEl) {
    var own = fromEl && fromEl.closest ? fromEl.closest(".lc-run[data-lc-src-path]") : null;
    return own || document.querySelector(".lc-run[data-lc-src-path]") || MAIN || fromEl || null;
  }
  /* THE RUNNER PAGE IS NEVER A LESSON. /run.html is the engine's shell; the
     page a reader is annotating is the file rendered INSIDE it. This asked the
     element for a render root and, finding none, fell through to the shell's
     own path — so a note typed on "🚶 A Long Walk" was filed in a margin named
     __run.notes.md, headed "docs/run.md — notes", dropped in the lesson's own
     folder. Nothing on the page could ever find it again (Michel,
     2026-08-06). With no render and no real page there is nothing to annotate,
     so this returns null and the margin stays shut rather than inventing a
     file. */
  function notesPathFor(fromEl) {
    var root = notesRoot(fromEl);
    var lessonPath = (root && root.dataset && root.dataset.lcSrcPath) || "";
    if (!lessonPath) {
      var fabEl = document.getElementById("ed-fab");
      var pp = (fabEl && fabEl.dataset && fabEl.dataset.pagePath) || "";
      if (pp && !/^run\.(md|html)$/i.test(pp)) lessonPath = "docs/" + pp;
    }
    if (!lessonPath) return null;
    var base = lessonPath.split("/").pop().replace(/\.[^.]*$/, "");
    /* legacy: notes written before the dunder rule. Read as a fallback so a
       margin somebody already wrote is never orphaned — see loadNotes. */
    return { file: "__" + base + ".notes.md",
             legacy: "_" + base + ".notes.md",
             lesson: lessonPath };
  }
  function parseNotes(text) {
    var parts = String(text || "").split(/^## +/m);
    var head = (parts.shift() || "").replace(/\s+$/, "");
    var map = {}, order = [];
    parts.forEach(function (p) {
      var nl = p.indexOf("\n");
      var key = (nl < 0 ? p : p.slice(0, nl)).trim();
      if (!key) return;
      map[key] = (nl < 0 ? "" : p.slice(nl + 1)).replace(/^\s+|\s+$/g, "");
      order.push(key);
    });
    return { head: head, map: map, order: order };
  }
  function buildNotes(n) {
    var out = n.head ? n.head + "\n" : "";
    n.order.forEach(function (k) {
      if (n.map[k] == null) return;              /* cleared — the section goes */
      out += "\n## " + k + "\n\n" + n.map[k] + "\n";
    });
    return out;
  }
  function loadNotes(fromEl) {
    fromEl = notesRoot(fromEl);          /* never the element under the pointer */
    var p = notesPathFor(fromEl);
    if (!p) return Promise.resolve(null);          /* nothing here to annotate */
    /* ONE MARGIN PER LESSON. This was a plain cache that had no idea which
       page it came from, so the FIRST page read in a session named the file
       for every page after it — and saveNote reuses that name. Same shape as
       the block-source registry, same consequence: notes filed under a
       stranger's name and no mark anywhere, because decorate() was reading
       another page's map (Michel, 2026-08-06). */
    if (_notes && _notes.lesson === p.lesson) return Promise.resolve(_notes);
    _notes = null;
    var t = window.lcBench && window.lcBench.target ? window.lcBench.target(fromEl) : null;
    if (!t || !t.repo || !t.pat) return Promise.resolve(null);
    return window.lcBench.peek(p.file, fromEl).then(function (f) {
      if (f && f.text) return { text: f.text, sha: f.sha };
      /* nothing under the dunder name: adopt a pre-dunder margin's content so
         renaming the convention never loses a note somebody wrote. The sha
         stays the DUNDER file's (null when absent) — handing GitHub the old
         file's sha for a new path is rejected, and the first save must CREATE
         the new file. The old one is left where it is: git keeps it, and the
         publish gate excludes both names. */
      return window.lcBench.peek(p.legacy, fromEl).then(function (old) {
        return { text: old ? old.text : "", sha: f ? f.sha : null };
      }, function () { return { text: "", sha: f ? f.sha : null }; });
    }).then(function (r) {
      var parsed = parseNotes(r.text);
      if (!parsed.head) parsed.head = "# 💬 " + p.lesson + " — notes";
      _notes = { file: p.file, lesson: p.lesson, sha: r.sha, head: parsed.head,
                 map: parsed.map, order: parsed.order };
      return _notes;
    }).catch(function () { return null; });
  }
  function saveNote(anchor, text, fromEl) {
    return loadNotes(fromEl).then(function (n) {
      if (!n) throw new Error("no bench connected");
      text = String(text || "").trim();
      if (text) { if (n.order.indexOf(anchor) < 0) n.order.push(anchor); n.map[anchor] = text; }
      else n.map[anchor] = null;
      return window.lcBench.write(n.file, buildNotes(n), "💬 " + n.file, n.sha, fromEl)
        .then(function (s) { n.sha = s || n.sha; return n; });
    });
  }
  /* ── an anchor has to survive an ordinary edit ────────────────────────────
     A block with no #id is filed under its own first sixty characters, so the
     anchor is only as stable as the prose. Michel shortened a title from "The
     Long Walk" to "A Long Walk" and his note on it went out of reach — a
     perfectly normal edit, and exactly the edit a note ASKS FOR. An author who
     loses a note for taking its advice will stop writing notes.
     So an unmatched note gets one more chance: the closest block still without
     one. Dice similarity over letter pairs — cheap, no library, and it reads
     the two strings as the same block when only a word changed. The threshold
     is high enough that two different paragraphs never trade notes.
     A re-match RENAMES THE KEY in memory, so the composer, the save and the
     lost list all agree, and the next save writes the file with the anchor
     that matches what is on the page now. The margin heals itself. */
  function normAnchor(s) {
    return String(s || "").toLowerCase()
      .replace(/[«»]/g, "")
      .replace(/[^a-z0-9 ]+/g, " ")            /* emoji, punctuation, quotes */
      .replace(/\s+/g, " ").trim();
  }
  function anchorLike(a, b) {
    a = normAnchor(a); b = normAnchor(b);
    if (!a || !b) return 0;
    if (a === b) return 1;
    if (a.length < 2 || b.length < 2) return 0;
    var pairs = {}, hits = 0, i;
    for (i = 0; i < a.length - 1; i++) {
      var g = a.substr(i, 2); pairs[g] = (pairs[g] || 0) + 1;
    }
    for (i = 0; i < b.length - 1; i++) {
      var h = b.substr(i, 2);
      if (pairs[h] > 0) { pairs[h]--; hits++; }
    }
    return (2 * hits) / ((a.length - 1) + (b.length - 1));
  }
  var _ANCHOR_LIKE = 0.75;
  function rematchNotes(anchors) {
    var taken = {}, moved = 0;
    anchors.forEach(function (a) { if (_notes.map[a] != null) taken[a] = true; });
    _notes.order.slice().forEach(function (a) {
      if (a.charAt(0) !== "«") return;      /* an #id anchor never drifts */
      if (taken[a] || _notes.map[a] == null || _notes.map[a] === "") return;
      var best = "", score = 0;
      anchors.forEach(function (c) {
        if (taken[c] || c.charAt(0) !== "«") return;
        var s = anchorLike(a, c);
        if (s > score) { score = s; best = c; }
      });
      if (!best || score < _ANCHOR_LIKE) return;
      _notes.map[best] = _notes.map[a];
      _notes.map[a] = null;                      /* buildNotes drops a null */
      if (_notes.order.indexOf(best) < 0) {
        _notes.order.splice(_notes.order.indexOf(a) + 1, 0, best);
      }
      taken[best] = true;
      moved++;
    });
    return moved;
  }
  /* the at-a-glance layer: every block whose anchor has a note carries
     .lc-noted; the CSS shows the mark only while the x-ray is looking */
  function decorate() {
    if (!_notes || !MAIN) return;
    var blocks = MAIN.querySelectorAll("[data-lc-id]," + BLOCK_SEL);
    var anchors = [], seen = {};
    Array.prototype.forEach.call(blocks, function (b) {
      var id = (b.getAttribute && (b.getAttribute("data-lc-id") || b.id)) || "";
      var a = anchorOf(b, id);
      seen[a] = true;
      anchors.push(a);
      b._lcAnchor = a;
    });
    rematchNotes(anchors);
    Array.prototype.forEach.call(blocks, function (b) {
      var v = _notes.map[b._lcAnchor];
      b.classList.toggle("lc-noted", v != null && v !== "");
    });
    showLost(seen);
  }

  /* ── the margin's lost property office ───────────────────────────────────
     A note is filed under its block's ANCHOR, and for a block with no #id the
     anchor is its first sixty characters. Rewrite the prose and the anchor no
     longer matches anything: the note is still in the file, and there is
     nothing on the page that can reach it. That is exactly what happened when
     the module 02 index was rewritten (Michel, 2026-08-06: "if the id does not
     work, then it should still be listed on top (as lost?) so I can have
     access to it again").
     So: whatever the page could not place, it shows — at the top, in full,
     with the anchor it was filed under. Nothing is silently dropped. */
  function showLost(seen) {
    var host = MAIN.querySelector(".lc-run") || MAIN;
    var box = document.getElementById("lcx-lost");
    var lost = _notes.order.filter(function (a) {
      return !seen[a] && _notes.map[a] != null && _notes.map[a] !== "";
    });
    if (!lost.length) { if (box) box.remove(); return; }
    if (!box) {
      box = document.createElement("div");
      box.id = "lcx-lost";
      box.setAttribute("data-lc-derived", "1");   /* generated: no gear on it */
      host.insertBefore(box, host.firstChild);
    }
    box.textContent = "";
    var h = document.createElement("h4");
    h.textContent = "👁️‍🗨️ " + lost.length + " note" + (lost.length > 1 ? "s" : "")
      + " whose block is gone — the page was edited after they were written";
    box.appendChild(h);
    lost.forEach(function (a) {
      var d = document.createElement("details");
      var sm = document.createElement("summary");
      sm.textContent = a;
      var pre = document.createElement("pre");
      pre.textContent = _notes.map[a];
      d.appendChild(sm); d.appendChild(pre);
      box.appendChild(d);
    });
  }
  function showTab(which) {
    var edit = which === "edit";
    document.getElementById("lcx-pane-edit").hidden = !edit;
    document.getElementById("lcx-pane-notes").hidden = edit;
    document.getElementById("lcx-tab-edit").classList.toggle("lcx-tab-on", edit);
    document.getElementById("lcx-tab-notes").classList.toggle("lcx-tab-on", !edit);
    document.getElementById("lcx-apply").hidden = !edit;
    document.getElementById("lcx-keep").hidden = !edit;
    document.getElementById("lcx-note-send").hidden = edit;
    if (!edit) { var ta = document.getElementById("lcx-note-text");
                 if (ta) setTimeout(function () { ta.focus(); }, 0); }
  }
  function keepNote() {
    var ta = document.getElementById("lcx-note-text");
    if (!ta) { closeDlg(); return; }
    var t = window.lcBench && window.lcBench.target ? window.lcBench.target(curEl) : null;
    if (!t || !t.repo || !t.pat) {
      lcxToast("Connect your bench to keep notes — they live in your own space.", false);
      closeDlg(); return;
    }
    saveNote(anchorOf(curEl, curId), ta.value, curEl).then(function () {
      lcxToast("Kept in your bench ✓", true);
      decorate();
    }).catch(function (e) {
      lcxToast("Couldn't save the note: " + ((e && e.message) || e), false);
    });
    closeDlg();
  }

  /* Connected builders commit inline edits for real — fence surgery on the
     page's own source, exact-match-or-abort so it can never corrupt a page.
     The account invitation is only for anonymous learners (losing work is
     their incentive to sign up). */
  /* never let a non-JSON body (proxy page, empty response) crash as a bare
     JSON.parse alert — surface the HTTP status and a snippet instead, so a
     failure report is diagnosable */
  function jsonOf(r) {
    return r.text().then(function (t) {
      try { return JSON.parse(t); }
      catch (e) { throw new Error("HTTP " + r.status + (t ? " — " + t.slice(0, 120) : " (empty response)")); }
    });
  }

  /* same voice as the page editor: green = saved, red = why not */
  function lcxToast(msg, ok) {
    var el = document.getElementById("lcx-toast");
    if (!el) return;
    el.textContent = msg;
    el.style.background = ok ? "#28a745" : "#dc3545";
    el.style.display = "block";
    clearTimeout(el._t);
    el._t = setTimeout(function () { el.style.display = "none"; }, 3000);
  }

  /* Un-heal the project base before touching the FILE.

     Under a project base — the lab, any fork — root-relative URLs are healed
     in the DOM: /assets/lab.jpg becomes /lightcodelab/assets/lab.jpg. The
     x-ray captures the block FROM the DOM, so its anchor described a string
     that never existed in the source: zero hits, refuse, red. Pedia never saw
     it, because its base is empty — which is why this hid for hours.

     Both directions matter. Un-heal the anchor, or nothing is ever found; and
     un-heal what we WRITE, or the lab's base is committed into the markdown
     and pedia then serves /lightcodelab/assets/... to the world. */
  function unhealBase(text) {
    var b = window.lcBaseUrl;
    if (!b || !text) return text;
    var esc = b.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
    return String(text).replace(new RegExp("([(\"'\\s])" + esc + "/", "g"), "$1/");
  }

  /* ── the two source transforms ───────────────────────────────────────
     What the editor can change in a markdown file: the TEXT of a block,
     and the KNOBS on its IAL line. Both are pure string→string, so the
     same rewrite serves the page's own file and a learner's bench file
     without a second, subtly different code path. null = refuse. */
  function replaceBlockIn(src, before, after, ordinal) {
    /* POSITION is the identity, not the text. Markdown without a fence has
       no unique delimiter, so "the text appears twice" is ordinary, not an
       edge case — and refusing there made Keep unusable on plain prose.
       When the same text occurs more than once, the caller says WHICH one
       by ordinal (the block's rank among identical blocks on the page), and
       we splice that range. Zero occurrences still refuses: that means the
       rendered text is not what the file holds, and no position can be
       inferred from it. */
    var hits = [], from = 0, at;
    while ((at = src.indexOf(before, from)) >= 0) { hits.push(at); from = at + 1; }
    var i = hits.length === 1 ? hits[0]
          : (hits.length > 1 && ordinal != null && hits[ordinal] != null) ? hits[ordinal]
          : -1;
    replaceBlockIn.hits = hits.length;
    if (i < 0) return null;
    return src.slice(0, i) + after + src.slice(i + before.length);
  }

  /* A knob lives on the IAL line that names the component:
       {: .datagrid #wired source="ozaukee" height="180" }
     Find the line carrying #id and rewrite the values that moved (adding a
     knob the author never wrote, if the learner filled an empty one). This
     is the wiring itself — the one thing a "connect the parts" lesson asks
     a learner to change, and until now the only edit Keep refused. */
  function setKnobsIn(src, id, knobs) {
    if (!id) return null;
    var lines = String(src).split("\n");
    var idRe = new RegExp("#" + id.replace(/[^\w-]/g, "") + "(?![\\w-])");
    var hit = -1;
    for (var i = 0; i < lines.length; i++) {
      if (lines[i].indexOf("{:") < 0 || !idRe.test(lines[i])) continue;
      hit = i; break;
    }
    if (hit < 0) return null;
    var line = lines[hit];
    Object.keys(knobs).forEach(function (k) {
      var val = String(knobs[k]);
      var re = new RegExp("(\\b" + k + '=")[^"]*(")');
      if (re.test(line)) line = line.replace(re, function (m, a, b) { return a + val + b; });
      else line = line.replace(/\s*\}\s*$/, " " + k + '="' + val + '" }');
    });
    lines[hit] = line;
    return lines.join("\n");
  }

  /* ONE edit, ONE transform. Text and knobs are both string→string rewrites,
     so a single function describes the whole edit and can then be pointed at
     either file that might hold it — the page's own source or a learner's
     bench. It also makes "retitled the block AND rewired it" one commit
     instead of two that race for the same sha. */
  /* the text between a fence's markers, or the text itself when there are
     none; a trailing IAL line ({: … }) goes too — it belongs to the file's
     wiring, not to the block's content */
  function fenceInner(text) {
    var s = String(text == null ? "" : text).replace(/\s+$/, "");
    var m = /^(`{3,})[^\n]*\n([\s\S]*?)\n\1[ \t]*(?:\n+\{:[^\n]*\})?\s*$/.exec(s);
    return m ? m[2] : String(text == null ? "" : text);
  }
  /* A COMPONENT IS FOUND BY ITS NAME, NOT ITS TEXT. When the exact text
     is not in the file — the snapshot said one thing, the file another —
     the IAL line carrying #id says where the block is: the fence right
     above it is the one to rewrite. Same finder as the knobs use. */
  function replaceFenceById(src, id, inner) {
    if (!id) return null;
    var lines = String(src).split("\n");
    var idRe = new RegExp("#" + id.replace(/[^\w-]/g, "") + "(?![\\w-])");
    var ial = -1;
    for (var i = 0; i < lines.length; i++) {
      if (lines[i].indexOf("{:") >= 0 && idRe.test(lines[i])) { ial = i; break; }
    }
    if (ial < 0) return null;
    var close = ial - 1;
    while (close >= 0 && !/^\s*`{3,}\s*$/.test(lines[close])) close--;
    if (close < 0) return null;
    var fence = lines[close].trim();
    var open = close - 1;
    while (open >= 0 && lines[open].indexOf(fence) !== 0) open--;
    if (open < 0) return null;
    return lines.slice(0, open + 1).concat(String(inner).split("\n"), lines.slice(close)).join("\n");
  }

  function editTransform(opts) {
    /* The diagnostics ride ON the transform. commitTransform cannot know what
       a refusal was looking for, and discarding that fact — "couldn't locate"
       fits a dozen causes — cost three rounds of guessing once already. */
    var xf = function (src) {
      var out = String(src);
      if (opts.text) {
        var before = unhealBase(opts.text.before), after = unhealBase(opts.text.after);
        out = replaceBlockIn(out, before, after, opts.text.ordinal);
        xf.diag = { anchor: before.slice(0, 200), hits: replaceBlockIn.hits,
                    ordinal: opts.text.ordinal };
        if (out == null && opts.id && replaceBlockIn.hits === 0)
          out = replaceFenceById(String(src), opts.id, fenceInner(after));
        if (out == null) return null;
      }
      if (opts.knobs) {
        var wired = setKnobsIn(out, opts.id, opts.knobs);
        if (wired == null) {
          /* no IAL line carries this #id — the knobs have nowhere to land */
          xf.diag = { anchor: "{: #" + (opts.id || "") + " }", hits: 0, ordinal: null };
          return null;
        }
        out = wired;
      }
      return out;
    };
    return xf;
  }

  function commitTransform(pat, repo, path, transform, label, onOk) {
    var api = "https://api.github.com/repos/" + repo + "/contents/" + path;
    var H = { Authorization: "Bearer " + pat, Accept: "application/vnd.github+json" };
    /* no-store: the runner fetches this same URL with Accept raw — some
       browsers (FF desktop) serve that cached raw body to THIS json request
       (Vary mishandling), which read raw markdown where the envelope should
       be. A read-before-write must be fresh anyway. */
    fetch(api, { headers: H, cache: "no-store" }).then(jsonOf).then(function (d) {
      if (!d.content) throw new Error(d.message || "load failed");
      var src = decodeURIComponent(escape(atob(d.content.replace(/\n/g, ""))));
      var next;
      try { next = transform(src); } catch (e) { next = null; }
      if (next == null) {
        var tEl = document.getElementById("lcx-toast"), dg = transform.diag || {};
        if (tEl) {
          tEl.dataset.lcAnchor = JSON.stringify(dg.anchor == null ? "" : dg.anchor);
          tEl.dataset.lcHits = String(dg.hits);
          tEl.dataset.lcOrdinal = String(dg.ordinal);
        }
        lcxToast("Couldn't safely locate this block in the page source — save it via the ✏️ page editor.", false);
        return;
      }
      return fetch(api, {
        method: "PUT", headers: H,
        body: JSON.stringify({ message: "Inline edit: " + label,
                               content: btoa(unescape(encodeURIComponent(next))), sha: d.sha })
      }).then(jsonOf).then(function (res) {
        if (!res.content) throw new Error(res.message || "unknown");
        if (onOk) onOk(res.commit && res.commit.sha);
      });
    }).catch(function (e) { lcxToast("Save failed: " + e.message, false); });
  }

  /* the text-only door, kept thin so every existing caller is unaffected */
  function commitInline(pat, repo, path, before, after, label, onOk, ordinal) {
    commitTransform(pat, repo, path,
      editTransform({ text: { before: before, after: after, ordinal: ordinal } }),
      label, onOk);
  }

  /* Shared so other components can write a block back without growing a
     second, subtly different commit path. lcSourceTarget resolves what a page
     actually IS: inside a runner render the true source is the RENDERED file,
     not the /run page, which knows nothing about itself. */
  window.lcCommitInline = commitInline;
  window.lcSourceTarget = function (fromEl) {
    var runRoot = fromEl && fromEl.closest ? fromEl.closest(".lc-run[data-lc-src-path]") : null;
    if (!runRoot) runRoot = document.querySelector(".lc-run[data-lc-src-path]");
    var fabEl = document.getElementById("ed-fab");
    var pagePath = fabEl && fabEl.dataset ? fabEl.dataset.pagePath : "";
    var repo = (runRoot && runRoot.dataset.lcSrcRepo) || localStorage.getItem("lc_ed_repo") || "";
    var path = runRoot ? runRoot.dataset.lcSrcPath : (pagePath ? "docs/" + pagePath : "");
    var readonly = !!(runRoot && runRoot.dataset.lcReadonly) ||
                   !!(window.lcFrame && window.lcFrame.editable === false);
    return { repo: repo, path: path, readonly: readonly,
             pat: localStorage.getItem("lc_ed_pat") || "" };
  };
  window.lcxToast = lcxToast;

  /* ── the bench door — the learner's OWN repo, whole files ────────────────
     lcCommitInline writes a block back into the page it came from; lcBench
     writes a FILE into the learner's connected repo. Different question:
     the page is the author's (vault — no learner write), the work is the
     learner's. save="my/cv.md" on a block means "this block's content
     persists HERE, in whoever-is-reading's bench". One reader/writer pair,
     used by every component with a save= knob, so the contract cannot
     drift: fence = the author's seed, bench file = the learner's truth. */
  /* the stamp an AUTHOR's pairing wears: their own repo, connected by hand
     in the editor — valid everywhere except a page that names a class. */
  var AUTHOR_PAIR = "lc:author";
  window.lcAuthorPair = AUTHOR_PAIR;
  var SANDBOX = "__sandbox";

  /* A FILE ON THE HOST THIS PAGE CAME FROM (Michel, 2026-10-22: "--edit
     accepts save with stamped copy in __backup"). save="here:<file>" names
     the file on the host that served the page — no key, no repo: read and
     written over plain HTTP at /_md/<file>, the version it started from in
     If-Match, its versions the host's own stamped copies. The host decides
     whether it takes a save at all (read-only unless started to edit), and
     a file changed since it was read is refused, never overwritten. */
  var HERE = /^here:/;
  var here = {
    file: function (p) { return String(p).replace(HERE, "").replace(/^\/+/, ""); },
    url: function (p) { return location.origin + "/_md/" + here.file(p); },
    said: function (r) {
      return r.json().catch(function () { return {}; }).then(function (j) { throw new Error(j.error || ("HTTP " + r.status)); });
    },
    read: function (p) {
      return fetch(here.url(p), { cache: "no-store" }).then(function (r) {
        if (r.status === 404) return null;
        if (!r.ok) throw new Error("HTTP " + r.status);
        var tag = (r.headers.get("ETag") || "").replace(/"/g, "");
        return r.text().then(function (text) { return { text: text, sha: tag }; });
      });
    },
    history: function (p) {
      return fetch(location.origin + "/_backups/" + here.file(p), { cache: "no-store" })
        .then(function (r) { return r.ok ? r.json() : []; }).catch(function () { return []; });
    },
    readAt: function (p, sha) {
      var f = here.file(p), dir = f.indexOf("/") >= 0 ? f.replace(/\/[^\/]*$/, "/") : "";
      return fetch(sha === "current" ? here.url(p) : location.origin + "/_md/" + dir + sha, { cache: "no-store" })
        .then(function (r) { return r.ok ? r.text() : null; }).catch(function () { return null; });
    },
    write: function (p, text, message, sha) {
      return fetch(here.url(p), { method: "PUT", headers: { "Content-Type": "application/json", "If-Match": '"' + (sha || "") + '"' },
                                  body: JSON.stringify({ text: text, message: message || "" }) })
        .then(function (r) {
          if (!r.ok) return here.said(r);
          return r.json().then(function (j) {
            if (j.warning && window.lcxToast) window.lcxToast(j.warning, false);
            return j.etag || "";
          });
        });
    }
  };

  window.lcBench = {
    /* WHICH bench? The learner's OWN connected space — ALWAYS, and never the
       repo the page happens to render from. Canvas gives the whole class ONE
       url (the session hub); prefer the render root and every learner's save
       aims at a shared repo none of them may write. The page is where you
       stand; my/ is where you live. (A first version preferred the render
       root — reverted 2026-08-03 after exactly that Canvas failure.) The
       repo and key are a PAIR set together at join; if the key does not
       cover the repo, the write error below says so by name. */
    target: function (fromEl, path) {
      /* A SHIPPED COPY HAS NO BENCH: it shows what was shipped, to everyone,
         and saves nowhere (Michel, 2026-10-25) */
      if (fromEl && fromEl.closest && fromEl.closest(".lc-run[data-lc-app]")) return { repo: "", pat: "", frozen: true };
      /* the host is the space — when it takes saves (started with --edit) */
      if (HERE.test(path || "")) return { repo: "here", pat: "here", here: true, readonly: !document.querySelector('meta[name="lc-host-edit"]') };
      var repo = "", pat = "", paired = "";
      try {
        repo = localStorage.getItem("lc_ed_repo") || "";
        pat = localStorage.getItem("lc_ed_pat") || "";
        paired = localStorage.getItem("lc_ed_session") || "";
      } catch (e) {}
      /* AND IT BELONGS TO THIS SESSION. The address the LMS frames names the
         class it teaches (hub=<session>, baked by the door); the pairing
         records the class it was made for. When they differ, the bench on
         this device is LAST TERM's: reading it serves a lesson already done,
         and writing it files this year's work in last year's repo — silently
         (Michel, 2026-08-31, module_00 in Canvas: the dogs arrived repaired,
         from build-ai-summer26-…, and Save said nothing). No bench, then,
         until setup pairs this session's one. */
      var want = "";
      try { location.search.replace(/^\?/, "").split("&").forEach(function (kv) {
        var kvp = kv.split("=");
        if (kvp[0] === "hub") want = decodeURIComponent(kvp[1] || "");
      }); } catch (e) {}
      /* THE RULE IS A MISMATCH, NOT A MISSING STAMP. Refusing every
         unstamped pairing was too wide: it also refused the author's own
         connection and every page that pairs a bench directly — 29 saves in
         one suite alone, and Michel's own "no bench" on the lab (2026-09-02).
         A pairing is only ever WRONG against a page that names its class:
         there, an id that does not match — another session's, an author's,
         or none at all — is last term's bench, and must not be read or
         written. A page that names no class has nothing to contradict, so
         the pairing stands, as it always did. */
      if (repo && want && paired !== want)
        return { repo: "", pat: pat, gap: want, stale: true };
      return { repo: repo, pat: pat };
    },
    /* A PAIRING TO THE LEARNER'S OWN FORK IS REPAIRED, NOT REFUSED (Michel,
       2026-09-18). A wizard once had students fork the hub into their own
       account; their key paired with <login>/<hub>, every save and every
       progress flush went there, and the org bench the desk reads stayed
       empty. The student did nothing wrong and must do nothing now: on a
       page opened through the class door (hub named, vault rendered), a
       pairing whose owner is the key's own login is switched to
       <org>/<hub>-<login> when that bench exists — once, silently — and
       the fork's record is read (the key can) so its course rows come
       home on the next flush. The fork is never written. */
    repair: function () {
      if (window._lcRepairP) return window._lcRepairP;
      var done = function (v) { return Promise.resolve(v || null); };
      var repo = "", pat = "", want = "", src = "";
      try { repo = localStorage.getItem("lc_ed_repo") || ""; pat = localStorage.getItem("lc_ed_pat") || ""; } catch (e) {}
      try { (location.search.replace(/^\?/, "") + "&" + location.hash.replace(/^#/, "")).split("&").forEach(function (kv) {
        var p = kv.split("="); if (p[0] === "hub") want = decodeURIComponent(p[1] || ""); if (p[0] === "src") src = decodeURIComponent(p[1] || "");
      }); } catch (e) {}
      var gm = /^gh:([^\/]+)\/([^\/]+)/.exec(src);
      var org = gm && /-vault$/.test(gm[2]) ? gm[1] : "";   /* the vault's owner is the org, whatever the vault is called */
      if (!repo || !pat || !want || !org) return done();
      var H = { Authorization: "Bearer " + pat, "X-GitHub-Api-Version": "2022-11-28" };
      var who = null; try { who = JSON.parse(localStorage.getItem("lc_gh_user") || "null"); } catch (e) {}
      var loginP = who && who.login ? Promise.resolve(who.login)
        : fetch("https://api.github.com/user", { headers: H }).then(function (r) { return r.ok ? r.json() : {}; }).then(function (d) { return d.login || ""; }).catch(function () { return ""; });
      window._lcRepairP = loginP.then(function (login) {
        if (!login || repo.split("/")[0].toLowerCase() !== String(login).toLowerCase()) return null;   /* not a personal repo: nothing to repair */
        var bench = org + "/" + want + "-" + login;
        if (bench.toLowerCase() === repo.toLowerCase()) return null;
        return fetch("https://api.github.com/repos/" + bench, { headers: H, cache: "no-store" }).then(function (r) {
          if (!r.ok) return null;                                                   /* no bench yet: the desk provisions, the pairing waits */
          try { localStorage.setItem("lc_ed_repo", bench); localStorage.setItem("lc_ed_session", want);
                localStorage.setItem("lc_bench_repaired_from", repo); } catch (e) {}
          /* the fork's record: read once, its course rows brought home by the next flush */
          return fetch("https://api.github.com/repos/" + repo + "/contents/__progress.txt", { headers: H, cache: "no-store" })
            .then(function (r2) { return r2.ok ? r2.json() : null; })
            .then(function (file) {
              var text = "";
              try { text = file && file.content ? decodeURIComponent(escape(atob(String(file.content).replace(/\n/g, "")))) : ""; } catch (e) {}
              if (text && window.lcProgress && window.lcProgress.reclaim) window.lcProgress.reclaim(text, "gh:" + gm[1] + "/" + gm[2] + "/");
              document.dispatchEvent(new CustomEvent("lc-bench-repaired", { detail: { from: repo, to: bench } }));
              return { from: repo, to: bench };
            }).catch(function () { return { from: repo, to: bench }; });
        }).catch(function () { return null; });
      });
      return window._lcRepairP;
    },
    /* WHERE in the bench? The author's spelling decides the shelf:
         save="dogs.yaml"        → beside the lesson — the page's own folder,
                                   FULL course path (courses/…/module_00/),
                                   so two courses in one bench never collide
         save="../shared/x.md"   → climbs the course tree, like prereq hrefs
         save="/my/cv.md"        → bench root — the personal files that
                                   outlive one lesson
       One resolution grammar with the prerequisite links: relative means
       "against the rendered source". Outside a runner render there is no
       lesson folder, so relative falls back to the bench root. */
    resolve: function (path, fromEl) {
      path = String(path || "").trim();
      if (HERE.test(path)) return here.file(path);
      var abs = path.charAt(0) === "/";
      var runRoot = fromEl && fromEl.closest ? fromEl.closest(".lc-run[data-lc-src-path]") : null;
      /* A NODE NOT YET IN THE PAGE HAS NO ANCESTORS (2026-08-13). Components
         wire their save= while the card is still detached, so closest() found
         no render root and every relative path collapsed to the bench ROOT.
         The write happened later, from an attached node, and landed in the
         lesson folder — so a persona SAVED to courses/…/module_03/persona.yaml
         and was READ back from /persona.yaml, which does not exist. Same
         fallback lcSourceTarget already uses: the page's own render root. */
      if (!runRoot) runRoot = document.querySelector(".lc-run[data-lc-src-path]");
      var srcPath = (!abs && runRoot && runRoot.dataset.lcSrcPath) || "";
      /* A SHARED COPY SAVES TO ITS ORIGINAL (Michel, 2026-12-05, "go save": he reads
         the CRM through its share on his phone) — the copy's front matter names it */
      if (!abs && !srcPath) {
        var so = document.querySelector('meta[name="lc-share-of"]');
        if (so) srcPath = so.getAttribute("content") || "";
      }
      var dir = srcPath.indexOf("/") >= 0 ? srcPath.replace(/\/[^\/]*$/, "") : "";
      var out = [];
      ((abs ? path : (dir ? dir + "/" + path : path)).split("/")).forEach(function (p) {
        if (!p || p === ".") return;
        if (p === "..") out.pop();
        else out.push(p);
      });
      /* THE AUTHOR'S SANDBOX (Michel, 2026-09-24: "if I test and save the
         data in my bench, there is no bench there, and I don't want to
         modify the course's original"). An author's pairing is their own
         repo — the one the course SOURCE lives in — so a learner-style save
         would land in the lesson's folder and rewrite the material. Under
         that pairing, and only that one, every bench read and write goes
         under __sandbox/ instead: same path below it, dunder so it never
         travels, never publishes, never reaches a vault. A learner's
         pairing names a class or a bench, never lc:author, so their files
         stay exactly where they were. */
      /* …except the lab's private HQ pages (hq/): no learner ever reads them, the
         author's save IS the file (Michel, 2026-12-05, "go save": a pick made on the
         CRM's card was lost with the tab — Holberton's Include, 2026-12-02) */
      if (this.sandboxed() && out[0] !== SANDBOX && out[0] !== "hq") out.unshift(SANDBOX);
      return out.join("/");
    },
    sandboxed: function () {
      var paired = "";
      try { paired = localStorage.getItem("lc_ed_session") || ""; } catch (e) {}
      return paired === AUTHOR_PAIR;
    },
    /* peek: read a file that MAY WELL not exist — notes margins, progress —
       without the 404 a blind read logs to the console on every page
       (Michel, 2026-08-18: errors during the pipes demo). One tree fetch
       per repo answers existence for everything; write() adds new paths to
       the cache so read-after-write stays truthful. Only for optional
       files: read() itself stays untouched. */
    _trees: {},
    _treeHas: function (t, path) {
      var self = this;
      if (!this._trees[t.repo]) {
        this._trees[t.repo] = fetch("https://api.github.com/repos/" + t.repo
            + "/git/trees/HEAD?recursive=1",
          { headers: { Authorization: "Bearer " + t.pat, Accept: "application/vnd.github+json" } })
          .then(function (r) { return r.ok ? r.json() : null; })
          .then(function (j) {
            var s = {};
            ((j && j.tree) || []).forEach(function (n) { s[n.path] = 1; });
            /* an unreadable or truncated tree must not hide real files —
               null means "cannot say", and peek falls back to read */
            return (j && !j.truncated) ? s : null;
          }).catch(function () { return null; });
      }
      return this._trees[t.repo].then(function (s) { return s ? !!s[path] : true; });
    },
    peek: function (path, fromEl) {    /* → {text, sha} | null, quietly */
      var t = this.target(fromEl), self = this;
      if (!t.repo || !t.pat) return Promise.resolve(null);
      var p = this.resolve(path, fromEl);
      return this._treeHas(t, p).then(function (has) {
        return has ? self.read(path, fromEl) : null;
      });
    },
    read: function (path, fromEl) {    /* → {text, sha} | null (no file yet) */
      if (HERE.test(path || "")) return here.read(path);
      var t = this.target(fromEl);
      /* A SHIPPED COPY READS ITS OWN FILES (Michel, 2026-11-12: "in the app,
         the persona and the pitch are empty, while in page 2 they are ok and
         saved in my bench"). It has no bench, so a save= card found nothing
         and said "nothing saved yet" — though the ship had copied zim.yaml
         beside app.md. It reads that copy, read-only (sha null: no 💾). */
      if (t.frozen) {
        var root = fromEl && fromEl.closest ? fromEl.closest("[data-lc-src]") : null;
        if (!root || !window.lcLoadRelMd) return Promise.resolve(null);
        var rel = String(path || "").trim();
        if (rel.charAt(0) === "/") {   /* bench-absolute = the app folder's root */
          var sp = root.dataset.lcSrcPath || "";
          var m = /^((?:.*\/)?[^\/]+_[0-9a-f]{7,40})\//.exec(sp);
          var depth = m ? sp.slice(m[1].length + 1).split("/").length - 1 : 0;
          rel = new Array(depth + 1).join("../") + rel.slice(1);
        }
        return window.lcLoadRelMd(root, rel)
          .then(function (text) { return { text: text, sha: null }; }, function () { return null; });
      }
      path = this.resolve(path, fromEl);
      if (!t.repo || !t.pat) return Promise.resolve(null);
      return fetch("https://api.github.com/repos/" + t.repo + "/contents/" + path,
        { headers: { Authorization: "Bearer " + t.pat, Accept: "application/vnd.github+json" } })
        .then(function (r) {
          if (r.status === 404) return null;
          if (!r.ok) throw new Error("HTTP " + r.status);
          return r.json();
        })
        .then(function (j) {
          if (!j || !j.content) return null;
          return { text: decodeURIComponent(escape(atob(String(j.content).replace(/\s/g, "")))),
                   sha: j.sha };
        });
    },
    /* ── versions ────────────────────────────────────────────────────────
       The learner's bench IS git, so the history already exists — it only
       lacked a door. Every 💾 is a commit; these two read them back, so a
       saved block can show what changed and when, and bring an old draft
       back. Learners watch version control exist before anyone says the
       word (and an audit can see that they iterated, which no screenshot
       can fake). */
    history: function (path, fromEl, limit) {   /* → [{sha, when, message}] */
      if (HERE.test(path || "")) return here.history(path);
      var t = this.target(fromEl);
      if (!t.repo || !t.pat) return Promise.resolve([]);
      var p = this.resolve(path, fromEl);
      return fetch("https://api.github.com/repos/" + t.repo + "/commits?path="
                   + encodeURIComponent(p) + "&per_page=" + (limit || 20),
        { headers: { Authorization: "Bearer " + t.pat, Accept: "application/vnd.github+json" } })
        .then(function (r) { return r.ok ? r.json() : []; })
        .then(function (list) {
          return (Array.isArray(list) ? list : []).map(function (c) {
            return { sha: c.sha,
                     when: ((c.commit || {}).author || {}).date || "",
                     message: ((c.commit || {}).message || "").split("\n")[0] };
          });
        })
        .catch(function () { return []; });
    },
    readAt: function (path, sha, fromEl) {      /* → text | null */
      if (HERE.test(path || "")) return here.readAt(path, sha);
      var t = this.target(fromEl);
      if (!t.repo || !t.pat) return Promise.resolve(null);
      var p = this.resolve(path, fromEl);
      return fetch("https://api.github.com/repos/" + t.repo + "/contents/" + p
                   + "?ref=" + encodeURIComponent(sha),
        { headers: { Authorization: "Bearer " + t.pat,
                     Accept: "application/vnd.github.v3.raw" } })
        .then(function (r) { return r.ok ? r.text() : null; })
        .catch(function () { return null; });
    },
    write: function (path, text, message, sha, fromEl, _retried) {   /* → new sha */
      if (HERE.test(path || "")) return here.write(path, text, message, sha);
      var t = this.target(fromEl), self = this;
      if (!t.repo || !t.pat) return Promise.reject(new Error("no bench connected"));
      path = this.resolve(path, fromEl);
      var body = { message: message || ("✍️ " + path),
                   content: btoa(unescape(encodeURIComponent(text))) };
      if (sha) body.sha = sha;
      return fetch("https://api.github.com/repos/" + t.repo + "/contents/" + path,
        { method: "PUT",
          headers: { Authorization: "Bearer " + t.pat, Accept: "application/vnd.github+json",
                     "Content-Type": "application/json" },
          body: JSON.stringify(body) })
        .then(function (r) {
          /* stale sha (saved from another device since we loaded): take the
             live sha once and lay this text on top — same file, same owner,
             last write wins is the RIGHT rule for a one-person file */
          if ((r.status === 409 || r.status === 422) && !_retried) {
            /* "/"-prefixed: the path is already resolved — re-resolving a
               relative spelling here would prefix the lesson folder twice */
            return self.read("/" + path, fromEl).then(function (f) {
              return self.write("/" + path, text, message, f && f.sha, fromEl, true);
            });
          }
          /* GitHub says 404 for "repo exists but your key can't see it" —
             to a learner that reads as a missing file. Name the repo, so a
             key-grant gap is visible instead of mystifying. */
          if (r.status === 404) throw new Error("your key can't write to " + t.repo + " — reconnect with a key that covers your space");
          if (!r.ok) throw new Error("HTTP " + r.status);
          return r.json().then(function (j) {
            /* A SAVE IS THE MOMENT THE LEARNER MEANT SOMETHING (Michel,
               2026-08-11). Anything that wants to ride along on an
               intentional write — the progress record does — listens here,
               so nothing needs a timer of its own. */
            try { document.dispatchEvent(new CustomEvent("lc-bench-write", { detail: { path: path } })); } catch (e) {}
            /* a file just created exists: teach the peek cache, so
               read-after-write never trusts a stale tree */
            if (self._trees[t.repo]) self._trees[t.repo] = self._trees[t.repo]
              .then(function (s) { if (s) s[path] = 1; return s; });
            return (j.content && j.content.sha) || "";
          });
        });
    }
  };

  /* ── ✋ BEFORE A SAVE, THE OTHER HAND (Michel, 2026-12-15: two partners on one
     file — "when they try to save, it should first signal if conflicts …
     BEFORE save or merge"). A save first reads the live file: when someone
     saved since this copy was opened, nothing is written until the learner
     chooses — merge (only when the two sets of changes touch different
     lines), take theirs, keep mine, or cancel. lcMerge3 is git's three-way
     merge, by lines: base = the copy opened, mine = the editor, theirs = live. */
  function lcHunks(a, b) {
    var n = a.length, m = b.length, i, j, L = [];
    for (i = 0; i <= n; i++) { L.push(new Array(m + 1).fill(0)); }
    for (i = n - 1; i >= 0; i--) for (j = m - 1; j >= 0; j--)
      L[i][j] = a[i] === b[j] ? L[i + 1][j + 1] + 1 : Math.max(L[i + 1][j], L[i][j + 1]);
    var out = [], h = null; i = 0; j = 0;
    function open() { if (!h) h = { start: i, end: i, lines: [] }; }
    function close() { if (h) { out.push(h); h = null; } }
    while (i < n || j < m) {
      if (i < n && j < m && a[i] === b[j]) { close(); i++; j++; }
      else if (j < m && (i >= n || L[i][j + 1] >= L[i + 1][j])) { open(); h.lines.push(b[j]); j++; }
      else { open(); i++; h.end = i; }
    }
    close();
    return out;
  }
  window.lcMerge3 = function (base, mine, theirs) {
    var B = String(base).split("\n"), M = lcHunks(B, String(mine).split("\n")), T = lcHunks(B, String(theirs).split("\n"));
    var all = M.map(function (h) { return { h: h, who: "m" }; }).concat(T.map(function (h) { return { h: h, who: "t" }; }))
      .sort(function (x, y) { return x.h.start - y.h.start || x.h.end - y.h.end; });
    var touch = function (x, y) { return x.start === y.start || (x.start < y.end && y.start < x.end); };
    var conflicts = [], take = [];
    all.forEach(function (e) {
      var prev = take.length ? take[take.length - 1] : null;
      if (prev && prev.who !== e.who && touch(prev.h, e.h)) {
        if (prev.h.start === e.h.start && prev.h.end === e.h.end && prev.h.lines.join("\n") === e.h.lines.join("\n")) return;   /* the same change, twice */
        conflicts.push(Math.min(prev.h.start, e.h.start) + 1);
        return;
      }
      take.push(e);
    });
    var res = [], at = 0;
    take.forEach(function (e) { res = res.concat(B.slice(at, e.h.start), e.h.lines); at = Math.max(at, e.h.end); });
    res = res.concat(B.slice(at));
    return { clean: !conflicts.length, text: res.join("\n"), conflicts: conflicts };
  };
  function lcAskBox(el, html, buttons) {
    return new Promise(function (done) {
      var host = (el.closest && el.closest(".lc-bench-slot")) || el;
      var old = host.parentNode && host.parentNode.querySelector(":scope > .lc-bench-ask");
      if (old) old.remove();
      var box = document.createElement("div");
      box.className = "lc-bench-ask";
      box.setAttribute("role", "alertdialog");
      box.style.cssText = "border:1px solid #f0b429;background:#fffbea;border-radius:8px;padding:0.6em 0.9em;margin:0.4em 0;font-size:0.92em";
      box.innerHTML = '<div class="lc-bench-ask-msg">' + html + '</div><div class="lc-bench-ask-btns" style="display:flex;gap:0.4em;flex-wrap:wrap;margin-top:0.5em"></div>';
      buttons.forEach(function (b) {
        var x = document.createElement("button");
        x.type = "button"; x.textContent = b[1]; x.setAttribute("data-choice", b[0]);
        x.style.cssText = "padding:0.3em 0.8em;border-radius:6px;border:1px solid #d0d7de;background:#fff;cursor:pointer";
        x.addEventListener("click", function () { if (b[0] !== "keep-open") { box.remove(); done(b[0]); } });
        box.querySelector(".lc-bench-ask-btns").appendChild(x);
      });
      host.parentNode.insertBefore(box, host.nextSibling);
      box._lcDone = done;
      try { box.scrollIntoView({ block: "nearest" }); } catch (e) { }
    });
  }
  window.lcAskBox = lcAskBox;
  /* → {text, sha} to write · {load, text, sha} to take theirs · null: cancelled */
  window.lcBench.guard = function (path, fromEl, base, mine, sha) {
    var self = this;
    return self.read(path, fromEl).then(function (f) {
      if (!f || f.sha === null) return { text: mine, sha: sha || null };
      if (sha && f.sha === sha) return { text: mine, sha: sha };
      if (!sha && f.text === base) return { text: mine, sha: f.sha };
      if (f.text === mine) return { load: true, text: f.text, sha: f.sha };
      var m = window.lcMerge3(base, mine, f.text);
      var said = "✋ <b>Someone saved this file since you opened it</b> — your partner, or you on another device. ";
      var ask = m.clean
        ? lcAskBox(fromEl, said + "Your changes and theirs touch different lines: they can be merged.",
            [["merge", "🔀 Merge both, then save"], ["theirs", "📥 Take theirs"], ["cancel", "✖ Cancel"]])
        : lcAskBox(fromEl, said + "You both changed line" + (m.conflicts.length > 1 ? "s " : " ") + m.conflicts.join(", ") + ".",
            [["theirs", "📥 Take theirs"], ["mine", "💪 Keep mine (theirs is lost)"], ["cancel", "✖ Cancel"]]);
      return ask.then(function (c) {
        if (c === "merge") return { text: m.text, sha: f.sha, merged: true };
        if (c === "mine") return { text: mine, sha: f.sha };
        if (c === "theirs") return { load: true, text: f.text, sha: f.sha };
        return null;
      });
    });
  };
  /* ── 🔑 JOIN HERE, JUST IN TIME (Michel, 2026-12-15: "the onboarding should
     be made on the fly … a bit like for the agents"). No join page first: the
     first 💾 of a learner with no bench connected asks for their key right
     there, finds their bench — <hub>-<login> in the org the course is read
     from, the hub being the template repo their key can see — pairs it, and
     the save goes on. → true when connected. */
  window.lcBench.join = function (fromEl) {
    var self = this;
    var t0 = self.target(fromEl);
    if (t0.repo && t0.pat) return Promise.resolve(true);
    var src = "";
    var root = (fromEl && fromEl.closest && fromEl.closest(".lc-run[data-lc-src]")) || document.querySelector(".lc-run[data-lc-src]");
    src = root ? root.getAttribute("data-lc-src") || "" : "";
    if (!src) try { (location.hash.replace(/^#/, "")).split("&").forEach(function (kv) { var p = kv.split("="); if (p[0] === "src") src = decodeURIComponent(p[1] || ""); }); } catch (e) { }
    var om = /^gh:([^\/]+)\//.exec(src);
    var org = om ? om[1] : "";
    var keyUrl = "https://github.com/settings/tokens/new?scopes=repo&description=" + encodeURIComponent("Lightcode course key — " + (org || "my bench"));
    return new Promise(function (done) {
      lcAskBox(fromEl,
        "🔑 <b>Connect once to keep your work</b> in your own space on GitHub. " +
        "<a href=\"" + keyUrl + "\" target=\"_blank\" rel=\"noopener\">Create your key</a> (tick <b>repo</b>, expiration: 4 months), then paste it:" +
        "<form class=\"lc-join-here\" style=\"display:flex;gap:0.4em;flex-wrap:wrap;margin-top:0.4em\">" +
        "<input type=\"password\" class=\"lc-join-key\" placeholder=\"ghp_… or github_pat_…\" autocomplete=\"off\" spellcheck=\"false\" aria-label=\"Your key\" style=\"flex:1;min-width:12em;padding:0.3em 0.6em;border:1px solid #d0d7de;border-radius:6px\">" +
        "<button type=\"submit\" style=\"padding:0.3em 0.9em;border-radius:6px;border:1px solid #0066cc;background:#0066cc;color:#fff;font-weight:600\">Connect</button></form>" +
        "<div class=\"lc-join-msg\" style=\"margin-top:0.3em\"></div>",
        [["cancel", "✖ Not now"]]).then(function () { done(false); });
      var box = document.querySelector(".lc-bench-ask .lc-join-here").closest(".lc-bench-ask");
      var form = box.querySelector("form"), msg = box.querySelector(".lc-join-msg");
      var gh = function (pat, p) { return fetch("https://api.github.com" + p, { headers: { Authorization: "Bearer " + pat, Accept: "application/vnd.github+json" }, cache: "no-store" }); };
      form.addEventListener("submit", function (e) {
        e.preventDefault();
        var pat = (box.querySelector(".lc-join-key").value || "").trim();
        if (!pat) return;
        msg.textContent = "Checking…";
        var login = "";
        gh(pat, "/user").then(function (r) { return r.ok ? r.json() : null; }).then(function (u) {
          if (!u || !u.login) throw new Error("GitHub does not recognise this key — expired, revoked, or mistyped.");
          login = u.login;
          try { localStorage.setItem("lc_ed_pat", pat); localStorage.setItem("lc_gh_user", JSON.stringify(u)); localStorage.setItem("lc_gh_user_for", pat); } catch (e2) { }
          if (!org) throw new Error("this page does not say which class it belongs to.");
          return gh(pat, "/orgs/" + org + "/repos?per_page=100").then(function (r) { return r.ok ? r.json() : []; });
        }).then(function (repos) {
          var hubs = (repos || []).filter(function (x) { return x.is_template && !x.fork; })
            .sort(function (a, b) { return new Date(b.updated_at || 0) - new Date(a.updated_at || 0); });
          if (!hubs.length) throw new Error("@" + login + " sees no class in " + org + " yet — accept your invitation, or ask your teacher.");
          var bench = hubs[0].name + "-" + login;
          return gh(pat, "/repos/" + org + "/" + bench).then(function (r) {
            if (!r.ok) throw new Error("no bench yet for @" + login + " (" + org + "/" + bench + ") — your teacher builds it; try again after.");
            try { localStorage.setItem("lc_ed_repo", org + "/" + bench); localStorage.setItem("lc_ed_session", hubs[0].name); } catch (e3) { }
            msg.textContent = "✅ Connected, @" + login + " — your space: " + org + "/" + bench;
            if (window.lcUserPillRefresh) window.lcUserPillRefresh();
            setTimeout(function () { box.remove(); done(true); }, 700);
          });
        }).catch(function (err) { msg.textContent = "❌ " + (err.message || err); });
      });
    });
  };

  /* ── 🕘 versions panel — ONE implementation, attached by a component in
     a single call. Deliberately isolated and deliberately dull to remove:
     deleting the lcVersions.attach(...) line takes the feature out of a
     component entirely, and deleting this block takes it out everywhere.
     Nothing else in the engine knows it exists (Michel 2026-08-03: low
     intrusion, easy undo). */
  /* the message a first save writes for the author's untouched starter —
     shared so the panel can recognise it, and so it reads correctly on
     GitHub too, not only in our list */
  window.lcStarterMsg = "📄 starter — before my first change";

  /* line diff by longest-common-subsequence — small enough to stay honest,
     and readable: what that version said vs what you hold now. ONE diff:
     the versions panel's compare and the pad's 🎞 replay both read it. */
  window.lcDiffLines = function (a, b) {
    var A = String(a).split("\n"), B = String(b).split("\n");
    var m = A.length, n = B.length, i, j, L = [];
    for (i = 0; i <= m; i++) L.push(new Array(n + 1).fill(0));
    for (i = m - 1; i >= 0; i--)
      for (j = n - 1; j >= 0; j--)
        L[i][j] = A[i] === B[j] ? L[i + 1][j + 1] + 1 : Math.max(L[i + 1][j], L[i][j + 1]);
    var out = []; i = 0; j = 0;
    while (i < m && j < n) {
      if (A[i] === B[j]) { out.push(["same", A[i]]); i++; j++; }
      else if (L[i + 1][j] >= L[i][j + 1]) { out.push(["del", A[i]]); i++; }
      else { out.push(["add", B[j]]); j++; }
    }
    while (i < m) { out.push(["del", A[i]]); i++; }
    while (j < n) { out.push(["add", B[j]]); j++; }
    return out;
  };
  window.lcVersions = {
    attach: function (o) {
      /* o = { path, el, anchor, current(), apply(text), css, diff?, play?, onSelect?, onClose? }
         o.diff(box, olderText) is OPTIONAL: a component that knows its data
         is not lines (a grid's rows) renders the difference its own way.
         Without it, the line diff below is used.
         o.play() OPTIONAL: the panel then carries a 🎞 play button at its
         head (the pad's replay lives HERE, not in the bar — Michel,
         2026-10-06: one place for the history). o.onSelect(commit): every
         row is then selectable, a click shows that version read-only.
         o.onClose(): told when the list folds, so a replay can stop. */
      var css = o.css || "lc-ver";
      var btn = document.createElement("button");
      btn.type = "button";
      btn.className = css + "-btn";
      btn.hidden = true;                    /* no file yet, no history */
      btn.textContent = "🕘 Versions";
      btn.title = "Every version you saved — read it, compare it, bring it back";
      var panel = null;
      btn.setAttribute("aria-pressed", "false");   /* an on/off button says which */
      var playBtn = null;
      function close() {
        if (panel && panel.parentNode) panel.parentNode.removeChild(panel);
        panel = null; playBtn = null;
        btn.setAttribute("aria-pressed", "false");
        if (o.onClose) { try { o.onClose(); } catch (e) {} }
      }
      /* the row of the version being shown (a replay frame, a picked row) */
      function mark(sha) {
        if (!panel) return;
        panel.querySelectorAll("li[data-sha]").forEach(function (li) {
          li.classList.toggle("selected", !!sha && li.getAttribute("data-sha") === sha);
        });
      }
      function whenLabel(iso) {
        if (!iso) return "saved";
        var d = new Date(iso);
        return isNaN(d) ? iso : d.toLocaleString();
      }
      var diffLines = window.lcDiffLines;   /* the one line diff, shared with the pad's replay */
      function showDiff(box, older) {
        var rows = diffLines(older, o.current());
        box.innerHTML = "";
        rows.forEach(function (r) {
          var line = document.createElement("span");
          line.className = r[0];
          line.textContent = (r[0] === "add" ? "+ " : r[0] === "del" ? "- " : "  ") + r[1];
          box.appendChild(line);
        });
        if (!rows.some(function (r) { return r[0] !== "same"; }))
          box.textContent = "Identical to what you have now.";
      }
      btn.addEventListener("click", function () {
        if (panel) { close(); return; }
        panel = document.createElement("div");
        panel.className = css + "-panel";
        btn.setAttribute("aria-pressed", "true");
        panel.innerHTML = "<ol><li>⏳ reading your history…</li></ol>";
        /* a host that draws its own tabs (the pad's tools=) hands a mount;
           otherwise the panel follows the anchor, as ever */
        if (o.mount) o.mount.appendChild(panel);
        else { var at = o.anchor || btn.parentNode; at.parentNode.insertBefore(panel, at.nextSibling); }
        window.lcBench.history(o.path, o.el).then(function (list) {
          if (!panel) return;
          if (!list.length) {
            panel.innerHTML = "<ol><li>No versions yet — 💾 writes the first one.</li></ol>";
            if (o.head && o.head.length) panel.insertBefore(makeHead(0), panel.firstChild);
            return;
          }
          var ol = document.createElement("ol");
          var box = document.createElement("div");
          box.className = css + "-diff"; box.hidden = true;
          list.forEach(function (c, n) {
            var li = document.createElement("li");
            li.setAttribute("data-sha", String(c.sha));
            /* the starter is the AUTHOR's text, not the learner's first
               draft — say so, or the oldest row misattributes the lesson */
            var isStarter = String(c.message || "").indexOf(window.lcStarterMsg) === 0;
            li.className = isStarter ? "starter" : (n === 0 ? "now" : "");
            if (o.onSelect) {
              li.classList.add("pick");
              li.tabIndex = 0;
              li.title = "Show this version — read-only, nothing is written";
              var pick = function (e) {
                if (e.target && e.target.tagName === "BUTTON") return;
                e.preventDefault();
                mark(String(c.sha));
                o.onSelect(c);
              };
              li.addEventListener("click", pick);
              li.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") pick(e); });
            }
            var when = document.createElement("span");
            when.className = css + "-when";
            when.textContent = isStarter
              ? "the lesson's starter · " + whenLabel(c.when)
              : whenLabel(c.when) + (n === 0 ? " · latest" : "");
            /* the version's name — what the learner said they did when a pad
               asked (comment="true"); a plain save shows its pad's name */
            var msg = document.createElement("span");
            msg.className = css + "-msg";
            msg.textContent = isStarter ? "" : String(c.message || "").replace(/^✍️\s*/, "").split("\n")[0];
            var sha = document.createElement("span");
            sha.className = css + "-sha";
            sha.textContent = String(c.sha).slice(0, 7);
            var cmp = document.createElement("button");
            cmp.type = "button"; cmp.textContent = "compare";
            var use = document.createElement("button");
            use.type = "button"; use.textContent = "bring back";
            cmp.addEventListener("click", function () {
              cmp.textContent = "…";
              window.lcBench.readAt(o.path, c.sha, o.el).then(function (t) {
                cmp.textContent = "compare";
                if (t == null) { window.lcxToast && window.lcxToast("Could not read that version.", false); return; }
                box.hidden = false;
                box.innerHTML = "";
                (o.diff || showDiff)(box, t);
              });
            });
            use.addEventListener("click", function () {
              window.lcBench.readAt(o.path, c.sha, o.el).then(function (t) {
                if (t == null) { window.lcxToast && window.lcxToast("Could not read that version.", false); return; }
                o.apply(t); close();
                window.lcxToast && window.lcxToast("Older version loaded — 💾 to keep it", true);
              });
            });
            li.appendChild(when); li.appendChild(msg); li.appendChild(sha);
            li.appendChild(cmp); li.appendChild(use);
            ol.appendChild(li);
          });
          panel.innerHTML = "";
          if (o.play || (o.head && o.head.length)) panel.appendChild(makeHead(list.length));
          panel.appendChild(ol); panel.appendChild(box);
        });
      });
      /* the panel's head: 🎞 Replay when the component plays, then whatever
         the component hands in (the pad's ↺ Start over — Michel, 2026-10-11:
         "Start over should be inside the versions panel") */
      function makeHead(count) {
        var head = document.createElement("div");
        head.className = css + "-head";
        if (o.play && count) {
          playBtn = document.createElement("button");
          playBtn.type = "button"; playBtn.className = css + "-play";
          playBtn.textContent = "🎞 Replay";
          playBtn.title = "Watch your document grow, version by version — read-only, nothing is written";
          playBtn.addEventListener("click", function () { o.play(); });
          var hint = document.createElement("span");
          hint.className = css + "-hint";
          hint.textContent = count + " version" + (count === 1 ? "" : "s") + " · click one to see it";
          head.appendChild(playBtn); head.appendChild(hint);
        }
        (o.head || []).forEach(function (el) { el.hidden = false; head.appendChild(el); });
        return head;
      }
      return { button: btn, close: close, mark: mark,
               playButton: function () { return playBtn; },
               isOpen: function () { return !!panel; },
               open: function () { if (!panel) btn.click(); },
               reveal: function () { btn.hidden = false; } };
    }
  };

  /* The knobs the learner actually moved, as {name: value}. This is the same
     walk that used to answer only "did anything change?" — the map is what a
     commit needs, and the boolean threw it away. */
  function changedKnobs() {
    var out = {}, any = false;
    Array.prototype.forEach.call(
      document.querySelectorAll("#lcx-edit-body input[data-knob]"),
      function (inp) {
        var cur = inp.type === "checkbox" ? (inp.checked ? "true" : "false") : (inp.value || "").trim();
        if (cur === (inp.dataset.orig || "")) return;
        out[inp.getAttribute("data-knob")] = cur; any = true;
      });
    return any ? out : null;
  }

  function keepChanges() {
    /* Inside a runner render the true source is the RENDERED file (the /run
       page itself has no_edit and knows nothing) — the runner stamps it on
       its root. Resolve BEFORE apply(): re-rendering a component detaches
       curEl, and closest() on a detached node finds no ancestors. */
    var runRoot = curRunRoot || (curEl && curEl.closest ? curEl.closest(".lc-run[data-lc-src-path]") : null);
    /* Same trap, same reason, one question later: which file owns this block?
       Inside a bench slot the answer is the learner's own, and after apply()
       the detached curEl can no longer be asked — both were taken at open(). */
    var slot = curSlotFile || curSlot || ((window.lcBenchSlotOf && curEl) ? window.lcBenchSlotOf(curEl) : null);
    apply();
    var pat = localStorage.getItem("lc_ed_pat"), repo = localStorage.getItem("lc_ed_repo");
    var fabEl = document.getElementById("ed-fab");
    var pagePath = fabEl && fabEl.dataset ? fabEl.dataset.pagePath : "";
    var ta = document.getElementById("lcx-content");
    var commitRepo = (runRoot && runRoot.dataset.lcSrcRepo) || repo;
    var commitPath = runRoot ? runRoot.dataset.lcSrcPath : (pagePath ? "docs/" + pagePath : "");

    var knobs = changedKnobs();
    /* _origVal must be non-empty to anchor on: an empty needle matches at
       every offset, which is not a position at all. */
    var textChanged = !!(ta && _origVal && ta.value !== _origVal);
    if (!knobs && !textChanged) { closeDlg(); return; }   // nothing moved

    /* the frame's gear: the file is the text, no anchor to look for */
    if (slot && curSlotFile) {
      var whole = ta.value;
      slot.save(function () { return whole; }, "Inline edit: " + ((document.getElementById("lcx-edit-title") || {}).textContent || "file").replace(/^✏️\s*/, ""))
        .then(function (sha) { lcxToast("Saved" + (sha ? " · " + String(sha).slice(0, 7) : "") + " ✓", true); })
        .catch(function (e) { lcxToast("Save failed: " + (e && e.message ? e.message : e), false); });
      closeDlg();
      return;
    }

    /* Which one of the identical blocks is this? Rank it among the page's
       blocks whose source text matches, so an ambiguous file position is
       resolved by WHERE the learner clicked, not by hoping for uniqueness. */
    var ordinal = null;
    if (textChanged) {
      try {
        var same = Array.prototype.filter.call(
          (MAIN || document).querySelectorAll(curEl ? curEl.tagName : "p"),
          function (n) { return (n.textContent || "").trim() === _origVal; });
        var k = same.indexOf(curEl);
        if (k >= 0) ordinal = k;
      } catch (e) {}
    }
    var label = ((document.getElementById("lcx-edit-title") || {}).textContent || "block").replace(/^✏️\s*/, "");
    var xf = editTransform({
      id: curId,
      knobs: knobs,
      text: textChanged ? { before: _origVal, after: ta.value, ordinal: ordinal } : null
    });

    /* A bench slot OWNS its file, so it does the writing: it creates the file
       the learner has never had, lays the author's starter down first so the
       first change is readable in 🕘, and repaints from what was saved.
       Routing this through commitTransform instead 404s on that first save. */
    if (slot) {
      slot.save(xf, "Inline edit: " + label).then(function (sha) {
        lcxToast("Saved" + (sha ? " · " + String(sha).slice(0, 7) : "") + " ✓", true);
      }).catch(function (e) {
        lcxToast("Save failed: " + (e && e.message ? e.message : e), false);
      });
      closeDlg();
      return;
    }

    /* A PAGE SERVED BY THE HOST IT CAME FROM (Michel, 2026-10-22: the gear's
       Save asked a page of his own host to "create an account"): its source
       is a file on this origin, so the block goes back there — the whole
       file read with its version, the block replaced, written through the
       here: door. A read-only host says so; a stale version is refused. */
    var hereSrc = (runRoot && runRoot.dataset.lcSrc) || "";
    if (hereSrc.indexOf(location.origin + "/_md/") === 0 && window.lcBench) {
      var hp = "here:" + hereSrc.slice((location.origin + "/_md/").length);
      window.lcBench.read(hp).then(function (f) {
        if (!f) throw new Error("not on the host: " + hp.slice(5));
        var next; try { next = xf(f.text); } catch (e) { next = null; }
        if (next == null) { lcxToast("Couldn't safely locate this block in the page source — save it via the ✏️ page editor.", false); return; }
        return window.lcBench.write(hp, next, "Inline edit: " + label, f.sha).then(function () {
          lcxToast("Saved on the host ✓ — the old copy in __backup/", true);
        });
      }).catch(function (e) { lcxToast("Save failed: " + (e && e.message ? e.message : e), false); });
      closeDlg();
      return;
    }

    if (pat && commitRepo && commitPath) {
      /* on confirmed commit, refresh the fence snapshot so the NEXT edit
         anchors on the committed content — without this a second Keep after
         a successful one can't match the file until a reload (stale anchor),
         and a second ⚙️ hands back the wire the learner already replaced */
      var okId = curId, okSnap = curSnap, okVal = ta ? ta.value : "";
      var okKnobs = knobs, okText = textChanged;
      commitTransform(pat, commitRepo, commitPath, xf, label, function (sha) {
        lcxToast("Saved" + (sha ? " · " + String(sha).slice(0, 7) : "") + " ✓", true);
        if (!okId || !window.lcSetSourceOf) return;
        var s = parseSrc(okSnap); if (!s) return;
        if (okKnobs) Object.keys(okKnobs).forEach(function (n) { s.setAttribute(n, okKnobs[n]); });
        if (okText) {
          var c = s.querySelector("code");
          if (c) c.textContent = okVal + "\n"; else s.textContent = okVal;
        }
        window.lcSetSourceOf(okId, s.outerHTML);
      });
      closeDlg();
      return;
    }
    var go = window.confirm("Your changes live only in this browser — reload and they're gone.\n\nCreate an account to keep them?");
    /* the onboarding journey moved to the private courses/ tier; the public
       entry for anonymous learners is now the courses landing */
    if (go) location.href = window.lcResolveUrl ? window.lcResolveUrl("/courses/") : "/courses/";
  }

  function boot() {
    MAIN = document.querySelector("main.markdown-body") || document.querySelector("main");
    ghost = document.getElementById("lcx-ghost");
    gear = document.getElementById("lcx-gear");
    dlg = document.getElementById("lcx-edit");
    onTap(document.getElementById("lcx-close"), closeDlg);
    onTap(document.getElementById("lcx-apply"), apply);
    onTap(document.getElementById("lcx-keep"), keepChanges);
    onTap(document.getElementById("lcx-note-send"), keepNote);
    onTap(document.getElementById("lcx-tab-edit"), function () { showTab("edit"); });
    onTap(document.getElementById("lcx-tab-notes"), function () { showTab("notes"); });
    /* Click the backdrop to close. The catch: a <dialog>'s own resize corner
       and its backdrop BOTH report the dialog as the click target, so
       dragging the corner made the editor vanish the moment you let go.
       Target alone cannot tell them apart — position can: the backdrop is
       everything OUTSIDE the dialog's box. */
    var _outside = function (e) {
      var r = dlg.getBoundingClientRect();
      return e.clientX < r.left || e.clientX > r.right ||
             e.clientY < r.top  || e.clientY > r.bottom;
    };
    var _pressedOut = false;
    dlg.addEventListener("pointerdown", function (e) {
      _pressedOut = (e.target === dlg) && _outside(e);
    });
    dlg.addEventListener("click", function (e) {
      /* both ends of the gesture on the backdrop — a resize starts on the
         corner (inside) and so never qualifies */
      if (e.target === dlg && _pressedOut && _outside(e)) closeDlg();
      _pressedOut = false;
    });

    document.addEventListener("pointermove", track);
    document.addEventListener("pointerdown", track);   // reveal on tap (touch has no hover)
    gear.addEventListener("pointerenter", keep);
    gear.addEventListener("pointerleave", scheduleHide);
    function activate(e) { e.preventDefault(); e.stopPropagation(); if (ghostEl) open(ghostEl); }
    gear.addEventListener("pointerdown", activate);   // fire on pointerdown so nothing can swallow it
    gear.addEventListener("click", activate);         // fallback for engines without pointer events
    window.addEventListener("scroll", hideGhost, true);
    window.addEventListener("resize", hideGhost);
  }
  if (document.readyState !== "loading") boot(); else document.addEventListener("DOMContentLoaded", boot);
})();

</script>
