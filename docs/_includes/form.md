{%- comment -%}
Form — key/value object editor rendered as an AG Grid, activated from md + IAL.

Inline, data in the code block (YAML or JSON per format=""):
  ```yaml
  name: Lucky
  species: dog
  adopted: true
  ```
  {: .form title="Lucky" editable="true" }

Master/detail: {: .form bound="grid-id" } renders whichever row the bound
datagrid publishes, and republishes edits back to it.

compute="photo = 'https://…?id=' + str(pic)" — ƒ fields the card derives from
the row it shows (same spelling as the grid's ƒ columns, "col = expr; …"),
evaluated in the page runtime. The row it reads stays as it is: the table a
card follows never grows a column it was not asked for.

File-backed (div.lc-form-src emitted by the code include): fetches
data-raw / data-cdn and renders the same form.

Also exports window.lcRenderFormFromJson — the Python bridge for
show.form(obj) in .run blocks.

Auto-included by docs/_layouts/default.html.
{%- endcomment -%}

<style>
.lc-form-url { display: inline-flex; gap: .6em; align-items: baseline; max-width: 100%; }
.lc-form-url > span { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; min-width: 0; }
.lc-form-open { flex: none; font-size: .85em; padding: 0 .5em; border: 1px solid #c7d2e0; border-radius: 1em; color: #0066cc; text-decoration: none; background: #fff; }
.lc-form-open:hover, .lc-form-open:focus-visible { border-color: #0066cc; background: #eff6ff; }
.lc-form-busy button.lc-form-verb { background: #cbd5e1; color: #eef2f7; cursor: progress; }
.lc-form { border: 1px solid #d0d0d0; border-radius: 8px; overflow: hidden; margin: 1em 0; background: white; }
.lc-form-title { background: #f3f4f6; padding: 0.45em 0.9em; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.85em; color: #444; border-bottom: 1px solid #d0d0d0; display: flex; align-items: center; gap: 0.5em; }
.lc-form-title .lc-form-name { color: #222; font-weight: 600; }
.lc-form-title .lc-form-meta { margin-left: auto; font-size: 0.75em; text-transform: uppercase; color: var(--lc-ink-mute, #616161); letter-spacing: 0.05em; }
.lc-form-grid { width: 100%; position: relative; }
/* a form is a narrow thing — often beside a datagrid: half the theme's padding */
.lc-form-grid.ag-theme-alpine { --ag-cell-horizontal-padding: 12px; }
.lc-form-grip { position: absolute; top: 0; bottom: 0; width: 7px; cursor: col-resize; z-index: 3; touch-action: none; }
.lc-form-grip:hover, .lc-form-grip.lc-form-grip-on { background: linear-gradient(90deg, transparent 2px, #0066cc 2px, #0066cc 4px, transparent 4px); }
.lc-form-grid .ag-cell.lc-form-label-cell { color: #0066cc; font-weight: 600; background: #fafbfc; }
/* a required value left blank: marked, never refused on sight */
.lc-form-grid .ag-cell.lc-form-missing { background: #fff7ed; box-shadow: inset 3px 0 #f59e0b; }
.lc-form-grid .ag-cell.lc-form-label-cell:hover { background: #fafbfc !important; }
.lc-form-grid .ag-row-hover .lc-form-label-cell { background: #fafbfc !important; }
.lc-form-bool { display: flex; align-items: center; gap: 0.5em; height: 100%; }
.lc-form-refpick { display: flex; align-items: center; height: 100%; cursor: pointer; gap: .4em; }
.lc-form-refpick .lc-form-refval { flex: 1; }
.lc-form-refpick .lc-form-refcaret { color: var(--lc-ink-mute, #616161); }
.lc-form-refbox { display: flex; align-items: center; gap: .4em; height: 100%; }
.lc-form-refbox > :first-child { flex: 1; min-width: 0; }
.lc-form-refname { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.lc-form-refopen { flex: none; font: inherit; font-size: .8em; line-height: 1; padding: .15em .35em; border: 1px solid #c7d2e0; border-radius: .5em; background: #fff; color: #475569; cursor: pointer; }
.lc-form-refopen:hover, .lc-form-refopen:focus-visible { border-color: #0066cc; color: #0066cc; background: #eff6ff; }
.lc-form-refpick:hover .lc-form-refcaret, .lc-form-refpick:focus-visible .lc-form-refcaret { color: #0066cc; }
.lc-form-bool .lc-form-bool-cb { margin: 0; accent-color: #0066cc; cursor: pointer; }
.lc-form-bool .lc-form-bool-cb:disabled { cursor: default; }
.lc-form-bool .lc-form-bool-t { color: #2a7a2a; font-weight: 600; }
.lc-form-bool .lc-form-bool-f { color: #b00; font-weight: 600; }
.lc-form-null { color: #aaa; font-style: italic; }
.lc-form-num { color: #087a40; }
.lc-form-cellbox { display: flex; align-items: center; height: 100%; overflow: hidden; }
.lc-form-grid .ag-cell-wrap-text { line-height: 1.5; padding-top: 6px; padding-bottom: 6px; word-break: normal; }
.lc-form-pills { display: flex; flex-wrap: wrap; align-items: center; gap: 4px; line-height: 1.2; padding: 4px 0; }
.lc-form-long { white-space: pre-wrap; line-height: 1.4; padding: 4px 0; overflow-wrap: anywhere; }
.lc-form-md { line-height: 1.45; padding: 2px 0; white-space: normal; overflow-wrap: anywhere; }
.lc-form-md > :first-child { margin-top: .2em; } .lc-form-md > :last-child { margin-bottom: .2em; }
.lc-form-md img { max-width: 100%; border-radius: 6px; }
.lc-form-pill { display: inline-flex; align-items: center; padding: 1px 9px; border-radius: 12px; background: #e7f1fe; color: #1756a9; font-size: 0.82em; border: 1px solid #c5dcf5; white-space: nowrap; line-height: 1.4; }
.lc-form-selectbox { display: inline-flex; align-items: center; gap: 0.4em; padding: 0 8px 0 10px; border: 1px solid #c5dcf5; background: #f5f9ff; border-radius: 4px; color: #1756a9; font-size: 0.88em; line-height: 1.7; max-width: 100%; box-sizing: border-box; }
.lc-form-selectbox-label { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.lc-form-selectbox-arrow { color: #6892c4; font-size: 0.85em; }
.lc-form-empty { padding: 0.9em 1em; color: var(--lc-ink-mute, #616161); font-style: italic; font-size: 0.9em; }
.lc-form-err { padding: 0.9em 1em; color: #b00; background: #fff5f5; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.85em; white-space: pre-wrap; }
.lc-form-verbs { display: flex; flex-wrap: wrap; gap: .4em; padding: .5em .75em .6em; border-top: 1px solid #eee; }
/* the verbs wear the page's action blue — Save, ▶ Run, ➕ New — one family
   of buttons (Michel, 2026-10-16: "elegant and homogeneous"); a verb the
   stage forbids is a quiet grey */
.lc-form-verb { font: inherit; font-size: .85em; font-weight: 500; padding: .35em 1em; border-radius: 6px; border: 1px solid #0066cc; background: #0066cc; color: #fff; cursor: pointer; }
.lc-form-verb:hover { background: #0052a3; border-color: #0052a3; }
/* not disabled= : the grey verb stays focusable and says why on a tap (a11y); its ink reads at 7:1 on the grey (axe flagged 2.4:1, Michel 2026-11-08) */
.lc-form-verb.lc-form-verb-off { border-color: #e5e7eb; background: #f3f4f6; color: #4b5563; cursor: default; }
</style>

<script>
(function () {
  if (window._lcFormReady) return;
  window._lcFormReady = true;

  /* shared helpers from code_chrome.md (parsed earlier — topbar include) */
  var escapeHtml  = window.lcEscapeHtml;
  var prettifyKey = window.lcPrettifyKey;
  var loadAgGrid  = window.lcAgGridReady;
  var parseDatagridText = window.lcParseDataText;

  /* the width a label needs, in the label cell's own font (bold, the grid's size) */
  var _measure = null;
  function textWidth(text, el) {
    _measure = _measure || document.createElement("canvas").getContext("2d");
    var cs = getComputedStyle(el);
    _measure.font = "600 " + (cs.fontSize || "14px") + " " + (cs.fontFamily || "sans-serif");
    return _measure.measureText(String(text || "")).width;
  }

  /* THE GRIP: the form has no header row, so AG Grid's own resize handle never
     shows. A thin bar on the line between label and value drags it; once
     dragged, the learner's width holds, row after row — otherwise the column
     re-fits when the form changes width (a pad's preview, a phone turned). */
  function wireLabelGrip(gridDiv, api, keep) {
    var grip = document.createElement("div");
    grip.className = "lc-form-grip";
    grip.title = "Drag to resize the labels";
    gridDiv.appendChild(grip);
    /* the learner's width outlives the row: a card that follows a datagrid
       repaints on every click, and the line stays where they dragged it */
    var mine = !!keep._lcLabelW;
    if (mine) api.setColumnWidths([{ key: "label", newWidth: keep._lcLabelW }]);
    function width() { var c = api.getColumn("label"); return c ? c.getActualWidth() : 0; }
    function place() { grip.style.left = (width() - 3) + "px"; }
    /* the canvas guess sized the first paint; the rendered cells have the
       last word — AG Grid fits the column to them, the cap still holds */
    function refit() {
      if (mine) return;
      api.autoSizeColumns(["label"], true);
      var cap = Math.max(60, gridDiv.clientWidth * 0.5);
      if (width() > cap) api.setColumnWidths([{ key: "label", newWidth: cap }]);
      place();
    }
    api.addEventListener("columnResized", place);
    api.addEventListener("firstDataRendered", refit);
    api.addEventListener("rowDataUpdated", refit);
    setTimeout(refit, 0);              /* the first render may already be done */
    grip.addEventListener("pointerdown", function (ev) {
      ev.preventDefault();
      var x0 = ev.clientX, w0 = width();
      grip.setPointerCapture(ev.pointerId);
      grip.classList.add("lc-form-grip-on");
      function move(e) {
        var max = Math.max(60, gridDiv.clientWidth - 40);
        keep._lcLabelW = Math.max(40, Math.min(max, w0 + e.clientX - x0));
        api.setColumnWidths([{ key: "label", newWidth: keep._lcLabelW }]);
        mine = true;
      }
      function up() {
        grip.classList.remove("lc-form-grip-on");
        grip.removeEventListener("pointermove", move);
        grip.removeEventListener("pointerup", up);
        grip.removeEventListener("pointercancel", up);
      }
      grip.addEventListener("pointermove", move);
      grip.addEventListener("pointerup", up);
      grip.addEventListener("pointercancel", up);
    });
    if (window.ResizeObserver) {
      var lastW = gridDiv.clientWidth;
      new ResizeObserver(function () {
        if (mine || !gridDiv.isConnected || gridDiv.clientWidth === lastW) return;
        lastW = gridDiv.clientWidth;
        refit();
      }).observe(gridDiv);
    }
  }

  function buildFormWrapper(opts) {
    var div = document.createElement("div");
    div.className = "lc-form";
    if (opts.id) div.id = "lc-form-" + opts.id;
    if (opts.id) div.setAttribute("data-lc-id", opts.id);
    var meta = "";
    if (opts.mode) meta = '<span class="lc-form-meta" style="font-style:italic; text-transform:none;">' + escapeHtml(opts.mode) + '</span>';
    else if (opts.format) meta = '<span class="lc-form-meta">' + escapeHtml(opts.format) + '</span>';
    var html = '<div class="lc-form-title"><span aria-hidden="true">☷ </span><span class="lc-form-name">' + escapeHtml(opts.title || "Form") + '</span>' + meta + '</div>';
    html += '<div class="lc-form-body"></div>';
    div.innerHTML = html;
    return div;
  }

  function setFormTitle(wrapper, title) {
    var nameEl = wrapper.querySelector(".lc-form-name");
    if (nameEl) nameEl.textContent = title;
  }

  function inferFormTitle(obj) {
    if (!obj || typeof obj !== "object" || Array.isArray(obj)) return "";
    return obj.name || obj.title || obj.label || obj.id || "";
  }

  function typeOfValue(v) {
    if (v === null || v === undefined) return "null";
    if (typeof v === "boolean") return "boolean";
    if (typeof v === "number") return "number";
    if (typeof v === "string") return "string";
    if (Array.isArray(v)) return "array";
    return "object";
  }

  function stringifyObject(o) {
    var label = (o && typeof o === "object" && !Array.isArray(o))
      ? (o.name || o.title || o.label || o.id || "")
      : "";
    if (label) return String(label);
    try {
      var s = JSON.stringify(o);
      if (s && s.length > 60) s = s.substring(0, 57) + "…";
      return s || String(o);
    } catch (e) { return String(o); }
  }

  /* a URL that IS a picture: an image extension, or an image-ish field name
     (photo/image/pic/avatar) — URL APIs like placedog carry no extension */
  window.lcIsPicture = function (k, v) { return isImageValue(k, v); };   /* the immersive walk's cards ask too (dataset.md) */
  window.lcSafeWords = function (h) { return lcSafeHtml(h); };
  function isImageValue(key, v) {
    return typeof v === "string" && /^https?:\/\//i.test(v) &&
      (/\.(png|jpe?g|gif|webp|svg|avif)([?#]|$)/i.test(v) ||
       /photo|image|pic|avatar/i.test(key || ""));
  }

  /* a classmate's markdown, shown on my page: no script, no handler, no
     javascript: link — words, pictures and links only */
  function lcSafeHtml(html) {
    var t = document.createElement("template");
    t.innerHTML = html;
    Array.prototype.forEach.call(t.content.querySelectorAll("script, style, iframe, object, embed, form, input, button, textarea, select, link, meta, base"), function (n) { n.remove(); });
    Array.prototype.forEach.call(t.content.querySelectorAll("*"), function (n) {
      Array.prototype.slice.call(n.attributes).forEach(function (a) {
        var nm = a.name.toLowerCase();
        if (nm.indexOf("on") === 0 || nm === "style" || nm === "srcdoc" ||
            ((nm === "href" || nm === "src" || nm === "xlink:href") && /^\s*(javascript|data|vbscript):/i.test(a.value) && !/^\s*data:image\//i.test(a.value))) n.removeAttribute(a.name);
      });
      if (n.tagName === "A") { n.setAttribute("target", "_blank"); n.setAttribute("rel", "noopener"); }
    });
    return t.innerHTML;
  }

  window.lcSafeHtml = lcSafeHtml;   /* a cell alone in its paragraph uses it too (cells.md) */

  function makeFormCellRenderer(opts) {
    var inner = function(params) {
      var t = params.data._type;
      var v = params.value;

      /* photo: an image URL shows the picture itself, not the string —
         a detail view earns its name (Adoption Day, 2026-07-31) */
      if (isImageValue(params.data._key, v)) {
        var im = document.createElement("img");
        im.src = v;
        im.alt = params.data._key || "photo";
        im.style.maxHeight = "96px";
        im.style.maxWidth = "100%";
        im.style.borderRadius = "6px";
        im.style.margin = "4px 0";
        return im;
      }

      /* gauge: a numeric field named in sliders="…" renders as a range input */
      var slid = opts.sliders && opts.sliders[params.data._key];
      if (slid) {
        var sw = document.createElement("div");
        sw.className = "lc-form-bool";
        var rng = document.createElement("input");
        rng.type = "range";
        rng.min = slid.min; rng.max = slid.max; rng.step = slid.step;
        rng.value = (v === null || v === undefined || isNaN(Number(v))) ? slid.min : v;
        rng.setAttribute("aria-label", String(params.data._key || "value"));
        rng.disabled = !opts.editable;
        rng.style.flex = "1";
        var rl = document.createElement("span");
        rl.className = "lc-form-num";
        rl.textContent = rng.value;
        if (opts.editable) {
          // keep the grid from hijacking the drag (row-select / cell focus)
          rng.addEventListener("mousedown", function (e) { e.stopPropagation(); });
          rng.addEventListener("touchstart", function (e) { e.stopPropagation(); }, { passive: true });
          rng.addEventListener("click", function (e) { e.stopPropagation(); });
          // update the label live while dragging, but only COMMIT on release —
          // committing on every input re-renders the cell and breaks the drag
          rng.addEventListener("input", function () { rl.textContent = rng.value; });
          rng.addEventListener("change", function () { params.node.setDataValue("value", Number(rng.value)); });
        }
        sw.appendChild(rng);
        sw.appendChild(rl);
        return sw;
      }

      /* a reference (a walk's dog): the value, a ⌄, the grid's own picklist
         (Michel, 2026-10-18: "in the form, the picklist for dogs is the old style") */
      var rp = opts.refs && opts.refs[params.data._key];
      if (rp && opts.editable && window.lcPickMenu) {
        var rw = document.createElement("div");
        rw.className = "lc-form-refpick";
        rw.setAttribute("role", "button");
        rw.setAttribute("tabindex", "0");
        rw.setAttribute("aria-label", "pick " + String(params.data._key || "value"));
        rw.innerHTML = "<span class='lc-form-refval'></span><span class='lc-form-refcaret'>⌄</span>";
        rw.firstChild.textContent = v == null ? "" : String(v);
        var openPick = function (e) {
          e.stopPropagation();
          window.lcPickMenu(rw, rp.map(function (n) { return { v: n, label: n, cur: n === String(v) }; }),
            function (n) { params.node.setDataValue("value", n); });
        };
        rw.addEventListener("mousedown", function (e) { e.stopPropagation(); });
        rw.addEventListener("click", openPick);
        rw.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); openPick(e); } });
        return rw;
      }

      /* pick list: a field named in options="field=a|b|c" renders as a dropdown */
      var picks = opts.options && opts.options[params.data._key];
      if (picks) {
        var pw = document.createElement("div");
        pw.className = "lc-form-bool";
        var sel = document.createElement("select");
        sel.className = "lc-form-select";
        sel.setAttribute("aria-label", String(params.data._key || "value"));
        sel.disabled = !opts.editable;
        sel.style.flex = "1";
        if (picks.indexOf(String(v)) < 0) {
          var ph = document.createElement("option");
          ph.value = ""; ph.textContent = (v == null || v === "") ? "— pick —" : String(v);
          sel.appendChild(ph);
        }
        var dz = opts.dresses && opts.dresses[params.data._key];
        picks.forEach(function (o) {
          var op = document.createElement("option");
          op.value = o; op.textContent = dz && window.lcEnumLook ? window.lcEnumLook(dz, o).label : o;
          if (String(v) === o) op.selected = true;
          sel.appendChild(op);
        });
        if (dz && window.lcEnumLook) { var lk0 = window.lcEnumLook(dz, v); if (lk0.style) sel.setAttribute("style", "flex:1;" + lk0.style); }
        if (opts.editable) {
          sel.addEventListener("mousedown", function (e) { e.stopPropagation(); });
          sel.addEventListener("click", function (e) { e.stopPropagation(); });
          sel.addEventListener("change", function () { params.node.setDataValue("value", sel.value); });
        }
        pw.appendChild(sel);
        return pw;
      }

      if (t === "boolean") {
        var w = document.createElement("div");
        w.className = "lc-form-bool";
        var cb = document.createElement("input");
        cb.type = "checkbox";
        cb.checked = !!v;
        cb.disabled = !opts.editable;
        cb.className = "lc-form-bool-cb";
        cb.setAttribute("aria-label", String(params.data._key || "value"));
        var lab = document.createElement("span");
        lab.textContent = v ? "True" : "False";
        lab.className = v ? "lc-form-bool-t" : "lc-form-bool-f";
        if (opts.editable) {
          cb.addEventListener("click", function(e){ e.stopPropagation(); });
          cb.addEventListener("change", function(){
            params.node.setDataValue("value", cb.checked);
          });
        }
        w.appendChild(cb);
        w.appendChild(lab);
        return w;
      }

      /* a state reads as a chip, as in the grid */
      if (opts.chips && opts.chips.indexOf(params.data._key) >= 0) {
        var ch = document.createElement("span");
        ch.className = "lc-dg-chip";
        var lk = window.lcStateLook && opts.model ? window.lcStateLook(opts.model, v) : null;
        ch.textContent = lk ? lk.label : (v == null ? "" : String(v));
        if (lk && lk.style) ch.setAttribute("style", lk.style);
        return ch;
      }

      /* a LONG TEXT (Attr(str, lines=6)): typed, its lines kept; read only,
         it is markdown — the ad (Michel, 2026-12-02) */
      if (opts.longs && opts.longs[params.data._key] && typeof v === "string" && v.trim()) {
        var ro = !opts.editable || (opts.locked || []).indexOf(params.data._key) >= 0;
        var lt = document.createElement("div");
        lt.className = ro ? "lc-form-md" : "lc-form-long";
        if (!ro) { lt.textContent = v; return lt; }
        lt.textContent = v;
        var paintMd = function () { if (window.marked) lt.innerHTML = lcSafeHtml(window.marked.parse(v)); };
        if (window.marked) paintMd(); else if (window.lcLoadMarked) window.lcLoadMarked(function () { paintMd(); if (params.api && params.api.resetRowHeights) params.api.resetRowHeights(); });
        return lt;
      }

      if (t === "null" || v === null || v === undefined) {
        var ns = document.createElement("span");
        ns.textContent = "—";
        ns.className = "lc-form-null";
        return ns;
      }

      if (t === "array") {
        var aBox = document.createElement("div");
        aBox.className = "lc-form-cellbox";
        var pc = document.createElement("div");
        pc.className = "lc-form-pills";
        if (!v.length) {
          var empty = document.createElement("span");
          empty.className = "lc-form-null";
          empty.textContent = "(empty)";
          pc.appendChild(empty);
        } else {
          v.forEach(function(item){
            var pill = document.createElement("span");
            pill.className = "lc-form-pill";
            var label;
            if (item === null || item === undefined) label = "—";
            else if (typeof item === "object") label = stringifyObject(item);
            else label = String(item);
            pill.textContent = label;
            pc.appendChild(pill);
          });
        }
        aBox.appendChild(pc);
        return aBox;
      }

      if (t === "object") {
        var oBox = document.createElement("div");
        oBox.className = "lc-form-cellbox";
        var sb = document.createElement("span");
        sb.className = "lc-form-selectbox";
        var txt = document.createElement("span");
        txt.className = "lc-form-selectbox-label";
        txt.textContent = stringifyObject(v);
        var arrow = document.createElement("span");
        arrow.className = "lc-form-selectbox-arrow";
        arrow.textContent = "▾";
        arrow.setAttribute("aria-hidden", "true");   /* decoration: the label names the field */
        sb.appendChild(txt);
        sb.appendChild(arrow);
        sb.title = (function(){ try { return JSON.stringify(v, null, 2); } catch (e) { return String(v); }})();
        oBox.appendChild(sb);
        return oBox;
      }

      if (t === "number") {
        var nSpan = document.createElement("span");
        nSpan.textContent = String(v);
        nSpan.className = "lc-form-num";
        return nSpan;
      }

      /* a dressed enum, read-only: its chip, as a state's (2026-12-06) */
      var dz2 = opts.dresses && opts.dresses[params.data._key];
      if (dz2 && window.lcEnumLook && v != null && v !== "") {
        var ec = document.createElement("span");
        ec.className = "lc-dg-chip";
        var lk2 = window.lcEnumLook(dz2, v);
        ec.textContent = lk2.label;
        if (lk2.style) ec.setAttribute("style", lk2.style);
        return ec;
      }
      /* a web address opens only when asked: an ↗ Open beside it (Michel,
         2026-12-02, the CRM: "an explicit button in the detailed form so I can
         click to navigate but only when I want") */
      if (typeof v === "string" && /^https?:\/\/\S+$/.test(v.trim())) {
        var uw = document.createElement("span");
        uw.className = "lc-form-url";
        var ut = document.createElement("span");
        ut.textContent = v;
        var ub = document.createElement("a");
        ub.className = "lc-form-open";
        ub.href = v.trim(); ub.target = "_blank"; ub.rel = "noopener";
        ub.textContent = "↗ Open";
        ub.setAttribute("aria-label", "open " + v.trim() + " in a new tab");
        ub.addEventListener("click", function (e) { e.stopPropagation(); });
        ub.addEventListener("dblclick", function (e) { e.stopPropagation(); });
        uw.appendChild(ut); uw.appendChild(ub);
        return uw;
      }
      return String(v);
    };
    /* ☷ BESIDE A REFERENCE: the referenced object's card, under this card (Michel,
       2026-12-07: "go ref card … for all referenced columns, regardless if it's the
       current master or not") — dataset.md's lcRefCard; the row shown NOW decides */
    return function (params) {
      var out = inner(params), k = params.data._key, v = params.value;
      if (!opts.refOpen || !(k in opts.refOpen) || !window.lcRefCard || v == null || v === "") return out;
      var box = document.createElement("span");
      box.className = "lc-form-refbox";
      if (out && out.nodeType) box.appendChild(out);
      else { var s = document.createElement("span"); s.className = "lc-form-refname"; s.textContent = out == null ? "" : String(out); box.appendChild(s); }
      var b = document.createElement("button");
      b.type = "button"; b.className = "lc-form-refopen"; b.textContent = "☷";
      b.title = "its card, under this one";
      b.setAttribute("aria-label", "open the card of " + v);
      b.addEventListener("mousedown", function (e) { e.stopPropagation(); });
      b.addEventListener("dblclick", function (e) { e.stopPropagation(); });
      b.addEventListener("click", function (e) {
        e.stopPropagation();
        var body = b.closest(".lc-form-body"), o = ((body && body._lcCur) || {}).opts || opts, r = o.refOpen && o.refOpen[k];
        if (r && r.id) window.lcRefCard(b.closest(".lc-form"), { chan: r.chan, cls: r.cls, col: k, refCls: r.refCls, id: r.id });
      });
      box.appendChild(b);
      return box;
    };
  }

  window._lcFormBusy = function (bar, on) {
    bar.classList.toggle("lc-form-busy", !!on);
    bar.querySelectorAll("button.lc-form-verb").forEach(function (b) { b.disabled = !!on; });
    var sp = bar.querySelector(".lc-ins-spin");
    if (on && !sp) { sp = document.createElement("span"); sp.className = "lc-ins-spin"; sp.setAttribute("role", "status"); sp.setAttribute("aria-label", "running"); bar.appendChild(sp); }
    if (!on && sp) sp.remove();
  };

  // Fence-embedded per-field config: a field whose value is a config object —
  // {value, min, max, step} for a slider, or {value, options: [...]} for a
  // pick-list — declares its own widget, so no sliders=/options= attribute is
  // needed and the field + its range live together once. Pull the scalar into
  // obj[k] and fold the config into the slider/option maps. Runs before
  // store-over-seed so the config survives a persisted scalar. The attributes
  // stay a fallback and win for fields not declared in the fence.
  var _CFG_KEYS = { value: 1, min: 1, max: 1, step: 1, options: 1 };
  function extractFieldConfig(obj, opts) {
    opts.sliders = opts.sliders || {};
    opts.options = opts.options || {};
    Object.keys(obj).forEach(function (k) {
      var v = obj[k];
      if (!v || typeof v !== "object" || Array.isArray(v)) return;
      var ks = Object.keys(v);
      if (!ks.length || !ks.every(function (kk) { return _CFG_KEYS[kk]; })) return;  // a real object, leave it
      if (Array.isArray(v.options)) opts.options[k] = v.options.map(String);
      if (("min" in v) || ("max" in v) || ("step" in v)) {
        opts.sliders[k] = {
          min:  v.min  != null ? parseFloat(v.min)  : 0,
          max:  v.max  != null ? parseFloat(v.max)  : 100,
          step: v.step != null ? parseFloat(v.step) : 1
        };
      }
      obj[k] = ("value" in v) ? v.value
             : opts.sliders[k] ? opts.sliders[k].min
             : opts.options[k] ? opts.options[k][0]
             : "";
    });
  }

  /* the object's verbs under its card: a transition is live when the
     object's state is in its pre, grey (and says what it needs) otherwise */
  function renderVerbs(bodyEl, model, row, cls, objName, off) {
    var old = bodyEl.parentNode.querySelector(".lc-form-verbs");
    if (old) old.parentNode.removeChild(old);
    var cur = String(row[model.state] == null ? "" : row[model.state]);
    var bar = document.createElement("div");
    bar.className = "lc-form-verbs";
    var items = [];
    (window.lcTransOrder ? window.lcTransOrder(model) : Object.keys(model.transitions)).forEach(function (n) {
      var t = model.transitions[n], ok = !t.pre.length || t.pre.indexOf(cur) >= 0;
      var sl = function (x) { return window.lcStateLook ? window.lcStateLook(model, x).label : x; };
      /* A GUARD GREYS TOO (Michel, 2026-12-02, "go guards"): the class says
         who may press, guard="taken_by == me()" — a verb whose guard fails
         for this reader is grey, and says its rule */
      var g = off && off[n];
      items.push({ n: n, ok: ok && !g, hint: !ok ? "needs " + t.pre.map(sl).join(" / ") : g ? "needs [" + (window.lcGuardSaid ? window.lcGuardSaid(cls, g) : g) + "]" : "→ " + sl(t.post || cur) });
    });
    model.verbs.forEach(function (n) { items.push({ n: n, ok: true, hint: "" }); });
    items.forEach(function (it) {
      var b = document.createElement("button");
      b.type = "button";
      b.className = "lc-form-verb" + (it.ok ? "" : " lc-form-verb-off");
      if (!it.ok) b.setAttribute("aria-disabled", "true");   /* said, not hidden: a tap explains what the stage needs */
      var dd = window.lcDocOf ? window.lcDocOf(cls, it.n) : null;   /* its docstring's icon and words */
      b.textContent = (dd && dd.icon ? dd.icon + " " : "") + prettifyKey(it.n);
      b.title = (dd && dd.text) || it.hint;
      b.addEventListener("click", function () {
        if (!it.ok) { if (window.lcGridSay) window.lcGridSay(cls, "⛔ " + it.n + " " + it.hint); return; }
        /* a class's own delete, as a verb on its card: asked first, as 🗑 is */
        if (it.n === "delete" && !window.confirm("Delete this " + cls + "?")) return;
        if (window.lcModelOp) window.lcModelOp(cls, { t: "verb", obj: String(objName), verb: it.n },
          "_lc_verb(" + JSON.stringify(cls) + "," + JSON.stringify(objName) + "," + JSON.stringify(it.n) + ")");
      });
      bar.appendChild(b);
    });
    /* A CARD FOLLOWS Object.busy (Michel, 2026-12-06: "Sync email is not grayed during
       execution … for inspectors there is a kinda hourglass and the button stays gray until
       completion. You should follow that example"): its buttons grey, a small wheel turns */
    bar.setAttribute("data-obj", String(objName));
    if (window._lcBusy && window._lcBusy[String(objName)]) window._lcFormBusy(bar, true);
    bodyEl.parentNode.appendChild(bar);
    bodyEl.parentNode.setAttribute("data-lc-say", cls);   /* a verb's refusal or error is said here too */
  }

  /* what the card's grid was built for: the same fields under the same
     rules reuse it, only the values change */
  /* THE GRID'S EMPTY HOLDERS (Michel, 2026-11-08, the ♿ tool on a form: "Empty
     row holders inside a grid … 5 elements"): the library keeps five
     containers for pinned and full-width rows, each a rowgroup with no row,
     and the engine files every one as a doubt. Empty, they are presentation;
     the library builds them once, so one pass after the first paint holds. */
  function quietEmptyHolders(root) {
    var sel = ".ag-full-width-container, .ag-sticky-top-container, .ag-sticky-top-full-width-container, .ag-sticky-bottom-container, .ag-sticky-bottom-full-width-container, .ag-pinned-left-cols-container, .ag-pinned-right-cols-container";
    /* the library writes its roles again during its first paints: the pass
       runs now and over the next three seconds, then on every data change */
    function pass() {
      Array.prototype.forEach.call(root.querySelectorAll(sel), function (c) {
        if (!c.children.length) { if (c.getAttribute("role") !== "presentation") c.setAttribute("role", "presentation"); }
        else if (c.getAttribute("role") !== "rowgroup") c.setAttribute("role", "rowgroup");
      });
    }
    pass(); [150, 400, 800, 1500, 3000].forEach(function (ms) { setTimeout(pass, ms); });
  }

  function formSig(obj, opts) {
    var o = opts || {};
    return JSON.stringify([Object.keys(obj), !!o.editable, o.locked || [], o.chips || [],
      o.options ? Object.keys(o.options) : [], o.sliders ? Object.keys(o.sliders) : [], o.refs || {}, o.required || [], o.longs || {}]);
  }
  /* a required attribute wears ✱ on its label, and its blank value is marked
     (Michel, 2026-10-24: "go required") */
  /* hints="name: str; age: int" — the label is the variable's own name with
     its type as an icon, "🔤 name" (Michel, 2026-11-02, the outside-in UI:
     "🔤 temp as label"): code, so never prettified */
  var HINT_ICON = { int: "🔢", str: "🔤", float: "🧮", bool: "🔘", None: "∅", list: "📋", tuple: "📋", dict: "📒" };
  function hintIcon(h) {
    var b = String(h || "").replace(/\s*\|\s*None$/, "").split("[")[0].trim();
    return HINT_ICON[b] || (b ? "🏷️" : "");
  }
  function labelOf(k, opts) {
    if (opts && opts.hints && Object.prototype.hasOwnProperty.call(opts.hints, k)) {
      var ic = hintIcon(opts.hints[k]);
      return (ic ? ic + " " : "") + k;
    }
    return prettifyKey(k) + ((opts && opts.required || []).indexOf(k) >= 0 ? " ✱" : "");
  }
  function renderFormBody(bodyEl, obj, opts) {
    opts = opts || {};
    /* A NEW ROW, THE SAME CARD (Michel, 2026-10-16: "changing lines in the
       grid is too slow — it rebuilds the form?"): it did, a whole grid per
       click. The same fields under the same rules now keep the grid and only
       swap its values; the handlers read the current object. */
    if (bodyEl._lcGridApi && obj && typeof obj === "object" && !Array.isArray(obj) && !opts.persist
        && bodyEl._lcSig === formSig(obj, opts) && bodyEl.querySelector(".lc-form-grid")) {
      bodyEl._lcCur = { obj: obj, opts: opts };
      var api0 = bodyEl._lcGridApi, rows0 = Object.keys(obj).map(function (k) {
        return { _key: k, label: labelOf(k, opts), value: obj[k], _type: (opts.numbers && opts.numbers[k] && obj[k] == null) ? "number" : typeOfValue(obj[k]) };
      });
      if (api0.setGridOption) api0.setGridOption("rowData", rows0); else api0.setRowData(rows0);
      var w0 = bodyEl.closest(".lc-form");
      if (w0) { try { w0.setAttribute("data-lc-value", JSON.stringify(obj)); } catch (e) {} }
      return;
    }
    bodyEl._lcCur = { obj: obj, opts: opts };
    // Tear down any previous AG Grid instance attached here
    if (bodyEl._lcGridApi) {
      try { bodyEl._lcGridApi.destroy(); } catch (e) {}
      bodyEl._lcGridApi = null;
    }
    bodyEl.innerHTML = "";
    if (obj === null || obj === undefined) {
      bodyEl.innerHTML = '<div class="lc-form-empty">(no data)</div>';
      return;
    }
    if (typeof obj !== "object" || Array.isArray(obj)) {
      bodyEl.innerHTML = '<div class="lc-form-err">Expected a single object; got ' + escapeHtml(Array.isArray(obj) ? "array" : typeof obj) + '</div>';
      return;
    }
    extractFieldConfig(obj, opts);   // fence-declared slider/option config → maps (before store override)
    /* Store-over-seed: a persisted field the learner has set overrides its
       design-time default; unset fields keep the seed. */
    if (opts.persist && opts.formId && window.lcStore) {
      Object.keys(obj).forEach(function (k) {
        var sv = window.lcStore.get(opts.persist + "." + opts.formId + "." + k);
        if (sv !== undefined) obj[k] = sv;
      });
    }
    var keys = Object.keys(obj);
    if (keys.length === 0) {
      bodyEl.innerHTML = '<div class="lc-form-empty">(empty object)</div>';
      return;
    }

    var rows = keys.map(function(k){
      return { _key: k, label: labelOf(k, opts), value: obj[k], _type: (opts.numbers && opts.numbers[k] && obj[k] == null) ? "number" : typeOfValue(obj[k]) };
    });

    /* publish the live object on the wrapper so Python (Form.field) can read it */
    function _publishFormValue() {
      var w = bodyEl.closest(".lc-form");
      if (w) { try { w.setAttribute("data-lc-value", JSON.stringify(obj)); } catch (e) {} }
    }
    _publishFormValue();

    var gridDiv = document.createElement("div");
    gridDiv.className = "lc-form-grid ag-theme-alpine";
    bodyEl.appendChild(gridDiv);

    var cellRenderer = makeFormCellRenderer(opts);
    function labelWidth() {
      var longest = rows.reduce(function (m, r) { return Math.max(m, textWidth(r.label, gridDiv)); }, 0);
      var cap = Math.max(60, (gridDiv.clientWidth || 600) * 0.5);
      return Math.round(Math.min(cap, longest + 22));   /* the cell's own padding, both sides */
    }

    loadAgGrid().then(function(){
      var columnDefs = [
        {
          /* THE LABEL COLUMN FITS ITS LABELS (Michel, 2026-10-10: a form
             beside a datagrid showed labels only — a fixed 160px left the
             values 39). Sized to the longest label, never more than half of
             the form, and the learner drags the grip to move the line. */
          field: "label",
          colId: "label",
          headerName: "",
          editable: false,
          cellClass: "lc-form-label-cell",
          width: labelWidth(),
          suppressMovable: true,
          sortable: false,
          filter: false
        },
        {
          field: "value",
          headerName: "",
          flex: 1,
          sortable: false,
          filter: false,
          suppressMovable: true,
          // Only primitives (string/number/null) go through the text editor.
          // Booleans are handled by the renderer's interactive checkbox.
          // Arrays and objects are read-only in v1.
          editable: function(params){
            if (!opts.editable) return false;
            if (opts.locked && opts.locked.indexOf(params.data._key) >= 0) return false;
            if (opts.sliders && opts.sliders[params.data._key]) return false; // slider handles it
            if (opts.options && opts.options[params.data._key]) return false; // dropdown handles it
            var t = params.data._type;
            return t === "string" || t === "number" || t === "null";
          },
          /* a long text writes in a box of its lines; Enter is a new line */
          cellEditorSelector: function (params) {
            var o = (bodyEl._lcCur || {}).opts || {}, n = o.longs && o.longs[params.data._key];
            return n ? { component: "agLargeTextCellEditor", popup: true, params: { maxLength: 4000, rows: Math.max(3, n), cols: 60 } }
                     : { component: "agTextCellEditor" };
          },
          // Coerce string -> number for number cells (agTextCellEditor always returns string)
          valueParser: function(params) {
            var t = params.data._type;
            if (t === "number") {
              if (params.newValue === "" || params.newValue === null) return null;
              var n = Number(params.newValue);
              if (isNaN(n)) return params.oldValue;
              return n;
            }
            return params.newValue;
          },
          cellRenderer: cellRenderer,
          cellClassRules: { "lc-form-missing": function (p) {
            var o = (bodyEl._lcCur || {}).opts || {};
            return (o.required || []).indexOf(p.data._key) >= 0 && (p.value == null || String(p.value).trim() === "");
          } },
          /* a long value is a paragraph, not a peephole: wrap and let the
             row grow (Michel, 2026-08-21: "it should appear as a long
             text in the form: multiple lines") */
          wrapText: true,
          autoHeight: true
        }
      ];

      var gridOptions = {
        columnDefs: columnDefs,
        rowData: rows,
        domLayout: "autoHeight",
        headerHeight: 0,
        singleClickEdit: !!opts.editable,
        stopEditingWhenCellsLoseFocus: true,
        suppressMovableColumns: true,
        suppressCellFocus: !opts.editable,
        animateRows: false,
        defaultColDef: { sortable: false, filter: false, suppressHeaderMenuButton: true, resizable: true },

        onCellValueChanged: function(event) {
          var cur = bodyEl._lcCur || {}, obj = cur.obj || {}, opts = cur.opts || {};   /* the row shown NOW */
          var k = event.data._key;
          var nv = event.newValue;
          obj[k] = nv;
          // Re-derive type from the new value
          event.data._type = typeOfValue(nv);
          var wv = bodyEl.closest(".lc-form");
          if (wv) { try { wv.setAttribute("data-lc-value", JSON.stringify(obj)); } catch (e) {} }
          // persist the learner's edit to the browser Store (also fires the bus)
          if (opts.persist && opts.formId && window.lcStore) {
            window.lcStore.set(opts.persist + "." + opts.formId + "." + k, nv);
          }
          // A form is a live data source: announce the edit on the platform's
          // reactive bus so {= …} cells (and diagrams) recompute.
          try { document.dispatchEvent(new CustomEvent("lc-model-changed", { detail: { source: "form" } })); } catch (e) {}
          if (opts.onChange) opts.onChange(obj, k, nv);
        }
      };

      var api = bodyEl._lcGridApi = window.agGrid.createGrid(gridDiv, gridOptions);
      bodyEl._lcSig = formSig(obj, opts);
      quietEmptyHolders(gridDiv); api.addEventListener("rowDataUpdated", function () { quietEmptyHolders(gridDiv); });
      wireLabelGrip(gridDiv, api, bodyEl);
    }).catch(function(e){
      bodyEl.innerHTML = '<div class="lc-form-err">' + escapeHtml("Could not load AG Grid: " + (e.message || String(e))) + '</div>';
    });
  }

  var FORM_ID = 0;
  function upgradeForm(el) {
    if (el.dataset.lcUpgraded) return;
    el.dataset.lcUpgraded = "1";
    var codeNode = el.querySelector("code");
    var raw = codeNode ? codeNode.textContent : "";
    var format = (el.getAttribute("format") || (window.lcFenceFormat && window.lcFenceFormat(el)) || "yaml").toLowerCase();
    /* THE LINK NAMES THE CARD (Michel, 2026-10-11: "the form's title is Lucky.
       Why not 'The dog' as in the link?") — [The dog](#) titles the form the
       way [The dogs](#) titles the grid; the row's name only when nothing does */
    var link = !codeNode && el.querySelector ? el.querySelector("a") : null;
    var title = el.getAttribute("title") || (link ? (link.textContent || "").trim() : "");
    var bound = el.getAttribute("master") || el.getAttribute("bound") || "";
    var editable = el.getAttribute("editable") === "true";
    var editableSaid = el.getAttribute("editable");   /* a class-bound card edits unless told "false" */
    /* compute="photo = '…' + str(pic)" — the grid's formula engine on ONE
       row (datagrid.md, lcComputeRows), run on a COPY: the card derives,
       the row it follows is never written (Michel, 2026-10-06: the photo
       belongs on the card, not on the table). */
    var compute = el.getAttribute("compute") || "";
    function derive(obj) {
      if (!compute || !obj || typeof obj !== "object" || Array.isArray(obj) || !window.lcComputeRows)
        return Promise.resolve(obj);
      return window.lcComputeRows([Object.assign({}, obj)], compute)
        .then(function (rows) { return rows[0]; }, function () { return obj; });
    }
    var id = el.id || ("_frm" + (++FORM_ID));
    /* persist="true" -> keyed by this page's slug; persist="scope" -> a stable
       top segment (e.g. build_ai). Learner edits save to the Store under
       <scope>.<id>.<field>; seeds hydrate only where the Store is unset. */
    var persist = el.getAttribute("persist") || "";
    var persistScope = persist === "true"
      ? ((location.pathname.replace(/\/+$/, "").split("/").pop() || "index").replace(/\.html$/, ""))
      : persist;
    /* sliders="x,y" renders those numeric fields as range gauges (min/max/step) */
    var _smin = parseFloat(el.getAttribute("min")); if (isNaN(_smin)) _smin = 0;
    var _smax = parseFloat(el.getAttribute("max")); if (isNaN(_smax)) _smax = 100;
    var _sstep = parseFloat(el.getAttribute("step")); if (isNaN(_sstep)) _sstep = 1;
    // sliders="x,y" (shared min/max/step) or per-field "lat:43.05:43.09:0.005,lon:…"
    var slidersMap = {};
    (el.getAttribute("sliders") || "").split(",").forEach(function (f) {
      var p = f.trim().split(":"); var name = p[0].trim(); if (!name) return;
      slidersMap[name] = {
        min:  p.length > 1 ? parseFloat(p[1]) : _smin,
        max:  p.length > 2 ? parseFloat(p[2]) : _smax,
        step: p.length > 3 ? parseFloat(p[3]) : _sstep
      };
    });
    var hintsMap = null;
    (el.getAttribute("hints") || "").split(";").forEach(function (part) {
      var c = part.indexOf(":");
      if (c < 0) return;
      var f = part.slice(0, c).trim();
      if (f) { hintsMap = hintsMap || {}; hintsMap[f] = part.slice(c + 1).trim(); }
    });
    /* options="field=a|b|c; field2=x|y" renders those fields as pick-list dropdowns */
    var optionsMap = {};
    (el.getAttribute("options") || "").split(";").forEach(function (part) {
      var eq = part.indexOf("=");
      if (eq < 0) return;
      var f = part.slice(0, eq).trim();
      var os = part.slice(eq + 1).split("|").map(function (s) { return s.trim(); }).filter(Boolean);
      if (f && os.length) optionsMap[f] = os;
    });

    /* source="file:path" loads one object from a repo file */
    var source = el.getAttribute("source") || "";
    var fileRef = source.indexOf("file:") === 0 ? source.slice(5).trim() : "";
    if (fileRef) {
      var fileFmt = window.lcInferFormat(fileRef, el.getAttribute("format"));
      var fileCdn = window.lcUseCdn();
      var srcs = window.lcFileSrc(fileRef);
      var fwrap = buildFormWrapper({ id: id, title: title || fileRef, format: "", mode: fileCdn ? "cdn" : "live" });
      if (window.lcCarryCellKnobs) window.lcCarryCellKnobs(el, fwrap);
      el.parentNode.replaceChild(fwrap, el);
      var fbody = fwrap.querySelector(".lc-form-body");
      fetch(fileCdn ? srcs.cdn : srcs.raw)
        .then(function (r) { if (!r.ok) throw new Error("HTTP " + r.status + " fetching " + fileRef); return r.text(); })
        .then(function (text) { return parseDatagridText(text, fileFmt); })
        .then(derive)
        .then(function (obj) { renderFormBody(fbody, obj, { editable: editable, persist: persistScope, formId: id, sliders: slidersMap, options: optionsMap, hints: hintsMap }); })
        .catch(function (e) { fbody.innerHTML = '<div class="lc-form-err">' + escapeHtml(e.message || String(e)) + '</div>'; });
      return;
    }

    /* A CARD FED BY A DATASET (Michel, 2026-11-30, from the bricks: "we can switch the type to form
       and keep the source"): source="dogs" — the card shows that dataset's current row: the one
       picked in a grid that shows it, else its first; it follows the picks and the data. Read-only
       unless editable="true" (an edit stays on the card: the rows belong to the dataset). */
    if (source && !fileRef && !bound) {
      var dsWrap = buildFormWrapper({ id: id, title: title || source, format: "" });
      dsWrap.setAttribute("data-bind", source);
    /* GATE 2 — the column settings this part declares, for the page's one check (cells.md) */
    (function () { var c = {}; ["fields", "locked", "compute"].forEach(function (k) { var v = el.getAttribute(k); if (v) c[k] = v; }); if (Object.keys(c).length) dsWrap.setAttribute("data-lc-cols", JSON.stringify(c)); })();

      if (window.lcCarryCellKnobs) window.lcCarryCellKnobs(el, dsWrap);
      el.parentNode.replaceChild(dsWrap, el);
      var dsBody = dsWrap.querySelector(".lc-form-body"), dsTurn = 0;
      var dsRow = function () {
        var arr = (window.lcDatasets || {})[source], md = window.lcMasterDetail, r = null;
        document.querySelectorAll(".lc-datagrid[data-bind='" + source + "'][data-lc-id]").forEach(function (g) {
          var x = md && md._last && md._last[g.getAttribute("data-lc-id")]; if (!r && x && typeof x === "object") r = x;
        });
        return r || (Array.isArray(arr) ? arr[0] : null);
      };
      var dsPaint = function () {
        if (!dsWrap.isConnected && dsTurn) return;
        var mine = ++dsTurn, r = dsRow();
        if (!r) { dsBody.innerHTML = '<div class="lc-form-empty">waiting for <code>#' + escapeHtml(source) + '</code></div>'; return; }
        var obj = {}; Object.keys(r).forEach(function (k) { if (k !== "obj" && k.charAt(0) !== "_") obj[k] = r[k]; });
        derive(obj).then(function (o) { if (mine === dsTurn) renderFormBody(dsBody, o, { editable: editable, formId: id, sliders: slidersMap, options: optionsMap, hints: hintsMap }); });
      };
      dsPaint._lcEl = dsWrap;
      var dsL = window.lcDatasetListeners = window.lcDatasetListeners || {};
      (dsL[source] = dsL[source] || []).push(dsPaint);
      document.addEventListener("lc-selection", function onSel() { if (!dsWrap.isConnected) { document.removeEventListener("lc-selection", onSel); return; } dsPaint(); });
      dsPaint();
      return;
    }

    var wrapper = buildFormWrapper({ id: id, title: title || "Form", format: bound ? "" : format });
    if (bound) wrapper.setAttribute("data-bound", bound);
    if (bound) { var el_ = el; (function (el) {
    /* GATE 2 — the column settings this part declares, for the page's one check (cells.md) */
    (function () { var c = {}; ["fields", "locked", "compute"].forEach(function (k) { var v = el.getAttribute(k); if (v) c[k] = v; }); if (Object.keys(c).length) wrapper.setAttribute("data-lc-cols", JSON.stringify(c)); })();
    })(el_); }
    if (window.lcCarryCellKnobs) window.lcCarryCellKnobs(el, wrapper);
    el.parentNode.replaceChild(wrapper, el);
    var body = wrapper.querySelector(".lc-form-body");

    if (bound) {
      body.innerHTML = '<div class="lc-form-empty">click a row in <code>#' + escapeHtml(bound) + '</code> to see details</div>';
      var turn = 0;   /* a derive still in flight never paints over a later click */
      window.lcMasterDetail.subscribe(bound, function(row){
        var mine = ++turn;
        var objName = row && row.obj != null ? String(row.obj) : "";
        if (!row) {
          renderFormBody(body, null);
          setFormTitle(wrapper, title || "Form");
          return;
        }
        /* the master is a grid on a CLASS (a class is a dataset): the row is
           an object — its verbs come as buttons under the card, live or grey
           by its state, and an edit goes through the object, not the row */
        var gridEl = document.querySelector(".lc-datagrid[data-lc-id='" + bound + "']");
        /* no grid behind the channel: a referenced object's card names its class (source=) */
        var cls = gridEl ? gridEl.getAttribute("data-bind") : (el.getAttribute("source") || "");
        var model = cls && row.obj != null ? (window.lcModels || {})[cls] : null;
        /* a subclass's object shows its own fields' rules and verbs */
        if (model && row._kind && (window.lcModels || {})[row._kind]) { cls = row._kind; model = window.lcModels[cls]; }
        var locked = [], chips = [], picks = {}, refs = {}, refNames = {}, required = [], longs = {}, dresses = {}, refOpen = {};
        /* locked="as_a, so_that": fields shown, never typed in — a card on a
           plain list keeps its givens read-only (Michel, 2026-10-31) */
        (el.getAttribute("locked") || "").split(",").forEach(function (k) { k = k.trim(); if (k) locked.push(k); });
        if (model) {
          /* the object's card: the state LAST, as a chip, beside its verbs;
             locked and state fields read-only; enum fields pick lists; the
             rest editable through the object unless editable="false" */
          /* THE CLASS IS THE CARD'S SHAPE (Michel, 2026-11-15, Module 09: "any
             feature should have the fields in THIS order … If it's OO, it
             should follow"). The row's own keys came in the file's order, an
             attribute the row did not hold yet was not shown, so its enum
             never became a pick list. Now: the class's attributes, in the
             order the class declares them (each field's ord), each one shown —
             empty until typed; then the list's own columns, in the file's
             order (model.order: MicroPython's dicts keep none). The GRID keeps
             the file's order (Michel, 2026-10-17); columns= orders it. */
          var copy = {}, shown0 = function (k) { return k !== "obj" && k.charAt(0) !== "_" && k !== model.state && !(model.fields[k] && model.fields[k].hidden); };
          var all = model.order || Object.keys(model.fields);
          var declared = all.filter(function (k) { return model.fields[k] && model.fields[k].ord != null; })
            .sort(function (a, b) { return model.fields[a].ord - model.fields[b].ord; });
          declared.concat(all.filter(function (k) { return declared.indexOf(k) < 0; })).forEach(function (k) {
            var f = model.fields[k];
            if (!f || !shown0(k)) return;
            copy[k] = k in row ? row[k] : (f.d != null ? f.d : (f.t === "int" || f.t === "float" ? null : ""));
          });
          Object.keys(row).forEach(function (k) { if (!(k in copy) && shown0(k)) copy[k] = row[k]; });
          if (model.state && model.state in row) copy[model.state] = row[model.state];
          var notMine = window.lcNotMine && window.lcNotMine(model, row), saved = row.id != null && row.id !== "";
          var offV = row._off || {};   /* the verbs whose guard fails for this reader */
          row = copy;
          var rawRow = Object.assign({}, row);   /* the links as ids, before the names replace them (📏 rules read ids) */
          Object.keys(model.fields).forEach(function (k) {
            var f = model.fields[k];
            /* another's row: every field read-only, the verbs stay (lcNotMine) */
            if (f.ro || f.state || notMine || (f.col === "_owner" && saved)) locked.push(k);
            if (f.req) required.push(k);
            if (f.lines) longs[k] = f.lines;   /* Attr(str, lines=6): a long text, markdown */
            /* a read-only datetime shows as the grid does: Oct 18 13:15 */
            if (f.t === "datetime" && f.ro && k in row && window.lcTimeShort) row[k] = window.lcTimeShort(row[k]);
            /* nothing picked yet reads blank, as in the grid — not the type's
               zero, a value the list does not hold (Michel, 2026-11-17: the
               effort showed "0" before Bill's estimate was picked) */
            if (f.dress && Object.keys(f.dress).length && !f.state) dresses[k] = f;   /* a dressed enum (2026-12-06) */
            if (f.enum && !f.ro && !f.state) {
              picks[k] = [""].concat(f.enum.map(String));
              if (k in row && f.enum.map(String).indexOf(String(row[k])) < 0) row[k] = "";
            }
            /* a reference picks among its class's objects, by their names */
            if (f.ref) {
              /* a reference to a PAGE PART (Attr(Feature)): the page's own parts
                 of that kind, by their titles, kept by their ids (Michel,
                 2026-11-16: the backlog's feature picks a proof) */
              var rr = f.part ? window.lcPartRefs(f.ref) : (window.lcDatasets || {})[f.ref] || [];
              /* 📏 only the choices that keep the class's rules, and the one held now */
              if (!f.part && window.lcRuleOk) { var rrow = rawRow; rr = rr.filter(function (r) { return String(r.obj) === String(rrow[k]) || window.lcRuleOk(model, rrow, k, String(r.obj)); }); }
              var lab = f.part ? "title" : (window.lcRefLabel ? window.lcRefLabel(f.ref) : "obj");
              var nm = function (r) { return String(r[lab] != null && r[lab] !== "" ? r[lab] : r.obj); };
              refs[k] = {};
              rr.forEach(function (r) { refs[k][nm(r)] = String(r.obj); });
              var cur = rr.filter(function (r) { return String(r.obj) === String(row[k]); })[0];
              /* a part on another page keeps its id, shown as it is */
              if (k in row) row[k] = cur ? nm(cur) : (f.part ? String(row[k] == null ? "" : row[k]) : "");
              if (!f.ro) { picks[k] = [""].concat(Object.keys(refs[k])); refNames[k] = Object.keys(refs[k]); }
              if (!f.part) refOpen[k] = { chan: bound, cls: cls, refCls: f.ref, id: cur ? String(cur.obj) : "" };
            }
          });
          if (model.state) chips.push(model.state);
        }
        /* fields="headline, as_a, …, business_value: int": the card's fields
           in this order, first; a listed field the row does not hold yet
           shows empty, ready to type — an ": int" (or float) one takes a
           number (Michel, 2026-11-04: "the headline should be the first
           field. And the value is missing!"). The rest follow. */
        var numbers = {}, shaped = row;
        var fieldSpec = (el.getAttribute("fields") || "").split(",").map(function (f) { return f.trim(); }).filter(Boolean);
        /* a CLASS's card with fields="what, description": those, in that
           order, nothing else — the ad shows what it sells (Michel,
           2026-12-02: "a tab to preview the ad … another form behind") */
        if (fieldSpec.length && model) {
          shaped = {};
          fieldSpec.forEach(function (f) { var k = f.split(":")[0].trim(); if (k in row) shaped[k] = row[k]; });
        } else if (fieldSpec.length && !model) {
          shaped = {};
          fieldSpec.forEach(function (f) {
            var p = f.split(":"), k = p[0].trim(), t = (p[1] || "").trim().toLowerCase();
            if (/^(int|float|number)$/.test(t)) numbers[k] = 1;
            shaped[k] = k in row ? row[k] : (numbers[k] ? null : "");
          });
          Object.keys(row).forEach(function (k) { if (!(k in shaped)) shaped[k] = row[k]; });
        }
        /* no compute= → paint NOW, in the click's own tick: a check that
           clicks a row and reads the card at once found the previous row
           behind a promise (the Dataset page's card, red since 2026-10-08) */
        var paint = function (shown) {
          if (mine !== turn) return;
          renderFormBody(body, shown, {
            editable: model ? editableSaid !== "false" : editable,
            /* options= picks on a card that follows a grid's row too, not only
               on a card with its own fence (Michel, 2026-11-15, Module 09: "a
               picklist to link with the first feature" — the backlog is a plain
               list the learner's 💾 saves); a class's enum wins for its field */
            locked: locked, chips: chips, options: model ? Object.assign({}, optionsMap, picks) : optionsMap, dresses: dresses, required: required, numbers: numbers,
            refs: model ? refNames : undefined, model: model || undefined, longs: longs, refOpen: model ? refOpen : undefined,
            /* an edit lands on the master's own row (the shown object may be
               the derived copy), then the grid repaints */
            onChange: function(o, k, v){
              if (model && refs[k]) v = refs[k][v] || "";   /* a dog's name → the dog */
              if (model) { if (window.lcModelOp) window.lcModelOp(cls, { t: "set", obj: String(objName), col: k, val: v },
                "_lc_set(" + JSON.stringify(cls) + "," + JSON.stringify(String(objName)) + "," + JSON.stringify(k) + "," + JSON.stringify(v) + ")"); return; }
              if (shown !== row && k) row[k] = v;
              window.lcMasterDetail.refreshGrid(bound);
              /* THE LIST FOLLOWS THE FORM (Michel, 2026-11-17, Module 09: "if I
                 type batman for the taken by in the form, the grid line is not
                 updated"). A list on a dataset is the dataset's light table, not
                 an AG grid: refreshGrid had nothing to repaint. The row is the
                 dataset's own; say the dataset moved, as a grid's edit does, and
                 every view on it repaints. */
              if (cls && window.lcSetDataset && (window.lcDatasets || {})[cls]) window.lcSetDataset(cls, window.lcDatasets[cls]);
            }
          });
          setFormTitle(wrapper, title || inferFormTitle(shown) || "Form");
          if (model) renderVerbs(body, model, shown, cls, objName, typeof offV === "object" ? offV : {});
        };
        if (compute) derive(shaped).then(paint); else paint(shaped);
      });
      return;
    }

    if (!raw || !raw.trim()) {
      body.innerHTML = '<div class="lc-form-empty">(no data)</div>';
      return;
    }
    var dataPromise;
    try { dataPromise = parseDatagridText(raw, format); }
    catch (e) { dataPromise = Promise.reject(new Error(format.toUpperCase() + " parse error: " + e.message)); }
    dataPromise.then(derive).then(function(obj){
      renderFormBody(body, obj, { editable: editable, persist: persistScope, formId: id, sliders: slidersMap, options: optionsMap, hints: hintsMap });
      if (!title) setFormTitle(wrapper, inferFormTitle(obj) || "Form");
    }).catch(function(e){
      body.innerHTML = '<div class="lc-form-err">' + escapeHtml(e.message || String(e)) + '</div>';
    });
  }

  function upgradeFormFile(el) {
    if (el.dataset.lcUpgraded) return;
    el.dataset.lcUpgraded = "1";
    var raw = el.getAttribute("data-raw") || "";
    var cdn = el.getAttribute("data-cdn") || raw;
    var canonical = el.getAttribute("data-canonical") || "";
    var format = (el.getAttribute("data-format") || "yaml").toLowerCase();
    var title = el.getAttribute("data-title") || "";
    var editable = el.getAttribute("data-editable") === "true";
    var useCdn = (canonical && location.hostname === canonical) || location.search.indexOf("cdn=1") >= 0;
    var url = useCdn ? cdn : raw;
    var id = el.id || ("_frm" + (++FORM_ID));
    var wrapper = buildFormWrapper({ id: id, title: title || "Form", mode: useCdn ? "cdn" : "live" });
    if (window.lcCarryCellKnobs) window.lcCarryCellKnobs(el, wrapper);
    el.parentNode.replaceChild(wrapper, el);
    var body = wrapper.querySelector(".lc-form-body");
    body.innerHTML = '<div class="lc-form-empty">loading…</div>';
    fetch(url)
      .then(function(r){ if (!r.ok) throw new Error("HTTP " + r.status + " fetching " + url); return r.text(); })
      .then(function(text){ return parseDatagridText(text, format); })
      .then(function(obj){
        renderFormBody(body, obj, { editable: editable });
        if (!title) setFormTitle(wrapper, inferFormTitle(obj) || "Form");
      })
      .catch(function(e){
        body.innerHTML = '<div class="lc-form-err">' + escapeHtml("Form error: " + (e.message || String(e))) + '</div>';
      });
  }

  // Programmatic edit: set one field of a rendered form BY THE SAME PATH a
  // human edit takes (grid setDataValue → onCellValueChanged → model +
  // data-lc-value + lc-model-changed bus + persist). Used by .demo's ▶ Replay
  // to genuinely re-perform a recorded session. Returns true if applied.
  window.lcFormSet = function (formId, key, value) {
    var w = document.querySelector('.lc-form[data-lc-id="' + String(formId).replace(/"/g, '\\"') + '"]');
    var body = w && w.querySelector(".lc-form-body");
    var api = body && body._lcGridApi;
    if (!api) return false;
    var done = false;
    try {
      api.forEachNode(function (node) {
        if (!done && node.data && node.data._key === key) { node.setDataValue("value", value); done = true; }
      });
    } catch (e) { return false; }
    /* AG GRID DELIVERS onCellValueChanged A TICK LATER, so a caller that acts
       and then looks saw the old value and a gate that had not moved. That is
       what stopped a .feature from having a real When: the step set a field,
       the next step read the page, and nothing had changed yet (Michel,
       2026-08-06 — "the when step should change something the then would
       test"). Publish the same edit synchronously here. The grid's own handler
       repeats it with an identical object a moment later, which is harmless,
       and cells listen to lc-model-changed synchronously, so a gate has moved
       by the time this returns. */
    if (done) {
      try {
        var cur = JSON.parse(w.getAttribute("data-lc-value") || "{}");
        cur[key] = value;
        w.setAttribute("data-lc-value", JSON.stringify(cur));
        document.dispatchEvent(new CustomEvent("lc-model-changed",
                                               { detail: { source: "form" } }));
      } catch (e) {}
    }
    return done;
  };

  // Called from Python runners: show.form(obj)
  window.lcRenderFormFromJson = function(viewEl, objJson, title) {
    var obj;
    try { obj = JSON.parse(objJson); }
    catch (e) {
      var err = document.createElement("div");
      err.className = "lc-form-err";
      err.textContent = "show.form: invalid JSON — " + e.message;
      err.style.gridColumn = "1 / -1";
      viewEl.appendChild(err);
      return;
    }
    var wrapper = buildFormWrapper({
      id: "rt" + (++FORM_ID),
      title: title || inferFormTitle(obj) || "Form"
    });
    wrapper.style.gridColumn = "1 / -1";
    viewEl.appendChild(wrapper);
    renderFormBody(wrapper.querySelector(".lc-form-body"), obj);
  };

  /* ── boot ────────────────────────────────────────────── */
  /* code_chrome.md (loaded first, via topbar) provides the scan registry
     and the shared helpers aliased above. */

  if (window.lcRegisterUpgrader) {
    /* a link paragraph too — [The dog](#) + {: .form master="dog_grid" }: a
       card that follows a table has no words of its own, so it needs no
       fence (Michel, 2026-10-03: "keep simple things simple — the chart
       needs none, why would the form"). Same spelling as a chart or a grid. */
    window.lcRegisterUpgrader(".highlighter-rouge.form, pre.form, p.form", upgradeForm);
    window.lcRegisterUpgrader("div.lc-form-src", upgradeFormFile);
  }

})();
</script>
