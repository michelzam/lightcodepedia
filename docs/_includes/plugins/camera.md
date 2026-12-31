{%- comment -%}
📷 Camera — a second pad tool, PUBLIC since 2026-12-03 (Michel: "go camera to Canvas too"). Reading by colour on a green or grey plate (the plate is a
setting); 📸 Shot fills a proposal on the side, and only what is taken from it is laid on the pad.
Older notes below (round 4f, Michel, 2026-11-30: "go 4e and f"; advised the
same day: "a second private pad tool, live video with labels; objects named by the learner, by voice
too; printable … labels; all in the browser").

The laptop's own camera looks at the table. Each brick (or any object) carries a printed TAG — a
small black-and-white square (ArUco, js-aruco2, MIT): many are read at once in every browser, at a
few centimetres, where a QR reader sees one at a time and Safari has none built in. On the video,
each tag wears its name; an unknown one wears "?" and is named by typing or by voice (🎤, where the
browser has speech recognition). Names are kept in this browser.

⤓ Lay on the board reads the table as the board reads the text: top to bottom, rows of tags
side by side = beside. It goes through the bricks' one door (window.lcBricksLay): a name finds its
brick (id, words, kind) or adds one of that kind; only what the camera sees moves. "Follow" lays
again whenever the table has been still for a moment — never while the pad's text has the focus
(the keyboard is never interrupted).

Frames never leave the browser and are never kept. Switched on by tools="…, camera".
📱 A PHONE AS THE CAMERA (Michel, 2026-12-26: "Could we use a smartphone to interact with the legos
camera mdpad instead of the laptop?" → "go build the phone-to-laptop link"): 📱 Phone shows a QR; the
phone that scans it opens /phone, this same tool with the pad elsewhere: its ⤓ is 📲 Send to the
laptop. Only the rows of brick names travel, never the picture, over the site's own realtime door
(_data/visits_door.yml: a broadcast, nothing is stored); the QR's code is random, one per press, and
stays after the # (no server log sees it). Press 📱 again, or close the tool: the link is cut.
Travels to pedia beside bricks (the layout includes it outside the lab-only block).
{%- endcomment -%}
<style>
.lc-cam { font-size: .92em; display: flex; flex-direction: column; gap: 8px; }
.lc-cam-bar { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }
.lc-cam-bar button, .lc-cam-bar label.lc-cam-file { font: inherit; font-size: .85em; padding: 3px 10px; border-radius: 12px; border: 1px solid #2e7d32; background: #fff; color: #1b5e20; cursor: pointer; }
.lc-cam-bar button[aria-pressed="true"] { background: #2e7d32; color: #fff; }
.lc-cam-bar input[type=file] { display: none; }
.lc-cam-stage { position: relative; max-width: 640px; background: #1c1917; border-radius: 8px; overflow: hidden; min-height: 60px; }
.lc-cam-stage canvas { display: block; width: 100%; height: auto; }
.lc-cam-stage video { display: none; }
.lc-cam-empty { color: #d6d3d1; padding: 14px; font-size: .9em; }
.lc-cam-tags { display: flex; flex-wrap: wrap; gap: 6px; }
.lc-cam-tag { display: inline-flex; align-items: center; gap: 4px; border: 1px solid #d0d7de; border-radius: 10px; padding: 2px 6px; background: #fff; }
.lc-cam-tag b { font-variant-numeric: tabular-nums; }
.lc-cam-tag input { font: inherit; font-size: .85em; width: 8em; border: 1px solid #e5e7eb; border-radius: 6px; padding: 1px 4px; }
.lc-cam-tag[data-unknown] { border-color: #d97706; background: #fffbeb; }
.lc-cam-tag button { font: inherit; border: 0; background: none; cursor: pointer; padding: 0 2px; }
.lc-cam-note { color: #57606a; font-size: .85em; margin: 0; }
.lc-cam-main { display: flex; gap: 10px; align-items: flex-start; flex-wrap: wrap; }
/* side by side (Michel: "the photo with the reconnaissance on the left and the proposed layout on the
   right"): the picture takes the room, the proposal keeps its column; under one another only on a phone */
.lc-cam-main .lc-cam-stage { flex: 1 1 260px; min-width: 0; }
.lc-cam-stage[data-frozen]::after { content: "📸 frozen — ▶ Live to go back"; position: absolute; left: 8px; bottom: 8px; font-size: .78em; color: #fff; background: rgba(43,26,14,.8); padding: 2px 8px; border-radius: 10px; }
.lc-cam-buffer { flex: 0 0 200px; border: 1px dashed #6b4226; border-radius: 8px; padding: 8px; background: #fffaf2; display: flex; flex-direction: column; gap: 6px; }
.lc-cam-rows { display: flex; flex-direction: column; gap: 4px; }
.lc-cam-row { display: flex; gap: 4px; }
.lc-cam-chip { flex: 1 1 0; display: flex; align-items: center; justify-content: space-between; gap: 4px; font-size: .82em; border: 1px solid rgba(60,40,20,.45); border-radius: 4px; padding: 3px 4px 3px 6px; color: #1c1917; box-shadow: inset 0 -3px 0 rgba(0,0,0,.18); }
.lc-cam-chip-x { font: inherit; border: 0; background: rgba(255,255,255,.6); border-radius: 3px; cursor: pointer; padding: 0 5px; line-height: 1.3; }
.lc-cam-chip-x:hover { background: #fff; }
.lc-cam-phone { flex: 0 0 200px; border: 1px dashed #2e7d32; border-radius: 8px; padding: 8px; background: #f6fbf6; display: flex; flex-direction: column; gap: 6px; }
.lc-cam-qr { background: #fff; padding: 8px; width: 176px; }
.lc-cam-phone p { margin: 0; font-size: .85em; }
.lc-cam-away { max-width: 640px; margin: 0 auto 2em; }
.lc-cam-away .lc-cam-bar button, .lc-cam-away .lc-cam-bar label.lc-cam-file { font-size: 1em; padding: 9px 14px; border-radius: 20px; }
.lc-cam-away .lc-cam-buffer { flex: 1 1 100%; }
.lc-cam-away .lc-cam-chip { font-size: 1em; padding: 8px; }
.lc-cam-away .lc-cam-chip-x { padding: 6px 12px; }
.lc-cam [hidden] { display: none !important; }   /* a panel's own display: flex must not beat hidden */
.lc-cam-hint { color: #57606a; font-size: .78em; margin: 0; }
.lc-cam-plate select { font: inherit; }
.lc-cam-plan { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: .82em; color: #374151; white-space: pre; }
</style>
<script>
(function () {
  if (window._lcCameraReady) return; window._lcCameraReady = true;
  var LIB = "https://cdn.jsdelivr.net/npm/js-aruco2@2.0.0/src/";
  var libQ = null;
  function loadLib() {
    if (window.AR && window.AR.Detector) return Promise.resolve();
    if (libQ) return libQ;
    libQ = ["cv.js", "aruco.js"].reduce(function (p, f) {
      return p.then(function () { return new Promise(function (ok, ko) {
        var s = document.createElement("script"); s.src = LIB + f; s.onload = ok; s.onerror = function () { libQ = null; ko(new Error("the tag reader did not load")); };
        document.head.appendChild(s);
      }); });
    }, Promise.resolve());
    return libQ;
  }
  /* the printed sheet's first tags carry a kind; the rest wait for a name */
  var DEFAULTS = { 1: "title", 2: "text", 3: "grid", 4: "chart", 5: "map", 6: "form" };
  var KEY = "lc_camera_names";
  function names() { var n = {}; try { n = JSON.parse(localStorage.getItem(KEY) || "{}") || {}; } catch (e) {} return n; }
  function nameOf(id) { var n = names(); return n[id] != null ? n[id] : (DEFAULTS[id] || ""); }
  function setName(id, v) { var n = names(); n[id] = String(v || "").trim().toLowerCase(); try { localStorage.setItem(KEY, JSON.stringify(n)); } catch (e) {} }
  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }

  /* THE TABLE, READ AS THE BOARD READS THE TEXT: tags sorted top to bottom; a tag whose centre is
     lower than the row's first by more than half a tag starts a new row; a row reads left to right */
  function rowsOf(marks) {
    var ms = marks.map(function (m) {
      if (m.blob) return m;   /* a colour brick already knows its centre and its height */
      var cx = 0, cy = 0, s = 0, c = m.corners;
      c.forEach(function (p) { cx += p.x / 4; cy += p.y / 4; });
      s = (Math.hypot(c[0].x - c[1].x, c[0].y - c[1].y) + Math.hypot(c[1].x - c[2].x, c[1].y - c[2].y)) / 2;
      return { id: m.id, cx: cx, cy: cy, s: s };
    }).sort(function (a, b) { return a.cy - b.cy; });
    var rows = [];
    ms.forEach(function (m) {
      var r = rows[rows.length - 1];
      if (r && m.cy - r[0].cy < r[0].s * 0.6) r.push(m); else rows.push([m]);
    });
    return rows.map(function (r) { return r.sort(function (a, b) { return a.cx - b.cx; }); });
  }

  /* COLOURED BRICKS ON THE GREEN PLATE, NO TAGS (Michel, 2026-11-30: "can you use colored lego
     parts (instead of tags) on the green board?" → "go camera, see example for the board" — his
     photo, docs/lab/bricks_plate.jpg). The frame is read small (160 px wide); each pixel is a class:
     the table and shadows (dark), the plate (green), a neutral brick (white or grey — under warm
     light a white tile reads cream, so "neutral" is any pixel under 45 % saturation), or a colour by
     its hue. The plate's box is the green's; bricks are the coloured regions over it (a brick may
     overhang the plate). A region smaller than 2 % of the plate is a speck (a stud's shadow). Colour
     → kind is the board's own legend. Two same-coloured bricks that touch read as one region twice
     as tall: it is cut in two by the other bricks' height. */
  /* THE PLATE IS A SETTING (Michel, 2026-11-30, a photo of a big grey baseplate: "plate can also be
     gray: make a config for that"). Green plate: grey bricks are data, a warm lamp's cream counts as
     white (neutral under 45 % saturation). Grey plate: the plate is the neutral mid-tone, so neutral
     is stricter (under 18 %), white only when very bright, and GREEN bricks take grey's role — data. */
  var PLATES = {
    green: { plate: "G", neutral: 0.45, white: 0.8, kinds: { W: "text", g: "data", O: "grid", Y: "form", R: "chart", B: "map", P: "part" } },
    grey:  { plate: "g", neutral: 0.18, white: 0.9, kinds: { W: "text", G: "data", O: "grid", Y: "form", R: "chart", B: "map", P: "part" } }
  };
  function pixelClass(r, g, b, cfg) {
    var mx = Math.max(r, g, b), mn = Math.min(r, g, b), V = mx / 255, S = mx ? (mx - mn) / mx : 0, H = 0, d = mx - mn;
    if (V < 0.25) return "";   /* the table and the shadows, however tinted */
    if (S < cfg.neutral) return V > cfg.white ? "W" : (V > 0.35 ? "g" : "");
    if (d) { H = mx === r ? ((g - b) / d) % 6 : mx === g ? (b - r) / d + 2 : (r - g) / d + 4; H *= 60; if (H < 0) H += 360; }
    if (H >= 62 && H <= 165) return "G";   /* a green plate under a warm lamp drifts to ~70; yellow bricks sit near 45 */
    if (H < 8 || H >= 340) return "R";
    if (H < 30) return "O";
    if (H < 62) return "Y";
    if (H >= 190 && H <= 255) return "B";
    if (H > 255 && H < 340) return "P";
    return "";
  }
  function regions(cls, cw, ch, x0, x1, y0, y1, keep) {
    var seenAt = new Uint8Array(cw * ch), out = [];
    for (var y = y0; y <= y1; y++) for (var x = x0; x <= x1; x++) {
      var k = cls[y * cw + x];
      if (!k || !keep(k) || seenAt[y * cw + x]) continue;
      var stack = [y * cw + x], n = 0, bx0 = x, bx1 = x, by0 = y, by1 = y; seenAt[y * cw + x] = 1;
      while (stack.length) {
        var q = stack.pop(), qx = q % cw, qy = (q - qx) / cw; n++;
        if (qx < bx0) bx0 = qx; if (qx > bx1) bx1 = qx; if (qy < by0) by0 = qy; if (qy > by1) by1 = qy;
        if (qx > x0 && !seenAt[q - 1] && cls[q - 1] === k) { seenAt[q - 1] = 1; stack.push(q - 1); }
        if (qx < x1 && !seenAt[q + 1] && cls[q + 1] === k) { seenAt[q + 1] = 1; stack.push(q + 1); }
        if (qy > y0 && !seenAt[q - cw] && cls[q - cw] === k) { seenAt[q - cw] = 1; stack.push(q - cw); }
        if (qy < y1 && !seenAt[q + cw] && cls[q + cw] === k) { seenAt[q + cw] = 1; stack.push(q + cw); }
      }
      out.push({ k: k, n: n, x0: bx0, x1: bx1, y0: by0, y1: by1 });
    }
    return out;
  }
  /* THE READING WINDOW (Michel, 2026-12-03: "limit the window where the recognition happen, to avoid
     scanning ceiling, and other things in the background" — "+ drag-a-window fallback"): win, when
     given, is a box of the picture as fractions {x, y, w, h}; nothing outside it is read */
  function colourBricks(img, W, Hh, plateName, win) {
    var cfg = PLATES[plateName] || PLATES.green;
    var cw = 240, sc = W / cw, ch = Math.max(1, Math.round(Hh / sc)), cls = new Array(cw * ch), d = img.data;
    var wx0 = win ? Math.floor(win.x * cw) : 0, wx1 = win ? Math.ceil((win.x + win.w) * cw) : cw, wy0 = win ? Math.floor(win.y * ch) : 0, wy1 = win ? Math.ceil((win.y + win.h) * ch) : ch;
    for (var y = 0; y < ch; y++) for (var x = 0; x < cw; x++) {
      if (x < wx0 || x >= wx1 || y < wy0 || y >= wy1) { cls[y * cw + x] = ""; continue; }
      var px = (Math.min(Hh - 1, Math.round(y * sc + sc / 2)) * W + Math.min(W - 1, Math.round(x * sc + sc / 2))) * 4;
      cls[y * cw + x] = pixelClass(d[px], d[px + 1], d[px + 2], cfg);
    }
    /* the plate: the largest region of its colour */
    var plates = regions(cls, cw, ch, 0, cw - 1, 0, ch - 1, function (k) { return k === cfg.plate; }).sort(function (a, b) { return b.n - a.n; });
    var P = plates[0];
    if (!P || P.n < cw * ch * 0.04) return { plate: null, bricks: [] };
    /* bricks laid across a narrow plate cut its colour in two (Michel's photo: a green strip left and
       right of a column of bricks): the plate is every large piece of its colour, together */
    P = { n: P.n, x0: P.x0, x1: P.x1, y0: P.y0, y1: P.y1 };
    plates.slice(1).forEach(function (q) { if (q.n >= plates[0].n * 0.2) { P.n += q.n; P.x0 = Math.min(P.x0, q.x0); P.x1 = Math.max(P.x1, q.x1); P.y0 = Math.min(P.y0, q.y0); P.y1 = Math.max(P.y1, q.y1); } });
    var pw = P.x1 - P.x0 + 1, ph = P.y1 - P.y0 + 1, ex = Math.round(pw * 0.08), ey = Math.round(ph * 0.08);
    var X0 = Math.max(0, P.x0 - ex), X1 = Math.min(cw - 1, P.x1 + ex), Y0 = Math.max(0, P.y0 - ey), Y1 = Math.min(ch - 1, P.y1 + ey);
    var minArea = Math.max(P.n * 0.003, 12);
    /* bricks: regions of the other colours over the plate; one touching the picture's edge is the room, not a brick */
    var blobs = regions(cls, cw, ch, X0, X1, Y0, Y1, function (k) { return k !== cfg.plate && !!cfg.kinds[k]; })
      .filter(function (b) { return b.n >= minArea && b.x0 > 0 && b.y0 > 0 && b.x1 < cw - 1 && b.y1 < ch - 1; });
    /* a speck (a stud's shadow, a glint) is small next to the bricks themselves: under a quarter of the
       typical brick, it goes */
    var areas = blobs.map(function (b) { return b.n; }).sort(function (a, b) { return b - a; }), typical = areas[Math.floor((areas.length - 1) / 3)] || 0;
    blobs = blobs.filter(function (b) { return b.n >= typical * 0.25; });
    /* ONLY WHAT STANDS ON THE PLATE (Michel, 2026-12-03, his live shot: his head beside the plate and
       his fingers holding it read as four and two "data"): a brick is surrounded by the plate — around
       its box, most cells are the plate's (or another brick's colour); a head, a hand, a lamp beside
       the plate are surrounded by the room. */
    function ringOf(b, near) {
      var r = Math.max(2, Math.round(Math.min(b.x1 - b.x0, b.y1 - b.y0) * 0.3)), on = 0, all = 0;
      for (var y = b.y0 - r; y <= b.y1 + r; y++) for (var x = b.x0 - r; x <= b.x1 + r; x++) {
        if (x >= b.x0 && x <= b.x1 && y >= b.y0 && y <= b.y1) continue;
        if (x < 0 || y < 0 || x >= cw || y >= ch) continue;
        var k = cls[y * cw + x];
        if (!k) continue;   /* the dark table (or what the window leaves out) says nothing: a title at the plate's top edge has the table above it (Michel's first photo) */
        all++;
        if (k === cfg.plate || (k !== b.k && "OYRBP".indexOf(k) >= 0) ||
            near.some(function (o) { return o !== b && x >= o.x0 && x <= o.x1 && y >= o.y0 && y <= o.y1; })) on++;
      }
      return all ? on / all : 0;
    }
    /* first the bricks clearly on the plate; then one that touches them (the title over a grey brick)
       counts its neighbours as plate */
    var sure = blobs.filter(function (b) { return ringOf(b, []) >= 0.5; });
    blobs = blobs.filter(function (b) { return sure.indexOf(b) >= 0 || ringOf(b, sure) >= 0.5; });
    /* same-coloured bricks that touch: a region far taller than its peers is cut */
    var hs = blobs.map(function (b) { return b.y1 - b.y0 + 1; }).sort(function (a, b) { return a - b; }), med = hs[Math.floor(hs.length / 2)] || 1;
    var out = [];
    blobs.forEach(function (b) {
      var hgt = b.y1 - b.y0 + 1, parts = Math.max(1, Math.round(hgt / med));
      for (var i = 0; i < parts; i++) {
        var y0 = b.y0 + hgt * i / parts, y1 = b.y0 + hgt * (i + 1) / parts;
        out.push({ blob: true, k: b.k, kind: cfg.kinds[b.k] || "", x: b.x0 * sc, y: y0 * sc, w: (b.x1 - b.x0 + 1) * sc, h: (y1 - y0) * sc,
                   cx: (b.x0 + b.x1 + 1) / 2 * sc, cy: (y0 + y1) / 2 * sc, s: (y1 - y0) * sc });
      }
    });
    /* white: the first brick on the plate is the page's title, the others are texts */
    var top = out.filter(function (b) { return b.k === "W"; }).sort(function (a, b) { return a.cy - b.cy; })[0];
    if (top && out.every(function (b) { return b.cy >= top.cy - b.s / 2; })) top.kind = "title";
    return { plate: { x: P.x0 * sc, y: P.y0 * sc, w: pw * sc, h: ph * sc }, bricks: out };
  }
  window.lcBricksColours = colourBricks;   /* a check reads the same reading */

  /* THE LINK, phone ↔ pad: one topic of the realtime door, named by the QR's random code. Four words
     travel: hello (the phone is there), here (the pad is), lay (rows of names, numbered), laid (its
     answer). A dropped line comes back by itself and says hello again. */
  var DOOR = { url: {{ site.data.visits_door.url | default: "" | jsonify }}, key: {{ site.data.visits_door.key | default: "" | jsonify }} };
  function newCode() { var a = new Uint8Array(16); crypto.getRandomValues(a); return [].map.call(a, function (b) { return ("0" + b.toString(16)).slice(-2); }).join(""); }
  /* room.md takes the same link under another name; quiet: it says nothing by itself */
  function link(code, who, hear, state, name, quiet) {
    var ws = null, beat = 0, again = 0, tries = 0, ref = 0, shut = false, topic = "realtime:lc-" + (name || "cam") + "-" + code, up = false;
    function put(t, ev, payload) { try { if (ws && ws.readyState === 1) { ws.send(JSON.stringify({ topic: t, event: ev, payload: payload, ref: String(++ref) })); return true; } } catch (e) {} return false; }
    function send(msg) { msg.from = who; return up && put(topic, "broadcast", { type: "broadcast", event: "cam", payload: msg }); }
    function open() {
      if (shut || ws) return;
      var w; try { w = new WebSocket(DOOR.url.replace(/^http/, "ws") + "/realtime/v1/websocket?apikey=" + encodeURIComponent(DOOR.key) + "&vsn=1.0.0"); } catch (e) { again = setTimeout(open, 5000); return; }
      ws = w;
      w.onopen = function () {
        put(topic, "phx_join", { config: { broadcast: { self: false }, presence: { key: "" }, postgres_changes: [], private: false } });
        clearInterval(beat); beat = setInterval(function () { put("phoenix", "heartbeat", {}); }, 25000);
      };
      w.onmessage = function (m) {
        var f; try { f = JSON.parse(m.data); } catch (e) { return; }
        if (f.topic !== topic) return;
        if (f.event === "phx_reply" && !up) {
          if (f.payload && f.payload.status === "ok") { up = true; tries = 0; state(true); if (!quiet) send({ t: who === "pad" ? "here" : "hello" }); }
          else w.close();   /* refused: it is asked again, a little later each time */
        } else if (f.event === "broadcast") { var p = f.payload && f.payload.payload; if (p && p.from !== who) hear(p); }
      };
      w.onclose = w.onerror = function () {
        if (ws !== w) return;
        ws = null; up = false; clearInterval(beat); if (shut) return;
        state(false); tries++; again = setTimeout(open, Math.min(15000, 500 * Math.pow(2, Math.min(tries, 5))));
      };
    }
    open();
    return { code: code, send: send, close: function () { if (!quiet) send({ t: "bye" }); shut = true; clearTimeout(again); clearInterval(beat); try { if (ws) ws.close(); } catch (e) {} ws = null; } };
  }
  /* one message to a topic nobody here has joined: the sender hears nothing back, and none of the others' */
  function post(code, name, msg) {
    return fetch(DOOR.url + "/realtime/v1/api/broadcast", { method: "POST", headers: { apikey: DOOR.key, "content-type": "application/json" },
      body: JSON.stringify({ messages: [{ topic: "lc-" + name + "-" + code, event: name, payload: msg, private: false }] }) }).then(function (r) { if (!r.ok) throw new Error("HTTP " + r.status); });
  }
  window.lcLink = { join: link, post: post, code: newCode, tags: loadLib, door: !!DOOR.url };
  /* what comes over the link is names, nothing else: short words, at most 40 rows of 8 */
  function cleanRows(rows) {
    return (Array.isArray(rows) ? rows : []).slice(0, 40).map(function (r) {
      return (Array.isArray(r) ? r : []).slice(0, 8).map(function (n) { return String(n == null ? "" : n).trim().slice(0, 60); }).filter(Boolean);
    }).filter(function (r) { return r.length; });
  }
  function phoneUrl(code) {
    var o = /^http/.test(location.origin) ? location.origin + {{ "/phone" | relative_url | jsonify }} : {{ "/phone" | absolute_url | jsonify }};
    return o + "?focus=1&up=0#code=" + code;
  }

  /* away = the link's code, on the phone: the same tool, its pad on the laptop */
  function tool(host, sec, away) {
    if (host._lcCameraTeardown) host._lcCameraTeardown();
    var root = document.createElement("div"); root.className = "lc-cam";
    root.innerHTML =
      "<div class='lc-cam-bar'>" +
        "<button type='button' data-cam aria-pressed='false'>📷 Camera</button>" +
        "<button type='button' data-mode aria-pressed='true' title='Read the bricks by their colour on the green plate — or by printed tags'>🎨 Colours</button>" +
        "<label class='lc-cam-file'>🖼 A photo…<input type='file' accept='image/*' data-photo></label>" +
        "<button type='button' data-shot aria-pressed='false' title='Freeze the picture, find the bricks on it, propose them on the side — again for live'>📸 Shot</button>" +
        "<label class='lc-cam-plate' title='The plate the bricks stand on'>plate <select data-plate><option value='green'>🟩 green</option><option value='grey'>⬜ grey</option></select></label>" +
        "<button type='button' data-phone aria-pressed='false' title='Use a phone as the camera: scan the code, its shots land on this pad — again to cut the link'>📱 Phone</button>" +
        "<button type='button' data-print>🖨 Print tags</button>" +
        "<button type='button' data-win hidden title='Read the whole picture again'>▭ Whole picture</button>" +
      "</div>" +
      "<div class='lc-cam-main'><div class='lc-cam-stage'><video playsinline muted></video><canvas></canvas><p class='lc-cam-empty'>Lay the bricks on the plate, 📷 Camera, then 📸 Shot (or 🖼 a photo of them).</p></div>" +
      /* THE PROPOSAL (Michel, 2026-11-30: "lay on the board should first take a shot (with a button), then
         show a preview layout on the side, as a buffer from where the designer can choose or not to add
         on the pad"): the shot's bricks, in the page's order; each one taken or left out by a tap */
      "<aside class='lc-cam-phone' hidden aria-label='A phone as the camera'><b>📱 A phone as the camera</b><div class='lc-cam-qr'></div><p aria-live='polite'></p></aside>" +
      "<aside class='lc-cam-buffer' hidden aria-label='What the shot proposes'><b>📸 Proposed</b><div class='lc-cam-rows'></div>" +
        "<div class='lc-cam-bar'><button type='button' data-lay>⤓ Lay on the pad</button><button type='button' data-drop title='Forget this shot and go back to live'>✕</button></div>" +
        "<p class='lc-cam-hint'>× removes a brick; ✕ forgets the shot.</p></aside></div>" +
      "<div class='lc-cam-tags' aria-live='polite'></div>" +
      "<p class='lc-cam-plan' hidden aria-label='What the proposal lays'></p>" +
      "<p class='lc-cam-note'>🎨 Lay coloured bricks on the plate (green or grey — the plate setting): the colour is the part (the legend; on a grey plate, green bricks are data), top to bottom is the page's order, side by side stand beside. 📸 Shot freezes the picture and proposes its bricks on the side: × removes one, ⤓ Lay on the pad lays the rest, ▶ Live goes back. 🏷 Tags name a brick (dogs) where colours only say its kind. Drag on the picture to read only a window (the plate, not the ceiling). Frames never leave this browser.</p>";
    sec.innerHTML = ""; sec.appendChild(root);
    var video = root.querySelector("video"), cv = root.querySelector("canvas"), ctx = cv.getContext("2d", { willReadFrequently: true });
    var empty = root.querySelector(".lc-cam-empty"), tagsEl = root.querySelector(".lc-cam-tags"), planEl = root.querySelector(".lc-cam-plan"), note = root.querySelector(".lc-cam-note");
    var camBtn = root.querySelector("[data-cam]"), buf = root.querySelector(".lc-cam-buffer"), rowsEl = root.querySelector(".lc-cam-rows"), plateSel = root.querySelector("[data-plate]");
    var stream = null, raf = 0, last = 0, det = null, seen = [], plate = null, shot = null;
    var plateName = "green"; try { plateName = localStorage.getItem("lc_camera_plate") || "green"; } catch (e) {}
    plateSel.value = plateName;
    plateSel.addEventListener("change", function () { plateName = plateSel.value; try { localStorage.setItem("lc_camera_plate", plateName); } catch (e) {} });
    var mode = "colours"; try { mode = localStorage.getItem("lc_camera_mode") || "colours"; } catch (e) {}
    var modeBtn = root.querySelector("[data-mode]");
    function showMode() { modeBtn.textContent = mode === "colours" ? "🎨 Colours" : "🏷 Tags"; modeBtn.setAttribute("aria-pressed", String(mode === "colours")); root.querySelector("[data-print]").hidden = mode === "colours" || !!away; tagsEl.hidden = mode === "colours"; root.querySelector(".lc-cam-plate").hidden = mode !== "colours"; }

    function say(t) { note.textContent = t; }
    function detect(w, h) {
      /* at most 3 wrong bits of 36: the dictionary's own 12 let shadows and margins pass as tags */
      if (!det) det = new window.AR.Detector({ dictionaryName: "ARUCO_MIP_36h12", maxHammingDistance: 3 });
      try { return det.detect(ctx.getImageData(0, 0, w, h)) || []; } catch (e) { return []; }
    }
    function paint(marks) {
      marks.forEach(function (m) {
        var c = m.corners, nm = nameOf(m.id);
        ctx.lineWidth = 3; ctx.strokeStyle = nm ? "#d9a441" : "#ef4444";
        ctx.beginPath(); ctx.moveTo(c[0].x, c[0].y); for (var k = 1; k < 4; k++) ctx.lineTo(c[k].x, c[k].y); ctx.closePath(); ctx.stroke();
        var label = (nm || "?") + " · " + m.id, x = Math.min(c[0].x, c[3].x), y = Math.min(c[0].y, c[1].y) - 6;
        ctx.font = "600 14px system-ui, sans-serif"; var tw = ctx.measureText(label).width;
        ctx.fillStyle = nm ? "rgba(43,26,14,.85)" : "rgba(185,28,28,.9)"; ctx.fillRect(x - 2, y - 15, tw + 10, 19);
        ctx.fillStyle = "#fff"; ctx.fillText(label, x + 3, y);
      });
    }
    function nameIn(m) { return m.blob ? m.kind : nameOf(m.id); }
    function rows(items) { return rowsOf(items || seen).map(function (r) { return r.map(nameIn).filter(Boolean); }).filter(function (r) { return r.length; }); }
    /* the proposal: the shot's rows, each brick a chip in the legend's colour, taken unless tapped off */
    var CHIP = { title: "#ffffff", text: "#fafafa", data: "#bdbdbd", grid: "#ffa726", form: "#ffee58", chart: "#ef5350", map: "#42a5f5", part: "#ab47bc" };
    function proposal() {
      if (!shot) { buf.hidden = true; planEl.textContent = ""; return; }
      var rs = rowsOf(shot.filter(function (m) { return !m.off; })).map(function (r) { return r.filter(function (m) { return nameIn(m); }); }).filter(function (r) { return r.length; });
      rowsEl.innerHTML = "";
      rs.forEach(function (r) {
        var row = document.createElement("div"); row.className = "lc-cam-row";
        r.forEach(function (m) {
          /* a brick of the proposal is removed by its own × (Michel: "the proposed part cannot be deleted
             nor her bricks") — the next 📸 brings it back if it is still on the plate */
          var b = document.createElement("span"); b.className = "lc-cam-chip"; b.style.background = CHIP[nameIn(m)] || "#e5e7eb";
          b.innerHTML = "<span class='lc-cam-chip-name'></span><button type='button' class='lc-cam-chip-x'>×</button>";
          b.firstChild.textContent = nameIn(m);
          var x = b.lastChild; x.title = "Remove this " + nameIn(m) + " from the proposal"; x.setAttribute("aria-label", "Remove " + nameIn(m));
          x.addEventListener("click", function () { m.off = true; proposal(); });
          row.appendChild(b);
        });
        rowsEl.appendChild(row);
      });
      buf.hidden = false;
      if (!rs.length) rowsEl.innerHTML = "<p class='lc-cam-hint'>Every brick removed — ⤓ has nothing to lay. 📸 again for a new shot.</p>";
      planEl.textContent = chosen().map(function (r) { return r.join("  ·  "); }).join("\n");
    }
    function chosen() { return shot ? rows(shot.filter(function (m) { return !m.off; })) : []; }
    function take() {
      if (!seen.length) { say(mode === "colours" ? "No brick on the plate in this shot." : "No tag in this shot."); }
      shot = seen.map(function (m) { var c = {}; for (var k in m) c[k] = m[k]; return c; });
      proposal();
    }
    var INK = { W: "#f5f5f4", g: "#9ca3af", O: "#f97316", Y: "#facc15", R: "#ef4444", B: "#3b82f6", P: "#a855f7" };
    function paintBlobs() {
      if (plate) { ctx.setLineDash([6, 4]); ctx.lineWidth = 2; ctx.strokeStyle = "#22c55e"; ctx.strokeRect(plate.x, plate.y, plate.w, plate.h); ctx.setLineDash([]); }
      seen.forEach(function (b) {
        ctx.lineWidth = 3; ctx.strokeStyle = INK[b.k] || "#fff"; ctx.strokeRect(b.x + 2, b.y + 2, b.w - 4, b.h - 4);
        var label = b.kind; ctx.font = "600 14px system-ui, sans-serif"; var tw = ctx.measureText(label).width;
        ctx.fillStyle = "rgba(43,26,14,.85)"; ctx.fillRect(b.x + 6, b.y + 6, tw + 10, 19); ctx.fillStyle = "#fff"; ctx.fillText(label, b.x + 11, b.y + 20);
      });
    }
    function list() {
      var ids = {}; seen.forEach(function (m) { ids[m.id] = 1; });
      var keys = Object.keys(ids).map(Number).sort(function (a, b) { return a - b; });
      var have = [].map.call(tagsEl.querySelectorAll("[data-id]"), function (e) { return +e.getAttribute("data-id"); });
      if (JSON.stringify(have) !== JSON.stringify(keys) && !tagsEl.contains(document.activeElement)) {
        tagsEl.innerHTML = keys.map(function (id) {
          var nm = nameOf(id);
          return "<span class='lc-cam-tag' data-id='" + id + "'" + (nm ? "" : " data-unknown") + "><b>" + id + "</b>" +
            "<input type='text' value='" + esc(nm) + "' placeholder='name it' aria-label='Name of tag " + id + "'>" +
            (SR ? "<button type='button' data-mic title='Say its name' aria-label='Say the name of tag " + id + "'>🎤</button>" : "") + "</span>";
        }).join("");
      }
      planEl.textContent = rows().map(function (r) { return r.join("  ·  "); }).join("\n");
    }
    /* SHOT IS A SWITCH (Michel: "shot should be on/off: freeze the camera with the image taken, then scan
       for pieces, show them in proposed. Then another click on shot should unfreeze the camera again"):
       live, the picture is only the camera's; frozen, it is read once — the bricks outlined on it, the
       proposal beside it — and stays until 📸 again (or ✕) goes back to live */
    var frozen = false, shotBtn = root.querySelector("[data-shot]"), stage = root.querySelector(".lc-cam-stage");
    function freeze(on) {
      frozen = on;
      shotBtn.setAttribute("aria-pressed", String(on));
      shotBtn.textContent = on ? "▶ Live" : "📸 Shot";
      stage.toggleAttribute("data-frozen", on);
      if (!on) { shot = null; seen = []; plate = null; proposal(); if (!stream) { cv.width = 0; cv.height = 0; empty.style.display = ""; } }
    }
    /* THE READING WINDOW, DRAGGED (Michel, 2026-12-03: "drag-a-window fallback"): drag on the picture,
       only that box is read — kept in this browser as fractions of the picture; ▭ reads it all again */
    var WKEY = "lc_camera_window", win = null;
    try { win = JSON.parse(localStorage.getItem(WKEY) || "null"); } catch (e) {}
    var still = document.createElement("canvas"), sctx = still.getContext("2d", { willReadFrequently: true });
    var winBtn = root.querySelector("[data-win]");
    function showWin() { winBtn.hidden = !win; }
    function paintWin() {
      if (!win || !cv.width) return;
      var x = win.x * cv.width, y = win.y * cv.height, w = win.w * cv.width, h = win.h * cv.height;
      ctx.fillStyle = "rgba(0,0,0,.45)";
      ctx.fillRect(0, 0, cv.width, y); ctx.fillRect(0, y + h, cv.width, cv.height - y - h);
      ctx.fillRect(0, y, x, h); ctx.fillRect(x + w, y, cv.width - x - w, h);
      ctx.setLineDash([8, 5]); ctx.lineWidth = 2; ctx.strokeStyle = "#fff"; ctx.strokeRect(x, y, w, h); ctx.setLineDash([]);
    }
    function inWin(m) {
      if (!win) return true;
      var cx = 0, cy = 0; m.corners.forEach(function (p) { cx += p.x / 4; cy += p.y / 4; });
      return cx >= win.x * cv.width && cx <= (win.x + win.w) * cv.width && cy >= win.y * cv.height && cy <= (win.y + win.h) * cv.height;
    }
    function overlay() { if (mode === "colours") paintBlobs(); else paint(seen); paintWin(); }
    /* live: quiet (no proposal, no note); a shot or a photo: read once, said, kept as the still */
    function frame(src, w, h, scan, live) {
      cv.width = w; cv.height = h; ctx.drawImage(src, 0, 0, w, h);
      empty.style.display = "none";
      if (!scan) return;
      if (!live && src !== still) { still.width = w; still.height = h; sctx.drawImage(src, 0, 0, w, h); }
      if (mode === "colours") { var rd = colourBricks(ctx.getImageData(0, 0, w, h), w, h, plateName, win); plate = rd.plate; seen = rd.bricks; if (!plate && !live) say("No " + plateName + " plate in sight — lay the bricks on it, or change the plate."); }
      else { seen = detect(w, h).filter(inWin); list(); }
      overlay();
    }
    /* LIVE RECOGNITION (Michel, 2026-12-03: "to see in real time the recognition thing, not only when I
       freeze"): the picture every 60 ms, read about three times a second, its outlines kept between
       readings; 📸 Shot still freezes, reads full size and proposes */
    var lastRead = 0;
    function tick(t) {
      raf = requestAnimationFrame(tick);
      if (frozen || t - last < 60 || video.readyState < 2) return;
      last = t;
      var w = Math.min(640, video.videoWidth || 640), h = Math.round(w * (video.videoHeight || 480) / (video.videoWidth || 640));
      var read = t - lastRead >= 330 && (mode === "colours" || (window.AR && window.AR.Detector));
      if (read) lastRead = t;
      frame(video, w, h, read, true);
      if (!read) overlay();
    }
    function laidWords(out) { return out.missing && out.missing.length ? "⚠ No brick answers to: " + out.missing.join(", ") + " — name the tag after a brick (its id or words) or a kind (chart, map, grid, form, title, text)." : "⤓ Laid " + out.laid + " brick" + (out.laid === 1 ? "" : "s") + " from the table."; }
    var NOBRICKS = "The camera lays bricks: add the bricks tool to this pad (tools=\"bricks, camera\").";
    /* 📱 THE LAPTOP'S SIDE: the shot was chosen on the phone, so it is laid as it comes (one ⌘Z each).
       The link lives on the pad, not on this drawing of the tool: a redraw keeps it */
    var phoneBtn = root.querySelector("[data-phone]"), phoneBox = root.querySelector(".lc-cam-phone"), qrEl = root.querySelector(".lc-cam-qr"), phoneSay = phoneBox.querySelector("p");
    function showPhone() {
      var K = host._lcCamPhone;
      phoneBtn.hidden = !!away || !DOOR.url || !DOOR.key;
      phoneBtn.setAttribute("aria-pressed", String(!!K)); phoneBox.hidden = !K;
      if (!K) { qrEl.innerHTML = ""; return; }
      if (qrEl.getAttribute("data-lc-text") !== K.url && window.lcQrInto) window.lcQrInto(qrEl, K.url, 160);
      qrEl.hidden = K.there;
      phoneSay.textContent = !K.up ? "⏳ Reaching the link…" : K.there ? "🟢 Phone connected: 📸 on the phone, then 📲 Send — the bricks land on this pad." : "Scan with the phone's camera, then film the plate with it.";
    }
    function cutPhone() { if (host._lcCamPhone) { host._lcCamPhone.line.close(); host._lcCamPhone = null; } showPhone(); }
    function askPhone() {
      var code = newCode(), K = host._lcCamPhone = { url: phoneUrl(code), up: false, there: false, done: {} };
      function redraw() { if (host._lcCamPhone === K && host._lcCamera) host._lcCamera.phoneShow(); }
      K.line = link(code, "pad", function (p) {
        if (p.t === "bye") K.there = false;
        else {
          K.there = true;
          if (p.t === "hello") K.line.send({ t: "here" });
          if (p.t === "lay") {
            var n = String(p.n || "").slice(0, 40), out = K.done[n];   /* sent twice, laid once */
            if (!out) {
              var r = cleanRows(p.rows);
              out = K.done[n] = window.lcBricksLay && r.length ? window.lcBricksLay(host, r) : { laid: 0, missing: [] };
              if (host._lcCamera) host._lcCamera.say(window.lcBricksLay ? "📱 " + laidWords(out) : NOBRICKS);
            }
            K.line.send({ t: "laid", n: n, laid: out.laid || 0, missing: (out.missing || []).slice(0, 20) });
          }
        }
        redraw();
      }, function (up) { K.up = up; redraw(); });
      showPhone();
    }
    /* 📱 THE PHONE'S SIDE: ⤓ sends the rows and waits for the pad's answer */
    var line = null, waiting = null;
    function sendRows(r) {
      var n = newCode();
      if (!line.send({ t: "lay", n: n, rows: r })) { say("⏳ The link to the laptop is down — it comes back by itself, then 📲 again."); return; }
      say("📲 Sent…"); clearTimeout(waiting && waiting.t);
      waiting = { n: n, t: setTimeout(function () { waiting = null; say("⚠ The laptop did not answer. Is its page still open, with 📱 Phone on? If not: 📱 there, and scan the new code."); }, 6000) };
    }
    if (away) {
      root.querySelector("[data-lay]").textContent = "📲 Send to the laptop";
      say("⏳ Reaching the laptop…");
      line = link(away, "phone", function (p) {
        if (p.t === "here") say("🟢 Linked to the laptop. 📷 Camera, 📸 Shot over the plate, then 📲 Send. Only the bricks' names travel, never the picture.");
        if (p.t === "bye") say("The laptop closed the link: 📱 Phone there, and scan the new code.");
        if (p.t === "laid" && waiting && p.n === waiting.n) {
          clearTimeout(waiting.t); waiting = null;
          var miss = cleanRows([p.missing])[0] || [];
          if (!miss.length && p.laid) freeze(false);   /* on the pad: back to live for the next shot */
          say(miss.length ? laidWords({ missing: miss }) : p.laid ? "✅ On the laptop: " + (+p.laid) + " brick" + (+p.laid === 1 ? "" : "s") + "." : "⚠ That pad has no bricks tool.");
        }
      }, function (up) { if (!up) say("⏳ The link dropped — reaching the laptop again…"); });
      window.addEventListener("pagehide", function () { line.send({ t: "bye" }); });
      window.addEventListener("pageshow", function () { line.send({ t: "hello" }); });
    }
    phoneBtn.addEventListener("click", function () { if (host._lcCamPhone) cutPhone(); else askPhone(); });
    function lay() {
      var r = chosen();
      if (!r.length) { say(shot ? "Every brick of the shot is left out." : "📸 Shot first: the proposal comes on the side."); return; }
      if (away) { sendRows(r); return; }
      if (!window.lcBricksLay) { say(NOBRICKS); return; }
      var out = window.lcBricksLay(host, r);
      say(laidWords(out));
    }
    function start() {
      if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) { say("This browser gives no camera: 🖼 a photo works too."); return; }
      (mode === "colours" ? Promise.resolve() : loadLib()).then(function () { return navigator.mediaDevices.getUserMedia({ video: { width: { ideal: 1280 }, facingMode: "environment" }, audio: false }); })
        .then(function (s) { stream = s; video.srcObject = s; return video.play(); })
        .then(function () { camBtn.setAttribute("aria-pressed", "true"); camBtn.textContent = "⏹ Stop"; raf = requestAnimationFrame(tick); })
        .catch(function (e) { say("📷 " + (e && e.name === "NotAllowedError" ? "The camera was not allowed — the browser asks once; 🖼 a photo works too." : (e && e.message) || "No camera.")); stop(); });
    }
    function stop() {
      cancelAnimationFrame(raf); raf = 0;
      if (stream) stream.getTracks().forEach(function (t) { t.stop(); }); stream = null;
      camBtn.setAttribute("aria-pressed", "false"); camBtn.textContent = "📷 Camera";
      if (!frozen) { cv.width = 0; cv.height = 0; empty.style.display = ""; }
    }
    function see(img) {   /* a still: a photo, or a test's drawn table */
      return (mode === "colours" ? Promise.resolve() : loadLib()).then(function () {
        var w = Math.min(1280, img.naturalWidth || img.width), h = Math.round(w * (img.naturalHeight || img.height) / (img.naturalWidth || img.width));
        frame(img, w, h, true); take(); freeze(true); return seen.map(function (m) { return m.blob ? m.kind : m.id; });
      });
    }
    camBtn.addEventListener("click", function () { if (stream) stop(); else start(); });
    modeBtn.addEventListener("click", function () { mode = mode === "colours" ? "tags" : "colours"; try { localStorage.setItem("lc_camera_mode", mode); } catch (e) {} freeze(false); showMode(); });
    showMode();
    root.querySelector("[data-lay]").addEventListener("click", lay);
    shotBtn.addEventListener("click", function () {
      if (frozen) { freeze(false); return; }
      if (!stream || video.readyState < 2) { say("📷 Camera first — or 🖼 a photo."); return; }
      var w = Math.min(1280, video.videoWidth || 640), h = Math.round(w * (video.videoHeight || 480) / (video.videoWidth || 640));
      frame(video, w, h, true); take(); freeze(true);
    });
    root.querySelector("[data-drop]").addEventListener("click", function () { freeze(false); });
    root.querySelector("[data-photo]").addEventListener("change", function (e) {
      var f = e.target.files && e.target.files[0]; if (!f) return;
      var img = new Image(); img.onload = function () { see(img); URL.revokeObjectURL(img.src); }; img.src = URL.createObjectURL(f);
    });
    root.querySelector("[data-print]").addEventListener("click", function () { printSheet(); });
    /* the window: set by a drag on the picture; a frozen still is read again inside it */
    function rereadStill() {
      if (!frozen || !still.width) { if (cv.width) overlay(); return; }
      frame(still, still.width, still.height, true); take();
    }
    function setWin(w) { win = w; try { if (w) localStorage.setItem(WKEY, JSON.stringify(w)); else localStorage.removeItem(WKEY); } catch (e) {} showWin(); rereadStill(); }
    winBtn.addEventListener("click", function () { setWin(null); });
    showWin();
    cv.style.cursor = "crosshair"; cv.style.touchAction = "none";
    var drag = null;
    function at(e) { var r = cv.getBoundingClientRect(); return { x: Math.max(0, Math.min(1, (e.clientX - r.left) / r.width)), y: Math.max(0, Math.min(1, (e.clientY - r.top) / r.height)) }; }
    cv.addEventListener("pointerdown", function (e) { if (!cv.width) return; drag = { a: at(e) }; try { cv.setPointerCapture(e.pointerId); } catch (x) {} e.preventDefault(); });
    cv.addEventListener("pointermove", function (e) {
      if (!drag) return; var b = at(e), a = drag.a;
      drag.w = { x: Math.min(a.x, b.x), y: Math.min(a.y, b.y), w: Math.abs(b.x - a.x), h: Math.abs(b.y - a.y) };
      if (frozen && still.width) { ctx.drawImage(still, 0, 0, cv.width, cv.height); }
      var keep = win; win = drag.w; if (frozen) paintWin(); win = keep;
      if (frozen) { ctx.setLineDash([8, 5]); ctx.lineWidth = 2; ctx.strokeStyle = "#fff"; ctx.strokeRect(drag.w.x * cv.width, drag.w.y * cv.height, drag.w.w * cv.width, drag.w.h * cv.height); ctx.setLineDash([]); }
    });
    cv.addEventListener("pointerup", function () {
      var d = drag; drag = null;
      if (d && d.w && d.w.w > 0.05 && d.w.h > 0.05) { setWin(d.w); say("▭ Only the window is read — ▭ Whole picture reads it all again."); }
      else if (cv.width) rereadStill();
    });
    tagsEl.addEventListener("change", function (e) {
      var tag = e.target.closest("[data-id]"); if (!tag || e.target.tagName !== "INPUT") return;
      setName(+tag.getAttribute("data-id"), e.target.value);
      tag.toggleAttribute("data-unknown", !e.target.value.trim());
      proposal();
    });
    /* NAMED BY VOICE: one phrase, the tag's new name */
    var SR = window.SpeechRecognition || window.webkitSpeechRecognition;
    tagsEl.addEventListener("click", function (e) {
      var b = e.target.closest("[data-mic]"); if (!b || !SR) return;
      var tag = b.closest("[data-id]"), inp = tag.querySelector("input"), rec = new SR();
      rec.lang = document.documentElement.lang || navigator.language || "en-US"; rec.maxAlternatives = 1;
      b.textContent = "⏺";
      rec.onresult = function (ev) { var t = (ev.results[0][0].transcript || "").trim().toLowerCase().replace(/[.!?]$/, ""); inp.value = t; setName(+tag.getAttribute("data-id"), t); tag.toggleAttribute("data-unknown", !t); };
      rec.onend = function () { b.textContent = "🎤"; };
      rec.onerror = function () { b.textContent = "🎤"; say("🎤 Not heard — type the name instead."); };
      try { rec.start(); } catch (x) { b.textContent = "🎤"; }
    });
    /* THE SHEET: twelve tags, 3 cm each with their white margin, the first six named */
    function printSheet() {
      loadLib().then(function () {
        var d = new window.AR.Dictionary("ARUCO_MIP_36h12"), cells = "";
        for (var id = 1; id <= 12; id++) cells += "<figure>" + d.generateSVG(id) + "<figcaption><b>" + id + "</b> " + esc(nameOf(id) || "………………") + "</figcaption></figure>";
        var w = window.open("", "_blank");
        if (!w) { say("🖨 The browser blocked the sheet's window — allow pop-ups for this page."); return; }
        w.document.write("<!doctype html><meta charset='utf-8'><title>🧱 Brick tags</title><style>body{font-family:system-ui,sans-serif;margin:12mm}" +
          "main{display:grid;grid-template-columns:repeat(4,1fr);gap:8mm}figure{margin:0;text-align:center}svg{width:30mm;height:30mm}" +
          "figcaption{font-size:11pt;margin-top:2mm}p{color:#555;font-size:10pt}@media print{button{display:none}}</style>" +
          "<h1>🧱 Brick tags</h1><p>Cut them out, stick one on each brick. The camera reads the black square; keep its white margin. Names can change later, on the page.</p>" +
          "<button onclick='print()'>🖨 Print</button><main>" + cells + "</main>");
        w.document.close();
      });
    }
    showPhone();
    host._lcCamera = { say: say, phoneShow: showPhone, see: see, rows: chosen, lay: lay, window: function (w) { if (w !== undefined) setWin(w); return win; }, seen: function () { return seen.map(nameIn); }, names: names, setName: setName, mode: function (m) { if (m && m !== mode) modeBtn.click(); return mode; },
                       plate: function (pn) { if (pn) { plateSel.value = pn; plateSel.dispatchEvent(new Event("change")); } return plateName; } };
    host._lcCameraTeardown = function () { stop(); host._lcCamera = null; host._lcCameraTeardown = null; };
    /* the tool unticked: the camera goes off at once */
    var shell = sec.parentElement;
    if (shell && window.MutationObserver) new MutationObserver(function () { if (shell.hidden) { stop(); cutPhone(); } }).observe(shell, { attributes: true, attributeFilter: ["hidden"] });
  }

  /* THE PHONE'S PAGE (/phone#code=…): the tool alone, under the page's own words */
  function phonePage() {
    var m = /[#&]code=([0-9a-f]{32})\b/.exec(location.hash);
    if (!m || document.querySelector(".lc-cam-away") || location.pathname.replace(/(\.html|\/)$/, "") !== {{ "/phone" | relative_url | jsonify }}) return;
    var at = document.querySelector("article, main, .main-content") || document.body, box = document.createElement("section");
    box.className = "lc-cam-away"; at.insertBefore(box, at.firstChild); 
    tool(box, box, m[1]);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", phonePage); else phonePage();
  window.addEventListener("hashchange", function () { if (/[#&]code=/.test(location.hash) && document.querySelector(".lc-cam-away")) location.reload(); });

  window.lcToolPlugins = window.lcToolPlugins || {};
  window.lcToolPlugins.camera = { tab: "📷 Camera", scopes: ["page"], draw: function (sec, ctx) { tool(ctx.host, sec); } };
})();
</script>
