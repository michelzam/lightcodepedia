<script>
/* ── Frame flags — the host (Canvas, an LMS, any page that iframes us) decides
   how much of the platform a learner gets, per URL. Orthogonal on purpose:
     ?focus=1       menu bar stays for CONTEXT but goes read-only; nothing that
                    navigates away survives (no home, no related, no pager)
     ?editable=0|1  the page editor, independent of focus
     ?navigable=0|1 internal links live in-frame, or neutralised
     ?open=a,b      glob allowlist — links a focused page may still follow
                    (they open IN-FRAME by default, carrying the flags)
     ?open_in=tab   send those allowlisted links to a new tab instead
     ?strict=1      every prerequisite also requires the pages' PROOFS to be
                    green, not only their points — a block's own features=
                    still decides for itself
   Flags are a SCOPE, not a page setting: every same-origin hop carries them
   forward, so a course framed by an LMS stays inside the frame the teacher
   set up instead of arriving as the full platform in a new tab.
   Defaults are today's behaviour: everything on, nothing suppressed —
   INCLUDING under focus. Focus once implied navigable=0, and that killed
   every card link a framed learner tapped: a course you cannot walk is not
   a course. Staying in the teacher's scope is the flags riding along, not
   the links dying; ?navigable=0 is still there for the author who really
   means "this page only". ?embed=true keeps its old meaning (hide the bar). */
/* callable, not a one-shot: a page-level `.frame` declaration merges its
   flags into the URL after render and re-applies through this same door —
   one reading of the flags, wherever they came from (Michel, 2026-08-25) */
/* ── UTC stamps read on the reader's clock (Michel, 2026-09-09) ────────
   Files, memory and GitHub keep ISO-Z; a teacher in Milwaukee read
   01:43Z as the middle of the night. Every view that prints a value asks
   here: a stamp becomes local time, the UTC stays one hover away. Not a
   toggle, not a state — one reading, wherever a grid or a card prints. */
window.lcWhen = function (v) {
  /* ISO with a zone: Z, or an offset the way GitHub dates an invitation
     (2026-09-11T11:56:32.000-05:00 — read raw on the desk, 2026-09-15).
     The hover always carries UTC, whatever zone the stamp came in. */
  if (typeof v !== "string" || !/^\d{4}-\d\d-\d\dT\d\d:\d\d(:\d\d(\.\d+)?)?(Z|[+-]\d\d:\d\d)$/.test(v)) return null;
  var d = new Date(v);
  if (isNaN(d.getTime())) return null;
  var o = { month: "short", day: "numeric", hour: "numeric", minute: "2-digit" };
  if (d.getFullYear() !== new Date().getFullYear()) o.year = "numeric";
  return { text: d.toLocaleString(undefined, o), utc: /Z$/.test(v) ? v : d.toISOString() };
};
window.lcFrameApply = function () {
  var q = new URLSearchParams(location.search);
  var flag = function (name, dflt) {
    var v = q.get(name);
    if (v === null) return dflt;
    return v !== "0" && v !== "false" && v !== "off";
  };
  var root = document.documentElement;
  if (q.get("embed") === "true") root.classList.add("lc-embed-mode");
  /* A PAGE A HOST SERVES (Michel, 2026-10-22: "get started pill … is not
     appropriate anymore!", "actually the whole menu is useless"): the bar is
     the public site's — its menu, its key — and the host is someone's own
     machine; the page stands alone, its heading kept */
  if (document.querySelector('meta[name="lc-host-serves"]')) {
    root.classList.add("lc-hosted");
    /* its own links go to the host it came from, read from the page's own
       address — "server" on /dashboard/ is /dashboard/server, not the base's
       /server (Michel, 2026-10-22: "a fixed index page … with click
       navigation to all examples") */
    if (!window._lcHostedLinks) {
      window._lcHostedLinks = true;
      document.addEventListener("click", function (e) {
        var a = e.target && e.target.closest ? e.target.closest("a[href]") : null;
        if (!a || e.defaultPrevented || a.target === "_blank" || e.metaKey || e.ctrlKey) return;
        var h = a.getAttribute("href") || "";
        if (!h || h.charAt(0) === "#" || /^[\w+.-]+:/.test(h)) return;
        e.preventDefault();
        location.href = new URL(h, location.origin + location.pathname).href;
      });
    }
  }
  var focus = flag("focus", false);
  if (focus) root.classList.add("lc-focus-mode");
  /* editable: explicit wins everywhere — that is how a focused page keeps its
     editor while an embedded one hides it. */
  if (q.has("editable")) root.classList.add(flag("editable", true) ? "lc-editable" : "lc-not-editable");
  /* ?crumb=<course name> — the LMS view. The bar stops being a menu and
     becomes one read-only line: the course, the module, the page. A learner
     inside a Canvas iframe has Canvas's navigation already; ours only has to
     say WHERE THEY ARE (Michel, 2026-08-13).
     ?up=0 — the folder's ⬆️ Up pill disappears, so an iframe scoped to one
     module cannot walk out of it. */
  var crumb = q.get("crumb");
  /* a session in the address is the Canvas road too: the join wizard is
     embedded with ?hub= and no crumb, and opened the full account menu —
     two doors out of the module and a fork under Onboarding (Michel,
     2026-09-21). Same chip, same read-only bar. */
  var canvasRoad = !!(crumb || q.get("hub"));
  if (canvasRoad) root.classList.add("lc-crumb-mode");
  /* THE CANVAS ROAD HAS NO FORK. A student's bench is forged by the desk,
     yet "Start here" on a Canvas page led to the community wizard and its
     fork of the site (Jessica, 2026-09-21). In crumb mode that door is the
     class wizard, scoped to the session the address or the pairing names;
     a visitor's tab keeps the community road untouched. */
  window.lcClassDoor = function () {
    var hub = q.get("hub") || "";
    if (!hub) { try { hub = localStorage.getItem("lc_ed_session") || ""; } catch (e) {} if (/^lc:/.test(hub)) hub = ""; }
    return "/courses/join" + (hub ? "?hub=" + encodeURIComponent(hub) : "");
  };
  if (canvasRoad) document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll("a.lc-sd-row, a.lc-ud-row").forEach(function (a) {
      if (!/\/start$/.test(a.getAttribute("href") || "")) return;
      var door = window.lcClassDoor();
      a.setAttribute("href", window.lcHref ? window.lcHref(door) : door);
      if (a.firstElementChild) a.firstElementChild.textContent = "🎓";
      if (a.lastElementChild) a.lastElementChild.textContent = "Join your class";
    });
  });
  /* ?strict=1 — every prerequisite on every page of this frame also asks for
     the PROOFS, not only the points (Michel, 2026-08-13: *"a url param to
     apply this globally! 2 levels: global by url, local by knob"*). The URL
     sets the default for the whole scope; a block's own features= still wins,
     in both directions, so one page can opt out of a strict frame. */
  window.lcFrame = {
    crumb: crumb || "",
    strict: flag("strict", false),
    up: flag("up", true),
    focus: focus,
    editable: q.has("editable") ? flag("editable", true) : !root.classList.contains("lc-embed-mode"),
    navigable: flag("navigable", true),
    open: (q.get("open") || "").split(",").map(function (s) { return s.trim(); }).filter(Boolean),
    open_in: (q.get("open_in") || "frame").toLowerCase()
  };
};
window.lcFrameApply();
</script>
<style>
#lc-topbar {
  position: fixed;
  top: 0; left: 0; right: 0;
  height: 48px;
  background: rgba(255,255,255,0.95);
  border-bottom: 1px solid #ddd;
  display: flex;
  align-items: center;
  padding: 0 1.2rem;
  gap: 1.4rem;
  z-index: 1000;
  font-size: 0.9rem;
  backdrop-filter: blur(4px);
}
#lc-topbar .lc-brand {
  font-weight: bold;
  text-decoration: none;
  color: #333;
  margin-right: auto;
}
/* ── user pill ── */
#lc-user-pill { position: relative; flex-shrink: 0; }
#lc-user-btn {
  background: none; border: 1px solid #ddd; border-radius: 50%;
  padding: 2px; cursor: pointer; display: flex; align-items: center; line-height: 1;
}
#lc-user-btn:hover { border-color: #0066cc; box-shadow: 0 0 0 2px #e8f0fe; }
#lc-user-btn img { width: 28px; height: 28px; border-radius: 50%; display: block; }
/* 🔄 on the avatar when the bench is behind its hub (Michel, 2026-11-08: "I see no sync button") */
#lc-user-btn { position: relative; }
#lc-user-sync-dot { position: absolute; right: -4px; bottom: -4px; font-size: 13px; line-height: 1; background: #fff; border-radius: 50%; padding: 1px; box-shadow: 0 0 0 1px #d0d0d0; }
#lc-user-sync-dot[hidden] { display: none; }
#lc-user-caret { display: none; }
#lc-user-drop {
  display: none; position: absolute; right: 0; top: calc(100% + 6px);
  background: #fff; border: 1px solid #ddd; border-radius: 10px;
  box-shadow: 0 6px 24px rgba(0,0,0,.12); min-width: 220px; z-index: 2000;
  overflow: hidden;
}
#lc-user-drop.open { display: block; }
.lc-ud-head {
  display: flex; align-items: center; gap: 10px;
  padding: 14px 16px; border-bottom: 1px solid #eee; background: #fafafa;
}
.lc-ud-head img { width: 40px; height: 40px; border-radius: 50%; }
.lc-ud-name { font-weight: 600; font-size: 0.9em; line-height: 1.3; }
.lc-ud-login { font-size: 0.8em; color: #888; }
.lc-ud-karma-row {
  color: #b36a00; background: #fffbf0; justify-content: space-between;
  border-bottom: 1px solid #f0e8d0;
}
.lc-ud-karma-row:hover { background: #fff3d0; }
.lc-ud-karma-pts { font-weight: 700; }
.lc-ud-row {
  display: flex; align-items: center; gap: 8px;
  padding: 9px 16px; font-size: 0.85em; color: #333; text-decoration: none;
  border-bottom: 1px solid #f0f0f0; cursor: pointer;
}
.lc-ud-row:hover { background: #f5f5f5; }
.lc-ud-row:last-child { border-bottom: none; }
.lc-ud-row.danger { color: #c00; }
.lc-key-warn { background: #fff8e1 !important; color: #8a6d00 !important; }
.lc-key-dead { background: #fff5f5 !important; color: #c00 !important; }
.lc-key-warn a, .lc-key-dead a { color: inherit; text-decoration: underline; }
.lc-ud-legal, .lc-sd-legal { font-size: 0.78em !important; color: #aaa !important;
  border-top: 1px solid #f0f0f0; padding: 7px 16px !important; }
.lc-ud-legal:hover, .lc-sd-legal:hover { color: #888 !important; }
.lc-ud-repo { font-family: monospace; font-size: 0.8em; color: #555; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
/* ── get-started dropdown (logged-out) ── */
#lc-start-pill { position: relative; flex-shrink: 0; display: none; }
#lc-start-btn {
  font-size: 0.82em; color: #0066cc; background: #fff; cursor: pointer;
  border: 1px solid #0066cc; border-radius: 20px; padding: 4px 12px;
}
#lc-start-btn:hover { background: #e8f0fe; }
#lc-start-drop {
  display: none; position: absolute; right: 0; top: calc(100% + 6px);
  background: #fff; border: 1px solid #ddd; border-radius: 10px;
  box-shadow: 0 6px 24px rgba(0,0,0,.12); min-width: 180px; z-index: 2000; overflow: hidden;
}
#lc-start-drop.open { display: block; }
.lc-sd-row {
  display: flex; align-items: center; gap: 8px; padding: 10px 16px;
  font-size: 0.85em; color: #333; text-decoration: none; cursor: pointer;
  border-bottom: 1px solid #f0f0f0;
}
.lc-sd-row:hover { background: #f5f5f5; }
.lc-sd-row:last-child { border-bottom: none; }
@media (max-width: 700px) {
  #lc-user-btn .lc-user-login-label { display: none; }
  #lc-user-caret { display: none; }
}
#lc-topbar .lc-links { display: flex; gap: 1.2rem; }
#lc-topbar .lc-links p { margin: 0; }
#lc-topbar .lc-links a {
  text-decoration: none;
  color: #333;
  margin-right: 1rem;
}
#lc-topbar .lc-links a:hover { color: #0066cc; }
#lc-topbar .lc-link-icon { margin-right: 0.35em; }
@media (max-width: 700px) {
  #lc-topbar { padding: 0 0.7rem; gap: 0.8rem; flex-wrap: nowrap; }
  #lc-topbar .lc-link-label { display: none; }
  #lc-topbar .lc-link-icon { margin-right: 0; font-size: 1.15em; }
  #lc-topbar .lc-links a { margin-right: 0.5rem; }
  /* phones: icons stay in ONE row (menu line breaks otherwise stack them),
     and the fork chip shrinks to its ⑂ glyph — the tooltip keeps the story */
  #lc-topbar .lc-links { gap: 0.6rem; flex-wrap: nowrap; }
  #lc-topbar .lc-links br { display: none; }
  #lc-fork-hint .lc-fork-label { display: none; }
  /* THE FACE IS THE LAST THING TO GO. A flex row that cannot wrap grows past
     the screen instead, and on a phone the pill went with it — off the right
     edge, untappable, its menu opening where nobody could see it. The menu
     gives up width first (icons clip); the account chip never moves. */
  #lc-topbar .lc-links { min-width: 0; overflow: hidden; }
  #lc-user-pill, #lc-start-pill { flex-shrink: 0; }
}
body {
  padding-top: 56px;
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Oxygen-Sans, Ubuntu, Cantarell, "Helvetica Neue", Arial, sans-serif, "Apple Color Emoji", "Segoe UI Emoji";
  font-size: 16px;
  line-height: 1.5;
  color: var(--lc-ink, #111);
  -webkit-font-smoothing: antialiased;
}
.markdown-body { max-width: 980px; margin: 0 auto; padding: 1em 1.2rem 2em; }
/* layout="center": the part centred in the column; a beside row it starts, centred, each part its own width */
.lc-center { display: flex; justify-content: center; flex-wrap: wrap; gap: 0.6em; margin: 0.4em 0; }
.lc-blocks.lc-blocks-center { display: flex !important; justify-content: center; flex-wrap: wrap; gap: 0.6em; }
.lc-blocks.lc-blocks-center > .lc-center { display: contents; }
.lc-center > p, .lc-blocks-center > p { margin: 0; }
/* layout="wide": a part breaks out of the text column to the page's width —
   the window less 1rem a side, at most 1600px; margins, never a transform
   (a transform would hold the pad's fixed completion list) */
/* layout="float": docked, the part as it is, a small ↗ on a thin line above
   it (no frame, no title — the part has its own); floating, a translucent
   panel with a grip strip, dragged by it, resized from its corner; a bottom
   sheet on a phone */
.lc-float { margin: 0.2em 0 0.6em; }
.lc-float-bar { display: flex; align-items: center; justify-content: flex-end; gap: 0.4em; min-height: 1.2em;
  font-size: 0.85em; color: #57606a; user-select: none; }
.lc-float-grip { display: none; flex: 1; letter-spacing: 1px; color: #8c959f; }
.lc-float-go { border: 0; background: none; cursor: pointer; font-size: 1em; line-height: 1; padding: 0.1em 0.35em; border-radius: 6px; color: #57606a; }
.lc-float-go:hover { background: #eaeef2; }
.lc-float.lc-floating { position: fixed; z-index: 2147482000; margin: 0; display: flex; flex-direction: column;
  resize: both; overflow: hidden; min-width: 220px; min-height: 120px; max-width: calc(100vw - 8px); max-height: calc(100vh - 8px);
  border: 1px solid #d0d7de; border-radius: 10px;
  background: rgba(255, 255, 255, 0.82); backdrop-filter: blur(6px); -webkit-backdrop-filter: blur(6px);
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.22); opacity: 0.9; transition: opacity 0.15s; }
.lc-float.lc-floating:hover, .lc-float.lc-floating:focus-within { opacity: 1; }
/* while dragging: no text selection anywhere, no blur, no fade — smooth */
html.lc-float-dragging, html.lc-float-dragging * { user-select: none !important; -webkit-user-select: none !important; cursor: move !important; }
.lc-float.lc-floating.lc-dragging { backdrop-filter: none; -webkit-backdrop-filter: none; transition: none;
  opacity: 1; background: rgba(255, 255, 255, 0.95); will-change: left, top; }
.lc-float.lc-floating .lc-float-bar { touch-action: none; }
.lc-float.lc-floating .lc-float-bar { cursor: move; padding: 0.15em 0.5em; border-bottom: 1px solid #eaeef2; }
.lc-float.lc-floating .lc-float-grip { display: block; }
.lc-float.lc-floating .lc-float-body { flex: 1; overflow: auto; padding: 0.3em 0.5em; }
@media (max-width: 700px) {
  .lc-float.lc-floating { left: 0 !important; right: 0; top: auto !important; bottom: 0; width: auto !important;
    height: 45vh !important; resize: none; border-radius: 12px 12px 0 0; }
  .lc-float.lc-floating .lc-float-bar { cursor: default; }
}
.lc-wide { margin-left: calc((100% - min(100vw - 2rem, 1600px)) / 2);
           margin-right: calc((100% - min(100vw - 2rem, 1600px)) / 2); }
.markdown-body a { color: var(--lc-link, #0066cc); }
.markdown-body a:visited { color: #1756a9; }
.markdown-body code, .markdown-body pre { font-family: ui-monospace, "SFMono-Regular", Menlo, Consolas, "Liberation Mono", monospace; }
.markdown-body code { background: #eef; padding: 0.1em 0.35em; border-radius: 3px; font-size: 0.9em; }
.markdown-body pre code { background: transparent; padding: 0; }
.markdown-body pre:not([class*="lc-"]) { background: var(--lc-surface, #f8f8f8); padding: 0.8em 1em; border-radius: 6px; overflow-x: auto; }
.markdown-body blockquote { border-left: 4px solid var(--lc-border, #ddd); padding: 0 1em; color: var(--lc-ink-soft, #555); margin: 1em 0; }
.markdown-body table { border-collapse: collapse; }
.markdown-body table th, .markdown-body table td { border: 1px solid var(--lc-border, #e0e0e0); padding: 0.4em 0.7em; }
.markdown-body table th { background: var(--lc-surface-2, #f3f4f6); }
/* on a phone the page never scrolls sideways (Michel, 2026-12-25: "go phone fix"): a long word of
   code or an address breaks, in the text and in a table's cell; a picture fits */
@media (max-width: 640px) {
  .markdown-body :not(pre) > code, .markdown-body td a, .markdown-body th a { overflow-wrap: anywhere; }
  .markdown-body table th, .markdown-body table td { padding: 0.35em 0.45em; }
  .markdown-body table :not(pre) > code { font-size: 0.8em; padding: 0.1em 0.2em; }
  .markdown-body table:not([class]) td:has(> code) { min-width: 5.4em; box-sizing: border-box; }   /* a short word stays whole */
  .markdown-body table:not([class]):has(th:nth-child(4)) { font-size: 0.82em; }   /* four columns: smaller letters */
  .markdown-body table:not([class]):has(th:nth-child(4)) :not(pre) > code { font-size: 0.88em; }
  .markdown-body table:not([class]):has(th:nth-child(4)) :is(td, th) { padding: 0.35em 0.3em; }
  .markdown-body table:not([class]):has(th:nth-child(4)) td:has(> code) { min-width: 6em; }
  .markdown-body p > img { max-width: 100%; }
}
.markdown-body > h1:first-of-type {
  font-size: 1.9em;
  margin: 0.2em 0 0.8em;
  color: var(--lc-ink, #222);
  border-bottom: 2px solid var(--lc-accent, #0066cc);
  padding-bottom: 0.25em;
}
.lc-embed-mode #lc-topbar { display: none !important; }
.lc-embed-mode body { padding-top: 0 !important; }
.lc-embed-mode .markdown-body > h1:first-of-type { display: none !important; }
.lc-hosted #lc-topbar { display: none !important; }
.lc-hosted body { padding-top: 0 !important; }
/* ── focus mode: the bar STAYS (a learner needs to know where they are) but
   nothing in it can be pressed — read-only context, not a way out. The bench
   bar and its 🏠 live inside #lc-topbar, so one rule covers both. */
.lc-focus-mode #lc-topbar { pointer-events: none; opacity: 0.85; }
.lc-focus-mode #lc-topbar a { cursor: default; }
/* …except the sign-in door. A private course page tells the learner to connect
   a key via "Get started" — and focus mode had disabled the one control that
   does it, so the instruction was impossible to follow. Signing in is not a way
   OUT of the module, so it stays live. */
.lc-focus-mode #lc-topbar #lc-start-pill,
.lc-focus-mode #lc-topbar #lc-start-pill * { pointer-events: auto; opacity: 1; }
.lc-focus-mode #lc-topbar #lc-start-pill a { cursor: pointer; }
/* .related is nothing BUT a way out — it has no job left here */
.lc-focus-mode .lc-related { display: none !important; }
/* a neutralised link still reads as text, so the page doesn't look broken —
   it just isn't a door any more */
.lc-focus-mode a.lc-inert { color: inherit; text-decoration: none; cursor: default; }
/* explicit editable=0 hides the FAB; editable=1 no longer SHOWS it. The
   pencil was retired in favour of the pill + ⌥E, but this rule still
   resurrected it wherever a frame said editable=1 — which every course door
   bakes — so the LMS view wore a pencil nobody had asked for (Michel,
   2026-08-30, Canvas 410). A retired control has no un-retiring switch. */
html.lc-not-editable .lc-edit-fab { display: none !important; }
/* fork awareness — shown only when the site is served from a fork's Pages URL */
#lc-fork-hint {
  display: inline-flex; align-items: center; gap: 4px; margin-left: 10px;
  padding: 2px 10px; border-radius: 999px; font-size: 0.78em; font-weight: 600;
  color: #8a5a00; background: #fff5d6; border: 1px solid #f0d38a;
  text-decoration: none; white-space: nowrap;
}
#lc-fork-hint:hover { background: #ffeab0; }
/* ── bench mode: the learner's safe playground gets its own sky ──
   engaged by the runner when it renders a bench (gh: source, not the vault):
   dark bar, the brand becomes the bench itself, links from the bench's own
   menu.md when it has one */
#lc-topbar.lc-bench-mode { background: rgba(241,243,246,0.97); border-bottom-color: #dfe3e9; flex-wrap: nowrap; align-items: center; }
#lc-topbar.lc-bench-mode .lc-brand { color: #1f2937; margin-right: 0; margin-left: 0.4em; white-space: nowrap; }
#lc-topbar .lc-bench-home { text-decoration: none; font-size: 1.1em; line-height: 1; }
#lc-topbar .lc-bench-file { font-family: monospace; font-size: 0.82em; color: #4b5563; margin-left: 0.5em; white-space: nowrap; }
#lc-topbar .lc-bench-refresh { margin-left: 0.7em; margin-right: auto; align-self: center; font-size: 0.78em;
  padding: 2px 9px; border-radius: 999px; border: 1px solid #c9d2de; background: #fff; color: #37506e; cursor: pointer; white-space: nowrap; }
#lc-topbar .lc-bench-refresh:hover:not(:disabled) { background: #eef2f7; }
#lc-topbar .lc-bench-refresh:disabled { opacity: 0.6; cursor: default; }
#lc-topbar .lc-bench-act-lbl { margin-left: 0.28em; }
/* bench mode fills more of the left side — the menu goes icon-only well
   before it would wrap into a second (ugly) line; tooltips carry the labels */
@media (max-width: 1100px) {
  #lc-topbar.lc-bench-mode .lc-link-label { display: none; }
  #lc-topbar.lc-bench-mode .lc-link-icon { margin-right: 0; font-size: 1.15em; }
  #lc-topbar.lc-bench-mode .lc-links { gap: 0.6rem; flex-wrap: nowrap; }
  #lc-topbar.lc-bench-mode .lc-links a { margin-right: 0.5rem; }
}
/* on a phone the 📤/🔄 label collapses too — icon-only keeps the action but
   frees the row so the menu icons stay on ONE line (no 2×2 wrap) */
@media (max-width: 640px) {
  #lc-topbar .lc-bench-act-lbl { display: none; }
  #lc-topbar.lc-bench-mode .lc-links { flex-wrap: nowrap; }
}
@media (max-width: 480px) { #lc-topbar.lc-bench-mode .lc-bench-file { display: none; } }

/* ── crumb mode: one read-only line, and the learner's own face ──────────
   Everything that navigates away is gone — no menu, no start pill, no home
   link on the brand. What stays is the trail (course › module · page) and
   the account chip, because "am I signed in as me?" is the one question a
   framed learner still needs answered. */
/* ── two doors, one page ────────────────────────────────────────────────
   A visitor and an enrolled student read the same welcome and need
   different last paragraphs: one is invited to write in, the other is
   already on a roster and has an invitation coming (Michel, 2026-08-19).
   The frame already knows which is which — a Canvas embed carries
   ?crumb=, a visitor's tab does not — so the page says both and the
   frame picks. Content stays markdown + IAL. */
.in_class { display: none; }
.lc-crumb-mode .in_class { display: block; }
.lc-crumb-mode .on_your_own { display: none; }
.lc-crumb-mode #lc-topbar .lc-links { display: none !important; }
/* THE SIGN-IN DOOR STAYS (the lesson focus mode already learned): a private
   course tells the learner to connect a key, and hiding the one control that
   does it makes the instruction impossible to follow. It shows only when
   there is no key — the pill hides itself the moment one is connected. */
.lc-crumb-mode #lc-topbar .lc-brand { cursor: default; }
/* READ-ONLY MEANS THE FACE TOO (Michel, 2026-08-13: *"the avatar drop down
   opens a lot of options, and I prefer not! We said R/O"*). The chip answers
   "am I signed in as me?" and nothing else — every row behind it (HQ,
   publish, disconnect, record) is a door out of the module. */
.lc-crumb-mode #lc-user-drop { display: none !important; }
.lc-crumb-mode #lc-user-btn { cursor: default; }
/* TWO GROUPS, TWO EDGES (Michel, 2026-08-13): the trail is left — where am
   I — and what is LEFT of my allowances is right, next to my face. The
   brand's auto margin would push the trail away from its own course name,
   so in crumb mode the gap moves to the end of the trail instead.
   Bench pages wear the same bar (his *"this is still for the bench"*), so
   the bench's own file chip steps aside for the trail. */
.lc-crumb-mode #lc-topbar .lc-brand { margin-right: 0.5em; }
.lc-crumb-mode #lc-crumb { margin-right: auto; }
.lc-crumb-mode #lc-topbar .lc-bench-file,
.lc-crumb-mode #lc-topbar .lc-bench-home { display: none !important; }
#lc-crumb { display: flex; align-items: center; gap: 0.45em; min-width: 0;
            color: #4b5563; font-size: 0.92em; white-space: nowrap;
            overflow: hidden; text-overflow: ellipsis; }
#lc-crumb .lc-crumb-sep { color: #9ca3af; }
#lc-crumb a.lc-crumb-mod { color: inherit; text-decoration: none; }
#lc-crumb a.lc-crumb-mod:hover { color: #0066cc; text-decoration: underline; }
/* NO CANYON UNDER THE BAR (Michel, 2026-08-13: *"00 welcome is way too low"*).
   A framed page opens directly under the trail: the site's own breathing room
   is for a page that starts with a menu, not for one already inside an LMS. */
.lc-crumb-mode body { padding-top: 50px; }
.lc-crumb-mode main, .lc-crumb-mode .lc-runner { margin-top: 0 !important; padding-top: 0 !important; }
.lc-crumb-mode .lc-run > :first-child,
.lc-crumb-mode main > :first-child,
.lc-crumb-mode .markdown-body > h1:first-child { margin-top: 0 !important; }
#lc-crumb .lc-crumb-page { color: #111827; font-weight: 600;
                           overflow: hidden; text-overflow: ellipsis; }
/* the meters, in the order they matter to a learner: what I earned, what my
   AI key spent today, what my GitHub key has left this hour */
#lc-crumb-meta { display: none; align-items: center; gap: 0.4em; flex: none;
                 font-size: 0.82em; white-space: nowrap; }
.lc-crumb-mode #lc-crumb-meta { display: flex; }
#lc-crumb-meta .lc-meter { border-radius: 99px; padding: 0.1em 0.6em;
                           background: #f3f4f6; color: #4b5563; }
#lc-crumb-meta .lc-crumb-score { background: #fef3c7; color: #92400e; }
#lc-crumb-meta .lc-meter-low { background: #fee2e2; color: #b91c1c; }
/* ABOUT: who made this, what runs it, what it costs — a bubble, not a menu
   (Michel, 2026-08-13: *"an about little bubble … non clickable for now"*) */
#lc-crumb-meta .lc-meter-about { cursor: default; }
@media (max-width: 700px) { #lc-crumb-meta .lc-meter-gh { display: none; } }
</style>
<script>
/* ── The crumb: where you are, and nothing you can click ─────────────────
   Filled by whoever knows: the runner names the module and the page as it
   renders them. Called more than once (the page title is known immediately,
   the module's title after one fetch), so it repaints from whatever it has.
   Silent unless ?crumb= named a course. */
(function () {
  var course = "", mod = "", page = "", modHref = "";
  function paint() {
    var el = document.getElementById("lc-crumb");
    if (!el || !course) return;
    var brand = document.querySelector("#lc-topbar .lc-brand");
    if (brand) {
      brand.textContent = "📦 " + course;
      brand.removeAttribute("href");           /* read-only: it leads nowhere */
    }
    var bits = [];
    /* THE MODULE NAME IS A DOOR (Michel, 2026-08-13: *"the module name should
       be clickable to offer access to module's index page"*). Read-only was
       never about being stuck — it is about not leaving the course. Going UP
       to the module you are already inside stays inside, so it is the one
       link the crumb keeps. The page you are on is not a link to itself. */
    if (mod) bits.push(modHref
      ? "<a class='lc-crumb-mod' href='" + esc(modHref) + "'>" + esc(mod) + "</a>"
      : "<span class='lc-crumb-mod'>" + esc(mod) + "</span>");
    if (page) bits.push("<span class='lc-crumb-page'>" + esc(page) + "</span>");
    el.innerHTML = bits.join("<span class='lc-crumb-sep'>·</span>");
    el.hidden = !bits.length;
  }
  function esc(t) { var d = document.createElement("div"); d.textContent = t == null ? "" : String(t); return d.innerHTML; }
  /* WHAT THE AI HAS COST TODAY, where the learner already looks (Michel,
     2026-08-13: "stay vigilant about token consumption"). It hangs off the
     account chip's tooltip — no new furniture — and it counts what THIS
     browser spent, because nobody can read what a free key has left.

     ON WINDOW, NOT IN THIS CLOSURE (2026-08-13). The user pill is a DIFFERENT
     IIFE further down this file; a bare `tokenLine()` there was a
     ReferenceError, and on every page after sign-in it fired synchronously —
     killing the rest of the pill's setup, dropdown wiring included. The
     tooltip is shared furniture, so it lives where both can see it. */
  function tokenLine() {
    return (window.lcTokens && window.lcTokens.line) ? window.lcTokens.line() : '';
  }
  window.lcTokenLine = tokenLine;
  document.addEventListener('lc-tokens', function () {
    var btn = document.getElementById('lc-user-btn');
    if (!btn) return;
    var who = (btn.title || '').split('\n')[0];
    btn.title = (who ? who + '\n' : '') + tokenLine();
  });

  window.lcSetCrumb = function (moduleTitle, pageTitle, moduleHref) {
    course = (window.lcFrame && window.lcFrame.crumb) || "";
    if (!course) return;
    if (moduleTitle) mod = moduleTitle;
    if (pageTitle !== undefined) page = pageTitle || "";
    if (moduleHref !== undefined) modHref = moduleHref || "";
    paint();
  };
  /* ── The meters, right-justified beside the face ──────────────────────
     Michel, 2026-08-13: *"justify left module and page names, then justify
     right the global score and AI/GH PAT credits left"*. Three numbers, and
     each is one the learner can act on: what they earned, what their AI key
     spent today, and how many GitHub calls their key has left this hour.
     No dropdown holds them any more (the chip is read-only in a frame), so
     they have to be readable without a click — the tooltips carry the words. */
  function meter(cls, text, title, low) {
    var meta = document.getElementById("lc-crumb-meta");
    if (!meta || !window.lcFrame || !window.lcFrame.crumb) return;
    var chip = meta.querySelector("." + cls);
    if (!text) { if (chip) chip.remove(); return; }
    if (!chip) { chip = document.createElement("span"); chip.className = "lc-meter " + cls; meta.appendChild(chip); }
    chip.textContent = text;
    chip.title = title || "";
    chip.classList.toggle("lc-meter-low", !!low);
  }
  /* the learner's own score — the one number that travels with them
     (score.md publishes it as the 🏆 FAB's label) */
  window.lcCrumbScore = function (text) {
    if (!text) return;
    meter("lc-crumb-score", "🏆 " + text, "Your score across this course");
  };
  /* today's AI spend, from the same ledger the ask panel shows */
  function paintTokens() {
    var t = window.lcTokens && window.lcTokens.today ? window.lcTokens.today() : null;
    if (!t || !t.asks) return meter("lc-meter-ai", "", "");
    var k = t.tokens >= 1000 ? (Math.round(t.tokens / 100) / 10) + "k" : String(t.tokens);
    meter("lc-meter-ai", "📊 " + k, window.lcTokens.line());
  }
  document.addEventListener("lc-tokens", paintTokens);
  /* what the GitHub key has left this hour — written by the account chip's
     own rate tracking, read here so a framed learner sees it with no menu */
  function paintRate() {
    var rem = parseInt(localStorage.getItem("lc_rate_remaining") || "-1", 10);
    if (!(rem >= 0)) return;
    var lim = parseInt(localStorage.getItem("lc_rate_limit") || "5000", 10) || 5000;
    var low = rem / lim < 0.2;
    meter("lc-meter-gh", (low ? "🪫 " : "🔋 ") + rem,
          rem + " of " + lim + " GitHub calls left this hour", low);
  }
  document.addEventListener("lc-rate", paintRate);
  /* ── ℹ️ About: the credits, in one bubble ─────────────────────────────
     Who the content belongs to, what platform runs it, whose key answers
     the questions. Nothing to click yet (Michel, 2026-08-13) — the whole
     card is the tooltip, which is also what a screen reader reads out. */
  function paintAbout() {
    var lines = [];
    if (course) lines.push("📦 " + course);
    var root = document.getElementById("lc-run");
    var repo = root && root.getAttribute("data-lc-src-repo");
    if (repo) lines.push("📚 content: " + repo);
    /* WHICH ENGINE IS THIS? (Michel, 2026-10-16: three fixes "still" missing
       on his screen — a cached or another host's engine). The build's commit
       and time, and the host that served it, one hover away. */
    var rev = {{ site.github.build_revision | default: "" | slice: 0, 7 | jsonify }};
    lines.push("⚙️ platform: Lightcodepedia · engine " + (rev || "local") + " · built {{ site.time | date: '%Y-%m-%d %H:%M' }} UTC · " + location.host);
    var eng = null;
    try { eng = window.lcBotAsk && window.lcBotAsk.engine && window.lcBotAsk.engine(); } catch (e) {}
    if (eng && eng.host) lines.push("🤖 AI: " + eng.host + " — your own key");
    if (window.lcTokens && window.lcTokens.line) lines.push("📊 " + window.lcTokens.line());
    meter("lc-meter-about", "ℹ️", lines.join("\n"));
  }
  document.addEventListener("lc-tokens", paintAbout);
  document.addEventListener("DOMContentLoaded", function () {
    if (!window.lcFrame || !window.lcFrame.crumb) return;
    window.lcSetCrumb("", document.title || "");
    paintTokens();                 /* every meter has a value before any event */
    paintRate();
    setTimeout(paintAbout, 800);   /* after the runner has named its source */
  });
})();
</script>
{% comment %} The brand names the node you're on — dynamic, never static text.
   Rule: the repo's name, capitalized — no shortcuts. The emoji marks the
   node kind: 🧪 for the lab (HQ), 💡 everywhere else (pedia + forks). {% endcomment %}
{% assign _repo = site.github.repository_name | default: "lightcodepedia" %}
{% assign _brand = _repo | capitalize %}
{% if _repo == "lightcodelab" %}{% assign _brandmoji = "🧪" %}{% else %}{% assign _brandmoji = "💡" %}{% endif %}
<div id="lc-topbar">
  <a class="lc-brand" href="/">{{ _brandmoji }} {{ _brand }}</a>
  <span id="lc-crumb" hidden></span>
  <span id="lc-crumb-meta"></span>
  {% comment %} A folder's menu.md becomes the menu for that whole branch, but it
     must opt in with `menu: true` in its front matter — so pages that merely
     happen to be named menu.md (e.g. the .menu component's own doc page) are not
     picked up. Otherwise the site-root menu.md is used. {% endcomment %}
  {% assign _seg = page.path | split: "/" | first %}
  {% assign _fmpath = _seg | append: "/menu.md" %}
  {% assign _fm = site.pages | where: "path", _fmpath | first %}
  {% if _fm.menu %}{% assign _menu = _fm %}{% else %}{% assign _menu = site.pages | where: "path", "menu.md" | first %}{% endif %}
  <div class="lc-links">
    {{ _menu.content | markdownify }}
  </div>
  <div id="lc-start-pill">
    <button id="lc-start-btn">🔑 Get started ▾</button>
    <div id="lc-start-drop">
      <a class="lc-sd-row" href="/start"><span>🚀</span><span>Start here</span></a>
      <div class="lc-sd-row" id="lc-sd-record"><span>🎬</span><span>Record</span></div>
      <a class="lc-sd-row lc-sd-legal" href="/open_core"><span>⚖️</span><span>License</span></a>
    </div>
  </div>
  <div id="lc-user-pill" style="display:none">
    <button id="lc-user-btn" aria-label="User menu" title="">
      <img id="lc-user-avatar" src="" alt="">
      <span id="lc-user-sync-dot" hidden title="Your bench has updates to sync">🔄</span>
    </button>
    <div id="lc-user-drop">
      <div class="lc-ud-head">
        <img id="lc-ud-avatar" src="" alt="">
        <div>
          <div class="lc-ud-name" id="lc-ud-name"></div>
          <div class="lc-ud-login" id="lc-ud-login"></div>
        </div>
      </div>
      <a class="lc-ud-row" href="/"><span>{{ _brandmoji }}</span><span>{{ _brand }}</span></a>
      <a class="lc-ud-row" id="lc-ud-repo-link" href="#" target="_blank">
        <span>📁</span><span class="lc-ud-repo" id="lc-ud-repo-label"></span>
      </a>
      <a class="lc-ud-row lc-ud-karma-row" id="lc-ud-karma-row" href="/nodes" style="display:none;flex-direction:column;align-items:flex-start;gap:2px">
        <div style="display:flex;justify-content:space-between;width:100%;align-items:center">
          <span>🌟 <span id="lc-ud-karma-pts">…</span> karma pts</span>
          <span style="font-size:0.75em;color:#bbb">network →</span>
        </div>
        <div id="lc-ud-karma-detail" style="font-size:0.75em;color:#9a5f00"></div>
      </a>
      <div class="lc-ud-row" id="lc-ud-key" style="display:none;flex-direction:column;align-items:flex-start;gap:2px;font-size:0.85em"></div>
      <a class="lc-ud-row" href="/courses/join"><span>🎓</span><span>My course</span></a>
      <a class="lc-ud-row" href="/start"><span>🚀</span><span>Onboarding</span></a>
      <div class="lc-ud-row" id="lc-ud-qr"><span>📷</span><span>QR code of this page</span></div>
      <div class="lc-ud-row" id="lc-ud-sync" style="display:none"><span>🔄</span><span id="lc-ud-sync-label">Sync your bench</span></div>
      {% if site.github.repository_name == "lightcodelab" %}
      {% comment %} HQ only: educator doors live HERE, behind the avatar —
         connected people only, zero menu pollution for learners. The rows
         are compiled out of pedia and fork builds entirely. {% endcomment %}
      <a class="lc-ud-row" href="/lab/"><span>🎓</span><span>HQ — classroom &amp; material</span></a>
      <div class="lc-ud-row" id="lc-ud-publish"><span>🚀</span><span id="lc-ud-publish-label">Publish to pedia</span></div>
      <div class="lc-ud-row" id="lc-ud-share" style="display:none"><span>🔗</span><span>Share unlisted</span></div>
      {% endif %}
      <a class="lc-ud-row" id="lc-ud-pages-link" href="#" target="_blank"><span>🌐</span><span id="lc-ud-pages-label">Your site</span></a>
      <div id="lc-ud-rate" style="display:none;padding:6px 16px;font-size:0.75em;border-bottom:1px solid #f0f0f0"></div>
      <div class="lc-ud-row" id="lc-ud-record"><span>🎬</span><span>Record screen</span></div>
      <div class="lc-ud-row" id="lc-ud-yt-upload"><span>📹</span><span>Upload to YouTube</span></div>
      <div class="lc-ud-row danger" id="lc-ud-disconnect"><span>🔓</span><span>Disconnect</span></div>
      <a class="lc-ud-row lc-ud-legal" href="/open_core"><span>⚖️</span><span>License</span></a>
    </div>
  </div>
</div>
<script>
/* ── Fork-aware base URL & internal links ───────────────────────────────────
   The canonical site is a custom domain (baseurl ""). A fork is served at
   <owner>.github.io/<repo>/ (baseurl "/<repo>"), so author-written root-relative
   links like "/pages/x" must gain the "/<repo>" segment or they 404 on the
   owner's root. LC_BASE is derived from the LIVE url (robust to a stray CNAME a
   fork inherits) and is "" on the canonical domain — so everything below is a
   pure no-op on the origin; only forks pay any cost or change behaviour. */
(function () {
  var LC_REPO_NAME   = {{ site.github.repository_name | default: "" | jsonify }};
  var LC_CANON_HOST  = {{ site.lc_canonical_host | default: "" | jsonify }};
  var LC_CANON_OWNER = {{ site.lc_canonical_owner | default: "" | jsonify }};

  // base = "/<repo>" only when the current path is actually served under it
  var p = location.pathname, LC_BASE = "";
  if (LC_REPO_NAME && (p === "/" + LC_REPO_NAME || p.indexOf("/" + LC_REPO_NAME + "/") === 0))
    LC_BASE = "/" + LC_REPO_NAME;
  window.lcBaseUrl = LC_BASE;

  /* The page's path AS THE SITE SEES IT — location.pathname minus the project
     base. Anything deriving a source file or a storage key from the raw
     pathname breaks on the lab and on forks, where the site lives under
     /<repo>/: the avatar asked GitHub for docs/lightcodelab/tutorial101.md
     (404, "could not keep"), and its voice manifest looked up the slug
     "lightcodelab-tutorial101", which matches nothing — so the studio audio
     was silently never found and the tour played mute. */
  window.lcPagePath = function () {
    var p = location.pathname;
    if (LC_BASE && p.indexOf(LC_BASE) === 0) p = p.slice(LC_BASE.length) || "/";
    return p || "/";
  };

  // prepend the base to an internal, root-relative path — external links,
  // protocol-relative ("//host"), anchors and already-based paths pass through
  window.lcResolveUrl = function (href) {
    if (!href || typeof href !== "string") return href;
    if (href.charAt(0) !== "/" || href.charAt(1) === "/") return href;
    if (LC_BASE && (href === LC_BASE || href.indexOf(LC_BASE + "/") === 0)) return href;
    return LC_BASE + href;
  };

  function fixAnchor(a) {
    var h = a.getAttribute("href");
    if (!h || h.charAt(0) !== "/" || h.charAt(1) === "/") return;
    if (h === LC_BASE || h.indexOf(LC_BASE + "/") === 0) return;
    a.setAttribute("href", LC_BASE + h);
  }
  window.lcFixLinks = function (root) {
    if (!LC_BASE) return;
    (root || document).querySelectorAll('a[href^="/"]').forEach(fixAnchor);
  };

  if (LC_BASE) {
    var boot = function () {
      window.lcFixLinks(document);
      // widgets (sections, related, sitemap, blocks…) inject links later — fix
      // those too, so navigation stays on the fork everywhere.
      try {
        new MutationObserver(function (muts) {
          for (var i = 0; i < muts.length; i++) {
            var added = muts[i].addedNodes;
            for (var j = 0; j < added.length; j++) {
              var el = added[j];
              if (el.nodeType !== 1) continue;
              if (el.tagName === "A") fixAnchor(el);
              else if (el.querySelectorAll) el.querySelectorAll('a[href^="/"]').forEach(fixAnchor);
            }
          }
        }).observe(document.body, { childList: true, subtree: true });
      } catch (e) {}
    };
    if (document.readyState !== "loading") boot();
    else document.addEventListener("DOMContentLoaded", boot);
  }

  // ── "you're on a fork" hint ───────────────────────────────────────────────
  var hostOwner = /\.github\.io$/i.test(location.hostname)
    ? location.hostname.replace(/\.github\.io$/i, "") : "";
  var onCanonical = LC_CANON_HOST && location.hostname === LC_CANON_HOST;
  var isFork = !onCanonical && hostOwner &&
    (!LC_CANON_OWNER || hostOwner.toLowerCase() !== LC_CANON_OWNER.toLowerCase());
  if (isFork) {
    var addHint = function () {
      var bar = document.getElementById("lc-topbar");
      if (!bar || document.getElementById("lc-fork-hint")) return;
      var chip = document.createElement("a");
      chip.id = "lc-fork-hint";
      chip.href = "https://github.com/" + hostOwner + "/" + (LC_REPO_NAME || "");
      chip.target = "_blank"; chip.rel = "noopener";
      chip.title = "You're viewing " + hostOwner + "'s fork of Lightcodepedia — "
                 + "links stay on this fork, not the original site.";
      var glyph = document.createElement("span"); glyph.textContent = "⑂";
      var lbl = document.createElement("span"); lbl.className = "lc-fork-label";
      lbl.textContent = " " + hostOwner + "’s fork";
      chip.appendChild(glyph); chip.appendChild(lbl);
      var brand = bar.querySelector(".lc-brand");
      if (brand && brand.nextSibling) bar.insertBefore(chip, brand.nextSibling);
      else bar.appendChild(chip);
    };
    if (document.readyState !== "loading") addHint();
    else document.addEventListener("DOMContentLoaded", addHint);
  }
})();
</script>
{% include code_chrome.md %}
<script>
(function(){
  /* the site's own repo — a runner render OF THIS repo is the author editing
     their own source (→ 📤 Publish), not a learner bench (→ 🔄 Refresh). */
  var LC_SITE_REPO = {{ site.github.repository_nwo | default: "" | jsonify }};
  function splitIcons(scope) {
    (scope || document).querySelectorAll('#lc-topbar .lc-links a').forEach(function(a){
      var t = a.textContent.trim();
      var i = t.indexOf(' ');
      if (i > 0) {
        a.innerHTML = '<span class="lc-link-icon">' + t.substring(0, i) + '</span><span class="lc-link-label">' + t.substring(i + 1) + '</span>';
        a.title = t.substring(i + 1);   // icon-only widths keep the label as a tooltip
      }
    });
  }
  splitIcons();

  /* ── Bench mode ──────────────────────────────────────────────────────────
     Called by the runner when it renders a bench (gh: source outside the
     vault). The bar goes dark, the brand becomes 🔬 <bench>/ pointing home
     (the bench README), and if the bench ships a menu.md its links replace
     the site menu — relative hrefs resolve INTO the bench via the runner,
     so learners stay in their playground. Same folder-menu convention as
     Jekyll (a menu.md governs its branch), applied at runtime. */
  /* Refresh a bench: merge-upstream syncs a fork with its parent hub. New
     hub files arrive, the learner's own files stay; only a file edited on
     BOTH sides conflicts (409) — hence weekly modules are new files. */
  window.lcBenchRefresh = function (repo, btn) {
    var pat = ""; try { pat = localStorage.getItem("lc_ed_pat") || ""; } catch (e) {}
    if (!pat) { alert("Connect your course key first (Get started, top right)."); return; }
    var was = btn ? btn.textContent : ""; if (btn) { btn.disabled = true; btn.textContent = "🔄 Refreshing…"; }
    var H = { Authorization: "Bearer " + pat, Accept: "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28" };
    fetch("https://api.github.com/repos/" + repo, { headers: H, cache: "no-store" })
      .then(function (r) { return r.json(); })
      .then(function (d) {
        return fetch("https://api.github.com/repos/" + repo + "/merge-upstream",
          { method: "POST", headers: H, body: JSON.stringify({ branch: d.default_branch || "main" }) });
      })
      .then(function (r) {
        if (r.ok) { if (btn) btn.textContent = "✅ Up to date"; setTimeout(function () { location.reload(); }, 700); return; }
        if (btn) { btn.disabled = false; btn.textContent = was; }
        if (r.status === 409) alert("⚠️ A file you changed also changed in the course — ask your teacher (a sync conflict). Your work is safe.");
        else r.json().then(function (x) { alert("Couldn't refresh: " + (x.message || ("HTTP " + r.status))); });
      })
      .catch(function () { if (btn) { btn.disabled = false; btn.textContent = was; } alert("Couldn't reach GitHub — try again."); });
  };

  window.lcBenchMode = function (repo, path) {
    var bar = document.getElementById("lc-topbar");
    if (!bar) return;
    var first = bar.dataset.benchMode !== repo;
    bar.dataset.benchMode = repo;
    bar.classList.add("lc-bench-mode");
    var runHome = (window.lcHref ? window.lcHref("/run.html") : "/run.html") + "#src=gh:" + repo + "/";
    var brand = bar.querySelector(".lc-brand");
    var home = bar.querySelector(".lc-bench-home");
    var file = bar.querySelector(".lc-bench-file");
    var runIndex = runHome + "index.md";         // the session root (index.md + .folder)
    if (!home && brand) {                        // 🏠 top-left, always → the root
      home = document.createElement("a"); home.className = "lc-bench-home"; home.textContent = "🏠";
      home.title = "Home — the session root";
      brand.parentNode.insertBefore(home, brand);   // BEFORE the brand → leftmost
      file = document.createElement("span"); file.className = "lc-bench-file";
      brand.parentNode.insertBefore(file, brand.nextSibling);
      /* one slot, decided per render: 📤 Publish when it's the author editing
         their own source (→ the Dashboard's 🚦 Fleet), 🔄 Refresh when it's a
         learner bench (merge-upstream — new hub files arrive, own work stays).
         Editing the file itself is the bottom-left page editor, not a bar button. */
      var act = document.createElement("button");
      act.className = "lc-bench-refresh"; act.type = "button";
      file.parentNode.insertBefore(act, file.nextSibling);
    }
    if (home) home.href = runIndex;
    /* the button persists across renders (built once) but the repo/path change,
       so read them from the bar each time — the click handler keys off these. */
    bar.dataset.lcCurRepo = repo; bar.dataset.lcCurPath = path || "";
    var actBtn = bar.querySelector(".lc-bench-refresh");
    if (actBtn) {
      /* icon + label in spans so the label can collapse on a narrow phone
         (the icon alone keeps the action reachable without wrapping the menu) */
      if (LC_SITE_REPO && repo === LC_SITE_REPO) {
        actBtn.innerHTML = "<span class='lc-bench-act-ico'>📤</span><span class='lc-bench-act-lbl'>Publish</span>";
        actBtn.title = "Publish your changes — the Dashboard's 🚦 Fleet";
        actBtn.onclick = function () { location.href = (window.lcHref ? window.lcHref("/nodes") : "/nodes"); };
      } else {
        actBtn.innerHTML = "<span class='lc-bench-act-ico'>🔄</span><span class='lc-bench-act-lbl'>Refresh</span>";
        actBtn.title = "Get the latest course material — keeps your work";
        actBtn.onclick = function () { lcBenchRefresh(bar.dataset.lcCurRepo, actBtn); };
      }
    }
    if (brand && first) {
      /* the brand IS the class: <hub>-<login> → "Build Ai Summer26" (drop the
         learner's own id, dashes→spaces, title case). It shares the home
         destination — one place, no surprise. */
      var name = repo.split("/")[1], login = "";
      try { login = (JSON.parse(localStorage.getItem("lc_gh_user") || "{}") || {}).login || ""; } catch (e) {}
      var session = login && name.slice(-(login.length + 1)) === "-" + login
        ? name.slice(0, -(login.length + 1)) : name;
      var title = session.split(/[-_]/).map(function (w) {
        return w ? w.charAt(0).toUpperCase() + w.slice(1) : w; }).join(" ");
      brand.textContent = "🔬 " + title;
      brand.href = runIndex;
      brand.title = repo;
    }
    if (file) { file.textContent = path || ""; file.title = repo + "/" + (path || ""); }
    if (!first) return;                       /* menu + brand set up once per repo */
    var links = bar.querySelector(".lc-links");
    var pat = ""; try { pat = localStorage.getItem("lc_ed_pat") || ""; } catch (e) {}
    if (!links) return;
    /* the branch menu is _menu.md — underscore so .folder never lists it as
       a card. Old benches may still ship menu.md: fall back, don't break. */
    var _menuHdrs = pat ? { Authorization: "Bearer " + pat, Accept: "application/vnd.github.v3.raw" }
                        : { Accept: "application/vnd.github.v3.raw" };
    fetch("https://api.github.com/repos/" + repo + "/contents/_menu.md",
          { headers: _menuHdrs, cache: "no-store" })
      .then(function (r) {
        if (r.ok) return r.text();
        return fetch("https://api.github.com/repos/" + repo + "/contents/menu.md",
                     { headers: _menuHdrs, cache: "no-store" })
          .then(function (r2) { if (!r2.ok) throw 0; return r2.text(); });
      })
      .then(function (md) {
        if (md.indexOf("---") === 0) {          /* strip front matter */
          var e = md.indexOf("\n---", 3);
          if (e >= 0) { var nl = md.indexOf("\n", e + 1); md = nl >= 0 ? md.slice(nl + 1) : ""; }
        }
        if (!window.lcLoadMarked) return;
        window.lcLoadMarked(function () {
          links.innerHTML = marked.parse(md.trim());
          links.querySelectorAll("a").forEach(function (a) {
            var href = a.getAttribute("href") || "";
            if (href && !/^(https?:)?\/\//.test(href) && href.charAt(0) !== "/" && href.charAt(0) !== "#")
              a.href = runHome + href;          /* bench-relative → runner */
            else if (href.charAt(0) === "/" && window.lcHref)
              a.href = window.lcHref(href);     /* site-absolute → healed */
          });
          splitIcons();
        });
      })
      .catch(function () {});                    /* no menu.md → keep site links */
  };

  // ── User pill ──────────────────────────────────────────────────────────────
  // Named + exposed so onboarding can wake it the moment a key is accepted —
  // without this the avatar only appeared on the NEXT page load ("had to
  // onboard twice"). Signed-out runs attach no listeners, so one re-run
  // after connect initializes everything exactly once.
  /* ── THE COURSE KEY'S LIFE, from the two facts a page can know ─────────
     GitHub does not let a page read a token's expiry (the header is not
     CORS-exposed — checked 2026-09-07), so: the day the wizard saved it,
     and the day it stopped working (any 401). Yellow between day 25 and 35
     (GitHub's 30-day default), yellow again from day 106 (the 4-month rule
     the wizard asks for), red on 401 — with the two ways out. */
  window.lcKey = (function () {
    function get(k) { try { return localStorage.getItem(k) || ""; } catch (e) { return ""; } }
    function set(k, v) { try { if (v) localStorage.setItem(k, v); else localStorage.removeItem(k); } catch (e) {} }
    function fmt(iso) { var d = new Date(iso); return isNaN(d.getTime()) ? "" : d.toLocaleDateString(undefined, { month: "short", day: "numeric" }); }
    function state() {
      if (!get("lc_ed_pat")) return { state: "none" };
      var since = get("lc_key_since"), dead = get("lc_key_dead");
      if (dead) return { state: "dead", since: since, dead: dead };
      var t = Date.parse(since);
      if (isNaN(t)) return { state: "ok", since: "", days: null };
      var n = Math.floor((Date.now() - t) / 86400000);
      return { state: ((n >= 25 && n <= 35) || n >= 106) ? "warn" : "ok", since: since, days: n };
    }
    function line() {
      var s = state();
      if (s.state === "none") return null;
      var setup = window.lcHref ? window.lcHref("/courses/join") : "/courses/join";
      var links = ' <a href="https://github.com/settings/tokens" target="_blank" rel="noopener">check on GitHub ↗</a> · <a href="' + setup + '">renew in Setup ↗</a>';
      if (s.state === "dead")
        return { cls: "dead", html: "🔴 Your key no longer works — expired or revoked. Create a new one (Expiration → Custom → 4 months) and paste it in Setup." + links };
      if (s.state === "warn")
        return { cls: "warn", html: "🟡 Key saved " + s.days + " days ago" +
          (s.days <= 35 ? " — if you kept GitHub's 30-day default, it dies at day 30." : " — a 4-month key dies around day 120.") + links };
      return { cls: "ok", html: s.since ? "🔑 Key saved on " + fmt(s.since) + "." : "🔑 Key connected." };
    }
    return {
      state: state, line: line,
      saved: function () { set("lc_key_since", new Date().toISOString()); set("lc_key_dead", ""); },
      alive: function () { set("lc_key_dead", ""); },
      died:  function () { if (!get("lc_key_dead")) set("lc_key_dead", new Date().toISOString()); }
    };
  })();
  function lcPaintKeyRow() {
    var row = document.getElementById('lc-ud-key'); if (!row) return;
    var l = window.lcKey.line();
    if (!l) { row.style.display = 'none'; return; }
    row.className = 'lc-ud-row lc-key-' + l.cls;
    row.innerHTML = '<span>' + l.html + '</span>';
    row.style.display = 'flex';
  }
  window.lcPaintKeyRow = lcPaintKeyRow;

  function lcInitUserPill() {
    var pat  = localStorage.getItem('lc_ed_pat');
    var repo = localStorage.getItem('lc_ed_repo');
    if (!pat) { document.getElementById('lc-start-pill').style.display = 'block'; return; }
    document.getElementById('lc-start-pill').style.display = 'none';

    function showUser(u) {
      var pill = document.getElementById('lc-user-pill');
      pill.style.display = 'block';
      document.getElementById('lc-user-avatar').src = u.avatar_url;
      document.getElementById('lc-user-btn').title = '@' + u.login +
        (window.lcTokenLine ? '\n' + window.lcTokenLine() : '');
      document.getElementById('lc-ud-avatar').src = u.avatar_url;
      document.getElementById('lc-ud-name').textContent = u.name || u.login;
      document.getElementById('lc-ud-login').textContent = '@' + u.login;
      if (window.lcBayRecordGate) window.lcBayRecordGate(u.login);
      lcPaintKeyRow();

      // karma: show cached value instantly, then verify from GitHub API
      var kRow = document.getElementById('lc-ud-karma-row');
      var kPts = document.getElementById('lc-ud-karma-pts');
      var _kCached = 0;
      if (localStorage.getItem('lc_karma_launch')) _kCached += 15;
      if (localStorage.getItem('lc_karma_bio'))    _kCached += 10;
      var _kForksCached  = parseInt(localStorage.getItem('lc_karma_forks')   || '0', 10);
      var _kStarsCached  = parseInt(localStorage.getItem('lc_karma_stars')   || '0', 10);
      var _kViewsCached  = parseInt(localStorage.getItem('lc_karma_traffic') || '0', 10);
      var _kPagesCached  = parseInt(localStorage.getItem('lc_karma_pages')   || '0', 10);
      var _kQuizCached   = parseInt(localStorage.getItem('lc_karma_quizzes') || '0', 10);
      _kCached += _kForksCached * 50 + _kStarsCached * 10 + _kViewsCached + _kPagesCached * 10 + _kQuizCached * 5;
      if (kPts) kPts.textContent = _kCached || '…';
      if (kRow && _kCached > 0) {
        kRow.style.display = 'flex';
        var _cachedParts = [];
        if (_kForksCached > 0) _cachedParts.push('🍴 ' + _kForksCached + ' forks');
        if (_kStarsCached > 0) _cachedParts.push('⭐ ' + _kStarsCached + ' stars');
        if (_kViewsCached > 0) _cachedParts.push('👥 ' + _kViewsCached + ' visitors');
        if (_kPagesCached > 0) _cachedParts.push('📄 ' + _kPagesCached + ' pages');
        if (_kQuizCached  > 0) _cachedParts.push('🧩 ' + _kQuizCached  + ' quizzes');
        if (localStorage.getItem('lc_karma_bio'))    _cachedParts.push('📝 bio');
        if (localStorage.getItem('lc_karma_launch')) _cachedParts.push('🚀 site');
        var _detCached = document.getElementById('lc-ud-karma-detail');
        if (_detCached) _detCached.textContent = _cachedParts.join('  ·  ');
      }

      // verify karma from GitHub API — skip if verified less than 1 hour ago
      var _ghHdrs = { Authorization: 'Bearer ' + pat, 'X-GitHub-Api-Version': '2022-11-28' };

      // Authoritative, non-consuming rate check — /rate_limit does NOT count
      // against your quota, so it's the reliable source of truth. Runs even when
      // the karma cache is fresh (before the early return below).
      fetch('https://api.github.com/rate_limit', { headers: _ghHdrs })
        .then(function(r){
          /* the one fact about a key's life a page can read: it works, or
             it answers 401 — expired or revoked. Paint the row either way. */
          if (r.status === 401) { window.lcKey.died(); lcPaintKeyRow(); }
          else if (r.ok) { window.lcKey.alive(); lcPaintKeyRow(); }
          return r.ok ? r.json() : null; })
        .then(function(d){
          var core = d && d.resources && d.resources.core;
          if (core) {
            localStorage.setItem('lc_rate_remaining', String(core.remaining));
            localStorage.setItem('lc_rate_limit',     String(core.limit));
            showRateLimit(core.remaining, core.limit);
          }
        })
        .catch(function(){});
      /* karma measures your PUBLIC LightNode (login/lightcodepedia) — never
         the node you happen to be browsing. On the lab this integrates the
         pedia numbers; on a learner's fork it is their fork by the same rule. */
      var _repoBase = 'https://api.github.com/repos/' + u.login + '/lightcodepedia';
      var _karma = 0;
      var _rc = { forks: 0, stars: 0, visitors: 0, pages: 0, quizzes: 0, bio: false, site: false };

      var _karmaTs = parseInt(localStorage.getItem('lc_karma_ts') || '0', 10);
      var _karmaAge = Date.now() - _karmaTs;  // ms since last full API verification
      if (_karmaAge < 3600000) {
        // cached values are fresh — skip the 5 API calls, just re-render
        _rc.site     = !!localStorage.getItem('lc_karma_launch');
        _rc.bio      = !!localStorage.getItem('lc_karma_bio');
        _rc.forks    = _kForksCached; _rc.stars = _kStarsCached;
        _rc.visitors = _kViewsCached; _rc.pages = _kPagesCached; _rc.quizzes = _kQuizCached;
        _karma = _kCached;
        if (kPts) kPts.textContent = _karma;
        // age label so user can see how stale
        var _ageMin = Math.round(_karmaAge / 60000);
        var _detEl2 = document.getElementById('lc-ud-karma-detail');
        if (_detEl2 && _detEl2.textContent) _detEl2.textContent += '  ·  ⏱ ' + _ageMin + 'm ago';
        if (kRow) kRow.style.display = 'flex';
        // still show rate limit from last known value
        showRateLimit(parseInt(localStorage.getItem('lc_rate_remaining') || '-1', 10));
        return;  // ← skip all API calls
      }

      // helper: reads X-RateLimit-* from a Response and persists it
      function trackRate(r) {
        var rem = parseInt(r.headers.get('X-RateLimit-Remaining') || '-1', 10);
        var lim = parseInt(r.headers.get('X-RateLimit-Limit')     || '-1', 10);
        if (rem >= 0) {
          localStorage.setItem('lc_rate_remaining', String(rem));
          if (lim > 0) localStorage.setItem('lc_rate_limit', String(lim));
          showRateLimit(rem, lim);
          /* a framed learner has no dropdown to open, so the crumb's meter
             listens for this and repaints itself */
          document.dispatchEvent(new CustomEvent('lc-rate', { detail: { remaining: rem, limit: lim } }));
        }
        return r;
      }
      function showRateLimit(rem, lim) {
        var el = document.getElementById('lc-ud-rate');
        if (!el || rem < 0) return;
        if (!lim || lim < 0) lim = parseInt(localStorage.getItem('lc_rate_limit') || '5000', 10) || 5000;
        var ratio = rem / lim;
        // battery emoji: full when plenty left, almost-empty when running low
        var batt = ratio < 0.2 ? '🪫' : '🔋';
        el.style.display = 'flex';
        el.textContent = batt + ' ' + rem + ' / ' + lim + ' API calls left this hour';
        el.style.color = ratio < 0.1 ? '#c00' : ratio < 0.25 ? '#9a5f00' : '#6b7280';
      }

      fetch(_repoBase, { headers: _ghHdrs }).then(trackRate)
        .then(function(r) {
          if (!r.ok) { localStorage.removeItem('lc_karma_launch'); return Promise.reject('no-repo'); }
          return r.json();
        })
        .then(function(repoData) {
          _rc.site = true; _karma += 15;
          localStorage.setItem('lc_karma_launch', '1');
          _rc.forks = repoData.forks_count || 0;
          _rc.stars = repoData.stargazers_count || 0;
          if (_rc.forks > 0) { _karma += _rc.forks * 50; localStorage.setItem('lc_karma_forks', String(_rc.forks)); }
          else localStorage.removeItem('lc_karma_forks');
          if (_rc.stars > 0) { _karma += _rc.stars * 10; localStorage.setItem('lc_karma_stars', String(_rc.stars)); }
          else localStorage.removeItem('lc_karma_stars');
          return fetch(_repoBase + '/contents/docs/_profile.md', { headers: _ghHdrs });
        })
        .then(function(r) {
          if (r && r.ok) { _rc.bio = true; _karma += 10; localStorage.setItem('lc_karma_bio', '1'); }
          else localStorage.removeItem('lc_karma_bio');
          return Promise.all([
            fetch(_repoBase + '/traffic/views', { headers: _ghHdrs }).then(function(r){ return r.ok ? r.json() : null; }).catch(function(){ return null; }),
            fetch(_repoBase + '/contents/docs/pages', { headers: _ghHdrs }).then(function(r){ return r.ok ? r.json() : []; }).catch(function(){ return []; })
          ]);
        })
        .then(function(results) {
          var traffic = results[0];
          var pages   = results[1];
          _rc.visitors = (traffic && traffic.uniques) || 0;
          if (_rc.visitors > 0) { _karma += _rc.visitors; localStorage.setItem('lc_karma_traffic', String(_rc.visitors)); }
          else localStorage.removeItem('lc_karma_traffic');
          _rc.pages = Array.isArray(pages) ? pages.filter(function(f){ return f.type === 'file' && /\.md$/i.test(f.name) && !f.name.startsWith('_') && f.name !== 'index.md'; }).length : 0;
          if (_rc.pages > 0) { _karma += _rc.pages * 10; localStorage.setItem('lc_karma_pages', String(_rc.pages)); }
          else localStorage.removeItem('lc_karma_pages');
          _rc.quizzes = parseInt(localStorage.getItem('lc_karma_quizzes') || '0', 10);
          if (_rc.quizzes > 0) { _karma += _rc.quizzes * 5; }
          localStorage.setItem('lc_karma_ts', String(Date.now()));  // mark fresh
          if (kPts) kPts.textContent = _karma;
          var parts = [];
          if (_rc.forks    > 0) parts.push('🍴 ' + _rc.forks + ' forks');
          if (_rc.stars    > 0) parts.push('⭐ ' + _rc.stars + ' stars');
          if (_rc.visitors > 0) parts.push('👥 ' + _rc.visitors + ' visitors');
          if (_rc.pages    > 0) parts.push('📄 ' + _rc.pages + ' pages');
          if (_rc.quizzes  > 0) parts.push('🧩 ' + _rc.quizzes + ' quizzes');
          if (_rc.bio)          parts.push('📝 bio');
          if (_rc.site)         parts.push('🚀 site');
          var detEl = document.getElementById('lc-ud-karma-detail');
          if (detEl) detEl.textContent = parts.join('  ·  ') + '  ·  ⏱ just now';
          if (kRow) kRow.style.display = 'flex';
        })
        .catch(function(e) {
          if (e === 'no-repo') { if (kRow) kRow.style.display = 'none'; return; }
          if (kPts) kPts.textContent = _karma;
          var detEl = document.getElementById('lc-ud-karma-detail');
          if (detEl && detEl.textContent) detEl.textContent += '  ·  ⚠️ partial';
          if (kRow && _karma > 0) kRow.style.display = 'flex';
        });

      var repoLabel = repo || (u.login + '/lightcodepedia');
      document.getElementById('lc-ud-repo-label').textContent = repoLabel;
      document.getElementById('lc-ud-repo-link').href = 'https://github.com/' + repoLabel;
      var siteHost = u.login + '.github.io';
      var repoSlug = repoLabel.split('/')[1] || 'lightcodepedia';
      document.getElementById('lc-ud-pages-link').href = 'https://' + siteHost + '/' + repoSlug;
      document.getElementById('lc-ud-pages-label').textContent = siteHost + '/' + repoSlug;
    }

    /* PAINTING THE FACE MUST NEVER DISARM THE MENU. The cached path runs
       synchronously, so one bad line in showUser used to abort this whole
       function before the dropdown was wired: the avatar appeared (it is set
       first) and tapping it did nothing, on every page after the first. */
    function paintUser(u) { try { showUser(u); } catch (e) {} }

    var cached = null;
    try { cached = JSON.parse(localStorage.getItem('lc_gh_user') || 'null'); } catch(e){}
    var cachedFor = localStorage.getItem('lc_gh_user_for');
    if (cached && cachedFor === pat) { paintUser(cached); }
    else {
      fetch('https://api.github.com/user', { headers: { Authorization: 'Bearer ' + pat } })
        .then(function(r){ var rem=parseInt(r.headers.get('X-RateLimit-Remaining')||'-1',10); if(rem>=0)localStorage.setItem('lc_rate_remaining',String(rem)); return r.ok ? r.json() : Promise.reject(r.status); })
        .then(function(u){
          localStorage.setItem('lc_gh_user', JSON.stringify(u));
          localStorage.setItem('lc_gh_user_for', pat);
          paintUser(u);
        })
        /* NEVER TWO PILLS. "🔑 Get started" beside a face is both wrong and
           112px wide — on a phone it pushed the avatar clean off the right
           edge. It comes back only when no face is showing. */
        .catch(function(){
          var pill = document.getElementById('lc-user-pill');
          if (pill && pill.style.display === 'block') return;
          document.getElementById('lc-start-pill').style.display = 'block';
        });
    }

    /* ── 🔄 fork sync: one tap to receive the mother site's improvements ──
       Uses GitHub's own sync-fork endpoint (merge-upstream) with the PAT the
       editor already holds. Outcomes are honest: clean merge (learner edits
       preserved), 409 = conflicting edits → manual merge link, or up to date.
       The row appears only when the connected repo is a fork that is BEHIND
       its parent (checked with a read-only compare when the menu opens). */
    var _syncRow = document.getElementById('lc-ud-sync');
    var _syncLabel = document.getElementById('lc-ud-sync-label');
    var _syncHdrs = { Authorization: 'Bearer ' + pat, 'X-GitHub-Api-Version': '2022-11-28' };
    // ── Publish gate trigger — the row only exists on lab builds ──────────
    var _pubRow = document.getElementById('lc-ud-publish');
    if (_pubRow) {
      var _pubLabel = document.getElementById('lc-ud-publish-label');
      var _pubRepo = {{ site.github.repository_nwo | default: "" | jsonify }};
      var _pubBusy = false;
      _pubRow.addEventListener('click', function () {
        if (_pubBusy || !pat || !_pubRepo) return;
        if (!window.confirm('Publish the lab to pedia now?\n\nThe gate copies docs (minus lab/), packages, tests and workflows; pedia then deploys and runs the full suite.')) return;
        _pubBusy = true;
        _pubLabel.textContent = '🚀 launching…';
        fetch('https://api.github.com/repos/' + _pubRepo + '/actions/workflows/publish.yml/dispatches', {
          method: 'POST',
          headers: { Authorization: 'Bearer ' + pat, Accept: 'application/vnd.github+json', 'Content-Type': 'application/json' },
          body: JSON.stringify({ ref: 'main' })
        }).then(function (r) {
          _pubLabel.textContent = (r.status === 204)
            ? '✔ Publishing — follow 🚀 Deploys on /nodes'
            : (r.status === 403 || r.status === 404)
              ? '❌ PAT lacks Actions read/write on the lab'
              : '❌ Failed (HTTP ' + r.status + ')';
        }).catch(function () {
          _pubLabel.textContent = '❌ network error — try again';
        }).finally(function () {
          setTimeout(function () { _pubLabel.textContent = 'Publish to pedia'; _pubBusy = false; }, 6000);
        });
      });
    }

    /* NO COURSES GATE HERE (Michel, 2026-08-13: *"there's only one pedia, but
       many potential courses … I might not need that"*). The engine has ONE
       destination, so a global row can mean only one thing and belongs in the
       global chrome. Courses do not: each `__course.yml` names its own vault,
       so a blanket dispatch from a header row is a decision the header cannot
       see. The classroom console publishes them — with the diff first. */

    var _syncMeta = null, _syncBusy = false, _syncChecked = false;
    function checkSync() {
      if (_syncChecked || !pat || !repo) return;
      _syncChecked = true;
      fetch('https://api.github.com/repos/' + repo, { headers: _syncHdrs })
        .then(function (r) { return r.ok ? r.json() : null; })
        .then(function (meta) {
          if (!meta || !meta.fork || !meta.parent) return;
          var parent = meta.parent.full_name;
          var branch = meta.default_branch || 'main';
          var pbranch = meta.parent.default_branch || 'main';
          _syncMeta = { parent: parent, branch: branch };
          return fetch('https://api.github.com/repos/' + parent + '/compare/' +
              encodeURIComponent(pbranch) + '...' + encodeURIComponent(repo.split('/')[0] + ':' + branch),
              { headers: _syncHdrs })
            .then(function (r) { return r.ok ? r.json() : null; })
            .then(function (cmp) {
              if (!cmp || !cmp.behind_by) return;
              /* THE PARENT IS NAMED FOR WHAT IT IS (Michel, 2026-11-08, from Canvas:
                 "I see no sync button"): a bench forks the class hub, a site forks
                 Lightcodepedia; the row says which, counts what is new, and a 🔄
                 on the avatar shows it before the menu opens. */
              var fromHub = !/lightcodepedia$/i.test(parent);
              _syncLabel.textContent = (fromHub ? 'Sync your bench — ' : 'Update from Lightcodepedia — ') + cmp.behind_by +
                (fromHub ? ' new from the class hub' : ' new improvement' + (cmp.behind_by > 1 ? 's' : ''));
              _syncRow.style.display = '';
              var dot = document.getElementById('lc-user-sync-dot'); if (dot) dot.hidden = false;
              /* INSIDE A FRAME THE AVATAR IS A CHIP, NOT A MENU (Michel, 2026-11-08, from Canvas: "the avatar is not clickable … maybe the score drop down can help"): the state is published for the score popover to offer the same tap */
              window.lcBenchSync = { behind: cmp.behind_by, label: _syncLabel.textContent, run: function () { _syncRow.click(); } };
              document.dispatchEvent(new CustomEvent('lc-bench-sync'));
            });
        })
        .catch(function () {});
    }
    _syncRow.addEventListener('click', function () {
      if (_syncBusy || !_syncMeta) return;
      _syncBusy = true;
      _syncLabel.textContent = '🔄 updating…';
      fetch('https://api.github.com/repos/' + repo + '/merge-upstream', {
        method: 'POST',
        headers: Object.assign({ 'Content-Type': 'application/json' }, _syncHdrs),
        body: JSON.stringify({ branch: _syncMeta.branch })
      }).then(function (r) {
        if (r.ok) {
          _syncLabel.textContent = _syncMeta && !/lightcodepedia$/i.test(_syncMeta.parent) ? '✔ Synced — reload the page to see what came' : '✔ Updated — your site is rebuilding';
          var dot2 = document.getElementById('lc-user-sync-dot'); if (dot2) dot2.hidden = true;
          window.lcBenchSync = null; document.dispatchEvent(new CustomEvent('lc-bench-sync'));
          setTimeout(function () { _syncRow.style.display = 'none'; }, 6000);
        } else if (r.status === 409) {
          _syncLabel.innerHTML = '⚠ Your copy has clashing edits — ' +
            '<a href="https://github.com/' + repo + '" target="_blank" rel="noopener" style="color:inherit;text-decoration:underline">merge on GitHub</a>';
        } else {
          _syncLabel.textContent = '⚠ Update failed (HTTP ' + r.status + ') — try again';
          _syncBusy = false;
        }
      }).catch(function () {
        _syncLabel.textContent = '⚠ Network error — try again';
        _syncBusy = false;
      });
    });

    // dropdown toggle
    var btn = document.getElementById('lc-user-btn');
    var drop = document.getElementById('lc-user-drop');
    btn.addEventListener('click', function(e){
      e.stopPropagation();
      /* crumb mode: the chip is a statement, not a menu (see the CSS above) */
      if (document.documentElement.classList.contains('lc-crumb-mode')) return;
      drop.classList.toggle('open'); checkSync();
    });
    /* the check runs once the page is up, not only when the menu opens: the 🔄 on the avatar is the button a learner sees */
    setTimeout(checkSync, 1500);
    document.addEventListener('click', function(){ drop.classList.remove('open'); });
    drop.addEventListener('click', function(e){ e.stopPropagation(); });

    // disconnect
    document.getElementById('lc-ud-disconnect').addEventListener('click', function(){
      ['lc_ed_pat','lc_ed_repo','lc_ed_session','lc_gh_user','lc_gh_user_for'].forEach(function(k){ localStorage.removeItem(k); });
      location.reload();
    });
  }
  window.lcUserPillRefresh = lcInitUserPill;
  lcInitUserPill();

  // ── THE SIGN-IN FOLLOWS THE APP INTO ITS OWN TAB (Michel, 2026-11-08: "I can't
  //    ask students to sign again") ──────────────────────────────────────────
  //    A course page inside Canvas's frame holds the learner's key in storage
  //    the browser keeps apart from the top-level site. The copy it opens is
  //    the SAME site in a new tab, so the tab asks its opener for the key and
  //    the opener answers — only another window of this very origin, only with
  //    what that window could already read. Nothing travels in a URL. The tab
  //    stores it and reloads once; from then on it is signed in like any tab.
  (function () {
    var ORIGIN = location.origin;
    function held() {
      var out = {};
      ['lc_ed_pat', 'lc_ed_repo', 'lc_gh_user', 'lc_gh_user_for'].forEach(function (k) { var v = localStorage.getItem(k); if (v) out[k] = v; });
      return out;
    }
    window.addEventListener('message', function (ev) {
      if (ev.origin !== ORIGIN || !ev.data || typeof ev.data !== 'object') return;
      if (ev.data.lc === 'key?' && ev.source && localStorage.getItem('lc_ed_pat')) {
        try { ev.source.postMessage({ lc: 'key', held: held() }, ORIGIN); } catch (e) {}
      }
      if (ev.data.lc === 'key' && ev.data.held && ev.data.held.lc_ed_pat && !localStorage.getItem('lc_ed_pat')) {
        Object.keys(ev.data.held).forEach(function (k) { try { localStorage.setItem(k, ev.data.held[k]); } catch (e) {} });
        if (!sessionStorage.getItem('lc_key_handed')) { sessionStorage.setItem('lc_key_handed', '1'); location.reload(); }
      }
    });
    if (!localStorage.getItem('lc_ed_pat') && window.opener && !sessionStorage.getItem('lc_key_handed')) {
      try { window.opener.postMessage({ lc: 'key?' }, ORIGIN); } catch (e) {}
    }
    window.lcAskOpenerForKey = function () { try { window.opener.postMessage({ lc: 'key?' }, ORIGIN); } catch (e) {} };
  })();

  // ── Recorder launchers (work in every auth state) ──────────────────────────
  /* ON A BAY, THE OWNER RECORDS, A VISITOR DOES NOT (Michel, 2026-11-06, the
     cohort's recording problem — Module 07 · Show Time recorded from the
     course page inside Canvas's frame, where the recorder cannot work): the
     shipped app in its own tab is where the take is made, so 🎬 sits in the
     bay page's top-right menu — for the signed-in owner named in the bays'
     manifest (by:), never for a visitor, whose 🔑 menu loses the row. */
  var LC_PAGE_PATH = {{ page.path | default: "" | jsonify }};
  var BAY = /^share\/bays\/([^/]+)\//.exec(LC_PAGE_PATH || "");
  var _bayOwner = null;          /* null: unknown yet; "": no owner in the manifest */
  function bayOwner() {
    if (!BAY) return Promise.resolve(null);
    if (_bayOwner !== null) return Promise.resolve(_bayOwner);
    var key = BAY[1].replace(/_[0-9a-f]{7,}$/, "");
    return fetch((window.LC_BASE || "") + "/share/bays/manifest.json", { cache: "no-store" })
      .then(function (r) { return r.ok ? r.json() : {}; })
      .then(function (m) { _bayOwner = String((m[key] || {}).by || ""); return _bayOwner; })
      .catch(function () { _bayOwner = ""; return _bayOwner; });
  }
  window.lcBayRecordGate = function (login) {
    if (!BAY) return;
    var sd = document.getElementById('lc-sd-record'), ud = document.getElementById('lc-ud-record');
    if (sd) sd.style.display = 'none';                      /* a visitor never records a bay */
    if (ud) ud.style.display = 'none';
    if (!login) return;
    bayOwner().then(function (by) {
      if (ud && by && by.toLowerCase() === String(login).toLowerCase()) ud.style.display = '';
    });
  };
  window.lcBayRecordGate('');
  function openRec(e) {
    if (e) e.stopPropagation();
    var d = document.getElementById('lc-start-drop'); if (d) d.classList.remove('open');
    var u = document.getElementById('lc-user-drop');  if (u) u.classList.remove('open');
    if (window.lcOpenRecorder) window.lcOpenRecorder();
    else alert('Recorder is still loading — please try again in a moment.');
  }
  ['lc-sd-record','lc-ud-record'].forEach(function(id){
    var el = document.getElementById(id);
    if (el) el.addEventListener('click', openRec);
  });

  /* 📷 QR code of this page — present mode's share overlay, from the
     account menu, in any mode (Michel, 2026-09-07) */
  var qrRow = document.getElementById('lc-ud-qr');
  if (qrRow) qrRow.addEventListener('click', function(e){
    e.stopPropagation();
    var u = document.getElementById('lc-user-drop'); if (u) u.classList.remove('open');
    if (window.lcShareQr) window.lcShareQr();
  });

  var ytBtn = document.getElementById('lc-ud-yt-upload');
  if (ytBtn) ytBtn.addEventListener('click', function(e){
    e.stopPropagation();
    var u = document.getElementById('lc-user-drop'); if (u) u.classList.remove('open');
    if (window.lcOpenYtUpload) window.lcOpenYtUpload();
    else alert('Upload module still loading — try again in a moment.');
  });

  // get-started dropdown toggle (logged-out)
  var sBtn = document.getElementById('lc-start-btn');
  var sDrop = document.getElementById('lc-start-drop');
  if (sBtn && sDrop) {
    sBtn.addEventListener('click', function(e){ e.stopPropagation(); sDrop.classList.toggle('open'); });
    document.addEventListener('click', function(){ sDrop.classList.remove('open'); });
    sDrop.addEventListener('click', function(e){ e.stopPropagation(); });
  }

  /* ── Link guard (navigable=0) ────────────────────────────────────────────
     Hiding the bar is not enough: .related cards, .folder cards, a menu, and
     plain prose links all navigate. One delegated listener, so it covers
     everything the runtime renders later too. External links are left alone —
     they were never a way OUT of the module, and an allowlist (?open=) turns
     chosen internal ones into new tabs instead of dead ends. */
  var F = window.lcFrame || {};
  /* ── Focus mode is not a mouse trick ─────────────────────────────────────
     pointer-events:none stops the pointer and NOTHING else: a keyboard user
     tabs straight into the bar and activates every link we called inert. So
     take the bar out of the tab order too — but keep it in the accessibility
     tree, because the whole point is that it still says where you are. Not
     `inert`, which would also hide it from a screen reader; tabindex="-1" +
     aria-disabled says unreachable, not absent. The bench bar is built async,
     so re-apply when the bar changes. */
  if (F.focus) {
    var deaden = function () {
      var bar = document.getElementById("lc-topbar");
      if (!bar) return;
      bar.querySelectorAll('a[href], button, input, select, textarea, [tabindex]:not([tabindex="-1"])')
        .forEach(function (n) {
          /* the sign-in control keeps both its pointer AND its tab stop —
             a learner who cannot connect a key cannot read the lesson */
          if (n.closest("#lc-start-pill")) return;
          n.setAttribute("tabindex", "-1"); n.setAttribute("aria-disabled", "true");
        });
    };
    var onReady = function () {
      deaden();
      var bar = document.getElementById("lc-topbar");
      if (bar && window.MutationObserver) new MutationObserver(deaden).observe(bar, { childList: true, subtree: true });
    };
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", onReady);
    else onReady();
  }
  if (!F.navigable) {
    var globToRe = function (g) {
      return new RegExp("^" + g.replace(/[.+^${}()|[\]\\]/g, "\\$&")
                                .replace(/\*/g, ".*").replace(/\?/g, ".") + "$");
    };
    var allow = (F.open || []).map(globToRe);
    /* What page does this URL actually mean? On the runtime everything is
       /run.html and the real destination rides in #src= — comparing pathnames
       there would call every course link "the same page" and wave it through.
       So the logical path is the src ref when there is one, the pathname
       otherwise, and both the same-page test and ?open= use it. */
    var logical = function (u) {
      var h = u.hash || "";
      if (h.indexOf("#src=") === 0) {
        try { return decodeURIComponent(h.slice(5)); } catch (err) { return h.slice(5); }
      }
      var path = u.pathname;
      if (window.lcBaseUrl && path.indexOf(window.lcBaseUrl) === 0)
        path = path.slice(window.lcBaseUrl.length) || "/";
      return path;
    };
    var here = logical(new URL(location.href));
    document.addEventListener("click", function (e) {
      var a = e.target.closest && e.target.closest("a[href]");
      if (!a) return;
      var href = a.getAttribute("href") || "";
      if (!href || href.charAt(0) === "#") return;          // in-page anchor: fine
      var u;
      try { u = new URL(a.href, location.href); } catch (err) { return; }
      if (u.origin !== location.origin) return;             // someone else's site
      var path = logical(u);
      if (path === here) return;                            // same page
      if (allow.some(function (re) { return re.test(path); })) {
        e.preventDefault();
        /* stay inside the teacher's frame: an allowlisted link is a place
           the learner MAY go, not a reason to eject them from the scope.
           ?open_in=tab restores the old side-by-side behaviour. */
        var dest = window.lcFrameUrl ? window.lcFrameUrl(a.href) : a.href;
        if (F.open_in === "tab") window.open(dest, "_blank", "noopener");
        else location.href = dest;
        return;
      }
      e.preventDefault();
      a.classList.add("lc-inert");
    }, true);
  }

  /* ── The scope survives the hop ──────────────────────────────────────────
     A teacher frames ONE url and the learner clicks a card. Until now the
     next page arrived with no flags at all — the full platform, outside the
     frame, in whatever tab the browser felt like. Now every same-origin
     navigation carries the flags forward. Registered after the guard and
     respectful of its verdict: a link it already neutralised stays dead. */
  /* crumb and up ride along too (Michel, 2026-08-13: *"when I navigate to a
     given module, the Lightcodepedia full menu comes back"*) — a scope that
     only holds on the page the teacher pasted is not a scope. */
  var FRAME_KEYS = ["focus", "editable", "navigable", "open", "open_in", "embed",
                    "crumb", "up", "strict"];
  var fq = new URLSearchParams(location.search);
  var carried = FRAME_KEYS.filter(function (k) { return fq.has(k); });
  window.lcFrameUrl = function (href) {
    if (!carried.length) return href;
    try {
      var u = new URL(href, location.href);
      if (u.origin !== location.origin) return href;
      carried.forEach(function (k) {
        if (!u.searchParams.has(k)) u.searchParams.set(k, fq.get(k));
      });
      return u.href;
    } catch (err) { return href; }
  };
  if (carried.length) {
    document.addEventListener("click", function (e) {
      if (e.defaultPrevented) return;                       // the guard spoke first
      if (e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      var a = e.target.closest && e.target.closest("a[href]");
      if (!a || a.target === "_blank" || a.hasAttribute("download")) return;
      var href = a.getAttribute("href") || "";
      if (!href || href.charAt(0) === "#" || /^[a-z]+:/i.test(href) && !/^https?:/i.test(href)) return;
      var u;
      try { u = new URL(a.href, location.href); } catch (err) { return; }
      if (u.origin !== location.origin) return;             // someone else's site
      var dest = window.lcFrameUrl(a.href);
      if (dest === a.href) return;                          // nothing to add
      e.preventDefault();
      location.href = dest;
    }, false);
  }
})();
</script>
