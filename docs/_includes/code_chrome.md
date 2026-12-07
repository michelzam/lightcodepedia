<script>
(function(){
  if (window._lcCoreReady) return;
  window._lcCoreReady = true;
  var _lcSiteRepo = {{ site.github.repository_nwo | default: "" | jsonify }};

  /* ── Base path (project Pages) ──────────────────────────────────────
     pedia lives at a domain root; the lab and every fork live under
     /<repo>/ on github.io, where root-absolute URLs in content
     ("/assets/lab.jpg", "/_dog") silently 404. lcBase is "" at a root
     and "/<repo>" under a project path; lcHref() resolves one path;
     lcRebase() heals media and links in a subtree. */
  var _lcRepoName = {{ site.github.repository_name | default: "" | jsonify }};
  /* private repo? unpublished (_-prefixed) nodes 404 on raw for anonymous
     visitors here, so components skip fetching them and invite a PAT instead. */
  window.lcRepoPrivate = {{ site.github.private | default: false | jsonify }};
  var _lcSeg = "/" + _lcRepoName + "/";
  window.lcBase = (_lcRepoName &&
    (location.pathname === _lcSeg.slice(0, -1) || location.pathname.indexOf(_lcSeg) === 0))
    ? _lcSeg.slice(0, -1) : "";
  window.lcHref = function (p) {
    return (window.lcBase && p && p.charAt(0) === "/" && p.indexOf("//") !== 0 &&
            p.indexOf(window.lcBase + "/") !== 0) ? window.lcBase + p : p;
  };
  window.lcRebase = function (root) {
    if (!window.lcBase) return;
    (root || document).querySelectorAll(
      'img[src^="/"], video[src^="/"], audio[src^="/"], source[src^="/"]'
    ).forEach(function (el) {
      var v = el.getAttribute("src"), w = window.lcHref(v);
      if (w !== v) el.setAttribute("src", w);
    });
    (root || document).querySelectorAll('a[href^="/"]').forEach(function (el) {
      var v = el.getAttribute("href"), w = window.lcHref(v);
      if (w !== v) el.setAttribute("href", w);
    });
  };
  document.addEventListener("DOMContentLoaded", function () { window.lcRebase(document); });

  // Instance registry — destroy heavy components before live-preview re-render.
  var _lcReg = [];
  function _lcRegister(el, fn) { _lcReg.push({ el: el, fn: fn }); }
  window.lcRegisterCleanup = _lcRegister;
  window.lcDestroyInstancesIn = function(root) {
    _lcReg = _lcReg.filter(function(r) {
      if (r.el === root || root.contains(r.el)) { try { r.fn(); } catch(e) {} return false; }
      return true;
    });
  };

  // Master/detail pub-sub keyed by datagrid id.
  // Order-independent: grids publish on selection; forms subscribe on upgrade.
  window.lcMasterDetail = window.lcMasterDetail || {
    _subs: {},
    _last: {},
    _apis: {},
    subscribe: function(gridId, cb) {
      if (!gridId) return;
      (this._subs[gridId] = this._subs[gridId] || []).push(cb);
      if (gridId in this._last) {
        try { cb(this._last[gridId]); } catch (e) {}
      }
    },
    publish: function(gridId, row) {
      if (!gridId) return;
      this._last[gridId] = row;
      (this._subs[gridId] || []).forEach(function(cb){ try { cb(row); } catch (e) {} });
      /* a pick is news for every {= grid.row.x } on the page (Michel,
         2026-10-18: "Now over …" kept the first shelter's name) */
      try { document.dispatchEvent(new CustomEvent("lc-selection", { detail: gridId })); } catch (e) {}
    },
    registerGrid: function(gridId, api) {
      if (!gridId) return;
      this._apis[gridId] = api;
    },
    refreshGrid: function(gridId) {
      var api = this._apis[gridId];
      if (api) api.refreshCells({ force: true });
    }
  };

  // Parse a Python source string and extract simple doctests:
  //   >>> expr
  //   expected_repr
  // Only single-line expected output, only inside triple-quoted docstrings.
  function loadJsYaml() {
    if (window.jsyaml) return Promise.resolve();
    return new Promise(function(resolve){
      var s = document.createElement("script");
      s.src = "https://cdn.jsdelivr.net/npm/js-yaml@4/dist/js-yaml.min.js";
      s.onload = function(){ resolve(); };
      s.onerror = function(){ resolve(); };
      document.head.appendChild(s);
    });
  }

  var _prismLoading = null;
  function loadPrism() {
    if (window.Prism && window.Prism.languages && window.Prism.languages.python) return Promise.resolve();
    if (_prismLoading) return _prismLoading;
    function injectScript(src) {
      return new Promise(function(resolve){
        var s = document.createElement("script");
        s.src = src;
        s.onload = function(){ resolve(); };
        s.onerror = function(){ resolve(); };
        document.head.appendChild(s);
      });
    }
    _prismLoading = injectScript("https://cdn.jsdelivr.net/npm/prismjs@1/components/prism-core.min.js")
      .then(function(){ return injectScript("https://cdn.jsdelivr.net/npm/prismjs@1/components/prism-python.min.js"); });
    return _prismLoading;
  }
  window.lcLoadPrism = loadPrism;
  window.lcLoadJsYaml = loadJsYaml;

  var _agGridLoading = null;
  function loadAgGrid() {
    if (window.agGrid && window.agGrid.createGrid) return Promise.resolve();
    if (_agGridLoading) return _agGridLoading;
    var addCss = function(href) {
      var l = document.createElement("link");
      l.rel = "stylesheet";
      l.href = href;
      document.head.appendChild(l);
    };
    addCss("https://cdn.jsdelivr.net/npm/ag-grid-community@31/styles/ag-grid.css");
    addCss("https://cdn.jsdelivr.net/npm/ag-grid-community@31/styles/ag-theme-alpine.css");
    _agGridLoading = new Promise(function(resolve, reject){
      var s = document.createElement("script");
      s.src = "https://cdn.jsdelivr.net/npm/ag-grid-community@31/dist/ag-grid-community.min.js";
      s.onload = function(){
        if (window.agGrid && window.agGrid.createGrid) resolve();
        else reject(new Error("AG Grid loaded but global missing"));
      };
      s.onerror = function(){ reject(new Error("Failed to load AG Grid from CDN")); };
      document.head.appendChild(s);
    });
    return _agGridLoading;
  }
  window.lcLoadAgGrid = function(cb) { loadAgGrid().then(cb).catch(function(){}); };
  window.lcAgGridReady = loadAgGrid;

  function parseCsv(text) {
    var lines = [], cur = [], field = "", inQuote = false, i = 0;
    while (i < text.length) {
      var c = text.charAt(i);
      if (inQuote) {
        if (c === '"') {
          if (text.charAt(i + 1) === '"') { field += '"'; i += 2; continue; }
          inQuote = false; i++; continue;
        }
        field += c; i++; continue;
      }
      if (c === '"') { inQuote = true; i++; continue; }
      if (c === ",") { cur.push(field); field = ""; i++; continue; }
      if (c === "\n" || c === "\r") {
        cur.push(field); field = "";
        if (!(cur.length === 1 && cur[0] === "")) lines.push(cur);
        cur = [];
        if (c === "\r" && text.charAt(i + 1) === "\n") i++;
        i++; continue;
      }
      field += c; i++;
    }
    if (field !== "" || cur.length > 0) { cur.push(field); lines.push(cur); }
    if (lines.length < 1) return [];
    var headers = lines[0];
    var rows = [];
    for (var r = 1; r < lines.length; r++) {
      var row = {};
      for (var h = 0; h < headers.length; h++) {
        var v = lines[r][h];
        if (v === undefined) v = "";
        if (v !== "" && !isNaN(Number(v)) && /^-?\d+(\.\d+)?$/.test(v)) v = Number(v);
        row[headers[h]] = v;
      }
      rows.push(row);
    }
    return rows;
  }

  function escapeHtml(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }

  function prettifyKey(k) {
    return String(k).replace(/_/g, " ").replace(/\b\w/g, function(c){ return c.toUpperCase(); });
  }
  /* ── a cell knob must survive its component's upgrade ───────────────────
     cells.md promises that "any knob can be a cell" and that `visible` is
     just another cell. But almost every component REBUILDS its element and
     copies only the knobs it knows about, so an authored
     `{: .form visible="= ask.dog" }` lost its gate on the way to the DOM and
     the block showed unconditionally. Found while proving module 02's
     reservation flow before writing it (2026-08-06): a plain paragraph gated
     correctly, the form beside it never did.
     Call this with the authored element and its replacement, right before the
     swap. Cheap, and it keeps the promise the docs already make. */
  window.lcCarryCellKnobs = function (from, to) {
    if (!from || !to || !from.getAttribute) return to;
    var v = from.getAttribute("visible");
    if (v != null && !to.hasAttribute("visible")) to.setAttribute("visible", v);
    return to;
  };

  window.lcEscapeHtml = escapeHtml;

  /* ONE RULE FOR WHAT LEAVES THE LAB: a dunder never travels. The publish
     gate rsyncs with --exclude '__*'; the material board and the publish
     dialog count pending files with this, so the number they show is the
     number the gate would actually move. It used to be three rules in two
     places, and they drifted: a synced course reported "3 pending" forever
     (Michel, 2026-08-11). */
  window.lcTravels = function (rel) { return !/(^|\/)__/.test(String(rel || "")); };
  window.lcPrettifyKey = prettifyKey;

  function parseDatagridText(raw, format) {
    if (format === "json") return Promise.resolve(JSON.parse(raw));
    if (format === "csv") return Promise.resolve(parseCsv(raw));
    return loadJsYaml().then(function(){
      if (!window.jsyaml) throw new Error("js-yaml failed to load");
      return window.jsyaml.load(raw);
    });
  }
  window.lcParseDataText = parseDatagridText;

  function safe(fn) {
    return function(el) { try { fn(el); } catch(e) { if (window.console) console.warn("[lc]", e.message || e); } };
  }

  // ── scan registry ──────────────────────────────────────────────────────
  // One registry for every upgrader: a component (here or in its own
  // include) registers selector + upgrade function once, and both the
  // page-level scan and the subtree re-scans walk the same list. Includes
  // that parse after the initial scan are upgraded at registration time.
  var _upgraders = [];
  var _scanned = false;

  function lcRegisterUpgrader(selector, fn) {
    var entry = [selector, safe(fn)];
    _upgraders.push(entry);
    if (_scanned) document.querySelectorAll(selector).forEach(entry[1]);
  }

  function _runUpgraders(root) {
    _upgraders.forEach(function (u) {
      root.querySelectorAll(u[0]).forEach(u[1]);
    });
  }

  // Stash each id'd source block's markup BEFORE it is upgraded, so a later
  // inline editor (X-ray edit) can read its knobs/content and re-render it.
  var _srcSnap = {};
  /* fresh=true re-takes a snapshot that already exists: a region rendered
     more than once (a bench slot repainted from a saved version) must not
     keep offering the FIRST render's knobs — the editor would then hand the
     learner back the value they just changed. */
  function _snapshotSources(root, fresh) {
    root.querySelectorAll("[id]").forEach(function (el) {
      if (!el.id || el.dataset.lcUpgraded) return;
      if (_srcSnap[el.id] === undefined || fresh) _srcSnap[el.id] = el.outerHTML;
    });
  }
  /* A NEW PAGE MUST NOT INHERIT THE OLD PAGE'S SOURCES. The runner names
     id-less fences run_1, run_2 … with a counter that restarts at 1 for every
     render, and this registry is keyed by that string and never expired. So
     after reading one page and opening another, run_1 already existed and the
     second page's first fence kept the FIRST page's markup: Michel opened the
     ⚙️ on a .blocks and got an .accordion from a different file
     (2026-08-06). Positional ids are only unique within one render, so the
     registry has to be scoped to one render too. */
  window.lcForgetSources = function () { _srcSnap = {}; };
  window.lcSourceOf = function (id) { return _srcSnap[id]; };
  window.lcSnapshotSources = _snapshotSources;   // runner: snapshot RT fences pre-upgrade
  window.lcSetSourceOf = function (id, html) { _srcSnap[id] = html; };   // xray: refresh after a kept edit

  /* ── kramdown footnotes for the client pipeline ─────────────────────
     marked has no footnote syntax, so [^x] refs and [^x]: defs stay raw in
     any client render (runner, previews). Transform the markdown to the same
     DOM kramdown emits (<sup id="fnref:x"><a class="footnote">, div.footnotes)
     so the page CSS and tips keep working. Fenced code is shielded — a doc
     SHOWING footnote syntax must not have its examples eaten. Call with
     marked loaded (note bodies render through marked.parseInline). */
  window.lcClientFootnotes = function (md) {
    if (md.indexOf("[^") < 0) return md;
    var fences = [];
    md = md.replace(/(`{3,})[^\n]*\n[\s\S]*?\1|`[^`\n]+`/g, function (m) {
      fences.push(m); return " LCFN" + (fences.length - 1) + " ";
    });
    var defs = {}, order = [];
    md = md.replace(/^\[\^([^\]\s]+)\]:[ \t]?(.*(?:\n[ \t]+.*)*)/gm, function (_, id, body) {
      defs[id] = body.replace(/\n[ \t]+/g, " ").trim(); return "";
    });
    function replaceRefs(text) {
      return text.replace(/\[\^([^\]\s]+)\]/g, function (m, id) {
        /* refs transform even WITHOUT a local def: the definition may live at
           page level (defs collected at the end of the file) while the ref
           sits inside a block fence — lcFootnotesSettle merges every chunk's
           notes into one page list and numbers globally, in reading order */
        if (order.indexOf(id) < 0) order.push(id);
        var n = order.indexOf(id) + 1;
        return '<sup data-lcfn="' + id + '"><a href="#fn:' + id + '" class="footnote">' + (id in defs ? n : "?") + "</a></sup>";
      });
    }
    md = replaceRefs(md);
    /* emit EVERY definition — referenced locally or not: an end-of-file
       def's readers usually live in other chunks (blocks); settle wires up */
    var ids = order.filter(function (id) { return id in defs; });
    Object.keys(defs).forEach(function (id) { if (ids.indexOf(id) < 0) ids.push(id); });
    if (ids.length) {
      var inline = (window.marked && window.marked.parseInline)
        ? function (s) { try { return window.marked.parseInline(s); } catch (e) { return s; } }
        : function (s) { return s; };
      /* a def body may itself reference a footnote (kramdown allows it) —
         replace inside bodies too; order grows as nested defs are pulled in */
      var items = [];
      for (var i = 0; i < ids.length; i++) {
        var id = ids[i];
        items.push('<li id="fn:' + id + '" data-lcfn-def="' + id + '"><p>' + inline(replaceRefs(defs[id])) +
                   ' <a href="#fnref:' + id + '" class="reversefootnote">&#8617;</a></p></li>');
      }
      md += '\n\n<div class="footnotes" data-lcfn-src="1"><ol>' + items.join("") + "</ol></div>\n";
    }
    return md.replace(/ LCFN(\d+) /g, function (_, i) { return fences[+i]; });
  };

  /* ── page-level footnote settlement ──
     Chunks (the page render, each block fence, each embedded fragment) emit
     their notes independently; this pass merges them into ONE list — the
     LAST emitted list on the page, which is exactly where end-of-file defs
     land — numbers references globally in reading order, deduplicates slugs
     (first definition wins), and marks unresolved refs "?". No title is
     injected: the author brings a heading if they want one. Idempotent;
     re-run after every scan so async chunks settle as they arrive. */
  function _lcSettleFootnotes() {
    var scope = document.querySelector("main.markdown-body") || document.querySelector(".markdown-body") || document.body;
    if (!scope) return;
    var srcs = Array.prototype.slice.call(scope.querySelectorAll("div.footnotes[data-lcfn-src]"));
    if (!srcs.length) return;
    var master = srcs[srcs.length - 1];
    var masterOl = master.querySelector("ol");
    if (!masterOl) return;
    var defLi = {};
    srcs.forEach(function (div) {
      Array.prototype.slice.call(div.querySelectorAll("li[data-lcfn-def]")).forEach(function (li) {
        var id = li.getAttribute("data-lcfn-def");
        if (defLi[id]) { if (li !== defLi[id] && li.parentNode) li.parentNode.removeChild(li); }
        else defLi[id] = li;
      });
      if (div !== master && !div.querySelector("li") && div.parentNode) div.parentNode.removeChild(div);
    });
    var refs = Array.prototype.slice.call(scope.querySelectorAll("sup[data-lcfn]"));
    var order = [], firstSup = {};
    refs.forEach(function (sup) {
      var id = sup.getAttribute("data-lcfn");
      var a = sup.querySelector("a");
      if (!defLi[id]) {
        if (a && a.textContent !== "?") a.textContent = "?";
        if (sup.id) sup.removeAttribute("id");
        return;
      }
      if (order.indexOf(id) < 0) { order.push(id); firstSup[id] = sup; }
      var n = String(order.indexOf(id) + 1);
      if (a && a.textContent !== n) a.textContent = n;
      /* the backref targets the FIRST reference only — ids stay unique */
      var wantId = firstSup[id] === sup ? "fnref:" + id : "";
      if ((sup.id || "") !== wantId) { if (wantId) sup.id = wantId; else sup.removeAttribute("id"); }
    });
    order.forEach(function (id) {
      var li = defLi[id];
      if (li.style.display) li.style.display = "";
      masterOl.appendChild(li);                    /* in-order append = global sort */
    });
    Object.keys(defLi).forEach(function (id) {
      if (order.indexOf(id) >= 0) return;
      var li = defLi[id];                          /* defined, never referenced (yet) */
      if (li.style.display !== "none") li.style.display = "none";
      if (li.parentNode !== masterOl) masterOl.appendChild(li);
    });
  }
  var _fnTick = false;
  window.lcFootnotesSettle = function () {
    if (_fnTick) return; _fnTick = true;
    requestAnimationFrame(function () { _fnTick = false; try { _lcSettleFootnotes(); } catch (e) {} });
  };

  /* Includes render inside <main class="markdown-body">. Reel mode turns
     that element into an iOS touch-scroller, and position:fixed descendants
     of such a scroller scroll WITH the content on Safari (the "bottom bar
     rides up" bug). Floating chrome therefore must live directly on <body> —
     re-home it once, before the first upgrade pass. */
  var _CHROME = ['.lc-slides-fab', '#lc-bl-popup', '.lc-reel-bar', '.lc-slides-nav',
                 '.lc-slides-share-overlay', '#ed-fab', '#ed-drawer', '#ed-sidebar'];
  function _rehomeChrome() {
    _CHROME.forEach(function (sel) {
      document.querySelectorAll(sel).forEach(function (el) {
        if (el.parentNode && el.parentNode !== document.body) document.body.appendChild(el);
      });
    });
  }

  /* layout= — WHERE A BLOCK STANDS AGAINST THE ONE ABOVE (Michel, 2026-10-09:
     "simplify the way we express layout without having to nest fences";
     2026-10-24: "beyond beside: behind … a new knob layout").
       layout="below"   the default, never written
       layout="beside"  the same row: consecutive ones fold, with the block
                        before them, into the SAME .lc-blocks row the fence
                        component makes — equal columns, one gap, stacks on
                        a phone
       layout="behind"  the same place, as tabs: the block above in front,
                        each behind one a tab after it
     before any upgrader runs, so each part is upgraded in place. Source order
     stays visual order. data-lc-beside / data-lc-behind mark what the pad's
     block map can see. beside="true", the first spelling, reads as beside.
     A pad's own layout= is about its source and preview, never folded here. */
  function _layoutOf(el) {
    if (el.classList.contains("mdpad") || el.classList.contains("lc-mdpad")) return "";
    var v = String(el.getAttribute("layout") || "").trim().toLowerCase();
    if (!v && el.hasAttribute("beside")) {
      var b = String(el.getAttribute("beside") || "").trim().toLowerCase();
      v = b === "false" || b === "0" || b === "off" ? "" : "beside";
    }
    return v === "beside" || v === "behind" ? v : "";
  }
  /* a dataset or a query has no face: "the block above" is the last one that
     shows (Michel, 2026-10-09). The faceless ones ride along, in source
     order, so a pad's block map stays exact. */
  function _faceless(n) {
    return n.classList.contains("lc-beside-grip") || n.classList.contains("dataset") || n.classList.contains("lc-dataset") ||
           (n.classList.contains("query") && n.getAttribute("editable") !== "true") || n.classList.contains("lc-query");
  }
  /* a tab's name: the part's link words ([the walks](#)), else its title,
     else its kind; the kind's icon joins it when the component model lands */
  var _LAYOUT_KINDS = ["datagrid", "form", "chart", "diagram", "query", "avatar", "feature", "event_flow", "crew", "mdpad", "agent", "map", "impact_map", "blocks"];
  function _tabName(el) {
    var a = el.querySelector && el.querySelector("a");
    var t = (el.tagName === "P" && a ? a.textContent : el.getAttribute("title") || "").trim();
    var kind = _LAYOUT_KINDS.filter(function (k) { return el.classList.contains(k); })[0] || "";
    return { text: t || kind.replace(/_/g, " ") || "part", kind: kind };
  }
  function _behindTabs(box) {
    var bar = box.querySelector(":scope > .lc-behind-bar");
    var panes = [].filter.call(box.children, function (n) { return n.classList.contains("lc-behind-pane"); });
    bar.innerHTML = "";
    panes.forEach(function (p, i) {
      var nm = p._lcTab || { text: "part", kind: "" }, b = document.createElement("button");
      b.type = "button"; b.className = "lc-behind-tab"; b.setAttribute("role", "tab");
      b.setAttribute("data-kind", nm.kind); b.textContent = nm.text;
      var on = p.classList.contains("lc-on");
      b.setAttribute("aria-selected", on ? "true" : "false");
      b.addEventListener("click", function () {
        panes.forEach(function (q, j) { q.classList.toggle("lc-on", j === i); });
        [].forEach.call(bar.children, function (x, j) { x.setAttribute("aria-selected", j === i ? "true" : "false"); });
        /* a part drawn behind measures itself again once in front (a chart, a grid) */
        try { window.dispatchEvent(new Event("resize")); } catch (e) {}
      });
      bar.appendChild(b);
    });
    if (window.lcComponentIcons) window.lcComponentIcons().then(function (ic) {
      [].forEach.call(bar.children, function (b) {
        var k = (b.getAttribute("data-kind") || "").replace(/_/g, "");
        if (ic[k] && b.textContent.indexOf(ic[k]) !== 0) b.textContent = ic[k] + " " + b.textContent;
      });
    });
  }
  /* the grid's ☷ behind and beside reuse these tabs and this grip (dataset.md, 2026-12-07) */
  window.lcBehindTabs = _behindTabs;
  window.lcBesideGrip = function (row, el, col) { _besideGrip(row, el, col); };
  function _floatWrap(el) {
    var box = document.createElement("div");
    box.className = "lc-float";
    box.setAttribute("data-lc-float", "1");
    var nm = _tabName(el);
    var bar = document.createElement("div");
    bar.className = "lc-float-bar";
    /* no title of its own: the part shows its own (Michel, 2026-11-15: "a
       double frame … with double title") — the bar is a grip and a button */
    var ttl = document.createElement("span");
    ttl.className = "lc-float-grip"; ttl.textContent = "⠿"; ttl.setAttribute("aria-hidden", "true");
    box.setAttribute("aria-label", nm.text);
    var go = document.createElement("button");
    go.type = "button"; go.className = "lc-float-go";
    bar.appendChild(ttl); bar.appendChild(go);
    var body = document.createElement("div");
    body.className = "lc-float-body";
    el.parentNode.insertBefore(box, el);
    box.appendChild(bar); box.appendChild(body); body.appendChild(el);
    var inPad = !!box.closest(".lc-mdpad, .lc-mdpad-out");
    var key = "lc_float:" + location.pathname + location.hash.split("&")[0] + "#" + (el.id || el.getAttribute("data-lc-id") || nm.text);
    var st = null; try { st = JSON.parse(localStorage.getItem(key) || "null"); } catch (e) {}
    function keep() {
      var r = box.getBoundingClientRect();
      var v = { floating: box.classList.contains("lc-floating"), x: Math.round(r.left), y: Math.round(r.top), w: Math.round(r.width), h: Math.round(r.height) };
      try { localStorage.setItem(key, JSON.stringify(v)); } catch (e) {}
    }
    function margin() {
      var main = document.querySelector("main.markdown-body");
      return main ? Math.max(0, window.innerWidth - main.getBoundingClientRect().right) : 0;
    }
    function set(floating) {
      box.classList.toggle("lc-floating", floating);
      go.textContent = floating ? "✕" : "↗";
      go.title = floating ? "Dock it back in the page (Esc)" : "Float it — drag by this bar, resize from the corner";
      go.setAttribute("aria-label", go.title);
      box.setAttribute("role", floating ? "dialog" : "group");
      if (floating) {
        box.setAttribute("aria-modal", "false");
        var w = st && st.w || Math.min(420, Math.max(300, margin() - 32));
        var h = st && st.h || Math.min(Math.round(window.innerHeight * 0.6), 520);
        var x = st && st.floating ? st.x : window.innerWidth - w - 16;
        var y = st && st.floating ? st.y : 84;
        box.style.width = w + "px"; box.style.height = h + "px";
        box.style.left = Math.max(0, Math.min(x, window.innerWidth - 120)) + "px";
        box.style.top = Math.max(0, Math.min(y, window.innerHeight - 40)) + "px";
      } else {
        box.removeAttribute("aria-modal");
        box.style.width = box.style.height = box.style.left = box.style.top = "";
      }
      try { window.dispatchEvent(new Event("resize")); } catch (e) {}   /* a chart, a grid measure again */
    }
    go.addEventListener("click", function () { set(!box.classList.contains("lc-floating")); keep(); });
    box.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && box.classList.contains("lc-floating")) { set(false); keep(); go.focus(); }
    });
    /* drag by the bar, kept inside the window */
    /* THE DRAG, SMOOTH (Michel, 2026-11-15: "strange flickering during
       dragging"): the press is cancelled, so the page's text is never
       selected under the pointer; the blur is off while it moves; one move
       per frame. */
    bar.addEventListener("pointerdown", function (e) {
      if (!box.classList.contains("lc-floating") || e.target === go) return;
      e.preventDefault();
      /* the cancelled press no longer moves focus: let go of ↗'s, or the
         panel would stay solid as if still used */
      if (document.activeElement && box.contains(document.activeElement)) document.activeElement.blur();
      var r = box.getBoundingClientRect(), dx = e.clientX - r.left, dy = e.clientY - r.top;
      var nx = r.left, ny = r.top, queued = false;
      try { bar.setPointerCapture(e.pointerId); } catch (x) {}
      document.documentElement.classList.add("lc-float-dragging");
      box.classList.add("lc-dragging");
      function paint() {
        queued = false;
        box.style.left = nx + "px";
        box.style.top = ny + "px";
      }
      function mv(ev) {
        nx = Math.max(0, Math.min(ev.clientX - dx, window.innerWidth - 120));
        ny = Math.max(0, Math.min(ev.clientY - dy, window.innerHeight - 40));
        if (!queued) { queued = true; requestAnimationFrame(paint); }
      }
      function up() {
        bar.removeEventListener("pointermove", mv); bar.removeEventListener("pointerup", up);
        bar.removeEventListener("pointercancel", up);
        document.documentElement.classList.remove("lc-float-dragging");
        box.classList.remove("lc-dragging");
        paint(); keep();
      }
      bar.addEventListener("pointermove", mv); bar.addEventListener("pointerup", up);
      bar.addEventListener("pointercancel", up);
    });
    if (window.ResizeObserver) {
      var t = null;
      new ResizeObserver(function () {
        if (!box.classList.contains("lc-floating")) return;
        clearTimeout(t); t = setTimeout(function () { keep(); try { window.dispatchEvent(new Event("resize")); } catch (e) {} }, 250);
      }).observe(box);
    }
    set(false);   /* docked until it knows where it stands */
    setTimeout(function () {   /* a pad's preview may be built off the page: ask once it is in */
      /* in a pad's preview it floats too (Michel, 2026-11-15: "only the static
         one is floatable, not the one I configured myself in the mdpad"), but
         always starts docked: the preview is redrawn as one types */
      inPad = !!box.closest(".lc-mdpad, .lc-mdpad-out");
      if (inPad) { box.classList.add("lc-float-inpad"); set(!!(st && st.floating)); return; }
      set(st ? !!st.floating : margin() >= 320 && window.innerWidth > 700);
    }, 0);
  }
  /* resize= on a beside part — THE HANDLE ON ITS LEFT (Michel, 2026-12-03:
     "for the components with layout=beside: a handle on the left side,
     True by default"). It stands in the gap between the part and the one
     before it; dragging it shares the row differently, a double-click
     gives equal columns back. For this visit only; on a phone the row
     stacks and the handle goes. resize="false" keeps the row fixed. */
  /* A GRIP, DRAGGED — the grid's grip, a beside part's handle (Michel, 2026-12-03,
     on his phone: "hard to catch with the finger, and it interferes with scrolling
     and selecting text inadvertently"). A mouse drags at once. A finger drags
     after a short press, like a column header: a swipe that starts on a grip
     still scrolls the page; the page's text is never selected while it drags.
     start() says the drag may begin (false: not now); move(d) gets the pixels
     moved along the axis since. */
  window.lcGripDrag = function (grip, wrap, axis, start, move) {
    function begin() { var ok = start() !== false; if (ok) { wrap.setAttribute("data-lc-resizing", "1"); document.documentElement.setAttribute("data-lc-resizing", "1"); } return ok; }
    function finish() { wrap.removeAttribute("data-lc-resizing"); document.documentElement.removeAttribute("data-lc-resizing"); }
    grip.addEventListener("pointerdown", function (e) {
      if (e.pointerType === "touch" || e.button) return;
      var p0 = axis === "y" ? e.clientY : e.clientX;
      if (!begin()) return;
      e.preventDefault();
      try { grip.setPointerCapture(e.pointerId); } catch (_) {}
      var kinds = ["pointerup", "pointercancel", "lostpointercapture"];
      function mv(ev) { if (ev.buttons === 0) { up(); return; } move((axis === "y" ? ev.clientY : ev.clientX) - p0); }
      function up() { finish(); grip.removeEventListener("pointermove", mv); kinds.forEach(function (k) { grip.removeEventListener(k, up); }); }
      grip.addEventListener("pointermove", mv);
      kinds.forEach(function (k) { grip.addEventListener(k, up); });
    });
    grip.addEventListener("touchstart", function (e) {
      if (e.touches.length !== 1) return;
      var t = e.touches[0], x0 = t.clientX, y0 = t.clientY, armed = false, on = false;
      var hold = setTimeout(function () { armed = true; on = begin(); }, 250);
      function mv(ev) {
        var u = ev.touches[0], dx = u.clientX - x0, dy = u.clientY - y0;
        if (!armed) { if (Math.abs(dx) + Math.abs(dy) > 8) end(); return; }   /* a swipe: the page scrolls */
        if (ev.cancelable) ev.preventDefault();
        if (on) move(axis === "y" ? dy : dx);
      }
      function end() {
        clearTimeout(hold); if (on) finish(); on = false;
        grip.removeEventListener("touchmove", mv); grip.removeEventListener("touchend", end); grip.removeEventListener("touchcancel", end);
      }
      grip.addEventListener("touchmove", mv, { passive: false });
      grip.addEventListener("touchend", end); grip.addEventListener("touchcancel", end);
    }, { passive: true });
  };
  function _besideGrip(row, el, col) {
    var g = document.createElement("div");
    g.className = "lc-beside-grip";
    g.setAttribute("aria-hidden", "true");
    g.title = "drag to share the row differently — double-click: equal again";
    g.style.gridColumn = String(col);
    row.insertBefore(g, el);
    var faces = function () { return [].filter.call(row.children, function (n) { return !_faceless(n); }); };
    var w, a0, b0, i = col - 1;
    window.lcGripDrag(g, row, "x", function () {
      w = faces().map(function (n) { return n.getBoundingClientRect().width; });
      a0 = w[i - 1]; b0 = w[i];
      return a0 != null && b0 != null;
    }, function (d) {
      var dx = Math.max(80 - a0, Math.min(b0 - 80, d));
      w[i - 1] = a0 + dx; w[i] = b0 - dx;
      row.style.gridTemplateColumns = w.map(function (v) { return "minmax(0, " + Math.round(v) + "fr)"; }).join(" ");
    });
    g.addEventListener("dblclick", function () { row.style.gridTemplateColumns = "repeat(" + faces().length + ", 1fr)"; });
  }
  function _foldBeside(root) {
    root.querySelectorAll("[beside], [layout]").forEach(function (el) {
      if (el.dataset.lcBeside) return;
      /* layout="wide" — THE PAGE'S FULL WIDTH (Michel, 2026-11-14: "use the
         whole width of the page, for instance for the mdpad"). The part is
         wrapped before any upgrader runs, so the wrap outlives the element
         the upgrader replaces; prose keeps its column. A pad's own layout=
         panes stay side by side. */
      if (String(el.getAttribute("layout") || "").trim().toLowerCase() === "wide") {
        el.dataset.lcBeside = "1";
        var wide = document.createElement("div");
        wide.className = "lc-wide";
        wide.setAttribute("data-lc-wide", "1");
        el.parentNode.insertBefore(wide, el);
        wide.appendChild(el);
        return;
      }
      /* layout="float" — A FLOATING, RESIZABLE PANEL (Michel, 2026-11-14:
         "a floating layout, maybe resizable … with some transparency").
         Margin-first: it starts floating only where the margin has room,
         else docked in place with ↗ in its bar — never over prose until
         moved. Dragged by its bar, resized from its corner, ✕ or Esc docks
         it; place, size and choice kept per page and device. Inside a pad's
         preview it stays docked: the preview is a small page. */
      if (String(el.getAttribute("layout") || "").trim().toLowerCase() === "float") {
        el.dataset.lcBeside = "1";
        _floatWrap(el);
        return;
      }
      /* layout="center" — CENTRED IN THE COLUMN (Michel, 2026-11-18: "put the
         two Doc buttons in a beside= row, then centre that row with a layout
         value" — the pitch deck centred them with style="margin-left:calc(…)").
         Wrapped before any upgrader, like wide; a beside row that starts with
         a centred part is a centred row of parts at their own width. */
      if (String(el.getAttribute("layout") || "").trim().toLowerCase() === "center") {
        el.dataset.lcBeside = "1";
        var mid = document.createElement("div");
        mid.className = "lc-center";
        mid.setAttribute("data-lc-center", "1");
        el.parentNode.insertBefore(mid, el);
        mid.appendChild(el);
        return;
      }
      var how = _layoutOf(el);
      if (!how) return;
      el.dataset.lcBeside = "1";
      var between = [], prev = el.previousElementSibling;
      while (prev && _faceless(prev)) { between.unshift(prev); prev = prev.previousElementSibling; }
      if (!prev) return;
      if (how === "beside") {
        var row;
        if (prev.classList.contains("lc-blocks") && prev.hasAttribute("data-lc-beside")) row = prev;
        else {
          row = document.createElement("div");
          row.className = "lc-blocks";
          row.setAttribute("data-lc-beside", "1");
          prev.parentNode.insertBefore(row, prev);
          row.appendChild(prev);
        }
        between.forEach(function (n) { row.appendChild(n); });
        row.appendChild(el);
        if (row.firstElementChild && row.firstElementChild.classList.contains("lc-center")) {
          row.classList.add("lc-blocks-center");   /* a centred row: each part its own width */
          return;
        }
        var faces = Array.prototype.filter.call(row.children, function (n) { return !_faceless(n); }).length;
        row.style.gridTemplateColumns = "repeat(" + faces + ", 1fr)";
        if (faces > 1 && !/^(false|0|off|no)$/i.test(el.getAttribute("resize") || "")) _besideGrip(row, el, faces);
        return;
      }
      /* behind: each face in a pane, all panes in one place, the first in front */
      var pane = function (n, front) {
        var p = document.createElement("div");
        p.className = "lc-behind-pane" + (front ? " lc-on" : "");
        p.setAttribute("role", "tabpanel");
        p._lcTab = _tabName(n);
        p.appendChild(n);
        return p;
      };
      var box;
      if (prev.classList.contains("lc-behind") && prev.hasAttribute("data-lc-behind")) box = prev;
      else {
        box = document.createElement("div");
        box.className = "lc-behind";
        box.setAttribute("data-lc-behind", "1");
        prev.parentNode.insertBefore(box, prev);
        box.appendChild(pane(prev, true));
        var bar = document.createElement("div");
        bar.className = "lc-behind-bar"; bar.setAttribute("role", "tablist");
        box.appendChild(bar);
      }
      var barEl = box.querySelector(":scope > .lc-behind-bar");
      between.forEach(function (n) { box.insertBefore(n, barEl); });
      box.insertBefore(pane(el, false), barEl);
      _behindTabs(box);
    });
  }

  /* A code block wider than the phone scrolls sideways; without a tab stop a
     keyboard never reaches it (axe "scrollable-region-focusable", serious,
     on every component page at 430px — 2026-11-08). The ones that overflow
     get tabindex=0, measured now, once more when the fonts have settled, and
     again on resize. */
  function _focusScrollers(root) {
    function mark() {
      (root || document).querySelectorAll("pre, .lc-datagrid").forEach(function (p) {
        if (p.hasAttribute("tabindex") || p.closest("[contenteditable], textarea")) return;
        if (p.scrollWidth > p.clientWidth + 1 || p.scrollHeight > p.clientHeight + 1) p.setAttribute("tabindex", "0");
      });
    }
    mark(); setTimeout(mark, 1200);
    if (!window._lcScrollersResize) {
      window._lcScrollersResize = true;
      var t = null; window.addEventListener("resize", function () { clearTimeout(t); t = setTimeout(function () { _focusScrollers(document); }, 300); });
    }
  }
  function scan() {
    _rehomeChrome();
    _applyIAL(document);
    _foldBeside(document);
    _focusScrollers(document);
    _snapshotSources(document);
    _runUpgraders(document);
    _scanned = true;
  }

  // Scoped version of scan() — runs the full upgrade pipeline on a subtree.
  // Used by the live editor preview so the page-level scan() is not needed.
  function scanElement(root) {
    _applyIAL(root);
    _foldBeside(root);
    _focusScrollers(root);
    /* Same order as scan(): snapshot BEFORE upgrading, or a component that
       arrives later — a bench slot's grid, an embedded fragment — has no
       source for the ⚙️ to open, and the editor falls back to showing its
       rendered text as a plain block (no knobs, nothing to wire). */
    _snapshotSources(root);
    _runUpgraders(root);
    if (window.lcUpgradeQuiz)  root.querySelectorAll("ul.quiz, ol.quiz").forEach(window.lcUpgradeQuiz);
    if (window.lcUpgradeAgent) root.querySelectorAll(".highlighter-rouge.agent, pre.agent").forEach(window.lcUpgradeAgent);
    // Component-injected media/links carry root-absolute paths ("/assets/…")
    // that 404 under a project base (/lightcodelab, forks). Page-level lcRebase
    // ran at DOMContentLoaded, before this subtree existed — heal it now, at the
    // one place every component's HTML lands. Idempotent; a no-op at a domain root.
    if (window.lcRebase) window.lcRebase(root);
    /* async chunks (blocks, embeds) bring footnote refs and defs at
       different moments — re-settle the page's single list after each */
    if (window.lcFootnotesSettle) window.lcFootnotesSettle();
  }

  // --- shared helpers for section-based widgets ---
  var _markedQ = null;
  function loadMarked(cb) {
    if (window.marked) { cb(); return; }
    if (_markedQ) { _markedQ.push(cb); return; }
    _markedQ = [cb];
    var s = document.createElement("script");
    s.src = "https://cdn.jsdelivr.net/npm/marked@9/marked.min.js";
    s.onload = function() { var q = _markedQ; _markedQ = null; q.forEach(function(f){ try { f(); } catch(e) { if (window.console) console.warn("[lc]", e); } }); };
    document.head.appendChild(s);
  }
  /* A ### INSIDE A NESTED FENCE IS CONTENT, NOT A SECTION (2026-08-13). An
     accordion holding a two-column .blocks fence saw the inner block's own
     headings and turned each into a section of ITS own — the outer body came
     out empty and two phantom panels appeared. Every section widget shares
     this splitter, so teaching it about fences fixes accordion, tabs,
     carousel and blocks at once. */
  function splitSections(raw) {
    var out = [], cur = [], fence = null;
    String(raw).split("\n").forEach(function (line) {
      var m = line.match(/^\s*(`{3,}|~{3,})/);
      if (m) {
        if (!fence) fence = m[1];                       /* a nested block opens */
        else if (m[1].charAt(0) === fence.charAt(0) &&
                 m[1].length >= fence.length) fence = null;   /* and closes */
      }
      if (!fence && /^### /.test(line) && cur.length) { out.push(cur.join("\n")); cur = []; }
      cur.push(line);
    });
    if (cur.length) out.push(cur.join("\n"));
    return out;
  }
  function parseSections(el) {
    var code = el.querySelector("code");
    var raw = code ? code.textContent : el.textContent;
    return splitSections(raw).map(function(s) {
      var lines = s.split("\n");
      var label = lines[0].replace(/^###\s*/, "").trim();
      var body = lines.slice(1).join("\n").trim();
      return { label: label, body: body };
    }).filter(function(s){ return s.label; });
  }
  // Inline kramdown span-IAL the live (marked) renderers can't do: turn
  // "<em>word</em>{: .red}" into "<em class=\"red\">word</em>" so colour classes
  // (and any inline class) work in mdpad / the editor / section widgets, matching
  // what kramdown emits server-side. Literal IAL inside `code spans` is untouched.
  function inlineIAL(html) {
    // [^<] for the carrier's content so the match can't span across other tags
    // (a lazy .*? would stretch from an earlier <em> to a later </em>{: .x})
    return taskListNames(String(html).replace(
      /<(em|strong|code|a)\b([^>]*)>([^<]*)<\/\1>\s*\{:\s*([^}]*?)\s*\}/g,
      function (m, tag, attrs, inner, ial) {
        var cls = (ial.match(/\.[-\w]+/g) || []).map(function (c) { return c.slice(1); });
        if (!cls.length) return m;
        if (/\bclass\s*=\s*"/.test(attrs)) {
          attrs = attrs.replace(/class\s*=\s*"([^"]*)"/, function (mm, ex) { return 'class="' + ex + " " + cls.join(" ") + '"'; });
        } else {
          attrs += ' class="' + cls.join(" ") + '"';
        }
        return "<" + tag + attrs + ">" + inner + "</" + tag + ">";
      }
    ));
  }
  // A GFM task list ("- [x] a form on the family") renders as a disabled box
  // with its text BESIDE it — no label, so a screen reader meets a nameless
  // checkbox and axe says "Form elements must have labels", critical (Michel,
  // 2026-11-08, the ♿ tool on Module 06 · 01). The box borrows the text that
  // follows it, tags stripped, as its accessible name. Explicit names are kept.
  function taskListNames(html) {
    return html.replace(
      /(<input\b(?=[^>]*type="checkbox")(?![^>]*aria-label)[^>]*>)([\s\S]*?)(?=<\/li>|<ul\b|<ol\b|<\/p>|$)/g,
      function (m, box, rest) {
        var name = rest.replace(/<[^>]*>/g, " ").replace(/\s+/g, " ").trim();
        if (!name) return m;
        return box.replace(/\s*\/?>$/, ' aria-label="' + name.replace(/"/g, "&quot;") + '">') + rest;
      }
    );
  }
  function markdownBody(s) {
    /* ensure IAL tags land on their own paragraph so _applyIAL can process them */
    var norm = s.replace(/([^\n])\n(\{:)/g, "$1\n\n$2");
    /* kramdown never sees inside a fence, so [^x] refs written in a .block /
       .blocks stayed raw AND their page-level definitions were dropped as
       "unreferenced". Run the same footnote pass the runner uses, so a block
       carries its own footnotes — refs and defs together, in the fence. */
    if (window.lcClientFootnotes) norm = window.lcClientFootnotes(norm);
    return window.marked ? inlineIAL(marked.parse(norm)) : "<pre>" + s + "</pre>";
  }
  window.lcLoadMarked = loadMarked;
  window.lcInlineIAL = inlineIAL;
  window.lcParseSections = parseSections;
  window.lcMarkdownBody = markdownBody;
  /* Every late render passes here — a fenced block opening, a bench slot
     repainting, an embedded runner. Heal its relative pictures too, or a
     markdown image inside a folded accordion never loads (2026-09-19). */
  window.lcScanElement = function (root) {
    scanElement(root);
    try { if (window.lcHealImages) window.lcHealImages(root); } catch (e) {}
  };
  window.lcApplyIAL   = _applyIAL;
  window.lcRegisterUpgrader = lcRegisterUpgrader;

  // ── exclusive page-mode manager ──────────────────────────────────────────
  // ONE way of experiencing the page at a time: read (default) · present ·
  // reel · xray · edit. Engines register {enter, exit, isActive}; every entry
  // point (pill, FABs, URLs) routes through set(), which exits the current
  // mode first — conflicting combinations (reel while editing…) become
  // structurally impossible. An exit may veto (e.g. unsaved edit confirm):
  // if the old mode is still active after exit(), the switch is aborted.
  var _lcModes = {};
  window.lcMode = {
    register: function (name, api) { _lcModes[name] = api || {}; },
    current: function () {
      for (var k in _lcModes) {
        try { if (_lcModes[k].isActive && _lcModes[k].isActive()) return k; } catch (e) {}
      }
      return "read";
    },
    set: function (name) {
      var cur = window.lcMode.current();
      if (name === cur) name = "read";              // re-selecting the active mode exits it
      if (cur !== "read" && _lcModes[cur]) {
        try { _lcModes[cur].exit(); } catch (e) {}
        try { if (_lcModes[cur].isActive && _lcModes[cur].isActive()) return false; } catch (e) {}
      }
      if (name !== "read" && _lcModes[name]) { try { _lcModes[name].enter(); } catch (e) {} }
      try { document.dispatchEvent(new CustomEvent("lc-mode-changed", { detail: { mode: window.lcMode.current() } })); } catch (e) {}
      return true;
    }
  };

  function _applyIAL(root) {
    root.querySelectorAll("p").forEach(function(p) {
      var t = (p.textContent || "").trim();
      var m = t.match(/^\{:\s*(.+?)\s*\}$/);
      if (!m) return;
      var prev = p.previousElementSibling;
      if (!prev) return;
      var body = m[1];
      var kv, kvRe = /([\w-]+)="([^"]*)"/g;
      while ((kv = kvRe.exec(body)) !== null) prev.setAttribute(kv[1], kv[2]);
      /* .class and #id shorthands are read from the declaration minus the
         key="value" pairs, so dots/hashes inside attribute values (href="#x",
         title="v1.2") cannot leak in as bogus classes or ids */
      var rest = body.replace(/([\w-]+)="([^"]*)"/g, " ");
      var c, classRe = /\.([\w-]+)/g;
      while ((c = classRe.exec(rest)) !== null) prev.classList.add(c[1]);
      var idM = rest.match(/#([\w-]+)/);
      if (idM) prev.id = idM[1];
      p.parentNode.removeChild(p);
    });
  }

  // The same link format that powers the site's own top bar (see menu.md):
  //   [🎓 Tutorial](/t) [🧩 Components](/c)
  //   {: .menu }
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", scan);
  } else {
    scan();
  }

})();
</script>
<script>
/* ── Node variables ────────────────────────────────────────────────────
   Generic per-node configuration: the connected repo's Actions VARIABLES
   (Settings → Secrets and variables → Variables), fetched once with the
   author key. They resolve only for who is connected to THEIR node —
   visitors get the gentle defaults. Cells read them via get_var(NAME,
   default); knobs via the "= get_var('NAME','default')" form. Values land
   in the store under node.* (reactive: cells recompute on arrival). */
(function () {
  if (window.lcNodeVars) return;
  var p = null;
  window.lcNodeVars = function () {
    if (p) return p;
    var pat = "", repo = "";
    try { pat = localStorage.getItem("lc_ed_pat") || ""; repo = localStorage.getItem("lc_ed_repo") || ""; } catch (e) {}
    if (!pat || !repo) { window._lcNodeVars = {}; return (p = Promise.resolve({})); }
    p = fetch("https://api.github.com/repos/" + repo + "/actions/variables?per_page=100",
        { headers: { Authorization: "Bearer " + pat, Accept: "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28" }, cache: "no-store" })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (d) {
        var m = {};
        ((d && d.variables) || []).forEach(function (v) { m[v.name] = v.value; });
        window._lcNodeVars = m;
        if (window.lcStore && window.lcStore.set) { try { window.lcStore.set("node", m); } catch (e) {} }
        return m;
      })
      .catch(function () { window._lcNodeVars = {}; return {}; });
    return p;
  };
  /* knob-cell: "= get_var('NAME', 'default')" → the resolved value.
     Anything else passes through untouched. */
  window.lcResolveKnob = function (val) {
    var m = /^=\s*get_var\(\s*['"]([^'"]+)['"]\s*(?:,\s*['"]([^'"]*)['"]\s*)?\)\s*$/.exec((val || "").trim());
    if (!m) return Promise.resolve(val);
    return window.lcNodeVars().then(function (vars) {
      if (vars && vars[m[1]] !== undefined && vars[m[1]] !== "") return vars[m[1]];
      return m[2] !== undefined ? m[2] : "";
    });
  };
})();
</script>
<script>
/* Private-tool IALs (HQ engines like the classroom): on builds that don't
   carry the engine, their trigger paragraphs HIDE instead of rendering dead
   links — pages stay byte-identical across nodes, no Liquid in content. */
(function () {
  function sweep() {
    document.querySelectorAll("p.classroom_console, p.classroom_actions").forEach(function (el) {
      if (!el.dataset.lcUpgraded) el.style.display = "none";
    });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", function () { setTimeout(sweep, 400); });
  else setTimeout(sweep, 400);
})();
</script>
<script>
/* Local time, outside-in: GitHub Actions stamps everything UTC (…Z). The
   viewer thinks in their own zone, so any exact UTC-timestamp text node is
   rendered local — datagrid cells, stat chips, auto-refreshed or not. The
   converted text no longer matches the pattern, so re-observation can't loop. */
(function () {
  var UTC = /\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(?::\d{2})?Z/g;   // may sit inside a longer string
  function fmt(iso) {
    var d = new Date(iso); if (isNaN(d)) return iso;
    try {
      return d.toLocaleString(undefined,
        { month: "short", day: "numeric", hour: "2-digit", minute: "2-digit", timeZoneName: "short" });
    } catch (e) { return d.toLocaleString(); }
  }
  window.lcLocalTime = function (v) {
    var s = String(v == null ? "" : v);
    return UTC.test(s) ? s.replace(UTC, fmt) : v;
  };
  function sweep(root) {
    var main = root || document.querySelector("main") || document.body;
    if (!main) return;
    var w = document.createTreeWalker(main, NodeFilter.SHOW_TEXT, null), n;
    var hits = [];
    while ((n = w.nextNode())) {
      UTC.lastIndex = 0;
      if (!UTC.test(n.nodeValue)) continue;
      var p = n.parentNode;
      if (p && p.closest && p.closest("pre, code, script, style, textarea, input, [contenteditable]")) continue;
      hits.push(n);
    }
    hits.forEach(function (t) { t.nodeValue = t.nodeValue.replace(UTC, fmt); });
  }
  window.lcLocalizeStamps = sweep;
  function boot() {
    sweep();
    var pending = false, main = document.querySelector("main") || document.body;
    if (!main || !window.MutationObserver) return;
    new MutationObserver(function () {
      if (pending) return; pending = true;
      setTimeout(function () { pending = false; sweep(); }, 60);
    }).observe(main, { childList: true, subtree: true, characterData: true });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot);
  else boot();
})();
</script>
