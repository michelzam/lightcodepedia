{%- comment -%}
📄 file.md — a fence is a file. A code block with {: .file name="x.csv" }
keeps its text under that name; a runner's open("x.csv") reads it like a
file (pyrun.md's bootstrap). A .dataset block answers to "<id>.csv" and
"<id>.json" too. Michel, 2026-10-28: "make/fake an open file from the
micropython script who will in fact embed a csv file containing the
entertainer song, then play the song".

A FILE HAS TWO DOORS TO THE DEVICE (Michel, 2026-11-28: "a user to be able to
upload the file … a visual component … other component on the same page could
use a knob called source to point out to that upload component" → "why not
merge all of them in just one component? … in file a upload and a download
knobs" → "go file, with a small button too to pick the file from the finder
or explorer… and a save_as button too"):

  upload="true"    a drop zone and an ⬆ button: the visitor's file becomes this
                   file's content (accept=".csv,.json" limits the kinds,
                   max="2000" the size in KB). ↺ brings the author's text back.
  download="true"  a ⬇ button: the content goes to the visitor's device, under
                   the file's name (the share sheet on a phone, "Save to
                   Files"; a Save-as dialog where a desktop browser has one; a
                   plain download elsewhere).
The buttons are icons (Michel, same day: "I like download better, and an icon
is even better, with tooltip or longtap showing the label"): the label is the
tooltip on a pointer, and a long press says it on a touch screen.
  source="<id>"    the content is another part's: a dataset's rows (as csv or
                   json, by the name's extension), a pad's text, another file.

A file whose name ends in .csv, .json, .yaml or .yml is also ROWS: it answers
to its #id as a dataset, so a datagrid, a chart or a query points at it with
source="<id>" and follows every upload. Nothing leaves the browser: the page
is still not a disk, the file only has a door to one. Without these knobs a
file looks and behaves exactly as before.
{%- endcomment -%}
<style>
.lc-file { border: 1px solid #d0d0d0; border-radius: 8px; overflow: hidden; margin: 1em 0; background: white; }
.lc-file-title { background: #f3f4f6; padding: 0.45em 0.9em; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.85em; color: #444; border-bottom: 1px solid #d0d0d0; }
.lc-file pre { margin: 0; padding: 0.6em 0.9em; border: 0; border-radius: 0; max-height: 14em; overflow: auto; }
.lc-file[hidden] { display: none; }
/* the two doors: a bar under the title, a drop zone while the file is empty */
.lc-file-bar { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Inter, sans-serif; display: flex; flex-wrap: wrap; align-items: center; gap: 0.5em; padding: 0.5em 0.9em; border-bottom: 1px solid #e5e7eb; background: #fafafa; font-size: 0.88em; }
.lc-file-bar button { font: inherit; font-weight: 600; font-size: 1.15em; line-height: 1; padding: 0.3em 0.55em; min-width: 2.2em; -webkit-touch-callout: none; user-select: none; -webkit-user-select: none; border: 1px solid #c8d8ef; border-radius: 7px; background: #eef4fd; color: #0b4a8f; cursor: pointer; }
.lc-file-bar button:hover { background: #e3eefc; }
.lc-file-bar .lc-file-reset { background: none; border-color: transparent; color: #64748b; }
.lc-file-say { color: #475569; }
.lc-file-say[data-ok="0"] { color: #b91c1c; }
.lc-file-drop { margin: 0.7em 0.9em; padding: 1.1em 0.8em; border: 2px dashed #c7d2fe; border-radius: 10px; text-align: center; color: #64748b; font-size: 0.9em; }
.lc-file.lc-file-over .lc-file-drop, .lc-file.lc-file-over { border-color: #6366f1; background: #eef2ff; }
.lc-file-drop[hidden] { display: none; }
.lc-file pre[hidden] { display: none; }
</style>
<script>
(function () {
  if (window.lcFileText) return;
  window.lcFiles = window.lcFiles || {};
  function csvOf(rows) {
    if (!rows || !rows.length) return "";
    var keys = Object.keys(rows[0]).filter(function (k) { return k.charAt(0) !== "_"; });
    var cell = function (v) { v = v == null ? "" : String(v); return /[",\n]/.test(v) ? '"' + v.replace(/"/g, '""') + '"' : v; };
    return keys.join(",") + "\n" + rows.map(function (r) { return keys.map(function (k) { return cell(r[k]); }).join(","); }).join("\n") + "\n";
  }
  /* the text behind a name, or null: a .file fence first, then a dataset's door */
  window.lcFileText = function (name) {
    name = String(name || "");
    if (Object.prototype.hasOwnProperty.call(window.lcFiles, name)) return window.lcFiles[name];
    var m = /^([A-Za-z_][\w-]*)\.(csv|json)$/.exec(name), rows = m && window.lcDatasets ? window.lcDatasets[m[1]] : null;
    if (!rows) return null;
    return m[2] === "json" ? JSON.stringify(rows, null, 2) : csvOf(rows);
  };
  var ROWS = /\.(csv|json|ya?ml)$/i;
  function kb(n) { return n < 1024 ? n + " B" : n < 1048576 ? (n / 1024).toFixed(1) + " KB" : (n / 1048576).toFixed(1) + " MB"; }
  function mk(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text) e.textContent = text; return e; }

  /* another part's content, as this file's text: rows by the name's extension, a pad's or a file's text as it is */
  function sourceText(src, name) {
    var rows = window.lcDatasets ? window.lcDatasets[src] : null;
    if (Array.isArray(rows)) return /\.json$/i.test(name) ? JSON.stringify(rows, null, 2) + "\n" : csvOf(rows);
    var el = document.querySelector('[data-lc-id="' + src + '"]') || document.getElementById(src);
    if (!el) return null;
    if (el.getAttribute("data-lc-file")) return window.lcFiles[el.getAttribute("data-lc-file")];
    var ta = el.querySelector(".lc-mdpad-in, textarea");
    if (ta) return ta.value;
    var code = el.querySelector("code");
    return code ? code.textContent : null;
  }

  function upgradeFile(el) {
    if (el.dataset.lcFileDone) return; el.dataset.lcFileDone = "1";
    var name = el.getAttribute("name") || el.id || "";
    if (!name) return;
    var code = el.querySelector("code") || el;
    var pre = el.querySelector("pre") || code;
    var starter = code.textContent.replace(/\n+$/, "");
    starter = starter ? starter + "\n" : "";
    var id = el.id || "";
    var upload = el.getAttribute("upload") === "true", saveAs = el.getAttribute("download") === "true";
    var src = el.getAttribute("source") || "";
    el.classList.add("lc-file");
    el.setAttribute("data-lc-file", name);
    if (id && !el.getAttribute("data-lc-id")) el.setAttribute("data-lc-id", id);
    var t = mk("div", "lc-file-title", "📄 " + name);
    el.insertBefore(t, el.firstChild);
    if (el.hasAttribute("hidden") || el.getAttribute("folded") === "true") el.hidden = true;

    var say = null, drop = null, reset = null;
    function tell(text, ok) { if (say) { say.textContent = text || ""; say.setAttribute("data-ok", ok === false ? "0" : "1"); } }
    /* an icon button: its label is the tooltip, the name a screen reader says,
       and what a long press shows on a touch screen (the press then does nothing else) */
    function icon(cls, glyph, label) {
      var b = mk("button", cls, glyph); b.type = "button";
      b.title = label; b.setAttribute("aria-label", label);
      var timer = null, held = false, before = null;
      var end = function () {
        clearTimeout(timer);
        if (held && before) setTimeout(function () { if (say && say.textContent === label) tell(before[0], before[1]); }, 1600);
      };
      b.addEventListener("pointerdown", function (e) {
        held = false;
        if (e.pointerType === "mouse") return;
        timer = setTimeout(function () {
          held = true;
          before = [say ? say.textContent : "", !say || say.getAttribute("data-ok") !== "0"];
          tell(label);
        }, 450);
      });
      ["pointerup", "pointerleave", "pointercancel"].forEach(function (ev) { b.addEventListener(ev, end); });
      b.addEventListener("contextmenu", function (e) { if (held) e.preventDefault(); });
      b.addEventListener("click", function (e) { if (held) { e.stopImmediatePropagation(); e.preventDefault(); held = false; } }, true);
      return b;
    }

    /* the one place a file's content changes: the registry open() reads, the
       text shown, and, for a file of rows, the dataset its #id answers to */
    function put(text, from) {
      text = text == null ? "" : String(text);
      window.lcFiles[name] = text;
      /* a file nobody replaced keeps the author's block as the page painted it */
      if (code.textContent.replace(/\n+$/, "") !== text.replace(/\n+$/, "")) code.textContent = text;
      el.setAttribute("data-lc-size", String(text.length));
      el.setAttribute("data-lc-loaded", from ? "1" : "0");
      if (from) el.setAttribute("data-lc-from", from); else el.removeAttribute("data-lc-from");
      if (drop) { drop.hidden = !!text; pre.hidden = !text; }
      if (reset) reset.hidden = !from;
      if (id && ROWS.test(name) && window.lcSetDataset) {
        var fmt = /\.csv$/i.test(name) ? "csv" : /\.json$/i.test(name) ? "json" : "yaml";
        if (!text.trim()) window.lcSetDataset(id, []);
        else if (window.lcParseDataText) {
          Promise.resolve().then(function () { return window.lcParseDataText(text, fmt); }).then(function (rows) {
            window.lcSetDataset(id, Array.isArray(rows) ? rows : rows ? [rows] : []);
          }).catch(function (e) {
            window.lcSetDataset(id, []);
            tell("⚠ " + name + " does not read as " + fmt + ": " + ((e && e.message) || e), false);
          });
        }
      }
      /* a pad that names this file as its source absorbs the text — only what
         a visitor brought, never over the pad's own seed with an empty file */
      if (id && (from || text)) {
        document.querySelectorAll('.lc-mdpad[data-lc-pad-source="' + id + '"] .lc-mdpad-in').forEach(function (ta) {
          if (ta.value === text.replace(/\n+$/, "")) return;
          ta.value = text.replace(/\n+$/, "");
          ta.dispatchEvent(new Event("input", { bubbles: true }));
        });
      }
      try { document.dispatchEvent(new CustomEvent("lc-file-changed", { detail: { id: id, name: name, from: from || "" } })); } catch (e) {}
    }

    if (upload || saveAs) {
      var bar = mk("div", "lc-file-bar");
      el.insertBefore(bar, t.nextSibling);
      if (upload) {
        var accept = el.getAttribute("accept") || "";
        var max = parseInt(el.getAttribute("max") || "2000", 10) * 1024;
        var input = mk("input"); input.type = "file"; input.hidden = true; if (accept) input.accept = accept;
        input.setAttribute("aria-label", "Choose a file for " + name);
        var pick = icon("lc-file-pick", "⬆️", "Upload a file");
        reset = icon("lc-file-reset", "↺", "Back to the page's own"); reset.hidden = true;
        drop = mk("div", "lc-file-drop", "Drop a file here" + (accept ? " (" + accept + ")" : "") + ", or press ⬆️");
        bar.appendChild(pick); bar.appendChild(input);
        el.insertBefore(drop, bar.nextSibling);
        var take = function (f) {
          if (!f) return;
          var ext = "." + (f.name.split(".").pop() || "").toLowerCase();
          if (accept && accept.toLowerCase().split(",").map(function (x) { return x.trim(); }).indexOf(ext) < 0) {
            tell("✗ " + f.name + " is not one of " + accept, false); return;
          }
          if (f.size > max) { tell("✗ " + f.name + " is " + kb(f.size) + ", more than the " + kb(max) + " this file takes", false); return; }
          var r = new FileReader();
          r.onload = function () {
            var text = String(r.result || "");
            if (/\u0000/.test(text.slice(0, 2000))) { tell("✗ " + f.name + " is not a text file", false); return; }
            put(text, f.name);
            tell("✓ " + f.name + " · " + kb(f.size));
          };
          r.onerror = function () { tell("✗ " + f.name + " could not be read", false); };
          r.readAsText(f);
        };
        pick.addEventListener("click", function () { input.click(); });
        input.addEventListener("change", function () { take(input.files && input.files[0]); input.value = ""; });
        reset.addEventListener("click", function () { put(starter, ""); tell(""); });
        ["dragenter", "dragover"].forEach(function (ev) {
          el.addEventListener(ev, function (e) { e.preventDefault(); el.classList.add("lc-file-over"); });
        });
        ["dragleave", "drop"].forEach(function (ev) {
          el.addEventListener(ev, function (e) { e.preventDefault(); el.classList.remove("lc-file-over"); });
        });
        el.addEventListener("drop", function (e) { take(e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files[0]); });
      }
      if (saveAs) {
        var save = icon("lc-file-save", "⬇️", "Download " + name);
        bar.appendChild(save);
        save.addEventListener("click", function () {
          var text = window.lcFileText(name) || "";
          if (!text) { tell("Nothing to download yet.", false); return; }
          var done = function (n) { tell("✓ " + n + " · " + kb(text.length)); };
          var plain = function () {
            var a = mk("a"); a.href = URL.createObjectURL(new Blob([text], { type: "text/plain;charset=utf-8" }));
            a.download = name; document.body.appendChild(a); a.click(); a.remove();
            setTimeout(function () { URL.revokeObjectURL(a.href); }, 1000);
            done(name);
          };
          var touch = window.matchMedia && window.matchMedia("(pointer: coarse)").matches;
          /* on a phone: the share sheet, where "Save to Files" lives */
          if (touch && !window.lcNoSavePicker && navigator.canShare && window.File) {
            var f = new File([text], name, { type: /\.csv$/i.test(name) ? "text/csv" : /\.json$/i.test(name) ? "application/json" : "text/plain" });
            if (navigator.canShare({ files: [f] })) {
              navigator.share({ files: [f], title: name }).then(function () { done(name); })
                .catch(function (e) { if (!e || e.name !== "AbortError") plain(); });
              return;
            }
          }
          if (window.showSaveFilePicker && !window.lcNoSavePicker) {   /* a real Save-as dialog, where there is one */
            window.showSaveFilePicker({ suggestedName: name }).then(function (h) {
              return h.createWritable().then(function (w) { return w.write(text).then(function () { return w.close(); }); })
                      .then(function () { done(h.name || name); });
            }).catch(function (e) { if (!e || e.name !== "AbortError") plain(); });
            return;
          }
          plain();
        });
      }
      if (reset) bar.appendChild(reset);
      say = mk("span", "lc-file-say"); bar.appendChild(say);
    }

    if (src) {
      /* fed by another part: read now, and again whenever the page's data moves */
      el.setAttribute("data-lc-source", src);
      var last = null;
      var follow = function () {
        var text = sourceText(src, name);
        if (text == null || text === last) return;
        last = text; put(text, "");
      };
      follow();
      ["lc-model-changed", "lc-file-changed", "input"].forEach(function (ev) {
        document.addEventListener(ev, function () { setTimeout(follow, 60); }, true);
      });
      if (window.lcDatasetListeners) {
        var onRows = function () { setTimeout(follow, 0); };
        onRows._lcEl = el;                                   /* dies with its part */
        (window.lcDatasetListeners[src] = window.lcDatasetListeners[src] || []).push(onRows);
      }
      setTimeout(follow, 400); setTimeout(follow, 1500);     /* a source that paints after this file */
    } else put(starter, "");
  }
  if (window.lcRegisterUpgrader) window.lcRegisterUpgrader(".highlighter-rouge.file, pre.file", upgradeFile);
  else document.querySelectorAll(".highlighter-rouge.file, pre.file").forEach(upgradeFile);
})();
</script>
