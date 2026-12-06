{%- comment -%}
Progress — the learner's own record of how far they got, in their bench.

  /__progress.txt   at the bench root, one line per page:

    # lc-progress v1
    # visit v_7Qx2mK9aPz      (the visit id: random, made once — see THE VISIT ID)
    gh:org/repo/courses/c/mod/page  3/4  2/2  2026-08-11T18:04Z
    crc 4f2a91c8

  quizzes won/answered · features green/total · when.

WHY A FILE AND NOT A DATABASE (Michel, 2026-08-11): *"learners use
multiple devices … they don't know where they are."* localStorage is per
browser, so a learner who opens the course on a phone looks like a learner
who never started. The bench already travels with them.

WHY TEXT AND NOT A BLOB. He asked for compact and binary. At ~60 bytes a
page it buys nothing, and an opaque file costs the two things the bench is
for: the teacher can read it, and the learner can see their own history.

WHY A CRC AND NOT A CIPHER. They own the repo; nothing stops a hand edit
in the GitHub web console, and nothing should — it is their space. So the
design DETECTS instead: the crc stops matching, and a web-console commit
is committed by `GitHub` (web-flow) rather than by the learner's own key.
Both are read by the classroom console's gradebook.

MERGE IS MONOTONIC — max per page, latest timestamp — so two devices
converge with no locking and no conflict resolution. Same rule score.md
already applies locally (K3: localStorage is the working copy, the bench
file is the durable record).

WHEN IT WRITES: on a save the learner already asked for. No timer — Michel
2026-08-11: *"I'm not a big fan of timers, some learners can be quick,
problems can arrive."* Every 💾 fires lc-bench-write and this rides along,
which works because the file holds EVERY page's counts: a quiz answered on
a page with no save still travels the next time anything is saved. The one
implicit write left is the flush on leaving, for the tail case of quizzes
answered and the tab closed.

Auto-included by docs/_layouts/default.html.
{%- endcomment -%}

<script>
(function () {
  if (window._lcProgressReady) return;
  window._lcProgressReady = true;

  /* DUNDER: PRIVATE, AND IT NEVER TRAVELS (Michel, 2026-08-12). The bench
     root is also a place people publish from — the lab itself is a bench
     when he tests. `__` is the one travel rule (code_chrome's lcTravels),
     so a record named this way is structurally incapable of reaching a
     course mirror, a hub, or pedia. His own test progression stays his. */
  var FILE = "/__progress.txt";        /* bench root: it outlives one lesson */
  var WAS  = "/progress.txt";          /* pre-dunder benches — read, never written */
  var HEAD = "# lc-progress v2";       /* v2: a fifth column, the bench each row was earned in;
                                          since 2026-10-26 a sixth, red/green proof runs (the struggle read) */

  /* A ROW HAS AN OWNER (Michel, 2026-09-17). Students' benches held HIS
     record — components pages from June, another class's modules — line
     for line the file at pedia's root: a misdirected app read it, the
     browser adopted every row, and the next flush wrote them all into
     the student's own bench. Jessica's office-hours points went the other
     way and reached nobody. So every row remembers the bench it was
     earned in: load adopts only that bench's rows, flush writes only
     rows earned here or not yet claimed, and switching benches on a
     shared device drops the previous bench's rows from the browser (they
     live in that bench). The site's own repo is never a bench: the file
     it would write is public, and it seeds everyone who lands there. */
  var SITE = {{ site.github.repository_nwo | default: "" | jsonify }};
  window.lcSiteRepo = SITE;            /* the one repo that is never a bench — read by the suite */
  var OWNER = "lc_progress_owner", LAST = "lc_progress_bench";
  function owners() { try { return JSON.parse(localStorage.getItem(OWNER) || "{}"); } catch (e) { return {}; } }
  function keepOwners(m) { try { localStorage.setItem(OWNER, JSON.stringify(m)); } catch (e) {} }
  function lastBench() { try { return localStorage.getItem(LAST) || ""; } catch (e) { return ""; } }
  function benchTarget() {
    if (!window.lcBench) return null;
    var t = window.lcBench.target(document.body) || {};
    if (!t.repo || !t.pat) return null;
    if (SITE && t.repo.toLowerCase() === String(SITE).toLowerCase()) return null;   /* the site is where you stand, not where you live */
    return t;
  }
  /* another bench's rows leave this browser when a new bench connects —
     they are safe in their own bench, and they must not be claimed here */
  function forget(bench) {
    var own = owners(), scores = {}, feats = {}, changed = false;
    try { scores = JSON.parse(localStorage.getItem("lc_scores") || "{}"); } catch (e) {}
    try { feats = JSON.parse(localStorage.getItem("lc_features") || "{}"); } catch (e) {}
    Object.keys(own).forEach(function (k) {
      if (!own[k] || own[k] === bench) return;
      delete scores[k]; delete own[k]; changed = true;
      Object.keys(feats).forEach(function (fk) { if (fk.indexOf(k + "#") === 0) delete feats[fk]; });
    });
    if (changed) {
      try { localStorage.setItem("lc_scores", JSON.stringify(scores)); localStorage.setItem("lc_features", JSON.stringify(feats)); } catch (e) {}
      keepOwners(own);
    }
  }

  /* CRC32 — small, standard, and enough to say "this file was edited by
     something other than the app". Not a signature: it cannot be, since the
     learner holds every key involved. */
  var TABLE = null;
  function crc32(str) {
    if (!TABLE) {
      TABLE = [];
      for (var n = 0; n < 256; n++) {
        var c = n;
        for (var k = 0; k < 8; k++) c = (c & 1) ? (0xEDB88320 ^ (c >>> 1)) : (c >>> 1);
        TABLE[n] = c >>> 0;
      }
    }
    var crc = 0xFFFFFFFF;
    var bytes = new TextEncoder().encode(str);
    for (var i = 0; i < bytes.length; i++)
      crc = TABLE[(crc ^ bytes[i]) & 0xFF] ^ (crc >>> 8);
    return ((crc ^ 0xFFFFFFFF) >>> 0).toString(16).padStart(8, "0");
  }

  /* THE VISIT ID (Michel, 2026-12-06: "a generic id that can lead us to the
     bench, while remaining anonymous for others" → "go visit id"). One line
     of the record, `# visit v_…`: ten random characters, made once, never
     derived from the login (a scramble of ~30 logins is undone by trying
     them all). It rides the visits a learner's page sends; only someone who
     reads the bench — the learner, the teacher — can tie it to a name. The
     record's own id wins: a second device adopts it on its next read. */
  var VID = "lc_visit_id";
  function vidMap() { try { return JSON.parse(localStorage.getItem(VID) || "{}"); } catch (e) { return {}; } }
  function keepVid(bench, id) {
    var m = vidMap(); if (m[bench] === id) return;
    m[bench] = id; try { localStorage.setItem(VID, JSON.stringify(m)); } catch (e) {}
  }
  function vidFor(bench) {
    var id = vidMap()[bench];
    if (id) return id;
    var A = "ABCDEFGHIJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz23456789", b = new Uint8Array(10);
    try { crypto.getRandomValues(b); } catch (e) { for (var i = 0; i < 10; i++) b[i] = Math.floor(Math.random() * 256); }
    id = "v_" + Array.prototype.map.call(b, function (x) { return A.charAt(x % A.length); }).join("");
    keepVid(bench, id);
    return id;
  }
  /* the id of the bench this page writes to, or "" (no bench: an anonymous visit) */
  window.lcVisitId = function () { var t = benchTarget(); return t ? vidFor(t.repo) : ""; };
  /* A SECOND DEVICE ASKS THE RECORD FIRST: until the bench's record is read, a
     new id would be this browser's own — the visits wait for "lc-visit-id" */
  var vidSettled = false;
  window.lcVisitIdPending = function () { var t = benchTarget(); return !!t && !vidSettled && !vidMap()[t.repo]; };
  function settleVid() {
    if (vidSettled) return;
    vidSettled = true;
    document.dispatchEvent(new CustomEvent("lc-visit-id"));
  }

  function rows() {
    var out = {};
    var scores = {}, feats = {};
    try { scores = JSON.parse(localStorage.getItem("lc_scores") || "{}"); } catch (e) {}
    try { feats = JSON.parse(localStorage.getItem("lc_features") || "{}"); } catch (e) {}
    Object.keys(scores).forEach(function (k) {
      var s = scores[k] || {};
      out[k] = { won: s.won || 0, total: s.total || 0, green: 0, feats: 0, ts: s.ts || "", red_runs: 0, green_runs: 0 };
    });
    Object.keys(feats).forEach(function (k) {
      var cut = k.lastIndexOf("#");
      if (cut < 0) return;
      var page = k.slice(0, cut), rec = feats[k] || {};
      var r = out[page] || (out[page] = { won: 0, total: 0, green: 0, feats: 0, ts: "", red_runs: 0, green_runs: 0 });
      r.feats++;
      if (rec.status === "passing") r.green++;
      r.red_runs += (rec.runs || {}).red || 0;
      r.green_runs += (rec.runs || {}).green || 0;
      if (rec.ts && rec.ts > r.ts) r.ts = rec.ts;
      /* the proof's own line (2026-11-08, the stamps): tags, status, first red, first green, runs */
      if (rec.tags || rec.first_green || rec.first_red)
        out[k] = { kind: "f", tags: rec.tags || "", status: rec.status === "passing" ? "green" : "red",
                   first_red: rec.first_red || "", first_green: rec.first_green || "",
                   red_runs: (rec.runs || {}).red || 0, green_runs: (rec.runs || {}).green || 0 };
    });
    var moments = {};
    try { moments = JSON.parse(localStorage.getItem("lc_quiz_moments") || "{}"); } catch (e) {}
    Object.keys(moments).forEach(function (k) {
      var m = moments[k] || {};
      out[k] = { kind: "q", seen: m.seen || "", first: m.first || "", correct: m.correct || "" };
    });
    var traced = {};
    try { traced = JSON.parse(localStorage.getItem(TRACE_ROWS) || "{}"); } catch (e) {}
    Object.keys(traced).forEach(function (k) { out[k] = traced[k]; });
    return out;
  }

  function serialise(map, bench, vid) {
    var lines = [HEAD];
    if (vid) lines.push("# visit " + vid);
    Object.keys(map).sort().forEach(function (k) {
      var r = map[k];
      if (r.kind === "f") { lines.push([k, "f", r.tags || "", r.status || "", r.first_red || "", r.first_green || "", (r.red_runs || 0) + "/" + (r.green_runs || 0)].join("\t")); return; }
      if (r.kind === "q") { lines.push([k, "q", r.seen || "", r.first || "", r.correct || ""].join("\t")); return; }
      if (r.kind === "c") { lines.push([k, "c", "1", r.typed || 0, r.page || 0, r.ext || 0, r.ext_n || 0, r.applied || 0, r.paths || ""].join("\t")); return; }
      if (r.kind === "t") { lines.push([k, "t", "1", r.tool || "", r.who || ""].join("\t")); return; }
      lines.push([k, r.won + "/" + r.total, r.green + "/" + r.feats, r.ts || "", r.bench || bench || "",
                  (r.red_runs || 0) + "/" + (r.green_runs || 0)].join("\t"));
    });
    var body = lines.join("\n") + "\n";
    return body + "crc " + crc32(body) + "\n";
  }

  /* returns { map, intact } — intact=false means the file was edited by
     something that did not recompute the crc */
  function parse(text) {
    var map = {}, body = [], crcSaid = null, vid = "";
    String(text || "").split("\n").forEach(function (line) {
      if (!line) return;
      if (line.indexOf("crc ") === 0) { crcSaid = line.slice(4).trim(); return; }
      body.push(line);
      var vm = /^# visit (v_[A-Za-z0-9]{10})\s*$/.exec(line);
      if (vm) { vid = vm[1]; return; }
      if (line.charAt(0) === "#") return;
      var p = line.split("\t");
      if (p.length < 3) return;
      if (p[1] === "f") { var fr = (p[6] || "0/0").split("/"); map[p[0]] = { kind: "f", tags: (p[2] || "").trim(), status: (p[3] || "").trim(), first_red: (p[4] || "").trim(), first_green: (p[5] || "").trim(), red_runs: +fr[0] || 0, green_runs: +fr[1] || 0 }; return; }
      if (p[1] === "q") { map[p[0]] = { kind: "q", seen: (p[2] || "").trim(), first: (p[3] || "").trim(), correct: (p[4] || "").trim() }; return; }
      if (p[1] === "c") { map[p[0]] = { kind: "c", typed: +p[3] || 0, page: +p[4] || 0, ext: +p[5] || 0, ext_n: +p[6] || 0, applied: +p[7] || 0, paths: (p[8] || "").trim() }; return; }
      if (p[1] === "t") { map[p[0]] = { kind: "t", tool: (p[3] || "").trim(), who: (p[4] || "").trim() }; return; }
      var q = (p[1] || "0/0").split("/"), f = (p[2] || "0/0").split("/"), u = (p[5] || "0/0").split("/");
      map[p[0]] = { won: +q[0] || 0, total: +q[1] || 0,
                    green: +f[0] || 0, feats: +f[1] || 0, ts: (p[3] || "").trim(),
                    bench: (p[4] || "").trim(), red_runs: +u[0] || 0, green_runs: +u[1] || 0 };
    });
    var recomputed = crc32(body.join("\n") + "\n");
    return { map: map, intact: !crcSaid || crcSaid === recomputed, vid: vid };
  }

  /* MAX WINS, ALWAYS. A phone that is one lesson behind must never undo a
     laptop's progress, and the merge has to be the same on both sides or
     they ping-pong forever. */
  function merge(a, b) {
    var out = {};
    [a, b].forEach(function (src) {
      Object.keys(src || {}).forEach(function (k) {
        var s = src[k];
        /* a stamp line merges on its own terms: the earliest moment wins, green outranks red */
        var earliest = function (a, b) { return !a ? (b || "") : !b ? a : (a < b ? a : b); };
        if (s.kind === "f") {
          var fo = out[k] && out[k].kind === "f" ? out[k] : (out[k] = { kind: "f", tags: "", status: "", first_red: "", first_green: "", red_runs: 0, green_runs: 0 });
          fo.tags = fo.tags || s.tags || ""; fo.status = (fo.status === "green" || s.status === "green") ? "green" : (fo.status || s.status || "");
          fo.first_red = earliest(fo.first_red, s.first_red); fo.first_green = earliest(fo.first_green, s.first_green);
          fo.red_runs = Math.max(fo.red_runs, s.red_runs || 0); fo.green_runs = Math.max(fo.green_runs, s.green_runs || 0);
          return;
        }
        if (s.kind === "c") { if (!out[k]) out[k] = s; return; }   /* a save's trace: one row, written once, never merged */
        if (s.kind === "t") { if (!out[k]) out[k] = s; return; }   /* a tool call: one row, written once */
        if (s.kind === "q") {
          var qo = out[k] && out[k].kind === "q" ? out[k] : (out[k] = { kind: "q", seen: "", first: "", correct: "" });
          qo.seen = earliest(qo.seen, s.seen); qo.first = earliest(qo.first, s.first); qo.correct = earliest(qo.correct, s.correct);
          return;
        }
        var r = out[k] || (out[k] = { won: 0, total: 0, green: 0, feats: 0, ts: "", bench: "", red_runs: 0, green_runs: 0 });
        if (s.bench && !r.bench) r.bench = s.bench;
        r.red_runs = Math.max(r.red_runs, s.red_runs || 0);
        r.green_runs = Math.max(r.green_runs, s.green_runs || 0);
        r.won = Math.max(r.won, s.won || 0);
        r.total = Math.max(r.total, s.total || 0);
        r.green = Math.max(r.green, s.green || 0);
        r.feats = Math.max(r.feats, s.feats || 0);
        if ((s.ts || "") > r.ts) r.ts = s.ts || "";
      });
    });
    return out;
  }

  /* the bench's record, folded back into this browser's working copy so a
     second device opens the course where the first one left it */
  function adopt(map) {
    var scores = {};
    try { scores = JSON.parse(localStorage.getItem("lc_scores") || "{}"); } catch (e) {}
    var changed = false;
    Object.keys(map).forEach(function (k) {
      var r = map[k], s = scores[k] || { won: 0, total: 0 };
      if (r.kind) return;                       /* a stamp line is read, never a score */
      /* the proofs travel as counts (the bench keeps no feature ids): the
         recap reads them beside the browser's own (2026-11-03, a student's
         "proofs not registering" on a second browser) */
      if ((r.won > (s.won || 0)) || (r.total > (s.total || 0)) || ((r.green || 0) > (s.green || 0))) {
        scores[k] = { won: Math.max(s.won || 0, r.won),
                      total: Math.max(s.total || 0, r.total),
                      quizzes: Math.max(s.quizzes || 0, r.total), ts: r.ts || s.ts,
                      green: Math.max(s.green || 0, r.green || 0), feats: Math.max(s.feats || 0, r.feats || 0) };
        changed = true;
      }
    });
    if (changed) { try { localStorage.setItem("lc_scores", JSON.stringify(scores)); } catch (e) {} }
    return changed;
  }

  var sha = null, loaded = false, lastWritten = "";

  /* ONCE PER SESSION, NOT ONCE PER PAGE. A learner walks five lesson pages
     in a module; re-reading the same file five times is five requests to
     learn nothing new. sessionStorage forgets on close, which is exactly
     when a second device may have moved. */
  function readAlready() {
    try { return sessionStorage.getItem("lc_progress_read") === "1"; } catch (e) { return false; }
  }
  function markRead() {
    try { sessionStorage.setItem("lc_progress_read", "1"); } catch (e) {}
  }

  /* the fork's course rows, adopted as UNOWNED: the next flush claims them
     for the bench the page is now paired with. Max-per-page, nothing lowered. */
  function reclaim(text, prefix) {
    var got = parse(text), mine = {}, own = owners(), any = false;
    Object.keys(got.map).forEach(function (k) {
      if (prefix && k.indexOf(prefix) !== 0) return;
      mine[k] = got.map[k]; delete own[k]; any = true;
    });
    if (!any) return false;
    keepOwners(own);
    adopt(mine);
    return true;
  }

  function load() {
    var pre = (window.lcBench && window.lcBench.repair) ? window.lcBench.repair() : Promise.resolve(null);
    return pre.then(function () { return loadNow(); }, function () { return loadNow(); })
      .then(function (r) { settleVid(); return r; }, function (e) { settleVid(); throw e; });
  }
  function loadNow(force) {
    var t = benchTarget();
    if (!t) return Promise.resolve(false);
    var switched = lastBench() !== t.repo;
    if (!force && (loaded || (readAlready() && !switched))) return Promise.resolve(false);
    loaded = true;
    if (switched) {
      forget(t.repo);
      try { localStorage.setItem(LAST, t.repo); } catch (e) {}
    }
    /* one migration, no ceremony: a bench written before the rename still
       has the old name — read it once, and the next flush lands the dunder */
    return window.lcBench.peek(FILE, document.body).then(function (f) {
      return f ? f : window.lcBench.peek(WAS, document.body).then(function (old) {
        return old ? { text: old.text, sha: null } : null;
      });
    }).then(function (f) {
      if (!f) return false;
      sha = f.sha;
      markRead();
      var got = parse(f.text), mine = {}, own = owners();
      if (got.vid) keepVid(t.repo, got.vid);
      /* only this bench's rows come home; a row stamped with another bench
         (a merge from before v2) stays in the file for the scrub to see */
      Object.keys(got.map).forEach(function (k) {
        var b = got.map[k].bench || "";
        if (b && b !== t.repo) return;
        mine[k] = got.map[k]; own[k] = t.repo;
      });
      keepOwners(own);
      var did = adopt(mine);
      var saved = "";
      Object.keys(mine).forEach(function (k) { if ((mine[k].ts || "") > saved) saved = mine[k].ts || ""; });
      try { localStorage.setItem(SRC, JSON.stringify({ bench: t.repo, saved: saved, read: new Date().toISOString() })); } catch (e) {}
      if (did || force) document.dispatchEvent(new CustomEvent("lc-progress-loaded"));
      return did;
    }).catch(function () { return false; });
  }

  function flush() {
    var t = benchTarget();
    if (!t) return Promise.resolve(false);
    var mine = rows(), own = owners(), claimed = false;
    /* earned here or not yet claimed → this bench's, now; another bench's → never */
    Object.keys(mine).forEach(function (k) {
      if (own[k] && own[k] !== t.repo) { delete mine[k]; return; }
      if (!own[k]) { own[k] = t.repo; claimed = true; }
    });
    if (claimed) keepOwners(own);
    if (!Object.keys(mine).length) return Promise.resolve(false);
    /* NOTHING NEW IS NOT A COMMIT. Several saves on one page each call
       this, and so does leaving — without a guard the same bytes land
       twice, which is noise in the very history the gradebook reads. */
    var fingerprint = serialise(mine);
    if (fingerprint === lastWritten) return Promise.resolve(false);
    lastWritten = fingerprint;
    /* re-read before writing: the other device may have moved since load,
       and merging what is there is the whole reason this needs no locking */
    return window.lcBench.peek(FILE, document.body).then(function (f) {
      var got = f ? parse(f.text) : { map: {}, vid: "" };
      if (f) sha = f.sha;
      if (got.vid) keepVid(t.repo, got.vid);
      var text = serialise(merge(got.map, mine), t.repo, got.vid || vidFor(t.repo));
      return window.lcBench.write(FILE, text, "📊 progress", sha, document.body)
        .then(function (s) { sha = s || sha; return true; });
    }).catch(function () { return false; });
  }

  /* NO TIMER (Michel, 2026-08-11: *"I'm not a big fan of timers, some
     learners can be quick, problems can arrive"*). The record rides on a
     write the learner already asked for — every 💾 on a pad, a grid or a
     page slot. It costs no new request pattern and no new gesture, and it
     lands at the moment they are already thinking "keep this".

     It works because __progress.txt carries EVERY page's counts, not just
     this page's: a quiz answered on a page with no 💾 still travels the
     next time they save anything, anywhere. */
  document.addEventListener("lc-bench-write", function (ev) {
    var path = (ev && ev.detail && ev.detail.path) || "";
    if (path.indexOf("progress.txt") >= 0) return;   /* our own write (either name) */
    traceCut();
    flush();
  });

  /* THE TRACE (Michel, 2026-11-19: "by page, in the progress record, in a
     less explicit way, but easy to collect for research by deterministic
     code"; "stay discrete but not penalize … match a paste with any part
     from that page, including agent's output, and keep the provenance").
     Per page, between two saves: characters typed, pasted from a part of
     this page (which part, into which part), pasted from elsewhere (and how
     many pastes), written by the page itself (a button's Apply, ⬇ Add).
     Only counts and part ids — never the text. Kept in this browser until
     a 💾 on the page cuts them into ONE row of the record:
        <page>@<save time>  c  1  typed  page  elsewhere  pastes  applied  from>to:n;…
     (`~` is elsewhere; `>` a paste, `=>` the page's own write). Nothing is shown, nothing is blocked, nothing is
     scored; a save with nothing to count writes nothing. Pastes under 40
     characters are ignored: a name, a fix. */
  var TRACE_ROWS = "lc_trace_rows", TRACE_MIN = 40;
  var traceNow = {}, traceCopies = [], traceActor = null, traceQuiet = 0;
  function tracePage() { return window.lcPageScores ? window.lcPageScores.norm() : location.pathname; }
  function traceBucket() {
    var k = tracePage();
    return traceNow[k] || (traceNow[k] = { typed: 0, page: 0, ext: 0, ext_n: 0, applied: 0, paths: {} });
  }
  function tracePart(el) {
    var p = el && el.closest ? el.closest("[data-lc-id]") : null;
    return p ? p.getAttribute("data-lc-id") : "page";
  }
  function traceNorm(t) { return String(t || "").replace(/\s+/g, " ").trim(); }
  function traceTextOf(el) {
    if (!el) return "";
    var ta = el.matches && el.matches("textarea, input") ? el : el.querySelector && el.querySelector("textarea");
    var v = el.getAttribute && el.getAttribute("data-lc-value");
    if (v) { try { var j = JSON.parse(v); if (j && typeof j.text === "string") return j.text; } catch (e) {} }
    return (ta && ta.value ? ta.value + "\n" : "") + (el.innerText || el.textContent || "");
  }
  /* where a paste came from: something copied on this page, else the
     smallest part of the page whose text holds it, else elsewhere (~) */
  function traceSource(text, intoEl) {
    var n = traceNorm(text);
    for (var i = traceCopies.length - 1; i >= 0; i--) if (traceCopies[i].text.indexOf(n) >= 0) return traceCopies[i].from;
    var best = null, bestLen = Infinity;
    document.querySelectorAll("[data-lc-id]").forEach(function (el) {
      if (intoEl && (el === intoEl || el.contains(intoEl))) return;
      var t = traceNorm(traceTextOf(el));
      if (t.length < bestLen && t.indexOf(n) >= 0) { best = el.getAttribute("data-lc-id"); bestLen = t.length; }
    });
    return best || "~";
  }
  function traceAdd(from, to, n, kind) {
    var b = traceBucket(), key = from + (kind === "applied" ? "=>" : ">") + to;   /* => the page wrote it, > it was pasted */
    b.paths[key] = (b.paths[key] || 0) + n;
    if (kind === "applied") b.applied += n;
    else if (from === "~") { b.ext += n; b.ext_n++; }
    else b.page += n;
  }
  document.addEventListener("copy", function () {
    var sel = window.getSelection ? window.getSelection() : null, t = traceNorm(sel ? String(sel) : "");
    if (t.length < TRACE_MIN) return;
    traceCopies.push({ text: t, from: tracePart(sel && sel.anchorNode ? (sel.anchorNode.nodeType === 1 ? sel.anchorNode : sel.anchorNode.parentElement) : null) });
    if (traceCopies.length > 20) traceCopies.shift();
  }, true);
  document.addEventListener("pointerdown", function (ev) { traceActor = { part: tracePart(ev.target), at: Date.now() }; }, true);
  document.addEventListener("paste", function (ev) {
    var t = ev.clipboardData ? ev.clipboardData.getData("text/plain") : "";
    if (!t || t.length < TRACE_MIN) return;
    var into = ev.target && ev.target.closest ? ev.target.closest("[data-lc-id]") : null;
    traceAdd(traceSource(t, into), tracePart(ev.target), t.length, "paste");
  }, true);
  document.addEventListener("input", function (ev) {
    if (traceQuiet || !ev.inputType || !ev.data) return;
    if (ev.inputType === "insertText" || ev.inputType === "insertCompositionText" || ev.inputType === "insertReplacementText")
      traceBucket().typed += ev.data.length;
  }, true);
  window.lcTrace = {
    /* the page wrote into a part (a button's Apply, ⬇ Add): who pressed, what grew */
    applied: function (toEl, n) {
      if (!(n > 0)) return;
      var from = traceActor && Date.now() - traceActor.at < 5000 ? traceActor.part : "page";
      traceAdd(from, tracePart(toEl), n, "applied");
    },
    /* the page's own edits are not typing */
    quiet: function (fn) { traceQuiet++; try { return fn(); } finally { traceQuiet--; } },
    now: function () { return traceNow[tracePage()] || null; },
    /* AN ASSISTANT CALLED A TOOL OF THE PAGE (Michel, 2026-11-21: "the smallest
       MCP … with tracing in the bench, similar to the one we trace for our own
       agents and doc"). A tool is never called by a click, so this row is the
       one certain sign that an assistant acted on the page:
         <page>@<time>  t  1  <tool>  <who it said it was>
       It travels with the next save, like every other row. */
    tool: function (name, who) {
      var all = {}, at = Date.now(), key;
      try { all = JSON.parse(localStorage.getItem(TRACE_ROWS) || "{}"); } catch (e) {}
      do { key = tracePage() + "@" + new Date(at).toISOString().replace(/\.\d+Z$/, "Z"); at += 1000; } while (all[key]);
      all[key] = { kind: "t", tool: String(name || "").replace(/\s+/g, " ").slice(0, 60),
                   who: String(who || "").replace(/\s+/g, " ").trim().slice(0, 60) };
      try { localStorage.setItem(TRACE_ROWS, JSON.stringify(all)); } catch (e) {}
    }
  };
  function traceCut() {
    var k = tracePage(), b = traceNow[k];
    if (!b || !(b.typed || b.page || b.ext || b.applied)) return;
    var paths = Object.keys(b.paths).sort().map(function (p) { return p + ":" + b.paths[p]; }).join(";");
    var all = {};
    try { all = JSON.parse(localStorage.getItem(TRACE_ROWS) || "{}"); } catch (e) {}
    all[k + "@" + new Date().toISOString().replace(/\.\d+Z$/, "Z")] = { kind: "c", typed: b.typed, page: b.page, ext: b.ext, ext_n: b.ext_n, applied: b.applied, paths: paths };
    try { localStorage.setItem(TRACE_ROWS, JSON.stringify(all)); } catch (e) {}
    delete traceNow[k];
  }
  /* LEAVING IS THE OTHER TRIGGER, AND ON A PHONE IT IS NOT `pagehide`.
     iOS backgrounds a tab without firing pagehide reliably —
     visibilitychange is the hook that always fires there. This is the ONLY
     implicit write left, and it exists for one case: quizzes answered on a
     page the learner then closes without saving anything. The fingerprint
     guard makes it a no-op whenever the work already travelled. */
  function leaving() { flush(); }
  document.addEventListener("visibilitychange", function () {
    if (document.visibilityState === "hidden") leaving();
  });
  window.addEventListener("pagehide", leaving);

  /* WHERE THE NUMBERS COME FROM (Michel, 2026-11-03: "be explicit … bench
     vs browser … add a refresh score from bench", frugal with GitHub): the
     browser counts on its own; the bench is read once a session, and again
     only when the learner asks. source() says which, refresh() is the ask —
     one read of __progress.txt, merged max-per-page, nothing ever lowered. */
  var SRC = "lc_progress_src";
  function source() {
    var t = benchTarget(), rec = null;
    try { rec = JSON.parse(localStorage.getItem(SRC) || "null"); } catch (e) {}
    if (rec && t && rec.bench !== t.repo) rec = null;
    return { bench: t ? t.repo : "", saved: rec ? rec.saved || "" : "", read: rec ? rec.read || "" : "" };
  }
  function refresh() {
    if (!benchTarget()) return Promise.resolve({ ok: false, why: "no bench connected" });
    loaded = true;
    return loadNow(true).then(function (changed) {
      var src = source();
      return src.read ? { ok: true, changed: !!changed } : { ok: false, why: "your bench has no record yet" };
    }, function () { return { ok: false, why: "your bench could not be read" }; });
  }

  window.lcProgress = { load: load, flush: flush, rows: rows, reclaim: reclaim,
                        parse: parse, merge: merge, serialise: serialise, crc32: crc32,
                        source: source, refresh: refresh };

  if (document.readyState === "loading")
    document.addEventListener("DOMContentLoaded", function () { setTimeout(load, 600); });
  else setTimeout(load, 600);
})();
</script>
