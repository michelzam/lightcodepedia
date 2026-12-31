<!-- © 2026 KarmicSoft — LightCode Platform. Proprietary, All Rights Reserved. License: /license -->
{%- comment -%}
X-ray lens.

⌥ Option/Alt + hover: a round aperture you sweep over a widget to strip its
surface and reveal its inner inspector (class + live attribute values + state).

⌥ + ⇧ Shift: full reveal — the hovered widget AND every object it is connected
to are shown as semi-transparent inspector panels, wired by flowing pipes
(fluid runs target → source, binded → binder). Connected objects that are
invisible on the page (e.g. a hidden Dataset) get their own full inspector too.

Pure viewer over the SSOT: hover-detection + structure from the static
assets/component-model.json; live values/links from lcx_inspect()/lcx_target()
in MicroPython (lazy-loaded on first use).

Auto-included by docs/_layouts/default.html.
{%- endcomment -%}

<style>
  /* Scene container — panels + SVG live here so one transform scales everything */
  #lcx-scene { position: fixed; inset: 0; pointer-events: none; z-index: 99994;
               overflow: visible; }
  .lcx-xray { position: absolute; pointer-events: none; display: none;
              background: rgba(8,18,28,.93); color: #cdebff; border-radius: 5px;
              padding: 7px 11px; white-space: nowrap;
              box-shadow: 0 0 0 1px rgba(120,200,255,.35), 0 8px 26px rgba(0,0,0,.35);
              font: 11px/1.6 ui-monospace, "SF Mono", Menlo, monospace; }
  .lcx-xray.see { background: rgba(8,18,28,.74); }   /* ⇧ full reveal — semi-transparent */
  .lcx-xray .t { font-weight: 700; color: #eaf6ff;
                 border-bottom: 1px solid rgba(120,200,255,.25);
                 padding-bottom: 3px; margin-bottom: 3px; }
  .lcx-xray .r .ic { display: inline-block; width: 1.6em; }
  .lcx-xray .v { color: #a6e3a1; }
  .lcx-xray .r { color: #cdd6f4; }
  .lcx-xray .lcx-str { color: #a6e3a1; }
  .lcx-xray .lcx-num { color: #fab387; }
  .lcx-xray .lcx-bool { color: #cba6f7; }
  .lcx-xray .lcx-id { color: #f38ba8; }
  .lcx-xray .lcx-ref { color: #89dceb; }
  .lcx-xray .lcx-str[data-full], .lcx-xray .lcx-ref[data-full] { text-decoration: underline dotted rgba(205,214,244,.5); }
  .lcx-xray .t { color: #89b4fa; }
  /* the whole of a value cut short, under a resting pointer — half seen */
  .lcx-full { position: absolute; z-index: 7; pointer-events: none; max-width: 46ch; white-space: pre-wrap;
              word-break: break-word; padding: 4px 8px; border-radius: 6px; background: rgba(8,18,28,.72);
              color: #cdd6f4; font: 11px/1.5 ui-monospace, "SF Mono", Menlo, monospace;
              box-shadow: 0 0 0 1px rgba(120,200,255,.3); display: none; }
  .lcx-xray .as { color: #ffd479; }
  /* a reference that names nothing — red, and it stays ON the referrer */
  .lcx-xray .bad { color: #ff7b7b; }
  .lcx-xray .bad .v { color: #ffb3b3; }
  .lcx-xray .st { margin-top: 4px; padding-top: 3px; color: #9fd0ff;
                  border-top: 1px solid rgba(120,200,255,.25); }
  .lcx-xray .st b { color: #fff; }
  /* the engine's def line: read-only, dimmed — the body below is the code */
  .lcx-xray .lcx-def { display: block; opacity: .55; font-style: italic; }
  .lcx-xray .code { white-space: pre; margin: 1px 0 4px 1.6em; padding: 4px 7px;
                    color: #d7e7f5; background: rgba(0,0,0,.32);
                    border-left: 2px solid rgba(255,212,121,.5); border-radius: 3px;
                    font: 10px/1.45 ui-monospace, "SF Mono", Menlo, monospace; }
  /* Python syntax tokens (handler source) */
  .lcx-xray .code .c-k { color: #ff8fbf; font-weight: 600; }  /* keyword   */
  .lcx-xray .code .c-s { color: #9effa6; }                    /* string    */
  .lcx-xray .code .c-c { color: #6f8da3; font-style: italic; }/* comment   */
  .lcx-xray .code .c-n { color: #ffd479; }                    /* number    */
  .lcx-xray .code .c-b { color: #7ec8ff; font-style: italic; }/* self/button */
  .lcx-ring { position: fixed; pointer-events: none; z-index: 100000;
              border-radius: 50%; border: 2px solid rgba(140,205,255,.9);
              box-shadow: 0 6px 22px rgba(0,0,0,.4),
                          inset 0 0 26px rgba(120,200,255,.28);
              background: radial-gradient(circle at 35% 28%,
                          rgba(255,255,255,.20), rgba(120,200,255,.05) 45%,
                          transparent 62%);
              display: none; }
  .lcx-svg { position: absolute; inset: 0; width: 100%; height: 100%;
             pointer-events: none; display: none; z-index: 6; overflow: visible; }  /* pipes paint ABOVE the panels (never dimmed behind a semi-transparent inspector) and aren't clipped at the screen edge when panels spread past it */
  /* fluid flow: round globules travel target → source (binded → binder) */
  @keyframes lcxflow { to { stroke-dashoffset: 19; } }
  .lcx-flow { animation: lcxflow .8s linear infinite; }
  body.lcx-on, body.lcx-on * { cursor: crosshair !important; }
</style>

<script type="module">
  const URL = "{{ "/assets/component-model.json" | relative_url }}?v={{ site.time | date: '%s' }}";
  const MP_URL = "https://cdn.jsdelivr.net/npm/@micropython/micropython-webassembly-pyscript@{{ site.micropython.version }}/micropython.mjs";
  const R = 95, OFF = 10;
  let DATA = null;
  try { DATA = await (await fetch(URL)).json(); }
  catch (e) { console.warn("[lc-xray] model json not found", e); }

  if (DATA) {
    const { model: MODEL, wrap: WRAP, icons: IC } = DATA;
    const NS = "http://www.w3.org/2000/svg";
    const svg = document.createElementNS(NS, "svg"); svg.setAttribute("class", "lcx-svg");
    svg.innerHTML = '<defs><filter id="lcxGlow" x="-40%" y="-40%" width="180%"' +
      ' height="180%"><feDropShadow dx="0" dy="1" stdDeviation="1.4"' +
      ' flood-color="#0a1620" flood-opacity="0.5"/></filter></defs>';
    const ring = document.createElement("div"); ring.className = "lcx-ring";
    ring.style.width = ring.style.height = (R * 2) + "px";
    // Scene container: panels + SVG live here — one transform scales the whole scene
    const scene = Object.assign(document.createElement("div"), { id: "lcx-scene" });
    scene.style.display = "none";
    scene.appendChild(svg);
    document.body.append(scene, ring);
    const panels = [];
    const fullTip = scene.appendChild(Object.assign(document.createElement("div"), { className: "lcx-full" }));
    /* the ghosts let the pointer through (the lens lives under them), so the
       label for a cut value is found by position, not by hover events */
    window.addEventListener("pointermove", e => {
      if (scene.style.display === "none") { fullTip.style.display = "none"; return; }
      let hit = null;
      scene.querySelectorAll(".lcx-xray .v[data-full]").forEach(v => {
        if (hit || v.closest(".lcx-xray").style.display === "none") return;
        const r = v.getBoundingClientRect();
        if (e.clientX >= r.left && e.clientX <= r.right && e.clientY >= r.top && e.clientY <= r.bottom) hit = v;
      });
      if (!hit) { fullTip.style.display = "none"; return; }
      const r = hit.getBoundingClientRect(), S = scene.getBoundingClientRect(), k = (S.width / scene.offsetWidth) || 1;
      fullTip.textContent = hit.getAttribute("data-full");
      fullTip.style.left = ((r.left - S.left) / k) + "px";
      fullTip.style.top = ((r.bottom - S.top) / k + 4) + "px";
      fullTip.style.display = "block";
    }, { passive: true });
    const panel = i => panels[i] || (panels[i] = scene.appendChild(
      Object.assign(document.createElement("div"), { className: "lcx-xray" })));

    const disp = s => String(s).replace(/_/g, " ");
    const esc = s => String(s).replace(/[&<>]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c]));
    // Tiny self-contained Python highlighter for the event-handler block. Tokenise
    // the raw source first, then escape each piece, so HTML can't leak through.
    const PY_KW = new Set(("False None True and as assert async await break class " +
      "continue def del elif else except finally for from global if import in is " +
      "lambda nonlocal not or pass raise return try while with yield").split(" "));
    function pyHi(src) {
      const re = /(#[^\n]*)|('''[\s\S]*?'''|"""[\s\S]*?"""|'(?:\\.|[^'\\])*'|"(?:\\.|[^"\\])*")|(\b\d+(?:\.\d+)?\b)|([A-Za-z_]\w*)|(\s+)|([\s\S])/g;
      let out = "", m;
      while ((m = re.exec(src))) {
        if (m[1]) out += '<span class="c-c">' + esc(m[1]) + "</span>";        // comment
        else if (m[2]) out += '<span class="c-s">' + esc(m[2]) + "</span>";   // string
        else if (m[3]) out += '<span class="c-n">' + esc(m[3]) + "</span>";   // number
        else if (m[4]) {                                                      // word
          const w = m[4];
          if (PY_KW.has(w)) out += '<span class="c-k">' + esc(w) + "</span>";
          else if (w === "self" || w === "button") out += '<span class="c-b">' + esc(w) + "</span>";
          else out += esc(w);
        } else out += esc(m[5] || m[6]);                                      // whitespace / other
      }
      return out;
    }
    const attrIcon = a => (IC[a.t] || IC.ref || "📦") + (a.list ? (IC.list || "⦙") : "");
    const visible = el => {
      if (!el) return false;
      const r = el.getBoundingClientRect(), s = getComputedStyle(el);
      return r.width > 0 && r.height > 0 && s.display !== "none" && s.visibility !== "hidden";
    };
    const center = r => ({ x: r.left + r.width / 2, y: r.top + r.height / 2 });
    function edgePoint(r, tx, ty) {                 // border point toward (tx,ty)
      const c = center(r), dx = tx - c.x, dy = ty - c.y;
      if (!dx && !dy) return c;
      const s = Math.min(dx ? (r.width / 2) / Math.abs(dx) : Infinity,
                         dy ? (r.height / 2) / Math.abs(dy) : Infinity);
      return { x: c.x + dx * s, y: c.y + dy * s };
    }

    function lineage(name) {
      const chain = []; let cur = name; const seen = new Set();
      while (cur && MODEL[cur] && !seen.has(cur)) {
        seen.add(cur); chain.push(cur); cur = (MODEL[cur].bases || [])[0];
      }
      chain.reverse();
      const pick = key => {
        const out = [], names = new Set();
        for (const c of chain) for (const it of (MODEL[c][key] || [])) {
          const n = it.n || it; if (!names.has(n)) { names.add(n); out.push(it); }
        }
        return out;
      };
      return { attrs: pick("attrs"), events: pick("events"), methods: pick("methods") };
    }
    /* A GHOST READS LIKE THE PAD (Michel, 2026-10-11): a value wears the
       editor's colour for its kind — a text green, a number peach, a yes/no
       mauve, an id pink, a reference sky — and a long one is cut short, the
       ghost narrow; the whole value shows in a label when the pointer rests
       on it. */
    const VMAX = 26;
    function valHtml(a, v) {
      const t = String(v == null ? "" : v);
      const kind = a.n === "id" ? "id" : (a.list || a.t === "ref" || a.t === "list") ? "ref"
        : (a.t === "int" || a.t === "float") ? "num" : a.t === "bool" ? "bool" : "str";
      const cut = t.length > VMAX ? t.slice(0, VMAX - 1) + "…" : t;
      return '<span class="v lcx-' + kind + '"' + (cut !== t ? ' data-full="' + esc(t).replace(/"/g, "&quot;") + '"' : "") +
        ">" + esc(cut) + "</span>";
    }
    const rrow = (ic, html, cls) =>
      '<div class="r ' + (cls || "") + '"><span class="ic">' + ic + "</span>" + html + "</div>";
    /* Does anything on this page actually answer to this name? An element
       carrying the id, or a dataset registered without one — a real hidden
       Dataset is legitimate and must keep resolving. */
    function resolves(id, target) {
      if (!id) return false;
      /* a Class target has no DOM element — it answers to the model
         registry the runtime mirrors (window._lcxClasses) */
      if (target === "Class")
        return ("," + (window._lcxClasses || "") + ",").indexOf("," + id + ",") >= 0;
      try { if (document.querySelector("[data-lc-id='" + id + "']")) return true; }
      catch (e) { return false; }                 // not even a usable name
      return !!(window.lcDatasets &&
                Object.prototype.hasOwnProperty.call(window.lcDatasets, id));
    }
    /* A reference that names nothing must NOT be drawn as a thing. Giving it
       a panel of its own — a Dataset reading loaded = false — tells the
       reader the part exists and is merely empty, which is the opposite of
       the truth and the exact misreading a wiring lesson cannot afford. The
       REFERENCE is what is broken, so it stays on the referrer and no wire
       leaves it, the same way a language does not materialise a variable
       just because something mentioned its name. */
    const badLinks = dump =>
      ((dump && dump.links) || []).filter(lk => !resolves(lk.id, lk.target));

    function schematic(name, live, bad) {
      const sp = MODEL[name]; if (!sp) return esc(name);
      const L = lineage(name), vals = (live && live.vals) || {},
            evts = (live && live.events) || {};
      let h = '<div class="t">' + (sp.icon ? sp.icon + " " : "") + esc(name) + "</div>";
      L.attrs.forEach(a => {
        const has = Object.prototype.hasOwnProperty.call(vals, a.n);
        /* an ISLAND's page setting (it carries its help) shows when the block
           was GIVEN it: x-ray is the live block, the island's full list is
           completion's and help()'s (2026-11-14); other components unchanged */
        if (a.data && a.hint !== undefined && !(has && vals[a.n] !== "" && vals[a.n] != null && vals[a.n] !== "None")) return;
        h += rrow(attrIcon(a), esc(disp(a.n)) + (has ? " = " + valHtml(a, vals[a.n]) : ""));
      });
      (bad || []).forEach(lk => {
        h += rrow("💣", esc(disp(lk.role)) +
          '<span class="v"> = ' + esc(lk.id) + "</span> — nothing answers to this name",
          "bad");
      });
      L.events.forEach(e => {
        h += rrow(IC.event || "⚡", esc(disp(e)));
        const src = evts[e];                           // live handler body
        if (src) {
          /* the def line is the ENGINE's, not the author's: show it dimmed
             and locked, so a beginner reads only the body — which may be a
             single line (a bare-body fence has no def at all: synthesize
             the same head the runner adds before executing). */
          let s = src.trim(), head = "def on_click(button):", body = s;
          if (/^def\s/.test(s)) {
            const nl = s.indexOf("\n");
            head = nl < 0 ? s : s.slice(0, nl);
            body = nl < 0 ? "" : s.slice(nl + 1);
          }
          h += '<div class="code"><span class="lcx-def">🔒 ' + esc(head) + "</span>"
             + (body ? pyHi(body) : "") + "</div>";
        }
      });
      L.methods.forEach(m => {
        const lead = (m.pre && m.pre.length) ? (IC.guard || "▹") : (IC.method || "▸");
        h += rrow(lead, esc(disp(m.n)) + (m.post ? " " + (IC.trans || "▹") : ""));
      });
      if (sp.states && sp.states.length) {
        const cur = live && live.state;
        h += '<div class="st">' + (IC.fsm || "🎛️") + " " + sp.states.map(s =>
          s === cur ? "<b>" + esc(disp(s)) + "</b>" : esc(disp(s))).join(" → ") + "</div>";
      }
      return h;
    }

    function classAt(x, y) {
      let el = document.elementFromPoint(x, y);
      while (el && el !== document.body) {
        if (el.classList) for (const [token, name] of WRAP)
          if (el.classList.contains(token)) return { el, name };
        el = el.parentElement;
      }
      return null;
    }

    // MicroPython bridges (null until loaded)
    function inspect(el) {
      if (!window._lcxRun) return null;
      el.setAttribute("data-lcx-target", "");
      try { window._lcxRun("import js\njs.window._lcxData = lcx_inspect()\n");
            return JSON.parse(window._lcxData || "{}"); }
      catch (e) { return null; } finally { el.removeAttribute("data-lcx-target"); }
    }
    function inspectTarget(cls, id) {
      if (!window._lcxRun) return null;
      try { window._lcxRun("import js\njs.window._lcxData = lcx_target('" + cls + "','" + id + "')\n");
            return JSON.parse(window._lcxData || "{}"); }
      catch (e) { return null; }
    }
    function loadMP() {
      if (window._lcxMPp) return window._lcxMPp;
      window._lcxMPp = (async () => {
        const m = await (window._lcMpReady || (window._lcMpReady =
          window.lcMpy ? window.lcMpy() :
          import(MP_URL).then(x => x.loadMicroPython({ stdout(){}, stderr(){} }))));
        const run = m.runPython || m.exec || m.pyexec || m.run;
        run.call(m, (document.getElementById("lc-steps-preamble") || {}).textContent || "");
        window._lcxRun = (code) => run.call(m, code);
        if (lastHit) { liveCache = null; cur = null; update(lastHit, lastXY, lastShift); }
      })().catch(e => console.warn("[lc-xray] micropython failed", e));
      return window._lcxMPp;
    }

    // ── pipes (steel casing + glowing core + flowing fluid) ──────────────────
    const clearPipes = () => [...svg.querySelectorAll(".lcx-edge")].forEach(n => n.remove());
    function svgEl(tag, attrs) {
      const e = document.createElementNS(NS, tag);
      for (const k in attrs) e.setAttribute(k, attrs[k]);
      e.classList.add("lcx-edge"); svg.appendChild(e); return e;
    }
    function routePath(sx, sy, tx, ty, r) {
      // lead along the dominant axis so the pipe leaves each panel perpendicular
      // to the border edgePoint() picked — clean elbows for both rows and columns
      const pts = Math.abs(tx - sx) >= Math.abs(ty - sy)
        ? [{ x: sx, y: sy }, { x: (sx + tx) / 2, y: sy }, { x: (sx + tx) / 2, y: ty }, { x: tx, y: ty }]
        : [{ x: sx, y: sy }, { x: sx, y: (sy + ty) / 2 }, { x: tx, y: (sy + ty) / 2 }, { x: tx, y: ty }];
      let d = "M" + sx + "," + sy;
      const near = (a, b, k) => { const dx = b.x - a.x, dy = b.y - a.y, L = Math.hypot(dx, dy) || 1;
        const t = Math.min(k, L / 2) / L; return { x: a.x + dx * t, y: a.y + dy * t }; };
      for (let i = 1; i < pts.length - 1; i++) {
        const a = near(pts[i], pts[i - 1], r), b = near(pts[i], pts[i + 1], r);
        d += " L" + a.x + "," + a.y + " Q" + pts[i].x + "," + pts[i].y + " " + b.x + "," + b.y;
      }
      return d + " L" + tx + "," + ty;
    }
    function pipeD(d, sx, sy, tx, ty) {
      const cap = "round";
      svgEl("path", { d, fill: "none", stroke: "#14303f", "stroke-width": 10,
        "stroke-linecap": cap, "stroke-linejoin": cap, filter: "url(#lcxGlow)" });
      svgEl("path", { d, fill: "none", stroke: "#3f8fd6", "stroke-width": 6,
        "stroke-linecap": cap, "stroke-linejoin": cap });
      const flow = svgEl("path", { d, fill: "none", stroke: "#cdf3ff", "stroke-width": 5,
        "stroke-linecap": "round", "stroke-dasharray": "0.01 19" });
      flow.classList.add("lcx-flow");
      flange(sx, sy); flange(tx, ty);
    }
    function pipe(sx, sy, tx, ty) {
      pipeD(routePath(sx, sy, tx, ty, 12), sx, sy, tx, ty);
    }
    /* a docked source's pipe: straight DOWN its own column, one rounded
       elbow, then across into the user's right edge — the reading order of
       the scene (source above, user below) drawn literally, and drops that
       never cross each other (Michel, 2026-08-18). The path is written
       CONSUMER-first: the dash animation marches toward the path start, so
       the fluid visibly runs downstream, source into user — the same
       direction every other pipe already flows. */
    function dropPipe(sx, sy, tx, ty) {
      const r = Math.min(14, Math.abs(ty - sy) / 2, Math.abs(tx - sx) / 2),
            dirX = tx >= sx ? 1 : -1;
      pipeD("M" + tx + "," + ty + " L" + (sx + dirX * r) + "," + ty +
            " Q" + sx + "," + ty + " " + sx + "," + (ty - r) +
            " L" + sx + "," + sy, sx, sy, tx, ty);
    }
    function flange(x, y) {
      svgEl("circle", { cx: x, cy: y, r: 7, fill: "#14303f" });
      svgEl("circle", { cx: x, cy: y, r: 3.4, fill: "#8fd0ff" });
    }
    function plabel(x, y, text) {
      const w = text.length * 6.5 + 12;
      svgEl("rect", { x: x - w / 2, y: y - 9, width: w, height: 17, rx: 8.5,
        fill: "#0c1f2b", stroke: "#3f8fd6", "stroke-width": 1, filter: "url(#lcxGlow)" });
      const t = svgEl("text", { x, y: y + 3.5, fill: "#cdebff", "font-size": 11,
        "font-family": "ui-monospace, monospace", "text-anchor": "middle" });
      t.textContent = text;
    }

    // ── scene assembly ───────────────────────────────────────────────────────
    let cur = null, lastHit = null, lastXY = { x: 0, y: 0 }, lastShift = null, liveCache = null;
    /* a ghost's box in SCENE coordinates — what place() wrote, untouched by
       the fit's scale or by how a browser reports a scaled, fixed layer */
    const box = p => { const left = p.offsetLeft, top = p.offsetTop, width = p.offsetWidth, height = p.offsetHeight;
      return { left, top, width, height, right: left + width, bottom: top + height }; };
    let redrawPipes = null;
    let madeRoom = false;   /* one scroll per reveal, to dock the sources above their users */
    const sizes = new WeakMap();
    const sizeWatch = window.ResizeObserver ? new ResizeObserver(list => {
      let grew = false;
      list.forEach(en => { const p = en.target, k = p.offsetWidth + "x" + p.offsetHeight;
        if (sizes.has(p) && sizes.get(p) !== k) grew = true; sizes.set(p, k); });
      if (grew && redrawPipes) requestAnimationFrame(() => redrawPipes && redrawPipes());
    }) : null;
    function fitScene() {
      const vw = window.innerWidth, vh = window.innerHeight;
      const vis = panels.filter(p => p.style.display !== "none");
      if (!vis.length) return;
      let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
      vis.forEach(p => {
        x0 = Math.min(x0, p.offsetLeft);
        y0 = Math.min(y0, p.offsetTop);
        x1 = Math.max(x1, p.offsetLeft + p.offsetWidth);
        y1 = Math.max(y1, p.offsetTop + p.offsetHeight);
      });
      const pad = 12;
      const s = Math.min((vw - pad * 2) / (x1 - x0), (vh - pad * 2) / (y1 - y0), 1);
      if (s >= 0.99) { scene.style.transform = ""; return; }
      scene.style.transformOrigin = x0 + "px " + y0 + "px";
      scene.style.transform = "scale(" + s + ")";
    }
    function hideAll() {
      panels.forEach(p => p.style.display = "none");
      ring.style.display = "none"; svg.style.display = "none"; clearPipes(); redrawPipes = null;
      scene.style.display = "none"; scene.style.transform = "";
      document.body.classList.remove("lcx-on"); cur = null; madeRoom = false;
    }
    function place(p, x, y) {
      p.style.left = x + "px"; p.style.top = y + "px"; p.style.display = "block";
      p.style.clipPath = p.style.webkitClipPath = "none";
    }
    function buildScene(hit, data, shift) {
      clearPipes(); redrawPipes = null; panels.forEach(p => p.style.display = "none");
      scene.style.transform = "";                          // reset scale before re-measuring
      scene.style.display = "block";
      const rect = hit.el.getBoundingClientRect();
      const p0 = panel(0);
      /* the bomb shows in plain lens mode too — sweeping the lens is the
         first thing a wiring lesson asks for, and it must not need ⇧ */
      p0.innerHTML = schematic(hit.name, data, badLinks(data));
      p0.classList.toggle("see", shift);
      /* 👻 a ghost sits on its component's top-RIGHT corner: the ink below
         is left-justified, so the right side is the quiet side — and the
         loupe uses the same corner, so lens → pipes never moves the ghost
         (Michel, 2026-08-18). lensClip reads the panel's real spot. */
      const placeGhost = (p, tr) => {
        p.style.display = "block";
        place(p, Math.max(8, tr.right - p.offsetWidth - OFF), tr.top + OFF);
      };
      const haunt = p => { const t = p.querySelector(".t");
        if (t && t.textContent.indexOf("👻") < 0) t.textContent = "👻 " + t.textContent; };
      placeGhost(p0, rect); haunt(p0);
      if (!shift) { svg.style.display = "none"; return; }   // lens mode: clip applied later
      svg.style.display = "block";
      // ── connected subgraph: transitive closure over the typed associations,
      //    both directions — forward links from each node's dump, plus a DOM
      //    scan for referrers (elements whose bind/bound-to/bound names it) ──
      const nodes = [], byId = new Map(), byEl = new Map(), edges = [], eSeen = new Set();
      function addNode(name, id, el, dump) {
        if (id && byId.has(id)) return byId.get(id);
        if (el && byEl.has(el)) return byEl.get(el);
        const n = { name, id: id || "", el: el || null, dump: dump || null, fresh: true };
        nodes.push(n);
        if (id) byId.set(id, n);
        if (el) byEl.set(el, n);
        return n;
      }
      function addEdge(a, b, role, list) {
        const k = nodes.indexOf(a) + ">" + nodes.indexOf(b) + ":" + role;
        if (eSeen.has(k)) return;
        eSeen.add(k); edges.push({ a, b, role, list });
      }
      const modelOf = name => [...document.querySelectorAll(".lc-model[data-lc-classes]")]
        .find(m => (" " + m.getAttribute("data-lc-classes") + " ").indexOf(" " + name + " ") >= 0) || null;
      const REF_ATTRS = [["data-bind", "source"], ["data-bound-to", "master"], ["data-bound", "master"], ["data-avt-target", "target"], ["data-flow", "flow"], ["data-map", "map"], ["data-lc-bound", "bound"], ["data-lc-target", "target"]];
      const wrapName = el => { if (el && el.classList) for (const [t, n] of WRAP)
        if (el.classList.contains(t)) return n; return null; };
      const root = addNode(hit.name, hit.el.getAttribute("data-lc-id") || "", hit.el, data);
      root.fresh = false;
      const queue = [root];
      while (queue.length && nodes.length < 24) {
        const n = queue.shift();
        ((n.dump && n.dump.links) || []).forEach(lk => {
          /* names nothing → no node, no wire. The referrer's 💣 row says it,
             and a pipe to a fabricated panel would say the opposite. */
          if (!resolves(lk.id, lk.target)) return;
          /* a CLASS is a dataset id: its node is the model block that declares
             it, never a bare "Dataset" one time and the block another
             (Michel, 2026-10-16: "they should both be there") */
          const tEl = document.querySelector("[data-lc-id='" + lk.id + "']") || modelOf(lk.id);
          // the live element's actual class wins over the declared association
          // target — a bind says "Dataset", but the element may be a Query
          // (which IS a Dataset). Without this the proxy shows as its base.
          const nm = (tEl && wrapName(tEl)) || lk.target;
          const t = addNode(nm, lk.id, tEl, null);
          if (t.fresh) { t.fresh = false; t.dump = tEl && tEl.classList.contains("lc-model") ? inspect(tEl) : inspectTarget(nm, lk.id); queue.push(t); }
          addEdge(n, t, lk.role, lk.list);
        });
        /* a model block reads its list (class Family(Object, source="…")):
           its own source pipe, and the parts bound to its classes */
        if (n.el && n.el.classList && n.el.classList.contains("lc-model")) {
          const src = n.el.getAttribute("data-bind");
          if (src && resolves(src, "Dataset")) {
            const sEl = document.querySelector("[data-lc-id='" + src + "']");
            const s = addNode((sEl && wrapName(sEl)) || "Dataset", src, sEl, null);
            if (s.fresh) { s.fresh = false; s.dump = inspectTarget(s.name, src); queue.push(s); }
            addEdge(n, s, "source", false);
          }
          (n.el.getAttribute("data-lc-classes") || "").split(/\s+/).filter(Boolean).forEach(cn => {
            REF_ATTRS.forEach(([attr, role]) => {
              document.querySelectorAll("[" + attr + "='" + cn + "']").forEach(rEl => {
                if (rEl === n.el) return;
                const rn = wrapName(rEl); if (!rn) return;
                const r = addNode(rn, rEl.getAttribute("data-lc-id") || "", rEl, null);
                if (r.fresh) { r.fresh = false; r.dump = inspect(rEl); queue.push(r); }
                addEdge(r, n, role, false);
              });
            });
          });
        }
        if (n.id) REF_ATTRS.forEach(([attr, role]) => {
          document.querySelectorAll("[" + attr + "='" + n.id + "']").forEach(rEl => {
            const rn = wrapName(rEl); if (!rn) return;
            const r = addNode(rn, rEl.getAttribute("data-lc-id") || "", rEl, null);
            if (r.fresh) { r.fresh = false; r.dump = inspect(rEl); queue.push(r); }
            addEdge(r, n, role, false);
          });
        });
        /* named without an attribute (Michel, 2026-10-15): a cell's formula
           reads a part by its id, an avatar's script walks to it (at:) —
           both pipes are drawn from the part's side too */
        if (n.id) {
          const word = new RegExp("(^|[^.\\w])" + n.id.replace(/[^\w]/g, "\\$&") + "(?!\\w)");
          document.querySelectorAll(".lc-cell[data-expr]").forEach(c => {
            if (!word.test(c.getAttribute("data-expr") || "")) return;
            const r = addNode("Cell", "", c, null);
            if (r.fresh) { r.fresh = false; r.dump = inspect(c); queue.push(r); }
            addEdge(r, n, "reads", true);
          });
          const avs = window._lcAvatars || {}, find = window.lcAvatarResolve;
          if (find && n.el) Object.keys(avs).forEach(aid => {
            const av = avs[aid];
            if (!av || !av.host || av.host === n.el) return;
            /* THE GUIDE PERFORMING IS NOT A WIRE (Michel, 2026-11-04): while
               a tour runs, its node would drag every at: of the script into
               the scene — the teaser's flood over the whole page. The
               pointers are drawn again once the guide is idle. */
            if (av.playing) return;
            const lines = [].concat(av.script || [], av._tourScript || [],
              ...Object.values(av.stories || {}));
            if (!lines.some(l => l && l.at && find(String(l.at)) === n.el)) return;
            const r = addNode("Avatar", aid, av.host, null);
            if (r.fresh) { r.fresh = false; r.dump = inspect(av.host); queue.push(r); }
            addEdge(r, n, "points", true);
          });
        }
      }
      let pi = 0;
      const docked = [];
      nodes.forEach(n => {
        if (n === root) { n.panel = p0; return; }
        const p = panel(++pi);
        p.innerHTML = schematic(n.name, n.dump, badLinks(n.dump));
        p.classList.add("see");
        haunt(p);
        if (n.el && visible(n.el)) {
          const tr = n.el.getBoundingClientRect();
          placeGhost(p, tr);
        } else docked.push(n);   /* page-invisible (a dataset) → docked below */
        n.panel = p;
      });
      /* invisible sources dock ABOVE their users on the right margin — high
         enough that every drop pipe is long enough to carry its label, one
         column so the drops never collapse into each other (Michel,
         2026-08-18: "sources above the components who are using them") */
      if (docked.length) {
        let yTop = Infinity;
        nodes.forEach(n => {
          if (n.panel && docked.indexOf(n) < 0 && n.panel.style.display === "block")
            yTop = Math.min(yTop, n.panel.offsetTop);
        });
        if (!isFinite(yTop)) yTop = rect.top;
        /* ROOM ABOVE (2026-10-16): the sources dock above the top-most user,
           and the scene is the viewport — a user scrolled past the top
           (negative) or sitting near it left no room, so the source was
           clamped BELOW its user and its drop ran up (the Dataset page's
           first cluster, red on every pedia run since 2026-10-08). Make the
           room once: scroll up by what is missing and rebuild the scene. */
        const need = docked.reduce((s, n) => { n.panel.style.display = "block"; return s + n.panel.offsetHeight + 90; }, 8);
        if (yTop < need && !madeRoom && window.scrollY > 0) {
          madeRoom = true;
          window.scrollBy(0, -Math.min(window.scrollY, need - yTop));
          return buildScene(hit, data, shift);
        }
        const mx = window.innerWidth - 16;
        let y = yTop;
        /* GRAVITY (Michel, 2026-10-10: "query should be lower than the dataset —
           it's declared later and the data flows with the gravitation"): a
           docked node that reads another docked node sits BELOW it. Each one's
           depth is its chain of docked sources; the deepest is placed first,
           nearest the components, and the column climbs to the first source. */
        const depth = new Map();
        const depthOf = (n, seen) => {
          if (depth.has(n)) return depth.get(n);
          let d = 0;
          edges.forEach(eg => {
            if (eg.a === n && eg.b !== n && docked.indexOf(eg.b) >= 0 && !seen.has(eg.b))
              d = Math.max(d, 1 + depthOf(eg.b, new Set([...seen, n])));
          });
          depth.set(n, d);
          return d;
        };
        docked.forEach(n => depthOf(n, new Set()));
        docked.sort((m, n) => depth.get(n) - depth.get(m));
        /* A DERIVED SOURCE STEPS LEFT (Michel, 2026-10-11): a query that reads
           a dataset sits under it, indented, so the dataset's drop comes down
           and enters the query from the right — the flow drawn as it runs */
        const widest = Math.max(...docked.map(n => { n.panel.style.display = "block"; return n.panel.offsetWidth; }));
        docked.forEach(n => {
          const p = n.panel; p.style.display = "block";
          y -= p.offsetHeight + 90;            /* 90px of clear drop = label room */
          const indent = depth.get(n) ? Math.round(widest / 2) + 34 : 0;
          place(p, Math.max(8, mx - p.offsetWidth - indent), Math.max(8, y));
          n.docked = true;
        });
      }
      // ── de-overlap: separate each panel from already-placed ones along the
      //    axis of least penetration — a would-be vertical pile of a hub's
      //    panels spreads sideways into a row instead of one cramped column,
      //    which also un-stacks the pipes. The hovered panel is placed first
      //    and stays anchored; fitScene rescales after if the scene grew. ──
      const placedR = [], GAP = 12;
      nodes.forEach(n => {
        const p = n.panel;
        let x = p.offsetLeft, y = p.offsetTop;
        const w = p.offsetWidth, h = p.offsetHeight;
        let guard = 0, moved = true;
        while (moved && guard++ < 48) {
          moved = false;
          for (const q of placedR) {
            const ox = Math.min(x + w, q.x + q.w) - Math.max(x, q.x);   // horizontal overlap
            const oy = Math.min(y + h, q.y + q.h) - Math.max(y, q.y);   // vertical overlap
            if (ox > -GAP && oy > -GAP) {                               // closer than GAP on both axes
              if (ox < oy) { x += ox + GAP; p.style.left = x + "px"; }  // push along the tighter axis
              else { y += oy + GAP; p.style.top = y + "px"; }
              moved = true;
            }
          }
        }
        placedR.push({ x, y, w, h });
      });
      /* LANES (Michel, 2026-10-11): two pipes never run at one height — a
         horizontal run that would sit on another moves down a lane */
      let lanes = [];
      const LANE = 14;
      const lane = (y, lo, hi) => {
        let g = 0;
        while (g++ < 12 && lanes.some(v => Math.abs(v - y) < LANE)) y += LANE;
        if (hi != null && y > hi) { y = lo; g = 0; while (g++ < 12 && lanes.some(v => Math.abs(v - y) < LANE)) y += LANE; }
        lanes.push(y); return y;
      };
      /* PIPES READ THE GHOSTS' OWN BOXES (Michel, 2026-10-11: "where the
         pipes connect the ghosts") — scene coordinates, the very ones the
         ghosts were placed with, never the screen's; and a ghost that changes
         size after (a late font, an emoji) redraws its pipes */
      const drawPipes = () => {
      clearPipes(); lanes = [];
      edges.forEach(eg => {
        const r0 = box(eg.a.panel), r1 = box(eg.b.panel);
        const dockN = eg.b.docked ? eg.b : (eg.a.docked ? eg.a : null);
        if (dockN) {
          /* docked source → down its own column, one elbow, into the user's
             right edge; the label rides the vertical run where nothing
             covers it */
          const D = dockN === eg.a ? r0 : r1, T = dockN === eg.a ? r1 : r0;
          const sx = D.left + D.width / 2, sy = D.bottom,
                tx = T.right, ty = lane(T.top + Math.min(T.height / 2, 44), T.top + 12, T.bottom - 10);
          dropPipe(sx, sy, tx, ty);
          plabel(sx, sy + Math.max(24, (ty - sy) * 0.45), (eg.list ? "⦙ " : "") + disp(eg.role));
          return;
        }
        const e0 = edgePoint(r0, center(r1).x, center(r1).y);
        const e1 = edgePoint(r1, center(r0).x, center(r0).y);
        /* a level run (both ends at one height) takes a lane of its own */
        if (Math.abs(e0.y - e1.y) < 2) { const yl = lane(e0.y); e0.y = e1.y = yl; }
        pipe(e0.x, e0.y, e1.x, e1.y);
        plabel((e0.x + e1.x) / 2, (e0.y + e1.y) / 2, (eg.list ? "⦙ " : "") + disp(eg.role));
      });
      };
      drawPipes();
      redrawPipes = drawPipes;
      panels.forEach(p => sizeWatch && sizeWatch.observe(p));
      requestAnimationFrame(fitScene);                     // fit after browser lays out panels
    }
    function lensClip(hit, xy) {
      /* the loupe's ghost sits top-RIGHT like the reveal's — same corner,
         so lens → pipes never moves the ghost under the reader's eyes
         (Michel, 2026-08-18). The aperture follows the panel's REAL spot. */
      const p0 = panel(0);
      const px = p0.offsetLeft, py = p0.offsetTop;
      const clip = "circle(" + R + "px at " + (xy.x - px) + "px " + (xy.y - py) + "px)";
      p0.style.clipPath = p0.style.webkitClipPath = clip;
      ring.style.display = "block";
      ring.style.left = (xy.x - R) + "px"; ring.style.top = (xy.y - R) + "px";
    }
    function update(hit, xy, shift) {
      document.body.classList.add("lcx-on");
      const changed = !cur || cur.el !== hit.el;
      if (changed) { try { liveCache = inspect(hit.el); } catch (e) { liveCache = null; } }
      cur = hit; lastHit = hit; lastXY = xy;
      if (changed || shift !== lastShift) buildScene(hit, liveCache, shift);
      if (shift) ring.style.display = "none";
      else lensClip(hit, xy);
      lastShift = shift;
    }
    function show(e) {
      const hit = classAt(e.clientX, e.clientY);
      if (!hit) { hideAll(); return; }
      loadMP();
      update(hit, { x: e.clientX, y: e.clientY }, e.shiftKey);
    }

    /* while a tour HOLDS the reveal (lcxReveal below), a bare mouse move must
       not wipe the scene — without this guard the pipes died on the first
       pixel of pointer travel, so "show the pipes" showed nothing (2026-08-18) */
    let _hold = false;
    /* PINNED AFTER RELEASE (Michel, 2026-10-03: "I would like the pipes to
       stay visible after I release the keys so I can take screenshots").
       Letting go of ⌥ no longer wipes the scene: it stays, pinned, until the
       next click or tap anywhere, Esc, or a new ⌥-sweep replacing it. A
       screenshot chord is keys, not a click, so it leaves the pipes alone.
       Phones never used the keys (lcxTouchOn) and are untouched. */
    let _pinned = false;
    addEventListener("pointermove", e => {
      if (e.altKey) { _pinned = false; show(e); }
      else if (!_hold && !_pinned) hideAll();
    }, true);
    addEventListener("keyup", e => {
      if ((e.key === "Alt" || !e.altKey) && !_hold && cur) _pinned = true;
    });
    addEventListener("keydown", e => { if (e.key === "Escape" && _pinned) { _pinned = false; hideAll(); } });
    addEventListener("pointerdown", () => { if (_pinned) { _pinned = false; hideAll(); } }, true);
    addEventListener("blur", () => { if (!_pinned) hideAll(); });

    // ── Scripted reveal — the xray VERB's door (widgets.md) ──────────────────
    /* Resolve a subject the way the lens does, but from an ELEMENT instead of
       a pointer: the element itself, an ancestor, or — given nothing — the
       first visible wired component on the page. */
    function findSubject(el) {
      let n = el;
      while (n && n !== document.body) {
        if (n.classList) for (const [token, name] of WRAP)
          if (n.classList.contains(token)) return { el: n, name };
        n = n.parentElement;
      }
      for (const [token, name] of WRAP) {
        const all = document.querySelectorAll("." + token);
        for (const cand of all) {
          const r = cand.getBoundingClientRect();
          if (r.width > 0 && r.height > 0) return { el: cand, name };
        }
      }
      return null;
    }
    window.lcxSubject = el => { const h = findSubject(el || null); return h ? h.el : null; };
    /* The full pipelines scene, unprompted — exactly what a two-finger touch
       on the component would draw, held until the mode exits. */
    window.lcxReveal = function (el) {
      const hit = findSubject(el || null);
      if (!hit) return false;
      try { hit.el.scrollIntoView({ block: "center" }); } catch (e) {}
      loadMP();
      _hold = true;
      const r = hit.el.getBoundingClientRect();
      update(hit, { x: r.left + r.width / 2, y: r.top + r.height / 2 }, true);
      return true;
    };
    /* THE LOUPE ALONE (Michel, 2026-11-04: "the xray for 1 component (the
       loupe), then 2 with pipes"): the one-finger view, scripted — the ghost
       of one part under the ring, no pipes, held until the mode exits or a
       reveal follows. `do: xray, with: lens` (widgets.md). */
    window.lcxLens = function (el) {
      const hit = findSubject(el || null);
      if (!hit) return false;
      try { hit.el.scrollIntoView({ block: "center" }); } catch (e) {}
      loadMP();
      _hold = true;
      const r = hit.el.getBoundingClientRect();
      update(hit, { x: r.left + r.width / 2, y: r.top + r.height / 2 }, false);
      /* a hand holds the loupe over the ghost; a script has no hand, so the
         aperture opens on the ghost itself (its top, where the title is) */
      const p0 = panel(0);
      /* through update, not lensClip alone: a later refresh re-clips at the
         last point seen, so that point must be the ghost's */
      update(hit, { x: p0.offsetLeft + p0.offsetWidth / 2, y: p0.offsetTop + Math.min(p0.offsetHeight / 2, R - 20) }, false);
      return true;
    };

    // ── Touch x-ray mode (toggled from the slides FAB popup on touch devices) ──
    let _touchOn = false;
    window.lcxIsActive  = () => _touchOn;
    /* the parts in sight, as data: for the 🔍 lens of another screen (plugins/room.md). No second reading of
       the page — the same classes, the same live dump, the same 💣 as the scene above */
    window.lcxParts = async function () {
      await loadMP();
      const out = [], short = v => String(v == null ? "" : v).slice(0, 160);
      for (const [token, name] of WRAP) for (const el of document.getElementsByClassName(token)) {
        const r = el.getBoundingClientRect(), w = Math.min(innerWidth, r.right) - Math.max(0, r.left), h = Math.min(innerHeight, r.bottom) - Math.max(0, r.top);
        if (w < 24 || h < 16 || out.some(p => p.el === el) || el.closest("[data-no-lens]") || el.checkVisibility && !el.checkVisibility({ visibilityProperty: true, opacityProperty: true })) continue;
        const d = inspect(el) || {}, bad = badLinks(d), sp = MODEL[name] || {};
        out.push({ el, id: el.getAttribute("data-lc-id") || "", kind: name, icon: sp.icon || "", x: r.left, y: r.top, w: r.width, h: r.height,
          to: (d.links || []).map(l => ({ id: l.id, role: l.role, gone: bad.indexOf(l) >= 0 })),
          says: Object.entries(d.vals || {}).filter(e => e[1] !== "" && e[1] != null && e[1] !== "None" && !/^(exists|visible|reorder|resize|id|height|style)$/.test(e[0]) && !(e[0] === "measure" && e[1] === "count")).slice(0, 8).map(e => short(disp(e[0]) + " = " + e[1])),
          code: Object.entries(d.events || {}).filter(e => e[1]).map(e => String(e[1]).slice(0, 500)).join("\n") });
      }
      return out.map(({ el, ...p }) => p);
    };
    /* the two-finger pipelines gesture is invisible — teach it on entry,
       every time (a toast, not a modal: it fades on its own) */
    let _touchToast = null, _touchToastT = null;
    function touchHint() {
      if (!_touchToast) {
        _touchToast = document.createElement("div");
        _touchToast.id = "lcx-touch-hint";
        _touchToast.setAttribute("role", "status");
        _touchToast.style.cssText = "position:fixed;left:50%;bottom:76px;transform:translateX(-50%);" +
          "background:#111827;color:#fff;padding:0.6em 1.1em;border-radius:999px;font-size:0.85em;" +
          "z-index:10010;box-shadow:0 4px 16px rgba(0,0,0,0.25);transition:opacity 0.4s;white-space:nowrap";
        document.body.appendChild(_touchToast);
      }
      _touchToast.textContent = "🔬 Touch a part: one finger = its ghost 👻 · two fingers = pipelines";
      _touchToast.style.opacity = "1";
      _touchToast.style.display = "";
      clearTimeout(_touchToastT);
      _touchToastT = setTimeout(() => { if (_touchToast) _touchToast.style.opacity = "0"; }, 4500);
    }
    window.lcxTouchOn   = () => { _touchOn = true;  loadMP(); touchHint(); };
    window.lcxTouchOff  = () => { _touchOn = false; _hold = false; hideAll(); };

    // Let taps on the FAB, the popup, and the inline editor (dialog + gear)
    // through untouched — preventDefault here would block the editor's fields
    // from taking focus, and the FAB/gear from firing their own taps.
    /* interactive chrome the lens must NEVER swallow: the FAB, the mode
       popup, the inline editor — and the folder workbench's own controls
       (⚙️ gears, the card menu, ➕ New and the filter bar). A tap on a tool
       is a command, not an inspection (tablet gear bug, 2026-07-31). */
    const isFAB = e => e.target.closest && e.target.closest(
      '.lc-slides-fab, #lc-bl-popup, #lcx-edit, #lcx-gear, .lc-card-gear, .lc-folder-menu, .lc-card-filter, .lc-card-filter-chip');
    /* A finger that lands on nothing inspectable is SCROLLING, not asking.
       The lens used to swallow every touch on the page, so a phone in x-ray
       mode was frozen: you could inspect the part in front of you and never
       reach the next one. Margins, prose, whitespace — anywhere WRAP finds no
       component — stay the browser's to scroll. The verdict is taken once, at
       touchstart, and held for the whole gesture: a scroll that happens to
       drag across a datagrid must not turn into an inspection halfway. */
    /* A LINK IS A COMMAND, NOT A SPECIMEN — the gear ruling of 2026-07-31,
       one floor up. On a phone in x-ray, tapping a folder card inspected the
       card and swallowed the navigation, so the tree could not be walked:
       "I want to check the __quiz sub-folder … the lens steals my tap"
       (Michel, 2026-08-19). A ONE-finger tap on a link or a button now goes
       where it was aimed, and x-ray rides the URL (?xray=1), so the next
       page arrives still in x-ray and the walk continues under the lens.
       Nothing is lost for inspecting: TWO fingers over the same link still
       draw its pipelines, which is the gesture that asks about wiring
       anyway. */
    const isCommand = e => e.target.closest && e.target.closest(
      'a[href], button, summary, [role="button"], input, select, textarea');
    let _scrolling = false, _command = false;
    function showTouch(e) {
      if (!_touchOn || isFAB(e)) return;   // let FAB / editor taps through so focus + click fire
      const t = e.touches[0];
      if (!t) return;
      if (e.type === "touchstart") {
        _command = e.touches.length === 1 && !!isCommand(e);
        _scrolling = !classAt(t.clientX, t.clientY);
        if (_scrolling) hideAll();
      }
      if (_command) return;                /* aimed at a control: let it fire */
      if (_scrolling) return;              // this gesture belongs to the page
      e.preventDefault();
      const hit = classAt(t.clientX, t.clientY);
      if (!hit) { hideAll(); return; }
      update(hit, { x: t.clientX, y: t.clientY }, e.touches.length >= 2);
    }
    addEventListener("touchstart", showTouch, { passive: false, capture: true });
    addEventListener("touchmove",  showTouch, { passive: false, capture: true });
    addEventListener("touchend",   e => {
      if (_touchOn && !isFAB(e) && !_scrolling && !_command) e.preventDefault();
      _scrolling = false; _command = false;
    }, { passive: false });
  }
</script>
