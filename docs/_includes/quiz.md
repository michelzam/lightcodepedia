{%- comment -%}
Quiz widget.

Single-choice (immediate feedback, click again to retry):
  - Bolds the text
  - Starts a new slide
  - Makes text smaller
  {: .quiz correct="2" }

`[x]` / `[ ]` GitHub-style task-list syntax works as sugar for `correct=`:
  - [ ] Bolds the text
  - [x] Starts a new slide
  - [ ] Makes text smaller
  {: .quiz }

Multi-select (toggle options, hit Check to grade) — square boxes signal multi:
  - [ ] Apples
  - [x] Carrots
  - [ ] Steak
  - [x] Spinach
  {: .quiz multi="true" }

Per-option explanation: nest a blockquote under each option (kramdown
requires blank lines around it). Shown only after the option is graded.
  - First option

    > Wrong because foo.

  - Second option

    > Right because bar.
  {: .quiz correct="2" }

Quizzes report their state to window.lcQuizScore (see _includes/score.md).
Auto-included by docs/_layouts/default.html on every page.
{%- endcomment -%}

<style>
.lc-quiz-pagenav { display: flex; align-items: center; gap: .6em; margin: .3em 0 1em; color: #64748b; font-size: .9em; }
.lc-quiz-pg { border: 1px solid #e2e8f0; background: #fff; color: #475569; border-radius: 999px; width: 1.9em; height: 1.9em; cursor: pointer; font: inherit; line-height: 1; }
.lc-quiz-pg:hover:not(:disabled), .lc-quiz-pg:focus-visible { border-color: #0066cc; color: #0066cc; outline: none; }
.lc-quiz-pg:disabled { opacity: .3; cursor: default; }
ul.lc-quiz, ol.lc-quiz { background: white; border: 1px solid #e5e7eb; border-radius: 8px; padding: 0.5em 0.4em; margin: 1em 0; list-style: none; box-shadow: 0 1px 3px rgba(0,0,0,0.04); }
.lc-quiz li { display: block; padding: 0.55em 0.85em 0.55em 2.2em; margin: 0.15em 0; border-radius: 6px; border: 1px solid transparent; cursor: pointer; position: relative; transition: background 0.15s, border-color 0.15s; line-height: 1.5; }
.lc-quiz li::before { content: "○"; position: absolute; left: 0.75em; top: 0.5em; color: #b0b6bf; font-weight: 600; font-size: 1.15em; line-height: 1.4; }
.lc-quiz li:hover { background: #f5f9ff; border-color: #d0e3f5; }
/* Keyboard users must SEE where they are — an option you can reach but cannot
   locate is only half operable (WCAG 2.4.7). Offset so it reads as a ring
   around the whole option, not a hairline on the border. */
.lc-quiz li:focus-visible { outline: 2px solid #0066cc; outline-offset: 2px; background: #f5f9ff; }
.lc-quiz li > p:first-child { margin: 0; }
.lc-quiz li > p:not(:first-child) { margin: 0.3em 0 0; }

/* single-choice = radio look (default) */
.lc-quiz li.lc-quiz-selected:not(.lc-quiz-correct):not(.lc-quiz-wrong) { background: #f5f9ff; border-color: #d0e3f5; }
.lc-quiz li.lc-quiz-selected:not(.lc-quiz-correct):not(.lc-quiz-wrong)::before { content: "●"; color: #0066cc; }

/* multi-select = checkbox look */
ul.lc-quiz[multi="true"] li::before, ol.lc-quiz[multi="true"] li::before { content: "☐"; font-size: 1.05em; }
ul.lc-quiz[multi="true"] li.lc-quiz-selected:not(.lc-quiz-correct):not(.lc-quiz-wrong)::before,
ol.lc-quiz[multi="true"] li.lc-quiz-selected:not(.lc-quiz-correct):not(.lc-quiz-wrong)::before { content: "☑"; color: #0066cc; }

/* graded states (both modes) */
.lc-quiz li.lc-quiz-correct { background: #e8f5e9; border-color: #4caf50; }
.lc-quiz li.lc-quiz-correct::before { content: "✓"; color: #2e7d32; }
.lc-quiz li.lc-quiz-wrong { background: #ffebee; border-color: #ef5350; }
.lc-quiz li.lc-quiz-wrong::before { content: "✗"; color: #c62828; }

/* explanation blockquote inside an option */
.lc-quiz li > blockquote { display: none; margin: 0.5em 0 0; padding: 0.4em 0.8em; border-left: 3px solid #0066cc; background: rgba(245, 249, 255, 0.85); font-size: 0.88em; color: #444; font-style: italic; border-radius: 0 4px 4px 0; }
.lc-quiz li > blockquote p { margin: 0; }
.lc-quiz li.lc-quiz-correct > blockquote { display: block; border-left-color: #2e7d32; background: rgba(232, 245, 233, 0.6); color: #2e7d32; }
.lc-quiz li.lc-quiz-wrong > blockquote { display: block; border-left-color: #c62828; background: rgba(255, 235, 238, 0.6); color: #b00020; }

.lc-quiz-bar { display: flex; align-items: center; gap: 0.7em; margin: 0.5em 0 1em; padding: 0 0.4em; flex-wrap: wrap; }
.lc-quiz-check { background: #0066cc; color: white; border: none; padding: 0.45em 1.2em; border-radius: 4px; cursor: pointer; font-size: 0.88em; font-weight: 500; transition: background 0.12s; }
.lc-quiz-check:hover { background: #0052a3; }
.lc-quiz-check:disabled { background: #ccc; cursor: not-allowed; }
.lc-quiz-status { font-size: 0.88em; color: #666; }
.lc-quiz-status.lc-quiz-status-correct { color: #2e7d32; font-weight: 500; }
.lc-quiz-status.lc-quiz-status-pending { color: #c62828; }
</style>
<script>
(function(){
  function parseIndices(str) {
    return (str || '').split(',').map(function(s){
      return parseInt(s.trim(), 10) - 1;
    }).filter(function(n){ return !isNaN(n) && n >= 0; });
  }

  function reportScore(quizId, correct, el) {
    /* the answer, on the element, so cells and proofs can see it */
    if (el) {
      el.setAttribute('data-graded', '1');
      el.setAttribute('data-passed', correct ? '1' : '0');
      try { document.dispatchEvent(new CustomEvent('lc-model-changed',
                                                  { detail: { source: 'quiz' } })); } catch (e) {}
    }
    if (window.lcQuizScore && window.lcQuizScore.update) {
      window.lcQuizScore.update(quizId, correct);
    }
    if (el && correct && el.getAttribute('pages')) pageSoon(el);
    // karma: count each unique quiz solved correctly (+5 pts, tracked in localStorage)
    if (correct) {
      var flag = 'lc_quiz_' + quizId;
      if (!localStorage.getItem(flag)) {
        localStorage.setItem(flag, '1');
        var n = parseInt(localStorage.getItem('lc_karma_quizzes') || '0', 10);
        localStorage.setItem('lc_karma_quizzes', String(n + 1));
      }
    }
  }

  var QUIZ_SEQ = 0;

  /* QUIZZES AS PAGES, IN PLACE (Michel, 2026-12-10: "multipage quiz should be
     inplace. When you succeed, you go on the next page who replaces the current
     one (maybe with some discrete arrows to go back?)"). Quizzes that share
     pages="name" are one sequence: only the current one shows, with the
     paragraph right above it as its question; a right answer moves on after a
     moment to read its why; ‹ n / N › go back, and forward again up to the
     furthest answered. The verdicts are untouched (doctrine 5). */
  var PAGED = {};
  function pageQuestion(q) {
    var p = q.previousElementSibling;
    return p && p.tagName === 'P' && !p.classList.contains('lc-quiz') ? p : null;
  }
  function pageDraw(name) {
    var g = PAGED[name]; if (!g) return;
    g.list.sort(function (a, b) { return a.compareDocumentPosition(b) & 4 ? -1 : 1; });
    var n = g.list.length, cur = Math.min(g.cur, n - 1);
    g.list.forEach(function (q, i) {
      var show = i === cur, qp = pageQuestion(q);
      q.style.display = show ? '' : 'none';
      if (qp) qp.style.display = show ? '' : 'none';
    });
    if (!g.nav) {
      g.nav = document.createElement('div');
      g.nav.className = 'lc-quiz-pagenav';
      g.nav.setAttribute('data-pages', name);
      g.nav.innerHTML = "<button type='button' class='lc-quiz-pg' data-d='-1' aria-label='previous question'>‹</button>"
        + "<span class='lc-quiz-pgn'></span>"
        + "<button type='button' class='lc-quiz-pg' data-d='1' aria-label='next question'>›</button>";
      g.nav.addEventListener('click', function (e) {
        var b = e.target.closest && e.target.closest('.lc-quiz-pg');
        if (!b || b.disabled) return;
        g.cur = Math.max(0, Math.min(g.list.length - 1, g.cur + parseInt(b.getAttribute('data-d'), 10)));
        pageDraw(name);
      });
    }
    var here = g.list[cur];
    if (here.nextSibling !== g.nav) here.parentNode.insertBefore(g.nav, here.nextSibling);
    var passed = function (q) { return q.getAttribute('data-passed') === '1'; };
    g.nav.querySelector('.lc-quiz-pgn').textContent = (cur + 1) + ' / ' + n;
    g.nav.querySelector("[data-d='-1']").disabled = cur === 0;
    g.nav.querySelector("[data-d='1']").disabled = cur >= n - 1 || !passed(here);
  }
  function pageJoin(el) {
    var name = el.getAttribute('pages');
    var g = PAGED[name] = PAGED[name] || { list: [], cur: 0, nav: null };
    if (g.list.indexOf(el) < 0) g.list.push(el);
    pageDraw(name);
  }
  function pageSoon(el) {
    var name = el.getAttribute('pages'), g = PAGED[name]; if (!g) return;
    pageDraw(name);                      /* › wakes at once */
    var i = g.list.indexOf(el);
    if (i !== g.cur || i >= g.list.length - 1) return;
    setTimeout(function () { if (g.cur === i) { g.cur = i + 1; pageDraw(name); } }, 1800);
  }

  function upgradeQuiz(el) {
    if (el.dataset.lcQuizUpgraded) return;
    el.dataset.lcQuizUpgraded = '1';
    el.classList.add('lc-quiz');

    var quizId = el.id || ('quiz-' + (++QUIZ_SEQ));
    el.dataset.lcQuizId = quizId;
    /* An author who writes {: .quiz #why_it_matters } has NAMED this quiz, and
       a name is how everything else on the platform addresses a thing. Carrying
       it as data-lc-id lets a cell gate a reward on the answer
       (visible="= why_it_matters.passed") and lets a proof READ the result —
       read only: a score is the learner's, never machine-set (doctrine 5). */
    if (el.id) el.setAttribute('data-lc-id', el.id);
    if (el.getAttribute('pages')) setTimeout(function () { pageJoin(el); }, 0);
    var multi = el.getAttribute('multi') === 'true';
    var correctSet = {};

    var items = Array.prototype.slice.call(el.children).filter(function(c){
      return c.tagName === 'LI';
    });

    // [x] / [ ] syntax detection: GFM-rendered <input> OR default-kramdown literal text
    var bracketSeen = false;
    items.forEach(function(li, idx){
      var cb = li.querySelector('input.task-list-item-checkbox, input[type="checkbox"]');
      if (cb) {
        bracketSeen = true;
        if (cb.checked) correctSet[idx] = true;
        cb.parentNode.removeChild(cb);
        li.classList.remove('task-list-item');
        return;
      }
      var firstP = li.querySelector('p');
      var node = firstP ? firstP.firstChild : li.firstChild;
      if (node && node.nodeType === 3) {
        var m = node.textContent.match(/^\s*\[([ xX])\]\s+/);
        if (m) {
          bracketSeen = true;
          if (m[1].toLowerCase() === 'x') correctSet[idx] = true;
          node.textContent = node.textContent.replace(/^\s*\[[ xX]\]\s+/, '');
        }
      }
    });

    // Fall back to correct="N,M,..." if no [x] markers found
    if (!bracketSeen) {
      parseIndices(el.getAttribute('correct')).forEach(function(i){
        correctSet[i] = true;
      });
    }
    /* several right answers IS a multi quiz — the author shouldn't have to
       say multi="true" on top of marking two [x] (Michel, 2026-07-31): a
       forgotten knob silently turned pick-all-that-apply into radio grading */
    if (Object.keys(correctSet).length > 1) multi = true;
    /* …and the EYE must learn it too: the checkbox look hangs off the
       multi="true" attribute, so an implicitly-multi quiz that never sets
       it grades as multi while showing radio circles — the widget lying
       about its own rules (Michel, 2026-08-01). */
    if (multi) el.setAttribute('multi', 'true');
    el.classList.remove('task-list');

    var selected = {};

    /* THE QUIZ'S MOMENTS (Michel, 2026-11-08, "go stamps"): seen when it scrolls
       into view, first answer, first correct — kept beside the score, never
       in it (doctrine 5: scores are sacred), travelling in the record as one
       line per quiz, so "seen → correct" can be read without an accordion. */
    var MOMENTS = "lc_quiz_moments";
    function momentKey() { return (window.lcPageScores ? window.lcPageScores.norm() : location.pathname) + "#q:" + quizId; }
    function stamp(field) {
      try {
        var all = JSON.parse(localStorage.getItem(MOMENTS) || "{}"), k = momentKey(), m = all[k] || {};
        if (m[field]) return false;
        m[field] = new Date().toISOString(); all[k] = m;
        localStorage.setItem(MOMENTS, JSON.stringify(all));
        return true;
      } catch (e) { return true; }        /* no storage: the page's own memory decides */
    }
    if (window.IntersectionObserver) {
      var seenObs = new IntersectionObserver(function (entries) {
        entries.forEach(function (en) { if (en.isIntersecting) { stamp("seen"); seenObs.disconnect(); } });
      }, { threshold: 0.5 });
      seenObs.observe(el);
    } else stamp("seen");
    /* FIRST TRY RIGHT (Michel, 2026-11-09: "if the first answer is right, we
       display some animated confettis … with a knob, true by default"): the
       quiz speaks the engine's one confetti verb when the first answer and
       the right answer are the same click — never on a reopened page (the
       moment is stamped), never after a wrong pick, never twice. The verdict
       and the score are untouched (doctrine 5). celebration="false" keeps a
       quiz sober; reduced motion gets the verb's quiet ✨. */
    var celebrate = el.getAttribute('celebration') !== 'false';
    function gradeAndReport(allCorrect) {
      var firstTry = !el.dataset.lcQuizGraded && stamp("first");
      el.dataset.lcQuizGraded = '1';
      if (allCorrect) stamp("correct");
      if (allCorrect && firstTry && celebrate && window.lcConfetti) window.lcConfetti(el);
      /* the first answer is told once, to whoever listens — the visits door
         counts it as a check (Michel, 2026-12-09: "I hope we can trace this?") */
      if (firstTry) try { document.dispatchEvent(new CustomEvent('lc-quiz-answered',
        { detail: { id: el.id || '', correct: !!allCorrect } })); } catch (e) {}
      reportScore(quizId, allCorrect, el);
    }

    /* ── Keyboard ────────────────────────────────────────────────────────────
       These options were <li> with a click listener: a keyboard user could not
       answer a quiz at all — the platform's core learning interaction, failing
       WCAG 2.1.1 at Level A. Each option becomes a real radio/checkbox in the
       accessibility tree, reachable by Tab, answered with Enter or Space, and
       arrow keys walk the list. The grading path is untouched: keyboard calls
       exactly the same function the mouse does, so scores cannot diverge. */
    el.setAttribute('role', multi ? 'group' : 'radiogroup');
    function keyable(li, i, activate) {
      li.setAttribute('role', multi ? 'checkbox' : 'radio');
      li.setAttribute('tabindex', '0');
      li.setAttribute('aria-checked', 'false');
      /* An answer is ONE control. Authors put links inside them — a footnote
         ref, a doc link — and a radio containing its own tab stop is
         ambiguous for assistive tech (axe: nested-interactive). Demote the
         descendants: still clickable, no longer a separate tab stop, so Tab
         moves answer to answer the way a learner expects. Footnotes stay
         reachable from the list at the foot of the page. */
      /* A footnote ref is the common case, and demoting its tab stop was
         not enough: a link is a control even at tabindex -1. Inside an
         answer it becomes a plain mark that still opens its popover. */
      li.querySelectorAll('sup[id^="fnref"] > a[href^="#fn:"]').forEach(function (a) {
        var mark = document.createElement('span');
        mark.className = a.className + ' lc-fn-ref';
        mark.setAttribute('data-href', a.getAttribute('href'));
        mark.textContent = a.textContent;
        a.parentNode.replaceChild(mark, a);
      });
      li.querySelectorAll('a[href], button, input, select, textarea, [tabindex]:not([tabindex="-1"])')
        .forEach(function (n) { n.setAttribute('tabindex', '-1'); });
      li.addEventListener('keydown', function (e) {
        var k = e.key;
        if (k === ' ' || k === 'Spacebar' || k === 'Enter') { e.preventDefault(); activate(); return; }
        var fwd = (k === 'ArrowDown' || k === 'ArrowRight');
        var back = (k === 'ArrowUp' || k === 'ArrowLeft');
        if (!fwd && !back) return;
        e.preventDefault();
        var n = items.length;
        var next = items[(i + (fwd ? 1 : n - 1)) % n];
        if (next) next.focus();
      });
    }
    function markChecked() {
      items.forEach(function (o, j) {
        o.setAttribute('aria-checked', selected[j] ? 'true' : 'false');
      });
    }

    if (multi) {
      var bar = document.createElement('div');
      bar.className = 'lc-quiz-bar';
      var checkBtn = document.createElement('button');
      checkBtn.className = 'lc-quiz-check';
      checkBtn.type = 'button';
      checkBtn.textContent = 'Check';
      var status = document.createElement('span');
      status.className = 'lc-quiz-status';
      bar.appendChild(checkBtn);
      bar.appendChild(status);
      el.parentNode.insertBefore(bar, el.nextSibling);

      items.forEach(function(li, i){
        var toggle = function () {
          if (el.querySelector('.lc-quiz-correct, .lc-quiz-wrong')) {
            /* a new pick after a Check: the verdict colours go, the ticks
               stay as the learner left them */
            items.forEach(function(o){ o.classList.remove('lc-quiz-correct', 'lc-quiz-wrong'); });
          }
          if (selected[i]) {
            delete selected[i];
            li.classList.remove('lc-quiz-selected');
          } else {
            selected[i] = true;
            li.classList.add('lc-quiz-selected');
          }
          markChecked();
          status.textContent = '';
          status.className = 'lc-quiz-status';
        };
        li.addEventListener('click', function(e){ e.stopPropagation(); toggle(); });
        keyable(li, i, toggle);
      });

      checkBtn.addEventListener('click', function(){
        var allMatch = true;
        var anyCorrectExists = Object.keys(correctSet).length > 0;
        items.forEach(function(li, i){
          var isCorrect = !!correctSet[i];
          var isSelected = !!selected[i];
          /* THE TICK STAYS. Check used to strip lc-quiz-selected from every
             option while `selected` still held them: the boxes looked empty,
             the next click on one silently UNselected it (no tick to remove),
             the click after that ticked it again — state and picture a step
             apart, and Check grading picks the learner could not see
             (Michel, 2026-09-16). The colour is the verdict, the tick is the
             pick: both stay, and toggling after a Check starts from what the
             learner sees. */
          li.classList.remove('lc-quiz-correct', 'lc-quiz-wrong');
          li.classList.toggle('lc-quiz-selected', isSelected);
          if (isCorrect && isSelected) {
            li.classList.add('lc-quiz-correct');
          } else if (isCorrect && !isSelected) {
            // Treasure-hunt: don't reveal missed correct answers
            allMatch = false;
          } else if (!isCorrect && isSelected) {
            li.classList.add('lc-quiz-wrong');
            allMatch = false;
          }
        });
        if (allMatch && anyCorrectExists) {
          status.textContent = '✓ All correct';
          status.className = 'lc-quiz-status lc-quiz-status-correct';
        } else {
          status.textContent = 'Not quite — adjust your picks and try again.';
          status.className = 'lc-quiz-status lc-quiz-status-pending';
        }
        gradeAndReport(allMatch && anyCorrectExists);
      });
    } else {
      items.forEach(function(li, i){
        var pick = function () {
          items.forEach(function(o){
            o.classList.remove('lc-quiz-correct', 'lc-quiz-wrong', 'lc-quiz-selected');
          });
          selected = {}; selected[i] = true; markChecked();
          var hit = !!correctSet[i];
          if (hit) {
            li.classList.add('lc-quiz-correct');
          } else {
            // Treasure-hunt: only the chosen wrong answer is revealed;
            // the correct one stays hidden until the learner finds it.
            li.classList.add('lc-quiz-wrong');
          }
          gradeAndReport(hit);
        };
        li.addEventListener('click', function(e){ e.stopPropagation(); pick(); });
        keyable(li, i, pick);
      });
    }
  }

  function init() {
    Array.prototype.forEach.call(
      document.querySelectorAll('ul.quiz, ol.quiz'),
      upgradeQuiz
    );
  }

  window.lcUpgradeQuiz = upgradeQuiz;

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', function(){ setTimeout(init, 0); });
  } else {
    setTimeout(init, 0);
  }
})();
</script>
