{%- comment -%}
AI agent widget — single-shot chat panel that calls GitHub Models.

Author syntax (minimum):
  ```yaml
  system: You are a Python tutor.
  ```
  {: .agent }

Bound to a runner (writes code back to a .run editor):
  ```python
  print('fix me'
  ```
  {: .run #play }

  ```yaml
  system: You are a Python tutor. Reply with full updated code.
  ```
  {: .agent bound="play" }

YAML knobs (optional):
  system, model, temperature, max_tokens, intro, placeholder, placeholder_next
  provider: gemini | openrouter | groq | custom   (default from the ring)
            THE AUTHOR'S SUGGESTION, not the learner's engine: the ring
            (docs/bots/providers.yml — engines, endpoints, models, where a
            key comes from; never a key) lets a learner hold several keys
            and pick which answers first. Their ★ outranks provider:.
  base_url: https://…   override the endpoint (OpenAI-compatible dialect) —
            THE portability valve: a dead provider costs one yaml line.
            (GitHub Models died 2026-07-30 with a 410; never again.)
IAL knobs:
  id="..."    required when there are multiple agents on a page
  rows="3"    prompt input height
  name="Bill" the name shown over the agent, instead of the bot's
  bot="doc"   load persona + settings from doc.md (a course's own _bots/,
              else the site's docs/bots/) — the file's
              markdown IS the system prompt; its yaml fence sets model/name/
              intro/placeholder and knowledge: [self, /page, …] (those pages'
              raw markdown is stuffed into the system prompt, trimmed to
              knowledge_budget chars, default 16000). Works on a paragraph
              too: "Ask Doc. {: .agent bot=doc }" — the text becomes the
              intro. Page fence knobs override the bot's.
  bound="X"   ties this agent to the .run widget with id="X" —
              the editor's current code + last output are
              auto-appended to every prompt, and the first python
              code block in the response gets an "⬇ Apply to #X"
              button.
  target="<feature id>"  with bound="X": THE TUTOR (Michel, 2026-10-06 — no
              new knobs: the teacher names two elements, the editor with
              bound= and the check with target=, and that pair makes a
              tutor). The named .feature card's status and red steps ride
              along with every question, with the program's "# TODO" lines
              named, so the tutor aims. The student asks in their own words;
              the tutor suggests in its own bubble; when its python fence
              OPENS with one of the program's TODO lines quoted exactly, the
              piece under it (a line or two, new "# TODO" lines for what
              remains) gets "⬇ Add under «that TODO»" — inserted below it
              with its indentation, if the student wants; nothing deleted,
              nothing replaced, no Apply. The check stays the student's to
              run; the tutor only reads it. Also accepted in the yaml: target:.
              The answer renders in THREE AREAS — 🧭 direction, ❓ question
              back, 🧩 example (the fence, with its ⬇ Add) — the sheet asks
              for the 🧭/❓ markers; without them a trailing question is the
              question.
  bound="{=expr}"  the second grammar (told apart by syntax — the legacy
              editor binding is untouched): evaluate a CELL expression at
              Ask time and hand the value to the model. {=cv1.source}
              reads a pad, {=inputs.field} a form — anything cells see.

Every answer carries two small buttons: ↩ puts the question back in the
box; ⤵ arms a FOLLOW-UP — that question and that answer travel with the
next question, once, so a sub-question keeps its context on a single-shot
desk (Michel, 2026-10-06).
The learner's key is asked ONCE — per device, not per page. It is
persisted per provider (like the course key) and offered to the
browser's password manager via the hidden-username form trick, so
the other devices get it by autofill. 🔑 forgets it everywhere.

Auto-included by docs/_layouts/default.html.
{%- endcomment -%}

<style>
/* an agent's on_response lines are the page's, not the reader's: never drawn */
.on_response { display: none !important; }
.lc-agent { border: 1px solid #e0e0e0; border-radius: 8px; margin: 1em 0; background: white; overflow: hidden; font-size: 0.95em; }
.lc-agent-head { background: #f6f6f6;   /* one colour: a gradient left the ♿ engine unable to measure the title's contrast (2026-11-08) */ padding: 0.55em 1em; border-bottom: 1px solid #e0e0e0; display: flex; align-items: center; gap: 0.5em; font-weight: 600; color: #444; font-size: 0.92em; }
.lc-agent-icon { font-size: 1.2em; }
.lc-agent-title { flex: 1; }
.lc-agent-bound { font-size: 0.78em; color: var(--lc-ink-mute, #616161); font-weight: 400; }
.lc-agent-bound code { background: #eef; padding: 0.05em 0.4em; border-radius: 3px; font-size: 0.95em; }
.lc-agent-reads { cursor: pointer; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 55%; }
.lc-agent-reads b { font-weight: 600; color: #374151; }
.lc-agent-peek { padding: 0.55em 1em; background: #f8f9fc; border-bottom: 1px solid #e0e0e0; font-size: 0.82em; color: #444; }
.lc-agent-peek code { background: #eef; padding: 0.05em 0.4em; border-radius: 3px; word-break: break-word; }
.lc-agent-peek pre { margin: 0.3em 0 0; max-height: 14em; overflow: auto; white-space: pre-wrap; word-break: break-word; font-size: 0.95em; }
.lc-agent-peek-now { margin-top: 0.4em; }
.lc-agent-key { background: white; border: 1px solid #ddd; color: #777; padding: 0.2em 0.5em; cursor: pointer; border-radius: 4px; font-size: 0.95em; line-height: 1; }
/* a key that needs a look (an engine did not answer): marked, never unfolded by itself */
.lc-agent-key.lc-agent-key-alert { border-color: #f59e0b; box-shadow: 0 0 0 2px rgba(245, 158, 11, .35); }
.lc-agent-key:hover { background: #f0f0f0; color: #444; }
.lc-agent-auth, .lc-agent-body { padding: 0.9em 1em; }
.lc-agent-auth p { margin: 0 0 0.6em; color: #555; font-size: 0.92em; }
/* why the key went away — on the form that is asking for another one, because
   the chat body's status line is hidden the moment the key is dropped */
.lc-agent-authmsg { margin: 0 0 0.7em; padding: 0.5em 0.7em; border-left: 3px solid #e65100; background: #fff8e1; color: #5d4037; font-size: 0.88em; border-radius: 0 4px 4px 0; }
.lc-agent-auth input[type="text"] { position: absolute; left: -9999px; }
.lc-agent-pw-row { display: flex; gap: 0.5em; margin-bottom: 0.5em; flex-wrap: wrap; }
.lc-agent-token { flex: 1; min-width: 200px; padding: 0.5em 0.7em; border: 1px solid #ccc; border-radius: 4px; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.88em; box-sizing: border-box; }
.lc-agent-token:focus { outline: 2px solid #0066cc; border-color: #0066cc; }
.lc-agent-auth button[type="submit"] { background: #0066cc; color: white; border: none; padding: 0.5em 1.1em; border-radius: 4px; cursor: pointer; font-weight: 500; font-size: 0.9em; }
.lc-agent-auth button[type="submit"]:hover { background: #0052a3; }
.lc-agent-ring-row { display: flex; gap: 0.5em; align-items: center; flex-wrap: wrap; padding: 0.4em 0; border-top: 1px solid #f0f0f0; }
.lc-agent-ring-row:first-child { border-top: none; }
.lc-agent-ring-name { flex: 0 0 11em; font-weight: 600; color: #444; font-size: 0.9em; }
.lc-agent-ring-name small { font-weight: 400; color: #2e7d32; margin-left: 0.3em; }
.lc-agent-ring-row input[type="password"] { flex: 1 1 10em; min-width: 8em; }
.lc-agent-ring-held { color: #2e7d32; font-size: 0.88em; }
.lc-agent-own { margin-top: 0.4em; border-top: 1px solid #f0f0f0; padding-top: 0.3em; }
.lc-agent-own summary { cursor: pointer; font-size: 0.88em; color: #0058b0; }
.lc-agent-own-form { display: flex; gap: 0.5em; align-items: center; flex-wrap: wrap; padding: 0.4em 0; }
/* the auth box hides every text input (the password manager's username
   trick); the own engine's name and model are text inputs a person types in
   — shown again here (2026-12-25: Michel saw no model box) */
.lc-agent-auth .lc-agent-own-form input[name="own_name"], .lc-agent-auth .lc-agent-own-form input[name="own_model"] { position: static; left: auto; }
.lc-agent-own-form input[name="own_name"], .lc-agent-own-form input[name="own_model"], .lc-agent-own-form input[name="own_base"], .lc-agent-own-form input[type="password"] { flex: 1 1 9em; min-width: 7em; padding: 0.5em 0.7em; border: 1px solid #ccc; border-radius: 4px; font-size: 0.88em; box-sizing: border-box; }
.lc-agent-own-form input[name="own_base"] { flex-basis: 16em; }
.lc-agent-own-form select { flex: 1 1 14em; min-width: 7em; max-width: 100%; padding: 0.5em 0.4em; border: 1px solid #ccc; border-radius: 4px; background: #fff; color: inherit; font: inherit; font-size: 0.88em; box-sizing: border-box; }
.lc-agent-auth .lc-agent-own-form [hidden] { display: none; }
.lc-agent-own-models { color: #555; font-size: 0.8em; flex-basis: 100%; }
.lc-agent-own-models:empty { display: none; }
.lc-agent-own-http { color: #b45309; font-size: 0.8em; font-weight: 400; margin-left: 0.3em; }
.lc-agent-own-msg { color: #b3261e; font-size: 0.85em; flex-basis: 100%; }
.lc-agent-own-msg:empty { display: none; }
.lc-agent-own-note { font-size: 0.8em; color: #555; margin: 0.2em 0 0; }
.lc-agent-ring-row[data-off="1"] .lc-agent-ring-name, .lc-agent-ring-row[data-off="1"] .lc-agent-ring-held { color: #595959; }
.lc-agent-ring-test { flex-basis: 100%; font-size: 0.85em; color: #555; overflow-wrap: anywhere; }
.lc-agent-ring-test:empty { display: none; }
.lc-agent-ring-test[data-ok="1"] { color: #2e7d32; }
.lc-agent-ring-test[data-ok="0"] { color: #b3261e; }
.lc-agent-ring-first { color: #b45309; font-size: 0.85em; font-weight: 600; }
.lc-agent-ring-row button[type="button"] { background: white; color: #555; border: 1px solid #ccc; padding: 0.3em 0.7em; border-radius: 4px; cursor: pointer; font-size: 0.82em; }
.lc-agent-ring-row button[type="button"]:hover { border-color: #0066cc; color: #0066cc; }
.lc-agent-help { font-size: 0.83em; color: #666; text-decoration: none; }
.lc-agent-help:hover { color: #0066cc; text-decoration: underline; }
.lc-agent-intro { margin: 0 0 0.7em; color: #666; font-style: italic; font-size: 0.9em; }
.lc-agent-ask { display: flex; gap: 0.5em; margin-bottom: 0.6em; align-items: flex-start; }
.lc-agent-suggest { display: inline-block; margin: -0.2em 0 0.6em; padding: 0.25em 0.7em; border: 1px dashed #9fb4d0; border-radius: 999px; background: #f4f8fd; color: #2a5a8a; font: inherit; font-size: 0.86em; cursor: pointer; }
.lc-agent-suggest[hidden], .lc-agent-suggests[hidden] { display: none; }
.lc-agent-suggests { display: flex; flex-wrap: wrap; gap: 0.4em; margin: -0.2em 0 0.6em; }
.lc-agent-suggests .lc-agent-suggest { margin: 0; }
.lc-agent-prompt { flex: 1; padding: 0.5em 0.7em; border: 1px solid #ccc; border-radius: 4px; font: inherit; font-size: 0.92em; resize: vertical; min-height: 2.5em; box-sizing: border-box; }
.lc-agent-prompt:focus { outline: 2px solid #0066cc; border-color: #0066cc; }
.lc-agent-send { background: #0066cc; color: white; border: none; padding: 0.5em 1em; border-radius: 4px; cursor: pointer; font-weight: 500; font-size: 0.9em; white-space: nowrap; }
.lc-agent-send:hover:not(:disabled) { background: #0052a3; }
.lc-agent-send:disabled { background: #aaa; cursor: progress; }
.lc-agent-status { margin-bottom: 0.4em; min-height: 0; }
.lc-agent-status:empty { display: none; }
.lc-agent-note { font-size: 0.85em; color: #475569; }
.lc-agent-fallback-yes, .lc-agent-fallback-no { font: inherit; font-size: 0.85em;
  padding: 0.25em 0.8em; border-radius: 6px; border: 1px solid #cbd5e1;
  background: #fff; cursor: pointer; margin-top: 0.4em; }
.lc-agent-fallback-yes { border-color: #0066cc; color: #0052a3; font-weight: 600; }
.lc-agent-err { color: #c62828; font-size: 0.88em; background: #fff5f5; padding: 0.4em 0.7em; border-radius: 4px; border: 1px solid #ffcdd2; display: inline-block; }
.lc-agent-response { margin-bottom: 0.6em; }
.lc-agent-response:empty { display: none; }
.lc-agent-msg-user { background: #e3f2fd; color: #1565c0; padding: 0.55em 0.85em; border-radius: 8px 8px 8px 2px; margin-bottom: 0.6em; font-size: 0.9em; white-space: pre-wrap; word-break: break-word; }
.lc-agent-again { font: inherit; font-size: 0.8em; margin-left: 0.4em; padding: 0 0.4em; border: 1px solid #cbd5e1; border-radius: 4px; background: #fff; color: #334155; cursor: pointer; vertical-align: middle; }
.lc-agent-again:hover { border-color: #0066cc; color: #0066cc; }
/* ⤵ follow-up: the last question and its answer ride with the next one */
.lc-agent-followup { font: inherit; font-size: 0.8em; margin-left: 0.3em; padding: 0 0.4em; border: 1px solid #cbd5e1; border-radius: 4px; background: #fff; color: #334155; cursor: pointer; vertical-align: middle; }
.lc-agent-followup:hover { border-color: #0066cc; color: #0066cc; }
.lc-agent-followup-note { display: flex; gap: 0.5em; align-items: center; margin: 0 0 0.5em; font-size: 0.85em; color: #3730a3; background: #eef2ff; border-radius: 6px; padding: 0.3em 0.7em; }
.lc-agent-followup-note button { font: inherit; border: none; background: none; color: #64748b; cursor: pointer; margin-left: auto; }
.lc-agent-msg-bot { background: #f5f5f5; color: #222; padding: 0.7em 0.95em; border-radius: 8px 8px 2px 8px; font-size: 0.94em; line-height: 1.55; word-break: break-word; }
.lc-agent-msg-bot p:first-child { margin-top: 0; }
.lc-agent-msg-bot p:last-child { margin-bottom: 0; }
.lc-agent-msg-bot pre.lc-agent-code { background: #1e1e1e; color: #d4d4d4; padding: 0.7em 0.9em; border-radius: 4px; overflow-x: auto; font-size: 0.84em; margin: 0.5em 0; }
.lc-agent-msg-bot pre.lc-agent-code code { background: transparent; padding: 0; font-size: inherit; color: inherit; }
.lc-agent-msg-bot code { background: #eef; padding: 0.1em 0.35em; border-radius: 3px; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.88em; }
/* 🎯 TODO-driven: the reply's piece goes under the TODO it quotes */
/* the tutor's answer in three areas: direction · question · example */
.lc-agent-tutor .lc-agent-direction { margin: 0 0 0.5em; }
.lc-agent-tutor .lc-agent-question { margin: 0 0 0.5em; padding: 0.5em 0.8em; border-left: 3px solid #4f46e5; background: #eef2ff; border-radius: 0 6px 6px 0; }
.lc-agent-tutor .lc-agent-example { margin: 0.4em 0 0; }
.lc-agent-tutor .lc-agent-example > .lc-agent-area-label, .lc-agent-tutor .lc-agent-question > .lc-agent-area-label, .lc-agent-tutor .lc-agent-direction > .lc-agent-area-label { display: block; font-size: 0.75em; text-transform: uppercase; letter-spacing: 0.05em; color: #64748b; margin-bottom: 0.2em; }
.lc-agent-quota { font-size: 0.78em; color: var(--lc-ink-mute, #616161); padding: 0 1em 0.6em; }
.lc-agent-add-todos { font: inherit; font-size: 0.9em; padding: 0.35em 0.8em; border-radius: 6px; border: 1px solid #4f46e5; background: #4f46e5; color: #fff; cursor: pointer; }
.lc-agent-apply-bar { display: flex; gap: 0.5em; align-items: center; margin: -0.2em 0 0.5em; font-size: 0.85em; color: #555; }
.lc-agent-apply { background: #2e7d32; color: white; border: none; padding: 0.35em 0.85em; border-radius: 4px; cursor: pointer; font-weight: 500; font-size: 0.85em; }
.lc-agent-apply:hover { background: #1b5e20; }
.lc-agent-revert { background: white; color: #2e7d32; border: 1px solid #2e7d32; padding: 0.3em 0.7em; border-radius: 4px; cursor: pointer; font-size: 0.82em; }
.lc-agent-revert:hover { background: #f1f8e9; }
.lc-agent-usage { font-size: 0.78em; color: #888; text-align: right; padding-top: 0.5em; border-top: 1px solid #eee; }
.lc-agent-warn { font-size: 0.78em; color: var(--lc-ink-mute, #616161); padding: 0 1em 0.7em; }
</style>
<script>
(function(){
  var AGENT_SEQ = 0;

  // ===== shared token state — one token per page, all agents observe =====
  // If the ✏️ editor is connected on this device, borrow its PAT silently —
  // same token, same GitHub, no re-pasting ceremony ("one token for
  // everything", as the docs teach). A 401 clears it and the normal
  // paste-once flow takes over. Nothing new is stored.
  /* one key per PROVIDER (persisted on the device + the browser's password
     manager, keyed by provider so keychain entries never collide). The old
     silent borrow of the editor's GitHub PAT died with GitHub Models —
     a repo key is not a model key. */
  var SHARED = { tokens: {}, off: {}, listeners: [] };
  /* Persisted per provider, like the course key (lc_ed_pat) — the energy
     key is saved once, at the join door or any desk, and every page after
     opens connected (Michel 2026-08-03: 'saved automatically as the other
     keys'). In-memory-only was the GitHub-PAT-era posture; an AI key is
     scoped to spending its own free quota, and re-pasting it on every page
     was the actual risk — learners give up. */
  function heldKey(pid) {
    if (SHARED.tokens[pid]) return SHARED.tokens[pid];
    try { return localStorage.getItem("lc_ai_key_" + pid) || null; } catch (e) { return null; }
  }
  /* HELD IS NOT ACTIVE (Michel, 2026-12-27: "an option to test and another
     one to deactivate each key there, without removing it"). heldKey is what
     the device keeps; getSharedToken is what may be USED — nothing, while the
     key is deactivated. Every asker reads the second, so a deactivated key is
     never spent: no ★, no fallback, no crew, no Doc. Only the ring, which
     paints and tests it, reads the first. */
  function isOff(pid) {
    if (SHARED.off[pid] != null) return SHARED.off[pid];
    try { return localStorage.getItem("lc_ai_off_" + pid) === "1"; } catch (e) { return false; }
  }
  function markOff(pid, off) {
    SHARED.off[pid] = !!off;
    try {
      if (off) localStorage.setItem("lc_ai_off_" + pid, "1");
      else localStorage.removeItem("lc_ai_off_" + pid);
    } catch (e) {}
  }
  function getSharedToken(pid) { return isOff(pid) ? null : heldKey(pid); }
  /* `stay` (4th word to the listeners): the hand is on the ring — repaint,
     never fold it away */
  function setActive(pid, on) {
    markOff(pid, !on);
    SHARED.listeners.forEach(function (cb) { try { cb(pid, getSharedToken(pid), '', true); } catch (e) {} });
  }
  /* `why` travels with a CLEARED key: the panel that discovers a dead key
     writes its explanation into .lc-agent-status, which lives inside the chat
     body — and clearing the key hides that body and blanks it. The reason
     reached the DOM and was erased in the same tick, so a learner was sent
     back to the paste box with no idea why. Hand the reason to the listeners
     and they can put it on the form that is actually asking. */
  var TESTS = {};
  function setSharedToken(pid, v, why) {
    if (!v || v !== heldKey(pid)) markOff(pid, false);   /* a new key is meant to be used; the same one keeps its state */
    delete TESTS[pid];                                   /* a verdict belongs to the key it was given to */
    SHARED.tokens[pid] = v;
    try {
      if (v) localStorage.setItem("lc_ai_key_" + pid, v);
      else localStorage.removeItem("lc_ai_key_" + pid);
    } catch (e) {}
    SHARED.listeners.forEach(function(cb){ try { cb(pid, v, why); } catch (e) {} });
  }
  function onSharedTokenChange(cb) { SHARED.listeners.push(cb); }

  // ===== utils =====
  function loadJsYaml() {
    if (window.jsyaml) return Promise.resolve();
    return new Promise(function(resolve){
      var existing = document.querySelector('script[src*="js-yaml"]');
      if (existing) { existing.addEventListener('load', resolve); return; }
      var s = document.createElement('script');
      s.src = 'https://cdn.jsdelivr.net/npm/js-yaml@4/dist/js-yaml.min.js';
      s.onload = function(){ resolve(); };
      s.onerror = function(){ resolve(); };
      document.head.appendChild(s);
    });
  }

  function escapeHtml(s) {
    return String(s).replace(/[&<>"']/g, function(c){
      return ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[c];
    });
  }

  function renderMarkdown(text) {
    // Step 1: extract code blocks to placeholders so their newlines survive
    var blocks = [];
    var staged = String(text).replace(/```(\w*)\n?([\s\S]*?)```/g, function(_, lang, code){
      var idx = blocks.length;
      blocks.push({ lang: (lang || '').toLowerCase(), code: code.replace(/\n+$/, '') });
      return '@@LCAGENTCB' + idx + '@@';
    });
    // Step 2: escape + inline + paragraph + linebreak on the rest
    var html = escapeHtml(staged);
    html = html.replace(/`([^`\n]+)`/g, '<code>$1</code>');
    html = html.replace(/\*\*([^*\n]+)\*\*/g, '<strong>$1</strong>');
    html = html.replace(/(^|[^*])\*([^*\n]+)\*(?!\*)/g, '$1<em>$2</em>');
    html = html.replace(/\n\n+/g, '</p><p>');
    html = html.replace(/\n/g, '<br>');
    // Step 3: restore code blocks with properly-escaped content
    html = html.replace(/@@LCAGENTCB(\d+)@@/g, function(_, idx){
      var b = blocks[parseInt(idx, 10)];
      var lc = b.lang ? ' class="language-' + b.lang + '"' : '';
      return '<pre class="lc-agent-code"><code' + lc + '>' + escapeHtml(b.code) + '</code></pre>';
    });
    return '<p>' + html + '</p>';
  }

  // ===== bound runner helpers =====
  /* the bound part: a run editor (#lc-pyrun-<id>) or a PAD ({: .mdpad #id }) —
     the builder (Michel, 2026-10-09) helps on a page, Ari on a program */
  function findRunner(boundId) {
    if (!boundId) return null;
    return document.getElementById('lc-pyrun-' + boundId) ||
           document.querySelector('.lc-mdpad[data-lc-id="' + String(boundId).replace(/"/g, '') + '"]');
  }
  function boundIsPad(boundId) {
    var r = findRunner(boundId);
    return !!(r && r.classList && r.classList.contains('lc-mdpad'));
  }
  function getBoundCode(boundId) {
    var r = findRunner(boundId);
    if (!r) return null;
    var ta = r.querySelector('.lc-pyrun-code, .lc-mdpad-in');
    return ta ? ta.value : null;
  }
  function getBoundOutput(boundId) {
    var r = findRunner(boundId);
    if (!r) return null;
    var out = r.querySelector('.lc-pyrun-out');
    if (!out) return null;
    if (out.classList.contains('lc-empty')) return null;
    var t = (out.textContent || '').trim();
    return t || null;
  }
  function setBoundCode(boundId, code) {
    var r = findRunner(boundId);
    if (!r) return false;
    var ta = r.querySelector('.lc-pyrun-code, .lc-mdpad-in');
    if (!ta) return false;
    /* a folded pad opens: lines added where nobody sees them were never added */
    if (r.classList.contains('lc-mdpad-folded') && r._lcDrawer) r._lcDrawer(false);
    /* only the changed middle is written, as typing, so ⌘Z takes the
       piece back and the caret lands on it (lcPyrun.edit keeps undo) */
    /* a pad that opens one block at a time decides what may be written (mdpad.md, edit=) */
    if (r._lcMay && ta.value !== code && !r._lcMay(code)) return false;
    var old = ta.value, a = 0, b = old.length, c = code.length;
    while (a < b && a < c && old[a] === code[a]) a++;
    while (b > a && c > a && old[b - 1] === code[c - 1]) { b--; c--; }
    if (window.lcPyrun && window.lcPyrun.edit && old !== code) {
      if (window.lcPyrun.edit(ta, a, b, code.slice(a, c))) return true;
    }
    ta.value = code;
    try { ta.dispatchEvent(new Event('input', { bubbles: true })); } catch (e) {}
    return true;
  }

  /* the named .feature card, as a tutor reads it: its status and the red
     steps with their messages — never run by the tutor, only read */
  function proofSummary(proofId) {
    if (!proofId) return null;
    var card = document.querySelector('.lc-feature[data-lc-id="' + proofId + '"]') ||
               document.getElementById(proofId);
    if (!card) return null;
    var status = card.getAttribute('data-status') || '';
    var lines = ["The assignment's check (#" + proofId + '): ' +
                 (status === 'passing' ? 'GREEN — every step passes.' :
                  status === 'failing' ? 'RED.' : 'not run yet.')];
    var steps = card.querySelectorAll('.lc-feature-step');
    for (var i = 0; i < steps.length; i++) {
      var ic = steps[i].querySelector('.lc-feature-step-icon');
      var txt = (steps[i].querySelector('.lc-feature-step-text') || {}).textContent || '';
      var kw = (steps[i].querySelector('.lc-feature-step-keyword') || {}).textContent || '';
      var err = (steps[i].querySelector('.lc-feature-step-err') || {}).textContent || '';
      if (ic && ic.classList.contains('fail'))
        lines.push('✗ ' + (kw + ' ' + txt).replace(/\s+/g, ' ').trim() + (err ? ' — ' + err.replace(/\s+/g, ' ').trim() : ''));
    }
    return lines.join('\n');
  }

  /* a short fingerprint of what the model would be asked — the whole prompt,
     document and question — so the same ask is known as the same ask */
  function fingerprint(text) {
    var h = 5381, str = String(text || '');
    for (var i = 0; i < str.length; i++) h = ((h << 5) + h + str.charCodeAt(i)) | 0;
    return str.length + ':' + (h >>> 0).toString(16);
  }

  function buildAugmentedPrompt(boundId, userQuestion, proofId) {
    var proof = proofSummary(proofId);
    if (!boundId) return proof ? proof + '\n\nThe learner asks:\n\n' + userQuestion : userQuestion;
    var code = getBoundCode(boundId);
    if (code == null) return proof ? proof + '\n\nThe learner asks:\n\n' + userQuestion : userQuestion;
    var output = getBoundOutput(boundId);
    var trimmedCode = code.length > 4000 ? code.substring(0, 4000) + '\n# ...[truncated]' : code;
    var pad = boundIsPad(boundId);
    var parts = pad ? [
      'The learner is writing this page in pad #' + boundId + ' (markdown, decorations under paragraphs):',
      '',
      '````markdown',
      trimmedCode,
      '````'
    ] : [
      'The learner is editing this Python code in editor #' + boundId + ':',
      '',
      '```python',
      trimmedCode,
      '```'
    ];
    if (output) {
      parts.push('', 'The last run produced this output:', '', '```', output, '```');
    }
    /* the program's own TODO lines, named: a tutor that aims scans them and
       quotes the one it is on at the head of its fence (todos="true") */
    var todos = [];
    code.split('\n').forEach(function (l) { if (/^\s*#\s*TODO\b/i.test(l) || /^\s*-\s\[ \]/.test(l)) todos.push(l.trim()); });
    if (todos.length) parts.push('', pad ? 'The open items on the page\'s checklist:' : 'The TODO lines in the program:', '', todos.join('\n'));
    if (proof) parts.push('', proof);
    parts.push('', 'The learner asks:', '', userQuestion);
    return parts.join('\n');
  }

  // ===== config defaults =====
  /* One dialect, any engine: every provider below speaks OpenAI-compatible
     chat/completions with a Bearer key. GitHub Models spoke it too — and
     retired on 2026-07-30 with a 410 on the preflight. The lesson is
     permanent: the provider is CONFIGURATION, never architecture. A dead
     provider costs a yaml line (provider: / base_url:), not a course. */
  var PROVIDERS = {
    groq: {
      base: 'https://api.groq.com/openai/v1',
      model: 'openai/gpt-oss-120b',
      key_name: 'Groq key',
      key_url: 'https://console.groq.com/keys',
      key_hint: 'gsk_...'
    },
    openrouter: {
      base: 'https://openrouter.ai/api/v1',
      model: 'meta-llama/llama-3.3-70b-instruct:free',
      key_name: 'OpenRouter key',
      key_url: 'https://openrouter.ai/keys',
      key_hint: 'sk-or-...'
    },
    gemini: {
      base: 'https://generativelanguage.googleapis.com/v1beta/openai',
      /* the -latest alias rides Google's version churn (2.5 retires
         2026-10; 3.6 is today's GA) — a pinned version would 404 twice a
         year, an alias never does */
      model: 'gemini-flash-latest',
      key_name: 'Google AI Studio key',
      key_url: 'https://aistudio.google.com/apikey',
      key_hint: 'AIza...'
    },
    custom: { base: '', model: '', key_name: 'API key', key_url: '', key_hint: 'sk-...' }
  };
  var DEFAULT_PROVIDER = 'groq';

  /* THE RING IS A FILE. docs/bots/providers.yml declares the engines — name,
     endpoint, model, where a key comes from — and never a key. Adding an
     engine that speaks the OpenAI dialect is a yaml entry, not a release;
     the table above is only the fallback for a site whose file cannot be
     read. (Michel, 2026-09-16: "declare those somewhere, in a yaml file in
     the repo, so the ring stays generic".) */
  var _lcSiteBase = {{ site.baseurl | default: "" | jsonify }};
  function loadProviders() {
    if (window.lcProvidersReady) return window.lcProvidersReady;
    window.lcProvidersReady = loadJsYaml().then(function () {
      return fetch(_lcSiteBase + '/bots/providers.yml', { cache: 'no-store' })
        .then(function (r) { return r.ok ? r.text() : ''; });
    }).then(function (txt) {
      var doc = (txt && window.jsyaml) ? window.jsyaml.load(txt) : null;
      if (doc && doc.providers && typeof doc.providers === 'object') {
        var ring = {};
        Object.keys(doc.providers).forEach(function (id) {
          var p = doc.providers[id] || {};
          if (!p.base) return;
          ring[id] = { name: p.name || id, base: String(p.base).replace(/\/+$/, ''),
                       model: p.model || '', models: Array.isArray(p.models) ? p.models.map(String) : [],
                       key_name: p.key_name || ((p.name || id) + ' key'),
                       key_url: p.key_url || '', key_hint: p.key_hint || 'sk-...', free: !!p.free,
                       limits: (p.limits && typeof p.limits === 'object') ? p.limits : null,
                       dialect: p.dialect ? String(p.dialect) : '' };
        });
        if (Object.keys(ring).length) {
          Object.keys(PROVIDERS).forEach(function (id) { if (id !== 'custom') delete PROVIDERS[id]; });
          Object.keys(ring).forEach(function (id) { PROVIDERS[id] = ring[id]; });
          if (doc['default'] && PROVIDERS[doc['default']]) DEFAULT_PROVIDER = doc['default'];
        }
      }
      applyOwn();
      try { document.dispatchEvent(new CustomEvent('lc-providers')); } catch (e) {}
      return PROVIDERS;
    }).catch(function () { return PROVIDERS; });
    return window.lcProvidersReady;
  }
  /* 🖥 YOUR OWN ENGINES — as many as you need, on this device only, never in
     a file (Michel, 2026-12-25: his Mac serves a model "only for me"; then
     "edit a model config when needed", "add a few more"). The list lives in
     this browser (lc_ai_owns: id, name, address, model); each key is held
     like any engine's (lc_ai_key_<id>), sent to that address only. They join
     the ring after the file's engines, so ★ and fallback treat them as any
     engine. The first keeps the id "own" — the single engine of the first
     cut migrates as is. A local model often needs no key: "-" stands for
     none, and no Authorization header is sent. */
  var OWN = 'own', NO_KEY = '-';
  function readOwns() {
    var list = [];
    try { list = JSON.parse(localStorage.getItem('lc_ai_owns') || 'null') || []; } catch (e) { list = []; }
    if (!list.length) {
      try { var one = JSON.parse(localStorage.getItem('lc_ai_own') || 'null');
        if (one && one.base && one.model) {
          list = [{ id: OWN, name: one.name, base: one.base, model: one.model }];
          localStorage.setItem('lc_ai_owns', JSON.stringify(list));
          localStorage.removeItem('lc_ai_own');
        } } catch (e) {}
    }
    return list.filter(function (o) { return o && o.id && o.base && o.model; });
  }
  function writeOwns(list) { try { localStorage.setItem('lc_ai_owns', JSON.stringify(list)); } catch (e) {} }
  function applyOwn() {
    Object.keys(PROVIDERS).forEach(function (id) { if (PROVIDERS[id] && PROVIDERS[id].own) delete PROVIDERS[id]; });
    readOwns().forEach(function (o) {
      PROVIDERS[o.id] = { name: o.name || 'My engine', base: String(o.base).replace(/\/+$/, ''),
                          model: o.model, models: [o.model], key_name: (o.name || 'My engine') + ' key',
                          key_url: '', key_hint: 'sk-...', free: false, limits: null, dialect: '', own: true };
    });
  }
  /* http is allowed — it is the owner's own device and call (Michel,
     2026-12-25: "allow http for my own engine") — but said plainly: a page
     served over https may only call it once the browser is told to allow
     insecure content for this site; localhost is always allowed */
  function ownAddressProblem(base) {
    if (!/^https?:\/\/[^\s\/]+/i.test(base)) return 'The address starts with https:// or http:// and names the server.';
    return '';
  }
  function ownIsPlainHttp(base) {
    return /^http:\/\//i.test(base || '') && !/^http:\/\/(localhost|127\.0\.0\.1|\[::1\])(:|\/|$)/i.test(base);
  }
  var OWN_HTTP_HINT = 'plain http: allow insecure content for this site in your browser (Chrome: the icon left of the address → Site settings → Insecure content → Allow), or the call is blocked before it leaves';
  function nextOwnId(list) {
    var taken = {}; list.forEach(function (o) { taken[o.id] = 1; });
    if (!taken[OWN]) return OWN;
    for (var n = 2; ; n++) if (!taken[OWN + n]) return OWN + n;
  }
  window.lcOwnEngine = {
    list: readOwns,
    /* o.id names the one to edit; without it, a new engine. An empty key
       keeps the one held (edit) or means none (new). */
    set: function (o, key) {
      var msg = ownAddressProblem(o.base || '');
      if (msg) return msg;
      if (!o.model) return 'Name the model this engine serves.';
      var list = readOwns(), id = o.id && list.some(function (x) { return x.id === o.id; }) ? o.id : nextOwnId(list);
      var row = { id: id, name: o.name || 'My engine', base: o.base, model: o.model };
      var at = -1; list.forEach(function (x, i) { if (x.id === id) at = i; });
      if (at >= 0) list[at] = row; else list.push(row);
      if (at >= 0) { try { localStorage.removeItem('lc_ai_model_' + id); } catch (e) {} }   /* a model you typed outranks one the desk healed to */
      writeOwns(list);
      applyOwn();
      setSharedToken(id, key || heldKey(id) || NO_KEY);
      if (at < 0) setFirst(id);      /* the engine you just added is the one you meant */
      return '';
    },
    remove: function (id) {
      id = id || OWN;
      writeOwns(readOwns().filter(function (x) { return x.id !== id; }));
      var star = ''; try { star = localStorage.getItem('lc_ai_first') || ''; } catch (e) {}
      if (star === id) { try { localStorage.removeItem('lc_ai_first'); } catch (e) {} }
      try { localStorage.removeItem('lc_ai_model_' + id); } catch (e) {}
      applyOwn();
      setSharedToken(id, null);
    }
  };
  applyOwn();
  loadProviders();
  /* the engines a learner can hold a key for, in the ring's order */
  function ringIds() {
    return Object.keys(PROVIDERS).filter(function (id) { return id !== 'custom' && PROVIDERS[id].base; });
  }
  /* WHICH HELD KEY ANSWERS FIRST: the learner's ★ if that key is held, else
     the page's own suggestion if held, else the first held key on the ring.
     A learner with only a Groq key is served by Groq on every page. */
  function firstHeld(prefer) {
    var star = '';
    try { star = localStorage.getItem('lc_ai_first') || ''; } catch (e) {}
    if (star && PROVIDERS[star] && getSharedToken(star)) return star;
    if (prefer && PROVIDERS[prefer] && getSharedToken(prefer)) return prefer;
    var ids = ringIds();
    for (var i = 0; i < ids.length; i++) if (getSharedToken(ids[i])) return ids[i];
    return '';
  }
  /* the keys kept but deactivated, and the one sentence that says so when
     none is left to answer */
  function restingIds() { return ringIds().filter(function (id) { return heldKey(id) && isOff(id); }); }
  function restingLine() {
    return restingIds().length ? 'Your keys are kept, and all deactivated. Activate one below to ask.' : '';
  }
  function setFirst(id) {
    try { if (id) localStorage.setItem('lc_ai_first', id); else localStorage.removeItem('lc_ai_first'); } catch (e) {}
    SHARED.listeners.forEach(function (cb) { try { cb(id, getSharedToken(id), ''); } catch (e) {} });
  }

  var DEFAULTS = {
    system: 'You are a helpful assistant.',
    /* empty = the ring's default, read when asked: the ring file loads
       after this table and may name another engine */
    provider: '',
    base_url: '',
    model: '',
    intro: '',
    placeholder: 'Ask anything...',
    temperature: 0.7,
    /* today's models THINK before they answer, and the thinking spends
       this same allowance — 500 left a 19-token fragment on the screen.
       Budget for reasoning + reply, or learners read truncated answers. */
    max_tokens: 2000
  };

  function rememberedModel(pid) {
    try { return localStorage.getItem('lc_ai_model_' + pid) || ''; } catch (e) { return ''; }
  }
  function rememberModel(pid, model) {
    try { if (model) localStorage.setItem('lc_ai_model_' + pid, model); } catch (e) {}
  }
  function forgetModel(pid) {
    try { localStorage.removeItem('lc_ai_model_' + pid); } catch (e) {}
  }
  /* THE PRESET IS GONE — ASK THE ENGINE. A 404 on chat/completions is the
     engine saying "no such model" (Michel, 2026-09-16: OpenRouter retired
     the free slug, Groq the 70b id, and the trail showed both). Every
     engine on the ring also serves /models; take the first of the ring's
     preferences it lists (exact id, then prefix — Gemini says
     "models/gemini-2.5-flash"), else the first free one, else the first.
     The choice is remembered on this device; the ring file's list is where
     the author steers it. Returns '' when nothing better is known. */
  function isFreeModel(m) {
    if (/:free$/.test(String(m.id || ''))) return true;
    var pr = m.pricing || {};
    return pr.prompt != null && Number(pr.prompt) === 0 && Number(pr.completion || 0) === 0;
  }
  function discoverModel(eng, key) {
    var pv = PROVIDERS[eng.id] || {};
    var prefs = (pv.models || []).filter(function (m) { return m && m !== eng.model; });
    return fetch(eng.base + '/models', { headers: wireHeaders(eng, key) })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (j) {
        var list = ((j && j.data) || []).filter(function (m) { return m && m.id; });
        if (!list.length) return '';
        var ids = list.map(function (m) { return String(m.id).replace(/^models\//, ''); });
        for (var i = 0; i < prefs.length; i++) {
          var want = String(prefs[i]).replace(/^models\//, '');
          for (var k = 0; k < ids.length; k++) {
            if (ids[k] === want || ids[k].indexOf(want) === 0) { if (ids[k] !== eng.model) return ids[k]; }
          }
        }
        for (var f = 0; f < list.length; f++) if (isFreeModel(list[f]) && ids[f] !== eng.model) return ids[f];
        /* A RING THAT PROMISES FREE NEVER HEALS ONTO A PAID MODEL (a Build AI
           student, 2026-10-07: OpenRouter's stealth free model vanished, the
           healing took the first listed model, and the next ask was an
           "insufficient credits" 402). Better no model than a bill. */
        if (pv.free) return '';
        return ids[0] !== eng.model ? ids[0] : '';
      }).catch(function () { return ''; });
  }

  /* resolve provider preset + per-fence overrides into {base, model, …} */
  function resolveEngine(cfg) {
    var suggested = cfg.provider || DEFAULT_PROVIDER;
    var pid = suggested;
    /* the learner's ring outranks the page's suggestion — unless the page
       wires its own endpoint, which no ring key could serve */
    if (!cfg.base_url && suggested !== 'custom' && !cfg.exact) pid = firstHeld(suggested) || suggested;
    var pv = PROVIDERS[pid] || PROVIDERS[DEFAULT_PROVIDER];
    var base = (cfg.base_url || pv.base || '').replace(/\/+$/, '');
    return {
      base: base,
      host: (base.match(/^https?:\/\/([^\/]+)/) || [])[1] || 'the model service',
      /* a fence's model: names a model OF ITS provider — on another engine
         it would 404; the ring's own preset answers there, or the model the
         engine itself named the day the preset was gone (see discoverModel) */
      model: (cfg.model && pid === suggested) ? cfg.model : (rememberedModel(pid) || pv.model),
      name: pv.name || pid,
      key_name: pv.key_name, key_url: pv.key_url, key_hint: pv.key_hint,
      dialect: cfg.base_url ? '' : (pv.dialect || ''),
      id: pid
    };
  }

  /* TWO DIALECTS, ONE ASK (Michel, 2026-12-12: "add anthropic api calls if
     we need high/frontier quality from agents"). Every engine on the ring
     speaks OpenAI's chat/completions — except Anthropic, which speaks its
     own Messages API (dialect: anthropic in providers.yml). Only the wire
     differs: the URL, the key's header, the body's shape and the answer's.
     Everything around it — the ring, the ladder, the ledger — is the same.
     Claude takes no temperature (newer models refuse sampling knobs); a
     role's reasoning_effort becomes Claude's effort. The key goes from this
     browser to Anthropic only, as every key goes to its own engine. */
  function wireHeaders(eng, token) {
    if (eng.dialect === 'anthropic') return {
      'x-api-key': token, 'anthropic-version': '2023-06-01',
      'anthropic-dangerous-direct-browser-access': 'true', 'Content-Type': 'application/json' };
    if (!token || token === NO_KEY) return { 'Content-Type': 'application/json' };
    return { 'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json' };
  }
  function wireRequest(eng, cfg, userText) {
    var system = String(cfg.system || DEFAULTS.system), body;
    if (eng.dialect === 'anthropic') {
      body = { model: eng.model, system: system,
               max_tokens: parseInt(cfg.max_tokens != null ? cfg.max_tokens : DEFAULTS.max_tokens, 10),
               messages: [{ role: 'user', content: String(userText) }] };
      if (cfg.reasoning_effort) body.output_config = { effort: String(cfg.reasoning_effort) };
      return { url: eng.base + '/messages', body: body };
    }
    body = { model: eng.model, messages: [
      { role: 'system', content: system },
      { role: 'user', content: String(userText) } ] };
    if (cfg.temperature != null) body.temperature = Number(cfg.temperature);
    if (cfg.max_tokens != null) body.max_tokens = parseInt(cfg.max_tokens, 10);
    /* a reasoning model thinks inside max_tokens; a role that wants the
       answer, not the thinking, says so (gpt-oss on Groq: low/medium/high) */
    if (cfg.reasoning_effort) body.reasoning_effort = String(cfg.reasoning_effort);
    return { url: eng.base + '/chat/completions', body: body };
  }
  /* the answer, read in either dialect → { text, truncated, refused, usage, model } | null */
  function wireAnswer(data) {
    data = data || {};
    if (Array.isArray(data.content)) {
      var text = data.content.filter(function (b) { return b && b.type === 'text'; })
        .map(function (b) { return b.text || ''; }).join('');
      var u = data.usage || null;
      return { text: text, truncated: data.stop_reason === 'max_tokens', refused: data.stop_reason === 'refusal',
               model: data.model || '',
               usage: u ? { prompt_tokens: u.input_tokens || 0, completion_tokens: u.output_tokens || 0,
                            total_tokens: (u.input_tokens || 0) + (u.output_tokens || 0) } : null };
    }
    var choice = data.choices && data.choices[0];
    if (!choice) return null;
    return { text: (choice.message && choice.message.content) || '', truncated: choice.finish_reason === 'length',
             refused: false, model: data.model || '', usage: data.usage || null };
  }
  window.lcWireAnswer = wireAnswer;

  /* THE REQUEST AN AGENT SENDS, built from its settings and the ring — one
     place, read by the chat panel and by the proof runtime (ask). null when
     the ring holds no key for its engine. */
  function agentRequest(cfg, userText) {
    var eng = resolveEngine(cfg), tok = getSharedToken(eng.id);
    if (!eng.base || !tok) return null;
    var w = wireRequest(eng, cfg, userText);
    return { url: w.url, token: tok, headers: wireHeaders(eng, tok),
             pid: eng.id || '', model: eng.model || '', body: JSON.stringify(w.body) };
  }
  /* THE WHOLE ASK, as a panel makes it — the ring's key, a busy service
     retried, a retired model healed from the engine's own list, a fallback
     engine the reader already allowed — for an agent with no panel (a crew's
     members). Resolves { text, usage, error, unsent }. */
  window.lcAgentAsk = function (cfg, userText) {
    cfg = cfg || {};
    var tok = getSharedToken(resolveEngine(cfg).id);
    if (!tok) return Promise.resolve({ text: '', error: restingIds().length ? 'every AI key on this device is deactivated (🔑 to activate one)' : 'no AI key on this device', unsent: true });
    return (window.lcProvidersReady || Promise.resolve()).then(function () { return ask(tok, cfg, userText, null); });
  };

  // ===== bots: superprompt + knowledge as repo markdown (SSOT) =====
  // A bot is a file: docs/bots/<name>.md — the markdown body IS the system
  // prompt; one yaml fence inside it carries settings (model, temperature,
  // name, intro, placeholder, knowledge: [...pages or self], knowledge_budget).
  // Knowledge is honest context-stuffing: the listed pages' own markdown,
  // fetched raw and folded into the system prompt, trimmed to the budget.
  var _lcSiteRepo = {{ site.github.repository_nwo | default: "" | jsonify }};
  var _botCache = {};
  function rawUrl(mdPath) {
    return 'https://raw.githubusercontent.com/' + _lcSiteRepo + '/main/' + mdPath;
  }
  function pageMdPath(urlPath) {   /* /components/quiz → docs/components/quiz.md */
    var p = String(urlPath || '').replace(/\.html?$/, '').replace(/\/+$/, '');
    if (!p || p === '/') return 'docs/index.md';
    if (p.charAt(0) !== '/') p = '/' + p;
    return 'docs' + p + '.md';
  }
  function fetchText(url) {
    return fetch(url).then(function(r){ if (!r.ok) throw new Error('HTTP ' + r.status + ' for ' + url); return r.text(); })
      .catch(function(err){
        /* A PRIVATE repo (the lab, a bench) 404s on raw.githubusercontent with
           no auth — so a bot file / knowledge page can't be read there. Retry
           through the Contents API with the connected key (raw media type),
           the same fallback the runner uses. Public repos never reach here. */
        var m = /^https:\/\/raw\.githubusercontent\.com\/([^\/]+)\/([^\/]+)\/[^\/]+\/(.+)$/.exec(url);
        var pat = ''; try { pat = localStorage.getItem('lc_ed_pat') || localStorage.getItem('lc_org_pat') || ''; } catch (e) {}
        if (!m || !pat) throw err;
        return fetch('https://api.github.com/repos/' + m[1] + '/' + m[2] + '/contents/' + m[3],
          { headers: { Authorization: 'Bearer ' + pat, Accept: 'application/vnd.github.v3.raw', 'X-GitHub-Api-Version': '2022-11-28' }, cache: 'no-store' })
          .then(function(r){ if (!r.ok) throw new Error('HTTP ' + r.status + ' (contents) for ' + m[3]); return r.text(); });
      });
  }
  /* BOTS LIVE WITH THE COURSE (Michel, 2026-10-15: "my directions for bots
     should not be exposed!"). A course page reads its bots from its own
     course's _bots/ in the vault (the course key opens it), the lab reads its
     private bots/, and the public site reads docs/bots/: a short, generic
     stand-in. The first that answers wins. */
  var _lcIsLab = {% if site.github.repository_name == "lightcodelab" %}true{% else %}false{% endif %};
  function botText(file) {
    var c = [], rt = rtSrc();
    var m = rt && /^(.*?\bcourses\/[^\/]+)\//.exec(rt.path);
    if (m) c.push('https://raw.githubusercontent.com/' + rt.repo + '/HEAD/' + m[1] + '/_bots/' + file);
    if (_lcIsLab) c.push(rawUrl('bots/' + file));
    c.push(location.origin + {{ '/bots/' | relative_url | jsonify }} + file);   /* the site's own copy */
    c.push(rawUrl('docs/bots/' + file));
    var i = 0;
    function next(err) { return i < c.length ? fetchText(c[i++]).catch(next) : Promise.reject(err); }
    return next(new Error('no bot ' + file));
  }
  window.lcBotText = botText;
  function parseBot(md) {
    var m = /```yaml\r?\n([\s\S]*?)```/.exec(md);
    var cfg = {};
    if (m && window.jsyaml) { try { cfg = window.jsyaml.load(m[1]) || {}; } catch (e) {} }
    var system = md.replace(m ? m[0] : '', '').replace(/\{:[^}]*\}/g, '').trim();
    return { system: system, cfg: (typeof cfg === 'object' && !Array.isArray(cfg)) ? cfg : {} };
  }
  /* A page-level runner render advertises the file it shows (the same
     data-lc-src contract embeds, xray and .folder follow). There, "self"
     must mean THAT file — a tutor on /run answering about docs/run.md was
     reading the vehicle, not the course (module_00, 2026-07-30). */
  function rtSrc() {
    var r = document.querySelector('#lc-run[data-lc-src-path]');
    if (!r || !r.dataset.lcSrcRepo || !r.dataset.lcSrcPath) return null;
    var dir = r.dataset.lcSrcPath.split('/').slice(0, -1).join('/');
    if (/^docs(\/|$)/.test(dir)) return null;   // a docs render keys as the site page
    return { repo: r.dataset.lcSrcRepo, path: r.dataset.lcSrcPath };
  }
  function loadBot(name) {
    var key = String(name || '').replace(/[^\w-]/g, '');
    var rt = rtSrc();
    /* THE TUTOR MUST NOT HOLD THE ANSWER KEY (Michel, 2026-08-13: Doc handed a
     quiz answer straight over). A page's markdown marks the right option with
     [x] and often explains it in a note underneath — so "knowledge: self" was
     posting the answer sheet with every question. A prompt rule alone is a
     promise; removing the answer from what the tutor can see is a fact.
     The question and its options stay, so a guide can still ask what the
     learner thinks and hint — which is the point. */
  function redactAnswers(text) {
    var lines = String(text || "").split("\n");
    for (var i = 0; i < lines.length; i++) {
      if (!/^\{:\s*\.quiz/.test(lines[i].trim())) continue;
      for (var j = i - 1; j >= 0; j--) {
        var l = lines[j];
        if (/^\s*[-*+]\s*\[[ xX]\]/.test(l)) { lines[j] = l.replace(/\[[xX]\]/, "[ ]"); continue; }
        if (/^\s*>/.test(l)) { lines[j] = ""; continue; }        /* the note that explains it */
        if (/^\s*$/.test(l)) continue;
        break;                                                    /* the question itself: keep it */
      }
    }
    return lines.join("\n");
  }
  window.lcRedactAnswers = redactAnswers;   /* the rule, readable by a check */

  /* one knowledge set per rendered course — /run swaps courses on
       hashchange without a reload, and a cached bot must not answer the
       next module with the previous module's material */
    if (rt) key += '|' + rt.repo + '/' + rt.path;
    if (_botCache[key]) return _botCache[key];
    _botCache[key] = botText(String(name || '').replace(/[^\w-]/g, '') + '.md').then(function(md){
      var bot = parseBot(md);
      var cfg = { system: bot.system || DEFAULTS.system };
      Object.keys(bot.cfg).forEach(function(k){ if (k !== 'knowledge' && k !== 'knowledge_budget') cfg[k] = bot.cfg[k]; });
      var know = bot.cfg.knowledge;
      var budget = parseInt(bot.cfg.knowledge_budget, 10) || 16000;
      /* A CATALOGUE OF PARTS (Michel, 2026-10-09): the model names a part,
         the page shows its exact lines — a model that cannot write a
         decoration line intact (four phone tests) never has to. The keys
         and names go to the model; the lines stay with the page. */
      var catP = Promise.resolve();
      if (bot.cfg.catalogue) {
        catP = botText(String(bot.cfg.catalogue).replace(/[^\w-]/g, '') + '.yml').then(function (y) {
          var cat = window.jsyaml ? window.jsyaml.load(y) : null;
          if (!cat || typeof cat !== 'object') return;
          cfg._catalogue = cat;
          cfg.system += '\n\nThe parts you may name, by key:\n' + Object.keys(cat).map(function (k) {
            var e = cat[k] || {};
            return '- ' + k + ': ' + (e.name || '') + (e.module ? ' (' + e.module + ')' : '');
          }).join('\n');
        }, function () {});
      }
      if (!Array.isArray(know) || !know.length) return catP.then(function () { return cfg; });
      return catP.then(function () { return Promise.all(know.map(function(k){
        if (String(k) === 'self' && rt) {
          /* self = the RENDERED course file — and the fragments it embeds:
             a module composes from {: .embed } siblings, and a tutor focused
             on "the content" must read what the learner is reading */
          var base = 'https://raw.githubusercontent.com/' + rt.repo + '/HEAD/';
          return fetchText(base + rt.path).then(function(t){
            var dir = rt.path.split('/').slice(0, -1).join('/');
            /* lcEmbedRefs (widgets.md) is the SSOT for embed references —
               same resolution the widget itself uses to render them */
            var targets = window.lcEmbedRefs ? window.lcEmbedRefs(t, dir) : [];
            return Promise.all(targets.map(function(fp){
              return fetchText(base + fp)
                .then(function(x){ return '\n\n--- Embedded: ' + fp + ' ---\n' + x; })
                .catch(function(){ return ''; });
            })).then(function(embeds){
              return { path: rt.repo + '/' + rt.path, text: t + embeds.join('') };
            });
          }).catch(function(){ return null; });
        }
        var path = (String(k) === 'self') ? pageMdPath(window.lcPagePath ? window.lcPagePath() : location.pathname) : pageMdPath(k);
        return fetchText(rawUrl(path)).then(function(t){ return { path: path, text: t }; })
          .catch(function(){
            /* index pages: /section/ lives at section/index.md */
            var alt = path.replace(/\.md$/, '/index.md');
            return fetchText(rawUrl(alt)).then(function(t){ return { path: alt, text: t }; })
              .catch(function(){ return null; });
          });
      })).then(function(parts){
        var used = 0, chunks = [], trimmed = false;
        parts = parts.map(function (p) {
          return p ? { path: p.path, text: redactAnswers(p.text) } : p;
        });
        parts.filter(Boolean).forEach(function(p){
          if (used >= budget) { trimmed = true; return; }
          var t = p.text.length > (budget - used) ? p.text.slice(0, budget - used) : p.text;
          if (t.length < p.text.length) trimmed = true;
          used += t.length;
          chunks.push('--- Course material: ' + p.path + ' ---\n' + t);
        });
        if (chunks.length) {
          cfg.system += '\n\nUse the following course material when answering.' +
            (trimmed ? ' (Material was trimmed to fit.)' : '') + '\n\n' + chunks.join('\n\n');
          cfg._knowledge = { pages: chunks.length, chars: used, trimmed: trimmed };
        }
        return cfg;
      }); });
    });
    return _botCache[key];
  }

  /* One wording for "the model stopped mid-thought", so a caller can strip
     it back off as reliably as it was added. */
  var TRUNCATED_NOTE =
    '⚠️ *(cut off — the answer outgrew this agent\'s max_tokens. ' +
    'Ask for something shorter, or raise the knob.)*';

  /* ===== Who is asking: the author, or a learner? ========================
     AUTHOR MODE IS OWNERSHIP, NOT A KEY (Michel, 2026-08-13, reading a course
     page in Canvas signed in as zamm-student: *"I'm surprised to see I'm
     author"*). Every onboarded learner holds an editor key — it is how their
     own bench saves — so "a key is present" made every learner an author and
     handed them the direct answers.

     The honest question is the one X-ray already asks: can this viewer PUSH
     to the repo the material comes from? (folder.md, Michel 2026-07-31:
     *pedagogical access is not ownership*.) A learner reading the org vault
     cannot; the author reading their own lab can. One request per repo per
     session, and the answer FAILS CLOSED — unknown means learner. */
  /* the pedagogical levels an agent can declare — one deterministic
     template each; the ladder is Michel's to extend */
  window.lcAgentLevels = {
    direct: 'Answer directly and completely. When the learner asks for the solution, give it, in the step format.',
    aristotelian: 'Teach by a worked example close to the learner\'s case but never their own: show the move on the example, then end with one question that asks them to make the analogous move themselves. Do not write their solution.',
    socratic: 'Answer only with questions — at most two, pointed at what the learner should look at or try next. Never state the solution, never write their code.',
    silent: 'Do not answer the question. Say in one line that the answer is theirs to find, and name the part of the page where it waits.'
  };
  window.lcAuthorMode = (function () {
    var SITE = {{ site.github.repository_nwo | default: "" | jsonify }};
    var inflight = {};
    function key() { try { return localStorage.getItem('lc_ed_pat') || ''; } catch (e) { return ''; } }
    /* the material's own repo: a rendered page says where it came from, and a
       site page IS its own source */
    function repo() {
      var root = document.getElementById('lc-run');
      return (root && root.getAttribute('data-lc-src-repo')) || SITE || '';
    }
    function check() {
      var r = repo(), k = key();
      if (!r || !k) return Promise.resolve(false);
      var id = 'lc_author_' + r + '|' + k.slice(-6);
      try { var seen = sessionStorage.getItem(id);
            if (seen === '1' || seen === '0') return Promise.resolve(seen === '1'); } catch (e) {}
      if (!inflight[id]) inflight[id] = fetch('https://api.github.com/repos/' + r, {
          headers: { Authorization: 'Bearer ' + k, Accept: 'application/vnd.github+json' } })
        .then(function (res) { return res.ok ? res.json() : null; })
        .then(function (d) {
          var can = !!(d && d.permissions && d.permissions.push);
          try { sessionStorage.setItem(id, can ? '1' : '0'); } catch (e) {}
          return can;
        })
        .catch(function () { return false; });
      return inflight[id];
    }
    return { check: check, repo: repo };
  })();

  // ===== lcBotAsk — the brain as a service for other components ==========
  // The docked guide (avatar.md) asks questions through here: same bot files,
  // same knowledge stuffing, same in-memory PAT, no second auth system.
  window.lcBotAsk = {
    /* who the brain speaks to — so every UI that asks for a key (the docked
       guide, the join wizard) names the SAME provider, with the same key
       hint and the same keychain identity. One place decides; nobody
       hard-codes a vendor into a prompt again. */
    engine: function () {
      var cfg = {};
      Object.keys(DEFAULTS).forEach(function (k) { cfg[k] = DEFAULTS[k]; });
      return resolveEngine(cfg);
    },
    ready: function () { return !!firstHeld(DEFAULT_PROVIDER); },
    /* a key pasted at a door or the guide goes to the engine the ring names
       for this learner — the same identity the agents will look under */
    connect: function (key) {
      if (!key) return;
      var id = window.lcBotAsk.engine().id;
      markOff(id, false);
      setSharedToken(id, String(key).trim());
    },
    /* keys kept but deactivated: a door offers to activate one, rather than
       ask for a key the device already holds */
    resting: function () { return restingIds().map(function (id) { return { id: id, name: PROVIDERS[id].name || id }; }); },
    activate: function (id) { setActive(id, true); },
    disconnect: function () { setSharedToken(window.lcBotAsk.engine().id, null); },
    onChange: onSharedTokenChange,
    ask: function (botName, question, opts) {
      if (!firstHeld(DEFAULT_PROVIDER)) return Promise.resolve({ error: 'No key' });
      return loadBot(botName).then(function (botCfg) {
        var cfg = {};
        Object.keys(DEFAULTS).forEach(function (k) { cfg[k] = DEFAULTS[k]; });
        Object.keys(botCfg).forEach(function (k) { cfg[k] = botCfg[k]; });
        if (opts && opts.direct) {
          /* the AUTHOR is curating content, not being tutored: no guiding
             questions — direct, complete, keep-worthy answers */
          cfg.system += '\n\nThis question comes from the course AUTHOR curating ' +
            'material, not a learner: answer directly and completely, no guiding ' +
            'questions, no withheld solutions. Keep the step format.';
        }
        var eng = resolveEngine(cfg);
        return ask(getSharedToken(eng.id), cfg, question).then(function (result) {
          if (result && result.unauthorized) setSharedToken(eng.id, null, result.error);
          return result;
        });
      }, function () {
        return { error: 'bot "' + botName + '" could not be loaded' };
      }).then(function (result) {
        if (result && result.usage && window.lcTokens) window.lcTokens.add(result.usage);
        return result;
      });
    }
  };

  /* ── the day's spend, in one place ───────────────────────────────────
     Every reply already carries usage; until now each panel counted only
     its own session, and the docked guide counted nothing — so a learner
     could burn a free-tier day across six pages and never see a number
     (Michel, 2026-08-13). This adds them up per DAY (the quota's own
     rhythm), per browser, and tells anyone who wants to show it.
     It counts what THIS browser spent — Google does not publish what is
     left, and inventing a "remaining" would be worse than saying nothing. */
  window.lcTokens = (function () {
    var KEY = 'lc_tokens';
    function today() { return new Date().toISOString().slice(0, 10); }
    function read() {
      var d = { day: today(), tokens: 0, asks: 0 };
      try { var raw = JSON.parse(localStorage.getItem(KEY) || 'null'); if (raw && raw.day === d.day) d = raw; } catch (e) {}
      return d;
    }
    function write(d) { try { localStorage.setItem(KEY, JSON.stringify(d)); } catch (e) {} }
    return {
      add: function (usage) {
        var n = (usage && (usage.total_tokens || usage.totalTokens)) || 0;
        var d = read();
        d.tokens += n; d.asks += 1; d.day = today();
        write(d);
        try { document.dispatchEvent(new CustomEvent('lc-tokens', { detail: d })); } catch (e) {}
        return d;
      },
      today: read,
      /* the sentence anyone can show: a chip, a tooltip, a page */
      line: function () {
        var d = read();
        if (!d.asks) return 'No AI questions asked today.';
        return d.asks + ' AI question' + (d.asks > 1 ? 's' : '') + ' today · about ' +
               (d.tokens >= 1000 ? Math.round(d.tokens / 100) / 10 + 'k' : d.tokens) + ' tokens. ' +
               'Your free key is limited — fewer, better questions last longer.';
      }
    };
  })();

  /* ── what is LEFT, and when it refills ────────────────────────────────
     Michel, 2026-10-06: "store and display the remaining credit and the
     time until reset with the consumption". A free tier is rate limits,
     not a credit: Groq answers every call with headers — requests left
     today and when they reset, tokens left this minute and when they
     reset. The desk reads them, keeps the last reading per engine on this
     device, and says so under the usage line; a provider that hides its
     headers gets the day's ledger instead, with the ring's known limits. */
  window.lcQuota = (function () {
    var KEY = 'lc_quota';
    function secs(v) {              /* "2h10m5.3s" · "59.5s" · "1m" → seconds */
      if (v == null) return null;
      var str = String(v).trim(), m = str.match(/^(\d+(?:\.\d+)?)$/);
      if (m) return parseFloat(m[1]);
      var t = 0, found = false;
      str.replace(/(\d+(?:\.\d+)?)\s*(ms|h|m|s)/g, function (_, n, u) {
        found = true; n = parseFloat(n);
        t += u === 'h' ? n * 3600 : u === 'm' ? n * 60 : u === 'ms' ? n / 1000 : n;
      });
      return found ? t : null;
    }
    function num(h, k) { var v = h && h.get ? h.get(k) : null; return v == null || v === '' ? null : Number(v); }
    function readAll() { try { return JSON.parse(localStorage.getItem(KEY) || '{}') || {}; } catch (e) { return {}; } }
    function write(all) { try { localStorage.setItem(KEY, JSON.stringify(all)); } catch (e) {} }
    function read(pid, headers) {
      if (!headers || !headers.get) return null;
      var now = Date.now();
      var q = { at: now,
        asks_limit: num(headers, 'x-ratelimit-limit-requests'),
        asks_left: num(headers, 'x-ratelimit-remaining-requests'),
        asks_reset: secs(headers.get('x-ratelimit-reset-requests')),
        tokens_limit: num(headers, 'x-ratelimit-limit-tokens'),
        tokens_left: num(headers, 'x-ratelimit-remaining-tokens'),
        tokens_reset: secs(headers.get('x-ratelimit-reset-tokens')) };
      if (q.asks_left == null && q.tokens_left == null) return null;   /* headers not exposed */
      if (q.asks_reset != null) q.asks_reset_at = now + q.asks_reset * 1000;
      if (q.tokens_reset != null) q.tokens_reset_at = now + q.tokens_reset * 1000;
      var all = readAll(); all[pid] = q; write(all);
      return q;
    }
    function last(pid) { return readAll()[pid] || null; }
    function inWords(ms) {
      var s = Math.max(0, Math.round(ms / 1000));
      if (s < 60) return s + 's';
      var m = Math.round(s / 60);
      if (m < 60) return m + 'm';
      var h = Math.floor(m / 60); m = m % 60;
      return h + 'h' + (m ? ' ' + m + 'm' : '');
    }
    function fmt(n) { return n == null ? '?' : (n >= 10000 ? Math.round(n / 1000) + 'k' : String(n)); }
    /* the sentence under the usage line */
    function line(pid, name, limits) {
      var q = last(pid), now = Date.now(), parts = [];
      if (q) {
        if (q.asks_left != null)
          parts.push(fmt(q.asks_left) + (q.asks_limit ? ' of ' + fmt(q.asks_limit) : '') + ' asks left today' +
            (q.asks_reset_at ? (q.asks_reset_at > now ? ' · refills in ' + inWords(q.asks_reset_at - now) : ' · refilled') : ''));
        if (q.tokens_left != null)
          parts.push(fmt(q.tokens_left) + (q.tokens_limit ? ' of ' + fmt(q.tokens_limit) : '') + ' tokens left this minute' +
            (q.tokens_reset_at ? (q.tokens_reset_at > now ? ' · refills in ' + inWords(q.tokens_reset_at - now) : ' · refilled') : ''));
        return '🔋 ' + (name || pid) + ': ' + parts.join(' · ') + ' (read ' + inWords(now - q.at) + ' ago).';
      }
      /* no headers from this engine: the day's ledger, with the limits the ring knows */
      var d = window.lcTokens ? window.lcTokens.today() : null;
      if (d && d.asks) {
        var l = limits || {};
        return '🔋 ' + (name || pid) + ': ' + d.asks + ' ask' + (d.asks > 1 ? 's' : '') + ' today' +
          (l.rpd ? ' of ' + fmt(l.rpd) + ' (free day)' : '') + ' · about ' + fmt(d.tokens) + ' tokens' +
          (l.tpd ? ' of ' + fmt(l.tpd) : '') + ' — this browser\'s count; the engine does not say what is left.';
      }
      return '';
    }
    return { read: read, last: last, line: line, secs: secs };
  })();

  var KNOB_RE = /^(system|intro|placeholder|placeholder_next|name|icon|model|model_fallback|provider|base_url|fallback|temperature|max_tokens|bot|knowledge|knowledge_budget)\s*:\s?(.*)$/;
  function lenientCfg(raw) {
    var out = {}, key = null, buf = [];
    function flush() { if (key) out[key] = buf.join('\n').replace(/^\s*\|\s*\n?/, '').trim(); }
    String(raw || '').split('\n').forEach(function (line) {
      var m = KNOB_RE.exec(line);
      if (m) { flush(); key = m[1]; buf = [m[2]]; }
      else if (key) buf.push(line);
    });
    flush();
    ['temperature', 'max_tokens', 'knowledge_budget'].forEach(function (k) {
      if (out[k] != null && out[k] !== '' && !isNaN(Number(out[k]))) out[k] = Number(out[k]);
    });
    return out;
  }

  /* ONE LINE, DETAILS ON DEMAND (Michel, 2026-10-10, on the phone: the whole
     expression filled the head). The line names what the agent reads — the
     components the expression reaches (my_beat · map); hover, focus or a tap
     opens the expression and its value right now, as the model would get it. */
  function boundNames(expr) {
    var seen = [], re = /(^|[^\w.'"])([A-Za-z_]\w*)\.[A-Za-z_]/g, m;
    var noise = { str: 1, dict: 1, list: 1, len: 1, self: 1 };
    while ((m = re.exec(expr))) if (!noise[m[2]] && seen.indexOf(m[2]) < 0) seen.push(m[2]);
    return seen;
  }
  function boundLine(expr) {
    var names = boundNames(expr);
    return '<span class="lc-agent-bound lc-agent-reads" tabindex="0" role="button" aria-expanded="false" ' +
      'data-expr="' + escapeHtml(expr) + '" title="What this agent reads — tap for details">🔗 reads <b>' +
      escapeHtml(names.length ? names.join(' · ') : 'an expression') + '</b> ⓘ</span>';
  }
  function wireBoundPeek(div, expr) {
    var chip = div.querySelector('.lc-agent-reads');
    if (!chip) return;
    var peek = document.createElement('div');
    peek.className = 'lc-agent-peek';
    peek.hidden = true;
    div.querySelector('.lc-agent-head').insertAdjacentElement('afterend', peek);
    var pinned = false;
    function show() {
      peek.hidden = false;
      chip.setAttribute('aria-expanded', 'true');
      peek.innerHTML = '<div><b>reads</b> <code>{=' + escapeHtml(expr) + '}</code></div>' +
        '<div class="lc-agent-peek-now"><b>now</b> <span>…</span></div>';
      var now = peek.querySelector('.lc-agent-peek-now span');
      if (!window.lcCellEval) { now.textContent = '(the page is still loading)'; return; }
      window.lcCellEval(expr).then(function (v) {
        var t = String(v);
        now.innerHTML = '<pre>' + escapeHtml(t.length > 1500 ? t.slice(0, 1500) + ' …' : t) + '</pre>';
      }, function (e) { now.textContent = '⚠️ ' + ((e && e.message) || String(e)); });
    }
    function hide() { if (pinned) return; peek.hidden = true; chip.setAttribute('aria-expanded', 'false'); }
    chip.addEventListener('mouseenter', show);
    chip.addEventListener('mouseleave', hide);
    chip.addEventListener('click', function () {
      pinned = !pinned;
      if (pinned) show(); else { peek.hidden = true; chip.setAttribute('aria-expanded', 'false'); }
    });
    chip.addEventListener('keydown', function (e) {
      if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); chip.click(); }
      if (e.key === 'Escape') { pinned = false; hide(); }
    });
  }

  // ===== panel structure =====
  function buildPanel(id, cfg, rows, boundId, boundExpr) {
    var eng = resolveEngine(cfg);
    var div = document.createElement('div');
    div.className = 'lc-agent';
    div.id = 'lc-agent-' + id;
    var introHtml = cfg.intro ? '<p class="lc-agent-intro">' + escapeHtml(cfg.intro) + '</p>' : '';
    var boundLabel = boundId ? '<span class="lc-agent-bound">linked to <code>#' + escapeHtml(boundId) + '</code></span>'
      : boundExpr ? boundLine(boundExpr) : '';
    div.innerHTML =
      '<div class="lc-agent-head">' +
        '<span class="lc-agent-icon" aria-hidden="true">' + escapeHtml(cfg.icon || '🤖') + '</span>' +
        '<span class="lc-agent-title">' + escapeHtml(cfg.name || 'Agent') + '</span>' +
        boundLabel +
        '<button type="button" class="lc-agent-key" title="Change token" aria-label="Change token">🔑</button>' +
      '</div>' +
      '<div class="lc-agent-auth">' +
        '<div class="lc-agent-authmsg" role="status" aria-live="polite" hidden></div>' +
        '<p>Paste a key for any engine below. One is enough; two means a busy engine never stops you — the ★ one answers first, the others step in. Keys stay on this device, sent to their own engine only; let your browser keep them as passwords and they follow you.</p>' +
        '<div class="lc-agent-ring"></div>' +
      '</div>' +
      '<div class="lc-agent-body" hidden>' +
        introHtml +
        '<form class="lc-agent-ask">' +
          '<textarea class="lc-agent-prompt" rows="' + rows + '" placeholder="' + escapeHtml(cfg.placeholder) + '" aria-label="Ask ' + escapeHtml(cfg.name || 'Agent') + '"></textarea>' +
          '<button type="submit" class="lc-agent-send">▶ Ask</button>' +
        '</form>' +
        '<div class="lc-agent-status" role="status" aria-live="polite"></div>' +
        '<div class="lc-agent-response"></div>' +
        '<div class="lc-agent-log" hidden></div>' +
        '<div class="lc-agent-usage">Used 0 tokens this session.</div>' +
      '</div>' +
      '<div class="lc-agent-warn">⚠ Calls ' + escapeHtml(eng.host) + ' directly with your key. Use a key made for this, nothing broader.</div>';
    return div;
  }

  /* THE RING: one row per engine the file declares — held keys show a check
     and a forget, the rest a paste box and where to get one. Each row is its
     own form with the hidden-username trick, so a password manager files
     every key under its engine's name. ★ marks who answers first. */
  /* WHAT THE SERVER HOLDS (Michel, 2026-12-31: "a picklist that would scan the available models, with a
     sign for those who are already charged in RAM" … "We use OMLX … cover automatically the most important
     ones"). The list is <address>/models everywhere. Which are in memory is each server's own way: said in
     that list (Open WebUI over Ollama, llama.cpp), or beside it (oMLX, LM Studio, Ollama). A server that
     does not say gets no sign — never a guess. GET only, to that address alone. */
  function heldInMemory(m) {   /* true · false · 'loading' · null when it does not say */
    if (!m) return null;
    if (m.is_loading === true) return 'loading';
    if (typeof m.loaded === 'boolean') return m.loaded;
    if (typeof m.state === 'string') return m.state === 'loaded';
    if (Array.isArray(m.loaded_instances)) return m.loaded_instances.length > 0;
    var st = m.status && m.status.value;
    if (typeof st === 'string') return st === 'loading' ? 'loading' : st === 'loaded' || st === 'sleeping';
    return null;
  }
  /* its weight in bytes: what it holds when loaded, else what it would take */
  function weighs(m) { return +(m.actual_size || m.size_vram || m.estimated_size || m.size_bytes || m.size || (m.ollama && m.ollama.size)) || 0; }
  function gigas(n) { n = n / 1073741824; return (n < 10 ? n.toFixed(1).replace(/\.0$/, '') : Math.round(n)) + ' GB'; }
  function scanModels(base, token) {
    base = String(base).replace(/\/+$/, '');
    var root = base.replace(/\/(?:api\/v1|openai\/v1|v1|api)$/, '');
    var get = function (url) {
      var stop = window.AbortController ? new AbortController() : null, late = stop && setTimeout(function () { stop.abort(); }, 6000);
      return fetch(url, { headers: wireHeaders({}, token), signal: stop ? stop.signal : undefined })
        .then(function (r) { return r.ok ? r.json() : { _refused: r.status }; })
        .catch(function () { return { _refused: 0 }; }).then(function (j) { clearTimeout(late); return j || { _refused: 0 }; });
    };
    return get(base + '/models').then(function (j) {
      var rows = (j.data || j.models || []).filter(function (m) { return m && (m.id || m.key); });
      if (!rows.length) return { refused: j._refused, models: [] };
      var list = rows.map(function (m) { return { id: String(m.id || m.key), held: heldInMemory(m), kind: String(m.model_type || m.type || ''), size: weighs(m) }; }), used = 0, room = 0;
      var done = function () { return { used: used, room: room, models: list.filter(function (m) { return !/^(embed|rerank|audio|tts|stt)/i.test(m.kind) && !m.helper; }) }; };
      if (list.some(function (m) { return m.held !== null; })) return done();
      var by = rows.map(function (m) { return m.owned_by; });
      var ask = /\/api$/.test(base) ? []   /* Open WebUI: what it knows is in its list; it passes nothing else on (its /openai/models/<n> takes "status" for a number) */
        : by.indexOf('omlx') >= 0 ? [base + '/models/status', root + '/api/status']
        : by.indexOf('library') >= 0 || /:11434$/.test(root) ? [root + '/api/ps']
        : [root + '/api/v1/models', root + '/api/v0/models', root + '/api/ps', base + '/models/status'];
      var next = function () {
        var url = ask.shift(); if (!url) return done();
        return get(url).then(function (s) {
          var all = s.data || s.models, said = {};
          used = +(s.current_model_memory || s.model_memory_used) || 0; room = +(s.final_ceiling || s.model_memory_max) || 0;   /* oMLX: what its models hold, and the most it lets them */
          if (Array.isArray(s.loaded_models)) { s.loaded_models.forEach(function (id) { said[id] = { held: true }; }); all = []; }
          else if (/\/api\/ps$/.test(url) && Array.isArray(all)) all.forEach(function (m) { said[m.name || m.model] = { held: true, size: weighs(m) }; });
          else if (Array.isArray(all) && all.some(function (m) { return heldInMemory(m) !== null; })) all.forEach(function (m) { said[m.id || m.key] = { held: heldInMemory(m), kind: m.model_type || m.type, size: weighs(m), helper: m.is_helper || m.is_hidden }; });
          else return next();
          var names = Object.keys(said), whole = Array.isArray(s.loaded_models) || /\/api\/ps$/.test(url);   /* these two name only what is loaded */
          list.forEach(function (m) {
            var n = names.filter(function (x) { return x === m.id || m.id.slice(-x.length - 1) === '.' + x; })[0];   /* Open WebUI may put a prefix before the name */
            if (n) { m.held = said[n].held; m.size = said[n].size || m.size; m.kind = String(said[n].kind || m.kind); m.helper = !!said[n].helper; } else if (whole) m.held = false;
          });
          return done();
        });
      };
      return next();
    });
  }
  /* the model's box becomes a picklist once the server has answered; typing a name stays possible */
  function ownModels(form) {
    var el = function (n) { return form.querySelector('[name=' + n + ']'); }, box = el('own_model'), say = form.querySelector('.lc-agent-own-models'), pick = null, turn = 0;
    var typed = function () { if (pick) pick.remove(); pick = null; box.hidden = false; box.required = true; };
    var read = function () {
      var base = el('own_base').value.trim(), mine = ++turn, saved = readOwns().filter(function (o) { return o.id === el('own_id').value; })[0];
      typed(); say.textContent = '';
      if (ownAddressProblem(base)) return;
      /* the saved key goes back to the server it was saved for, never to an address just typed */
      var origin = function (u) { try { return new URL(u).origin; } catch (e) { return ''; } };
      var key = el('password').value.trim() || (saved && origin(saved.base) === origin(base) ? heldKey(saved.id) : '') || NO_KEY;
      say.textContent = 'Reading the models…';
      scanModels(base, key).then(function (r) {
        if (mine !== turn || !form.isConnected) return;
        if (!r.models.length) {
          say.textContent = r.refused === 401 || r.refused === 403 ? 'This server wants its key before it lists its models.' : 'No list of models at this address: type the name. It ends with /v1, or /api for Open WebUI.';
          return;
        }
        var used = r.used || r.models.reduce(function (t, m) { return t + (m.held === true ? m.size : 0); }, 0), room = r.room;
        var rank = function (m) { return m.held === true ? 0 : m.held === 'loading' ? 1 : 2; }, now = box.value.trim(), knows = r.models.some(function (m) { return m.held !== null; });
        var list = r.models.sort(function (a, b) { return rank(a) - rank(b) || a.id.localeCompare(b.id); }), n = list.filter(function (m) { return m.held === true; }).length;
        var opt = function (v, t) { return '<option value="' + escapeHtml(v) + '"' + (v === now ? ' selected' : '') + '>' + escapeHtml(t) + '</option>'; };
        pick = document.createElement('select'); pick.required = true; pick.setAttribute('aria-label', 'Model');
        pick.innerHTML = (now ? '' : '<option value="">pick a model…</option>') + (now && !list.some(function (m) { return m.id === now; }) ? opt(now, now + ' · not in the list') : '')
          + list.map(function (m) { var gb = m.size ? ' · ' + gigas(m.size) : ''; return opt(m.id, m.held === true ? '🟢 ' + m.id + gb + ' · in memory' : m.held === 'loading' ? '⏳ ' + m.id + gb + ' · loading' : m.id + gb); }).join('') + '<option value=" ">✎ type another name…</option>';
        pick.addEventListener('change', function () { if (pick.value === ' ') { typed(); box.focus(); box.select(); } else box.value = pick.value; });
        box.hidden = true; box.required = false; box.after(pick);
        say.textContent = list.length + (list.length === 1 ? ' model' : ' models') + (knows ? ', ' + n + ' in memory 🟢' + (used ? ' · ' + gigas(used) + (room ? ' of ' + gigas(room) : '') + ' used by models' : '')
          : /\/api\/?$/.test(base) ? '. Open WebUI does not pass on which are in memory: for 🟢 and the sizes, give the address of the server behind it (oMLX: …:8000/v1).' : '. This server does not say which are in memory.');
      });
    };
    el('own_base').addEventListener('change', read); el('password').addEventListener('change', read);
    if (el('own_id').value) read();
  }
  /* the one form for your own engines: empty to add one, filled to edit one */
  function ownFormHtml(editId) {
    var o = editId ? (readOwns().filter(function (x) { return x.id === editId; })[0] || null) : null;
    var val = function (v) { return v ? ' value="' + escapeHtml(v) + '"' : ''; };
    return '<details class="lc-agent-own"' + (o ? ' open' : '') + '><summary>' + (o ? '✎ Edit ' + escapeHtml(o.name || 'my engine') : '＋ Your own engine') + '</summary>' +
        '<form class="lc-agent-own-form" autocomplete="on">' +
          '<input type="hidden" name="own_id"' + val(o && o.id) + '>' +
          '<input type="text" name="username" value="lc-' + escapeHtml(o ? o.id : nextOwnId(readOwns())) + '" autocomplete="username" tabindex="-1" readonly aria-label="Key account name, used by your password manager">' +
          '<input type="text" name="own_name" placeholder="Name (My Mac)" aria-label="Engine name"' + val(o && o.name) + '>' +
          '<input type="url" name="own_base" placeholder="https://…/v1" required aria-label="Engine address (OpenAI-compatible, ends before /chat/completions)"' + val(o && o.base) + '>' +
          '<input type="text" name="own_model" placeholder="model" required aria-label="Model"' + val(o && o.model) + '>' +
          '<input type="password" name="password" autocomplete="current-password" placeholder="' + (o ? 'key (empty keeps it)' : 'key (empty if none)') + '" aria-label="Engine key">' +
          '<button type="submit">' + (o ? 'Save changes' : 'Save') + '</button>' +
          (o ? '<button type="button" data-own-cancel="1">cancel</button>' : '') +
          '<span class="lc-agent-own-msg" role="status" aria-live="polite"></span>' +
          '<span class="lc-agent-own-models" role="status" aria-live="polite"></span>' +
        '</form>' +
        '<p class="lc-agent-own-note">Kept on this device only, never in a file: address, model and key. The key is sent to that address alone. A model on this computer: http://localhost:…/v1, no key needed. Another plain http:// address works only once your browser allows insecure content for this site.</p>' +
      '</details>';
  }
  /* 🧪 TEST ONE KEY: a tiny question, asked the way every agent asks (same
     wire, same retry, same healing of a retired model) — a list of models
     would answer some engines without looking at the key. `fallback: id`
     leaves the ladder nobody else to turn to: the verdict is this key's own.
     A refused key is reported and KEPT; removing it is the person's call. */
  function testLine(id) {
    var t = TESTS[id];
    return !t ? '' : t.busy ? '… testing' : t.text;
  }
  function showTest(id) {
    document.querySelectorAll('.lc-agent-ring-row').forEach(function (row) {
      if (row.getAttribute('data-pid') !== id) return;
      var out = row.querySelector('.lc-agent-ring-test'), btn = row.querySelector('[data-test]');
      if (!out) return;
      out.textContent = testLine(id);
      out.setAttribute('data-ok', TESTS[id] && !TESTS[id].busy ? (TESTS[id].ok ? '1' : '0') : '');
      if (btn) btn.disabled = !!(TESTS[id] && TESTS[id].busy);
    });
  }
  function testKey(id, cfg) {
    var key = heldKey(id), t0 = Date.now(), mine = { busy: true };
    if (!key || (TESTS[id] && TESTS[id].busy)) return;
    TESTS[id] = mine;
    showTest(id);
    var probe = { system: 'Answer with one word.', provider: id, exact: true, fallback: id, max_tokens: 64 };
    if (id === 'custom') { probe.base_url = cfg.base_url; probe.model = cfg.model; }
    ask(key, probe, 'Say ok.', null).then(function (r) {
      if (r.usage && window.lcTokens) window.lcTokens.add(r.usage);
      if (TESTS[id] !== mine) return;          /* the key changed meanwhile */
      TESTS[id] = r.error
        ? { ok: false, text: '✗ ' + (r.unauthorized ? 'Key refused (401) by ' + resolveEngine(probe).host + '. It is kept: forget it to paste another.' : r.error) }
        : { ok: true, text: '✓ works · ' + ((r.engine && r.engine.model) || '') + ' · ' + ((Date.now() - t0) / 1000).toFixed(1) + ' s' + (r.healed ? ' · 🩹 ' + r.healed : '') };
      showTest(id);
    });
  }
  function paintRing(panel, cfg) {
    var box = panel.querySelector('.lc-agent-ring');
    if (!box) return;
    var ids = ringIds();
    if (cfg.provider === 'custom' && cfg.base_url) ids = ['custom'].concat(ids);
    var star = firstHeld(cfg.provider || DEFAULT_PROVIDER);
    box.innerHTML = ids.map(function (id) {
      var pv = PROVIDERS[id] || {};
      var held = !!heldKey(id), off = held && isOff(id);
      var name = escapeHtml(pv.name || id) + (pv.free ? '<small>free tier</small>' : '') +
        (pv.own && ownIsPlainHttp(pv.base) ? '<small class="lc-agent-own-http" title="' + escapeHtml(OWN_HTTP_HINT) + '">⚠ http</small>' : '');
      return '<form class="lc-agent-ring-row" data-pid="' + escapeHtml(id) + '" data-held="' + (held ? '1' : '0') + '"' + (off ? ' data-off="1"' : '') + ' autocomplete="on">' +
        '<span class="lc-agent-ring-name">' + (held && id === star ? '★ ' : '') + name + '</span>' +
        '<input type="text" name="username" value="lc-' + escapeHtml(id) + '" autocomplete="username" tabindex="-1" readonly aria-label="Key account name, used by your password manager">' +
        (held
          ? '<span class="lc-agent-ring-held">' + (off ? '⏸ deactivated' : heldKey(id) === NO_KEY ? '✓ no key needed' : '✓ key saved') + '</span>' +
            (off ? '' : id === star ? '<span class="lc-agent-ring-first">answers first</span>'
                         : '<button type="button" data-first="' + escapeHtml(id) + '">★ answer first</button>') +
            '<button type="button" data-test="' + escapeHtml(id) + '" title="Asks this engine one tiny question with this key">test</button>' +
            '<button type="button" data-active="' + escapeHtml(id) + '" title="' + (off ? 'Use this key again' : 'Keep this key, and stop using it') + '">' + (off ? 'activate' : 'deactivate') + '</button>' +
            (heldKey(id) === NO_KEY ? '' : '<button type="button" data-forget="' + escapeHtml(id) + '">forget</button>') +
            (pv.own ? '<button type="button" data-own-edit="' + escapeHtml(id) + '">edit</button><button type="button" data-own-remove="' + escapeHtml(id) + '">remove engine</button>' : '') +
            '<span class="lc-agent-ring-test" role="status" aria-live="polite"></span>'
          : '<input type="password" name="password" class="lc-agent-token" autocomplete="current-password" placeholder="' + escapeHtml(pv.key_hint || 'sk-...') + '" required aria-label="' + escapeHtml(pv.key_name || id) + '">' +
            '<button type="submit">Save</button>' +
            (pv.key_url ? '<a class="lc-agent-help" href="' + escapeHtml(pv.key_url) + '" target="_blank" rel="noopener">get a key</a>' : '') +
            (pv.own ? '<button type="button" data-own-edit="' + escapeHtml(id) + '">edit</button><button type="button" data-own-remove="' + escapeHtml(id) + '">remove engine</button>' : '')) +
        '</form>';
    }).join('') + ownFormHtml(panel._lcOwnEdit && PROVIDERS[panel._lcOwnEdit] ? panel._lcOwnEdit : '');
    var ownForm = box.querySelector('.lc-agent-own-form');
    if (ownForm) ownForm.addEventListener('submit', function (e) {
      e.preventDefault();
      var v = function (n) { return (ownForm.querySelector('[name=' + n + ']').value || '').trim(); };
      var msg = window.lcOwnEngine.set({ id: v('own_id'), name: v('own_name'), base: v('own_base'), model: v('own_model') }, v('password'));
      if (msg) { ownForm.querySelector('.lc-agent-own-msg').textContent = msg; return; }
      panel._lcOwnEdit = '';
      paintRing(panel, cfg);
    });
    if (ownForm) ownModels(ownForm);
    var cancel = box.querySelector('[data-own-cancel]');
    if (cancel) cancel.addEventListener('click', function () { panel._lcOwnEdit = ''; paintRing(panel, cfg); });
    box.querySelectorAll('[data-own-edit]').forEach(function (b) {
      b.addEventListener('click', function () { panel._lcOwnEdit = b.getAttribute('data-own-edit'); paintRing(panel, cfg);
        var f = box.querySelector('.lc-agent-own-form [name=own_base]'); if (f) f.focus(); });
    });
    box.querySelectorAll('[data-own-remove]').forEach(function (b) {
      b.addEventListener('click', function () { window.lcOwnEngine.remove(b.getAttribute('data-own-remove')); });
    });
    box.querySelectorAll('form:not(.lc-agent-own-form)').forEach(function (f) {
      f.addEventListener('submit', function (e) {
        e.preventDefault();
        var v = (f.querySelector('input[type=password]').value || '').trim();
        if (v) setSharedToken(f.getAttribute('data-pid'), v);
      });
    });
    box.querySelectorAll('[data-forget]').forEach(function (b) {
      b.addEventListener('click', function () { setSharedToken(b.getAttribute('data-forget'), null); });
    });
    box.querySelectorAll('[data-test]').forEach(function (b) {
      showTest(b.getAttribute('data-test'));   /* a verdict survives a repaint */
      b.addEventListener('click', function () { testKey(b.getAttribute('data-test'), cfg); });
    });
    box.querySelectorAll('[data-active]').forEach(function (b) {
      b.addEventListener('click', function () {
        var id = b.getAttribute('data-active');
        setActive(id, isOff(id));
        /* the repaint replaced the button: the keyboard stays on it */
        var again = box.querySelector('[data-active="' + id + '"]'); if (again) again.focus();
      });
    });
    box.querySelectorAll('[data-first]').forEach(function (b) {
      b.addEventListener('click', function () { setFirst(b.getAttribute('data-first')); });
    });
    panel.setAttribute('data-engine', resolveEngine(cfg).host);
    var warn = panel.querySelector('.lc-agent-warn');
    if (warn) warn.textContent = '⚠ Calls ' + resolveEngine(cfg).host + ' directly with your key. Use a key made for this, nothing broader.';
  }

  /* THE DESK, for a part that is an agent without a chat (Michel, 2026-10-24:
     "the crew should inherit from agent, and have like an agent a desk and a
     key"): the panel's own 🔑 and ring — the same keys, the same ★, kept in
     step with every desk on the page. Open by itself while no key is held. */
  /* 🔋 the engine's limits, per unit of time — one sentence, every agent's */
  function paintQuota(el, cfg, pid) {
    if (!window.lcQuota) return;
    var eng = resolveEngine(cfg);
    pid = pid || eng.id;
    var ring = PROVIDERS[pid] || {};
    var text = window.lcQuota.line(pid, ring.name || eng.name, ring.limits);
    el.textContent = text;
    el.hidden = !text;
    if (text) { el.setAttribute('data-provider', pid); }
  }

  window.lcAgentDesk = function (cfg) {
    cfg = cfg || {};
    var key = document.createElement('button');
    key.type = 'button'; key.className = 'lc-agent-key'; key.textContent = '🔑';
    key.title = 'Your AI keys'; key.setAttribute('aria-label', 'Your AI keys');
    var auth = document.createElement('div');
    auth.className = 'lc-agent-auth';
    auth.innerHTML = '<p>Paste a key for any engine below. One is enough; the ★ one answers first. Keys stay on this device, sent to their own engine only.</p>' +
      '<div class="lc-agent-ring"></div>';
    var held = function () { return !!firstHeld(cfg.provider || DEFAULT_PROVIDER); };
    var paint = function () { paintRing(auth, cfg); };
    auth.hidden = held();
    key.addEventListener('click', function () { auth.hidden = !auth.hidden; key.classList.remove('lc-agent-key-alert'); paint(); });
    onSharedTokenChange(function (pid, v, why, stay) { paint(); if (!held()) auth.hidden = false; else if (!stay) auth.hidden = true; });
    /* the ring arriving late folds a desk that holds a key; it never unfolds one */
    document.addEventListener('lc-providers', function () { paint(); if (held()) auth.hidden = true; });
    paint();
    /* 🔋 the asks and tokens left per unit of time, as under every panel's usage line */
    var quota = document.createElement('div');
    quota.className = 'lc-agent-quota'; quota.hidden = true;
    var showQuota = function (pid) { paintQuota(quota, cfg, pid); };
    showQuota();
    return { key: key, auth: auth, quota: quota, showQuota: showQuota, engine: function () { return resolveEngine(cfg).host; },
             open: function () { auth.hidden = false; paint(); },
             alert: function (on) { key.classList.toggle('lc-agent-key-alert', !!on);
               key.title = on ? 'Your AI keys — an engine did not answer' : 'Your AI keys'; } };
  };

  // ===== API call =====
  /* ONE attempt at ONE engine. The ladder that decides which engine, and how
     many times, is ask() below. */
  function askOnce(token, cfg, userText, engOverride) {
    var eng = engOverride || resolveEngine(cfg);
    if (!eng.base) return Promise.resolve({ error: 'No engine configured — set provider: or base_url: on this agent.' });
    var w = wireRequest(eng, cfg, userText);
    return fetch(w.url, {
      method: 'POST',
      headers: wireHeaders(eng, token),
      body: JSON.stringify(w.body)
    }).then(function(r){
      var quota = window.lcQuota ? window.lcQuota.read(eng.id, r.headers) : null;
      return r.json().then(function(data){ return { status: r.status, data: data, quota: quota }; })
        .catch(function(){ return { status: r.status, data: {}, quota: quota }; });
    }).then(function(result){
      /* 401 and 403 are NOT the same answer, and treating them alike used to
         DELETE a perfectly good key.
           401 — this credential is not valid. Pasting a fresh one IS the fix,
                 so drop the stored key and ask for another.
           403 — the credential is valid but not allowed to make THIS call: a
                 key restricted to certain websites, an API not switched on for
                 the project, a region block, a proxy answering for the host.
                 Re-pasting the same key changes nothing, so keeping it is the
                 only useful move — and the provider's own sentence says far
                 more than "rejected" ever could.
         Michel, 2026-08-05: "it asks every time after a refresh". This was it —
         one 403 at any desk wiped the key the join door had just saved. */
      if (result.status === 401) {
        return { error: 'Key rejected (401) by ' + eng.host + '. 🔑 paste a fresh ' + eng.key_name + '.', unauthorized: true };
      }
      if (result.status === 403) {
        var e403 = Array.isArray(result.data) ? result.data[0] : result.data;
        var m403 = (e403 && e403.error && e403.error.message) || '';
        return { error: '🚧 ' + eng.host + ' will not take this call — your key is kept, ' +
          'because pasting it again would not help. Usually the key is limited to ' +
          'certain websites, or the service is not switched on for it yet.' +
          (m403 ? ' The provider says: “' + m403 + '”' : '') };
      }
      if (result.status === 429) {
        /* TWO different walls answer 429 and the difference matters to a
           learner: per-minute (wait 60s, keep working) vs the DAY's free
           allowance (gone until it resets — no amount of retrying helps).
           The provider says which in its own message; relay it. */
        var e429 = Array.isArray(result.data) ? result.data[0] : result.data;
        var m429 = (e429 && e429.error && e429.error.message) || '';
        var daily = /per\s*day|daily|PerDay|quota exceeded/i.test(m429);
        /* …and a THIRD face wears the second's costume (Michel, 2026-08-28:
           "I used NO energy today!"): the free tier counts REQUESTS per
           project, and during demand spikes the provider sheds load through
           this same quota door — sometimes at a limit of zero. When OUR
           meter says this browser spent nothing today, "come back tomorrow"
           is a misdiagnosis; say what is actually known instead. Suspect,
           never retriable: the ladder must not hammer a quota wall, but a
           human is welcome to tap try-again in a moment. */
        var spent = (window.lcTokens && window.lcTokens.today()) || {};
        if (daily && !spent.asks) {
          return { error: '🔋 The provider says the day\'s free allowance is spent — but this browser spent nothing today. Usually a demand spike on the free tier, or another device using the same key. Nothing is broken; worth trying again in a few minutes.',
                   status: 429, elsewhere: true, suspectSpike: true };
        }
        /* …and the per-minute wall is often TOKENS, not questions (Michel,
           2026-10-14: "it's only the second question of the day"). Groq's
           free tier gives a model so many tokens a minute; a tutor whose
           sheet rides every ask spends most of it in one question, so the
           second one inside the minute is refused for seconds. The provider
           names the limit, the ask and the wait — say THAT, and when the
           wait is short, wait it out and ask again on our own. */
        var tpm = !daily && /tokens per minute|\bTPM\b/i.test(m429);
        if (tpm) {
          var lim = /Limit\s+(\d+)/i.exec(m429), req = /Requested\s+(\d+)/i.exec(m429);
          var wm = /try again in\s+(?:(\d+)m)?\s*([\d.]+)\s*(ms|s)\b/i.exec(m429);
          var waitMs = wm ? (+(wm[1] || 0)) * 60000 + parseFloat(wm[2]) * (wm[3].toLowerCase() === 'ms' ? 1 : 1000) : 0;
          var secs = waitMs ? Math.max(1, Math.ceil(waitMs / 1000)) : 0;
          return { error: '⏳ Not too many questions — too many words a minute: ' + eng.host +
                     '\'s free tier gives this model ' + (lim ? lim[1] + ' tokens' : 'a token budget') +
                     ' a minute, and one question carries about ' + (req ? req[1] : 'a few thousand') +
                     ' (the tutor\'s instructions included). ' +
                     (secs ? 'It refills in about ' + secs + ' s — ask again then.' : 'It refills within a minute.'),
                   status: 429, elsewhere: true,
                   retriable: !!waitMs && waitMs <= 20000, waitMs: waitMs ? waitMs + 300 : 0 };
        }
        return { error: daily
          ? '🔋 Out of free energy for today — the day\'s allowance is spent and refills on its own (around midnight US Pacific). Nothing is broken; come back tomorrow, or use a key with a paid plan.'
          : '⏳ Too many questions too fast (per-minute limit). Wait about a minute and ask again — this one refills by itself.',
          status: 429,
          /* a wall on THIS key says nothing about another provider's quota —
             worth another engine, never worth an immediate retry here */
          elsewhere: true };
      }
      if (result.status >= 400) {
        /* Google wraps errors in an ARRAY ([{error:{…}}]); OpenAI-style
           bodies don't — read both, or the learner sees a bare status
           code instead of the provider's own sentence */
        var eobj = Array.isArray(result.data) ? result.data[0] : result.data;
        var msg = (eobj && eobj.error && eobj.error.message) || ('HTTP ' + result.status);
        /* 402 = this engine wants money for that model. Nothing to buy on a
           free ring: another engine on the ring answers without credits. */
        if (result.status === 402) msg = '💸 This engine wants credits for that model — ' + msg +
          '. Nothing to buy: a free engine on the ring (Groq, 🔑) answers without them';
        return { error: msg + ' (HTTP ' + result.status + ' from ' + eng.host + ')',
                 status: result.status,
                 elsewhere: result.status === 402,
                 /* 500/502/503/504 = the service wobbled, not the request:
                    the same call a moment later usually works */
                 retriable: result.status >= 500 };
      }
      var ans = wireAnswer(result.data);
      if (!ans) return { error: 'Empty response from API.' };
      /* Claude may decline (stop_reason refusal): an answer, not weather */
      if (ans.refused) return { error: '🙅 ' + eng.name + ' declined to answer this one (refusal). Rephrase the request, or let another engine take it.' };
      var text = ans.text;
      /* ran out of allowance mid-thought: say so rather than pass a
         fragment off as the answer.
         Three fields, because showing a half answer and FILING one are
         different decisions: `text` is what a reader should see (notice
         included), `clean` is the model's own words without it, and
         `truncated` lets a caller refuse to persist the fragment. Before
         this the notice was only prose inside text — so the guide's 📌 kept
         a half sentence, and the ⚠️ line with it, into the page (2026-08-07). */
      var truncated = ans.truncated;
      var clean = text;
      if (truncated) text = (text ? text + '\n\n' : '') + TRUNCATED_NOTE;
      return { text: text, clean: clean, truncated: truncated,
               usage: ans.usage,
               quota: result.quota || null,
               /* WHO ANSWERED (Michel, 2026-09-19): agents are not
                  deterministic and engines change hands — two verdicts
                  from two engines are not a difference of sheets. The
                  provider's own model name when it says one, else the
                  one we asked for. */
               engine: { pid: eng.id, name: eng.name, model: ans.model || eng.model } };
    }).catch(function(err){
      /* fetch rejected → no HTTP answer reached the page. Usually the ROAD
         (ad-blocker, VPN, firewall) — but some providers answer errors
         without CORS headers, so a rejected key can also land here dressed
         as a network failure. Name both faces. */
      /* YOUR OWN ENGINE fails for its own two reasons, never an ad-blocker:
         a plain http address from an https page (Safari always blocks it),
         or a server that does not let this site in (CORS). Say those
         (Michel, 2026-12-25: "Load failed" under his Mac's row). */
      if (PROVIDERS[eng.id] && PROVIDERS[eng.id].own) {
        var origin = (location && location.origin) || 'this site';
        var http = ownIsPlainHttp(PROVIDERS[eng.id].base) && location.protocol === 'https:';
        return { error: "Couldn't reach " + eng.name + " (" + eng.host + "). " +
          (http ? "This page is https and " + eng.name + " is plain http: Safari always blocks that call; Chrome lets it through once you allow insecure content for this site (the icon left of the address → Site settings → Insecure content → Allow). An https address for the server avoids it. " : "") +
          "The server must also let " + origin + " in: answer the browser's check (OPTIONS) with Access-Control-Allow-Origin: " + origin +
          " and allow the authorization and content-type headers. " +
          "(" + (err.message || String(err)) + ")",
          retriable: true };
      }
      return { error: "Couldn't reach " + eng.host + " — no answer got through. " +
        "Often an ad-blocker, VPN or firewall on the road; if your network is fine, " +
        "the key itself may be stale or wrong (🔑 paste a fresh " + eng.key_name + "). " +
        "(" + (err.message || String(err)) + ")",
        retriable: true };
    });
  }

  /* ── The ladder: retry, then another engine that already has a key ──────
     "This model is currently experiencing high demand… (HTTP 503)" landed in
     front of a class often enough to be the lesson (Michel, 2026-08-19). A
     spike lasts seconds, so the cheapest fix is to ask again — the same fix
     the publish button learned on 2026-08-06: a retry the learner has to
     invent is a retry the button should have made.

     Then, and only then, another provider. The chain is the keys the learner
     ALREADY HOLDS, never the providers that exist: falling back to a service
     they have never signed up for replaces a 503 with a demand for a second
     account mid-lesson. An author may name the order (fallback: openrouter);
     otherwise it is whatever is on the keyring.

     What never cascades: 401 (this key is wrong — spraying it at three
     services helps nobody) and 403 (the key is fine, this call is not
     allowed). Those are answers, not weather. */
  function heldFallbacks(cfg, primaryId) {
    var named = String(cfg.fallback || '').split(',')
      .map(function (x) { return x.trim(); }).filter(Boolean);
    var ids = named.length ? named : Object.keys(PROVIDERS);
    return ids.filter(function (id) {
      var pv = PROVIDERS[id];
      return id !== primaryId && pv && pv.base && getSharedToken(id);
    });
  }
  function pause(ms) { return new Promise(function (r) { setTimeout(r, ms); }); }

  /* CONSENT BEFORE SPENDING (Michel, 2026-08-19: "who might be paying?").
     Retrying the same engine spends nothing new — same key, same plan, and
     the reader already chose it. Switching engines can spend someone's
     money, so it is asked, once per sitting per engine, and remembered for
     that sitting only. A desk with nowhere to ask (the docked guide) simply
     does not switch: silence is the safe answer when nobody can consent. */
  function fallbackAllowed(id) {
    try { return sessionStorage.getItem('lc_ai_fallback_ok_' + id) === '1'; }
    catch (e) { return false; }
  }
  function rememberFallback(id) {
    try { sessionStorage.setItem('lc_ai_fallback_ok_' + id, '1'); } catch (e) {}
  }

  function ask(token, cfg, userText, askConsent) {
    var primary = resolveEngine(cfg);
    /* ONE silent retry, then the next engine (Michel, 2026-09-19: "Gemini
       is slow and often busy"). Two retries with pauses were six seconds of
       nothing before the ring even offered Groq; a demand spike that
       outlives 1.5 s outlives 5.5 s too, and a learner holding two keys
       should wait for the second engine, not for the first to feel better. */
    var RETRY_MS = [1500];

    function tryEngine(eng, key, retries, healed, unremembered) {
      return askOnce(key, cfg, userText, eng).then(function (res) {
        if (!res.error) return res;
        /* A REMEMBERED MODEL THAT FAILS IS FORGOTTEN FIRST (2026-10-07): the
           memory is this device's, from a healing weeks ago — the ring's
           preset is the author's word, and it may be back. Then the 404
           path below may heal again, from a clean slate. */
        var preset = (PROVIDERS[eng.id] || {}).model;
        if ((res.status === 404 || res.status === 402) && !unremembered && preset &&
            eng.model !== preset && rememberedModel(eng.id) === eng.model) {
          var old = eng.model;
          forgetModel(eng.id);
          eng.model = preset;
          return tryEngine(eng, key, retries, healed, true).then(function (r2) {
            if (!r2.error) r2.healed = eng.host + ': ' + old + ' is no longer served for free; back to ' + eng.model;
            return r2;
          });
        }
        /* "no such model": heal once — the engine names what it serves. Some
           engines say it with a 400 whose words name the model as retired or
           out of reach (Michel, 2026-10-23, the crew on his phone: "The model
           `llama-3…` … not accessible") — the same healing */
        var modelGone = res.status === 404 || (res.status === 400 && /model/i.test(res.error || '') &&
          /decommission|not found|does not exist|not accessible|no access|not available/i.test(res.error || ''));
        if (modelGone && !healed) {
          return discoverModel(eng, key).then(function (found) {
            if (!found) return res;
            var was = eng.model;
            eng.model = found;
            rememberModel(eng.id, found);
            return tryEngine(eng, key, retries, true, unremembered).then(function (r2) {
              if (!r2.error) r2.healed = eng.host + ': ' + was + ' is gone; using ' + found + ' (remembered on this device)';
              else r2.error = r2.error + ' — after ' + was + ' was gone and ' + found + ' was tried instead';
              return r2;
            });
          });
        }
        if (!res.retriable || !retries.length) return res;
        /* a wall that names its own wait (tokens a minute) is waited out
           exactly, not guessed at */
        return pause(res.waitMs || retries[0]).then(function () {
          return tryEngine(eng, key, retries.slice(1), healed, unremembered);
        });
      });
    }

    return tryEngine(primary, token, RETRY_MS.slice()).then(function (res) {
      if (!res.error) return res;
      /* the key is the problem, or the request is: no other engine helps */
      if (res.unauthorized || res.status === 403 || res.status === 400) return res;
      if (!res.retriable && !res.elsewhere) return res;
      var chain = heldFallbacks(cfg, primary.id);
      if (!chain.length) return res;
      /* EVERY ENGINE'S OWN WORD. When the fallback failed too, the desk
         moved on in silence and the final red line quoted Gemini alone —
         Michel (2026-09-16) could not tell whether OpenRouter and Groq had
         been asked, let alone what they said. The trail rides the failure:
         one line per engine, its host and its sentence, or "not asked". */
      var trail = [primary.host + ': ' + res.error];

      function next(i) {
        if (i >= chain.length) {                  /* the first failure is the honest one */
          if (trail.length > 1) res.trail = trail;
          return Promise.resolve(res);
        }
        var id = chain[i];
        /* exact: the ladder picked this engine on purpose — the ring's ★
           must not fold it back into the engine that just failed */
        var eng = resolveEngine({ provider: id, model: cfg.model_fallback || '', exact: true });
        var consent = fallbackAllowed(id)
          ? Promise.resolve(true)
          : (askConsent ? Promise.resolve(askConsent(eng, res)) : Promise.resolve(false));
        return consent.then(function (ok) {
          if (!ok) { trail.push(eng.host + ': not asked — you said wait'); return next(i + 1); }
          rememberFallback(id);
          return run();
        });

        function run() {
        return tryEngine(eng, getSharedToken(id), []).then(function (r2) {
          if (r2.error) { trail.push(eng.host + ': ' + r2.error); return next(i + 1); }
          /* the reader is told WHO answered when it is not the first choice —
             the same honesty as the guide naming whose Doc is speaking. The
             note rides `via`, never the text: a notice folded into the answer
             gets kept into the page (the 📌 lesson of 2026-08-07). */
          r2.via = eng.host;
          return r2;
        });
        }
      }
      return next(0);
    });
  }

  // ===== wire one panel =====
  function wirePanel(panel, cfg, boundId, boundExpr) {
    var totalTokens = 0;
    /* A pad's tools="avatar:<id>" (Michel, 2026-11-08) moves this panel under
       the pad and, if the designer left it unbound, binds it to the pad: the
       closures below read boundId, so one assignment is the whole rewire. */
    panel._lcBind = function (id) {
      if (boundId || boundExpr || !id) return false;
      boundId = String(id);
      var head = panel.querySelector('.lc-agent-head'), key = panel.querySelector('.lc-agent-key');
      if (head && !panel.querySelector('.lc-agent-bound')) {
        var lbl = document.createElement('span'); lbl.className = 'lc-agent-bound';
        lbl.innerHTML = 'linked to <code>#' + escapeHtml(boundId) + '</code>';
        head.insertBefore(lbl, key || null);
      }
      panel.setAttribute('data-lc-bound', boundId);
      return true;
    };
    var authForm = panel.querySelector('.lc-agent-auth');
    var body = panel.querySelector('.lc-agent-body');
    var askForm = panel.querySelector('.lc-agent-ask');
    var prompt = panel.querySelector('.lc-agent-prompt');
    /* THE SUGGESTED QUESTIONS ARE ONE KEY OR ONE TAP AWAY (Michel,
       2026-10-31: "propose the default question with a tab or a tap"; then
       "several chips suggested as potential prompts"). prompts: lists the
       learner's lines — each a chip under the box; Tab in the empty box takes
       the first. TWO KNOBS, TWO VOICES (Michel, 2026-11-08, Bill on Module
       06 · 01: the chip read "Which part do you want? Say what it should do."
       — "the default chip offers the learner to ask the avatar to react as a
       learner"): the placeholder is the agent's hint in the empty box, its
       own voice, and is never a chip; only prompts: speak for the learner. */
    var asks = Array.isArray(cfg.prompts) ? cfg.prompts.map(String)
             : (typeof cfg.prompts === 'string' && cfg.prompts.trim() ? cfg.prompts.split('|').map(function (s) { return s.trim(); }) : []);
    asks = asks.filter(Boolean);
    if (prompt && askForm && asks.length) {
      var chipRow = document.createElement('div');
      chipRow.className = 'lc-agent-suggests';
      asks.forEach(function (q) {
        var chip = document.createElement('button');
        chip.type = 'button';
        chip.className = 'lc-agent-suggest';
        chip.textContent = '💬 ' + q;
        chip.title = 'Use this question';
        chip.addEventListener('click', function () { prompt.value = q; prompt.focus(); });
        chipRow.appendChild(chip);
      });
      askForm.parentNode.insertBefore(chipRow, askForm.nextSibling);
      prompt.addEventListener('keydown', function (e) {
        if (e.key === 'Tab' && !e.shiftKey && !prompt.value.trim()) { prompt.value = asks[0]; e.preventDefault(); }
      });
      /* THE CHIPS STAY (Michel, 2026-10-31: "the suggestions should remain
         available even after asks, so students can ask them again") */
    }
    var sendBtn = panel.querySelector('.lc-agent-send');
    var status = panel.querySelector('.lc-agent-status');
    var response = panel.querySelector('.lc-agent-response');
    var usage = panel.querySelector('.lc-agent-usage');
    var keyBtn = panel.querySelector('.lc-agent-key');
    var authMsg = panel.querySelector('.lc-agent-authmsg');
    /* 🔋 what is left on this engine, and when it refills — under the usage line */
    var quotaEl = document.createElement('div');
    quotaEl.className = 'lc-agent-quota';
    quotaEl.hidden = true;
    usage.parentNode.insertBefore(quotaEl, usage.nextSibling);
    function showQuota(pid) { paintQuota(quotaEl, cfg, pid); }
    showQuota();

    /* ===== 🎯 TODO-DRIVEN (Michel, 2026-10-06) =============================
       No list of tasks in the tutor: the student asks in their own words,
       and the program's "# TODO" lines ride along with the code (named as
       such, see buildAugmentedPrompt) so the tutor scans them. When the
       reply's fence OPENS with one of those TODO lines quoted exactly, the
       piece under it — a line or two, with new TODOs for what remains — is
       offered: "⬇ Add under «that TODO»", inserted below it with its
       indentation. Nothing of the student's is ever deleted or replaced. */
    var TODO_RE = /^(\s*)(?:#\s*TODO\b[:\s-]*|-\s\[ \]\s*)(.*)$/i;   /* # TODO in a program, - [ ] on a page */
    function todoLines(text) {
      var out = [];
      String(text || '').split('\n').forEach(function (line, i) {
        var m = line.match(TODO_RE);
        if (m) out.push({ line: i, indent: m[1], text: m[2].trim() || '(unnamed)' });
      });
      return out;
    }
    /* THE EXAMPLE IS ONE FENCE, INNER FENCES INCLUDED (Michel, 2026-10-09,
       the builder on the phone: its piece held a sql fence, the example
       came out empty and the leftovers leaked into the question). The fence
       opens on the first run of backticks and closes on the LAST line that
       is a run at least as long — so a markdown piece may carry a dataset,
       a query or a handler fence of its own. */
    function fenceOf(t) {
      t = String(t || '');
      var m = /(^|\n)(`{3,})([^\n]*)\n/.exec(t);
      if (!m) return null;
      var start = m.index + m[1].length, bodyStart = m.index + m[0].length, run = m[2].length;
      var re = new RegExp('\\n(`{' + run + ',})[ \\t]*(?=\\n|$)', 'g'), last = -1, lastEnd = -1, mm;
      re.lastIndex = bodyStart - 1;
      while ((mm = re.exec(t))) { last = mm.index; lastEnd = mm.index + mm[0].length; }
      var inner = last >= 0 ? t.slice(bodyStart, last) : t.slice(bodyStart);
      return { all: t.slice(start, last >= 0 ? lastEnd : t.length), inner: inner, info: m[3].trim() };
    }
    /* THE LINES BETWEEN TWO MARKERS (Michel, 2026-10-09, third phone test:
       the model mangled its own fence twice — four backticks, then a
       decoration turned into a fence). The builder writes the lines
       between a line `>>>` and a line `<<<`: nothing for markdown to
       misread, braces and inner fences included. A fence still works, for
       Ari and for a model that forgets. */
    function linesBlock(text) {
      var t = String(text || '');
      var m = /(^|\n)>>>[^\n]*\n([\s\S]*?)(?:\n<<<[^\n]*(?=\n|$)|(?![\s\S]))/.exec(t);
      if (!m) return null;
      var start = m.index + m[1].length;
      return { all: t.slice(start, m.index + m[0].length), inner: m[2], info: '' };
    }
    function pieceOf(text) { return linesBlock(text) || fenceOf(text); }
    function firstFence(text) {
      var f = pieceOf(text);
      return f ? f.inner.replace(/\s+$/, '') : null;
    }
    /* THREE AREAS (Michel, 2026-10-06): a tutor's answer is a direction, a
       question back, and an example — each in its own area, the example
       with its ⬇ Add button. The sheet asks for 🧭 and ❓ markers; without
       them, the prose is the direction and a trailing question is the
       question. The first fence is the example. */
    function tutorParts(text) {
      var t = String(text || '');
      var fence = pieceOf(t);
      var prose = (fence ? t.replace(fence.all, '') : t).trim();
      var direction = [], question = [];
      /* a model often writes the markers as headings ("## 🧭 Direction",
         "**Example**"): the heading is the area's own label, so it goes */
      var LABEL = /^\s*(?:#{1,6}\s*|\*\*)?\s*(?:🧭|❓|🧩)?\s*(?:Direction|Question back|Question|Example|Your turn)\s*:?\s*(?:\*\*)?\s*$/i;
      /* …or INLINE, the label leading its own sentence: "**Direction** –
         Put…", "Question back: What…" (Michel, 2026-10-26: "why are those
         stars after Direction and Question back?" — the opening ** went with
         the label, the closing ** stayed). The label goes, the sentence
         lands in its area; an inline Example label just goes. */
      var INLINE = /^\s*(?:#{1,6}\s*)?(?:(?:🧭|❓|🧩)?\s*\*\*\s*(?:🧭|❓|🧩)?\s*(Direction|Question back|Question|Example|Your turn)\s*:?\s*\*\*\s*[:–—-]?|(?:🧭|❓|🧩)?\s*(Direction|Question back|Question|Example|Your turn)\s*[:–—-])\s*(?=\S)/i;
      prose.split('\n').forEach(function (l) {
        if (LABEL.test(l)) { if (/❓|Question/i.test(l)) question.push(''); return; }
        var im = INLINE.exec(l);
        if (im) {
          var kind = (im[1] || im[2]).toLowerCase(), rest = l.slice(im[0].length);
          if (kind.indexOf('question') === 0) { question.push(rest); return; }
          if (kind === 'direction') { direction.push(rest); return; }
          l = rest;
        }
        var bare = l.replace(/^\s*(?:#{1,6}\s*|\*\*\s*)?/, '');
        if (/^❓/.test(bare)) question.push(bare.replace(/^❓\s*/, ''));
        else if (question.length && l.trim() && !/^🧭/.test(bare)) question.push(l);
        else direction.push(bare.replace(/^🧭\s*/, ''));
      });
      /* a bold the model opened and never closed (or whose other half went
         with a label) would print as stars: an odd ** count loses its stray */
      function unstar(x) {
        if ((x.match(/\*\*/g) || []).length % 2 === 0) return x;
        if (/^\s*\*\*/.test(x)) return x.replace(/^\s*\*\*\s*/, '');
        var i = x.lastIndexOf('**');
        return (x.slice(0, i) + x.slice(i + 2)).trim();
      }
      var d = unstar(direction.join('\n').trim()), q = unstar(question.join('\n').trim());
      if (!q) {
        var m = d.match(/(?:^|\n)([^\n]*\?)\s*$/);
        if (m) { q = m[1].trim(); d = d.slice(0, d.length - m[0].length).trim(); }
      }
      return { direction: d, question: q, example: fence ? fence.all : '', lines: fence ? fence.inner.replace(/\s+$/, '') : '' };
    }
    /* part: <key> → the catalogue's lines, verbatim, between >>> and <<< —
       the bubble and ⬇ Add then work as for any reply. The module the part
       was learned in rides the direction; an unknown key says "not yet". */
    function expandParts(text) {
      var cat = cfg._catalogue;
      if (!cat) return text;
      var t = String(text || ''), m = /(^|\n)\s*parts?\s*:\s*([^\n]+)/i.exec(t);
      if (!m) return t;
      var keys = m[2].split(/[\s,;]+/).map(function (k) { return k.trim().toLowerCase(); }).filter(Boolean);
      var lines = [], learned = [], unknown = [];
      keys.forEach(function (k) {
        if (k === 'none') return;
        var e = cat[k];
        if (!e || !e.lines) { unknown.push(k); return; }
        lines.push(String(e.lines).replace(/\s+$/, ''));
        if (e.module && learned.indexOf(e.module) < 0) learned.push(e.module);
      });
      var prose = t.slice(0, m.index) + t.slice(m.index + m[0].length);
      var head = [];
      if (learned.length) head.push('📚 Learned in ' + learned.join(' · ') + '.');
      if (unknown.length) head.push('«' + unknown.join('», «') + '» is not a part the course has yet.');
      var out = (head.length ? head.join(' ') + '\n' : '') + prose.trim();
      if (lines.length) out += '\n\n>>>\n' + lines.join('\n\n') + '\n<<<';
      return out;
    }
    function renderTutor(text) {
      var t = String(text || ''), cut = t.indexOf(TRUNCATED_NOTE) >= 0;
      if (cut) t = t.replace(TRUNCATED_NOTE, '').replace(/\s+$/, '');
      var parts = tutorParts(t);
      var html = '';
      if (parts.direction) html += '<div class="lc-agent-direction"><span class="lc-agent-area-label">🧭 direction</span>' + renderMarkdown(parts.direction) + '</div>';
      if (parts.question) html += '<div class="lc-agent-question"><span class="lc-agent-area-label">❓ your turn</span>' + renderMarkdown(parts.question) + '</div>';
      /* the lines are drawn as they are — a markdown piece may hold a fence of
         its own, which no bubble renderer should try to read (2026-10-09) */
      if (parts.example && !cfg._onResponse) html += '<div class="lc-agent-example"><span class="lc-agent-area-label">🧩 the lines — ⬇ puts them on your page</span><pre><code>' + escapeHtml(parts.lines) + '</code></pre></div>';
      if (cut) html += '<div class="lc-agent-cut">' + renderMarkdown(TRUNCATED_NOTE) + '</div>';
      return html || renderMarkdown(text);
    }
    /* the answer, cut in its areas, handed to the author's on_response lines */
    function runOnResponse(text) {
      var parts = tutorParts(expandParts(text));
      panel._lcResponse = { text: String(text || ''), direction: parts.direction || '',
                            question: parts.question || '', example: parts.lines || '' };
      var lcId = panel.getAttribute('data-lc-id') || '';
      var preamble = (document.getElementById('lc-steps-preamble') || {}).textContent || '';
      var head = preamble + '\nagent = _wrap(js.window.document.querySelector("[data-lc-id=\'' + lcId + '\']"))\n';
      var mpP = window._lcMpReady || (window.lcMpy ? (window._lcMpReady = window.lcMpy()) : null);
      if (!mpP) return;
      mpP.then(function (mp) {
        var run = mp.runPython || mp.exec || mp.pyexec || mp.run;
        try {
          run.call(mp, head + cfg._onResponse + '\n');
          if (window.lcWarn) window.lcWarn(panel, '');
          panel.setAttribute('data-lc-responded', String((parseInt(panel.getAttribute('data-lc-responded'), 10) || 0) + 1));
        } catch (e) {
          console.error('[lc-agent on_response]', e);
          if (window.lcWarn) window.lcWarn(panel, 'This agent\'s on_response lines failed: ' +
            (window.lcPyError ? window.lcPyError(e, head.split('\n').length - 1) : (e.message || e)));
        }
        try { document.dispatchEvent(new CustomEvent('lc-model-changed', { detail: { source: 'on_response' } })); } catch (e2) {}
      });
    }
    function offerPiece(text) {
      var fence = firstFence(text);
      if (fence == null || !fence.trim()) return;
      var lines = fence.split('\n');
      while (lines.length && !lines[0].trim()) lines.shift();
      var head = lines.length ? lines[0].match(TODO_RE) : null;
      var target = null, piece = lines;
      if (head) {
        var code0 = getBoundCode(boundId) || '';
        var want = head[2].trim();
        todoLines(code0).forEach(function (t) { if (!target && t.text === want) target = t; });
        if (target) piece = lines.slice(1);           /* the quoted TODO stays the student's */
      }
      while (piece.length && !piece[piece.length - 1].trim()) piece.pop();
      if (!piece.length) return;
      /* the piece keeps its own shape, re-based on the TODO's indentation */
      var common = null;
      piece.forEach(function (l) {
        if (!l.trim()) return;
        var ind = l.match(/^\s*/)[0].length;
        common = common == null ? ind : Math.min(common, ind);
      });
      common = common || 0;
      /* WHERE IT GOES (Michel, 2026-10-06): where the student put the cursor —
         a selection is replaced, a caret gets the piece after its line, with
         that line's indentation. No cursor placed yet: under the TODO the
         piece quotes, else at the end. The label says which, before the click. */
      var runner = findRunner(boundId), ta = runner && runner.querySelector('.lc-pyrun-code');
      if (ta && !ta._lcCaretWatched) {
        ta._lcCaretWatched = true;
        ['click', 'keyup', 'select', 'focus'].forEach(function (ev) { ta.addEventListener(ev, function () { ta._lcCaretSeen = true; }); });
      }
      function placement() {
        if (ta && ta._lcCaretSeen) {
          var a = ta.selectionStart, b = ta.selectionEnd;
          if (b > a) return { mode: 'replace', a: a, b: b, label: '⇄ Replace the selection in #' + escapeHtml(boundId) };
          return { mode: 'caret', a: a, label: '⬇ Add at the cursor in #' + escapeHtml(boundId) };
        }
        if (target) return { mode: 'todo', label: '⬇ Add to #' + escapeHtml(boundId) + ' under «' + escapeHtml(target.text) + '»' };
        return { mode: 'end', label: '⬇ Add to #' + escapeHtml(boundId) + ' at the end' };
      }
      var bar = document.createElement('div');
      bar.className = 'lc-agent-apply-bar';
      var btn = document.createElement('button');
      btn.className = 'lc-agent-add-todos'; btn.type = 'button';
      var hint = document.createElement('span'); hint.className = 'lc-agent-note';
      hint.textContent = 'put the cursor where it goes, or select what it replaces — nothing else of yours changes';
      bar.appendChild(btn); bar.appendChild(document.createTextNode(' ')); bar.appendChild(hint);
      function relabel() { btn.textContent = placement().label; }
      relabel();
      if (ta) ['click', 'keyup', 'select', 'focus', 'blur'].forEach(function (ev) { ta.addEventListener(ev, relabel); });
      (response.querySelector('.lc-agent-example') || response).appendChild(bar);
      function reindented(indent) { return piece.map(function (l) { return l.trim() ? indent + l.slice(common) : ''; }); }
      btn.addEventListener('click', function () {
        var code = getBoundCode(boundId);
        if (code == null) return;
        var pl = placement(), all = code.split('\n'), out;
        if (pl.mode === 'replace') {
          var before = code.slice(0, pl.a), after = code.slice(pl.b);
          var lineStart = before.lastIndexOf('\n') + 1;
          var indent = (before.slice(lineStart).match(/^\s*/) || [''])[0];
          out = before.slice(0, lineStart) + reindented(indent).join('\n') + after;
        } else if (pl.mode === 'caret') {
          var head = code.slice(0, pl.a), lineEnd = code.indexOf('\n', pl.a);
          if (lineEnd < 0) lineEnd = code.length;
          var ls = head.lastIndexOf('\n') + 1;
          var ind = (code.slice(ls, lineEnd).match(/^\s*/) || [''])[0];
          out = code.slice(0, lineEnd) + '\n' + reindented(ind).join('\n') + code.slice(lineEnd);
        } else {
          var at = all.length, ind2 = '';
          if (pl.mode === 'todo') {
            for (var i = 0; i < all.length; i++) {
              var m = all[i].match(TODO_RE);
              if (m && m[2].trim() === target.text) { at = i + 1; ind2 = m[1]; break; }
            }
          }
          Array.prototype.splice.apply(all, [at, 0].concat(reindented(ind2)));
          out = all.join('\n');
        }
        if (!setBoundCode(boundId, out)) return;
        bar.innerHTML = '<span style="color:#2e7d32; font-weight:600">✓ ' + (pl.mode === 'replace' ? 'Replaced' : 'Added') + ' — now make it yours</span>';
      });
    }

    /* the engine is whoever the ring names NOW — it moves when a key is
       pasted, forgotten or starred, on this desk or any other */
    function engineId() { return resolveEngine(cfg).id; }
    function myToken() { return getSharedToken(engineId()); }
    /* THE PANEL OFFERS ITS HANDS TO THE PROOF RUNTIME. A scenario that asks
       the agent and reads the answer in the same breath cannot wait for a
       fetch: the runtime builds the exact request this panel would send
       (request), sends it synchronously, and files the reply where the
       panel would (record) — same box, same ledger, same provenance.
       (Michel, 2026-10-01: Disturb Your Agent — ask, then assert.) */
    panel.setAttribute('data-bound-expr', boundExpr || '');
    /* an agent never asked still answers {= eve.last } — with nothing */
    if (!panel.getAttribute('data-lc-value')) panel.setAttribute('data-lc-value', JSON.stringify({ last: '', asked: 0 }));
    panel._lcAgent = {
      request: function (userText) { return agentRequest(cfg, userText); },
      record: function (question, text) {
        response.innerHTML =
          '<div class="lc-agent-msg-user">' + escapeHtml(question) + '</div>' +
          '<div class="lc-agent-msg-bot">' + renderMarkdown(text) + '</div>';
        var logEl = panel.querySelector('.lc-agent-log');
        if (logEl) {
          var entry = document.createElement('div');
          entry.className = 'lc-agent-log-entry';
          entry.textContent = text;
          logEl.appendChild(entry);
        }
      }
    };
    function sayOnForm(why) {
      if (!authMsg) return;
      authMsg.textContent = why || '';
      authMsg.hidden = !why;
    }
    function showChat() { authForm.hidden = true; body.hidden = false; sayOnForm(''); }
    function showAuth(why) { paintRing(panel, cfg); authForm.hidden = false; body.hidden = true; sayOnForm(why || restingLine()); }

    // Initial state from the ring: any held key opens the desk
    paintRing(panel, cfg);
    if (myToken()) showChat(); else showAuth();
    document.addEventListener('lc-providers', function () { paintRing(panel, cfg); });

    // React to any desk changing any key: the ring repaints, the door follows
    onSharedTokenChange(function(pid, v, why, stay){
      paintRing(panel, cfg);
      /* a key (de)activated: the ring stays open under the hand, and the
         last answer stays on the page */
      if (stay) {
        if (myToken()) { body.hidden = false; sayOnForm(''); } else showAuth();
        return;
      }
      /* the reason rides along, because this repaint is what used to erase it */
      if (myToken()) { if (authForm.hidden === false && !why) showChat(); }
      else { response.innerHTML = ''; status.innerHTML = ''; showAuth(why); }
      if (v && !why && pid === engineId()) showChat();
    });

    /* 🔑 opens the ring — add a second engine, star one, forget one */
    keyBtn.addEventListener('click', function(){
      if (authForm.hidden) { paintRing(panel, cfg); authForm.hidden = false; }
      else if (myToken()) authForm.hidden = true;
    });

    /* ⤵ FOLLOW-UP (Michel, 2026-10-06): a desk is single-shot, so a
       sub-question ("and how do I iterate?") lost its context. The learner
       presses ⤵ on an answer: that question and that answer travel with the
       next one, once, as part of the learner's text. A chip above the box
       says so, with an × to drop it. */
    var followup = null, followupNote = null;
    function dropFollowup() {
      followup = null;
      if (followupNote && followupNote.parentNode) followupNote.parentNode.removeChild(followupNote);
      followupNote = null;
    }
    function armFollowup(q, a) {
      dropFollowup();
      followup = { q: q, a: a };
      followupNote = document.createElement('div');
      followupNote.className = 'lc-agent-followup-note';
      followupNote.innerHTML = '↳ following up on «' + escapeHtml(q.length > 60 ? q.slice(0, 57) + '…' : q) + '» — that answer travels with your next question' +
        '<button type="button" title="Drop the follow-up">×</button>';
      followupNote.querySelector('button').addEventListener('click', dropFollowup);
      askForm.parentNode.insertBefore(followupNote, askForm);
      prompt.placeholder = 'Your follow-up — then press Ask';
      prompt.focus();
    }
    askForm.addEventListener('submit', function(e){
      e.preventDefault();
      var question = (prompt.value || '').trim();
      if (!myToken() || !question) return;
      var userText = followup
        ? 'Earlier I asked: ' + followup.q + '\n\nYou answered:\n' + followup.a + '\n\nNow I ask: ' + question
        : question;
      dropFollowup();
      if (window.lcDid) window.lcDid.mark(panel.getAttribute('data-lc-id') || '', 'ask');
      sendBtn.disabled = true;
      sendBtn.textContent = '… thinking';
      status.innerHTML = '';
      var shown = response.innerHTML;
      response.innerHTML = '';

      /* expression binding evaluates NOW — the model reads the document
         as it stands at Ask time, not as it was on page load */
      var promptP = (boundExpr && window.lcCellEval)
        ? window.lcCellEval(boundExpr).then(function (v) {
            return 'The document under review:\n\n```\n' + String(v) + '\n```\n\nThe request:\n\n' + userText;
          }).catch(function () { return userText; })
        : Promise.resolve(buildAugmentedPrompt(boundId, userText, cfg.proof));

      promptP.then(function (fullPrompt) {
        /* THE VERDICT HOLDS WHILE NOTHING CHANGED (the struggle read,
           2026-10-26: 31 of the cohort's 38 verbatim re-asks hit Module 03's
           reviewer — pulled like a slot machine, DRIFT after DRIFT). The same
           words over the same document are not a new question: no call, no
           credit spent, the last answer stays, one line says why. Change the
           page or the question, and it asks. */
        var fp = fingerprint(fullPrompt);
        if (panel._lcLastAsk && panel._lcLastAsk === fp) {
          sendBtn.disabled = false;
          sendBtn.textContent = '▶ Ask';
          response.innerHTML = shown;
          status.innerHTML = '<span class="lc-agent-note lc-agent-held">✋ Nothing changed since my last read — same question, same page. Change something, then ask again.</span>';
          return null;
        }
        return ask(myToken(), cfg, fullPrompt, function (eng, failure) {
          /* the offer, in the desk itself: one sentence about who is busy,
             one button naming who would answer and on whose key */
          return new Promise(function (resolve) {
            status.innerHTML =
              '<span class="lc-agent-note">⏳ ' + escapeHtml(failure.error || 'That engine is busy.') +
              '<br>Ask <b>' + escapeHtml(eng.host) + '</b> instead? It runs on your ' +
              escapeHtml(eng.key_name) + ' — your plan there, your spending.</span> ' +
              '<button type="button" class="lc-agent-fallback-yes">Use ' + escapeHtml(eng.host) + '</button> ' +
              '<button type="button" class="lc-agent-fallback-no">No, wait</button>';
            var yes = status.querySelector('.lc-agent-fallback-yes');
            var no  = status.querySelector('.lc-agent-fallback-no');
            yes.addEventListener('click', function () { status.innerHTML = ''; resolve(true); });
            no.addEventListener('click', function () { resolve(false); });
          });
        }).then(function (r) { if (r && !r.error) panel._lcLastAsk = fp; return r; });
      }).then(function(result){
        if (!result) return;                      /* the verdict held */
        sendBtn.disabled = false;
        sendBtn.textContent = '▶ Ask';
        if (result.error) {
          status.innerHTML = '<span class="lc-agent-err">⚠ ' + escapeHtml(result.error) + '</span>' +
            (result.trail && result.trail.length
              ? '<div class="lc-agent-note lc-agent-trail">The ring was tried, engine by engine:<br>' +
                result.trail.map(function (l) { return '· ' + escapeHtml(l); }).join('<br>') + '</div>'
              : '');
          /* carry the reason INTO the clear — the auth wall this triggers
             hides the status line we just wrote */
          if (result.unauthorized) setSharedToken(engineId(), null, result.error);
          return;
        }
        /* a fallback engine answered: say which, in the status line and not
           in the answer — the log below keeps the model's own words only */
        status.innerHTML = (result.via
          ? '<span class="lc-agent-note">↩︎ ' + escapeHtml(result.via) +
            ' answered — your first engine was busy.</span>'
          : '') + (result.healed
          ? '<div class="lc-agent-note lc-agent-healed">🩹 ' + escapeHtml(result.healed) + '</div>'
          : '');
        /* who said what, at a glance — and ↩ puts the question back in the
           box, so a learner who changed something can ask the same thing
           again without retyping it (Michel, 2026-10-03) */
        response.innerHTML =
          '<div class="lc-agent-msg-user">💬 ' + escapeHtml(question) +
            ' <button type="button" class="lc-agent-again" title="Put this question back in the box">↩</button>' +
            ' <button type="button" class="lc-agent-followup" title="Ask a follow-up — this question and its answer travel with the next one">⤵</button></div>' +
          (cfg.todos
            ? '<div class="lc-agent-msg-bot lc-agent-tutor">' + escapeHtml(cfg.icon || '🤖') + ' ' + renderTutor(expandParts(result.text)) + '</div>'
            : '<div class="lc-agent-msg-bot">' + escapeHtml(cfg.icon || '🤖') + ' ' + renderMarkdown(result.text) + '</div>');
        var againBtn = response.querySelector('.lc-agent-again');
        if (againBtn) againBtn.addEventListener('click', function () {
          var pe = panel.querySelector('.lc-agent-prompt');
          if (pe) { pe.value = question; pe.focus(); }
        });
        var fuBtn = response.querySelector('.lc-agent-followup');
        if (fuBtn) fuBtn.addEventListener('click', function () { armFollowup(question, String(result.text || '')); });
        /* THE BOX STOPS INVITING THE OPENING LINE ONCE IT HAS BEEN SAID.
           A placeholder that reads Ask "what still drifts?" after the first
           reply told a student to ask it again (Michel, 2026-09-18). From
           the second turn the box invites the next move — the page's own
           words with placeholder_next, or a plain default. */
        var promptEl = panel.querySelector('.lc-agent-prompt');
        if (promptEl) promptEl.placeholder = cfg.placeholder_next || 'Your answer — then press Ask';

        // The panel shows one exchange at a time, but the SITTING has a
        // memory: every raw answer joins a hidden ledger, so a page's
        // .feature can audit the whole conversation (e.g. compare the
        // VERDICT lines two résumé versions earned).
        var logEl = panel.querySelector('.lc-agent-log');
        if (logEl) {
          var entry = document.createElement('div');
          entry.className = 'lc-agent-log-entry';
          entry.textContent = result.text;
          if (result.engine) { entry.setAttribute('data-provider', result.engine.pid || ''); entry.setAttribute('data-model', result.engine.model || ''); }
          logEl.appendChild(entry);
        }
        /* ITS LAST ANSWER IS THE PAGE'S TO READ (Michel, 2026-10-31: "Sue
           should consider also what Eve suggests") — {= eve.last } in a cell,
           eve.last in another agent's bound=, for this sitting. */
        var aid = panel.getAttribute('data-lc-id') || (panel.id || '').replace(/^lc-agent-/, '');
        panel.setAttribute('data-lc-value', JSON.stringify({ last: result.text, asked: (window.lcDid ? window.lcDid.count(aid, 'ask') : 1) }));
        if (window.lcCellsRescan) window.lcCellsRescan();

        /* 📓 THE AGENT JOINS THE DOC LOG (Michel, 2026-10-04): a page agent's
           exchange lands in the learner's bench beside Doc's — same file,
           same buffer, same riders (the next 💾, or leaving). The learner's
           own words, not the augmented prompt; the kind names the agent and
           the model that answered. No bench, no key → nothing happens. */
        try {
          if (window.lcDocLog && window.lcDocLog.log) {
            var agentName = cfg.name || panel.getAttribute('data-lc-id') || panel.id.replace(/^lc-agent-/, '');
            var agentKind = 'agent ' + agentName +
              (result.engine && result.engine.model ? ' · ' + result.engine.model : '') +
              (panel.getAttribute('data-lc-level') ? ' · level ' + panel.getAttribute('data-lc-level') : '');
            window.lcDocLog.log({ host: panel }, question, result.text, agentKind);
          }
        } catch (e) {}

        // If bound and TODO-driven: the reply's TODOs are offered back — never code.
        if (cfg._onResponse) runOnResponse(result.text);
        else if (boundId && cfg.todos) offerPiece(expandParts(result.text));
        // If bound (and not TODO-driven): add an Apply button to the first python code block.
        if (boundId && !cfg.todos) {
          var bot = response.querySelector('.lc-agent-msg-bot');
          var codeBlocks = bot.querySelectorAll('pre.lc-agent-code');
          var first = null;
          for (var i = 0; i < codeBlocks.length; i++) {
            var c = codeBlocks[i].querySelector('code');
            var lang = (c && c.className.match(/language-(\w+)/)) || [];
            if (!lang[1] || lang[1] === 'python' || lang[1] === 'py') { first = codeBlocks[i]; break; }
          }
          if (first) {
            var applyBar = document.createElement('div');
            applyBar.className = 'lc-agent-apply-bar';
            first.parentNode.insertBefore(applyBar, first.nextSibling);

            function renderApply() {
              applyBar.style.opacity = '1';
              applyBar.innerHTML = '<button class="lc-agent-apply" type="button">⬇ Apply to #' + escapeHtml(boundId) + '</button>';
              applyBar.querySelector('.lc-agent-apply').addEventListener('click', doApply);
            }
            function doApply() {
              var newCode = first.querySelector('code').textContent;
              var prevCode = getBoundCode(boundId);
              if (!setBoundCode(boundId, newCode)) return;
              applyBar.style.opacity = '1';
              applyBar.innerHTML = '<span style="color:#2e7d32; font-weight:600">✓ Applied</span> ' +
                '<button class="lc-agent-revert" type="button">↺ Revert</button>';
              applyBar.querySelector('.lc-agent-revert').addEventListener('click', function(){
                setBoundCode(boundId, prevCode != null ? prevCode : '');
                renderApply();
              });
              setTimeout(function(){
                if (applyBar.parentNode && applyBar.querySelector('.lc-agent-revert')) {
                  applyBar.style.opacity = '0.55';
                }
              }, 10000);
            }
            renderApply();
          }
        }

        var who = result.engine ? (result.engine.name || result.engine.pid || '') + ' · ' + (result.engine.model || '') : '';
        if (result.usage) {
          var t = result.usage.total_tokens || 0;
          totalTokens += t;
          if (window.lcTokens) window.lcTokens.add(result.usage);
          usage.textContent = 'Session: ' + totalTokens + ' tokens · this ask: ' + t +
            ' (' + (result.usage.prompt_tokens || 0) + ' prompt + ' +
            (result.usage.completion_tokens || 0) + ' reply)' + (who ? ' · ' + who : '') + '.';
        } else if (who) {
          usage.textContent = 'This ask: ' + who + '.';
        }
        if (result.engine) { usage.setAttribute('data-provider', result.engine.pid || ''); usage.setAttribute('data-model', result.engine.model || ''); }
        showQuota(result.engine ? result.engine.pid : engineId());
        prompt.value = '';
      });
    });
  }

  // ===== upgrade one .agent block =====
  function upgradeAgent(el) {
    if (el.dataset.lcAgentUpgraded) return;
    el.dataset.lcAgentUpgraded = '1';
    var codeNode = el.querySelector('code');
    var raw = codeNode ? codeNode.textContent.replace(/\n+$/, '') : '';
    var pageCfg = {};
    if (window.jsyaml && raw) {
      try { pageCfg = window.jsyaml.load(raw) || {}; } catch (e) { pageCfg = null; }
    }
    /* A SHEET IS PROSE, NOT YAML. Module 01 asks the learner to paste a
       whole briefing after `system:` — and a briefing that ends with
       "VERDICT: n/8" is not valid YAML: the second colon kills the parse,
       the desk fell back to "You are a helpful assistant.", and the check
       read "too short" (found 2026-09-16, building the gear scenario).
       When YAML refuses, read the sheet the way a person does: a known
       knob at the start of a line opens a value, everything until the next
       knob belongs to it. */
    if (pageCfg === null || typeof pageCfg !== 'object' || Array.isArray(pageCfg)) pageCfg = lenientCfg(raw);
    var givenId = el.getAttribute('id') || null;
    var id = givenId || ('agent-' + (++AGENT_SEQ));
    var rows = parseInt(el.getAttribute('rows'), 10) || 3;
    /* bound= has two grammars, told apart by syntax so the legacy meaning
       is never touched: a plain id ties to a .run editor (code + output
       ride every prompt, Apply writes back); "{=expr}" evaluates a cell
       expression at Ask time and hands the VALUE to the model — any
       component property the page's cells can see. */
    var boundRaw = el.getAttribute('bound') || null;
    var boundId = boundRaw, boundExpr = null;
    if (boundRaw && /^\{=/.test(boundRaw.trim())) {
      boundExpr = boundRaw.trim().replace(/^\{=\s*/, '').replace(/\}\s*$/, '');
      boundId = null;
    }
    var botName = el.getAttribute('bot') || pageCfg.bot || null;
    /* a paragraph form — Ask Doc. {: .agent bot="doc" } — uses its text as intro */
    if (!codeNode && el.tagName === 'P' && !pageCfg.intro) {
      var pTxt = (el.textContent || '').trim();
      if (pTxt) pageCfg.intro = pTxt;
      pageCfg = Object.assign({}, pageCfg);
    }
    var botP = botName ? loadBot(botName) : Promise.resolve(null);
    botP.catch(function(){ return null; }).then(function(){ /* keep errors soft */ });
    return botP.then(function(botCfg){ return botCfg; }, function(){ return null; }).then(function(botCfg){
    var cfg = {};
    Object.keys(DEFAULTS).forEach(function(k){ cfg[k] = DEFAULTS[k]; });
    if (botCfg) Object.keys(botCfg).forEach(function(k){ cfg[k] = botCfg[k]; });
    Object.keys(pageCfg).forEach(function(k){ if (k !== 'bot') cfg[k] = pageCfg[k]; });
    if (botName && !botCfg) cfg.intro = '⚠ bot "' + botName + '" could not be loaded — answering with defaults. ' + (cfg.intro || '');
    /* one word, two elements: bound= the editor, target= the check → a tutor */
    cfg.target = el.getAttribute('target') || cfg.target || null;
    /* name="Bill" — a persona name over a bot: Bill the Builder, Chuck the
       Checker, Rey the Reviewer (Michel, 2026-10-16); the bot id stays */
    if (el.getAttribute('name')) cfg.name = el.getAttribute('name');
    cfg.todos = !!(boundId && cfg.target);
    cfg.proof = cfg.target;
    /* ⚡ ON_RESPONSE (Michel, 2026-10-12: "expose not only verbs but also
       events"): a Python fence tagged {: .on_response } right under the agent
       runs after every answer, with `agent` in scope — agent.response.text,
       .direction, .question, .example. The agent acts on nothing itself; its
       author's lines decide where an answer goes (a code card, a cell…). */
    var onResp = '';
    (function () {
      var sib = el.nextElementSibling;
      while (sib && !sib.textContent.trim()) sib = sib.nextElementSibling;
      if (sib && sib.classList.contains('on_response') && sib.querySelector('code')) {
        onResp = sib.querySelector('code').textContent;
        sib.parentNode.removeChild(sib);
      }
    })();
    cfg._onResponse = onResp;
    var panel = buildPanel(id, cfg, rows, boundId, boundExpr);
    if (onResp) panel.setAttribute('data-lc-on-response', '1');
    if (boundExpr && !boundId) wireBoundPeek(panel, boundExpr);
    // Slides partition runs before agent upgrade (it has to wait for js-yaml).
    // Carry the fragment marking from the original code-block to the new panel
    // so it stays in the slide reveal sequence.
    if (el.classList.contains('lc-slide-fragment')) {
      panel.classList.add('lc-slide-fragment');
      var rev = el.getAttribute('data-revealed');
      if (rev != null) panel.setAttribute('data-revealed', rev);
    }
    /* the panel is the component: name it for the step runtime and expose
       its configuration, so a page's .feature can audit the agent — which
       briefing it runs under, which model. Only an author-given id joins
       the page model (auto ids aren't python names). */
    if (givenId) panel.setAttribute('data-lc-id', givenId);
    /* THE LEVEL IS DECLARED, NEVER INFERRED (Michel, 2026-11-06: "qualify the
       retention with/without ai assistance, including the level — direct
       answers, Socratic, Aristotelian…"): level: in the yaml picks one
       template appended to the briefing, is stamped on the panel and written
       into every trace line, so a later read joins saves and greens to the
       kind of help they had. An unknown word is kept as a word, no template. */
    if (cfg.level) {
      var lvl = String(cfg.level).toLowerCase().trim(), tpl = window.lcAgentLevels[lvl];
      if (tpl) cfg.system = String(cfg.system || '') + '\n\n' + tpl;
      panel.setAttribute('data-lc-level', lvl);
    }
    panel.setAttribute('data-system', cfg.system || '');
    /* its wires, named where the x-ray reads them (Michel, 2026-10-15:
       "the agent has a knob bound, but in xray, there is no pipe") */
    if (boundId) panel.setAttribute('data-lc-bound', boundId);
    if (cfg.target) panel.setAttribute('data-lc-target', cfg.target);
    /* THE AGENT IS A PART OTHERS ACT ON (Michel, 2026-10-01: "a verb to run
       and properties to be customized upfront, and other agents, avatars or
       humans can act on them"). The live configuration hangs on the panel:
       a proof sets `desk.system` and asks; the next request runs under the
       new brain, because ask() reads this same object. */
    panel._lcCfg = cfg;
    var _eng = resolveEngine(cfg);
    panel.setAttribute('data-model', _eng.model || '');
    panel.setAttribute('data-provider', _eng.id || '');
    el.parentNode.replaceChild(panel, el);
    wirePanel(panel, cfg, boundId, boundExpr);
    if (cfg._knowledge) {
      var u = panel.querySelector('.lc-agent-usage');
      if (u) u.textContent = '📚 ' + (cfg.name || botName) + ' knows ' + cfg._knowledge.pages +
        ' page(s), ' + Math.round(cfg._knowledge.chars / 1000) + 'k chars' +
        (cfg._knowledge.trimmed ? ' (trimmed)' : '') + '.';
    }
    });
  }

  function init() {
    var els = document.querySelectorAll('.highlighter-rouge.agent, pre.agent, div.agent[class*="language-"], p.agent');
    Array.prototype.forEach.call(els, upgradeAgent);
  }

  window.lcUpgradeAgent = function(el) { loadJsYaml().then(function() { upgradeAgent(el); }); };

  function start() { loadJsYaml().then(init); }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', function(){ setTimeout(start, 0); });
  } else {
    setTimeout(start, 0);
  }
})();
</script>
