{%- comment -%}
Visits — anonymous usage of a PUBLIC page, counted (Michel, 2026-11-27, for
the SIGCSE page: "I would like to be able to collect traces, to see who is
using what"). Activated from md + IAL: one sentence, the notice a visitor
reads, decorated {: .visits }. No sentence, no count: the notice IS the switch.

What leaves the browser, one small row per step: the page, the step
(arrive, press, check red/green, guide, heard, ask, edit, open — a fold or a board card's details —, contact — a mail, its subject —, link,
stay = seconds the page was in view), the id of the part touched, phone/tablet/desktop, where the visitor came from
(a host name, or ?from=…), and a visit number that lives for the tab only.
No name, no cookie, no text a visitor typed, no key. A learner's rows add
one random id kept in their own bench (THE VISIT ID, progress.md), which
only the bench can tie to a login; a course page is named by its course
path, never by the repo it runs from.
The store adds, from the request itself: the country, the system and the
browser as coarse words, and a mark for "the same visitor today" that it
cannot undo (tools/visits_setup.sql). The address is never kept.

Where it goes: the site's visits door — an address and a PUBLIC key in
_data/visits_door.yml, which travels to pedia since 2026-12-06 (the course runs
there). That pair is meant to be read by anyone: it opens
one function that only adds a capped row (tools/visits_setup.sql). It reads
nothing. With no door configured the line stays a sentence and nothing is
sent. (Michel, same day: "if the public pedia repo holds a … unlisted url
or key, then this would become exposed" — so nothing unlisted, nothing that
reads, and hard caps on what can be added.)

Stays silent for: a browser that says Do Not Track or Global Privacy
Control, an automated browser. The author's own visits are counted, and
told apart (kind: author / learner / visitor).

Auto-included by docs/_layouts/default.html.
{%- endcomment -%}

<style>
/* THE NOTICE READS AS ITS OWN PARAGRAPH (Michel, 2026-12-07, on the course's
   🛟 block: "the same text font size and starts with the only emoji I asked
   for?"): no mark of the engine's in front, the size and colour of the text
   around it. The author's sentence carries its own emoji, or none. */
.lc-visits { margin: 1em 0 0.5em; }
</style>

<script>
(function () {
  if (window._lcVisitsReady) return;
  window._lcVisitsReady = true;

  var SITE = { url: {{ site.data.visits_door.url | default: "" | jsonify }}, key: {{ site.data.visits_door.key | default: "" | jsonify }} };
  var MAX = 40;                       /* rows per lesson of a visit, at most */
  var visit = Math.random().toString(36).slice(2, 10);
  var sent = 0, seen = {}, line = null, here = "";   /* here: the lesson the rows belong to */

  function door() {
    var d = window.lcVisitsDoor || SITE;
    return d && d.url && d.key ? d : null;
  }
  function quiet() {
    /* a door handed to the page by a check is always heard */
    if (window.lcVisitsDoor) return false;
    try {
      if (navigator.doNotTrack === "1" || window.doNotTrack === "1" || navigator.globalPrivacyControl) return true;
      if (navigator.webdriver) return true;
    } catch (e) {}
    return false;
  }
  /* WHO, AS A KIND, NEVER AS A NAME (Michel, 2026-11-27: "if ever the visitor
     is me, would I know? … or one of my students?"). A device that holds a
     key to a repo of the site's owner is the author's; one that holds a key
     to any other repo is a learner's (their bench); the rest are visitors.
     The repo's name, which would name the learner, never leaves. A page
     cannot know that someone is signed in to GitHub elsewhere. */
  var OWNER = String({{ site.github.repository_nwo | default: "" | jsonify }}).split("/")[0].toLowerCase();
  function kind() {
    try {
      if (!localStorage.getItem("lc_ed_pat")) return "visitor";
      var repo = String(localStorage.getItem("lc_ed_repo") || "").toLowerCase();
      return OWNER && repo.split("/")[0] === OWNER ? "author" : "learner";
    } catch (e) { return "visitor"; }
  }
  function device() {
    var w = Math.min(window.innerWidth || 0, screen.width || 9999);
    return w < 600 ? "phone" : w < 1000 ? "tablet" : "desktop";
  }
  function from() {
    var m = /[?&]from=([\w-]{1,24})/.exec(location.search);
    if (m) return m[1];
    try { var h = document.referrer ? new URL(document.referrer).host : ""; return h === location.host ? "" : h; }
    catch (e) { return ""; }
  }
  /* A COURSE PAGE IS NAMED BY ITS COURSE PATH, never by the bench it runs from
     (2026-12-06): the runner's address carries the learner's repo, which would
     name them — only courses/<course>/module_NN/<page> leaves. */
  function pageOf(href) {
    var u;
    try { u = href ? new URL(href, location.href) : location; } catch (e) { u = location; }
    var m = /[#&]src=gh:([^&]+)/.exec(u.hash || "");
    if (m && /\/run(\.html)?$/i.test(u.pathname)) {
      var c = /(courses\/[^@]+?)(?:\.md)?(?:@.*)?$/.exec(decodeURIComponent(m[1]));
      return c ? c[1].replace(/\/index$/, "") : u.pathname;
    }
    return u.pathname;
  }
  /* THE VISIT ID (2026-12-06, Michel: "a generic id that can lead us to the
     bench, while remaining anonymous for others"): a learner's rows carry the
     random id kept in their own progress record (progress.md). The store sees
     ten random characters; only the bench ties them to a login. */
  function vid() {
    try { return kind() === "learner" && window.lcVisitId ? window.lcVisitId() || "" : ""; } catch (e) { return ""; }
  }
  function idOf(el) {
    var p = el && el.closest ? el.closest("[data-lc-id]") : null;
    return p ? p.getAttribute("data-lc-id") : (el && el.id) || "";
  }

  /* a learner's rows wait (four seconds at most) for the record's own id */
  var held = null;
  function send(event, what, detail, page) {
    var d = door();
    page = page || here;
    if (!line || !d || quiet() || sent >= MAX) return;
    if (held) { held.push([event, what, detail, page]); return; }
    if (kind() === "learner" && window.lcVisitIdPending && window.lcVisitIdPending()) {
      held = [[event, what, detail, page]];
      var go = function () {
        if (!held) return;
        var q = held; held = null;
        q.forEach(function (x) { send(x[0], x[1], x[2], x[3]); });
      };
      document.addEventListener("lc-visit-id", go, { once: true });
      setTimeout(go, 4000);
      return;
    }
    sent++;
    line.setAttribute("data-lc-sent", String(sent));
    var row = { site: location.host, page: page || pageOf(), visit: visit, event: String(event).slice(0, 24),
                what: String(what || "").slice(0, 60), detail: String(detail || "").slice(0, 120),
                device: device(), ref: from(), kind: kind() };
    var v = vid();
    if (v) row.vid = v;               /* a learner's only: a visitor's row has no tenth field */
    try {
      fetch(d.url.replace(/\/+$/, "") + "/rest/v1/rpc/lc_visit", {
        method: "POST", keepalive: true,
        headers: { "Content-Type": "application/json", "apikey": d.key, "Authorization": "Bearer " + d.key },
        body: JSON.stringify({ p: row })
      }).catch(function () {});
    } catch (e) {}
    /* THE SECONDS RIDE EVERY ACT (2026-12-06): a lesson closed by a frame torn
       down (Canvas's next item, a closed tab) never says "hidden" — so each act
       also tells the seconds so far, five more than last told at least, no timer.
       The readers keep a visit's highest count; the leaving row still adds the rest. */
    if (event !== "stay" && event !== "arrive") stay(true);
  }
  function once(event, what, detail) {
    var k = event + ":" + what;
    if (seen[k]) return;
    seen[k] = 1;
    send(event, what, detail);
  }

  /* A CHECK COUNTS WHEN THE VISITOR RAN IT (found on Michel's first real
     rows, 2026-11-27: every reload on his phone said "check red" seconds
     after "arrive" — a card remembers its last verdict and shows it again on
     load, and that was counted as a run). So: ▶ is pressed, then the verdict
     that follows is told, once per press. */
  var ran = {};
  function checks() {
    document.querySelectorAll(".lc-feature[data-lc-id]").forEach(function (c) {
      var s = c.getAttribute("data-status") || "";
      if (s !== "passing" && s !== "failing") return;
      var id = c.getAttribute("data-lc-id");
      if (!ran[id]) return;
      ran[id] = 0;
      send("check", id, s === "passing" ? "green" : "red");
    });
  }

  /* seconds the page was in view: counted while visible, told when it hides */
  var shownAt = Date.now(), inView = 0, told = 0;
  function stay(still) {
    var now = Date.now();
    if (shownAt) { inView += now - shownAt; shownAt = still ? now : 0; }
    var secs = Math.round(inView / 1000);
    if (secs - told < 5) return;
    told = secs;
    send("stay", "", String(secs));
  }

  /* ANOTHER LESSON, IN PLACE (Michel, 2026-12-06: "I left page 4 to go to page 3,
     inside the same iframe"): the runner swaps lessons on the same page, no load.
     The lesson left closes as a page would — its seconds, under its own path — and
     the next one opens when its own notice line is drawn: arrive, a fresh count,
     fresh first-press memory. The tab's visit number stays: one sitting, one journey. */
  function leaveLesson() {
    if (!line) return;
    if (pageOf() === here) return;    /* the same lesson drawn again (a save, a fragment) */
    if (document.visibilityState !== "hidden") stay();
    line = null;                      /* the next lesson counts only if it wears the notice */
  }
  function enterLesson(el) {
    line = el;
    here = pageOf();
    sent = 0; seen = {}; ran = {};
    shownAt = document.visibilityState === "hidden" ? 0 : Date.now(); inView = 0; told = 0;
    line.setAttribute("data-lc-sent", "0");
    send("arrive", "", "");
  }

  function listen() {
    document.addEventListener("lc-feature-result", function () { setTimeout(checks, 50); });
    /* a named quiz's first answer is a check: right at once → green, else red */
    document.addEventListener("lc-quiz-answered", function (ev) {
      var d = ev.detail || {};
      if (d.id) once("check", d.id, d.correct ? "green" : "red");
    });
    document.addEventListener("lc-avatar-ended", function (ev) {
      if (ev.detail && ev.detail.completed) send("heard", ev.detail.id || "");
    });
    document.addEventListener("visibilitychange", function () {
      if (document.visibilityState === "hidden") stay(); else shownAt = Date.now();
    });
    window.addEventListener("pagehide", function () { stay(); });
    window.addEventListener("hashchange", leaveLesson);
    document.addEventListener("click", function (ev) {
      var t = ev.target;
      if (!t || !t.closest) return;
      var el;
      if ((el = t.closest(".lc-feature-run"))) { ran[idOf(el)] = 1; return; }
      if ((el = t.closest(".lc-avatar-trigger"))) return send("guide", el.getAttribute("story") || "tour");
      if ((el = t.closest(".lc-agent-send"))) return send("ask", idOf(el));
      if ((el = t.closest(".lc-button"))) return once("press", idOf(el));
      /* a mail names its subject, never an address: a catalog card's
         "Pilot: Databases…" says which course was asked for (2026-12-22) */
      if ((el = t.closest("a[href^='mailto:']"))) {
        var subj = ""; try { subj = decodeURIComponent((/[?&]subject=([^&]*)/.exec(el.getAttribute("href")) || [])[1] || ""); } catch (e) {}
        return send("contact", "mail", subj);
      }
      if ((el = t.closest("a[href]"))) {
        var h = el.getAttribute("href") || "";
        if (h.charAt(0) === "/" && h.charAt(1) !== "/") {
          var to = pageOf(h);         /* a lesson link names the lesson, not /run.html */
          once("link", (to.indexOf("courses/") === 0 ? to : h.split("#")[0]).slice(0, 60));
        }
      }
    }, true);
    document.addEventListener("input", function (ev) {
      var t = ev.target;
      if (t && t.classList && t.classList.contains("lc-mdpad-in")) once("edit", idOf(t));
    }, true);
    document.addEventListener("toggle", function (ev) {
      var t = ev.target;
      if (t && t.open && t.closest && t.closest(".lc-accordion")) once("open", idOf(t));
      /* a board card's details opened: which card — its title — in
         which grid (Michel, 2026-12-22: the catalog counts each course) */
      var card = t && t.open && t.classList && t.classList.contains("lc-dg-card-fold") && t.closest(".lc-dg-card");
      var head = card && card.querySelector(".lc-dg-card-top b");
      if (card) once("open", (head ? head.textContent : "").trim(), idOf(card));
    }, true);
  }

  function upgradeVisits(el) {
    if (el.dataset.lcVisitsDone) return;
    el.dataset.lcVisitsDone = "1";
    el.classList.add("lc-visits");
    if (el.id && !el.getAttribute("data-lc-id")) el.setAttribute("data-lc-id", el.id);
    if (line && line.isConnected && pageOf() === here) return;    /* one count per lesson */
    if (line && pageOf() === here) { line = el; return; }            /* the same lesson, drawn again */
    if (line) leaveLesson();          /* a lesson swapped without a hashchange */
    if (!listening) { listening = true; listen(); }
    enterLesson(el);
  }
  var listening = false;

  if (window.lcRegisterUpgrader) {
    window.lcRegisterUpgrader("p.visits", upgradeVisits);
  }
})();
</script>
