{%- comment -%}
Runner (RT) — Phase A. Renders a raw-markdown source into live components using
the SAME client-side pipeline as the editor preview (marked → inline IAL →
block IAL via lcApplyIAL → lcScanElement). Behaviour parity with Jekyll, not
identical DOM. Activated by IAL {: .runner } on the /run page.

Phase A: #src=<url-to-raw-markdown> (public, no auth). Later phases add
gh:owner/repo/path (private benches via PAT) and edit/commit. The page stays
pure md + IAL (P1); all logic lives here in the engine.

The bar replaces the /run page title while a source renders and names the
source (the working hint). Two zones, by repo: the VAULT is read-only
(repo privacy); a BENCH is the learner's own repo, edited directly. New
weekly modules arrive as NEW files via Sync, so they never conflict with
files a learner is already working in.
{%- endcomment -%}
<style>
/* the bar IS the runner's presence: it replaces the page title, names what is
   rendering (the working hint), and carries ownership + actions on benches */
.lc-run-bar { font-size: 0.85em; color: #6b7280; border: 1px solid #e5e7eb; border-radius: 8px; padding: 0.45em 0.8em; margin-bottom: 1.1em; }
.lc-run-bar .lc-run-chip { font-family: monospace; }
.lc-run-bar a { color: #0066cc; text-decoration: none; font-weight: 600; }
.lc-run-bar.lc-run-vault { background: #fff8e6; border-color: #f0d98a; }
.lc-run-bar .lc-run-badge { font-weight: 700; color: #8a6d00; }
/* AN EMBEDDED RUNNER IS ANOTHER FILE, INJECTED — and a reader who cannot see
   where the lesson stops and the injected thing starts is back to the blurry
   mixture the seam went after (Michel, 2026-08-14: *"keeping a nice border
   all around when injected in the lesson"*). The page-level runner IS the
   page and gets none of this. */
.lc-runner-embed {
  border: 1px solid #dbe3ec; border-radius: 10px;
  padding: 1.1em 1.3em; margin: 1.4em 0; background: #fbfcfe;
}
/* quiet="true": the file runs — its datasets, classes and queries join the
   page — and nothing is drawn (Michel, 2026-10-31, module 08: "why the frame
   The projects? It's useless there"). Data a page needs, not a window. */
.lc-runner-quiet { display: none !important; }
.lc-runner-embed > .lc-run > :first-child { margin-top: 0; }
.lc-runner-embed > .lc-run > :last-child { margin-bottom: 0; }
/* the injected file's own H1 names it for someone opening it alone; inside a
   lesson the lesson's heading already said it */
.lc-runner-embed > .lc-run > h1 { display: none; }
/* ONE APP, ONE FRAME (Michel, 2026-10-25: "the moment I ship an app is
   exactly the moment to define the scope — a frame for the whole app; inside
   it I pick things, and it is my responsibility as designer"). Inside an app
   — the decorated pad's app chrome, a shipped copy (its window, or the page
   a phone opens) — an embed WITHOUT a title is a part of the app: no box of
   its own. With a title it is an app inside the app: it keeps its window. */
.lc-mdpad-app .lc-runner-embed:not(.lc-runner-win),
.lc-run[data-lc-app] .lc-runner-embed:not(.lc-runner-win) {
  border: 0; border-radius: 0; padding: 0; margin: 0.9em 0; background: transparent;
}
/* A WINDOW IN A WINDOW HAS NO FRAME (Michel, 2026-11-20, on Demo's POC —
   Canvas, the lesson, the POC's window, its tabs, the brief's window, its
   tabs, the map's window: "how many app frames in app frames we really
   need? … KISS"). This closes the second half of the rule above: inside an
   app or inside another window, a TITLED embed loses its frame too — no
   dots, no border, no padding of its own. Under a tab, the tab is its name
   and the bar goes; anywhere else the title stays, as a plain caption. One
   frame: the outermost. */
.lc-mdpad-app .lc-runner-win, .lc-run[data-lc-app] .lc-runner-win, .lc-runner-win .lc-runner-win {
  border: 0; border-radius: 0; background: transparent; margin: 0.9em 0; overflow: visible;
}
.lc-mdpad-app .lc-runner-win > .lc-win-bar, .lc-run[data-lc-app] .lc-runner-win > .lc-win-bar,
.lc-runner-win .lc-runner-win > .lc-win-bar { background: none; border: 0; padding: 0 0 0.3em; }
.lc-mdpad-app .lc-runner-win > .lc-win-bar .lc-win-dots, .lc-run[data-lc-app] .lc-runner-win > .lc-win-bar .lc-win-dots,
.lc-runner-win .lc-runner-win > .lc-win-bar .lc-win-dots { display: none; }
.lc-mdpad-app .lc-runner-win > .lc-win-bar .lc-win-title, .lc-run[data-lc-app] .lc-runner-win > .lc-win-bar .lc-win-title,
.lc-runner-win .lc-runner-win > .lc-win-bar .lc-win-title { text-align: left; padding-right: 0; color: #6b7280; }
.lc-mdpad-app .lc-runner-win > .lc-run, .lc-run[data-lc-app] .lc-runner-win > .lc-run, .lc-runner-win .lc-runner-win > .lc-run,
.lc-mdpad-app .lc-runner-win > .lc-run-status, .lc-run[data-lc-app] .lc-runner-win > .lc-run-status,
.lc-runner-win .lc-runner-win > .lc-run-status { padding: 0; }
.lc-mdpad-app .lc-tab-panel > .lc-runner-win > .lc-win-bar, .lc-run[data-lc-app] .lc-tab-panel > .lc-runner-win > .lc-win-bar,
.lc-runner-win .lc-tab-panel > .lc-runner-win > .lc-win-bar { display: none; }
/* THE FRAME STAYS, THE CONTENT SCROLLS (Michel, 2026-10-25: "that outer
   frame to remain a stable fixed menu on top, with the content scrolling
   inside"). A shipped app's window in a lesson keeps its bar and scrolls its
   body; the page a phone opens pins the app's own title as that bar, under
   the site's top bar (none when embedded). */
.lc-runner-win:has(> .lc-run[data-lc-app]) > .lc-run { max-height: 75vh; overflow: auto; }
/* the app's own bar, fixed on top; the site's bar and footer step aside */
.lc-app-bar {
  position: fixed; top: 0; left: 0; right: 0; z-index: 1001; height: 52px; box-sizing: border-box;
  display: flex; align-items: center; gap: 0.7em; padding: 0 max(1em, env(safe-area-inset-left));
  background: #1e293b; color: #f8fafc; font-size: 1.1em; font-weight: 600;
}
.lc-app-bar .lc-app-title { flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.lc-app-bar .lc-app-by { width: 30px; height: 30px; border-radius: 50%; border: 2px solid #475569; }
.lc-app-bar .lc-app-more { position: relative; }
.lc-app-bar .lc-app-more > summary { list-style: none; cursor: pointer; padding: 0.1em 0.5em; border-radius: 8px; font-size: 1.2em; line-height: 1; }
.lc-app-bar .lc-app-more > summary::-webkit-details-marker { display: none; }
.lc-app-bar .lc-app-more[open] > summary { background: #334155; }
.lc-app-bar .lc-app-menu { position: absolute; right: 0; top: 2.4em; min-width: 230px; background: #fff; color: #1f2937;
  border: 1px solid #e5e7eb; border-radius: 10px; box-shadow: 0 10px 30px rgba(15,23,42,.2); padding: 0.4em; font-size: 0.8em; font-weight: 500; }
.lc-app-bar .lc-app-menu > * { display: block; width: 100%; text-align: left; padding: 0.55em 0.7em; border: 0; background: none;
  font: inherit; color: inherit; text-decoration: none; border-radius: 6px; box-sizing: border-box; }
.lc-app-bar .lc-app-menu > button, .lc-app-bar .lc-app-menu > a { cursor: pointer; }
.lc-app-bar .lc-app-menu > button:hover, .lc-app-bar .lc-app-menu > a:hover { background: #f1f5f9; }
.lc-app-bar .lc-app-copy, .lc-app-bar .lc-app-engine { color: #64748b; font-family: ui-monospace, Menlo, monospace; }
.lc-app-bar .lc-app-author { font-weight: 600; }
html.lc-app-mode #lc-topbar, html.lc-app-mode .lc-run-bar, html.lc-app-mode #lc-engine { display: none !important; }
/* A SHIPPED COPY IS FROZEN (Michel, 2026-10-25: "go hide save, as well as
   edit in the mode pill"): no save frame, no save bar, no editor — the
   reader sees exactly what was shipped */
.lc-run[data-lc-app] .lc-bench-head, .lc-run[data-lc-app] .lc-dg-savebar,
.lc-run[data-lc-app] .lc-mdpad-keep, html.lc-app-mode #lc-bl-edit-btn, html.lc-app-mode #ed-fab { display: none !important; }
.lc-run[data-lc-app] .lc-bench-slot { border: 0; padding: 0; margin: 0; background: none; box-shadow: none; }
html.lc-app-mode body { padding-top: 52px !important; }
html.lc-app-mode .markdown-body { padding-top: 0; }
html.lc-app-mode .lc-run > section:first-child > :first-child { margin-top: 0; }
/* the app's menu: its first tabs, moved into the bar on a computer; on a
   phone the same buttons are a thumb bar at the bottom */
html.lc-app-mode .lc-tabs.lc-app-tabs { border: 0; overflow: visible; }
.lc-app-bar .lc-app-nav { display: flex; align-self: stretch; }
.lc-app-bar:not(.lc-app-has-nav) .lc-app-nav { display: none; }
@media (min-width: 701px) {
  .lc-app-bar.lc-app-has-nav .lc-app-title { flex: 0 1 auto; margin-right: 0.6em; }
  .lc-app-bar.lc-app-has-nav .lc-app-nav { flex: 1; }
}
.lc-app-bar .lc-app-nav .lc-tab-bar { display: flex; background: transparent; border: 0; }
.lc-app-bar .lc-app-nav .lc-tab-btn { color: #cbd5e1; border: 0; background: transparent; font-size: 0.82em; font-weight: 600; padding: 0 1em; height: 100%; }
.lc-app-bar .lc-app-nav .lc-tab-btn:hover { background: #334155; color: #fff; }
.lc-app-bar .lc-app-nav .lc-tab-btn.active { color: #fff; background: transparent; box-shadow: inset 0 -3px 0 #60a5fa; }
@media (max-width: 700px) {
  html.lc-app-mode body { padding-bottom: calc(72px + env(safe-area-inset-bottom)) !important; }
  html.lc-app-mode .markdown-body { padding-left: 0.6rem; padding-right: 0.6rem; }
  html.lc-app-mode .lc-tabs > .lc-tab-panel { padding: 0.8em 0.1em; }
  .lc-app-bar .lc-app-nav {
    position: fixed; left: 0; right: 0; bottom: 0; z-index: 1001;
    background: #fff; border-top: 1px solid #e2e8f0; box-shadow: 0 -4px 14px rgba(15,23,42,.08);
    padding-bottom: env(safe-area-inset-bottom);
  }
  .lc-app-bar .lc-app-nav .lc-tab-bar { flex: 1; }
  .lc-app-bar .lc-app-nav .lc-tab-btn {
    flex: 1; height: auto; min-height: 60px; color: #475569; font-size: 0.78em; line-height: 1.25; padding: 0.5em 0.2em;
  }
  .lc-app-bar .lc-app-nav .lc-tab-btn:hover { background: #f8fbff; color: #0f172a; }
  .lc-app-bar .lc-app-nav .lc-tab-btn.active { color: #0066cc; background: #f8fbff; box-shadow: inset 0 3px 0 #0066cc; }
  /* the floaters stand above the thumb bar, on top of it: gear left, Doc right */
  html.lc-app-mode .lc-slides-fab { bottom: calc(76px + env(safe-area-inset-bottom)); z-index: 1002; }
  html.lc-app-mode .lc-guide-seed { bottom: calc(76px + env(safe-area-inset-bottom)); z-index: 1002; }
  html.lc-app-mode .lc-guide-menu, html.lc-app-mode .lc-guide-ask { bottom: calc(130px + env(safe-area-inset-bottom)); z-index: 1003; }
  html.lc-app-mode .lc-guide-hello { bottom: calc(82px + env(safe-area-inset-bottom)); z-index: 1003; }
}
/* in a lesson, the shipped window and the pad keep the app's tabs under
   their bar while the body scrolls */
.lc-run[data-lc-ship-bay] .lc-tabs, .lc-mdpad-appbody .lc-tabs { overflow: visible; }
.lc-run[data-lc-ship-bay] > .lc-tabs > .lc-tab-bar, .lc-run[data-lc-ship-bay] > section > .lc-tabs > .lc-tab-bar,
.lc-mdpad-appbody .lc-tabs > .lc-tab-bar { position: sticky; top: 0; z-index: 6; }
@media print { .lc-runner-embed { background: #fff; } }

/* ── title="…" — the injected file wears a window ─────────────────────────
   A border says "another file". A TITLE BAR says "an application" (Michel,
   2026-08-15: *"simulate a macos top border window to make it like a desktop
   app… even if it's embedded in a lesson page"*). Same box, one strip on
   top, so a lesson can show a real app looking like a real app.

   THE DOTS ARE PAINT, NOT BUTTONS. They are aria-hidden, take no focus and
   carry no pointer cursor: a control that looks like a control and does
   nothing is a lie told to a beginner. Everything the reader can actually
   press stays inside the window. */
.lc-runner-win { padding: 0; overflow: hidden; }
.lc-runner-win > .lc-win-bar {
  display: flex; align-items: center; gap: 0.6em;
  padding: 0.5em 0.9em;
  background: linear-gradient(#fbfbfd, #eef0f4);
  border-bottom: 1px solid #dbe3ec;
  user-select: none;
}
.lc-win-dots { display: inline-flex; gap: 6px; flex: none; }
.lc-win-dots i { width: 11px; height: 11px; border-radius: 50%; display: block; }
.lc-win-dots i:nth-child(1) { background: #ff5f57; }
.lc-win-dots i:nth-child(2) { background: #febc2e; }
.lc-win-dots i:nth-child(3) { background: #28c840; }
.lc-win-title {
  flex: 1; min-width: 0; text-align: center;
  font-size: 0.86em; font-weight: 600; color: #3f4650;
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
  /* the dots sit left; this keeps the title optically centred in the bar */
  padding-right: 45px;
}
.lc-runner-win > .lc-run-status { padding: 0.6em 1.3em; }
.lc-runner-win > .lc-run { padding: 1.1em 1.3em; }
@media (max-width: 600px) {
  .lc-win-title { padding-right: 0; text-align: left; }
}
@media print {
  /* a window frame is screen furniture; on paper the title is the useful half */
  .lc-win-dots { display: none; }
  .lc-runner-win > .lc-win-bar { background: none; }
  .lc-win-title { text-align: left; padding-right: 0; }
}
</style>
<script>
(function () {
  /* the place a key is pasted, by road: the class door's ⚙️ Setup when the
     address names a class (hub= or crumb=), the Get started pill otherwise */
  /* THE NEW KEY GOES WHERE THE OLD ONE DIED (David, 2026-10-14): inside
     Canvas the course frame keeps its own copy of the key, and a key fixed
     on another page — another tab, another door — never reached the copy
     this page reads. So the dead-key line carries its own box: checked
     live, stored HERE, read back, then the page reloads. A frame that
     cannot store says so, with the browser's own setting to change. */
  function keyHere() {
    return "<form class=\"lc-key-here\" autocomplete=\"on\" style=\"display:flex;gap:0.4em;flex-wrap:wrap;align-items:center;margin:0.4em 0\">" +
      "<input type=\"text\" name=\"username\" value=\"lc-course-key\" autocomplete=\"username\" tabindex=\"-1\" readonly aria-hidden=\"true\" style=\"position:absolute;left:-9999px\">" +
      "<input type=\"password\" name=\"password\" autocomplete=\"current-password\" placeholder=\"ghp_…\" spellcheck=\"false\" aria-label=\"Your new course key\" style=\"flex:1;min-width:12em;padding:0.35em 0.6em;border:1px solid #d0d7de;border-radius:6px\">" +
      "<button type=\"submit\" style=\"padding:0.35em 0.9em;border-radius:6px;border:1px solid #0066cc;background:#0066cc;color:#fff;font-weight:600;cursor:pointer\">Save my key ✓</button>" +
      "<span class=\"lc-key-here-msg\" style=\"flex-basis:100%\"></span></form>";
  }
  function wireKeyHere(root) {
    var f = root.querySelector(".lc-key-here"); if (!f) return;
    var out = f.querySelector(".lc-key-here-msg");
    f.addEventListener("submit", function (e) {
      e.preventDefault();
      var val = (f.querySelector("input[type=password]").value || "").trim();
      if (!val) return;
      out.textContent = "Checking…";
      fetch("https://api.github.com/user", { headers: { Authorization: "Bearer " + val, "X-GitHub-Api-Version": "2022-11-28" }, cache: "no-store" })
        .then(function (r) { return r.ok ? r.json() : null; })
        .then(function (u) {
          if (!u) { out.textContent = "❌ GitHub does not recognise this key — expired, revoked, or mistyped."; return; }
          var kept = false;
          try {
            localStorage.setItem("lc_ed_pat", val);
            localStorage.setItem("lc_gh_user", JSON.stringify(u));
            localStorage.setItem("lc_gh_user_for", val);
            kept = localStorage.getItem("lc_ed_pat") === val;
          } catch (e2) {}
          if (!kept) {
            out.innerHTML = "⚠️ Your browser does not let the course remember the key inside Canvas. " +
              "Firefox: on the Canvas page, click the shield left of the address → turn Enhanced Tracking Protection off for this site. " +
              "Chrome: Settings → Privacy and security → Third-party cookies → allow <b>" + location.hostname + "</b>. Then reload.";
            return;
          }
          out.textContent = "✅ Key saved, @" + (u.login || "you") + " — reloading…";
          setTimeout(function () { location.reload(); }, 600);
        })
        .catch(function () { out.textContent = "❌ Could not reach GitHub — check the connection and try again."; });
    });
  }
  function pasteWhere(verb) {
    var q = null; try { q = new URLSearchParams(location.search); } catch (e) {}
    var framed = q && (q.get("hub") || q.get("crumb"));
    if (framed && window.lcClassDoor) {
      var d = window.lcClassDoor(); d = window.lcHref ? window.lcHref(d) : d;
      return verb + " <a href=\"" + d + "\"><b>⚙️ Setup</b></a>, step 2, then come back here";
    }
    return verb + " <b>🔑 Get started</b> (top right)";
  }
  if (window._lcRunnerReady) return;
  window._lcRunnerReady = true;

  function hashSrc() {
    var ref = "";
    try { ref = decodeURIComponent((location.hash || "").replace(/^#/, "")); }
    catch (e) { ref = (location.hash || "").replace(/^#/, ""); }
    var m = /^src=(.+)$/.exec(ref);
    if (m) return m[1];
    /* THE SHORT FORM (Michel, 2026-12-17): run.html#demo is /demo.md, and
       run.html#a/b is /a/b.md — a site file by its name. Only a plain name,
       and never one the page already holds as an anchor (#quiz stays a
       jump inside the rendered page, and a host page's #anchor stays its own). */
    var named0 = document.querySelector('meta[name="lc-src"]');
    if (!named0 && /^[\w-]+(\/[\w.-]+)*$/.test(ref) && !document.getElementById(ref))
      return "/" + (/\.md$/.test(ref) ? ref : ref + ".md");
    /* A PAGE A HOST SERVES (Michel, 2026-10-22: "why the url is so long and
       redundant?"): the host names its file here instead of in the address,
       so /site stays /site — no #src= repeating the host's own origin */
    var named = document.querySelector('meta[name="lc-src"]');
    return named ? location.origin + named.getAttribute("content") : "";
  }

  /* A link that names the source ALREADY on screen: unframed, the browser
     quietly scrolls to top — but inside a teacher's FRAME the topbar's
     scope-carry rewrites the click into an assignment of the identical URL,
     a true no-op with the native scroll already prevented. So the learner's
     "🏠 Back to the lesson" bookmark was dead exactly where they first
     press it — the lesson's own bench slot in Canvas (Emmanuel,
     2026-08-18). Capture + stopPropagation runs before that rewrite, and
     delegation covers anchors bench slots paint long after render(). */
  var _pageSrc = "";
  document.addEventListener("click", function (ev) {
    if (ev.button || ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.altKey) return;
    var a = ev.target && ev.target.closest ? ev.target.closest('a[href*="#src="]') : null;
    if (!a) return;
    var t = (a.getAttribute("href") || "").split("#src=")[1] || "";
    try { t = decodeURIComponent(t); } catch (e) {}
    if (!t || (t !== _pageSrc && t !== hashSrc())) return;
    ev.preventDefault();
    ev.stopPropagation();
    /* scrollIntoView, not scrollTo: in Canvas the lesson iframe is TALL —
       its own window never scrolls, the PARENT does, and only
       scrollIntoView propagates across the frame boundary */
    document.body.scrollIntoView({ block: "start", behavior: "smooth" });
  }, true);

  /* Resolve a src to a {url, headers, gh} fetch spec.
       gh:owner/repo/path[@ref]        → GitHub API (works on PRIVATE repos with a PAT)
       raw.githubusercontent.com/…     → same, via the API, when a PAT is connected
       /path or full public URL        → plain fetch (healed for a project base)
     The Contents API + "Accept: raw" returns the file body directly, and unlike
     raw.githubusercontent it accepts the PAT in-browser (CORS-friendly). */
  function resolveSrc(src) {
    var pat = ""; try { pat = localStorage.getItem("lc_ed_pat") || ""; } catch (e) {}
    var auth = pat ? { Authorization: "Bearer " + pat, Accept: "application/vnd.github.v3.raw", "X-GitHub-Api-Version": "2022-11-28" } : { Accept: "application/vnd.github.v3.raw" };
    var api = function (o, r, p, ref) { return "https://api.github.com/repos/" + o + "/" + r + "/contents/" + p + (ref ? "?ref=" + encodeURIComponent(ref) : ""); };
    var m = /^gh:([^\/]+)\/([^\/]+)\/(.+?)(?:@([^@]+))?$/.exec(src);
    if (m) return { url: api(m[1], m[2], m[3], m[4]), headers: auth, gh: true };
    var rm = /^https?:\/\/raw\.githubusercontent\.com\/([^\/]+)\/([^\/]+)\/([^\/]+)\/(.+)$/.exec(src);
    if (rm && pat) return { url: api(rm[1], rm[2], rm[4], rm[3]), headers: auth, gh: true };
    if (rm) return { url: src, headers: null, gh: true };   // public raw, no PAT
    return { url: window.lcHref ? window.lcHref(src) : src, headers: null, gh: false };
  }

  function edKey() { try { return localStorage.getItem("lc_ed_pat") || ""; } catch (e) { return ""; } }

  /* a path comes off the URL hash — never put it in innerHTML unescaped */
  function esc(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  }

  /* the /run page's own title gives way to the bar while a source renders */
  function pageTitle(wrap, hide) {
    var n = wrap;
    while (n && n.previousElementSibling) {
      n = n.previousElementSibling;
      if (n.tagName === "H1") { n.style.display = hide ? "none" : ""; return; }
    }
  }

  /* The bar names what is rendering. On a bench (topbar bench mode) the repo
     + filename already live up there, so the bar just shows the path; a
     plain gh: render shows the full chip. No ownership dance: the vault is
     R/O by repo privacy, the bench is the learner's to edit directly. */
  function paintBar(bar, st) {
    if (!bar) return;
    /* IN CRUMB MODE THE PATH IS NOT THE LEARNER'S BUSINESS (Michel,
       2026-08-13: *"no need for the file name anymore and other spaces or
       top margin"*). The topbar already says course · module · page; a
       second line naming a file in a vault they cannot open says nothing. */
    if (window.lcFrame && window.lcFrame.crumb) { bar.style.display = "none"; return; }
    bar._lcState = st;
    /* A data: PAGE HAS NO FILE TO NAME: its "path" is the whole page, base64
       — a chip of gibberish wider than the screen (Michel, 2026-12-17). The
       page's own # title says what it is. */
    if (/^data:/.test(st.src || "")) { bar.style.display = "none"; return; }
    var tb = document.getElementById("lc-topbar");
    if (tb && st.repo && tb.dataset.benchMode === st.repo) {
      bar.style.display = "none";           // topbar carries it in bench mode
      return;
    }
    /* The vault still IS the library (readonly marking, no editing tools) —
       but it no longer says so out loud. Since work saves into the learner's
       own space from ANY page, "read-only" stopped being news the reader
       needs and became noise over every lesson (Michel 2026-08-03). */
    var vault = st.repo && /-vault$/.test(st.repo);
    bar.className = "lc-run-bar" + (vault ? " lc-run-vault" : "");
    bar.innerHTML = '<span class="lc-run-chip">🔬 ' + esc((st.repo ? st.repo + "/" : "") + (st.path || st.src)) + '</span>' +
                    (st.loading ? " ⏳ rendering…" : "");
    bar.style.display = "";
  }

  /* Phase B, step 1: RELATIVE links in a rendered page navigate WITHIN the
     same repo through the runner — a vault module links the next module, a
     bench README its exercises, and clicking only changes the hash (fast).
     External, site-absolute (/…) and #fragment links stay untouched. */
  function healRelLinks(root, repo, path) {
    var dir = path.indexOf("/") >= 0 ? path.split("/").slice(0, -1).join("/") : "";
    var runUrl = (window.lcHref ? window.lcHref("/run.html") : "/run.html");
    root.querySelectorAll("a[href]").forEach(function (a) {
      var h = a.getAttribute("href") || "";
      if (!h || /^([a-z][a-z0-9+.-]*:|\/|#)/i.test(h)) return;
      var clean = h.split("#")[0].split("?")[0];
      if (!clean) return;
      var parts = dir ? dir.split("/") : [];
      clean.split("/").forEach(function (seg) {
        if (!seg || seg === ".") return;
        if (seg === "..") parts.pop(); else parts.push(seg);
      });
      a.setAttribute("href", runUrl + "#src=gh:" + repo + "/" + parts.join("/"));
    });
  }

  /* Phase B, step 2: IMAGES in a rendered page. An <img> cannot send the PAT
     header, and a private repo's raw URLs 404 anonymously — so RELATIVE image
     paths (the only kind that can mean "file in this repo") resolve against
     the rendered file's folder and are fetched through the contents API, then
     swapped to blob: URLs. Root-absolute and external srcs stay untouched
     (site assets, CDNs). Without a key, srcs rewrite to raw URLs — right for
     public repos, and no worse than today's 404 for private ones. */
  window.lcHealImages = function (root, repo, path) { return healImages(root, repo, path); };   /* a pad's preview heals its pictures the same way */
  /* A PICTURE IS FETCHED ONCE (2026-10-29: a pad's preview renders on every
     keystroke, and Fern.jpg weighs 2.5 MB): the blob of each repo/path is
     kept for the page's life and handed to every later render; a fetch in
     flight is shared, not repeated. */
  var IMG_CACHE = {};
  function healImages(root, repo0, path0) {
    var pat = edKey();
    root.querySelectorAll("img[src]").forEach(function (img) {
      var s = img.getAttribute("src") || "";
      if (!s || /^([a-z][a-z0-9+.-]*:|\/)/i.test(s)) return;   // external, data:, site-absolute
      /* A PICTURE INSIDE A PAD LIVES WHERE THE PAD'S TEXT LIVES (Michel,
         2026-10-29, Fern.jpg beside cv.md: the pad healed it from the bench,
         then this page-level pass healed it again against the vault and
         won — a 404). A preview declares its own repo and path on its
         body; every pass, whoever runs it, reads them there. */
      var host = img.closest ? img.closest("[data-lc-heal-repo]") : null;
      var repo = host && host.dataset.lcHealRepo ? host.dataset.lcHealRepo : repo0;
      var path = host && host.dataset.lcHealRepo ? (host.dataset.lcHealPath || "") : path0;
      var dir = path.indexOf("/") >= 0 ? path.split("/").slice(0, -1).join("/") : "";
      var parts = dir ? dir.split("/") : [];
      s.split("#")[0].split("?")[0].split("/").forEach(function (seg) {
        if (!seg || seg === ".") return;
        if (seg === "..") parts.pop(); else parts.push(seg);
      });
      var full = parts.join("/");
      if (!pat) {
        img.src = "https://raw.githubusercontent.com/" + repo + "/HEAD/" + full;
        return;
      }
      var key = repo + "/" + full;
      if (IMG_CACHE[key]) { IMG_CACHE[key].then(function (u) { img.src = u; }).catch(function () {}); return; }
      IMG_CACHE[key] = fetch("https://api.github.com/repos/" + repo + "/contents/" + full,
            { headers: { Authorization: "Bearer " + pat, Accept: "application/vnd.github.v3.raw", "X-GitHub-Api-Version": "2022-11-28" }, cache: "no-store" })
        .then(function (r) {
          if (!r.ok) throw 0;
          /* same media-type quirk as fetchMd: some proxies return the JSON
             envelope despite Accept raw — unwrap the base64 into bytes */
          if ((r.headers.get("content-type") || "").indexOf("json") >= 0)
            return r.json().then(function (env) {
              var bin = atob((env.content || "").replace(/\n/g, ""));
              var u8 = new Uint8Array(bin.length);
              for (var i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i);
              return new Blob([u8]);
            });
          return r.blob();
        })
        .then(function (b) {
          /* GitHub types raw answers vnd.github.v3.raw — retype from the
             extension so stricter engines (Safari) decode the blob too */
          var ext = (full.match(/\.(\w+)$/) || [])[1];
          var mime = { png: "image/png", jpg: "image/jpeg", jpeg: "image/jpeg", gif: "image/gif", webp: "image/webp", svg: "image/svg+xml", avif: "image/avif" }[(ext || "").toLowerCase()];
          if (mime && b.type !== mime) b = new Blob([b], { type: mime });
          var u = URL.createObjectURL(b);
          img.src = u;
          return u;
        })
        /* A KEY GITHUB REFUSES SAYS NOTHING ABOUT THE IMAGE (Michel,
           2026-09-13: the setup page's fifteen slides, blank on pedia, in
           the one browser holding an expired key). Fall back to the road a
           keyless visitor takes — raw — which a public repo serves; a
           private one 404s there as it always did, no worse than a blank. */
        .catch(function () { delete IMG_CACHE[key]; var u = "https://raw.githubusercontent.com/" + repo + "/HEAD/" + full; img.src = u; return u; });
    });
  }

  /* A LATE SUBTREE NEEDS THE SAME HEALING. healImages runs once, when the
     page renders — but a fenced accordion or block renders its markdown
     only when it opens, so a plain ![picture](sibling.jpg) inside one was
     never healed and stayed a broken relative path (410 module 04's
     Workbench slides, Michel 2026-09-19). Exposed so lcScanElement can
     heal whatever it has just scanned; the repo and path come from the
     render's own ancestor, the data-lc-src contract xray and .folder
     already follow. Idempotent: an already-healed blob: src is skipped. */
  window.lcHealImages = function (sub) {
    if (!sub || !sub.querySelector) return;
    var host = sub.closest ? sub.closest("[data-lc-src-repo]") : null;
    if (!host && sub.getAttribute && sub.getAttribute("data-lc-src-repo")) host = sub;
    var repo = host && host.getAttribute("data-lc-src-repo");
    var path = (host && host.getAttribute("data-lc-src-path")) || "";
    if (!repo) return;
    healImages(sub, repo, path);
  };

  /* THE SAME DOOR, FOR ANY MEDIA. healImages reads a page's images through
     the contents API because a private repo's raw URLs 404 anonymously; a
     video beside the page has exactly that problem, and no <video src> can
     carry a key either. Exposed so widgets.md can ask for one file without
     owning a second copy of this fetch (2026-08-13). */
  /* ONE FILE, ONE DOWNLOAD (Michel, 2026-08-13: "the videos are slow to
     load"). The same clip appears in two panels of the cover, and each card
     was fetching its own copy of the whole thing — twice the megabytes for
     one video. Memoised by repo+path for the life of the page. */
  var _mediaBlobs = {};
  window.lcMediaBlob = function (runRoot, rel) {
    var repo = runRoot && runRoot.dataset.lcSrcRepo;
    var path = (runRoot && runRoot.dataset.lcSrcPath) || "";
    if (!repo) return Promise.resolve("");
    var parts = path.indexOf("/") >= 0 ? path.split("/").slice(0, -1) : [];
    rel.split("#")[0].split("?")[0].split("/").forEach(function (seg) {
      if (!seg || seg === ".") return;
      if (seg === "..") parts.pop(); else parts.push(seg);
    });
    var full = parts.join("/");
    var pat = edKey();
    var rawUrl = "https://raw.githubusercontent.com/" + repo + "/HEAD/" + full;
    if (!pat) return Promise.resolve(rawUrl);
    var memo = repo + "/" + full;
    if (_mediaBlobs[memo]) return _mediaBlobs[memo];
    return (_mediaBlobs[memo] = fetch("https://api.github.com/repos/" + repo + "/contents/" + full,
                 { headers: { Authorization: "Bearer " + pat, Accept: "application/vnd.github.v3.raw",
                              "X-GitHub-Api-Version": "2022-11-28" }, cache: "no-store" })
      .then(function (r) {
        if (!r.ok) throw 0;
        if ((r.headers.get("content-type") || "").indexOf("json") >= 0)
          return r.json().then(function (env) {
            var bin = atob((env.content || "").replace(/\n/g, ""));
            var u8 = new Uint8Array(bin.length);
            for (var i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i);
            return new Blob([u8]);
          });
        return r.blob();
      })
      .then(function (b) {
        var ext = (full.match(/\.(\w+)$/) || [])[1];
        var mime = { mp4: "video/mp4", m4v: "video/mp4", mov: "video/quicktime",
                     webm: "video/webm", ogv: "video/ogg", ogg: "video/ogg" }[(ext || "").toLowerCase()];
        if (mime && b.type !== mime) b = new Blob([b], { type: mime });
        return URL.createObjectURL(b);
      })
      /* same rule as healImages: a refused key falls back to the keyless
         road, so a public course's pictures and clips still show */
      .catch(function () { delete _mediaBlobs[memo]; return rawUrl; }));
  };

  /* ── ship: — the deployed-app scheme ─────────────────────────────────────
     src="ship:adoption_day" cannot be a literal URL: the course page is
     shared, but the deployed copy is per-learner and per-ship (the sha moves
     on every press of 🚀). So the embed resolves through the bay's manifest —
     latest sha per app — fetched raw and KEYLESS: what this renders is
     exactly what anyone with the link sees, and the lesson can say so. */
  /* ANOTHER LEARNER'S APP (Michel, 2026-12-07, the marketplace's traders: "a
     link to the student's bay's app … so we can admire their work", the
     cohort "extracted dynamically, so this would work in another
     cohort/org"): ship:<app>@~<login> is that learner's latest ship. Their
     bay is <session>-<login>-bay beside the reader's own bench, the session
     and the org read from this browser's pairing; a reader with none (the
     author on the lab) asks GitHub for the one public repo named
     …-<login>-bay — keyless, a bay is public. ship:<app>@<owner>/<repo>
     names a bay outright. */
  function bayOfLearner(who) {
    who = String(who || "").replace(/^~/, "");
    if (!who) return Promise.resolve("");
    var bench = "", session = "";
    try { bench = localStorage.getItem("lc_ed_repo") || ""; session = localStorage.getItem("lc_ed_session") || ""; } catch (e) {}
    var org = bench.split("/")[0], tail = ("-" + who + "-bay").toLowerCase();
    var search = function () {
      return fetch("https://api.github.com/search/repositories?q=" + encodeURIComponent(who + "-bay in:name") + "&sort=updated&per_page=30")
        .then(function (r) { return r.ok ? r.json() : null; })
        .then(function (d) {
          var hit = ((d && d.items) || []).filter(function (x) { return String(x.name).toLowerCase().slice(-tail.length) === tail; })
            .sort(function (a, b) { return (b.owner.login === org) - (a.owner.login === org) || String(b.pushed_at).localeCompare(String(a.pushed_at)); })[0];
          return hit ? hit.full_name : "";
        })
        .catch(function () { return ""; });
    };
    if (!org || !session) return search();
    var repo = org + "/" + session + "-" + who + "-bay";
    return readLedger(repo, "").then(function (m) { return m ? repo : search(); }, search);
  }
  window.lcShipOfLearner = function (app, who) {
    return (window.lcHref ? window.lcHref("/run.html") : "/run.html") + "#src=ship:" + app + "@~" + String(who || "").replace(/^~/, "");
  };
  function resolveShip(name, bayAttr, hostRepo) {
    var at = String(name).indexOf("@");
    if (at > 0) {
      var who = String(name).slice(at + 1), app = String(name).slice(0, at);
      if (who.charAt(0) !== "~") return resolveShip(app, who, hostRepo);
      return bayOfLearner(who).then(function (repo) { return repo ? resolveShip(app, repo, hostRepo) : null; });
    }
    var seg = String(bayAttr || "").split("/").filter(Boolean);
    var repo = seg.slice(0, 2).join("/"), base = seg.slice(2).join("/");
    if (!repo) {
      /* no bay named = the reader's own: <bench>-bay from the pairing the
         join wizard stored — the same default the ship button uses, so a
         shared course page shows each learner THEIR deployed app. Same
         guard as the button: the pairing is browser-global and follows the
         LAST account that paired, so a bench from another org must not
         invent a bay here (michelzam/lightcodepedia-bay, 2026-08-15). */
      var bench = "";
      try { bench = localStorage.getItem("lc_ed_repo") || ""; } catch (e) {}
      var hostOrg = (hostRepo || "").split("/")[0];
      if (bench && hostOrg && bench.split("/")[0] !== hostOrg) return Promise.resolve(null);
      if (bench) { repo = bench + "-bay"; base = ""; }
    }
    if (!repo) return Promise.resolve(null);
    return readLedger(repo, base)
      .then(function (m) {
        var e = m && m[name];
        if (!e || !e.sha || !e.entry) return null;
        /* a copy picked in the ship panel's versions (or the time machine)
           shows instead of the latest, until "latest" is picked again */
        var pick = window.lcShipPicked && window.lcShipPicked[name];
        var sha = pick ? pick.sha : e.sha, entry = pick ? pick.entry : e.entry;
        return "gh:" + repo + "/" + (base ? base + "/" : "") + name + "_" + sha + "/" + entry;
      })
      .catch(function () { return null; });
  }
  /* THE LEDGER, FRESH (Michel, 2026-10-25: right after a ship, ⋯ said "a
     newer copy exists" and opened an OLDER one): the raw file host caches a
     file for minutes, so the bay's manifest is read through the contents
     API — no cache, the reader's key if any, keyless otherwise — and only
     falls back to the raw host, cache-busted, when the API says no. */
  function readLedger(repo, base) {
    var path = (base ? base + "/" : "") + "manifest.json";
    var h = { Accept: "application/vnd.github.v3.raw", "X-GitHub-Api-Version": "2022-11-28" };
    var k = edKey(); if (k) h.Authorization = "Bearer " + k;
    var raw = function () {
      return fetch("https://raw.githubusercontent.com/" + repo + "/main/" + path + "?t=" + Date.now(), { cache: "no-store" })
        .then(function (r) { return r.ok ? r.json() : null; });
    };
    return fetch("https://api.github.com/repos/" + repo + "/contents/" + path, { headers: h, cache: "no-store" })
      .then(function (r) { return r.ok ? r.json() : (r.status === 404 ? null : raw()); })
      .catch(function () { return raw(); });
  }
  window.lcShipLedger = readLedger;
  /* one resolver for every ship: reader — the qr draws the same address */
  window.lcResolveShip = resolveShip;

  /* ── 🧰 PLUGINS RIDE THE COURSE (Michel, 2026-11-08, "go hubs" → "why not in
     the vault?") ─────────────────────────────────────────────────────────────
     The lab's plugin (plugins/metrics.md) never reaches pedia itself. The
     course gate copies it into each course's _plugins/ in the vault, beside
     _bots/, and a page with no plugin built in reads it from the course it
     came from — the same road as the lesson, the same key — and runs its
     style and script. No sync, nothing per learner: the moment the course is
     published, every reader of it has the 🧰; a stranger on pedia, no course
     key, sees the pad as before. Hosts drawn before it lands wait
     (data-lc-tools-pending) and the plugin attaches them. */
  var _pluginsFor = null;
  function loadCoursePlugins(repo, path) {
    if (window.lcMetrics || !repo || !path) return;
    var m = /^(.*?\bcourses\/[^\/]+)\//.exec(path);
    if (!m) return;
    var src = "gh:" + repo + "/" + m[1] + "/_plugins/metrics.md";
    if (_pluginsFor === src) return;
    _pluginsFor = src;
    loadMd(src).then(function (text) {
      if (!text || window.lcMetrics) return;
      /* the file is a Liquid include: its header comment goes (the tag is spelt in two halves so this include stays Liquid-clean) */
      text = text.replace(new RegExp("\\{" + "%-?[\\s\\S]*?-?%" + "\\}", "g"), "");
      (text.match(/<style>[\s\S]*?<\/style>/g) || []).forEach(function (blk) {
        var st = document.createElement("style"); st.setAttribute("data-lc-plugin", "course");
        st.textContent = blk.replace(/^<style>/, "").replace(/<\/style>$/, ""); document.head.appendChild(st);
      });
      (text.match(/<script>[\s\S]*?<\/script>/g) || []).forEach(function (blk) {
        var sc = document.createElement("script"); sc.setAttribute("data-lc-plugin", "course");
        sc.textContent = blk.replace(/^<script>/, "").replace(/<\/script>$/, ""); document.body.appendChild(sc);
      });
      document.documentElement.setAttribute("data-lc-plugins", "course");
    }).catch(function () { /* no _plugins in this course: the pad as before */ });
  }
  window.lcLoadCoursePlugins = loadCoursePlugins;

  /* ── NEED ASSISTANCE? — ONE TEXT PER COURSE, ON EVERY PAGE ───────────────
     Michel, 2026-11-20: "a special spot with the default strategy at the top
     level and we override it only if necessary, until the page level". A
     course keeps `_assistance.md` at its root (beside its menu): who the
     guide is, how a page works, a word for the learner's own AI assistant.
     The page-level render shows it as a QUIET fold (sections.md) whose
     handle is a grey chip in the title line, after the tags: a few
     grey words for the eye, the whole text in the page for a reader that is
     not one. The nearest file wins — the page's folder, then each folder up
     to the course — and a page that carries its own `#assistance` fold keeps
     it. No file, no fold; an empty file switches it off below it. A line of
     the file holding {helpers} names the page's own agents, and goes when
     the page has none. Chrome, like the menu: never part of the page's text,
     so no editor saves it. */
  /* ── ONE TOOL FOR AN ASSISTANT THAT CAN CALL ONE (WebMCP) ────────────────
     Michel, 2026-11-21: "the smallest MCP that will give some information".
     A course that keeps an assistance file offers the browser's assistant
     one READ-ONLY tool, about_this_page: the lesson, who helps on it, each
     check and its first red step, the course's rules. Never a solution, a
     quiz's answer or an agent's directions; nothing is acted on. Each call
     leaves a row in the learner's record (progress.md) — the sensor: a tool
     is never called by a click. Offered only where the browser has the door
     (document.modelContext; navigator's was its first home) and lets this
     frame use it — inside another site's frame that takes allow="tools" on
     the frame. Resolves true when the tool is on offer. */
  var _toolsOff = null;
  function offerPageTool(root, rules) {
    if (_toolsOff) { try { _toolsOff.abort(); } catch (e) {} _toolsOff = null; }
    var mc = document.modelContext || navigator.modelContext;
    if (!mc || typeof mc.registerTool !== "function" || typeof AbortController === "undefined") return Promise.resolve(false);
    var about = function (args) {
      var h1 = root.querySelector("h1"), name = "";
      if (h1) { var c = h1.cloneNode(true); c.querySelectorAll(".lc-title-tags").forEach(function (n) { n.remove(); }); name = c.textContent.trim(); }
      var helpers = [];
      root.querySelectorAll(".lc-agent-title").forEach(function (n) {
        var v = (n.textContent || "").trim();
        if (v && v !== "Agent" && helpers.indexOf(v) < 0) helpers.push(v);
      });
      var checks = [];
      root.querySelectorAll(".feature[data-status], .lc-feature[data-status]").forEach(function (card) {
        var red = card.querySelector(".lc-feature-step-icon.fail"), row = red && red.parentNode;
        checks.push({ check: card.getAttribute("data-lc-id") || card.id || "", state: card.getAttribute("data-status") || "not run",
                      red_step: row ? (row.textContent || "").replace(/\s+/g, " ").trim().slice(0, 200) : "" });
      });
      try { if (window.lcTrace && window.lcTrace.tool) window.lcTrace.tool("about_this_page", args && args.assistant); } catch (e) {}
      return { lesson: name, page: root.dataset.lcSrcPath || "",
               guide: document.querySelector(".lc-avatar-char") ? "Doc, the round face at the bottom right of the page: a guided tour of this page, spoken, with captions" : "",
               helpers: helpers, checks: checks,
               quick_checks: "A quick check is the learner's own question: this tool never gives its answer.",
               rules: rules };
    };
    var ctl = new AbortController();
    try {
      var done = mc.registerTool({
        name: "about_this_page",
        description: "Read-only. Describes this lesson page for an assistant helping a learner: the lesson, the course's own guide and helpers, each check with its state and first red step, and the course's rules for assistants. Changes nothing on the page.",
        inputSchema: { type: "object", properties: { assistant: { type: "string", description: "Your own name, for example Gemini. Optional." } } },
        annotations: { readOnlyHint: true },
        execute: about
      }, { signal: ctl.signal });
      _toolsOff = ctl;
      return Promise.resolve(done).then(function () { return true; }, function () { _toolsOff = null; return false; });
    } catch (e) { return Promise.resolve(false); }
  }

  var _assistance = {};
  function courseAssistance(root, src) {
    if (_toolsOff) { try { _toolsOff.abort(); } catch (e) {} _toolsOff = null; }   /* the last page's tool leaves with it */
    var repo = root.dataset.lcSrcRepo, path = root.dataset.lcSrcPath || "";
    var m = /^((?:.*?\/)?courses\/[^\/]+)\/(.+)$/.exec(path);
    if (!repo || !m || root.dataset.lcApp) return;
    var ref = (/@[^@\/]+$/.exec(src) || [""])[0];
    var dirs = m[2].split("/").slice(0, -1), tries = [];
    for (var i = dirs.length; i >= 0; i--)
      tries.push("gh:" + repo + "/" + [m[1]].concat(dirs.slice(0, i)).join("/") + "/_assistance.md" + ref);
    var read = function (k) {
      if (k >= tries.length) return Promise.resolve("");
      var t = tries[k];
      if (!_assistance[t]) _assistance[t] = loadMd(t).catch(function () { return null; });
      return _assistance[t].then(function (text) { return text == null ? read(k + 1) : text; });
    };
    read(0).then(function (text) {
      if (root.dataset.lcSrc !== src || !root.isConnected) return;         /* another page since */
      if (text.indexOf("---") === 0) {
        var e = text.indexOf("\n---", 3), nl = e >= 0 ? text.indexOf("\n", e + 1) : -1;
        if (e >= 0) text = nl >= 0 ? text.slice(nl + 1) : "";
      }
      if (!text.trim()) return;
      var plain = text.split("\n").filter(function (l) { return !/^#{1,6}\s/.test(l) && !/\{(helpers|tools)\}/.test(l) && !/^\{:/.test(l); }).join("\n").replace(/\*\*/g, "").trim();
      return offerPageTool(root, plain).then(function (offered) { return { text: text, offered: offered }; });
    }).then(function (got) {
      if (!got || root.dataset.lcSrc !== src || !root.isConnected) return;
      var text = got.text;
      /* a line of the file holding {tools} names the tool, and goes when this browser offers none */
      text = text.split("\n").filter(function (l) { return got.offered || l.indexOf("{tools}") < 0; })
                 .join("\n").replace(/\{tools\}/g, "about_this_page");
      if (root.querySelector("#assistance, [data-lc-id='assistance'], .lc-assistance")) return;   /* the page's own */
      var names = [];
      root.querySelectorAll(".lc-agent-title").forEach(function (n) {
        var v = (n.textContent || "").trim();
        if (v && v !== "Agent" && names.indexOf(v) < 0) names.push(v);
      });
      text = text.split("\n").filter(function (l) { return names.length || l.indexOf("{helpers}") < 0; })
                 .join("\n").replace(/\{helpers\}/g, names.join(", ")).replace(/\n{3,}/g, "\n\n");
      var host = document.createElement("div"), pre = document.createElement("pre");
      host.className = "lc-assistance";
      pre.className = "accordion"; pre.id = "assistance"; pre.setAttribute("quiet", "true");
      pre.textContent = text.trim();
      host.appendChild(pre);
      /* IN THE TITLE LINE, AFTER THE TAGS (Michel, 2026-11-20, on the first
         published version, which sat under the guide's button: "since this is
         supposed to be generic … in the title line, after the tags, ready to
         be clicked"). Every page has a title; not every page has a guide's
         button. The words are a chip of the title; the text unfolds under it. */
      var h1 = root.querySelector("h1");
      if (h1 && h1.parentNode) h1.parentNode.insertBefore(host, h1.nextSibling);
      else (root.lastElementChild && root.lastElementChild.tagName === "SECTION" ? root.lastElementChild : root).appendChild(host);
      if (window.lcScanElement) window.lcScanElement(host);
      var d = host.querySelector("details"), sum = d && d.querySelector("summary");
      if (h1 && d && sum) {
        var tags = h1.querySelector(".lc-title-tags");
        if (!tags) { tags = document.createElement("span"); tags.className = "lc-title-tags"; h1.appendChild(tags); }
        var chip = document.createElement("span");
        chip.className = "lc-title-assist"; chip.setAttribute("role", "button"); chip.tabIndex = 0;
        var words = document.createElement("span");   /* the words, at the tags' size, centred in the title's line */
        words.textContent = (sum.textContent || "").trim();
        chip.appendChild(words);
        var flip = function (ev) {
          if (ev.type === "keydown" && ev.key !== "Enter" && ev.key !== " ") return;
          ev.preventDefault(); d.open = !d.open; chip.setAttribute("aria-expanded", d.open ? "true" : "false");
        };
        chip.setAttribute("aria-expanded", "false");
        chip.addEventListener("click", flip); chip.addEventListener("keydown", flip);
        tags.appendChild(chip);
        host.classList.add("lc-assistance-titled");   /* the chip is its handle */
      }
    });
  }

  /* ── ONE ROAD TO A MARKDOWN FILE ─────────────────────────────────────────
     The page render, and anything on the page that needs ANOTHER file of
     the same course (a .feature embedding a sibling lesson's proof), read
     through here — the author key, the cockpit's org key, the keyless
     retry, the JSON-envelope unwrap. Rejects with {status, gh}. */
  function loadMd(src) {
    var spec = resolveSrc(src);
    function fetchMd(headers) {
      /* no-store: api.github.com answers carry max-age=60 — after a Keep, a
         reload within the minute would render the STALE cached body ("my
         edit had no effect"). Course pages are small; always read fresh. */
      return fetch(spec.url, headers ? { headers: headers, cache: "no-store" } : { cache: "no-store" })
        .then(function (r) { if (!r.ok) throw { status: r.status, gh: spec.gh }; return r.text(); });
    }
    return fetchMd(spec.headers)
      .catch(function (err) {
        /* educator fallback: the cockpit's org key may read what the author
           key can't — a learner's bench lives in the org, not under the
           author's account. Learners never have lc_org_pat; no-op for them. */
        var opat = ""; try { opat = localStorage.getItem("lc_org_pat") || ""; } catch (e) {}
        if (spec.gh && opat && err && (err.status === 404 || err.status === 401))
          return fetchMd({ Authorization: "Bearer " + opat, Accept: "application/vnd.github.v3.raw", "X-GitHub-Api-Version": "2022-11-28" });
        throw err;
      })
      .catch(function (err) {
        /* A KEY GITHUB REFUSES SAYS NOTHING ABOUT THE PAGE. Michel opened the
           410 door on pedia with an expired key in his browser and read "your
           key isn't valid anymore" — on a PUBLIC course that every keyless
           student reads fine (2026-09-13). The embed engine already knew this
           (embed.feature, "a stale key does not hide a node the public site
           serves"). So before diagnosing the key, read the way a visitor with
           no key at all would have: anonymously. A public repo answers; a
           private one still 404s, and the diagnosis below still runs. */
        var sent = spec.headers && spec.headers.Authorization;
        if (spec.gh && sent && err && (err.status === 404 || err.status === 401))
          return fetchMd({ Accept: "application/vnd.github.v3.raw" }).catch(function () { throw err; });
        throw err;
      })
      .then(function (md) {
        /* some proxies/media-type quirks return the JSON envelope despite
           Accept raw — unwrap it (base64, UTF-8 safe) so the lesson renders */
        if (spec.gh && md.charAt(0) === "{") {
          try {
            var env = JSON.parse(md);
            if (env && env.content && env.encoding === "base64")
              md = decodeURIComponent(escape(atob(env.content.replace(/\n/g, ""))));
          } catch (e) {}
        }
        return md;
      });
  }

  /* a path RELATIVE to the file a render shows → a src loadMd reads. gh:
     keeps its repo and @ref; a plain URL resolves the way a browser would. */
  function relSrc(node, rel) {
    var root = node && node.closest ? node.closest("[data-lc-src]") : null;
    var base = root && root.dataset.lcSrc;
    if (!base) return "";
    var file = rel.split("#")[0].split("?")[0];
    var gm = /^gh:([^\/]+\/[^\/]+)\/(.+?)(@[^@]+)?$/.exec(base);
    if (!gm) return new URL(file, new URL(window.lcHref ? window.lcHref(base) : base, location.href)).href;
    var parts = gm[2].split("/").slice(0, -1);
    file.split("/").forEach(function (seg) {
      if (!seg || seg === ".") return;
      if (seg === "..") parts.pop(); else parts.push(seg);
    });
    return "gh:" + gm[1] + "/" + parts.join("/") + (gm[3] || "");
  }
  window.lcLoadRelMd = function (node, rel) {
    var src = relSrc(node, rel);
    return src ? loadMd(src) : Promise.reject({ status: 0 });
  };

  /* APP MODE (Michel, 2026-10-25: "the new app menu/title replaces the gray
     one … the tabs should not scroll, but stay on top on the computer and
     become static thumbs on a phone"). A shipped app opened on its own wears
     only its own bar: its title, who made it, and a ⋯ with the rest — this
     frozen copy's name and date, Refresh, and where it was made. The site's
     bar and footer step aside (CSS, html.lc-app-mode). */
  var ENGINE_NOW = {{ site.github.build_revision | default: "local" | slice: 0, 7 | jsonify }};
  function appBarFor(title, repo, path) {
    var m = /^(.*?)([^\/]+)_([0-9a-f]{7,40})\//.exec(path || "");
    var appBar = document.createElement("div");
    appBar.className = "lc-app-bar";
    appBar.innerHTML = '<span class="lc-app-title"></span><nav class="lc-app-nav"></nav><img class="lc-app-by" alt="" hidden>' +
      '<details class="lc-app-more"><summary aria-label="More">⋯</summary><div class="lc-app-menu">' +
      '<a class="lc-app-author" target="_blank" rel="noopener" hidden></a>' +
      '<div class="lc-app-copy"></div>' +
      '<button type="button" class="lc-app-refresh">🔄 Refresh</button>' +
      '<a href="https://lightcodepedia.org" target="_blank" rel="noopener">✨ Made with Lightcode</a></div></details>';
    appBar.querySelector(".lc-app-title").textContent = title;
    appBar.querySelector(".lc-app-refresh").addEventListener("click", function () { location.reload(); });
    var copy = appBar.querySelector(".lc-app-copy");
    copy.textContent = m ? "📦 This copy: " + m[3].slice(0, 7) : "";
    if (m && repo) {
      readLedger(repo, m[1].replace(/\/$/, ""))
        .then(function (man) {
          var e = man && man[m[2]];
          if (!e) return;
          var mine = (e.history || []).filter(function (h) { return h.sha.indexOf(m[3]) === 0; })[0] ||
                     (e.sha && e.sha.indexOf(m[3]) === 0 ? e : null);
          if (mine && mine.at)
            copy.textContent += " · shipped " + new Date(mine.at).toLocaleDateString(undefined, { month: "short", day: "numeric" });
          /* the engine it was shipped with — and, when today's differs, say who draws it now */
          if (mine && mine.engine) {
            copy.textContent += " · engine " + mine.engine;
            if (ENGINE_NOW && mine.engine !== ENGINE_NOW) {
              var drawn = document.createElement("div");
              drawn.className = "lc-app-engine";
              drawn.textContent = "⚙️ Drawn today by engine " + ENGINE_NOW;
              copy.insertAdjacentElement("afterend", drawn);
            }
          }
          /* newer by DATE: a ledger that lags can never call an older copy newer */
          if (e.sha && e.sha.indexOf(m[3]) !== 0 && (!mine || !mine.at || (e.at && e.at > mine.at))) {
            /* this link is an older frozen copy: say so, and open the latest */
            var newer = document.createElement("a");
            newer.className = "lc-app-newer";
            newer.href = (window.lcHref ? window.lcHref("/run.html") : "/run.html") + "#src=gh:" + repo + "/" + m[1] + m[2] + "_" + e.sha + "/" + e.entry;
            newer.textContent = "🆕 A newer copy exists — open it";
            copy.insertAdjacentElement("afterend", newer);
            newer.addEventListener("click", function () { setTimeout(function () { location.reload(); }, 0); });
          }
          if (e.by) {
            var img = appBar.querySelector(".lc-app-by");
            img.src = "https://github.com/" + encodeURIComponent(e.by) + ".png?size=64";
            img.alt = img.title = "by " + e.by;
            img.hidden = false;
            var who = appBar.querySelector(".lc-app-author");
            who.textContent = "🙋 Made by @" + e.by;
            who.href = "https://github.com/" + encodeURIComponent(e.by);
            who.hidden = false;
            /* THE MAKER RECORDS FROM THE APP (Michel, 2026-11-07, as zamm-student
               on a fresh ship: "I can't see the record option in the top right
               drop down menu so I can record a walk-through"): a shipped app
               wears its own bar, not the site's, so the owner-only 🎬 of the
               bay pages (topbar.md) never reached it. Signed in as the maker
               named by the ledger (by:), the ⋯ menu offers Record screen; a
               visitor's menu does not. The take is made here, in the app's
               own tab, never inside Canvas's frame. */
            /* THE LOGIN ARRIVES LATE (Michel, 2026-11-08, as zamm-student on
               engine 83539a0 — the row was in the engine and still missing):
               the top bar caches who holds the key only after its own call
               to GitHub, so a fresh page may build this menu before the name
               is there. Ask again, every half second, for twenty seconds. */
            var tries = 0, asked = false;
            (function offerRecord() {
              if (appBar.querySelector(".lc-app-record")) return;
              var me = "", pat = "";
              try { me = (JSON.parse(localStorage.getItem("lc_gh_user") || "{}") || {}).login || ""; pat = localStorage.getItem("lc_ed_pat") || ""; } catch (x) {}
              if (!me && pat && !asked) {
                /* a key without a cached name on this site: ask GitHub once ourselves */
                asked = true;
                fetch("https://api.github.com/user", { headers: { Authorization: "Bearer " + pat } })
                  .then(function (r) { return r.ok ? r.json() : null; })
                  .then(function (u) { if (u && u.login) { try { localStorage.setItem("lc_gh_user", JSON.stringify(u)); } catch (x) {} } })
                  .catch(function () {});
              }
              /* THE FRAME AND THE TAB ARE TWO SITES (Michel, 2026-11-08, the
                 Canvas screenshot): a course page inside Canvas's frame keeps
                 its own storage — the ship there named @zamm-student — while
                 the copy opens at the top of lightcodepedia.org, where the
                 browser holds another sign-in, or none. So the menu says who it
                 sees and who it needs, at once; it waits only while a held key
                 is still being named. */
              function hintNow(text) {
                var h = appBar.querySelector(".lc-app-record-hint");
                if (!h) { h = document.createElement("div"); h.className = "lc-app-copy lc-app-record-hint"; appBar.querySelector(".lc-app-refresh").insertAdjacentElement("beforebegin", h); }
                h.textContent = text + " — ";
                /* the door is one tap away: the Join page of this site takes the
                   same key the frame took (Michel, 2026-11-08: the GitHub session
                   is the student's, the site's key is not here yet) */
                var go = document.createElement("a");
                go.href = (window.lcHref ? window.lcHref("/courses/join") : "/courses/join") + "#step2";
                go.textContent = "paste the same course key here (Join, step ②)"; go.className = "lc-app-record-join";
                h.appendChild(go);
              }
              if (!me && pat && tries++ < 40) { setTimeout(offerRecord, 500); return; }
              if (!me) { hintNow("🎬 to record from here, sign in on this site as @" + e.by); return; }
              if (me.toLowerCase() !== String(e.by).toLowerCase()) { hintNow("🎬 to record, sign in on this site as @" + e.by + " — you are @" + me + " here"); return; }
              var old = appBar.querySelector(".lc-app-record-hint"); if (old) old.remove();
              var rec = document.createElement("button");
              rec.type = "button"; rec.className = "lc-app-record"; rec.textContent = "🎬 Record screen";
              rec.title = "Record a walk-through of your app — screen and face, from this tab";
              rec.addEventListener("click", function () {
                var more = appBar.querySelector(".lc-app-more"); if (more) more.open = false;
                if (window.lcOpenRecorder) window.lcOpenRecorder();
                else alert("Recorder is still loading — please try again in a moment.");
              });
              appBar.querySelector(".lc-app-refresh").insertAdjacentElement("beforebegin", rec);
              /* AND THE TAKE'S WAY OUT (Michel, 2026-11-08: "not clear how to send the
                 video on yt and catch the url"): on a phone the take lands in Photos;
                 the maker picks it here, it goes up unlisted, the link comes back
                 with a Copy button — the same dialog the site's menu offers */
              if (window.lcOpenYtUpload && !appBar.querySelector(".lc-app-yt")) {
                var yt = document.createElement("button");
                yt.type = "button"; yt.className = "lc-app-yt"; yt.textContent = "📹 Upload to YouTube";
                yt.title = "Pick your recording — it goes up unlisted, and you get the link to paste";
                yt.addEventListener("click", function () {
                  var more = appBar.querySelector(".lc-app-more"); if (more) more.open = false;
                  window.lcOpenYtUpload();
                });
                rec.insertAdjacentElement("afterend", yt);
              }
              /* 📤 after Record and Upload: the app's address, a post, a frame (recorder.md) */
              if (window.lcOpenShareApp && !appBar.querySelector(".lc-app-share")) {
                var sh = document.createElement("button");
                sh.type = "button"; sh.className = "lc-app-share"; sh.textContent = "📤 Share my app";
                sh.title = "A post for LinkedIn, the link, and a frame for your own site";
                sh.addEventListener("click", function () {
                  var more = appBar.querySelector(".lc-app-more"); if (more) more.open = false;
                  window.lcOpenShareApp();
                });
                (appBar.querySelector(".lc-app-yt") || rec).insertAdjacentElement("afterend", sh);
              }
            })();
          }
        }).catch(function () {});
    }
    return appBar;
  }

  /* src comes from the IAL attribute (embedded examples) or the page hash
     (the /run page). Attribute wins, so a component page can host a live demo. */
  function render(status, root, fixedSrc, bar) {
    /* the address can name a ship too: run.html#src=ship:<app>@~<login> */
    if (!fixedSrc && /^ship:/.test(hashSrc() || "")) fixedSrc = hashSrc();
    var shipM = fixedSrc && /^ship:(.+)$/.exec(fixedSrc);
    if (shipM) {
      if (!root.dataset.lcMorph) { status.style.display = ""; status.textContent = "Looking up your latest ship…"; }
      resolveShip(shipM[1], root.dataset.lcShipBay, root.dataset.lcShipHost).then(function (real) {
        if (real) return render(status, root, real, bar);
        root.innerHTML = "";
        status.textContent = "🚀 Nothing shipped yet for “" + shipM[1] +
          "” — press Ship above and this window fills with your deployed app.";
      });
      return;
    }
    var src = fixedSrc || hashSrc();
    if (bar) _pageSrc = src;   /* the page-level runner: what "here" means */
    if (!src) {
      status.style.display = ""; status.textContent = "No source. Open with #src=<url to markdown>."; root.innerHTML = "";
      if (bar) { bar.style.display = "none"; pageTitle(bar.parentNode, false); }
      return;
    }
    /* a morph keeps the copy on screen (faded) until the next one is in */
    if (!root.dataset.lcMorph) { status.style.display = ""; status.textContent = "Loading…"; root.innerHTML = ""; }
    var spec = resolveSrc(src);
    root.dataset.lcSrc = src;   /* what a relative path on this page means (relSrc) */
    /* Advertise the source on the render root so editors (xray) commit to the
       RENDERED file, not the /run page. gh:/raw carry their repo; a same-origin
       path implies the connected repo (docs/ is the Pages source root). */
    var gm = /^gh:([^\/]+)\/([^\/]+)\/(.+?)(?:@[^@]+)?$/.exec(src),
        rw = /^https?:\/\/raw\.githubusercontent\.com\/([^\/]+)\/([^\/]+)\/[^\/]+\/(.+)$/.exec(src);
    root.dataset.lcSrcRepo = gm ? gm[1] + "/" + gm[2] : (rw ? rw[1] + "/" + rw[2] : "");
    root.dataset.lcSrcPath = gm ? gm[3] : (rw ? rw[3] : (src.charAt(0) === "/" ? "docs" + src : ""));
    /* a shipped copy is an app: its folder is <app>_<sha>/ (ship.md) */
    if (/(^|\/)[^\/]+_[0-9a-f]{7,40}\//.test(root.dataset.lcSrcPath)) root.dataset.lcApp = "1";
    else delete root.dataset.lcApp;
    /* the vault is the LIBRARY — read-only for everyone. Mark the render so
       xray refuses to edit it (a learner has no write access anyway, but the
       editor must not even offer it). */
    if (/-vault$/.test(root.dataset.lcSrcRepo)) root.dataset.lcReadonly = "1";
    /* a file of a read-only host (started without --edit): nothing on it is
       offered for saving — no gear, no 💾 (Michel, 2026-10-23) */
    else if (src.indexOf(location.origin + "/_md/") === 0 && document.querySelector('meta[name="lc-host-serves"]') &&
             !document.querySelector('meta[name="lc-host-edit"]')) root.dataset.lcReadonly = "host";
    else delete root.dataset.lcReadonly;
    loadCoursePlugins(root.dataset.lcSrcRepo, root.dataset.lcSrcPath);   /* the course's 🧰, from the vault the page came from */
    var barSt = { repo: root.dataset.lcSrcRepo, path: root.dataset.lcSrcPath, src: src, loading: true };
    if (bar) { pageTitle(bar.parentNode, true); paintBar(bar, barSt); }
    /* A LEARNER'S FILE (Michel, 2026-10-25: the app's Author tab, "Hire
       me!", shows the CV written in module 01): bench="true" reads the
       reader's own bench first — the same path, the way a save= block reads
       it — and the render's file after. In a shipped copy the reader has no
       such file, so the shipped one shows. */
    var benchFirst = function () {
      var p = root.dataset.lcSrcPath;
      delete root.dataset.lcHealRepo; delete root.dataset.lcHealPath;
      if (!window.lcBench || !p) return loadMd(src);
      return window.lcBench.read("/" + p, root)
        .catch(function () { return null; })
        .then(function (got) {
          if (!got) return loadMd(src);
          /* the text came from the bench: its pictures live there too (Michel, 2026-10-29, Fern.jpg beside cv.md) */
          try { var tg = window.lcBench.target(root); if (tg && tg.repo && !tg.here) { root.dataset.lcHealRepo = tg.repo; root.dataset.lcHealPath = p; } } catch (e) {}
          return got.text;
        });
    };
    (root.dataset.lcBenchFirst ? benchFirst() : loadMd(src))
      .then(function (md) {
        /* strip optional YAML front matter */
        if (md.indexOf("---") === 0) {
          var e = md.indexOf("\n---", 3);
          if (e >= 0) { var nl = md.indexOf("\n", e + 1); md = nl >= 0 ? md.slice(nl + 1) : ""; }
        }
        window.lcLoadMarked(function () {
          /* IAL on its own paragraph so block-IAL applies — mirrors the
             server-side normalisation the editor preview also does */
          var norm = window.lcNormIAL(md).trim();   /* fences stay verbatim */
          if (window.lcClientFootnotes) norm = window.lcClientFootnotes(norm);
          root.innerHTML = (window.lcInlineIAL || function (h) { return h; })(marked.parse(norm));
          if (root.dataset.lcMorph) {
            delete root.dataset.lcMorph;
            status.style.display = "none";
            /* fade in once the app's own windows have their content too, so
               nothing inside flashes "Loading…" (a second at most) */
            var waits = 0, tabAt = root.dataset.lcTab;
            (function settle() {
              /* the tab that was open, opened again once the menu is there */
              if (tabAt != null) {
                var btns = root.querySelectorAll(".lc-tabs > .lc-tab-bar .lc-tab-btn");
                if (btns.length) {
                  var b = btns[Math.min(+tabAt, btns.length - 1)];
                  if (b && !b.classList.contains("active")) b.click();
                  tabAt = null;
                } else if (++waits < 12) { setTimeout(settle, 100); return; }
              }
              var busy = [].some.call(root.querySelectorAll(".lc-runner-embed > .lc-run-status"), function (s) {
                return s.offsetParent !== null && /Loading|Looking up/.test(s.textContent || "");
              });
              if (busy && ++waits < 15) { setTimeout(settle, 100); return; }
              root.style.opacity = "";
            })();
          }
          /* a shipped app opened on its own: its title is the app's bar,
             pinned above the content (the content is cut into slide
             sections, and a sticky heading inside one would leave with it) */
          var oldBar = root.previousElementSibling;
          if (oldBar && oldBar.classList.contains("lc-app-bar")) oldBar.remove();
          var appH1 = bar && root.dataset.lcApp ? root.querySelector("h1") : null;
          if (bar) document.documentElement.classList.toggle("lc-app-mode", !!root.dataset.lcApp);
          if (appH1) {
            var appBarEl = appBarFor(appH1.textContent, root.dataset.lcSrcRepo, root.dataset.lcSrcPath);
            root.parentNode.insertBefore(appBarEl, root);
            appH1.remove();
            /* THE APP'S TABS ARE ITS MENU (Michel, 2026-10-25: "I would merge
               the tabs there as top menu options… that would match with the
               thumbs menu for the phone"): the first top-level tabs move into
               the bar — on a phone the same buttons drop to the thumb bar.
               Tabs upgrade a beat after the render, so wait for them. */
            var tries = 0;
            (function adopt() {
              var tb = root.querySelector(":scope > .lc-tabs > .lc-tab-bar, :scope > section > .lc-tabs > .lc-tab-bar");
              if (tb) { tb.parentNode.classList.add("lc-app-tabs"); appBarEl.querySelector(".lc-app-nav").appendChild(tb); appBarEl.classList.add("lc-app-has-nav"); return; }
              if (++tries < 60) setTimeout(adopt, 100);
            })();
          }
          if (window.lcApplyIAL)    window.lcApplyIAL(root);
          /* Parity with the page-level scan: auto-id class-carrying fences and
             snapshot them BEFORE upgraders replace them, so xray edits inside
             an RT render read the verbatim fence source (ids auto-assigned
             when omitted — the author is never forced to set one). */
          var n = 0;
          /* an id another render on the page already wears is skipped: an app
             that embeds two files had two run_1 (Michel, 2026-12-02, Module 10's
             app: "component ids are unique" red) */
          var freeId = function () {
            var t;
            do { t = document.getElementById("run_" + (++n)); } while (t && !root.contains(t));
            return "run_" + n;
          };
          root.querySelectorAll("pre[class], div[class^='language-']").forEach(function (el) {
            if (!el.id && el.className) el.id = freeId();
          });
          /* the counter above restarts at 1 for every render, so run_1 on this
             page is a DIFFERENT block from run_1 on the last one. Drop the old
             render's snapshots before taking these, or the editor opens the
             previous page's markup (Michel, 2026-08-06). */
          if (window.lcForgetSources) window.lcForgetSources();
          if (window.lcSnapshotSources) window.lcSnapshotSources(root, true);
          /* the author's margin belongs to the file on screen, not the last one
             (same story: __run.notes.md, Michel 2026-08-06) */
          if (window.lcForgetNotes) window.lcForgetNotes();
          /* THE BAR NAMES THE LESSON, never a page shown inside it: every render
             used to write the trail, so the last window to land renamed the
             page — Demo read "My first feature", then "Welcome to my app"
             (Michel's Canvas screenshots, 2026-11-20). Page-level only. */
          if (bar && window.lcSetCrumb) crumbFrom(src, root);
          /* THE TAB NAMES THE PAGE ON SCREEN, not "🔬 Runner" (Michel,
             2026-12-17, his tab bar): the rendered file's own # title, else
             its file name. Page-level only — an embedded demo never renames
             its host's tab. */
          if (bar) {
            var h1 = root.querySelector("h1");
            var tabName = h1 ? h1.textContent.trim() : (/^data:/.test(src) ? "" : String(src).split("/").pop().replace(/\.md$/, ""));
            if (tabName) document.title = tabName;
          }
          if (window.lcScanElement) window.lcScanElement(root);
          if (window.lcRebase)      window.lcRebase(root);
          if (window.lcCellsRescan) window.lcCellsRescan();   // {= } cells in the rendered page
          if (spec.gh && barSt.repo) {
            healRelLinks(root, barSt.repo, barSt.path);
            healImages(root, root.dataset.lcHealRepo || barSt.repo, root.dataset.lcHealPath || barSt.path);
          }
          /* RT slides parity: the deck census ran at page load, before this
             render existed — rebuild it around the rendered sections. Page-
             level runner only: an embedded demo must not hijack its host
             page's deck. */
          if (!fixedSrc && window.lcSlidesRebuild) window.lcSlidesRebuild(root);
          if (bar) courseAssistance(root, src);   /* the course's "Need assistance?", page-level only */
          status.style.display = "none";
          /* an import that came all the way in: a pad's next drawing need not bring it again */
          if (root.parentNode && root.parentNode.classList.contains("lc-runner-quiet")) {
            /* the classes it declares, by name: it counts as in only once the page knows each one —
               a phone runs the python a beat after the file lands (Michel's iPhone, 2026-12-02:
               «2 broken wires: source «Listing», source «Wallet»») */
            var names = [];
            Array.prototype.forEach.call(root.querySelectorAll("pre, code"), function (c) {
              String(c.textContent || "").replace(/^class\s+([A-Za-z_]\w*)/gm, function (m, n) { if (names.indexOf(n) < 0) names.push(n); return m; });
            });
            window._lcImported[src] = names;
          }
          if (bar) {
            /* a bench (any gh: source that isn't the course vault) flips the
               topbar into the learner's safe playground */
            if (spec.gh && barSt.repo && !/-vault$/.test(barSt.repo) && window.lcBenchMode)
              window.lcBenchMode(barSt.repo, barSt.path);
            barSt.loading = false; paintBar(bar, barSt);
          }
        });
      })
      .catch(function (err) {
        status.style.display = "";
        if (root.dataset.lcMorph) { delete root.dataset.lcMorph; root.style.opacity = ""; }
        if (bar) { barSt.loading = false; paintBar(bar, barSt); }
        var st = err && err.status;
        if (root.dataset.lcBenchFirst && st === 404) {
          status.textContent = "📝 Not written yet — this shows your own file once you 💾 it in its lesson.";
          return;
        }
        var hasPat = false; try { hasPat = !!localStorage.getItem("lc_ed_pat"); } catch (e) {}
        if (err && err.gh && (st === 404 || st === 401) && !hasPat) {
          /* NO KEY IS NOT AN ERROR, IT IS A MISSING STEP — so say the steps
             (Michel, 2026-08-13: *"if the FF has no key, we should at least
             have a better message, and some directions"*). One line for what
             is happening, then the three moves, in order, with the door to
             make the key. */
          /* WHERE THE KEY GOES depends on the road. A visitor's tab has the
             Get started pill, top right. Inside Canvas the bar is the class
             crumb and that menu is hidden — so "paste it in Get started"
             pointed at nothing, and Gabriel lost a week to it (survey,
             2026-09-22: "the api key needed me to reenter it and somehow
             lost the key so it wouldn't let me edit things"). On the
             class road the place is ⚙️ Setup, step 2, and the door is
             named and linked. */
          var mkKey = "<a href=\"https://github.com/settings/tokens/new?scopes=repo&description=" +
            encodeURIComponent("Lightcode course key") + "\" target=\"_blank\" rel=\"noopener\" " +
            "style=\"display:inline-block;margin:0.4em 0;padding:0.4em 0.9em;border:1px solid #d0e3f5;border-radius:8px;background:#fff;color:#0066cc;font-weight:600;text-decoration:none\">🪜 Create a course key</a>";
          /* A PUBLIC REPO NEEDS NO KEY: GitHub answers 404 both for a file
             that isn't there and for a private repo, so ask the repo itself
             (no key) before sending anyone to make one (Michel, 2026-12-17:
             a mistyped public path said "This course is private"). */
          var pubOwner = gm ? gm[1] : (rw ? rw[1] : ""), pubRepo = gm ? gm[2] : (rw ? rw[2] : "");
          var pubPath = gm ? gm[3] : (rw ? rw[3] : src);
          if (pubOwner) {
            status.textContent = "🔎 Looking…";
            fetch("https://api.github.com/repos/" + pubOwner + "/" + pubRepo, { cache: "no-store" })
              .then(function (r) {
                if (r.ok) {
                  status.innerHTML = "📄 <b>Not found</b> — <code>" + esc(pubPath) + "</code> is not in <b>" +
                    esc(pubOwner + "/" + pubRepo) + "</b>, a public repo: no key needed. Check the path (spelling, folder, .md).";
                } else { askKey(); }
              })
              .catch(askKey);
            return;
          }
          askKey();
          function askKey() {
          status.innerHTML =
            "🔒 <b>This course is private</b> — it opens with your own GitHub key, and this browser has none yet.<br>" +
            "<ol style=\"margin:0.5em 0 0.2em 1.2em;padding:0;line-height:1.6\">" +
            "<li>" + mkKey + " — a <b>classic</b> token with the <code>repo</code> scope.</li>" +
            "<li>" + pasteWhere("Paste it into") + ".</li>" +
            "<li>Reload this page.</li></ol>" +
            "<div style=\"font-size:0.9em;color:#6b7280;margin-top:0.4em\">Already have a key on another device? Same steps — the key lives in the browser, not in your account. If it still says this, ask your teacher whether you have access to this course.</div>";
          }
        }
        /* 401 IS A KEY THAT NO LONGER WORKS, and it deserves the same
           diagnosis as a 404 — the probe below names the real cause. Michel,
           2026-08-13, opening a vault link in a second browser: the bar said
           "⚠️ Could not load: HTTP 401", which tells a learner nothing and
           tells a teacher less. (A 401 with no key at all is handled above.) */
        else if (err && err.gh && (st === 404 || st === 401) && hasPat) {
          var keyFor = gm ? gm[1] : (rw ? rw[1] : "course");
          var keyNote = encodeURIComponent("Lightcode course key — " + keyFor);
          var repoName = (barSt.repo || "") + "/" + (barSt.path || "");
          var ladder = "<a href=\"https://github.com/settings/tokens/new?scopes=repo&description=" + keyNote + "\" target=\"_blank\" rel=\"noopener\" " +
            "style=\"display:inline-block;margin:0.4em 0;padding:0.4em 0.9em;border:1px solid #d0e3f5;border-radius:8px;background:#fff;color:#0066cc;font-weight:600;text-decoration:none\">🪜 Create a classic course key</a>";
          /* DIAGNOSE, don't guess: probe the key live. The message then names
             the ACTUAL cause — bad key / missing scope / fine-grained can't
             reach this repo / a real 404 — instead of a catch-all. */
          status.innerHTML = "🔎 Checking your key…";
          var pat = ""; try { pat = localStorage.getItem("lc_ed_pat") || ""; } catch (e) {}
          fetch("https://api.github.com/user", { headers: { Authorization: "Bearer " + pat, "X-GitHub-Api-Version": "2022-11-28" }, cache: "no-store" })
            .then(function (r) {
              var scopes = r.headers.get("X-OAuth-Scopes");
              return r.json().then(function (u) { return { ok: r.ok, login: u && u.login, scopes: scopes }; });
            })
            .then(function (d) {
              var fine = pat.indexOf("github_pat_") === 0;
              if (!d.ok) {
                status.innerHTML = "🔑 Your key isn’t valid anymore — generate a fresh one.<br>" + ladder + " → paste it right here:" + keyHere() +
                  "<div style=\"font-size:0.85em;color:#6b7280\">(or " + pasteWhere("in") + ", then reload)</div>";
                wireKeyHere(status);
              } else if (!fine && (d.scopes || "").split(",").map(function (s) { return s.trim(); }).indexOf("repo") < 0) {
                status.innerHTML = "🔑 Signed in as <b>@" + (d.login || "?") + "</b>, but your key is missing the <code>repo</code> scope.<br>" + ladder + " → " + pasteWhere("paste it in") + ", reload.";
              } else if (fine) {
                /* A FINE-GRAINED KEY IS NOT AUTOMATICALLY THE CULPRIT. This
                   branch blamed the token for every 404, so walking into a
                   folder that simply had no index.md was reported as "your
                   token can't reach michelzam/lightcodelab" — to the owner
                   of that repo, whose token reached it perfectly well
                   (Michel, 2026-08-19). Ask the repo first: if the key can
                   read it, the missing thing is the FILE. */
                fetch("https://api.github.com/repos/" + barSt.repo, { headers: { Authorization: "Bearer " + pat, Accept: "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28" }, cache: "no-store" })
                  .then(function (r2) {
                    if (r2.ok) {
                      status.innerHTML = "📄 No such file: <code>" + esc(barSt.path) +
                        "</code> in <code>" + repoName + "</code>. Your key reads that repo fine — " +
                        "the path is what is missing (a folder with no <code>index.md</code> lands here too).";
                    } else {
                      status.innerHTML = "🔑 Signed in as <b>@" + (d.login || "?") + "</b> with a fine-grained token that can’t reach <code>" + repoName + "</code> (HTTP " + st + "). Fine-grained tokens are limited to selected repos — use a <b>classic</b> key instead:<br>" + ladder + " → paste, reload.";
                    }
                  })
                  .catch(function () {
                    status.innerHTML = "🔑 Signed in as <b>@" + (d.login || "?") + "</b> with a fine-grained token that can’t reach <code>" + repoName + "</code> (HTTP " + st + "). Fine-grained tokens are limited to selected repos — use a <b>classic</b> key instead:<br>" + ladder + " → paste, reload.";
                  });
              } else {
                /* valid repo key + 404 on the file: is it the REPO that's
                   missing (no bench / not enrolled) or just the FILE (bench
                   behind — needs a Refresh)? Probe the repo to tell them apart. */
                /* which session? The one this browser is PAIRED with — the door
                   and the wizard stamp it. It used to be guessed from the repo
                   name, and a learner reading the VAULT (no bench yet) was sent
                   to a session called "uwm-build-ai" — the org, minus "-vault"
                   (Alonzo, 2026-09-04). Unpaired → no hub=, the wizard lists
                   every session the key can see. */
                var pairedHub = ""; try { pairedHub = localStorage.getItem("lc_ed_session") || ""; } catch (e) {}
                if (/^lc:/.test(pairedHub)) pairedHub = "";
                var doorUrl = (window.lcHref ? window.lcHref("/courses/join") : "/courses/join") + "?go=bench" + (pairedHub ? "&hub=" + encodeURIComponent(pairedHub) : "");
                fetch("https://api.github.com/repos/" + barSt.repo, { headers: { Authorization: "Bearer " + pat, Accept: "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28" }, cache: "no-store" })
                  .then(function (r2) {
                    if (r2.ok && /-vault$/.test(barSt.repo || ""))
                      /* THE VAULT IS NOT A BENCH (Michel, 2026-10-28: Assignment
                         07's frame said "nothing in your bench yet" about a
                         recap the vault had never received — the page was
                         written after the last courses publish). A vault
                         404 is the teacher's: the course has no such page
                         yet; neither 💾 nor a Refresh on the learner's side
                         can bring it. */
                      status.innerHTML = "📄 Not in the course yet: <code>" + (barSt.repo || "") + "</code> has no <code>" + esc(barSt.path || "") +
                        "</code>. Nothing to do on your side — the page reaches the course when the teacher publishes it.";
                    else if (r2.ok)
                      /* TWO CAUSES, ONE 404, AND THE RUNNER CANNOT TELL THEM
                         APART: a lesson page the hub has not delivered yet
                         (Refresh fixes it), or a page the learner builds and
                         has not saved (only 💾 makes it exist). Naming only
                         the first sent Michel to Refresh forever. */
                      status.innerHTML = "📄 Nothing at <code>" + (barSt.path || "") + "</code> in your bench yet — either you haven’t saved this page from its lesson (press 💾 there), or your bench is <b>behind</b> and a Refresh will bring it:<br>" +
                        "<a href=\"" + doorUrl + "\" style=\"display:inline-block;margin:0.4em 0;padding:0.4em 0.9em;border:1px solid #d0e3f5;border-radius:8px;background:#fff;color:#0066cc;font-weight:600;text-decoration:none\">🎓 Open my course → Refresh</a>";
                    else
                      status.innerHTML = "🎒 No bench <code>" + repoName.split("/").slice(0, 2).join("/") + "</code> yet for <b>@" + (d.login || "?") + "</b> — open your course to create one:<br>" +
                        "<a href=\"" + doorUrl + "\" style=\"display:inline-block;margin:0.4em 0;padding:0.4em 0.9em;border:1px solid #d0e3f5;border-radius:8px;background:#fff;color:#0066cc;font-weight:600;text-decoration:none\">🎓 Open my course → Create bench</a>";
                  })
                  .catch(function () { status.innerHTML = "⚠️ <code>" + repoName + "</code> returns HTTP 404 — reload, or tell your teacher."; });
              }
            })
            .catch(function () {
              status.innerHTML = "🔑 Your key can’t open <code>" + repoName + "</code> (HTTP " + st + ").<br>" + ladder + " → paste, reload.";
            });
        }
        else
          status.textContent = "⚠️ Could not load: " + (st ? "HTTP " + st : (err && err.message) || err);
      });
  }

  /* A COURSE PAGE MUST NOT NAME ITS OWN VAULT (Michel, 2026-08-12: the
     course index embeds `_setup.md`). `src="_setup.md"` means *the file
     beside me* — and "me" is the lab copy while authoring, the org vault
     for learners, a fork tomorrow. So a relative src resolves against the
     render this runner sits in, exactly like a link in the same page. */
  function relativeSrc(el, src) {
    if (!src || /^[a-z]+:/i.test(src) || src.charAt(0) === "/") return src;
    var host = el.closest && el.closest("[data-lc-src-path]");
    if (!host) return src;
    var dir = (host.getAttribute("data-lc-src-path") || "").split("/").slice(0, -1).join("/");
    var repoEl = el.closest("[data-lc-src-repo]");
    var repo = repoEl ? (repoEl.getAttribute("data-lc-src-repo") || "") : "";
    var out = [];
    (dir ? dir + "/" + src : src).split("/").forEach(function (seg) {
      if (!seg || seg === ".") return;
      if (seg === "..") { out.pop(); return; }
      out.push(seg);
    });
    var path = out.join("/");
    return repo ? "gh:" + repo + "/" + path : "/" + path.replace(/^docs\//, "");
  }

  /* WHICH MODULE AM I IN? The folder name is not an answer — module_06 is a
     path, "06·Ask Well" is a title (Michel, 2026-08-13). So the module's own
     index.md is read once per session and remembered; the page's title comes
     free from the render that just happened. */
  function headingOf(text) {
    var m = /^\s*#{1,2}\s+(.+)$/m.exec(String(text || ""));
    return m ? m[1].trim() : "";
  }
  function moduleTitle(src, dir) {
    var key = "lc_modtitle:" + dir;
    /* ONE READ PER COVER: the crumb and the page's shelves (folder.md) ask
       for the same title at the same moment — they share the read in flight
       (Michel, 2026-11-04: "check frugality GH R/W") */
    var memo = (window._lcModTitles = window._lcModTitles || {});
    if (memo[key]) return memo[key];
    try { var hit = sessionStorage.getItem(key); if (hit) return (memo[key] = Promise.resolve(hit)); } catch (e) {}
    var sib = src.replace(/[^\/]+$/, "index.md");
    var spec = resolveSrc(sib);
    return (memo[key] = fetch(spec.url, spec.headers ? { headers: spec.headers } : undefined)
      .then(function (r) { return r.ok ? r.text() : ""; })
      .then(function (t) {
        var title = headingOf(t);
        if (title) { try { sessionStorage.setItem(key, title); } catch (e) {} }
        return title;
      }).catch(function () { return ""; }));
  }
  function crumbFrom(src, root) {
    var path = root.dataset.lcSrcPath || "";
    var h = root.querySelector("h1, h2");
    var page = h ? h.textContent.trim() : "";
    var dir = path.split("/").slice(0, -1).join("/");
    if (/(^|\/)index\.md$/i.test(path)) { window.lcSetCrumb(page, "", ""); return; }
    /* the module's own cover, so the crumb's module name can lead there —
       same file moduleTitle() already reads for the name */
    var href = "#src=" + src.replace(/[^\/]+$/, "index.md");
    window.lcSetCrumb("", page);
    moduleTitle(src, dir).then(function (mt) { if (mt) window.lcSetCrumb(mt, page, href); });
  }

  /* The window's name. An author who typed one has said it; an author who
     wrote title="" is asking for the file's own — which does not exist until
     the render lands, so watch the root and take the first h1 that appears
     (falling back to the file name, because a nameless window looks broken).
     The h1 itself stays hidden: the bar is now where the name lives. */
  function paintWinTitle(wrap, root, given, src) {
    var el = wrap.querySelector(".lc-win-title");
    if (!el) return;
    if (given) { el.textContent = given; return; }
    var fallback = (src || "").split("/").pop().replace(/\.md$/i, "").replace(/^_+/, "");
    el.textContent = fallback;
    /* the name follows every render, not only the first: a shipped app's
       window shows each copy picked in its versions (Michel, 2026-10-25:
       "changes in the title … only displayed in the deployed app") */
    var obs = new MutationObserver(function () {
      var h = root.querySelector("h1");
      if (!h) return;
      var t = (h.textContent || "").trim();
      if (t && el.textContent !== t) el.textContent = t;
    });
    obs.observe(root, { childList: true, subtree: true });
  }

  /* A RUNNER ASKED THE SAME IS THE SAME (Michel, 2026-12-03, Module 10 page 4:
     "when I … type Trader, the editor is very slow"): its file, resolved, and
     every setting written on it */
  function runnerSig(el) {
    var src = relativeSrc(el, (el.getAttribute && el.getAttribute("src")) || "");
    return [src].concat([].map.call(el.attributes || [], function (a) { return a.name + "=" + a.value; })
      .filter(function (x) { return !/^(data-lc-|class=|style=)/.test(x); }).sort()).join("|");
  }
  window.lcRunnerSig = function (el) { return el && el.getAttribute && el.getAttribute("src") ? runnerSig(el) : ""; };
  function upgradeRunner(el) {
    if (el.dataset.lcUpgraded) return;
    /* a pad's whole redraw kept this runner's drawing (mdpad.md, _lcRunPool):
       asked the same, it is put back as it was — not fetched, not run again */
    if (el.getAttribute && el.getAttribute("quiet") !== "true" && el.getAttribute("src")) {
      for (var ph = el.parentNode; ph && ph.nodeType === 1; ph = ph.parentNode) {
        if (!ph._lcRunPool) continue;
        var sg = runnerSig(el), kw = ph._lcRunPool[sg];
        if (kw && el.parentNode) { delete ph._lcRunPool[sg]; el.parentNode.replaceChild(kw, el); return; }
        break;
      }
    }
    el.dataset.lcUpgraded = "1";
    var fixedSrc = relativeSrc(el, (el.getAttribute && el.getAttribute("src")) || "");
    /* title="Adoption Day" → the embed wears a window bar. Absent = the plain
       bordered box, so nothing written before this changes. title="" is not
       nothing: it means "use the injected file's own name", filled in below
       once the render has one. Page-level runners keep the bench bar. */
    var winTitle = fixedSrc ? el.getAttribute("title") : null;
    var wrap = document.createElement("div");
    wrap.className = fixedSrc ? "lc-runner lc-runner-embed" : "lc-runner";
    if (winTitle !== null) wrap.className += " lc-runner-win";
    if (fixedSrc && el.getAttribute("quiet") === "true") wrap.className += " lc-runner-quiet";
    /* one page-level runner (the /run page) publishes canonical ids; embedded
       demos get scoped classes so several can coexist without id clashes */
    var idAttr = fixedSrc ? "" : ' id="lc-run"';
    wrap.innerHTML = (winTitle !== null
                        ? '<div class="lc-win-bar"><span class="lc-win-dots" aria-hidden="true">' +
                          '<i></i><i></i><i></i></span><span class="lc-win-title"></span></div>'
                        : "") +
                     (fixedSrc ? "" : '<div class="lc-run-bar" style="display:none"></div>') +
                     '<div class="lc-run-status" style="color:#4b5563;font-size:0.9em">Loading…</div>' +
                     '<div class="lc-run markdown-body"' + idAttr + '></div>';
    /* an embedded window keeps the author's id, so a tour's at: and the
       x-ray verb can address it like any other part (Michel, 2026-09-22) */
    if (fixedSrc && el.id) { wrap.id = el.id; wrap.setAttribute("data-lc-id", el.id); }
    /* what this runner was asked: a pad's whole redraw puts back a runner
       asked the same, drawn as it is (mdpad.md, lcRunnerSig) */
    if (fixedSrc) wrap.setAttribute("data-lc-runner-sig", runnerSig(el));
    el.parentNode.replaceChild(wrap, el);
    var status = wrap.querySelector(".lc-run-status");
    var root = wrap.querySelector(".lc-run");
    var bar = wrap.querySelector(".lc-run-bar");
    if (winTitle !== null) paintWinTitle(wrap, root, winTitle, fixedSrc);
    /* a ship: embed needs its bay to resolve, and re-renders itself the
       moment the 🚀 on the same page reports a ship of its app */
    if (el.getAttribute && el.getAttribute("bench") === "true") root.dataset.lcBenchFirst = "1";
    if (/^ship:/.test(fixedSrc || "")) {
      root.dataset.lcShipBay = el.getAttribute("bay") || "";
      /* the HOST page's repo, for the same foreign-pairing guard the ship
         button applies when deriving the reader's bay */
      var hostEl = el.closest && el.closest("[data-lc-src-repo]");
      root.dataset.lcShipHost = (hostEl && hostEl.getAttribute("data-lc-src-repo")) || "";
      var shipName = fixedSrc.slice(5);
      /* a copy picked in the ship panel's versions, the time machine, or a
         new ship. A MORPH, NOT A FLASH (Michel, 2026-10-25: "a bit flashy …
         the height is not fixed, it also dances the qrcode up and down"):
         the window keeps the tallest height it has shown, the copy on screen
         fades while the next one loads, and the next one fades in over it. */
      var morph = function (e) {
        if (!(e.detail && e.detail.app === shipName)) return;
        if (!root.firstElementChild) { render(status, root, fixedSrc, bar); return; }   /* nothing on screen yet */
        var hold = Math.max(root.offsetHeight, +(root.dataset.lcHold || 0));
        root.dataset.lcHold = String(hold);
        root.style.boxSizing = "border-box";   /* the held height is the outer one: padding counted once */
        root.style.minHeight = hold + "px";
        root.style.transition = "opacity 0.3s ease";
        root.style.opacity = "0.15";
        root.dataset.lcMorph = "1";
        /* THE OPEN TAB STAYS OPEN (Michel, 2026-10-25: "if I select the author
           tab, I would like to see the changes on that tab during timetravel"):
           which tab of the app's menu was open, by position, reopened on the
           next copy before it fades in */
        var openTab = root.querySelector(".lc-tabs > .lc-tab-bar .lc-tab-btn.active");
        if (openTab) root.dataset.lcTab = String([].indexOf.call(openTab.parentNode.children, openTab));
        else delete root.dataset.lcTab;
        setTimeout(function () { render(status, root, fixedSrc, bar); }, 220);
      };
      window.addEventListener("lc_ship_pick", morph);
      window.addEventListener("lc_shipped", morph);
    }
    render(status, root, fixedSrc, bar);
    /* A CARD CLICK IS A NAVIGATION, so it must land at the top of the new
       page. Inside the runner a link only changes the hash and the document
       is re-rendered IN PLACE — the browser has no reason to scroll, so a
       reader who clicked a card near the bottom of a long module arrived
       mid-way down a page they had never seen (Michel, 2026-08-11). Jump
       only when the SOURCE changed: a same-page fragment must keep its
       landing spot, and a re-render of the same file (a save, a refresh)
       must not throw the reader back to the top. */
    if (!fixedSrc) {
      var lastSrc = hashSrc();
      window.addEventListener("hashchange", function () {
        var now = hashSrc();
        var moved = now && now !== lastSrc;
        lastSrc = now;
        /* another lesson, in place: a new visit (dataset.md keeps a table's link per visit) */
        if (moved) window._lcVisit = (window._lcVisit || 0) + 1;
        render(status, root, "", bar);
        if (moved) window.scrollTo({ top: 0, behavior: "instant" });
      });
    }
  }

  if (window.lcRegisterUpgrader) window.lcRegisterUpgrader("p.runner", upgradeRunner);
  /* .import — a file's data, not its window (Michel, 2026-10-31: "Should
     runner be called rather import?" → "go import"). The link names the file:
     [The projects](_projects.md) {: .import }; bench="true" reads the
     learner's copy first. It IS a quiet runner: one engine, two words — a
     runner shows a file, an import brings what it declares. */
  window._lcImported = window._lcImported || {};   /* resolved src → brought once on this page */
  /* what an import's link names, resolved — a pad keeps an import it already has (mdpad.md) */
  window.lcImportSrc = function (el) {
    var a = el.querySelector && el.querySelector("a[href]");
    var href = el.getAttribute("src") || (a ? a.getAttribute("href") || "" : "");
    return href && href !== "#" ? relativeSrc(el, href) : "";
  };
  function upgradeImport(el) {
    if (el.dataset.lcUpgraded) return;
    if (!el.getAttribute("src")) {
      var a = el.querySelector("a[href]");
      var href = a ? a.getAttribute("href") || "" : "";
      if (href && href !== "#") el.setAttribute("src", href);
    }
    el.setAttribute("quiet", "true");
    /* ONE FILE, IMPORTED ONCE (Michel, 2026-12-02, Module 10's app: the app
       imports the marketplace, and so does the market page it runs): what a
       file declares is the page's already — a second import of the same file
       stays a quiet marker, its classes and its parts not made twice */
    /* ONE FILE, IMPORTED ONCE — ONLY WHEN SAFE (Michel's iPhone, 2026-12-02:
       «2 broken wires», then «NameError: name 'Listing' isn't defined»): a
       twin on the page counts once it came all the way and every class it
       declares is the page's; a twin still on its way is waited for, then
       asked again — never assumed. A pad's redraw keeps its own import
       instead (mdpad.md). */
    var already = relativeSrc(el, el.getAttribute("src") || "");
    if (already) {
      /* in: the file came all the way, and every class it declares is the page's
         (a file of data only — a query, a list — is in once it came) */
      var known = function (needClasses) {
        var had = window._lcImported[already], models = window.lcModels || {};
        if (!had || (needClasses && !had.length)) return false;
        return had.every(function (n) { return models[n]; });
      };
      var twinNow = function () {
        return Array.prototype.some.call(document.querySelectorAll(".lc-runner-quiet > .lc-run[data-lc-src]"), function (r) {
          return r.dataset.lcSrc === already && document.documentElement.contains(r);
        });
      };
      var marker = function () {
        el.dataset.lcUpgraded = "1";
        el.className += " lc-import-twin";
        el.style.display = "none";
        el.setAttribute("data-lc-import-of", already);
        if (el.id) el.removeAttribute("id");
      };
      if (twinNow() && known(false)) { marker(); return; }
      if (twinNow()) {
        /* the same file, on its way elsewhere on the page: wait for it, then decide */
        el.dataset.lcUpgraded = "1";
        var tries = 0;
        (function wait() {
          if (!document.documentElement.contains(el)) return;
          if (known(false)) { marker(); return; }
          if (!twinNow() || ++tries > 60) { delete el.dataset.lcUpgraded; upgradeRunner(el); return; }
          setTimeout(wait, 250);
        })();
        return;
      }
    }
    upgradeRunner(el);
  }
  if (window.lcRegisterUpgrader) window.lcRegisterUpgrader("p.import", upgradeImport);
})();
</script>
