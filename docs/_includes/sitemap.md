{%- comment -%}
Sitemap — force-directed graph of page links within a directory.
Fetches pages from the GitHub API, extracts internal Markdown links,
and renders an interactive SVG graph. Nodes are tinted by feature status.

Usage:
  [Browse](/docs/components)
  {: .sitemap path="docs/components" height="460" }

The map draws THREE relations, so a course reads as a tree at a glance:
  • contains — solid, from the folder structure itself (an index owns its
    subfolder indexes and its sibling pages). Nothing to declare.
  • link — a plain cross-reference between two pages.
  • must come first — a link inside a {: .prerequisite } block: dashed and
    lighter, because a constraint is not part of the tree's shape.

Attributes:
  path="…"     repo path to scan. Default "." — this page's own folder
               (under a runner render); on the site, the link's href.
  height="…"   SVG canvas height in px (default: 420)
{%- endcomment -%}

<style>
.lc-sitemap { position: relative; border: 1px solid #e5e7eb; border-radius: 8px; overflow: hidden; background: #fafafa; }
.lc-sitemap svg { display: block; width: 100%; }
/* Three relations, told apart at a glance. CONTAINS is the map's skeleton
   (the folder tree) and draws solid and darkest; a plain cross-link is
   thinner; a PREREQUISITE is a constraint across the tree, not part of its
   shape, so it hangs back as a dashed, lighter overlay. */
.lc-sm-edge-tree { stroke: #9ca3af; stroke-width: 2; }
.lc-sm-edge-link { stroke: #d1d5db; stroke-width: 1.4; }
.lc-sm-edge-prereq { stroke: #c7b8ea; stroke-width: 1.3; stroke-dasharray: 5 4; opacity: 0.75; }
.lc-sm-legend { display: flex; gap: 1em; align-items: center; padding: 0.35em 0.7em; border-top: 1px solid #e5e7eb; background: #fff; font-size: 0.72em; color: #6b7280; }
.lc-sm-legend i { display: inline-block; width: 22px; height: 0; border-top: 2px solid #9ca3af; vertical-align: middle; margin-right: 0.35em; }
.lc-sm-legend i.pre { border-top: 2px dashed #c7b8ea; }
/* you are here: the page you are reading is a landmark, not just a dot */
.lc-sm-here circle { stroke: #0066cc; stroke-width: 3; fill: #eff6ff; }
.lc-sm-here .lc-sm-label { fill: #0b4f9e; font-weight: 700; }
.lc-sm-tip-dots { display: flex; gap: 4px; margin-top: 4px; }
.lc-sm-msg { display: flex; align-items: center; justify-content: center; height: 100%; color: #9ca3af; font-size: .85em; }
</style>

<script>
(function () {

  var _repo = {{ site.github.repository_nwo | default: "" | jsonify }};

  /* ── helpers shared with folder (if already defined, reuse) ── */
  function smExtractMeta(text) {
    var lines = text.split("\n"), i = 0;
    if (lines[0] && lines[0].trim() === "---") {
      i = 1; while (i < lines.length && lines[i].trim() !== "---") i++; i++;
    }
    var title = null, snippet = "";
    for (; i < lines.length; i++) {
      var l = lines[i].trim();
      if (!title && /^#{1,2}\s/.test(l)) { title = l.replace(/^#+\s+/, ""); continue; }
      if (title && l && !/^[#{`\->|]/.test(l) && !/^\{:/.test(l)) {
        snippet = l.replace(/\[([^\]]*)\]\([^)]*\)/g, "$1").replace(/[*_`]/g, "").trim().substring(0, 100);
        break;
      }
    }
    return { title: title, snippet: snippet };
  }

  /* Links carry their MEANING, not just their target: a link inside a
     {: .prerequisite } block says "this must come first", which is a very
     different arrow from "this page mentions that one". The IAL sits on the
     line after its list, so a prerequisite marker back-tags the contiguous
     lines above it. */
  function smExtractLinks(text) {
    var clean = text.replace(/(`{3,})[^\n]*\n[\s\S]*?\1/g, "").replace(/`[^`\n]+`/g, "");
    var lines = clean.split("\n"), isPre = {};
    for (var i = 0; i < lines.length; i++) {
      if (!/\{:[^}]*\.prerequisite\b/.test(lines[i])) continue;
      for (var j = i - 1; j >= 0 && lines[j].trim(); j--) isPre[j] = true;
    }
    var out = [];
    lines.forEach(function (ln, idx) {
      var re = /\]\(([^)#\s]+)/g, m;
      while ((m = re.exec(ln)) !== null) {
        var h = m[1]; if (/^https?:|^mailto:/.test(h)) continue;
        out.push({ href: h, prereq: !!isPre[idx] });
      }
    });
    return out;
  }

  /* Which page CONTAINS this one? A folder's index hangs off its parent
     folder's index; every other page hangs off its own folder's index.
     That single rule draws the whole tree from the paths themselves —
     nothing to declare, nothing to keep in sync. */
  function smParentIndex(id) {
    var parts = String(id).split("/");
    var last = parts.pop();
    if (last === "index") parts.pop();     // a folder index belongs to its PARENT
    if (!parts.length) return null;
    return parts.join("/") + "/index";
  }

  function smResolve(href, baseSlug) {
    if (/^\//.test(href)) return href.replace(/^\//, "").replace(/^docs\//, "").replace(/\.md$/i, "");
    var parts = baseSlug.split("/"); parts.pop();
    href.split("/").forEach(function (p) { if (p === "..") parts.pop(); else if (p && p !== ".") parts.push(p); });
    return parts.join("/").replace(/\.md$/i, "");
  }

  function smFeatureCounts(text) {
    var clean = text.replace(/(`{3,})[^\n]*\n[\s\S]*?\1/g, "").replace(/`[^`\n]+`/g, "``");
    var c = {}, re = /\{:\s*\.feature\b([^}]*)\}/g, m;
    while ((m = re.exec(clean)) !== null) {
      var s = (m[1].match(/\bstatus="(\w+)"/) || [])[1] || "none";
      c[s] = (c[s] || 0) + 1;
    }
    return c;
  }

  /* ── emoji helper ─────────────────────────────────────── */
  function smFirstEmoji(str) {
    var m = (str || "").match(/[\u{1F300}-\u{1FFFF}]|\u{2600}|[\u{2601}-\u{27BF}]/u);
    return m ? m[0] : null;
  }

  /* ── render graph ─────────────────────────────────────── */
  function renderGraph(container, pages, H, hereId) {
    container.innerHTML = "";

    var slugSet = {}; pages.forEach(function (p) { slugSet[p.id] = true; });
    pages.forEach(function (p) {
      p.links = [];
      p.rawLinks.forEach(function (h) {
        var href = (h && typeof h === "object") ? h.href : h;
        var s = smResolve(href, p.id);
        if (slugSet[s] && s !== p.id) p.links.push({ id: s, prereq: !!(h && h.prereq) });
      });
    });

    var nodeMap = {};
    var nodes = pages.map(function (p) {
      var n = { id: p.id, title: p.title, url: p.url, snippet: p.snippet, fc: p.fc,
        emoji: smFirstEmoji(p.title),
        here: !!(hereId && p.id === hereId),
        r: (hereId && p.id === hereId) ? 17 : 12, gy: 0 };
      nodeMap[p.id] = n; return n;
    });

    var edgeKeys = {}, edges = [];
    /* the skeleton first: containment, straight from the paths */
    pages.forEach(function (p) {
      var par = smParentIndex(p.id);
      if (!par || !nodeMap[par] || par === p.id) return;
      var key = par + ">" + p.id;
      if (edgeKeys[key]) return;
      edgeKeys[key] = true;
      edges.push({ s: nodeMap[par], t: nodeMap[p.id], bi: false, kind: "tree" });
    });
    /* Containment is symmetric information: once the tree says an index
       owns a page, a plain link back UP to that index adds nothing but a
       second arrow (and a bidirectional curve). Suppress plain links on a
       pair the tree already joins, in either direction. A PREREQUISITE is
       kept: "must come first" is a constraint the tree doesn't express. */
    var treePair = {};
    edges.forEach(function (e) { treePair[[e.s.id, e.t.id].sort().join("|")] = true; });
    pages.forEach(function (p) {
      p.links.forEach(function (lnk) {
        var tid = lnk.id, key = p.id + ">" + tid;
        if (edgeKeys[key] || !nodeMap[tid]) return;
        if (!lnk.prereq && treePair[[p.id, tid].sort().join("|")]) return;
        edgeKeys[key] = true;
        edges.push({ s: nodeMap[p.id], t: nodeMap[tid], bi: false,
                     kind: lnk.prereq ? "prereq" : "link" });
      });
    });
    /* mark bidirectional pairs */
    edges.forEach(function (e) { if (edgeKeys[e.t.id + ">" + e.s.id]) e.bi = true; });

    /* compute in/out degree per node; size by total degree; set gravity */
    var outDeg = {}, inDeg = {};
    nodes.forEach(function (n) { outDeg[n.id] = 0; inDeg[n.id] = 0; });
    edges.forEach(function (e) {
      outDeg[e.s.id] = (outDeg[e.s.id] || 0) + 1;
      inDeg[e.t.id]  = (inDeg[e.t.id]  || 0) + 1;
    });
    nodes.forEach(function (n) {
      var out = outDeg[n.id] || 0, inc = inDeg[n.id] || 0;
      n.r  = 10 + Math.min((out + inc) * 3, 14);
      /* heavy users of others sink (positive gy = below centre);
         nodes used by many others float up (negative gy = above centre) */
      n.gy = (out - inc) * 22;
      /* the current page keeps its landmark size whatever its degree */
      if (n.here) n.r = Math.max(n.r, 17);
    });

    /* one line of key: nobody should have to guess what a dashed arrow means */
    var legend = null;
    if (edges.some(function (e) { return e.kind === "prereq"; })) {
      legend = document.createElement("div");
      legend.className = "lc-sm-legend";
      legend.innerHTML = "<span><i></i>contains</span><span><i class='pre'></i>must come first</span>";
    }

    /* drawn and moved by the shared engine (elastic.md) */
    var g = window.lcElastic(container, { height: H, nodeRole: "link",
      onNode: function (n) { window.location.href = window.lcHref ? window.lcHref(n.data) : n.data; } });
    g.set(nodes.map(function (n) {
      var fc = n.fc, dots = "";
      if (fc.passing) dots += "<span style='color:#86efac'>● " + fc.passing + "</span> ";
      if (fc.failing) dots += "<span style='color:#fca5a5'>✗ " + fc.failing + "</span> ";
      if (fc.pending) dots += "<span style='color:#fcd34d'>◑ " + fc.pending + "</span>";
      return { id: n.id, title: n.title, inner: n.emoji, r: n.r, gy: n.gy, data: n.url, cls: n.here ? "lc-sm-here" : "",
        fill: fc.passing && !fc.failing ? "#f0fdf4" : fc.failing ? "#fef2f2" : fc.pending ? "#fffbeb" : "",
        tip: "<strong>" + n.title + "</strong>" + (n.snippet ? "<br><span style='opacity:.7'>" + n.snippet + "</span>" : "")
          + (dots ? "<div class='lc-sm-tip-dots'>" + dots + "</div>" : "") };
    }), edges.map(function (e) {
      return { id: e.s.id + ">" + e.t.id, s: e.s.id, t: e.t.id, tree: e.kind === "tree", cls: "lc-sm-edge-" + (e.kind || "link"), bend: e.bi ? 9 : 0 };
    }));
    if (legend) container.appendChild(legend);
  }

  /* ── upgrade a .sitemap element ──────────────────────── */
  function upgradeSitemap(el) {
    if (el.dataset.lcSmDone) return; el.dataset.lcSmDone = "1";
    var a = el.querySelector("a");
    /* prefer path="…" (a repo path, never base-healed); else the href with any
       project base stripped — lcRebase heals the href for navigation. */
    /* "." is the default: a map with nothing to say means "chart where I
       live". Authors were writing path="." on every course page — a knob
       whose only common value is a constant belongs in the default. */
    var _rawPath = el.getAttribute("path") || (a ? a.getAttribute("href") : "") || ".";
    if (window.lcBase && _rawPath.indexOf(window.lcBase + "/") === 0) _rawPath = _rawPath.slice(window.lcBase.length);
    /* runner render (data-lc-src contract): the map charts the COURSE, and a
       relative path — "." for "this folder" — resolves against the rendered
       file's own directory, ../ included. Same reading as {: .embed }. */
    var runRoot = el.closest && el.closest(".lc-run[data-lc-src-repo]");
    var scanRepo = (runRoot && runRoot.dataset.lcSrcRepo) || _repo;
    var runBaseDir = "";
    if (runRoot && runRoot.dataset.lcSrcPath) {
      var _sp = runRoot.dataset.lcSrcPath;
      runBaseDir = _sp.indexOf("/") >= 0 ? _sp.split("/").slice(0, -1).join("/") : "";
    }
    var path;
    if (runRoot && !/^\//.test(_rawPath)) {
      var _stack = runBaseDir ? runBaseDir.split("/") : [];
      _rawPath.split("/").forEach(function (seg) {
        if (seg === "..") _stack.pop(); else if (seg && seg !== ".") _stack.push(seg);
      });
      path = _stack.join("/");
    } else {
      path = _rawPath.replace(/^\/+|\/+$/g, "");
    }
    var H = parseInt(el.getAttribute("height") || "420", 10);
    if (!path && !runRoot) { el.innerHTML = "<div class='lc-sm-msg'>⚠ set path</div>"; return; }
    el.style.height = H + "px";
    el.classList.add("lc-sitemap");   /* style + make the widget selectable now,
                                          not only after the async graph builds */
    el.innerHTML = "<div class='lc-sm-msg'>Loading graph…</div>";

    var pat = localStorage.getItem("lc_ed_pat") || "";
    var hdrs = pat ? { Authorization: "Bearer " + pat, "X-GitHub-Api-Version": "2022-11-28" } : {};
    function apiFetch(url) { return fetch(url, { headers: hdrs }).then(function (r) { if (!r.ok) throw new Error("HTTP " + r.status); return r.json(); }); }

    /* Enumerate from the build-time manifest, not the GitHub API — the lab repo
       is private, so api.github.com/contents 404s for anonymous visitors. The
       manifest + each page's raw .md are served from the public Pages site.
       API stays as a fallback for builds without a manifest. (Mirrors folder.md.) */
    var _smMd = function (rp) { return "/" + rp.replace(/^docs\//, ""); };
    function smFetchText(url) { return fetch(window.lcHref ? window.lcHref(url) : url).then(function (r) { return r.ok ? r.text() : null; }); }
    function smPage(rp) {
      return smFetchText(_smMd(rp)).then(function (text) {
        var slug = rp.replace(/^docs\//, "").replace(/\.md$/i, "");
        var base = rp.split("/").pop().replace(/\.md$/i, "").replace(/[-_]/g, " ").replace(/\b\w/g, function (c) { return c.toUpperCase(); });
        if (!text) return { id: slug, url: "/" + slug, title: base, snippet: "", rawLinks: [], fc: {} };
        var meta = smExtractMeta(text);
        return { id: slug, url: "/" + slug, title: meta.title || base, snippet: meta.snippet, rawLinks: smExtractLinks(text), fc: smFeatureCounts(text) };
      });
    }
    function smFromManifest(all) {
      if (!Array.isArray(all)) throw new Error("bad manifest");
      var prefix = path + "/";
      var paths = all.filter(function (rp) {
        if (rp.indexOf(prefix) !== 0) return false;
        var rest = rp.slice(prefix.length);
        return rest.indexOf("/") < 0 && /\.md$/i.test(rest);   // direct .md children only
      }).sort();
      return Promise.all(paths.map(smPage));
    }
    function apiListing() {
      return apiFetch("https://api.github.com/repos/" + _repo + "/contents/" + path)
      .then(function (files) {
        if (!Array.isArray(files)) throw new Error("Not a directory");
        var pages = files.filter(function (f) { return f.type === "file" && /\.md$/i.test(f.name); });
        return Promise.all(pages.map(function (f) {
          var slug = f.path.replace(/^docs\//, "").replace(/\.md$/i, "");
          return fetch(f.download_url).then(function (r) { return r.text(); }).then(function (text) {
            var meta = smExtractMeta(text);
            return {
              id: slug, url: "/" + slug,
              title: meta.title || f.name.replace(/\.md$/i, "").replace(/[-_]/g, " ").replace(/\b\w/g, function (c) { return c.toUpperCase(); }),
              snippet: meta.snippet,
              rawLinks: smExtractLinks(text),
              fc: smFeatureCounts(text)
            };
          });
        }));
      });
    }
    /* course map: ONE recursive tree call finds every public .md under the
       path — modules and their subfolders included; underscore segments
       stay private. Nodes open through the runner. */
    function rtListing() {
      return apiFetch("https://api.github.com/repos/" + scanRepo + "/git/trees/HEAD?recursive=1")
        .then(function (d) {
          var prefix = path ? path + "/" : "";
          var mds = (d.tree || []).filter(function (t) {
            if (t.type !== "blob" || !/\.md$/i.test(t.path)) return false;
            if (prefix && String(t.path).indexOf(prefix) !== 0) return false;
            return !String(t.path).slice(prefix.length).split("/").some(function (sg) { return sg.charAt(0) === "_"; });
          });
          if (!mds.length) throw new Error("No pages under " + (path || "this folder"));
          return Promise.all(mds.map(function (t) {
            return fetch("https://api.github.com/repos/" + scanRepo + "/contents/" + t.path,
                         { headers: Object.assign({ Accept: "application/vnd.github.v3.raw" }, hdrs) })
              .then(function (r) { return r.ok ? r.text() : null; })
              .then(function (text) {
                var slug = t.path.replace(/\.md$/i, "");
                var base = t.path.split("/").pop().replace(/\.md$/i, "").replace(/[-_]/g, " ").replace(/\b\w/g, function (c) { return c.toUpperCase(); });
                var url = "/run.html#src=gh:" + scanRepo + "/" + t.path;
                if (!text) return { id: slug, url: url, title: base, snippet: "", rawLinks: [], fc: {} };
                var meta = smExtractMeta(text);
                return { id: slug, url: url, title: meta.title || base, snippet: meta.snippet, rawLinks: smExtractLinks(text), fc: smFeatureCounts(text) };
              });
          }));
        });
    }
    (runRoot
      ? rtListing()
      : smFetchText("/assets/pages_index.json")
          .then(function (t) { return smFromManifest(JSON.parse(t)); })
          .catch(function () { return apiListing(); }))
      .then(function (pages) {
        /* Which of these dots is the page the reader is on? Under a runner
           render it is the rendered source file; on the site it is the
           pathname. Same slug shape as the nodes, so it just matches. */
        var hereId = "";
        if (runRoot && runRoot.dataset.lcSrcPath) {
          hereId = runRoot.dataset.lcSrcPath.replace(/\.md$/i, "");
        } else {
          hereId = String(location.pathname || "")
            .replace(window.lcBase || "", "")
            .replace(/^\/+/, "").replace(/\.html?$/i, "").replace(/\/$/, "");
          if (!hereId) hereId = "index";
        }
        renderGraph(el, pages, H, hereId);
      })
      .catch(function (e) { el.innerHTML = "<div class='lc-sm-msg'>⚠ " + e.message + "</div>"; });
  }

  /* ── boot ────────────────────────────────────────────── */
  function init(root) { (root || document).querySelectorAll(".sitemap").forEach(upgradeSitemap); }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", function () { init(); });
  else init();

  var _os = window.lcScanElement;
  window.lcScanElement = function (root) { if (_os) _os(root); root.querySelectorAll(".sitemap").forEach(upgradeSitemap); };

})();
</script>
