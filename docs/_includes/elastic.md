{%- comment -%}
Elastic — THE elastic map engine (Michel, 2026-12-24, "Go elastic graph"): nodes push each
other apart, links pull, a node is dragged with a mouse or a finger. One copy, two users:
the .sitemap (pages and their links) and a grid's graph view (view="graph", rows as links).
Neither its own component nor a knob: a page never names it.

  var g = window.lcElastic(box, { height: 420, onNode: fn(node), onEdge: fn(edge) });
  g.set(nodes, edges)   nodes {id, title, inner, r, gy, cls, fill, stroke, tip (html), say}
                        edges {id, s, t (node ids), cls, tree, bend, label, width, color, say}
                        — called again with new rows, the nodes that stay glide from where they are
  g.light(nodeIds, edgeIds, dim)   the ones chosen; dim greys the rest
  g.only(nodeIds, {edgeId: {label, width}})   a moment of the map, for ▶ play; g.only() shows all
{%- endcomment -%}

<style>
.lc-sm-edge { stroke: #d1d5db; stroke-width: 1.5; fill: none; }
.lc-sm-head { fill: #9ca3af; stroke: none; }
.lc-sm-hit { stroke: transparent; stroke-width: 18; fill: none; pointer-events: stroke; }
.lc-sm-link[role] { cursor: pointer; outline: none; }
.lc-sm-link[role]:hover .lc-sm-edge, .lc-sm-link:focus-visible .lc-sm-edge { stroke: #0066cc; }
.lc-sm-link[role]:hover .lc-sm-head, .lc-sm-link:focus-visible .lc-sm-head { fill: #0066cc; }
.lc-sm-num { font: 700 12px/1 ui-sans-serif,system-ui,sans-serif; fill: #1f2937; text-anchor: middle; dominant-baseline: central; paint-order: stroke; stroke: #fafafa; stroke-width: 5px; stroke-linejoin: round; pointer-events: none; }
.lc-sm-node { outline: none; }
.lc-sm-node circle { fill: #fff; stroke: #9ca3af; stroke-width: 1.5; cursor: pointer; touch-action: none; }
.lc-sm-node circle:hover, .lc-sm-node:focus-visible circle { stroke: #0066cc; stroke-width: 2.5; }
.lc-sm-label { font: 11px/1.3 ui-sans-serif,system-ui,sans-serif; fill: #374151; text-anchor: middle; pointer-events: none; }
.lc-sm-lit .lc-sm-edge { stroke: #0066cc !important; }
.lc-sm-lit .lc-sm-head { fill: #0066cc !important; }
.lc-sm-lit .lc-sm-num { fill: #0b4f9e; }
.lc-sm-node.lc-sm-lit circle { stroke: #0066cc !important; stroke-width: 3; }
.lc-sm-dim { opacity: .22; }
.lc-sm-later { visibility: hidden; }
.lc-sm-tip { position: absolute; background: #1e1e2e; color: #cdd6f4; padding: .4em .7em; border-radius: 6px; font-size: .78em; line-height: 1.45; max-width: 200px; pointer-events: none; z-index: 10; opacity: 0; transition: opacity .15s; }
.lc-sm-tip.on { opacity: 1; }
</style>

<script>
(function () {
  if (window.lcElastic) return;
  var NS = "http://www.w3.org/2000/svg";
  function el(tag, cls, into) { var e = document.createElementNS(NS, tag); if (cls) e.setAttribute("class", cls); if (into) into.appendChild(e); return e; }

  window.lcElastic = function (box, opts) {
    var H = opts.height || 420, W = box.clientWidth || 640;
    var nodes = [], edges = [], at = {}, alpha = 1, raf = null;
    var calm = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    var tip = document.createElement("div"); tip.className = "lc-sm-tip"; box.appendChild(tip);
    var svg = el("svg", "", box); svg.setAttribute("height", H);
    var eLayer = el("g", "", svg), nLayer = el("g", "", svg), numLayer = el("g", "", svg);
    var frame = function () { svg.setAttribute("viewBox", "0 0 " + W + " " + H); };
    frame();

    /* ── the forces ── */
    function tick() {
      var REPEL = 4000, ATT = 0.045, REST = 130, DAMP = 0.80, cx = W / 2, cy = H / 2;
      alpha *= 0.984;
      for (var i = 0; i < nodes.length; i++) {
        for (var j = i + 1; j < nodes.length; j++) {
          var dx = (nodes[j].x - nodes[i].x) || 0.01, dy = (nodes[j].y - nodes[i].y) || 0.01;
          var d = Math.sqrt(dx * dx + dy * dy), f = REPEL / (d * d);
          var fx = f * dx / d, fy = f * dy / d;
          nodes[i].vx -= fx; nodes[i].vy -= fy; nodes[j].vx += fx; nodes[j].vy += fy;
        }
      }
      edges.forEach(function (e) {
        if (e.s === e.t || e.slack) return;
        var dx = e.t.x - e.s.x, dy = e.t.y - e.s.y;
        /* containment pulls harder and rests closer: a folder tree should
           read as clusters, with cross-links merely suggesting neighbours */
        var d = Math.sqrt(dx * dx + dy * dy) || 1;
        var f = ATT * (e.tree ? 1.9 : 0.8) * (d - (e.tree ? REST * 0.72 : REST));
        var fx = f * dx / d, fy = f * dy / d;
        if (!e.s.pin) { e.s.vx += fx; e.s.vy += fy; }
        if (!e.t.pin) { e.t.vx -= fx; e.t.vy -= fy; }
      });
      nodes.forEach(function (n) {
        if (n.pin) { n.vx = n.vy = 0; return; }
        /* gy: a node's own height, above (negative) or below the centre */
        var CEN = opts.gather ? 0.012 / alpha : 0.016;   /* gather: the pull to the centre never fades, a node with no link stays in sight */
        n.vx += (cx - n.x) * CEN * alpha; n.vy += (cy + (n.gy || 0) - n.y) * CEN * alpha;
        n.vx *= DAMP; n.vy *= DAMP;
        n.x = Math.max(n.r + 4, Math.min(W - n.r - 4, n.x + n.vx));
        n.y = Math.max(n.r + 4, Math.min(H - n.r - 18, n.y + n.vy));
      });
    }
    function loop() {
      if (calm) { for (var k = 0; k < 300; k++) tick(); alpha = 0; draw(); raf = null; return; }
      tick(); draw();
      raf = alpha > 0.008 ? requestAnimationFrame(loop) : null;
    }
    function wake(a) { alpha = Math.max(alpha, a); if (!raf) { if (calm) loop(); else raf = requestAnimationFrame(loop); } }

    /* ── the drawing ── */
    function draw() {
      edges.forEach(function (e) {
        var path, tx, ty, ux, uy, lx, ly, w = e.width || 1.5, hl = 6 + w * 1.6;
        if (e.s === e.t) {   /* a link to itself: a loop over the node */
          var x = e.s.x, y = e.s.y - e.s.r, up = 30 + Math.abs(e.bend || 0);
          tx = x + 7; ty = y - 1; ux = -0.35; uy = 0.94;
          path = "M" + (x - 7) + "," + y + " C" + (x - 26) + "," + (y - up) + " " + (x + 26) + "," + (y - up) + " " + (tx - ux * hl) + "," + (ty - uy * hl);
          lx = x; ly = y - up * 0.75;
        } else {
          var dx = e.t.x - e.s.x, dy = e.t.y - e.s.y, d = Math.sqrt(dx * dx + dy * dy) || 1, nx = dx / d, ny = dy / d;
          /* two links between the same nodes curve apart, so each one is seen */
          var b = 2 * (e.bend || 0), mx = (e.s.x + e.t.x) / 2 - ny * b, my = (e.s.y + e.t.y) / 2 + nx * b;
          var a0 = dir(e.s, mx, my), a1 = dir(e.t, mx, my);
          var sx = e.s.x + a0[0] * (e.s.r + 2), sy = e.s.y + a0[1] * (e.s.r + 2);
          tx = e.t.x + a1[0] * (e.t.r + 2); ty = e.t.y + a1[1] * (e.t.r + 2); ux = -a1[0]; uy = -a1[1];
          var ex = tx - ux * hl, ey = ty - uy * hl;
          path = "M" + sx + "," + sy + (b ? " Q" + mx + "," + my + " " : " L") + ex + "," + ey;
          lx = b ? (sx + 2 * mx + ex) / 4 : (sx + ex) / 2; ly = b ? (sy + 2 * my + ey) / 4 : (sy + ey) / 2;
        }
        e.line.setAttribute("d", path);
        if (e.hit) e.hit.setAttribute("d", path);
        var hw = 2.5 + w * 0.8, bx = tx - ux * hl * 1.05, by = ty - uy * hl * 1.05;
        e.head.setAttribute("d", "M" + tx + "," + ty + " L" + (bx - uy * hw) + "," + (by + ux * hw) + " L" + (bx + uy * hw) + "," + (by - ux * hw) + " z");
        if (e.num) { e.num.setAttribute("x", lx); e.num.setAttribute("y", ly); }
      });
      nodes.forEach(function (n) { n.g.setAttribute("transform", "translate(" + n.x + "," + n.y + ")"); });
    }
    function dir(n, x, y) { var dx = x - n.x, dy = y - n.y, d = Math.sqrt(dx * dx + dy * dy) || 1; return [dx / d, dy / d]; }

    function tipAt(ev) {
      var r = box.getBoundingClientRect(), x = ev.clientX - r.left + 14, y = ev.clientY - r.top + 14;
      if (x + 215 > W) x -= 225;
      tip.style.left = Math.max(2, x) + "px"; tip.style.top = y + "px";
    }
    function tips(g, thing) {
      g.addEventListener("pointerenter", function (ev) { if (ev.pointerType === "touch" || !thing.tip) return; tip.innerHTML = thing.tip; tip.classList.add("on"); tipAt(ev); });
      g.addEventListener("pointermove", tipAt);
      g.addEventListener("pointerleave", function () { tip.classList.remove("on"); });
    }
    function press(g, role, fn) {   /* a tap, or Enter and Space */
      g.setAttribute("tabindex", "0"); g.setAttribute("role", role);
      g.addEventListener("click", function (ev) { ev.stopPropagation(); fn(); });
      g.addEventListener("keydown", function (ev) { if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); fn(); } });
    }

    function makeNode(n) {
      n.g = el("g", "", nLayer);
      n.circle = el("circle", "", n.g);
      n.innerEl = el("text", "", n.g);
      n.innerEl.setAttribute("text-anchor", "middle"); n.innerEl.setAttribute("dominant-baseline", "central");
      n.innerEl.setAttribute("fill", "#374151"); n.innerEl.style.pointerEvents = "none";
      n.lbl = el("text", "lc-sm-label", n.g);
      /* THE DRAG, a mouse's or a finger's; one that moved is not a tap */
      var from = null, moved = false;
      n.circle.addEventListener("pointerdown", function (ev) {
        if (ev.button) return;
        from = { x: ev.clientX, y: ev.clientY, nx: n.x, ny: n.y }; moved = false;
        try { n.circle.setPointerCapture(ev.pointerId); } catch (e) {}
      });
      n.circle.addEventListener("pointermove", function (ev) {
        if (!from) return;
        var dx = ev.clientX - from.x, dy = ev.clientY - from.y;
        if (!moved && Math.abs(dx) + Math.abs(dy) < 5) return;
        moved = true; n.pin = true; tip.classList.remove("on");
        n.x = Math.max(n.r + 4, Math.min(W - n.r - 4, from.nx + dx));
        n.y = Math.max(n.r + 4, Math.min(H - n.r - 18, from.ny + dy));
        wake(0.25);
      });
      ["pointerup", "pointercancel"].forEach(function (t) { n.circle.addEventListener(t, function () { from = null; n.pin = false; }); });
      n.g.addEventListener("click", function (ev) { if (moved) { moved = false; ev.stopImmediatePropagation(); } });
      if (opts.onNode) press(n.g, opts.nodeRole || "button", function () { opts.onNode(n); });
      tips(n.g, n);
    }
    function dressNode(n) {
      n.g.setAttribute("class", "lc-sm-node" + (n.cls ? " " + n.cls : ""));
      n.g.setAttribute("data-node", n.id);
      if (opts.onNode) n.g.setAttribute("aria-label", n.say || n.title);
      n.circle.setAttribute("r", n.r);
      n.circle.style.fill = n.fill || ""; n.circle.style.stroke = n.stroke || "";
      n.innerEl.setAttribute("font-size", n.inner ? Math.round(n.r) + "px" : "9px");
      n.innerEl.textContent = n.inner || n.title.replace(/[^\p{L}\p{N}]/gu, "").substring(0, 2).toUpperCase();
      n.lbl.setAttribute("dy", n.r + 13);
      n.lbl.textContent = n.title.length > 17 ? n.title.substring(0, 15) + "…" : n.title;
    }
    function makeEdge(e) {
      e.g = el("g", "lc-sm-link", eLayer);
      e.line = el("path", "lc-sm-edge" + (e.cls ? " " + e.cls : ""), e.g);
      e.head = el("path", "lc-sm-head", e.g);
      e.g.setAttribute("data-from", e.s.id); e.g.setAttribute("data-to", e.t.id);
      if (e.width) e.line.style.strokeWidth = e.width;
      if (e.color) { e.line.style.stroke = e.color; e.head.style.fill = e.color; }
      if (e.label != null && e.label !== "") { e.num = el("text", "lc-sm-num", numLayer); e.num.textContent = e.label; }
      if (opts.onEdge) {
        e.hit = el("path", "lc-sm-hit", e.g);
        e.g.setAttribute("aria-label", e.say || "");
        press(e.g, "button", function () { opts.onEdge(e); });
      }
      if (e.tip) tips(e.g, e);
    }

    var api = {
      box: box,
      set: function (ns, es) {
        var first = !nodes.length, keep = {};
        nodes = ns.map(function (d) {
          var n = at[d.id];
          if (!n) {
            n = { id: d.id, vx: 0, vy: 0, pin: false };
            /* a newcomer starts by a neighbour already there, else near the centre */
            var by = es.filter(function (e) { return (e.s === d.id && at[e.t]) || (e.t === d.id && at[e.s]); })[0];
            var o = by && (at[by.s] || at[by.t]);
            n.x = (o ? o.x : W / 2) + (Math.random() - 0.5) * (o ? 60 : 180);
            n.y = (o ? o.y : H / 2) + (Math.random() - 0.5) * (o ? 60 : 180);
          }
          ["title", "inner", "cls", "fill", "stroke", "tip", "say", "gy", "data"].forEach(function (k) { n[k] = d[k]; });
          n.r = d.r || 12;
          if (!n.g) makeNode(n);
          dressNode(n);
          keep[n.id] = n; return n;
        });
        Object.keys(at).forEach(function (id) { if (!keep[id]) at[id].g.remove(); });
        at = keep;
        eLayer.textContent = ""; numLayer.textContent = "";
        var pulls = {};
        edges = es.filter(function (d) { return at[d.s] && at[d.t]; }).map(function (d) {
          var e = {}; Object.keys(d).forEach(function (k) { e[k] = d[k]; });
          e.s = at[d.s]; e.t = at[d.t];
          /* twenty links one by one pull like one: the pair keeps its distance */
          if (opts.onePull) { var p = [d.s, d.t].sort().join("\u0001"); e.slack = !!pulls[p]; pulls[p] = 1; }
          makeEdge(e); return e;
        });
        tip.classList.remove("on");
        draw();
        wake(first ? 1 : 0.5);
      },
      light: function (nIds, eIds, dim) {
        nodes.forEach(function (n) { var on = nIds.indexOf(n.id) >= 0; n.g.classList.toggle("lc-sm-lit", on); n.g.classList.toggle("lc-sm-dim", !!dim && !on); });
        edges.forEach(function (e) {
          var on = eIds.indexOf(e.id) >= 0;
          e.g.classList.toggle("lc-sm-lit", on); e.g.classList.toggle("lc-sm-dim", !!dim && !on);
          if (e.num) { e.num.classList.toggle("lc-sm-dim", !!dim && !on); }
        });
      },
      /* ▶ only these, everything staying where it is: nodeIds, and {edge id: {label, width}}; no argument shows all */
      only: function (nIds, es) {
        nodes.forEach(function (n) { n.g.classList.toggle("lc-sm-later", !!nIds && nIds.indexOf(n.id) < 0); });
        edges.forEach(function (e) {
          var on = es ? es[e.id] : { label: e.label, width: e.full || e.width };
          e.full = e.full || e.width;
          e.g.classList.toggle("lc-sm-later", !on);
          if (e.num) { e.num.classList.toggle("lc-sm-later", !on); if (on) e.num.textContent = on.label; }
          if (on) { e.width = on.width; e.line.style.strokeWidth = on.width; }
        });
        draw();
      },
      resting: function () { return !raf; },
      /* a new height (the grid's grip under its graph, 2026-12-25): the nodes
         spread into it, as they do into a new width */
      height: function (h) { h = Math.max(120, Math.round(h)); if (h === H) return; H = h; svg.setAttribute("height", H); frame(); wake(0.4); }
    };
    if (opts.onBack) svg.addEventListener("click", opts.onBack);
    new ResizeObserver(function () {
      var w = box.clientWidth; if (!w || w === W) return;
      W = w; frame(); wake(0.4);
    }).observe(box);
    box._lcElastic = api;
    return api;
  };
})();
</script>
