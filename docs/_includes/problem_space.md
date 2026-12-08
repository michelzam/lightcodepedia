{%- comment -%}
Problem space — the three documents every product carries, as components:

  ```yaml … ```
  {: .persona #coordinator source="persona_src" save="persona.yaml" }
  ```yaml … ```
  {: .pitch #pitch source="pitch_src" save="pitch.yaml" persona="coordinator" }
  ```yaml … ```
  {: .impact_map pitch="pitch" }

The fence is the author's seed. Two optional wires:

  source="<form id>"  the form is the EDITOR, this card the live view —
                      every keystroke re-renders (lc-model-changed +
                      data-lc-value, the form's own bus). data-bind carries
                      the wire, so the x-ray pipes it.
  save="<file>"       the two-repo contract, exactly the datagrid's: the
                      learner's 💾 keeps THEIR document in their bench and
                      it overrides the seed on the next visit — from any
                      page in the module that names the same file.

All three register their data via lcSetDataset, so cells, agents and the
x-ray see them; pitch checks itself against the persona it reads (soft
drift warning); the impact map pulls goal/who from its pitch and collects
the page's .feature proofs. Dead KISS by decision (Michel 2026-08-10);
room held for the AI-drawn portrait (photo slot) and folder-wide scope.

Auto-included by docs/_layouts/default.html.
{%- endcomment -%}

<style>
.lc-persona { border: 1px solid #e5e7eb; border-radius: 10px; margin: 1em 0; background: #fff; overflow: hidden; box-shadow: 0 1px 3px rgba(0,0,0,0.05); }
.lc-persona-head { display: flex; align-items: center; gap: 0.9em; padding: 0.8em 1em; background: #f9fafb; border-bottom: 1px solid #e5e7eb; }
.lc-persona-photo { width: 56px; height: 56px; border-radius: 50%; object-fit: cover; flex: none; background: #eef2f7; }
.lc-persona-photo-empty { display: flex; align-items: center; justify-content: center; font-size: 1.6em; }
.lc-persona-name { font-weight: 700; color: #111827; }
.lc-persona-role { font-size: 0.85em; color: #6b7280; }
.lc-persona-body { padding: 0.7em 1em; font-size: 0.92em; }
.lc-persona-row { margin: 0.35em 0; }
.lc-persona-row b { color: #374151; }
.lc-persona-quote { font-style: italic; color: #4b5563; border-left: 3px solid #d1d5db; padding-left: 0.8em; margin: 0.6em 0; }
.lc-empathy { display: grid; grid-template-columns: 1fr 1fr; gap: 1px; background: #e5e7eb; border-top: 1px solid #e5e7eb; }
.lc-empathy-cell { background: #fff; padding: 0.6em 0.9em; font-size: 0.88em; }
.lc-empathy-cell h5 { margin: 0 0 0.3em; font-size: 0.82em; color: #6b7280; text-transform: uppercase; letter-spacing: 0.04em; }
.lc-empathy-cell ul { margin: 0; padding-left: 1.1em; }
@media (max-width: 560px) { .lc-empathy { grid-template-columns: 1fr; } }
/* .retrospective — keep · improve · stop · start, the sprint's look back */
.lc-retro { border: 1px solid #e5e7eb; border-radius: 10px; margin: 1em 0; background: #fff; overflow: hidden; box-shadow: 0 1px 3px rgba(0,0,0,0.05); }
.lc-retro-head { padding: 0.6em 1em; background: #f9fafb; border-bottom: 1px solid #e5e7eb; font-weight: 700; color: #111827; }
.lc-retro .lc-empathy { border-top: 0; }
.lc-retro-empty { color: #9ca3af; font-style: italic; }

.lc-pitch { border: 1px solid #e5e7eb; border-left: 4px solid #7b6cf6; border-radius: 0 10px 10px 0; margin: 1em 0; background: #fff; padding: 0.9em 1.1em; box-shadow: 0 1px 3px rgba(0,0,0,0.05); }
/* ONE BLANK PER LINE (Michel, 2026-08-12: *"the display should show them in
   different lines to make the reading and checking easy"*). The pitch is a
   sentence, but it is READ as a form: you check it blank by blank, and a
   missing one has to be findable at a glance instead of hunted inside a
   paragraph. The connectives keep the sentence audible top to bottom. */
/* ONLY THE KEYWORD IS BOLD (Michel, 2026-11-29, on his iPhone: "too much
   bold … the reading is not comfortable" → 👤 **For** persona, 🎯 **Who** …).
   The icon, the keyword in bold, then the blank in plain text; a long blank
   wraps under the keyword, not under the icon. */
.lc-pitch-text { font-size: 1.02em; line-height: 1.5; color: #111827; }
.lc-pitch-line { display: grid; grid-template-columns: 1.6em 1fr; gap: 0.3em;
                 align-items: baseline; padding: 0.15em 0; }
.lc-pitch-icon { text-align: center; }
.lc-pitch-lead { font-weight: 700; color: #111827; margin-right: 0.3em; }
.lc-pitch-val { font-weight: 400; }
.lc-pitch-blank { color: #9ca3af; letter-spacing: 0.1em; }
/* a derived blank: filled by a wire, not by typing */
.lc-pitch-calc { color: #4c3fd4; border-bottom: 2px dotted #a5b4fc; cursor: help; }
.lc-pitch-meta { margin-top: 0.6em; font-size: 0.82em; display: flex; gap: 0.5em; flex-wrap: wrap; }
.lc-pitch-chip { display: inline-block; background: #eef2f7; border-radius: 99px; padding: 0.1em 0.7em; color: #374151; text-decoration: none; }
.lc-pitch-chip:hover { background: #e2e8f0; }
.lc-pitch-warn { margin-top: 0.5em; font-size: 0.85em; color: #b45309; background: #fffbeb; border: 1px solid #fde68a; border-radius: 6px; padding: 0.4em 0.7em; }

.lc-imap { border: 1px solid #e5e7eb; border-radius: 10px; margin: 1em 0; background: #fff; padding: 0.9em 1.1em; font-size: 0.92em; box-shadow: 0 1px 3px rgba(0,0,0,0.05); overflow-x: auto; }
.lc-imap ul { list-style: none; margin: 0; padding-left: 1.4em; border-left: 2px solid #eef2f7; }
.lc-imap > ul { padding-left: 0; border-left: none; }
.lc-imap li { margin: 0.3em 0; }
.lc-imap-goal { font-weight: 700; color: #111827; }
.lc-imap-who { font-weight: 600; color: #374151; }
.lc-imap-what a { text-decoration: none; }
.lc-imap .lc-imap-notes { border-left: none; padding-left: 1.6em; font-size: 0.92em; color: #4b5563; }
.lc-imap .lc-imap-notes li { margin: 0.1em 0; }
.lc-pitch-market { margin: 0.5em 0 0.2em; font-size: 0.92em; color: #374151; }
.lc-imap-facts { margin-top: 0.7em; padding-top: 0.5em; border-top: 1px dashed #e5e7eb; color: #374151; }
.lc-imap .lc-imap-facts ul { border-left: none; padding-left: 1.2em; list-style: disc; }
.lc-imap-info { margin: 0.3em 0 0.2em; padding: 0.45em 0.7em; border-radius: 6px; background: #f3f4f6; color: #374151; font-size: 0.9em; font-weight: 400; }
.lc-imap-found { margin-top: 0.7em; font-size: 0.85em; color: #6b7280; }

/* save= — the learner's keep bar, same grammar as the datagrid's */
.lc-ps-savebar { display: flex; align-items: center; gap: 0.5em; padding: 0.4em 0.9em; border-top: 1px solid #e5e7eb; background: #fafafa; font-size: 0.85em; }
.lc-pitch .lc-ps-savebar { border-top: none; padding: 0.4em 0 0; background: transparent; }
.lc-ps-mine { color: #16a34a; }
.lc-ps-empty { color: #6b7280; font-style: italic; }
.lc-ps-save { font: inherit; padding: 0.3em 0.9em; border-radius: 6px; border: 1px solid #0066cc; background: #0066cc; color: #fff; cursor: pointer; margin-left: auto; }
.lc-ps-save:hover { background: #0052a3; }
.lc-ps-reset, .lc-ps-savebar .lc-ver-btn { font: inherit; font-size: 0.9em; padding: 0.3em 0.7em; border-radius: 6px; border: 1px solid #cbd5e1; background: #fff; color: #374151; cursor: pointer; }
.lc-ps-reset:hover, .lc-ps-savebar .lc-ver-btn:hover { border-color: #94a3b8; }
</style>

<script>
(function () {
  if (window._lcProblemSpaceReady) return;
  window._lcProblemSpaceReady = true;

  var escapeHtml = window.lcEscapeHtml;
  var parseData = window.lcParseDataText;

  function carryId(el, node, fallback) {
    var id = el.id || fallback;
    node.id = id;
    node.setAttribute("data-lc-id", id);
    return id;
  }
  function asList(v) {
    if (v == null || v === "") return [];
    return Array.isArray(v) ? v : [v];
  }
  function fail(el, cls, e) {
    var d = document.createElement("div");
    d.className = cls;
    d.innerHTML = "<div style='color:#c00;padding:0.6em 1em'>" + escapeHtml(e.message || String(e)) + "</div>";
    el.parentNode.replaceChild(d, el);
  }
  /* words that carry meaning — the drift check compares these */
  function words(s) {
    return String(s || "").toLowerCase().split(/[^a-zà-ÿ0-9]+/).filter(function (w) { return w.length > 3; });
  }
  /* a light stem, so "dogs" echoes "dog" and "adoptions" "adoption" */
  function stem(w) { return w.replace(/(ing|ed|es|s)$/, ""); }

  /* ── the two wires every document shares ─────────────────────────────
     source="<form id>": the form is the editor, we are the live view.
     save="<file>":      the learner's own copy, in their bench. */
  function readSource(id) {
    var el = document.querySelector("[data-lc-id='" + id + "']");
    if (el) {
      var v = el.getAttribute("data-lc-value");
      if (v) { try { return JSON.parse(v); } catch (e) {} }
    }
    return (window.lcDatasets || {})[id] || null;
  }
  function onSourceChange(id, fn) {
    document.addEventListener("lc-model-changed", function () { fn(); });
    if (window.lcDatasetListeners)
      (window.lcDatasetListeners[id] = window.lcDatasetListeners[id] || []).push(function () { fn(); });
  }
  /* minimal YAML out: flat scalars, lists, and lists of flat objects —
     exactly the shapes the three documents use. Strings go out JSON-quoted,
     which YAML reads back verbatim. */
  function dumpYaml(obj) {
    var out = [];
    Object.keys(obj || {}).forEach(function (k) {
      var v = obj[k];
      if (Array.isArray(v)) {
        out.push(k + ":");
        v.forEach(function (item) {
          if (item && typeof item === "object") {
            var keys = Object.keys(item);
            keys.forEach(function (ik, i) {
              out.push((i ? "    " : "  - ") + ik + ": " + JSON.stringify(String(item[ik] == null ? "" : item[ik])));
            });
          } else {
            out.push("  - " + JSON.stringify(String(item == null ? "" : item)));
          }
        });
      } else if (v && typeof v === "object") {
        out.push(k + ":");
        Object.keys(v).forEach(function (ik) {
          out.push("  " + ik + ": " + JSON.stringify(String(v[ik] == null ? "" : v[ik])));
        });
      } else {
        out.push(k + ": " + JSON.stringify(String(v == null ? "" : v)));
      }
    });
    return out.join("\n") + "\n";
  }
  /* the learner's bench copy arrives AFTER the page rendered: push it into
     the editor form field by field, through the same path a human edit takes
     (lcFormSet → grid → bus), so the view follows for free. The form's grid
     may still be booting — retry, then give up quietly. */
  function pushToForm(formId, obj, tries) {
    var any = false;
    Object.keys(obj || {}).forEach(function (k) {
      if (window.lcFormSet && window.lcFormSet(formId, k, obj[k])) any = true;
    });
    if (!any && tries > 0) setTimeout(function () { pushToForm(formId, obj, tries - 1); }, 700);
    return any;
  }
  /* wire one document card: live source + bench save. getData/render come
     from the component; this helper owns the plumbing. */
  function wireDoc(node, opts) {
    /* THE STARTER IS THE FIRST VALUE THE SOURCE EVER PUBLISHES. The card
       often wires before its editor form has published (the form waits on a
       library from a CDN), so a starter copied at wiring time was the card's
       own placeholder fence — and ↺ put "Unnamed" on the card every other
       run of pedia's suite, never on the rig (2026-10-03/04). */
    var starter = null;   /* set once, by the source's first non-empty publish */
    function remember(d) {
      if (starter === null && d && Object.keys(d).length) starter = JSON.parse(JSON.stringify(d));
    }
    if (opts.srcId) {
      node.setAttribute("data-bind", opts.srcId);
      var pull = function () {
        var d = readSource(opts.srcId);
        if (d) { remember(d); opts.setData(d); opts.render(); }
        return !!d;
      };
      pull();
      /* the editor form publishes its first value when ITS upgrade lands,
         without firing the bus — look again until it has */
      var tries = 0;
      (function again() {
        if (pull() || ++tries > 6) return;
        setTimeout(again, 600);
      })();
      onSourceChange(opts.srcId, pull);
    }
    if (!opts.save || !window.lcBench) return;
    /* WRITABLE ONLY WHERE SOMETHING CAN BE TYPED. save= without source= is a
       READ-ONLY view of the learner's saved document — the later pages of a
       module showing back what an earlier page built. A 💾 there offers to
       save a document nobody can edit, and on an empty card it would write
       the seed over their real work (Michel, 2026-08-10: "r/o where it
       should not be save buttons"). */
    var writable = !!opts.srcId;
    var bar = document.createElement("div");
    bar.className = "lc-ps-savebar";
    /* AND THE BUTTON BELONGS TO THE EDITOR. The card is a view; the form is
       where the typing happens, so that is where 💾 goes — a save button under
       a read-only rendering reads as "save the view" (Michel, 2026-08-10:
       "the form should be editable with a save button"). */
    function editorEl() {
      return opts.srcId ? document.querySelector(".lc-form[data-lc-id='" + opts.srcId + "']") : null;
    }
    var mine = document.createElement("span");
    mine.className = "lc-ps-mine";
    mine.hidden = true;
    mine.textContent = writable ? "✓ yours — saved in your space" : "✓ yours";
    bar.appendChild(mine);
    var keep = null, vers = null;
    /* the author's starter is what the source first publishes — never the
       card's own fence, which on a sourced card is only a placeholder */
    function load(obj) {
      if (!(opts.srcId && pushToForm(opts.srcId, obj, 5))) { opts.setData(obj); opts.render(); }
    }
    if (writable) {
      keep = document.createElement("button");
      keep.type = "button";
      keep.className = "lc-ps-save";
      keep.textContent = "💾 Save";
      keep.title = "Keep this document in your own space";
      bar.appendChild(keep);
      /* THE WAY BACK (Michel, 2026-10-01: "we lost the versioning and being
         able to reset the data"). A bench slot offers both under ⋯; a
         document card has no ⋯, so the two sit in the save bar, with the 💾
         they belong to: 🕘 every version saved, ↺ the lesson's starter. */
      var over = document.createElement("button");
      over.type = "button";
      over.className = "lc-ps-reset";
      over.textContent = "↺ Start over";
      over.title = "Put the lesson's starter back in the editor — 💾 to keep it; 🕘 keeps every version you saved";
      over.addEventListener("click", function () {
        if (!confirm("Put the lesson's starter back in the editor? Your saved versions stay in 🕘.")) return;
        var fresh = JSON.parse(JSON.stringify(starter || opts.getData() || {}));
        Object.keys(opts.getData() || {}).forEach(function (k) { if (!(k in fresh)) fresh[k] = ""; });
        load(fresh);
      });
      bar.appendChild(over);
      vers = window.lcVersions ? window.lcVersions.attach({
        path: opts.save, el: node, anchor: bar,
        current: function () { return dumpYaml(opts.getData()); },
        apply: function (text) { parseData(text, "yaml").then(function (obj) { if (obj) load(obj); }); }
      }) : null;
      if (vers) bar.appendChild(vers.button);
    } else {
      /* nothing saved yet: say where it gets built, instead of showing the
         author's empty seed as if it were the learner's document */
      var empty = document.createElement("span");
      empty.className = "lc-ps-empty";
      empty.textContent = "📄 nothing saved yet — build it on the page that has the editor, then press 💾.";
      bar.appendChild(empty);
      node.setAttribute("data-lc-readonly", "1");
      bar._lcEmpty = empty;
    }
    if (!writable) {
      node.appendChild(bar);
    } else {
      /* the editor may still be upgrading — wait for it rather than fall back
         to the card, which is the placement this rule exists to avoid */
      (function place(tries) {
        var host = editorEl();
        if (host) { host.appendChild(bar); return; }
        if (tries <= 0) { node.appendChild(bar); return; }
        setTimeout(function () { place(tries - 1); }, 400);
      })(12);
    }

    /* the stripe every saved block wears (widgets.md): a persona card IS a
       file in the learner's space, on the page that edits it and on every
       later page that reads it back */
    var psFrame = window.lcBenchFrame
      ? window.lcBenchFrame(node, { path: opts.save, id: node.id || "", mine: false })
      : null;

    var sha = null;
    window.lcBench.read(opts.save, node).then(function (f) {
      if (!f) return;
      return parseData(f.text, "yaml").then(function (obj) {
        if (!obj) return;
        sha = f.sha;
        mine.hidden = false;
        if (psFrame) psFrame.setMine(true);
        if (vers) vers.reveal();
        if (bar._lcEmpty) bar._lcEmpty.hidden = true;
        node.setAttribute("data-lc-mine", "1");
        load(obj);
      });
    }).catch(function () {});

    if (!keep) return;
    keep.addEventListener("click", function () {
      keep.disabled = true;
      window.lcBench.write(opts.save, dumpYaml(opts.getData()), "✍️ " + (node.id || opts.save), sha, node)
        .then(function (s) {
          sha = s || sha;
          if (window.lcDid) window.lcDid.mark(node.getAttribute("data-lc-id") || node.id || "", "save");   /* doc.saved_at — a proof reads it */
          mine.hidden = false;
          if (psFrame) psFrame.setMine(true);
          if (vers) vers.reveal();
          node.setAttribute("data-lc-mine", "1");
        })
        .catch(function (e) { alert("Save failed: " + (e.message || e)); })
        .then(function () { keep.disabled = false; });
    });
  }

  /* ── .persona — the empathy-map card ─────────────────────────────── */
  function personaHtml(p) {
    var photo = p.photo
      ? "<img class='lc-persona-photo' src='" + escapeHtml(p.photo) + "' alt='" + escapeHtml(p.name || "persona") + "'>"
      : "<div class='lc-persona-photo lc-persona-photo-empty'>👤</div>";
    var h = "<div class='lc-persona-head'>" + photo +
      "<div><div class='lc-persona-name'>" + escapeHtml(p.name || "Unnamed") + "</div>" +
      "<div class='lc-persona-role'>" + escapeHtml(p.role || "") + "</div>" +
      /* age and passion: who they are beyond the job (Michel, 2026-11-29:
         "add hypothetical personal data as age, passion") — only when given */
      ((p.age != null && p.age !== "") || p.passion
        ? "<div class='lc-persona-role lc-persona-life'>" +
          [p.age != null && p.age !== "" ? escapeHtml(String(p.age)) : "", p.passion ? "❤️ " + escapeHtml(String(p.passion)) : ""]
            .filter(Boolean).join(" · ") + "</div>"
        : "") +
      "</div></div>";
    var b = "<div class='lc-persona-body'>";
    if (p.goal) b += "<div class='lc-persona-row'>🎯 <b>Goal</b> — " + escapeHtml(p.goal) + "</div>";
    asList(p.frustrations).forEach(function (f) {
      b += "<div class='lc-persona-row'>😖 <b>Frustration</b> — " + escapeHtml(f) + "</div>";
    });
    if (p.quote) b += "<div class='lc-persona-quote'>“" + escapeHtml(p.quote) + "”</div>";
    b += "</div>";
    var cells = [["🗣️ Says", p.says], ["💭 Thinks", p.thinks], ["🏃 Does", p.does], ["💗 Feels", p.feels]]
      .filter(function (c) { return asList(c[1]).length; });
    var g = "";
    if (cells.length) {
      g = "<div class='lc-empathy'>" + cells.map(function (c) {
        return "<div class='lc-empathy-cell'><h5>" + c[0] + "</h5><ul>" +
          asList(c[1]).map(function (v) { return "<li>" + escapeHtml(v) + "</li>"; }).join("") +
          "</ul></div>";
      }).join("") + "</div>";
    }
    return h + b + g;
  }
  window.lcPersonaHtml = function (p) { return personaHtml(p || {}); };
  function upgradePersona(el) {
    if (el.dataset.lcUpgraded) return;
    el.dataset.lcUpgraded = "1";
    var raw = (el.querySelector("code") || {}).textContent || "";
    var srcId = el.getAttribute("source") || "";
    var save = el.getAttribute("save") || "";
    /* pick="Betty": the source is a LIST of personas (a dataset, often a
       file every page reads) and the card is its row named Betty — one
       truth for the customers page, the canvas and the pitch (Michel,
       2026-11-29) */
    var pick = el.getAttribute("pick") || "";
    var choose = function (d) {
      if (!pick || !Array.isArray(d)) return d;
      var want = pick.toLowerCase();
      for (var i = 0; i < d.length; i++) if (d[i] && String(d[i].name || "").toLowerCase() === want) return d[i];
      return { name: pick, role: "(no persona named " + pick + " in #" + srcId + ")" };
    };
    parseData(raw, "yaml").then(function (seed) {
      var data = seed || {};
      var card = document.createElement("div");
      card.className = "lc-persona";
      var id = carryId(el, card, "persona");
      var body = document.createElement("div");
      card.appendChild(body);
      function render() {
        body.innerHTML = personaHtml(data);
        /* data-lc-value is the platform's "here is my object" contract — the
           same one forms publish, so a {= persona.goal } cell reads a document
           exactly as it reads a form field. */
        card.setAttribute("data-lc-value", JSON.stringify(data));
        if (window.lcSetDataset) window.lcSetDataset(id, data);
      }
      /* IN THE PAGE FIRST, WIRED SECOND. wireDoc resolves save= against the
         rendered lesson's folder, and a detached card has no ancestors to
         resolve against (2026-08-13). */
      render();
      el.parentNode.replaceChild(card, el);
      wireDoc(card, {
        srcId: srcId, save: save, render: render,
        getData: function () { return data; },
        setData: function (d) { data = choose(d); }
      });
      /* master="grid": the card follows the row picked in a list of personas,
         like a detail form or a chart does (Michel, 2026-11-29: "select the
         persona he's talking about and display it in a panel below …
         master-detail, rather than accordions") */
      var master = el.getAttribute("master") || "";
      if (master) {
        card.setAttribute("data-master", master);
        if (!Object.keys(data).length || !data.name) {
          data = { name: "Pick a persona above", role: "tap a row — the card follows" };
          render();
        }
        if (window.lcMasterDetail)
          window.lcMasterDetail.subscribe(master, function (row) {
            if (!row) return;
            data = row;
            render();
          });
      }
    }).catch(function (e) { fail(el, "lc-persona", e); });
  }

  /* ── .retrospective — keep · improve · stop · start ─────────────────
     The sprint's look back, in four boxes, KISS (Michel, 2026-11-04:
     "Retro: keep, improve, stop, start!"). Same wires as the persona:
     source= an editor form, save= the learner's own file. An empty box
     stays on the card, saying it is empty — a retro is read box by box. */
  var RETRO = [["keep", "✅ Keep"], ["improve", "🔧 Improve"], ["stop", "🛑 Stop"], ["start", "🚀 Start"]];
  function retroHtml(r) {
    var h = "<div class='lc-retro-head'>🔁 Retrospective" + (r.sprint ? " — " + escapeHtml(r.sprint) : "") + "</div>";
    return h + "<div class='lc-empathy'>" + RETRO.map(function (c) {
      var items = asList(r[c[0]]).filter(function (v) { return String(v || "").trim(); });
      return "<div class='lc-empathy-cell' data-box='" + c[0] + "'><h5>" + c[1] + "</h5>" +
        (items.length ? "<ul>" + items.map(function (v) { return "<li>" + escapeHtml(v) + "</li>"; }).join("") + "</ul>"
                      : "<div class='lc-retro-empty'>nothing yet</div>") + "</div>";
    }).join("") + "</div>";
  }
  function upgradeRetro(el) {
    if (el.dataset.lcUpgraded) return;
    el.dataset.lcUpgraded = "1";
    var raw = (el.querySelector("code") || {}).textContent || "";
    var srcId = el.getAttribute("source") || "";
    var save = el.getAttribute("save") || "";
    parseData(raw, "yaml").then(function (seed) {
      var data = seed || {};
      var card = document.createElement("div");
      card.className = "lc-retro";
      var id = carryId(el, card, "retro");
      var body = document.createElement("div");
      card.appendChild(body);
      function render() {
        body.innerHTML = retroHtml(data);
        card.setAttribute("data-lc-value", JSON.stringify(data));
        if (window.lcSetDataset) window.lcSetDataset(id, data);
      }
      render();
      el.parentNode.replaceChild(card, el);
      wireDoc(card, {
        srcId: srcId, save: save, render: render,
        getData: function () { return data; },
        setData: function (d) { data = d; }
      });
    }).catch(function (e) { fail(el, "lc-retro", e); });
  }

  /* ── .pitch — the assembled two sentences, one emoji per blank ────── */
  var SHAPE = [
    ["For", "who", "👤"], ["who", "need", "🎯"], ["our", "product", "📦"],
    ["is a", "category", "🗂️"], ["that", "benefit", "💎"],
    ["Unlike", "alternative", "🆚"], ["it", "difference", "⚡"]
  ];
  /* who = the persona this pitch reads. A pitch that names a persona does not
     get to invent its own audience — the knob IS the answer, so who is
     derived, never typed (Michel, 2026-08-10). Without a persona knob the
     field stays the author's to fill. */
  function pitchWho(p, ref) {
    var persona = ref ? (window.lcDatasets || {})[ref] : null;
    if (!persona) return { v: p.who || "", calc: false };
    /* the PERSONA, not its subtitle: the name is who the pitch serves —
       the role is how the card explains them (Michel, 2026-08-24) */
    return { v: persona.name || persona.role || "", calc: true };
  }
  function pitchHtml(p, ref) {
    var who = pitchWho(p, ref);
    var text = SHAPE.map(function (part) {
      var v = part[1] === "who" ? who.v : p[part[1]];
      var calc = part[1] === "who" && who.calc;
      var body;
      if (v && calc)
        body = "<span class='lc-pitch-val lc-pitch-calc' title='read from #" + escapeHtml(ref) + "'>" + escapeHtml(v) + "</span>";
      else
        body = v ? "<span class='lc-pitch-val'>" + escapeHtml(v) + "</span>"
                 : "<span class='lc-pitch-blank' title='" + part[1] + "'>＿＿＿</span>";
      var lead = part[0].charAt(0).toUpperCase() + part[0].slice(1);
      return "<div class='lc-pitch-line' data-field='" + part[1] + "'>"
        + "<span class='lc-pitch-icon'>" + part[2] + "</span>"
        + "<span><b class='lc-pitch-lead'>" + escapeHtml(lead) + "</b>" + body + "</span></div>";
    }).join("");
    var meta = ref
      ? "<div class='lc-pitch-meta'><a class='lc-pitch-chip' href='#" + escapeHtml(ref) + "'>👤 reads #" + escapeHtml(ref) + "</a></div>"
      : "";
    /* market: the figures the pitch stands on — one or more metrics that
       later valuation will lean on (Michel, 2026-10-31) — under the two
       sentences, only when written */
    var market = p.market ? "<div class='lc-pitch-market'>📊 <b>Market</b> — " + escapeHtml(String(p.market)) + "</div>" : "";
    return "<div class='lc-pitch-text'>" + text + "</div>" + market + meta +
      "<div class='lc-pitch-warn' hidden></div>";
  }
  function upgradePitch(el) {
    if (el.dataset.lcUpgraded) return;
    el.dataset.lcUpgraded = "1";
    var raw = (el.querySelector("code") || {}).textContent || "";
    var ref = el.getAttribute("persona") || "";
    var srcId = el.getAttribute("source") || "";
    var save = el.getAttribute("save") || "";
    parseData(raw, "yaml").then(function (seed) {
      var data = seed || {};
      var box = document.createElement("div");
      box.className = "lc-pitch";
      var id = carryId(el, box, "pitch");
      if (ref) box.setAttribute("data-persona", ref);
      var body = document.createElement("div");
      box.appendChild(body);
      /* soft drift check: who/need should echo the persona this pitch
         reads. A finding, not an error — the documents check each other. */
      function check() {
        var warn = body.querySelector(".lc-pitch-warn");
        var persona = ref ? (window.lcDatasets || {})[ref] : null;
        if (!warn || !persona) return;
        /* who is DERIVED from this persona, so it cannot drift. What the
           learner types is the need — and a need that echoes nothing on the
           card is the real finding. */
        var mine = words(data.need).map(stem);
        /* EVERY LINE OF THE CARD COUNTS — goal, role, frustrations, quote and
           the four empathy cells — and the warning names what would echo.
           "Echoes nothing" alone sent Michel hunting (2026-10-01): a finding
           has to say where to look. */
        var lines = [persona.goal, persona.role, persona.quote]
          .concat(asList(persona.frustrations), asList(persona.says),
                  asList(persona.thinks), asList(persona.does), asList(persona.feels));
        var theirs = words(lines.join(" ")).map(stem).filter(function (w) { return w.length > 2; });
        if (!mine.length || !theirs.length) { warn.hidden = true; return; }
        var hit = mine.some(function (w) { return theirs.indexOf(w) >= 0; });
        warn.hidden = hit;
        if (!hit) {
          /* no pronoun (a Zim is anyone: Jay got "her", 2026-11-03) and no
             filler offered; the note says what to do, not only what is wrong */
          var filler = ["with", "that", "this", "from", "have", "every", "they", "them", "their",
                        "what", "when", "about", "into", "more", "than", "been", "were", "will",
                        "your", "some", "just", "very", "make", "want", "wants"];
          var offer = [];
          words([persona.goal].concat(asList(persona.frustrations)).join(" ")).forEach(function (w) {
            if (filler.indexOf(w) < 0 && offer.indexOf(w) < 0 && offer.length < 5) offer.push(w);
          });
          var who = persona.name ? persona.name + "'s" : "the #" + ref;
          warn.textContent = "⚠️ The need shares no word with " + who + " card. Rewrite the need " +
            "in " + (persona.name || "the persona") + "'s own words — echo the goal or a frustration" +
            (offer.length ? ", e.g. " + offer.join(", ") : "") + ". Your promise belongs in the benefit.";
        }
      }
      function render() {
        body.innerHTML = pitchHtml(data, ref);
        /* publish the document AS RENDERED — the derived who included — so
           cells, proofs and the impact map all read the same pitch a reader
           sees, not the half of it that was typed. */
        var pub = {}, who = pitchWho(data, ref);
        Object.keys(data).forEach(function (k) { pub[k] = data[k]; });
        pub.who = who.v;
        pub.who_calculated = who.calc;
        box.setAttribute("data-lc-value", JSON.stringify(pub));
        if (window.lcSetDataset) window.lcSetDataset(id, pub);
        check();
      }
      render();
      el.parentNode.replaceChild(box, el);
      wireDoc(box, {                        /* attached first — see .persona */
        srcId: srcId, save: save, render: render,
        getData: function () { return data; },
        setData: function (d) { data = d; }
      });
      /* RE-RENDER, not just re-check: the persona may register AFTER this
         pitch upgraded (a card further down the page), and the who is derived
         from it — a pitch that only re-checked kept showing the typed value
         forever. render() calls check() itself. */
      if (ref && window.lcDatasetListeners)
        (window.lcDatasetListeners[ref] = window.lcDatasetListeners[ref] || []).push(render);
    }).catch(function (e) { fail(el, "lc-pitch", e); });
  }

  /* ── .impact_map — goal → who → how → what, proofs collected ─────── */
  function statusDot(card) {
    if (card.classList.contains("lc-feature-passing")) return "🟢";
    if (card.classList.contains("lc-feature-failing")) return "🔴";
    return "🟡";
  }
  function leafName(s) {
    s = String(s || "").replace(/_/g, " ").replace(/\s+/g, " ").trim();
    return s ? s.charAt(0).toUpperCase() + s.slice(1) : s;
  }
  /* THE MAP IN 3D (Michel, 2026-12-08: "grids are meh … with 3D maps (pitch)
     would be better" → "go 3D map"). view="3d" puts a turning stage above
     the tree: the goal on top, who under it, the hows in a ring, each
     feature under its how, wearing its check's colour — red, green, amber
     built, grey wanted or elsewhere — and following it live, since the stage
     reads the tree it stands on. Drag turns it, a tap on a feature goes to
     its check (the leaf's own link). The tree stays below: it is the text a
     screen reader and a search read. three.js through the layout's importmap,
     as the 3D scene loads it. */
  var _imapThree = null;
  function imapThree() {
    return _imapThree || (_imapThree = Promise.all([import("three"), import("three/addons/controls/OrbitControls.js")])
      .then(function (m) { return { THREE: m[0], Orbit: m[1].OrbitControls }; }));
  }
  var IMAP_COLOURS = { goal: "#facc15", who: "#3b82f6", how: "#8b5cf6", passing: "#16a34a", failing: "#dc2626",
                       implemented: "#f97316", wanted: "#94a3b8", missing: "#cbd5e1", plain: "#64748b" };
  function imapText(THREE, text, colour) {
    var words = String(text || "").split(/\s+/), lines = [], cur = "";
    words.forEach(function (w) { if ((cur + " " + w).trim().length > 26 && cur) { lines.push(cur); cur = w; } else cur = (cur + " " + w).trim(); });
    if (cur) lines.push(cur);
    lines = lines.slice(0, 3);
    var c = document.createElement("canvas"), x = c.getContext("2d"), fs = 44, pad = 18;
    x.font = "600 " + fs + "px system-ui, sans-serif";
    var w = Math.max.apply(null, lines.map(function (l) { return x.measureText(l).width; })) + pad * 2;
    c.width = Math.ceil(w); c.height = lines.length * (fs + 10) + pad * 2;
    x.font = "600 " + fs + "px system-ui, sans-serif";
    x.fillStyle = "rgba(255,255,255,0.92)"; x.strokeStyle = colour; x.lineWidth = 6;
    if (x.roundRect) { x.beginPath(); x.roundRect(3, 3, c.width - 6, c.height - 6, 22); x.fill(); x.stroke(); }
    else { x.fillRect(0, 0, c.width, c.height); }
    x.fillStyle = "#111827"; x.textBaseline = "top";
    lines.forEach(function (l, i) { x.fillText(l, pad, pad + i * (fs + 10)); });
    var tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace;
    var sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, depthTest: false, transparent: true }));
    var k = 0.0052; sp.scale.set(c.width * k, c.height * k, 1);
    sp.renderOrder = 2;
    return sp;
  }
  function imap3d(box, height) {
    var stage = document.createElement("div");
    stage.className = "lc-imap-3d";
    stage.setAttribute("role", "img");
    stage.style.cssText = "height:" + height + "px;border-radius:10px;overflow:hidden;position:relative;margin:1em 0 0.4em;" +
      "background:radial-gradient(circle at 50% 30%, #ffffff, #e0ecff 70%);border:1px solid #e5e7eb;touch-action:none";
    var hint = document.createElement("div");
    hint.textContent = "drag to turn · tap a feature to see its check";
    hint.style.cssText = "position:absolute;left:10px;bottom:8px;font-size:12px;color:#475569;pointer-events:none";
    stage.appendChild(hint);
    box.parentNode.insertBefore(stage, box);
    var api = { update: function () {} }, world = null;
    function read() {
      var d = {}; try { d = JSON.parse(box.getAttribute("data-lc-value") || "{}"); } catch (e) {}
      var leaves = Array.prototype.slice.call(box.querySelectorAll(".lc-imap-what"));
      return { goal: d.goal || "", who: d.who || "", hows: (d.impacts || []).map(function (r, i) {
        var a = leaves[i] && leaves[i].querySelector("a[data-feature]");
        var st = a ? a.getAttribute("data-state") : "plain";
        var name = leaves[i] ? leaves[i].firstChild && leaves[i].textContent.replace(/^🦄\s*/, "").split("\n")[0] : "";
        if (a) name = a.textContent.replace(/\s*(📝|🔧|🟢|🔴|⚪)\s*$/u, "");
        return { how: r.how || "", what: (name || r.what || "").trim(), state: st || "implemented", link: a };
      }) };
    }
    /* the stage says what it shows, in words, with or without WebGL */
    function mark() {
      var d = read();
      stage.setAttribute("aria-label", "Impact map in 3D: " + d.goal + ". " + d.hows.map(function (h) {
        return h.what + " (" + h.state + ")"; }).join(", "));
      stage.setAttribute("data-states", d.hows.map(function (h) { return h.state; }).join(","));
    }
    mark();
    api.update = mark;
    imapThree().then(function (L) {
      var THREE = L.THREE, scene = new THREE.Scene();
      var w = stage.clientWidth || 600;
      var cam = new THREE.PerspectiveCamera(45, w / height, 0.1, 100);
      cam.position.set(0, 1.6, 12);
      var r = new THREE.WebGLRenderer({ antialias: true, alpha: true });
      r.setPixelRatio(Math.min(2, window.devicePixelRatio || 1));
      r.setSize(w, height);
      stage.insertBefore(r.domElement, hint);
      scene.add(new THREE.AmbientLight(0xffffff, 0.75));
      var sun = new THREE.DirectionalLight(0xffffff, 0.9); sun.position.set(4, 8, 6); scene.add(sun);
      var ctl = new L.Orbit(cam, r.domElement);
      ctl.enableDamping = true; ctl.enablePan = false; ctl.minDistance = 5; ctl.maxDistance = 18;
      ctl.target.set(0, 0.6, 0);
      var still = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      ctl.autoRotate = !still; ctl.autoRotateSpeed = 1.4;
      ctl.addEventListener("start", function () { ctl.autoRotate = false; });
      var group = null, feats = [], t0 = performance.now();
      function ball(colour, size) {
        return new THREE.Mesh(new THREE.SphereGeometry(size, 32, 20),
          new THREE.MeshStandardMaterial({ color: colour, roughness: 0.35, metalness: 0.1 }));
      }
      function line(a, b) {
        var g = new THREE.BufferGeometry().setFromPoints([a, b]);
        return new THREE.Line(g, new THREE.LineBasicMaterial({ color: 0x94a3b8 }));
      }
      function build() {
        var d = read();
        if (group) scene.remove(group);
        group = new THREE.Group(); feats = [];
        var pGoal = new THREE.Vector3(0, 2.7, 0), pWho = new THREE.Vector3(0, 1.4, 0);
        var g = ball(IMAP_COLOURS.goal, 0.42); g.position.copy(pGoal); group.add(g);
        var gl = imapText(THREE, "🎯 " + d.goal, IMAP_COLOURS.goal); gl.position.set(0, 3.45, 0); group.add(gl);
        var wh = ball(IMAP_COLOURS.who, 0.32); wh.position.copy(pWho); group.add(wh);
        var wl = imapText(THREE, "👤 " + d.who, IMAP_COLOURS.who); wl.position.set(0, 1.95, 0); group.add(wl);
        group.add(line(pGoal, pWho));
        var n = Math.max(1, d.hows.length);
        d.hows.forEach(function (h, i) {
          var a = (i / n) * Math.PI * 2 + Math.PI / 2;
          var pHow = new THREE.Vector3(Math.cos(a) * 2.6, 0, Math.sin(a) * 2.6);
          var pWhat = new THREE.Vector3(Math.cos(a) * 3.4, -1.3, Math.sin(a) * 3.4);
          var hb = ball(IMAP_COLOURS.how, 0.24); hb.position.copy(pHow); group.add(hb);
          var hl = imapText(THREE, "🔀 " + h.how, IMAP_COLOURS.how); hl.position.copy(pHow).add(new THREE.Vector3(0, 0.62, 0)); group.add(hl);
          var col = IMAP_COLOURS[h.state] || IMAP_COLOURS.implemented;
          var fb = ball(col, 0.36); fb.position.copy(pWhat); group.add(fb);
          var fl = imapText(THREE, "🦄 " + h.what, col); fl.position.copy(pWhat).add(new THREE.Vector3(0, -0.78, 0)); group.add(fl);
          group.add(line(pWho, pHow)); group.add(line(pHow, pWhat));
          fb.userData = { link: h.link, state: h.state }; fl.userData = fb.userData;
          feats.push(fb, fl);
        });
        scene.add(group);
      }
      build();
      api.update = function () { mark(); build(); };
      var ray = new THREE.Raycaster(), ptr = new THREE.Vector2(), down = null;
      r.domElement.addEventListener("pointerdown", function (e) { down = [e.clientX, e.clientY]; });
      r.domElement.addEventListener("pointerup", function (e) {
        if (!down || Math.abs(e.clientX - down[0]) + Math.abs(e.clientY - down[1]) > 6) return;
        var b = r.domElement.getBoundingClientRect();
        ptr.set(((e.clientX - b.left) / b.width) * 2 - 1, -((e.clientY - b.top) / b.height) * 2 + 1);
        ray.setFromCamera(ptr, cam);
        var hit = ray.intersectObjects(feats, false)[0];
        if (hit && hit.object.userData.link) hit.object.userData.link.click();
      });
      function frame(t) {
        if (!stage.isConnected) return;
        feats.forEach(function (o) {
          if (o.isMesh && o.userData.state === "failing") { var s = 1 + 0.12 * Math.sin((t - t0) / 180); o.scale.set(s, s, s); }
          else if (o.isMesh) o.scale.set(1, 1, 1);
        });
        ctl.update(); r.render(scene, cam);
        requestAnimationFrame(frame);
      }
      requestAnimationFrame(frame);
      if (window.ResizeObserver) new ResizeObserver(function () {
        var nw = stage.clientWidth; if (!nw) return;
        cam.aspect = nw / height; cam.updateProjectionMatrix(); r.setSize(nw, height);
      }).observe(stage);
    }).catch(function (e) { hint.textContent = "3D unavailable here: the map is below"; console.error("[lc-imap-3d]", e); });
    return { update: function () { api.update(); } };
  }

  function upgradeImpactMap(el) {
    if (el.dataset.lcUpgraded) return;
    el.dataset.lcUpgraded = "1";
    var raw = (el.querySelector("code") || {}).textContent || "";
    var pitchRef = el.getAttribute("pitch") || "";
    var valuated = el.getAttribute("valuated") === "true", estimated = el.getAttribute("estimated") === "true";
    var view3d = (el.getAttribute("view") || "").toLowerCase() === "3d";
    var h3d = parseInt(el.getAttribute("height"), 10) || 380;
    parseData(raw, "yaml").then(function (m) {
      m = m || {};
      var box = document.createElement("div");
      box.className = "lc-imap";
      if (valuated) box.setAttribute("data-valuated", "true");
      if (estimated) box.setAttribute("data-estimated", "true");
      var mapId = carryId(el, box, "impact_map");
      if (pitchRef) box.setAttribute("data-pitch", pitchRef);
      function render() {
        var pitch = pitchRef ? (window.lcDatasets || {})[pitchRef] : null;
        var goal = m.goal || (pitch && pitch.benefit) || "";
        var who = m.who || (pitch && pitch.who) || "";
        var rows = Array.isArray(m.impacts) ? m.impacts : [];
        var html = "<ul><li class='lc-imap-goal'>🎯 " + (goal ? escapeHtml(goal) : "<span class='lc-pitch-blank'>＿＿＿</span>");
        html += "<ul><li class='lc-imap-who'>👤 " + (who ? escapeHtml(who) : "<span class='lc-pitch-blank'>＿＿＿</span>") + "<ul>";
        html += rows.map(function (r) {
          /* THE LEAF READS ITS FEATURE. feature: names a card; the name on
             the leaf is the card's title (calculated, like the pitch's who)
             and the glyph after it its state — 📝 wanted, 🔧 implemented,
             🟢 proven, 🔴 failing, ⚪ not on this page. The feature is the
             link from the problem space to the solution, so the map says
             where each one stands. A leaf is a 🦄 — the feature's own icon —
             and its name reads as words, never as an id (Michel,
             2026-10-10: "Capitalized, underscores replaced by spaces"). */
          var what;
          if (r.feature) {
            var fc = document.querySelector(".lc-feature[data-lc-id='" + r.feature + "']");
            var st = fc ? (fc.getAttribute("data-status") || "") : "";
            var glyph = !fc ? "⚪" : st === "wanted" ? "📝" : st === "passing" ? "🟢" : st === "failing" ? "🔴" : "🔧";
            var name = leafName((fc && fc._lcFeatureName) || r.what || r.feature);
            what = "<a href='#" + escapeHtml(r.feature) + "' data-feature='" + escapeHtml(r.feature) +
              "' data-state='" + escapeHtml(st || (fc ? "implemented" : "missing")) + "'>" + escapeHtml(name) + " " + glyph + "</a>";
          } else {
            what = escapeHtml(leafName(r.what || ""));
          }
          /* valuated="true" / estimated="true": the leaf shows what the
             stakeholder said it is worth and what the builder said it costs,
             each with its reason — fields a leaf may always carry, shown only
             when the map is asked to (Michel, 2026-10-31: "Stan's valuation
             with comments … hidden by default, activated by knob"; INVE
             now, the full INVEST next module) */
          var notes = "";
          /* target: the measurable hypothesis the feature bets on — "in 30
             minutes", "for $20" — always shown: it is part of the leaf
             (Michel, 2026-10-31) */
          if (r.target !== undefined && r.target !== null && String(r.target).trim())
            notes += "<li class='lc-imap-target'>🎯 " + escapeHtml(String(r.target)) + "</li>";
          if (valuated && (r.value !== undefined && r.value !== null && r.value !== ""))
            notes += "<li class='lc-imap-value'>💰 <b>" + escapeHtml(String(r.value)) + "</b>" +
                     (r.value_why ? " — " + escapeHtml(r.value_why) : "") + "</li>";
          if (estimated && (r.effort !== undefined && r.effort !== null && r.effort !== ""))
            notes += "<li class='lc-imap-effort'>🛠 <b>" + escapeHtml(String(r.effort)) + " pts</b>" +
                     (r.effort_why ? " — " + escapeHtml(r.effort_why) : "") + "</li>";
          return "<li class='lc-imap-how'>🔀 " + escapeHtml(r.how || "") +
            "<ul><li class='lc-imap-what'>🦄 " + what + (notes ? "<ul class='lc-imap-notes'>" + notes + "</ul>" : "") + "</li></ul></li>";
        }).join("");
        html += "</ul></li></ul></li></ul>";
        /* facts: what the map stands on — a list the learner pastes from the
           expert, shown under the tree, read by agents and proofs (Michel,
           2026-10-31: "those facts should also be traced in the map") */
        var facts = Array.isArray(m.facts) ? m.facts.filter(function (f) { return f !== null && f !== undefined && String(f).trim(); }) : [];
        if (facts.length)
          html += "<div class='lc-imap-facts'><b>📌 Facts</b><ul>" + facts.map(function (f) { return "<li>" + escapeHtml(String(f)) + "</li>"; }).join("") + "</ul></div>";
        if (pitchRef) html += "<div class='lc-pitch-meta'><a class='lc-pitch-chip' href='#" + escapeHtml(pitchRef) + "'>✨ reads #" + escapeHtml(pitchRef) + "</a></div>";
        html += "<div class='lc-imap-found' hidden></div>";
        box.innerHTML = html;
        /* the map is a document too: {= map.goal } in a cell, and an agent
           bound to it, read the map as rendered — goal and who included */
        var pub = { goal: goal, who: who, impacts: rows, facts: Array.isArray(m.facts) ? m.facts : [] };
        box.setAttribute("data-lc-value", JSON.stringify(pub));
        if (window.lcSetDataset) window.lcSetDataset(mapId, pub);
      }
      render();
      el.parentNode.replaceChild(box, el);
      if (view3d) {
        var stage = imap3d(box, h3d);
        var render2d = render;
        render = function () { render2d(); stage.update(); };
      }
      if (pitchRef && window.lcDatasetListeners)
        (window.lcDatasetListeners[pitchRef] = window.lcDatasetListeners[pitchRef] || []).push(render);

      /* the leaves follow their cards: a feature that upgrades later (a
         bench slot's), or turns green under ▶, repaints the leaf — only
         when something it shows has changed, so no publish storm */
      var referenced = (Array.isArray(m.impacts) ? m.impacts : [])
        .map(function (r) { return r.feature; }).filter(Boolean);
      function leafSig() {
        return referenced.map(function (id) {
          var fc = document.querySelector(".lc-feature[data-lc-id='" + id + "']");
          return id + ":" + (fc ? (fc.getAttribute("data-status") || "") + "/" + (fc._lcFeatureName || "") : "-");
        }).join("|");
      }
      var lastSig = leafSig();
      /* THE FEATURE SAYS WHICH MAP IT ANSWERS TO (Michel, 2026-11-28). Under
         each card a leaf names: this map, by its goal, and the impacts the
         feature is there for, each with its target — so the impact can be
         rechecked from the feature, without scrolling back to the tree. One
         block per map; a card two maps name wears two. */
      function feet() {
        if (!box.isConnected) return;
        var rows = Array.isArray(m.impacts) ? m.impacts : [];
        var pitch = pitchRef ? (window.lcDatasets || {})[pitchRef] : null;
        var goal = m.goal || (pitch && pitch.benefit) || "";
        referenced.filter(function (id, i) { return referenced.indexOf(id) === i; }).forEach(function (id) {
          var card = document.querySelector(".lc-feature[data-lc-id='" + id + "']");
          if (!card) return;
          var mine = rows.filter(function (r) { return r.feature === id; });
          var html = "🎯 Impact map: <a href='#" + escapeHtml(mapId) + "'>" + escapeHtml(goal || leafName(mapId)) + "</a><ul>" +
            mine.map(function (r) {
              return "<li>🔀 " + escapeHtml(r.how || "") +
                (r.target !== undefined && r.target !== null && String(r.target).trim()
                  ? "<span class='lc-feature-map-target'>🎯 " + escapeHtml(String(r.target)) + "</span>" : "") + "</li>";
            }).join("") + "</ul>";
          var foot = card.querySelector(".lc-feature-map-foot[data-map='" + mapId + "']");
          if (foot && foot._lcHtml === html) return;
          if (!foot) {
            foot = document.createElement("div");
            foot.className = "lc-feature-map-foot";
            foot.setAttribute("data-map", mapId);
            card.appendChild(foot);
          }
          foot._lcHtml = html;
          foot.innerHTML = html;
          foot.setAttribute("data-impacts", String(mine.length));
        });
      }
      feet(); setTimeout(feet, 500); setTimeout(feet, 2000);
      function follow() {
        if (!box.isConnected) return;
        feet();
        var sig = leafSig();
        if (sig === lastSig) return;
        lastSig = sig;
        render();
        collect();
      }
      document.addEventListener("lc-model-changed", follow);

      /* collect the page's APP features as leaves-to-be: the map lists the
         app's features (tag app), never the lesson's own checks — the course
         checks the learner, the app's features check the app (Michel,
         2026-10-01). A feature on the page that no row names is exactly
         what an author should notice. */
      function collect() {
        var found = [];
        document.querySelectorAll(".lc-feature").forEach(function (card) {
          var id = card.getAttribute("data-lc-id") || card.id;
          if (referenced.indexOf(id) >= 0) return;
          if ((card._lcFeatureTags || []).indexOf("app") < 0) return;
          var name = (card.querySelector(".lc-feature-name") || {}).textContent || id || "proof";
          found.push(statusDot(card) + " <a href='#" + escapeHtml(id || "") + "'>" + escapeHtml(name.trim()) + "</a>");
        });
        var slot = box.querySelector(".lc-imap-found");
        if (!slot) return;
        slot.hidden = !found.length;
        if (found.length) slot.innerHTML = "🦄 app features on this page, not yet on the map: " + found.join(" · ");
      }
      setTimeout(function () { follow(); collect(); }, 1000);
      setTimeout(function () { follow(); collect(); }, 4000);
    }).catch(function (e) { fail(el, "lc-imap", e); });
  }

  /* IN-PAGE LINKS THAT SURVIVE THE RUNNER. A leaf's "#trace_proof" and the
     "reads #persona" chips are plain anchors; on /run.html the hash IS the
     page's address (#src=…), so a plain anchor click replaced it and the
     runner rendered nothing — "the link leads nowhere" (Michel, 2026-10-01).
     Scroll to the part instead, and leave the address alone. */
  document.addEventListener("click", function (ev) {
    if (ev.button || ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.altKey) return;
    var a = ev.target && ev.target.closest ? ev.target.closest(".lc-imap a[href^='#'], .lc-pitch a[href^='#']") : null;
    if (!a) return;
    var id = (a.getAttribute("href") || "").slice(1);
    if (!id || /^src=/.test(id)) return;
    var t = document.getElementById(id) || document.querySelector("[data-lc-id='" + id + "']");
    /* A LEAF WHOSE FEATURE IS ELSEWHERE (Michel, 2026-10-10: "clickable, but
       it leads to an empty new page"). The map names features written on
       other pages — Module 03's live in the bench, the map travels on — so
       the click says so, under the leaf, instead of going nowhere. */
    if (!t && a.hasAttribute("data-feature")) {
      ev.preventDefault();
      var li = a.closest("li"), info = li.querySelector(".lc-imap-info");
      if (info) { info.remove(); return; }
      info = document.createElement("div");
      info.className = "lc-imap-info";
      info.textContent = "ℹ️ " + a.textContent.replace(/\s*\S+$/, "") +
        " is not on this page — its feature (#" + id + ") is written on another page. " +
        "Here the map only names it.";
      li.appendChild(info);
      return;
    }
    if (!t) return;
    ev.preventDefault();
    t.scrollIntoView({ behavior: "smooth", block: "center" });
  });

  if (window.lcRegisterUpgrader) {
    window.lcRegisterUpgrader(".highlighter-rouge.persona, pre.persona", upgradePersona);
    window.lcRegisterUpgrader(".highlighter-rouge.pitch, pre.pitch", upgradePitch);
    window.lcRegisterUpgrader(".highlighter-rouge.impact_map, pre.impact_map", upgradeImpactMap);
    window.lcRegisterUpgrader(".highlighter-rouge.retrospective, pre.retrospective", upgradeRetro);
  }
})();
</script>
