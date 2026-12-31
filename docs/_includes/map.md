{%- comment -%}
Map — MapLibre map with CSV/JSON markers, activated from md + IAL:
a code block of label/lat/lon rows + {: .map zoom="12" height="350" }
With two or more markers the map FITS them by default (all points visible);
lat/lng/zoom are the fallback for none or one, and fit="false" opts out.

Auto-included by docs/_layouts/default.html.
{%- endcomment -%}

<style>
.lc-map { margin: 1em 0; border-radius: 8px; overflow: hidden; border: 1px solid #ddd; }
/* the attribution strip sat on half-transparent white over the tiles — its
   contrast depended on the map underneath (WAVE, 2026-09-17). It paints its
   own background now, the same white, and reads at AA on any tile. */
.lc-map .maplibregl-ctrl-attrib, .lc-map .leaflet-control-attribution { background: #fff; color: #333; }
.lc-map .maplibregl-ctrl-attrib a, .lc-map .leaflet-control-attribution a { color: #0a4f99; }
.lc-dg-map .maplibregl-ctrl-attrib { background: #fff; color: #333; }
.lc-dg-map .maplibregl-ctrl-attrib a { color: #0a4f99; }
/* a grid's map: a pin is a button, its name beside it when picked, hovered or focused */
.lc-dg-map { border: 1px solid #e2e8f0; border-radius: 10px; overflow: hidden; position: relative; background: #f1f5f9; }
.lc-map-pin { border: 0; background: none; padding: 0; width: 26px; height: 26px; cursor: pointer; font: 600 12px/1 system-ui, sans-serif; }
.lc-map-pin i { display: flex; align-items: center; justify-content: center; box-sizing: border-box; width: 16px; height: 16px; margin: 5px; border-radius: 50%; border: 2px solid #fff; background: var(--lc-pin, #b91c1c); color: #fff; font-style: normal; box-shadow: 0 1px 4px rgba(0,0,0,.4); }
.lc-map-pin.lc-map-many i { width: 24px; height: 24px; margin: 1px; }
.lc-map-pin span { display: none; position: absolute; left: 27px; top: 2px; background: #fff; color: #1f2937; border-radius: 6px; padding: 5px 7px; white-space: nowrap; box-shadow: 0 1px 4px rgba(0,0,0,.3); pointer-events: none; }
.lc-map-pin.lc-map-tower span { display: block; }   /* a tower says its number, when there is room */
.lc-map-pin.lc-map-hush:not(:hover):not(:focus-visible):not([aria-pressed="true"]) span { display: none; }
.lc-map-pin.lc-map-left span { left: auto; right: 27px; }   /* in the right half, the name goes left: never cut */
.lc-map-pin:hover, .lc-map-pin:focus-visible, .lc-map-pin[aria-pressed="true"] { z-index: 2; }
.lc-map-pin:hover span, .lc-map-pin:focus-visible span, .lc-map-pin[aria-pressed="true"] span { display: block; }
.lc-map-pin[aria-pressed="true"] i, .lc-map-pin:focus-visible i { outline: 3px solid #0066cc; }
.lc-map-pin:focus { outline: none; }
.lc-map-pin.lc-map-later { display: none; }
/* ✈️ the arrows from pin to pin, under the pins */
.lc-map-arrows { position: absolute; inset: 0; width: 100%; height: 100%; overflow: hidden; pointer-events: none; }
.lc-map-arrows g { color: #334155; outline: none; cursor: pointer; }
.lc-map-arrows path { fill: none; stroke: currentColor; stroke-linecap: round; }
.lc-map-arrows .lc-map-halo { stroke: #fff; opacity: .75; }
.lc-map-arrows .lc-map-hit { stroke: transparent; stroke-width: 22px; pointer-events: stroke; }
.lc-map-arrows polygon { fill: currentColor; stroke: #fff; stroke-width: 1px; }
.lc-map-arrows text { font: 700 12px/1 system-ui, sans-serif; fill: #1f2937; stroke: #fff; stroke-width: 4px; paint-order: stroke; text-anchor: middle; dominant-baseline: central; }
.lc-map-arrows.lc-map-some g:not([aria-pressed="true"]) { opacity: .4; }
.lc-map-arrows g:focus-visible .lc-map-halo { stroke: #0066cc; opacity: 1; }
.lc-map-arrows g.lc-map-going .lc-map-line { stroke-dasharray: 1; animation: lc-map-go var(--lc-go, 1.5s) ease-in-out both; }
@keyframes lc-map-go { from { stroke-dashoffset: 1; } to { stroke-dashoffset: 0; } }
@media (prefers-reduced-motion: reduce) { .lc-map-arrows g.lc-map-going .lc-map-line { animation: none; } }
/* 🕰 the years, words over the map's corner */
.lc-map-years { position: absolute; top: 8px; left: 8px; z-index: 2; display: flex; background: #fff; border-radius: 6px; box-shadow: 0 1px 4px rgba(0,0,0,.25); font: 500 13px/1 system-ui, sans-serif; }
.lc-map-years button { border: 0; border-radius: 6px; background: none; color: #475569; font: inherit; min-height: 28px; padding: 0 .6em; cursor: pointer; }
.lc-map-years button:hover { background: #f1f5f9; }
.lc-map-years button:focus-visible { outline: 2px solid #0066cc; outline-offset: -1px; }
.lc-map-years button[aria-pressed="true"] { color: #0b4f99; font-weight: 700; }
.lc-map-years span { padding: 8px; color: #0b4f99; font-weight: 700; }
</style>

<script>
(function () {
  if (window._lcMapReady) return;
  window._lcMapReady = true;

  /* WHERE A ROW IS — one reader, for the map's markers and for the grid's map view
     (dataset.md): lat or latitude, lng, lon or longitude, on the globe; null when it says nowhere */
  function placeCols(r) {
    var ks = Object.keys(r || {}), named = function (list) {
      return ks.filter(function (k) { return list.indexOf(k.toLowerCase()) >= 0; })[0]; };
    var la = named(["lat", "latitude"]), lo = named(["lon", "lng", "longitude"]);
    return la && lo ? [la, lo] : null;
  }
  function placeOf(r) {
    var c = placeCols(r); if (!c) return null;
    var la = parseFloat(r[c[0]]), lo = parseFloat(r[c[1]]);
    return isNaN(la) || isNaN(lo) || Math.abs(la) > 90 || Math.abs(lo) > 180 ? null : { lat: la, lon: lo };
  }
  window.lcPlaceOf = placeOf; window.lcPlaceCols = placeCols;
  /* every pair a list holds: lat, lng — and start_lat, start_lng beside end_lat, end_lng */
  window.lcPlacePairs = function (ks) {
    var part = function (k, re) { var m = re.exec(k); return m && (m[1] || "") + "|" + (m[3] || ""); };
    var lo = {}; ks.forEach(function (k) { var n = part(k, /^(.*_)?(lon|lng|long|longitude)(_.*)?$/i); if (n != null && !lo[n]) lo[n] = k; });
    return ks.map(function (k) { var n = part(k, /^(.*_)?(lat|latitude)(_.*)?$/i); return n != null && lo[n] ? [k, lo[n]] : null; }).filter(Boolean);
  };

  /* A PLACE BY ITS NAME (Michel, 2026-12-28: "places (towns, countries, etc)"): countries, US states,
     towns above 15,000 people, airports' and cities' codes. The list is ours (tools/places.py; GeoNames,
     CC BY), read once, when a grid's views are opened: no name leaves the page, no key, no quota.
     Two towns of one name: the larger, unless the text says which — "Paris, TX", "Portland, Maine" */
  var _places = null, _placesQ = null;
  function plain(t) {
    return String(t).normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().replace(/ß/g, "ss").replace(/ø/g, "o").replace(/ł/g, "l").replace(/\./g, "").replace(/[-’'`]/g, " ").replace(/^st /, "saint ").replace(/\s+/g, " ").trim();
  }
  window.lcPlacesLoad = function (then) {   /* then(true) once the names are known, then(false) when they cannot be read */
    if (_places) { then(true); return; }
    if (_placesQ) { _placesQ.push(then); return; }
    _placesQ = [then];
    var done = function (ok) { var q = _placesQ; _placesQ = null; q.forEach(function (f) { f(ok); }); };
    fetch("{{ '/assets/places.txt' | relative_url }}").then(function (r) { if (!r.ok) throw new Error("HTTP " + r.status); return r.text(); }).then(function (t) {
      var P = { C: {}, S: {}, T: {}, A: {}, cc: {}, st: {} }, others = [];
      ["C", "S", "T", "A", "cc", "st"].forEach(function (k) { P[k] = Object.create(null); });
      t.split("\n").forEach(function (l) {
        var x = l.split("|"); if (x.length < 4) return;
        if (x[0] === "O") { others.push(x); return; }
        var o = { cc: x[2], adm: x[3], lat: +x[4], lon: +x[5] }, k = x[0] === "A" ? x[1] : plain(x[1]);
        if (x[0] === "T") { (P.T[k] = P.T[k] || []).push(o); return; }
        P[x[0]][k] = o;
        if (x[0] === "C") P.cc[x[2]] = P.cc[x[3]] = o;
        if (x[0] === "S") P.st[x[3]] = o;
      });
      others.forEach(function (x) { var at = (P.T[plain(x[2])] || []).filter(function (o) { return o.cc === x[3]; })[0], k = plain(x[1]); if (at) P.T[k] = [at].concat(P.T[k] || []); });
      /* the countries as other languages say them, from the browser itself */
      ["en", "fr", "es", "de", "it"].forEach(function (lang) {
        try { var say = new Intl.DisplayNames([lang], { type: "region" }); Object.keys(P.cc).forEach(function (c) { if (c.length === 2) { var k = plain(say.of(c)); if (!P.C[k]) P.C[k] = P.cc[c]; } }); } catch (e) {}
      });
      [["USA", "US"], ["United States of America", "US"], ["UK", "GB"], ["Great Britain", "GB"], ["England", "GB"], ["UAE", "AE"], ["Turkey", "TR"], ["Czech Republic", "CZ"], ["Holland", "NL"], ["Ivory Coast", "CI"], ["Burma", "MM"]].forEach(function (x) { P.C[plain(x[0])] = P.cc[x[1]]; });
      _places = P; done(true);
    }).catch(function () { done(false); });
  };
  /* where a text is, or null. as: "country" or "state" when the column's own name says so (FR, WI are read then) */
  window.lcPlaceNamed = function (text, as) {
    var P = _places, t = String(text == null ? "" : text).trim(); if (!t || t.length > 80) return null;
    var g = /^\(?\s*(-?\d{1,2}(?:\.\d+)?)\s*[,;\s]\s*(-?\d{1,3}(?:\.\d+)?)\s*\)?$/.exec(t);
    if (g) return /\./.test(t) && Math.abs(+g[1]) <= 90 && Math.abs(+g[2]) <= 180 ? { lat: +g[1], lon: +g[2] } : null;
    if (!P) return null;
    var k = plain(t);
    if (as === "country" && P.cc[t.toUpperCase()]) return P.cc[t.toUpperCase()];
    if (as === "state" && (P.S[k] || P.st[t.toUpperCase()])) return P.S[k] || P.st[t.toUpperCase()];
    var city = P.T[k] || P.T[k.replace(/ city$/, "")];
    if (P.C[k]) return P.C[k];
    if (P.S[k] && k !== "new york" && k !== "washington") return P.S[k];
    if (city) return city[0];
    /* "Portland, Maine" · "Paris, France" · "2200 E Kenwood Blvd, Milwaukee, WI 53211" */
    var part = t.split(",").map(function (x) { return x.replace(/\b\d[\d-]*\b/g, "").trim(); }).filter(Boolean);
    for (var i = 0; i < part.length - 1; i++) {
      var towns = P.T[plain(part[i])] || [], in1 = part[i + 1], up = in1.replace(/\./g, "").toUpperCase(), st = P.S[plain(in1)] || P.st[up], c = P.C[plain(in1)] || P.cc[up];
      var hit = towns.filter(function (o) { return st && o.cc === "US" && o.adm === st.adm || c && o.cc === c.cc; })[0];
      if (hit) return hit;
    }
    return null;
  };
  window.lcPlaceCode = function (t) { return _places && _places.A[String(t).trim().toUpperCase()] || null; };

  var _maplibreQ = null, _maplibreNo = [];
  function loadMapLibre(cb, no) {
    if (window.maplibregl) { cb(); return; }
    if (no) _maplibreNo.push(no);
    if (_maplibreQ) { _maplibreQ.push(cb); return; }
    _maplibreQ = [cb];
    var link = document.createElement("link");
    link.rel = "stylesheet";
    link.href = "https://cdn.jsdelivr.net/npm/maplibre-gl@4/dist/maplibre-gl.css";
    document.head.appendChild(link);
    var s = document.createElement("script");
    s.src = "https://cdn.jsdelivr.net/npm/maplibre-gl@4/dist/maplibre-gl.js";
    s.onload = function() { var q = _maplibreQ; _maplibreQ = null; _maplibreNo = []; q.forEach(function(f){ f(); }); };
    s.onerror = function() { var q = _maplibreNo; _maplibreQ = null; _maplibreNo = []; q.forEach(function(f){ f(); }); };
    document.head.appendChild(s);
  }

  /* 🕰 THE PLACE AS IT WAS (Michel, 2026-12-27: "the map view enhancements: walk and past..."): any
     year, anywhere, from OpenHistoricalMap — open data, no key — each thing kept from its first
     day to its last. What nobody has drawn yet is missing: a sketch, not a survey */
  var _pastQ = null;
  function pastStyle() {
    return _pastQ = _pastQ || fetch("https://www.openhistoricalmap.org/map-styles/main/main.json").then(function (r) { if (!r.ok) throw new Error("HTTP " + r.status); return r.json(); })
      .catch(function (e) { _pastQ = null; throw e; });
  }
  function oldFilter(f) {   /* the older way to write a filter, told as the library tells it: the two never mix in one */
    if (!Array.isArray(f)) return false;
    var k = f[0], a = f[1], b = f[2];
    if (k === "all" || k === "any") return f.slice(1).some(oldFilter);
    if (k === "has") return a === "$id" || a === "$type";
    if (k === "in") return f.length < 3 || typeof a === "string" && !Array.isArray(b);
    if (/^([=!]=|[<>]=?)$/.test(k)) return f.length === 3 && !Array.isArray(a) && !Array.isArray(b);
    return /^(none|!in|!has)$/.test(k);
  }
  function styleOf(s, y) {
    var sources = Object.assign({}, s.sources);
    if (sources.ohm) sources.ohm = Object.assign({ attribution: "<a href='https://www.openhistoricalmap.org/' target='_blank' rel='noopener'>OpenHistoricalMap</a>" }, sources.ohm);
    return Object.assign({}, s, { sources: sources, layers: s.layers.map(function (l) {
      if (l.source !== "ohm") return l;
      var then = oldFilter(l.filter) ? [["any", ["!has", "start_decdate"], ["<", "start_decdate", y + 1]], ["any", ["!has", "end_decdate"], [">", "end_decdate", y]]]
        : [["<", ["coalesce", ["get", "start_decdate"], -1e6], y + 1], [">", ["coalesce", ["get", "end_decdate"], 1e6], y]];
      return Object.assign({}, l, { filter: ["all"].concat(l.filter ? [l.filter] : [], then) });
    }) });
  }

  /* THE MAP ITSELF, drawn once for both: a .map block and a grid seen as a map. o.points() are
     the places to frame ([lng, lat]); none: it stays where it opens */
  function openMap(wrap, o) {
    var map = new maplibregl.Map({
      container: wrap,
      // tiles="liberty" (or "bright"): OpenFreeMap's coloured styles, green
      // woods and blue water, as free as the grey default
      style: "https://tiles.openfreemap.org/styles/" + (o.tiles || "liberty"),
      center: o.center || [0, 0],
      zoom: o.zoom || 1,
      pitch: o.pitch || 0,
      bearing: o.bearing || 0,
      maxPitch: 85
    });
    map.addControl(new maplibregl.NavigationControl({ visualizePitch: true }), "top-right");
    var fit = function (ms) {
      var ps = o.points(); if (!ps.length) return;
      try {
        var fb = new maplibregl.LngLatBounds(ps[0], ps[0]);
        ps.forEach(function (p) { fb.extend(p); });
        /* framed as it is turned and tilted: fitBounds alone faces north, seen from above */
        map.fitBounds(fb, { padding: 48, maxZoom: ps.length > 1 ? 15 : 12, duration: ms || 0, bearing: ms ? o.bearing || 0 : map.getBearing(), pitch: ms ? o.pitch || 0 : map.getPitch() });
      } catch (e) {}
    };
    /* past="1900, 1955": those years, and today; the first one written opens. year(y) borrows one for a moment, year(null) gives the reader's back */
    var years = (o.past || "").split(",").map(function (x) { return x.trim().toLowerCase(); }).filter(function (x) { return x === "today" || /^-?\d{1,4}$/.test(x); });
    var mineY = null, nowY = "today", yBar = null;
    var toYear = function (y) {
      y = String(y); if (y === nowY) return; var was = nowY; nowY = y;
      yBar.querySelectorAll("button").forEach(function (b) { b.setAttribute("aria-pressed", String(b.textContent === y)); });
      var word = yBar.querySelector("span"); word.textContent = years.indexOf(y) < 0 ? y : ""; word.hidden = !word.textContent;
      if (y === "today") { map.setStyle("https://tiles.openfreemap.org/styles/" + (o.tiles || "liberty")); return; }
      pastStyle().then(function (s) { if (nowY === y) { map.setStyle(styleOf(s, +y)); } })
        .catch(function () { if (nowY !== y) return; toYear(was); word.textContent = "the old map did not come"; word.hidden = false; });
    };
    if (years.length) {
      map.on("styledata", function () { if (!!map.getSource("ohm") === (nowY !== "today")) wrap.setAttribute("data-year", nowY); });   /* the year the map took, not the one asked */
      if (years.indexOf("today") < 0) years.push("today");
      mineY = years[0];
      yBar = document.createElement("div"); yBar.className = "lc-map-years"; yBar.setAttribute("role", "group"); yBar.setAttribute("aria-label", "the map in");
      years.forEach(function (y) {
        var b = document.createElement("button"); b.type = "button"; b.textContent = y; b.setAttribute("aria-pressed", String(y === "today"));
        b.addEventListener("click", function (e) { e.stopPropagation(); mineY = y; toYear(y); });
        yBar.appendChild(b);
      });
      var w0 = document.createElement("span"); w0.hidden = true; w0.setAttribute("aria-live", "polite"); yBar.appendChild(w0);
      wrap.appendChild(yBar); toYear(mineY);
    }
    /* A MAP DRAWN BEFORE ITS BOX HAD ITS SIZE (Michel, 2026-10-25: the
       shipped app's campuses map, centred on the Caribbean, no pins): a map
       made inside a panel, a window or a tab still being laid out fits its
       markers into the wrong box. When the box changes size the map takes
       the new size and frames its markers again — unless the reader has
       already moved it. */
    var moved = false, ro = null;
    map.on("dragstart", function () { moved = true; });
    map.on("zoomstart", function (e) { if (e && e.originalEvent) moved = true; });
    if (window.ResizeObserver) {
      var lastW = wrap.offsetWidth, lastH = wrap.offsetHeight;
      ro = new ResizeObserver(function () {
        var w = wrap.offsetWidth, hh = wrap.offsetHeight;
        if ((w === lastW && hh === lastH) || !w || !hh) return;
        lastW = w; lastH = hh;
        try { map.resize(); } catch (e) {}
        if (!moved && !(o.held && o.held())) fit();   /* a walk under way holds the camera */
      });
      ro.observe(wrap);
    }

    // Shift+drag to pivot in 3D (bearing + pitch), like deck.gl / Streamlit.
    // Horizontal → rotate (bearing); vertical → tilt (pitch).
    var canvas = map.getCanvas();
    var pivot = null;
    canvas.addEventListener("mousedown", function(e) {
      if (!e.shiftKey || e.button !== 0) return;
      pivot = { x: e.clientX, y: e.clientY, bearing: map.getBearing(), pitch: map.getPitch() };
      map.dragPan.disable();
      canvas.style.cursor = "move";
      e.preventDefault();
      e.stopPropagation();
    });
    var turn = function(e) {
      if (!pivot) return;
      map.setBearing(pivot.bearing - (e.clientX - pivot.x) * 0.5);
      map.setPitch(Math.max(0, Math.min(85, pivot.pitch + (e.clientY - pivot.y) * 0.5)));
    };
    var drop = function() {
      if (!pivot) return;
      pivot = null;
      map.dragPan.enable();
      canvas.style.cursor = "";
    };
    window.addEventListener("mousemove", turn);
    window.addEventListener("mouseup", drop);
    return { map: map, fit: fit, year: function (y) { if (yBar) toYear(y == null ? mineY : y); }, moved: function () { return moved; }, remove: function () {
      if (ro) try { ro.disconnect(); } catch (e) {}
      window.removeEventListener("mousemove", turn); window.removeEventListener("mouseup", drop);
      try { map.remove(); } catch (e) {}
    } };
  }

  /* 🗺 A GRID SEEN AS A MAP (Michel, 2026-12-26: "a new view for the datagrids > maps, when gps
     coordinates are available" → "go map view"): dataset.md hands the pins, this draws them.
     Pins are { id, lat, lon, label, n, color }; the drawing outlives the grid's repaints */
  window.lcMapView = function (box, o) {
    var pins = [], links = [], drawn = {}, svg = null, litArrows = [], going = "", marks = {}, m = null, lit = [], shown = null, gone = false, away = null, wait = [], api, stop = 0, turning = false;
    var paint = function () {
      if (!m) return;
      var keep = {}, fresh = false;
      pins.forEach(function (p) {
        keep[p.id] = 1;
        var k = marks[p.id];
        if (!k) {
          fresh = true;
          var b = document.createElement("button"); b.type = "button"; b.className = "lc-map-pin";
          b.innerHTML = "<i></i><span></span>";
          b.addEventListener("click", function (e) { e.stopPropagation(); o.onPick(p.id); });
          k = marks[p.id] = { el: b, mk: new maplibregl.Marker({ element: b }).setLngLat([p.lon, p.lat]).addTo(m.map) };
        }
        var n = shown ? shown[p.id] || 0 : p.n, many = p.n > 1, say = p.label + (p.said ? ": " + p.said : "") + (many ? ", " + n + " rows" : ""); k.el.classList.toggle("lc-map-tower", !!p.said);
        k.el.classList.toggle("lc-map-many", many); k.el.classList.toggle("lc-map-later", !n);
        k.el.firstChild.textContent = many ? n : ""; k.el.lastChild.textContent = p.label + (p.said ? " · " + p.said : "");
        k.el.style.setProperty("--lc-pin", p.color || "#b91c1c");
        k.el.setAttribute("aria-label", say); k.el.setAttribute("aria-pressed", String(lit.indexOf(p.id) >= 0));
      });
      Object.keys(marks).forEach(function (id) { if (!keep[id]) { marks[id].mk.remove(); delete marks[id]; fresh = true; } });
      if (fresh && !m.moved()) m.fit();
      sides(); arrows(); towers();
    };
    /* 🏙 A TOWER PER PLACE: it keeps its size on the screen from far, and never grows above the streets from near;
       its number is written on its pin, a height seen at an angle being hard to read */
    var inked = {}, plainInk = function (c) {
      if (inked[c]) return inked[c]; var k = document.createElement("canvas"); k.width = k.height = 1; var x = k.getContext("2d"); x.fillStyle = "#0b4f99"; x.fillStyle = c || "#0b4f99";
      if (/^color-mix/.test(c || "")) { var s = document.createElement("i"); s.style.color = c; box.appendChild(s); x.fillStyle = getComputedStyle(s).color; s.remove(); }
      x.fillRect(0, 0, 1, 1); var d = x.getImageData(0, 0, 1, 1).data; return inked[c] = "rgb(" + d[0] + "," + d[1] + "," + d[2] + ")";
    };
    var towerData = function () {
      var z = m.map.getZoom();
      return { type: "FeatureCollection", features: pins.filter(function (p) { return p.tower != null && !(shown && !shown[p.id]); }).map(function (p) {
        var per = 156543.03 / 2 * Math.cos(p.lat * Math.PI / 180) / Math.pow(2, z), wide = Math.min(per * 11, 2e5), high = Math.max(per * 6, p.tower * per * 130), ring = [];
        for (var k = 0; k <= 6; k++) { var a = k * Math.PI / 3; ring.push([p.lon + wide * Math.cos(a) / (111320 * Math.max(.05, Math.cos(p.lat * Math.PI / 180))), p.lat + wide * Math.sin(a) / 110540]); }
        return { type: "Feature", properties: { h: high, c: plainInk(p.color) }, geometry: { type: "Polygon", coordinates: [ring] } };
      }) };
    };
    var towers = function () {
      if (!m || !pins.some(function (p) { return p.tower != null; })) return;
      try {
        var src = m.map.getSource("lc-towers"); if (src) { src.setData(towerData()); return; }
        m.map.addSource("lc-towers", { type: "geojson", data: towerData() });
        m.map.addLayer({ id: "lc-towers", type: "fill-extrusion", source: "lc-towers", paint: { "fill-extrusion-color": ["get", "c"], "fill-extrusion-height": ["get", "h"], "fill-extrusion-opacity": .88 } });
        box.setAttribute("data-towers", pins.length);
      } catch (e) {}   /* the streets are not there yet: "style.load" asks again */
    };
    /* ✈️ THE GRAPH OVER THE MAP (Michel, 2026-12-28: "display the graph over the map, as an option"): an arrow
       from pin to pin, { id, s, t, label, width, color, say }; out and back bend each to its own side. Drawn
       over the tiles and under the pins, it follows the map as it moves; a map tilted low hides them */
    var arrows = function () {
      if (!m) return;
      var NS = "http://www.w3.org/2000/svg";
      if (!svg && links.length) {
        svg = document.createElementNS(NS, "svg"); svg.setAttribute("class", "lc-map-arrows"); svg.setAttribute("role", "group"); svg.setAttribute("aria-label", "arrows");
        m.map.getCanvas().after(svg); m.map.on("move", place);
      }
      if (!svg) return;
      var keep = {};
      links.forEach(function (l) {
        keep[l.id] = 1; var g = drawn[l.id], now = shown && shown.arrows ? shown.arrows[l.id] : l, down = null;
        if (!g) {
          g = drawn[l.id] = document.createElementNS(NS, "g"); g.setAttribute("role", "button"); g.setAttribute("tabindex", "0"); g.setAttribute("data-from", l.s); g.setAttribute("data-to", l.t);
          g.innerHTML = "<path class='lc-map-halo'></path><path class='lc-map-line' pathLength='1'></path><polygon></polygon><path class='lc-map-hit'></path><text></text>";
          g.addEventListener("pointerdown", function (e) { down = [e.clientX, e.clientY]; });
          g.addEventListener("click", function (e) { e.stopPropagation(); if (down && Math.abs(e.clientX - down[0]) + Math.abs(e.clientY - down[1]) > 6) return; o.onArrow(l.id); });   /* the map dragged from an arrow picks nothing */
          g.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); o.onArrow(l.id); } });
          svg.appendChild(g);
        }
        g.style.display = now ? "" : "none"; if (!now) return;
        g.style.color = l.color || ""; g.setAttribute("aria-label", l.say); g.setAttribute("aria-pressed", String(litArrows.indexOf(l.id) >= 0));
        g.classList.toggle("lc-map-going", going === l.id);
        g.children[0].style.strokeWidth = now.width + 3 + "px"; g.children[1].style.strokeWidth = now.width + "px"; g.children[4].textContent = now.label; g._w = now.width;
      });
      Object.keys(drawn).forEach(function (id) { if (!keep[id]) { drawn[id].remove(); delete drawn[id]; } });
      svg.classList.toggle("lc-map-some", litArrows.length > 0);
      place();
    };
    var place = function () {
      svg.style.display = m.map.getPitch() > 50 ? "none" : "";
      var at = {}, spot = function (id) { return at[id] = at[id] || (marks[id] ? m.map.project(marks[id].mk.getLngLat()) : null); }, same = {};
      links.forEach(function (l) {
        var g = drawn[l.id], a = spot(l.s), b = spot(l.t); if (!g || !a || !b) return;
        var key = l.s + "|" + l.t, nth = same[key] = (same[key] || 0) + 1, dx = b.x - a.x, dy = b.y - a.y, len = Math.hypot(dx, dy), d, c, e, f, mid, w = 5 + g._w;
        var home = l.s === l.t; g.setAttribute("visibility", home || len > 34 ? "visible" : "hidden"); if (!home && len <= 34) return;
        if (home) {
          var r = 26 + nth * 10; f = { x: a.x - 7, y: a.y - 13 }; e = { x: a.x + 9, y: a.y - 13 }; c = { x: a.x + r, y: a.y - 13 - r }; mid = { x: a.x, y: a.y - 13 - r * .75 };
          d = "M" + f.x + " " + f.y + "C" + (a.x - r) + " " + c.y + " " + c.x + " " + c.y + " ";
        } else {
          var bend = Math.min(90, len * .22) + (nth - 1) * 16, px = a.x + dx / 2 + dy / len * bend, py = a.y + dy / 2 - dx / len * bend; c = { x: px, y: py };
          var toward = function (p, n) { var q = Math.hypot(c.x - p.x, c.y - p.y) || 1; return { x: p.x + (c.x - p.x) / q * n, y: p.y + (c.y - p.y) / q * n }; };
          f = toward(a, 13); e = toward(b, 14); mid = { x: (f.x + 2 * c.x + e.x) / 4, y: (f.y + 2 * c.y + e.y) / 4 };
          d = "M" + f.x + " " + f.y + "Q" + c.x + " " + c.y + " ";
        }
        var u = Math.hypot(e.x - c.x, e.y - c.y) || 1, ux = (e.x - c.x) / u, uy = (e.y - c.y) / u, back = { x: e.x - ux * w, y: e.y - uy * w };
        d += back.x + " " + back.y;
        [0, 1, 3].forEach(function (k) { g.children[k].setAttribute("d", d); });
        g.children[2].setAttribute("points", [e.x, e.y, back.x - uy * w * .6, back.y + ux * w * .6, back.x + uy * w * .6, back.y - ux * w * .6].join(" "));
        g.children[4].setAttribute("x", mid.x); g.children[4].setAttribute("y", mid.y);
      });
    };
    var sides = function () {   /* a name never leaves the map, and stands off the lit arrow when there is room */
      if (!m) return; var x = {}, l = links.filter(function (a) { return litArrows.length === 1 && a.id === litArrows[0] && a.s !== a.t; })[0];
      pins.forEach(function (p) { x[p.id] = m.map.project([p.lon, p.lat]).x; });
      pins.forEach(function (p) {
        if (!marks[p.id]) return; var left = x[p.id] > box.clientWidth / 2, end = l && (l.s === p.id ? l.t : l.t === p.id ? l.s : ""), need = 40 + p.label.length * 8;
        if (end) { if (x[end] > x[p.id] && x[p.id] > need) left = true; else if (x[end] < x[p.id] && box.clientWidth - x[p.id] > need) left = false; }
        marks[p.id].el.classList.toggle("lc-map-left", left);
      });
      /* NO LABEL OVER ANOTHER (Michel, 2026-12-30, the room on his iPhone: Oslo under London): the picked one first,
         then the tallest; each tries its other side, and else waits for a tap on its pin */
      var B = box.getBoundingClientRect(), dots = {}, taken = [], hit = function (a, b) { return a.left < b.right && b.left < a.right && a.top < b.bottom && b.top < a.bottom; };
      pins.forEach(function (p) { if (marks[p.id]) dots[p.id] = marks[p.id].el.firstChild.getBoundingClientRect(); });
      pins.filter(function (p) { return p.said && marks[p.id]; }).sort(function (a, b) { return (lit.indexOf(b.id) >= 0) - (lit.indexOf(a.id) >= 0) || b.tower - a.tower; }).forEach(function (p) {
        var el = marks[p.id].el, first = el.classList.contains("lc-map-left"); el.classList.remove("lc-map-hush");
        var fits = [first, !first].some(function (left) {
          el.classList.toggle("lc-map-left", left); var r = el.lastChild.getBoundingClientRect();
          if (!r.width || r.left < B.left || r.right > B.right || taken.some(function (t) { return hit(t, r); }) || pins.some(function (q) { return q.id !== p.id && dots[q.id] && dots[q.id].width && hit(dots[q.id], r); })) return false;
          taken.push(r); return true;
        });
        if (fits) return; el.classList.toggle("lc-map-left", first); el.classList.add("lc-map-hush");
        if (lit.indexOf(p.id) >= 0) taken.push(el.lastChild.getBoundingClientRect());
      });
    };
    var fail = function () {
      if (gone) return;
      api.dead = true; box.textContent = "🗺️ The map cannot be drawn here. The rows are below.";
      box.style.height = "auto"; box.style.padding = "1em";
      if (o.onFail) o.onFail();
    };
    api = {
      dead: false,
      set: function (list, arrowList) { pins = list; links = arrowList || []; paint(); },
      only: function (counts) { shown = counts || null; paint(); },   /* ▶ the rows that had come by then */
      light: function (id, still, arrowIds) {   /* one pin, or both ends of an arrow */
        lit = [].concat(id || []); litArrows = arrowIds || []; if (!still) going = ""; paint(); if (still || lit.length > 1) return; id = lit[0];
        var p = pins.filter(function (x) { return x.id === id; })[0];
        if (p && m) try { if (!m.map.getBounds().contains([p.lon, p.lat])) m.map.panTo([p.lon, p.lat]); } catch (e) {}
      },
      at: function (id) { return marks[id] ? marks[id].el.firstChild : null; },   /* the pin itself, for the morph */
      ready: function (fn) { if (m) fn(); else wait.push([fn, Date.now()]); },
      year: function (y) { if (m) m.year(y); },
      /* the walk: from pin to pin, close enough to see the place; home() is the reader's own view back */
      fly: function (id, v) {
        var p = pins.filter(function (x) { return x.id === id; })[0]; if (!p || !m) return;
        if (!away) away = { center: m.map.getCenter(), zoom: m.map.getZoom(), pitch: m.map.getPitch(), bearing: m.map.getBearing() };
        var mine = ++stop, ms = Math.max(200, v.ms || 2000), calm = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
        /* THE FLYOVER (Michel, 2026-12-27: "flyover 3D maps" → "Go immersive walk"): low and tilted, where
           the buildings stand, then a slow turn round the place until the next stop, a pause or a finger */
        m.map.flyTo({ center: [p.lon, p.lat], zoom: v.zoom || (v.over ? 16 : Math.min(15, Math.max(away.zoom + 4, 6))), pitch: v.pitch || (v.over ? 60 : 0), bearing: v.bearing || (v.over ? -20 : 0),
          padding: Object.assign({ top: 0, right: 0, bottom: 0, left: 0 }, v.pad), duration: ms });
        turning = !!v.over && !calm; box.setAttribute("data-stop", id);
        if (!turning) return;
        var last = null, begin = performance.now() + ms + 60, round = function (t) {
          if (gone || mine !== stop || !turning) return;
          if (t > begin && last != null && !(v.still && v.still())) m.map.setBearing(m.map.getBearing() + Math.min(100, t - last) * 0.004);
          last = t; requestAnimationFrame(round);
        };
        requestAnimationFrame(round);
      },
      /* the walk along an arrow: both its ends in sight, and it draws itself */
      along: function (id, v) {
        var l = links.filter(function (x) { return x.id === id; })[0], ends = l && [l.s, l.t].map(function (k) { return pins.filter(function (p) { return p.id === k; })[0]; }); if (!l || !m) return;
        if (!away) away = { center: m.map.getCenter(), zoom: m.map.getZoom(), pitch: m.map.getPitch(), bearing: m.map.getBearing() };
        stop++; turning = false; box.setAttribute("data-stop", id);
        var b = new maplibregl.LngLatBounds([ends[0].lon, ends[0].lat], [ends[0].lon, ends[0].lat]).extend([ends[1].lon, ends[1].lat]), ms = Math.max(200, v.ms || 1500);
        m.map.fitBounds(b, { padding: Math.min(70, box.clientHeight / 5), maxZoom: 11, duration: ms });
        if (going !== id) { going = id; if (drawn[id]) drawn[id].classList.remove("lc-map-going"); } svg.style.setProperty("--lc-go", ms * 1.4 + "ms"); arrows();
      },
      home: function () {
        going = ""; if (!away || !m) return;
        var back = away; away = null; stop++; box.removeAttribute("data-stop");
        m.map.easeTo(Object.assign({ duration: 700, padding: { top: 0, right: 0, bottom: 0, left: 0 } }, back));
      },
      remove: function () { gone = true; if (m) m.remove(); m = null; }
    };
    loadMapLibre(function () {
      if (gone) return;
      try { m = openMap(box, { past: o.past, pitch: o.tilt || 0, held: function () { return !!away; }, points: function () { return pins.map(function (p) { return [p.lon, p.lat]; }); } }); } catch (e) { fail(); return; }
      m.map.on("moveend", sides); m.map.on("style.load", towers); m.map.on("zoom", towers);
      ["pointerdown", "wheel"].forEach(function (k) { m.map.getCanvas().addEventListener(k, function () { turning = false; }, { passive: true }); });   /* a hand on the map: it is theirs */
      paint();
      wait.forEach(function (w) { if (Date.now() - w[1] < 1500) w[0](); }); wait = [];
    }, fail);
    return api;
  };

  // Glide a marker from one lng/lat to another over ms (rAF interpolation) —
  // smooth, and it doesn't fight MapLibre's own transform like a CSS transition would.
  function animateMarker(marker, from, to, ms, done) {
    var start = null;
    function frame(t) {
      if (start === null) start = t;
      var k = Math.min(1, (t - start) / ms);
      marker.setLngLat([from[0] + (to[0] - from[0]) * k, from[1] + (to[1] - from[1]) * k]);
      if (k < 1) requestAnimationFrame(frame); else if (done) done();
    }
    requestAnimationFrame(frame);
  }

  // ── Leaflet engine (engine="leaflet") ───────────────────────────────────
  var _leafletQ = null;
  function loadLeaflet(cb) {
    if (window.L) { cb(); return; }
    if (_leafletQ) { _leafletQ.push(cb); return; }
    _leafletQ = [cb];
    var css = document.createElement("link");
    css.rel = "stylesheet";
    css.href = "https://cdn.jsdelivr.net/npm/leaflet@1.9.4/dist/leaflet.css";
    document.head.appendChild(css);
    var s = document.createElement("script");
    s.src = "https://cdn.jsdelivr.net/npm/leaflet@1.9.4/dist/leaflet.js";
    s.onload = function () { var q = _leafletQ; _leafletQ = null; q.forEach(function (f) { f(); }); };
    document.head.appendChild(s);
  }
  function renderLeaflet(el, wrap, markers, centerLat, centerLon, zoom) {
    var map = L.map(wrap, { scrollWheelZoom: false }).setView([centerLat, centerLon], zoom);
    L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png",
      { attribution: "© OpenStreetMap", maxZoom: 19 }).addTo(map);
    if (window.lcRegisterCleanup) window.lcRegisterCleanup(wrap, function () { try { map.remove(); } catch (e) {} });

    var pts = [];
    markers.forEach(function (m) {
      var mk = L.marker([m.lat, m.lon]).addTo(map);
      if (m.label) mk.bindPopup(m.label);
      pts.push([m.lat, m.lon]);
    });

    // bind="formid": a movable marker following a form's lat/lon (same contract
    // as the MapLibre path). fetch= is MapLibre-only (game feature).
    var bind = el.getAttribute("bind") || "";
    if (bind) {
      var bicon = L.divIcon({
        className: "lc-map-binddot",
        html: '<div style="font-size:1.6em;line-height:1;filter:drop-shadow(0 1px 2px rgba(0,0,0,.35))">' + (el.getAttribute("bindicon") || "📍") + "</div>",
        iconSize: [24, 24], iconAnchor: [12, 12]
      });
      var bm = L.marker([centerLat, centerLon], { icon: bicon }).addTo(map);
      var moveBound = function () {
        var p = boundPoint(bind);
        if (p) {
          var moved = bm.getLatLng && (bm.getLatLng().lat !== p.lat || bm.getLatLng().lng !== p.lon);
          bm.setLatLng([p.lat, p.lon]);
          /* bound to a grid: a row picked takes the map there (bound to a form, only the marker moves) */
          if (moved && document.querySelector(".lc-datagrid[data-lc-id='" + bind + "']")) map.setView([p.lat, p.lon], zoom);
        }
      };
      followBound(bind, moveBound, wrap);
      moveBound();
    }

    if (pts.length > 1) map.fitBounds(pts, { padding: [30, 30] });
    else if (pts.length === 1) map.setView(pts[0], zoom);
    setTimeout(function () { try { map.invalidateSize(); } catch (e) {} }, 0);
  }

  /* where bind= points: a form's lat/lon, or — a grid's id — its selected row,
     else its first (Michel, 2026-10-18, module 06 page 2: "the shelters and
     the map", the sky following the shelter picked) */
  function boundPoint(bind) {
    var f = document.querySelector(".lc-form[data-lc-id='" + bind + "']"), d = null;
    if (f) { try { d = JSON.parse(f.getAttribute("data-lc-value") || "{}"); } catch (e) {} }
    if (!placeOf(d)) {
      var md = window.lcMasterDetail, g = document.querySelector(".lc-datagrid[data-lc-id='" + bind + "']");
      d = md && md._last && md._last[bind];
      if (!d && g) { var rows = (window.lcDatasets || {})[g.getAttribute("data-bind")]; d = Array.isArray(rows) ? rows[0] : null; }
    }
    return placeOf(d);
  }
  function followBound(bind, fn, wrap) {
    document.addEventListener("lc-model-changed", fn);
    if (window.lcMasterDetail) window.lcMasterDetail.subscribe(bind, fn);
    if (window.lcRegisterCleanup) window.lcRegisterCleanup(wrap, function () { document.removeEventListener("lc-model-changed", fn); });
  }
  function upgradeMap(el) {
    /* source="shelters": the markers are a dataset's rows (lat, lng or lon,
       a name) — no second list to keep in step with the grid */
    var srcId = el.getAttribute("source");
    if (srcId && !el._lcSrcRows) {
      var srows = (window.lcDatasets || {})[srcId];
      if (!Array.isArray(srows) || !srows.length || srows[0]["⚠️"]) {
        el._lcSrcTries = (el._lcSrcTries || 0) + 1;
        if (el._lcSrcTries < 75 && !el._lcSrcWait) {
          el._lcSrcWait = setTimeout(function () { el._lcSrcWait = null; upgradeMap(el); }, 200);
        }
        return;
      }
      el._lcSrcRows = srows;
    }
    var code = el.querySelector("code");
    var raw = (code ? code.textContent : el.textContent).trim();
    var zoom = parseInt(el.getAttribute("zoom") || "12", 10);
    var h = el.getAttribute("height") || "350";
    var gid = "lc-map-" + Math.random().toString(36).slice(2, 7);
    var wrap = document.createElement("div");
    wrap.className = "lc-map";
    wrap.id = gid;
    wrap.style.height = h + "px";
    el.parentNode.replaceChild(wrap, el);
    var markers = [];
    if (el._lcSrcRows) {
      el._lcSrcRows.forEach(function (r) {
        var at = placeOf(r);
        var lab = r.label || r.name || Object.keys(r).map(function (k) { return r[k]; }).filter(function (v) { return typeof v === "string" && isNaN(parseFloat(v)); })[0] || "";
        if (at) markers.push({ lat: at.lat, lon: at.lon, label: lab });
      });
      raw = "[]";
    }
    try {
      var parsed = JSON.parse(raw);
      if (Array.isArray(parsed)) {
        parsed.forEach(function(item) {
          var mlat = parseFloat(item.lat), mlon = parseFloat(item.lon != null ? item.lon : item.lng);
          if (!isNaN(mlat) && !isNaN(mlon)) markers.push({ lat: mlat, lon: mlon, label: item.label || item.name || "" });
        });
      }
    } catch(e) {
      var lines = raw.split("\n").map(function(l){ return l.trim(); }).filter(Boolean);
      if (lines.length >= 2) {
        var hdrs = lines[0].split(",").map(function(v){ return v.trim(); });
        var nI = ["label","name"].reduce(function(a, k){ return hdrs.indexOf(k) >= 0 ? hdrs.indexOf(k) : a; }, 0);
        var laI = hdrs.indexOf("lat") >= 0 ? hdrs.indexOf("lat") : 1;
        var lnI = ["lon","lng"].reduce(function(a, k){ return hdrs.indexOf(k) >= 0 ? hdrs.indexOf(k) : a; }, 2);
        lines.slice(1).forEach(function(l) {
          var c = l.split(",").map(function(v){ return v.trim(); });
          var mlat = parseFloat(c[laI]), mlon = parseFloat(c[lnI]);
          if (!isNaN(mlat) && !isNaN(mlon)) markers.push({ lat: mlat, lon: mlon, label: c[nI] || "" });
        });
      }
    }
    var centerLat = markers.length ? markers.reduce(function(s,m){ return s+m.lat; }, 0)/markers.length : parseFloat(el.getAttribute("lat") || "48.86");
    /* lng=, as the component page and its quiz teach it (Michel, 2026-11-18,
       the Map island: the reader knew only lon=, so a map at lng="-0.13"
       opened over Paris); lon= stays the other spelling, as the markers have it */
    var centerLon = markers.length ? markers.reduce(function(s,m){ return s+m.lon; }, 0)/markers.length : parseFloat(el.getAttribute("lng") || el.getAttribute("lon") || "2.35");
    wrap.setAttribute("data-lc-center", centerLat + "," + centerLon);   /* where it opens — a check reads it */
    // engine="leaflet" renders with Leaflet + OSM tiles instead of the default
    // MapLibre/OpenFreeMap — same marker + bind contract, simpler point display.
    if ((el.getAttribute("engine") || "").toLowerCase() === "leaflet") {
      loadLeaflet(function () { renderLeaflet(el, wrap, markers, centerLat, centerLon, zoom); });
      return;
    }
    loadMapLibre(function() {
      /* Frame the markers by default: a map of three shelters should SHOW
         three shelters, not a hand-tuned centre-and-zoom that drifts the
         moment a fourth is added. lat/lng/zoom stay the fallback for a map
         with no markers (or one), and fit="false" opts out. */
      var fitsMarkers = markers.length > 1 && (el.getAttribute("fit") || "") !== "false";
      var opened = openMap(wrap, {
        past: el.getAttribute("past"),
        tiles: el.getAttribute("tiles"), center: [centerLon, centerLat], zoom: zoom,
        pitch: parseFloat(el.getAttribute("pitch") || "0"), bearing: parseFloat(el.getAttribute("bearing") || "0"),
        points: function () { return fitsMarkers ? markers.map(function (m) { return [m.lon, m.lat]; }) : []; }
      }), map = opened.map;
      if (fitsMarkers) map.once("load", function () { opened.fit(); });
      if (window.lcRegisterCleanup) window.lcRegisterCleanup(wrap, opened.remove);

      markers.forEach(function(m) {
        var dot = document.createElement("div");
        dot.style.cssText = "width:13px;height:13px;background:#e05454;border-radius:50%;border:2px solid #fff;box-shadow:0 1px 4px rgba(0,0,0,0.35);cursor:pointer";
        new maplibregl.Marker({ element: dot })
          .setLngLat([m.lon, m.lat])
          .setPopup(new maplibregl.Popup({ offset: 12 }).setText(m.label))
          .addTo(map);
        /* the library stamps every marker aria-label="Map marker" on a box
           with no role — a name with nothing to hang it on (ARIA 1.2 forbids
           it; axe: aria-prohibited-attr). A dot is a button that opens its
           popup, and its name is what the popup says. */
        dot.setAttribute("role", "button");
        dot.setAttribute("aria-label", m.label || "Map marker");
      });

      // bind="formid": a movable dot that follows a form's lat/lon, plus an
      // optional fetch="🐕" button that runs a fetcher to the dot and cheers if
      // it landed near target=. Shows learners that values (the form) drive
      // behaviour (where the dot lands, whether Lucky reaches the park) —
      // params → a function call, felt now, named later.
      var bind = el.getAttribute("bind") || "";
      if (bind) {
        wrap.style.position = "relative";
        var ballLngLat = [centerLon, centerLat];
        var pin = document.createElement("div");
        pin.textContent = el.getAttribute("bindicon") || "📍";
        pin.style.cssText = "font-size:1.7em;line-height:1;filter:drop-shadow(0 1px 2px rgba(0,0,0,.35))";
        var bmarker = new maplibregl.Marker({ element: pin, anchor: "center" })
          .setLngLat(ballLngLat)
          .addTo(map);
        pin.setAttribute("role", "img");
        pin.setAttribute("aria-label", "The ball — where the form's latitude and longitude put it");

        // fetch="icon": a Fetch button; the fetcher glides to the ball, then
        // cheers only if it's within radius= of target= (both in degrees).
        var fetchIcon = el.getAttribute("fetch") || "";
        var status = null, tgtLngLat = null, inPark = function () { return false; };
        if (fetchIcon) {
          var tg = (el.getAttribute("target") || "").split(",").map(function (s) { return parseFloat(s.trim()); });
          tgtLngLat = (tg.length >= 2 && !isNaN(tg[0]) && !isNaN(tg[1]))
            ? [tg[1], tg[0]]                                      // target= is "lat,lon"
            : (markers.length ? [markers[0].lon, markers[0].lat] : [centerLon, centerLat]);
          var radius = parseFloat(el.getAttribute("radius")); if (isNaN(radius)) radius = 0.004;
          // atomic: fit x AND y independently (a box), not the combined distance
          // — each slider stands on its own, easier to reason about and to land.
          inPark = function () {
            return Math.abs(ballLngLat[0] - tgtLngLat[0]) <= radius
                && Math.abs(ballLngLat[1] - tgtLngLat[1]) <= radius;
          };

          var dog = document.createElement("div");
          dog.textContent = fetchIcon;
          dog.style.cssText = "font-size:1.7em;line-height:1;filter:drop-shadow(0 1px 2px rgba(0,0,0,.35))";
          var dogMarker = new maplibregl.Marker({ element: dog, anchor: "center" })
            .setLngLat(tgtLngLat)                                // parked to a corner by fitAll (never on the red dot)
            .addTo(map);
          dog.setAttribute("role", "img");
          dog.setAttribute("aria-label", "The fetcher, waiting at the park");

          status = document.createElement("div");
          status.style.cssText = "position:absolute;left:50%;top:8px;transform:translateX(-50%);z-index:3;background:rgba(255,255,255,.9);padding:3px 12px;border-radius:12px;font-size:.82em;white-space:nowrap";
          var fbtn = document.createElement("button");
          fbtn.textContent = fetchIcon + " Fetch!";
          fbtn.style.cssText = "position:absolute;left:50%;bottom:10px;transform:translateX(-50%);z-index:3;padding:.4em 1em;border-radius:8px;border:1px solid #6ab04c;background:#fff;cursor:pointer;font:inherit";
          fbtn.addEventListener("click", function () {
            var f0 = dogMarker.getLngLat();
            animateMarker(dogMarker, [f0.lng, f0.lat], ballLngLat, 700, function () {
              status.textContent = inPark() ? "🎾 Fetched! Good boy, Lucky! 🐾" : "🐕 Got it — now land it in the park 🌳!";
            });
          });
          wrap.appendChild(status);
          wrap.appendChild(fbtn);
        }

        // Frame every object (park, ball, Lucky) so they're all visible on load,
        // capped at the author's zoom so it never zooms in past the given level.
        var didFit = false;
        function fitAll() {
          var pts = markers.map(function (m) { return [m.lon, m.lat]; });
          pts.push(ballLngLat);
          if (tgtLngLat) pts.push(tgtLngLat);
          if (pts.length < 2) return;
          var b = new maplibregl.LngLatBounds(pts[0], pts[0]);
          pts.forEach(function (p) { b.extend(p); });
          map.fitBounds(b, { padding: 60, maxZoom: zoom, duration: 0 });
          if (dogMarker) {                                   // park Lucky in a corner — off the red dot
            var sw = map.getBounds().getSouthWest(), c = map.getCenter();
            dogMarker.setLngLat([sw.lng + (c.lng - sw.lng) * 0.2, sw.lat + (c.lat - sw.lat) * 0.2]);
          }
          didFit = true;
        }

        var bindsGrid = function () { return !!document.querySelector(".lc-datagrid[data-lc-id='" + bind + "']") && !document.querySelector(".lc-form[data-lc-id='" + bind + "']"); };
        function moveBound() {
          var p = boundPoint(bind);
          if (p) {
            var was = ballLngLat[0] + "," + ballLngLat[1];
            ballLngLat = [p.lon, p.lat]; bmarker.setLngLat(ballLngLat);
            /* BOUND TO A GRID, THE MAP GOES WHERE THE ROW IS (Michel, 2026-10-22: "a map to zoom on the
               location during the selection" — "the map has already a knob to follow the grid: bind="):
               a row picked flies the map there, at zoom=. Bound to a form (the fetch ball following
               its sliders) only the marker moves. */
            if (didFit && bindsGrid() && was !== ballLngLat[0] + "," + ballLngLat[1] && map.flyTo) map.flyTo({ center: ballLngLat, zoom: zoom, essential: true });
            if (!didFit) fitAll();
          }
          if (status) status.textContent = inPark() ? "🎯 In the park! Hit Fetch 🐕" : "Slide to move the ball 🎾";
        }
        followBound(bind, moveBound, wrap);
        moveBound();
        if (!didFit) fitAll();   // fit park + initial ball even before the form publishes
      }

      // Hint overlay
      var hint = document.createElement("div");
      hint.className = "lc-map-hint";
      hint.textContent = "⇧ Shift + drag to tilt / rotate";
      hint.style.cssText = "position:absolute;bottom:8px;left:8px;background:rgba(255,255,255,0.85);color:#555;font-size:0.72em;padding:3px 8px;border-radius:4px;pointer-events:none;z-index:2";
      wrap.style.position = "relative";
      wrap.appendChild(hint);
    });
  }

  /* ── boot ────────────────────────────────────────────────────── */
  /* code_chrome.md (loaded first, via topbar) provides the scan registry. */

  if (window.lcRegisterUpgrader) {
    /* a map of a dataset needs no fence: [where they are](#) {: .map source="shelters" } */
    window.lcRegisterUpgrader(".highlighter-rouge.map, pre.map, p.map[source]", upgradeMap);
  }

})();
</script>
