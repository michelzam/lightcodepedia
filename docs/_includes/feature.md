{%- comment -%}
Feature (Gherkin BDD) widget + Python step runner + suite dashboard.

Two blocks, one visual card. The .steps block is removed from the DOM;
its Python chunks are distributed to the feature card's expandable step rows.

BASIC CARD
  ```gherkin
  Feature: My feature
    Scenario: A scenario
      Given some precondition
      When an action happens
      Then the result is correct
  ```
  {: .feature status="passing" tags="smoke" }

INLINE STEPS (:::python::: blocks inside the gherkin fence)
  ```gherkin
  Feature: My feature
    Scenario: A scenario
      Given some precondition
      :::python
      self.x: int = 42
      :::
      When an action happens
      :::python
      self.y: int = self.x * 2
      :::
      Then the result is correct
      :::python
      assert self.y == 84
      :::
  ```
  {: .feature status="pending" tags="example" }

  self is shared across all steps. self.page, Dataset, Datagrid, Chart, Feature
  are all available (injected from the steps runtime).

LEGACY: WITH RUNNABLE STEPS (separate .steps block, still supported)
  ```python
  # Given some precondition
  x = 42

  # When an action happens
  y = x * 2

  # Then the result is correct
  assert y == 84
  ```
  {: .steps }

SUITE DASHBOARD  — auto-injected before the first feature card when
  there are 2+ runnable features on the page. Shows each feature's
  name, tags, and live status; has a ▶ Run All button.

Knobs for .feature:
  status="…"   passing | failing | pending
  tags="…"     comma-separated chips
  visible="true"  SHOW the card. Default is HIDDEN: a .feature is a spec/test,
                  not learner-facing content, so it stays out of sight unless
                  the author opts in (a ".visible" class works too). The editor
                  preview always shows features so they can be authored.
  src="02_list.md#list_proof"
                  EMBED another lesson's proof instead of writing one: the
                  ```gherkin fence decorated #list_proof in that file (path
                  relative to this page, course pages only), run against
                  THIS page's blocks. The card's id is list_proof unless
                  the line gives its own; the other knobs are this line's.
                    [The list's proof](02_list.md#list_proof)
                    {: .feature src="02_list.md#list_proof" visible="true" }

Auto-included by docs/_layouts/default.html.
Registers with window.lcScanElement so the editor preview also renders cards.
{%- endcomment -%}

<style>
/* ── card shell ────────────────────────────────────────────────── */
.lc-feature { border: 1px solid #e5e7eb; border-left: 4px solid #9ca3af; border-radius: 0 8px 8px 0; margin: 1.2em 0; background: #fff; overflow: hidden; box-shadow: 0 1px 3px rgba(0,0,0,0.05); }
.lc-feature-passing { border-left-color: #22c55e; }
.lc-feature-progress { height: 4px; background: #e5e7eb; border-radius: 2px; overflow: hidden; margin: 0 0 6px; }
/* THE BAR SAYS WHAT THE CARD SAYS (Michel, 2026-11-17: "the horizontal
   progression bar is green, even if it fails. it should be orange during
   progression, then red or green as the left bar when done") */
.lc-feature-progress i { display: block; height: 100%; background: #f59e0b; transition: width 0.25s ease, background 0.2s ease; }
.lc-feature-progress[data-verdict="passing"] i { background: #22c55e; }
.lc-feature-progress[data-verdict="failing"] i { background: #ef4444; }
.lc-feature-failing  { border-left-color: #ef4444; }
.lc-feature-pending  { border-left-color: #f59e0b; }
/* wanted: a request from the problem space — steps written, none implemented
   yet. Dashed, no ▶: the solution brings the bodies (Michel, 2026-10-01). */
.lc-feature-wanted   { border-left-color: #64748b; border-left-style: dashed; }
/* hidden by default — a .feature is a spec/test, shown only with visible="true" */
.lc-feature-hidden { display: none; }
/* src= that could not be read or found: one honest line, no card */
.lc-feature-embed-err { color: #b91c1c; font-size: 0.9em; }

/* ── header ──────────────────────────────────────────────────── */
.lc-feature-header { display: flex; align-items: center; gap: 0.6em; flex-wrap: wrap; padding: 0.55em 1em 0.5em; background: #f9fafb; border-bottom: 1px solid #e5e7eb; font-size: 0.88em; }
.lc-feature-name { font-weight: 600; color: #111827; flex: 1; min-width: 0; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }

.lc-feature-badge { display: inline-flex; align-items: center; gap: 0.3em; padding: 0.15em 0.6em; border-radius: 99px; font-size: 0.8em; font-weight: 500; line-height: 1.6; }
.lc-feature-badge::before { content: "●"; font-size: 0.75em; }
.lc-feature-badge-passing { background: #dcfce7; color: #15803d; }
.lc-feature-badge-failing  { background: #fee2e2; color: #b91c1c; }
.lc-feature-badge-pending  { background: #fef3c7; color: #92400e; }
.lc-feature-badge-wanted   { background: #e2e8f0; color: #334155; }

.lc-feature-tags { display: flex; gap: 0.35em; flex-wrap: wrap; }
.lc-feature-tag { background: #e0f2fe; color: #075985; padding: 0.1em 0.55em; border-radius: 99px; font-size: 0.78em; font-weight: 500; }

/* ── the page's own tags, beside its title ────────────────────────────────
   A page IS what its features are tagged with; until now that only showed
   on the folder card, so a reader standing ON the page saw nothing. These
   ride INSIDE the h1 (no new line, no shifted layout) and stay quiet:
   small, grey, no fill — decoration, not a control. */
.lc-title-tags { display: inline; margin-left: 0.5em; white-space: normal; vertical-align: middle; }
/* #64748b on #f1f5f9 measured 4.34:1 — below AA for text this small, and the
   pill rides every page that has a feature, which is what pushed the a11y
   ratchet into the red on 2026-08-13. #475569 reads the same and passes at
   6.9:1. */
.lc-title-tag { display: inline-block; font-size: 0.42em; font-weight: 600; letter-spacing: 0.02em;
                color: #475569; background: #f1f5f9; border-radius: 99px;
                padding: 0.25em 0.7em; margin-right: 0.25em; vertical-align: middle; }
/* a page tagged confidential says so in ink, not in grey — and never in red,
   which is kept for errors (Michel, 2026-11-29) */
.lc-title-tag[data-tag="confidential"] { color: #fff; background: #111827; }
@media print { .lc-title-tags { display: none; } }

.lc-feature-run { background: #0066cc; color: #fff; border: none; border-radius: 4px; padding: 0.25em 0.75em; font-size: 0.8em; font-weight: 500; cursor: pointer; flex-shrink: 0; }
.lc-feature-run:hover:not(:disabled) { background: #0052a3; }
.lc-feature-run:disabled { background: #9ca3af; cursor: progress; }
.lc-feature-saved { font-size: 0.8em; color: #15803d; padding: 0.35em 0 0; }
.lc-feature-saved.unsaved { color: #b45309; font-weight: 600; }

/* ── scenario / narrative ─────────────────────────────────────────────── */
.lc-feature-scenario { padding: 0.5em 1em 0.2em; font-size: 0.82em; font-weight: 600; color: #6b7280; }
/* the keyword in capitals, the title with a capital on each word — a line of
   capitals was hard to read past six words (Michel, 2026-11-28: "from SCENARIO:
   A SESSION FOLLOWS THE REVIEWED PROTOCOL to SCENARIO: A Session Follows …") */
.lc-feature-scenario-kw { letter-spacing: 0.03em; text-transform: uppercase; }
.lc-feature-scenario-title { text-transform: capitalize; font-size: 1.12em; color: #4b5563; }
/* 🦄 the feature's own icon, the one a map's leaf wears, before every card's
   title (same day: "bring the 🦄 icon to make clear this is a feature"). In
   the style, not in the text: the title a cell or a map reads stays the title. */
.lc-feature-name::before { content: "🦄 "; }
/* which impact map this feature answers to, and the impacts it is there for
   (same day: "make explicit the impact map it is connected with in the footer,
   also impacts there, so we can recheck the impact when necessary") */
.lc-feature-map-foot { border-top: 1px dashed #e5e7eb; margin-top: 0.3em; padding: 0.55em 1em 0.65em; font-size: 0.85em; color: #475569; }
.lc-feature-map-foot a { color: #1d4ed8; text-decoration: none; font-weight: 600; }
.lc-feature-map-foot a:hover { text-decoration: underline; }
.lc-feature-map-foot ul { list-style: none; margin: 0.3em 0 0; padding: 0; }
.lc-feature-map-foot li { margin: 0.2em 0; padding-left: 1.4em; text-indent: -1.4em; }
.lc-feature-map-foot .lc-feature-map-target { display: block; padding-left: 0; text-indent: 0; color: #64748b; font-size: 0.95em; }
/* the Given/When/Then lines are quiet, not invisible: #9ca3af on white is
   2.54:1, which axe counts as a serious failure on every feature card */
.lc-feature-narrative { padding: 0.1em 1em 0.1em 2.5em; font-size: 0.88em; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; color: #6b7280; }
.lc-feature-story { padding: 0.1em 1em 0.1em 2.5em; font-size: 0.88em; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; display: flex; gap: 0.4em; align-items: baseline; flex-wrap: wrap; }
.lc-feature-story-keyword { color: #7c3aed; font-weight: 600; flex-shrink: 0; }
.lc-feature-story-text { color: #374151; }

/* ── step rows ──────────────────────────────────────────────────────────── */
.lc-feature-steps { padding: 0.35em 0; }
.lc-feature-step { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; }
.lc-feature-step.lc-step-and .lc-feature-step-keyword { padding-left: 1em; }
.lc-feature-step-row { display: flex; align-items: baseline; gap: 0.55em; padding: 0.28em 1em; font-size: 0.88em; line-height: 1.5; }
.lc-feature-step.has-impl > .lc-feature-step-row { cursor: pointer; }
.lc-feature-step.has-impl > .lc-feature-step-row:hover { background: #f3f4f6; }
.lc-feature-step-icon { flex-shrink: 0; width: 1.1em; text-align: center; color: #9ca3af; }
.lc-feature-step-icon.pass { color: #16a34a; }
.lc-feature-step-icon.fail { color: #dc2626; }
.lc-feature-step-icon.skip { color: #d1d5db; }
.lc-feature-step-keyword { color: #7c3aed; font-weight: 600; min-width: 3.5em; }
/* the keyword in the flow's own colours — Given=event (a state), When=command,
   Then=event; And/But inherit. Same tokens the event flow paints with. */
.lc-feature-step-keyword.lc-kw-data,
.lc-feature-step-keyword.lc-kw-command,
.lc-feature-step-keyword.lc-kw-event { color: #1f2937; padding: 0 0.35em; border-radius: 3px; }
.lc-feature-step-keyword.lc-kw-data    { background: var(--lc-k-data); }
.lc-feature-step-keyword.lc-kw-command { background: var(--lc-k-command); }
.lc-feature-step-keyword.lc-kw-event   { background: var(--lc-k-event); }
.lc-feature-step-text { color: #111827; }
/* a painted word wears the event flow's own background (.lc-ef-*), so the
   palette lives in one place — see event_flow.md */
.lc-gwt { padding: 0.05em 0.35em; border-radius: 3px; color: #1f2937; }
.lc-feature-step-text code { background: #f3f4f6; border-radius: 3px; padding: 0.05em 0.3em; font-size: 0.92em; }
.lc-feature-step-time { margin-left: auto; font-size: 0.75em; color: #9ca3af; }

/* ── expandable Python impl ────────────────────────────────────────────────── */
.lc-feature-step-impl { display: none; border-top: 1px solid #f3f4f6; border-bottom: 1px solid #f3f4f6; padding-left: 2.5em; }
.lc-feature-step-impl.open { display: block; }
.lc-feature-step-impl pre { margin: 0 !important; border-radius: 0 !important; border: none !important; box-shadow: none !important; max-height: 220px; overflow-y: auto; }
.lc-feature-step-impl pre code { font-size: 0.82em !important; line-height: 1.55 !important; }

/* ── error ──────────────────────────────────────────────────────────────── */
.lc-feature-step-err { padding: 0.2em 1em 0.4em 2.65em; font-size: 0.8em; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; color: #dc2626; white-space: pre-wrap; }
.lc-feature-builtin-footer { border-top: 1px solid #f3f4f6; padding: 0.25em 1em 0.3em; }
.lc-feature-builtin-row { font-size: 0.75em; color: #9ca3af; line-height: 1.6; }
.lc-feature-builtin-row.fail { color: #dc2626; font-weight: 500; }

/* ── Prism token colours (One Dark–ish, scoped to feature impl panels) ── */
.lc-feature-step-impl .token.comment    { color: #6b7280; font-style: italic; }
.lc-feature-step-impl .token.string     { color: #86efac; }
.lc-feature-step-impl .token.number     { color: #fda4af; }
.lc-feature-step-impl .token.keyword    { color: #c084fc; font-weight: 600; }
.lc-feature-step-impl .token.builtin    { color: #67e8f9; }
.lc-feature-step-impl .token.operator   { color: #94a3b8; }
.lc-feature-step-impl .token.punctuation{ color: #94a3b8; }
.lc-feature-step-impl .token.function   { color: #93c5fd; }
.lc-feature-step-impl .token.boolean    { color: #fda4af; }
.lc-feature-step-impl pre               { background: #f2f4f7 !important; padding: 0.6em 1em !important; }
.lc-feature-step-impl pre code          { color: #262a36; background: transparent !important; white-space: pre; }

/* ── fallback plain body (display-only) ──────────────────────────────────── */
.lc-feature-body pre { margin: 0; border-radius: 0; border: none; box-shadow: none; }
.lc-feature-body pre code { font-size: 0.83em; line-height: 1.6; }

/* ── suite dashboard ──────────────────────────────────────────────────────── */
.lc-feature-suite { border: 1px solid #e5e7eb; border-radius: 8px; margin: 0 0 0.5em; background: #fff; overflow: hidden; box-shadow: 0 1px 3px rgba(0,0,0,0.05); }
.lc-suite-header { display: flex; align-items: center; gap: 0.7em; padding: 0.55em 1em; background: #f9fafb; border-bottom: 1px solid #e5e7eb; font-size: 0.88em; }
.lc-suite-title { font-weight: 600; color: #111827; }
.lc-suite-summary { flex: 1; font-size: 0.82em; color: #6b7280; }
.lc-suite-summary .ok  { color: #15803d; font-weight: 500; }   /* 5:1 on white — #16a34a read at 3.3:1 (axe, 2026-11-08) */
.lc-suite-summary .err { color: #dc2626; font-weight: 500; }
.lc-suite-run { background: #0066cc; color: #fff; border: none; border-radius: 4px; padding: 0.25em 0.85em; font-size: 0.8em; font-weight: 500; cursor: pointer; flex-shrink: 0; }
.lc-suite-run:hover:not(:disabled) { background: #0052a3; }
.lc-suite-run:disabled { background: #9ca3af; cursor: progress; }

.lc-suite-row { display: flex; align-items: center; gap: 0.6em; padding: 0.4em 1em; border-bottom: 1px solid #f3f4f6; font-size: 0.88em; cursor: pointer; transition: background 0.1s; }
.lc-suite-row:last-child { border-bottom: none; }
.lc-suite-row:hover { background: #f9fafb; }
.lc-suite-row-icon { flex-shrink: 0; width: 1.1em; text-align: center; color: #9ca3af; font-size: 1em; transition: color 0.2s; }
.lc-suite-row-icon.pass { color: #16a34a; }
.lc-suite-row-icon.fail { color: #dc2626; }
.lc-suite-row-icon.pending { color: #f59e0b; }
.lc-suite-row-name { font-weight: 500; color: #111827; flex: 1; min-width: 0; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.lc-suite-row-tags { display: flex; gap: 0.3em; flex-shrink: 0; }
.lc-suite-row-tag { background: #e0f2fe; color: #075985; padding: 0.08em 0.45em; border-radius: 99px; font-size: 0.75em; font-weight: 500; }
.lc-suite-row-arrow { flex-shrink: 0; color: #9ca3af; font-size: 0.85em; padding-left: 0.3em; }
</style>

<script>
(function () {

  /* ── Shared MicroPython module promise ─────────────────────────────────── */
  var _mpModuleP = null;
  function getMpModule() {
    if (!_mpModuleP) {
      _mpModuleP = import("https://cdn.jsdelivr.net/npm/@micropython/micropython-webassembly-pyscript@{{ site.micropython.version }}/micropython.mjs");
    }
    return _mpModuleP;
  }

  /* ── Parse Gherkin rows ──────────────────────────────────────────────── */
  function parseGherkinRows(text) {
    var rows = [];
    var inPy = false, pyLines = [];
    text.split("\n").forEach(function(l) {
      var t = l.trim();
      if (inPy) {
        if (t === ":::") {
          rows.push({ kind: "python", code: pyLines.join("\n") });
          inPy = false;
        } else {
          pyLines.push(l);
        }
        return;
      }
      if (t === ":::python") { inPy = true; pyLines = []; return; }
      /* Rule: — Gherkin's own word for what the scenarios under it are examples of (2026-11-22) */
      var hm = t.match(/^(Feature|Rule|Scenario(?:\s+Outline)?|Background|Examples)\s*:\s*(.*)/i);
      if (hm) { rows.push({ kind: /^feature$/i.test(hm[1]) ? "feature" : "scenario", keyword: hm[1], text: hm[2].trim() }); return; }
      var sm = t.match(/^(Given|When|Then|And|But)\s+(.*)/i);
      if (sm) { rows.push({ kind: "step", keyword: sm[1], text: sm[2].trim() }); return; }
      var um = t.match(/^(As an?\s+|I want\s+|So that\s+|In order to\s+)(.*)/i);
      if (um) { rows.push({ kind: "story", keyword: um[1].trimRight(), text: um[2].trim() }); return; }
      if (t && !/^#/.test(t)) rows.push({ kind: "narrative", text: t });
    });
    // attach :::python::: blocks to their preceding step
    for (var i = rows.length - 1; i > 0; i--) {
      if (rows[i].kind === "python" && rows[i-1].kind === "step") {
        rows[i-1].code = rows[i].code;
        rows.splice(i, 1);
      }
    }
    return rows;
  }

  /* ── Parse Python into per-step chunks ────────────────────────────────────────── */
  var PY_STEP_RE = /^\s*#\s*(Given|When|Then|And|But)\b/i;
  function parsePyChunks(pyText) {
    var chunks = [], cur = null;
    pyText.split("\n").forEach(function(l) {
      if (PY_STEP_RE.test(l)) {
        if (cur !== null) chunks.push(cur.join("\n").trim());
        cur = [];
      } else if (cur !== null) {
        cur.push(l);
      }
    });
    if (cur !== null) chunks.push(cur.join("\n").trim());
    return chunks.filter(function(c) { return c.length > 0; });
  }

  /* ── the learner's OWN results, remembered like karma ─────────────────
     status="…" in the page is the AUTHOR's declaration — one value for
     everyone, and never machine-set. What a LEARNER's run produced is
     theirs, and it used to evaporate on reload while their quiz score
     survived: the same page said "you scored 3/3" and "nothing has run
     here". Keyed by page + feature id, in the same store karma uses, so
     both halves of a page's evidence live or die together. */
  function cardName(card) {
    /* a named card keys on its name; an unnamed one on its position among
       the page's cards — the same "Nth .feature" convention the editor's
       write-back uses, so an author owes nothing extra for the memory */
    var id = card.getAttribute("data-lc-id") || card.id;
    if (id) return id;
    var all = document.querySelectorAll(".lc-feature");
    var i = Array.prototype.indexOf.call(all, card);
    return i >= 0 ? "n" + i : "";
  }
  function resultKey(card) {
    var page = window.lcPageScores ? window.lcPageScores.norm() : location.pathname;
    return page + "#" + cardName(card);
  }
  function loadResults() {
    try { return JSON.parse(localStorage.getItem("lc_features") || "{}"); }
    catch (e) { return {}; }
  }
  function rememberResult(card, status) {
    if (!status || status === "pending") return;   /* mid-run is not a result */
    if (!cardName(card)) return;
    try {
      var all = loadResults(), key = resultKey(card), was = all[key] || {};
      /* EVERY RUN IS COUNTED, booked or not (the struggle read, 2026-10-26):
         a red run that changes nothing leaves no save, so ten reds and one
         green read as one red in the bench. The record carries red/green
         run counts per page; they travel on the next save or leave. A
         status restored on load is not a run. */
      var runs = { red: (was.runs || {}).red || 0, green: (was.runs || {}).green || 0 };
      if (!card._lcRestoring) { if (status === "passing") runs.green++; else if (status === "failing") runs.red++; }
      /* THE STAMPS (Michel, 2026-11-08, "go stamps"): the card's tags and the
         moments of its first red and first green travel in the record, one
         line per proof — so a concept met again later (the same tag on
         another page) can be read: when first green, how it went after. */
      var nowIso = new Date().toISOString();
      var first_red = was.first_red || (!card._lcRestoring && status === "failing" ? nowIso : "");
      var first_green = was.first_green || (!card._lcRestoring && status === "passing" ? nowIso : "");
      var tags = Array.prototype.map.call(card.querySelectorAll(".lc-feature-tag[data-tag]"), function (c) { return c.getAttribute("data-tag"); })
        .filter(Boolean).join(",");           /* the chips the card wears — the fence's tags= never reaches the card */
      /* A GREEN OVER UNSAVED DATA IS NOT BOOKED. The record is what the
         desk counts; booking it now would let the bench hold a green proof
         over data it does not contain (Michel, 2026-09-16). The card shows
         the green and says what to save; the save re-runs and books. */
      if (status === "passing" && card.getAttribute("data-unsaved")) {
        all[key] = { status: was.status || "", ts: was.ts || "", runs: runs, tags: tags || was.tags || "", first_red: first_red, first_green: was.first_green || "" };
      } else {
        all[key] = { status: status, ts: nowIso, runs: runs, tags: tags || was.tags || "", first_red: first_red, first_green: first_green };
      }
      localStorage.setItem("lc_features", JSON.stringify(all));
      /* same as a quiz: the bench copy follows on the next save (progress.md) */
      document.dispatchEvent(new CustomEvent("lc-feature-result"));
    } catch (e) {}
  }
  /* on load, a card shows what the reader's last run made of it — the
     author's status is the starting point, their evidence outranks it */
  function restoreResult(card) {
    if (!cardName(card)) return;
    var rec = loadResults()[resultKey(card)];
    if (rec && rec.status) {
      card.setAttribute("data-lc-remembered", "1");
      card._lcRestoring = true;
      try { setCardStatus(card, rec.status); } finally { card._lcRestoring = false; }
    }
  }
  window.lcFeatureResults = { all: loadResults, restore: restoreResult };

  /* ── A FEATURE'S TOOLS (Michel, 2026-11-27: "a private plugin, similar to
     those for mdpad, that would be included in such a pro (paid) licence").
     tools="impact" names plug-ins, as a pad's tools= does. A plug-in
     registers itself in window.lcFeatureTools[name] = { trace, after(card) }:
     `trace` asks the run to record what each step touched (parts through
     self.page, the functions of the page's own classes with the tracing
     build — window._lcStepsTrace), `after` is called once the run is back.
     The engine records and calls; what is drawn is the plug-in's. A page
     without the plug-in runs its proofs exactly as before. */
  function featureTools(card) {
    var reg = window.lcFeatureTools || {};
    return (card.getAttribute("data-lc-tools") || "").split(",")
      .map(function (t) { return t.trim(); })
      .filter(function (t) { return t && reg[t]; })
      .map(function (t) { return reg[t]; });
  }
  window.lcFeatureName = cardName;

  /* ── WHICH DATA A PROOF STANDS ON ─────────────────────────────────────────
     Nothing the author declares. The run records every block its steps read
     (Page.__getattr__ → window._lcStepsTouched); from each one we walk
     upstream through data-bind — a report grid to its query, the query to
     its datasets, a dataset to the grid that saves it — until a block with
     a save= is found. A pad with save= is reached directly. Whatever is
     found and edited since its last save is what a green stands on. */
  function unsavedBehind(card) {
    var names = [];
    try { names = JSON.parse(window._lcStepsTouched || "[]"); } catch (e) {}
    (card.getAttribute("data-saves") || "").split(",").forEach(function (s) {
      s = s.trim(); if (s) names.push(s);
    });
    var seen = {}, out = [];
    function visit(id) {
      if (!id || seen[id]) return;
      seen[id] = 1;
      var sel = "[data-lc-id='" + id + "'], [data-bind='" + id + "'][data-lc-save]";
      document.querySelectorAll(sel).forEach(function (el) {
        if (el.hasAttribute("data-lc-save") && el.getAttribute("data-lc-dirty") === "1"
            && out.indexOf(el) < 0) out.push(el);
        (el.getAttribute("data-bind") || "").split(",").forEach(function (b) { visit(b.trim()); });
      });
    }
    names.forEach(visit);
    return out;
  }
  /* one line under the verdict, the same on every page: a green says
     whether the data it read is in the bench, and names what is not */
  function paintSaved(card, allPass) {
    var body = card.querySelector("[data-lc-body]");
    var old = card.querySelector(".lc-feature-saved");
    if (old) old.parentNode.removeChild(old);
    card.removeAttribute("data-unsaved");
    if (!allPass || !body) return;
    var dirty = unsavedBehind(card);
    var line = document.createElement("div");
    line.className = "lc-feature-saved";
    if (!dirty.length) {
      line.textContent = "✓ green, based on saved data";
    } else {
      var names = dirty.map(function (el) { return el.getAttribute("data-lc-save"); });
      line.className += " unsaved";
      line.textContent = "✓ green, but " + names.join(" and ") + (names.length > 1 ? " are" : " is")
                       + " not saved. Press 💾 to keep this.";
      card.setAttribute("data-unsaved", dirty.map(function (el) {
        return el.getAttribute("data-lc-id") || ""; }).join(","));
    }
    body.appendChild(line);
  }
  /* the save re-runs the checks that were waiting on it, and they book */
  document.addEventListener("lc-saved", function (e) {
    var id = (e.detail || {}).id || "";
    document.querySelectorAll(".lc-feature[data-unsaved]").forEach(function (card) {
      var ids = card.getAttribute("data-unsaved").split(",");
      if (id && ids.indexOf(id) < 0) return;
      var btn = card.querySelector(".lc-feature-run");
      var run = null;
      if (btn && btn.classList.contains("lc-feature-run-btn")) run = runFeatureNew(card, btn);
      else if (btn && !btn.classList.contains("lc-feature-run-pending")) run = runFeature(card, btn);
      /* THE RECORD FOLLOWS. The save that woke this run already carried the
         record to the bench — before the green was booked, so the bench
         held "3/4" while the page showed four (Michel, 2026-09-16, zamm's
         Module 00 on the desk). Write it again once the booking is in;
         the record's own fingerprint makes it a no-op when nothing moved. */
      if (run && run.then) run.then(function () {
        if (window.lcProgress && window.lcProgress.flush) window.lcProgress.flush();
      });
    });
  });

  /* ── Update badge + notify suite row ────────────────────────────────────────── */
  /* ── The reveal has a pace ─────────────────────────────────────────────────
     The proof runs as fast as it runs; the CARD shows its steps one at a
     time, a thin bar filling with them — suspense without waiting on code.
     300 ms a step by default; pace="0" is natural speed; an author who
     wants a slower lesson says a bigger number. A reader who asked their
     system for less motion gets the natural speed and no bar. */
  function paceOf(card) {
    try { if (window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches) return 0; } catch (e) {}
    var v = card.getAttribute("data-pace");
    if (v == null || v === "") return 300;
    var n = parseInt(v, 10);
    return isNaN(n) || n < 0 ? 300 : n;
  }
  function progressBar(card, on) {
    var old = card.querySelector(".lc-feature-progress");
    if (old) old.remove();
    if (!on) return null;
    var body = card.querySelector("[data-lc-body]") || card;
    var bar = document.createElement("div");
    bar.className = "lc-feature-progress";
    bar.setAttribute("aria-hidden", "true");
    bar.innerHTML = "<i style='width:0%'></i>";
    body.insertBefore(bar, body.firstChild);
    return bar;
  }
  function setCardStatus(card, status) {
    var was = card.getAttribute("data-status") || "";
    card.classList.remove("lc-feature-passing", "lc-feature-failing", "lc-feature-pending", "lc-feature-wanted");
    if (status) card.classList.add("lc-feature-" + status);
    /* the card IS page state: expose it, and let the cells recompute — a
       block gated with visible="= audit.passing" opens the moment the run
       turns green. Same event the forms fire; one recompute path. */
    card.setAttribute("data-status", status || "");
    rememberResult(card, status);
    if (was !== (status || "")) {
      try { document.dispatchEvent(new CustomEvent("lc-model-changed")); } catch (e) {}
      /* celebration="true": a burst for work that was EARNED. Every run
         dips through "pending", so the honest question is what the card's
         last SETTLED state was: failing → passing is a repair (celebrate),
         passing → passing is a re-run (nothing earned), and a first-ever
         pass counts too. Break it and fix it again and it celebrates
         again — a once-per-page latch would call the second repair
         worthless. */
      if (status === "passing" && (card.getAttribute("data-celebration") || "") === "true"
          && card._lcSettled !== "passing") {
        if (window.lcConfetti) window.lcConfetti(card);
      }
      if (status === "passing" || status === "failing") card._lcSettled = status;
    }
    var badge = card.querySelector("[data-lc-badge]");
    if (badge) {
      badge.className = "lc-feature-badge" + (status ? " lc-feature-badge-" + status : "");
      badge.style.display = status ? "" : "none";
      badge.textContent = status || "";
    }
    /* update linked suite row if present */
    if (card._lcSuiteRow) {
      var icon = card._lcSuiteRow.querySelector(".lc-suite-row-icon");
      if (icon) {
        icon.className = "lc-suite-row-icon" + (status === "passing" ? " pass" : status === "failing" ? " fail" : status === "pending" ? " pending" : "");
        icon.textContent = status === "passing" ? "✓" : status === "failing" ? "✗" : "●";
      }
    }
    if (card._lcSuiteEl) updateSuiteSummary(card._lcSuiteEl);

    /* write status back to editor source so the user can save the result.
       Works whether the feature was run in the main preview (#ed-preview)
       or the editor's Features tab (#ed-feat-preview): the card's position
       among its container's cards = the Nth {: .feature } in the source. */
    var host = card.closest && card.closest("#ed-preview, #ed-feat-preview");
    var inp = document.getElementById("ed-input");
    /* ONLY THE PAGE'S OWN PROOF LINES (2026-11-16, Module 09 page 1): the Nth
       card was matched to the Nth "{: .feature" ANYWHERE in the text — one
       inside a button's Python string, one inside a pad's example — and the
       status landed in the button's code, which broke. A proof in a pad is
       the pad's, never the page's; a line counts only at its start, outside
       a fenced block. */
    if (host && inp && status && !(card.closest && card.closest(".lc-mdpad"))) {
      var allCards = Array.prototype.filter.call(host.querySelectorAll(".lc-feature"), function (c) { return !c.closest(".lc-mdpad"); });
      var idx = allCards.indexOf(card);
      if (idx >= 0) {
        var count = -1, fence = null;
        var newSrc = inp.value.split("\n").map(function (line) {
          var f = /^\s*(`{3,}|~{3,})/.exec(line);
          if (f) {
            if (!fence) fence = f[1];
            else if (f[1].charAt(0) === fence.charAt(0) && f[1].length >= fence.length && /^\s*(`{3,}|~{3,})\s*$/.test(line)) fence = null;
            return line;
          }
          if (fence) return line;
          return line.replace(/^(\{:\s*\.feature\b)([^}]*)(\})/, function (m, open, attrs, close) {
            count++;
            if (count !== idx) return m;
            attrs = /\bstatus="[^"]*"/.test(attrs)
              ? attrs.replace(/\bstatus="[^"]*"/, 'status="' + status + '"')
              : attrs.trimRight() + ' status="' + status + '"';
            return open + attrs + close;
          });
        }).join("\n");
        if (newSrc !== inp.value) {
          inp.value = newSrc;
          var ev = document.createEvent("Event");
          ev.initEvent("input", true, true);
          inp.dispatchEvent(ev);
        }
      }
    }
  }

  /* ── Update suite summary line ────────────────────────────────────────────────────── */
  function updateSuiteSummary(suiteEl) {
    var rows = suiteEl.querySelectorAll(".lc-suite-row");
    var pass = 0, fail = 0, pend = 0;
    rows.forEach(function(r) {
      var ic = r.querySelector(".lc-suite-row-icon");
      if (!ic) return;
      if (ic.classList.contains("pass"))    pass++;
      else if (ic.classList.contains("fail")) fail++;
      else                                   pend++;
    });
    var summary = suiteEl.querySelector(".lc-suite-summary");
    if (!summary) return;
    var parts = [];
    if (pass) parts.push("<span class='ok'>✓ " + pass + " passing</span>");
    if (fail) parts.push("<span class='err'>✗ " + fail + " failing</span>");
    if (pend && (pass || fail)) parts.push(pend + " pending");
    summary.innerHTML = parts.join(" &nbsp; ");
  }

  /* ── Run inline :::python::: steps via steps runtime ─────────────────────── */
  function runFeatureNew(card, runBtn) {
    var stepEls = card.querySelectorAll(".lc-feature-step.has-impl");
    stepEls.forEach(function(s) {
      s.querySelector(".lc-feature-step-icon").className = "lc-feature-step-icon";
      s.querySelector(".lc-feature-step-icon").textContent = "●";
      s.querySelector(".lc-feature-step-time").textContent = "";
      var err = s.querySelector(".lc-feature-step-err");
      if (err) err.parentNode.removeChild(err);
    });
    setCardStatus(card, "pending");
    if (runBtn) { runBtn.disabled = true; runBtn.textContent = "…"; }

    var scenarioParts = [];
    stepEls.forEach(function(s, i) {
      var kw  = (s.querySelector(".lc-feature-step-keyword") || {}).textContent || "";
      var txt = (s.querySelector(".lc-feature-step-text")    || {}).textContent || "";
      var label = (kw + " " + txt).trim();
      var body = (s._lcPyCode || "").replace(/^\n+|\n+$/g, "");
      var indented = body.split("\n").map(function(l) { return "    " + l; }).join("\n");
      scenarioParts.push("@scenario(" + JSON.stringify(label) + ")\ndef _s" + i + "(self):\n" + (indented || "    pass"));
    });

    var preamble = (document.getElementById("lc-steps-preamble") || {}).textContent || "";
    var tools = featureTools(card);
    var tracing = tools.some(function (t) { return t.trace; });
    var fullCode = preamble + "\n_LC_TRACE_ON = " + (tracing ? "True" : "False") + "\n"
      + scenarioParts.join("\n\n") + "\n_run_all()";

    if (!window._lcMpReady) {
      /* ONE interpreter per page (see pyrun's lcMpy): loading our own here
         would silently kill the cells/editor runtime — the wasm is a singleton */
      window._lcMpReady = window.lcMpy ? window.lcMpy() : getMpModule()
        .then(function(mjs) { return mjs.loadMicroPython({ stdout: function(){}, stderr: function(){} }); });
    }
    var mpP = window._lcMpReady;

    window._lcStepsResult = null;
    window._lcStepsTouched = "[]";   /* declared here: the bridge only sets what exists */
    return mpP.then(function(mp) {
      var runFn = mp.runPython || mp.exec || mp.pyexec || mp.run;
      var jsonStr, runErr = null;
      try { if (runFn) jsonStr = runFn.call(mp, fullCode); } catch(e) { runErr = e; }
      if (jsonStr == null) jsonStr = window._lcStepsResult;
      var results = [];
      try { results = JSON.parse(jsonStr) || []; } catch(e) {}
      tools.forEach(function (t) { try { if (t.after) t.after(card); } catch (e) { if (window.console) console.error("[lc feature tool]", e); } });

      var builtinResults = results.slice(0, 2);
      var userResults    = results.slice(2);
      var allPass = true;
      /* NO RESULTS IS NOT A PASS. When the interpreter throws before the
         first step (a syntax error in the runtime, a build that will not
         load), nothing came back — and an empty list used to paint every
         step "○" and the card green (found 2026-09-16, a runtime edit that
         did not parse "passed" every proof on the page). Say what fell
         over, in the engine's voice, and turn red. */
      if (!results.length) {
        allPass = false;
        var first = stepEls[0];
        if (first) {
          var eDiv = document.createElement("div");
          eDiv.className = "lc-feature-step-err";
          eDiv.textContent = engineErrText(runErr ? (runErr.message || String(runErr)) : "the run returned nothing");
          first.querySelector(".lc-feature-step-row").insertAdjacentElement("afterend", eDiv);
        }
      }

      /* show user step results — one at a time, at the card's pace */
      var pace = paceOf(card), bar = progressBar(card, pace > 0 && stepEls.length > 0);
      var paintStep = function(s, i) {
        var r = userResults[i];
        var icon = s.querySelector(".lc-feature-step-icon");
        if (!r) { icon.className = "lc-feature-step-icon skip"; icon.textContent = "○"; return; }
        if (r.status === "pass") {
          icon.className = "lc-feature-step-icon pass"; icon.textContent = "✓";
        } else {
          allPass = false;
          icon.className = "lc-feature-step-icon fail"; icon.textContent = "✗";
          var errDiv = document.createElement("div");
          errDiv.className = "lc-feature-step-err";
          /* Two audiences, two failures (same rule as the legacy runner
             below): an AssertionError is the page talking to the LEARNER —
             show its message alone. Anything else is the ENGINE falling
             short of the page — a site serving an older runtime than the
             content expects. Never hand a learner that traceback. */
          var rawErr = (r.error || "failed").trim();
          if (rawErr.indexOf("AssertionError") >= 0) {
            errDiv.textContent = rawErr.replace(/^.*AssertionError:?\s*/, "") || "assertion failed";
          } else {
            errDiv.textContent = failedAbove(s) ? WAITS : engineErrText(rawErr);
          }
          s.querySelector(".lc-feature-step-row").insertAdjacentElement("afterend", errDiv);
        }
      };

      /* A non-assertion failure is the page's CHECK falling over, not the learner
     failing. There are two reasons for that and they need different words:

       · the page asks the runtime for something it does not have — usually an
         author's slip (Datagrid has row_count, not count), sometimes a page
         genuinely newer than the deployed engine
       · anything else — a real error inside the check

     The old text asserted the first cause AND prescribed a cure: "after the
     next publish, reload and run again". When the cause was a typo, Michel
     published, nothing changed, and the message had sent him after a fix that
     could never work (2026-08-06). Never prescribe an action that may not
     help: name what happened and say whose problem it is. */
  /* A STEP THAT FELL BECAUSE THE ONE ABOVE DID (Michel, 2026-12-09, Richard on
     Module 06 page 1: "When" said what was missing, then "Then" read
     self.grid, never set, and blamed "the page's bug, not yours"). A non-
     assertion error after a red step of the same scenario is that red step's
     echo: say so, never blame the page. */
  function failedAbove(s) {
    for (var p = s.previousElementSibling; p; p = p.previousElementSibling) {
      if (p.classList.contains("lc-feature-scenario")) return false;
      if (p.querySelector(".lc-feature-step-icon.fail")) return true;
    }
    return false;
  }
  var WAITS = "\u2191 Waits for the step above \u2014 fix that one first, then run again.";
  function engineErrText(raw) {
    var e = String(raw || "").trim();
    /* NOTHING THERE IS NOT THE ENGINE'S FAULT (Michel, 2026-11-15, Module 09
       page 1: "say there: missing … component"). A step that reads .row_count
       of a list the page does not have yet gets None — the step before it
       already said what is missing; the page is not broken, it is unfinished.
       Say that, in the learner's words, never "the page's bug". */
    var none = /'NoneType' object has no attribute '([\w]+)'/.exec(e);
    if (none) {
      return "\ud83e\udde9 Missing \u2014 this step reads " + none[1] + " of a component that is not on the "
           + "page yet. The step above says which one.";
    }
    /* …and a component asked BY NAME that the page does not hold (Michel,
       2026-11-17, Module 09 page 2: "it should not address the engine but say
       if something is missing") — self.page.my_list before the list is there */
    var gone = /no component or #id='([\w-]+)' on this page/.exec(e);
    if (gone) {
      return "🧩 Missing — nothing named " + gone[1] + " on the page yet.";
    }
    if (/AttributeError|NameError|has no attribute/.test(e)) {
      return "\u2699\ufe0f Not you — this page's own check asks for something the engine "
           + "does not have, so it cannot run. That is the page's bug, not yours. "
           + "(" + e + ")";
    }
    return "\u2699\ufe0f Not you — this page's check could not run. That is the page's "
         + "bug, not yours. (" + e + ")";
  }

  var finish = function() {
      /* show built-in check results as a footer — always, pass or fail */
      var body = card.querySelector("[data-lc-body]");
      var oldFooter = card.querySelector(".lc-feature-builtin-footer");
      if (oldFooter) oldFooter.parentNode.removeChild(oldFooter);
      var footer = document.createElement("div");
      footer.className = "lc-feature-builtin-footer";
      builtinResults.forEach(function(r) {
        var row = document.createElement("div");
        row.className = "lc-feature-builtin-row " + (r.status === "pass" ? "pass" : "fail");
        row.textContent = (r.status === "pass" ? "✓ " : "✗ ") + r.label;
        if (r.status !== "pass") { allPass = false; row.title = r.error; }
        footer.appendChild(row);
      });
      if (body) body.appendChild(footer);

      paintSaved(card, allPass);
      if (bar) { bar.firstChild.style.width = "100%"; bar.setAttribute("data-verdict", allPass ? "passing" : "failing"); }
      setCardStatus(card, allPass ? "passing" : "failing");
      if (runBtn) { runBtn.disabled = false; runBtn.textContent = "▶ Run"; }
      };
      /* THE RUN IS OVER WHEN THE VERDICT IS BOOKED, not when the reveal is
         scheduled: whoever waits on this promise (the save that re-runs a
         proof, then writes the record again) must see the green already
         booked, or the bench holds the count from before (bench_session
         "books only once they are saved", caught 2026-09-24). */
      return new Promise(function(done) {
        (function reveal(i) {
          if (i >= stepEls.length) {
            finish();
            /* what each step said, for whoever runs the card from code — Doc's
               build reads the Then a step must turn green, and its message */
            done(Array.prototype.map.call(stepEls, function (s, k) {
              var r = userResults[k] || null, kw = (s.querySelector(".lc-feature-step-keyword") || {}).textContent || "";
              var tx = (s.querySelector(".lc-feature-step-text") || {}).textContent || "";
              var er = s.querySelector(".lc-feature-step-err");
              return { label: (kw + " " + tx).trim(), text: tx.trim(), status: r ? r.status : "skip",
                       message: er ? er.textContent : "" };
            }));
            return;
          }
          paintStep(stepEls[i], i);
          if (bar) bar.firstChild.style.width = Math.round((i + 1) * 100 / stepEls.length) + "%";
          if (pace) setTimeout(function() { reveal(i + 1); }, pace); else reveal(i + 1);
        })(0);
      });
    }).catch(function() {
      setCardStatus(card, "failing");
      if (runBtn) { runBtn.disabled = false; runBtn.textContent = "▶ Run"; }
    });
  }

  /* a card run from code, as a reader's ▶ would: resolves with its steps */
  window.lcRunFeature = function (card) {
    if (!card) return Promise.resolve([]);
    var btn = card.querySelector(".lc-feature-run-btn");
    return btn ? runFeatureNew(card, btn) : Promise.resolve([]);
  };

  /* ── Run all step chunks for one card (returns Promise) ─────────────────────── */
  function runFeature(card, runBtn) {
    var stepEls = card.querySelectorAll(".lc-feature-step.has-impl");
    stepEls.forEach(function(s) {
      s.querySelector(".lc-feature-step-icon").className = "lc-feature-step-icon";
      s.querySelector(".lc-feature-step-icon").textContent = "●";
      s.querySelector(".lc-feature-step-time").textContent = "";
      var err = s.querySelector(".lc-feature-step-err");
      if (err) err.parentNode.removeChild(err);
    });
    setCardStatus(card, "pending");
    if (runBtn) { runBtn.disabled = true; runBtn.textContent = "…"; }
    window._lcStepsTouched = "[]";

    return (window.lcMpy ? window.lcMpy() : getMpModule()
      .then(function(mjs) {
        return mjs.loadMicroPython({ stdout: function(){}, stderr: function(){} });
      }))
      .then(function(mp) {
        var allPass = true, stopped = false;
        stepEls.forEach(function(s) {
          var icon = s.querySelector(".lc-feature-step-icon");
          var timeEl = s.querySelector(".lc-feature-step-time");
          if (stopped) { icon.className = "lc-feature-step-icon skip"; icon.textContent = "○"; return; }
          var code = s._lcPyCode || "";
          var t0 = Date.now();
          try {
            mp.runPython(code);
            icon.className = "lc-feature-step-icon pass"; icon.textContent = "✓";
            timeEl.textContent = (Date.now() - t0) + "ms";
          } catch (e) {
            allPass = false; stopped = true;
            icon.className = "lc-feature-step-icon fail"; icon.textContent = "✗";
            timeEl.textContent = (Date.now() - t0) + "ms";
            var errDiv = document.createElement("div");
            errDiv.className = "lc-feature-step-err";
            /* Two audiences, two failures. An AssertionError is the page
               talking to the LEARNER — show its message, nothing else.
               Anything else (AttributeError, NameError…) is the ENGINE
               falling short of the page — usually a site serving an older
               runtime than the content expects. A learner must never face
               that as a traceback. */
            var raw = (e.message || String(e)).trim();
            var lines = raw.split("\n").filter(function(l){ return l.trim(); });
            var last = lines.length ? lines[lines.length - 1] : raw;
            if (last.indexOf("AssertionError") >= 0) {
              errDiv.textContent = last.replace(/^.*AssertionError:?\s*/, "") || "assertion failed";
            } else {
              errDiv.textContent = failedAbove(s) ? WAITS : engineErrText(last);
            }
            s.querySelector(".lc-feature-step-row").insertAdjacentElement("afterend", errDiv);
          }
        });
        paintSaved(card, allPass);
      setCardStatus(card, allPass ? "passing" : "failing");
        if (runBtn) { runBtn.disabled = false; runBtn.textContent = "▶ Run"; }
        return allPass;
      })
      .catch(function() {
        setCardStatus(card, "failing");
        if (runBtn) { runBtn.disabled = false; runBtn.textContent = "▶ Run"; }
        return false;
      });
  }

  /* ── Build a <pre><code> with Prism highlighting ────────────────────────────────── */
  /* ── GIVEN / WHEN / THEN, IN THE FLOW'S OWN COLOURS ─────────────────
     Michel, 2026-08-11: a step's words carry the same grammar the event
     flow does, so they should wear the same paint. What is NOT done here
     is guessing which words mean what — that would be confidently wrong
     in front of a learner. The KEYWORD already says it:

         Given …  ⚡ a state   When …  🗣️ command     Then …  ⚡ event

     and only MARKED words are painted — `backticked` or **bold** — so the
     author chooses what matters. An IAL after the mark overrides the
     default: **is open**{: .event } inside a Given. And/But inherit the
     last real keyword. Everything else renders as ordinary markdown. */
  /* Given = event (Michel, 2026-10-03): a Given is a STATE — something
     that already became true — so it wears the event's orange, as Then
     does; only When, the command, is blue. Data has no keyword of its own:
     mark a word {: .data } to paint it. */
  var GWT = { given: "event", when: "command", then: "event" };
  var lastGwt = "";
  var MARK = /(?:\*\*([^*]+)\*\*|`([^`]+)`)(?:\{:\s*\.([a-z_]+)\s*\})?/g;

  function paintGwt(text, keyword) {
    var esc = window.lcEscapeHtml || function (x) { return String(x); };
    var fallback = GWT[String(keyword || "").toLowerCase()] || "";
    var kindOf = window.lcFlowKind || function () { return ""; };
    return esc(text).replace(MARK, function (m, bold, code, cls) {
      var word = bold != null ? bold : code;
      var kind = cls ? kindOf(cls) : fallback;
      if (!kind)
        return bold != null ? "<strong>" + word + "</strong>" : "<code>" + word + "</code>";
      return "<mark class='lc-gwt lc-ef-" + kind + "' data-kind='" + kind + "'>" +
             word + "</mark>";
    });
  }

  /* A STEP'S PYTHON ON THE CODE CARDS' GRAY, painted by the shared painter
     (Michel, 2026-10-10: "the feature's stepdefs in python should also be in
     grayed background with colored syntax") — no CDN to wait for. Prism
     stays the fallback for a page without the painter. */
  function buildPyPre(code) {
    var pre = document.createElement("pre");
    var codeEl = document.createElement("code");
    if (window.lcPaintCodeLine) {
      pre.className = "lc-md-paint";
      codeEl.innerHTML = String(code).split("\n").map(function (l) {
        return "<span class='ln'>" + window.lcPaintCodeLine(l, "python") + "</span>";
      }).join("\n");
      pre.appendChild(codeEl);
      return pre;
    }
    codeEl.className = "language-python";
    codeEl.textContent = code;
    pre.appendChild(codeEl);
    var loader = window.lcLoadPrism || function() { return Promise.resolve(); };
    loader().then(function() {
      if (window.Prism && window.Prism.languages && window.Prism.languages.python) {
        try { window.Prism.highlightElement(codeEl); } catch (e) {}
      }
    });
    return pre;
  }

  /* A tag NAMES a thing — a component, a concern — and the platform's names
     are snake_case (doctrine 2). "impact_map" is how the author writes it
     and how a filter matches it; "impact map" is how a reader reads it. The
     chip shows the reader's version, data-tag keeps the author's. */
  function tagLabel(t) { return t.replace(/_/g, " "); }

  /* ── The page's tags, beside its title ────────────────────────────────────
     A page's tags live on its features, which are hidden by default — so the
     folder card showed them and the page itself showed nothing (Michel,
     2026-08-12: *"I see no tag there!!!"*). They go INSIDE the h1, so the
     title keeps its line and the page keeps its shape. Read before the cards
     upgrade: upgrading replaces the block, taking the attribute with it. */
  /* ADDITIVE, so a section built later adds its own (Michel, 2026-11-04:
     Empathise keeps both proofs in "!" accordion panels, rendered after the
     page — the title showed no tags). `from` is where to read tags= (the
     panel's body), `root` the page whose h1 wears them. */
  function paintTitleTags(root, from) {
    var h1 = root.querySelector("main h1") || root.querySelector("h1");
    if (!h1) return;
    var order = [];
    (from || root).querySelectorAll(".feature[tags]").forEach(function (el) {
      (el.getAttribute("tags") || "").split(",").forEach(function (t) {
        var v = t.trim();
        if (v && order.indexOf(v) < 0) order.push(v);
      });
    });
    if (!order.length) return;
    var span = h1.querySelector(".lc-title-tags");
    if (!span) { span = document.createElement("span"); span.className = "lc-title-tags"; h1.appendChild(span); }
    order.forEach(function (v) {
      if (span.querySelector(".lc-title-tag[data-tag='" + v.replace(/'/g, "") + "']")) return;
      var chip = document.createElement("span");
      chip.className = "lc-title-tag";
      chip.setAttribute("data-tag", v);
      chip.textContent = tagLabel(v);
      span.appendChild(chip);
    });
  }

  /* ── src="other.md#proof_id" — ANOTHER LESSON'S PROOF, RUN HERE ─────────
     A later page re-runs an earlier page's proof without a copy that could
     drift from it: one source of truth. The file is read through the
     runner's own road (relative to the file on screen, same keys), the
     ```gherkin fence whose decoration carries #proof_id is lifted out, and
     the card is built from it exactly as if it were written here — so its
     steps' self.page.<id> are THIS page's blocks. The embedding line's
     knobs (visible, grades, tags, celebration…) are the card's knobs; its
     id is the proof's own unless the line names another. */
  function gherkinById(md, fid) {
    var lines = md.split("\n"), want = new RegExp("(^|\\s)#" + fid + "(?=[\\s}])");
    for (var i = 0; i < lines.length; i++) {
      var open = /^\s*(`{3,}|~{3,})\s*gherkin\b/.exec(lines[i]);
      if (!open) continue;
      var fence = open[1].charAt(0), j = i + 1;
      for (; j < lines.length; j++) {
        var c = lines[j].trim();
        if (c.length >= open[1].length && c === fence.repeat(c.length)) break;
      }
      var ial = (lines[j + 1] || "").trim();
      /* blank quoted values first: the # in title="Step #1" names nothing */
      if (/^\{:.*\}$/.test(ial) && want.test(ial.replace(/"[^"]*"/g, '""')))
        return lines.slice(i + 1, j).join("\n");
      i = j;
    }
    return null;
  }
  function embedFeature(el) {
    var ref = el.getAttribute("src"), hash = ref.indexOf("#");
    var file = hash >= 0 ? ref.slice(0, hash) : ref, fid = hash >= 0 ? ref.slice(hash + 1) : "";
    function fail(msg) {
      el.className = "lc-feature-embed-err";
      el.textContent = "⚠️ " + msg;
    }
    if (!file || !/^[A-Za-z][\w-]*$/.test(fid))
      return fail("src=\"" + ref + "\" should name a page and a proof: other.md#proof_id");
    if (!window.lcLoadRelMd || !el.closest("[data-lc-src]"))
      return fail("The proof " + ref + " can only be read on a course page.");
    window.lcLoadRelMd(el, file).then(function (md) {
      var text = gherkinById(md, fid);
      if (text == null) return fail("No proof #" + fid + " in " + file + ".");
      if (!el.id) el.id = fid;
      el._lcText = text;
      delete el.dataset.lcFeatureUpgraded;
      var root = el.closest("[data-lc-src]");
      upgradeFeature(el);
      /* it arrived after the page's census: recount the suite, republish
         the page's feature scopes to the cells */
      buildSuite(root);
      if (window.lcCellsRescan) window.lcCellsRescan();
    }, function (err) {
      fail("Could not read " + file + (err && err.status ? " (" + err.status + ")" : "") + " for the proof #" + fid + ".");
    });
  }

  /* ── Upgrade a .feature element into a card ──────────────────────────────────────────── */
  function upgradeFeature(el) {
    if (el.dataset.lcFeatureUpgraded) return;
    el.dataset.lcFeatureUpgraded = "1";
    if (el.getAttribute("src") && el._lcText == null) return embedFeature(el);

    var status  = el.getAttribute("status") || "";
    var tagsRaw = el.getAttribute("tags") || "";
    var code    = el.querySelector("code");
    var text    = el._lcText != null ? el._lcText : (code ? code.textContent : el.textContent);
    var rows    = parseGherkinRows(text);

    var featureName = "";
    for (var ri = 0; ri < rows.length; ri++) {
      if (rows[ri].kind === "feature") { featureName = rows[ri].text; break; }
    }
    if (!featureName) featureName = text.trim().split("\n")[0].replace(/^Feature:\s*/i, "").trim() || "Feature";

    var badgeHtml = status
      ? "<span class='lc-feature-badge lc-feature-badge-" + status + "' data-lc-badge>" + status + "</span>"
      : "<span class='lc-feature-badge' data-lc-badge style='display:none'></span>";

    var tagsHtml = "";
    if (tagsRaw) {
      tagsHtml = "<span class='lc-feature-tags'>"
        + tagsRaw.split(",").map(function(t) {
            var v = t.trim();
            return "<span class='lc-feature-tag' data-tag='" + v + "'>" + tagLabel(v) + "</span>";
          }).join("") + "</span>";
    }

    var lcId = el.getAttribute("id") || "";
    /* Hidden by default: a .feature is a spec/test, not learner-facing content.
       It only shows when the author opts in with visible="true" (or a .visible
       class). Inside the editor preview it always shows so authors can work. */
    var inEditor  = el.closest && el.closest("#ed-preview, #ed-feat-preview");
    var visAttr   = el.getAttribute("visible");
    var isVisible = !!inEditor || el.classList.contains("visible") || (visAttr != null && visAttr !== "false");
    var card = document.createElement("div");
    card.className = "lc-feature" + (status ? " lc-feature-" + status : "") + (isVisible ? "" : " lc-feature-hidden");
    card._lcHidden = !isVisible;
    if (lcId) card.setAttribute("data-lc-id", lcId);
    var celebration = el.getAttribute("celebration");
    if (celebration) card.setAttribute("data-celebration", celebration);
    /* pace="ms": the checks land one at a time — 300 by default, 0 for
       natural speed, more when a lesson wants the suspense (Michel,
       2026-09-23: "so learners can see the progression") */
    var pace = el.getAttribute("pace");
    if (pace != null && pace !== "") card.setAttribute("data-pace", pace);
    /* grades="<slot id>": this check GRADES a bench slot. The learner owns
       the file in the slot, so a check living inside it could be weakened
       or deleted — self-assessment through the back door. The lesson's
       check is in the vault and cannot be edited by the person it marks,
       which is why the slot only turns green when THIS card passes
       (Michel, 2026-08-11). */
    var grades = el.getAttribute("grades");
    if (grades) card.setAttribute("data-grades", grades);
    /* saves="a, b": data a step reads INDIRECTLY (through a page global,
       say) that a green still stands on. The direct case needs nothing —
       the run records what its steps read; see unsavedBehind. */
    var saves = el.getAttribute("saves");
    if (saves) card.setAttribute("data-saves", saves);
    /* tools="impact": the plug-ins this card wears, by name (see featureTools) */
    if (el.getAttribute("tools")) card.setAttribute("data-lc-tools", el.getAttribute("tools"));
    /* flow="<flow-id>": this feature CHECKS that event flow — Given is the
       setup, When the command, Then the event. The x-ray reads data-flow
       and draws the pipe (Michel, 2026-08-23). */
    var flowRef = el.getAttribute("flow");
    if (flowRef) card.setAttribute("data-flow", flowRef);
    card._lcFeatureName = featureName;
    card._lcFeatureTags = tagsRaw ? tagsRaw.split(",").map(function(t){ return t.trim(); }) : [];
    /* THE FEATURE IS A DOCUMENT TOO. Its title and its Gherkin — the request,
       without the :::python bodies — are published on the card, so a cell
       ({= gate.text }), an agent bound to it, and a map leaf read the
       feature as written, the way they read a persona or a pitch. */
    card.setAttribute("data-title", featureName);
    card.setAttribute("data-gherkin", text.replace(/^[ \t]*:::python[\s\S]*?^[ \t]*:::[ \t]*$/gm, "").replace(/\n{3,}/g, "\n\n").trim());
    /* wanted = the problem space's word: steps written, none implemented.
       It is page state from the first paint (a map leaf reads it), unlike
       passing/failing, which only a run may claim. */
    if (status === "wanted") card.setAttribute("data-status", "wanted");

    card.innerHTML =
      "<div class='lc-feature-header'>"
        + "<span class='lc-feature-name'>" + featureName + "</span>"
        + badgeHtml + tagsHtml
      + "</div>"
      + "<div class='lc-feature-body' data-lc-body></div>";

    var body = card.querySelector("[data-lc-body]");
    var hasSteps = rows.some(function(r) { return r.kind === "step"; });
    var hasInlineCode = rows.some(function(r) { return r.kind === "step" && r.code; });

    if (hasSteps) {
      var stepsDiv = document.createElement("div");
      stepsDiv.className = "lc-feature-steps";
      rows.forEach(function(r) {
        if (r.kind === "feature") return;
        if (r.kind === "scenario") {
          var sh = document.createElement("div"); sh.className = "lc-feature-scenario";
          var kw = document.createElement("span"); kw.className = "lc-feature-scenario-kw"; kw.textContent = r.keyword + ": ";
          var st = document.createElement("span"); st.className = "lc-feature-scenario-title"; st.textContent = r.text;
          sh.appendChild(kw); sh.appendChild(st); stepsDiv.appendChild(sh);
        } else if (r.kind === "story") {
          var sh2 = document.createElement("div"); sh2.className = "lc-feature-story";
          sh2.innerHTML = "<span class='lc-feature-story-keyword'>" + r.keyword + "</span><span class='lc-feature-story-text'>" + r.text + "</span>";
          stepsDiv.appendChild(sh2);
        } else if (r.kind === "narrative") {
          var nh = document.createElement("div"); nh.className = "lc-feature-narrative";
          nh.textContent = r.text; stepsDiv.appendChild(nh);
        } else if (r.kind === "step") {
          var isAnd = /^(And|But)$/i.test(r.keyword);
          if (!isAnd) lastGwt = r.keyword;
          /* the keyword itself wears the flow's paint — Given ⚡ a state,
             When 🗣️ command, Then ⚡ event — the same palette the story's
             notes wear, so one grammar shows twice (Michel, 2026-08-23) */
          var kwKind = GWT[String(isAnd ? lastGwt : r.keyword).toLowerCase()] || "";
          var stepEl = document.createElement("div"); stepEl.className = "lc-feature-step" + (isAnd ? " lc-step-and" : "");
          stepEl.innerHTML =
            "<div class='lc-feature-step-row'>"
              + "<span class='lc-feature-step-icon'>●</span>"
              + "<span class='lc-feature-step-keyword" + (kwKind ? " lc-kw-" + kwKind : "") + "'>" + r.keyword + "</span>"
              + "<span class='lc-feature-step-text'>" + paintGwt(r.text, isAnd ? lastGwt : r.keyword) + "</span>"
              + "<span class='lc-feature-step-time'></span>"
            + "</div>";
          if (r.code) {
            var bodyCode = r.code.replace(/^\n+|\n+$/g, "");
            var dedented = bodyCode.replace(/^(    |\t)/gm, "");
            stepEl.classList.add("has-impl");
            stepEl._lcPyCode = dedented;
            var implDiv = document.createElement("div");
            implDiv.className = "lc-feature-step-impl";
            implDiv.appendChild(buildPyPre(dedented));
            stepEl.appendChild(implDiv);
            stepEl.querySelector(".lc-feature-step-row").addEventListener("click", function() {
              implDiv.classList.toggle("open");
            });
          }
          stepsDiv.appendChild(stepEl);
        }
      });
      body.appendChild(stepsDiv);

      if (hasInlineCode) {
        var runBtn2 = document.createElement("button");
        runBtn2.className = "lc-feature-run lc-feature-run-btn";
        runBtn2.textContent = "▶ Run";
        card.querySelector(".lc-feature-header").appendChild(runBtn2);
        (function(btn) {
          btn.addEventListener("click", function() { runFeatureNew(card, btn); });
        })(runBtn2);
      } else if (status === "wanted") {
        /* a request, not a test yet: nothing to run, and nothing to pretend */
      } else {
        /* steps exist but none implemented — pending runner */
        var pendingBtn = document.createElement("button");
        pendingBtn.className = "lc-feature-run lc-feature-run-pending";
        pendingBtn.textContent = "▶ Run";
        card.querySelector(".lc-feature-header").appendChild(pendingBtn);
        (function(btn) {
          btn.addEventListener("click", function() {
            card.querySelectorAll(".lc-feature-step").forEach(function(s) {
              var icon = s.querySelector(".lc-feature-step-icon");
              if (icon) { icon.className = "lc-feature-step-icon"; icon.textContent = "○"; }
            });
            setCardStatus(card, "pending");
          });
        })(pendingBtn);
      }
    } else {
      var cloned = el.cloneNode(true);
      cloned.removeAttribute("status"); cloned.removeAttribute("tags"); cloned.classList.remove("feature");
      body.appendChild(cloned);
    }

    el.parentNode.replaceChild(card, el);
    /* the reader's own last run outranks the author's declaration — restore
       it once the card is in the document, so the position key is stable */
    restoreResult(card);
  }

  /* ── Upgrade a .steps element — attach to preceding card ────────────────────────── */
  function upgradeSteps(el) {
    var code   = el.querySelector("code");
    var pyText = code ? code.textContent : el.textContent;
    var chunks = parsePyChunks(pyText);

    var card = null, sib = el.previousElementSibling;
    while (sib) {
      if (sib.classList.contains("lc-feature")) { card = sib; break; }
      if (!sib.textContent.trim()) { sib = sib.previousElementSibling; continue; }
      break;
    }

    if (card && chunks.length) {
      var stepEls = card.querySelectorAll(".lc-feature-step");
      chunks.forEach(function(chunk, idx) {
        if (idx >= stepEls.length) return;
        var stepEl = stepEls[idx];
        stepEl.classList.add("has-impl");
        stepEl._lcPyCode = chunk;
        var implDiv = document.createElement("div");
        implDiv.className = "lc-feature-step-impl";
        implDiv.appendChild(buildPyPre(chunk));
        stepEl.appendChild(implDiv);
        stepEl.querySelector(".lc-feature-step-row").addEventListener("click", function() {
          implDiv.classList.toggle("open");
        });
      });

      var runBtn = document.createElement("button");
      runBtn.className = "lc-feature-run";
      runBtn.textContent = "▶ Run";
      card.querySelector(".lc-feature-header").appendChild(runBtn);
      runBtn.addEventListener("click", function() { runFeature(card, runBtn); });
    }

    el.parentNode.removeChild(el);
  }

  /* ── Build the suite dashboard ───────────────────────────────────────────────────────────── */
  function buildSuite(root) {
    /* a late card (src=) rebuilds the root's suite — never a second one */
    if (root && root._lcSuite) { root._lcSuite.remove(); root._lcSuite = null; }
    /* collect all runnable cards in DOM order within this root */
    var allCards = (root || document).querySelectorAll(".lc-feature");
    var runnable = [];
    allCards.forEach(function(c) { if (c.querySelector(".lc-feature-run") && !c._lcHidden) runnable.push(c); });
    if (runnable.length < 2) return;

    var suite = document.createElement("div");
    suite.className = "lc-feature-suite";

    /* header */
    var hdr = document.createElement("div");
    hdr.className = "lc-suite-header";
    hdr.innerHTML =
      "<span class='lc-suite-title'>Test Suite</span>"
      + "<span class='lc-suite-summary'></span>"
      + "<button class='lc-suite-run'>▶ Run All</button>";
    suite.appendChild(hdr);

    /* one row per runnable card */
    runnable.forEach(function(card) {
      var tags = (card._lcFeatureTags || []);
      var tagsHtml = tags.map(function(t) {
        return "<span class='lc-suite-row-tag' data-tag='" + t + "'>"
          + t.replace(/_/g, " ") + "</span>";
      }).join("");

      var row = document.createElement("div");
      row.className = "lc-suite-row";
      row.innerHTML =
        "<span class='lc-suite-row-icon'>●</span>"
        + "<span class='lc-suite-row-name'>" + (card._lcFeatureName || "Feature") + "</span>"
        + (tagsHtml ? "<span class='lc-suite-row-tags'>" + tagsHtml + "</span>" : "")
        + "<span class='lc-suite-row-arrow'>↓</span>";
      suite.appendChild(row);

      /* scroll to card on click */
      row.addEventListener("click", function() {
        card.scrollIntoView({ behavior: "smooth", block: "center" });
      });

      /* cross-link card ↔ row for live status updates */
      card._lcSuiteRow = row;
      card._lcSuiteEl  = suite;

      /* reflect initial status in row icon */
      var initStatus = card.classList.contains("lc-feature-passing") ? "passing"
                     : card.classList.contains("lc-feature-failing")  ? "failing"
                     : card.classList.contains("lc-feature-pending")  ? "pending" : "";
      if (initStatus) setCardStatus(card, initStatus);
      /* …then the reader's own last run, which outranks the declaration */
      restoreResult(card);
    });

    /* Run All */
    hdr.querySelector(".lc-suite-run").addEventListener("click", function() {
      var runAllBtn = this;
      runAllBtn.disabled = true; runAllBtn.textContent = "…";
      var chain = Promise.resolve();
      runnable.forEach(function(card) {
        chain = chain.then(function() {
          var btn = card.querySelector(".lc-feature-run");
          if (btn && btn.classList.contains("lc-feature-run-pending")) {
            btn.click();
            return Promise.resolve();
          }
          var isNew = !!(btn && btn.classList.contains("lc-feature-run-btn"));
          return isNew ? runFeatureNew(card, btn) : runFeature(card, btn);
        });
      });
      chain.then(function() {
        runAllBtn.disabled = false; runAllBtn.textContent = "▶ Run All";
        updateSuiteSummary(suite);
      }).catch(function() {
        runAllBtn.disabled = false; runAllBtn.textContent = "▶ Run All";
      });
    });

    /* insert before the first runnable card */
    runnable[0].parentNode.insertBefore(suite, runnable[0]);
    if (root) root._lcSuite = suite;
    updateSuiteSummary(suite);
  }

  /* ── Main init (accepts an optional root for preview) ────────────────────────────── */
  function init(root) {
    root = root || document;
    if (root === document) paintTitleTags(root);   /* while the blocks still carry tags= */
    root.querySelectorAll(".feature").forEach(upgradeFeature);
    root.querySelectorAll(".steps").forEach(upgradeSteps);
    buildSuite(root);
  }

  /* ── Boot on the real page ─────────────────────────────────────────────────────────────── */
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", function() { init(document); });
  } else {
    init(document);
  }

  /* ── Register with editor preview pipeline ───────────────────────────────────────── */
  var _origScan = window.lcScanElement;
  window.lcScanElement = function(root) {
    if (_origScan) _origScan(root);
    /* A COURSE PAGE IS A PAGE TOO. Lesson pages arrive through the runner, so
       their h1 does not exist at DOMContentLoaded — they get their tags here
       instead. Page-level render only (#lc-run): an embedded demo or an
       editor preview must never stamp its host page's title. */
    if (root && root.id === "lc-run") paintTitleTags(root);
    /* a "!" accordion panel, built after its page: its proofs tag the page */
    else if (root && root.getAttribute && root.getAttribute("data-lc-eager") === "1") {
      var page = (root.closest && root.closest("#lc-run")) || document;
      paintTitleTags(page, root);
    }
    root.querySelectorAll(".feature").forEach(upgradeFeature);
    root.querySelectorAll(".steps").forEach(upgradeSteps);
    buildSuite(root);
  };

})();
</script>
