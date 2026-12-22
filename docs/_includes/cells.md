{%- comment -%}
Cells — reactive spreadsheet cells: a knob (or a run of prose) is a cell.

  {= expr }               an inline cell anywhere in prose — replaced by the
                          value of the Python *expression* `expr`, recomputed
                          whenever the page's data changes.

  {: visible="= expr" }   any block shows only while `bool(expr)` is true —
                          `visible` is just another cell.

A formula reads: every editable {: .form } and {: .mdpad } by id (and any field
name that is unique on the page, bare), every {: .feature } id as .status /
.passing, every {: .dataset } and {: .query } id as .count / .empty, and the
site-wide store.

There is no component to declare. Cells evaluate in the page's own Python
runtime — the same instance a hidden `{: .run silent="true" }` block seeds with
its model (constants, helper functions). Each editable {: .form } is a scope
keyed by its id, so a formula can say `inputs.price` (explicit) or just `price`
(bare sugar, when that field name is unique on the page) — flat when safe,
scoped when needed. Every form edit (and every silent model run) fires
`lc-model-changed`; the cells recompute.

Cells are eval'd, never exec'd: a statement can't be typed into one, and a
cyclic formula fails *safe* (a value like "⚠ maximum recursion…", never a
frozen page).

Auto-included by docs/_layouts/default.html.
{%- endcomment -%}

<style>
/* a computed value wears the colour, not the weight: bold is the author's (Michel, 2026-10-31) */
.lc-gate2 { margin: .4em 0 .2em; padding: .35em .7em; border-left: 3px solid #d97706; background: #fffbeb; color: #7c2d12; font-size: .85em; border-radius: 4px; }
.lc-cell { color: #0066cc; font-variant-numeric: tabular-nums; }
.lc-cell.lc-cell-err { color: #b91c1c; font-weight: 600; }
.lc-cell.lc-cell-md { display: block; color: inherit; }
.lc-cell.lc-cell-md > :first-child { margin-top: 0; } .lc-cell.lc-cell-md > :last-child { margin-bottom: 0; }
.lc-cell.lc-cell-md img { max-width: 100%; border-radius: 6px; }
/* hidden until a cell decides — the .lc-vis-show class (set by JS) wins */
[visible^="="] { display: none; border-left: 3px solid #cde8cd; background: #fffdf5; padding: 6px 12px; border-radius: 6px; margin: 8px 0; }
[visible^="="].lc-vis-show { display: block !important; }
/* A SHUT GATE IS STILL A BLOCK TO THE X-RAY. Hidden by its own formula, a
   card had no box to sweep, so the author who wrote the gate could not
   reach the gear to change it (Michel, 2026-09-24: "once a card is hidden,
   I cannot change it anymore in xray mode"). While the x-ray looks, a shut
   gate stands as a ghost — dimmed, dashed, named by its formula — and the
   gear finds it. The reader never sees this: the class is the x-ray's. */
body.lc-xray-deco [visible^="="]:not(.lc-vis-show) { display: block !important; opacity: 0.55; outline: 2px dashed #f59e0b; outline-offset: 2px; }
body.lc-xray-deco [visible^="="]:not(.lc-vis-show)::before { content: "🚪 shut — visible=\"" attr(visible) "\""; display: block; font-size: 0.75em; color: #92400e; margin-bottom: 4px; }
</style>

<script>
(function () {
  if (window._lcCellsReady) return;
  window._lcCellsReady = true;

  function run(m, code) { (m.runPython || m.exec || m.run).call(m, code); }
  /* kramdown "smart quotes" turn straight quotes in prose into curly ones, which
     Python can't parse — normalise them back so string literals in a cell work. */
  function deSmart(s) {
    return String(s).replace(/[‘’‛′]/g, "'").replace(/[“”″]/g, '"');
  }
  var cells = [], vis = [], wired = false;

  /* Walk text for {= expr } and replace each with a live <span>. Code fences,
     scripts and styles are left untouched. */
  function collect() {
    var root = document.querySelector("main") || document.body;
    var walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null);
    var hits = [], n;
    while ((n = walker.nextNode())) if (n.nodeValue.indexOf("{=") >= 0) hits.push(n);
    hits.forEach(function (t) {
      if (t.parentNode && t.parentNode.closest &&
          t.parentNode.closest("pre, code, script, style, .lc-mdpad-src")) return;   /* a pad's source mirror is code too: the formula stays written there (Michel, 2026-10-31) */
      var s = t.nodeValue, re = /\{=\s*([\s\S]*?)\s*\}/g, m, last = 0,
          frag = document.createDocumentFragment(), any = false;
      while ((m = re.exec(s))) {
        any = true;
        if (m.index > last) frag.appendChild(document.createTextNode(s.slice(last, m.index)));
        var sp = document.createElement("span");
        sp.className = "lc-cell";
        sp.setAttribute("data-expr", m[1]);
        sp.textContent = "…";
        frag.appendChild(sp); cells.push(sp); last = re.lastIndex;
      }
      if (!any) return;
      if (last < s.length) frag.appendChild(document.createTextNode(s.slice(last)));
      t.parentNode.replaceChild(frag, t);
    });
    /* A REPLACED BLOCK IS GONE. The x-ray's Keep re-renders a component
       from its edited source — a fresh element, the old one detached. The
       old row kept answering for a node nobody sees, and the new one was
       never asked (Module 02's gate, Michel 2026-09-24: "once meet.when has
       again a value, card 3 should be visible again"). Drop the detached. */
    vis = vis.filter(function (v) { return document.documentElement.contains(v.el); });
    document.querySelectorAll("[visible]").forEach(function (el) {
      if (el._lcVisWired) return;   // rescan is idempotent — no duplicate rows
      var v = (el.getAttribute("visible") || "").trim();
      if (v.charAt(0) === "=") { el._lcVisWired = true; vis.push({ el: el, expr: v.slice(1) }); }
    });
    return cells.length + vis.length;
  }

  /* Every editable form publishes its object as JSON on its wrapper. Each form
     is a scope keyed by its id — `inputs.price` — and any field that lives in
     exactly one form is also exposed bare — `price` — as unambiguous sugar.
     A field name shared by two forms is dropped from the bare set, so the
     scoped form (`inputs.price` vs `shipping.price`) is the only way to reach
     it: flat when safe, scoped when needed. */
  function readInputs() {
    var scopes = {}, counts = {}, vals = {};
    /* A DOCUMENT IS STATE TOO. The problem-space cards publish their object on
       the same data-lc-value contract forms use, so `{= persona.goal }` and
       `{= pitch.benefit }` read a saved document exactly as a formula reads a
       typed field — which is how a later page shows a learner their own words
       back (Michel, 2026-08-10). */
    /* …and a crew's totals: {= desk.cost } (Michel, 2026-10-24) */
    document.querySelectorAll(".lc-form[data-lc-value], .lc-mdpad[data-lc-value], "
                            + ".lc-persona[data-lc-value], .lc-pitch[data-lc-value], .lc-imap[data-lc-value], .lc-retro[data-lc-value], .lc-bmc[data-lc-value], .lc-crew[data-lc-value], "
                            + ".lc-agent[data-lc-value]").forEach(function (f) {   /* …and an agent's last answer: {= eve.last } (Michel, 2026-10-31) */
      var id = f.getAttribute("data-lc-id") || "";
      var o;
      try { o = JSON.parse(f.getAttribute("data-lc-value")); } catch (e) { return; }
      if (!o || typeof o !== "object") return;
      if (id) scopes[id] = o;
      for (var k in o) if (Object.prototype.hasOwnProperty.call(o, k)) {
        counts[k] = (counts[k] || 0) + 1;
        vals[k] = o[k];
      }
    });
    /* features are state too: a card with an id publishes its status, so a
       block can gate itself with visible="= audit.passing" and open the
       moment the run turns green. Forms win a (never-legal) id collision. */
    document.querySelectorAll(".lc-feature[data-lc-id]").forEach(function (f) {
      var id = f.getAttribute("data-lc-id");
      if (!id || scopes[id]) return;
      var st = f.getAttribute("data-status") || "";
      scopes[id] = { status: st, passing: st === "passing", wanted: st === "wanted",
                     title: f.getAttribute("data-title") || "", text: f.getAttribute("data-gherkin") || "" };
    });
    /* TABLES ARE STATE TOO. A cell could read a form, a mdpad and a feature,
       but not a table — so counting rows needed a whole separate component
       (.stat) for a job the cell mechanism already does. Michel, 2026-08-06:
       "I am totally surprised by stat. Could it be rather done with a cell?"
       It can now: `{= visited.count }` reads any dataset or query by its id,
       including one a query publishes. Forms and features keep an id they
       already own — a lesson's own names win over the data's. */
    /* A QUIZ IS STATE TOO — the one the learner produced. A named quiz
       publishes its verdict so a block can be the reward for answering:
       visible="= who_is_she.passed". Read-only by construction: nothing here
       can set a score (doctrine 5). */
    document.querySelectorAll(".lc-quiz[data-lc-id]").forEach(function (q) {
      var id = q.getAttribute("data-lc-id");
      if (!id || scopes[id]) return;
      scopes[id] = { graded: q.getAttribute("data-graded") === "1",
                     passed: q.getAttribute("data-passed") === "1" };
    });
    /* A GRID IS STATE TOO — its picked row (Michel, 2026-10-18, module 06:
       "Now over {= campus_grid.row.campus }"): the row last picked, else the
       grid's first, the same row Python's campus_grid.row reads */
    document.querySelectorAll(".lc-datagrid[data-lc-id]").forEach(function (g) {
      var id = g.getAttribute("data-lc-id");
      if (!id || scopes[id]) return;
      var md = window.lcMasterDetail, r = md && md._last && md._last[id];
      if (!r && g._lcRow) { try { r = g._lcRow.current(); } catch (e) {} }
      if (!r) { var rr = (window.lcDatasets || {})[g.getAttribute("data-bind")]; r = Array.isArray(rr) ? rr[0] : null; }
      var row = r && typeof r === "object" ? JSON.parse(JSON.stringify(r)) : {};
      scopes[id] = { row: row };
    });
    var ds = window.lcDatasets || {};
    Object.keys(ds).forEach(function (id) {
      if (!id || scopes[id]) return;
      var arr = ds[id];
      var n = (arr && typeof arr.length === "number") ? arr.length : 0;
      /* .first — the first row, so a sentence can say WHICH, not only how
         many: {= walk_when.first.time } (Michel, 2026-10-16, module 06) */
      var first = n && arr[0] && typeof arr[0] === "object" ? JSON.parse(JSON.stringify(arr[0])) : {};
      /* .rows — every row, so an agent's bound= can read a whole list (Michel,
         2026-10-31: the stakeholder re-values the features with the tech notes) */
      var rows = [];
      for (var ri = 0; ri < n; ri++) if (arr[ri] && typeof arr[ri] === "object") rows.push(JSON.parse(JSON.stringify(arr[ri])));
      scopes[id] = { count: n, empty: n === 0, first: first, rows: rows };
    });
    var bare = {};
    for (var k in counts) if (counts[k] === 1) bare[k] = vals[k];
    return { scopes: scopes, bare: bare };
  }

  /* one script, two callers: the page-wide recompute AND single-expression
     evaluation for knobs (an agent's bound="{=…}" reads a document through
     the same scopes a cell would). */
  var EVAL_SCRIPT =
      "import js, json\n" +
      "class _Empty:\n" +                        // null-object: chains, prints '', falsy for `or`
      "    def __getattr__(self, _n):\n" +
      "        if _n.startswith('_'): raise AttributeError(_n)\n" +
      "        return self\n" +
      "    def __bool__(self): return False\n" +
      /* an empty list's first row, sliced or indexed, is still empty — not
         an error: {= walk_when.first.time[11:16] } on a day with no good
         hour reads '' (Michel, 2026-10-16) */
      "    def __getitem__(self, _k): return self\n" +
      /* …and called, still empty: {= my_project.first.story.replace(a, b) }
         with no project chosen yet read "'_Empty' object isn't callable" in
         red on module 08's page 2, in Canvas (Michel, 2026-11-05) */
      "    def __call__(self, *_a, **_k): return self\n" +
      /* …and WALKED, it has nothing in it (Michel, 2026-11-17, the For-M
         pitch: a dataset renamed in a pad, and the list read "memory
         allocation failed, allocating 1048576 bytes"). With __getitem__
         answering every index and no __iter__, a loop over a name the page
         does not have — sorted(requests.rows), a join — never ended. */
      "    def __iter__(self): return iter(())\n" +
      "    def __len__(self): return 0\n" +
      "    def __str__(self): return ''\n" +
      "    def __repr__(self): return ''\n" +
      "    def __eq__(self, _o): return _o == '' or _o is None or _o is self\n" +
      "class _Scope:\n" +                        // recursive: flat form scopes AND nested store nodes
      "    def __init__(self, d):\n" +
      "        for _k, _v in (d.items() if isinstance(d, dict) else []):\n" +
      "            setattr(self, _k, _Scope(_v) if isinstance(_v, dict) else _v)\n" +
      "    def __getattr__(self, _n):\n" +        // unset structural field -> empty, chainable
      "        if _n.startswith('_'): raise AttributeError(_n)\n" +
      "        return _Empty()\n" +
      /* node variables (code_chrome fetches them into store node.*): gentle
         by design — unset never errors, it renders the default */
      "def get_var(_name, default='🌱 To be defined'):\n" +
      "    _s = _g.get('node')\n" +
      "    _v = getattr(_s, _name, None) if _s is not None else None\n" +
      "    return default if (_v is None or _v == '') else _v\n" +
      /* THE CELLS READ IN A COPY OF THE PAGE'S PYTHON, NEVER WRITE INTO IT.
         Scopes, store nodes and bare dataset names used to land in the shared
         globals — and a dataset named like a class (a class IS a dataset:
         {= Family.count }) overwrote the class Family itself, so the page's
         own proof found an empty scope where it expected a class (2026-10-16). */
      "_g = dict(globals())\n" +
      "try:\n" +                                 // site-wide persisted state (Store)
      "    _st = json.loads(str(js.window.lcStore.tree()))\n" +
      "except Exception:\n" +
      "    _st = {}\n" +
      "for _sk, _sv in _st.items():\n" +
      "    _g[_sk] = _Scope(_sv) if isinstance(_sv, dict) else _sv\n" +
      "_sc = json.loads(str(js.window._lcCellScopes))\n" +   // this page's form scopes
      "for _sid in _sc: _g[_sid] = _Scope(_sc[_sid])\n" +
      "_bare = json.loads(str(js.window._lcCellBare))\n" +
      "for _k in _bare: _g[_k] = _bare[_k]\n" +
      "_out = []\n" +
      "_selfs = json.loads(str(js.window._lcCellSelfs or 'null')) or []\n" +
      "for _i, _e in enumerate(json.loads(str(js.window._lcCellExprs))):\n" +
      "    _s = _selfs[_i] if _i < len(_selfs) else None\n" +
      "    _g['self'] = _Scope(_s) if _s else _Empty()\n" +
      "    _tries = 0\n" +
      "    while True:\n" +
      "        try:\n" +
      "            _out.append(str(eval(_e, _g))); break\n" +
      "        except NameError as _ne:\n" +      // undefined scope (e.g. an unset store node)
      "            _p = str(_ne).split(chr(39)); _tries += 1\n" +
      "            if len(_p) > 1 and _tries < 6:\n" +
      "                _g[_p[1]] = _Empty()\n" +
      "            else:\n" +
      "                _out.append('\\u26a0 ' + str(_ne)); break\n" +
      "        except Exception as _err:\n" +
      "            _out.append('\\u26a0 ' + str(_err)); break\n" +
      "js.window._lcCellOut = json.dumps(_out)\n";

  /* SELF — THE BLOCK A CELL LIVES IN (Michel, 2026-11-30, from the bricks: "pipes from datasource
     to some text makes perfectly sense so any cell can use the source"): a paragraph or a title
     piped from a dataset — {: source="dogs" } — reads it in its own cells: {= self.source.row.name }.
     self.source is that dataset: .name, .count, .empty, .first, .rows, and .row — the row picked in
     a grid that shows it, else its first. A row's keys also answer in lower case (Name → name). */
  function lower(r) { var o = {}; if (!r || typeof r !== "object") return o; Object.keys(r).forEach(function (k) { o[k] = r[k]; var l = k.toLowerCase(); if (!(l in o)) o[l] = r[k]; }); return o; }
  function selfOf(el, srcId) {
    var b = el && el.closest ? el.closest("[source]") : null, id = srcId || (b ? b.getAttribute("source") : "");
    var arr = id && (window.lcDatasets || {})[id];
    if (!Array.isArray(arr)) return null;
    var row = null, md = window.lcMasterDetail;
    document.querySelectorAll(".lc-datagrid[data-bind='" + id + "'][data-lc-id]").forEach(function (g) {
      var r = md && md._last && md._last[g.getAttribute("data-lc-id")]; if (!row && r && typeof r === "object") row = r;
    });
    var rows = arr.filter(function (r) { return r && typeof r === "object"; }).map(lower);
    var cols = []; arr.slice(0, 50).forEach(function (r) { if (r && typeof r === "object") Object.keys(r).forEach(function (k) { if (cols.indexOf(k) < 0) cols.push(k); }); });
    return { source: { name: id, count: arr.length, empty: !arr.length, first: rows[0] || {}, rows: rows, columns: cols, row: row ? lower(JSON.parse(JSON.stringify(row))) : (rows[0] || {}) } };
  }
  /* A CELL ALONE IN ITS PARAGRAPH IS A TEXT OF ITS OWN: its value is read
     as markdown — {= my_list.row.description } is the listing's ad, its
     heading, its bold, its list (Michel, 2026-12-02: "it should show only
     the ad … Make it just a cell?"). A cell inside a sentence stays words;
     a value that is one plain line looks as before. */
  function aloneInParagraph(c) {
    var p = c.parentNode;
    if (!p || p.tagName !== "P") return false;
    for (var n = p.firstChild; n; n = n.nextSibling)
      if (n !== c && !(n.nodeType === 3 && !n.nodeValue.trim())) return false;
    return true;
  }
  function paintMd(c, v) {
    if (typeof v !== "string" || !v || v.charAt(0) === "⚠" || !aloneInParagraph(c)) return false;
    if (!window.marked || !window.lcSafeHtml) {
      if (window.lcLoadMarked && !paintMd._wait) { paintMd._wait = 1; window.lcLoadMarked(function () { paintMd._wait = 0; try { document.dispatchEvent(new CustomEvent("lc-model-changed", { detail: { source: "marked" } })); } catch (e) {} }); }
      return false;
    }
    var html = window.lcSafeHtml(window.marked.parse(v)).trim();
    var one = /^<p>([\s\S]*)<\/p>$/.exec(html);
    if (one && one[1].indexOf("<p>") < 0) { c.innerHTML = one[1]; c.classList.remove("lc-cell-md"); return true; }
    c.innerHTML = html;
    c.classList.add("lc-cell-md");
    return true;
  }

  function evalExprs(m, exprs, selfs) {
    var inp = readInputs();
    window._lcCellSelfs = JSON.stringify(selfs || []);
    window._lcCellScopes = JSON.stringify(inp.scopes);
    window._lcCellBare = JSON.stringify(inp.bare);
    window._lcCellExprs = JSON.stringify(exprs);
    run(m, EVAL_SCRIPT);
    return JSON.parse(window._lcCellOut);
  }

  function evalAll(m) {
    var exprs = cells.map(function (c) { return deSmart(c.getAttribute("data-expr")); })
      .concat(vis.map(function (v) { return "bool(" + deSmart(v.expr) + ")"; }));
    var selfs = cells.map(function (c) { return selfOf(c); }).concat(vis.map(function (v) { return selfOf(v.el); }));
    var out;
    try {
      out = evalExprs(m, exprs, selfs);
    } catch (e) {
      /* the runtime refused the whole script (re-entrancy, load hiccup…):
         remember why and try once more on the next tick — a transient
         failure must not freeze visibility at a stale answer */
      window._lcCellErr = String(e && e.message || e);
      if (!evalAll._retry) {
        evalAll._retry = true;
        setTimeout(function () { evalAll._retry = false; evalAll(m); }, 60);
      }
      return;
    }
    if (!out || out.length !== cells.length + vis.length) { window._lcCellStale = 1; return; }
    cells.forEach(function (c, i) {
      if (!paintMd(c, out[i])) c.textContent = out[i];
      c.classList.toggle("lc-cell-err", (out[i] || "").charAt(0) === "⚠");
    });
    vis.forEach(function (v, i) {
      v.el.classList.toggle("lc-vis-show", out[cells.length + i] === "True");
    });
  }

  var _runtime = null;
  function start() {
    if (wired) return;
    if (!collect()) return;               // no cells on this page — nothing to do
    if (!window.lcPageRuntime) return;    // pyrun provides the shared runtime
    wired = true;
    /* kick the node-variables fetch: values land in store node.* and fire
       lc-model-changed, so get_var() cells refine from default to value */
    if (window.lcNodeVars) window.lcNodeVars();
    window.lcPageRuntime().then(function (m) {
      _runtime = m;
      // Listen first, then paint: if a `.run silent` model seeds the runtime
      // after this eval, its lc-model-changed still triggers a recompute.
      document.addEventListener("lc-model-changed", function () { evalAll(m); });
      /* a grid drawn or a row picked: {= campus_grid.row.campus } reads it */
      var selT = null;
      document.addEventListener("lc-selection", function () {
        clearTimeout(selT); selT = setTimeout(function () { evalAll(m); }, 30);
      });
      evalAll(m);
    });
    /* DATA THAT LANDS LATE STILL COUNTS. A cell read a query's count once,
       at first paint; a query whose engine came off a slow CDN, or a table
       fetched from a file, landed AFTER that and the cell kept its blank —
       pedia, 2026-09-19: "Everyone 3 and visited ." for thirty seconds. Any
       dataset landing now schedules one recompute. */
    var setter = window.lcSetDataset, landT = null;
    if (setter && !setter._lcCells) {
      window.lcSetDataset = function (id, data) {
        setter(id, data);
        if (!_runtime || !(cells.length || vis.length)) return;
        clearTimeout(landT);
        landT = setTimeout(function () { evalAll(_runtime); }, 40);
      };
      window.lcSetDataset._lcCells = true;
    }
  }

  /* Re-scan after content is injected AFTER load (the runner renders a page
     into #lc-run) — collect the new {= } cells and evaluate them. Idempotent:
     collect() rebuilds from the whole document each call. */
  /* Evaluate ONE cell expression, returning its string value — the knob
     API. An agent with bound="{=cv1.source}" hands the model whatever the
     expression sees, through the exact scopes the page's cells use. */
  window.lcCellEval = function (expr) {
    var p = window.lcPageRuntime ? window.lcPageRuntime() : null;
    if (!p) return Promise.reject(new Error("no page runtime"));
    return p.then(function (m) {
      var out = evalExprs(m, [deSmart(String(expr))]);
      return out && out.length ? out[0] : "";
    });
  };

  /* ── GATE 2: does the data fit the shape? (Michel, 2026-12-02, "go gate 2") ──────────────────
     A setting the model marks of="source" names columns of the part's source (a chart's x and y,
     a grid's columns, a form's fields…). Each part publishes the ones it declares (data-lc-cols);
     once its data is in, this one check compares them with the source's real columns — a class's
     fields, else the rows' keys — and a mismatch gets a calm line just above the part: what is
     missing, what the source has, the nearest name. A value that starts with "=" is an expression
     (the escape door): it is not judged as written; what it COMPUTES is (the part stores its result
     on _lcResolved). Data not yet in: the gate waits and says nothing. */
  function columnsOf(src) {
    var m = (window.lcModels || {})[src];
    if (m && m.fields) return Object.keys(m.fields).concat(["id"]);
    var arr = (window.lcDatasets || {})[src];
    if (!Array.isArray(arr) || !arr.length) return null;
    var seen = {}, out = [];
    arr.slice(0, 50).forEach(function (r) { if (r && typeof r === "object") Object.keys(r).forEach(function (k) { if (!seen[k]) { seen[k] = 1; out.push(k); } }); });
    return out;
  }
  function sourceOfPart(w) {
    var b = w.getAttribute("data-bind");
    if (b) return b;
    var m = w.getAttribute("data-bound");
    var g = m ? document.querySelector(".lc-datagrid[data-lc-id='" + m + "']") : null;
    return g ? g.getAttribute("data-bind") : "";
  }
  function near(name, cols) {
    function d(a, b) { a = a.toLowerCase(); b = b.toLowerCase(); var p = [], i, j; for (j = 0; j <= b.length; j++) p[j] = j;
      for (i = 1; i <= a.length; i++) { var q = [i]; for (j = 1; j <= b.length; j++) q[j] = Math.min(p[j] + 1, q[j - 1] + 1, p[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1)); p = q; } return p[b.length]; }
    var best = null, bd = 99; cols.forEach(function (c) { var x = d(name, c); if (x < bd) { bd = x; best = c; } });
    return bd <= Math.max(2, Math.floor(name.length / 3)) ? best : null;
  }
  /* the names a setting holds: "a, b" → [a, b]; a form's "name: int" → name */
  function namesIn(v) {
    if (Array.isArray(v)) return v.map(String);
    /* sort="-knowledge" names knowledge: the minus is the order, not the name */
    return String(v == null ? "" : v).split(/[,;]/).map(function (x) { return x.replace(/:.*$/, "").trim().replace(/^-\s*/, ""); }).filter(Boolean);
  }
  /* "company.rank" — a column of the class the field points at (Michel's snapshot, 2026-12-22: the
     crossref wore "sort = company.rank — not a column of Rating" while it sorted by it) */
  window.lcColumnThrough = function (src, name) {
    var path = String(name).split("."), cls = src;
    if (path.length < 2) return false;
    for (var i = 0; i < path.length; i++) {
      var m = (window.lcModels || {})[cls];
      if (!m || !m.fields) return i > 0;          /* that class is not on the page yet: nothing to say */
      var f = m.fields[path[i]];
      if (i === path.length - 1) return !!f || path[i] === "obj" || path[i] === "id";
      if (!f || !f.ref) return false;
      cls = f.ref;
    }
  };
  function gateCheck(w) {
    var knobs; try { knobs = JSON.parse(w.getAttribute("data-lc-cols") || "{}"); } catch (e) { return null; }
    var src = sourceOfPart(w), cols = src ? columnsOf(src) : null;
    if (!cols) return null;
    var have = {}; cols.forEach(function (c) { have[c.toLowerCase()] = 1; });
    /* columns the part computes itself (compute="photo = …; age2 = …") count as its own */
    namesIn((knobs.compute || "").split(/[;\n]/).map(function (x) { return x.split("=")[0]; }).join(",")).forEach(function (c) { have[c.toLowerCase()] = 1; });
    var bad = [];
    Object.keys(knobs).forEach(function (k) {
      if (k === "compute") return;
      var v = knobs[k];
      if (String(v).charAt(0) === "=") { v = (w._lcResolved || {})[k]; if (v == null) return; }
      namesIn(v).forEach(function (n) { if (!have[n.toLowerCase()] && !window.lcColumnThrough(src, n)) bad.push({ knob: k, name: n, near: near(n, cols) }); });
    });
    return { source: src, columns: cols, bad: bad };
  }
  function gatePaint(w, r) {
    var note = w.previousElementSibling && w.previousElementSibling.classList.contains("lc-gate2") ? w.previousElementSibling : null;
    if (!r || !r.bad.length) { if (note) note.remove(); w.removeAttribute("data-lc-gate"); return; }
    if (!note) { note = document.createElement("p"); note.className = "lc-gate2"; note.setAttribute("role", "status"); w.parentNode.insertBefore(note, w); }
    w.setAttribute("data-lc-gate", "bad");
    note.textContent = "⚠ " + r.bad.map(function (b) { return b.knob + " = " + b.name + (b.near ? " (did you mean " + b.near + "?)" : ""); }).join(" · ") +
      " — not " + (r.bad.length > 1 ? "columns" : "a column") + " of " + r.source + ", which has " + r.columns.slice(0, 12).join(", ") + (r.columns.length > 12 ? "…" : "") + ".";
  }
  var gateT = null;
  function gateRun() { clearTimeout(gateT); gateT = setTimeout(function () { document.querySelectorAll("[data-lc-cols]").forEach(function (w) { gatePaint(w, gateCheck(w)); }); }, 150); }
  window.lcColumnsGate = gateRun;   /* not lcGateRun: that one is the classroom console's workflow dispatch */
  /* every mismatch on the page, for a proof or the fleet */
  window.lcColumnsReport = function () {
    var out = [];
    document.querySelectorAll("[data-lc-cols]").forEach(function (w) { var r = gateCheck(w); if (r) r.bad.forEach(function (b) { out.push({ part: w.getAttribute("data-lc-id") || w.className.split(" ")[0], knob: b.knob, name: b.name, source: r.source, near: b.near }); }); });
    return out;
  };
  document.addEventListener("lc-model-changed", gateRun);
  document.addEventListener("lc-gate", gateRun);
  /* its own hooks, whether the page has cells or not: data landing, and the page drawn */
  function gateHook() {
    var set = window.lcSetDataset;
    if (set && !set._lcGate) { window.lcSetDataset = function (id, data) { set(id, data); gateRun(); }; window.lcSetDataset._lcGate = true; window.lcSetDataset._lcCells = set._lcCells; }
    gateRun(); setTimeout(gateRun, 1500);
  }
  if (document.readyState !== "loading") setTimeout(gateHook, 0); else document.addEventListener("DOMContentLoaded", gateHook);
  /* AN EXPRESSION IN A SETTING (the escape door): "= …" evaluated in the page's Python, self.source
     being the part's source — the result as JSON (a name, or a list of names) */
  window.lcKnobEval = function (expr, src) {
    var p = window.lcPageRuntime ? window.lcPageRuntime() : null;
    if (!p) return Promise.reject(new Error("no page runtime"));
    return p.then(function (m) {
      var self = selfOf(null, src);
      var out = evalExprs(m, ["json.dumps(" + deSmart(String(expr).replace(/^\s*=\s*/, "")) + ")"], [self]);
      var t = out && out.length ? out[0] : "";
      if (t.charAt(0) === "⚠") throw new Error(t.slice(1).trim());
      return JSON.parse(t);
    });
  };

  window.lcCellsRescan = function () {
    gateRun();
    if (!collect()) return;
    if (!window.lcPageRuntime) return;
    if (_runtime) { evalAll(_runtime); return; }
    if (wired) return;                    // start() is already resolving the runtime
    start();
  };

  if (document.readyState !== "loading") start();
  else document.addEventListener("DOMContentLoaded", start);
})();
</script>
