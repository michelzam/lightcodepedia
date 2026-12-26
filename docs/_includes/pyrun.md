{%- comment -%}
PyRun — the in-browser Python family, activated from md + IAL.

  python code block + {: .run }     editor with ▶ Run, doctests, show.grid/form
  python code block + {: .repl }    interactive REPL
  {: .run silent="true" }           executes on load, renders nothing
  link + {: .button }               styled button; an adjacent {: .onclick }
                                    Python block becomes its click handler

MicroPython (lazy-loaded, ~300 KB) runs the editor; buttons run on the
shared page instance against the steps-runtime preamble. CPython's
f'{x = }' is rewritten before the code reaches it (desugarFstrings). Exposes
window.lcBuildRunner / lcAttachRunner (the editable model builds its pad
here) and lcPyrun.edit (the agent's ⬇ Add keeps undo).

Auto-included by docs/_layouts/default.html.
{%- endcomment -%}

<style>
.lc-pyrun { border: 1px solid #d0d0d0; border-radius: 8px; overflow: hidden; margin: 1em 0; background: white; }
.lc-pyrun-title { background: #f3f4f6; padding: 0.45em 0.9em; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.85em; color: #444; border-bottom: 1px solid #d0d0d0; display: flex; align-items: center; gap: 0.5em; }
.lc-pyrun-title .lc-pyrun-lang { margin-left: auto; font-size: 0.75em; text-transform: uppercase; color: var(--lc-ink-mute, #616161); letter-spacing: 0.05em; }
.lc-pyrun textarea { display: block; width: 100%; box-sizing: border-box; border: none; outline: none; padding: 0.9em 1em; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.85em; line-height: 1.5; resize: none; background: #fafafa; color: #111; }   /* the grip below is the one handle (Michel, 2026-10-27: the corner one was "not useful and not in sync") */
.lc-pyrun-editor { display: flex; background: #fafafa; align-items: stretch; }
.lc-pyrun-codewrap { position: relative; flex: 1; min-width: 0; }
.lc-pyrun-codewrap .lc-pyrun-code { flex: none; width: 100%; padding-left: 0.6em; }
.lc-pyrun-hl { position: absolute; top: 0; left: 0; right: 0; bottom: 0; margin: 0; padding: 0.9em 1em 0.9em 0.6em; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.85em; line-height: 1.5; pointer-events: none; overflow: hidden; background: transparent; color: #111; white-space: pre-wrap; word-wrap: break-word; box-sizing: border-box; }
.lc-pyrun-hl code { font: inherit; background: transparent; padding: 0; color: inherit; display: block; will-change: transform; }
.lc-pyrun-codewrap .lc-pyrun-code { position: relative; background: transparent !important; color: transparent !important; caret-color: #111; }
.lc-pyrun-codewrap .lc-pyrun-code::selection { background: rgba(0, 102, 204, 0.18); color: transparent; }
.lc-pyrun .token.keyword, .lc-pyrun .token.boolean, .lc-pyrun .token.null { color: #cf222e; font-weight: 700; }   /* keywords bold (Michel, 2026-10-27) */
.lc-pyrun .token.string, .lc-pyrun .token.triple-quoted-string { color: #0a3069; }
.lc-pyrun .token.number { color: #0550ae; }
/* THE PALETTE (Michel, 2026-10-27): comments a lighter grey, punctuation and
   operators in their own colours, a name the same colour where it is defined
   and where it is called (Note the class, Note(...) the call) */
.lc-pyrun .token.comment { color: #6a737d; font-style: italic; }
.lc-pyrun .token.function, .lc-pyrun .token.class-name, .lc-pyrun .token.builtin, .lc-pyrun .token.decorator, .lc-pyrun .token.call, .lc-pyrun .token.type-name { color: #8250df; }
.lc-pyrun .token.operator { color: #b35900; }
.lc-pyrun .token.punctuation { color: #9aa0a6; }
/* CODE DOES NOT WRAP (Michel, 2026-10-06/07). An overlay editor can only
   disagree with its caret where a line wraps, so a long line scrolls
   sideways instead; the overlay follows scrollLeft. By CSS alone: the
   first cut (wrap="off" + overflow:auto as well) left the editor
   read-only on the iPhone (WebKit), and this is the smallest piece.
   The gutter still measures rows through a mirror that copies the
   editor's white-space: true either way, one number per line. */
.lc-pyrun-code, .lc-pyrun-hl { white-space: pre; word-wrap: normal; overflow-wrap: normal; }
.lc-pyrun-mirror { position: absolute; top: 0; left: 0; visibility: hidden; pointer-events: none; box-sizing: border-box; margin: 0; }
.lc-pyrun-mirror div { min-height: 1.5em; }
.lc-pyrun-gutter { position: relative; overflow: hidden; background: #f3f4f6; border-right: 1px solid #e8e8e8; user-select: none; min-width: 2.5em; }
.lc-pyrun-gutter-inner { padding: 0.9em 0.5em 0.9em 0.6em; color: var(--lc-ink-mute, #616161); font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.85em; line-height: 1.5; text-align: right; white-space: pre; pointer-events: none; will-change: transform; }
.lc-pyrun-bar { display: flex; align-items: center; gap: 0.6em; padding: 0.5em 0.9em; background: #f3f4f6; border-top: 1px solid #e0e0e0; }
.lc-pyrun-bar button { background: #0066cc; color: white; border: none; border-radius: 4px; padding: 0.35em 0.9em; cursor: pointer; font-size: 0.85em; font-weight: 500; }
.lc-pyrun-bar button:hover:not(:disabled) { background: #0052a3; }
.lc-pyrun-bar button:disabled { background: #888; cursor: progress; }
.lc-pyrun-bar .lc-pyrun-clear { background: #e5e5e5; color: #333; }
.lc-pyrun-bar .lc-pyrun-clear:hover:not(:disabled) { background: #d0d0d0; }
.lc-pyrun-bar .lc-pyrun-test { background: #3d7330; }
.lc-pyrun-bar .lc-pyrun-test:hover:not(:disabled) { background: #33641f; }
.lc-pyrun-bar .lc-pyrun-status { margin-left: auto; font-size: 0.78em; color: #666; }
.lc-pyrun-bar .lc-pyrun-sound { font-size: 0.78em; }
.lc-pyrun-bar .lc-pyrun-sound[hidden] { display: none; }
/* 💬 SUBTITLES (Michel, 2026-10-27): an overlay over the editor where every
   part of the program says what it is — hover on a laptop, tap on a phone,
   the line under the bar repeats it. Reading mode: the editor waits below. */
.lc-pyrun-subs { position: absolute; top: 0; left: 0; right: 0; bottom: 0; margin: 0; padding: 0.9em 1em 0.9em 0.6em; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.85em; line-height: 1.5; background: #fafafa; color: #111; overflow: auto; white-space: pre; box-sizing: border-box; z-index: 2; }
.lc-pyrun-subs[hidden] { display: none; }
.lc-pyrun-subtitled .lc-pyrun-code { pointer-events: none; }
/* THE SUBTITLES KEEP THE EDITOR'S LINES (Michel, 2026-11-02, Safari: "the editor lines become higher
   … it flicks … and the line numbers in the gutter are not aligned anymore"): the dotted line is a
   text decoration, which takes no room, and each subtitled line is exactly one editor line high —
   WebKit lets a taller glyph (an emoji) or a border grow a line box; a fixed height does not. */
.lc-pyrun-subs .lc-sub { text-decoration: underline dotted #8250df; text-decoration-thickness: 1px; text-underline-offset: 3px; cursor: help; border-radius: 2px; line-height: inherit; }
.lc-pyrun-subs .lc-sub-kw { color: #cf222e; font-weight: 700; }
.lc-pyrun-subs .lc-sub-string { color: #0a3069; }
.lc-pyrun-subs .lc-sub-number { color: #0550ae; }
.lc-pyrun-subs .lc-sub-comment { color: #6a737d; font-style: italic; }
.lc-pyrun-subs .lc-sub-def, .lc-pyrun-subs .lc-sub-builtin, .lc-pyrun-subs .lc-sub-call, .lc-pyrun-subs .lc-sub-type { color: #8250df; }
.lc-pyrun-subs .lc-sub-op { color: #b35900; }
.lc-pyrun-subs .lc-sub-punct { color: #9aa0a6; }
.lc-pyrun-readonly .lc-pyrun-code, .lc-pyrun-readonly .lc-pyrun-editor { background: #f7f7f9; }
.lc-pyrun-readonly .lc-pyrun-grip { display: none; }
.lc-pyrun-subs .lc-sub-line { display: block; height: 1.5em; line-height: 1.5; overflow: visible; }
.lc-pyrun-subs .lc-sub-line.lc-sub-hidden { display: none; }
.lc-pyrun-folds { position: absolute; top: 0; left: 0; right: 0; bottom: 0; pointer-events: none; }
.lc-pyrun-folds[hidden] { display: none; }
.lc-pyrun-gfold { position: absolute; left: 0.1em; width: 1em; height: 1.5em; padding: 0; border: none; background: transparent; color: #8250df; cursor: pointer; pointer-events: auto; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.85em; line-height: 1.5; }
.lc-pyrun-subtitled .lc-pyrun-gutter-inner { padding-left: 1.3em; }
.lc-pyrun-subs .lc-sub:hover, .lc-pyrun-subs .lc-sub.lc-sub-on { background: #efe6ff; }
.lc-pyrun-subline { padding: 0.5em 0.9em; font-size: 0.85em; background: #faf5ff; border-top: 1px solid #e9d8ff; color: #3b2a63; }
.lc-pyrun-subline[hidden] { display: none; }
.lc-pyrun-subline code { background: #efe6ff; padding: 0 0.3em; border-radius: 3px; }
/* ↕ THE GRIP (Michel, 2026-10-27: "a vertical resizing handle, like mdpad"):
   a bar under the editor, dragged, sets its height for this visit; a double-click gives the program's own height back */
.lc-pyrun-grip { height: 0.75em; cursor: ns-resize; touch-action: none; display: flex; align-items: center; justify-content: center; background: #f3f4f6; border-top: 1px solid #e8e8e8; }
.lc-pyrun-grip::before { content: ""; width: 3.2em; height: 4px; border-radius: 3px; background: #c4c9d4; }
.lc-pyrun-grip:hover::before, .lc-pyrun[data-lc-resizing] .lc-pyrun-grip::before { background: #0066cc; }
.lc-pyrun-tabs { display: flex; gap: 2px; padding: 0.35em 0.6em 0; background: #f3f4f6; border-bottom: 1px solid #d0d0d0; }
.lc-pyrun-tab { font: 600 0.85em system-ui, sans-serif; padding: 0.35em 0.9em; border: 1px solid transparent; border-bottom: none; border-radius: 6px 6px 0 0; background: transparent; color: #555; cursor: pointer; margin-bottom: -1px; }
.lc-pyrun-tab[aria-selected="true"] { background: #fafafa; color: #111; border-color: #d0d0d0; }
.lc-pyrun-ui { display: none; padding: 0.6em 0.9em; background: #fafafa; }
.lc-pyrun-oi-ui .lc-pyrun-ui { display: block; }
.lc-pyrun-oi-ui .lc-pyrun-editor, .lc-pyrun-oi-ui .lc-pyrun-grip { display: none; }
.lc-pyrun-ui-body > blockquote { margin: 0 0 0.6em; padding: 0.3em 0.8em; border-left: 3px solid #8250df; color: #3b2a63; background: #faf5ff; }
.lc-pyrun-ui-body .button { font-size: 0.9em; padding: 0.35em 0.9em; margin: 0.2em 0 0.8em; }
.lc-pyrun-ui-md summary { cursor: pointer; font-size: 0.8em; color: #616161; }
.lc-pyrun-ui-md pre { font: 0.8em/1.45 ui-monospace, SFMono-Regular, Menlo, monospace; background: #f3f4f6; padding: 0.6em; border-radius: 6px; overflow-x: auto; white-space: pre; }
.lc-pyrun .lc-pyrun-goto { color: inherit; text-decoration: underline dotted; text-underline-offset: 2px; cursor: pointer; }
.lc-pyrun .lc-pyrun-goto:hover { text-decoration-style: solid; }
.lc-pyrun-bar .lc-pyrun-icon { background: transparent; color: #333; padding: 0.25em 0.45em; font-size: 1em; border: 1px solid transparent; }
.lc-pyrun-bar .lc-pyrun-icon:hover:not(:disabled) { background: #e5e5e5; border-color: #d0d0d0; }
.lc-pyrun-bar .lc-pyrun-icon:disabled { background: transparent; opacity: 0.5; }
.lc-pyrun-bar .lc-pyrun-switch { background: transparent; color: #333; display: inline-flex; align-items: center; gap: 0.35em; padding: 0.25em 0.45em; font-size: 1em; border: 1px solid transparent; }
.lc-pyrun-bar .lc-pyrun-switch:hover:not(:disabled) { background: #e5e5e5; border-color: #d0d0d0; }
.lc-pyrun-track { display: inline-block; width: 26px; height: 14px; border-radius: 7px; background: #c9c9c9; position: relative; transition: background 0.15s; }
.lc-pyrun-knob { position: absolute; top: 2px; left: 2px; width: 10px; height: 10px; border-radius: 50%; background: #fff; transition: left 0.15s; }
.lc-pyrun-switch[aria-checked="true"] .lc-pyrun-track { background: #8250df; }
.lc-pyrun-switch[aria-checked="true"] .lc-pyrun-knob { left: 14px; }
/* 💡 COMPLETION (Michel, 2026-10-27: "code completion, a bit like in mdpad"):
   Ctrl+Space, or a word of two letters, lists what fits — keywords, the
   helpers, the program's own names, an object's attributes after a dot */
.lc-pyrun-comp { position: absolute; z-index: 6; min-width: 14em; max-width: 24em; max-height: 13em; overflow: auto; background: #fff; border: 1px solid #c8c8c8; border-radius: 6px; box-shadow: 0 6px 18px rgba(0,0,0,0.12); font-size: 0.85em; }
.lc-pyrun-comp .o { display: flex; gap: 0.5em; align-items: baseline; padding: 0.2em 0.6em; cursor: pointer; white-space: nowrap; }
.lc-pyrun-comp .o.on { background: #dbeafe; }
.lc-pyrun-comp .l { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-weight: 600; }
.lc-pyrun-comp .d { color: #777; overflow: hidden; text-overflow: ellipsis; }
/* ✨ THE SAME SYMBOL, LIT (Michel, 2026-10-27: "flash the other occurrences
   of a given symbol when selected"): a layer under the colours marks every
   other occurrence of the selected word */
.lc-pyrun-marks { position: absolute; top: 0; left: 0; right: 0; bottom: 0; margin: 0; padding: 0.9em 1em 0.9em 0.6em; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.85em; line-height: 1.5; pointer-events: none; overflow: hidden; background: transparent; color: transparent; white-space: pre; word-wrap: normal; box-sizing: border-box; }
.lc-pyrun-marks code { font: inherit; background: transparent; padding: 0; color: inherit; display: block; will-change: transform; }
.lc-pyrun-marks mark { background: #fff2a8; color: transparent; border-radius: 2px; box-shadow: 0 0 0 1px #f5d76e; }
.lc-pyrun-out { margin: 0; padding: 0.9em 1em; background: #1e1e1e; color: #d4d4d4; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.85em; line-height: 1.5; white-space: pre-wrap; min-height: 2em; max-height: 300px; overflow-y: auto; }
.lc-pyrun-out.lc-empty { color: #888; font-style: italic; }
.lc-pyrun-out .lc-err { color: #ff6b6b; }
/* the question, and the line the reader answers on — a terminal's own look:
   the caret sits where the prompt ends, and Enter sends it */
.lc-pyrun-ask { display: inline; }
.lc-pyrun-ask-box { background: transparent; border: 0; border-bottom: 1px solid #4d4d4d;
  color: #9cdcfe; font: inherit; outline: none; min-width: 8em; padding: 0 0.15em; caret-color: #9cdcfe; }
.lc-pyrun-ask-box:focus { border-bottom-color: #9cdcfe; }
.lc-pyrun-view { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 12px; padding: 0.9em 1em; background: #fafbfc; border-top: 1px solid #e0e0e0; }
.lc-pyrun-view:empty { display: none; }
.lc-pyrun-view .lc-rt-card { border: 1px solid #e0e0e0; border-radius: 8px; padding: 0.8em 1em; background: white; transition: transform 0.15s, box-shadow 0.15s; }
.lc-pyrun-view .lc-rt-card:hover { transform: translateY(-2px); box-shadow: 0 4px 14px rgba(0,0,0,0.06); border-color: #0066cc; }
.lc-pyrun-view .lc-rt-card h3 { margin: 0 0 0.4em; font-size: 1em; color: #222; }
.lc-pyrun-view .lc-rt-card .lc-rt-row { margin: 0.15em 0; font-size: 0.88em; color: #444; }
.lc-pyrun-view .lc-rt-card .lc-rt-row b { color: #0066cc; margin-right: 0.4em; }
.lc-pyrun-view .lc-rt-card .lc-rt-val { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.88em; color: #333; word-break: break-word; }
.lc-pyrun-bound { padding: 0.9em 1em; background: #fafbfc; border-bottom: 1px solid #d0d0d0; }
.lc-pyrun-bound:empty { display: none; }
.lc-pyrun-bound .lc-rt-card { border: 1px solid #e0e0e0; border-radius: 8px; padding: 0.8em 1em; background: white; transition: transform 0.15s, box-shadow 0.15s; }
.lc-pyrun-bound .lc-rt-card h3 { margin: 0 0 0.4em; font-size: 1em; color: #222; }
.lc-pyrun-bound .lc-rt-card .lc-rt-row { margin: 0.15em 0; font-size: 0.88em; color: #444; }
.lc-pyrun-bound .lc-rt-card .lc-rt-row b { color: #0066cc; margin-right: 0.4em; }
.lc-pyrun-bound .lc-rt-card .lc-rt-val { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.88em; color: #333; word-break: break-word; }
.lc-pyrun-fold > summary { padding: 0.45em 0.9em; cursor: pointer; background: #f3f4f6; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.85em; color: #444; user-select: none; list-style: none; display: flex; align-items: center; gap: 0.5em; }
.lc-pyrun-fold > summary::-webkit-details-marker { display: none; }
.lc-pyrun-fold > summary::before { content: "▶"; font-size: 0.7em; transition: transform 0.15s; color: #888; }
.lc-pyrun-fold[open] > summary::before { transform: rotate(90deg); }
.lc-pyrun-fold > summary:hover { background: #e8e9eb; }
.lc-pyrun-fold[open] > summary { border-bottom: 1px solid #d0d0d0; }
.lc-pyrun-tests { background: #fafbfc; border-top: 1px solid #e0e0e0; }
.lc-pyrun-uml { display: none; border-top: 1px solid #d0d0d0; background: #fcfcfd; padding: 0.4em 0.9em 0.6em; max-height: 420px; overflow: auto; }
.lc-pyrun.lc-pyrun-ut-diagram .lc-pyrun-uml { display: block; }
.lc-pyrun.lc-pyrun-ut-diagram .lc-pyrun-out, .lc-pyrun.lc-pyrun-ut-diagram .lc-pyrun-ut-body { display: none; }
.lc-pyrun-uml-title { font-size: 0.78em; color: #6b7280; margin-bottom: 0.3em; }
.lc-pyrun-uml-svg { display: flex; justify-content: center; overflow-x: auto; min-height: 2em; }
.lc-pyrun-uml-svg svg { max-width: 100%; height: auto; }
.lc-pyrun-ut-tabs { display: flex; gap: 0.2em; padding: 0.3em 0.6em 0; background: #f3f4f6; border-top: 1px solid #e0e0e0; }
.lc-pyrun-ut-tab { border: 1px solid transparent; border-bottom: none; background: none; padding: 0.3em 0.8em; border-radius: 6px 6px 0 0; font-size: 0.85em; cursor: pointer; color: #555; }
.lc-pyrun-ut-tab[aria-selected="true"] { background: #fff; border-color: #d0d0d0; color: #111; font-weight: 600; }
.lc-pyrun-ut-body { background: #fff; border-top: 1px solid #d0d0d0; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.85em; max-height: 340px; overflow-y: auto; }
.lc-pyrun.lc-pyrun-ut-console .lc-pyrun-ut-body { display: none; }
.lc-pyrun.lc-pyrun-ut-tests .lc-pyrun-out { display: none; }
.lc-pyrun-ut-bar { height: 0.9em; margin: 0.7em 0.9em 0.3em; border-radius: 999px; background: #fde2e2; overflow: hidden; }
.lc-pyrun-ut-fill { height: 100%; background: #2e9d4f; transition: width 0.4s ease; }
.lc-pyrun-ut-red .lc-pyrun-ut-fill { background: #d64545; }
.lc-pyrun-ut-sum { padding: 0 0.9em 0.5em; font-weight: 600; }
.lc-pyrun-ut-green .lc-pyrun-ut-sum { color: #1f7a3a; }
.lc-pyrun-ut-red .lc-pyrun-ut-sum { color: #b00; }
.lc-pyrun-ut-row { padding: 0.35em 0.9em; border-top: 1px solid #f0f0f0; }
.lc-pyrun-ut-row.lc-ut-bad { background: #fff5f5; }
.lc-pyrun-ut-name { font-weight: 600; }
.lc-pyrun-ut-why { display: block; margin: 0.2em 0 0 1.7em; color: #b00; white-space: pre-wrap; }
.lc-pyrun-tests:empty { display: none; }
.lc-pyrun-tests .lc-pyrun-test-summary { padding: 0.5em 0.9em; font-weight: 600; background: #f3f4f6; border-bottom: 1px solid #d0d0d0; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.85em; color: #333; }
.lc-pyrun-tests .lc-pyrun-test-row { padding: 0.4em 0.9em; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.85em; border-bottom: 1px solid #f0f0f0; white-space: pre-wrap; }
.lc-pyrun-tests .lc-pyrun-test-row:last-child { border-bottom: none; }
.lc-pyrun-tests .lc-pyrun-test-pass { color: #2a7a2a; }
.lc-pyrun-tests .lc-pyrun-test-fail { color: #b00; background: #fff5f5; }
.lc-pyrun-tests .lc-pyrun-test-empty { color: var(--lc-ink-mute, #616161); font-style: italic; }

.lc-pyrepl { border: 1px solid #d0d0d0; border-radius: 8px; overflow: hidden; margin: 1em 0; background: #1e1e1e; }
.lc-pyrepl-title { background: #f3f4f6; padding: 0.45em 0.9em; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.85em; color: #444; border-bottom: 1px solid #d0d0d0; display: flex; align-items: center; gap: 0.5em; }
.lc-pyrepl-title .lc-pyrepl-reset { margin-left: auto; background: #e5e5e5; color: #333; border: none; border-radius: 4px; padding: 0.15em 0.55em; cursor: pointer; font-size: 0.95em; line-height: 1; }
.lc-pyrepl-title .lc-pyrepl-reset:hover { background: #d0d0d0; }
.lc-pyrepl-title .lc-pyrepl-status { font-size: 0.78em; color: #888; font-style: italic; margin-left: 0.5em; }
.lc-pyrepl-transcript { margin: 0; padding: 0.9em 1em; color: #d4d4d4; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.85em; line-height: 1.5; white-space: pre-wrap; min-height: 4em; max-height: 320px; overflow-y: auto; }
.lc-pyrepl-transcript:empty::before { content: "type a Python expression below and press Enter"; color: #888; font-style: italic; }
.lc-pyrepl-transcript .lc-pyrepl-prompt-line { color: #6aa84f; }
.lc-pyrepl-transcript .lc-pyrepl-err { color: #ff6b6b; }
.lc-pyrepl-input-row { display: flex; align-items: center; gap: 0.5em; padding: 0.5em 1em; background: #1e1e1e; border-top: 1px solid #333; }
.lc-pyrepl-marker { color: #6aa84f; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.85em; font-weight: bold; user-select: none; }
.lc-pyrepl-input { flex: 1; min-width: 0; background: transparent; border: none; outline: none; color: #d4d4d4; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.85em; line-height: 1.5; padding: 0; }
.lc-pyrepl-input:disabled { color: #666; }

.button { display: inline-block; padding: 0.5em 1.2em; background: #0066cc; color: white !important; text-decoration: none !important; border-radius: 4px; font-weight: 600; transition: background 0.15s; margin: 0.2em 0.3em 0.2em 0; }
/* safety net: if {: .button } is written on its own line it becomes a block IAL
   on the wrapping <p>, leaving the inner link the site colour (low contrast);
   force the inner link readable so the button works either way */
.button a { color: #fff !important; }
.button:hover { background: #0052a3; }
.button[kind="secondary"], .button-secondary { background: #6c757d; } .button[kind="secondary"]:hover, .button-secondary:hover { background: #5a6268; }
.button[kind="success"], .button-success { background: #28a745; } .button[kind="success"]:hover, .button-success:hover { background: #1e7e34; }
.button[kind="danger"], .button-danger { background: #dc3545; } .button[kind="danger"]:hover, .button-danger:hover { background: #bd2130; }
.button[kind="outline"], .button-outline { background: transparent; color: #0066cc !important; border: 2px solid #0066cc; padding: calc(0.5em - 2px) calc(1.2em - 2px); }
.button[kind="outline"]:hover, .button-outline:hover { background: #0066cc; color: white !important; }
</style>

<script>
/* 🗺 THE CODE'S CLASS DIAGRAM (Michel, 2026-12-14: "replace BlueJ with our
   components (py editor and Diagram plugin)… activate the diag plugin for the
   code"): a runner with diagram="true" draws the classes of ITS program —
   read from the text, nothing runs — as the component model's diagram looks:
   records (name | attributes | methods), inheritance as a hollow triangle, and
   an association wherever an attribute's type hint names a class of the
   program (Person | None → 0..1, list[Person] → *). No hint, no arrow: the
   hints mypy asks for are what draw the lines. */
window.lcPyUml = (function () {
  function esc(t) { return String(t).replace(/([{}|<>"\\])/g, "\\$1"); }
  function read(src) {
    var lines = String(src || "").split("\n"), classes = [], cur = null, meth = null, params = {};
    lines.forEach(function (raw) {
      var line = raw.replace(/#.*$/, ""), ind = /^\s*/.exec(line)[0].length, m;
      if (!line.trim()) return;
      if ((m = /^class\s+(\w+)\s*(?:\(([^)]*)\))?\s*:/.exec(line))) {
        cur = { name: m[1], bases: (m[2] || "").split(",").map(function (b) { return b.trim(); }).filter(function (b) { return b && b !== "object"; }), attrs: [], methods: [], ind: 0 };
        classes.push(cur); meth = null; return;
      }
      if (cur && ind === 0) { cur = null; meth = null; return; }
      if (!cur) return;
      if ((m = /^\s+def\s+(\w+)\s*\(([^)]*)\)\s*(?:->\s*([^:]+))?:/.exec(line))) {
        params = {};
        var ps = m[2].split(",").map(function (p) { return p.trim(); }).filter(function (p) { return p && p !== "self" && p !== "cls"; });
        ps.forEach(function (p) { var q = /^\*{0,2}(\w+)\s*(?::\s*([^=]+))?/.exec(p); if (q && q[2]) params[q[1]] = q[2].trim(); });
        meth = m[1];
        if (meth !== "__init__") cur.methods.push(m[1] + "(" + ps.map(function (p) { return p.split(/[:=]/)[0].trim(); }).join(", ") + ")" + (m[3] ? " : " + m[3].trim() : ""));
        return;
      }
      var re = /self\.(\w+)\s*(?::\s*([^=]+?))?\s*=(?!=)\s*(\w+)?/g;
      while ((m = re.exec(line))) {
        var type = m[2] ? m[2].trim() : (m[3] && params[m[3]] ? params[m[3]] : "");
        var had = cur.attrs.filter(function (a) { return a.name === m[1]; })[0];
        if (!had) cur.attrs.push({ name: m[1], type: type });
        else if (!had.type && type) had.type = type;
      }
    });
    return classes;
  }
  function dot(src) {
    var cs = read(src), names = cs.map(function (c) { return c.name; });
    var L = ["digraph code {", "  rankdir=BT; nodesep=0.5; ranksep=0.6;",
      '  graph [fontname="Source Sans Pro, sans-serif", fontsize=10];',
      '  node [fontname="Source Sans Pro, sans-serif", penwidth=0.6, shape=record, style=filled, color="gray60", fillcolor="#fffbea", fontsize=11];',
      '  edge [fontname="Source Sans Pro, sans-serif", fontsize=10, penwidth=0.6, arrowhead=vee, arrowsize=0.8];'];
    var edges = [];
    cs.forEach(function (c) {
      var attrs = c.attrs.map(function (a) { return esc(a.name + (a.type ? " : " + a.type.replace(/^["']|["']$/g, "") : "")) + "\\l"; }).join("");
      var meths = c.methods.map(function (x) { return esc(x) + "\\l"; }).join("");
      L.push("  " + c.name + ' [label="{' + esc(c.name) + "|" + attrs + "|" + meths + '}"];');
      c.bases.forEach(function (b) { if (names.indexOf(b) >= 0) edges.push("  " + c.name + " -> " + b + " [arrowhead=empty];"); });
      c.attrs.forEach(function (a) {
        if (!a.type) return;
        var t = a.type.replace(/["']/g, "");
        names.forEach(function (n) {
          if (!new RegExp("\\b" + n + "\\b").test(t)) return;
          var many = /\b(list|List|set|Set|tuple|dict|Sequence|Iterable)\b/.test(t), opt = /None|Optional/.test(t);
          edges.push("  " + c.name + " -> " + n + ' [label=" ' + esc(a.name) + "  " + (many ? "*" : opt ? "0..1" : "1") + ' "' + (n === c.name ? ", dir=forward" : "") + "];");
        });
      });
    });
    return { classes: names, dot: L.concat(edges, ["}"]).join("\n") };
  }
  var vizP = null;
  function viz() {
    return vizP || (vizP = window._lcVizReady || (window._lcVizReady = new Promise(function (res, rej) {
      if (window.Viz) { window.Viz.instance().then(res).catch(rej); return; }
      var s = document.createElement("script");
      s.src = "{{ "/assets/js/viz-global.js" | relative_url }}";
      s.onload = function () { window.Viz.instance().then(res).catch(rej); };
      s.onerror = function () { rej(new Error("no Graphviz")); };
      document.head.appendChild(s);
    })));
  }
  return { read: read, dot: dot, viz: viz };
})();
</script>
<script>
/* ♻️ REFACTORING, IN THE PAD (Michel, 2026-12-14: "is there a way to bring here
   the 2 refactoring techniques? extract method and rename?"). Two pure text
   transformations a runner with refactor="true" offers as ✏️ and ✂️; read
   from the program's text, nothing runs. */
window.lcRefactor = (function () {
  var KW = ("False None True and as assert async await break class continue def del elif else except finally for from " +
    "global if import in is lambda nonlocal not or pass raise return try while with yield print len range str int float " +
    "list dict set tuple bool super isinstance object type self cls").split(" ");
  /* the code with strings and comments blanked (same length): what a rename may touch */
  function bare(src) {
    var out = "", i = 0, n = src.length;
    while (i < n) {
      var c = src[i];
      if (c === "#") { while (i < n && src[i] !== "\n") { out += " "; i++; } continue; }
      if (c === "'" || c === '"') {
        var q = src.substr(i, 3) === c + c + c ? c + c + c : c, j = i + q.length;
        while (j < n && src.substr(j, q.length) !== q) { if (src[j] === "\\") j++; if (q.length === 1 && src[j] === "\n") break; j++; }
        j = Math.min(n, j + q.length);
        out += src.slice(i, j).replace(/[^\n]/g, " "); i = j; continue;
      }
      out += c; i++;
    }
    return out;
  }
  function wordAt(src, s, e) {
    if (e > s && /\W/.test(src.slice(s, e).trim())) return src.slice(s, e).trim();
    var a = s, b = Math.max(s, e);
    while (a > 0 && /\w/.test(src[a - 1])) a--;
    while (b < src.length && /\w/.test(src[b])) b++;
    return src.slice(a, b);
  }
  /* ✏️ every whole-word use of a name, outside strings and comments */
  function rename(src, from, to) {
    if (!/^[A-Za-z_]\w*$/.test(from) || !/^[A-Za-z_]\w*$/.test(to)) return { src: src, count: 0 };
    var b = bare(src), re = new RegExp("\\b" + from + "\\b", "g"), m, out = "", last = 0, count = 0;
    while ((m = re.exec(b))) { out += src.slice(last, m.index) + to; last = m.index + from.length; count++; }
    return { src: out + src.slice(last), count: count };
  }
  /* ✏️ wider (Michel, 2026-12-15: "an option to apply the rename also in
     strings, comments and other names"). opts.text: also inside strings and
     comments (allText: the whole source is prose — a story pad); opts.related:
     the same words in their other spellings, inside other names —
     YOUR_CLASS → Dragon also makes TestYourClass TestDragon, your_class
     dragon, YOUR_CLASS_COUNT DRAGON_COUNT. → {src, count, text, related} */
  function words(n) { return n.replace(/([a-z0-9])([A-Z])/g, "$1_$2").split("_").filter(Boolean).map(function (w) { return w.toLowerCase(); }); }
  function cap(w) { return w.charAt(0).toUpperCase() + w.slice(1); }
  function spellings(ws) {
    return { snake: ws.join("_"), upper: ws.join("_").toUpperCase(), camel: ws.map(cap).join(""),
             lower: ws[0] + ws.slice(1).map(cap).join("") };
  }
  function esc(t) { return t.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"); }
  function renameWide(src, from, to, opts, allText) {
    opts = opts || {};
    if (!/^[A-Za-z_]\w*$/.test(from) || !/^[A-Za-z_]\w*$/.test(to)) return { src: src, count: 0, text: 0, related: 0 };
    var b = allText ? src.replace(/[^\n]/g, " ") : bare(src), hits = [];
    function scan(re, repl, kind) {
      var m; re.lastIndex = 0;
      while ((m = re.exec(src))) hits.push({ at: m.index, len: m[0].length, to: repl, kind: kind });
    }
    scan(new RegExp("(?<![\\w])" + esc(from) + "(?![\\w])", "g"), to, "name");
    if (opts.related) {
      var f = spellings(words(from)), t = spellings(words(to));
      var seen = {};
      [["snake", "(?<![A-Za-z0-9])", "(?![a-z0-9])"], ["upper", "(?<![A-Za-z0-9])", "(?![A-Z0-9])"],
       ["camel", "(?<![A-Z])", "(?![a-z0-9])"], ["lower", "(?<![A-Za-z0-9])", "(?![a-z0-9])"]].forEach(function (k) {
        var w = f[k[0]]; if (!w || seen[w]) return; seen[w] = 1;
        scan(new RegExp(k[1] + esc(w) + k[2], "g"), t[k[0]], "related");
      });
    }
    hits.sort(function (x, y) { return x.at - y.at || y.len - x.len || (x.kind === "name" ? -1 : 1); });
    var out = "", last = 0, n = { name: 0, text: 0, related: 0 };
    hits.forEach(function (h) {
      if (h.at < last) return;
      var inText = b.substr(h.at, h.len) !== src.substr(h.at, h.len);
      if (inText && !opts.text) return;
      var whole = !/\w/.test(src[h.at - 1] || "") && !/\w/.test(src[h.at + h.len] || "");
      var kind = inText ? "text" : (h.kind === "name" && whole ? "name" : "related");
      if (kind === "related" && !opts.related) return;
      out += src.slice(last, h.at) + h.to; last = h.at + h.len; n[kind]++;
    });
    return { src: out + src.slice(last), count: n.name, text: n.text, related: n.related };
  }
  function indentOf(l) { return /^\s*/.exec(l)[0].length; }
  function names(text) {
    var seen = [], re = /(^|[^.\w])([A-Za-z_]\w*)/g, m, b = bare(text);
    while ((m = re.exec(b))) if (KW.indexOf(m[2]) < 0 && seen.indexOf(m[2]) < 0 && b[m.index + m[0].length] !== "(" ) seen.push(m[2]);
    return seen;
  }
  function assigned(lines) {
    var got = [];
    lines.forEach(function (l) {
      var b = bare(l), m = /^\s*([A-Za-z_][\w, ]*?)\s*(?:\+|-|\*|\/)?=(?!=)/.exec(b) || /^\s*for\s+([\w, ]+?)\s+in\b/.exec(b) || /\bas\s+(\w+)\s*:/.exec(b);
      if (m) m[1].split(",").forEach(function (x) { x = x.trim(); if (/^[A-Za-z_]\w*$/.test(x) && got.indexOf(x) < 0) got.push(x); });
    });
    return got;
  }
  /* ✂️ the selected lines become a method (or a function) of their own:
     what they read from before becomes its parameters, what is read after
     them comes back from it; the lines are replaced by the call */
  function extract(src, s, e, name) {
    if (!/^[A-Za-z_]\w*$/.test(name || "")) return { ok: false, why: "a name is letters, digits and _" };
    var lines = src.split("\n"), at = function (pos) { return src.slice(0, pos).split("\n").length - 1; };
    var a = at(s), z = at(e > s && src[e - 1] === "\n" ? e - 1 : e);
    var sel = lines.slice(a, z + 1);
    if (!sel.some(function (l) { return l.trim(); })) return { ok: false, why: "select the lines to extract" };
    var ind = Math.min.apply(null, sel.filter(function (l) { return l.trim(); }).map(indentOf));
    var d = -1, dm = null;
    for (var i = a - 1; i >= 0; i--) {
      var m = /^(\s*)def\s+(\w+)\s*\(([^)]*)\)/.exec(lines[i]);
      if (m && m[1].length < ind) { d = i; dm = m; break; }
      if (lines[i].trim() && indentOf(lines[i]) < ind && !m) { if (indentOf(lines[i]) === 0) break; }
    }
    if (d < 0) return { ok: false, why: "select whole lines inside a function or a method" };
    var defInd = dm[1], params = dm[3].split(",").map(function (p) { return p.split(/[:=]/)[0].replace(/\*/g, "").trim(); }).filter(Boolean);
    var isMethod = params[0] === "self";
    var step = (function () { for (var k = d + 1; k < lines.length; k++) if (lines[k].trim()) return Math.max(1, indentOf(lines[k]) - defInd.length); return 4; })();
    var end = z + 1;
    while (end < lines.length && (!lines[end].trim() || indentOf(lines[end]) > defInd.length)) end++;
    while (end > z + 1 && !lines[end - 1].trim()) end--;
    var before = lines.slice(d + 1, a), after = lines.slice(z + 1, end);
    var known = params.filter(function (p) { return p !== "self" && p !== "cls"; }).concat(assigned(before));
    var args = names(sel.join("\n")).filter(function (x) { return known.indexOf(x) >= 0; });
    var usedAfter = names(after.join("\n"));
    var rets = assigned(sel).filter(function (x) { return usedAfter.indexOf(x) >= 0; });
    var pad = function (k) { return new Array(k + 1).join(" "); };
    var body = sel.map(function (l) { return l.trim() ? pad(defInd.length + step) + l.slice(ind) : ""; });
    if (rets.length) body.push(pad(defInd.length + step) + "return " + rets.join(", "));
    /* TYPED CODE STAYS TYPED (Michel, 2026-12-14: "the code should pass
       mypy"): where the enclosing def is hinted, the new one carries its
       parameters' hints, and -> None when it gives nothing back */
    var typed = /\)\s*->/.test(lines[d]), ptype = {};
    dm[3].split(",").forEach(function (p) { var t = /^\s*\**(\w+)\s*:\s*([^=]+?)\s*(?:=.*)?$/.exec(p); if (t) ptype[t[1]] = t[2]; });
    var sig = args.map(function (x) { return typed && ptype[x] ? x + ": " + ptype[x] : x; });
    var header = defInd + "def " + name + "(" + (isMethod ? ["self"] : []).concat(sig).join(", ") + ")" + (typed && !rets.length ? " -> None" : "") + ":";
    var call = pad(ind) + (rets.length ? rets.join(", ") + " = " : "") + (isMethod ? "self." : "") + name + "(" + args.join(", ") + ")";
    var out = lines.slice(0, a).concat([call], after, ["", header], body, lines.slice(end));
    return { ok: true, src: out.join("\n"), call: call.trim(), header: header.trim() };
  }
  return { rename: rename, renameWide: renameWide, extract: extract, wordAt: wordAt, bare: bare };
})();
</script>
<script>
(function () {
  if (window._lcPyrunReady) return;
  window._lcPyrunReady = true;

  var _lcSiteRepo = {{ site.github.repository_nwo | default: "" | jsonify }};

  /* shared loaders from code_chrome.md (parsed earlier — topbar include) */
  var loadPrism  = window.lcLoadPrism;
  var loadJsYaml = window.lcLoadJsYaml;

  /* ONE MicroPython per page. The wasm build is a singleton: a second
     loadMicroPython silently kills the first (every later call throws
     "NULL object"). Features, editors, cells, buttons, diagrams and the
     x-ray all share THIS interpreter; stdout/stderr route through a
     swappable hook — runPython is synchronous, so a consumer sets the
     hook, runs, and clears it, atomically. */
  function lcMpy() {
    if (window._lcMpyP) return window._lcMpyP;
    window._lcMpyP = import("https://cdn.jsdelivr.net/npm/@micropython/micropython-webassembly-pyscript@{{ site.micropython.version }}/micropython.mjs")
      .then(function (mjs) {
        /* THE TRACING BUILD, ONLY WHERE A PROOF ASKS FOR IT (Michel,
           2026-11-27: "overload … the set trace from Python, depending on
           the availability on microPython"). The package ships a second
           wasm with sys.settrace (10% larger, every call observed): a page
           holding a feature whose tools= names a tracing plug-in (🎄 impact)
           loads that one; every other
           page keeps the plain build and pays nothing. */
        var reg = window.lcFeatureTools || {};
        var wantTrace = Array.prototype.some.call(document.querySelectorAll("[tools], [data-lc-tools]"), function (el) {
          return (el.getAttribute("tools") || el.getAttribute("data-lc-tools") || "").split(",")
            .some(function (t) { t = t.trim(); return reg[t] && reg[t].trace; });
        });
        window._lcMpyTraceBuild = wantTrace;
        var traceUrl = "https://cdn.jsdelivr.net/npm/@micropython/micropython-webassembly-pyscript@{{ site.micropython.version }}/micropython-settrace.wasm";
        var withBuild = function (o) { if (wantTrace) o.url = traceUrl; return o; };
        return mjs.loadMicroPython(withBuild({
          /* THE BUILD HANDS US LINES, NOT BYTES: with a function hook,
             MicroPython calls stdout once per line WITHOUT its newline — so
             two prints arrived as "ab", and `expected="0\n1\n2"`, which this
             component's own docs teach, could never match (found while
             building input(), 2026-09-02). Put the newline back, unless a
             build ever hands one over. */
          /* a doctest example's own prints are its result, not the
             program's: pycheck.md's stand-in holds them in _lcMpyCap */
          stdout: function (t) {
            var line = /\n$/.test(t) ? t : t + "\n";
            if (typeof window._lcMpyCap === "string") window._lcMpyCap += line;
            else if (window._lcMpyOut) window._lcMpyOut(line);
          },
          stderr: function (t) {
            var line = /\n$/.test(t) ? t : t + "\n";
            if (typeof window._lcMpyCap === "string") window._lcMpyCap += line;
            else if (window._lcMpyOut) window._lcMpyOut(line);
            else if (window.console) console.warn("[lc mpy stderr]", t);
          }
        }));
      });
    return window._lcMpyP;
  }
  window.lcMpy = lcMpy;

  /* FRAMES — a terminal animation, played back (Michel, 2026-10-19: the pet
     race "for _ in range(10): time.sleep(.5); os.system('clear');
     race.run()" should show the pets getting closer). runPython is
     synchronous: nothing paints while it runs, so a real sleep would only
     freeze the page. While a program runs, time.sleep(s) and
     os.system('clear') leave MARKS in its output instead; the console then
     plays the output back, frame by frame, with the same pauses. The marks
     are installed for the run only and taken away after it. */
  window.LC_FRAMES_ON = [
    "import time as _lc_t, os as _lc_o",
    "if not hasattr(_lc_t, '_lc_real_sleep'):",
    "    _lc_t._lc_real_sleep = _lc_t.sleep",
    "def _lc_fsleep(s=0):",
    "    print('\\x1b[lc:sleep %s]' % s)",
    "def _lc_fsystem(cmd=''):",
    "    if str(cmd).strip() in ('clear', 'cls'):",
    "        print('\\x1b[2J')",
    "    return 0",
    "_lc_t.sleep = _lc_fsleep",
    "_lc_o.system = _lc_fsystem"
  ].join("\n");
  window.LC_FRAMES_OFF = "_lc_t.sleep = _lc_t._lc_real_sleep";
  var FRAME_MARK = /\x1b\[lc:sleep ([\d.]+)\]\n?|\x1b\[2J\n?/g;
  window.lcFrames = {
    has: function (t) { return /\x1b\[(lc:sleep [\d.]+\]|2J)/.test(t || ""); },
    /* what a terminal shows once the program is over: the last screen */
    final: function (t, initial) {
      var parts = String(t || "").split(/\x1b\[2J\n?/);
      var last = parts.length > 1 ? parts[parts.length - 1] : (initial || "") + parts[0];
      return last.replace(/\x1b\[lc:sleep [\d.]+\]\n?/g, "");
    },
    /* play the frames into render(screen); a newer play on the same
       element cancels the older one. Pauses are capped (2 s each, 400
       frames) so a slip like sleep(60) never hangs a lesson. */
    play: function (el, t, render, initial, done) {
      var frames = [], screen = initial || "", m, at = 0;
      FRAME_MARK.lastIndex = 0;
      while ((m = FRAME_MARK.exec(t)) !== null) {
        screen += t.slice(at, m.index);
        at = FRAME_MARK.lastIndex;
        if (m[1] !== undefined) frames.push({ show: screen, wait: Math.min(parseFloat(m[1]) || 0, 2) });
        else screen = "";
      }
      screen += t.slice(at);
      frames.push({ show: screen, wait: 0 });
      if (frames.length > 400) frames = frames.slice(frames.length - 400);
      var token = {};
      el._lcPlay = token;
      el.setAttribute("data-lc-playing", "1");
      (function step(i) {
        if (el._lcPlay !== token) return;
        render(frames[i].show);
        if (i + 1 >= frames.length) {
          el.removeAttribute("data-lc-playing");
          if (done) done();
          return;
        }
        setTimeout(function () { step(i + 1); }, frames[i].wait * 1000);
      })(0);
    }
  };

  var BOOTSTRAP_TPL = [
    "from js import document",
    "class _Showable:",
    "    def __init__(self, view_id):",
    "        self._view = document.getElementById(view_id)",
    "    def _esc(self, s):",
    "        return str(s).replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')",
    "    def _card(self, title, rows_html):",
    "        c = document.createElement('div')",
    "        c.className = 'lc-rt-card'",
    "        c.innerHTML = '<h3>' + self._esc(title) + '</h3>' + rows_html",
    "        self._view.appendChild(c)",
    "    def _rows_from_pairs(self, pairs):",
    "        out = ''",
    "        for k, v in pairs:",
    "            out += '<div class=\"lc-rt-row\"><b>' + self._esc(k) + '</b><span class=\"lc-rt-val\">' + self._esc(v) + '</span></div>'",
    "        return out",
    "    def __call__(self, obj, title=None):",
    "        if isinstance(obj, dict):",
    "            t = title or obj.get('name') or obj.get('title') or 'dict'",
    "            self._card(t, self._rows_from_pairs(obj.items()))",
    "        elif isinstance(obj, (list, tuple)):",
    "            for i, item in enumerate(obj):",
    "                self(item, title=title and (title + '[' + str(i) + ']'))",
    "        else:",
    "            try:",
    "                d = obj.__dict__",
    "                if d:",
    "                    t = title or getattr(obj, 'name', None) or type(obj).__name__",
    "                    self._card(t, self._rows_from_pairs(d.items()))",
    "                    return",
    "            except (AttributeError, TypeError):",
    "                pass",
    "            self._card(title or type(obj).__name__, '<div class=\"lc-rt-val\">' + self._esc(obj) + '</div>')",
    "    def clear(self):",
    "        self._view.innerHTML = ''",
    "    def grid(self, rows, title=None, height=300):",
    "        import json as _json",
    "        from js import lcRenderDatagridFromJson",
    "        normalized = []",
    "        for r in rows:",
    "            if isinstance(r, dict):",
    "                normalized.append(r)",
    "            else:",
    "                try:",
    "                    normalized.append(r.__dict__)",
    "                except (AttributeError, TypeError):",
    "                    normalized.append({'value': str(r)})",
    "        lcRenderDatagridFromJson(self._view, _json.dumps(normalized), title or '', int(height))",
    "    def form(self, obj, title=None):",
    "        import json as _json",
    "        from js import lcRenderFormFromJson",
    "        if isinstance(obj, dict):",
    "            d = obj",
    "        else:",
    "            try:",
    "                d = obj.__dict__",
    "            except (AttributeError, TypeError):",
    "                d = {'value': str(obj)}",
    "        lcRenderFormFromJson(self._view, _json.dumps(d), title or '')",
    "show = _Showable('lc-pyrun-__ID__-view')",
    "class _Player:",
    "    def __init__(self, run_id):",
    "        self._id = run_id",
    "        self.tempo = 160",
    "        self.wave = 'square'",
    "    def _one(self, note, beats):",
    "        from js import lcPlayNote",
    "        lcPlayNote(self._id, str(note), float(beats) * 60.0 / float(self.tempo), self.wave)",
    "    def __call__(self, what, duration=1):",
    "        if isinstance(what, str):",
    "            self._one(what, duration)",
    "        elif isinstance(what, dict):",
    "            self._one(what['note'], what.get('duration', duration))",
    "        elif isinstance(what, tuple) and len(what) == 2 and isinstance(what[0], str):",
    "            self._one(what[0], what[1])",
    "        elif isinstance(what, (list, tuple)):",
    "            for x in what:",
    "                self(x, duration)",
    "        else:",
    "            self._one(getattr(what, 'note'), getattr(what, 'duration', duration))",
    "    def stop(self):",
    "        from js import lcPlayStop",
    "        lcPlayStop(self._id)",
    "play = _Player('__ID__')",
    "_lc_player = play",
    /* 📄 A FENCE IS A FILE (Michel, 2026-10-28: "make/fake an open file from
       the micropython script who will in fact embed a csv file"): open(name)
       reads a {: .file name="…" } block of this page, or a dataset's
       "<id>.csv" / "<id>.json", as a file — with, readline, iteration, read.
       Reading only: a page is not a disk. A missing name raises what Python
       raises. The runner keeps regular Python; the data keeps its own block. */
    "import io as _lc_io",
    "try:",
    "    FileNotFoundError",
    "except NameError:",
    "    class FileNotFoundError(OSError):",
    "        pass",
    "def open(name, mode='r', *args, **kwargs):",
    "    from js import lcFileText",
    "    if 'w' in mode or 'a' in mode or '+' in mode or 'x' in mode:",
    "        raise OSError('a page is read only: ' + str(name))",
    "    text = lcFileText(str(name))",
    "    if text is None:",
    "        raise FileNotFoundError('No such file on this page: ' + str(name))",
    "    return _lc_io.StringIO(str(text))",
    "import sys as _lc_sys",
    "def _lc_imports(src, top=True):",
    "    if top:",
    "        for k in list(_lc_sys.modules):",   /* one interpreter serves every runner: a run rebuilds the modules it imports, with its own player */
    "            if getattr(_lc_sys.modules[k], '__lc_runner__', False):",
    "                del _lc_sys.modules[k]",
    "    for line in str(src).split('\\n'):",
    "        w = line.strip().split()",
    "        if len(w) > 1 and w[0] in ('import', 'from'):",
    /* A RUNNER THAT CANNOT LOAD HERE IS SKIPPED, NOT FATAL (Michel, 2026-11-16,
       Python Module 12: tools.py shown read only beside city.py, whose main
       guard says `import tools`; tools.py needs inspect/importlib, which the
       page's Python lacks, and the scan's failure broke `from city import`).
       The scan is eager — it reads every import line, guarded or not — so a
       module it cannot build is left out; an import that really runs still
       raises its own error. */
    "            try:",
    "                _lc_module(w[1].split('.')[0].rstrip(','))",
    "            except Exception:",
    "                pass",
    "def _lc_module(name):",
    "    if name in _lc_sys.modules:",
    "        return _lc_sys.modules[name]",
    "    from js import lcRunSource",
    "    src = lcRunSource(name)",
    "    if src is None:",
    "        return None",
    "    d = {'__name__': name, '__lc_runner__': True, 'play': play, '_lc_player': play, 'show': show, 'Object': Object, 'open': open}",
    "    _lc_imports(src, False)",
    "    exec(str(src), d)",
    "    _lc_sys.modules[name] = type(name, (), d)",
    "    return _lc_sys.modules[name]",
    "class Object:",
    "    def __init__(self, **kw):",
    "        for k, v in kw.items():",
    "            setattr(self, k, v)",
    "    def __repr__(self):",
    "        attrs = ', '.join(k + '=' + repr(v) for k, v in self.__dict__.items())",
    "        return 'Object(' + attrs + ')'",
    /* input() WITHOUT A CONSOLE. MicroPython runs on the page's own thread,
       so a real input() would wait for a stdin the browser does not have and
       freeze the tab (measured, 2026-09-01). Instead the call is ANSWERED
       FROM A QUEUE and, when the queue runs dry, it stops the pass and says
       which question is unanswered; the driver asks the reader and runs the
       script again from the top with one more answer in hand. The queue is
       keyed by CALL ORDER, so a loop needs nothing special — five questions
       in a while are just calls 1..5 (Michel asked exactly this, 2026-09-02).
       Each answer remembers its prompt: if a re-run asks something else at
       that position, the program changed its mind and the driver drops the
       answers from there on. */
    "import js",
    "import json as _lc_json",
    "class _LcNeedInput(Exception):",
    "    pass",
    "_lc_answers = []",
    "_lc_ask_i = 0",
    "def _lc_load_answers():",
    "    global _lc_answers, _lc_ask_i",
    "    _lc_ask_i = 0",
    "    try:",
    "        _lc_answers = _lc_json.loads(str(js.window._lcInputAnswers or '[]'))",
    "    except Exception:",
    "        _lc_answers = []",
    "def input(prompt=''):",
    "    global _lc_ask_i",
    "    p = str(prompt)",
    "    i = _lc_ask_i",
    "    _lc_ask_i = i + 1",
    "    if i < len(_lc_answers) and _lc_answers[i][0] == p:",
    "        v = _lc_answers[i][1]",
    "        print(p + v)",   /* the transcript a terminal would show */
    "        return v",
    "    js.window._lcInputWant = _lc_json.dumps([i, p])",
    "    raise _LcNeedInput(p)",
    "_BOUND_ID = 'lc-pyrun-__ID__-bound'",
    "def _render_bound(name):",
    "    g = globals()",
    "    if name not in g:",
    "        return",
    "    obj = g[name]",
    "    container = document.getElementById(_BOUND_ID)",
    "    if container is None:",
    "        return",
    "    container.innerHTML = ''",
    "    c = document.createElement('div')",
    "    c.className = 'lc-rt-card'",
    "    d = getattr(obj, '__dict__', None) or {}",
    "    rows = ''",
    "    for k, v in d.items():",
    "        rows += '<div class=\"lc-rt-row\"><b>' + str(k) + '</b><span class=\"lc-rt-val\">' + str(v) + '</span></div>'",
    "    c.innerHTML = '<h3>' + name + '</h3>' + rows",
    "    container.appendChild(c)",
    "try:",
    "    import json as _json",
    "    from js import jsyaml as _jsyaml, JSON as _JSON",
    "    class _Yaml:",
    "        def load(self, s):",
    "            return _json.loads(_JSON.stringify(_jsyaml.load(s)))",
    "    yaml = _Yaml()",
    "    yaml.safe_load = yaml.load",
    "except Exception:",
    "    pass"
  ].join("\n");


  /* MICROPYTHON HAS NO f'{x = }' (Michel, 2026-10-07: his starters print
     f'{secret = }'). CPython 3.8 reads {expr = } as the text "expr = "
     followed by repr(expr) — or format(expr, spec) when a :spec follows.
     The runner rewrites it that way before the code reaches MicroPython,
     inside f-strings only, same line count, so a traceback still points
     where the learner looks. Comparisons ({a == b}), keyword arguments
     ({f(a=1)}) and doubled-brace escapes are left alone. */
  function desugarFstrings(src) {
    var out = "", i = 0, n = src.length;
    while (i < n) {
      var ch = src[i];
      if (ch === "#") { var e = src.indexOf("\n", i); if (e < 0) e = n; out += src.slice(i, e); i = e; continue; }
      var m = /^([rRbBuUfF]{0,2})('''|"""|'|")/.exec(src.slice(i, i + 5));
      if (m && (i === 0 || !/[A-Za-z0-9_.]/.test(src[i - 1]))) {
        var prefix = m[1], q = m[2], isF = /[fF]/.test(prefix);
        var j = i + prefix.length + q.length, body = "";
        while (j < n) {
          if (src[j] === "\\") { body += src.slice(j, j + 2); j += 2; continue; }
          if (src.startsWith(q, j)) break;
          if (q.length === 1 && src[j] === "\n") break;
          body += src[j]; j++;
        }
        var closed = src.startsWith(q, j);
        out += prefix + q + (isF ? desugarFBody(body) : body) + (closed ? q : "");
        i = j + (closed ? q.length : 0);
        continue;
      }
      out += ch; i++;
    }
    return out;
  }
  function desugarFBody(body) {
    return body.replace(/\{\{/g, "\u0001").replace(/\}\}/g, "\u0002")
      .replace(/\{([^{}]*)\}/g, function (all, inner) {
        var m = /^(\s*)(.*?[^=!<>])(\s*=\s*)(![rsa])?(:[^{}]*)?$/.exec(inner);
        if (!m) return all;
        var expr = m[2], conv = m[4] || (m[5] ? "" : "!r"), spec = m[5] || "";
        return m[1] + expr + m[3] + "{" + expr + conv + spec + "}";
      })
      .replace(/\u0001/g, "{" + "{").replace(/\u0002/g, "}" + "}");   /* no literal doubled braces: Liquid eats them */
  }

  /* text into an element WITHOUT replacing its node — Chromium closes the
     open typing (undo) group whenever a node is removed from the page */
  function setText(el, s) {
    var c = el.firstChild;
    if (c && c.nodeType === 3 && !c.nextSibling) { if (c.data !== s) c.data = s; }
    else el.textContent = s;
  }

  /* EVERY WRITE INTO THE EDITOR KEEPS UNDO (Michel, 2026-10-07: "undo does
     NOT work"). Assigning .value wipes the browser's undo stack; typing
     through insertText does not — so Tab, the tutor's piece, anything that
     edits the program goes through here: ⌘Z takes it back, like typing.
     Falls back to setRangeText where insertText is refused (old Firefox). */
  function editRange(ta, start, end, text) {
    var want = ta.value.slice(0, start) + text + ta.value.slice(end), ok = false;
    try {
      ta.focus();
      ta.setSelectionRange(start, end);
      ok = document.execCommand("insertText", false, text) && ta.value === want;
    } catch (e) { ok = false; }
    if (!ok) {
      ta.setRangeText(text, start, end, "end");
      try { ta.dispatchEvent(new Event("input", { bubbles: true })); } catch (e) {}
    }
    return ta.value === want;
  }

  function attach(rootId, opts) {
    opts = opts || {};
    var ID = opts.id || rootId.replace(/^lc-pyrun-/, "");
    var BOUND = opts.bound || "";
    var INIT = opts.init || "";
    var root = document.getElementById(rootId);
    if (!root || root.dataset.lcAttached) return;
    root.dataset.lcAttached = "1";
    var codeEl = root.querySelector(".lc-pyrun-code");
    var gutterInner = root.querySelector(".lc-pyrun-gutter-inner");
    var runBtn = root.querySelector(".lc-pyrun-run");
    var clearBtn = root.querySelector(".lc-pyrun-clear");
    var testBtn = root.querySelector(".lc-pyrun-test");
    var status = root.querySelector(".lc-pyrun-status");
    var out = root.querySelector(".lc-pyrun-out");
    var view = root.querySelector(".lc-pyrun-view");
    var testsEl = root.querySelector(".lc-pyrun-tests");
    if (!codeEl || !runBtn) return;
    var buf = "";
    var mp = null;
    var loading = null;
    var BOOTSTRAP = BOOTSTRAP_TPL.replace(/__ID__/g, ID);

    function repaintBound() {
      if (!BOUND || !mp) return;
      try { mp.runPython("_render_bound(" + JSON.stringify(BOUND) + ")"); } catch (e) { }
    }

    var srcOverride = null;   /* 🧩 📞 Call runs the definitions and one call, not the program */
    function runSrc() { return srcOverride != null ? srcOverride : codeEl.value; }

    function setOut(text, isErr, check) {
      out.classList.remove("lc-empty");
      out.textContent = "";
      if (isErr) {
        var span = document.createElement("span");
        span.className = "lc-err";
        span.textContent = text;
        out.appendChild(span);
      } else {
        out.textContent = text;
      }
      linkLines(out, false);
      /* a 🩺 / 🛁 report is not a run: the 🧪 tally stays, the console shows it */
      if (check) { if (utBox && !utBox.hidden) utShow("console"); }
      else utView(text);
    }

    /* 🧪 a unittest report, read from the console: one row per test, the
       failure's last line and the line of the test that raised it; the
       tally lands on the block (data-lc-unittest), as the doctests' does */
    var utBox = root.querySelector(".lc-pyrun-ut"), utBody = utBox && utBox.querySelector(".lc-pyrun-ut-body");
    function utTab(which) { return utBox && utBox.querySelector('.lc-pyrun-ut-tab[data-ut="' + which + '"]'); }
    function utSync() {   /* the tab strip shows once a second view exists beside the console */
      if (!utBox) return;
      var more = ["tests", "diagram"].some(function (w) { var t = utTab(w); return t && !t.hidden; });
      utBox.hidden = !more;
      if (!more) root.classList.remove("lc-pyrun-ut-tests", "lc-pyrun-ut-console", "lc-pyrun-ut-diagram");
    }
    function utShow(which) {
      root.classList.toggle("lc-pyrun-ut-tests", which === "tests");
      root.classList.toggle("lc-pyrun-ut-console", which === "console");
      root.classList.toggle("lc-pyrun-ut-diagram", which === "diagram");
      if (which === "diagram" && typeof umlDraw === "function") umlDraw(true);
      [].forEach.call(utBox.querySelectorAll(".lc-pyrun-ut-tab"), function (t) {
        t.setAttribute("aria-selected", t.getAttribute("data-ut") === which ? "true" : "false"); });
    }
    if (utBox) [].forEach.call(utBox.querySelectorAll(".lc-pyrun-ut-tab"), function (t) {
      t.addEventListener("click", function () { utShow(t.getAttribute("data-ut")); }); });
    function escapeHtml(x) { return String(x).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
    function utParse(text) {
      var ran = /^Ran (\d+) tests?\b/m.exec(text || "");
      if (!ran) return null;
      var tests = [], byName = {};
      String(text).split("\n").forEach(function (l) {
        var m = /^(\w+) \(([\w.]+)\) \.\.\. (ok|FAIL|ERROR|skipped.*)$/.exec(l.trim());
        if (m) { var t = { name: m[1], verdict: m[3].indexOf("skipped") === 0 ? "skip" : m[3].toLowerCase(), why: "", line: 0 }; tests.push(t); byName[t.name] = t; }
      });
      String(text).split(/^=+$/m).slice(1).forEach(function (block) {
        var head = /^\s*(FAIL|ERROR): (\w+)/.exec(block);
        if (!head || !byName[head[2]]) return;
        var body = block.split(/^-+$/m), tb = (body[1] || body[0] || "").split("\n").map(function (l) { return l.replace(/\s+$/, ""); }).filter(Boolean);
        var t = byName[head[2]], at = null, re = /File "<stdin>", line (\d+)/g, m;
        while ((m = re.exec(block))) at = m[1];
        t.why = tb.length ? tb[tb.length - 1].trim() : "";
        t.line = at ? +at : 0;
      });
      return { ran: +ran[1], tests: tests };
    }
    function utView(text) {
      if (!utBox) return;
      var r = utParse(text);
      if (!r || !r.tests.length) {
        utTab("tests").hidden = true;
        if (root.classList.contains("lc-pyrun-ut-tests")) utShow("console");
        utSync();
        if (r === null) root.removeAttribute("data-lc-unittest");
        return;
      }
      var passed = r.tests.filter(function (t) { return t.verdict === "ok" || t.verdict === "skip"; }).length, total = r.tests.length, green = passed === total;
      var human = function (n) { return n.replace(/^test_?/, "").replace(/_/g, " "); };
      var html = '<div class="' + (green ? "lc-pyrun-ut-green" : "lc-pyrun-ut-red") + '">' +
        '<div class="lc-pyrun-ut-bar" role="progressbar" aria-valuemin="0" aria-valuemax="' + total + '" aria-valuenow="' + passed + '"><div class="lc-pyrun-ut-fill" style="width:' + (100 * passed / total) + '%"></div></div>' +
        '<div class="lc-pyrun-ut-sum">' + (green ? "✅ " + total + " of " + total + " passed" : "❌ " + (total - passed) + " of " + total + " failing — " + passed + " passed") + '</div></div>';
      r.tests.forEach(function (t) {
        var icon = t.verdict === "ok" ? "✅" : t.verdict === "skip" ? "⏭" : t.verdict === "error" ? "💥" : "❌";
        var why = t.verdict === "ok" || t.verdict === "skip" ? "" :
          (t.verdict === "error" ? "error: " : "") + (t.why || t.verdict) + (t.line ? " (line " + t.line + ")" : "");
        html += '<div class="lc-pyrun-ut-row' + (why ? " lc-ut-bad" : "") + '" data-verdict="' + t.verdict + '">' + icon +
          ' <span class="lc-pyrun-ut-name" title="' + escapeHtml(t.name) + '">' + escapeHtml(human(t.name)) + '</span>' +
          (why ? '<span class="lc-pyrun-ut-why">' + escapeHtml(why) + '</span>' : '') + '</div>';
      });
      utBody.innerHTML = html;
      linkLines(utBody, true);
      root.setAttribute("data-lc-unittest", passed + "/" + total);
      utTab("tests").hidden = false;
      utSync();
      if (!root.classList.contains("lc-pyrun-ut-console") && !root.classList.contains("lc-pyrun-ut-diagram")) utShow("tests");
    }

    /* THE PANE POINTS AT THE CODE (Michel, 2026-11-02: "the doctest response
       in the pane should be clickable to move cursor on the right line/col;
       clean (codestyle) should also … lead to the right line/col"): every
       place the output names a line of THIS program — pycodestyle's and
       mypy's path:line:col:, a traceback's or doctest's File "…", line N,
       a 🧪 row's "line N" — becomes a link that puts the cursor there. */
    var LINE_RE = /File "([^"]+)", line (\d+)|([\w.\/<>-]+\.py|<stdin>):(\d+):(?:(\d+):)?/g;
    function ownFile(f) {
      f = String(f || "");
      return f === "<stdin>" || f === ID + ".py" || /\/[^\/]*$/.test(f) && f.split("/").pop() === ID + ".py";
    }
    function gotoLink(text, line, col) {
      var a = document.createElement("a");
      a.className = "lc-pyrun-goto";
      a.href = "#";
      a.setAttribute("data-line", line);
      a.setAttribute("data-col", col || 0);
      a.title = "Go to line " + line + (col ? ", column " + col : "") + " in the editor";
      a.textContent = text;
      return a;
    }
    function linkLines(box, rows) {
      if (!box || !document.createTreeWalker) return;
      var walker = document.createTreeWalker(box, NodeFilter.SHOW_TEXT, null), nodes = [], n;
      while ((n = walker.nextNode())) if (!(n.parentNode && n.parentNode.closest && n.parentNode.closest(".lc-pyrun-goto"))) nodes.push(n);
      nodes.forEach(function (node) {
        var t = node.nodeValue, re = rows ? /\bline (\d+)\b/g : new RegExp(LINE_RE.source, "g"), m, last = 0, frag = null;
        while ((m = re.exec(t))) {
          var line, col = 0;
          if (rows) line = m[1];
          else if (m[1] !== undefined) { if (!ownFile(m[1])) continue; line = m[2]; }
          else { if (!ownFile(m[3])) continue; line = m[4]; col = m[5] || 0; }
          frag = frag || document.createDocumentFragment();
          frag.appendChild(document.createTextNode(t.slice(last, m.index)));
          frag.appendChild(gotoLink(m[0], line, col));
          last = m.index + m[0].length;
        }
        if (!frag) return;
        frag.appendChild(document.createTextNode(t.slice(last)));
        node.parentNode.replaceChild(frag, node);
      });
    }
    function gotoLine(line, col) {
      var lines = codeEl.value.split("\n"), ln = Math.max(1, Math.min(lines.length, line | 0));
      var off = 0;
      for (var i = 0; i < ln - 1; i++) off += lines[i].length + 1;
      var text = lines[ln - 1] || "", c = col > 0 ? Math.min(col - 1, text.length) : /^\s*/.exec(text)[0].length;
      try { codeEl.focus({ preventScroll: true }); } catch (e) { codeEl.focus(); }
      codeEl.setSelectionRange(off + c, off + Math.min(c + 1, text.length));   /* the character pointed at, selected: visible on every screen */
      var cs = getComputedStyle(codeEl), lh = parseFloat(cs.lineHeight) || parseFloat(cs.fontSize) * 1.5;
      var y = (parseFloat(cs.paddingTop) || 0) + (ln - 1) * lh;
      if (codeEl.scrollHeight > codeEl.clientHeight + 2) codeEl.scrollTop = Math.max(0, y - codeEl.clientHeight / 3);
      var top = codeEl.getBoundingClientRect().top + (window.pageYOffset || 0) + y - codeEl.scrollTop - window.innerHeight / 3;
      try { window.scrollTo({ top: Math.max(0, top), behavior: "smooth" }); } catch (e) { window.scrollTo(0, Math.max(0, top)); }
      root.setAttribute("data-lc-cursor", ln + ":" + (c + 1));
    }
    root.addEventListener("click", function (ev) {
      var a = ev.target && ev.target.closest ? ev.target.closest(".lc-pyrun-goto") : null;
      if (!a || !root.contains(a)) return;
      ev.preventDefault();
      gotoLine(parseInt(a.getAttribute("data-line"), 10), parseInt(a.getAttribute("data-col"), 10) || 0);
    });

    function clearTests() {
      if (testsEl) testsEl.innerHTML = "";
    }

    /* One number per line, however many rows the line wraps into: a mirror
       with the editor's font, padding and width lays each line out as a
       block, its height says how many rows it took, and the gutter pads the
       number with that many blank rows. */
    var mirror = null;
    function rowsPerLine(lines) {
      var wrapEl = codeEl.parentNode;
      if (!wrapEl || !wrapEl.classList || !wrapEl.classList.contains("lc-pyrun-codewrap")) return null;
      if (!mirror) { mirror = document.createElement("div"); mirror.className = "lc-pyrun-mirror"; mirror.setAttribute("aria-hidden", "true"); wrapEl.appendChild(mirror); }
      var cs = getComputedStyle(codeEl);
      ["fontFamily", "fontSize", "fontWeight", "lineHeight", "letterSpacing", "tabSize",
       "whiteSpace", "wordWrap", "overflowWrap",
       "paddingTop", "paddingRight", "paddingBottom", "paddingLeft"].forEach(function (k) { mirror.style[k] = cs[k]; });
      mirror.style.width = codeEl.clientWidth + "px";    /* minus a scrollbar, as the text is laid out */
      var lh = parseFloat(cs.lineHeight);
      if (!(lh > 0)) lh = parseFloat(cs.fontSize) * 1.5;
      var kids = mirror.children;
      while (kids.length > lines.length) mirror.removeChild(mirror.lastChild);
      while (kids.length < lines.length) { var d = document.createElement("div"); d.appendChild(document.createTextNode("")); mirror.appendChild(d); }
      lines.forEach(function (ln, i) { setText(kids[i], ln || " "); });
      var out = [];
      for (var i = 0; i < kids.length; i++) out.push(Math.max(1, Math.round(kids[i].offsetHeight / lh)));
      return out;
    }
    /* THE EDITOR FITS ITS PROGRAM (Michel, 2026-10-07, Safari: "the cursor
       stays trapped in the first 7 lines"): without rows= the box grows
       with the lines and never scrolls inside — the page scrolls, as it
       does for any text. rows= pins the height, scrolling as before. */
    var FIT = !opts.rows, MIN_ROWS = parseInt(codeEl.getAttribute("rows"), 10) || 6;
    function fitRows() {
      if (!FIT) return;
      var n = Math.max(MIN_ROWS, codeEl.value.split("\n").length + 1);
      if (codeEl.rows !== n) codeEl.rows = n;
    }
    function updateGutter() {
      if (!gutterInner) return;
      fitRows();
      var lines = codeEl.value.split("\n");
      var rows = codeEl.clientWidth ? rowsPerLine(lines) : null;
      var s = "";
      for (var i = 0; i < lines.length; i++) {
        s += (i ? "\n" : "") + (i + 1);
        var extra = rows ? rows[i] - 1 : 0;
        for (var k = 0; k < extra; k++) s += "\n";
      }
      setText(gutterInner, s);   /* no node swap: typing stays one undo step */
    }
    function syncGutter() {
      if (!gutterInner) return;
      gutterInner.style.transform = "translateY(" + (-codeEl.scrollTop) + "px)";
    }
    if (gutterInner) {
      updateGutter();
      codeEl.addEventListener("input", updateGutter);
      codeEl.addEventListener("scroll", syncGutter);
      /* a narrower editor wraps more: the rows are measured again */
      if (window.ResizeObserver) new ResizeObserver(function () { updateGutter(); }).observe(codeEl);
      else window.addEventListener("resize", updateGutter);
    }

    var hlPre = root.querySelector(".lc-pyrun-hl");
    var hlCode = hlPre ? hlPre.querySelector("code") : null;
    /* THE OVERLAY IS PATCHED, NOT REBUILT, WHILE TYPING (2026-10-07): a
       rebuilt overlay removes nodes, and Chromium then closes the typing
       group — ⌘Z took one character at a time. A keystroke changes one
       text node in place (colours catch up on a pause); only a change
       that crosses tokens rebuilds, as the recolour does. */
    var hlText = null, hlTimer = null;
    function hlPatch(next) {
      if (hlText == null || !hlCode.firstChild) return false;
      var prev = hlText, a = 0, pb = prev.length, nb = next.length;
      while (a < pb && a < nb && prev[a] === next[a]) a++;
      while (pb > a && nb > a && prev[pb - 1] === next[nb - 1]) { pb--; nb--; }
      var walker = document.createTreeWalker(hlCode, NodeFilter.SHOW_TEXT), node, pos = 0, last = null;
      while ((node = walker.nextNode())) {
        var len = node.data.length;
        if (a >= pos && pb <= pos + len && (a < pos + len || pb > a)) {
          node.data = node.data.slice(0, a - pos) + next.slice(a, nb) + node.data.slice(pb - pos);
          return true;
        }
        if (a < pos + len) return false;   /* the change crosses tokens */
        pos += len; last = node;
      }
      if (last && a === pos && pb === pos) {   /* typed at the very end */
        last.data += next.slice(a, nb);
        return true;
      }
      return false;
    }
    function recolour() {
      hlTimer = null;
      if (!hlCode || hlText == null) return;
      if (window.Prism && window.Prism.languages && window.Prism.languages.python) {
        var py = window.Prism.languages.python;
        if (!py.call) {               /* Prism names a function where it is defined only: calls and CapWords get the same colour */
          py.call = /\b[A-Za-z_]\w*(?=\s*\()/;
          py["type-name"] = /\b[A-Z][A-Za-z0-9_]*\b/;
        }
        hlCode.textContent = hlText;
        try { window.Prism.highlightElement(hlCode); } catch (e) {}
      }
    }
    function syncHighlight() {
      if (!hlCode) return;
      var text = codeEl.value, shown = text + (text.slice(-1) === "\n" ? " " : "");
      if (!hlPatch(shown)) setText(hlCode, shown);
      hlText = shown;
      clearTimeout(hlTimer);
      hlTimer = setTimeout(recolour, 250);
      syncHlScroll();
    }
    function syncHlScroll() {
      if (!hlCode) return;
      hlCode.style.transform = "translate(" + (-codeEl.scrollLeft) + "px, " + (-codeEl.scrollTop) + "px)";
    }
    if (hlCode) {
      syncHighlight();
      loadPrism().then(syncHighlight);
      codeEl.addEventListener("input", syncHighlight);
      codeEl.addEventListener("scroll", syncHlScroll);
    }

    /* ↕ THE GRIP: drag sets the editor's height for this visit; double-click resets */
    var grip = root.querySelector(".lc-pyrun-grip");
    if (grip) {
      grip.addEventListener("pointerdown", function (ev) {
        ev.preventDefault();
        var y0 = ev.clientY, h0 = codeEl.getBoundingClientRect().height;
        grip.setPointerCapture(ev.pointerId);
        root.setAttribute("data-lc-resizing", "1");
        function move(e) { FIT = false; codeEl.style.height = Math.max(60, Math.round(h0 + e.clientY - y0)) + "px"; }
        function up() {
          root.removeAttribute("data-lc-resizing");
          grip.removeEventListener("pointermove", move); grip.removeEventListener("pointerup", up); grip.removeEventListener("pointercancel", up);
          updateGutter();
        }
        grip.addEventListener("pointermove", move); grip.addEventListener("pointerup", up); grip.addEventListener("pointercancel", up);
      });
      grip.addEventListener("dblclick", function () { codeEl.style.height = ""; FIT = !opts.rows; fitRows(); updateGutter(); });
    }

    /* 💬 SUBTITLES: the program read, part by part */
    var subsEl = root.querySelector(".lc-pyrun-subs"), subsBtn = root.querySelector(".lc-pyrun-subs-btn"), subLine = root.querySelector(".lc-pyrun-subline");
    /* ▾ IN THE GUTTER (Michel, 2026-10-27: "the folding sign could be in the
       gutter"): with the captions on, the gutter numbers only the lines
       still shown and carries a ▾/▸ beside each line that opens a block */
    var gutterEl = root.querySelector(".lc-pyrun-gutter"), folds = null;
    function paintGutterFolds() {
      if (!gutterEl || !gutterInner) return;
      if (!folds) { folds = document.createElement("div"); folds.className = "lc-pyrun-folds"; gutterEl.appendChild(folds); }
      if (subsEl.hidden) { folds.innerHTML = ""; folds.hidden = true; updateGutter(); return; }
      folds.hidden = false;
      var shown = Array.prototype.filter.call(subsEl.querySelectorAll(".lc-sub-line"), function (l) { return !l.classList.contains("lc-sub-hidden"); });
      var nums = [], marks = [];
      var cs = getComputedStyle(codeEl), lh = parseFloat(cs.lineHeight) || parseFloat(cs.fontSize) * 1.5, top0 = parseFloat(cs.paddingTop) || 0;
      shown.forEach(function (l, row) {
        var n = parseInt(l.getAttribute("data-l"), 10) + 1;
        nums.push(n);
        if (l.getAttribute("data-opens") === "1") {
          var folded = l.getAttribute("data-folded") === "1";
          marks.push('<button type="button" class="lc-pyrun-gfold" data-l="' + (n - 1) + '" aria-expanded="' + (folded ? "false" : "true") + '" title="' + (folded ? "Unfold" : "Fold") + ' this block" style="top:' + (top0 + row * lh) + 'px">' + (folded ? "▸" : "▾") + "</button>");
        }
      });
      setText(gutterInner, nums.join("\n"));
      folds.innerHTML = marks.join("");
    }
    if (gutterEl) gutterEl.addEventListener("click", function (e) {
      var b = e.target && e.target.closest ? e.target.closest(".lc-pyrun-gfold") : null;
      if (!b || !window.lcSubtitles || subsEl.hidden) return;
      var line = subsEl.querySelector('.lc-sub-line[data-l="' + b.getAttribute("data-l") + '"]');
      window.lcSubtitles.fold(line);
      paintGutterFolds();
    });
    function paintSubs() {
      if (!subsEl || !window.lcSubtitles || subsEl.hidden) return;
      subsEl.innerHTML = window.lcSubtitles.html(codeEl.value);
      paintGutterFolds();
    }
    function setSubtitles(on) {
      if (!subsEl) return;
      root.classList.toggle("lc-pyrun-subtitled", on);
      subsEl.hidden = !on;
      if (subsBtn) subsBtn.setAttribute("aria-checked", on ? "true" : "false");
      if (on) { paintSubs(); if (subLine) { subLine.hidden = false; subLine.textContent = "Hover or tap a part of the program: it says what it is."; } }
      else { if (subLine) { subLine.hidden = true; subLine.textContent = ""; } paintGutterFolds(); }
    }
    if (subsBtn) subsBtn.addEventListener("click", function () { setSubtitles(subsEl.hidden); });
    if (subsEl) {
      subsEl.addEventListener("click", function (e) {
        var t = e.target && e.target.closest ? e.target.closest(".lc-sub") : null;
        subsEl.querySelectorAll(".lc-sub-on").forEach(function (x) { x.classList.remove("lc-sub-on"); });
        if (!t || !subLine) return;
        t.classList.add("lc-sub-on");
        subLine.innerHTML = "<code>" + t.textContent.replace(/&/g, "&amp;").replace(/</g, "&lt;") + "</code> — " + (t.getAttribute("data-sub") || "").replace(/&/g, "&amp;").replace(/</g, "&lt;");
      });
      codeEl.addEventListener("input", paintSubs);
      if (opts.subtitles === "on" || opts.subtitles === "true") setSubtitles(true);
    }

    /* ✨ THE SAME SYMBOL, LIT: select a word (a double-click does), and every
       other occurrence of it lights up under the colours */
    var marksCode = root.querySelector(".lc-pyrun-marks code"), marksTimer = null;
    function paintMarks() {
      marksTimer = null;
      if (!marksCode) return;
      var v = codeEl.value, a = codeEl.selectionStart, b = codeEl.selectionEnd, word = v.slice(a, b);
      if (!word || !/^[A-Za-z_][A-Za-z_0-9]*$/.test(word) || document.activeElement !== codeEl) { marksCode.innerHTML = ""; root.removeAttribute("data-lc-lit"); return; }
      var re = new RegExp("\\b" + word.replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + "\\b", "g"), out = "", last = 0, m, n = 0;
      while ((m = re.exec(v))) {
        if (m.index === a) continue;                      /* the selected one is already lit by the selection */
        out += escHtml(v.slice(last, m.index)) + "<mark>" + escHtml(m[0]) + "</mark>";
        last = m.index + m[0].length; n++;
      }
      marksCode.innerHTML = out + escHtml(v.slice(last)) + (v.slice(-1) === "\n" ? " " : "");
      marksCode.style.transform = hlCode ? hlCode.style.transform : "";
      root.setAttribute("data-lc-lit", n ? word + ":" + n : "");
    }
    function marksSoon() { clearTimeout(marksTimer); marksTimer = setTimeout(paintMarks, 80); }
    if (marksCode) {
      ["select", "mouseup", "keyup", "blur"].forEach(function (ev) { codeEl.addEventListener(ev, marksSoon); });
      codeEl.addEventListener("scroll", function () { if (hlCode) marksCode.style.transform = hlCode.style.transform; });
      codeEl.addEventListener("input", function () { if (marksCode.innerHTML) marksSoon(); });
    }

    /* 💡 COMPLETION: Ctrl+Space, or two letters of a word, lists what fits
       — keywords, the helpers, the program's own names, and after a dot the
       attributes the program itself uses on that name. Nothing invented. */
    var KEYWORDS = ["def", "class", "return", "for", "in", "while", "if", "elif", "else", "import", "from", "as", "True", "False", "None", "and", "or", "not", "is", "lambda", "with", "pass", "break", "continue", "try", "except", "finally", "raise", "yield", "global", "assert"];
    var BUILTINS = ["print", "len", "range", "str", "int", "float", "list", "dict", "tuple", "bool", "input", "type", "isinstance", "sorted", "max", "min", "sum", "abs", "round", "enumerate", "zip", "reversed", "any", "all", "open", "help", "repr", "format"];
    var HELPERS = { play: "play(note, beats) — a note, or a list of notes", show: "show(obj) — draw it as a card", Object: "Object(**kw) — a simple attribute holder", open: "open(name) — a .file block of this page, read like a file", yaml: "yaml.load(text)" };
    var DOTS = { play: ["tempo", "wave", "stop()"], show: ["clear()", "grid(rows)", "form(obj)"], yaml: ["load(text)"] };
    var comp = { el: null, items: [], i: 0, at: 0 };
    function compClose() { if (comp.el) { comp.el.remove(); comp.el = null; } comp.items = []; root.removeAttribute("data-lc-comp"); }
    function wordAt(v, pos) {
      var a = pos; while (a > 0 && /[A-Za-z_0-9]/.test(v.charAt(a - 1))) a--;
      return { at: a, prefix: v.slice(a, pos), dot: v.charAt(a - 1) === "." };
    }
    function ownerBefore(v, at) {
      var e = at - 1, b = e; while (b > 0 && /[A-Za-z_0-9]/.test(v.charAt(b - 1))) b--;
      return v.slice(b, e);
    }
    var SIGS = { play: ["note", "beats"], show: ["obj", "title"], open: ["name"] };
    /* the call the caret sits in: its name, from the unmatched ( before the caret */
    function callOf(v, at) {
      var depth = 0;
      for (var i = at - 1; i >= 0; i--) {
        var ch = v.charAt(i);
        if (ch === ")") depth++;
        else if (ch === "(") { if (depth) depth--; else { var m = /([A-Za-z_][A-Za-z_0-9]*)\s*$/.exec(v.slice(0, i)); return m ? m[1] : null; } }
        else if (ch === "\n" && !depth) return null;
      }
      return null;
    }
    /* the parameters of a function: from this program, from every runner on the page, or from the helpers */
    function paramsOf(fname) {
      var re = new RegExp("\\bdef\\s+" + fname + "\\s*\\(([^)]*)\\)"), m = re.exec(codeEl.value);
      if (!m) {
        var all = document.querySelectorAll(".lc-pyrun-code");
        for (var i = 0; i < all.length && !m; i++) m = re.exec(all[i].value || "");
      }
      if (m) return m[1].split(",").map(function (x) { return x.replace(/[:=].*$/, "").replace(/^\*+/, "").trim(); }).filter(function (x) { return x && x !== "self"; });
      return SIGS[fname] || [];
    }
    function candidates(v, w) {
      var seen = {}, out = [];
      function add(label, detail, icon) { if (seen[label]) return; seen[label] = 1; out.push({ label: label, detail: detail || "", icon: icon || "" }); }
      /* PARAMETERS COMPLETE TOO (Michel, 2026-10-27): inside play( … the call's
         parameters come first, as name= — positional or named, the reader sees them */
      var fn = w.dot ? null : callOf(v, w.at);
      if (fn) paramsOf(fn).forEach(function (pn) { add(pn + "=", "parameter of " + fn, "🏷"); });
      if (w.dot) {
        var owner = ownerBefore(v, w.at);
        (DOTS[owner] || []).forEach(function (x) { add(x, "", "·"); });
        var re = new RegExp("\\b" + owner + "\\.([A-Za-z_][A-Za-z_0-9]*)", "g"), m;
        while ((m = re.exec(v))) add(m[1], "used in the program", "·");
        var re2 = /self\.([A-Za-z_][A-Za-z_0-9]*)/g;
        while ((m = re2.exec(v))) add(m[1], "an attribute", "·");
      } else {
        Object.keys(HELPERS).forEach(function (h) { add(h, HELPERS[h], "🧰"); });
        var re3 = /\b(?:def|class)\s+([A-Za-z_][A-Za-z_0-9]*)/g, m3;
        while ((m3 = re3.exec(v))) add(m3[1], "defined here", "📌");
        var re4 = /^\s*([A-Za-z_][A-Za-z_0-9]*)\s*(?::[^=\n]+)?=(?!=)/gm;
        while ((m3 = re4.exec(v))) add(m3[1], "a variable", "📌");
        var re5 = /\bfor\s+([A-Za-z_][A-Za-z_0-9]*)/g;
        while ((m3 = re5.exec(v))) add(m3[1], "a loop variable", "📌");
        KEYWORDS.forEach(function (k) { add(k, "keyword", "🔑"); });
        BUILTINS.forEach(function (k) { add(k, "built-in", "⚙️"); });
        var re6 = /[A-Za-z_][A-Za-z_0-9]{2,}/g;
        while ((m3 = re6.exec(v))) add(m3[0], "in the program", "");
      }
      var pre = w.prefix.toLowerCase();
      return out.filter(function (it) { return it.label.toLowerCase().indexOf(pre) === 0 && it.label !== w.prefix; }).slice(0, 12);
    }
    function caretRect() {
      var wrapEl = codeEl.parentNode, cs = getComputedStyle(codeEl);
      var m = document.createElement("div");
      m.style.cssText = "position:absolute;visibility:hidden;white-space:pre;top:0;left:0;";
      ["fontFamily", "fontSize", "fontWeight", "lineHeight", "letterSpacing", "tabSize", "paddingTop", "paddingRight", "paddingBottom", "paddingLeft", "boxSizing"].forEach(function (k) { m.style[k] = cs[k]; });
      m.style.width = codeEl.clientWidth + "px";
      var before = codeEl.value.slice(0, codeEl.selectionStart);
      m.textContent = before;
      var sp = document.createElement("span"); sp.textContent = "\u200b"; m.appendChild(sp);
      wrapEl.appendChild(m);
      var r = sp.getBoundingClientRect(), h = wrapEl.getBoundingClientRect();
      wrapEl.removeChild(m);
      return { left: r.left - h.left - codeEl.scrollLeft, bottom: r.bottom - h.top - codeEl.scrollTop };
    }
    function compShow() {
      var wrapEl = codeEl.parentNode;
      if (!comp.el) { comp.el = document.createElement("div"); comp.el.className = "lc-pyrun-comp"; comp.el.setAttribute("role", "listbox"); wrapEl.appendChild(comp.el); }
      comp.el.innerHTML = comp.items.map(function (it, k) {
        return "<div class='o" + (k === comp.i ? " on" : "") + "' role='option' data-k='" + k + "'><span class='i'>" + escHtml(it.icon) + "</span><span class='l'>" + escHtml(it.label) + "</span><span class='d'>" + escHtml(it.detail) + "</span></div>";
      }).join("");
      var r = caretRect(), hw = wrapEl.getBoundingClientRect();
      comp.el.style.left = Math.max(0, Math.min(r.left, hw.width - 220)) + "px";
      comp.el.style.top = (r.bottom + 2) + "px";
      root.setAttribute("data-lc-comp", comp.items.map(function (x) { return x.label; }).join(","));
    }
    function complete(force) {
      var v = codeEl.value, w = wordAt(v, codeEl.selectionStart);
      var inCall = !w.dot && !!callOf(v, w.at);
      if (!force && !w.dot && w.prefix.length < 2 && !(inCall && w.prefix.length === 0 && v.charAt(w.at - 1) === "(")) { compClose(); return; }
      if (!force && w.dot && !w.prefix.length) { /* a dot just typed: offer at once */ }
      var items = candidates(v, w);
      if (!items.length) { compClose(); return; }
      comp.items = items; comp.i = 0; comp.at = w.at; compShow();
    }
    function compAccept() {
      var it = comp.items[comp.i]; if (!it) return;
      var v = codeEl.value, a = comp.at, b = codeEl.selectionStart, ins = it.label;
      var back = ins.slice(-2) === "()" ? 1 : 0;
      codeEl.focus();
      codeEl.setSelectionRange(a, b);
      if (!document.execCommand || !document.execCommand("insertText", false, ins)) {
        codeEl.value = v.slice(0, a) + ins + v.slice(b);
        codeEl.dispatchEvent(new Event("input", { bubbles: true }));
      }
      var c = a + ins.length - back; codeEl.setSelectionRange(c, c);
      compClose();
    }
    codeEl.addEventListener("keydown", function (e) {
      if ((e.ctrlKey || e.metaKey) && e.code === "Space") { e.preventDefault(); complete(true); return; }
      if (!comp.el) return;
      if (e.key === "Escape") { e.preventDefault(); compClose(); }
      else if (e.key === "ArrowDown") { e.preventDefault(); comp.i = (comp.i + 1) % comp.items.length; compShow(); }
      else if (e.key === "ArrowUp") { e.preventDefault(); comp.i = (comp.i + comp.items.length - 1) % comp.items.length; compShow(); }
      else if (e.key === "Enter" || e.key === "Tab") { e.preventDefault(); compAccept(); }
    }, true);
    codeEl.addEventListener("input", function (e) {
      var d = e && e.data;
      if (d && /^[A-Za-z_.(]$/.test(d)) complete(false); else compClose();
    });
    codeEl.addEventListener("blur", function () { setTimeout(function () { if (document.activeElement !== codeEl) compClose(); }, 150); });
    root.addEventListener("mousedown", function (e) {
      var o = e.target && e.target.closest ? e.target.closest(".lc-pyrun-comp .o") : null;
      if (!o) return;
      e.preventDefault(); comp.i = parseInt(o.getAttribute("data-k"), 10) || 0; compAccept();
    });
    root._lcComplete = function () { complete(true); return comp.items.map(function (x) { return x.label; }); };

    /* TAB INDENTS, SHIFT+TAB DEDENTS (Michel, 2026-10-07: "when a text is
       selected, a tab deletes it"). No selection: four spaces at the caret
       (Shift+Tab: up to four off the line's start). A selection: every line
       it touches moves, as one undoable edit, and stays selected. */
    codeEl.addEventListener("keydown", function(e){
      if (opts.apply && e.key === "Enter" && (e.metaKey || e.ctrlKey)) { e.preventDefault(); runBtn.click(); return; }
      if (e.key !== "Tab") return;
      e.preventDefault();
      var v = codeEl.value, a = codeEl.selectionStart, b = codeEl.selectionEnd;
      if (a === b && !e.shiftKey) { editRange(codeEl, a, a, "    "); updateGutter(); syncHighlight(); return; }
      var from = v.lastIndexOf("\n", a - 1) + 1;
      var to = v.indexOf("\n", b === a ? b : b - 1); if (to < 0) to = v.length;
      var lines = v.slice(from, to).split("\n"), moved = lines.map(function (l) {
        if (!e.shiftKey) return "    " + l;
        var m = /^ {1,4}/.exec(l); return m ? l.slice(m[0].length) : l;
      });
      var text = moved.join("\n");
      if (text === v.slice(from, to)) return;
      editRange(codeEl, from, to, text);
      /* the lines stay selected (or the caret stays on its line) */
      if (b > a) codeEl.setSelectionRange(from, from + text.length);
      else { var d = moved[0].length - lines[0].length; codeEl.setSelectionRange(Math.max(from, a + d), Math.max(from, a + d)); }
      updateGutter(); syncHighlight();
    });

    function loadMp() {
      if (mp) return Promise.resolve(mp);
      if (loading) return loading;
      runBtn.disabled = true;
      if (testBtn) testBtn.disabled = true;
      status.textContent = "loading runtime…";
      loading = Promise.all([lcMpy(), loadJsYaml()])
        .then(function(results){ return results[0]; })
        .then(function(instance){
          mp = instance;
          try { mp.runPython(BOOTSTRAP); } catch (e) { }
          if (INIT) {
            try { mp.runPython(INIT); } catch (e) { }
          }
          repaintBound();
          runBtn.disabled = false;
          if (testBtn) testBtn.disabled = false;
          status.textContent = "ready";
          return mp;
        })
        .catch(function(e){
          runBtn.disabled = false;
          if (testBtn) testBtn.disabled = false;
          status.textContent = "";
          loading = null;
          throw e;
        });
      return loading;
    }

    /* ── input(), by ask-and-replay ─────────────────────────────────────
       One pass runs to the first unanswered question and stops there; the
       reader answers in the console; the script runs AGAIN from the top with
       that answer in the queue. n questions cost n+1 passes, and the reader
       sees only the last one — the transcript, prompts and answers included,
       exactly as a terminal shows it.

       A loop needs nothing special: the queue is keyed by call order.
       What it cannot survive is a program that asks a DIFFERENT question at
       the same position on a re-run (a random or timed path) — the prompts
       are recorded with the answers, and a mismatch drops the tail. And a
       program that asks without end would replay for ever, so the ceiling
       below stops it with a sentence instead of a hang. */
    var MAX_ASKS = 25;
    var answers = [];              /* [[prompt, value], …] — this press only */

    function askInConsole(prompt) {
      return new Promise(function (resolve) {
        out.classList.remove("lc-empty");
        out.textContent = buf;                       /* what printed so far */
        var line = document.createElement("span");
        line.className = "lc-pyrun-ask";
        line.textContent = prompt;
        var box = document.createElement("input");
        box.type = "text";
        box.className = "lc-pyrun-ask-box";
        box.setAttribute("aria-label", prompt || "input");
        line.appendChild(box);
        out.appendChild(line);
        box.focus();
        box.addEventListener("keydown", function (e) {
          if (e.key === "Enter") { e.preventDefault(); resolve(box.value); }
          else if (e.key === "Escape") { e.preventDefault(); resolve(null); }
        });
      });
    }

    /* the whole press: passes, questions, and the verdict */
    function runAsking(m) {
      answers = [];
      var pass = 0;
      function once() {
        window._lcInputAnswers = JSON.stringify(answers);
        window._lcInputWant = "";
        var ok = runUserCode(m);
        var want = window._lcInputWant;
        if (!want) return Promise.resolve(ok);       /* finished, green or red */
        if (++pass > MAX_ASKS) {
          setOut(buf + "\n… this program asks more questions than a page can "
               + "hold (" + MAX_ASKS + "). A conversation that long belongs in a "
               + "terminal, or in a REPL block.", true);
          return Promise.resolve(false);
        }
        var asked;
        try { asked = JSON.parse(want); } catch (e) { return Promise.resolve(ok); }
        answers.length = asked[0];                   /* the tail is stale */
        return askInConsole(asked[1]).then(function (value) {
          if (value === null) {                      /* Escape — leave it be */
            setOut(buf + "\n(cancelled — nothing was asked twice)", false);
            return false;
          }
          answers.push([asked[1], value]);
          return once();
        });
      }
      return once();
    }

    var FORGET_TESTS = "import sys as _lc_sys\n" +
      "_lc_ut = _lc_sys.modules.get('unittest')\n" +
      "if _lc_ut:\n" +
      "    for _lc_k in [k for k, v in globals().items() if isinstance(v, type) and v is not _lc_ut.TestCase and issubclass(v, _lc_ut.TestCase)]:\n" +
      "        del globals()[_lc_k]\n";
    function runUserCode(m) {
      buf = "";
      view.innerHTML = "";
      /* shared interpreter: point `show` (and print) at THIS editor for
         the duration of the run — runPython is synchronous */
      window._lcMpyOut = function (t) { buf += t; };
      try { m.runPython(BOOTSTRAP); } catch (e) { }
      try { m.runPython("_lc_load_answers()"); } catch (e) { }
      try { m.runPython(window.LC_FRAMES_ON); } catch (e) { }
      /* A RUNNER IS A MODULE (Michel, 2026-10-27: "since .run components have
         pythonic ids (coin, notes, song) I would like to import coin, notes
         when needed instead of redeclaring stuff"): `import notes` or `from
         sounds import play` names another runner on the page; its program
         runs once into a namespace (__name__ = its id, so a main guard keeps
         its demo quiet) and sys.modules holds it. The bootstrap's _lc_module
         reads the source through lcRunSource; imports chain. */
      try { m.runPython("_lc_imports(" + JSON.stringify(runSrc()) + ")"); } catch (e) { if (window.console) console.warn("[lc import]", e.message || e); }
      /* ONE EDITOR'S TESTS ARE ITS OWN (found by Agility module 02, 2026-12-14):
         the interpreter is shared, so a test class from an earlier run — the
         class renamed since, or another editor's tests — stayed in the globals
         and unittest.main() ran it too ("2 of 2" for one test). Each run starts
         with no TestCase but the ones it defines. */
      try { m.runPython(FORGET_TESTS); } catch (e) { }
      try {
        /* the deck's files run as written: doctest, __doc__, help(),
           mypy.api — read from the program's text (pycheck.md) */
        m.runPython(desugarFstrings(window.lcPyBefore ? window.lcPyBefore(m, runSrc(), ID + ".py") : runSrc()));
        if (window.lcFrames.has(buf)) {
          /* an animation: play it, and keep the last screen as THE output */
          var raw = buf;
          buf = window.lcFrames.final(raw);
          window.lcFrames.play(out, raw, function (scr) { setOut(scr, false); });
        } else {
          out._lcPlay = null;
          setOut(buf || "(no print output)", false);
        }
        return true;
      } catch (e) {
        /* an unanswered input() is not an error the reader should read: the
           driver is about to ask the question and run this again */
        if (window._lcInputWant) return false;
        out._lcPlay = null;
        buf = window.lcFrames.final(buf);
        setOut(buf + (buf ? "\n" : "") + (e.message || String(e)), true);
        return false;
      } finally {
        try { m.runPython(window.LC_FRAMES_OFF); } catch (e) { }
        window._lcMpyOut = null;
      }
    }

    var EXPECTED = (opts.expected || "").replace(/\r\n/g, "\n");
    if (EXPECTED) root.dataset.lcQuizId = "run-" + ID;

    function checkExpected(ok) {
      if (!EXPECTED) return;
      var actual = (buf || "").replace(/\r\n/g, "\n").replace(/\n+$/, "");
      var want = EXPECTED.replace(/\n+$/, "");
      var match = ok && actual === want;
      status.textContent = match ? "✓ output matches" : "✗ expected: " + want;
      status.style.color = match ? "#2e7d32" : "#c62828";
      if (window.lcQuizScore && window.lcQuizScore.update) {
        window.lcQuizScore.update("run-" + ID, match);
      }
    }

    /* 🔈 THE SOUND CHECK (Michel, 2026-10-27: "Still no sound!" on Mac
       Safari and the iPhone, which this rig cannot run): after a run that
       queued notes, the bar says how many and whether the audio context runs
       — "🔈 2" or "🔇 suspended" — and a tap on it plays one note inside the
       tap itself, past nothing. The reader's report, not a console. */
    var soundBtn = root.querySelector(".lc-pyrun-sound");
    function soundCheck(before) {
      if (!soundBtn || !window.lcPlayState) return;
      var played = (parseInt(root.getAttribute("data-lc-played") || "0", 10) || 0) - before;
      if (played <= 0) return;
      var st = window.lcPlayState().state;
      soundBtn.hidden = false;
      soundBtn.setAttribute("data-lc-sound", st);
      soundBtn.textContent = st === "running" ? "🔈 " + played : "🔇 " + st;
    }
    if (soundBtn) soundBtn.addEventListener("click", function () {
      var st = window.lcPlayBeep ? window.lcPlayBeep(ID) : "none";
      soundBtn.setAttribute("data-lc-sound", st);
      soundBtn.textContent = (st === "running" ? "🔈" : "🔇") + " " + st;
    });
    runBtn.addEventListener("pointerdown", function () { if (window.lcPlayWarm) window.lcPlayWarm(); });
    function runNow() {
      if (window.lcPlayWarm) window.lcPlayWarm();      /* inside the gesture: Safari and iOS allow sound from here only */
      window._lcPlayMuted = null;
      var playedBefore = parseInt(root.getAttribute("data-lc-played") || "0", 10) || 0;
      return loadMp().then(function(m){
        clearTests();
        status.textContent = "running…";
        status.style.color = "";
        return runAsking(m).then(function (ok) {
          status.textContent = ok ? "done" : "error";
          status.style.color = "";
          soundCheck(playedBefore);
          repaintBound();
          checkExpected(ok);
          return ok;
        });
      }).catch(function(e){
        setOut("Failed to load MicroPython: " + (e.message || String(e)), true);
      });
    }
    runBtn.addEventListener("click", function () {
      srcOverride = null;
      if (opts.apply) { status.textContent = "applying…"; opts.apply(codeEl.value); return; }
      runNow();
    });
    root._lcSetOut = function (text, isErr) { setOut(text, isErr); status.textContent = isErr ? "error" : "applied"; };
    root._lcSetStatus = function (text) { status.textContent = text; };
    root._lcSetCode = function (text) { codeEl.value = text; codeEl.dispatchEvent(new Event("input")); };

    /* 🧩 THE UI TAB (outside_in.md writes the markdown, the page's own
       renderer draws it — the same pipeline as a pad's preview) */
    var oiTabs = root.querySelectorAll(".lc-pyrun-tab"), oiBody = root.querySelector(".lc-pyrun-ui-body"),
        oiSrc = root.querySelector(".lc-pyrun-ui-md pre"), oiMd = null, oiCode = null;
    function oiRender() {
      if (!oiBody || !window.lcOutsideIn) return;
      var mdText = window.lcOutsideIn.md(window.lcOutsideIn.read(codeEl.value), ID);
      oiCode = codeEl.value;
      if (mdText === oiMd) return;
      oiMd = mdText;
      if (oiSrc) oiSrc.textContent = mdText;
      var draw = function () {
        if (!window.marked) { oiBody.textContent = mdText; return; }
        var norm = window.lcNormIAL ? window.lcNormIAL(mdText) : mdText;
        var html = window.marked.parse(norm);
        oiBody.innerHTML = window.lcInlineIAL ? window.lcInlineIAL(html) : html;
        if (window.lcApplyIAL) window.lcApplyIAL(oiBody);
        if (window.lcScanElement) window.lcScanElement(oiBody);
        root.setAttribute("data-lc-ui", "drawn");
      };
      if (window.marked || !window.lcLoadMarked) draw(); else window.lcLoadMarked(draw);
    }
    function oiShow(which) {
      var ui = which === "ui";
      root.classList.toggle("lc-pyrun-oi-ui", ui);
      [].forEach.call(oiTabs, function (t) { t.setAttribute("aria-selected", t.getAttribute("data-oi") === which ? "true" : "false"); });
      if (ui) oiRender();
      else if (typeof updateGutter === "function") { try { updateGutter(); } catch (e) {} }
    }
    if (oiBody) {
      [].forEach.call(oiTabs, function (t) { t.addEventListener("click", function () { oiShow(t.getAttribute("data-oi")); }); });
      /* 📞 Call: the program's definitions, then the call, through this
         editor's own run — input() asks in its console, as ▶ Run does */
      oiBody.addEventListener("click", function (ev) {
        var a = ev.target && ev.target.closest ? ev.target.closest('a[href^="#oi-call-"]') : null;
        if (!a) return;
        ev.preventDefault(); ev.stopPropagation();
        var fname = a.getAttribute("href").slice("#oi-call-".length);
        var form = oiBody.querySelector('.lc-form[data-lc-id="' + window.lcOutsideIn.id(ID, "f_" + fname) + '"]');
        var values = {};
        try { values = JSON.parse((form && form.getAttribute("data-lc-value")) || "{}"); } catch (e) { }
        var c = window.lcOutsideIn.callSource(codeEl.value, fname, values);
        if (!c.ok) { setOut("📞 " + fname + ": " + c.why, true); return; }
        srcOverride = c.src;
        root.setAttribute("data-lc-called", fname);
        runNow().then(function () { srcOverride = null; }, function () { srcOverride = null; });
      }, true);
      /* a globals field edits the code: its literal is rewritten, in the
         learner's own quotes; a value of the wrong type leaves the code as is */
      document.addEventListener("lc-model-changed", function () {
        var form = oiBody.querySelector('.lc-form[data-lc-id="' + window.lcOutsideIn.id(ID, "globals") + '"]');
        if (!form) return;
        var vals = {};
        try { vals = JSON.parse(form.getAttribute("data-lc-value") || "{}"); } catch (e) { return; }
        var src = codeEl.value, changed = false;
        window.lcOutsideIn.read(src).globals.forEach(function (g) {
          if (!Object.prototype.hasOwnProperty.call(vals, g.name) || String(vals[g.name]) === String(g.value)) return;
          var r = window.lcOutsideIn.setGlobal(src, g.name, vals[g.name]);
          if (r.ok) { src = r.src; changed = true; }
        });
        if (!changed) return;
        codeEl.value = src;
        codeEl.dispatchEvent(new Event("input", { bubbles: true }));
        oiMd = window.lcOutsideIn.md(window.lcOutsideIn.read(src), ID);   /* the form already shows it: no redraw under the learner's hands */
        oiCode = src;
        if (oiSrc) oiSrc.textContent = oiMd;
      });
      oiShow("ui");
    }

    /* ♻️ the two refactorings: undoable edits, as if typed (Ctrl+Z takes
       them back); a rename crosses every runner of the page, as an IDE's
       crosses the project — `from person import Person` follows its class */
    function typeAll(ta, text) {
      if (ta.value === text) return;
      try { ta.focus({ preventScroll: true }); } catch (e) { ta.focus(); }
      ta.select();
      var done = false;
      try { done = document.execCommand && document.execCommand("insertText", false, text); } catch (e) { }
      if (!done || ta.value !== text) ta.value = text;
      ta.dispatchEvent(new Event("input", { bubbles: true }));
    }
    var umlBox = root.querySelector(".lc-pyrun-uml-svg"), umlT = null, umlLast = null;
    function umlDraw() {
      if (!umlBox || !window.lcPyUml) return;
      var d = window.lcPyUml.dot(codeEl.value);
      root.setAttribute("data-lc-uml", d.classes.join(","));
      if (!root.classList.contains("lc-pyrun-ut-diagram") || d.dot === umlLast) return;   /* drawn when its tab is open */
      umlLast = d.dot;
      if (!d.classes.length) { umlBox.textContent = "no class yet"; return; }
      window.lcPyUml.viz().then(function (v) {
        if (umlLast !== d.dot) return;
        umlBox.innerHTML = "";
        umlBox.appendChild(v.renderSVGElement(d.dot));
      }).catch(function (e) { umlBox.textContent = "🗺 " + (e.message || e); });
    }
    if (umlBox) {
      codeEl.addEventListener("input", function () { clearTimeout(umlT); umlT = setTimeout(umlDraw, 400); });
      umlDraw();
      var umlBtn = root.querySelector(".lc-pyrun-uml-btn");
      if (umlBtn) umlBtn.addEventListener("click", function () {
        if (root.classList.contains("lc-pyrun-ut-diagram")) { utShow(utTab("tests").hidden ? "console" : "tests"); return; }
        utTab("diagram").hidden = false; utSync(); utShow("diagram");
      });
    }
    /* 💾 A RUNNER IS A FILE OF THE LEARNER'S (Michel, 2026-12-15: "it should be
       saved in the repo" — a refactoring done in the editor must survive):
       save="x.py" reads the learner's copy from their bench, and 💾 keeps the
       editor there, the pad's way (lcBench: same place, same frame, same rules) */
    var saveBtn = root.querySelector(".lc-pyrun-save");
    if (saveBtn && window.lcBench) (function () {
      var path = opts.save, seed = codeEl.value, bOrigin = seed, bSha = null;
      var frame = window.lcBenchFrame ? window.lcBenchFrame(root, { path: path, id: ID, mine: false }) : null;
      function refresh() {
        var t = window.lcBench.target(root, path);
        if (t.readonly || t.frozen) { saveBtn.hidden = true; return; }
        var needJoin = !t.here && (!t.pat || !t.repo);
        var why = needJoin ? "" : codeEl.value === bOrigin && bSha ? "Nothing changed since your last save" : "";
        saveBtn.disabled = !!why;
        saveBtn.title = needJoin ? "Keep this file in your own space — the first time, connect your key (it asks you here)"
                      : why || "Keep this file in your own space (" + window.lcBench.resolve(path, root) + ")";
        if (codeEl.value !== bOrigin) root.setAttribute("data-lc-dirty", "1"); else root.removeAttribute("data-lc-dirty");
      }
      codeEl.addEventListener("input", refresh);
      refresh();
      window.lcBench.read(path, root).then(function (f) {
        if (!f) return;
        bOrigin = f.text; bSha = f.sha;
        codeEl.value = f.text;                     /* no focus taken: the page is still opening */
        codeEl.dispatchEvent(new Event("input", { bubbles: true }));
        root.setAttribute("data-lc-mine", "1");
        if (frame) frame.setMine(true);
        refresh();
      }).catch(function () {});
      function put(text) {
        codeEl.value = text;
        codeEl.dispatchEvent(new Event("input", { bubbles: true }));
      }
      function save() {
        saveBtn.disabled = true; saveBtn.textContent = "💾 Saving…";
        var done = function () { saveBtn.textContent = "💾 Save"; refresh(); };
        /* ✋ first the other hand: someone saved since this copy was opened? */
        window.lcBench.guard(path, root, bOrigin, codeEl.value, bSha).then(function (g) {
          if (!g) return done();
          if (g.load) {
            bOrigin = g.text; bSha = g.sha; put(g.text);
            root.setAttribute("data-lc-mine", "1");
            if (window.lcxToast) window.lcxToast("Their version is in the editor — nothing was saved", true);
            return done();
          }
          bSha = g.sha;
          if (g.merged) put(g.text);
          return write(codeEl.value).then(done);
        }).catch(function (e) {
          if (window.lcxToast) window.lcxToast("Save failed: " + (e.message || e), false);
          done();
        });
      }
      saveBtn.addEventListener("click", function () {
        var t = window.lcBench.target(root, path);
        if (!t.here && (!t.pat || !t.repo)) { window.lcBench.join(root).then(function (ok) { refresh(); if (ok) save(); }); return; }
        save();
      });
      function write(text) {
        return window.lcBench.write(path, text, "✍️ " + path, bSha, root).then(function (sha) {
          bOrigin = text; bSha = sha || bSha;
          root.setAttribute("data-lc-mine", "1");
          if (frame) frame.setMine(true);
          try { document.dispatchEvent(new CustomEvent("lc-saved", { detail: { id: ID } })); } catch (e) { }
          if (window.lcxToast) window.lcxToast("Saved to your space ✓", true);
        }).catch(function (e) {
          if (window.lcxToast) window.lcxToast("Save failed: " + (e.message || e), false);
        });
      }
    })();
    var renameBtn = root.querySelector(".lc-pyrun-rename"), extractBtn = root.querySelector(".lc-pyrun-extract");
    if (renameBtn) renameBtn.addEventListener("click", function () {
      var from = window.lcRefactor.wordAt(codeEl.value, codeEl.selectionStart, codeEl.selectionEnd);
      if (!/^[A-Za-z_]\w*$/.test(from)) { status.textContent = "✏️ select a name first"; return; }
      /* the rename's question asks in the page (the 💾 questions' box), not a
         browser prompt: the new name and two widenings, both off by default */
      function apply(to, opts) {
        if (!to || to === from) return;
        if (!/^[A-Za-z_]\w*$/.test(to)) { status.textContent = "✏️ " + to + " is not a Python name"; return; }
        var n = { name: 0, text: 0, related: 0 }, files = 0;
        function add(r) { n.name += r.count; n.text += r.text; n.related += r.related; return r.count + r.text + r.related; }
        [].forEach.call(document.querySelectorAll(".lc-pyrun-code"), function (ta) {
          if (ta.readOnly) return;
          var r = window.lcRefactor.renameWide(ta.value, from, to, opts);
          if (add(r)) { files++; typeAll(ta, r.src); }
        });
        /* the story pads of the page (Michel: "yes for the story pad too"):
           prose throughout, so only when strings and comments are asked */
        if (opts.text) [].forEach.call(document.querySelectorAll(".lc-mdpad"), function (w) {
          var ta = w.querySelector("textarea");
          if (!ta || ta.readOnly || !w._lcApply) return;
          var r = window.lcRefactor.renameWide(ta.value, from, to, opts, true);
          if (add(r)) { files++; w._lcApply(r.src); }
        });
        try { codeEl.focus({ preventScroll: true }); } catch (e) { }
        root.setAttribute("data-lc-refactored", "rename");
        var bits = [n.name + " name" + (n.name === 1 ? "" : "s")];
        if (n.text) bits.push(n.text + " in strings and comments");
        if (n.related) bits.push(n.related + " related");
        status.textContent = "✏️ " + from + " → " + to + ": " + bits.join(" · ") + (files > 1 ? " — " + files + " editors" : "");
      }
      if (!window.lcAskBox) { apply(window.prompt("✏️ Rename " + from + " to:", from), {}); return; }
      var ask = window.lcAskBox(root, '✏️ <b>Rename ' + from + '</b> to ' +
        '<input class="lc-rename-to" value="' + from + '" style="font-family:monospace;padding:0.15em 0.4em;width:14em">' +
        '<div style="margin-top:0.4em"><label><input type="checkbox" class="lc-rename-text"> also in strings and comments (and the story)</label></div>' +
        '<div><label><input type="checkbox" class="lc-rename-related"> also in related names (Test' + from + ', ' + from.toLowerCase() + '_…)</label></div>',
        [["rename", "✏️ Rename"], ["cancel", "✖ Cancel"]]);
      var hit = document.querySelector(".lc-bench-ask .lc-rename-to"), box = hit && hit.closest(".lc-bench-ask");   /* beside the runner, or beside its bench frame */
      var input = box && box.querySelector(".lc-rename-to");
      if (input) {
        try { input.focus(); input.select(); } catch (e) { }
        input.addEventListener("keydown", function (ev) {
          if (ev.key === "Enter") { ev.preventDefault(); box.querySelector("[data-choice=rename]").click(); }
          if (ev.key === "Escape") { ev.preventDefault(); box.querySelector("[data-choice=cancel]").click(); }
        });
      }
      ask.then(function (c) {
        if (c !== "rename" || !box) return;
        apply(input.value.trim(), { text: box.querySelector(".lc-rename-text").checked,
                                    related: box.querySelector(".lc-rename-related").checked });
      });
    });
    if (extractBtn) extractBtn.addEventListener("click", function () {
      var s0 = codeEl.selectionStart, e0 = codeEl.selectionEnd;
      if (e0 <= s0) { status.textContent = "✂️ select the lines to extract first"; return; }
      var name = window.prompt("✂️ Name of the new method:", "");
      if (!name) return;
      var r = window.lcRefactor.extract(codeEl.value, s0, e0, name.trim());
      if (!r.ok) { status.textContent = "✂️ " + r.why; return; }
      typeAll(codeEl, r.src);
      root.setAttribute("data-lc-refactored", "extract");
      status.textContent = "✂️ " + r.header + " — called as " + r.call;
    });

    if (testBtn) {
      testBtn.addEventListener("click", function(){
        loadMp().then(function(m){
          status.textContent = "running…";
          /* 🧪 defines the program's functions by running it — silently: a
             play() at the top level queues nothing under the test button
             (Michel, 2026-10-27: doctests "used exclusively by the green
             test button"; a test checks what a function returns) */
          window._lcPlayMuted = ID;
          setTimeout(function () { if (window._lcPlayMuted === ID) window._lcPlayMuted = null; }, 0);   /* the whole test pass is synchronous: the doctests' own play() calls stay silent too */
          /* 🧪 IMPORTS THE PROGRAM, AS python -m doctest DOES (Michel,
             2026-11-02: "the doctest calls clean. Normal?" — no): __name__
             is the runner's id for the pass, so what sits under
             if __name__ == "__main__": (pycodestyle, testmod, a demo) waits
             for ▶ Run */
          try { m.runPython("__name__ = " + JSON.stringify(ID)); } catch (e) { }
          var ok;
          try { ok = runUserCode(m); }
          finally { try { m.runPython("__name__ = '__main__'"); } catch (e) { } }
          if (!ok) {
            status.textContent = "error in code";
            return;
          }
          /* the doctests are doctest's own (pycheck.md): every docstring's
             >>> lines, in their own namespace, statements included */
          clearTests();
          var rows = [];
          try {
            window._lcMpyOut = function (t) { buf += t; };
            window._lcDtRows = "[]";
            try { m.runPython("import js as _lc_js\n_lc_js.window._lcDtRows = _lc_dt_rows()"); rows = JSON.parse(String(window._lcDtRows)); }
            finally { window._lcMpyOut = null; }
          } catch (e) {
            var bad = document.createElement("div");
            bad.className = "lc-pyrun-test-row lc-pyrun-test-fail";
            bad.textContent = "Test runner error: " + (e.message || String(e));
            testsEl.appendChild(bad);
            status.textContent = "test error";
            repaintBound();
            return;
          }
          if (!rows.length) {
            var empty = document.createElement("div");
            empty.className = "lc-pyrun-test-row lc-pyrun-test-empty";
            empty.textContent = "No doctests found. Add >>> lines inside a triple-quoted docstring.";
            testsEl.appendChild(empty);
            status.textContent = "no tests";
            root.setAttribute("data-lc-doctest", "0/0");
            repaintBound();
            return;
          }
          var summary = document.createElement("div");
          summary.className = "lc-pyrun-test-summary";
          testsEl.appendChild(summary);
          var passed = 0;
          rows.forEach(function (r) {
            var row = document.createElement("div");
            var expr = r.source.split("\n").join(" ⏎ ");
            row.className = "lc-pyrun-test-row " + (r.ok ? "lc-pyrun-test-pass" : "lc-pyrun-test-fail");
            if (r.ok) { passed++; row.textContent = "✅ line " + r.line + "  " + expr; }
            else if (r.err) row.textContent = "❌ line " + r.line + "  " + expr + "  →  raised " + r.err;
            else row.textContent = "❌ line " + r.line + "  " + expr + "  →  got " + (r.got || "(nothing)") + ", expected " + (r.want || "nothing");
            testsEl.appendChild(row);
          });
          summary.textContent = passed + " passed, " + (rows.length - passed) + " failed";
          linkLines(testsEl, true);
          /* THE TALLY IS ON THE BLOCK (Michel, 2026-10-27: "the doctests could
             verify stuff, and the proof can verify the doctests are green"):
             a page's proof reads self.page.<id>.doctests, never a selector */
          root.setAttribute("data-lc-doctest", passed + "/" + rows.length);
          status.textContent = "tests done";
          repaintBound();
        }).catch(function(e){
          setOut("Failed to load MicroPython: " + (e.message || String(e)), true);
        });
      });
    }

    /* 🩺 Dr. mypy (lite) — the hints read from the text, mypy's words
       (pycheck.md); nothing runs, so it answers before the runtime loads */
    /* a check speaks for the code it read: an edit makes it stale, and a
       proof asks for 🩺 / 🛁 again (.type_check / .style_check) */
    codeEl.addEventListener("input", function () { root.removeAttribute("data-lc-mypy"); root.removeAttribute("data-lc-pep8"); });
    var mypyBtn = root.querySelector(".lc-pyrun-mypy");
    if (mypyBtn && window.lcDrMypy) {
      mypyBtn.addEventListener("click", function () {
        clearTests();
        var r = window.lcDrMypy(codeEl.value, { file: ID + ".py", strict: opts.mypy !== "loose", pretty: true });
        setOut(r.status === 0 ? "✅ Dr. mypy (lite): no type errors" : "❌ Dr. mypy (lite):\n" + r.out.replace(/\n$/, ""), r.status !== 0, true);
        root.setAttribute("data-lc-mypy", r.status === 0 ? "clean" : String(r.problems.filter(function (p) { return p.severity === "error"; }).length));
        status.textContent = r.status === 0 ? "types clean" : "type errors";
      });
    }

    /* 🛁 PEP 8 (lite) — pycodestyle's codes read from the text (pycheck.md;
       Michel, 2026-11-02, Python Module 10); nothing runs, so it answers
       before the runtime loads */
    var pep8Btn = root.querySelector(".lc-pyrun-pep8");
    if (pep8Btn && window.lcPep8Report) {
      pep8Btn.addEventListener("click", function () {
        clearTests();
        var r = window.lcPep8Report(codeEl.value, { file: ID + ".py" });
        setOut(r.total === 0 ? "✅ PEP 8 (lite): all clean"
                             : "❌ PEP 8 (lite): " + r.total + " issue" + (r.total > 1 ? "s" : "") + "\n" + r.lines.join("\n"), r.total !== 0, true);
        root.setAttribute("data-lc-pep8", r.total === 0 ? "clean" : String(r.total));
        status.textContent = r.total === 0 ? "style clean" : "style issues";
      });
    }

    clearBtn.addEventListener("click", function(){
      out.textContent = "click ▶ Run to execute";
      out.classList.add("lc-empty");
      view.innerHTML = "";
      clearTests();
      status.textContent = mp ? "ready" : "";
    });

    if (BOUND) {
      loadMp().catch(function(){ });
    }
  }

  /* a runner's program, by its id — what `import <id>` reads (null when no runner wears it) */
  window.lcBuildRunner = buildRunner;     /* the editable model builds its editor here (steps_runtime.md) */
  window.lcAttachRunner = attach;
  window.lcRunSource = function (id) {
    var root = document.getElementById("lc-pyrun-" + id), ta = root && root.querySelector(".lc-pyrun-code");
    if (!ta) return null;
    return desugarFstrings(ta.value);   /* the program as written; docstrings are for the reader and 🧪, the import needs the code */
  };

  function escHtml(x) { return String(x).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;"); }

  function buildRunner(opts) {
    var id = opts.id;
    var bound = opts.bound || "";
    var folded = opts.folded;
    var rows = opts.rows || 6;
    var div = document.createElement("div");
    div.className = "lc-pyrun" + (opts.readonly && opts.readonly !== "false" ? " lc-pyrun-readonly" : "");
    div.id = "lc-pyrun-" + id;
    div.setAttribute("data-lc-id", id);        /* self.page.<id> in a proof (Michel, 2026-10-27) */
    var html = "";
    if (bound) html += '<div class="lc-pyrun-bound" id="lc-pyrun-' + id + '-bound"></div>';
    if (folded) {
      html += '<details class="lc-pyrun-fold"><summary>🐍 Edit &amp; run Python</summary>';
    } else {
      html += '<div class="lc-pyrun-title">🐍 <span>' + (opts.title ? escHtml(opts.title) : opts.readonly && opts.readonly !== "false" ? "Python module <code>" + id + "</code> — read it, run it, import it" : "Python runner") + '</span><span class="lc-pyrun-lang">' + (opts.apply ? "python · ▶ Apply, and the page follows" : opts.readonly && opts.readonly !== "false" ? "read only" : "python") + '</span></div>';
    }
    /* 🧩 OUTSIDE-IN (Michel, 2026-11-02: "an alternate tab to the py editor,
       even open by default, with the ui … activable with a knob (outside_in),
       default=False"): the program first as the page a beginner would use —
       forms written in our own markdown (outside_in.md) — and the code one
       tab away */
    var OI = opts.outside_in && opts.outside_in !== "false";
    if (OI) {
      div.className += " lc-pyrun-oi lc-pyrun-oi-ui";
      html += '<div class="lc-pyrun-tabs" role="tablist" aria-label="View"><button class="lc-pyrun-tab" role="tab" data-oi="ui" aria-selected="true">🧩 UI</button><button class="lc-pyrun-tab" role="tab" data-oi="code" aria-selected="false">🐍 Code</button></div>';
      html += '<div class="lc-pyrun-ui" role="tabpanel"><div class="lc-pyrun-ui-body"></div><details class="lc-pyrun-ui-md"><summary>📝 The markdown behind this UI</summary><pre></pre></details></div>';
    }
    html += '<div class="lc-pyrun-editor"><div class="lc-pyrun-gutter"><div class="lc-pyrun-gutter-inner"></div></div><div class="lc-pyrun-codewrap"><pre class="lc-pyrun-marks" aria-hidden="true"><code></code></pre><pre class="lc-pyrun-hl" aria-hidden="true" tabindex="-1"><code class="language-python"></code></pre><textarea class="lc-pyrun-code" rows="' + rows + '" spellcheck="false" aria-label="Python editor"' + (opts.readonly && opts.readonly !== "false" ? ' readonly' : '') + '></textarea><pre class="lc-pyrun-subs" hidden aria-label="Subtitles: what each part of the program is"></pre></div></div>';
    /* THE BAR SPEAKS SOFTLY (Michel, 2026-10-27: "make the buttons more
       subtle (icons + tooltips for labels) except for ▶ Run; make the
       subtitles button more an on/off switch so the current state is
       visible"): ▶ Run keeps its word; the rest are icons with a tooltip
       and an aria-label; 💬 is a switch that shows its state. */
    html += '<div class="lc-pyrun-grip" role="separator" aria-orientation="horizontal" title="Drag to make the editor taller or shorter — double-click to reset"></div>';
    /* ONE EDITOR (Michel, 2026-11-06: "it should not create new components
       without asking permission … kiss and frugal"): an editable model is
       this very pad in apply mode — ▶ Apply in ▶ Run's place, ↺ Starter
       beside it, and every comfort of the pad (colours, gutter, 💡, 💬). */
    html += '<div class="lc-pyrun-bar"><button class="lc-pyrun-run">' + (opts.apply ? "▶ Apply" : "▶ Run") + '</button>' +
      (opts.apply ? '<button class="lc-pyrun-reset lc-pyrun-icon" title="Back to the starter" aria-label="Starter">↺</button>' : '') +
      '<button class="lc-pyrun-test lc-pyrun-icon" title="Test — run the >>> examples in the docstrings" aria-label="Test">🧪</button>' +
      (opts.mypy && opts.mypy !== "false" ? '<button class="lc-pyrun-mypy lc-pyrun-icon" title="Dr. mypy (lite) — check the type hints" aria-label="Dr. mypy">🩺</button>' : '') +
      (opts.pep8 && opts.pep8 !== "false" ? '<button class="lc-pyrun-pep8 lc-pyrun-icon" title="PEP 8 (lite) — check the style, pycodestyle\'s way" aria-label="PEP 8">🛁</button>' : '') +
      (opts.diagram && opts.diagram !== "false" ? '<button class="lc-pyrun-uml-btn lc-pyrun-icon" title="Class diagram — drawn from the code, beside the console" aria-label="Class diagram">🗺</button>' : '') +
      (opts.refactor && opts.refactor !== "false" ? '<button class="lc-pyrun-rename lc-pyrun-icon" title="Rename — the selected name, everywhere on the page; strings, comments and related names if you tick them" aria-label="Rename">✏️</button><button class="lc-pyrun-extract lc-pyrun-icon" title="Extract method — the selected lines become a method, and are replaced by its call" aria-label="Extract method">✂️</button>' : '') +
      (opts.save ? '<button class="lc-pyrun-save" title="Keep this file in your own space">💾 Save</button>' : '') +
      '<button class="lc-pyrun-clear" title="Clear the output">Clear</button>' +
      '<button class="lc-pyrun-subs-btn lc-pyrun-switch" role="switch" aria-checked="false" title="Subtitles — what each part of the program is" aria-label="Subtitles"><span class="lc-pyrun-track"><span class="lc-pyrun-knob"></span></span>💬</button>' +
      '<button class="lc-pyrun-sound lc-pyrun-icon" hidden title="Sound check — the notes this run queued, and the audio state; tap to hear one note at once" aria-label="Sound check"></button>' +
      '<span class="lc-pyrun-status"></span></div>';
    html += '<div class="lc-pyrun-subline" hidden></div>';
    /* 🧪 THE TESTS VIEW (Michel, 2026-12-14: "a progression bar and something
       more visual for the tests? similar to a plugin in vscode or pycharm, as
       an alternative tab to the console"): it stays hidden until a run prints
       a unittest report, then offers itself beside the console. */
    html += '<div class="lc-pyrun-ut" hidden><div class="lc-pyrun-ut-tabs" role="tablist" aria-label="Output"><button class="lc-pyrun-ut-tab" role="tab" data-ut="tests" aria-selected="true" hidden>🧪 Tests</button><button class="lc-pyrun-ut-tab" role="tab" data-ut="diagram" aria-selected="false" hidden>🗺 Diagram</button><button class="lc-pyrun-ut-tab" role="tab" data-ut="console" aria-selected="false">🖥 Console</button></div><div class="lc-pyrun-ut-body" role="tabpanel"></div>' +
      /* 🗺 THE DIAGRAM IS A TAB TOO (Michel, 2026-12-14: "class diagram should
         be an alternate tab to the console, and activated when a button is
         pushed in that box"): 🗺 on the bar opens it; it redraws as you type */
      (opts.diagram && opts.diagram !== "false" ? '<div class="lc-pyrun-uml" role="tabpanel" aria-label="Class diagram of this code"><div class="lc-pyrun-uml-title">🗺 Class diagram — drawn from the code, as you type</div><div class="lc-pyrun-uml-svg"></div></div>' : '') + '</div>';
    html += '<pre class="lc-pyrun-out lc-empty">' + (opts.apply ? "" : "click ▶ Run to execute") + '</pre>';
    html += '<div class="lc-pyrun-view" id="lc-pyrun-' + id + '-view"></div>';
    html += '<div class="lc-pyrun-tests" id="lc-pyrun-' + id + '-tests"></div>';
    if (folded) html += '</details>';
    div.innerHTML = html;
    div.querySelector(".lc-pyrun-code").value = opts.code || "";
    return div;
  }

  var REPL_BOOTSTRAP = [
    "def _repl_eval(line):",
    "    try:",
    "        _code = compile(line, '<repl>', 'eval')",
    "        _val = eval(_code)",
    "        if _val is not None:",
    "            print(repr(_val))",
    "    except SyntaxError:",
    "        try:",
    "            exec(compile(line, '<repl>', 'exec'))",
    "        except BaseException as e:",
    "            print(repr(e))",
    "    except BaseException as e:",
    "        print(repr(e))"
  ].join("\n");

  function buildRepl(opts) {
    var id = opts.id;
    var div = document.createElement("div");
    div.className = "lc-pyrepl";
    div.id = "lc-pyrepl-" + id;
    div.innerHTML =
      '<div class="lc-pyrepl-title">🐍 <span>Python REPL</span><button class="lc-pyrepl-reset" title="reset runtime — clears state">↻</button><span class="lc-pyrepl-status"></span></div>' +
      '<pre class="lc-pyrepl-transcript"></pre>' +
      '<div class="lc-pyrepl-input-row"><span class="lc-pyrepl-marker">&gt;&gt;&gt;</span><input class="lc-pyrepl-input" type="text" spellcheck="false" autocapitalize="off" autocorrect="off" autocomplete="off" aria-label="Python console input" /></div>';
    return div;
  }

  function attachRepl(rootId, opts) {
    opts = opts || {};
    var root = document.getElementById(rootId);
    if (!root || root.dataset.lcAttached) return;
    root.dataset.lcAttached = "1";
    var transcript = root.querySelector(".lc-pyrepl-transcript");
    var input = root.querySelector(".lc-pyrepl-input");
    var status = root.querySelector(".lc-pyrepl-status");
    var resetBtn = root.querySelector(".lc-pyrepl-reset");
    var INIT = opts.init || "";
    var buf = "";
    var mp = null;
    var loading = null;
    var history = [];
    var historyIdx = -1;

    function append(text, cls) {
      if (cls) {
        var span = document.createElement("span");
        span.className = cls;
        span.textContent = text;
        transcript.appendChild(span);
      } else {
        transcript.appendChild(document.createTextNode(text));
      }
      transcript.scrollTop = transcript.scrollHeight;
    }

    function loadMp() {
      if (mp) return Promise.resolve(mp);
      if (loading) return loading;
      input.disabled = true;
      status.textContent = "loading runtime…";
      loading = lcMpy()
        .then(function(instance){
          mp = instance;
          try { mp.runPython(REPL_BOOTSTRAP); } catch (e) { }
          if (INIT) {
            try { mp.runPython(INIT); } catch (e) { }
          }
          input.disabled = false;
          input.focus();
          status.textContent = "";
          return mp;
        })
        .catch(function(e){
          input.disabled = false;
          status.textContent = "load failed";
          loading = null;
          throw e;
        });
      return loading;
    }

    function submit(line) {
      window._lcMpyOut = null;
      if (!line) {
        append(">>> \n", "lc-pyrepl-prompt-line");
        return;
      }
      history.push(line);
      historyIdx = history.length;
      loadMp().then(function(m){
        append(">>> " + line + "\n", "lc-pyrepl-prompt-line");
        buf = "";
        window._lcMpyOut = function (t) { buf += t; };
        try { m.runPython(REPL_BOOTSTRAP); } catch (e0) { }
        try {
          m.runPython("_repl_eval(" + JSON.stringify(desugarFstrings(line)) + ")");
          if (buf) {
            if (buf.charAt(buf.length - 1) !== "\n") buf += "\n";
            var isErr = /^(SyntaxError|NameError|TypeError|ValueError|ZeroDivisionError|IndexError|KeyError|AttributeError|ImportError|RuntimeError|Exception)/.test(buf);
            append(buf, isErr ? "lc-pyrepl-err" : null);
          }
        } catch (e) {
          var msg = e.message || String(e);
          append(msg + "\n", "lc-pyrepl-err");
          append("(runtime crashed — state lost, reloading on next command)\n", "lc-pyrepl-err");
          mp = null;
          window._lcMpyOut = null;
          loading = null;
        }
      }).catch(function(e){
        append("Failed to load MicroPython: " + (e.message || String(e)) + "\n", "lc-pyrepl-err");
      });
    }

    if (resetBtn) {
      resetBtn.addEventListener("click", function(){
        mp = null;
        loading = null;
        history = [];
        historyIdx = -1;
        transcript.innerHTML = "";
        append("(runtime reset — state cleared)\n", "lc-pyrepl-err");
        input.focus();
      });
    }

    input.addEventListener("keydown", function(e){
      if (e.key === "Enter") {
        e.preventDefault();
        var line = input.value;
        input.value = "";
        submit(line);
      } else if (e.key === "ArrowUp") {
        if (history.length === 0) return;
        e.preventDefault();
        historyIdx = Math.max(0, historyIdx - 1);
        input.value = history[historyIdx] || "";
      } else if (e.key === "ArrowDown") {
        if (history.length === 0) return;
        e.preventDefault();
        historyIdx = Math.min(history.length, historyIdx + 1);
        input.value = history[historyIdx] || "";
      }
    });

    // Focus input when the transcript area is clicked
    root.addEventListener("click", function(e){
      if (e.target !== input) input.focus();
    });
  }

  var REPL_ID = 0;
  function upgradeRepl(el) {
    if (el.dataset.lcUpgraded) return;
    el.dataset.lcUpgraded = "1";
    var codeNode = el.querySelector("code");
    var raw = codeNode ? codeNode.textContent.replace(/\n+$/, "") : "";
    var id = el.id || ("_repl" + (++REPL_ID));
    var opts = {
      id: id,
      init: el.getAttribute("init") || raw || ""
    };
    var widget = buildRepl(opts);
    el.parentNode.replaceChild(widget, el);
    attachRepl("lc-pyrepl-" + id, opts);
  }


  var RUN_ID = 0;
  function upgradeRun(el) {
    if (el.dataset.lcUpgraded) return;
    el.dataset.lcUpgraded = "1";
    var codeNode = el.querySelector("code");
    var raw = codeNode ? codeNode.textContent.replace(/\n+$/, "") : "";
    var silent = el.hasAttribute("silent") && el.getAttribute("silent") !== "false";
    if (silent) {
      el.parentNode.removeChild(el);
      runSilent(raw);
      return;
    }
    var code = raw;
    var initFromCode = "";
    var sepRe = /^#\s*-{3,}\s*$\n?/m;
    var sepMatch = raw.match(sepRe);
    if (sepMatch) {
      initFromCode = raw.substring(0, sepMatch.index).replace(/\n+$/, "");
      code = raw.substring(sepMatch.index + sepMatch[0].length);
    }
    var id = el.id || ("r" + (++RUN_ID));
    var opts = {
      id: id,
      code: code,
      bound: el.getAttribute("bound") || "",
      init: el.getAttribute("init") || initFromCode || "",
      rows: parseInt(el.getAttribute("rows"), 10) || 0,   /* 0: the editor fits its program */
      folded: el.hasAttribute("folded") && el.getAttribute("folded") !== "false",
      expected: el.getAttribute("expected") || "",
      mypy: el.getAttribute("mypy") || "",    /* "true": a 🩺 Dr. mypy (lite) button, strict as the deck runs it */
      pep8: el.getAttribute("pep8") || "",
      save: el.getAttribute("save") || "",          /* "test_hero.py": the learner's file, read from their bench and 💾 kept there */
      refactor: el.getAttribute("refactor") || "",
      diagram: el.getAttribute("diagram") || "",     /* "true": 🗺 the program's class diagram, live, under the editor */   /* "true": ✏️ Rename and ✂️ Extract method on the bar */    /* "true": a 🛁 PEP 8 (lite) button, pycodestyle's codes */
      outside_in: el.getAttribute("outside_in") || "",   /* "true": a 🧩 UI tab, open first, beside 🐍 Code */
      subtitles: el.getAttribute("subtitles") || "",  /* "on": the 💬 subtitles start shown */
      readonly: el.getAttribute("readonly") || ""      /* "true": a program to read and run, not to edit (the sounds module) */
    };
    var runner = buildRunner(opts);
    el.parentNode.replaceChild(runner, el);
    attach("lc-pyrun-" + id, opts);
  }

  /* The shared page runtime: one persistent MicroPython instance that silent
     setup code seeds and reactive {= cells } read. It's separate from the
     button/preamble instance (window._lcMpReady) — this one holds page data
     and model defs, so a `.run silent` block is the page's model, and its
     names stay live for the cells. Exported so cells.md evaluates in it. */
  function pageRuntime() {
    if (window._lcPageRuntime) return window._lcPageRuntime;
    var view = document.createElement("div");
    view.id = "lc-pyrun-page-view"; view.style.display = "none";
    var bound = document.createElement("div");
    bound.id = "lc-pyrun-page-bound"; bound.style.display = "none";
    document.body.appendChild(view);
    document.body.appendChild(bound);
    window._lcPageRuntime = Promise.all([lcMpy(), loadJsYaml()])
      .then(function(results){ return results[0]; })
      .then(function(mp){
        /* THE PAGE'S OBJECT STAYS THE ENGINE'S. The pad's own start-up writes a
           plain `class Object` (a bag of attributes, for a program run in a
           pad). Run here for the page's cells, it replaced the engine's Object
           for everything written afterwards: a model's classes re-applied
           from the pad then extended the plain one, could no longer be
           registered once one of them had a subclass, and their diagram kept
           the old class (Michel, 2026-11-22: "the apply button … doesn't look
           like it reflects changes in the diagram" — two trains, a page with
           cells). The engine's Object is put back after the start-up. */
        try { mp.runPython("_lc_kore_Object = globals().get('Object')\n" + BOOTSTRAP_TPL.replace(/__ID__/g, "page") +
                           "\nif getattr(_lc_kore_Object, '_all', None) is not None:\n    Object = _lc_kore_Object\n"); }
        catch (e) { if (window.console) console.warn("[lc page-rt bootstrap]", e.message || e); }
        return mp;
      });
    return window._lcPageRuntime;
  }
  window.lcPageRuntime = pageRuntime;

  function runSilent(code) {
    pageRuntime()
      .then(function(mp){
        try { mp.runPython(desugarFstrings(code)); } catch (e) { if (window.console) console.warn("[lc silent code]", e.message || e); }
        /* the page model just changed — cells and diagrams recompute */
        try { document.dispatchEvent(new CustomEvent("lc-model-changed", { detail: { source: "run-silent" } })); } catch (e) {}
      })
      .catch(function(e){ if (window.console) console.warn("[lc silent load]", e.message || e); });
  }

  /* the agent's ⬇ Add edits a pad through this (agent.md); the Liquid pad
     template that once queued attach calls here is gone (2026-11-06) */
  window.lcPyrun = { edit: editRange };


  function upgradeButton(el) {
    var a = el.querySelector("a");
    if (!a) return;

    // Optional Python click handler: a code block tagged {: .onclick }
    // immediately following the button paragraph.
    var handlerCode = "";
    var sib = el.nextElementSibling;
    while (sib && !sib.textContent.trim()) sib = sib.nextElementSibling;
    if (sib && sib.classList.contains("onclick") && sib.querySelector("code")) {
      handlerCode = sib.querySelector("code").textContent;
      sib.parentNode.removeChild(sib);
    }

    if (handlerCode) {
      // Interactive button: replace the link with a real <button> so the
      // Python step layer (self.page.<id>.click()) and real clicks both run it.
      var lcId = el.getAttribute("data-lc-id") || el.getAttribute("id") || "";
      var btn = document.createElement("button");
      btn.type = "button";
      btn.className = "lc-button";
      btn.textContent = (a.textContent || el.textContent || "").trim();
      if (lcId) btn.setAttribute("data-lc-id", lcId);
      btn.setAttribute("data-lc-py", handlerCode);
      btn.addEventListener("click", function () { runButtonHandler(btn); });
      el.parentNode.replaceChild(btn, el);
      return;
    }

    // Plain styled-link button (existing behaviour).
    /* the component page documents `kind=` — the code only read the older
       style-variant, so every kind="outline" silently rendered default
       (module 05's 🏠 button, 2026-08-18). Both spellings work; kind wins. */
    var style = el.getAttribute("kind") || el.getAttribute("style-variant") || "";
    stayHere(a);
    a.classList.add("button");
    if (style) a.classList.add("button-" + style);
    el.classList.remove("button");
  }

  /* A handler fence may be JUST the body — ideally one line, `button` in
     scope. The def line is the ENGINE's (Michel, 2026-08-11: beginners see
     only the if); it is added here for execution, and the lens shows it
     dimmed and locked. A full `def on_click…` still works unchanged. */
  window.lcWrapHandler = function (code) {
    if (/^\s*def\s+on_click\s*\(/m.test(code)) return code;
    return "def on_click(button):\n" + String(code).split("\n")
      .map(function (l) { return "    " + l; }).join("\n");
  };

  // Run a button's Python on_click(handler) via the shared MicroPython instance.
  function runButtonHandler(btn) {
    var pyCode = btn.getAttribute("data-lc-py") || "";
    if (!pyCode) return;
    var lcId = btn.getAttribute("data-lc-id") || "";
    var preamble = (document.getElementById("lc-steps-preamble") || {}).textContent || "";
    /* A BARE BODY IS THE PAGE'S OWN LINES, not a function's. Wrapped in a
       def, every name a beginner assigns died with the click — Michel wrote
       `message = …` in a button and `{= message }` beside it stayed empty
       (2026-09-01). A bare fence now runs at module scope with `button`
       bound, so what the lines set, the page can read. An explicit
       `def on_click(…)` keeps Python's own rules: its locals stay local. */
    var bare = !/^\s*def\s+on_click\s*\(/m.test(pyCode);
    var head = preamble + "\n"
      + "button = _wrap(js.window.document.querySelector(\"[data-lc-id='" + lcId + "']\"))\n";
    var fullCode = head + (bare ? pyCode + "\n" : pyCode + "\non_click(button)\n");
    if (!window._lcMpReady) window._lcMpReady = lcMpy();
    window._lcMpReady.then(function (mp) {
      var runFn = mp.runPython || mp.exec || mp.pyexec || mp.run;
      /* a handler that fails shows ⚠️ beside its button, and why (Michel, 2026-10-12) */
      try { if (runFn) runFn.call(mp, fullCode); if (window.lcWarn) window.lcWarn(btn, ""); }
      catch (e) {
        console.error("[lc-button]", e);
        if (window.lcWarn) window.lcWarn(btn, "This button's lines failed: " +
          (window.lcPyError ? window.lcPyError(e, head.split("\n").length - 1) : (e.message || e)));
      }
      /* a click changed the page's data, exactly as a form edit does — so the
         page's cells recompute on the same bus, and never a second later */
      try { document.dispatchEvent(new CustomEvent("lc-model-changed",
                                   { detail: { source: "button" } })); } catch (e) {}
    });
  }

  /* A BUTTON THAT GOES NOWHERE STAYS HERE (Michel, 2026-10-11: "the empty
     button, once clicked, leads elsewhere"): [📞 Call](#) has no job yet —
     its "#" would rewrite the runner's address (#src=…) and lose the page. */
  function stayHere(a) {
    var h = (a.getAttribute("href") || "").trim();
    if (h === "#" || h === "") a.addEventListener("click", function (e) { e.preventDefault(); });
  }

  /* ── boot ────────────────────────────────────────────────────── */
  /* code_chrome.md (loaded first, via topbar) provides the scan registry. */

  /* the inline form — [x](y){: .button kind="…" } — tags the <a> itself,
     so the paragraph upgrader above never sees it; map the knob here too */
  function upgradeButtonLink(a) {
    stayHere(a);
    var k = a.getAttribute("kind") || a.getAttribute("style-variant") || "";
    if (k) a.classList.add("button-" + k);
  }

  if (window.lcRegisterUpgrader) {
    window.lcRegisterUpgrader(".highlighter-rouge.run, pre.run", upgradeRun);
    window.lcRegisterUpgrader(".highlighter-rouge.repl, pre.repl", upgradeRepl);
    window.lcRegisterUpgrader("p.button", upgradeButton);
    window.lcRegisterUpgrader("a.button[kind], a.button[style-variant]", upgradeButtonLink);
  }

})();
</script>
