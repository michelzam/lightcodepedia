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
.lc-map-pin.lc-map-left span { left: auto; right: 27px; }   /* in the right half, the name goes left: never cut */
.lc-map-pin:hover, .lc-map-pin:focus-visible, .lc-map-pin[aria-pressed="true"] { z-index: 2; }
.lc-map-pin:hover span, .lc-map-pin:focus-visible span, .lc-map-pin[aria-pressed="true"] span { display: block; }
.lc-map-pin[aria-pressed="true"] i, .lc-map-pin:focus-visible i { outline: 3px solid #0066cc; }
.lc-map-pin:focus { outline: none; }
.lc-map-pin.lc-map-later { display: none; }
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
    var fit = function () {
      var ps = o.points(); if (!ps.length) return;
      try {
        var fb = new maplibregl.LngLatBounds(ps[0], ps[0]);
        ps.forEach(function (p) { fb.extend(p); });
        map.fitBounds(fb, { padding: 48, maxZoom: ps.length > 1 ? 15 : 12, duration: 0 });
      } catch (e) {}
    };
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
        if (!moved) fit();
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
    return { map: map, fit: fit, moved: function () { return moved; }, remove: function () {
      if (ro) try { ro.disconnect(); } catch (e) {}
      window.removeEventListener("mousemove", turn); window.removeEventListener("mouseup", drop);
      try { map.remove(); } catch (e) {}
    } };
  }

  /* 🗺 A GRID SEEN AS A MAP (Michel, 2026-12-26: "a new view for the datagrids > maps, when gps
     coordinates are available" → "go map view"): dataset.md hands the pins, this draws them.
     Pins are { id, lat, lon, label, n, color }; the drawing outlives the grid's repaints */
  window.lcMapView = function (box, o) {
    var pins = [], marks = {}, m = null, lit = "", shown = null, gone = false, api;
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
        var n = shown ? shown[p.id] || 0 : p.n, many = p.n > 1, say = p.label + (many ? ", " + n + " rows" : "");
        k.el.classList.toggle("lc-map-many", many); k.el.classList.toggle("lc-map-later", !n);
        k.el.firstChild.textContent = many ? n : ""; k.el.lastChild.textContent = p.label;
        k.el.style.setProperty("--lc-pin", p.color || "#b91c1c");
        k.el.setAttribute("aria-label", say); k.el.setAttribute("aria-pressed", String(p.id === lit));
      });
      Object.keys(marks).forEach(function (id) { if (!keep[id]) { marks[id].mk.remove(); delete marks[id]; fresh = true; } });
      if (fresh && !m.moved()) m.fit();
      sides();
    };
    var sides = function () {
      if (m) pins.forEach(function (p) { if (marks[p.id]) marks[p.id].el.classList.toggle("lc-map-left", m.map.project([p.lon, p.lat]).x > box.clientWidth / 2); });
    };
    var fail = function () {
      if (gone) return;
      api.dead = true; box.textContent = "🗺️ The map cannot be drawn here. The rows are below.";
      box.style.height = "auto"; box.style.padding = "1em";
      if (o.onFail) o.onFail();
    };
    api = {
      dead: false,
      set: function (list) { pins = list; paint(); },
      only: function (counts) { shown = counts || null; paint(); },   /* ▶ the rows that had come by then */
      light: function (id) {
        lit = id; paint();
        var p = pins.filter(function (x) { return x.id === id; })[0];
        if (p && m) try { if (!m.map.getBounds().contains([p.lon, p.lat])) m.map.panTo([p.lon, p.lat]); } catch (e) {}
      },
      remove: function () { gone = true; if (m) m.remove(); m = null; }
    };
    loadMapLibre(function () {
      if (gone) return;
      try { m = openMap(box, { points: function () { return pins.map(function (p) { return [p.lon, p.lat]; }); } }); } catch (e) { fail(); return; }
      m.map.on("moveend", sides);
      paint();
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
        tiles: el.getAttribute("tiles"), center: [centerLon, centerLat], zoom: zoom,
        pitch: parseFloat(el.getAttribute("pitch") || "0"), bearing: parseFloat(el.getAttribute("bearing") || "0"),
        points: function () { return fitsMarkers ? markers.map(function (m) { return [m.lon, m.lat]; }) : []; }
      }), map = opened.map;
      if (fitsMarkers) map.once("load", opened.fit);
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
