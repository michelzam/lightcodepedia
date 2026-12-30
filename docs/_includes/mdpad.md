{%- comment -%}
Mdpad — a live Markdown scratchpad: read the rendered result on the LEFT,
type the source on the RIGHT, updating on every keystroke. Seed it with a fenced
markdown block; the IAL upgrades it in place (P8), and rendering reuses
the shared marked loader from core (P9). No JS in the content (P5).

Usage:
  ````markdown
  ## Hello!
  **Bold** and *italic*, a [link](/), and a list:
  - one
  - two
  ````
  {: .mdpad rows="14" }

IAL knobs:
  rows="14"   editor height in text rows (default 12)
  save="true" show a 💾 Save button that commits straight to the source file
  save="cv.md"
              the two-repo contract: the fence is the AUTHOR's seed, the
              learner's saved copy lives in their OWN bench — relative =
              beside the lesson (the page's folder, FULL course path, so two
              courses in one bench never collide), "/my/cv.md" = bench root
              for files that outlive one lesson
              (the repo they connected at join). On load the bench copy —
              when it exists — replaces the seed; 💾 commits back to it;
              ↺ restores the seed (their file survives until they 💾 over
              it). The author can republish the page forever: seed and
              saved copy are different files in different repos, so
              nothing ever collides.
  piano="true"   consecutive blocks banded in two shades of the source pane, the
              caret's block in a third — the "piano"
  folded="true" the pad opens folded — the screen alone, ✎ brings the editor
              (and its 💾 / 🕘 bar, hidden while folded)
  numbers="true" a line number per source line in a gutter (wrapped lines keep one);
              a decoration's line also wears its component's icon there (🛢️ ▦ ☷)
  replay="1.5"  seconds per frame when 🎞 Replay plays the saved versions (default 1.5);
              the button sits at the head of 🕘 Versions, and any row of that
              list, clicked, shows that version the same way — read-only
  comment="true"
              💾 Save… asks for one line — what you just did — before it writes;
              the line is the version's name in 🕘 Versions (a diary, not
              "✍️ pad" ×12). Empty line = nothing written. Default off: one click.
  decorations="true"
              the preview renders the page the way the site does: block
              decorations ({: .red} under a paragraph, {: .pitch} under a
              yaml fence…) apply, and component fences come alive — a
              learner's résumé can carry a pitch, cards, a chart. Same
              pipeline as the runner. Debounced, not per keystroke: a
              component rebuilds, a word does not.
  tools="load, a11y:on, focus:on, …, avatar:<agent id>"
              🧰 the lower panel (the lab, and a course whose vault carries
              _plugins/metrics.md — never pedia alone): a LIST, never a boolean —
              the page designer offers the tools, the learner ticks the ones
              to show (Michel, 2026-11-08). One discreet 🧰 button in the bar
              opens a dropdown with a checkbox per listed tool, in the list's
              order; a ticked tool shows its section under the pad, several
              at once, the ticks remembered in this browser; "name:on"
              pre-ticks; "avatar:<id>" lists an agent declared anywhere on
              the page — its panel moves under the pad when ticked and is
              bound to the pad if the designer left it unbound; ↻ in the
              menu redraws the open ones; pep8 or mypy listed turns the line
              numbers on. Tools: versions (🕘, needs save=), load (📐, from the
              source, now and per saved version), a11y (♿ over the preview),
              rhythm (🔁 the saves, needs save=), focus (🎯 the learner's
              sentence), struggle 🧗, flow 🎮, dora 📦, retention 🧠 (the bench
              record's history and stamps, need a bench), pep8 🛁 and mypy 🩺
              (over the source's python fences). Own numbers, own trend, no
              bands.
  id="..."    optional — names the pad for X-ray
  (always)       the source is painted: a fence and its body muted, a {: … }
                 decoration on a lighter band — class, #id and knobs in their
                 own colours — headings, links, emphasis; keystrokes patch the
                 mirror in place so ⌘Z stays whole (Michel, 2026-10-08)
  (decorations)  the preview's model is what the text declares: a dataset
                 the pad no longer writes leaves the registry with the render,
                 and a wire (source= master= bound= target=) to an id the page
                 does not have is drawn broken — dashed frame, one chip,
                 data-lc-broken on the pad (Michel, 2026-10-08)
  ✎ Hide / Edit  one small button on every pad folds the editor away so the
                 preview takes the whole width, and brings it back
                 (Michel, 2026-10-09, on the phone); pad.fold()/unfold()
  layout=        where the source stands against its preview: beside (the
                 DEFAULT, left/right), below (the preview above the source —
                 a landscape document that half a pane would squeeze; "rows",
                 the first spelling, still reads), behind (one face at a time,
                 the result in front, ✎ brings the source — a phone's way)
  mypy="true"    Dr. mypy (lite) reads every python fence: a def without its
                 hints, a return or a literal argument against them, marked ⚠
                 on its line in mypy's words ("loose": hints checked, missing
                 ones forgiven). pycheck.md holds the checker.

Auto-included by docs/_layouts/default.html.
{%- endcomment -%}

<style>
.lc-mdpad { display: flex; gap: 0.75em; margin: 1em 0; min-height: 220px; position: relative; }
/* ✎ FOLD — the editor tucks away and the preview takes the whole width
   (Michel, 2026-10-09, on the phone); the same button brings it back */
.lc-mdpad-pills { position: absolute; top: 0.4em; right: 0.45em; z-index: 3; display: flex; gap: 0.3em; align-items: center; }
/* small icon pills, half-transparent: the text under them stays readable (Michel, 2026-10-11) */
.lc-mdpad-pills > button { font: inherit; font-size: 0.72em; line-height: 1; height: 1.9em; min-width: 1.9em; padding: 0 0.45em;
  display: inline-flex; align-items: center; justify-content: center; border-radius: 999px;
  border: 1px solid rgba(160, 170, 185, 0.55); background: rgba(255, 255, 255, 0.42); color: #444; cursor: pointer;
  -webkit-backdrop-filter: blur(2px); backdrop-filter: blur(2px); opacity: 0.75; transition: opacity 0.15s, background 0.15s; }
.lc-mdpad-pills > button:hover, .lc-mdpad-pills > button:focus-visible { opacity: 1; background: rgba(255, 255, 255, 0.85); }
/* 🔍 only while the caret is in the editor; ? while the pad is hovered or worked in */
.lc-mdpad-pills > .lc-mdpad-findbtn, .lc-mdpad-pills > .lc-mdpad-helpbtn { display: none; }
.lc-mdpad:focus-within .lc-mdpad-pills > .lc-mdpad-findbtn { display: inline-flex; }
.lc-mdpad:hover .lc-mdpad-pills > .lc-mdpad-helpbtn, .lc-mdpad:focus-within .lc-mdpad-pills > .lc-mdpad-helpbtn { display: inline-flex; }
/* a folded pad has no editor to explain: 🔍 and ? go with it (Michel, 2026-10-18) */
.lc-mdpad.lc-mdpad-folded .lc-mdpad-pills > .lc-mdpad-findbtn, .lc-mdpad.lc-mdpad-folded .lc-mdpad-pills > .lc-mdpad-helpbtn { display: none !important; }
/* folded, the ✎ pill sits where the app title's own buttons end (🔄, ✓): the title keeps
   clear of it, or the pill eats the tap (caught 2026-10-20 by the walk log's reconcile) */
.lc-mdpad.lc-mdpad-folded .lc-mdpad-apphead { padding-right: 3em; }
.lc-mdpad-ghost { position: absolute; left: 0.6em; right: 0.6em; height: 0; border-top: 1.5px dashed rgba(100, 116, 139, 0.55);
  pointer-events: none; z-index: 2; }
.lc-mdpad-ghost span { position: absolute; right: 0; top: -0.75em; font-size: 0.72em; padding: 0.05em 0.5em; border-radius: 999px;
  background: rgba(241, 245, 249, 0.85); color: #475569; border: 1px solid rgba(148, 163, 184, 0.5); }
.lc-mdpad-comp { position: fixed; z-index: 2147483000; min-width: 15em; max-width: 26em; max-height: 15em; overflow: auto;
  border-radius: 8px; background: rgba(248, 250, 252, 0.97); border: 1px solid #c4c9d4; box-shadow: 0 6px 20px rgba(0,0,0,0.22);
  font-size: 0.8em; padding: 0.2em 0; color: #333; }
.lc-mdpad-comp .o { display: flex; gap: 0.5em; align-items: baseline; padding: 0.2em 0.6em; cursor: pointer; white-space: nowrap; }
.lc-mdpad-comp .o.on { background: #dbeafe; }
.lc-mdpad-comp .i { flex: 0 0 1.3em; text-align: center; }
.lc-mdpad-comp .l { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-weight: 600; }
.lc-mdpad-comp .d { color: #777; overflow: hidden; text-overflow: ellipsis; }
.lc-mdpad-help { position: absolute; top: 2.3em; right: 0.45em; z-index: 5; max-width: 26em; padding: 0.6em 0.8em;
  border-radius: 10px; background: rgba(248, 250, 252, 0.94); border: 1px solid #c4c9d4; box-shadow: 0 6px 22px rgba(0,0,0,0.18);
  font-size: 0.8em; line-height: 1.45; color: #333; }
.lc-mdpad-help b { display: block; margin-bottom: 0.35em; }
.lc-mdpad-help .r { display: flex; gap: 0.55em; padding: 0.12em 0; }
.lc-mdpad-help .i { flex: 0 0 1.4em; text-align: center; }
.lc-mdpad.lc-mdpad-folded > .lc-mdpad-src, .lc-mdpad.lc-mdpad-folded > .lc-mdpad-diff { display: none !important; }
/* ↔ the splitter in the gap between preview and editor */
.lc-mdpad-split { position: absolute; top: 0; bottom: 0; cursor: col-resize; z-index: 2; touch-action: none;
  display: flex; align-items: center; justify-content: center; }
.lc-mdpad-split::before { content: ""; width: 4px; height: 3.2em; border-radius: 3px; background: #c4c9d4; }
.lc-mdpad-split[hidden] { display: none; }
/* 🔍 the finder: floats over the editor's top, semi-transparent like the tip */
.lc-mdpad-find { position: absolute; top: 2.1em; right: 0.8em; z-index: 4; display: flex; align-items: center; gap: 0.3em;
  padding: 0.25em 0.4em; border-radius: 8px; background: rgba(248,250,252,0.86); border: 1px solid #c4c9d4;
  box-shadow: 0 4px 14px rgba(0,0,0,0.18); font-size: 0.8em; color: #333; }
.lc-mdpad-find input { width: 11em; font: inherit; border: 1px solid #c4c9d4; border-radius: 5px; padding: 0.15em 0.4em; background: #fff; }
.lc-mdpad-find.none input { border-color: #e06c75; }
.lc-mdpad-find .n { min-width: 2.6em; text-align: center; color: #666; font-variant-numeric: tabular-nums; }
.lc-mdpad-find button { font: inherit; border: 1px solid #c4c9d4; background: #fff; border-radius: 5px; padding: 0.05em 0.45em; cursor: pointer; }
.lc-mdpad-piano .ln.md-flash { animation: lcMdFlash 0.9s ease-out; }
@keyframes lcMdFlash { from { background: rgba(250, 204, 21, 0.45); } to { background: transparent; } }
.lc-mdpad[data-lc-cmd] .lc-mdpad-in { cursor: pointer; }
.lc-mdpad-rename .from { font-family: ui-monospace, monospace; color: #b4232f; }
.lc-mdpad-rename .n { min-width: 4em; white-space: nowrap; }
.lc-mdpad-piano .md-find { background: rgba(250, 204, 21, 0.28); border-radius: 2px; }
.lc-mdpad-piano .md-find-at { background: rgba(250, 204, 21, 0.75); box-shadow: 0 0 0 1px #facc15; color: #111; }   /* its own display:flex must not beat [hidden] */
.lc-mdpad-split:hover::before, .lc-mdpad[data-lc-splitting] .lc-mdpad-split::before { background: #0066cc; }
.lc-mdpad.lc-mdpad-folded > .lc-mdpad-out { flex: 1 1 auto !important; }
/* the gutter's label: what a decoration makes */
.lc-mdpad-tip { position: absolute; z-index: 4; pointer-events: none; padding: 0.2em 0.6em; border-radius: 6px;
  background: rgba(248, 250, 252, 0.72); color: #1e293b; backdrop-filter: blur(2px); font-size: 0.8em; font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  box-shadow: 0 2px 8px rgba(0,0,0,0.25); white-space: nowrap; }
/* ↕ the grip under the pad: drag to resize, for this visit only */
.lc-mdpad-grip { position: absolute; left: 0; right: 0; bottom: -0.75em; height: 0.75em; cursor: ns-resize;
  touch-action: none; z-index: 2; display: flex; align-items: center; justify-content: center; }
.lc-mdpad-grip::before { content: ""; width: 3.2em; height: 4px; border-radius: 3px; background: #c4c9d4; }
.lc-mdpad-grip:hover::before, .lc-mdpad[data-lc-resizing] .lc-mdpad-grip::before { background: #0066cc; }
/* a dragged height wins over rows=: both panes may shrink below their content and scroll */
.lc-mdpad[style*="height"] > .lc-mdpad-out, .lc-mdpad[style*="height"] > .lc-mdpad-src,
.lc-mdpad[style*="height"] .lc-mdpad-in { min-height: 0; }
.lc-mdpad[style*="height"] .lc-mdpad-in { height: auto; align-self: stretch; }
.lc-mdpad-in {
  flex: 1; min-width: 0; resize: vertical;
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 0.85em; line-height: 1.5; padding: 0.8em;
  border: 1px solid #d0d0d0; border-radius: 6px;
  background: #1e1e2e; color: #cdd6f4;
}
/* a picture fits the preview (Michel, 2026-10-29: "Fern is not autosized") */
.lc-mdpad-out img { max-width: 100%; height: auto; }
.lc-mdpad-out {
  flex: 1; min-width: 0; padding: 0.8em; overflow: auto;
  border: 1px solid #d0d0d0; border-radius: 6px;
  background: #fafafa; font-size: 0.95em;
}
/* an APP SCREEN: a pad that is both saved to the bench and decorated is a
   page of the learner's own app, so its preview wears app chrome — a title
   bar mirroring the page's own # line — instead of a bare rendering */
.lc-mdpad-app { padding: 0; border-radius: 12px; border: 1px solid #c7cdd6;
  box-shadow: 0 6px 18px rgba(15, 23, 42, 0.10); background: #fff; display: flex; flex-direction: column; }
.lc-mdpad-apphead { display: flex; align-items: center; gap: 0.5em; padding: 0.5em 0.9em;
  background: #1e293b; color: #f8fafc; font-weight: 600; font-size: 0.9em;
  border-radius: 12px 12px 0 0; letter-spacing: 0.01em; }
.lc-mdpad-apphead .lc-mdpad-appdots { display: inline-flex; gap: 4px; margin-right: 0.2em; }
.lc-mdpad-apphead .lc-mdpad-appdots i { width: 8px; height: 8px; border-radius: 50%; background: #64748b; display: inline-block; }
.lc-mdpad-appbody { padding: 0.8em; overflow: auto; flex: 1; }
/* the app's bar stays, its body scrolls (Michel, 2026-10-25) */
.lc-mdpad-app { max-height: 80vh; }
.lc-mdpad[style*="height"] > .lc-mdpad-app { max-height: none; }   /* the grip's height wins over the app screen's cap */
.lc-mdpad-app .lc-mdpad-appbody { min-height: 0; }
/* phones: preview first, then the source under it — same order as wide */
@media (max-width: 640px) { .lc-mdpad { flex-direction: column; } }
/* layout="below" (or "rows"): the same stacking on every screen, for a landscape document */
.lc-mdpad.lc-mdpad-rows { flex-direction: column; }
/* layout="behind": one face at a time — the result in front, ✎ brings the source */
.lc-mdpad.lc-mdpad-srcfront > .lc-mdpad-out { display: none !important; }
.lc-mdpad.lc-mdpad-srcfront > .lc-mdpad-src { flex: 1 1 auto !important; }
.lc-mdpad-bar[hidden] { display: none; }
.lc-mdpad-bar { margin: -0.4em 0 1em; display: flex; justify-content: flex-end; gap: 0.5em; align-items: center; }
.lc-mdpad-mine { margin-right: auto; font-size: 0.78em; color: #2e7d32; }
.lc-mdpad-reset { font: inherit; font-size: 0.85em; padding: 0.35em 0.7em; border-radius: 6px;
  border: 1px solid #bbb; background: #fff; color: #555; cursor: pointer; }
.lc-mdpad-reset:hover { border-color: #888; color: #222; }
/* 🕘 versions — styling for the SHARED panel (lcVersions) in a pad's bar */
.lc-mdpad-bar .lc-ver-btn { font: inherit; font-size: 0.85em; padding: 0.35em 0.7em;
  border-radius: 6px; border: 1px solid #bbb; background: #fff; color: #555; cursor: pointer; }
.lc-mdpad-bar .lc-ver-btn:hover { border-color: #888; color: #222; }
/* an ON/OFF button looks on: pressed = inverted, so the open list reads as a
   state and not as a second click's surprise (Michel, 2026-10-06) */
.lc-mdpad-bar .lc-ver-btn[aria-pressed="true"] { background: #333; border-color: #333; color: #fff; }
.lc-mdpad-bar button:disabled { opacity: 0.45; cursor: default; }
/* 💾 Save… — the one-line box: what did you just do? */
.lc-mdpad-commentbar { display: flex; gap: 0.5em; align-items: center; margin: -0.4em 0 0.8em; font-size: 0.9em; }
.lc-mdpad-commentbar input { flex: 1; min-width: 120px; font: inherit; padding: 0.35em 0.6em; border: 1px solid #bbb; border-radius: 6px; }
.lc-mdpad-commentbar button { font: inherit; font-size: 0.9em; padding: 0.35em 0.7em; border-radius: 6px; border: 1px solid #bbb; background: #fff; color: #444; cursor: pointer; }
.lc-mdpad-commentbar button.lc-mdpad-keep { background: #0066cc; border-color: #0066cc; color: #fff; }
.lc-mdpad-commentbar button:disabled { opacity: 0.45; cursor: default; }
.lc-ver-panel { border: 1px solid #d0d0d0; border-radius: 8px; margin: -0.6em 0 1em;
  background: #fafafa; overflow: hidden; font-size: 0.88em; }
.lc-ver-panel ol { list-style: none; margin: 0; padding: 0; max-height: 220px; overflow: auto; }
.lc-ver-panel li { display: flex; align-items: center; gap: 0.6em; padding: 0.45em 0.9em;
  border-bottom: 1px solid #eee; }
.lc-ver-panel li:last-child { border-bottom: none; }
.lc-ver-panel li.now { background: #eef6ff; }
.lc-ver-panel li.starter { background: #fffbeb; }
.lc-ver-panel li.starter .lc-ver-when { color: #92400e; font-style: italic; }
.lc-ver-when { color: #444; white-space: nowrap; }
/* the name is the row's text, so it reads first and takes the room */
.lc-ver-msg { flex: 1; color: #222; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.lc-ver-panel li.pick { cursor: pointer; }
.lc-ver-panel li.pick:hover { background: #f1f5f9; }
.lc-ver-panel li.selected { background: #dbeafe !important; box-shadow: inset 3px 0 0 #0066cc; }
.lc-ver-head { display: flex; align-items: center; gap: 0.8em; padding: 0.45em 0.9em; border-bottom: 1px solid #e5e7eb; background: #f3f4f6; }
.lc-ver-head .lc-ver-play { font: inherit; font-size: 0.9em; padding: 0.3em 0.7em; border-radius: 6px; border: 1px solid #bbb; background: #fff; color: #444; cursor: pointer; }
.lc-ver-head .lc-ver-play:disabled { opacity: 0.6; cursor: default; }
.lc-ver-head .lc-mdpad-reset { margin-left: auto; }   /* ↺ at the head of the history, on the right */
.lc-ver-hint { color: var(--lc-ink-mute, #616161); font-size: 0.85em; }
.lc-ver-sha { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; color: #94a3b8; font-size: 0.85em; }
.lc-ver-panel button { font: inherit; font-size: 0.85em; padding: 0.2em 0.6em; border-radius: 5px;
  border: 1px solid #cbd5e1; background: #fff; color: #334155; cursor: pointer; }
.lc-ver-panel button:hover { border-color: #0066cc; color: #0066cc; }
.lc-ver-diff { margin: 0; padding: 0.7em 0.9em; background: #fff; border-top: 1px solid #eee;
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.82em;
  line-height: 1.5; white-space: pre-wrap; overflow: auto; max-height: 260px; }
.lc-ver-diff .add { background: #dcfce7; color: #166534; display: block; }
.lc-ver-diff .del { background: #fee2e2; color: #991b1b; display: block; }
.lc-ver-diff .same { color: #64748b; display: block; }
.lc-mdpad-save { font: inherit; font-size: 0.85em; padding: 0.35em 1em; border-radius: 6px;
  border: 1px solid #0066cc; background: #0066cc; color: #fff; cursor: pointer; }
.lc-mdpad-save:hover:not(:disabled) { background: #0052a3; }
.lc-mdpad-save:disabled { opacity: 0.45; cursor: default; }
/* FOCUS — the caret's block, pulsed in the preview (Michel, 2026-10-05: "help
   students see where to focus when they make a change", as the page editor does) */
.lc-mdpad-out .lc-mdpad-focus { animation: lc-mdpad-pulse 1.4s ease-out; border-radius: 4px; }
/* a wire to nothing: the block wears a dashed frame that names the missing id */
.lc-mdpad-out .lc-mdpad-broken { outline: 2px dashed #c62828; outline-offset: 4px; border-radius: 4px; }
.lc-mdpad-out .lc-mdpad-broken::before { content: "🔌 " attr(data-lc-broken) " — no such id on this page"; display: block; color: #c62828; font-size: .8em; font-family: ui-sans-serif, system-ui, sans-serif; margin-bottom: .35em; }
.lc-mdpad-wires { color: #c62828; font-size: .85em; margin: 0 0 .6em; }
/* one container per block of the text: invisible to the layout */
.lc-pad-blk { display: contents; }
/* the preview is catching up with the typing */
.lc-mdpad[data-lc-busy] .lc-mdpad-out { position: relative; }
/* its own small white disc: readable on a white page AND on the app's dark
   title bar (Michel, 2026-10-16: "when the title is black the sign is not visible") */
.lc-mdpad[data-lc-busy] .lc-mdpad-out::after { content: "⟳"; position: absolute; top: .4em; right: .5em; z-index: 5;
  width: 1.5em; height: 1.5em; line-height: 1.5em; text-align: center; border-radius: 50%;
  background: #fff; color: #0066cc; box-shadow: 0 1px 4px rgba(0,0,0,.35); font-size: .85em;
  animation: lc-pad-spin 1s linear infinite; pointer-events: none; }
@keyframes lc-pad-spin { to { transform: rotate(360deg); } }
@media (prefers-reduced-motion: reduce) { .lc-mdpad[data-lc-busy] .lc-mdpad-out::after { animation: none; } }
/* ⚠️ an error's line: a red tint, ⚠ in the gutter, the message under the pad */
.lc-mdpad-piano .ln.err { background: rgba(243, 139, 168, 0.16); box-shadow: inset 0 -2px 0 rgba(243, 139, 168, 0.7); }
.lc-mdpad-src[data-numbers] .lc-mdpad-piano .ln.err::before { content: "⚠ " attr(data-n); color: #f38ba8; }
/* the words: under the line the caret is on, a small label over the next
   line — never on the code itself, never in a column of their own */
.lc-mdpad-piano .ln.err.here::after { content: "⚠ " attr(data-err); position: absolute; left: 0; top: 100%; z-index: 4;
  max-width: 90%; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
  font-family: ui-sans-serif, system-ui, sans-serif; font-size: .78em; line-height: 1.5;
  background: #45273a; color: #f5c2d0; border-radius: 4px; padding: 0 .5em; pointer-events: none; }
.lc-mdpad-src[data-numbers] .lc-mdpad-piano .ln.err.here[data-ic]::after { content: "⚠ " attr(data-err); left: 0; width: auto; transform: none; }
/* the same words for a screen reader — never a column of their own */
.lc-mdpad-errs { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; }
@keyframes lc-mdpad-pulse {
  0%   { background: #dbeafe; box-shadow: 0 0 0 4px #dbeafe; }
  100% { background: transparent; box-shadow: 0 0 0 4px transparent; }
}
@media (prefers-reduced-motion: reduce) {
  .lc-mdpad-out .lc-mdpad-focus { animation: none; box-shadow: 0 0 0 3px #bfdbfe; }
}
/* PIANO + NUMBERS — a backdrop behind the source mirrors it line for line:
   consecutive blocks banded in two shades of the dark pane, the caret's block
   in a third; a gutter with one number per source line (wrapped lines keep
   theirs). The textarea goes transparent over it. */
.lc-mdpad-src { flex: 1; min-width: 0; position: relative; display: flex; }
.lc-mdpad-src .lc-mdpad-in { flex: 1; min-width: 0; background: transparent; position: relative; z-index: 1; color: transparent; caret-color: #cdd6f4; }
.lc-mdpad-src .lc-mdpad-in::selection { background: rgba(137, 180, 250, 0.35); color: transparent; }
/* the painted source: a fence and its body muted, a decoration on its own
   lighter band — the class, the #id and each knob in their colours */
.lc-mdpad-piano .ln { color: #cdd6f4; }
/* the token colours (.md-h, .md-ial …) live with the painter, in widgets.md */
.lc-mdpad-src[data-numbers] .lc-mdpad-in { padding-left: 4.4em; }
.lc-mdpad-piano { position: absolute; inset: 0; overflow: hidden; pointer-events: none; z-index: 0;
  box-sizing: border-box; background: #1e1e2e; border: 1px solid transparent; border-radius: 6px;
  white-space: pre-wrap; overflow-wrap: break-word; word-break: normal; }
.lc-mdpad-piano .k1 { background: #26263a; }
.lc-mdpad-piano .now { background: #30304c; box-shadow: inset 3px 0 0 #89b4fa; }
/* with a gutter, the current block's bar moves into it, clear of the first letters */
.lc-mdpad-src[data-numbers] .lc-mdpad-piano .now { box-shadow: none; }
.lc-mdpad-piano[data-plain] .k1 { background: transparent; }
.lc-mdpad-piano[data-plain] .now { background: transparent; box-shadow: none; }
.lc-mdpad-piano .ln { position: relative; }
/* the id under the caret, everywhere it is wired */
.lc-mdpad-piano .md-wire { background: rgba(249, 226, 175, 0.22); box-shadow: 0 0 0 1px rgba(249, 226, 175, 0.55); border-radius: 3px; }
/* the gutter: a grayer column so numbers never read as text (Michel, 2026-10-05) —
   painted as the pane's background, so it stays put while the text scrolls; each
   row's cell then carries the piano into the gutter in its own grayer shades.
   2026-10-10 (Michel): the block's shade fills the WHOLE gutter for its height,
   to the pane's left edge; the current block's blue bar is drawn in the gutter,
   just left of the text, never over the first letters; the icons sit centred in
   a column of their own, an emoji and a glyph (▦ ☷) brought to one size. The
   pseudo-elements keep the line's font size, so every offset is in its units. */
.lc-mdpad-src[data-numbers] .lc-mdpad-piano { background:
  linear-gradient(90deg, #2a2a38 0, #2a2a38 4em, #1e1e2e 4em); }
.lc-mdpad-src[data-numbers] .lc-mdpad-piano .ln::before {
  content: attr(data-n); position: absolute; left: -4.4em; top: 0; bottom: 0; width: 4.4em; box-sizing: border-box;
  text-align: right; padding-right: 0.95em; color: #6c7086; line-height: inherit; font-variant-numeric: tabular-nums;
  background: linear-gradient(90deg, transparent 4em, #3c3c50 4em, #3c3c50 calc(4em + 1px), transparent calc(4em + 1px)); }
.lc-mdpad-src[data-numbers] .lc-mdpad-piano .k1 .ln::before { background-color: #30303f; }
.lc-mdpad-src[data-numbers] .lc-mdpad-piano .now .ln::before { background: #3a3a54
  linear-gradient(90deg, transparent 3.85em, #89b4fa 3.85em, #89b4fa calc(3.85em + 3px), transparent calc(3.85em + 3px)); }
.lc-mdpad-src[data-numbers] .lc-mdpad-piano .ln.here::before { color: #cdd6f4; }
.lc-mdpad-src[data-numbers] .lc-mdpad-piano .ln[data-ic]::after {
  content: attr(data-ic); position: absolute; left: -4.25em; top: 0; width: 1.5em; text-align: center;
  line-height: inherit; transform: scale(0.82); }
.lc-mdpad-src[data-numbers] .lc-mdpad-piano .ln[data-ick="g"]::after { transform: scale(1.3); color: #cdd6f4; }
/* ONE BLOCK AT A TIME (edit=, Michel, 2026-12-30): the source pane lists the
   blocks, one line each; the open one is THE pad's editor, seen through a
   window as tall as that block */
.lc-mdpad-src[data-lc-one] { flex-direction: column; min-height: var(--lc-one-h, 18em); background: #1e1e2e; border-radius: 6px; }
.lc-mdpad-list { flex: 1 1 0; min-height: 0; min-width: 0; display: flex; flex-direction: column; }
.lc-mdpad-win { flex: 1 1 auto; min-width: 0; min-height: 0; position: relative; display: flex; }
.lc-mdpad-src[data-lc-one="full"] .lc-mdpad-list > :not(.lc-mdpad-win) { display: none; }
.lc-mdpad-src[data-lc-one]:not([data-lc-one="full"]) > .lc-mdpad-list { overflow: auto; padding: 2.3em .4em .6em; box-sizing: border-box; }
.lc-mdpad-src[data-lc-one]:not([data-lc-one="full"]) > .lc-mdpad-list > * { flex: 0 0 auto; }
.lc-mdpad-src[data-lc-one]:not([data-lc-one="full"]) .lc-mdpad-win { overflow: hidden; height: 0; opacity: 0; margin: 0; }
.lc-mdpad-src[data-lc-one]:not([data-lc-one="full"]) .lc-mdpad-win[data-open] { opacity: 1; margin: 0 0 .4em; border-left: 3px solid #89b4fa; }
.lc-mdpad-src[data-lc-one]:not([data-lc-one="full"]) .lc-mdpad-in { position: absolute; inset: 0; width: 100%; height: 100%; min-height: 0; overflow: hidden; resize: none; border-color: transparent; border-radius: 0; box-sizing: border-box; outline: none; }
.lc-mdpad-src[data-lc-one]:not([data-lc-one="full"]) .lc-mdpad-piano { border-radius: 0; }
.lc-mdpad-src[data-lc-one]:not([data-lc-one="full"]) .lc-mdpad-piano .ln.err.here::after { content: none !important; }
.lc-mdpad-row { display: flex; align-items: center; gap: .15em; border-radius: 6px; color: #cdd6f4; font-size: .85em; border: 1px solid transparent; }
.lc-mdpad-row:hover, .lc-mdpad-row:focus-within { background: #30304c; }
.lc-mdpad-row[data-open] { background: #30304c; border-bottom-left-radius: 0; border-bottom-right-radius: 0; }
.lc-mdpad-row.over { border-color: #89b4fa; }
.lc-mdpad-row.drag { opacity: .45; }
.lc-mdpad-row button { font: inherit; color: inherit; background: none; border: 0; cursor: pointer; border-radius: 5px; padding: .35em .5em; }
.lc-mdpad-row .nm { flex: 1; min-width: 0; text-align: left; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.lc-mdpad-row .nm small { color: #a6adc8; margin-left: .5em; }
.lc-mdpad-row .id { flex: 0 1 auto; max-width: 45%; overflow: hidden; text-overflow: ellipsis; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: .92em; color: #f38ba8; background: none; padding: 0 .3em; }
.lc-mdpad-row .tw { padding: .35em .25em; width: 1.6em; color: #a6adc8; }
/* unfolded, not open: the same lines, to read */
.lc-mdpad-body { position: relative; margin: 0 0 .4em; padding: 0 0 0 .8em; border-left: 3px solid #45475a; color: #cdd6f4; cursor: text;
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.85em; line-height: 1.5; white-space: pre-wrap; overflow-wrap: break-word; }
.lc-mdpad-body[data-still] { cursor: default; }
.lc-mdpad-body .ln { position: relative; min-height: 1.5em; }
.lc-mdpad-src[data-numbers] .lc-mdpad-body { padding-left: 4.4em; }
.lc-mdpad-src[data-numbers] .lc-mdpad-body .ln::before { content: attr(data-n); position: absolute; left: -4.4em; width: 3.45em; text-align: right; color: #7f849c; }
.lc-mdpad-row .nm i { font-style: normal; display: inline-block; width: 1.6em; text-align: center; }
.lc-mdpad-row .hd { cursor: grab; touch-action: none; padding: .35em .3em; color: #a6adc8; user-select: none; }
.lc-mdpad-row .act, .lc-mdpad-row .hd { opacity: 0; }
.lc-mdpad-row:hover .act, .lc-mdpad-row:hover .hd, .lc-mdpad-row:focus-within .act, .lc-mdpad-row:focus-within .hd, .lc-mdpad-row[data-open] .act, .lc-mdpad-row[data-open] .hd { opacity: 1; }
@media (hover: none) { .lc-mdpad-row .act, .lc-mdpad-row .hd { opacity: 1; } }
.lc-mdpad-row button:focus-visible { outline: 2px solid #89b4fa; }
.lc-mdpad-addtop { align-self: flex-start; font: inherit; font-size: .8em; color: #cdd6f4; background: none; border: 1px dashed #7f849c; border-radius: 6px; padding: .1em .7em; margin: 0 0 .3em .3em; cursor: pointer; }
.lc-mdpad-onesay { position: sticky; bottom: 0; margin-top: auto; background: #fef3c7; color: #7c2d12; border-radius: 6px; padding: .35em .7em; font-size: .85em; }
.lc-mdpad-onesay:empty { display: none; }
.lc-mdpad-pills > .lc-mdpad-modebtn { background: #f8fafc; color: #1e293b; opacity: 1; }
.lc-mdpad.lc-mdpad-folded .lc-mdpad-pills > .lc-mdpad-modebtn { display: none; }
/* 🎞 REPLAY — the source pane becomes a diff pane: + green, − red, the
   usual cues; a slider is the cursor; play runs forward, the moonwalk back */
.lc-mdpad-replay, .lc-mdpad-hist { font: inherit; font-size: 0.85em; padding: 0.35em 0.7em; border-radius: 6px;
  border: 1px solid #bbb; background: #fff; color: #555; cursor: pointer; }
.lc-mdpad-replay:hover { border-color: #888; color: #222; }
.lc-mdpad-replay:disabled { opacity: 0.6; cursor: default; }
.lc-mdpad-diff { flex: 1; min-width: 0; margin: 0; padding: 0.8em; overflow: auto; box-sizing: border-box;
  border: 1px solid #d0d0d0; border-radius: 6px; background: #1e1e2e; color: #9399b2;
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.85em; line-height: 1.5; white-space: pre-wrap; }
.lc-mdpad-diff .ln { display: block; position: relative; }
.lc-mdpad-diff .add { background: #1f3b2a; color: #a6e3a1; }
.lc-mdpad-diff .del { background: #3b1f26; color: #f38ba8; }
/* THE SIGNS LIVE IN THE GUTTER (Michel, 2026-10-05): + and − are drawn beside the
   line, never typed into it — select and copy a section, the signs stay behind.
   With numbers="true" the gutter also counts the frame's lines. */
.lc-mdpad-diff { padding-left: 2.6em; background:
  linear-gradient(90deg, #2a2a38 0, #2a2a38 2.1em, #3c3c50 2.1em, #3c3c50 calc(2.1em + 1px), #1e1e2e calc(2.1em + 1px)); }
.lc-mdpad-diff .ln::before { content: attr(data-s); position: absolute; left: -2.6em; top: 0; bottom: 0; width: 2.1em;
  box-sizing: border-box; text-align: right; padding-right: 0.45em; color: #6c7086; }
.lc-mdpad-diff[data-numbers] { padding-left: 4.4em; background:
  linear-gradient(90deg, #2a2a38 0, #2a2a38 3.9em, #3c3c50 3.9em, #3c3c50 calc(3.9em + 1px), #1e1e2e calc(3.9em + 1px)); }
.lc-mdpad-diff[data-numbers] .ln::before { content: attr(data-s) " " attr(data-n); left: -4.4em; width: 3.9em; }
.lc-mdpad-diff[data-numbers] .ln[data-ic]::after { content: attr(data-ic); position: absolute; left: -4.35em; top: 0; width: 1.5em;
  text-align: center; transform: scale(0.82); }
.lc-mdpad-diff[data-numbers] .ln[data-ick="g"]::after { transform: scale(1.3); color: #cdd6f4; }
/* the commit's line, floating on the editor under the change while the versions play */
.lc-mdpad-sub { position: absolute; transform: translate(-50%, 0); max-width: 46%; z-index: 3; pointer-events: none;
  background: rgba(17, 17, 27, 0.62); color: #fff; padding: 0.45em 0.9em; border-radius: 12px; font-size: 0.92em;
  line-height: 1.35; text-align: center; opacity: 0; transition: opacity .35s ease, top .35s ease; box-shadow: 0 4px 14px rgba(0,0,0,0.18); }
.lc-mdpad-sub.on { opacity: 0.88; }
@media (prefers-reduced-motion: reduce) { .lc-mdpad-sub { transition: none; } }
.lc-mdpad-diff .add::before { color: #a6e3a1; }
.lc-mdpad-diff .del::before { color: #f38ba8; }
/* the piano, in the pane and in its gutter */
.lc-mdpad-diff .k1 .ln::before { background: #30303f; }
.lc-mdpad-diff .now .ln::before { background: #3a3a54; }
.lc-mdpad-diff[data-piano] .k1 { background: #26263a; }
.lc-mdpad-diff[data-piano] .now { background: #30304c; box-shadow: inset 3px 0 0 #89b4fa; }
/* word level: inside an edited line, the words that actually differ */
.lc-mdpad-diff .add b { font-weight: inherit; background: #2f6b3f; color: #d9ffd9; border-radius: 3px; }
.lc-mdpad-diff .del b { font-weight: inherit; background: #7a2f3f; color: #ffd9e0; border-radius: 3px; }
/* line by line, during play: removed lines fold away, added lines unfold, one after the other */
.lc-mdpad-diff .fold, .lc-mdpad-diff .unfold { overflow: hidden; transition: max-height .35s ease, opacity .35s ease; transition-delay: var(--d, 0s); max-height: 14em; }
.lc-mdpad-diff .unfold { max-height: 0; opacity: 0; }
.lc-mdpad-diff .unfold.go { max-height: 14em; opacity: 1; }
.lc-mdpad-diff .fold.go { max-height: 0; opacity: 0; }
/* the preview cross-fades: a ghost of the old render fades over the new one */
.lc-mdpad-ghost { position: absolute; pointer-events: none; opacity: 1; transition: opacity .3s ease; z-index: 2; }
.lc-mdpad-ghost.go { opacity: 0; }
@media (prefers-reduced-motion: reduce) {
  .lc-mdpad-diff .fold, .lc-mdpad-diff .unfold, .lc-mdpad-ghost { transition: none; }
}
.lc-mdpad-replaybar { display: flex; gap: 0.6em; align-items: center; margin: -0.4em 0 0.6em; font-size: 0.85em; color: #555; }
.lc-mdpad-replaybar button { font: inherit; padding: 0.3em 0.7em; border-radius: 6px; border: 1px solid #bbb; background: #fff; color: #444; cursor: pointer; }
.lc-mdpad-replaybar button:hover { border-color: #888; color: #222; }
.lc-mdpad-replaybar input[type=range] { flex: 1; min-width: 80px; accent-color: #0066cc; }
.lc-mdpad-replaybar .lc-mdpad-frame { white-space: nowrap; font-variant-numeric: tabular-nums; }
</style>

<script>
(function () {
  if (window._lcMdpadReady) return;
  window._lcMdpadReady = true;

  /* ── BLOCKS: the source as the preview counts it. Split at blank lines;
     a fence runs to its closing fence whatever it holds; a run of IAL lines
     ({: … }) belongs to the block above, as the preview merges it into that
     element. One block = one top-level element in the preview, which is
     what the focus below relies on; a heading is found by its words. */
  function blocksOf(src) {
    var lines = src.split("\n"), blocks = [], cur = null, fence = null;
    for (var i = 0; i < lines.length; i++) {
      var ln = lines[i], t = ln.trim();
      if (fence) {
        cur.end = i;
        if (t.charAt(0) === fence.charAt(0) && /^(`{3,}|~{3,})$/.test(t) && t.length >= fence.length) fence = null;
        continue;
      }
      if (t === "") { cur = null; continue; }
      if (!cur && blocks.length && /^\{:.*\}$/.test(t)) { blocks[blocks.length - 1].end = i; continue; }
      if (!cur) { cur = { start: i, end: i, head: ln }; blocks.push(cur); } else cur.end = i;
      var m = t.match(/^(`{3,}|~{3,})/);
      if (m) fence = m[1];
    }
    return blocks;
  }
  function blockAt(blocks, line) {
    for (var i = 0; i < blocks.length; i++) if (line >= blocks[i].start && line <= blocks[i].end) return i;
    return -1;
  }
  function escHtml(s) { return s.replace(/[&<>]/g, function (c) { return c === "&" ? "&amp;" : c === "<" ? "&lt;" : "&gt;"; }); }
  /* THE COMPONENT'S ICON IN THE GUTTER (Michel, 2026-10-10): a decoration line
     carries its component's emoji beside its number — 🛢️ dataset, ▦ datagrid,
     ☷ form — the icons the x-ray and the editor already show, read from the
     one component model. A class that is no component (.red, #top) gets none. */
  function compIcons() { return window.lcComponentIcons(); }   /* widgets.md */
  var _icons = {};
  /* a text glyph (▦ ☷ ▤) draws smaller than a colour emoji (🛢️ 📈): marked, then scaled up */
  function icGlyph(ic) { return !(ic.codePointAt(0) > 0xFFFF || ic.indexOf("\uFE0F") >= 0); }
  function ialIcon(body) {
    var cls = (body.match(/(?:^|\s)\.([A-Za-z][\w-]*)/) || [])[1];
    return cls ? (_icons[cls.replace(/[-_]/g, "").toLowerCase()] || "") : "";
  }

  function upgradeMdpad(el) {
    if (el.dataset.lcMdpadDone) return;
    el.dataset.lcMdpadDone = "1";
    var seed = (el.querySelector("code") || el).textContent.replace(/\n+$/, "");
    var rows = parseInt(el.getAttribute("rows") || "12", 10);
    var deco = el.getAttribute("decorations") === "true";
    var id = el.id || "";

    var wrap = document.createElement("div");
    wrap.className = "lc-mdpad";
    if (deco) wrap.setAttribute("data-lc-decorations", "1");
    /* source="<file id>": the pad absorbs that file's text, at every upload
       (file.md hands it over; Michel, 2026-11-28) */
    if (el.getAttribute("source")) wrap.setAttribute("data-lc-pad-source", el.getAttribute("source"));
    /* the pad's OWN layout= (Michel, 2026-10-24): where the source stands
       against its preview — beside (the default), below ("rows", the first
       spelling), behind: one face at a time, the result in front */
    var padLayout = (el.getAttribute("layout") || "").trim().toLowerCase();
    if (padLayout === "below" || padLayout === "rows") wrap.classList.add("lc-mdpad-rows");
    var behind = padLayout === "behind";
    if (behind) wrap.classList.add("lc-mdpad-behind");
    if (id) wrap.setAttribute("data-lc-id", id);
    /* a named pad is page data: it publishes {source} as a cell scope, so
       expressions can read what the learner typed — {=cv1.source} in prose,
       in a visible= gate, or handed to an agent through bound="{=…}".
       Debounced: cells recompute in MicroPython, not per keystroke. */
    var _pubT = null;
    function publish(fire) {
      if (!id) return;
      wrap.setAttribute("data-lc-value", JSON.stringify({ source: ta.value }));
      if (fire) {
        try { document.dispatchEvent(new CustomEvent("lc-model-changed")); } catch (e) {}
      }
    }

    var ta = document.createElement("textarea");
    ta.className = "lc-mdpad-in";
    var piano = el.getAttribute("piano") === "true";
    /* an audit tool names lines (Michel, 2026-11-07: "I don't see the gutter
       with line numbers"): with pep8 or mypy among the tools the gutter is on
       unless numbers="false" says otherwise */
    var toolsAttr = el.getAttribute("tools") || "";
    var numbers = el.getAttribute("numbers") === "true" ||
      (el.getAttribute("numbers") !== "false" && !!toolsAttr && toolsAttr !== "false" &&
       (toolsAttr === "true" || /(^|,)\s*(pep8|mypy)\s*(,|$)/.test(toolsAttr)));
    /* mypy="true": Dr. mypy (lite) reads each python fence too, strict as the
       Python course runs it; "loose" skips the untyped-def rule (Michel,
       2026-10-26: "mypy lite capability would be great for the mdpad too") */
    var padMypy = el.getAttribute("mypy") || "";
    if (padMypy === "false") padMypy = "";
    /* doctest="true": each python fence runs its own >>> examples, no main
       block, no testmod() — a failing one wears ⚠ on its >>> line (Michel,
       2026-10-26: "doctest in the gutter") */
    var padDoctest = el.getAttribute("doctest") === "true";
    var src = null, keysEl = null;
    /* the mirror ALWAYS exists now: it carries the colours (2026-10-08);
       the piano's bands and the numbers stay the knobs they were */
    if (true) {
      src = document.createElement("div");
      src.className = "lc-mdpad-src";
      if (numbers) src.setAttribute("data-numbers", "1");
      keysEl = document.createElement("div");
      keysEl.className = "lc-mdpad-piano lc-md-paint";
      keysEl.setAttribute("aria-hidden", "true");
      if (!piano) keysEl.setAttribute("data-plain", "1");
      src.appendChild(keysEl);
      src.appendChild(ta);
    }
    ta.setAttribute("aria-label", "Markdown editor");
    ta.setAttribute("aria-description", "Tab moves to the next thing you can change; Escape then Tab leaves the editor");
    ta.spellcheck = false;
    ta.rows = rows;
    ta.value = seed;

    var out = document.createElement("div");
    out.className = "lc-mdpad-out";
    var body = out, appTitle = null;   /* app chrome, decided once save= is known */

    /* save="true" — commit straight from the pad, no x-ray, no page editor.
       It reuses the SAME commit path the x-ray Keep uses (lcCommitInline), so
       there is one way a block gets written back, not two that drift. The
       button only exists when a save is actually possible: a key, a resolved
       source, and a source that is not read-only. */
    /* save="my/cv.md" — the OTHER save: the page is the author's (vault,
       no learner write), the work is the learner's. The fence seeds; the
       learner's copy persists at this path in their own bench and, when it
       exists, replaces the seed on load. Same page, two repos, one writer
       per file — the author can republish forever without touching it. */
    var saveKnob = el.getAttribute("save") || "";
    var benchPath = saveKnob && saveKnob !== "true" ? saveKnob : "";
    if (benchPath) wrap.setAttribute("data-lc-save", benchPath);   /* named in a proof's verdict */
    /* save="here:<file>": the file on the host that served this page — no bench, no frame (Michel, 2026-10-22) */
    var hereSave = /^here:/.test(benchPath);
    var saveWrap = null, saveBtn = null, resetBtn = null, mineTag = null, histBtn = null;
    var pace = parseFloat(el.getAttribute("replay")) || 1.5;   /* seconds per replay frame */
    var paceSet = !!parseFloat(el.getAttribute("replay"));
    /* comment="true": 💾 Save… — the ellipsis promises a question, one line
       about what was just done; it becomes the version's name. */
    var askComment = el.getAttribute("comment") === "true";
    /* AN APP SCREEN (Michel, 2026-10-02): saved to the bench AND decorated,
       the pad is a page of the learner's own app — so the preview wears app
       chrome, a title bar that mirrors the page's # line (the file's name
       until there is one). The outer .lc-mdpad-out stays what proofs and
       the suite read; only the rendering moves into the body under the bar. */
    if (deco && benchPath) {
      out.classList.add("lc-mdpad-app");
      var head = document.createElement("div");
      head.className = "lc-mdpad-apphead";
      head.innerHTML = "<span class='lc-mdpad-appdots'><i></i><i></i><i></i></span>";
      appTitle = document.createElement("span");
      appTitle.className = "lc-mdpad-apptitle";
      appTitle.textContent = benchPath;
      head.appendChild(appTitle);
      body = document.createElement("div");
      body.className = "lc-mdpad-appbody";
      out.appendChild(head);
      out.appendChild(body);
      /* THE FILE IS READ FROM ITS OWN FOLDER (Michel, 2026-11-17, Module 09
         page 4: the shell from module 08 showed "Unnamed … nothing saved
         yet" in the pad, and the same shell, shipped, showed the persona).
         A pad saving ../module_08/app.md previews that file the way it sees
         itself: zim.yaml, welcome.md, map.md beside IT, not beside the
         lesson. The preview is the file's render root, as a runner of that
         file is — the one mark every relative reader already follows. */
      if (!/^(here:|\/)/.test(benchPath) && benchPath.indexOf("/") >= 0) {
        var pageRoot = wrap.closest && wrap.closest(".lc-run[data-lc-src-path]") || document.querySelector(".lc-run[data-lc-src-path]");
        var pagePath = pageRoot ? pageRoot.dataset.lcSrcPath || "" : "";
        if (pagePath.indexOf("/") >= 0) {
          var parts = [];
          (pagePath.replace(/\/[^\/]*$/, "") + "/" + benchPath).split("/").forEach(function (p) {
            if (!p || p === ".") return;
            if (p === "..") parts.pop(); else parts.push(p);
          });
          body.classList.add("lc-run");
          body.dataset.lcSrcPath = parts.join("/");
          body.dataset.lcSrcRepo = pageRoot.dataset.lcSrcRepo || "";
          if (pageRoot.dataset.lcSrc) body.dataset.lcSrc = pageRoot.dataset.lcSrc.replace(pagePath, parts.join("/"));
          if (pageRoot.dataset.lcReadonly) body.dataset.lcReadonly = pageRoot.dataset.lcReadonly;
        }
      }
    }
    /* the stripe every saved block wears — see lcBenchFrame in widgets.md */
    var frame = null;
    if (saveKnob || el.getAttribute("tools")) {
      saveWrap = document.createElement("div");
      saveWrap.className = "lc-mdpad-bar";
    }
    if (saveKnob) {
      if (benchPath) {
        mineTag = document.createElement("span");
        mineTag.className = "lc-mdpad-mine";
        mineTag.hidden = true;
        mineTag.textContent = hereSave ? "✓ on the host" : "✓ yours — saved in your space";
        histBtn = document.createElement("button");
        histBtn.type = "button";
        histBtn.className = "lc-mdpad-hist";
        histBtn.hidden = true;          /* nothing to show until a first save */
        histBtn.textContent = "🕘 Versions";
        histBtn.title = "Every version you saved — read it, compare it, bring it back";
        resetBtn = document.createElement("button");
        resetBtn.type = "button";
        resetBtn.className = "lc-mdpad-reset";
        resetBtn.textContent = "↺ Start over";
        resetBtn.title = "Bring back the lesson's starter — your saved copy stays until you 💾 again";
        /* 🎞 Replay lives INSIDE 🕘 Versions (its head), not in this bar —
           one place for the history (Michel, 2026-10-06) */
        saveWrap.appendChild(mineTag);
        saveWrap.appendChild(histBtn);
        saveWrap.appendChild(resetBtn);   /* moves into 🕘 Versions' head once that panel is attached */
        if (hereSave) resetBtn.hidden = true;   /* no lesson starter on a host: 🕘 Versions brings an old copy back */
      }
      saveBtn = document.createElement("button");
      saveBtn.type = "button";
      saveBtn.className = "lc-mdpad-save";
      saveBtn.textContent = askComment ? "💾 Save…" : "💾 Save";
      saveWrap.appendChild(saveBtn);
    }

    /* Preview LEFT, source RIGHT — and appended in that order, so the DOM
       order matches what the eye sees. Reversing this with CSS alone would
       leave a keyboard and a screen reader walking it the other way round. */
    wrap.appendChild(out);
    wrap.appendChild(src || ta);
    /* ✎ fold: the editor tucks away, the preview takes the whole width */
    var foldBtn = document.createElement("button");
    foldBtn.type = "button"; foldBtn.className = "lc-mdpad-fold";
    /* THE DRAWER (Michel, 2026-10-11: "the Hide/Edit button should work with
       a smooth animation, like a drawer"): the editor slides shut, the
       preview widening as it goes, and slides open again the same way. */
    var _drawer = null;
    function drawer(on) {
      var pane = src || ta, column = getComputedStyle(wrap).flexDirection === "column";
      var reduced = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      if (_drawer) { _drawer.cancel(); _drawer = null; }
      /* in a replay the editor is already off screen, the diff pane in its
         place: nothing to slide over, fold at once (Michel, 2026-10-18:
         "trying to close the editor will fail") */
      if (behind || reduced || column || !out.animate || wrap.hasAttribute("data-lc-replay")) { setFold(on); return; }
      /* THE PREVIEW COVERS THE EDITOR (Michel, 2026-10-17, decision register
         P1): the editor never moves — its right edge stays, its text stays —
         while the preview's right edge slides over it, left to right, until
         it meets the editor's right edge; unfolding slides it back, revealing
         the md. The editor is held where it stands (out of the flow) for the
         slide, so no browser's flex arithmetic can move its text. */
      function hold(r) {
        var wr = wrap.getBoundingClientRect();
        pane.style.position = "absolute"; pane.style.top = (r.top - wr.top) + "px";
        pane.style.left = (r.left - wr.left) + "px"; pane.style.width = r.width + "px";
        pane.style.height = r.height + "px"; pane.style.zIndex = "0";
        out.style.position = "relative"; out.style.zIndex = "1";
      }
      function release() {
        ["position", "top", "left", "width", "height", "zIndex"].forEach(function (k) { pane.style[k] = ""; out.style[k] = ""; });
        out.style.flex = "";
      }
      var ease = { duration: 380, easing: "cubic-bezier(.4,0,.2,1)" };
      var full = wrap.getBoundingClientRect().width;
      if (on) {
        split.hidden = true;                     /* the handle leaves with the editor */
        var r = pane.getBoundingClientRect(), w0 = out.getBoundingClientRect().width;
        hold(r);
        out.style.flex = "0 0 " + w0 + "px";
        _drawer = out.animate([{ flexBasis: w0 + "px" }, { flexBasis: full + "px" }], ease);
        _drawer.onfinish = function () { _drawer = null; release(); setFold(true); };
      } else {
        setFold(false);
        var r2 = pane.getBoundingClientRect(), w1 = out.getBoundingClientRect().width;
        if (split) split.hidden = true;
        hold(r2);
        out.style.flex = "0 0 " + w1 + "px";
        _drawer = out.animate([{ flexBasis: full + "px" }, { flexBasis: w1 + "px" }], ease);
        _drawer.onfinish = function () { _drawer = null; release(); if (split) placeSplit(); if (keysEl) paintSoon(); };
      }
    }
    function setFold(on) {
      wrap.classList.toggle("lc-mdpad-folded", !!on);
      /* behind: unfolded is the source in front, the result behind it */
      if (behind) wrap.classList.toggle("lc-mdpad-srcfront", !on);
      if (on) wrap.setAttribute("data-lc-folded", "1"); else wrap.removeAttribute("data-lc-folded");
      foldBtn.textContent = on ? "✎" : behind ? "👁" : "⇥";
      foldBtn.setAttribute("aria-pressed", on ? "true" : "false");
      foldBtn.setAttribute("aria-label", on ? "Edit — bring the editor back" : behind ? "Show the result" : "Hide the editor");
      foldBtn.title = on ? (behind ? "Edit — the source comes in front" : "Edit — bring the editor back")
                         : behind ? "Show the result — the source goes behind it" : "Hide the editor — the preview takes the whole width";
      /* folded, there is nothing to save or replay (Michel, 2026-10-15) */
      if (saveWrap) saveWrap.hidden = !!on;
      if (wrap._lcToolsLower) wrap._lcToolsLower.hidden = !!on || !wrap._lcToolsOpen;
      if (split) placeSplit();
    }
    foldBtn.addEventListener("click", function () { drawer(!wrap.classList.contains("lc-mdpad-folded")); });
    /* folded="true": the pad opens on its screen alone; ✎ brings the editor */
    setFold(behind || el.getAttribute("folded") === "true");
    var pills = document.createElement("div");
    pills.className = "lc-mdpad-pills";
    pills.appendChild(foldBtn);
    wrap.appendChild(pills);
    wrap._lcFold = setFold;
    wrap._lcDrawer = drawer;                 /* Doc's fold / show */
    /* ↕ THE GRIP (Michel, 2026-10-10: "a non persistent way to be resized
       vertically, so during work or demos we can decide different layouts"):
       a bar under the pad, dragged, sets the pad's height — editor and
       preview together, side by side or stacked. Nothing is kept: the next
       visit opens at the lesson's rows=. Double-click gives that back now. */
    var grip = document.createElement("div");
    grip.className = "lc-mdpad-grip";
    grip.setAttribute("role", "separator");
    grip.setAttribute("aria-orientation", "horizontal");
    grip.title = "Drag to make the pad taller or shorter — double-click to reset";
    wrap.appendChild(grip);
    grip.addEventListener("pointerdown", function (ev) {
      ev.preventDefault();
      var y0 = ev.clientY, h0 = wrap.getBoundingClientRect().height;
      grip.setPointerCapture(ev.pointerId);
      wrap.setAttribute("data-lc-resizing", "1");
      /* the versions open: the diff and the preview kept their measured
         heights — the grip lets them go, so both follow the pad (Michel,
         2026-10-18: "when the version panel is open, the vertical resize
         handle does not resize the preview and editor") */
      /* …and always, replay or not: a height measured by an earlier replay
         outlives its panel, and an app screen (decorations + save) wears a
         max-height of its own — the grip is the one rule while it is held
         (Michel, 2026-10-29, page 2: "the vertical resize of a mdpad leaves
         the preview behind, while the code editor follows well") */
      if (getComputedStyle(wrap).flexDirection !== "column") {
        [wrap.querySelector(":scope > .lc-mdpad-out"), wrap.querySelector(":scope > .lc-mdpad-diff")].forEach(function (p) {
          if (p) { p.style.height = ""; p.style.minHeight = "0"; }
        });
      }
      /* A DRAG ENDS WHEN THE BUTTON IS UP, HEARD OR NOT (Michel, 2026-11-17,
         Safari in Canvas, Module 09 page 4: "when I hover over the lower
         handle … it resizes by itself and I can't click there … can't save"):
         the release was lost — inside a frame, over a window the pad shows —
         and every later move went on resizing. A move with no button held,
         or a lost capture, ends the drag too. */
      function move(e) {
        if (e.buttons === 0) { up(); return; }
        wrap.style.height = Math.max(160, Math.round(h0 + e.clientY - y0)) + "px";
        if (keysEl) paintSoon();
      }
      function up() {
        wrap.removeAttribute("data-lc-resizing");
        grip.removeEventListener("pointermove", move);
        grip.removeEventListener("pointerup", up);
        grip.removeEventListener("pointercancel", up);
        grip.removeEventListener("lostpointercapture", up);
      }
      grip.addEventListener("pointermove", move);
      grip.addEventListener("pointerup", up);
      grip.addEventListener("pointercancel", up);
      grip.addEventListener("lostpointercapture", up);
    });
    grip.addEventListener("dblclick", function () { wrap.style.height = ""; if (keysEl) paintSoon(); });

    /* ↔ THE SPLITTER (Michel, 2026-10-11: "a resizable splitter between preview
       and editor, similar to the vertical one"): the gap between the two is a
       handle; dragged, it sets the preview's width — for this visit only.
       Double-click gives the halves back. Side by side only; stacked, the
       grip under the pad does the job. */
    var split = document.createElement("div");
    split.className = "lc-mdpad-split";
    split.setAttribute("role", "separator");
    split.setAttribute("aria-orientation", "vertical");
    split.title = "Drag to share the width — double-click for halves";
    wrap.appendChild(split);
    function placeSplit() {
      var column = getComputedStyle(wrap).flexDirection === "column";
      var pane = src || ta;
      split.hidden = column || behind || wrap.classList.contains("lc-mdpad-folded") || !pane.offsetWidth;
      if (split.hidden) return;
      var gap = pane.offsetLeft - (out.offsetLeft + out.offsetWidth);
      split.style.left = (out.offsetLeft + out.offsetWidth) + "px";
      split.style.width = Math.max(8, gap) + "px";
    }
    split.addEventListener("pointerdown", function (ev) {
      ev.preventDefault();
      var x0 = ev.clientX, w0 = out.getBoundingClientRect().width, W = wrap.getBoundingClientRect().width;
      split.setPointerCapture(ev.pointerId);
      wrap.setAttribute("data-lc-splitting", "1");
      function move(e) {
        if (e.buttons === 0) { up(); return; }   /* the release was lost: the drag is over (as the grip, 2026-11-17) */
        var w = Math.max(W * 0.15, Math.min(W * 0.85, w0 + e.clientX - x0));
        out.style.boxSizing = "border-box";              /* the width dragged is the width seen */
        out.style.flex = "0 0 " + Math.round(w) + "px";
        placeSplit();
        if (keysEl) paintSoon();
      }
      function up() {
        wrap.removeAttribute("data-lc-splitting");
        split.removeEventListener("pointermove", move);
        split.removeEventListener("pointerup", up);
        split.removeEventListener("pointercancel", up);
        split.removeEventListener("lostpointercapture", up);
      }
      split.addEventListener("pointermove", move);
      split.addEventListener("pointerup", up);
      split.addEventListener("pointercancel", up);
      split.addEventListener("lostpointercapture", up);
    });
    split.addEventListener("dblclick", function () { out.style.flex = ""; out.style.boxSizing = ""; placeSplit(); if (keysEl) paintSoon(); });
    if (window.ResizeObserver) new ResizeObserver(placeSplit).observe(wrap);
    setTimeout(placeSplit, 0);

    /* THE GUTTER SAYS WHAT A DECORATION MAKES (Michel, 2026-10-11: "hovering
       the gutter should show the component type, emoji and type name, after
       one second"): a still pointer on a decoration's icon, one second, and
       a small label — "▦ datagrid" — appears beside it. */
    var tip = document.createElement("div");
    tip.className = "lc-mdpad-tip";
    tip.hidden = true;
    wrap.appendChild(tip);
    var _tipT = null, _tipLine = null;
    function hideTip() { clearTimeout(_tipT); _tipT = null; _tipLine = null; tip.hidden = true; }
    ta.addEventListener("mousemove", function (e) {
      if (!keysEl || !numbers) return;
      var r = ta.getBoundingClientRect(), gut = parseFloat(getComputedStyle(ta).paddingLeft) || 0;
      if (e.clientX - r.left > gut) { hideTip(); return; }
      var hit = null;
      keysEl.querySelectorAll(".ln[data-ic]").forEach(function (l) {
        var b = l.getBoundingClientRect();
        if (e.clientY >= b.top && e.clientY < b.bottom) hit = l;
      });
      if (!hit) { hideTip(); return; }
      if (hit === _tipLine) return;
      hideTip(); _tipLine = hit;
      _tipT = setTimeout(function () {
        var W = wrap.getBoundingClientRect(), b = hit.getBoundingClientRect();
        tip.textContent = hit.getAttribute("data-ic") + " " + (hit.getAttribute("data-icn") || "");
        /* in the gutter's own column, above its line — never over the code it names */
        tip.style.left = (r.left - W.left + 4) + "px";
        tip.style.top = (b.top - W.top - b.height - 4) + "px";
        tip.hidden = false;
      }, 1000);
    });
    ta.addEventListener("mouseleave", hideTip);
    ta.addEventListener("input", hideTip);
    el.parentNode.replaceChild(wrap, el);
    if (saveWrap) wrap.parentNode.insertBefore(saveWrap, wrap.nextSibling);
    /* an audit row, clicked, puts the caret on its source line */
    function padGoto(n) {
      var v = ta.value.split("\n"), pos = 0;
      for (var i = 0; i < n - 1 && i < v.length; i++) pos += v[i].length + 1;
      if (one) one.reveal(pos);
      ta.focus(); ta.setSelectionRange(pos, pos + (v[n - 1] || "").length);
    }
    /* the stripe goes round BOTH the pad and its keep bar, so the frame
       reads as one owned thing rather than a box with a bar loose under it */
    if (benchPath && !hereSave && window.lcBenchFrame) {
      frame = window.lcBenchFrame(wrap, { path: benchPath, id: id, mine: false });
      if (frame && saveWrap) frame.el.appendChild(saveWrap);
    }

    if (saveBtn && benchPath) {
      var bOrigin = seed, bSha = null;
      /* A BUTTON THAT WOULD DO NOTHING IS OFF (Michel, 2026-10-06): 💾 with
         nothing changed, ↺ while the editor already holds the starter. The
         title says why, so off is never mute. */
      var refreshBench = function () {
        var t = window.lcBench ? window.lcBench.target(wrap, benchPath) : {};
        /* a read-only host takes no save, so 💾 is not offered (Michel, 2026-10-23) */
        if (t.readonly) {
          saveBtn.hidden = true;
          if (mineTag) { mineTag.textContent = "📖 on the host — read-only"; mineTag.hidden = false; }
          return;
        }
        /* THE LESSON'S COPY CAN BE KEPT AS IT IS (Michel, 2026-10-25): 💾 on
           an unchanged starter makes it the learner's — then it is theirs to
           change. "Nothing changed" only applies to a copy already saved. */
        /* JUST IN TIME (Michel, 2026-12-15): no bench connected is no reason to
           grey 💾 — pressed, it asks for the key right here (lcBench.join) */
        var needJoin = !!window.lcBench && !!window.lcBench.join && !t.here && !t.frozen && (!t.pat || !t.repo);
        var why = !window.lcBench ? "Saving needs a newer engine"
                : needJoin ? ""
                : !t.pat || !t.repo ? "Join the course (connect your key) to keep your work"
                : ta.value === bOrigin && bSha ? "Nothing changed since your last save" : "";
        saveBtn.disabled = !!why || !!commentBox;
        saveBtn.title = needJoin ? "Keep this in your own space — the first time, connect your key (it asks you here)" : why || (!bSha && ta.value === bOrigin && !hereSave ? "Keep the lesson's copy in your space — then it is yours to change"
                              : hereSave ? "Save on the host (" + window.lcBench.resolve(benchPath, wrap) + ") — the old copy is kept in __backup/"
                              : askComment ? "Keep this in your own space — and say in one line what you just did"
                              : "Keep this in your own space (" +
          (window.lcBench ? window.lcBench.resolve(benchPath, wrap) : benchPath) + ")");
        if (resetBtn) {
          var onSeed = ta.value === seed;
          resetBtn.disabled = onSeed;
          resetBtn.title = onSeed ? "This is the lesson's starter already"
                         : "Bring back the lesson's starter — your saved copy stays until you 💾 again";
        }
      };
      var commentBox = null;
      refreshBench();
      if (window.lcBench) {
        window.lcBench.read(benchPath, wrap).then(function (f) {
          if (!f) return;
          bOrigin = f.text; bSha = f.sha;
          /* a decorated pad glues a saved copy's decorations back to their
             lines (old gaps, see lcGlueIAL); the healed text differs from
             the saved one, so 💾 offers to keep it */
          ta.value = deco && window.lcGlueIAL ? window.lcGlueIAL(f.text) : f.text;
          wrap.setAttribute("data-lc-mine", "1");
          if (mineTag) mineTag.hidden = false;
          if (frame) frame.setMine(true);
          revealVersions();                      /* a saved file HAS a history */
          readHist();
          /* the text moved: one door for it — the painted mirror is what the
             learner READS, so it repaints with the preview, not on their first
             click (Michel 2026-10-13: the starter's dots stayed over a saved story) */
          wrap._lcApply(ta.value);
          if (wrap._lcTools) wrap._lcTools.refresh();   /* the open tools counted the seed: count the saved copy */
        }).catch(function () {});
      }
      /* pad.versions — the names of the versions the learner kept (newest
         first, the lesson's starter left out): a proof can ask whether the
         work was kept, and said in words */
      wrap._lcHist = [];
      function readHist() {
        if (!window.lcBench || !window.lcBench.history) return;
        window.lcBench.history(benchPath, wrap).then(function (list) {
          wrap._lcHist = (list || []).filter(function (c) {
            return String(c.message || "").indexOf(window.lcStarterMsg) !== 0;
          }).map(function (c) { return String(c.message || "").replace(/^✍️\s*/, ""); });
          wrap.setAttribute("data-lc-versions", String(wrap._lcHist.length));
        });
      }
      function doSave(message) {
        saveBtn.disabled = true; saveBtn.textContent = "💾 Saving…";
        /* ✋ first the other hand: someone saved since this copy was opened? */
        var guardP = hereSave || !window.lcBench.guard ? Promise.resolve({ text: ta.value, sha: bSha })
                   : window.lcBench.guard(benchPath, wrap, bOrigin, ta.value, bSha);
        guardP.then(function (g) {
          if (!g) { saveBtn.textContent = askComment ? "💾 Save…" : "💾 Save"; refreshBench(); return; }
          if (g.load) {
            bOrigin = g.text; bSha = g.sha;
            wrap._lcApply(g.text);
            wrap.setAttribute("data-lc-mine", "1");
            window.lcxToast && window.lcxToast("Their version is in the editor — nothing was saved", true);
            saveBtn.textContent = askComment ? "💾 Save…" : "💾 Save"; refreshBench();
            return;
          }
          bSha = g.sha;
          if (g.merged) wrap._lcApply(g.text);
          doWrite(message);
        }).catch(function (e) {
          window.lcxToast && window.lcxToast("Save failed: " + (e.message || e), false);
          saveBtn.textContent = askComment ? "💾 Save…" : "💾 Save"; refreshBench();
        });
      }
      function doWrite(message) {
        /* FIRST save writes the author's starter first, so the learner's
           opening change has something to compare against — otherwise
           version one IS their text and 🕘 shows a single row that differs
           from nothing. Written on the first save, never on load: a reader
           who never edits leaves no commits at all. Never allowed to block
           the real save. */
        var first = !bSha && ta.value !== seed;   /* the starter kept as it is: one write, not two */
        (first
          ? window.lcBench.write(benchPath, seed, window.lcStarterMsg, null, wrap)
              .then(function (sha) { bSha = sha || bSha; })
              .catch(function () {})
          : Promise.resolve()
        ).then(function () {
        return window.lcBench.write(benchPath, ta.value, message, bSha, wrap)
          .then(function (sha) {
            bOrigin = ta.value; bSha = sha || bSha;
            wrap.setAttribute("data-lc-mine", "1");
            wrap.removeAttribute("data-lc-dirty");
            try { document.dispatchEvent(new CustomEvent("lc-saved", { detail: { id: id } })); } catch (e2) {}
            if (mineTag) mineTag.hidden = false;
            if (frame) frame.setMine(true);
            revealVersions();
            if (first) wrap._lcHist = [];
            wrap._lcHist.unshift(String(message || "").replace(/^✍️\s*/, ""));
            wrap.setAttribute("data-lc-versions", String(wrap._lcHist.length));
            closeVersions();                     /* the list just grew — re-open it fresh */
            window.lcxToast && window.lcxToast(hereSave ? "Saved on the host ✓ — the old copy in __backup/" : "Saved to your space ✓", true);
          })
          .catch(function (e) {
            window.lcxToast && window.lcxToast("Save failed: " + (e.message || e), false);
          })
          .finally(function () { saveBtn.textContent = askComment ? "💾 Save…" : "💾 Save"; refreshBench(); });
        });
      }
      /* the one-line box under the pad: Enter keeps, Esc or an empty line
         keeps nothing. The line is the commit message — the diary entry. */
      function askThenSave(prefill) {
        if (commentBox) return;
        /* its OWN form, the line marked as data: the browser groups loose
           fields with the page's key box (pre-filled from the keychain), so
           a typed line that vanishes after a save read as a sign-in, and
           Chrome offered to save "the password" (Michel 2026-10-13) */
        var box = document.createElement("form");
        box.className = "lc-mdpad-commentbar";
        box.setAttribute("autocomplete", "off");
        box.addEventListener("submit", function (e) { e.preventDefault(); });
        var inp = document.createElement("input");
        inp.type = "text"; inp.maxLength = 120; inp.name = "lc-diary";
        inp.setAttribute("autocomplete", "off");
        inp.setAttribute("data-lpignore", "true");
        inp.setAttribute("data-1p-ignore", "true");
        inp.placeholder = "What did you just do? — one line, e.g. the card follows the table";
        inp.setAttribute("aria-label", "What did you just do?");
        var keep = document.createElement("button");
        keep.type = "button"; keep.className = "lc-mdpad-keep"; keep.textContent = "💾 Keep"; keep.disabled = true;
        var cancel = document.createElement("button");
        cancel.type = "button"; cancel.className = "lc-mdpad-cancel"; cancel.textContent = "Cancel";
        box.appendChild(inp); box.appendChild(keep); box.appendChild(cancel);
        saveWrap.parentNode.insertBefore(box, saveWrap);
        commentBox = box; refreshBench();
        if (prefill) { inp.value = String(prefill); keep.disabled = false; }
        function close() {
          if (box.parentNode) box.parentNode.removeChild(box);
          commentBox = null; refreshBench();
          if (wrap._lcSaveDone) { var d = wrap._lcSaveDone; wrap._lcSaveDone = null; d(); }
        }
        inp.addEventListener("input", function () { keep.disabled = !inp.value.trim(); });
        inp.addEventListener("keydown", function (e) {
          if (e.key === "Enter" && inp.value.trim()) { e.preventDefault(); go(); }
          if (e.key === "Escape") { e.preventDefault(); close(); }
        });
        function go() { var line = inp.value.trim(); if (!line) return; close(); doSave("✍️ " + line); }
        keep.addEventListener("click", go);
        cancel.addEventListener("click", close);
        inp.focus();
      }
      saveBtn.addEventListener("click", function () {
        refreshBench();
        if (saveBtn.disabled) return;
        var go = function () { if (askComment) askThenSave(); else doSave("✍️ " + (id || benchPath)); };
        var t = window.lcBench.target(wrap, benchPath);
        if (!t.here && (!t.pat || !t.repo) && window.lcBench.join) {
          window.lcBench.join(wrap).then(function (ok) { refreshBench(); if (ok) go(); });
          return;
        }
        go();
      });
      resetBtn.addEventListener("click", function () {
        wrap._lcApply(seed);
        window.lcxToast && window.lcxToast("Starter restored — 💾 to make it yours", true);
      });

      /* 🕘 versions — the SHARED panel (lcVersions), the same one the grid
         uses. One implementation, two call sites; removing this call takes
         the feature out of the pad and nothing else. */
      var versOpts = {
        path: benchPath, el: wrap, anchor: saveWrap,
        current: function () { return ta.value; },
        apply: function (t) { wrap._lcApply(t); },
        /* the panel's head carries 🎞; a row click shows that version */
        play: function () { if (rp.on) rpStop(); else rpStart(); },
        onSelect: function (c) {
          (rp.on ? Promise.resolve() : rpStart()).then(function () {
            var i = -1;
            (rp.frames || []).forEach(function (f, k) { if (f.sha === c.sha) i = k; });
            if (i >= 0) { rpPause(); rpShow(i); }
          });
        },
        onClose: function () {
          if (rp.on) rpStop();
          resetBtn.hidden = true; saveWrap.appendChild(resetBtn);   /* back to rest, out of sight */
        },
        /* ↺ START OVER LIVES IN THE HISTORY (Michel, 2026-10-11): the
           lesson's starter is the first version of all — so the door to the
           versions is open from the start, saved or not */
        head: [resetBtn]
      };
      var vers = window.lcVersions ? window.lcVersions.attach(versOpts) : null;
      if (vers) {
        histBtn.parentNode.replaceChild(vers.button, histBtn);
        resetBtn.hidden = true;      /* rests in the bar, unseen; the panel's head shows it */
        vers.reveal();
      }
      function closeVersions() { if (vers) vers.close(); }
      function revealVersions() { if (vers) vers.reveal(); }
      /* the play button is the panel's — it exists only while the list is open */
      function setPlay(text, disabled) {
        var b = vers && vers.playButton ? vers.playButton() : null;
        if (!b) return;
        b.textContent = text; b.disabled = !!disabled;
      }

      /* ── 🎞 REPLAY (Michel, 2026-10-05): every saved version as a frame, the
         author's starter first (the first save writes it, above), read-only.
         The source pane becomes a diff pane with the usual cues (+ green,
         − red) against the frame before; the block that changed pulses in
         the preview; a slider is the cursor; ▶ plays forward, ◀ backward
         (the moonwalk), replay="1.5" seconds per frame. Nothing is written:
         the learner's text waits under the pane, untouched. */
      var rp = { frames: null, at: 0, timer: null, dir: 1, ui: null, diffEl: null, on: false, sub: null };
      function rpLoad() {
        if (rp.frames) return Promise.resolve(rp.frames);
        /* the pad's OWN history when it has one (two versions at least);
           else the film Doc's steps make — every learner sees it, no key */
        var fallback = function (frames) {
          frames = frames || [];
          if (frames.length < 2 && wrap._lcSteps && wrap._lcSteps.length) frames = stepFrames(wrap._lcSteps);
          rp.frames = frames; return frames;
        };
        if (!window.lcBench || !window.lcBench.history) return Promise.resolve(fallback([]));
        return window.lcBench.history(benchPath, wrap, 100).then(function (list) {
          list = list.slice().reverse();              /* oldest first: frame zero is the starter */
          return Promise.all(list.map(function (c) {
            return window.lcBench.readAt(benchPath, c.sha, wrap).then(function (t) {
              return { sha: c.sha, when: c.when, message: c.message, text: t == null ? "" : String(t),
                       starter: String(c.message || "").indexOf(window.lcStarterMsg || "📄 starter") === 0 };
            });
          }));
        }).then(fallback, function () { return fallback([]); });
      }
      /* WORD LEVEL: an edited line is a − / + pair; the words that differ are
         the middle once the common head and tail are peeled off, backed off to
         word boundaries so a mark never starts mid-word. */
      function wordMarks(a, b) {
        var i = 0, n = Math.min(a.length, b.length);
        while (i < n && a.charAt(i) === b.charAt(i)) i++;
        while (i > 0 && /\S/.test(a.charAt(i - 1)) && /\S/.test(a.charAt(i) || " ")) i--;
        var j = 0;
        while (j < n - i && a.charAt(a.length - 1 - j) === b.charAt(b.length - 1 - j)) j++;
        while (j > 0 && /\S/.test(a.charAt(a.length - j)) && /\S/.test(a.charAt(a.length - j - 1) || " ")) j--;
        if (i + j < 2) return null;            /* nothing in common: a different line, not an edit */
        function mark(t) {
          var mid = t.slice(i, t.length - j);
          return escHtml(t.slice(0, i)) + (mid ? "<b>" + escHtml(mid) + "</b>" : "") + escHtml(t.slice(t.length - j));
        }
        return [mark(a), mark(b)];
      }
      var reduced = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      var rpAnimT = null;
      function rpShow(n, animate) {
        var f = rp.frames && rp.frames[n]; if (!f) return;
        rp.at = n;
        if (vers && vers.mark) vers.mark(f.sha);      /* the list follows the frame */
        animate = !!animate && !reduced;
        clearTimeout(rpAnimT);
        var prev = n > 0 ? rp.frames[n - 1].text : f.text;
        var rows = window.lcDiffLines ? window.lcDiffLines(prev, f.text)
                 : f.text.split("\n").map(function (l) { return ["same", l]; });
        /* pair each run of − with the run of + right after it, line by line */
        var html = rows.map(function (r) { return escHtml(r[1]); }), marked = [];
        for (var a = 0; a < rows.length; a++) {
          if (rows[a][0] !== "del") continue;
          var d0 = a; while (a < rows.length && rows[a][0] === "del") a++;
          var p0 = a; while (a < rows.length && rows[a][0] === "add") a++;
          for (var q = 0; q < Math.min(p0 - d0, a - p0); q++) {
            var m = wordMarks(rows[d0 + q][1], rows[p0 + q][1]);
            if (m) { html[d0 + q] = m[0]; html[p0 + q] = m[1]; marked[d0 + q] = marked[p0 + q] = true; }
          }
          a--;
        }
        /* TIME TRAVEL KEEPS THE COLOURS (Michel, 2026-10-10): every line not
           word-marked is painted as the editor paints it, and a decoration
           wears its component's icon in the gutter. The fence state follows
           the frame's own text — a removed line never opens or closes one. */
        var ics = [];
        for (var pf = 0, fenceP = null; pf < rows.length; pf++) {
          var rl = rows[pf][1];
          if (!marked[pf]) html[pf] = window.lcPaintMdLine(rl, fenceP);
          var dm = fenceP === null && numbers && rl.match(/^\s*\{:(.*)\}\s*$/);
          ics.push(dm ? ialIcon(dm[1]) : "");
          var fm = /^\s*(`{3,}|~{3,})/.exec(rl);
          if (fm && rows[pf][0] !== "del") fenceP = fenceP === null ? rl.trim().slice(fm[1].length).trim() : null;
        }
        /* the first changed line, as the NEW text counts lines; and each
           row's block in the frame's text, a removed line joining the block
           that follows it — the piano bands the pane and its gutter by block */
        var fb = blocksOf(f.text), changed = -1, firstRow = -1, keys = [], nums = [];
        for (var i = 0, ln = 0; i < rows.length; i++) {
          if (rows[i][0] !== "same" && firstRow < 0) { changed = ln; firstRow = i; }
          if (rows[i][0] === "del") { keys.push(null); nums.push(""); }
          else { keys.push(blockAt(fb, ln)); nums.push(String(ln + 1)); ln++; }
        }
        for (var i2 = rows.length - 1, nextKey = -1; i2 >= 0; i2--) {
          if (keys[i2] === null) keys[i2] = nextKey; else nextKey = keys[i2];
        }
        var changedRows = [], parts = [], open = null;
        var idx = changed < 0 ? -1 : blockAt(fb, changed);
        if (changed >= 0 && idx < 0) { for (var k = 0; k < fb.length; k++) if (fb[k].start > changed) { idx = k; break; } }
        if (changed >= 0 && idx < 0) idx = fb.length - 1;
        rows.forEach(function (r, i) {
          var cls = "ln " + r[0];
          if (animate && r[0] !== "same") { cls += r[0] === "add" ? " unfold" : " fold"; changedRows.push(i); }
          var band = keys[i] < 0 ? "gap" : ((keys[i] % 2 ? "k1" : "k0") + (keys[i] === idx ? " now" : ""));
          if (band !== open) { if (open !== null) parts.push("</div>"); parts.push("<div class='" + band + "'>"); open = band; }
          parts.push("<span class='" + cls + "' data-s='" + (r[0] === "add" ? "+" : r[0] === "del" ? "−" : " ") + "' data-n='" + nums[i] + "'" +
            (ics[i] ? " data-ic='" + ics[i] + "'" + (icGlyph(ics[i]) ? " data-ick='g'" : "") : "") + ">" + (html[i] || "\u00a0") + "</span>");
        });
        if (open !== null) parts.push("</div>");
        rp.diffEl.innerHTML = parts.join("");
        var rowEls = Array.prototype.slice.call(rp.diffEl.querySelectorAll(".ln"));
        /* the preview: a ghost of the old render fades over the new one */
        var total = 0;
        if (animate && out.parentNode) {
          var ghost = out.cloneNode(true);
          ghost.classList.add("lc-mdpad-ghost");
          ghost.style.left = out.offsetLeft + "px"; ghost.style.top = out.offsetTop + "px";
          ghost.style.width = out.offsetWidth + "px"; ghost.style.height = out.offsetHeight + "px";
          wrap.style.position = "relative";
          wrap.appendChild(ghost);
          requestAnimationFrame(function () { ghost.classList.add("go"); });
          setTimeout(function () { if (ghost.parentNode) ghost.parentNode.removeChild(ghost); }, 400);
        }
        render(f.text);
        if (animate && changedRows.length) {
          /* one line after the other, the whole run inside half the frame */
          var step = Math.max(15, Math.min(80, (pace * 1000 * 0.5) / changedRows.length));
          changedRows.forEach(function (ri, k) { rowEls[ri].style.setProperty("--d", (k * step / 1000) + "s"); });
          total = changedRows.length * step + 350;
          wrap.setAttribute("data-lc-animating", "1");
          requestAnimationFrame(function () {
            changedRows.forEach(function (ri) { var e = rowEls[ri]; if (e) e.classList.add("go"); });
          });
          rpAnimT = setTimeout(function () {
            wrap.removeAttribute("data-lc-animating");
            focusPreview(idx, fb);                  /* the pulse lands as the last line settles */
          }, total);
        } else {
          focusPreview(idx, fb);
        }
        var sp = firstRow >= 0 ? rowEls[firstRow] : null;
        rp.diffEl.scrollTop = sp ? Math.max(0, sp.offsetTop - rp.diffEl.offsetTop - 40) : 0;
        rp.ui.slider.value = String(n);
        rp.ui.label.textContent = (n + 1) + " / " + rp.frames.length + " · " +
          (f.starter ? "the lesson's starter" : (f.when ? new Date(f.when).toLocaleString() : "saved"));
        wrap.setAttribute("data-lc-frame", String(n));
        rp.changedEl = sp;
        /* forward, the words follow the lines; backward they came BEFORE the
           lines (rpStep): what is leaving is what was once added */
        if (wrap.hasAttribute("data-lc-playing") && rp.dir > 0) rpSay(f, total);
      }
      /* THE COMMIT SPEAKS (Michel, 2026-10-10): while ▶ Play or ◀ Moonwalk
         runs, the frame's own line — what the learner said they did — floats
         as a subtitle, 🤓 first, capitalised, half-seen, the way Doc's bubble
         walks a screen. It sits on the EDITOR, right under the lines that
         changed, and follows them frame to frame: the words beside the
         syntax they name, for students to recognise it. Paused, it fades. */
      function rpLine(f) {
        if (f.starter) return "The lesson's starter";
        var t = String(f.message || "").split("\n")[0].replace(/^[^\p{L}\p{N}]+/u, "").trim();
        return t ? t.charAt(0).toUpperCase() + t.slice(1) : "";
      }
      function rpSay(f, after) {
        var line = rpLine(f);
        if (!line) { rpHush(); return; }
        if (!rp.sub) {
          rp.sub = document.createElement("div");
          rp.sub.className = "lc-mdpad-sub";
          rp.sub.setAttribute("role", "status");
          wrap.style.position = "relative";
          wrap.appendChild(rp.sub);
        }
        /* the lines unfold first; the words land under them once they have */
        clearTimeout(rp.subT);
        if (after) rp.sub.classList.remove("on");     /* the old line fades while the new lines unfold */
        wrap.setAttribute("data-lc-said", f.sha || (f.starter ? "starter" : ""));
        /* backwards, the line says so: ⏪ (Michel, 2026-10-19) — read now: a
           landing on the first frame pauses before the words appear */
        var back = rp.dir < 0 && wrap.hasAttribute("data-lc-playing");
        rp.subT = setTimeout(function () {
          if (!rp.sub) return;
          rp.sub.textContent = "🤓 " + line + (back ? " ⏪" : "");
          rpPlace();
          rp.sub.classList.add("on");
        }, (after || 0) + 30);
      }
      function rpPlace() {
        if (!rp.sub || !rp.diffEl) return;
        var W = wrap.getBoundingClientRect(), D = rp.diffEl.getBoundingClientRect();
        var y = D.top + 24;
        if (wrap.classList.contains("lc-mdpad-folded")) {
          /* THE EDITOR FOLDED AWAY: the words sit on the PREVIEW, under the
             component that just changed — or under its ghost line when the
             part is invisible, a dataset, a model — and never above the app's
             title (Michel, 2026-10-19). With the editor open they stay on the
             editor, under the lines that changed (the 2026-10-10 ruling). */
          D = out.getBoundingClientRect();
          var mark = [out.querySelector(".lc-mdpad-focus"), out.querySelector(".lc-mdpad-ghost")]
            .filter(function (e) { return e && e.getBoundingClientRect().height > 0; })[0];
          y = mark ? mark.getBoundingClientRect().bottom + 6 : D.top + 24;
          var head = out.querySelector(".lc-mdpad-apphead");
          var floor = head ? head.getBoundingClientRect().bottom + 8 : D.top + 8;
          y = Math.max(floor, Math.min(y, D.bottom - 40));
          rp.sub.style.maxWidth = Math.round(D.width * 0.9) + "px";
          rp.sub.style.left = (D.left - W.left + D.width / 2) + "px";
          rp.sub.style.top = (y - W.top) + "px";
          return;
        }
        if (rp.changedEl && rp.changedEl.isConnected) {
          /* the last changed row of the run, so the words sit under the change */
          var all = Array.prototype.slice.call(rp.diffEl.querySelectorAll(".ln"));
          var at = all.indexOf(rp.changedEl), last = rp.changedEl;
          while (at >= 0 && at + 1 < all.length && /\b(add|del)\b/.test(all[at + 1].className)) last = all[++at];
          y = last.getBoundingClientRect().bottom + 6;
        }
        y = Math.max(D.top + 8, Math.min(y, D.bottom - 40));
        rp.sub.style.maxWidth = Math.round(D.width * 0.9) + "px";
        rp.sub.style.left = (D.left - W.left + D.width / 2) + "px";
        rp.sub.style.top = (y - W.top) + "px";
      }
      function rpHush() { if (rp.sub) rp.sub.classList.remove("on"); }
      function rpPause() {
        if (rp.timer) clearTimeout(rp.timer);
        rp.timer = null;
        if (rp.ui) { rp.ui.play.textContent = "▶ Play"; rp.ui.back.textContent = "◀ Moonwalk"; }
        wrap.removeAttribute("data-lc-playing");
        setTimeout(function () { if (!rp.timer) rpHush(); }, 1200);   /* the last line is read, then fades */
      }
      function holdFor(f) {
        var line = f ? rpLine(f) : "", words = line ? line.split(/\s+/).length : 0;
        if (paceSet) return pace;                      /* replay="…" on the pad: the author's pace, exactly */
        return words ? Math.max(pace, 1.8 + words * 0.3) : pace;
      }
      function rpStep() {
        var n = rp.at + rp.dir;
        if (n < 0 || n >= rp.frames.length) { rpPause(); return; }
        /* MOONWALK SPEAKS FIRST (Michel, 2026-10-19: "the comment should be
           displayed before the previous step, because it represents what
           was added initially"): the frame being left says its line, then
           its lines fold away */
        if (rp.dir < 0) rpSay(rp.frames[rp.at]);
        rpShow(n, true);
        /* landed on an end: stop there, now, not one silent tick later */
        if (n === 0 || n === rp.frames.length - 1) rpPause();
      }
      function rpPlay(dir) {
        rpPause();
        rp.dir = dir;
        /* pressed at an end: start again from the other end */
        if (dir > 0 && rp.at >= rp.frames.length - 1) rpShow(0);
        if (dir < 0 && rp.at <= 0) rpShow(rp.frames.length - 1);
        /* each frame stays as long as its line takes to read (Michel,
           2026-10-13: "the subtitle should be displayed a bit longer so
           students can have time to read") — a silent frame keeps the pace */
        (function next() {
          rp.timer = setTimeout(function () { rpStep(); if (rp.timer) next(); }, holdFor(rp.frames[rp.at]) * 1000);
        })();
        wrap.setAttribute("data-lc-playing", dir > 0 ? "forward" : "backward");
        rpSay(rp.frames[rp.at]);
        if (dir > 0) rp.ui.play.textContent = "⏸ Pause"; else rp.ui.back.textContent = "⏸ Pause";
      }
      function rpStart() {
        if (rp.on) return Promise.resolve();
        /* ONE replay, however many clicks: a row picked while the frames
           are still loading joins the start in flight instead of starting
           a second one — two slider bars and a strip-high second diff pane,
           measured on an already hidden editor (Michel, 2026-10-06). */
        if (rp.starting) return rp.starting;
        setPlay("⏳ reading your versions…", true);
        rp.starting = rpLoad().then(function (frames) {
          if (!frames.length) {
            setPlay("🎞 Replay", false);
            if (window.lcxToast) window.lcxToast("No versions yet — 💾 writes the first one.", true);
            return;
          }
          rp.on = true;
          if (window.lcDid) window.lcDid.mark(id, "replay");   /* pad.replayed — the film was watched */
          setPlay("■ Stop", false);
          wrap.setAttribute("data-lc-replay", "1");
          document.dispatchEvent(new CustomEvent("lc-travel", { detail: true }));
          wrap.setAttribute("data-lc-frames", String(frames.length));
          /* the list stays open: its rows are the frames, and 🕘 keeps working */
          [saveBtn, resetBtn].forEach(function (b) { if (b) b.disabled = true; });
          setFold(false);                 /* a replay needs the pane it measures */
          var pane = src || ta;
          rp.diffEl = document.createElement("pre");
          rp.diffEl.className = "lc-mdpad-diff lc-md-paint";
          rp.diffEl.setAttribute("aria-label", "This version, with what changed since the one before");
          /* THE PANE KEEPS THE EDITOR'S HEIGHT (Michel, 2026-10-05): a frame's
             length must not move the bar under the pad — the pane scrolls
             inside, to the first change, as the editor would. */
          if (numbers) rp.diffEl.setAttribute("data-numbers", "1");
          if (piano) rp.diffEl.setAttribute("data-piano", "1");
          /* ON A PHONE the pad stacks (column): a basis of 0 would squeeze
             the pane to a strip (Michel, 2026-10-06, "time travelling
             squeezes the editor"), so there it keeps its own height; side
             by side it shares the width as the editor did. */
          var column = getComputedStyle(wrap).flexDirection === "column";
          rp.diffEl.style.height = pane.offsetHeight + "px";
          rp.diffEl.style.flex = column ? "0 0 auto" : "1 1 0";
          /* THE PREVIEW KEEPS ITS SIZE TOO: a frame's length must not grow
             the pad and push the page around — the preview scrolls to the
             change instead (focusPreview). On a phone, at most a screen's
             worth, so the pad, the slider and the list stay in reach. */
          var oh = out.offsetHeight;
          if (column) oh = Math.min(oh, Math.round(window.innerHeight * 0.6));
          out.style.boxSizing = "border-box";       /* the measured height is the padded one */
          out.style.height = oh + "px";
          if (column) out.style.flex = "0 0 auto";
          wrap.insertBefore(rp.diffEl, pane);
          pane.style.display = "none";
          var box = document.createElement("div");
          box.className = "lc-mdpad-replaybar";
          function mk(text, cls) { var b = document.createElement("button"); b.type = "button"; b.className = cls; b.textContent = text; return b; }
          rp.ui = { box: box, back: mk("◀ Moonwalk", "lc-mdpad-back"), play: mk("▶ Play", "lc-mdpad-play"),
                    slider: document.createElement("input"), label: document.createElement("span") };
          rp.ui.slider.type = "range"; rp.ui.slider.min = "0"; rp.ui.slider.max = String(frames.length - 1);
          rp.ui.slider.step = "1"; rp.ui.slider.setAttribute("aria-label", "Version");
          rp.ui.label.className = "lc-mdpad-frame";
          box.appendChild(rp.ui.back); box.appendChild(rp.ui.play); box.appendChild(rp.ui.slider); box.appendChild(rp.ui.label);
          saveWrap.parentNode.insertBefore(box, saveWrap);
          rp.ui.slider.addEventListener("input", function () { rpPause(); rpShow(+rp.ui.slider.value); });
          rp.ui.play.addEventListener("click", function () { rp.timer && rp.dir > 0 ? rpPause() : rpPlay(1); });
          rp.ui.back.addEventListener("click", function () { rp.timer && rp.dir < 0 ? rpPause() : rpPlay(-1); });
          rpShow(0);
        }).then(function () { rp.starting = null; }, function (e) { rp.starting = null; throw e; });
        return rp.starting;
      }
      function rpStop() {
        if (!rp.on) return;
        rpPause();
        clearTimeout(rpAnimT);
        wrap.removeAttribute("data-lc-animating");
        wrap.querySelectorAll(".lc-mdpad-ghost").forEach(function (g) { g.parentNode.removeChild(g); });
        rp.on = false;
        setPlay("🎞 Replay", false);
        if (vers && vers.mark) vers.mark(null);
        ["data-lc-replay", "data-lc-frame", "data-lc-frames"].forEach(function (a) { wrap.removeAttribute(a); });
        document.dispatchEvent(new CustomEvent("lc-travel", { detail: false }));
        if (rp.diffEl && rp.diffEl.parentNode) rp.diffEl.parentNode.removeChild(rp.diffEl);
        if (rp.sub && rp.sub.parentNode) rp.sub.parentNode.removeChild(rp.sub);
        rp.sub = null;
        if (rp.ui && rp.ui.box.parentNode) rp.ui.box.parentNode.removeChild(rp.ui.box);
        rp.diffEl = null; rp.ui = null;
        (src || ta).style.display = "";
        out.style.height = ""; out.style.flex = ""; out.style.boxSizing = "";   /* the preview breathes again */
        refreshBench();                 /* 💾 and ↺ decide their own state again */
        rp.frames = null;               /* a save in between adds a frame: read again next time */
        lastFocus = -2; render(); focusNow();
      }
      /* a proof drives it as a person would: pad.replay(), pad.frame = n, pad.stop() */
      wrap._lcReplay = { start: rpStart, stop: rpStop, play: rpPlay, pause: rpPause,
                         go: function (n) { if (rp.on) { rpPause(); rpShow(n); } },
                         on: function () { return rp.on; }, at: function () { return rp.at; },
                         count: function () { return rp.frames ? rp.frames.length : 0; } };
      /* DOC'S SAVE (Michel, 2026-10-10, "with author save too"): on a
         learner's pad it OPENS 💾 Save… with the step's line filled in and
         waits for their tap — Doc offers, the learner decides. On the
         author's own pad (sandbox pairing) or a demo="true" pad it commits
         at once, so a recording runs hands-free. */
      wrap._lcSaveAs = function (comment) {
        refreshBench();
        if (saveBtn.disabled) {
          if (window.lcxToast) window.lcxToast("💾 " + (saveBtn.title || "Saving needs your space"), true);
          return false;
        }
        var line = String(comment || "").trim();
        var direct = wrap.getAttribute("data-lc-demo") === "1" ||
                     (window.lcBench && window.lcBench.sandboxed && window.lcBench.sandboxed());
        if (wrap._lcHeld) return false;                           /* never keep a red step */
        if (direct) { doSave("✍️ " + (line || id || benchPath)); return true; }
        if (askComment) {
          /* the next step waits for this one to be kept (or cancelled): Doc
             talks on, the pad never types over a save still on offer */
          wrap._lcPending = new Promise(function (r) { wrap._lcSaveDone = r; });
          askThenSave(line);
        } else doSave("✍️ " + (line || id || benchPath));
        return true;
      };
    }

    /* ── 🧰 TOOLS (plugins/metrics.md, lab only): ONE strip for three hosts —
       the pad, the folder card, the ship. The pad hands the plugin what only
       it knows: its text, its preview, its caret, its saved file and its
       🕘 Versions panel; the strip, the buttons, the press rules and the
       sections are the plugin's. Without the knob nothing here runs. */
    var toolsKnob = el.getAttribute("tools") || "";
    if (toolsKnob && toolsKnob !== "false" && saveWrap) {
      var startTools = function () {
        var vers0 = (typeof vers !== "undefined") ? vers : null;
        window.lcMetrics.tools(wrap, {
          tools: toolsKnob, bar: saveWrap, scope: "page", path: benchPath,
          source: function () { return ta.value; }, scopeEl: function () { return out; }, goto: padGoto,
          versions: vers0 ? { panel: vers0, opts: (typeof versOpts !== "undefined") ? versOpts : null } : null
        });
      };
      /* the plugin may ride the bench and land after this host (xray_edit: loadBenchPlugins) */
      if (window.lcMetrics && window.lcMetrics.tools) startTools();
      else { wrap._lcToolsInit = startTools; wrap.setAttribute("data-lc-tools-pending", "1"); }
    }

    /* ── WIRES: the preview's model is what its text declares ──────────────
       A student (Michel, 2026-10-08): the dataset fence deleted, the grid
       still showed its rows; the id renamed, nothing visibly broke. The
       registry is page-wide and forgot nothing, so a wire kept finding the
       old object. Two rules now. (1) An id this pad declared and no longer
       does leaves the registry with the render — no save, no reload.
       (2) A wire (source= master= bound= target=) to an id the page does not
       have is DRAWN broken: a dashed frame naming the missing id on the
       block, one chip over the preview, data-lc-broken for a proof. */
    var WIRE_RE = /\b(source|master|bound|target)\s*=\s*"([^"]*)"/g, ID_RE = /#([A-Za-z_][\w-]*)/g;
    function wiresOf(text) {
      var lines = text.split("\n"), bl = blocksOf(text), ids = {}, wires = [], fence = null;
      for (var i = 0; i < lines.length; i++) {
        var t = lines[i].trim(), fm = t.match(/^(`{3,}|~{3,})/);
        if (fence) {
          if (fm && fm[1].charAt(0) === fence.charAt(0) && fm[1].length >= fence.length && /^(`{3,}|~{3,})$/.test(t)) { fence = null; continue; }
          /* A CLASS IS A DATASET: a class declared in the pad's own python is
             a legal source — the grid on it is wired, not broken (2026-10-16) */
          var cm = t.match(/^class\s+([A-Za-z_]\w*)\s*\(/);
          if (cm) ids[cm[1]] = true;
          continue;
        }
        if (fm) { fence = fm[1]; continue; }
        var ial = t.match(/^\{:(.*)\}$/);
        if (!ial) continue;
        var m;
        ID_RE.lastIndex = 0;
        while ((m = ID_RE.exec(ial[1]))) ids[m[1]] = true;
        WIRE_RE.lastIndex = 0;
        while ((m = WIRE_RE.exec(ial[1]))) {
          /* only a plain id is a wire to this page: an expression, a file or
             a repo path names something else */
          if (/^[A-Za-z_][\w-]*$/.test(m[2])) wires.push({ block: blockAt(bl, i), kind: m[1], id: m[2] });
        }
      }
      return { ids: ids, wires: wires };
    }
    var prevIds = {}, wiresEl = null, lastWires = null;
    /* an imported class registers after the render: look again then */
    document.addEventListener("lc-model-changed", function () { if (lastWires && wrap.isConnected) markWires(lastWires); });
    /* one source block = one top-level element — except a layout="beside"
       row or a layout="behind" stack, which stands for as many blocks as it
       holds (the scan folded them) */
    function blockEl(idx) {
      /* an incremental preview: one container per block (display: contents) */
      var bk = body.querySelectorAll(":scope > .lc-pad-blk");
      if (bk.length) { var c0 = bk[idx]; return c0 ? (c0.firstElementChild || c0) : null; }
      for (var i = 0; i < body.children.length; i++) {
        var c = body.children[i];
        if (c.classList.contains("lc-behind") && c.hasAttribute("data-lc-behind")) {
          var held = [].filter.call(c.children, function (x) { return !x.classList.contains("lc-behind-bar"); });
          if (idx < held.length) { var h = held[idx]; return h.classList.contains("lc-behind-pane") ? (h.firstElementChild || h) : h; }
          idx -= held.length; continue;
        }
        var kids = (c.classList.contains("lc-blocks") && c.hasAttribute("data-lc-beside")) ? [].filter.call(c.children, function (x) { return !x.classList.contains("lc-beside-grip"); }) : null;
        var n = kids ? kids.length : 1;
        if (idx < n) return kids ? kids[idx] : c;
        idx -= n;
      }
      return null;
    }
    function forgetGone(cur) {
      Object.keys(prevIds).forEach(function (id) {
        if (cur.ids[id] || !window.lcDatasets || !(id in window.lcDatasets)) return;
        delete window.lcDatasets[id];
        if (window.lcDatasetListeners) delete window.lcDatasetListeners[id];
      });
      prevIds = cur.ids;
    }
    function markWires(cur) {
      var broken = [];
      /* a reused block may still wear the last render's mark */
      body.querySelectorAll(".lc-mdpad-broken").forEach(function (e) { e.classList.remove("lc-mdpad-broken"); e.removeAttribute("data-lc-broken"); });
      cur.wires.forEach(function (w) {
        if (cur.ids[w.id]) return;
        if (window.lcDatasets && (w.id in window.lcDatasets)) return;   /* the page's own data */
        /* A CLASS AN IMPORT BROUGHT (Module 10, Michel 2026-12-02: «source
           «Listing» — no such id» on a plugged-in market): the class is
           known to the page once its python ran — a wire, not a break */
        if (w.kind === "source" && window.lcModels && window.lcModels[w.id]) return;
        var outside = document.getElementById(w.id) || document.getElementById("lc-pyrun-" + w.id);
        if (outside && !wrap.contains(outside)) return;                  /* a part of the page around */
        var label = w.kind + " «" + w.id + "»", el = blockEl(w.block);
        if (el && el.nodeType === 1) {
          el.classList.add("lc-mdpad-broken");
          el.setAttribute("data-lc-broken", (el.getAttribute("data-lc-broken") ? el.getAttribute("data-lc-broken") + ", " : "") + label);
        }
        broken.push(label);
      });
      if (broken.length) {
        if (!wiresEl) { wiresEl = document.createElement("div"); wiresEl.className = "lc-mdpad-wires"; wiresEl.setAttribute("role", "status"); }
        wiresEl.textContent = "⚠ " + broken.length + " broken wire" + (broken.length > 1 ? "s" : "") + ": " + broken.join(", ") + " — no such id on this page";
        if (wiresEl.parentNode !== out) out.insertBefore(wiresEl, out.firstChild);
        wrap.setAttribute("data-lc-broken", String(broken.length));
      } else {
        if (wiresEl && wiresEl.parentNode) wiresEl.parentNode.removeChild(wiresEl);
        wrap.removeAttribute("data-lc-broken");
      }
    }
    var padCache = [];   /* [{ key: a block's text, el: its container }] — the last preview */
    /* A PICTURE NEXT TO THE FILE (Michel, 2026-10-29: "why isn't fern.jpg
       visible in my cv? the file is in the same folder as the cv.md"): a
       relative image is read from where the text lives — the learner's
       bench for a saved pad, the page's repo otherwise — with the key, as
       the runner does for a page; the browser alone cannot reach a private
       repo's file by a relative name. */
    function healPreview() {
      if (!window.lcHealImages || !body.querySelector("img[src]")) return;
      var hr = null;
      try {
        if (benchPath && window.lcBench) { var tg = window.lcBench.target(wrap); if (tg && tg.repo && !tg.here) hr = { repo: tg.repo, path: window.lcBench.resolve(benchPath, wrap) }; }
        if (!hr) { var hostEl = wrap.closest && wrap.closest("[data-lc-src-path]"); if (hostEl && hostEl.dataset.lcSrcRepo) hr = { repo: hostEl.dataset.lcSrcRepo, path: hostEl.dataset.lcSrcPath }; }
      } catch (x) { hr = null; }
      if (!hr) return;
      /* said on the body: the page-level pass that follows heals these pictures from here too */
      body.setAttribute("data-lc-heal-repo", hr.repo); body.setAttribute("data-lc-heal-path", hr.path);
      window.lcHealImages(body, hr.repo, hr.path);
    }
    function render(text) {
      var v = typeof text === "string" ? text : ta.value;   /* a replay frame, else the editor */
      if (!window.marked) {
        body.innerHTML = "<pre>" + v.replace(/[&<]/g, function (c) { return c === "&" ? "&amp;" : "&lt;"; }) + "</pre>";
        return;
      }
      var inline = window.lcInlineIAL || function (h) { return h; };
      if (!deco) { body.innerHTML = inline(window.marked.parse(v)); healPreview(); return; }
      /* decorations: the runner's pipeline on the preview — IAL on its own
         paragraph, block IAL applied, then the same scan that upgrades a
         page's fences into components, and the cells inside them */
      var norm = window.lcNormIAL ? window.lcNormIAL(v) : v.replace(/([^\n])\n(\{:)/g, "$1\n\n$2");
      var cur = wiresOf(v);
      forgetGone(cur);                      /* what the text no longer declares is gone */
      /* ONLY WHAT CHANGED IS REBUILT (Michel, 2026-10-16: "never slow down
         interaction"). Each block of the text renders into its own container
         (display: contents — the layout sees its children), keyed by its
         text; a block whose text did not change keeps its container and
         every live part in it — the grid, the card, the class, the list.
         What spans blocks (a beside= row, a section accordion, footnotes,
         reference links) renders whole, as before. */
      /* a replay frame goes the same incremental way: a block the frame did
         not touch keeps its container, so the preview changes where the
         text changed and nowhere else (Michel, 2026-10-19: "avoid a visual
         flick") */
      var whole = /beside=|\blayout="?(?:beside|behind)|\.accordion|\.tabs\b|\[\^|^\s{0,3}\[[^\]]+\]:\s/m.test(v), kept = null;
      if (whole) {
        /* THE WHOLE PREVIEW, REBUILT WITHOUT A JOLT (Michel, 2026-10-29:
           "the whole mdpad is flickering for every key I type"): an app is
           one tabs fence, so every keystroke rebuilds it. What jolted was
           not the paint but the state lost with it — the tab that was open
           fell back to the first, the scroll went to the top, and the
           preview collapsed before growing back. The new tree is built off
           screen and swapped in one move; the open tab of every tabs block,
           the scroll and the height carry over. */
        var keep = { tabs: [].map.call(body.querySelectorAll(".lc-tabs"), function (t) {
                       return [].indexOf.call(t.querySelectorAll(":scope > .lc-tab-bar .lc-tab-btn"), t.querySelector(":scope > .lc-tab-bar .lc-tab-btn.active")); }),
                     scroll: body.scrollTop, h: body.offsetHeight };
        padCache = [];
        /* THE IMPORTS STAY (Michel, 2026-12-02: "the refresh takes minutes
           while I edit"): an import the last drawing already brought is
           carried into the new one as it is — not fetched, not run again —
           as a block that did not change is kept on the other road */
        var keptImp = {};
        [].forEach.call(body.querySelectorAll(".lc-runner-quiet"), function (w) {
          var r = w.querySelector(":scope > .lc-run");
          if (r && r.dataset.lcSrc && !keptImp[r.dataset.lcSrc]) keptImp[r.dataset.lcSrc] = w;
        });
        /* …AND SO DO THE RUNNERS (Michel, 2026-12-03, page 4: "when I try to add
           a chart … the editor is very slow"): the app's tabs run whole pages —
           the market, the POC and its own tabs — and every pause ran them all
           again. A runner asked the same (its file, its settings) is put back
           as drawn; a changed one runs anew */
        var keptRun = {};
        [].forEach.call(body.querySelectorAll(".lc-runner-embed[data-lc-runner-sig]:not(.lc-runner-quiet)"), function (w) {
          var outer = w.parentElement && w.parentElement.closest(".lc-runner");
          if (outer && body.contains(outer)) return;   /* a runner inside a runner of this preview goes with it */
          var k = w.getAttribute("data-lc-runner-sig");
          if (k && !keptRun[k]) keptRun[k] = w;
        });
        var next = document.createElement("div");
        next.innerHTML = inline(window.marked.parse(norm));
        if (keep.h) body.style.minHeight = keep.h + "px";
        while (body.firstChild) body.removeChild(body.firstChild);
        while (next.firstChild) body.appendChild(next.firstChild);
        if (window.lcApplyIAL) window.lcApplyIAL(body);
        if (window.lcImportSrc) [].forEach.call(body.querySelectorAll("p.import"), function (p) {
          var k = window.lcImportSrc(p), w = keptImp[k];
          if (w && p.parentNode) { p.parentNode.replaceChild(w, p); delete keptImp[k]; }
        });
        /* the runners are drawn by the scan (a tabs fence makes its panels
           then): the pool rides the preview, and a runner asked the same takes
           its drawing from it (runner.md) — a tab opened later too */
        body._lcRunPool = keptRun;
        kept = keep;                          /* restored below, once the scan has built the tabs */
      } else {
        var lines = v.split("\n"), fresh = [], used = [];
        if (!body.querySelector(":scope > .lc-pad-blk")) { padCache = []; body.innerHTML = ""; }
        blocksOf(v).forEach(function (bk) {
          var key = lines.slice(bk.start, bk.end + 1).join("\n"), hit = null;
          for (var i = 0; i < padCache.length && !hit; i++)
            if (!used[i] && padCache[i].key === key && padCache[i].el.parentNode === body) { hit = padCache[i]; used[i] = 1; }
          if (!hit) {
            var c = document.createElement("div");
            c.className = "lc-pad-blk";
            var src0 = window.lcNormIAL ? window.lcNormIAL(key) : key;
            c.innerHTML = inline(window.marked.parse(src0));
            if (window.lcApplyIAL) window.lcApplyIAL(c);
            hit = { key: key, el: c };
          }
          fresh.push(hit);
        });
        padCache.forEach(function (o, i) { if (!used[i] && o.el.parentNode) o.el.parentNode.removeChild(o.el); });
        var ref = body.firstChild;
        while (ref && !(ref.classList && ref.classList.contains("lc-pad-blk"))) ref = ref.nextSibling;
        fresh.forEach(function (o) {
          if (o.el === ref) { ref = ref.nextSibling; return; }
          body.insertBefore(o.el, ref);
        });
        padCache = fresh;
      }
      if (window.lcScanElement) window.lcScanElement(body);
      healPreview();
      if (kept) {
        /* the tabs exist now: the one that was open is pressed again (its
           panel is scanned on the way, as a tap would), the scroll and the
           height come back */
        [].forEach.call(body.querySelectorAll(".lc-tabs"), function (t, k) {
          var i = kept.tabs[k]; if (!(i > 0)) return;
          var b = t.querySelectorAll(":scope > .lc-tab-bar .lc-tab-btn")[i];
          if (b && !b.classList.contains("active")) b.click();
        });
        body.scrollTop = kept.scroll;
        setTimeout(function () { body.style.minHeight = ""; }, 400);
      }
      if (window.lcCellsRescan) window.lcCellsRescan();
      lastWires = cur;
      markWires(cur);                       /* a wire to nothing is drawn as such */
      if (appTitle) {
        var h1 = body.querySelector("h1");
        appTitle.textContent = (h1 && h1.textContent.trim()) || benchPath;
      }
    }
    /* ── FOCUS: the block under the caret, shown on both sides ── */
    var blocks = blocksOf(ta.value), lastFocus = -2;
    function caretLine() { return ta.value.slice(0, ta.selectionStart || 0).split("\n").length - 1; }
    /* the blocks are read from the text AS IT IS — a saved copy, a version
       brought back or a step Doc typed replaces the text without a keystroke,
       and a map kept from the starter left the later blocks with no bar
       (Michel, 2026-10-11: "works in some cases, not in others") */
    function caretBlock() { blocks = blocksOf(ta.value); return blockAt(blocks, caretLine()); }
    /* 👻 A PART THE PAGE DOES NOT SHOW (Michel, 2026-10-11: "in the editor,
       in an invisible component, an horizontal line with a short caption
       '🛢️ Dataset (invisible)'"): a dataset, a query — the caret is in it,
       the preview marks where it sits, so the reader still sees it exists. */
    var ghost = null;
    function cmpModel() {
      var c = window._lcPadComp || (window._lcPadComp = {});
      if (!c.model) c.model = fetch("{{ '/assets/component-model.json' | relative_url }}").then(function (r) { return r.json(); })
        .then(function (d) { return d.model || {}; }).catch(function () { return {}; });
      return c.model;
    }
    function ghostLine(idx, bl, el) {
      if (ghost) { ghost.remove(); ghost = null; }
      wrap.removeAttribute("data-lc-ghost");
      if (idx < 0 || !bl[idx] || !el) return;
      if (el.getBoundingClientRect().height > 2 && getComputedStyle(el).display !== "none") return;
      var L = ta.value.split("\n"), cls = "";
      for (var n = bl[idx].end; n >= bl[idx].start && !cls; n--) cls = ((L[n] || "").match(/^\s*\{:[^}]*?\.([\w-]+)/) || [])[1] || "";
      if (!cls) return;
      /* where it sits: the top of the next part that shows, else under the last.
         The incremental preview keeps one container per block (display:
         contents), so the neighbours are the other containers' children, not
         the part's own siblings — else the ghost sat above the title (Michel,
         2026-10-18: "not at the right place") */
      var shows = function (e) { return e && e.getBoundingClientRect().height > 2; };
      var hop = function (e, dir) {
        var n = e[dir];
        if (!n && e.parentElement && e.parentElement.classList.contains("lc-pad-blk")) {
          var c = e.parentElement[dir];
          while (c && !c.firstElementChild) c = c[dir];
          n = c ? (dir === "nextElementSibling" ? c.firstElementChild : c.lastElementChild) : null;
        }
        return n;
      };
      var y = null, nx = hop(el, "nextElementSibling");
      while (nx && !shows(nx)) nx = hop(nx, "nextElementSibling");
      var pv = hop(el, "previousElementSibling");
      while (pv && !shows(pv)) pv = hop(pv, "previousElementSibling");
      if (getComputedStyle(body).position === "static") body.style.position = "relative";
      if (nx) y = nx.offsetTop - 6; else if (pv) y = pv.offsetTop + pv.offsetHeight + 4; else y = 4;
      ghost = document.createElement("div");
      ghost.className = "lc-mdpad-ghost";
      ghost.style.top = y + "px";
      var cap = document.createElement("span");
      ghost.appendChild(cap);
      body.appendChild(ghost);
      cap.textContent = cls + " (invisible)";
      wrap.setAttribute("data-lc-ghost", cls);
      cmpModel().then(function (model) {
        var m = null; Object.keys(model).forEach(function (k) { if (k.replace(/[-_]/g, "").toLowerCase() === cls.replace(/[-_]/g, "").toLowerCase()) m = k; });
        if (m && ghost) cap.textContent = (model[m].icon ? model[m].icon + " " : "") + m + " (invisible)";
      });
    }
    function focusPreview(idx, bl) {
      bl = bl || blocks;
      body.querySelectorAll(".lc-mdpad-focus").forEach(function (e) { e.classList.remove("lc-mdpad-focus"); });
      if (idx < 0 || !bl[idx]) return;
      var target = null, hm = bl[idx].head.match(/^\s*#{1,6}\s+(.*)$/);
      if (hm) {
        var want = hm[1].replace(/[*_`#]/g, "").trim().toLowerCase();
        var hs = body.querySelectorAll("h1,h2,h3,h4,h5,h6");
        for (var i = 0; i < hs.length && !target; i++)
          if (hs[i].textContent.trim().toLowerCase() === want) target = hs[i];
      }
      if (!target) target = blockEl(idx);
      ghostLine(idx, bl, target);
      if (!target) return;
      void target.offsetWidth;
      target.classList.add("lc-mdpad-focus");
      /* bring it into the preview's own view — never scroll the page */
      var scroller = body === out ? out : body;
      var box = scroller.getBoundingClientRect(), r = target.getBoundingClientRect();
      if (r.top < box.top) scroller.scrollTop -= (box.top - r.top) + 8;
      else if (r.bottom > box.bottom) scroller.scrollTop += (r.bottom - box.bottom) + 8;
    }
    /* ── COLOURS IN THE SOURCE (Michel, 2026-10-08: "to help learners match
       the components"). The mirror under the textarea already holds every
       line (the piano); now the line is painted — a fence and its body
       muted, a {: … } decoration on its own lighter band with the class,
       the #id and each knob in their colours, headings, links, emphasis —
       and the textarea's own text is transparent over it, caret kept.
       One painter, line by line; the fence state carries across lines. */
    var FENCE_RE = /^\s*(`{3,}|~{3,})/;
    /* the painter is shared with the read-only .code snippets (widgets.md):
       a snippet on the lesson and the pad beside it wear the same colours */
    function paintLine(raw, fence) { return window.lcPaintMdLine(raw, fence); }
    /* ── ⚠️ ERRORS IN THE GUTTER (Michel, 2026-10-16: "check that errors —
       syntax, etc — are detected and displayed in the gutter, including
       inside the py fence"). The markdown is read line by line (a fence that
       never closes, a decoration without its }, a knob without its closing
       quote); each python fence is compiled by the page's own MicroPython —
       compile only, nothing runs. The line wears ⚠ in the gutter and a red
       tint; one line under the pad says what and where. */
    var pyLint = {}, errsEl = null;
    function lintLines(lines) {
      var e = {}, fence = null, at = -1, info = "", body = [];
      dtTally = padDoctest ? { pass: 0, total: 0 } : null;
      lines.forEach(function (l, n) {
        var m = FENCE_RE.exec(l), t = l.trim();
        if (fence === null && m) { fence = m[1]; at = n; info = t.slice(m[1].length).trim().toLowerCase(); body = []; return; }
        if (fence !== null) {
          if (m && t.indexOf(fence) === 0 && /^[`~]+$/.test(t)) {
            if (/^py(thon)?\b/.test(info) || /^\{:.*\.model\b/.test((lines[n + 1] || "").trim())) pyCheck(body, at + 1, e);
            fence = null;
          } else body.push(l);
          return;
        }
        if (/^\s*\{:/.test(l)) {
          if (!/\}\s*$/.test(l)) e[n] = "a decoration closes with }";
          else if ((l.match(/"/g) || []).length % 2) e[n] = "a knob's value is missing its closing quote";
        }
      });
      if (fence !== null) e[at] = "this fence never closes: " + fence + " alone on a line ends it";
      /* the examples' tally, for a proof and a screen reader: "3/4" passed */
      if (dtTally && dtTally.total) wrap.setAttribute("data-lc-doctest", dtTally.pass + "/" + dtTally.total);
      else wrap.removeAttribute("data-lc-doctest");
      return e;
    }
    function pyCheck(body, first, e) {
      /* the class line's source= is lifted as the runner lifts it */
      var code = body.join("\n").replace(/^([ \t]*class\s+\w+\s*\([^)]*?),\s*source\s*=\s*(["'])[^"']+\2\s*\)/mg, "$1)");
      var r = pyLint[code];
      if (r === undefined) {
        pyLint[code] = null;
        var mpP = window.lcMpy ? window.lcMpy() : window._lcMpReady;
        if (mpP) mpP.then(function (mp) {
          try { (mp.runPython || mp.exec).call(mp, "compile(" + JSON.stringify(code) + ", 'pad', 'exec')"); pyLint[code] = false; }
          catch (x) {
            var t = String((x && (x.message || x)) || ""), ln = /File "pad", line (\d+)/.exec(t);
            var last = t.split("\n").map(function (s) { return s.trim(); }).filter(Boolean).pop() || "SyntaxError";
            pyLint[code] = { line: ln ? parseInt(ln[1], 10) : 1, msg: last.replace(/^SyntaxError: /, "python: ") };
          }
          paintPiano();
        });
        return;
      }
      if (r) { e[first + Math.min(Math.max(r.line, 1), Math.max(body.length, 1)) - 1] = r.msg; return; }
      if (padDoctest) dtCheck(code, first, e);
      if (padMypy && window.lcTypeLint) {
        window.lcTypeLint(code, { strict: padMypy !== "loose" }).forEach(function (p) {
          var at = first + p.line - 1;
          if (p.severity === "error" && e[at] === undefined) e[at] = "mypy: " + p.msg + (p.code ? "  [" + p.code + "]" : "");
        });
      }
    }
    /* doctest per fence: a fence's text runs once it has rested 400 ms,
       its verdict kept by its text — typing elsewhere reruns nothing */
    var dtRes = {}, dtWait = {}, dtTally = null;
    function dtCheck(code, first, e) {
      if (code.indexOf(">>>") < 0 || !window.lcPyDoctestFence) return;
      var r = dtRes[code];
      if (r === undefined) {
        var w = dtWait[first];
        if (w) { clearTimeout(w.t); if (dtRes[w.code] === null) delete dtRes[w.code]; }
        dtRes[code] = null;
        dtWait[first] = { code: code, t: setTimeout(function () {
          delete dtWait[first];
          var mpP = window.lcMpy ? window.lcMpy() : window._lcMpReady;
          if (mpP) mpP.then(function (mp) { dtRes[code] = window.lcPyDoctestFence(mp, code); paintPiano(); });
        }, 400) };
        return;
      }
      if (!r) return;
      if (!Array.isArray(r)) {
        if (e[first] === undefined) e[first] = "doctest: the code stops before its examples — " + r.error;
        return;
      }
      r.forEach(function (row) {
        if (dtTally) { dtTally.total++; if (row.ok) dtTally.pass++; }
        if (row.ok) return;
        var at = first + row.line - 1, what = row.source.split("\n")[0];
        if (e[at] !== undefined) return;
        e[at] = "doctest: " + what + (row.err ? " → raised " + row.err
          : " → got " + (row.got || "nothing") + ", expected " + (row.want || "nothing"));
      });
    }
    function showErrs(e) {
      var ns = Object.keys(e).map(Number).sort(function (a, b) { return a - b; });
      if (!ns.length) {
        if (errsEl && errsEl.parentNode) errsEl.parentNode.removeChild(errsEl);
        wrap.removeAttribute("data-lc-errors");
        return;
      }
      /* the words stay with the editor (Michel, 2026-10-16: "in the gutter,
         not in a third column"): ⚠ beside the number, the message on its own
         line's right end; a screen reader hears them from the pad's status */
      if (!errsEl) { errsEl = document.createElement("div"); errsEl.className = "lc-mdpad-errs"; errsEl.setAttribute("role", "status"); }
      errsEl.textContent = ns.map(function (n) { return "line " + (n + 1) + ": " + e[n]; }).join(" · ");
      if (errsEl.parentNode !== wrap) wrap.appendChild(errsEl);
      wrap.setAttribute("data-lc-errors", ns.map(function (n) { return n + 1; }).join(","));
    }
    function paintPiano() {
      if (!keysEl) return;
      var cs = getComputedStyle(ta);
      ["fontFamily", "fontSize", "lineHeight", "letterSpacing", "tabSize", "paddingTop", "paddingLeft",
       "paddingBottom", "borderTopWidth", "borderLeftWidth", "borderRightWidth", "borderBottomWidth"]
        .forEach(function (k) { keysEl.style[k] = cs[k]; });
      /* the textarea's scrollbar narrows ITS text; mirror that or long lines wrap apart */
      var bar = ta.offsetWidth - ta.clientWidth - parseFloat(cs.borderLeftWidth) - parseFloat(cs.borderRightWidth);
      keysEl.style.paddingRight = (parseFloat(cs.paddingRight) + Math.max(0, bar)) + "px";
      /* fence: null outside, else its info string ("csv", "" …) — a CSV
         fence paints its columns in turns */
      var lines = ta.value.split("\n"), now = caretBlock(), here = caretLine(), html = "", li = 0, fence = null;
      var errs = lintLines(lines);
      function line(n) {
        var ial = fence === null && numbers && lines[n].match(/^\s*\{:(.*)\}\s*$/);
        var ic = ial ? ialIcon(ial[1]) : "";
        var h = "<div class='ln" + (n === here ? " here" : "") + (errs[n] ? " err" : "") + "' data-n='" + (n + 1) + "'" +
          (errs[n] ? " data-err='" + escHtml(errs[n]).replace(/'/g, "&#39;") + "'" : "") +
          (ic ? " data-ic='" + ic + "'" + (icGlyph(ic) ? " data-ick='g'" : "") +
                " data-icn='" + ((ial[1].match(/(?:^|\s)\.([A-Za-z][\w-]*)/) || [])[1] || "") + "'" : "") +
          ">" + paintLine(lines[n], fence) + "</div>";
        var m = FENCE_RE.exec(lines[n]);
        if (m) fence = fence === null ? lines[n].trim().slice(m[1].length).trim() : null;
        return h;
      }
      blocks.forEach(function (b, i) {
        for (; li < b.start; li++) html += line(li);
        html += "<div class='" + (i % 2 ? "k1" : "k0") + (i === now ? " now" : "") + "'>";
        for (; li <= b.end; li++) html += line(li);
        html += "</div>";
      });
      for (; li < lines.length; li++) html += line(li);
      keysEl.innerHTML = html;
      lightWires(lines);
      lightFinds(lines);
      showErrs(errs);
      keysEl.scrollTop = ta.scrollTop;
      if (one) one.sync();
    }
    /* ── THE WIRES OF THE ID UNDER THE CARET (Michel, 2026-10-11: "highlight
       all occurrences of an id when the cursor is there — prefixed by #, or
       inside quotes, or even inside a sql from/join clause — so learners see
       the wires faster"). An id is wired where the page connects by it:
       #dogs declares, source="dogs" reads, FROM dogs queries, {= dogs.count }
       counts, button.page.dogs reaches. With the caret on one of those, all
       of them light up; a word that is only prose lights nothing. */
    function wireRanges(line, tok) {
      var e = tok.replace(/[-]/g, "\\-"), out = [], m, re;
      var pats = [new RegExp("#(" + e + ")(?![\\w-])", "g"),
                  new RegExp("([\"'])(" + e + ")\\1", "g"),
                  new RegExp("\\b(?:from|join)\\s+(" + e + ")(?![\\w-])", "gi"),
                  new RegExp("\\{=\\s*(" + e + ")(?![\\w-])", "g"),
                  new RegExp("\\.page\\.(" + e + ")(?![\\w-])", "g")];
      pats.forEach(function (re) {
        while ((m = re.exec(line))) {
          var at = m.index + m[0].lastIndexOf(tok);
          if (!out.some(function (r) { return r[0] === at; })) out.push([at, at + tok.length]);
        }
      });
      return out;
    }
    function caretWord() {
      var v = ta.value, p = ta.selectionStart || 0, a = p, b = p;
      if (ta.selectionEnd !== ta.selectionStart) return null;
      while (a > 0 && /[\w-]/.test(v.charAt(a - 1))) a--;
      while (b < v.length && /[\w-]/.test(v.charAt(b))) b++;
      if (b <= a) return null;
      var ls = v.lastIndexOf("\n", a - 1) + 1;
      return { tok: v.slice(a, b), line: v.slice(0, a).split("\n").length - 1, col: a - ls };
    }
    function wrapRange(div, s0, s1, cls) {
      var walker = document.createTreeWalker(div, NodeFilter.SHOW_TEXT), node, pos = 0, hits = [];
      while ((node = walker.nextNode())) {
        var len = node.data.length, a = Math.max(s0, pos), b = Math.min(s1, pos + len);
        if (a < b) hits.push([node, a - pos, b - pos]);
        pos += len;
      }
      hits.forEach(function (h) {
        var n = h[0];
        if (h[2] < n.data.length) n.splitText(h[2]);
        var mid = h[1] > 0 ? n.splitText(h[1]) : n;
        var span = document.createElement("span");
        span.className = cls || "md-wire";
        mid.parentNode.insertBefore(span, mid);
        span.appendChild(mid);
      });
    }
    function lightWires(lines) {
      wrap.removeAttribute("data-lc-wire");
      if (document.activeElement !== ta) return;
      var w = caretWord();
      if (!w || !/^[A-Za-z_]/.test(w.tok)) return;
      var own = wireRanges(lines[w.line] || "", w.tok);
      if (!own.some(function (r) { return r[0] === w.col; })) return;
      wrap.setAttribute("data-lc-wire", w.tok);
      lines.forEach(function (l, n) {
        var rs = wireRanges(l, w.tok);
        if (!rs.length) return;
        var div = keysEl.querySelector(".ln[data-n='" + (n + 1) + "']");
        if (div) rs.slice().reverse().forEach(function (r) { wrapRange(div, r[0], r[1]); });
      });
    }
    /* ── 🔍 THE FINDER (Michel, 2026-10-11: "a find function in the editor,
       with a floating finder, and up/down arrows"). ⌘F / Ctrl+F in the
       editor, or the 🔍 at its corner, floats a box over the text: every
       match glows, the current one brighter; ↑ ↓ (or Enter, ⇧Enter) walk
       them, Esc closes and leaves the caret on the one you were on. */
    var fnd = { q: "", hits: [], at: -1, box: null, input: null, count: null };
    function findHits() {
      fnd.hits = [];
      if (!fnd.q) return;
      var v = ta.value.toLowerCase(), q = fnd.q.toLowerCase(), i = v.indexOf(q);
      while (i >= 0) { fnd.hits.push([i, i + q.length]); i = v.indexOf(q, i + Math.max(1, q.length)); }
    }
    function lightFinds(lines) {
      if (!fnd.box || !fnd.hits.length || !keysEl) return;
      var starts = [], pos = 0;
      lines.forEach(function (l) { starts.push(pos); pos += l.length + 1; });
      var byLine = {};
      fnd.hits.forEach(function (h, k) {
        var n = 0; while (n + 1 < starts.length && starts[n + 1] <= h[0]) n++;
        (byLine[n] = byLine[n] || []).push([h[0] - starts[n], h[1] - starts[n], k === fnd.at]);
      });
      Object.keys(byLine).forEach(function (n) {
        var div = keysEl.querySelector(".ln[data-n='" + (+n + 1) + "']");
        if (!div) return;
        byLine[n].slice().reverse().forEach(function (r) {
          wrapRange(div, r[0], Math.min(r[1], div.textContent.length), r[2] ? "md-find md-find-at" : "md-find");
        });
      });
    }
    function findShow() {
      var n = fnd.hits.length;
      fnd.count.textContent = n ? (fnd.at + 1) + "/" + n : (fnd.q ? "0/0" : "");
      fnd.box.classList.toggle("none", !!fnd.q && !n);
      wrap.setAttribute("data-lc-find", fnd.q ? String(n) : "");
      if (fnd.at >= 0 && n) {
        var h = fnd.hits[fnd.at], line = ta.value.slice(0, h[0]).split("\n").length;
        var div = keysEl && keysEl.querySelector(".ln[data-n='" + line + "']");
        var lh = parseFloat(getComputedStyle(ta).lineHeight) || 18;
        var y = div ? div.offsetTop : (line - 1) * lh;
        if (y < ta.scrollTop + lh || y > ta.scrollTop + ta.clientHeight - 2 * lh)
          ta.scrollTop = Math.max(0, y - ta.clientHeight / 3);
        if (one) one.reveal(h[0]);
        ta.setSelectionRange(h[0], h[1]);
      }
      if (keysEl) { paintPiano(); keysEl.scrollTop = ta.scrollTop; }
    }
    function findStep(d) {
      var n = fnd.hits.length; if (!n) return;
      fnd.at = ((fnd.at < 0 ? (d > 0 ? -1 : 0) : fnd.at) + d + n) % n;
      findShow();
    }
    function findClose() {
      if (!fnd.box) return;
      var h = fnd.at >= 0 ? fnd.hits[fnd.at] : null;
      fnd.box.remove(); fnd.box = null; fnd.hits = []; fnd.at = -1;
      wrap.removeAttribute("data-lc-find");
      ta.focus();
      if (h) ta.setSelectionRange(h[0], h[1]);
      if (keysEl) paintPiano();
    }
    function findOpen() {
      if (wrap.classList.contains("lc-mdpad-folded")) setFold(false);
      var pre = ta.selectionEnd > ta.selectionStart && ta.value.slice(ta.selectionStart, ta.selectionEnd).indexOf("\n") < 0
        ? ta.value.slice(ta.selectionStart, ta.selectionEnd) : "";
      if (!fnd.box) {
        var box = document.createElement("div");
        box.className = "lc-mdpad-find";
        box.innerHTML = "<span class='ic'>🔍</span><input type='search' placeholder='Find' aria-label='Find in the text'>" +
          "<span class='n'></span><button type='button' data-d='-1' title='Previous (⇧Enter)'>↑</button>" +
          "<button type='button' data-d='1' title='Next (Enter)'>↓</button><button type='button' data-x title='Close (Esc)'>✕</button>";
        (src || wrap).appendChild(box);
        fnd.box = box; fnd.input = box.querySelector("input"); fnd.count = box.querySelector(".n");
        fnd.input.addEventListener("input", function () {
          fnd.q = fnd.input.value; findHits();
          var c = ta.selectionStart || 0, k = 0;
          while (k < fnd.hits.length && fnd.hits[k][0] < c) k++;
          fnd.at = fnd.hits.length ? k % fnd.hits.length : -1;
          findShow();
        });
        fnd.input.addEventListener("keydown", function (e) {
          if (e.key === "Enter") { e.preventDefault(); findStep(e.shiftKey ? -1 : 1); }
          else if (e.key === "ArrowDown") { e.preventDefault(); findStep(1); }
          else if (e.key === "ArrowUp") { e.preventDefault(); findStep(-1); }
          else if (e.key === "Escape") { e.preventDefault(); findClose(); }
        });
        box.addEventListener("click", function (e) {
          var b = e.target.closest("button"); if (!b) return;
          if (b.hasAttribute("data-x")) findClose(); else findStep(+b.getAttribute("data-d"));
        });
      }
      if (pre) fnd.input.value = pre;
      fnd.input.focus(); fnd.input.select();
      fnd.input.dispatchEvent(new Event("input"));
    }
    ta.addEventListener("keydown", function (e) {
      if ((e.metaKey || e.ctrlKey) && !e.altKey && (e.key === "f" || e.key === "F")) { e.preventDefault(); findOpen(); }
      else if (e.key === "Escape" && fnd.box) { e.preventDefault(); findClose(); }
    });
    /* ── THE TEXT AS A PROGRAM (Michel, 2026-10-11: "ctrl-click on an id ref
       to jump to the id · a rename with propagation · shortcuts to move
       blocks up/down and to put one beside the next"). Every move is ONE
       edit — one ⌘Z undoes it — and only wires count: prose never moves. */
    function editSpan(a, b, text, selA, selB) {
      if (one && !one.may(ta.value.slice(0, a) + text + ta.value.slice(b))) return false;
      if (one) one.busy(true);
      ta.focus();
      ta.setSelectionRange(a, b);
      var ok = false;
      /* the pad's own edit, not the learner's typing (the trace, progress.md) */
      /* insertText types into WHATEVER holds the focus: when the text cannot take it (hidden
         behind the bricks, a field of the inspector focused), the value is written directly */
      if (document.activeElement === ta)
        try { ok = document.execCommand && (window.lcTrace ? window.lcTrace.quiet(function () { return document.execCommand("insertText", false, text); }) : document.execCommand("insertText", false, text)); } catch (e) {}
      if (!ok) {
        ta.value = ta.value.slice(0, a) + text + ta.value.slice(b);
        ta.dispatchEvent(new Event("input", { bubbles: true }));
      }
      if (selA != null) ta.setSelectionRange(selA, selB == null ? selA : selB);
      blocks = blocksOf(ta.value); focusNow();
      if (one) { one.busy(false); one.sync(); }
      return true;
    }
    function lineStarts(v) { var st = [0]; for (var i = 0; i < v.length; i++) if (v.charAt(i) === "\n") st.push(i + 1); return st; }
    /* every wire of tok in the text, as absolute [from, to] */
    function placesOf(tok) {
      var v = ta.value, st = lineStarts(v), out = [];
      v.split("\n").forEach(function (l, n) {
        wireRanges(l, tok).forEach(function (r) { out.push([st[n] + r[0], st[n] + r[1], /^#/.test(l.slice(r[0] - 1, r[0])) ]); });
      });
      return out.sort(function (x, y) { return x[0] - y[0]; });
    }
    /* the wire under the caret, or null when the caret is on prose */
    function wireHere() {
      var w = caretWord();
      if (!w || !/^[A-Za-z_]/.test(w.tok)) return null;
      var lines = ta.value.split("\n");
      if (!wireRanges(lines[w.line] || "", w.tok).some(function (r) { return r[0] === w.col; })) return null;
      return w;
    }
    function flashAt(pos) {
      var line = ta.value.slice(0, pos).split("\n").length;
      var lh = parseFloat(getComputedStyle(ta).lineHeight) || 18;
      var div = keysEl && keysEl.querySelector(".ln[data-n='" + line + "']");
      var y = div ? div.offsetTop : (line - 1) * lh;
      if (y < ta.scrollTop || y > ta.scrollTop + ta.clientHeight - 2 * lh) ta.scrollTop = Math.max(0, y - ta.clientHeight / 3);
      if (keysEl) {
        keysEl.scrollTop = ta.scrollTop;
        setTimeout(function () {
          var d = keysEl.querySelector(".ln[data-n='" + line + "']");
          if (d) { d.classList.add("md-flash"); setTimeout(function () { d.classList.remove("md-flash"); }, 900); }
        }, 300);
      }
    }
    /* ⌘-click (Ctrl-click): a use jumps to its #declaration; on the
       declaration, it walks the uses one by one */
    function jumpWire() {
      if (ta.selectionEnd !== ta.selectionStart) ta.setSelectionRange(ta.selectionStart, ta.selectionStart);
      var w = wireHere(); if (!w) return false;
      var all = placesOf(w.tok), here = ta.selectionStart;
      var decl = all.filter(function (r) { return r[2]; })[0];
      var target;
      if (decl && !(here >= decl[0] && here <= decl[1])) target = decl;
      else {
        var uses = all.filter(function (r) { return !r[2]; });
        target = uses.filter(function (r) { return r[0] > here; })[0] || uses[0];
      }
      if (!target) return false;
      if (one && !one.reveal(target[0])) return false;
      ta.focus(); ta.setSelectionRange(target[0], target[1]);
      flashAt(target[0]); focusNow();
      wrap.setAttribute("data-lc-jumped", ta.value.slice(0, target[0]).split("\n").length);
      return true;
    }
    ta.addEventListener("click", function (e) {
      if (!(e.metaKey || e.ctrlKey)) return;
      setTimeout(jumpWire, 0);              /* after the browser placed the caret */
    });
    function cmdHeld(e) { wrap.toggleAttribute("data-lc-cmd", !!(e.metaKey || e.ctrlKey)); }
    ta.addEventListener("mousemove", cmdHeld);
    ta.addEventListener("keyup", cmdHeld);
    ta.addEventListener("mouseleave", function () { wrap.removeAttribute("data-lc-cmd"); });

    /* F2: rename an id — every wire that names it, nothing else */
    var ren = null;
    function renameClose() { if (ren) { ren.box.remove(); ren = null; ta.focus(); } }
    function renameOpen() {
      var w = wireHere();
      if (!w) { window.lcxToast && window.lcxToast("Put the caret on an id first — #dogs, source=\"dogs\", FROM dogs…", false); return; }
      renameClose();
      var places = placesOf(w.tok);
      var box = document.createElement("div");
      box.className = "lc-mdpad-find lc-mdpad-rename";
      box.innerHTML = "<span class='ic'>✏️</span><span class='from'></span><span>→</span>" +
        "<input type='text' aria-label='New id' spellcheck='false'><span class='n'></span>" +
        "<button type='button' data-ok title='Rename (Enter)'>↵</button><button type='button' data-x title='Cancel (Esc)'>✕</button>";
      box.querySelector(".from").textContent = w.tok;
      (src || wrap).appendChild(box);
      var inp = box.querySelector("input"), n = box.querySelector(".n"), okBtn = box.querySelector("[data-ok]");
      ren = { box: box, tok: w.tok };
      function why(v) {
        if (!/^[a-z_][a-z0-9_]*$/.test(v)) return "snake_case: small letters, digits, _";
        if (v !== w.tok && placesOf(v).length) return "#" + v + " is taken";
        return "";
      }
      function check() {
        var v = inp.value.trim(), bad = v === w.tok ? "" : why(v);
        box.classList.toggle("none", !!bad);
        n.textContent = bad || (places.length + " place" + (places.length === 1 ? "" : "s"));
        okBtn.disabled = !!bad || v === w.tok;
      }
      function go() {
        var v = inp.value.trim();
        if (v === w.tok || why(v)) return;
        var text = ta.value, out = "", at = 0, caret = ta.selectionStart, shift = 0;
        places.forEach(function (r) {
          out += text.slice(at, r[0]) + v; at = r[1];
          if (r[1] <= caret) shift += v.length - w.tok.length;
        });
        out += text.slice(at);
        /* one edit, from the first place to the last: one ⌘Z */
        var a = places[0][0], b = places[places.length - 1][1];
        var tail = text.length - b;
        renameClose();
        editSpan(a, b, out.slice(a, out.length - tail), caret + shift);
        wrap.setAttribute("data-lc-renamed", w.tok + ">" + v);
        window.lcxToast && window.lcxToast("✏️ " + w.tok + " → " + v + " · " + places.length + " place" + (places.length === 1 ? "" : "s"), true);
      }
      inp.value = w.tok; check();
      inp.addEventListener("input", check);
      inp.addEventListener("keydown", function (e) {
        if (e.key === "Enter") { e.preventDefault(); go(); }
        else if (e.key === "Escape") { e.preventDefault(); renameClose(); }
      });
      box.addEventListener("click", function (e) {
        var b = e.target.closest("button"); if (!b) return;
        if (b.hasAttribute("data-x")) renameClose(); else go();
      });
      inp.focus(); inp.select();
    }

    /* ⌥↑ ⌥↓ move the block under the caret past its neighbour — words and
       decoration together, the gap kept */
    function moveBlock(dir) {
      var v = ta.value, L = v.split("\n"), bs = blocksOf(v), st = lineStarts(v);
      var line = v.slice(0, ta.selectionStart).split("\n").length - 1;
      var i = blockAt(bs, line); if (i < 0) return false;
      var j = i + dir; if (j < 0 || j >= bs.length) return false;
      var A = dir < 0 ? bs[j] : bs[i], B = dir < 0 ? bs[i] : bs[j];   /* A above B */
      var a = st[A.start], b = B.end + 1 < st.length ? st[B.end + 1] - 1 : v.length;
      var la = L.slice(A.start, A.end + 1), gap = L.slice(A.end + 1, B.start), lb = L.slice(B.start, B.end + 1);
      var off = ta.selectionStart - st[bs[i].start];
      var text = lb.concat(gap, la).join("\n");
      /* where the moved block now starts */
      var mine = dir < 0 ? a : a + lb.concat(gap).join("\n").length + 1;
      editSpan(a, b, text, mine + off);
      flashAt(mine);
      return true;
    }
    /* 🧱 BRICKS (plugins/bricks.md, lab only; Michel, 2026-11-30, "go bricks"):
       the pad's own block operations, handed to the brick board — no second
       editor. The board reads the blocks, swaps two neighbouring runs (a
       group moves as one), sets a block's layout through the same layoutBlock
       the keys use, and sets or clears one attribute on a block's decoration.
       Every change is one editSpan: one ⌘Z, the preview follows. */
    /* the board's edits go to the TEXT, never to a field that holds the focus (the inspector's):
       the pad writes through insertText, which types into whatever is focused */
    function _brickEdit(fn) { return function () { var ae = document.activeElement; if (ae && ae !== ta && ae.blur) ae.blur(); return fn.apply(this, arguments); }; }
    wrap._lcBricks = {
      list: function () {
        var v = ta.value, L = v.split("\n");
        return blocksOf(v).map(function (b) {
          var deco = "";
          for (var n = b.end; n >= b.start; n--) if (/^\s*\{:.*\}\s*$/.test(L[n])) { deco = L[n]; break; }
          return { start: b.start, end: b.end, head: b.head, text: L.slice(b.start, b.end + 1).join("\n"), deco: deco };
        });
      },
      /* two adjacent runs of blocks [a..b] and [c..d], c = b + 1: they trade places */
      swap: function (a, b, c, d) {
        var v = ta.value, L = v.split("\n"), bs = blocksOf(v), st = lineStarts(v);
        if (a < 0 || d >= bs.length || c !== b + 1) return false;
        var x = st[bs[a].start], y = bs[d].end + 1 < st.length ? st[bs[d].end + 1] - 1 : v.length;
        var up = L.slice(bs[a].start, bs[b].end + 1), gap = L.slice(bs[b].end + 1, bs[c].start), dn = L.slice(bs[c].start, bs[d].end + 1);
        editSpan(x, y, dn.concat(gap, up).join("\n"), x);
        return true;
      },
      layout: function (i, how) {
        var bs = blocksOf(ta.value), st = lineStarts(ta.value);
        if (!bs[i]) return false;
        ta.setSelectionRange(st[bs[i].start], st[bs[i].start]);
        return layoutBlock(how || "");
      },
      /* name="value" on block i's decoration; value null takes it off; a block
         without a decoration gets one */
      attr: function (i, name, value) {
        var v = ta.value, L = v.split("\n"), bs = blocksOf(v), st = lineStarts(v), b = bs[i];
        if (!b) return false;
        var k = -1;
        for (var n = b.end; n >= b.start; n--) if (/^\s*\{:.*\}\s*$/.test(L[n])) { k = n; break; }
        var re = new RegExp("\\s+" + name + "=(\"[^\"]*\"|\\S+)");
        if (k < 0) {
          if (value == null) return true;
          var endAt = st[b.end] + L[b.end].length;
          editSpan(endAt, endAt, "\n{: " + name + '="' + value + '" }', endAt);
          return true;
        }
        var d = L[k], nd = d.replace(re, "");
        if (value != null) nd = nd.replace(/\s*\}\s*$/, " " + name + '="' + value + '" }');
        if (nd === d) return true;
        if (/^\s*\{:\s*\}\s*$/.test(nd)) { editSpan(st[k] - 1, st[k] + d.length, "", st[k] - 1); return true; }
        editSpan(st[k], st[k] + d.length, nd, st[k]);
        return true;
      },
      /* a brick hovered: its part in the preview lights up, as the caret does
         in the text (Michel: "the preview part should blink a bit") */
      peek: function (i) { var bl = blocksOf(ta.value); focusPreview(i == null ? -1 : i, bl); },
      /* block i's live view in the preview (a beside row or a behind stack folds several blocks:
         the pad's own mapping) — Doc's Python calls a part's methods on it */
      view: function (i) { return blockEl(i); },
      /* a new block BEFORE block i (i = the count: at the end), blank lines around */
      insert: function (i, text) {
        var v = ta.value, bs = blocksOf(v), st = lineStarts(v);
        if (i >= bs.length) return this.add(text);
        var at = st[bs[i].start];
        editSpan(at, at, text + "\n\n", at);
        return true;
      },
      /* block i out, with the blank line after it */
      remove: function (i) {
        var v = ta.value, L = v.split("\n"), bs = blocksOf(v), st = lineStarts(v), b = bs[i];
        if (!b) return false;
        var a0 = st[b.start], z = b.end + 1 < st.length ? st[b.end + 1] : v.length;
        while (z < v.length && v.charAt(z) === "\n") z++;
        editSpan(a0, z, "", a0);
        return true;
      },
      /* a whole decoration line replaced (a type changed: .chart → .form) */
      deco: function (i, line) {
        var v = ta.value, L = v.split("\n"), bs = blocksOf(v), st = lineStarts(v), b = bs[i];
        if (!b) return false;
        for (var n = b.end; n >= b.start; n--) if (/^\s*\{:.*\}\s*$/.test(L[n])) { editSpan(st[n], st[n] + L[n].length, line, st[n]); return true; }
        var endAt = st[b.end] + L[b.end].length;
        editSpan(endAt, endAt, "\n" + line, endAt);
        return true;
      },
      /* a new block at the end, a blank line before it */
      add: function (text) {
        var v = ta.value.replace(/\s+$/, "");
        editSpan(0, ta.value.length, (v ? v + "\n\n" : "") + text + "\n", v.length);
        return true;
      }
    };
    ["swap", "layout", "attr", "insert", "remove", "deco", "add"].forEach(function (k) { wrap._lcBricks[k] = _brickEdit(wrap._lcBricks[k]); });
    /* ⌃⌥→ beside, ⌃⌥↑ behind, ⌃⌥← back below (Michel, 2026-10-24: "for the
       layout behind, I would appreciate a key shortcut too"): layout= on the
       block's decoration; one the block has none of gets one that says only
       its layout, and loses it again with ⌃⌥← (Michel, 2026-10-13: the red
       toast on a cell's sentence). beside="true", the first spelling, goes. */
    /* THE INNERMOST BLOCK (Michel, 2026-10-24: "when I'm in the accordion, on
       the form … it is applied to the accordion, not the form"): a caret inside
       a fence of markdown — an accordion, tabs, blocks — works on the blocks
       inside it, line numbers kept; a ### heading opens a section, and a
       block that starts one has nothing above it to stand by. */
    function blocksAround(v, line) {
      var L = v.split("\n"), bs = blocksOf(v), i = blockAt(bs, line), inSection = false;
      for (;;) {
        if (i < 0) break;
        var b = bs[i], open = L[b.start].trim(), fm = open.match(/^(`{3,}|~{3,})\s*(markdown|md)?\s*$/);
        if (!fm) break;
        var close = -1;
        for (var n = b.start + 1; n <= b.end; n++) { var t = L[n].trim(); if (t.charAt(0) === fm[1].charAt(0) && /^(`{3,}|~{3,})$/.test(t) && t.length >= fm[1].length) { close = n; break; } }
        if (close < 0 || line <= b.start || line >= close) break;
        var inner = blocksOf(L.slice(b.start + 1, close).join("\n")).map(function (x) {
          return { start: x.start + b.start + 1, end: x.end + b.start + 1, head: x.head };
        });
        var j = blockAt(inner, line); if (j < 0) return { bs: inner, i: -1 };
        bs = inner; i = j; inSection = true;
      }
      /* in a section, the first block of it has nothing above */
      var first = i >= 0 && (i === 0 || (inSection && /^\s*#{1,6}\s/.test(L[bs[i].start])));
      return { bs: bs, i: i, first: first };
    }
    function layoutBlock(how) {
      var v = ta.value, L = v.split("\n"), st = lineStarts(v);
      var line = v.slice(0, ta.selectionStart).split("\n").length - 1;
      var around = blocksAround(v, line), bs = around.bs, i = around.i; if (i < 0) return false;
      var k = -1;
      for (var n = bs[i].end; n >= bs[i].start; n--) if (/^\s*\{:.*\}\s*$/.test(L[n])) { k = n; break; }
      var none = function () { window.lcxToast && window.lcxToast("Nothing above to stand " + how, false); return true; };
      /* wide and float need no block above: they are about the page, not a neighbour */
      var needsAbove = how === "beside" || how === "behind";
      if (k < 0) {
        if (!how) return true;
        if (around.first && needsAbove) return none();
        var endAt = st[bs[i].end] + L[bs[i].end].length, c0 = ta.selectionStart;
        editSpan(endAt, endAt, '\n{: layout="' + how + '" }', c0);
        return true;
      }
      var d = L[k], nd = d.replace(/\s+beside=("[^"]*"|\S+)/, "");
      if (how) {
        if (around.first && needsAbove) return none();
        nd = /\blayout=/.test(nd) ? nd.replace(/\blayout=("[^"]*"|\S+)/, 'layout="' + how + '"') : nd.replace(/\s*\}\s*$/, ' layout="' + how + '" }');
      } else nd = nd.replace(/\s+layout=("[^"]*"|\S+)/, "");
      if (nd === d) return true;
      if (/^\s*\{:\s*\}\s*$/.test(nd)) {                       /* only the layout was in it: the line goes */
        var la = st[k] - 1, lb = st[k] + d.length, c1 = ta.selectionStart;
        editSpan(la, lb, "", c1 > lb ? c1 - (lb - la) : Math.min(c1, la));
        return true;
      }
      var caret = ta.selectionStart, delta = caret > st[k] + d.length ? nd.length - d.length : 0;
      editSpan(st[k], st[k] + d.length, nd, caret + delta);
      return true;
    }
    /* the layout the caret's block wears now: its decoration's layout=, the
       old beside="true", else below ("") */
    function layoutNow() {
      var v = ta.value, L = v.split("\n");
      var line = v.slice(0, ta.selectionStart).split("\n").length - 1;
      var around = blocksAround(v, line), bs = around.bs, i = around.i; if (i < 0) return null;
      var cur = "";
      for (var n = bs[i].end; n >= bs[i].start; n--) if (/^\s*\{:.*\}\s*$/.test(L[n])) {
        var m = L[n].match(/\blayout="?([\w-]+)/);
        cur = m ? m[1].toLowerCase() : (/\bbeside=("?true"?)/.test(L[n]) ? "beside" : "");
        break;
      }
      return { cur: cur, first: !!around.first };
    }
    /* ⌥⇧L — ONE KEY THAT CYCLES (Michel, 2026-11-14: "ctrl-alt doesn't work
       as expected … it's scrolling the page" — on a Mac a window manager
       takes ⌃⌥ + arrows before the page sees them). Read by the physical key
       (e.code), so any keyboard layout, and no ¬ typed. The toast says what
       was set. */
    var LAYOUTS = ["", "beside", "behind", "wide", "float", "center"];
    function layoutSay(how) { window.lcxToast && window.lcxToast("layout: " + (how || "below"), true); }
    ta.addEventListener("keydown", function (e) {
      if (e.key === "F2") { e.preventDefault(); renameOpen(); return; }
      if (e.altKey && e.shiftKey && !e.ctrlKey && !e.metaKey && e.code === "KeyL") {
        e.preventDefault();
        var now = layoutNow(); if (now === null) return;
        var at = LAYOUTS.indexOf(now.cur), next = LAYOUTS[(at + 1) % LAYOUTS.length];
        /* beside and behind need a block above: the first block skips them */
        while (now.first && (next === "beside" || next === "behind")) next = LAYOUTS[(LAYOUTS.indexOf(next) + 1) % LAYOUTS.length];
        layoutBlock(next);
        layoutSay(next);
        return;
      }
      if (!e.altKey || e.metaKey || e.shiftKey) return;
      /* ⌥↑ ⌥↓ move; ⌃⌥→ beside, ⌃⌥↑ behind, ⌃⌥← below — ⌥⇧ stays the
         system's word selection (Michel, 2026-10-12: "they interfere with selecting words") */
      if (!e.ctrlKey && e.key === "ArrowUp") moveBlock(-1);
      else if (!e.ctrlKey && e.key === "ArrowDown") moveBlock(1);
      else if (e.ctrlKey && e.key === "ArrowRight") layoutBlock("beside");
      else if (e.ctrlKey && e.key === "ArrowUp") layoutBlock("behind");
      else if (e.ctrlKey && e.key === "ArrowLeft") layoutBlock("");
      else if (e.ctrlKey && e.key === "ArrowDown") { layoutBlock("wide"); layoutSay("wide"); }
      else return;
      e.preventDefault();      /* a block at the edge stays put, the caret too */
    });
    /* lines offered from outside the pad (a code card's ⬇ Add): under the
       caret's line when the learner has placed one, else at the end — one
       edit, one ⌘Z, a blank line around so a decoration never glues wrong */
    var caretPlaced = false;
    ["click", "keyup", "focus"].forEach(function (ev) { ta.addEventListener(ev, function () { caretPlaced = true; }); });
    wrap._lcInsert = function (text) {
      var v = ta.value, t = String(text).replace(/\n+$/, "");
      var at = v.length;
      if (caretPlaced) { at = v.indexOf("\n", ta.selectionEnd); if (at < 0) at = v.length; }
      var before = v.slice(0, at), lead = !before.trim() ? "" : (/\n\n$/.test(before) ? "" : /\n$/.test(before) ? "\n" : "\n\n");
      var after = v.slice(at), trail = !after.trim() ? "" : (/^\n\n/.test(after) ? "" : /^\n/.test(after) ? "\n" : "\n\n");
      if (editSpan(at, at, lead + t + trail, at + lead.length + t.length) === false) return false;
      if (window.lcTrace) window.lcTrace.applied(wrap, t.length);   /* ⬇ Add wrote here */
      flashAt(at + lead.length);
      return true;
    };
    wrap._lcRename = function (to) { renameOpen(); if (ren) { var i = ren.box.querySelector("input"); i.value = to; i.dispatchEvent(new Event("input")); i.dispatchEvent(new KeyboardEvent("keydown", { key: "Enter", bubbles: true })); } };

    var findBtn = document.createElement("button");
    findBtn.type = "button"; findBtn.className = "lc-mdpad-findbtn";
    findBtn.textContent = "🔍"; findBtn.title = "Find in the text (⌘F)"; findBtn.setAttribute("aria-label", "Find in the text");
    findBtn.addEventListener("mousedown", function (e) { e.preventDefault(); });   /* keep the caret where it is */
    findBtn.addEventListener("click", function () { if (fnd.box) findClose(); else findOpen(); });
    pills.insertBefore(findBtn, pills.firstChild);
    /* ── 💡 COMPLETION (Michel, 2026-10-11: "code completion in the context —
       for sources (the id), component type names, knob names, knob values,
       with a picklist; on an empty line, 'for' proposes a form, and Tab
       flies over its blanks"). Everything it offers is read, not invented:
       the component model (classes, knobs, kinds), the pad's own text (ids,
       a dataset's columns) and the parts catalogue (the lines the course
       taught). Ctrl+Space opens it anywhere; typing opens it where it helps. */
    var MODEL_URL = "{{ '/assets/component-model.json' | relative_url }}";
    var PARTS_URL = "{{ '/bots/parts.yml' | relative_url }}";
    var cmp = window._lcPadComp || (window._lcPadComp = {});
    if (!cmp.model) cmp.model = fetch(MODEL_URL).then(function (r) { return r.json(); }).then(function (d) { return d.model || {}; }).catch(function () { return {}; });
    /* the course's own catalogue when the page is a course (agent.md reads it
       from the vault), else the site's */
    if (!cmp.parts) cmp.parts = (window.lcBotText ? window.lcBotText("parts.yml")
      : fetch(PARTS_URL).then(function (r) { return r.ok ? r.text() : ""; })).then(parseParts).catch(function () { return {}; });
    function parseParts(y) {                 /* the catalogue's simple shape: key: / name: / lines: | */
      var out = {}, cur = null, inLines = false;
      String(y || "").split("\n").forEach(function (l) {
        var k = l.match(/^([a-z][\w]*):\s*$/);
        if (k) { cur = out[k[1]] = { key: k[1], lines: "" }; inLines = false; return; }
        if (!cur) return;
        if (inLines && (/^    /.test(l) || !l.trim())) { cur.lines += l.slice(4) + "\n"; return; }
        inLines = false;
        var f = l.match(/^  (\w+):\s*(.*)$/);
        if (!f) return;
        if (f[1] === "lines") inLines = true; else cur[f[1]] = f[2];
      });
      Object.keys(out).forEach(function (k) { out[k].lines = out[k].lines.replace(/\n+$/, ""); });
      return out;
    }
    var NOT_IAL = { object: 1, block: 1, page: 1, bar: 1, knowledgenode: 1, "class": 1 };
    var ALIAS = { embedpage: "embed" };
    var VALUES = { type: ["bar", "line", "pie", "doughnut"], format: ["csv", "yaml", "json"],
                   kind: ["secondary", "success", "danger", "outline"] };
    var ASSOC = { source: ["dataset", "query"], bind: ["dataset", "query"], master: ["datagrid"], target: ["avatar"] };
    function snake(n) { return n.replace(/([a-z0-9])([A-Z])/g, "$1_$2").toLowerCase(); }
    function classes(model) {
      var out = [];
      Object.keys(model).forEach(function (n) {
        var low = n.toLowerCase(); if (NOT_IAL[low]) return;
        out.push({ cls: ALIAS[low] || snake(n), name: n, icon: model[n].icon || "" });
      });
      return out.sort(function (a, b) { return a.cls < b.cls ? -1 : 1; });
    }
    function modelOf(model, cls) {
      var hit = null;
      Object.keys(model).forEach(function (n) { if ((ALIAS[n.toLowerCase()] || snake(n)) === cls) hit = model[n]; });
      return hit;
    }
    function knobsOf(model, cls) {
      var m = modelOf(model, cls), out = [];
      /* every setting it reads by its page name (an island's column=, e.g.
         page_size → rows), with its help — and those it inherits: the kore
         island's layout, beside, visible on Block — the nearest declaration
         winning */
      var seen = {};
      var chain = [];
      for (var c = m; c && chain.indexOf(c) < 0; c = model[(c.bases || [])[0]]) chain.push(c);
      if (m) chain.forEach(function (mm) {
        (mm.attrs || []).forEach(function (a) {
          var n = a.attr || a.n;
          if (a.data && !seen[n]) { seen[n] = 1; out.push({ n: n, t: a.t, d: a.d, h: a.hint || "" }); }
        });
      });
      if (m) {
        (m.assoc || []).forEach(function (a) {
          if (NOT_IAL[String(a.target || "").toLowerCase()]) return;          /* a chart's bars are not a knob */
          out.push({ n: cls === "query" && a.n === "source" ? "bind" : a.n, t: "ref", h: a.hint || "" });
        });
      }
      return out;
    }
    /* the pad's ids, with the class that declares each */
    /* what a cell can read of each id — the same list cells.md publishes */
    var CELL_MEMBERS = {
      dataset: [["count", "how many rows"], ["empty", "no row at all"]],
      query: [["count", "how many rows"], ["empty", "no row at all"]],
      feature: [["passing", "the check is green"], ["status", "passing, failing…"]],
      quiz: [["passed", "answered right"], ["graded", "answered"]],
      /* a server and an imported model offer what hangs under them (Michel, 2026-10-20) */
      server: [["traffic", "the requests"], ["clients", "who follows"], ["contract", "what is served"], ["pages", "the pages served"]],
      model: [["contract", "what is imported"], ["pages", "the pages served"], ["page", "the last page asked"]]
    };
    /* what an imported model names at run time: its classes and functions */
    function remoteMembers(id) {
      var sp = (window.lcRemoteSpec || {})[id]; if (!sp) return [];
      return sp.classes.map(function (c) { return [c, "a class, served"]; }).concat(sp.funcs.map(function (f) { return [f, "a function, served"]; }));
    }
    /* "demo.traffic" and "m.Tally" are datasets: their members follow */
    function membersOf(path) {
      var parts = path.split("."), base = idsInPad().filter(function (d) { return d.id === parts[0]; })[0];
      if (!base) return [];
      if (parts.length === 1) return (CELL_MEMBERS[base.cls] || []).concat(base.cls === "model" ? remoteMembers(base.id) : []);
      if (parts.length === 2 && (base.cls === "server" || base.cls === "model")) return CELL_MEMBERS.dataset;
      return [];
    }
    function idsInPad() {
      var out = [];
      ta.value.split("\n").forEach(function (l, i) {
        if (!/^\s*\{:/.test(l)) return;
        var c = (l.match(/(?:^|\s)\.([\w-]+)/) || [])[1] || "", id = (l.match(/#([\w-]+)/) || [])[1];
        if (id) out.push({ id: id, cls: c, line: i });
      });
      return out;
    }
    /* a dataset's columns: the first row of its csv, or the keys of its yaml */
    function columnsOf(id) {
      var L = ta.value.split("\n"), at = -1;
      for (var i = 0; i < L.length; i++) if (/^\s*\{:/.test(L[i]) && new RegExp("#" + id + "(?![\\w-])").test(L[i])) at = i;
      if (at < 1 || !/^\s*(`{3,}|~{3,})\s*$/.test(L[at - 1])) return [];
      var open = -1;
      for (var j = at - 2; j >= 0; j--) if (/^\s*(`{3,}|~{3,})/.test(L[j])) { open = j; break; }
      if (open < 0) return [];
      var body = L.slice(open + 1, at - 1);
      if (/^\s*-\s/.test(body[0] || "") || /^\s*\w+:/.test(body[0] || "")) {
        var keys = [];
        body.forEach(function (l) { var k = l.match(/^\s*-?\s*([\w-]+):/); if (k && keys.indexOf(k[1]) < 0) keys.push(k[1]); });
        return keys;
      }
      return String(body[0] || "").split(/[,\t]/).map(function (c) { return c.trim(); }).filter(Boolean);
    }
    function inFence(lines, n) { return fenceOf(lines, n) !== null; }
    /* the fence the caret is in, and its language ("" for none) — null outside */
    function fenceOf(lines, n) {
      var f = null, lang = "";
      for (var i = 0; i < n; i++) { var m = lines[i].match(/^\s*(`{3,}|~{3,})\s*(\w*)/); if (m) { f = f ? null : m[1]; lang = f ? m[2].toLowerCase() : ""; } }
      return f ? lang : null;
    }
    /* PYTHON IN A FENCE (Michel, 2026-10-21: "should python code also accept
       code completion in the fence?"): the words the runtime gives a class,
       the pad's own classes, their attributes and verbs after self., the
       page's ids after self.page. — Ctrl+Space, or a dot */
    var PY_WORDS = [
      ["Object", "the base of every class"], ["Attr", "a typed attribute: Attr(str), Attr(int, 0)"],
      ["State", "the stage, in order: State(\"asked\", \"met\")"], ["transition", "@transition(\"asked\", \"met\") on a verb"],
      ["property", "@property — a value worked out on read"], ["datetime", "the clock: datetime.now"],
      ["weekday", "today's day, short"], ["clock", "the time, hh:mm"], ["PreconditionError", "a verb refused, caught in a check"],
      ["self", "this object"], ["def", "a verb"], ["class", "a class"], ["return", ""], ["if", ""], ["else", ""], ["elif", ""],
      ["for", ""], ["in", ""], ["not", ""], ["and", ""], ["or", ""], ["assert", "a check"], ["raise", ""], ["try", ""], ["except", ""],
      ["True", ""], ["False", ""], ["None", ""], ["str", ""], ["int", ""], ["float", ""], ["len", ""], ["range", ""], ["print", ""]
    ];
    function padClasses() {
      var out = {}, cur = null;
      ta.value.split("\n").forEach(function (l) {
        var c = l.match(/^class\s+(\w+)/); if (c) { cur = out[c[1]] = { attrs: [], verbs: [] }; return; }
        if (!cur) return;
        if (/^\S/.test(l) && l.trim()) { cur = null; return; }
        var a = l.match(/^\s+(\w+)\s*=\s*(Attr|State)\(/); if (a) cur.attrs.push([a[1], a[2] === "State" ? "the stage" : "an attribute"]);
        var d = l.match(/^\s+def\s+(\w+)\s*\(/); if (d && d[1] !== "__init__") cur.verbs.push([d[1], "a verb"]);
      });
      return out;
    }
    /* what is being typed, and what fits there */
    function context(force) {
      var v = ta.value, c = ta.selectionStart, ls = v.lastIndexOf("\n", c - 1) + 1, le = v.indexOf("\n", c);
      if (le < 0) le = v.length;
      var line = v.slice(ls, le), pre = v.slice(ls, c), lines = v.split("\n"), n = v.slice(0, ls).split("\n").length - 1;
      var fl = fenceOf(lines, n), m;
      if (fl !== null) {
        if (fl !== "python" && fl !== "py") return null;
        if ((m = pre.match(/self\.page\.(\w*)$/))) return { kind: "pyid", prefix: m[1], at: c - m[1].length };
        if ((m = pre.match(/self\.(\w*)$/))) return { kind: "pyattr", prefix: m[1], at: c - m[1].length };
        if (force && (m = pre.match(/(?:^|[^\w.])([A-Za-z_]\w*)$/))) return { kind: "py", prefix: m[1], at: c - m[1].length };
        if (force && /(?:^|[^\w.])$/.test(pre)) return { kind: "py", prefix: "", at: c };
        return null;
      }
      if (/^\s*\{:/.test(line)) {
        var cls = (line.match(/(?:^|\s)\.([\w-]+)/) || [])[1] || "";
        if ((m = pre.match(/\{:\s*(?:[^}]*\s)?\.([\w-]*)$/))) return { kind: "class", prefix: m[1], at: c - m[1].length };
        if ((m = pre.match(/([\w-]+)="([^"]*)$/))) return { kind: "value", knob: m[1], cls: cls, line: line, prefix: m[2], at: c - m[2].length };
        if (cls && (m = pre.match(/\s([\w-]*)$/)) && (force || m[1].length)) return { kind: "knob", cls: cls, line: line, prefix: m[1], at: c - m[1].length };
        return null;
      }
      /* INSIDE A CELL {= … } the words are ids and what they offer (Michel,
         2026-10-13: "code completion doesn't work there for cell expressions") */
      if (/\{=[^}]*$/.test(pre)) {
        if ((m = pre.match(/([\w.-]+)\.(\w*)$/))) return { kind: "member", of: m[1], prefix: m[2], at: c - m[2].length };
        if ((m = pre.match(/(?:\{=|[^\w.])\s*([\w-]*)$/)) && (force || m[1].length)) return { kind: "cellid", prefix: m[1], at: c - m[1].length };
        return null;
      }
      /* a part pops up by itself only on a lowercase start — a capital is prose ("For example…") */
      if ((m = pre.match(/^\s*([A-Za-z_]*)$/)) && line.trim() === pre.trim() && (force || (m[1].length >= 2 && /^[a-z_]+$/.test(m[1]))))
        return { kind: "part", prefix: m[1], at: ls, end: le };
      return null;
    }
    function itemsFor(cx) {
      return Promise.all([cmp.model, cmp.parts]).then(function (r) {
        var model = r[0], parts = r[1], p = cx.prefix.toLowerCase(), out = [];
        var starts = function (x) { return String(x).toLowerCase().indexOf(p) === 0; };
        if (cx.kind === "class") classes(model).forEach(function (c) {
          if (starts(c.cls)) out.push({ icon: c.icon, label: c.cls, detail: c.name, insert: c.cls + " ", close: true });
        });
        else if (cx.kind === "knob") {
          var have = {}; (cx.line.match(/([\w-]+)=/g) || []).forEach(function (k) { have[k.slice(0, -1)] = 1; });
          knobsOf(model, cx.cls).forEach(function (k) {
            if (!have[k.n] && starts(k.n)) out.push({ icon: "🎛️", label: k.n, detail: k.h || (k.t === "ref" ? "an id" : (k.d != null && k.d !== "" ? "default " + k.d : k.t || "")), insert: k.n + '=""', back: 1, reopen: true });
          });
        } else if (cx.kind === "value") {
          var vals = [], kb = cx.knob;
          if (ASSOC[kb] || kb === "source" || kb === "bind" || kb === "master" || kb === "target") {
            var want = ASSOC[kb] || [];
            idsInPad().forEach(function (d) {
              if (!want.length || want.indexOf(d.cls) >= 0) vals.push({ v: d.id, icon: "#", detail: d.cls });
              /* what hangs under a server or an imported model is a source too */
              if (d.cls === "server") CELL_MEMBERS.server.forEach(function (x) { vals.push({ v: d.id + "." + x[0], icon: "#", detail: x[1] }); });
              if (d.cls === "model") remoteMembers(d.id).concat(CELL_MEMBERS.model).forEach(function (x) { vals.push({ v: d.id + "." + x[0], icon: "#", detail: x[1] }); });
            });
          } else if ((kb === "x" || kb === "y") && /source="([\w-]+)"/.test(cx.line)) {
            columnsOf(cx.line.match(/source="([\w-]+)"/)[1]).forEach(function (c) { vals.push({ v: c, icon: "▥", detail: "a column" }); });
          } else if (VALUES[kb]) VALUES[kb].forEach(function (x) { vals.push({ v: x, icon: "•" }); });
          else {
            var k = (knobsOf(model, cx.cls).filter(function (k) { return k.n === kb; })[0]) || {};
            if (k.t === "bool") ["true", "false"].forEach(function (x) { vals.push({ v: x, icon: "🔘" }); });
            else if (k.d != null && k.d !== "") vals.push({ v: String(k.d), icon: "•", detail: "default" });
          }
          vals.forEach(function (x) { if (starts(x.v)) out.push({ icon: x.icon, label: x.v, detail: x.detail || "", insert: x.v, value: true }); });
        } else if (cx.kind === "py" || cx.kind === "pyattr" || cx.kind === "pyid") {
          var pc = padClasses(), seen = {};
          var add = function (w, d, ic) { if (!seen[w] && starts(w)) { seen[w] = 1; out.push({ icon: ic || "•", label: w, detail: d || "", insert: w }); } };
          if (cx.kind === "pyid") idsInPad().forEach(function (d) { add(d.id, d.cls, "#"); });
          else if (cx.kind === "pyattr") {
            Object.keys(pc).forEach(function (k) { pc[k].attrs.forEach(function (a) { add(a[0], a[1], "🔤"); }); pc[k].verbs.forEach(function (x) { add(x[0], x[1], "▸"); }); });
            add("page", "the page, and its ids", "📄"); add("new", "born: Family.new()", "▸"); add("delete", "gone from the list", "▸");
          } else {
            Object.keys(pc).forEach(function (k) { add(k, "a class in this pad", "🏛️"); });
            PY_WORDS.forEach(function (w) { add(w[0], w[1], "🐍"); });
          }
        } else if (cx.kind === "cellid") {
          idsInPad().forEach(function (d) { if (starts(d.id)) out.push({ icon: "#", label: d.id, detail: d.cls, insert: d.id }); });
        } else if (cx.kind === "member") {
          membersOf(cx.of).forEach(function (x) {
            if (starts(x[0])) out.push({ icon: "•", label: x[0], detail: x[1], insert: x[0] });
          });
        } else if (cx.kind === "part") Object.keys(parts).forEach(function (k) {
          var pt = parts[k], ic = (modelOf(model, k) || {}).icon || "🧩";
          if (starts(k) || (p && String(pt.name || "").toLowerCase().indexOf(p) >= 0))
            out.push({ icon: ic, label: k, detail: pt.name || "", insert: pt.lines, part: true });
        });
        return out.slice(0, 60);          /* the list scrolls; every component fits */
      });
    }
    var pop = { el: null, items: [], i: 0, cx: null };
    function popClose() { if (pop.el) { pop.el.remove(); pop.el = null; } pop.items = []; pop.cx = null; wrap.removeAttribute("data-lc-comp"); }
    function caretRect() {
      var v = ta.value, c = ta.selectionStart, n = v.slice(0, c).split("\n").length, col = c - (v.lastIndexOf("\n", c - 1) + 1);
      var div = keysEl && keysEl.querySelector(".ln[data-n='" + n + "']");
      if (div) {
        var walker = document.createTreeWalker(div, NodeFilter.SHOW_TEXT), node, pos = 0;
        while ((node = walker.nextNode())) {
          if (col <= pos + node.data.length) {
            var rg = document.createRange(); rg.setStart(node, Math.max(0, col - pos)); rg.collapse(true);
            var r = rg.getBoundingClientRect(); if (r.height) return r;
            break;
          }
          pos += node.data.length;
        }
        var d = div.getBoundingClientRect(); return { left: d.left, bottom: d.bottom, top: d.top };
      }
      var t = ta.getBoundingClientRect(), lh = parseFloat(getComputedStyle(ta).lineHeight) || 18;
      return { left: t.left + 8, top: t.top + (n - 1) * lh - ta.scrollTop, bottom: t.top + n * lh - ta.scrollTop };
    }
    function popShow() {
      var host = src || wrap;
      if (!pop.el) { pop.el = document.createElement("div"); pop.el.className = "lc-mdpad-comp"; pop.el.setAttribute("role", "listbox"); host.appendChild(pop.el); }
      pop.el.innerHTML = pop.items.map(function (it, k) {
        return "<div class='o" + (k === pop.i ? " on" : "") + "' role='option' data-k='" + k + "'><span class='i'>" + escHtml(it.icon || "") + "</span><span class='l'>" +
          escHtml(it.label) + "</span><span class='d'>" + escHtml(it.detail || "") + "</span></div>";
      }).join("");
      /* THE LIST RIDES OVER EVERY FRAME (Michel, 2026-10-29: "the picklist is
         covered/truncated by the editor's frame instead of sliding outside"):
         fixed to the viewport at the caret, so no ancestor's overflow clips
         it; above the caret when the bottom of the screen is near */
      var r = caretRect(), vw = window.innerWidth, vh = window.innerHeight;
      pop.el.style.position = "fixed";
      pop.el.style.left = Math.max(4, Math.min(r.left, vw - 264)) + "px";
      var below = vh - r.bottom;
      if (below < 160 && r.top > below) { pop.el.style.top = ""; pop.el.style.bottom = (vh - r.top + 2) + "px"; pop.el.style.maxHeight = Math.min(240, r.top - 8) + "px"; }
      else { pop.el.style.bottom = ""; pop.el.style.top = (r.bottom + 2) + "px"; pop.el.style.maxHeight = Math.min(240, below - 8) + "px"; }
      wrap.setAttribute("data-lc-comp", pop.cx.kind);
    }
    function complete(force) {
      var cx = context(force);
      if (!cx) { popClose(); return; }
      itemsFor(cx).then(function (items) {
        if (!items.length || (items.length === 1 && items[0].label === cx.prefix && cx.kind !== "knob" && !items[0].part)) { popClose(); return; }
        pop.items = items; pop.i = 0; pop.cx = cx; popShow();
      });
    }
    /* ⇥ the blanks of an inserted part: Tab goes to the next, ⇧Tab back */
    var BLANK = /\bTODO_[A-Z_]+\b|\byour_[a-z_]+\b|\ba_column\b|\bTitle\b/g;   /* TODO_YOUR_… shouts "customize me" (Michel, 2026-10-15) */
    var snip = null;                          /* { start, tail } — the part's span, its end kept from the text's end */
    function blankAfter(from, back) {
      if (!snip) return null;
      var v = ta.value, end = v.length - snip.tail, seg = v.slice(snip.start, end), m, all = [];
      BLANK.lastIndex = 0;
      while ((m = BLANK.exec(seg))) all.push([snip.start + m.index, snip.start + m.index + m[0].length]);
      if (!all.length) return null;
      if (back) { for (var i = all.length - 1; i >= 0; i--) if (all[i][1] < from) return all[i]; return null; }
      for (var j = 0; j < all.length; j++) if (all[j][0] >= from) return all[j];
      return null;
    }
    function goBlank(r) {
      ta.setSelectionRange(r[0], r[1]); focusNow();
      setTimeout(function () { complete(true); }, 0);   /* a blank inside a knob offers its values at once */
    }
    function accept(it) {
      /* a selection that starts where the list was asked (a value, a class
         Tab selected) is replaced, not pushed aside */
      var sel = ta.selectionEnd > ta.selectionStart && (cx0() === "value" || ta.selectionStart === pop.cx.at);
      var cx = pop.cx, a = sel ? ta.selectionStart : cx.at;
      var b = sel ? ta.selectionEnd : ta.selectionStart;
      if (sel && it.close && /^\s/.test(ta.value.charAt(b))) it = { insert: it.insert.replace(/\s+$/, ""), label: it.label };
      popClose();
      if (it.part) {
        var v0 = ta.value, start = cx.at, end = cx.end;
        editSpan(start, end, it.insert, start);
        snip = { start: start, tail: ta.value.length - (start + it.insert.length) };
        var first = blankAfter(start);
        if (first) goBlank(first); else { snip = null; ta.setSelectionRange(start + it.insert.length, start + it.insert.length); }
        return;
      }
      var ins = it.insert, v = ta.value, le = v.indexOf("\n", b); if (le < 0) le = v.length;
      if (it.close && v.slice(b, le).indexOf("}") < 0) ins += "}";             /* a fresh {: .x gets its } */
      var caret = a + it.insert.length - (it.back || 0);
      editSpan(a, b, ins, caret);
      if (it.value) {                                                           /* past the closing quote, ready for the next knob */
        var c2 = ta.selectionStart; if (ta.value.charAt(c2) === '"') ta.setSelectionRange(c2 + 1, c2 + 1);
        if (snip) { var nx = blankAfter(ta.selectionStart); if (nx) goBlank(nx); }
      }
      if (it.reopen) setTimeout(function () { complete(true); }, 0);
    }
    function cx0() { return pop.cx ? pop.cx.kind : ""; }
    /* ⇥ TAB WALKS WHAT CAN BE CUSTOMIZED (Michel, 2026-10-12: "tab should jump
       between knobs and ids, just like in a form … and the class names too,
       everything that can be customized"): a part's link text, its class,
       its #id, each knob's value — Tab the next, ⇧Tab the one before, a value
       or a class opening its pick list. Inside a fence Tab indents (two
       spaces in yaml, four elsewhere). Esc, then Tab, leaves the editor. */
    var escArmed = false, walkSel = null;
    function fields() {
      var v = ta.value, st = lineStarts(v), L = v.split("\n"), out = [], f = null;
      L.forEach(function (l, n) {
        var m = l.match(/^\s*(`{3,}|~{3,})/);
        if (m) { f = f ? null : m[1]; return; }
        if (f) return;
        var s0 = st[n], r, re;
        if (/^\s*\{:/.test(l)) {
          re = /(^|\s)\.([\w-]+)/g; while ((r = re.exec(l))) { var a = r.index + r[1].length + 1; out.push({ a: s0 + a, b: s0 + a + r[2].length, k: "class" }); }
          re = /#([\w-]+)/g; while ((r = re.exec(l))) out.push({ a: s0 + r.index + 1, b: s0 + r.index + 1 + r[1].length, k: "id" });
          re = /([\w-]+)="([^"]*)"/g; while ((r = re.exec(l))) { var va = r.index + r[1].length + 2; out.push({ a: s0 + va, b: s0 + va + r[2].length, k: "value" }); }
        } else if ((m = l.match(/^(\s*\[)([^\]]*)\]\(/)) && /^\s*\{:/.test(L[n + 1] || "")) {
          out.push({ a: s0 + m[1].length, b: s0 + m[1].length + m[2].length, k: "text" });
        }
        /* a cell's ids are customizable too: Tab lands on each name in {= … } */
        re = /\{=([^}]*)\}/g;
        while ((r = re.exec(l))) {
          var body = r[1], off = r.index + 2, w, rw = /[A-Za-z_][\w]*/g;
          while ((w = rw.exec(body))) {
            if (body.charAt(w.index - 1) === ".") continue;          /* .count is what it reads, not a name */
            out.push({ a: s0 + off + w.index, b: s0 + off + w.index + w[0].length, k: "cellid" });
          }
        }
      });
      return out.sort(function (x, y) { return x.a - y.a; });
    }
    function walk(back) {
      var fs = fields(); if (!fs.length) return false;
      var from = back ? ta.selectionStart : ta.selectionEnd, t = null;
      if (back) { for (var i = fs.length - 1; i >= 0; i--) if (fs[i].a < ta.selectionStart) { t = fs[i]; break; } if (!t) t = fs[fs.length - 1]; }
      else { for (var j = 0; j < fs.length; j++) if (fs[j].a >= from && !(fs[j].a === ta.selectionStart && fs[j].b === ta.selectionEnd)) { t = fs[j]; break; } if (!t) t = fs[0]; }
      popClose();
      ta.setSelectionRange(t.a, t.b); walkSel = [t.a, t.b];
      blocks = blocksOf(ta.value); focusNow();
      wrap.setAttribute("data-lc-field", t.k);
      if (t.k === "value" || t.k === "class" || t.k === "cellid") setTimeout(function () { complete(true); }, 0);
      return true;
    }
    function indent(back) {
      var v = ta.value, a = ta.selectionStart, b = ta.selectionEnd;
      var lines = v.split("\n"), n = v.slice(0, a).split("\n").length - 1, lang = "";
      for (var i = n; i >= 0; i--) { var m = lines[i].match(/^\s*(?:`{3,}|~{3,})\s*(\w*)/); if (m) { lang = m[1].toLowerCase(); break; } }
      var unit = /^ya?ml$/.test(lang) ? "  " : "    ";
      var ls = v.lastIndexOf("\n", a - 1) + 1, le = v.indexOf("\n", Math.max(a, b - 1)); if (le < 0) le = v.length;
      if (!back && a === b) { editSpan(a, a, unit, a + unit.length); return; }
      var block = v.slice(ls, le), out = block.split("\n").map(function (l) {
        return back ? l.replace(new RegExp("^ {1," + unit.length + "}"), "") : unit + l; }).join("\n");
      editSpan(ls, le, out, ls); ta.setSelectionRange(ls, ls + out.length);
    }
    function inFenceAt(pos) {
      var v = ta.value, n = v.slice(0, pos).split("\n").length - 1, L = v.split("\n"), f = null;
      for (var i = 0; i < n; i++) { var m = L[i].match(/^\s*(`{3,}|~{3,})/); if (m) f = f ? null : m[1]; }
      return !!f;
    }
    ta.addEventListener("keydown", function (e) {
      /* Esc arms the way out only when it has nothing else to close */
      if (e.key === "Escape") { escArmed = !pop.el && !fnd.box && !ren && !helpCard && !snip; return; }
      if (e.key !== "Tab") { if (!/^(Shift|Control|Alt|Meta)$/.test(e.key)) escArmed = false; return; }
      if (e.ctrlKey || e.metaKey || e.altKey) return;
      if (escArmed) { escArmed = false; return; }              /* Esc, then Tab: out of the editor */
      if (pop.el && !(walkSel && ta.selectionStart === walkSel[0] && ta.selectionEnd === walkSel[1])) return;   /* the list's own Tab */
      /* a part's blanks only while the caret is in the part (Michel, 2026-10-18:
         "in the python code, a tab should add 4 spaces, not jump to the next knob") */
      if (snip && (ta.selectionStart < snip.start || ta.selectionEnd > ta.value.length - snip.tail)) snip = null;
      if (snip) return;                                         /* a part's blanks first */
      e.preventDefault(); e.stopImmediatePropagation();
      if (inFenceAt(ta.selectionStart)) { popClose(); indent(e.shiftKey); return; }
      walk(e.shiftKey);
    }, true);
    ta.addEventListener("keydown", function (e) {
      if (e.ctrlKey && (e.key === " " || e.code === "Space")) { e.preventDefault(); complete(true); return; }
      if (pop.el) {
        if (e.key === "ArrowDown" || e.key === "ArrowUp") {
          e.preventDefault(); e.stopImmediatePropagation();
          pop.i = (pop.i + (e.key === "ArrowDown" ? 1 : -1) + pop.items.length) % pop.items.length; popShow(); return;
        }
        if (e.key === "Enter" || e.key === "Tab") { e.preventDefault(); e.stopImmediatePropagation(); accept(pop.items[pop.i]); return; }
        if (e.key === "Escape") { e.preventDefault(); e.stopImmediatePropagation(); popClose(); return; }
      }
      if (e.key === "Tab" && snip) {
        var nx = blankAfter(e.shiftKey ? ta.selectionStart : ta.selectionEnd, e.shiftKey);
        e.preventDefault();
        if (nx) goBlank(nx); else { var endAt = ta.value.length - snip.tail; snip = null; ta.setSelectionRange(endAt, endAt); }
      } else if (e.key === "Escape" && snip) snip = null;
    }, true);
    ta.addEventListener("input", function (e) {
      if (e && e.inputType && /^insert/.test(e.inputType) && !/Paste/.test(e.inputType)) complete(false);
      else if (pop.el) complete(false);
    });
    ta.addEventListener("blur", function () { setTimeout(function () { if (document.activeElement !== ta) popClose(); }, 150); });
    /* the page scrolls: a fixed list would drift from its caret — closed; the editor itself scrolls (a new line at the bottom): the list follows the caret */
    window.addEventListener("scroll", function (e) { if (!pop.el) return; if (wrap.contains(e.target)) popShow(); else popClose(); }, true);
    ta.addEventListener("click", popClose);
    /* A BLANK IS TAKEN WHOLE (Michel, 2026-10-16: "when a todo value is
       selected, typing should replace it, not insert characters"): a click
       inside TODO_YOUR_… or your_… selects the whole blank, so the first
       key typed replaces it */
    ta.addEventListener("click", function () {
      if (ta.selectionStart !== ta.selectionEnd) return;
      var v = ta.value, at = ta.selectionStart, ls = v.lastIndexOf("\n", at - 1) + 1, le = v.indexOf("\n", at);
      if (le < 0) le = v.length;
      var re = /\bTODO_[A-Z0-9_]+\b|\byour_[a-z0-9_]+\b/g, line = v.slice(ls, le), m;
      while ((m = re.exec(line))) {
        if (ls + m.index <= at && at <= ls + m.index + m[0].length) { ta.setSelectionRange(ls + m.index, ls + m.index + m[0].length); return; }
      }
    });
    wrap.addEventListener("mousedown", function (e) {
      var o = e.target.closest && e.target.closest(".lc-mdpad-comp .o");
      if (!o) return;
      e.preventDefault(); pop.i = +o.getAttribute("data-k"); accept(pop.items[pop.i]);
    });
    wrap._lcComplete = function () { complete(true); return pop.items.map(function (x) { return x.label; }); };

    /* ? THE PAD'S OWN HELP (Michel, 2026-10-11: "a small help button to list
       all the features") — one card, the keys of this computer */
    var mac = /Mac|iPhone|iPad/.test(navigator.platform || navigator.userAgent || "");
    var K = mac ? { cmd: "⌘", alt: "⌥", sh: "⇧", ctl: "⌃" } : { cmd: "Ctrl+", alt: "Alt+", sh: "Shift+", ctl: "Ctrl+" };
    var helpBtn = document.createElement("button");
    helpBtn.type = "button"; helpBtn.className = "lc-mdpad-helpbtn";
    helpBtn.textContent = "?"; helpBtn.title = "What this editor can do"; helpBtn.setAttribute("aria-label", "What this editor can do");
    /* order, right to left: ⇥ always, ? on hover, 🔍 while editing — what
       appears late sits leftmost, so nothing jumps under a pointer */
    pills.insertBefore(helpBtn, foldBtn);
    helpBtn.addEventListener("mousedown", function (e) { e.preventDefault(); });   /* the caret stays put */
    var helpCard = null;
    function helpClose() { if (helpCard) { helpCard.remove(); helpCard = null; } }
    helpBtn.addEventListener("click", function () {
      if (helpCard) { helpClose(); return; }
      var rows = [
        ["✍️", "Type markdown on the right, the page draws on the left"],
        ["🔍", K.cmd + "F — find; ↑ ↓ or Enter walk the matches; Esc"],
        ["💡", "Ctrl+Space — complete: a component, a knob, a value, an id; on an empty line, a whole part"],
        ["⇥", "Tab — the next thing you can change: a title, a class, an #id, a knob's value (its list opens); ⇧Tab — back. In a fence, Tab indents. Esc then Tab leaves the editor"],
        ["🔗", K.cmd.replace(/\+$/, "") + "-click on an id — jump to where it is declared; again — its uses"],
        ["✏️", "F2 on an id — rename it everywhere it is wired"],
        ["↕️", K.alt + "↑ " + K.alt + "↓ — move the block under the caret"],
        ["◫", K.ctl + K.alt + "→ — beside the block above; " + K.ctl + K.alt + "↑ — behind it, as a tab; " + K.ctl + K.alt + "← — back under it"],
        ["↩️", K.cmd + "Z — undo, one move at a time"],
        ["🧩", "Hover an icon in the gutter — the component's name"],
        ["⇥", "Hide the editor; ✎ brings it back. Drag the line between the halves, or the bar under the pad"],
        ["🕘", "Versions — every save; 🎞 Replay, ↺ Start over"],
        ["💾", "Save — with one line saying what you did"]
      ];
      if (one) rows.unshift(["☰", "One block at a time: ↑ ↓ walk the list, → unfolds to read, ← folds, Enter edits, Esc comes back; " + K.alt + "↑ " + K.alt + "↓ move, + adds, Delete removes, " + K.cmd + "Z brings back"]);
      helpCard = document.createElement("div");
      helpCard.className = "lc-mdpad-help";
      helpCard.setAttribute("role", "dialog"); helpCard.setAttribute("aria-label", "What this editor can do");
      helpCard.innerHTML = "<b>✍️ The pad</b>" + rows.map(function (r) {
        return "<div class='r'><span class='i'>" + r[0] + "</span><span>" + escHtml(r[1]) + "</span></div>"; }).join("");
      wrap.appendChild(helpCard);
    });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape") helpClose(); });
    document.addEventListener("click", function (e) { if (helpCard && !helpCard.contains(e.target) && e.target !== helpBtn) helpClose(); });

    ta.addEventListener("input", function () { if (fnd.box && fnd.q) { findHits(); if (fnd.at >= fnd.hits.length) fnd.at = fnd.hits.length - 1; fnd.count.textContent = fnd.hits.length ? (fnd.at + 1) + "/" + fnd.hits.length : "0/0"; } });
    wrap._lcFind = function (q) { findOpen(); fnd.input.value = q; fnd.input.dispatchEvent(new Event("input")); };
    /* ✍️ DOC'S TOUR OF THE PAD (Michel, 2026-10-12: "a little tour/demo by Doc
       of the pad features listed in the help box") — show-only hands: open
       the help, find, put the caret somewhere, open the completion list,
       close it all. None of them writes a character of the learner's text. */
    wrap._lcHelp = function (on) { if (on === false) helpClose(); else if (!helpCard) helpBtn.click(); return true; };
    wrap._lcCaretAt = function (text) {
      var i = ta.value.indexOf(String(text || ""));
      if (i < 0) return false;
      var at = i + String(text).length;
      if (one) one.reveal(i);
      ta.focus(); ta.setSelectionRange(at, at); caretPlaced = true;
      blocks = blocksOf(ta.value); focusNow(); paintPiano();
      return true;
    };
    wrap._lcCloseAll = function () { helpClose(); popClose(); findClose(); renameClose(); return true; };

    /* A KEYSTROKE PATCHES ONE TEXT NODE (2026-10-08): rebuilding the mirror
       removes nodes, and Chromium then closes the typing group — ⌘Z took
       one character at a time. The edit lands in the mirror's own text
       node; the colours catch up on a pause. A change across lines, or a
       line emptied, repaints at once — a fair place for undo to stop. */
    var lastVal = ta.value, _paintT = null;
    function paintSoon() { clearTimeout(_paintT); _paintT = setTimeout(paintPiano, 250); }
    function patchOneLine(prev, next) {
      var a = 0, pb = prev.length, nb = next.length;
      while (a < pb && a < nb && prev[a] === next[a]) a++;
      while (pb > a && nb > a && prev[pb - 1] === next[nb - 1]) { pb--; nb--; }
      if (prev.slice(a, pb).indexOf("\n") >= 0 || next.slice(a, nb).indexOf("\n") >= 0) return false;
      var li = next.slice(0, a).split("\n").length - 1;
      var ls = next.lastIndexOf("\n", a - 1) + 1, le = next.indexOf("\n", a); if (le < 0) le = next.length;
      var line = next.slice(ls, le), col = a - ls, removed = pb - a, inserted = next.slice(a, nb);
      if (!line) return false;
      var div = keysEl.querySelector(".ln[data-n='" + (li + 1) + "']");
      if (!div) return false;
      var walker = document.createTreeWalker(div, NodeFilter.SHOW_TEXT), node, nodes = [], pos = 0;
      while ((node = walker.nextNode())) nodes.push(node);
      if (nodes.length === 1 && nodes[0].data === " ") { nodes[0].data = line; return true; }
      for (var i = 0; i < nodes.length; i++) {
        var len = nodes[i].data.length;
        if (col >= pos && col + removed <= pos + len && (col < pos + len || i === nodes.length - 1)) {
          var d = nodes[i].data;
          nodes[i].data = d.slice(0, col - pos) + inserted + d.slice(col - pos + removed);
          return div.textContent === line;
        }
        if (col < pos + len) return false;
        pos += len;
      }
      return false;
    }
    function focusNow() {
      var idx = caretBlock();
      if (idx !== lastFocus) {
        lastFocus = idx;
        focusPreview(idx);
        if (idx >= 0) wrap.setAttribute("data-lc-focus", String(idx)); else wrap.removeAttribute("data-lc-focus");
      }
      paintSoon();
    }
    var _focT = null;
    function focusSoon() { clearTimeout(_focT); _focT = setTimeout(focusNow, 150); }
    ta.addEventListener("click", focusSoon);
    ta.addEventListener("keyup", focusSoon);
    ta.addEventListener("select", focusNow);
    ta.addEventListener("input", function () {
      var next = ta.value, patched = patchOneLine(lastVal, next);
      lastVal = next; blocks = blocksOf(next);
      if (patched) paintSoon(); else paintPiano();
    });
    /* THE FILE, WRITTEN ELSEWHERE (Michel, 2026-10-29: the recording's link
       "is added to the file, but not visible in the editor until we
       refresh"): a bench write to this pad's file — the recorder's insert,
       a save from another pad — is read back here at once, when the pad
       has nothing of its own pending. Its own save reads back its own text:
       nothing moves. */
    if (benchPath && window.lcBench) document.addEventListener("lc-bench-write", function (e) {
      var mine = ""; try { mine = window.lcBench.resolve(benchPath, wrap); } catch (x) { return; }
      if (!e.detail || e.detail.path !== mine || wrap.hasAttribute("data-lc-dirty")) return;
      window.lcBench.read("/" + mine, wrap).then(function (f) {
        if (!f || typeof f.text !== "string" || f.text === ta.value) return;
        ta.value = f.text; lastVal = f.text; blocks = blocksOf(f.text);
        if (typeof bOrigin !== "undefined") { bOrigin = f.text; bSha = f.sha || bSha; }
        render(); paintPiano();
        wrap.setAttribute("data-lc-refetched", "1");
      }).catch(function () {});
    });
    if (keysEl) {
      ta.addEventListener("scroll", function () { keysEl.scrollTop = ta.scrollTop; });
      if (window.ResizeObserver) new ResizeObserver(paintPiano).observe(ta);
    }
    /* a proof moves the caret the way a person would: pad.caret = n */
    wrap._lcCaret = function (pos) { if (one) one.reveal(pos); ta.focus(); ta.setSelectionRange(pos, pos); blocks = blocksOf(ta.value); focusNow(); paintPiano(); };
    /* a proof writes the pad as a person would (pad.source = "…"): one render, now */
    if (el.getAttribute("demo") === "true") wrap.setAttribute("data-lc-demo", "1");

    /* ── DOC'S STEPS (Michel, 2026-10-10): one list of steps — a line said,
       the lines typed — drives both of Doc's scripts. "Build it with me"
       types them into the pad one by one; "Watch it grow" plays them as a
       film when the pad has no history of its own. A step appends its lines
       under the text, or, with find:, replaces the line that holds find. */
    function stepText(st) { return String((st && (st.lines || st.text)) || "").replace(/\n+$/, ""); }
    function applyStep(text, st) {
      /* tick: <words> — the checklist item holding those words is ticked as
         the step lands (Michel, 2026-10-13: the TODO stays a checklist) */
      if (st && st.tick) {
        var tw = String(st.tick).trim();
        text = text.split("\n").map(function (l) {
          return /^\s*[-*] \[ \]/.test(l) && l.indexOf(tw) >= 0 ? l.replace("[ ]", "[x]") : l;
        }).join("\n");
      }
      var lines = stepText(st), find = st && st.find ? String(st.find).trim() : "";
      if (find) {
        var at = text.indexOf(find);
        if (at >= 0) {
          var ls = text.lastIndexOf("\n", at) + 1, le = text.indexOf("\n", at);
          if (le < 0) le = text.length;
          return text.slice(0, ls) + lines + text.slice(le);
        }
      }
      return text.replace(/\n+$/, "") + "\n\n" + lines;
    }
    function stepFrames(steps) {
      var t = seed, fr = [{ text: seed, message: window.lcStarterMsg || "📄 starter", starter: true }];
      steps.forEach(function (st) { t = applyStep(t, st); fr.push({ text: t, message: "✍️ " + (st.say || "") }); });
      return fr;
    }
    /* the pad's place in the steps: k when its text IS frame k, else -1 (its own work) */
    function stepIndex(steps) {
      var fr = stepFrames(steps), now = ta.value.replace(/\n+$/, "");
      for (var k = fr.length - 1; k >= 0; k--) if (fr[k].text.replace(/\n+$/, "") === now) return k;
      return -1;
    }
    wrap._lcTyping = Promise.resolve();
    wrap._lcHeld = null;
    /* THE BUILD STOPS ON RED (Michel, 2026-10-11: "testing is missing there to
       stop and fix before it continues" — "features with steps containing
       assertions"). A step names the Then it must turn green (check:), on
       the page's feature that grades this pad (proof:, else the one with
       grades="<pad id>"). Typed, the feature runs; if that Then is not
       green, Doc stops, says the failing Then's own message, and nothing
       more is typed or saved until the learner changes the pad. */
    function hold(msg) {
      wrap._lcHeld = msg;
      if (window.lcxToast) window.lcxToast(msg, true);
      try { document.dispatchEvent(new CustomEvent("lc-guide-hold", { detail: { message: msg, pad: id } })); } catch (e) {}
    }
    function checkStep(st) {
      if (!st || !st.check || !window.lcRunFeature) return;
      var card = st.proof
        ? document.querySelector(".lc-feature[data-lc-id='" + st.proof + "']")
        : document.querySelector(".lc-feature[data-grades='" + id + "'], .lc-feature[grades='" + id + "']");
      if (!card) { hold("✋ No check on this page grades the pad — I stop here."); return; }
      var want = String(st.check).toLowerCase();
      /* THE CHECK WAITS FOR A SETTLED PAGE (2026-11-17, the For-M pitch): a
         check that ran while a cell was still in error printed that passing
         error as its reason. Wait while a cell is in error, four seconds at
         most — a cell that stays in error still gets its run. */
      var settled = function () {
        return new Promise(function (r) {
          var t0 = Date.now();
          (function look() {
            if (!document.querySelector(".lc-cell.lc-cell-err") || Date.now() - t0 > 4000) return r();
            setTimeout(look, 150);
          })();
        });
      };
      return new Promise(function (r) { setTimeout(r, 800); })     /* the preview re-renders, then its cells are told */
        .then(settled)
        .then(function () { return window.lcRunFeature(card); })
        .then(function (res) {
          var at = -1;
          (res || []).forEach(function (x, i) { if (at < 0 && x.text.toLowerCase().indexOf(want) >= 0) at = i; });
          if (at >= 0 && res[at].status === "pass") return;
          var bad = (res || []).filter(function (x) { return x.status === "fail"; })[0];
          hold("🔴 " + (bad ? (bad.message || bad.label) : "the check did not reach “" + st.check + "”") +
               "\nI stop here — fix it, then ask me again.");
        });
    }
    ta.addEventListener("input", function () { wrap._lcHeld = null; });
    /* type step n (1-based) — visibly, the inserted text arriving a few
       letters at a time. RESUMES by itself: a step already in the pad is
       not typed again. Never over the learner's own work: a pad whose text
       is not one of the steps' frames keeps it, and Doc's toast shows the
       lines to type instead. The demo pad and the author's take any text. */
    wrap._lcTypeStep = function (n, steps) {
      steps = steps || wrap._lcSteps || [];
      if (steps.length) wrap._lcSteps = steps;
      var st = steps[n - 1];
      if (!st) return false;
      var run = function () {
        if (wrap._lcHeld) return;                                 /* a red step holds the build */
        var k = stepIndex(steps);
        if (k >= n) return;                                      /* done already: resume */
        /* ONE RULE FOR EVERYONE, the author included (Michel, 2026-10-11: his
           own pad's #grid met a step naming dog_grid, the wire broke): Doc
           types only into a pad that is the starter and his steps so far */
        if (k < 0) {
          var mine = !(window.lcBench && window.lcBench.sandboxed && window.lcBench.sandboxed());
          hold(mine ? "✋ Your own work is in the pad — I won't type over it. The lines are:\n" + stepText(st)
                    : "✋ This pad is not where my steps left it — ↺ Start over first, then ask me again.");
          return;
        }
        var from = ta.value, to = applyStep(from, st);
        if (one && !one.may(to)) { hold("✋ This pad does not take these lines: the lesson keeps them as they are."); return; }
        if (one) one.follow();
        var a = 0; while (a < from.length && a < to.length && from[a] === to[a]) a++;
        var b = 0; while (b < from.length - a && b < to.length - a && from[from.length - 1 - b] === to[to.length - 1 - b]) b++;
        var head = to.slice(0, a), mid = to.slice(a, to.length - b), tail = to.slice(to.length - b);
        var reduced = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
        setFold(false);
        return new Promise(function (done) {
          if (reduced || !mid) { wrap._lcApply(to); done(); return; }
          var i = 0, per = Math.max(1, Math.ceil(mid.length / 60));    /* about 60 beats, whatever the length */
          (function tick() {
            i = Math.min(mid.length, i + per);
            ta.value = head + mid.slice(0, i) + tail;
            try { ta.setSelectionRange(head.length + i, head.length + i); } catch (e) {}
            blocks = blocksOf(ta.value); paintPiano();
            if (i < mid.length) setTimeout(tick, 28);
            else { wrap._lcApply(to); done(); }
          })();
        }).then(function () { return checkStep(st); });
      };
      var before = Promise.all([wrap._lcTyping, wrap._lcPending || Promise.resolve()]);
      wrap._lcTyping = before.then(run, run);
      return true;
    };
    wrap._lcApply = function (t) {
      /* TELL THE CELLS WHEN THE PARTS ARE BACK, NOT BEFORE (2026-11-17, the
         For-M pitch): announcing at once made every cell recompute while the
         preview was still being rebuilt — a cell reading a form found none
         ("⚠ can't convert _Empty to int") and kept that error until something
         else moved. Same beat as a learner's own typing: 400 ms after. */
      if (window.lcTrace) window.lcTrace.applied(wrap, String(t).length - ta.value.length);   /* a button wrote here */
      ta.value = t; lastVal = t; render(); publish(false); paintPiano();
      clearTimeout(_pubT);
      _pubT = setTimeout(function () { publish(true); }, 400);
      if (typeof refreshBench === "function") refreshBench();
      blocks = blocksOf(ta.value);
    };

    /* the preview catches up AFTER the typing: a small ⟳ at its top-right
       corner says it is behind, gone once it has caught up (Michel,
       2026-10-16: "async, with a discreet progression top right") */
    var _renT = null, _renCost = 0;
    ta.addEventListener("input", deco
      ? function () {
          clearTimeout(_renT);
          wrap.setAttribute("data-lc-busy", "1");
          /* the slower the last drawing, the longer the pause it waits for:
             a page that imports a class market is not redrawn between two
             letters (Michel, 2026-12-02: "async … and delayed") */
          _renT = setTimeout(function () {
            var go = function () {
              var t0 = Date.now();
              try { render(); } finally {
                wrap.removeAttribute("data-lc-busy");
                /* what the drawing set in motion (grids, cells) lands a beat later */
                setTimeout(function () { _renCost = Math.min(4000, Date.now() - t0); }, 0);
              }
            };
            if (window.requestIdleCallback) window.requestIdleCallback(go, { timeout: 600 }); else go();
          }, Math.max(450, Math.min(2500, 3 * _renCost)));
        }
      : render);
    ta.addEventListener("input", function () {
      /* edited since the last save: a proof reading this pad says so */
      if (benchPath) {
        if (ta.value !== bOrigin) wrap.setAttribute("data-lc-dirty", "1");
        else wrap.removeAttribute("data-lc-dirty");
        if (typeof refreshBench === "function") refreshBench();
      }
      clearTimeout(_pubT);
      _pubT = setTimeout(function () { publish(true); }, 400);
    });
    /* ── ONE BLOCK AT A TIME (Michel, 2026-12-30: "a folding r/o mode for the
       editor in the pad, to hide complexity and also to avoid copy/pasting a
       lot of text from other AI … modes configurable, and even constrained";
       "only one block should be allowed in that small editor; add, remove
       and d&d; keyboard shortcuts to navigate between blocks").
         edit="one, full"    the modes allowed, the first one is where it opens
         edit="one: call_btn"  that block only, the others stay as they are
         edit="read"         look, change nothing
       No knob: full, the pad as it always was. The open block is not a second
       editor: it is THE textarea and its mirror, scrolled to the block inside
       a window as tall as it — completion, colours, errors and undo come along.
       head and tail, the text around the window, never change while typing. */
    var one = null;
    if (keysEl && (el.getAttribute("edit") || "").trim()) one = (function () {
      var allowed = [], only = "";
      el.getAttribute("edit").split(",").forEach(function (w) {
        var m = w.trim().match(/^(read|one|full)(?:\s*:\s*#?([\w-]+))?$/i); if (!m) return;
        var k = m[1].toLowerCase(); if (allowed.indexOf(k) < 0) allowed.push(k);
        if (k === "one" && m[2]) only = m[2];
      });
      if (!allowed.length) allowed = ["full"];
      var mode = allowed[0], NAMES = { read: "📖 Read", one: "✏️ One block", full: "📄 Full text" };
      var list = document.createElement("div"), win = document.createElement("div");
      list.className = "lc-mdpad-list"; win.className = "lc-mdpad-win";
      win.appendChild(keysEl); win.appendChild(ta); list.appendChild(win); src.appendChild(list);
      src.style.setProperty("--lc-one-h", "calc(" + rows + " * 1.275em + 1.6em)");
      var addTop = document.createElement("button"); addTop.type = "button"; addTop.className = "lc-mdpad-addtop";
      addTop.textContent = "＋"; addTop.title = "Add a block on top"; addTop.setAttribute("aria-label", "Add a block on top");
      list.insertBefore(addTop, win);
      var sayEl = document.createElement("div"); sayEl.className = "lc-mdpad-onesay"; sayEl.setAttribute("role", "status"); list.appendChild(sayEl);
      var sayT = null;
      function say(t) { sayEl.textContent = t || ""; clearTimeout(sayT); if (t) sayT = setTimeout(function () { sayEl.textContent = ""; }, 6000); }

      var open = null;       /* { head, tail, fresh } — the text around the open block; fresh: its two new line ends, "above" or "below" it */
      var seen = null, sig = "", busy = 0, arrow = 0, touched = false, follow = false, pass = false, pinAt = 0, at = 0, sure = -1, drawT = null;
      function locked() { return mode === "one" && !!only; }
      function shapes() { return mode === "full" || (mode === "one" && !only); }

      /* the blocks, by their place in the text: what stands above, the open
         one (even empty, even with a fence still open), what stands below */
      function cut(text, from, isOpen) {
        var st = lineStarts(text), L = text.split("\n");
        return blocksOf(text).map(function (b) {
          return { s: from + st[b.start], e: from + st[b.end] + L[b.end].length, text: L.slice(b.start, b.end + 1).join("\n"), open: !!isOpen };
        });
      }
      function parts() {
        var v = ta.value;
        if (!open) return cut(v, 0);
        var a = open.head.length, z = v.length - open.tail.length;
        return cut(open.head, 0).concat([{ s: a, e: z, text: v.slice(a, z), open: true }], cut(open.tail, z));
      }
      function openIndex(P) { for (var i = 0; i < P.length; i++) if (P[i].open) return i; return -1; }
      function idsOf(text) { return Object.keys(wiresOf(text).ids); }
      function partAt(P, pos) {
        for (var i = 0; i < P.length; i++) if (pos <= P[i].e) return i;
        return P.length - 1;
      }
      /* ▸ folds and unfolds a block by itself, to read (Michel: "every folded
         block should expose its id, and be independently foldable"); the open
         one is the only one that edits. A block is known by its id, else by
         its first line. */
      var unfolded = {};
      function keyOf(p) { var id = idsOf(p.text)[0]; return id ? "#" + id : p.text.split("\n")[0]; }
      function fold(i, on) {
        var P = parts(), p = P[i]; if (!p) return;
        var k = keyOf(p), now = !!unfolded[k] || p.open; if (on == null) on = !now;
        if (on) unfolded[k] = 1; else delete unfolded[k];
        if (!on && p.open) { toList(i); return; }
        show(); focusRow(i);
      }
      function lockedPart(P) { for (var i = 0; i < P.length; i++) if (idsOf(P[i].text).indexOf(only) >= 0) return i; return -1; }

      function labelOf(p) {
        var L = p.text.split("\n"), first = (L[0] || "").trim(), ial = null, m;
        if (!p.text.trim()) return { ic: "＋", name: "new block", kind: "" };
        for (var i = 0; i < L.length && !ial; i++) { m = L[i].match(/^\s*\{:(.*)\}\s*$/); if (m) ial = m[1]; }
        var cls = ial ? ((ial.match(/(?:^|\s)\.([A-Za-z][\w-]*)/) || [])[1] || "") : "", id = ial ? ((ial.match(/#([\w-]+)/) || [])[1] || "") : "";
        var src0 = ial ? ((ial.match(/\b(?:source|bind)="([^"]+)"/) || [])[1] || "") : "";
        var name = "", ids = [];
        if (ial) (ial.replace(/"[^"]*"/g, "").match(/#[\w-]+/g) || []).forEach(function (x) { ids.push(x); });
        if (/^(`{3,}|~{3,})/.test(first)) {
          var body = L.slice(1), hit = body.map(function (l) { return (l.match(/^\s*(class\s+\w+)/) || l.match(/^\s*Feature:\s*(.+)/) || [])[1]; }).filter(Boolean)[0];
          name = hit || cls || first.replace(/^[`~]+\s*/, "") || "code";
        } else if ((m = first.match(/^!?\[([^\]]*)\]\(/))) name = m[1] || id || cls;
        else name = first.replace(/^#{1,6}\s+/, "").replace(/^[-*+]\s+/, "").replace(/[*_`]/g, "");
        return { ic: (ial && ialIcon(ial)) || (/^#{1,6}\s/.test(first) ? "#" : /^(`{3,}|~{3,})/.test(first) ? "⌨" : "¶"), name: name, id: ids.join(" "),
                 kind: (cls === name ? "" : cls) + (src0 ? " · fed by " + src0 : "") };
      }

      /* the list: one row per block, the window under the open one */
      function draw() {
        var P = parts(), errs = (wrap.getAttribute("data-lc-errors") || "").split(",").filter(Boolean).map(Number), v = ta.value;
        var R = P.map(function (p) {
          var l = labelOf(p), n0 = v.slice(0, p.s).split("\n").length, n1 = n0 + p.text.split("\n").length - 1;
          l.err = errs.some(function (n) { return n >= n0 && n <= n1; }); l.open = p.open; l.body = "";
          if (!p.open && unfolded[keyOf(p)]) for (var n = n0; n <= n1; n++) { var d = keysEl.querySelector(".ln[data-n='" + n + "']"); if (d) l.body += "<div class='ln' data-n='" + n + "'>" + d.innerHTML + "</div>"; }
          return l;
        });
        var now = mode + JSON.stringify(R);
        if (now === sig) return;
        sig = now;
        var ae = document.activeElement, had = ae && ae.closest && list.contains(ae) && ae.closest(".lc-mdpad-row") ? at : -1;
        [].forEach.call(list.querySelectorAll(".lc-mdpad-row, .lc-mdpad-body"), function (x) { x.remove(); });
        addTop.style.display = shapes() ? "" : "none";
        var below = false;
        R.forEach(function (l, i) {
          var row = document.createElement("div"); row.className = "lc-mdpad-row"; row.setAttribute("data-i", i);
          if (l.open) row.setAttribute("data-open", "1");
          var out1 = l.open || !!l.body, edits = mode === "one" && (!only || (" " + l.id + " ").indexOf(" #" + only + " ") >= 0);
          row.innerHTML = (shapes() ? "<span class='hd' title='Drag to move' aria-hidden='true'>⠿</span>" : "") +
            "<button type='button' class='tw' tabindex='-1' aria-expanded='" + out1 + "' aria-label='" + (out1 ? "Fold " : "Unfold ") + escHtml(l.name).replace(/'/g, "&#39;") + "' title='" + (out1 ? "Fold" : "Unfold, to read") + "'>" + (out1 ? "▾" : "▸") + "</button>" +
            "<button type='button' class='nm'" + (edits ? " title='Edit this block'" : "") + "><i>" + (l.err ? "⚠" : l.ic) + "</i>" + escHtml(l.name) +
            (l.kind ? "<small>" + escHtml(l.kind) + "</small>" : "") + "</button>" + (l.id ? "<code class='id'>" + escHtml(l.id) + "</code>" : "") +
            (shapes() ? "<button type='button' class='act add' tabindex='-1' title='Add a block below'>＋</button><button type='button' class='act del' tabindex='-1' title='Remove this block'>✕</button>" : "");
          if (shapes()) { row.querySelector(".add").setAttribute("aria-label", "Add a block below " + l.name); row.querySelector(".del").setAttribute("aria-label", "Remove " + l.name); }
          list.insertBefore(row, below ? sayEl : win);
          if (l.body) {
            var bd = document.createElement("div"); bd.className = "lc-mdpad-body lc-md-paint"; bd.setAttribute("data-i", i); bd.innerHTML = l.body;
            if (!edits) bd.setAttribute("data-still", "1");
            list.insertBefore(bd, below ? sayEl : win);
          }
          if (l.open) below = true;
        });
        if (had >= 0) focusRow(had);
      }
      function fit() {
        if (mode === "full") { win.style.height = ""; return; }
        if (!open) { win.removeAttribute("data-open"); win.style.height = "0"; ta.tabIndex = -1; return; }
        var v = ta.value, a = open.head.split("\n").length, z = v.slice(0, v.length - open.tail.length).split("\n").length;
        var f = keysEl.querySelector(".ln[data-n='" + a + "']"), l = keysEl.querySelector(".ln[data-n='" + z + "']");
        if (!f || !l) return;
        win.setAttribute("data-open", "1"); ta.tabIndex = 0;
        win.style.height = (l.offsetTop + l.offsetHeight - f.offsetTop + 2) + "px";
        pinAt = f.offsetTop; pin();
      }
      function pin() { if (mode === "full" || !open) return; if (Math.abs(ta.scrollTop - pinAt) > 1) ta.scrollTop = pinAt; keysEl.scrollTop = ta.scrollTop; }
      ta.addEventListener("scroll", pin);

      function setOpen(p) { var v = ta.value; open = p ? { head: v.slice(0, p.s), tail: v.slice(p.e) } : null; if (p) seen = v; }
      /* a block left empty is no block: its line ends go with it */
      function tidy() {
        if (!open || mode !== "one") return;
        var v = ta.value, a = open.head.length, z = v.length - open.tail.length, fresh = open.fresh;
        if (v.slice(a, z).trim()) return;
        open = null;
        if (fresh === "above") a -= 2;
        else if (fresh === "below") z += 2;
        else while (z < v.length && v.charAt(z) === "\n") z++;
        if (z > a) editSpan(a, z, "", a);
      }
      function show() { seen = ta.value; sig = ""; draw(); paintPiano(); }
      /* i counts the blocks as listed now; the caret: "start", "end", or a place in the block */
      function go(i, caret, quiet) {
        var P = parts(), p = P[i]; if (!p || (locked() && lockedPart(P) !== i)) return false;
        if (!p.open) {
          var was = openIndex(P), empty = was >= 0 && !P[was].text.trim();
          tidy();
          if (empty) { P = cut(ta.value, 0); if (was < i) i--; p = P[i]; }
          setOpen(p);
        }
        say(""); at = i; show();
        if (!quiet) {
          ta.focus({ preventScroll: true });
          var c = caret === "end" ? ta.value.length - open.tail.length : open.head.length + (typeof caret === "number" ? caret : 0);
          ta.setSelectionRange(c, c); focusNow();
          var row = rowEl(i); if (row) row.scrollIntoView({ block: "nearest" });
        }
        return true;
      }
      function rowEl(i) { return list.querySelector(".lc-mdpad-row[data-i='" + i + "']"); }
      function focusRow(i) {
        var n = parts().length; i = Math.max(0, Math.min(n - 1, i)); at = i;
        var r = rowEl(i); if (r) r.querySelector(".nm").focus(); else addTop.focus();
        sure = -1; focusPreview(i, blocksOf(ta.value));
      }
      function toList(i) { var k = i == null ? openIndex(parts()) : i; tidy(); setOpen(null); show(); focusRow(Math.max(0, k)); }

      function addAfter(i) {
        if (!shapes()) return;
        tidy();
        var P = open ? parts() : cut(ta.value, 0), v = ta.value, p = P[Math.min(i, P.length - 1)], a, fresh;
        open = null;
        if (i < 0 || !p) { a = 0; fresh = v ? "below" : ""; if (v) editSpan(0, 0, "\n\n", 0); }
        else { a = p.e + 2; fresh = "above"; editSpan(p.e, p.e, "\n\n", a); }
        v = ta.value; open = { head: v.slice(0, a), tail: v.slice(a), fresh: fresh };
        at = openIndex(parts()); show(); ta.focus({ preventScroll: true }); ta.setSelectionRange(a, a);
        var row = rowEl(at); if (row) row.scrollIntoView({ block: "nearest" });
      }
      function readers(P, i) {
        var ids = idsOf(P[i].text);
        return P.filter(function (p, k) { return k !== i && ids.some(function (id) { return p.text.split("\n").some(function (l) { return wireRanges(l, id).length; }); }); }).length;
      }
      function removeAt(i) {
        if (!shapes()) return;
        var P = parts(), p = P[i]; if (!p) return;
        var n = readers(P, i);
        if (n && sure !== i) { sure = i; say((n === 1 ? "1 block reads" : n + " blocks read") + " from this one. ✕ again removes it."); return; }
        sure = -1; say("");
        if (p.open && !p.text.trim()) { tidy(); }
        else {
          var v = ta.value, a = p.s, z = p.e; open = null;
          while (z < v.length && v.charAt(z) === "\n") z++;
          if (z >= v.length) while (a > 0 && v.charAt(a - 1) === "\n") a--;
          editSpan(a, z, "", a);
        }
        setOpen(null); show(); focusRow(i);
      }
      function moveTo(i, j, keep) {
        if (!shapes()) return;
        var P = parts(), n = P.length; if (i === j || j < 0 || j >= n || !P[i]) return;
        var v = ta.value, lo = Math.min(i, j), hi = Math.max(i, j), gaps = [], texts = [], wasOpen = P[i].open, off = ta.selectionStart - P[i].s;
        for (var k = lo; k <= hi; k++) { texts.push(P[k].text); if (k < hi) gaps.push(v.slice(P[k].e, P[k + 1].s)); }
        texts.splice(j - lo, 0, texts.splice(i - lo, 1)[0]);
        var out0 = "", start = 0;
        texts.forEach(function (t, k) { if (k === j - lo) start = out0.length; out0 += t + (k < gaps.length ? gaps[k] : ""); });
        open = null; editSpan(P[lo].s, P[hi].e, out0, P[lo].s + start);
        setOpen(null); at = j;
        if (wasOpen && keep) go(j, Math.max(0, off)); else { show(); focusRow(j); }
      }

      function heir() {                                   /* the text changed under the window: which block is open now? */
        var P = cut(ta.value, 0);
        if (!P.length) return null;
        if (locked()) { var k = lockedPart(P); return k < 0 ? null : P[k]; }
        return P[touched || follow ? partAt(P, ta.selectionStart || 0) : 0];
      }
      function sync() {
        if (mode === "full" || busy) return;
        var v = ta.value;
        if (v !== seen) {
          var whole = open && v.length >= open.head.length + open.tail.length && v.indexOf(open.head) === 0 && v.slice(v.length - open.tail.length) === open.tail;
          if (seen === null || (!open && mode === "one" && (!touched || follow)) || (open && (!whole || blocksOf(v.slice(open.head.length, v.length - open.tail.length)).length > 1))) setOpen(heir());
          seen = v;
        }
        /* while a block is typed in, its row waits for a pause: nodes replaced
           between two letters would cut the undo into single letters */
        clearTimeout(drawT);
        if (open && document.activeElement === ta && sig) drawT = setTimeout(draw, 300); else draw();
        fit();
      }

      /* WHAT MAY BE WRITTEN, whoever writes: the keyboard, Doc, a code card,
         the page's agent, the brick board */
      function may(next) {
        if (mode === "read") { say("📖 This pad is to read."); return false; }
        if (!locked()) return true;
        var P = cut(ta.value, 0), k = lockedPart(P), v = ta.value; if (k < 0) return true;
        var h = v.slice(0, P[k].s), t = v.slice(P[k].e);
        var ok = next.length >= h.length + t.length && next.indexOf(h) === 0 && next.slice(next.length - t.length) === t &&
                 blocksOf(next.slice(h.length, next.length - t.length)).length < 2;
        if (!ok) say("Only “" + labelOf(P[k]).name + "” changes here.");
        return ok;
      }
      /* a piece arriving from elsewhere brings one block at most */
      function fits(piece) {
        var v = ta.value, a = open.head.length, z = v.length - open.tail.length;
        var n = blocksOf(v.slice(a, Math.max(a, ta.selectionStart)) + piece + v.slice(Math.min(z, ta.selectionEnd), z)).length;
        if (n < 2) return true;
        say("This holds " + (blocksOf(piece).length > 1 ? blocksOf(piece).length + " blocks" : "a second block") + ". One block is open here: bring them one at a time.");
        return false;
      }
      function clamp() {
        var a = open.head.length, z = ta.value.length - open.tail.length, s = ta.selectionStart, e = ta.selectionEnd;
        if (s >= a && e <= z) return false;
        ta.setSelectionRange(Math.min(z, Math.max(a, s)), Math.max(a, Math.min(z, e)));
        return true;
      }
      document.addEventListener("selectionchange", function () {
        if (mode === "full" || busy || !open || document.activeElement !== ta || ta.value !== seen) return;
        var a = open.head.length, z = ta.value.length - open.tail.length, s = ta.selectionStart, out1 = s < a || ta.selectionEnd > z;
        if (out1 && arrow && s === ta.selectionEnd && !locked()) {
          var d = arrow, P = parts(), i = openIndex(P) + d; arrow = 0;
          if (P[i]) { go(i, d < 0 ? "end" : "start"); return; }
        }
        if (out1) clamp();
      });
      ta.addEventListener("paste", function (e) {
        if (mode === "full" || !open) return;
        var t = e.clipboardData && e.clipboardData.getData("text/plain");
        if (t && !fits(t.replace(/\r\n?/g, "\n"))) { e.preventDefault(); e.stopImmediatePropagation(); }
      }, true);
      ta.addEventListener("beforeinput", function (e) {
        if (mode === "full" || busy || pass) return;
        var ty = e.inputType || "";
        if (/^history/.test(ty)) return;
        if (!open || ta.readOnly) { e.preventDefault(); return; }
        clamp();
        var a = open.head.length, z = ta.value.length - open.tail.length, s = ta.selectionStart, flat = s === ta.selectionEnd;
        if (flat && ((/^delete.*Backward/.test(ty) && s <= a) || (/^delete.*Forward/.test(ty) && s >= z))) { e.preventDefault(); return; }
        var d = e.data != null ? e.data : (e.dataTransfer && e.dataTransfer.getData("text/plain")) || "";
        if (d.length > 1 && !fits(d.replace(/\r\n?/g, "\n"))) { e.preventDefault(); return; }
        if (locked() && /^insertLineBreak|^insertParagraph/.test(ty) && !fits("\n")) e.preventDefault();
      });
      ta.addEventListener("input", sync);
      ta.addEventListener("focus", function () { touched = true; });

      win.addEventListener("keydown", function (e) {
        arrow = 0;
        if (mode === "full" || !open || e.isComposing) return;
        if (pop.el || fnd.box || ren || helpCard) return;
        var plain = !e.altKey && !e.ctrlKey && !e.metaKey && !e.shiftKey;
        if (e.key === "Escape" && !snip) { e.preventDefault(); e.stopPropagation(); toList(); return; }
        if (e.altKey && !e.ctrlKey && !e.metaKey && !e.shiftKey && /^Arrow(Up|Down)$/.test(e.key)) {
          e.preventDefault(); e.stopPropagation();
          var i = openIndex(parts()); moveTo(i, i + (e.key === "ArrowUp" ? -1 : 1), true); return;
        }
        if (plain && /^Arrow(Up|Down)$/.test(e.key)) { arrow = e.key === "ArrowUp" ? -1 : 1; return; }
        /* Enter on an empty last line: this block is done, the next one opens */
        if (plain && e.key === "Enter" && shapes() && ta.selectionStart === ta.selectionEnd) {
          var v = ta.value, a = open.head.length, z = v.length - open.tail.length, mid = v.slice(a, z), c = ta.selectionStart;
          if (!mid.trim() || v.slice(c, z).trim() || !/\n[ \t]*$/.test(v.slice(a, c)) || inFenceAt(c)) return;
          e.preventDefault(); e.stopPropagation();
          var end = a + mid.replace(/\s+$/, "").length;
          open = null; editSpan(end, z, "\n\n", end + 2);
          v = ta.value; open = { head: v.slice(0, end + 2), tail: v.slice(end + 2), fresh: "above" };
          at = openIndex(parts()); show(); ta.setSelectionRange(end + 2, end + 2);
        }
      }, true);

      list.addEventListener("keydown", function (e) {
        var row = e.target.closest && e.target.closest(".lc-mdpad-row"); if (!row) return;
        var i = +row.getAttribute("data-i"), mod = e.metaKey || e.ctrlKey, done = true;
        if (mod && !e.altKey && /^z$/i.test(e.key)) {
          setOpen(null); touched = true; ta.focus({ preventScroll: true });
          try { document.execCommand(e.shiftKey ? "redo" : "undo"); } catch (x) {}
          setOpen(null); show(); focusRow(i);
        }
        else if (mod) done = false;
        else if (e.altKey && e.key === "ArrowUp") moveTo(i, i - 1);
        else if (e.altKey && e.key === "ArrowDown") moveTo(i, i + 1);
        else if (e.altKey) done = false;
        else if (e.key === "ArrowUp") focusRow(i - 1);
        else if (e.key === "ArrowDown") focusRow(i + 1);
        else if (e.key === "ArrowRight") fold(i, true);
        else if (e.key === "ArrowLeft") fold(i, false);
        else if (e.key === "Home") focusRow(0);
        else if (e.key === "End") focusRow(1e9);
        else if (e.key === "+") addAfter(i);
        else if (e.key === "Delete" || e.key === "Backspace") removeAt(i);
        else if (e.key === "Escape") foldBtn.focus();
        else done = false;
        if (done) { e.preventDefault(); e.stopPropagation(); }
      });
      list.addEventListener("click", function (e) {
        if (e.target === addTop) { touched = true; addAfter(-1); return; }
        var bd = e.target.closest(".lc-mdpad-body");
        if (bd && !bd.hasAttribute("data-still") && String(window.getSelection()) === "") {   /* a click in the text read: it opens there */
          var ln = e.target.closest(".ln"), k = ln ? [].indexOf.call(bd.children, ln) : 0; touched = true;
          go(+bd.getAttribute("data-i"), parts()[+bd.getAttribute("data-i")].text.split("\n").slice(0, k).join("\n").length + (k ? 1 : 0)); return;
        }
        var row = e.target.closest(".lc-mdpad-row"); if (!row) return;
        var i = +row.getAttribute("data-i"); touched = true;
        if (e.target.closest(".add")) addAfter(i);
        else if (e.target.closest(".del")) removeAt(i);
        else if (e.target.closest(".tw")) fold(i);
        else if (e.target.closest(".nm")) { if (row.hasAttribute("data-open")) toList(i); else if (mode === "read" || !go(i, "start")) fold(i); }
      });
      /* ⠿ drag: the row under the pointer is where it lands */
      list.addEventListener("pointerdown", function (e) {
        var h = e.target.closest(".hd"); if (!h || !shapes()) return;
        e.preventDefault();
        var row = h.parentNode, i = +row.getAttribute("data-i"), to = i; row.classList.add("drag"); h.setPointerCapture(e.pointerId);
        function mv(ev) {
          var best = null;
          [].forEach.call(list.querySelectorAll(".lc-mdpad-row"), function (r) {
            var b = r.getBoundingClientRect(), d = Math.abs(ev.clientY - (b.top + b.height / 2)); r.classList.remove("over");
            if (!best || d < best.d) best = { d: d, r: r };
          });
          to = +best.r.getAttribute("data-i"); if (to !== i) best.r.classList.add("over");
          var L0 = list.getBoundingClientRect(); if (ev.clientY < L0.top + 24) list.scrollTop -= 12; else if (ev.clientY > L0.bottom - 24) list.scrollTop += 12;
        }
        function up(ev) {
          h.removeEventListener("pointermove", mv); h.removeEventListener("pointerup", up); h.removeEventListener("pointercancel", up);
          row.classList.remove("drag"); [].forEach.call(list.querySelectorAll(".over"), function (r) { r.classList.remove("over"); });
          if (ev.type === "pointerup" && to !== i) { touched = true; moveTo(i, to); }
        }
        h.addEventListener("pointermove", mv); h.addEventListener("pointerup", up); h.addEventListener("pointercancel", up);
      });

      /* the mode, on the pad's corner, when the lesson allows more than one */
      var btn = null;
      function setMode(m) {
        if (allowed.indexOf(m) < 0) return false;
        if (open) tidy();
        mode = m; src.setAttribute("data-lc-one", m); wrap.setAttribute("data-lc-edit", m);
        ta.readOnly = m === "read";
        if (m === "full") { open = null; ta.tabIndex = 0; fit(); paintPiano(); }
        else { setOpen(m === "read" ? null : heir()); show(); }
        if (btn) {
          var nx = allowed[(allowed.indexOf(m) + 1) % allowed.length];
          btn.textContent = NAMES[m]; btn.title = "Switch to " + NAMES[nx]; btn.setAttribute("aria-label", NAMES[m] + ". Switch to " + NAMES[nx]);
        }
        return true;
      }
      if (allowed.length > 1) {
        btn = document.createElement("button"); btn.type = "button"; btn.className = "lc-mdpad-modebtn";
        btn.addEventListener("click", function () { setMode(allowed[(allowed.indexOf(mode) + 1) % allowed.length]); });
        pills.insertBefore(btn, foldBtn);   /* always there: right of what appears late, so it never slides under a pointer */
      }
      wrap._lcMay = function (next) {
        if (mode === "full") return true;
        if (!may(next)) return false;
        var had = {}; cut(ta.value, 0).forEach(function (p) { had[p.text] = 1; });
        var n = cut(next, 0).filter(function (p) { return !had[p.text]; }).length;
        if (n > 1) { say("This brings " + n + " blocks. One block at a time here."); return false; }
        pass = true; follow = true; setTimeout(function () { pass = false; }, 0);
        return true;
      };
      wrap._lcEdit = setMode;
      return {
        sync: sync, may: may, start: function () { setMode(mode); compIcons().then(function (m) { _icons = m; sig = ""; sync(); }); },
        busy: function (on) { busy += on ? 1 : -1; }, follow: function () { follow = true; },
        reveal: function (pos) {
          if (mode === "full") return true;
          var P = parts(), i = partAt(P, pos); if (i < 0) return false;
          if (P[i].open) return true;
          touched = true;
          if (mode === "read" || (locked() && lockedPart(P) !== i)) { unfolded[keyOf(P[i])] = 1; show(); return false; }
          return go(i, 0, true);
        }
      };
    })();

    if (one) one.start();
    publish(false);  /* the seed is data too — no recompute storm on load */
    render();  /* show the seed immediately (escaped) … */
    if (window.lcLoadMarked) window.lcLoadMarked(render);  /* … then with marked */
    if (keysEl) paintPiano();
    if (keysEl && numbers) compIcons().then(function (m) { _icons = m; paintPiano(); });
  }

  /* code_chrome.md provides the scan registry; one registration covers the
     initial scan and every re-scan. */
  if (window.lcRegisterUpgrader) {
    window.lcRegisterUpgrader(".highlighter-rouge.mdpad, pre.mdpad", upgradeMdpad);
  }

  /* ── DOC'S PAD VERBS (Michel, 2026-10-10) — a music player's words for
     the film, and two for building:
       replay            the film from the beginning, even if it is open
       play / pause      on from here / hold on this frame
       moonwalk          backwards from here
       frame  with: n    jump to version n and hold (1 = the starter)
       stop              close the film, give the editor back
       type   with: n    type Doc's step n into the pad (resumes: a step
                         already there is not typed again)
       save   with: "…"  or with: n (step n's line) — 💾 Save… opened with
                         the line filled in; the author's or a demo pad
                         commits at once
     at: names the pad; without it, the page's first pad. */
  function padOf(el) {
    var p = el && el.closest ? el.closest(".lc-mdpad") : null;
    return p || document.querySelector(".lc-mdpad");
  }
  function film(pad, then) {
    var r = pad && pad._lcReplay;
    if (!r) return false;
    (r.on() ? Promise.resolve() : r.start()).then(function () { if (r.on()) then(r); });
    return true;
  }
  window.lcPadVerb = function (verb, el, arg, ctx) {
    var pad = padOf(el);
    if (!pad) return false;
    var steps = ctx && Array.isArray(ctx.steps) ? ctx.steps : null;
    if (steps && steps.length) pad._lcSteps = steps;
    var n = parseInt(arg, 10);
    switch (verb) {
      case "replay":   return film(pad, function (r) { r.go(0); r.play(1); });
      case "play":     return film(pad, function (r) { r.play(1); });
      case "moonwalk": return film(pad, function (r) { r.play(-1); });
      case "pause":    if (pad._lcReplay) pad._lcReplay.pause(); return !!pad._lcReplay;
      case "frame":    return film(pad, function (r) { r.go(Math.max(0, Math.min(r.count() - 1, (n || 1) - 1))); });
      case "stop":     if (pad._lcReplay) pad._lcReplay.stop(); return !!pad._lcReplay;
      case "type":     return pad._lcTypeStep ? pad._lcTypeStep(n || 1, steps) : false;
      case "help":     return pad._lcHelp ? pad._lcHelp(true) : false;
      case "find":     if (!pad._lcFind) return false; pad._lcFind(String(arg == null ? "" : arg)); return true;
      case "caret_at": return pad._lcCaretAt ? pad._lcCaretAt(arg) : false;
      case "complete": if (!pad._lcComplete) return false; pad._lcComplete(); return true;
      case "dismiss":  return pad._lcCloseAll ? pad._lcCloseAll() : false;   /* not "close": the accordion owns it */
      case "fold":     if (!pad._lcDrawer) return false; if (!pad.classList.contains("lc-mdpad-folded")) pad._lcDrawer(true); return true;
      case "show":     if (!pad._lcDrawer) return false; if (pad.classList.contains("lc-mdpad-folded")) pad._lcDrawer(false); return true;
      case "save":
        if (!pad._lcSaveAs) return false;
        var list = steps || pad._lcSteps || [];
        var line = !isNaN(n) && String(arg).trim() === String(n) ? ((list[n - 1] || {}).say || "") : String(arg == null ? "" : arg);
        pad._lcTyping.then(function () { pad._lcSaveAs(line); });
        return true;
    }
    return false;
  };
  if (window.lcVerbs) ["replay", "moonwalk", "frame", "stop", "type", "save", "fold", "show", "help", "find", "caret_at", "complete", "dismiss"].forEach(function (v) {
    window.lcVerbs.register(v, function (el, arg, ctx) { return window.lcPadVerb(v, el, arg, ctx); }, padOf);
  });
})();
</script>
