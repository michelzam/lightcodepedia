{%- comment -%}
"Present as slides" floating button (bottom-left) + slides engine.

Auto-included by docs/_layouts/default.html on every page. Reads the
already-rendered markdown DOM and partitions it on <h2> boundaries —
no special syntax needed in the source. Bullets auto-fragment; any
element tagged `{: .fragment }` in kramdown also fragments. A list
tagged `{: .nofragments }` opts out of auto-fragmentation.

Skipped on the 404 page and pages with `no_slides: true` in front matter.
Hidden if the page has no h2 (no real deck).

Navigation: → / Space / click → next; ← → previous; Esc → exit;
1–9 → jump; F → fullscreen. ?slides URL parameter enters slide mode
on load.
{%- endcomment -%}

{% if page.no_slides != true and page.permalink != "/404.html" %}
<style>
.lc-slides-fab { position: fixed; bottom: 1.2em; left: 1.2em; height: 44px; min-width: 44px; padding: 0 14px; border-radius: 22px; background: white; color: #0066cc; border: 1px solid #d0e3f5; display: inline-flex; align-items: center; gap: 0; text-decoration: none; font-size: 0.88em; font-weight: 500; box-shadow: 0 2px 8px rgba(0,0,0,0.08); transition: gap 0.18s ease, padding 0.18s ease, background 0.15s, border-color 0.15s, box-shadow 0.15s, transform 0.15s; z-index: 999; overflow: hidden; white-space: nowrap; cursor: pointer; }
.lc-slides-fab .lc-slides-fab-icon { font-size: 1.2em; line-height: 1; }
.lc-slides-fab .lc-slides-fab-label { max-width: 0; opacity: 0; transition: max-width 0.22s ease, opacity 0.18s ease 0.04s; overflow: hidden; }
@media (hover: hover) and (pointer: fine) {
  .lc-slides-fab:hover { background: #f5f9ff; border-color: #0066cc; box-shadow: 0 4px 14px rgba(0,102,204,0.18); transform: translateY(-1px); gap: 0.45em; padding-right: 16px; }
  .lc-slides-fab:hover .lc-slides-fab-label { max-width: 140px; opacity: 1; }
}
.lc-slides-fab.lc-fab-expanded { background: #f5f9ff; border-color: #0066cc; box-shadow: 0 4px 14px rgba(0,102,204,0.18); transform: translateY(-1px); gap: 0.45em; padding-right: 16px; }
.lc-slides-fab.lc-fab-expanded .lc-slides-fab-label { max-width: 140px; opacity: 1; }
.lc-slides-fab:focus-visible { outline: 2px solid #0066cc; outline-offset: 2px; }
/* even without a deck the FAB stays: it is the page-mode pill
   (Present/Reel hide themselves; X-ray, Edit and Guide remain) */
.lc-embed-mode .lc-slides-fab { display: none !important; }
/* in the reel, floating chrome must never HIDE ink (Michel, 2026-08-16:
   the mode pill sat on a card's last lines) — ghosts until touched.
   ONLY the true chrome: the pill and the little guide SEED. Never the
   avatar HOST — its idle big face hides via opacity:0, and a blanket
   opacity rule RESURRECTED it as a giant ghost over the lesson
   (Michel's snapshot, same day). A speaking avatar is a speaker, not
   chrome: it keeps full ink or the tour is unreadable. */
body.lc-reel-active .lc-slides-fab,
body.lc-reel-active .lc-guide-seed { opacity: 0.35; }
body.lc-reel-active .lc-slides-fab:hover,
body.lc-reel-active .lc-slides-fab:focus-visible,
body.lc-reel-active .lc-slides-fab.lc-fab-expanded,
body.lc-reel-active .lc-guide-seed:hover,
body.lc-reel-active .lc-guide-seed:focus-visible { opacity: 1; }
@media (max-width: 700px) { .lc-slides-fab { bottom: 0.8em; left: 0.8em; } }

.lc-slide { display: block; }
body:not(.lc-slides-active) .lc-slide-fragment { opacity: 1 !important; }

body.lc-slides-active { overflow: hidden; background: #fafbfc; padding-top: 0 !important; }
body.lc-slides-active #lc-topbar, body.lc-slides-active .lc-edit-fab { display: none !important; }
body.lc-slides-active .markdown-body { max-width: none; margin: 0; padding: 0; height: 100vh; overflow: hidden; display: flex; flex-direction: column; }
body.lc-slides-active .lc-slide { display: none; }
body.lc-slides-active .lc-slide[data-active="true"] { display: block; flex: 1; padding: 3em 5em 6em; overflow-y: auto; max-width: 1200px; width: 100%; margin: 0 auto; box-sizing: border-box; animation: lcSlideIn 0.22s ease-out; -webkit-overflow-scrolling: touch; }
@keyframes lcSlideIn { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: none; } }
body.lc-slides-active .lc-slide h1 { font-size: 2.6em; border-bottom: 2px solid #0066cc; padding-bottom: 0.3em; margin: 0 0 0.6em; }
body.lc-slides-active .lc-slide h2 { font-size: 2em; border-bottom: 2px solid #0066cc; padding-bottom: 0.3em; margin: 0 0 0.6em; color: #222; }
body.lc-slides-active .lc-slide h3 { font-size: 1.4em; }
body.lc-slides-active .lc-slide p, body.lc-slides-active .lc-slide li { font-size: 1.15em; line-height: 1.7; }
body.lc-slides-active .lc-slide ul, body.lc-slides-active .lc-slide ol { padding-left: 1.4em; }
body.lc-slides-active .lc-slide-fragment { opacity: 0.18; transition: opacity 0.28s ease; pointer-events: none; }
body.lc-slides-active .lc-slide-fragment[data-revealed="true"] { opacity: 1; pointer-events: auto; }
/* 💬 A CHAT (Michel, 2026-12-14: "I would like to see a chat between those 2
   and presentation view should allow me to animate the presentation"): a list
   tagged {: .chat } reads as a conversation — the odd lines on the left, the
   even on the right — and in slides each line is a bullet, so a fragment: it
   pops in on its click instead of waiting greyed out. */
ul.chat, ol.chat { list-style: none; padding: 0; margin: 1em 0; display: flex; flex-direction: column; gap: 0.55em; }
ul.chat > li, ol.chat > li { max-width: 78%; padding: 0.55em 0.9em; border-radius: 16px 16px 16px 4px; background: #f1f3f5; color: #1f2328; line-height: 1.45; align-self: flex-start; box-shadow: 0 1px 1px rgba(0,0,0,0.06); }
ul.chat > li:nth-child(even), ol.chat > li:nth-child(even) { align-self: flex-end; border-radius: 16px 16px 4px 16px; background: #dcf3e4; }
ul.chat > li > p, ol.chat > li > p { margin: 0; }
body.lc-slides-active .chat > .lc-slide-fragment:not([data-revealed="true"]) { opacity: 0; transform: translateY(6px); }
body.lc-slides-active .chat > .lc-slide-fragment[data-revealed="true"] { transform: none; transition: opacity 0.28s ease, transform 0.28s ease; }
/* The multi-quiz Check bar is a sibling of the quiz UL — keep it in sync */
.lc-quiz-bar { transition: opacity 0.28s ease; }
body.lc-slides-active .lc-slide-fragment:not([data-revealed="true"]) + .lc-quiz-bar { opacity: 0.18; pointer-events: none; }
/* Quiz-prompt paragraphs reveal together with the quiz that follows them */
body.lc-slides-active .lc-quiz-prompt { transition: opacity 0.28s ease; opacity: 0.18; pointer-events: none; }
body.lc-slides-active .lc-quiz-prompt[data-revealed="true"] { opacity: 1; pointer-events: auto; }
@media (max-width: 700px) {
  body.lc-slides-active .lc-slide[data-active="true"] { padding: 1.6em 1.2em 5em; }
  body.lc-slides-active .lc-slide h1 { font-size: 1.9em; }
  body.lc-slides-active .lc-slide h2 { font-size: 1.5em; }
}

.lc-slides-nav { position: fixed; bottom: 0.9em; left: 50%; transform: translateX(-50%); display: none; align-items: center; gap: 0.3em; background: rgba(255,255,255,0.96); border: 1px solid #d0e3f5; border-radius: 26px; padding: 4px 6px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); z-index: 1001; max-width: calc(100vw - 130px); backdrop-filter: blur(4px); }
body.lc-slides-active .lc-slides-nav { display: inline-flex; }
.lc-slides-nav button { width: 40px; height: 40px; border: none; background: transparent; color: #0066cc; font-size: 1.05em; cursor: pointer; border-radius: 50%; display: flex; align-items: center; justify-content: center; transition: background 0.12s; padding: 0; }
.lc-slides-nav button:hover:not(:disabled) { background: #f5f9ff; }
.lc-slides-nav button:disabled { color: #c8d2dc; cursor: not-allowed; }
.lc-slides-nav-jump { border: none; background: transparent; font-size: 0.85em; color: #333; padding: 0.45em 1.6em 0.45em 0.6em; cursor: pointer; max-width: 180px; min-width: 64px; text-overflow: ellipsis; outline: none; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; appearance: none; -webkit-appearance: none; background-image: linear-gradient(45deg, transparent 50%, #0066cc 50%), linear-gradient(135deg, #0066cc 50%, transparent 50%); background-position: calc(100% - 12px) calc(50% - 2px), calc(100% - 7px) calc(50% - 2px); background-size: 5px 5px; background-repeat: no-repeat; }
.lc-slides-nav-jump:hover { background-color: #f5f9ff; border-radius: 4px; }
@media (max-width: 480px) {
  .lc-slides-nav { padding: 3px 4px; gap: 0.15em; max-width: calc(100vw - 100px); }
  .lc-slides-nav button { width: 36px; height: 36px; }
  .lc-slides-nav-jump { font-size: 0.78em; max-width: 130px; min-width: 50px; padding: 0.4em 1.4em 0.4em 0.5em; }
}

.lc-slides-share-overlay { position: fixed; inset: 0; background: rgba(0,0,0,0.88); display: none; align-items: center; justify-content: center; z-index: 10002; padding: 1em; }
.lc-slides-share-overlay.lc-share-open { display: flex; }
.lc-slides-share-panel { background: white; padding: 1.5em 2em 1.4em; border-radius: 12px; max-width: 90vw; max-height: 90vh; text-align: center; position: relative; box-shadow: 0 20px 60px rgba(0,0,0,0.4); display: flex; flex-direction: column; align-items: center; gap: 1em; }
.lc-slides-share-panel h4 { margin: 0; font-size: 1.4em; color: #222; font-weight: 600; }
.lc-slides-share-close { position: absolute; top: 0.5em; right: 0.7em; background: none; border: none; font-size: 1.4em; cursor: pointer; color: #888; line-height: 1; padding: 0.2em 0.4em; border-radius: 4px; }
.lc-slides-share-close:hover { color: #222; background: #f0f0f0; }
.lc-slides-share-qr { width: min(60vh, 360px); height: min(60vh, 360px); display: flex; align-items: center; justify-content: center; padding: 0.5em; background: white; }
.lc-slides-share-qr svg, .lc-slides-share-qr img { width: 100%; height: 100%; }
.lc-slides-share-qr-fallback { font-size: 0.9em; color: var(--lc-ink-mute, #616161); padding: 2em; }
.lc-slides-share-url { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.78em; color: #666; word-break: break-all; max-width: 90%; padding: 0.5em 0.8em; background: #f5f5f5; border-radius: 4px; line-height: 1.4; }
.lc-slides-share-copy { padding: 0.55em 1.6em; background: #0066cc; color: white; border: none; border-radius: 6px; cursor: pointer; font-size: 0.95em; font-weight: 500; }
.lc-slides-share-copy:hover { background: #0052a3; }
.lc-slides-share-copy.lc-copied { background: #2e7d32; }
@media (max-width: 480px) {
  .lc-slides-share-panel { padding: 1em; gap: 0.7em; }
  .lc-slides-share-qr { width: min(70vw, 280px); height: min(70vw, 280px); }
}

/* ── Bottom-left popup menu (touch devices) ───────────────────────────── */
.lc-bl-popup {
  position: fixed; bottom: calc(1.2em + 52px); left: 1.2em;
  background: white; border: 1px solid #d0e3f5; border-radius: 12px;
  box-shadow: 0 4px 18px rgba(0,0,0,0.14); overflow: hidden;
  display: none; flex-direction: column; min-width: 152px; z-index: 1000;
  transform: translateY(6px); opacity: 0;
  transition: opacity 0.15s ease, transform 0.18s ease;
}
.lc-bl-popup.open { display: flex; opacity: 1; transform: none; }
.lc-bl-popup-item {
  display: flex; align-items: center; gap: 9px; padding: 12px 16px;
  font-size: 0.88em; cursor: pointer; border: none; background: none;
  text-align: left; color: #333; border-bottom: 1px solid #f0f0f0; width: 100%;
}
.lc-bl-popup-item:last-child { border-bottom: none; }
.lc-bl-popup-item:active { background: #f0f6ff; }
/* a door that is closed says so quietly — course pages in a teacher's frame */
.lc-bl-popup-item:disabled { opacity: 0.45; cursor: default; }
.lc-bl-popup-item.lc-xray-on { color: #0088aa; font-weight: 600; }
@media (max-width: 700px) { .lc-bl-popup { bottom: calc(0.8em + 52px); left: 0.8em; } }
.lc-keys { position: fixed; inset: 0; z-index: 100002; display: flex; align-items: center; justify-content: center; background: rgba(15,23,42,.35); }
.lc-keys[hidden] { display: none; }
.lc-keys-card { background: var(--lc-bg, #fff); color: var(--lc-ink, #222); border: 1px solid var(--lc-border, #d0e3f5); border-radius: 12px; box-shadow: 0 18px 60px rgba(0,0,0,.32); padding: 1em 1.2em 0.9em; width: min(560px, 92vw); max-height: 90vh; overflow: auto; }
.lc-keys-card h3 { margin: 0 0 0.6em; font-size: 1.05em; }
.lc-keys-table { border-collapse: collapse; width: 100%; font-size: 0.92em; }
.lc-keys-table th { text-align: left; white-space: nowrap; padding: 0.45em 0.8em 0.45em 0; vertical-align: top; font-weight: 600; color: var(--lc-ink-soft, #374151); }
.lc-keys-table td { padding: 0.45em 0; border-top: 1px solid var(--lc-border-soft, #eef2f7); line-height: 1.5; }
.lc-keys-table tr:first-child td { border-top: none; }
.lc-keys kbd { display: inline-block; min-width: 1.4em; padding: 0 0.4em; border: 1px solid var(--lc-border, #c7d2e0); border-bottom-width: 2px; border-radius: 5px; background: var(--lc-surface, #f6f8fa); font: 600 0.85em ui-monospace, Menlo, monospace; text-align: center; color: var(--lc-ink, #222); }
.lc-keys-close { margin-top: 0.8em; padding: 0.4em 1.1em; border-radius: 8px; border: 1px solid var(--lc-accent, #0066cc); background: var(--lc-accent, #0066cc); color: #fff; font: inherit; cursor: pointer; }
.lc-keys-close:focus-visible { outline: 3px solid #b45309; outline-offset: 2px; }
/* the popup is an exclusive mode selector: the active mode carries a ✓ */
.lc-bl-popup-item { display: flex; align-items: center; gap: 6px; }
.lc-bl-popup-item.lc-mode-on::after { content: "✓"; margin-left: auto; color: #0066cc; font-weight: 700; }
/* FAB active state while x-ray is on */
.lc-slides-fab.lc-xray-active { color: #0088aa; border-color: #0088aa;
  background: #f0fbff; box-shadow: 0 0 0 3px rgba(0,136,170,.18); }

   (added when ?notes=1 is in the URL or 'N' is pressed in slide mode). */
.speaker-note { display: none; }
body.lc-notes-on .speaker-note {
  display: block;
  background: #fffae0;
  border-left: 4px solid #d4a200;
  padding: 0.6em 1em;
  margin: 1em 0;
  color: #5a4500;
  font-size: 0.95em;
  font-style: italic;
  border-radius: 0 4px 4px 0;
}
body.lc-notes-on .speaker-note::before {
  content: "💭 Speaker note";
  display: block;
  font-style: normal;
  font-weight: 600;
  color: #b45309;
  font-size: 0.78em;
  letter-spacing: 0.04em;
  text-transform: uppercase;
  margin-bottom: 0.35em;
}
body.lc-notes-on .speaker-note p:first-of-type { margin-top: 0; }
body.lc-notes-on .speaker-note p:last-of-type { margin-bottom: 0; }
.lc-slides-notes-badge { position: fixed; top: 1em; left: 50%; transform: translateX(-50%); background: #fffae0; color: #b45309; padding: 0.3em 0.9em; border-radius: 14px; font-size: 0.78em; font-weight: 600; border: 1px solid #f0c97a; z-index: 1001; display: none; pointer-events: none; }
body.lc-slides-active.lc-notes-on .lc-slides-notes-badge { display: inline-block; }

/* ── Reel mode — Instagram-style vertical snap between titles ───────────
   Reuses the .lc-slide sections partition() already builds (split at H2):
   the page becomes a full-viewport scroll-snap container, one section per
   snap. Native scroll-snap gives the momentum-then-snap feel; tall sections
   simply grow past 100dvh and the container scrolls through them. */
body.lc-reel-active { overflow: hidden; padding-top: 0 !important; }
body.lc-reel-active #lc-topbar,
body.lc-reel-active .lc-edit-fab { display: none !important; }
body.lc-reel-active .markdown-body {
  max-width: none; margin: 0; padding: 0;
  height: 100vh; height: 100dvh;
  /* PROXIMITY, not mandatory (Michel, 2026-08-16): snap when a boundary is
     near, free-scroll otherwise — mandatory plus small blocks is a thumb
     trap, and a block taller than the screen must stay fully reachable */
  overflow-y: scroll; scroll-snap-type: y proximity;
  scroll-behavior: smooth; -webkit-overflow-scrolling: touch;
}
/* Blocks are NOT CSS snap points (Michel, 2026-08-16: paragraph-level
   proximity turned every boundary into a speed bump — "vertical is not as
   good as it used to be"). Velocity decides instead: a FLICK drives
   blockGo, one whole block per flick; a slow drag scrolls free with zero
   braking. scroll-margin stays — it is where blockGo lands them. */
body.lc-reel-active .lc-slide > * {
  scroll-margin-top: calc(48px + 0.9em);
}
body.lc-reel-active .lc-slide {
  min-height: 100vh; min-height: 100dvh;
  scroll-snap-align: start;
  /* top clearance = the fixed context bar (~48px) + breathing room — the
     old 3.2em only tied with the bar and lost on phones (clipped titles) */
  box-sizing: border-box; padding: calc(48px + 1.6em) 1.4em 3.2em;
  display: flex; flex-direction: column; justify-content: flex-start;
  max-width: 900px; margin: 0 auto;
}
body.lc-reel-active .lc-slide > :first-child { margin-top: 0; }
/* ── progressive reveal: each block fades in as the reel reaches it ──────
   Armed (.lc-rv) on enterReel, revealed (.lc-rv-in) by an observer, all
   torn down on exit — the page never DEPENDS on it: with no JS nothing is
   armed and everything shows (Michel, 2026-08-23: "modular and
   progressive", reel included). Transform+opacity only — cheap to paint. */
body.lc-reel-active .lc-rv { opacity: 0; transform: translateY(14px);
  transition: opacity 0.45s ease, transform 0.45s ease; }
body.lc-reel-active .lc-rv.lc-rv-in { opacity: 1; transform: none; }
@media (prefers-reduced-motion: reduce) {
  body.lc-reel-active .lc-rv { opacity: 1; transform: none; transition: none; }
}
/* sticky context bar: the page's common title + live position */
.lc-reel-bar { display: none; }
body.lc-reel-active .lc-reel-bar {
  position: fixed; top: 0; left: 0; right: 0; z-index: 1001;
  display: flex; align-items: center; gap: 0.8em;
  padding: 0.55em 1.1em; box-sizing: border-box;
  background: rgba(255,255,255,0.92);
  -webkit-backdrop-filter: blur(8px); backdrop-filter: blur(8px);
  border-bottom: 1px solid #eef1f4;
}
.lc-reel-back { flex: none; border: none; background: none; cursor: pointer;
  font-size: 1.6em; line-height: 1; color: #1f2937; padding: 0; margin: -0.1em 0.1em 0 -0.2em;
  -webkit-appearance: none; appearance: none; }
.lc-reel-back:hover { color: #0066cc; }
.lc-reel-bar-title { flex: 1; min-width: 0; font-weight: 700; color: #1f2937;
  font-size: 1.02em; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.lc-reel-bar-progress { flex: none; color: #6b7280; font-size: 0.82em;
  font-variant-numeric: tabular-nums; }
/* « » page the SECTIONS — the visible half of the horizontal-swipe gesture,
   so the coarse axis is discoverable without being taught */
.lc-reel-sec { flex: none; border: none; background: none; cursor: pointer;
  font-size: 1.25em; line-height: 1; color: #6b7280; padding: 0 0.15em;
  -webkit-appearance: none; appearance: none; }
.lc-reel-sec:hover { color: #0066cc; }

/* ── RT deck: a runner render's slides live NESTED inside the render root
   (main > [page-level section] > .lc-runner > .lc-run), not as main's direct
   children. lcSlidesRebuild() tags every ancestor from the render root up to
   main with .lc-deck-chain (and strips the page-load .lc-slide wrapper from
   that chain). While a mode is active: everything off the chain hides (the
   /run H1, status line, run bar), the chain itself becomes a transparent
   flex column, and the existing .lc-slide rules then apply unchanged at the
   deeper depth. body.lc-rt-deck is set only when a render produced a deck. */
body.lc-rt-deck.lc-slides-active main.markdown-body > :not(.lc-deck-chain),
body.lc-rt-deck.lc-slides-active .lc-deck-chain > :not(.lc-deck-chain):not(.lc-slide) { display: none; }
body.lc-rt-deck.lc-slides-active .lc-deck-chain {
  display: flex; flex-direction: column; flex: 1; min-height: 0;
  overflow: hidden; max-width: none; margin: 0; padding: 0; border: none;
}
body.lc-rt-deck.lc-reel-active main.markdown-body > :not(.lc-deck-chain),
body.lc-rt-deck.lc-reel-active .lc-deck-chain > :not(.lc-deck-chain):not(.lc-slide) { display: none; }
</style>
<a class="lc-slides-fab" href="#" title="Page modes" aria-label="Page modes">
  <span class="lc-slides-fab-icon" aria-hidden="true">⚙️</span><span class="lc-slides-fab-label">Modes</span>
</a>
<div class="lc-bl-popup" id="lc-bl-popup" role="menu" aria-label="Page mode">
  <button class="lc-bl-popup-item" id="lc-bl-read-btn"    role="menuitem" type="button">📖 Read</button>
  <button class="lc-bl-popup-item" id="lc-bl-present-btn" role="menuitem" type="button">📽️ Present</button>
  <button class="lc-bl-popup-item" id="lc-bl-reel-btn"    role="menuitem" type="button">📲 Reel</button>
  <button class="lc-bl-popup-item" id="lc-bl-xray-btn"    role="menuitem" type="button">🔬 X-ray</button>
  <button class="lc-bl-popup-item" id="lc-bl-edit-btn"    role="menuitem" type="button" hidden title="⌥E">✏️ Edit</button>
  <button class="lc-bl-popup-item" id="lc-bl-guide-btn"   role="menuitem" type="button" style="border-top:2px solid #e5e7eb">🧑‍🏫 Guide</button>
  <button class="lc-bl-popup-item" id="lc-bl-contrast-btn" type="button" role="menuitemcheckbox" aria-checked="false" style="border-top:2px solid #e5e7eb">👁️ High contrast</button>
</div>
<!-- ⌨️ the shortcuts sheet: ⌥C opens it (Michel, 2026-09-15 — "a hot key
     that displays all the key shortcuts, to document the change and the
     other options; closing with a space"). Space or Esc closes; focus goes
     to the close button and comes back where it was. -->
<div class="lc-keys" id="lc-keys" role="dialog" aria-modal="true" aria-label="Keyboard shortcuts" hidden>
  <div class="lc-keys-card">
    <h3>⌨️ Keyboard shortcuts</h3>
    <table class="lc-keys-table">
      <tr><th><kbd>⌥</kbd><kbd>C</kbd></th><td>This sheet — <kbd>Space</kbd> or <kbd>Esc</kbd> closes it</td></tr>
      <tr><th><kbd>⌥</kbd><kbd>H</kbd></th><td>High contrast on / off — <span id="lc-keys-contrast">now off</span>. Darker, larger help chips, arrows and hints.</td></tr>
      <tr id="lc-keys-edit" hidden><th><kbd>⌥</kbd><kbd>E</kbd></th><td>Edit this page</td></tr>
      <tr><th><kbd>Tab</kbd></th><td>Reaches the ⚙️ Modes pill (bottom left) — <kbd>Enter</kbd> opens it, <kbd>↑</kbd> <kbd>↓</kbd> walk it, <kbd>Enter</kbd> picks, <kbd>Esc</kbd> closes</td></tr>
      <tr><th>Present</th><td><kbd>→</kbd> <kbd>Space</kbd> next · <kbd>←</kbd> previous · <kbd>1</kbd>–<kbd>9</kbd> jump · <kbd>F</kbd> full screen · <kbd>N</kbd> notes · <kbd>Q</kbd> or <kbd>Esc</kbd> back to reading</td></tr>
      <tr><th>Reel</th><td><kbd>Esc</kbd> back to reading</td></tr>
    </table>
    <button type="button" class="lc-keys-close" id="lc-keys-close">Close</button>
  </div>
</div>
<div class="lc-reel-bar">
  <button class="lc-reel-back" type="button" aria-label="Back to previous page" title="Back">‹</button>
  <span class="lc-reel-bar-title"></span>
  <button class="lc-reel-sec" data-sec="-1" type="button" aria-label="Previous section (←)" title="Previous section (←)">«</button>
  <span class="lc-reel-bar-progress"></span>
  <button class="lc-reel-sec" data-sec="1" type="button" aria-label="Next section (→)" title="Next section (→)">»</button>
</div>
<nav class="lc-slides-nav" role="toolbar" aria-label="Slide navigation">
  <button class="lc-slides-nav-prev" type="button" title="Previous (←)" aria-label="Previous slide">◀</button>
  <select class="lc-slides-nav-jump" title="Jump to slide" aria-label="Jump to slide"></select>
  <button class="lc-slides-nav-next" type="button" title="Next (→ or Space)" aria-label="Next slide / fragment">▶</button>
  <button class="lc-slides-nav-share" type="button" title="Share with QR code (Q)" aria-label="Share with QR code">📷</button>
</nav>
<div class="lc-slides-notes-badge" aria-hidden="true">💭 NOTES ON</div>
<div class="lc-slides-share-overlay" role="dialog" aria-modal="true" aria-label="Share slide">
  <div class="lc-slides-share-panel">
    <button class="lc-slides-share-close" type="button" aria-label="Close">✕</button>
    <h4>Scan to follow along</h4>
    <div class="lc-slides-share-qr"></div>
    <div class="lc-slides-share-url"></div>
    <button class="lc-slides-share-copy" type="button">Copy link</button>
  </div>
</div>
<script>
(function(){
  function init() {
    var fab = document.querySelector('.lc-slides-fab');
    var nav = document.querySelector('.lc-slides-nav');
    var navPrev = nav ? nav.querySelector('.lc-slides-nav-prev') : null;
    var navNext = nav ? nav.querySelector('.lc-slides-nav-next') : null;
    var navJump = nav ? nav.querySelector('.lc-slides-nav-jump') : null;
    var body = document.body;
    var main = document.querySelector('main.markdown-body');
    if (!fab || !main) return;

    var slides = [];
    var current = 0;
    var revealed = [];
    var WIDGET_SEL = '.lc-pyrun, .lc-pyrepl, .lc-datagrid, .lc-form, .ag-root-wrapper, .lc-tabs, .lc-quiz, .lc-quiz-bar, .lc-agent, .lc-scene3d, .lc-carousel, .lc-accordion';

    function partition(container) {
      /* default: the page's own body. A runner render passes ITS root so an
         RT-rendered course partitions in place (lcSlidesRebuild below). */
      var host = container || main;
      var children = Array.prototype.slice.call(host.children);
      var groups = [];
      var cur = [];
      groups.push(cur);
      /* A SECTION THAT FOLDS IS STILL A SECTION (Michel, 2026-11-24, the pilot
         meeting page: "present and reel don't work"). A heading written
         {: .accordion } has already become a panel wearing it, so a page whose
         every section folds showed no H2 here: one slide, no deck, both modes
         refused. The panel starts a slide the way its heading would. */
      function startsSlide(el) {
        if (el.tagName === 'H2') return true;
        if (!el.classList || !el.classList.contains('lc-acc-section')) return false;
        var s = el.firstElementChild && el.firstElementChild.firstElementChild;   /* details > summary */
        return !!(s && s.firstElementChild && s.firstElementChild.tagName === 'H2');
      }
      children.forEach(function(el){
        if (startsSlide(el)) {
          cur = [el];
          groups.push(cur);
        } else {
          cur.push(el);
        }
      });
      host.innerHTML = '';
      groups.forEach(function(group, i){
        if (!group.length) return;
        var section = document.createElement('section');
        section.className = 'lc-slide';
        section.setAttribute('data-slide-index', i);
        group.forEach(function(el){ section.appendChild(el); });
        host.appendChild(section);
        slides.push(section);
        // Quiz lists reveal as a single fragment — all options visible together
        Array.prototype.forEach.call(section.querySelectorAll('ul.quiz, ol.quiz'), function(quiz){
          if (quiz.classList.contains('nofragments')) return;
          quiz.classList.add('lc-slide-fragment');
        });
        // Individual list items fragment (skip quiz options and explicit opt-outs)
        var bullets = section.querySelectorAll('li');
        Array.prototype.forEach.call(bullets, function(li){
          if (li.closest(WIDGET_SEL)) return;
          var p = li.parentElement;
          if (p && (p.classList.contains('nofragments') || p.classList.contains('quiz'))) return;
          li.classList.add('lc-slide-fragment');
        });
        Array.prototype.forEach.call(section.querySelectorAll('.fragment'), function(el){
          el.classList.add('lc-slide-fragment');
        });
        // Each top-level code block / runner / grid / form / agent becomes its own fragment too
        Array.prototype.forEach.call(section.children, function(el){
          if (el.classList.contains('nofragments')) return;
          if (el.tagName === 'PRE' ||
              el.classList.contains('highlighter-rouge') ||
              el.classList.contains('highlight') ||
              el.classList.contains('lc-pyrun') ||
              el.classList.contains('lc-pyrepl') ||
              el.classList.contains('lc-datagrid') ||
              el.classList.contains('lc-form') ||
              el.classList.contains('lc-agent')) {
            el.classList.add('lc-slide-fragment');
          }
        });
        // Sequential reveal: once a slide has any fragment, everything after
        // it in source order (paragraphs, tables, blockquotes) also fragments
        // so the deck reveals strictly top-to-bottom. Headings + speaker notes
        // + .nofragments are excluded.
        var foundFrag = false;
        Array.prototype.forEach.call(section.children, function(c){
          if (c.tagName === 'H1' || c.tagName === 'H2' || c.tagName === 'H3') return;
          if (c.classList.contains('nofragments') || c.classList.contains('speaker-note')) return;
          var hasFrag = c.classList.contains('lc-slide-fragment') ||
                        c.querySelector('.lc-slide-fragment') !== null;
          if (hasFrag) {
            foundFrag = true;
          } else if (foundFrag) {
            c.classList.add('lc-slide-fragment');
          }
        });
        // Bundle a paragraph with its immediately-following quiz fragment so
        // the question text and options reveal on the same click. The prompt
        // gets .lc-quiz-prompt and inherits visibility from the quiz UL via
        // showSlide() below — it is no longer a standalone fragment.
        Array.prototype.forEach.call(
          section.querySelectorAll('ul.quiz.lc-slide-fragment, ol.quiz.lc-slide-fragment'),
          function(quiz){
            var prev = quiz.previousElementSibling;
            if (prev && prev.tagName === 'P') {
              prev.classList.add('lc-quiz-prompt');
              prev.classList.remove('lc-slide-fragment');
            }
          }
        );
      });
      revealed = slides.map(function(){ return 0; });
    }

    function hasDeck() { return slides.length > 1; }

    function slideQuizElements(s) {
      // Anything graded on this slide: quizzes (kramdown sets class="quiz")
      // and runners with expected= (their wrapper gets data-lc-quiz-id).
      // We accept the kramdown class so dots appear before quiz.md upgrades.
      var found = Array.prototype.slice.call(
        s.querySelectorAll('ul.quiz, ol.quiz, [data-lc-quiz-id]')
      );
      var out = [];
      for (var i = 0; i < found.length; i++) {
        if (out.indexOf(found[i]) === -1) out.push(found[i]);
      }
      return out;
    }

    function slideScoreMarker(s) {
      var quizEls = slideQuizElements(s);
      if (quizEls.length === 0) return '';
      if (!window.lcQuizScore || !window.lcQuizScore.get) return ' 🔵';
      var attempted = 0, correct = 0;
      quizEls.forEach(function(q){
        var id = q.dataset.lcQuizId;
        var entry = id && window.lcQuizScore.get(id);
        if (entry && entry.attempts > 0) {
          attempted++;
          if (entry.correct) correct++;
        }
      });
      if (attempted === 0) return ' 🔵';
      if (correct === quizEls.length) return ' 🟢';
      return ' 🟠';
    }

    /* A title is what the author WROTE, not everything the page later hung
       inside the h1. feature.md paints the page's tags as pills there, so a
       raw textContent read gave the reel bar "Adoption Dayappuidatafeature"
       (Michel, 2026-08-14). Anything the engine adds to a heading is marked
       .lc-title-tags or aria-hidden, so drop both and keep the words. */
    function headingText(h) {
      if (!h) return '';
      var c = h.cloneNode(true);
      c.querySelectorAll('.lc-title-tags, [aria-hidden="true"]').forEach(function (n) {
        n.parentNode.removeChild(n);
      });
      return (c.textContent || '').trim().replace(/\s+/g, ' ');
    }

    function slideTitle(s, i) {
      var t = headingText(s.querySelector('h1, h2'));
      if (!t) t = 'Slide ' + (i + 1);
      if (t.length > 38) t = t.substring(0, 36) + '…';
      return t + slideScoreMarker(s);
    }

    function buildJumpOptions() {
      if (!navJump) return;
      navJump.innerHTML = '';
      slides.forEach(function(s, i){
        var opt = document.createElement('option');
        opt.value = String(i);
        opt.textContent = slideTitle(s, i);
        navJump.appendChild(opt);
      });
      navJump.value = String(current);
    }

    /* a slide whose section folds is shown unfolded: nobody presents a shut panel */
    function unfoldSlide(s) {
      var p = s && s.firstElementChild;
      if (p && p.classList && p.classList.contains('lc-acc-section') && p.firstElementChild && p.firstElementChild.tagName === 'DETAILS') p.firstElementChild.open = true;
    }
    function showSlide() {
      if (document.body.classList.contains('lc-slides-active')) unfoldSlide(slides[current]);
      slides.forEach(function(s, i){
        s.setAttribute('data-active', i === current ? 'true' : 'false');
        var frags = s.querySelectorAll('.lc-slide-fragment');
        Array.prototype.forEach.call(frags, function(f, j){
          f.setAttribute('data-revealed', j < revealed[i] ? 'true' : 'false');
        });
        // Sync quiz-prompt paragraphs to their following quiz fragment
        Array.prototype.forEach.call(s.querySelectorAll('.lc-quiz-prompt'), function(prompt){
          var quiz = prompt.nextElementSibling;
          var rev = quiz && quiz.classList.contains('lc-slide-fragment') ? quiz.getAttribute('data-revealed') : 'true';
          prompt.setAttribute('data-revealed', rev || 'false');
        });
      });
      if (navJump) navJump.value = String(current);
      var totalFrags = slides[current].querySelectorAll('.lc-slide-fragment').length;
      var atFirst = current === 0 && revealed[0] === 0;
      var atLast = current === slides.length - 1 && revealed[current] === totalFrags;
      if (navPrev) navPrev.disabled = atFirst;
      if (navNext) navNext.disabled = atLast;
      if (document.body.classList.contains('lc-slides-active')) syncUrl(true);
    }

    function next() {
      var slide = slides[current];
      var frags = slide.querySelectorAll('.lc-slide-fragment');
      if (revealed[current] < frags.length) {
        revealed[current]++;
        showSlide();
        var newFrag = slide.querySelectorAll('.lc-slide-fragment')[revealed[current] - 1];
        if (newFrag && newFrag.scrollIntoView) {
          try { newFrag.scrollIntoView({ block: 'nearest', behavior: 'smooth' }); } catch (e) {}
        }
      } else if (current < slides.length - 1) {
        current++;
        showSlide();
        slides[current].scrollTop = 0;
      }
    }

    function prev() {
      if (revealed[current] > 0) {
        revealed[current]--;
        showSlide();
      } else if (current > 0) {
        current--;
        revealed[current] = slides[current].querySelectorAll('.lc-slide-fragment').length;
        showSlide();
      }
    }

    function jump(n) {
      if (n < 0 || n >= slides.length) return;
      current = n;
      showSlide();
    }

    function syncFab(active) {
      var icon = fab.querySelector('.lc-slides-fab-icon');
      var label = fab.querySelector('.lc-slides-fab-label');
      if (icon) icon.textContent = active ? '✕' : '⚙️';
      if (label) label.textContent = active ? 'Exit' : 'Modes';
      fab.setAttribute('title', active ? 'Exit slides (Esc)' : 'Page modes');
      fab.setAttribute('aria-label', fab.getAttribute('title'));
    }

    function syncUrl(active) {
      try {
        var url = new URL(location.href);
        if (active) url.searchParams.set('slides', String(current));
        else url.searchParams.delete('slides');
        history.replaceState(null, '', url.toString().replace(/\?$/, ''));
        refreshShareIfOpen();
      } catch (e) {}
    }

    var _qrLoading = null;
    function loadQrcode() {
      if (window.qrcode) return Promise.resolve();
      if (_qrLoading) return _qrLoading;
      _qrLoading = new Promise(function(resolve){
        var s = document.createElement('script');
        s.src = 'https://cdn.jsdelivr.net/npm/qrcode-generator@1.4.4/qrcode.min.js';
        s.onload = function(){ resolve(); };
        s.onerror = function(){ resolve(); };
        document.head.appendChild(s);
      });
      return _qrLoading;
    }

    function refreshShareIfOpen() {
      var overlay = document.querySelector('.lc-slides-share-overlay');
      if (!overlay || !overlay.classList.contains('lc-share-open')) return;
      renderShare();
    }

    function renderShare() {
      var overlay = document.querySelector('.lc-slides-share-overlay');
      if (!overlay) return;
      var qrBox = overlay.querySelector('.lc-slides-share-qr');
      var urlBox = overlay.querySelector('.lc-slides-share-url');
      var href = location.href;
      urlBox.textContent = href;
      if (!window.qrcode) {
        qrBox.innerHTML = '<div class="lc-slides-share-qr-fallback">loading QR…</div>';
        return;
      }
      try {
        var qr = window.qrcode(0, 'M');
        qr.addData(href);
        qr.make();
        qrBox.innerHTML = qr.createSvgTag({ scalable: true, margin: 1 });
      } catch (e) {
        qrBox.innerHTML = '<div class="lc-slides-share-qr-fallback">QR error</div>';
      }
    }

    function openShare() {
      var overlay = document.querySelector('.lc-slides-share-overlay');
      if (!overlay) return;
      overlay.classList.add('lc-share-open');
      renderShare();
      loadQrcode().then(renderShare);
    }

    function closeShare() {
      var overlay = document.querySelector('.lc-slides-share-overlay');
      if (overlay) overlay.classList.remove('lc-share-open');
    }

    function enter() {
      if (!hasDeck()) return;
      if (body.classList.contains('lc-reel-active')) exitReel();   // mutually exclusive
      body.classList.add('lc-slides-active');
      /* THE SLIDE STARTS AT ITS TOP (Michel, 2026-11-17: "the top is
         truncated"): the footer under the deck leaves the page a little
         taller than the screen, so a page entered scrolled stayed scrolled
         and the slide's title was cut. */
      try { window.scrollTo(0, 0); } catch (e) {}
      showSlide();
      syncFab(true);
      syncUrl(true);
    }

    function exit() {
      body.classList.remove('lc-slides-active');
      syncFab(false);
      syncUrl(false);
    }

    function toggle() { body.classList.contains('lc-slides-active') ? exit() : enter(); }

    /* ── Reel mode — same sections, Instagram-style vertical snap ──────── */
    function currentReelIndex() {
      var top = main.getBoundingClientRect().top, best = 0, bestD = Infinity;
      slides.forEach(function(s, i){
        var d = Math.abs(s.getBoundingClientRect().top - top);
        if (d < bestD) { bestD = d; best = i; }
      });
      return best;
    }
    function syncReelBar(atIndex) {
      var bar = document.querySelector('.lc-reel-bar');
      if (!bar) return;
      var titleEl = bar.querySelector('.lc-reel-bar-title');
      var progEl = bar.querySelector('.lc-reel-bar-progress');
      var i = (atIndex === undefined) ? currentReelIndex() : atIndex;
      if (titleEl) {
        /* ONE LINE, and it names the SECTION in view (Michel, 2026-08-16) —
           the reader always knows which idea they are inside. Slide 0 is the
           page's opening (its h1); every other slide leads with its h2. */
        var s = slides[i];
        var h = s && s.querySelector('h2, h1');
        titleEl.textContent = headingText(h) ||
          headingText(main.querySelector('.lc-slide h1') || main.querySelector('h1')) ||
          document.title || 'Reel';
      }
      if (progEl) progEl.textContent = (i + 1) + ' / ' + slides.length;
    }
    /* progressive reveal — one observer per reel session. The slide's own
       heading is exempt: the title leads the panel, it never hides. Once a
       block is seen it stays seen — calm, like a story building up, not a
       lightshow that replays on every scroll. */
    var _rvObs = null;
    function armReveal() {
      disarmReveal();
      try {
        _rvObs = new IntersectionObserver(function (ents) {
          ents.forEach(function (en) {
            if (!en.isIntersecting) return;
            en.target.classList.add('lc-rv-in');
            _rvObs.unobserve(en.target);
          });
        }, { threshold: 0.12 });
      } catch (e) { return; }
      slides.forEach(function (s) {
        [].forEach.call(s.children, function (ch, i) {
          if (i === 0 && /^H[12]$/.test(ch.tagName)) return;
          ch.classList.add('lc-rv');
          _rvObs.observe(ch);
        });
      });
    }
    function disarmReveal() {
      if (_rvObs) { try { _rvObs.disconnect(); } catch (e) {} _rvObs = null; }
      [].forEach.call(document.querySelectorAll('.lc-rv'), function (n) {
        n.classList.remove('lc-rv', 'lc-rv-in');
      });
    }
    function enterReel(viaUrl) {
      if (!hasDeck()) return;
      if (body.classList.contains('lc-slides-active')) exit();      // mutually exclusive
      body.classList.add('lc-reel-active');
      slides.forEach(unfoldSlide);                                   // a reel shows every screen, none shut
      _flickStack.length = 0;
      syncReelFab(true);
      try {
        var url = new URL(location.href); url.searchParams.set('reel', '1');
        var u = url.toString().replace(/\?$/, '');
        // push a history entry on interactive entry so the browser Back button
        // exits the reel (rather than leaving the page); on a ?reel= load we
        // just replace, since that load is already its own history entry
        if (viaUrl) history.replaceState({ lcReel: 1 }, '', u);
        else history.pushState({ lcReel: 1 }, '', u);
      } catch (e) {}
      try { main.scrollTo(0, 0); } catch (e) { main.scrollTop = 0; }
      /* on an RT render main is not the scroller — the nested .lc-run is, so
         reach the first section itself and let the browser find its box */
      if (slides[0]) { try { slides[0].scrollIntoView({ block: 'start' }); } catch (e) {} }
      armReveal();
      syncReelBar();
    }
    function exitReel() {
      body.classList.remove('lc-reel-active');
      disarmReveal();
      syncReelFab(false);
      syncReelUrl(false);
    }
    function toggleReel() { body.classList.contains('lc-reel-active') ? exitReel() : enterReel(); }
    function syncReelFab(active) {
      var icon = fab.querySelector('.lc-slides-fab-icon');
      var label = fab.querySelector('.lc-slides-fab-label');
      if (icon) icon.textContent = active ? '✕' : '⚙️';
      if (label) label.textContent = active ? 'Exit reel' : 'Modes';
      fab.setAttribute('title', active ? 'Exit reel (Esc)' : 'Page modes');
      fab.setAttribute('aria-label', fab.getAttribute('title'));
    }
    function syncReelUrl(active) {
      try {
        var url = new URL(location.href);
        if (active) url.searchParams.set('reel', '1');
        else url.searchParams.delete('reel');
        history.replaceState(null, '', url.toString().replace(/\?$/, ''));
      } catch (e) {}
    }

    /* scripted control (avatar narration cues, BDD steps) */
    function gotoSlide(i, revealAll) {
      if (!hasDeck() || i < 0 || i >= slides.length) return;
      current = i;
      if (revealAll) {
        revealed[current] = slides[current].querySelectorAll('.lc-slide-fragment').length;
      }
      showSlide();
    }
    function slideOf(el) {
      for (var i = 0; i < slides.length; i++) {
        if (slides[i].contains(el)) return i;
      }
      return -1;
    }
    /* ONE QR for a page's address: present mode's share (Q) and the account
       menu's "QR code of this page" open the same overlay, whatever the mode */
    window.lcShareQr = openShare;
    window.lcSlides = {
      next: next, prev: prev, enter: enter, exit: exit, toggle: toggle,
      goto: gotoSlide, slideOf: slideOf,
      isActive: function () { return body.classList.contains('lc-slides-active'); }
    };
    window.lcReel = {
      enter: enterReel, exit: exitReel, toggle: toggleReel,
      isActive: function () { return body.classList.contains('lc-reel-active'); }
    };

    /* exclusive page modes — every entry point routes through window.lcMode,
       so present/reel/x-ray/edit can never overlap (the old bug class) */
    if (window.lcMode) {
      window.lcMode.register('present', { enter: enter, exit: exit, isActive: window.lcSlides.isActive });
      window.lcMode.register('reel',    { enter: enterReel, exit: exitReel, isActive: window.lcReel.isActive });
      window.lcMode.register('xray', {
        /* ?xray=1 in the URL, like reel's ?reel=1: the mode SURVIVES a
           refresh — without it, refreshing to see a fresh listing dropped
           the author back to read and the _files vanished (2026-07-31) */
        enter: function () {
          if (window.lcxTouchOn) window.lcxTouchOn();
          try { var u = new URL(location.href); u.searchParams.set('xray', '1');
                history.replaceState(null, '', u.toString()); } catch (e) {}
        },
        exit:  function () {
          if (window.lcxTouchOff) window.lcxTouchOff();
          try { var u = new URL(location.href); u.searchParams.delete('xray');
                history.replaceState(null, '', u.toString().replace(/\?$/, '')); } catch (e) {}
        },
        isActive: function () { return !!(window.lcxIsActive && window.lcxIsActive()); }
      });
      /* restore once the x-ray engine actually exists — it initialises in a
         LATER include's own boot, so entering too early is a silent no-op;
         a short poll makes the restore ordering-proof */
      try {
        if (new URL(location.href).searchParams.get('xray') === '1') {
          (function _bootXray(n) {
            if (window.lcxTouchOn) { window.lcMode.set('xray'); return; }
            if (n > 0) setTimeout(function () { _bootXray(n - 1); }, 100);
          })(30);
        }
      } catch (e) {}
    }

    partition();
    var deckless = !hasDeck();
    if (deckless) {
      fab.setAttribute('data-no-slides', 'true');
      var lb = fab.querySelector('.lc-slides-fab-label');
      if (lb) lb.textContent = 'Modes';
      fab.title = 'Page mode';
    } else {
      buildJumpOptions();
    }

    var touchOnly = window.matchMedia('(hover: none)').matches;
    var popup = document.getElementById('lc-bl-popup');
    var presentBtn = document.getElementById('lc-bl-present-btn');
    var xrayBtn    = document.getElementById('lc-bl-xray-btn');

    function closePopup() { if (popup) popup.classList.remove('open'); }
    function openPopup()  { if (popup) { refreshMarks(); refreshGuideMark(); popup.classList.add('open'); } }

    /* pill state: ✓ on the active mode inside the popup; the FAB face is a
       constant ⚙️ — it's an options gear, not a mode shortcut */
    function refreshMarks() {
      if (!popup || !window.lcMode) return;
      var m = window.lcMode.current();
      [['read', 'lc-bl-read-btn'], ['present', 'lc-bl-present-btn'], ['reel', 'lc-bl-reel-btn'],
       ['xray', 'lc-bl-xray-btn'], ['edit', 'lc-bl-edit-btn']].forEach(function (pair) {
        var b = document.getElementById(pair[1]);
        if (b) b.classList.toggle('lc-mode-on', m === pair[0]);
      });
      var ic = fab.querySelector('.lc-slides-fab-icon');
      if (ic) ic.textContent = '⚙️';
      fab.classList.toggle('lc-xray-active', m === 'xray');
    }
    document.addEventListener('lc-mode-changed', refreshMarks);

    function xrayOff() {
      if (window.lcMode) { window.lcMode.set('read'); return; }
      if (window.lcxTouchOff) window.lcxTouchOff();
      fab.classList.remove('lc-xray-active');
      fab.querySelector('.lc-slides-fab-icon').textContent = '📽️';
    }

    // On iOS, click from a tap is suppressed when capture-phase touch handlers
    // are active. Handle x-ray exit directly on touchend on the FAB itself.
    fab.addEventListener('touchend', function(e) {
      if (!(window.lcxIsActive && window.lcxIsActive())) return;
      e.stopPropagation();
      xrayOff();
    }, { passive: true });

    fab.addEventListener('click', function(e) {
      e.preventDefault();
      if (window.lcxIsActive && window.lcxIsActive()) { xrayOff(); return; }
      if (body.classList.contains('lc-reel-active')) { window.lcMode ? window.lcMode.set('read') : exitReel(); return; }
      if (body.classList.contains('lc-slides-active')) {
        window.lcMode ? window.lcMode.set('read') : toggle();
        return;
      }
      /* the gear has no default action — it only reveals the mode menu
         (while a mode is active the face is ✕ and the click exits, above) */
      popup.classList.contains('open') ? closePopup() : openPopup();
    });

    /* desktop affordance: hovering the pill reveals the modes (click keeps
       its direct meaning — Present on deck pages); leaving closes it */
    if (window.matchMedia('(hover: hover)').matches && popup) {
      var hoverT = null;
      fab.addEventListener('mouseenter', function () { clearTimeout(hoverT); openPopup(); });
      fab.addEventListener('mouseleave', function () { hoverT = setTimeout(closePopup, 350); });
      popup.addEventListener('mouseenter', function () { clearTimeout(hoverT); });
      popup.addEventListener('mouseleave', function () { hoverT = setTimeout(closePopup, 350); });
    }

    function setMode(m) {
      if (window.lcMode) { window.lcMode.set(m); return; }
      if (m === 'present') toggle();
      else if (m === 'reel') toggleReel();
      else if (m === 'xray' && window.lcxTouchOn) window.lcxTouchOn();
    }
    var readBtn = document.getElementById('lc-bl-read-btn');
    if (readBtn) readBtn.addEventListener('click', function(e) {
      e.stopPropagation(); closePopup(); if (window.lcMode) window.lcMode.set('read');
    });
    if (deckless) {
      if (presentBtn) presentBtn.hidden = true;
      var rb0 = document.getElementById('lc-bl-reel-btn');
      if (rb0) rb0.hidden = true;
    }

    /* ── RT parity: a runner render arrives AFTER init and NESTED inside its
       .lc-run root, so the load-time deck census above never saw it — /run
       was flagged deckless and Present/Reel went dead. The runner calls this
       with its render root after each render: re-partition inside that root,
       re-open the modes deckless closed, and scope the mode layout to the
       nested chain via body.lc-rt-deck. Idempotent — a hashchange re-render
       just rebuilds the deck around the new content. */
    window.lcSlidesRebuild = function (root) {
      if (!root || !main.contains(root)) return;
      var _m = window.lcMode && window.lcMode.current && window.lcMode.current();
      /* never rebuild under an active DECK mode — but X-ray is not one:
         it inspects whatever renders, and the workbench's 🔬 Open verb
         hash-navigates counting on the mode to survive (2026-07-31) */
      if (_m && _m !== 'read' && _m !== 'xray') window.lcMode.set('read');
      slides = []; current = 0;
      partition(root);                       // resets revealed[] itself
      /* tag the ancestor chain root→main for the mode CSS above — and strip
         the .lc-slide the page-load partition wrapped around the runner, so
         the outer wrapper can never shadow the inner deck's visibility */
      for (var n = root; n && n !== main; n = n.parentElement) {
        n.classList.add('lc-deck-chain');
        if (n !== root) n.classList.remove('lc-slide');
      }
      var decked = hasDeck();
      body.classList.toggle('lc-rt-deck', decked);
      /* BOTH directions: un-hiding on a decked render but never re-hiding
         left Present/Reel visible-but-dead after navigating from a decked
         module to one without ## sections (module_00 bench, 2026-07-30) —
         a button that silently no-ops reads as broken, not as "no deck". */
      if (presentBtn) presentBtn.hidden = !decked;
      var rb1 = document.getElementById('lc-bl-reel-btn');
      if (rb1) rb1.hidden = !decked;
      if (decked) {
        fab.removeAttribute('data-no-slides');
        fab.title = 'Page modes';
        buildJumpOptions();
      } else {
        fab.setAttribute('data-no-slides', 'true');
      }
    };
    if (presentBtn) presentBtn.addEventListener('click', function(e) {
      e.stopPropagation(); closePopup(); setMode('present');
    });
    if (xrayBtn) xrayBtn.addEventListener('click', function(e) {
      e.stopPropagation(); closePopup(); setMode('xray');
    });
    var reelBtn = document.getElementById('lc-bl-reel-btn');
    if (reelBtn) reelBtn.addEventListener('click', function(e) {
      e.stopPropagation(); closePopup(); setMode('reel');
    });
    /* 🧑‍🏫 Guide: a companion TOGGLE (not a mode — he can join any mode).
       Persisted per device: learners summon the generic guide on any page
       the author left bare; authored guides are unaffected. */
    var guideBtn = document.getElementById('lc-bl-guide-btn');
    function refreshGuideMark() {
      if (!guideBtn) return;
      var on = null; try { on = localStorage.getItem('lc_guide_on'); } catch (e) {}
      guideBtn.classList.toggle('lc-mode-on', on === '1' || !!document.getElementById('guide_seed'));
    }
    if (guideBtn) guideBtn.addEventListener('click', function (e) {
      e.stopPropagation(); closePopup();
      var on = null; try { on = localStorage.getItem('lc_guide_on'); } catch (e2) {}
      if (window.lcGuideOn) window.lcGuideOn(on !== '1');
      refreshGuideMark();
    });
    document.addEventListener('lc-mode-changed', refreshGuideMark);
    refreshGuideMark();

    /* Display: high-contrast theme. One flip of data-theme on <html> re-tints
       every rule that paints through the colour tokens (colors.md). Persisted
       per device; restored in <head> before first paint (default.html), so the
       pill only has to toggle and mark. A display preference, not a page mode,
       so it sits in its own group under the separator. */
    var contrastBtn = document.getElementById('lc-bl-contrast-btn');
    var editBtn = null;
    function contrastOn() { return document.documentElement.getAttribute('data-theme') === 'contrast'; }
    function refreshContrastMark() {
      if (!contrastBtn) return;
      contrastBtn.classList.toggle('lc-mode-on', contrastOn());
      contrastBtn.setAttribute('aria-checked', contrastOn() ? 'true' : 'false');
    }
    function toggleContrast() {
      var next = contrastOn() ? 'default' : 'contrast';
      if (next === 'contrast') document.documentElement.setAttribute('data-theme', 'contrast');
      else document.documentElement.removeAttribute('data-theme');
      try { localStorage.setItem('lc_theme', next); } catch (e2) {}
      refreshContrastMark(); refreshKeysSheet();
    }
    if (contrastBtn) contrastBtn.addEventListener('click', function (e) {
      e.stopPropagation(); closePopup(); toggleContrast();
    });
    refreshContrastMark();

    /* ── keyboard: the pill, the popup, the sheet ─────────────────────────
       A keyboard opening the pill lands on its first item; ↑ ↓ walk it, Esc
       closes and hands focus back. ⌥C shows every shortcut (documenting
       ⌥H, High contrast, among them); Space or Esc closes the sheet and
       focus comes home. Physical keys (e.code): on a Mac ⌥C types "ç". */
    function popupItems() {
      return Array.prototype.filter.call(popup ? popup.querySelectorAll('.lc-bl-popup-item') : [],
        function (b) { return !b.hidden && b.offsetParent !== null; });
    }
    fab.addEventListener('keydown', function (e) {
      if (e.key !== 'Enter' && e.key !== ' ') return;
      if (body.classList.contains('lc-slides-active') || body.classList.contains('lc-reel-active')) return;
      e.preventDefault();
      if (popup.classList.contains('open')) { closePopup(); return; }
      openPopup();
      var items = popupItems(); if (items.length) items[0].focus();
    });
    if (popup) popup.addEventListener('keydown', function (e) {
      var items = popupItems(), i = items.indexOf(document.activeElement);
      if (e.key === 'Escape') { e.preventDefault(); closePopup(); fab.focus(); }
      else if (e.key === 'ArrowDown') { e.preventDefault(); if (items.length) items[(i + 1) % items.length].focus(); }
      else if (e.key === 'ArrowUp') { e.preventDefault(); if (items.length) items[(i - 1 + items.length) % items.length].focus(); }
    });

    var keys = document.getElementById('lc-keys'), keysClose = document.getElementById('lc-keys-close');
    var keysReturn = null;
    function refreshKeysSheet() {
      var st = document.getElementById('lc-keys-contrast');
      if (st) st.textContent = contrastOn() ? 'now on' : 'now off';
      var er = document.getElementById('lc-keys-edit');
      if (er) er.hidden = !(editBtn && !editBtn.hidden);
    }
    function openKeys() {
      if (!keys) return;
      keysReturn = document.activeElement;
      closePopup(); refreshKeysSheet();
      keys.hidden = false;
      if (keysClose) keysClose.focus();
    }
    function closeKeys() {
      if (!keys || keys.hidden) return;
      keys.hidden = true;
      if (keysReturn && keysReturn.focus) keysReturn.focus();
      keysReturn = null;
    }
    if (keysClose) keysClose.addEventListener('click', closeKeys);
    if (keys) keys.addEventListener('click', function (e) { if (e.target === keys) closeKeys(); });
    function typing(e) {
      var t = e.target; if (!t || !t.tagName) return false;
      return t.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName);
    }
    document.addEventListener('keydown', function (e) {
      if (keys && !keys.hidden) {
        if (e.key === ' ' || e.key === 'Escape') { e.preventDefault(); closeKeys(); }
        else if (e.key === 'Tab') { e.preventDefault(); if (keysClose) keysClose.focus(); }   /* one control: focus stays */
        return;
      }
      if (!e.altKey || e.ctrlKey || e.metaKey || typing(e)) return;
      if (e.code === 'KeyC') { e.preventDefault(); openKeys(); }
      else if (e.code === 'KeyH') { e.preventDefault(); toggleContrast(); }
    });
    window.lcKeysOpen = openKeys;

    /* Edit joins the pill only where the editor exists on the page */
    editBtn = document.getElementById('lc-bl-edit-btn');
    if (editBtn && document.getElementById('ed-fab') &&
        !(window.lcFrame && window.lcFrame.editable === false)) {
      editBtn.hidden = false;
      editBtn.addEventListener('click', function(e) {
        e.stopPropagation();
        if (window.lcEditLocked && window.lcEditLocked()) return;   /* course page in a frame */
        closePopup(); if (window.lcMode) window.lcMode.set('edit');
      });
    }

    document.addEventListener('click', function(e) {
      if (popup && !fab.contains(e.target) && !popup.contains(e.target)) closePopup();
    });

    if (navPrev) navPrev.addEventListener('click', function(e){ e.preventDefault(); prev(); });
    if (navNext) navNext.addEventListener('click', function(e){ e.preventDefault(); next(); });
    if (navJump) navJump.addEventListener('change', function(){ jump(parseInt(navJump.value, 10)); });

    var navShare = nav ? nav.querySelector('.lc-slides-nav-share') : null;
    var shareOverlay = document.querySelector('.lc-slides-share-overlay');
    if (navShare) navShare.addEventListener('click', function(e){ e.preventDefault(); openShare(); });
    if (shareOverlay) {
      shareOverlay.addEventListener('click', function(e){
        if (e.target === shareOverlay) closeShare();
      });
      var closeBtn = shareOverlay.querySelector('.lc-slides-share-close');
      if (closeBtn) closeBtn.addEventListener('click', closeShare);
      var copyBtn = shareOverlay.querySelector('.lc-slides-share-copy');
      if (copyBtn) {
        copyBtn.addEventListener('click', function(){
          var href = location.href;
          var done = function(){
            copyBtn.textContent = '✓ Copied';
            copyBtn.classList.add('lc-copied');
            setTimeout(function(){
              copyBtn.textContent = 'Copy link';
              copyBtn.classList.remove('lc-copied');
            }, 1500);
          };
          if (navigator.clipboard && navigator.clipboard.writeText) {
            navigator.clipboard.writeText(href).then(done, function(){});
          } else {
            try {
              var ta = document.createElement('textarea');
              ta.value = href;
              document.body.appendChild(ta);
              ta.select();
              document.execCommand('copy');
              document.body.removeChild(ta);
              done();
            } catch (e) {}
          }
        });
      }
    }

    // Rebuild picker option labels when any quiz/runner score changes
    if (window.lcQuizScore && window.lcQuizScore.subscribe) {
      window.lcQuizScore.subscribe(buildJumpOptions);
    }

    document.addEventListener('keydown', function(e){
      /* the share overlay opens from the account menu too, in any mode —
         Escape closes it wherever it came from (Michel, 2026-09-07) */
      var overlay = document.querySelector('.lc-slides-share-overlay');
      if (overlay && overlay.classList.contains('lc-share-open')) {
        if (e.key === 'Escape' || e.key === 'q' || e.key === 'Q') { closeShare(); e.preventDefault(); }
        return;
      }
      if (!body.classList.contains('lc-slides-active')) return;
      var t = e.target;
      if (t && (t.tagName === 'TEXTAREA' || t.tagName === 'INPUT' || t.isContentEditable)) return;
      if (e.key === 'Escape') { exit(); e.preventDefault(); }
      else if (e.key === 'ArrowRight' || e.key === ' ' || e.key === 'PageDown') { next(); e.preventDefault(); }
      else if (e.key === 'ArrowLeft' || e.key === 'PageUp') { prev(); e.preventDefault(); }
      else if (e.key === 'f' || e.key === 'F') {
        if (document.fullscreenElement) document.exitFullscreen();
        else if (document.documentElement.requestFullscreen) document.documentElement.requestFullscreen();
        e.preventDefault();
      } else if (e.key === 'q' || e.key === 'Q') {
        openShare(); e.preventDefault();
      } else if (e.key === 'n' || e.key === 'N') {
        toggleNotes(); e.preventDefault();
      } else if (e.key >= '1' && e.key <= '9') {
        jump(parseInt(e.key, 10) - 1);
        e.preventDefault();
      }
    });

    main.addEventListener('click', function(e){
      if (!body.classList.contains('lc-slides-active')) return;
      var t = e.target;
      if (t.closest('a, button, input, textarea, select, ' + WIDGET_SEL)) return;
      if (e.clientX < window.innerWidth / 2) prev();
      else next();
    });

    /* ── Double navigation (Michel, 2026-08-16) ──────────────────────────
       vertical = FINE (the next block: one whole idea into view)
       horizontal = COARSE (the next ## section)
       Thumb and keyboard agree: flick/↑↓ page blocks, swipe/←→ page
       sections — everything a thumb can do, a keyboard can do. */

    function sectionGo(delta) {
      var i = currentReelIndex() + delta;
      if (i < 0 || i >= slides.length) return;
      _flickStack.length = 0;              // a section jump starts a new reading path
      try { slides[i].scrollIntoView({ behavior: 'smooth', block: 'start' }); }
      catch (e) { slides[i].scrollIntoView(); }
      /* the bar follows the KEY, not the animation — a smooth scroll is
         still at the old section when this runs, and reading position back
         then showed the reader the step they just left */
      syncReelBar(i);
    }

    /* the fine axis: every visible top-level block of every section is a
       stop; the next key lands the NEXT WHOLE BLOCK under the bar */
    function reelBlocks() {
      var out = [];
      slides.forEach(function (s) {
        if (s.offsetParent === null) return;           // prereq-hidden decks
        Array.prototype.forEach.call(s.children, function (c) {
          if (c.offsetParent === null || c.getBoundingClientRect().height <= 0) return;
          /* a FIXED child (a docked avatar host, a floating trigger) rides
             the viewport: its rect never crosses the fold, so the flick
             kept electing it "first unseen block" and went nowhere
             (module cover, 2026-08-16). Position in the page or not a block. */
          var cs = getComputedStyle(c);
          if (cs.position === 'fixed' || cs.position === 'sticky') return;
          out.push(c);
        });
      });
      return out;
    }
    /* The resting line: a snapped block sits at its scroll-margin (~62px),
       a section's first block at the section padding (~74px). Both are "the
       current block" — so the line wears a DEAD ZONE: only a block clearly
       below it is "next", only one clearly above is "previous". Without the
       zone, ↓ kept re-choosing the block already under the bar. */
    var LINE = 64, TOL = 30;
    /* the EFFECTIVE fold sits an overlay above the real one: the mode pill
       and the avatar float over the last ~70px, so a block "fully visible"
       by geometry can still be half-hidden ink — it must count as unseen,
       or a flick skips exactly the lines the pill was covering */
    var FOLD = 68;
    function blockGo(delta) {
      var blocks = reelBlocks();
      if (!blocks.length) return;
      var next = null;
      if (delta > 0) {
        for (var i = 0; i < blocks.length; i++)
          if (blocks[i].getBoundingClientRect().top > LINE + TOL) { next = blocks[i]; break; }
      } else {
        for (var j = blocks.length - 1; j >= 0; j--)
          if (blocks[j].getBoundingClientRect().top < LINE - TOL) { next = blocks[j]; break; }
      }
      if (!next) return;
      reelScrollBy(next, next.getBoundingClientRect().top - reelViewTop(next) -
                         (parseFloat(getComputedStyle(next).scrollMarginTop) || 62));
    }

    /* scroll the reel's OWN scroller, not whatever scrollIntoView picks:
       once blocks stopped being snap points, scrollIntoView started
       choosing the document scroller (html took the 99px, main stayed
       put) — deterministic beats clever here */
    function reelScrollerOf(el) {
      var sc = el.parentElement;
      while (sc && sc !== document.documentElement) {
        var cs = getComputedStyle(sc);
        if (/(auto|scroll)/.test(cs.overflowY) && sc.scrollHeight > sc.clientHeight + 4) return sc;
        sc = sc.parentElement;
      }
      return null;
    }
    function reelViewTop(el) {
      var sc = reelScrollerOf(el);
      return sc ? sc.getBoundingClientRect().top : 0;
    }
    function reelViewBottom(el) {
      var sc = reelScrollerOf(el);
      return sc ? sc.getBoundingClientRect().top + sc.clientHeight : window.innerHeight;
    }
    function reelScrollBy(anchor, delta) {
      var sc = reelScrollerOf(anchor);
      if (sc) { try { sc.scrollBy({ top: delta, behavior: 'smooth' }); } catch (e) { sc.scrollTop += delta; } }
      else { try { window.scrollBy({ top: delta, behavior: 'smooth' }); } catch (e) { window.scrollBy(0, delta); } }
    }

    /* ── the flick's stride: a SCREENFUL, aligned to a block (Michel,
       2026-08-16: "the learner reads a full screen, then only flicks once
       for the next full screen"). Forward: the first block that is not
       100% visible comes up to the line — its cut-off sliver is the
       natural continuity. Back: the mirror — the last not-fully-visible
       block above settles on the bottom edge. A block taller than the
       screen pages WITHIN itself, a bar's worth short of a full screen,
       so no line of it is ever skipped. */
    /* BACK IS MEMORY, NOT ARITHMETIC (Michel, 2026-08-16: "still not the
       same position as the way down"). Sections are min-height 100vh, so
       the voids between blocks defeat any computed mirror — a forward
       flick therefore REMEMBERS where it left, and the backward flick
       returns exactly there. The computed mirror survives only as the
       fallback for a back-flick with nothing on the stack. */
    var _flickStack = [];
    function reelPos(anchor) {
      var sc = reelScrollerOf(anchor);
      return sc ? sc.scrollTop : (window.scrollY || 0);
    }
    function reelPosTo(anchor, top) {
      var sc = reelScrollerOf(anchor);
      if (sc) { try { sc.scrollTo({ top: top, behavior: 'smooth' }); } catch (e) { sc.scrollTop = top; } }
      else { try { window.scrollTo({ top: top, behavior: 'smooth' }); } catch (e) { window.scrollTo(0, top); } }
    }

    function screenGo(dir) {
      var blocks = reelBlocks();
      if (!blocks.length) return;
      var i, r, cand = null;
      var vt = reelViewTop(blocks[0]), vb = reelViewBottom(blocks[0]);
      var fold = vb - FOLD;                       // where "seen" honestly ends
      var stride = (vb - vt) - LINE - FOLD;       // one screenful, overlap included
      if (dir < 0 && _flickStack.length) {
        reelPosTo(blocks[0], _flickStack.pop());
        return;
      }
      if (dir > 0) _flickStack.push(reelPos(blocks[0]));
      if (dir > 0) {
        for (i = 0; i < blocks.length; i++) {
          r = blocks[i].getBoundingClientRect();
          if (r.bottom > fold) { cand = blocks[i]; break; }
        }
        if (!cand) return;
        r = cand.getBoundingClientRect();
        if (r.top < vt + LINE + TOL)              // over-tall block: page inside it
          reelScrollBy(cand, stride);
        else
          reelScrollBy(cand, r.top - vt -
                             (parseFloat(getComputedStyle(cand).scrollMarginTop) || 62));
      } else {
        /* BACK is forward's mirror in construction, not in edge: step a
           screenful up and land a block AT THE BAR. Bottom-aligning parked
           the viewport over a short section's empty tail — a big white
           nothing (Michel, 2026-08-16). Top-aligning cannot: there is
           always a block at the line. */
        var anchor = vb;                          // top of the block at/below the line
        for (i = 0; i < blocks.length; i++) {
          r = blocks[i].getBoundingClientRect();
          if (r.top >= vt + LINE - TOL) { anchor = r.top; break; }
        }
        var jEl = null, hasAbove = false;
        for (i = 0; i < blocks.length; i++) {
          r = blocks[i].getBoundingClientRect();
          if (r.top >= vt + LINE - TOL) break;    // reached the line — done
          hasAbove = true;
          if (anchor - r.top <= stride + TOL) { jEl = blocks[i]; break; }
        }
        if (!hasAbove) return;                    // already at the top
        if (!jEl) { reelScrollBy(blocks[0], -stride); return; }   // over-tall above: page within
        reelScrollBy(jEl, jEl.getBoundingClientRect().top - vt -
                          (parseFloat(getComputedStyle(jEl).scrollMarginTop) || 62));
      }
    }

    /* Reel keys: Esc exits; ↑/↓ block by block; ←/→ (and PageUp/Down)
       section by section. Free scrolling still works — proximity snapping
       only settles near a boundary instead of trapping the thumb. */
    document.addEventListener('keydown', function(e){
      if (!body.classList.contains('lc-reel-active')) return;
      if (e.key === 'Escape') { exitReel(); e.preventDefault(); return; }
      /* a learner typing in a cell, a prompt or an editor is not paging */
      var t = e.target;
      if (t && (t.tagName === 'TEXTAREA' || t.tagName === 'INPUT' || t.tagName === 'SELECT' || t.isContentEditable)) return;
      if (e.key === 'ArrowDown') { blockGo(1); e.preventDefault(); }
      else if (e.key === 'ArrowUp') { blockGo(-1); e.preventDefault(); }
      else if (e.key === ' ') { screenGo(e.shiftKey ? -1 : 1); e.preventDefault(); }   // the flick, for keyboards
      else if (e.key === 'ArrowRight' || e.key === 'PageDown') { sectionGo(1); e.preventDefault(); }
      else if (e.key === 'ArrowLeft' || e.key === 'PageUp') { sectionGo(-1); e.preventDefault(); }
    });

    /* the « » in the bar: the visible half of the horizontal gesture */
    document.querySelectorAll('.lc-reel-sec').forEach(function (b) {
      b.addEventListener('click', function () { sectionGo(+b.getAttribute('data-sec')); });
    });

    /* ── the horizontal SWIPE — with a strict no-theft rule ──────────────
       A horizontal drag over a grid is a table scroll, over a canvas a map
       pan or a 3D orbit, over a wide fence a code scroll. Those surfaces
       own their gesture; the reel only takes swipes on neutral ground. */
    var SWIPE_GUARD = WIDGET_SEL + ', pre, canvas, video, .lc-map, .lc-chart';
    var _sw = null;
    document.addEventListener('touchstart', function (e) {
      if (!body.classList.contains('lc-reel-active')) { _sw = null; return; }
      var t0 = e.touches && e.touches[0];
      if (!t0) { _sw = null; return; }
      var el = e.target;
      _sw = { x: t0.clientX, y: t0.clientY,
              guarded: !!(el && el.closest && el.closest(SWIPE_GUARD)),
              trail: [{ t: performance.now(), y: t0.clientY }] };
    }, { capture: true, passive: true });
    /* the trail is how release SPEED is known: the last ~140ms of thumb
       travel, kept short so a long slow drag ending in a snap of the wrist
       still reads as the flick it ended as */
    document.addEventListener('touchmove', function (e) {
      if (!_sw || _sw.guarded) return;
      var t = e.touches && e.touches[0];
      if (!t) return;
      _sw.trail.push({ t: performance.now(), y: t.clientY });
      if (_sw.trail.length > 6) _sw.trail.shift();
    }, { capture: true, passive: true });
    document.addEventListener('touchend', function (e) {
      if (!_sw || _sw.guarded || !body.classList.contains('lc-reel-active')) { _sw = null; return; }
      var t1 = e.changedTouches && e.changedTouches[0];
      if (!t1) { _sw = null; return; }
      var dx = t1.clientX - _sw.x, dy = t1.clientY - _sw.y;
      var trail = _sw.trail;
      _sw = null;
      /* decisive and horizontal → the coarse axis */
      if (Math.abs(dx) >= 60 && Math.abs(dx) > 1.5 * Math.abs(dy)) {
        sectionGo(dx < 0 ? 1 : -1);
        return;
      }
      /* ── the vertical FLICK (Michel, 2026-08-16: "Flick") ──────────────
         Velocity is the intent CSS cannot read: fast at release = advance
         exactly ONE block (the same blockGo the ↓ key drives — the smooth
         programmatic scroll overrides the native fling); slow at release =
         a reading drag, and the reel does nothing at all. */
      var now = performance.now();
      var base = null;
      for (var i = 0; i < trail.length; i++)
        if (now - trail[i].t <= 140) { base = trail[i]; break; }
      if (!base) base = trail[0];
      var dt = now - base.t;
      if (dt < 1) return;
      var v = (t1.clientY - base.y) / dt;          // px per ms, up = negative
      if (Math.abs(v) < 0.6) return;               // a drag, not a flick
      screenGo(v < 0 ? 1 : -1);
    }, { capture: true, passive: true });
    /* browser Back exits the reel (consumes the entry pushed on enter) */
    window.addEventListener('popstate', function(){
      if (body.classList.contains('lc-reel-active')) exitReel();
    });
    /* visible ‹ Back in the reel bar — navigate to the previous page (distinct
       from scroll-up, which only moves between sections); if there's nowhere
       to go back to, just exit the reel */
    var reelBack = document.querySelector('.lc-reel-back');
    if (reelBack) reelBack.addEventListener('click', function(e){
      e.preventDefault();
      if (history.length > 1) history.back();
      else exitReel();
    });
    /* keep the sticky bar's position counter live as the reel scrolls */
    var _reelTick = false;
    /* CAPTURE ON THE DOCUMENT, not on main: an RT render's sections live in
       the nested .lc-run, which is the element that actually scrolls — the
       counter froze at 1/N on every course page (scroll does not bubble). */
    document.addEventListener('scroll', function(){
      if (!body.classList.contains('lc-reel-active') || _reelTick) return;
      _reelTick = true;
      requestAnimationFrame(function(){
        _reelTick = false;
        syncReelBar();          // title AND counter follow the scroll
      });
    }, { capture: true, passive: true });
    /* Reel is "sticky": while active, internal navigations carry ?reel=1
       forward so the experience continues across pages (tap a card → the next
       page opens as a reel). Skips external links, downloads, new-tab clicks
       and in-page #anchors. Capture phase so it wins over other link handlers. */
    document.addEventListener('click', function(e){
      if (!body.classList.contains('lc-reel-active')) return;
      if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button) return;
      var a = e.target.closest && e.target.closest('a[href]');
      if (!a || a.target === '_blank' || a.hasAttribute('download')) return;
      var raw = a.getAttribute('href') || '';
      if (!raw || raw.charAt(0) === '#') return;
      var url;
      try { url = new URL(a.href, location.href); } catch (err) { return; }
      if (url.origin !== location.origin) return;
      if (url.searchParams.get('reel') === '1') return;
      url.searchParams.set('reel', '1');
      e.preventDefault();
      location.href = url.pathname + url.search + url.hash;
    }, true);

    try {
      var params = new URL(location.href).searchParams;
      if (params.has('notes') && params.get('notes') !== '0' && params.get('notes') !== 'false') {
        body.classList.add('lc-notes-on');
      }
      if (params.has('slides')) {
        var startN = parseInt(params.get('slides'), 10);
        if (!isNaN(startN) && startN >= 0 && startN < slides.length) current = startN;
        setTimeout(enter, 0);
      }
      if (params.has('reel') && params.get('reel') !== '0' && params.get('reel') !== 'false') {
        setTimeout(function(){ enterReel(true); }, 0);
      }
    } catch (e) {}

    function toggleNotes() {
      var on = body.classList.toggle('lc-notes-on');
      try {
        var url = new URL(location.href);
        if (on) url.searchParams.set('notes', '1');
        else url.searchParams.delete('notes');
        history.replaceState(null, '', url.toString().replace(/\?$/, ''));
        refreshShareIfOpen();
      } catch (e) {}
    }
  }

  /* A link/element marked slides="true" opens its TARGET as a deck: append
     ?slides=0 so the destination page auto-enters slide mode on load. Runs on
     every page (even one with no deck of its own), so a hub can launch a node. */
  function rewriteSlideLinks() {
    var links = document.querySelectorAll('a[slides="true"], [slides="true"] a[href]');
    Array.prototype.forEach.call(links, function (a) {
      var href = a.getAttribute('href') || '';
      if (!href || href.charAt(0) === '#' || /^[a-z][a-z0-9+.-]*:/i.test(href)) return; // anchor / external scheme
      if (/[?&]slides=/.test(href)) return;                                              // already set
      var hash = '', hi = href.indexOf('#');
      if (hi >= 0) { hash = href.slice(hi); href = href.slice(0, hi); }
      a.setAttribute('href', href + (href.indexOf('?') >= 0 ? '&' : '?') + 'slides=0' + hash);
    });
  }
  function _lcSlidesBoot() { rewriteSlideLinks(); setTimeout(init, 0); }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', _lcSlidesBoot);
  } else {
    _lcSlidesBoot();
  }
})();
</script>
{% endif %}
