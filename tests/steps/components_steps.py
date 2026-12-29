import re
import datetime
from behave import when, then
from playwright.sync_api import expect


@when('I click the grid row containing "{text}"')
def step_click_grid_row(context, text):
    row = context.page.locator(".ag-row", has_text=text).first
    row.wait_for(state="visible", timeout=20_000)
    row.click()
    context.page.wait_for_timeout(400)


@then('a form titled "{title}" is visible')
def step_form_titled(context, title):
    name = context.page.locator(".lc-form-title .lc-form-name", has_text=title).first
    expect(name).to_be_visible(timeout=10_000)


@when("I open the first accordion section")
def step_open_accordion(context):
    summary = context.page.locator(".lc-accordion details summary").first
    summary.wait_for(state="visible", timeout=15_000)
    summary.click()
    context.page.wait_for_timeout(600)  # lazy markdown render


@then("the accordion section body has content")
def step_accordion_body(context):
    body = context.page.locator(".lc-accordion details[open] .lc-ac-body").first
    expect(body).to_be_visible(timeout=10_000)
    assert body.inner_text().strip(), "accordion body is empty"


@then('an embedded iframe from "{host}" is present')
def step_iframe_present(context, host):
    frame = context.page.locator("iframe[src*='" + host + "']").first
    expect(frame).to_be_attached(timeout=10_000)


@when('I pick the quiz answer "{answer}"')
def step_pick_quiz_answer(context, answer):
    context._quiz_sel = ".lc-quiz li"
    li = context.page.locator(context._quiz_sel, has_text=answer).first
    li.wait_for(state="visible", timeout=15_000)
    li.click()
    context._quiz_answer = answer
    context.page.wait_for_timeout(300)


@when('I pick "{answer}" in the quiz "{quiz_id}"')
def step_pick_in_quiz(context, answer, quiz_id):
    # a page with several quizzes: address one by its id (or its quiz-N seat)
    context._quiz_sel = ".lc-quiz[data-lc-quiz-id='" + quiz_id + "'] li"
    li = context.page.locator(context._quiz_sel, has_text=answer).first
    li.wait_for(state="visible", timeout=15_000)
    li.click()
    context._quiz_answer = answer
    context.page.wait_for_timeout(300)


def _quiz_sel(context):
    """the quiz option selector a step set, else every quiz's options. NOT
    getattr(context, "_quiz_sel", …): behave's context raises KeyError, not
    AttributeError, for a missing name starting with _ — the default never
    applied and both keyboard scenarios crashed before checking (pedia's
    full suite, red since 2026-11-14)"""
    try:
        return context._quiz_sel
    except (AttributeError, KeyError):
        return ".lc-quiz li"


@then("that quiz answer is marked correct")
def step_quiz_correct(context):
    li = context.page.locator(_quiz_sel(context),
                              has_text=context._quiz_answer).first
    expect(li).to_have_class(re.compile(r"lc-quiz-correct"), timeout=5_000)


@then("that quiz answer is marked wrong")
def step_quiz_wrong(context):
    li = context.page.locator(_quiz_sel(context),
                              has_text=context._quiz_answer).first
    expect(li).to_have_class(re.compile(r"lc-quiz-wrong"), timeout=5_000)


@when('I click the bound grid "{grid_id}" row containing "{text}"')
def step_click_bound_grid_row(context, grid_id, text):
    row = context.page.locator(
        ".lc-datagrid[data-lc-id='" + grid_id + "'] tbody tr", has_text=text
    ).first
    row.wait_for(state="visible", timeout=15_000)
    row.click()
    context.page.wait_for_timeout(500)


@then('the detail chart bound to "{grid_id}" renders a canvas')
def step_detail_chart_canvas(context, grid_id):
    canvas = context.page.locator(
        ".lc-chart[data-bound-to='" + grid_id + "'] canvas"
    ).first
    expect(canvas).to_be_visible(timeout=10_000)


@then("the markdown pad shows an editor and a rendered preview")
def step_mdpad(context):
    pad = context.page.locator(".lc-mdpad").first
    expect(pad).to_be_visible(timeout=15_000)
    expect(pad.locator("textarea.lc-mdpad-in")).to_be_visible()
    # the preview renders the seed markdown to HTML (a heading element appears)
    expect(pad.locator(".lc-mdpad-out h2")).to_be_visible(timeout=15_000)


@then("a live Python editor is visible")
def step_live_python_editor(context):
    pad = context.page.locator(".lc-pyrun").first
    expect(pad).to_be_visible(timeout=15_000)
    expect(pad.locator("textarea")).to_be_visible()


@then("a live SQL editor is visible")
def step_sql_editor_visible(context):
    expect(context.page.locator("textarea.lc-query-editor").first).to_be_visible(timeout=10_000)


@then("a red coloured word is rendered")
def step_red_colour(context):
    el = context.page.locator(".markdown-body .red").first
    el.wait_for(state="attached", timeout=10_000)
    color = context.page.evaluate(
        "() => { var e = document.querySelector('.markdown-body .red');"
        " return e ? getComputedStyle(e).color : null; }"
    )
    # #c0392b == rgb(192, 57, 43)
    assert color and color.replace(" ", "") == "rgb(192,57,43)", (
        "expected red rgb(192,57,43), got %r" % (color,)
    )


@then("the mdpad preview shows a red word")
def step_mdpad_red(context):
    el = context.page.locator(".lc-mdpad-out .red").first
    el.wait_for(state="attached", timeout=20_000)
    color = context.page.evaluate(
        "() => { var e = document.querySelector('.lc-mdpad-out .red');"
        " return e ? getComputedStyle(e).color : null; }"
    )
    assert color and color.replace(" ", "") == "rgb(192,57,43)", (
        "expected red in mdpad preview, got %r" % (color,)
    )


@then("the mdpad italic text is not coloured")
def step_mdpad_italic_not_red(context):
    # regression: a *italic* before a later {: .red} must NOT inherit the colour
    color = context.page.evaluate(
        "() => { var ems = document.querySelectorAll('.lc-mdpad-out em');"
        " for (var i = 0; i < ems.length; i++) {"
        "   if (/italic/.test(ems[i].textContent)) return getComputedStyle(ems[i]).color;"
        " } return null; }"
    )
    # .red is #c0392b == rgb(192, 57, 43); the italic word must not be that
    assert color and color.replace(" ", "") != "rgb(192,57,43)", (
        "italic text wrongly coloured red: %r" % (color,)
    )


@then("a scanned subtree's root-absolute image resolves under the base path")
def step_base_path_heal(context):
    # scanElement() is the choke point every component's injected HTML passes
    # through. Force a project base (the suite serves at a domain root, where
    # lcBase is "") and confirm a freshly-injected root-absolute image gains the
    # base prefix — while a full URL would be left alone. Scoped to the subtree.
    src = context.page.evaluate(
        """() => {
          window.lcBase = "/lightcodelab";
          const box = document.createElement("div");
          document.body.appendChild(box);
          box.innerHTML = '<img id="_lc_heal" src="/assets/lab.jpg">';
          window.lcScanElement(box);
          return document.getElementById("_lc_heal").getAttribute("src");
        }"""
    )
    assert src == "/lightcodelab/assets/lab.jpg", "media not healed by scanElement: " + str(src)


@then("the block component's image is loaded, not broken")
def step_block_image_loaded(context):
    # the .block upgrader injects <img src="/assets/lab.jpg"> client-side; under
    # the base-path harness it must heal + download. naturalWidth stays 0 on a
    # 404, so this is the end-to-end guard the domain-root suite could not give.
    img = context.page.locator(".lc-block img").first
    img.wait_for(state="visible", timeout=20_000)
    context.page.wait_for_function(
        "el => el.complete && el.naturalWidth > 0",
        arg=img.element_handle(),
        timeout=20_000,
    )


@then("the folder gallery shows at least {n:d} cards")
def step_gallery_cards(context, n):
    # .folder enumerates from the build-time manifest (no GitHub API); on the
    # private lab the old API path 404'd for anonymous visitors. Cards proving.
    context.page.wait_for_selector(".lc-card h3 a", timeout=20_000)
    count = context.page.locator(".lc-cards .lc-card").count()
    assert count >= n, "only %d cards" % count


@then("the folder gallery shows no error card")
def step_gallery_no_error(context):
    txt = context.page.locator(".lc-cards").first.inner_text()
    assert "HTTP 4" not in txt and "not set" not in txt, txt[:200]


@then("the sitemap graph shows at least {n:d} nodes")
def step_sitemap_nodes(context, n):
    # .sitemap enumerates from the same build-time manifest (no GitHub API).
    context.page.wait_for_selector(".lc-sitemap .lc-sm-node", timeout=20_000)
    count = context.page.locator(".lc-sitemap .lc-sm-node").count()
    assert count >= n, "only %d nodes" % count
    assert context.page.locator(".lc-sm-msg", has_text="⚠").count() == 0, "sitemap error message shown"


@then("clicking a sitemap node opens its page")
def step_sitemap_node_click(context):
    # graph nodes are injected after every healing pass — their navigation must
    # still resolve under a project base (was a plain 404 on the deployed lab)
    context.page.locator(".lc-sitemap .lc-sm-node circle").first.click()
    context.page.wait_for_load_state()
    context.page.wait_for_timeout(500)
    assert "404" not in (context.page.title() or ""), context.page.url
    expect(context.page.locator("main h1").first).to_be_visible()


@then("every footnote on the page resolves")
def step_footnotes_resolve(context):
    got = context.page.evaluate(
        """() => ({
             refs: document.querySelectorAll('sup[id^=fnref] a.footnote').length,
             defs: document.querySelectorAll('div.footnotes li[id^=fn]').length,
             raw: (document.body.innerText.match(/\\[\\^\\w+\\]/g) || []),
           })"""
    )
    assert got["refs"] >= 4, "expected the page's footnote refs to render: %r" % got
    assert got["defs"] >= 4, "expected their definitions to survive: %r" % got
    assert not got["raw"], "raw footnote markup left on the page: %r" % got["raw"]


# ── Accessibility: keyboard operability ──────────────────────────────────────
# axe cannot see these. It reports zero keyboard violations on a page whose
# quiz answers are <li> with a click listener, because "this element has a
# handler and no keyboard path" is not statically decidable. So the keyboard
# dimension is covered here, in the suite that already gates every push.


@when('I tab to the quiz answer "{answer}"')
def step_tab_to_quiz_answer(context, answer):
    """Press Tab until it lands there — never .focus().

    .focus() moves focus programmatically and succeeds on an element no Tab
    could ever reach, so the first version of this step passed against a
    keyboard-dead quiz. Only walking the real tab order proves anything.
    """
    li = context.page.locator(".lc-quiz li", has_text=answer).first
    li.wait_for(state="visible", timeout=15_000)
    context.page.evaluate("() => (document.body.focus(), document.activeElement.blur())")
    for _ in range(120):
        context.page.keyboard.press("Tab")
        # It must BE a quiz option, not merely contain the words: tutorial101
        # has "breed: Labrador Retriever" in a form above the quiz, so a text
        # match alone stopped on that input and pressed Enter into a textbox.
        if context.page.evaluate(
            """t => { const a = document.activeElement;
                      return !!a && a.matches('.lc-quiz li')
                             && (a.textContent || '').includes(t); }""",
            answer,
        ):
            context._quiz_answer = answer
            return
    raise AssertionError("Tab never reached the answer %r — it is not in the tab order" % answer)


@then("that quiz answer is the focused element")
def step_quiz_focused(context):
    focused = context.page.evaluate(
        "() => (document.activeElement && document.activeElement.textContent || '').trim()"
    )
    assert context._quiz_answer in focused, (
        "expected the answer to hold focus, got: " + focused[:80]
    )


@when('I press "{key}"')
def step_press_key(context, key):
    context.page.keyboard.press(key)
    context.page.wait_for_timeout(300)


@then('the quiz answer "{answer}" exposes the role "{role}"')
def step_quiz_role(context, answer, role):
    li = context.page.locator(".lc-quiz li", has_text=answer).first
    expect(li).to_have_attribute("role", role, timeout=5_000)


@then('the quiz answer "{answer}" is announced as checked')
def step_quiz_checked(context, answer):
    li = context.page.locator(".lc-quiz li", has_text=answer).first
    expect(li).to_have_attribute("aria-checked", "true", timeout=5_000)


@then("every quiz answer is reachable by keyboard")
def step_quiz_all_reachable(context):
    missing = context.page.evaluate(
        """() => Array.from(document.querySelectorAll('.lc-quiz li'))
                 .filter(li => li.getAttribute('tabindex') === null)
                 .map(li => (li.textContent || '').trim().slice(0, 40))"""
    )
    assert not missing, "answers with no tab stop: " + repr(missing)


@then("that quiz answer is not the focused element")
def step_quiz_not_focused(context):
    focused = context.page.evaluate(
        "() => (document.activeElement && document.activeElement.textContent || '').trim()"
    )
    assert context._quiz_answer not in focused, (
        "focus should have moved off the answer, still on: " + focused[:80]
    )


@then("every agent form field has an accessible name")
def step_agent_fields_named(context):
    # axe's `label` rule: a placeholder is not a name, and an off-screen
    # input is still in the accessibility tree. Mirror the rule's inputs —
    # aria-label, aria-labelledby, title, or a <label> that points here.
    unnamed = context.page.evaluate(
        """() => Array.from(document.querySelectorAll(
                   '.lc-agent input, .lc-agent textarea, .lc-agent select'))
                 .filter(el => {
                   if (el.type === 'hidden') return false;
                   if (el.getAttribute('aria-label')) return false;
                   if (el.getAttribute('aria-labelledby')) return false;
                   if (el.getAttribute('title')) return false;
                   if (el.id && document.querySelector(
                         'label[for="' + CSS.escape(el.id) + '"]')) return false;
                   if (el.closest('label')) return false;
                   return true;
                 })
                 .map(el => el.tagName.toLowerCase() + '[' +
                            (el.type || '') + '] ' +
                            (el.className || '') + ' ph=' +
                            (el.getAttribute('placeholder') || '—'))"""
    )
    assert not unnamed, (
        "%d agent field(s) with no accessible name:\n  %s"
        % (len(unnamed), "\n  ".join(unnamed))
    )


# ── accessible names on inputs (axe rule "label") ─────────────────────────
# The engine's editors and form fields are visually framed by their chrome
# but were programmatically nameless. These pin the accessible name at the
# source components, so the private axe ratchet never goes red on them again.

_NAME_PROBE = """(sel) => {
  const bad = [];
  document.querySelectorAll(sel).forEach(el => {
    const name = el.getAttribute('aria-label')
      || (el.labels && el.labels.length)
      || el.getAttribute('aria-labelledby')
      || el.getAttribute('title');
    if (!name) bad.push(el.outerHTML.slice(0, 120));
  });
  return bad;
}"""


@then("every code editor on the page exposes an accessible name")
def step_editors_named(context):
    bad = context.page.evaluate(
        _NAME_PROBE, ".lc-pyrun-code, .lc-pyrepl-input, .lc-mdpad-in")
    assert not bad, "nameless editors:\n" + "\n".join(bad)


@then("every form control on the page exposes an accessible name")
def step_form_named(context):
    bad = context.page.evaluate(
        _NAME_PROBE,
        ".lc-form-bool input, .lc-form-select, input[type=range].lc-form-range")
    assert not bad, "nameless form controls:\n" + "\n".join(bad)


# ── the page's own tags, beside its title ─────────────────────────────────
# A page's tags live on its features, which are hidden by default, so the
# folder card showed them and the page itself showed nothing. The chips ride
# INSIDE the h1: that is what keeps the title on one line.

def _title_tags(context):
    return context.page.evaluate(
        """() => Array.from(document.querySelectorAll('h1 .lc-title-tag'))
                     .map(el => el.textContent.trim())""")


@then('the page title shows the tags "{names}"')
def step_title_tags(context, names):
    want = [n.strip() for n in names.split(",") if n.strip()]
    got = _title_tags(context)
    for n in want:
        assert n in got, f"missing tag {n!r} beside the title; got {got}"


@then("the tags sit inside the page title")
def step_title_tags_inline(context):
    # the chip's OWN h1 — on a runner page the document's first h1 is the
    # host page's hidden title, not the rendered document's
    inside = context.page.evaluate(
        """() => {
             const chip = document.querySelector('.lc-title-tag');
             return !!(chip && chip.closest('h1'));
           }""")
    assert inside, "the tag chips are not inside the h1 — the title gained a line"


@then("the page title shows no tags")
def step_title_no_tags(context):
    got = _title_tags(context)
    assert not got, f"expected a bare title, got {got}"


@then("a QR on the page encodes this page's address")
def step_qr_here(context):
    """The library draws into a table/canvas, so the assertion is on what the
    upgrader was handed: the here="true" widget must exist and carry a code,
    and its caption must be the fence's only line."""
    got = context.page.evaluate(
        """() => {
             const w = Array.from(document.querySelectorAll('.lc-qr')).find(
               el => el.querySelector('.lc-qr-label')
                  && /this page/i.test(el.querySelector('.lc-qr-label').textContent));
             return w ? {found: true, text: w.getAttribute('data-lc-text'),
                         href: location.href} : {found: false};
           }""")
    assert got["found"], "no .qr with the here caption rendered"
    assert got["text"] == got["href"], f"encoded {got['text']!r}, page is {got['href']!r}"


@then("a round image embed is on the page")
def step_round_embed(context):
    box = context.page.locator(".lc-embed-circle img").first
    expect(box).to_be_visible(timeout=15_000)
    radius = context.page.evaluate(
        """() => getComputedStyle(document.querySelector('.lc-embed-circle img')).borderRadius""")
    assert "50%" in radius, f"not round: border-radius is {radius!r}"


@then('the chart "{cid}" reports {n:d} bars')
def step_chart_bar_count(context, cid, n):
    """What the model would read: rects if the chart drew SVG, otherwise the
    count the canvas recorded."""
    got = context.page.evaluate(
        """(id) => {
             const el = document.querySelector(`[data-lc-id="${id}"]`)
                     || document.querySelector('.lc-chart');
             if (!el) return null;
             const rects = el.querySelectorAll('rect').length;
             return rects || parseInt(el.getAttribute('data-lc-bars') || '0', 10);
           }""", cid)
    assert got == n, f"the chart reports {got} bars, expected {n}"


# ── paper ───────────────────────────────────────────────────────────────────
# The PDF export (tools/export_pdfs.py) prints through this same stylesheet,
# so what the workflow produces is what these steps assert.
@when("the page is shown as it would print")
def step_emulate_print(context):
    context.page.emulate_media(media="print")
    context.page.wait_for_timeout(300)


@then("no button is offered on paper")
def step_no_buttons_on_paper(context):
    left = context.page.evaluate("""() => [...document.querySelectorAll(
      '#lc-topbar, .lc-edit-fab, .lc-feature-run, .lc-guide-ask, .lc-mode-fab')]
      .filter(el => el.getBoundingClientRect().height > 0)
      .map(el => el.id || el.className)""")
    assert not left, "these would print: %r" % left


@then("every accordion is open on paper")
def step_accordions_open(context):
    hidden = context.page.evaluate("""() => [...document.querySelectorAll('details')]
      .filter(d => { const body = [...d.children].find(c => c.tagName !== 'SUMMARY');
                     return body && body.getBoundingClientRect().height === 0; }).length""")
    assert hidden == 0, "%d accordion(s) would print as a hole" % hidden


# ── cols="2;1" ──────────────────────────────────────────────────────────────
def _grid_widths(context, template_kind):
    """Every .lc-blocks on the page, as its measured column widths."""
    return context.page.evaluate("""() => [...document.querySelectorAll('.lc-blocks')]
      .map(b => getComputedStyle(b).gridTemplateColumns.split(' ')
        .map(w => Math.round(parseFloat(w))))""")


@then("a weighted block splits its width two to one")
def step_weighted_cols(context):
    grids = _grid_widths(context, "weighted")
    two_to_one = [g for g in grids
                  if len(g) == 2 and g[1] and 1.9 <= g[0] / g[1] <= 2.1]
    assert two_to_one, "no 2:1 grid on the page — got %r" % grids


@then('a plain "cols" block still splits evenly')
def step_even_cols(context):
    grids = _grid_widths(context, "even")
    even = [g for g in grids if len(g) == 2 and g[1] and 0.98 <= g[0] / g[1] <= 1.02]
    assert even, "the old cols=\"2\" meaning changed — got %r" % grids


@then("an accordion given an id can be opened by that id")
def step_accordion_by_id(context):
    """Build one the way a page does, then drive it the way a script line
    does: window.lcVerbs.act('open', <the element the id resolves to>)."""
    got = context.page.evaluate("""() => {
      const pre = document.createElement('pre');
      pre.id = 'tour_target';
      const code = document.createElement('code');
      code.textContent = '### One\\nfirst\\n\\n### Two\\nsecond\\n';
      pre.appendChild(code);
      document.querySelector('.markdown-body, main, body').appendChild(pre);
      window.lcUpgradeAccordion ? window.lcUpgradeAccordion(pre) : window.lcScanElement(pre.parentNode);
      pre.className = 'accordion';
      window.lcScanElement(document.body);
      const el = document.getElementById('tour_target');
      if (!el || !el.classList.contains('lc-accordion')) return { kept: false };
      window.lcVerbs.act('open', el);
      const open1 = [...el.querySelectorAll('details')].filter(d => d.open).length;
      window.lcVerbs.act('close', el);
      const open2 = [...el.querySelectorAll('details')].filter(d => d.open).length;
      return { kept: true, opened: open1, closed: open2 };
    }""")
    assert got.get("kept"), "the accordion dropped the author's id"
    assert got["opened"] == 2 and got["closed"] == 0, got


# ── 〰️ seam ─────────────────────────────────────────────────────────────────
@then("each seam says its register out loud")
def step_seam_labels(context):
    seams = context.page.evaluate("""() => [...document.querySelectorAll('.lc-seam')]
      .map(s => ((s.querySelector('.lc-seam-label') || {}).textContent || '').trim())""")
    assert len(seams) >= 3, "expected the three borders, got %r" % seams
    approved = {"The app starts here", "A course tool", "Back to the lesson"}
    assert set(seams) <= approved, "a seam drifted off the vocabulary: %r" % seams


@then("a seam is still a rule, for a screen reader")
def step_seam_semantics(context):
    got = context.page.evaluate("""() => [...document.querySelectorAll('.lc-seam')].map(s => {
      const r = s.querySelector('hr');
      return { rule: !!r, spoken: r ? r.getAttribute('aria-label') : null }; })""")
    assert all(g["rule"] for g in got), "the seam lost its <hr>: %r" % got
    assert all(g["spoken"] for g in got), "the border is silent to a reader: %r" % got


@then("each tone reaches its own cards")
def step_tone_classes(context):
    got = context.page.evaluate(
        """() => [...document.querySelectorAll('.lc-blocks')]
             .map(e => (e.className.match(/lc-tone-(\\w+)/) || [])[1] || '')
             .filter(Boolean)"""
    )
    for want in ("paper", "app", "tool"):
        assert want in got, "tone %r never reached a wrapper: %r" % (want, got)
    assert set(got) <= {"paper", "app", "tool"}, "a fourth tone appeared: %r" % got
    # a toned wrapper is still an ordinary block grid, cards and all
    n = context.page.evaluate(
        "() => document.querySelectorAll('.lc-tone-app .lc-block').length"
    )
    assert n >= 1, "the app tone swallowed its cards"


@then("an unknown tone leaves the card plain")
def step_tone_unknown(context):
    # the knob is not a spelling test: a typo must cost the reader nothing
    cls = context.page.evaluate(
        """() => {
             const p = document.createElement('pre');
             p.className = 'blocks';
             p.setAttribute('tone', 'chartreuse');
             p.textContent = '### x\\nbody';
             document.querySelector('main').appendChild(p);
             window.lcScanElement(document.querySelector('main'));
             const w = document.querySelector('main > .lc-blocks:last-of-type');
             return w ? w.className : 'gone';
           }"""
    )
    assert "lc-tone-" not in cls, "an unknown tone invented a look: %r" % cls


# ── the runner refuses input() rather than freezing the tab ─────────────────

def _type_into_runner(page, code):
    box = page.locator(".lc-pyrun").first
    ed = box.locator("textarea").first
    ed.click()
    page.keyboard.press("Control+a")
    page.keyboard.type(code)
    box.locator(".lc-pyrun-run").first.click()
    return box


@when("I run a program that adds numbers until a blank line")
def step_run_loop_program(context):
    context.runner = _type_into_runner(context.page, (
        "total = 0\n"
        "while True:\n"
        "    line = input(\"number (blank to stop): \")\n"
        "    if not line:\n"
        "        break\n"
        "    total += int(line)\n"
        "print(\"total:\", total)"))


@when("I run a program that prints two lines")
def step_run_two_prints(context):
    context.runner = _type_into_runner(context.page, 'print("a")\nprint("b")')


@when('I answer "{first}", then "{second}", then nothing')
def step_answer_three(context, first, second):
    for value in (first, second, ""):
        context.page.wait_for_selector(".lc-pyrun-ask-box", timeout=25_000)
        box = context.runner.locator(".lc-pyrun-ask-box").first
        box.fill(value)
        box.press("Enter")


@then('the console shows the whole conversation, ending in "{tail}"')
def step_console_transcript(context, tail):
    out = context.runner.locator(".lc-pyrun-out").first
    expect(out).to_contain_text(tail, timeout=25_000)
    text = out.text_content() or ""
    # every question asked appears with the answer beside it, as a terminal shows it
    assert text.count("number (blank to stop):") == 3, text
    assert "3" in text and "4" in text, text


@then("the console shows them on two lines")
def step_two_lines(context):
    out = context.runner.locator(".lc-pyrun-out").first
    expect(out).to_contain_text("a", timeout=25_000)
    text = (out.text_content() or "").strip()
    assert text.splitlines()[:2] == ["a", "b"], repr(text)


@then("a titled block wears the window bar, and its title")
def step_titled_block_is_a_window(context):
    win = context.page.locator(".lc-block-win").first
    expect(win).to_be_visible(timeout=15_000)
    expect(win.locator(".lc-win-dots")).to_be_visible()
    title = (win.locator(".lc-win-title").first.text_content() or "").strip()
    assert title == "Lucky's day", "the window bar lost its title: %r" % title


@then("an untitled block is still a plain card")
def step_untitled_block_is_a_card(context):
    # the page is full of plain .block cards — none of them may have grown a bar
    plain = context.page.locator(".lc-blocks:not(.lc-block-win .lc-blocks)")
    assert plain.count() > 0, "no plain blocks on the block page"
    bars = context.page.evaluate(
        """() => [...document.querySelectorAll('.lc-blocks')]
             .filter(b => !b.closest('.lc-block-win'))
             .filter(b => b.querySelector('.lc-win-bar')).length""")
    assert bars == 0, "%d untitled block(s) grew a window bar" % bars


# ── the inspector's verbs: engine steps, so every published page can use them
# (they lived in the lab-only classroom4 steps and pedia's run had them undefined, 2026-09-04)
@when('I press "{verb}" on the "{elid}" inspector')
def step_press(context, verb, elid):
    context.page.locator(
        '[data-lc-inspector="%s"] [data-card] button[data-m="%s"]' % (elid, verb)).first.click()

@then('the "{verb}" verb on the "{elid}" inspector is enabled')
def step_verb_enabled(context, verb, elid):
    btn = context.page.locator(
        '[data-lc-inspector="%s"] [data-card] button[data-m="%s"]' % (elid, verb)).first
    expect(btn).to_be_visible(timeout=45_000)
    expect(btn).to_be_enabled(timeout=15_000)

@then('the "{verb}" verb on the "{elid}" inspector explains "{tip}"')
def step_verb_tip(context, verb, elid, tip):
    btn = context.page.locator(
        '[data-lc-inspector="%s"] [data-card] button[data-m="%s"]' % (elid, verb)).first
    expect(btn).to_be_visible(timeout=45_000)
    expect(btn).to_have_attribute("title", tip, timeout=15_000)

@then('the "{verb}" verb on the "{elid}" inspector is disabled')
def step_verb_disabled(context, verb, elid):
    btn = context.page.locator(
        '[data-lc-inspector="%s"] [data-card] button[data-m="%s"]' % (elid, verb)).first
    expect(btn).to_be_visible(timeout=45_000)
    expect(btn).to_be_disabled()


@then('the "{elid}" inspector\'s console shows "{text}"')
def step_inspector_console(context, elid, text):
    con = context.page.locator('[data-lc-console="%s"]' % elid)
    expect(con).to_be_visible(timeout=15_000)
    expect(con).to_contain_text(text, timeout=15_000)


@then('the "{elid}" inspector\'s first card is headed "{text}"')
def step_inspector_head(context, elid, text):
    head = context.page.locator('[data-lc-inspector="%s"] .lc-ins-head' % elid).first
    expect(head).to_contain_text(text, timeout=45_000)


@then('the "{elid}" inspector\'s first card shows "{text}"')
def step_inspector_card_shows(context, elid, text):
    card = context.page.locator('[data-lc-inspector="%s"] .lc-ins-card' % elid).first
    expect(card).to_contain_text(text, timeout=45_000)


@then('the "{verb}" verb on the "{elid}" inspector reads "{text}"')
def step_verb_reads(context, verb, elid, text):
    btn = context.page.locator(
        '[data-lc-inspector="%s"] [data-card] button[data-m="%s"]' % (elid, verb)).first
    expect(btn).to_have_text(text, timeout=45_000)


def _first_card_distance(context, elid):
    return context.page.evaluate(
        "id => { const r = [...document.querySelectorAll('[data-lc-inspector=\"' + id + '\"] .lc-ins-card')][0]"
        "  .querySelector('[data-f=\"distance\"]'); return r ? String(r.value) : null; }", elid)


@then('the "{elid}" inspector\'s first card still reads distance "{value}" while the race plays')
def step_card_holds(context, elid, value):
    """The cards wait for the last frame (the race, 2026-10-19): mid-race
    the console shows the pets running, the card still shows the start."""
    con = context.page.locator('[data-lc-console="%s"]' % elid)
    playing = con.get_attribute("data-lc-playing")
    got = _first_card_distance(context, elid)
    assert playing == "1", "the race was not playing any more — no frame to compare against"
    assert got == value, "mid-race the card already reads distance %s" % got


@then('the "{elid}" inspector\'s first card reads distance "{value}" once the race is over')
def step_card_final(context, elid, value):
    context.page.wait_for_function(
        "id => !document.querySelector('[data-lc-console=\"' + id + '\"]').hasAttribute('data-lc-playing')",
        arg=elid, timeout=30_000)
    got = _first_card_distance(context, elid)
    assert got == value, "after the race the card reads distance %s" % got


@given("the engine plays no frames, like an engine from before 2026-10-19")
@when("the engine plays no frames, like an engine from before 2026-10-19")
def step_engine_without_frames(context):
    context.page.evaluate("() => { window.LC_FRAMES_ON = undefined; window.LC_FRAMES_OFF = undefined; window.lcFrames = undefined; }")


@then('the "{elid}" inspector shows no error')
def step_inspector_no_error(context, elid):
    context.page.wait_for_timeout(500)
    err = context.page.locator('[data-lc-inspector="%s"] .lc-ins-err' % elid)
    assert err.count() == 0, err.first.inner_text()


@then("no confetti has burst while the race plays")
def step_no_confetti_yet(context):
    """Michel, 2026-10-19: "Confetti should only appear at the end of the
    race" — the burst used to fire when the verb's Python finished, before
    the console had played a single frame."""
    n = context.page.evaluate("() => document.querySelectorAll('.lc-confetti, .lc-confetti-quiet').length")
    assert n == 0, "confetti burst while the race was still playing (%d pieces)" % n


@then('the "{elid}" inspector bursts with confetti')
def step_inspector_confetti(context, elid):
    # the burst lands on the card's parent (the card itself redraws after a verb)
    context.page.wait_for_function(
        "(id) => { const h = document.querySelector('[data-lc-inspector=\"' + id + '\"]');"
        " return !!(h && h.parentElement && h.parentElement.querySelector('.lc-confetti, .lc-confetti-quiet')); }",
        arg=elid, timeout=20_000)


# ── the account menu's QR door ──────────────────────────────────────────────
@when('I choose "{label}" in my account menu')
def step_choose_in_account_menu(context, label):
    btn = context.page.locator("#lc-user-btn")
    expect(btn).to_be_visible(timeout=10_000)
    btn.click()
    context.page.wait_for_function(
        "() => document.getElementById('lc-user-drop').classList.contains('open')", timeout=5_000)
    context.page.locator("#lc-user-drop .lc-ud-row", has_text=label).first.click()


@then("the share overlay shows this page's address")
def step_share_overlay_shows(context):
    overlay = context.page.locator(".lc-slides-share-overlay.lc-share-open")
    expect(overlay).to_be_visible(timeout=10_000)
    expect(overlay.locator(".lc-slides-share-url")).to_have_text(context.page.url)


@then("the share overlay is closed")
def step_share_overlay_closed(context):
    expect(context.page.locator(".lc-slides-share-overlay.lc-share-open")).to_have_count(0, timeout=5_000)


def _summary_cue(context, nth, state):
    return context.page.evaluate(
        """([n, st]) => { const d = document.querySelectorAll('.lc-accordion > details')[n];
             if (!d) return 'no details';
             if (st === 'open' && !d.open) return 'not open';
             return getComputedStyle(d.querySelector('summary'), '::before').content; }""", [nth, state])


@then('the closed accordion headers wear "{cue}"')
def step_closed_cue(context, cue):
    got = _summary_cue(context, 0, "closed")
    assert cue in got, "closed header cue: %r" % got


@then('the open accordion header wears "{cue}"')
def step_open_cue(context, cue):
    got = _summary_cue(context, 0, "open")
    assert cue in got, "open header cue: %r" % got


# ── UTC stamps on the reader's clock (Michel, 2026-09-09) ─────────────────
LOCAL_STAMP = r"^[A-Z][a-z]{2} \d{1,2}(, \d{4})?, \d{1,2}:\d{2}\s?[AP]M$"


def _expect_local(context, cell, utc=None):
    """the cell prints the browser's own rendering of its title's UTC —
    computed in the page, so the rig's timezone never matters"""
    title = cell.get_attribute("title") or ""
    assert title.endswith("Z") and "T" in title, "no UTC on hover: %r" % title
    if utc:
        assert title == utc, "hover should carry the raw UTC %s, got %s" % (utc, title)
    want = context.page.evaluate("u => window.lcWhen(u).text", title)
    text = cell.inner_text().replace(" 🔒", "").strip()
    assert text == want, "printed %r, the reader's clock says %r" % (text, want)
    assert re.match(LOCAL_STAMP, text.replace("\u202f", " ")), "not a local stamp: %r" % text


@then('the grid "{grid_id}" prints the stamp "{utc}" on the reader\'s clock, UTC on hover')
def step_grid_local_stamp(context, grid_id, utc):
    cell = context.page.locator(".lc-datagrid[data-lc-id='" + grid_id + "'] td[title='" + utc + "']")
    expect(cell).to_have_count(1, timeout=15_000)
    _expect_local(context, cell.first, utc)


@then('the "{elid}" card prints "{field}" on the reader\'s clock, UTC on hover')
def step_card_local_stamp(context, elid, field):
    row = context.page.locator("[data-lc-inspector='" + elid + "'] .lc-ins-row").filter(
        has=context.page.locator("label", has_text=field.replace("_", " ").capitalize())).first
    expect(row).to_be_visible(timeout=15_000)
    _expect_local(context, row.locator(".lc-ins-ro").first)


@then('the grid "{grid_id}" lists "{col}" as "{order}"')
def step_grid_order(context, grid_id, col, order):
    """the column's cells, top to bottom, joined by ' | '"""
    grid = context.page.locator(".lc-datagrid[data-lc-id='" + grid_id + "']")
    expect(grid.locator("tbody tr").first).to_be_visible(timeout=15_000)
    got = context.page.evaluate(
        """([id, col]) => {
             const g = document.querySelector(".lc-datagrid[data-lc-id='" + id + "']");
             const heads = Array.from(g.querySelectorAll("th")).map(th => th.getAttribute("data-col"));
             const i = heads.indexOf(col);
             return Array.from(g.querySelectorAll("tbody tr")).map(tr => tr.children[i].textContent.trim());
           }""", [grid_id, col])
    assert got == [x.strip() for x in order.split("|")], "grid order %r" % got


@then("no hidden code overlay on the page is a tab stop")
def step_hidden_overlay_not_tab_stop(context):
    bad = context.page.evaluate(
        """() => {
          const out = [];
          document.querySelectorAll('.lc-pyrun-hl').forEach((pre) => {
            const t = pre.getAttribute('tabindex');
            if (pre.getAttribute('aria-hidden') !== 'true' || t !== '-1')
              out.push((pre.closest('[id]') || {}).id + ' tabindex=' + t);
          });
          return out;
        }"""
    )
    assert bad == [], "hidden overlays a keyboard could land on: " + ", ".join(bad)


@then('the grid "{grid_id}" prints the offset stamp as UTC "{utc}" on the reader\'s clock')
def step_grid_offset_stamp(context, grid_id, utc):
    cell = context.page.locator(".lc-datagrid[data-lc-id='" + grid_id + "'] td[title='" + utc + "']")
    expect(cell).to_have_count(1, timeout=15_000)
    _expect_local(context, cell.first, utc)


# ── the dataset-bound line: master, bars, marks, series ──────────────────

@then('the chart "{cid}" draws {n:d} points, {b:d} bars and {m:d} marks, the first mark reading "{text}"')
def step_chart_line_knobs(context, cid, n, b, m, text):
    box = context.page.locator(".lc-chart[data-lc-id='" + cid + "'] svg")
    expect(box).to_be_visible(timeout=15_000)
    got = context.page.evaluate(
        """(cid) => { const s = document.querySelector(".lc-chart[data-lc-id='" + cid + "'] svg");
             return { pts: s.querySelectorAll('circle[r="9"]').length, bars: s.querySelectorAll('rect[data-bar]').length,
                      marks: Array.from(s.querySelectorAll('path[data-mark]')).map(p => p.getAttribute('data-mark')) }; }""", cid)
    assert (got["pts"], got["bars"], len(got["marks"])) == (n, b, m), got
    assert text in got["marks"][0], got


@then('the chart "{cid}" draws {n:d} series with "{who}" in blue')
def step_chart_series(context, cid, n, who):
    box = context.page.locator(".lc-chart[data-lc-id='" + cid + "'] svg")
    expect(box).to_be_visible(timeout=15_000)
    got = context.page.evaluate(
        """(cid) => Array.from(document.querySelectorAll(".lc-chart[data-lc-id='" + cid + "'] svg polyline"))
                     .map(p => [p.getAttribute('data-series'), p.getAttribute('stroke')])""", cid)
    assert len(got) == n, got
    blue = [g[0] for g in got if g[1] == "#0066cc"]
    assert blue == [who], got


# ── a query waits for a source that has not been published ───────────────

@then('the query "{qid}" says it is waiting for "{src}"')
def step_query_waiting(context, qid, src):
    chip = context.page.locator(".lc-query[data-lc-id='" + qid + "']")
    expect(chip).to_have_attribute("data-waiting", src, timeout=15_000)
    expect(chip).to_contain_text("waiting for " + src)
    assert context.page.evaluate("id => id in (window.lcDatasets || {})", qid) is False, \
        "the waiting query published something downstream"


@then('the grid "{gid}" shows its author\'s empty message')
def step_grid_empty_message(context, gid):
    box = context.page.locator("[data-lc-id='" + gid + "']")
    expect(box).to_contain_text("Nothing arrives here", timeout=15_000)
    expect(box).not_to_contain_text("Loading")


# ── a green says what it stands on ────────────────────────────────────────

def _unfold_and_click(context, fid, css):
    return context.page.evaluate("""([fid, css]) => {
        const c = document.querySelector('[data-lc-id="' + fid + '"]');
        if (!c) return 'no block ' + fid;
        let d = c.closest('details');
        while (d) { d.open = true; d = d.parentElement && d.parentElement.closest('details'); }
        const b = c.querySelector(css);
        if (!b) return 'no ' + css;
        if (b.disabled) return 'disabled: ' + (b.title || '');
        b.click(); return 'clicked'; }""", [fid, css])


@when('I run the feature "{fid}"')
def step_run_feature_by_id(context, fid):
    # the card is drawn after "load": clicking at once found nothing on a busy machine (2026-12-27)
    context.page.locator('[data-lc-id="%s"]' % fid).first.wait_for(state="attached", timeout=20_000)
    got = _unfold_and_click(context, fid, ".lc-feature-run")
    assert got == "clicked", got


@then('the feature "{fid}" is green')
def step_feature_green(context, fid):
    card = context.page.locator('[data-lc-id="%s"]' % fid)
    expect(card).to_have_attribute("data-status", "passing", timeout=60_000)


@then('the feature "{fid}" is red and names "{what}"')
def step_feature_red_names(context, fid, what):
    card = context.page.locator('[data-lc-id="%s"]' % fid)
    expect(card).to_have_attribute("data-status", "failing", timeout=60_000)
    expect(card).to_contain_text(what)


@then('the feature "{fid}" is green but names "{what}" as not saved')
def step_feature_green_unsaved(context, fid, what):
    card = context.page.locator('[data-lc-id="%s"]' % fid)
    expect(card).to_have_attribute("data-status", "passing", timeout=30_000)
    expect(card.locator(".lc-feature-saved")).to_contain_text(what + " is not saved")
    assert card.get_attribute("data-unsaved"), "the card does not carry what is unsaved"


@then('the feature "{fid}" is green, based on saved data')
def step_feature_green_saved(context, fid):
    card = context.page.locator('[data-lc-id="%s"]' % fid)
    expect(card.locator(".lc-feature-saved")).to_contain_text("based on saved data", timeout=30_000)
    expect(card).to_have_attribute("data-status", "passing")
    assert card.get_attribute("data-unsaved") is None


def _booked(context, fid):
    return context.page.evaluate("""(fid) => {
        let all = {}; try { all = JSON.parse(localStorage.getItem('lc_features') || '{}'); } catch (e) {}
        return Object.keys(all).filter(k => k.endsWith('#' + fid) && all[k].status === 'passing').length; }""", fid)


@then('no green is booked for "{fid}"')
def step_not_booked_for(context, fid):
    assert _booked(context, fid) == 0, "the record booked a green over unsaved data"


@then('the green for "{fid}" is booked')
def step_booked_for(context, fid):
    assert _booked(context, fid) == 1, "the save did not book the green"


# ── multi quiz: the tick is the pick, the colour is the verdict ─────────

def _multi_opt(context, text):
    quiz = context.page.locator('.lc-quiz[multi="true"]').first
    return quiz.locator("li", has_text=text).first


@when('I toggle the multi quiz option "{text}"')
def step_toggle_multi(context, text):
    li = _multi_opt(context, text)
    li.wait_for(state="visible", timeout=15_000)
    li.click()
    context.page.wait_for_timeout(200)


@when("I press Check on the multi quiz")
def step_press_check(context):
    context.page.locator(".lc-quiz-check").first.click()
    context.page.wait_for_timeout(300)


@then('the multi quiz option "{text}" is ticked and marked {verdict:w}')
def step_multi_ticked_verdict(context, text, verdict):
    li = _multi_opt(context, text)
    expect(li).to_have_attribute("aria-checked", "true")
    expect(li).to_have_class(re.compile(r"lc-quiz-selected"))
    expect(li).to_have_class(re.compile(r"lc-quiz-" + verdict))


@then('the multi quiz option "{text}" is unticked, with no verdict colour')
def step_multi_unticked(context, text):
    li = _multi_opt(context, text)
    expect(li).to_have_attribute("aria-checked", "false")
    expect(li).not_to_have_class(re.compile(r"lc-quiz-selected"))
    expect(li).not_to_have_class(re.compile(r"lc-quiz-(correct|wrong)"))


@then('the multi quiz option "{text}" is ticked, with no verdict colour')
def step_multi_ticked_plain(context, text):
    li = _multi_opt(context, text)
    expect(li).to_have_attribute("aria-checked", "true")
    expect(li).to_have_class(re.compile(r"lc-quiz-selected"))
    expect(li).not_to_have_class(re.compile(r"lc-quiz-(correct|wrong)"))


@then('the multi quiz says "{text}"')
def step_multi_says(context, text):
    expect(context.page.locator(".lc-quiz-status").first).to_contain_text(text, timeout=5_000)


@then('the chart "{cid}" offers its gear under the x-ray')
def step_chart_gear(context, cid):
    box = context.page.locator('[data-lc-id="%s"]' % cid)
    expect(box).to_be_visible(timeout=10_000)
    box.scroll_into_view_if_needed()
    bb = box.bounding_box()
    # two moves: the first may land while the page still scrolls, and a
    # scroll hides the ghost — the second is the reader's real sweep
    context.page.mouse.move(bb["x"] + bb["width"] / 2, bb["y"] + bb["height"] / 2)
    context.page.wait_for_timeout(200)
    context.page.mouse.move(bb["x"] + bb["width"] / 2 + 4, bb["y"] + bb["height"] / 2)
    expect(context.page.locator("#lcx-gear")).to_be_visible(timeout=5_000)


_DECO = "[data-lc-id='cv_deco'] > .lc-mdpad-out"


@then('the decorated mdpad shows a live "{kind}"')
@then('the decorated mdpad still shows a live "{kind}"')
def step_deco_live(context, kind):
    context.page.locator(_DECO + " ." + kind).first.wait_for(state="attached", timeout=20_000)


@when("I delete the cards decoration in the decorated mdpad")
def step_deco_drop_cards(context):
    ta = context.page.locator("[data-lc-id='cv_deco'] .lc-mdpad-in")
    text = ta.input_value()
    assert '{: .cards cols="3" }' in text, "the résumé seed lost its cards line"
    ta.fill(text.replace('{: .cards cols="3" }', ""))


@then('the decorated mdpad no longer shows a live "{kind}"')
def step_deco_gone(context, kind):
    context.page.wait_for_function(
        "sel => !document.querySelector(sel)", arg=_DECO + " ." + kind, timeout=10_000)


# Every library component, typed into a decorated pad, comes alive: the
# example is the one on its own component page. Avatar (page chrome) and
# dataset (data, no face) have nothing to show in a preview, by design.
_LIBRARY = {
    'button': ('button', '[🗓️ Event: ON](#)\n{: .button }'),
    'accordion': ('lc-accordion', "```\n### 🐍 What is Python?\nPython is a high-level, general-purpose programming language known for its readable syntax. Used for web, data science, AI, scripting, and more.\n\n### 🤔 Do I need to install anything?\nNo — this site runs Python directly in your browser using WebAssembly. Nothing to install, nothing to configure.\n\n### 🏁 How do I get started?\nGo to the [🐍 Run](/components/run) page, edit the code, and hit ▶ Run. That's the whole setup.\n```\n{: .accordion }"),
    'agent': ('lc-agent', '```yaml\nsystem: You are a Python tutor. Keep answers short.\n```\n{: .agent }'),
    'block': ('lc-block', '```\n### Optional title\nText, images, lists — any markdown.\n```\n{: .block }'),
    'blocks': ('lc-blocks', '```\n### Left\nContent on the left.\n\n### Right\nContent on the right.\n```\n{: .blocks cols="2" }'),
    'build_loop': ('lc-build-loop', '```\nNeed: every build starts with someone\'s problem\nDesign: turn the need into something you can hold\nBlocks: snap the working parts together\nAI: bring in the partner that thinks with you\nShip: put it in someone\'s hands\nLearn: what you shipped starts the next loop\n```\n{: .build_loop height="470" }'),
    'cards': ('lc-cards', '```\n### 🎬 Demo\nTry the live LightCode demo right in your browser.\n[Open demo →](/demo)\n\n### 📚 Chapters\nRead the course materials covering low-code fundamentals.\n[Start reading →](/chapters)\n\n### 🤖 Ari\nChat with your AI pair lightcoder.\n[Chat with Ari →](/ari)\n```\n{: .cards cols="3" }'),
    'carousel': ('lc-carousel', '- 💬 one\n- 💬 two\n- 💬 three\n{: .carousel }'),
    'chart': ('lc-chart', '```\nDog,Speed\nHusky,5\nShiny,3\nBlaze,4\nMisty,2\nRocket,6\nWhisper,3\n```\n{: .chart type="bar" x="Dog" y="Speed" height="280" }'),
    'code': ('lc-code', '```python\ndef greet(name):\n    print(f"Hello, {name}!")\n\ngreet("Lightcoder")\n```\n{: .code title="hello.py" }'),
    'datagrid': ('lc-datagrid', '```yaml\n- name: Lucky\n  age: 3\n  breed: Beagle\n  adopted: true\n- name: Wanda\n  age: 5\n  breed: Poodle\n  adopted: true\n- name: Max\n  age: 2\n  breed: Husky\n  adopted: false\n- name: Bella\n  age: 4\n  breed: Labrador\n  adopted: true\n```\n{: .datagrid title="Shelter dogs" }'),
    'dropdown': ('lc-dropdown', '- [🐍 Run](/components/run)\n- [📊 Datagrid](/components/datagrid)\n{: .dropdown label="Components ▾" }'),
    'embed_page': ('lc-embed-page', '[🐍 Run component](/components/run)\n{: .embed-page height="300" }'),
    'event_flow': ('lc-event-flow', '```yaml\n- user: The family\n- ui: dog_grid — the list of dogs\n- command: Name a dog\n- event: A dog is named\n- ui: meet — the second card\n- rule: Opens only once a dog is named\n- command: Pick an afternoon\n- event: A visit is on the calendar\n- user: The coordinator\n- ui: week — this week\'s reservations\n- command: Count who is still waiting\n```\n{: .event_flow #demo_flow legend="true" }'),
    'feature': ('lc-feature', '```gherkin\nFeature: User login\n    As a curious lowcoder to be\n    I want to see the dashboard \n    So that I can decide quickly\n  Scenario: Successful login\n    Given I am on the login page\n    When I enter valid credentials\n    Then I should see the dashboard\n```\n{: .feature visible="true" tags="spec" }'),
    'form': ('lc-form', '```yaml\nname: Lucky\nage: 3\nbreed: Beagle\nweight_kg: 11.2\nadopted: true\nfavorite_toys:\n  - squeaky bone\n  - tennis ball\nvet:\n  name: Dr. Patel\n  phone: "555-0142"\nnotes: null\n```\n{: .form }'),
    'grid': ('lc-grid', '```\n### ⚡ Fast\nWebAssembly runs Python at near-native speed in your browser. No server round-trip.\n\n### 🔒 Private\nYour code never leaves your browser. No data sent to any server.\n\n### 🆓 Free\nNo login, no API key, no quota. Open source, forever.\n```\n{: .grid }'),
    'impact_map': ('lc-imap', '```yaml\ngoal: More dogs go home, and no adoption fails after payment\nwho: The shelter coordinator\nimpacts:\n  - how: She stops payments that come before a visit\n    feature: visit_first\n  - how: She sees each week where families stop\n    what: The count table\n    feature: weekly_proof\n```\n{: .impact_map #shelter_map pitch="map_pitch" }'),
    'map': ('lc-map', '```\nname,lat,lng\nParc des Buttes-Chaumont,48.8787,2.3828\nJardin du Luxembourg,48.8462,2.3372\nBois de Vincennes,48.8333,2.4333\nParc de la Villette,48.8938,2.3928\nParc Monceau,48.8793,2.3093\nParc de Bercy,48.8369,2.3832\n```\n{: .map lat="48.86" lng="2.35" zoom="12" height="380" }'),
    'menu': ('lc-menu', '[🏠 Home](/) [🎓 Tutorial](/tutorial101)\n{: .menu }'),
    'persona': ('lc-persona', '```yaml\nname: Maria\nrole: Shelter coordinator\nphoto: ""\ngoal: Every dog goes to a family that met it first\nfrustrations:\n  - Families pay before they visit\n  - Nobody knows where applicants stop\nquote: We are driving to their house this afternoon to explain.\nsays:\n  - Did they meet the dog?\nthinks:\n  - The app got lucky once\ndoes:\n  - Checks the week\'s numbers every Tuesday\nfeels:\n  - Responsible for every adoption\n```\n{: .persona #maria }'),
    'pitch': ('lc-pitch', '```yaml\nwho: shelter coordinators\nneed: must stop payments that come before a visit\nproduct: Shelter Desk\ncategory: adoption tracker\nbenefit: no family pays before meeting the dog\nalternative: the paper binder\ndifference: enforces the order of the three steps\n```\n{: .pitch #demo_pitch persona="ana" }'),
    'prerequisite': ('lc-prereq', '- [🎓 Tutorial 101 — Explore](/tutorial101)\n{: .prerequisite }'),
    'pytutor': ('lc-pytutor', '```python\nx = [1, 2, 3]\nfor i in x:\n    print(i * 2)\n```\n{: .pytutor height="420" }'),
    'qr': ('lc-qr', '```\nhttps://lightcodepedia.org\nScan to visit Lightcodepedia\n```\n{: .qr }'),
    'query': ('lc-query', '```sql\nSELECT breed, COUNT(*) AS n, AVG(cuteness) AS cuteness\nFROM dogs GROUP BY breed ORDER BY cuteness DESC\n```\n{: .query source="dogs" #by_breed }'),
    'quiz': ('lc-quiz', '**Q:** Which?\n\n- [ ] a\n- [x] b\n{: .quiz }'),
    'radio': ('lc-radio-group', '```\n### 🐍 Python\nPython is readable, beginner-friendly, and runs in your browser on this site. Great first language.\n- Easy to read\n- Huge ecosystem\n- Works everywhere\n\n### 🦀 Rust\nRust is fast, safe, and beloved by systems programmers. Steeper curve, big payoff.\n- Memory-safe without GC\n- Blazingly fast\n- Loved on Stack Overflow every year since 2016\n\n### 🐹 Go\nGo is simple, fast, and built for networked services. Minimal syntax, fast compilation.\n- Built-in concurrency\n- Fast compile times\n- Single binary output\n```\n{: .radio }'),
    'record': ('lc-rec', '```yaml\ntitle: A. de Longpré\ntags: [politician]\nera: [belle-epoque]\nbody: président\n```\n{: .record schema="my_schema" index="my_index" }'),
    'run': ('lc-pyrun', '```python\ndef greet(name):\n    print(f"Hello, {name}! 🎉")\n\ngreet("Lightcoder")\ngreet("World")\n```\n{: .run #first_run }'),
    'scrollable': ('lc-scrollable', '```\nLine 1: Starting up...\nLine 2: Loading modules...\nLine 3: Connecting to database...\nLine 4: Running migrations...\nLine 5: Seeding data...\nLine 6: Starting server...\nLine 7: Listening on port 8080...\nLine 8: First request received.\nLine 9: GET / 200 OK\nLine 10: GET /api/users 200 OK\nLine 11: POST /api/login 200 OK\nLine 12: Server running healthy.\n```\n{: .scrollable height="120" }'),
}


@when("I type every library component into the decorated mdpad")
def step_deco_library(context):
    ta = context.page.locator("[data-lc-id='cv_deco'] .lc-mdpad-in")
    context.deco_dead = []
    for name, (live, src) in sorted(_LIBRARY.items()):
        if not ta.is_visible():
            # a decoration reached outside its preview and hid the host
            # page — the prerequisite gate did, until 2026-10-02
            raise AssertionError("after %r the pad itself is hidden: a decoration "
                                 "escaped its preview" % context.deco_last)
        context.deco_last = name
        ta.fill(src)
        try:
            context.page.wait_for_function(
                "([sel, raw]) => { const o = document.querySelector(sel);"
                " return o && o.querySelector('.' + raw) && !o.textContent.includes('{:'); }",
                arg=[_DECO, live], timeout=8_000)
        except Exception:
            context.deco_dead.append(name)


@then("every one of them comes alive in the preview")
def step_deco_library_alive(context):
    assert not context.deco_dead, (
        "%d of %d library components stayed text in the decorated preview: %s"
        % (len(context.deco_dead), len(_LIBRARY), ", ".join(context.deco_dead)))


@then('the page says "{a}" and "{b}"')
def step_page_says_two(context, a, b):
    body = context.page.locator("body")
    expect(body).to_contain_text(a, timeout=15_000)
    expect(body).to_contain_text(b)


@then("the page names no key and no provider")
def step_no_key_no_provider(context):
    text = context.page.locator("body").inner_text().lower()
    for word in ("supabase", "sb_publishable", "eyj", "apikey=", "databricks", "snowflake"):
        assert word not in text, "the page names " + word


def _cue_style(context, which):
    return context.page.evaluate("""(which) => {
        const d = Array.from(document.querySelectorAll('.lc-accordion > details'))[0];
        const s = d.querySelector(':scope > summary'), cs = getComputedStyle(s, '::before'), base = getComputedStyle(s);
        return { color: cs.color, size: parseFloat(cs.fontSize), text: parseFloat(base.fontSize), transform: cs.transform, open: d.open }; }""", which)


@then("the fold cue is blue, at text size, and not turned")
def step_cue_visible(context):
    st = _cue_style(context, "closed")
    assert st["color"] == "rgb(0, 102, 204)", st
    assert st["size"] >= 0.8 * st["text"], st
    assert st["transform"] in ("none", "matrix(1, 0, 0, 1, 0, 0)"), st


@then("the fold cue is turned down")
def step_cue_turned(context):
    st = _cue_style(context, "open")
    assert st["open"] and st["transform"] not in ("none", "matrix(1, 0, 0, 1, 0, 0)"), st


# ── a journey on a line chart: dips, chips, hints (2026-11-09) ─────────────
@then('the chart "{cid}" draws a dip of {n:d} before "{x}"')
def step_chart_dip(context, cid, n, x):
    chart = context.page.locator('[data-lc-id="%s"]' % cid)
    expect(chart.locator("svg circle[data-dip]").first).to_be_visible(timeout=20_000)
    dips = chart.evaluate("el => Array.from(el.querySelectorAll('svg circle[data-dip]')).map(c => [c.getAttribute('data-x'), c.getAttribute('data-dip')])")
    assert [x, str(n)] in dips, "no dip of %d before %r: %r" % (n, x, dips)


@then('the chart "{cid}" shows the chips "{chips}" under "{x}"')
def step_chart_chips(context, cid, chips, x):
    chart = context.page.locator('[data-lc-id="%s"]' % cid)
    expect(chart.locator("svg text[data-band='bottom']").first).to_be_visible(timeout=20_000)
    got = chart.evaluate("el => Array.from(el.querySelectorAll(\"svg text[data-band='bottom']\")).filter(t => t.getAttribute('data-x') === %r).map(t => t.querySelector('title').textContent.split('\\n')[0])" % x)
    want = [c.strip() for c in chips.split(",")]
    assert got == want, "chips under %r: %r, wanted %r" % (x, got, want)


@then('the chart "{cid}" explains its "{axis}" axis with "{words}"')
def step_chart_axis_hint(context, cid, axis, words):
    chart = context.page.locator('[data-lc-id="%s"]' % cid)
    titles = chart.evaluate("el => Array.from(el.querySelectorAll(\"svg [data-axis='%s'] title\")).map(t => t.textContent)" % axis)
    assert any(words in t for t in titles), "the %s axis explains nothing of %r: %r" % (axis, words, titles)


@then('the chart "{cid}" draws the beads "{beads}" before "{x}"')
def step_chart_beads(context, cid, beads, x):
    chart = context.page.locator('[data-lc-id="%s"]' % cid)
    expect(chart.locator("svg circle[data-bead]").first).to_be_visible(timeout=20_000)
    got = chart.evaluate("el => Array.from(el.querySelectorAll('svg circle[data-bead]')).filter(c => c.getAttribute('data-x') === %r).map(c => c.getAttribute('data-bead'))" % x)
    assert got == beads.split(" "), "beads before %r: %r" % (x, got)


@then('the chart "{cid}" is titled "{text}"')
def step_chart_titled(context, cid, text):
    chart = context.page.locator('[data-lc-id="%s"]' % cid)
    expect(chart.locator(".lc-chart-title").first).to_have_text(text, timeout=20_000)


# ── self.source and a card fed by a dataset (self_source.feature) ──────────

@then('the block "{block_id}" reads "{text}"')
def step_block_reads(context, block_id, text):
    expect(context.page.locator("#" + block_id)).to_have_text(text, timeout=20_000)


@then('the card "{form_id}" fed by its dataset shows "{value}"')
def step_card_shows(context, form_id, value):
    expect(context.page.locator(".lc-form[data-lc-id='%s'] .lc-form-body" % form_id)).to_contain_text(value, timeout=20_000)


# ── gate 2 (gate2.feature) ──────────────────────────────────────────────────

@then('the page reports the column "{name}" of "{knob}" on the part "{part}"')
def step_gate2_report(context, name, knob, part):
    context.page.wait_for_function("""([n, k, p]) => window.lcColumnsReport && window.lcColumnsReport()
        .some(r => r.name === n && r.knob === k && r.part === p)""", arg=[name, knob, part], timeout=20_000)


@then('a calm line above the part "{part}" says "{text}"')
def step_gate2_line(context, part, text):
    context.page.wait_for_function("""([p, t]) => { const w = document.querySelector("[data-lc-id='" + p + "']");
        const n = w && w.previousElementSibling; return !!n && n.classList.contains('lc-gate2') && n.textContent.includes(t); }""",
        arg=[part, text], timeout=20_000)


@then('the part "{part}" computed its "{knob}" as "{value}"')
def step_gate2_resolved(context, part, knob, value):
    context.page.wait_for_function("""([p, k, v]) => { const w = document.querySelector("[data-lc-id='" + p + "']");
        return !!w && !!w._lcResolved && w._lcResolved[k] === v; }""", arg=[part, knob, value], timeout=20_000)


@then('the page reports no column of the part "{part}"')
def step_gate2_clean(context, part):
    bad = context.page.evaluate("(p) => window.lcColumnsReport().filter(r => r.part === p)", part)
    assert not bad, bad


def _dg(gid):
    return "[data-lc-id='%s']" % gid


@then('the grid "{gid}" shows {n:d} rows and a faint 🔎')
def step_dg_quiet(context, gid, n):
    pg = context.page
    pg.wait_for_selector(_dg(gid) + " tbody tr", timeout=20_000)
    pg.mouse.move(1, 1)          # off the grid: at rest, not hovered
    pg.wait_for_timeout(300)
    got = pg.evaluate("""(s) => { const g = document.querySelector(s), b = g && g.querySelector('.lc-dg-findbtn');
      return { rows: g ? g.querySelectorAll('tbody tr').length : 0, btn: !!b, boxes: g ? g.querySelectorAll('.lc-dg-finput').length : -1,
               op: b ? getComputedStyle(b).opacity : null, hov: g ? g.matches(':hover') : null }; }""", _dg(gid))
    assert got["rows"] == n and got["btn"] and got["boxes"] == 0, got
    assert float(got["op"]) < 1, "the 🔎 is loud at rest: %r" % got


@when('on the grid "{gid}" I filter "{col}" with "{q}"')
def step_dg_filter(context, gid, col, q):
    pg = context.page
    if not pg.locator(_dg(gid) + " .lc-dg-finput").count():
        pg.locator(_dg(gid) + " .lc-dg-findbtn").click()
        pg.wait_for_timeout(300)
    box = pg.locator(_dg(gid) + " .lc-dg-finput[data-fcol='%s']" % col)
    box.fill("")
    box.type(q)
    pg.wait_for_timeout(700)


@then('the grid "{gid}" shows {n:d} rows')
def step_dg_rows(context, gid, n):
    # rows that come over the wire (a warehouse's poll, a fetch) land a beat
    # after the page is interactive: wait for the count, up to 10 s
    for _ in range(40):
        got = context.page.evaluate("(s) => document.querySelectorAll(s + ' tbody tr').length", _dg(gid))
        if got == n:
            break
        context.page.wait_for_timeout(250)
    assert got == n, "%d rows, not %d" % (got, n)


@when('I tap 🔎 on the grid "{gid}"')
def step_dg_unfilter(context, gid):
    context.page.locator(_dg(gid) + " .lc-dg-findbtn").click()
    context.page.wait_for_timeout(500)


@then('on the grid "{gid}" the filter of "{col}" offers "{vals}"')
def step_dg_offers(context, gid, col, vals):
    got = context.page.evaluate("""([s, c]) => { const i = document.querySelector(s + " .lc-dg-finput[data-fcol='" + c + "']");
      const dl = i && i.list; return dl ? [...dl.options].map(o => o.value) : null; }""", [_dg(gid), col])
    want = [v.strip() for v in vals.split(",")]
    assert got == want, "offers %r, not %r" % (got, want)


@then('on the grid "{gid}" the filter of "{col}" offers nothing')
def step_dg_offers_none(context, gid, col):
    got = context.page.evaluate("""([s, c]) => { const i = document.querySelector(s + " .lc-dg-finput[data-fcol='" + c + "']"); return i ? !!i.list : null; }""", [_dg(gid), col])
    assert got is False, "the filter of %s offers a list (or is missing): %r" % (col, got)


def _ticket_select(context, gid, col):
    context.page.wait_for_selector("[data-lc-id='%s'] select.lc-dg-pick[data-col='%s']" % (gid, col), timeout=20_000)
    return context.page.locator("[data-lc-id='%s'] tbody tr" % gid).first.locator("select.lc-dg-pick[data-col='%s']" % col)


@then('the grid "{gid}" shows "{shown}" for the first ticket\'s channel, keeping "{value}"')
def step_enum_shown(context, gid, shown, value):
    sel = _ticket_select(context, gid, "channel")
    got = sel.evaluate("s => [s.value, s.options[s.selectedIndex].textContent, s.getAttribute('style') || '']")
    assert got[0] == value and got[1] == shown, got
    assert "color-mix" in got[2], "no tint: %r" % got


@then('the first ticket\'s priority is the number {n:d}, shown "{shown}"')
def step_enum_int(context, n, shown):
    sel = _ticket_select(context, "tickets_grid", "priority")
    got = sel.evaluate("s => s.options[s.selectedIndex].textContent")
    assert got == shown, got
    v = context.page.evaluate("() => (window.lcDatasets.Ticket || [])[0].priority")
    assert v == n and isinstance(v, int), repr(v)


@when('I pick "{label}" for the first ticket\'s channel in "{gid}"')
def step_enum_pick(context, label, gid):
    _ticket_select(context, gid, "channel").select_option(label=label)
    context.page.wait_for_timeout(1200)


@then('the tickets list keeps "{value}" for the first ticket')
def step_enum_kept(context, value):
    got = context.page.evaluate("() => (window.lcDatasets.tickets || [])[0].channel")
    assert got == value, got


# ── ☷ the card on demand (2026-12-06) ──
@then('the grid "{gid}" wears ☷ and the grid "{other}" does not')
def step_card_btn(context, gid, other):
    context.page.wait_for_selector("[data-lc-id='%s'] .lc-dg-cardbtn" % gid, timeout=20_000)
    n = context.page.locator("[data-lc-id='%s'] .lc-dg-cardbtn" % other).count()
    assert n == 0, "the grid %s already has a written card, yet wears ☷" % other


@when('I tap ☷ on the grid "{gid}"')
def step_card_tap(context, gid):
    context.page.locator("[data-lc-id='%s'] .lc-dg-cardbtn" % gid).click()
    context.page.wait_for_timeout(600)


@when('I pick the row "{text}" in the grid "{gid}"')
def step_card_pick(context, text, gid):
    context.page.locator("[data-lc-id='%s'] tbody tr" % gid).filter(has_text=text).first.locator("td").nth(1).click()
    context.page.wait_for_timeout(800)


@then('the card under "{gid}" shows "{text}"')
def step_card_shows(context, gid, text):
    sel = ".lc-dg-ondemand[data-for='%s'] .lc-form" % gid
    context.page.wait_for_selector(sel, timeout=10_000)
    context.page.wait_for_function("""([s, t]) => { const c = document.querySelector(s); if (!c) return false;
      const vals = [...c.querySelectorAll('input, textarea, select')].map(i => i.value);
      return (c.textContent || '').includes(t) || vals.includes(t); }""", arg=[sel, text], timeout=10_000)


@then('no card stands under "{gid}"')
def step_card_gone(context, gid):
    n = context.page.locator(".lc-dg-ondemand[data-for='%s']" % gid).count()
    assert n == 0, "the card is still there"
    on = context.page.locator("[data-lc-id='%s'] .lc-dg-cardbtn" % gid).get_attribute("aria-pressed")
    assert on == "false", on


# ── ☷ held: below, beside, behind (2026-12-07) ──
@when('I hold ☷ on the grid "{gid}"')
def step_card_hold(context, gid):
    b = context.page.locator("[data-lc-id='%s'] .lc-dg-cardbtn" % gid)
    b.scroll_into_view_if_needed()
    box = b.bounding_box()
    context.page.mouse.move(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
    context.page.mouse.down()
    context.page.wait_for_timeout(700)
    context.page.mouse.up()
    context.page.wait_for_timeout(300)


@then('☷ on the grid "{gid}" says "{title}"')
def step_card_title(context, gid, title):
    got = context.page.locator("[data-lc-id='%s'] .lc-dg-cardbtn" % gid).get_attribute("title")
    assert got == title, got


@then('the pick list offers "{words}"')
def step_card_menu(context, words):
    menu = context.page.locator(".lc-dg-refmenu")
    menu.wait_for(timeout=5_000)
    got = menu.inner_text()
    for w in words.split(" · "):
        assert w in got, "%s not offered: %r" % (w, got)


@when('I choose "{word}" in the pick list')
def step_card_choose(context, word):
    context.page.locator(".lc-dg-refmenu button", has_text=word).first.click()
    context.page.wait_for_timeout(800)


@then('the card stands beside "{gid}", top to top, and shows "{text}"')
def step_card_beside(context, gid, text):
    step_card_shows(context, gid, text)
    box = context.page.evaluate("""(g) => { const grid = document.querySelector("[data-lc-id='" + g + "']");
      const card = document.querySelector(".lc-dg-ondemand[data-for='" + g + "']");
      const form = card.querySelector(".lc-form") || card;
      const a = grid.getBoundingClientRect(), b = form.getBoundingClientRect();
      return { gl: a.left, gr: a.right, cl: b.left, gt: a.top, ct: b.top }; }""", gid)
    assert box["cl"] >= box["gr"] - 2, box
    assert abs(box["ct"] - box["gt"]) <= 2, "the card's top is not the grid's: %r" % box


@then('the card stands behind "{gid}", as a tab')
def step_card_behind(context, gid):
    st = context.page.evaluate("""(g) => { const card = document.querySelector(".lc-dg-ondemand[data-for='" + g + "']");
      if (!card) return null; const pair = card.closest(".lc-behind");
      return { tabs: pair ? [...pair.querySelectorAll(".lc-behind-tab")].map(t => t.textContent.trim()) : [],
               hidden: getComputedStyle(card.closest(".lc-behind-pane")).visibility,
               grid: !!pair && !!pair.querySelector("[data-lc-id='" + g + "']") }; }""", gid)
    assert st and st["grid"] and len(st["tabs"]) == 2 and st["hidden"] == "hidden", st


@when('I drag the grip at the card\'s left border of "{gid}" {px:d} px to the right')
def step_card_grip(context, gid, px):
    g = context.page.locator(".lc-dg-pair:has([data-lc-id='%s']) > .lc-beside-grip" % gid)
    assert g.count() == 1, "no grip at the card's left border"
    box = g.bounding_box()
    x, y = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
    context.page.mouse.move(x, y)
    context.page.mouse.down()
    for k in range(1, 7):
        context.page.mouse.move(x + px * k / 6, y)
        context.page.wait_for_timeout(40)
    context.page.mouse.up()
    context.page.wait_for_timeout(300)


@then('the grid "{gid}" is wider than its card')
def step_card_wider(context, gid):
    w = context.page.evaluate("""(g) => [document.querySelector("[data-lc-id='" + g + "']").getBoundingClientRect().width,
      document.querySelector(".lc-dg-ondemand[data-for='" + g + "']").getBoundingClientRect().width]""", gid)
    assert w[0] > w[1] + 100, w


@when('I open the tab "{name}" behind "{gid}"')
def step_card_tab(context, name, gid):
    context.page.locator(".lc-behind:has([data-lc-id='%s']) .lc-behind-tab" % gid, has_text=name).click()
    context.page.wait_for_timeout(500)


# ── 📏 Rule (2026-12-06) ──
def _obj_of(context, cls, key, val):
    return context.page.evaluate("""([c, k, v]) => { const r = (window.lcDatasets[c] || []).filter(x => x[k] === v)[0]; return r ? r.obj : null; }""", [cls, key, val])


@then('the class "{cls}" publishes the rule "{name}" over "{heads}"')
def step_rule_spec(context, cls, name, heads):
    context.page.wait_for_function("(c) => window.lcModels && window.lcModels[c] && window.lcModels[c].rules", arg=cls, timeout=30_000)
    rules = context.page.evaluate("(c) => window.lcModels[c].rules", cls)
    got = [r for r in rules if r["n"] == name]
    assert got, "no rule %s: %r" % (name, rules)
    assert sorted(got[0]["heads"]) == sorted(h.strip() for h in heads.split(",")), got[0]


@when('I open the "{col}" pick of the meeting "{subject}" in "{gid}"')
def step_rule_open(context, col, subject, gid):
    context.page.wait_for_selector("[data-lc-id='%s'] tbody tr" % gid, timeout=20_000)
    row = context.page.locator("[data-lc-id='%s'] tbody tr" % gid).filter(has_text=subject).first
    row.locator("td.lc-dg-refcell[data-col='%s']" % col).click()
    context.page.wait_for_timeout(500)


@then('the pick offers "{yes}" and not "{no}"')
def step_rule_offers(context, yes, no):
    txt = context.page.evaluate("() => [...document.querySelectorAll('.lc-dg-refmenu')].map(m => m.innerText).join('\\n')")
    for w in [x.strip() for x in yes.split(",")]:
        assert w.lower() in txt.lower(), "%s not offered: %r" % (w, txt)
    for w in [x.strip() for x in no.split(",")]:
        assert w.lower() not in txt.lower(), "%s offered: %r" % (w, txt)
    context.page.keyboard.press("Escape")
    context.page.mouse.click(5, 5)


@when('the meeting "{subject}" is given the contact "{name}"')
def step_rule_set(context, subject, name):
    o = _obj_of(context, "Meeting", "subject", subject)
    c = _obj_of(context, "Person", "name", name)
    context.page.evaluate("""([o, c]) => window.lcModelOp('Meeting', {t: 'set', obj: o, col: 'contact', val: c},
      "_lc_set('Meeting'," + JSON.stringify(o) + ",'contact'," + JSON.stringify(c) + ")")""", [o, c])
    context.page.wait_for_timeout(1500)


@then('the meeting "{subject}" keeps the contact "{name}"')
def step_rule_kept(context, subject, name):
    want = _obj_of(context, "Person", "name", name)
    got = context.page.evaluate("(s) => window.lcDatasets.Meeting.filter(r => r.subject === s)[0].contact", subject)
    assert got == want, "contact %r, not %r" % (got, want)


@then('the diagram of "{cls}" draws "{row}" with "{tip}" on hover')
def step_rule_diagram(context, cls, row, tip):
    context.page.wait_for_function("""([r, t]) => [...document.querySelectorAll('svg text')].some(x => (x.textContent || '').indexOf(r) === 0
      && x.querySelector('title') && x.querySelector('title').textContent.indexOf(t) >= 0)""", arg=[row, tip], timeout=30_000)


@then('the diagram of "{cls}" draws its enum legend "{icon}"')
def step_rule_legend(context, cls, icon):
    ok = context.page.evaluate("(i) => [...document.querySelectorAll('svg text')].some(x => (x.textContent || '').indexOf(i + ' enum') === 0)", icon)
    assert ok, "no %s enum line in the legend" % icon


@then('the page refuses it with "{text}"')
def step_rule_said(context, text):
    context.page.wait_for_function("(t) => document.body.innerText.indexOf(t) >= 0", arg=text, timeout=10_000)


# ── ▥ a grid as columns (2026-12-06) ──
def _g(gid):
    return "[data-lc-id='%s']" % gid


def _cols_state(context, gid):
    return context.page.evaluate("""(s) => [...document.querySelectorAll(s + ' .lc-dg-col')].map(c =>
      [c.getAttribute('data-val'), [...c.querySelectorAll('.lc-dg-card .lc-dg-card-top b')].map(b => b.textContent).sort().join(', ')])""", _g(gid))


@then('the grid "{gid}" shows the columns "{vals}" holding "{cards}"')
def step_cols_show(context, gid, vals, cards):
    context.page.wait_for_selector(_g(gid) + " .lc-dg-col", timeout=30_000)
    want_v = [v.strip() for v in vals.split(",")]
    want_c = [c.strip() for c in cards.split("|")]
    import time
    end, got = time.time() + 8, None
    while time.time() < end:
        got = _cols_state(context, gid)
        if [g[0] for g in got] == want_v and [g[1] for g in got] == want_c:
            return
        context.page.wait_for_timeout(250)
    raise AssertionError("columns %r, not %r / %r" % (got, want_v, want_c))


def _card(context, gid, name):
    return context.page.locator(_g(gid) + " .lc-dg-card").filter(has_text=name).first


@then('the card "{name}" in "{gid}" offers › to "{to}" and no ‹')
def step_cols_offers(context, name, gid, to):
    got = _card(context, gid, name).evaluate("c => [...c.querySelectorAll('.lc-dg-cmove')].map(b => b.getAttribute('data-to'))")
    assert got == [None, to], got


@when('I press › on the card "{name}" in "{gid}"')
def step_cols_next(context, name, gid):
    c = _card(context, gid, name)
    c.scroll_into_view_if_needed()
    c.locator(".lc-dg-cmove").last.click()


@then('the card "{name}" glides into "{col}"')
def step_cols_glides(context, name, col):
    gid = "families_cols"
    sel = _g(gid) + " .lc-dg-col[data-val='%s'] .lc-dg-card" % col
    context.page.wait_for_function("""([s, n]) => [...document.querySelectorAll(s)].some(c => c.textContent.indexOf(n) >= 0
      && (c.getAnimations().length > 0 || c.classList.contains('lc-dg-card-landed')))""", arg=[sel, name], timeout=8_000)


@when('I start dragging the card "{name}" in "{gid}"')
def step_cols_drag(context, name, gid):
    context.cols_gid = gid
    c = _card(context, gid, name)
    c.scroll_into_view_if_needed()
    context.cols_dt = context.page.evaluate_handle("() => new DataTransfer()")
    c.dispatch_event("dragstart", {"dataTransfer": context.cols_dt})
    context.page.wait_for_timeout(100)


@then('only the column "{col}" lights up')
def step_cols_lit(context, col):
    got = context.page.evaluate("(s) => [...document.querySelectorAll(s + ' .lc-dg-col.lc-dg-col-ok')].map(c => c.getAttribute('data-val'))", _g(context.cols_gid))
    assert got == [col], got


@when('I drop it on the column "{col}"')
def step_cols_drop(context, col):
    target = context.page.locator(_g(context.cols_gid) + " .lc-dg-col[data-val='%s']" % col)
    target.dispatch_event("dragover", {"dataTransfer": context.cols_dt})
    target.dispatch_event("drop", {"dataTransfer": context.cols_dt})
    context.page.wait_for_timeout(1200)


@then('the grid "{gid}" shows a column per channel, "—" first')
def step_cols_channels(context, gid):
    got = [g[0] for g in _cols_state(context, gid)]
    assert got == ["", "email", "call", "chat"], got
    head = context.page.evaluate("(s) => document.querySelector(s + ' .lc-dg-col .lc-dg-chip').textContent", _g(gid))
    assert head == "—", head


@when('I press › on the first card of the column "{col}" in "{gid}"')
def step_cols_next_first(context, col, gid):
    c = context.page.locator(_g(gid) + " .lc-dg-col[data-val='%s'] .lc-dg-card" % col).first
    context.cols_ticket = c.locator(".lc-dg-card-top b").inner_text().strip()
    c.locator(".lc-dg-cmove[data-to]").last.click()
    context.page.wait_for_timeout(1200)


@then('the tickets list keeps "{value}" for that ticket')
def step_cols_ticket_kept(context, value):
    got = context.page.evaluate("(t) => (window.lcDatasets.tickets || []).filter(r => r.ticket === t)[0].channel", context.cols_ticket)
    assert got == value, got


@then('the grid "{gid}" shows rows again')
def step_cols_rows(context, gid):
    n = context.page.locator(_g(gid) + " tbody tr").count()
    assert n >= 3 and context.page.locator(_g(gid) + " .lc-dg-col").count() == 0, n
    context.page.evaluate("() => { try { Object.keys(localStorage).filter(k => k.indexOf('lc_view:') === 0).forEach(k => localStorage.removeItem(k)); } catch (e) {} }")


@then('the grid "{gid}" shows the columns "{labels}" by their labels')
def step_cols_labels(context, gid, labels):
    got = context.page.evaluate("(s) => [...document.querySelectorAll(s + ' .lc-dg-col .lc-dg-col-head .lc-dg-chip')].map(c => c.textContent.trim())", _g(gid))
    assert got == [x.strip() for x in labels.split(",")], got


# ── ☷ a referenced object's card (2026-12-07) ──
def _refcard_value(context, sel, text):
    context.page.wait_for_function("""([s, t]) => { const c = document.querySelector(s); if (!c) return false;
      return (c.textContent || '').includes(t); }""", arg=[sel, text], timeout=10_000)


@when('I tap ☷ beside "{name}" in the grid "{gid}"')
def step_ref_tap_grid(context, name, gid):
    cell = context.page.locator("[data-lc-id='%s'] td" % gid).filter(has_text=name).first
    cell.hover()
    cell.locator(".lc-dg-refopen").click()
    context.page.wait_for_timeout(700)


@then('a {cls} card stands under "{gid}" showing "{text}"')
def step_ref_under_grid(context, cls, gid, text):
    sel = "[data-lc-id='%s'] ~ .lc-refcard[data-ref='%s'], .lc-dg-pair:has([data-lc-id='%s']) ~ .lc-refcard[data-ref='%s']" % (gid, cls, gid, cls)
    context.page.wait_for_selector(sel, timeout=10_000)
    _refcard_value(context, sel + " .lc-form-name", text)


@when('I tap ☷ beside the {field} on that {cls} card')
def step_ref_tap_card(context, field, cls):
    card = context.page.locator(".lc-refcard[data-ref='%s'] .lc-form" % cls).first
    row = card.locator(".ag-row", has=context.page.locator(".ag-cell", has_text=re.compile("^" + field + "$", re.I))).first
    row.locator(".lc-form-refopen").click()
    context.page.wait_for_timeout(700)


@then('a {cls} card stands under the {parent} card showing "{text}"')
def step_ref_chain(context, cls, parent, text):
    sel = ".lc-refcard[data-ref='%s'] .lc-refcard[data-ref='%s']" % (parent, cls)
    context.page.wait_for_selector(sel, timeout=10_000)
    _refcard_value(context, sel + " .lc-form-name", text)


@then('no referenced card stands under "{gid}"')
def step_ref_none(context, gid):
    context.page.wait_for_timeout(300)
    n = context.page.locator(".lc-refcard").count()
    assert n == 0, "%d referenced card(s) still open" % n


@when('I tap ☷ beside the {field} on the card under "{gid}"')
def step_ref_tap_ondemand(context, field, gid):
    card = context.page.locator(".lc-dg-ondemand[data-for='%s'] .lc-form" % gid)
    row = card.locator(".ag-row", has=context.page.locator(".ag-cell", has_text=re.compile("^" + field + "$", re.I))).first
    row.locator(".lc-form-refopen").click()
    context.page.wait_for_timeout(700)


@then('a {cls} card stands under that card showing "{text}"')
def step_ref_under_card(context, cls, text):
    sel = ".lc-dg-ondemand .lc-refcard[data-ref='%s']" % cls
    context.page.wait_for_selector(sel, timeout=10_000)
    _refcard_value(context, sel + " .lc-form-name", text)


@then('{n:d} Firm cards are open')
def step_ref_count(context, n):
    context.page.wait_for_timeout(300)
    got = context.page.locator(".lc-refcard[data-ref='Firm']").count()
    assert got == n, got


@when('on the first Firm card I write "{text}" as its name')
def step_ref_write(context, text):
    card = context.page.locator(".lc-refcard[data-ref='Firm'] .lc-form").first
    cell = card.locator(".ag-row", has=context.page.locator(".ag-cell", has_text=re.compile("^Name$"))).first.locator(".ag-cell").nth(1)
    cell.dblclick()
    context.page.keyboard.press("Control+A")
    context.page.keyboard.type(text)
    context.page.keyboard.press("Enter")
    context.page.wait_for_timeout(1200)


@then('both Firm cards show "{text}", and the Firm list holds it')
def step_ref_both(context, text):
    got = context.page.evaluate("""() => [...document.querySelectorAll(".lc-refcard[data-ref='Firm'] .lc-form")].map(f => f.textContent)""")
    assert len(got) == 2 and all(text in g for g in got), got
    names = context.page.evaluate("() => (window.lcDatasets.Firm || []).map(r => r.name)")
    assert text in names, names


@when('I close the first Firm card with ✕')
def step_ref_close(context):
    context.page.locator(".lc-refcard[data-ref='Firm'] .lc-form-close").first.click()
    context.page.wait_for_timeout(400)


@when('I close the card under "{gid}" with ✕')
def step_card_close(context, gid):
    context.page.locator(".lc-dg-ondemand[data-for='%s'] > .lc-form .lc-form-close" % gid).first.click()
    context.page.wait_for_timeout(600)


@then('every card of the grid "{gid}" wears its {col} as a chip, not as a line')
def step_card_chip(context, gid, col):
    """Michel, 2026-12-09, "chips: go": a card shows a state or a dressed enum as a chip, as its column's head does."""
    got = context.page.evaluate("""([s, c]) => [...document.querySelectorAll(s + ' .lc-dg-card')].map(k => ({
        chip: (k.querySelector('.lc-dg-card-chips .lc-dg-chip[data-col="' + c + '"]') || {}).textContent || '',
        line: [...k.querySelectorAll('.lc-dg-card-line span')].some(x => x.textContent.trim().toLowerCase() === c) }))""",
        [_g(gid), col])
    assert got, "no card"
    assert all(g["chip"] and not g["line"] for g in got), got


@then('the grid "{gid}" is shut')
def step_grid_shut(context, gid):
    context.page.wait_for_selector(_g(gid), state="attached", timeout=20_000)
    context.page.wait_for_timeout(400)
    assert not context.page.locator(_g(gid)).is_visible(), gid + " shows before its gate opens"


@then('the grid "{gid}" opens')
def step_grid_opens(context, gid):
    context.page.wait_for_selector(_g(gid) + " tbody tr", state="visible", timeout=10_000)


@then('the grid "{gid}" holds {n:d} cards, every one wearing "{chip}" between its arrows')
def step_cards_chip_row(context, gid, n, chip):
    context.page.wait_for_selector(_g(gid) + " .lc-dg-col", timeout=20_000)
    context.page.wait_for_timeout(300)
    got = context.page.evaluate("""(s) => [...document.querySelectorAll(s + ' .lc-dg-card')].map(k =>
      [...k.querySelectorAll('.lc-dg-card-moves > .lc-dg-card-chips .lc-dg-chip')].map(c => c.textContent.trim()))""", _g(gid))
    assert len(got) == n, got
    assert all(chip in g for g in got), got


@when('I open 🔎 on the grid "{gid}"')
def step_open_find(context, gid):
    context.page.locator(_g(gid) + " .lc-dg-findbtn").click()
    context.page.wait_for_selector(_g(gid) + " .lc-dg-cfind", timeout=5_000)


@then('the chip toggles of "{gid}" offer "{labels}"')
def step_chip_toggles(context, gid, labels):
    got = context.page.evaluate("(s) => [...document.querySelectorAll(s + ' .lc-dg-ctog')].map(b => b.textContent.trim())", _g(gid))
    assert got == [x.strip() for x in labels.split(",")], got


@when('I tap the chip toggle "{label}" on the grid "{gid}"')
def step_tap_chip_toggle(context, gid, label):
    context.page.locator(_g(gid) + " .lc-dg-ctog", has_text=label).first.click()
    context.page.wait_for_timeout(300)
    n = context.page.locator(_g(gid) + " .lc-dg-card").count()
    b = context.page.locator(_g(gid) + " .lc-dg-findbtn b")
    assert b.count() == 0 or b.inner_text().strip() == str(n), "🔎 says %s, %d cards show" % (b.inner_text(), n)


@then('the grid "{gid}" holds {n:d} cards')
def step_cards_count(context, gid, n):
    context.page.wait_for_timeout(300)
    got = context.page.locator(_g(gid) + " .lc-dg-card").count()
    assert got == n, "%d cards" % got


# ▥ a card's own buttons and its fold (components/dataset.md)
def _grid_card(context, name, gid):
    card = context.page.locator("[data-lc-id=%s] .lc-dg-card" % gid, has_text=name).first
    card.wait_for(state="visible", timeout=30_000)
    return card


@then('the card "{name}" in "{gid}" offers the button "{label}" and not "{other}"')
def step_card_offers_not(context, name, gid, label, other):
    card = _grid_card(context, name, gid)
    expect(card.locator(".lc-dg-cverb", has_text=label)).to_be_visible(timeout=10_000)
    expect(card.locator(".lc-dg-cverb", has_text=other)).to_have_count(0)


@when('on the card "{name}" in "{gid}", I press "{label}"')
def step_card_press(context, name, gid, label):
    _grid_card(context, name, gid).locator(".lc-dg-cverb", has_text=label).click()


@then('the card "{name}" in "{gid}" stands in "{col}" and offers the button "{label}"')
def step_card_stands(context, name, gid, col, label):
    card = context.page.locator("[data-lc-id=%s] .lc-dg-col[data-val='%s'] .lc-dg-card" % (gid, col), has_text=name).first
    expect(card).to_be_visible(timeout=15_000)
    expect(card.locator(".lc-dg-cverb", has_text=label)).to_be_visible(timeout=10_000)


@when('I unfold the details of the card "{name}" in "{gid}"')
def step_card_unfold(context, name, gid):
    card = _grid_card(context, name, gid)
    card.locator(".lc-dg-card-fold > summary").click()
    context.lc_fold = card.locator(".lc-dg-card-fold")
    expect(context.lc_fold).to_have_attribute("open", "", timeout=5_000)


@then('that fold reads "{text}"')
def step_fold_reads(context, text):
    expect(context.lc_fold).to_contain_text(text)



@then('the cards of "{bare}" name no field, and those of "{named}" still do')
def step_cards_bare(context, bare, named):
    b = context.page.locator("[data-lc-id=%s] .lc-dg-card" % bare).first
    b.wait_for(state="visible", timeout=30_000)
    expect(context.page.locator("[data-lc-id=%s] .lc-dg-card-line span" % bare)).to_have_count(0)
    expect(context.page.locator("[data-lc-id=%s] .lc-dg-card-line span" % named).first).to_be_attached(timeout=10_000)


# ── ▥ the columns as rows, stepping in (Michel, 2026-12-22, the AERS funnel) ──
def _col_boxes(context, gid):
    context.page.locator(_g(gid) + " .lc-dg-card").first.wait_for(state="visible", timeout=30_000)
    return context.page.evaluate("""(s) => [...document.querySelectorAll(s + ' .lc-dg-col')].map(c => {
      const r = c.getBoundingClientRect(); return {l: r.left, r: r.right, t: r.top, b: r.bottom}; })""", _g(gid))


@then('the columns of "{gid}" stand side by side')
def step_cols_beside(context, gid):
    b = _col_boxes(context, gid)
    assert len(b) > 1 and all(y["l"] >= x["r"] and abs(y["t"] - x["t"]) < 2 for x, y in zip(b, b[1:])), b


@then('the columns of "{gid}" stack as rows, each stepping "{left}" on the left and "{right}" on the right')
def step_cols_stacked(context, gid, left, right):
    b = _col_boxes(context, gid)
    way = lambda d: "in" if d > 3 else "out" if d < -3 else "not"
    assert len(b) > 1, b
    for x, y in zip(b, b[1:]):
        assert y["t"] >= x["b"], ("not under the one before", b)
        assert way(y["l"] - x["l"]) == left, ("left", b)
        assert way(x["r"] - y["r"]) == right, ("right", b)


@then('the rows of "{gid}" fit their board')
def step_rows_fit(context, gid):
    got = context.page.evaluate("(s) => { const c = document.querySelector(s + ' .lc-dg-cols'); return [c.scrollWidth, c.clientWidth]; }", _g(gid))
    assert got[0] <= got[1] + 1, got


@then('the card "{name}" in "{gid}" stands in the column "{col}"')
def step_card_in_col(context, name, gid, col):
    expect(context.page.locator(_g(gid) + " .lc-dg-col[data-val='%s'] .lc-dg-card" % col).filter(has_text=name)).to_have_count(1, timeout=8_000)


@when('I press ↓ on the card "{name}" in "{gid}"')
def step_card_down(context, name, gid):
    b = _card(context, gid, name).locator(".lc-dg-cmove[data-to]").last
    assert b.inner_text().strip() == "↓", b.inner_text()
    b.click()


@then('that fold does not read "{text}"')
def step_fold_not(context, text):
    expect(context.lc_fold).not_to_contain_text(text)


def _bar_cell(context, gid, col, who):
    return context.page.evaluate(
        """([id, col, who]) => {
             const g = document.querySelector('.lc-datagrid[data-lc-id="' + id + '"]');
             if (!g) return null;
             const heads = Array.from(g.querySelectorAll("thead tr:first-child th")).map(th => (th.getAttribute("data-col") || th.textContent).trim().toLowerCase());
             const ci = heads.findIndex(h => h.indexOf(col) >= 0);
             const tr = Array.from(g.querySelectorAll("tbody tr")).find(r => r.textContent.indexOf(who) >= 0);
             if (ci < 0 || !tr) return {heads: heads};
             const td = tr.children[ci];
             return {bar: td.getAttribute("data-lc-bar"), bg: td.style.backgroundImage, text: td.textContent.trim()};
           }""", [gid, col, who])


@then('in the grid "{gid}" the bar of "{col}" is {a:d} for "{who}" and {b:d} for "{other}"')
def step_bar_lengths(context, gid, col, a, who, b, other):
    expect(context.page.locator(".lc-datagrid[data-lc-id='" + gid + "'] td[data-lc-bar]").first).to_be_attached(timeout=15_000)
    x, y = _bar_cell(context, gid, col, who), _bar_cell(context, gid, col, other)
    assert x and y and x.get("bar") == str(a) and y.get("bar") == str(b), (x, y)


@then('in the grid "{gid}" the bar of "{col}" for "{who}" is red and its cell reads "{text}"')
def step_bar_red(context, gid, col, who, text):
    x = _bar_cell(context, gid, col, who)
    assert x and "220, 38, 38" in (x.get("bg") or "") and x.get("text") == text, x


@then('in the grid "{gid}" no cell wears a bar')
def step_no_bar(context, gid):
    expect(context.page.locator(".lc-datagrid[data-lc-id='" + gid + "'] tbody tr").first).to_be_visible(timeout=15_000)
    expect(context.page.locator(".lc-datagrid[data-lc-id='" + gid + "'] td[data-lc-bar]")).to_have_count(0)


@then('in the grid "{gid}" the picked row still shows its bars')
def step_bar_on_picked(context, gid):
    sel = context.page.locator(".lc-datagrid[data-lc-id='" + gid + "'] tr.lc-dg-selected td[data-lc-bar]").first
    expect(sel).to_be_attached(timeout=15_000)
    bg = sel.evaluate("td => getComputedStyle(td).backgroundImage")
    assert "gradient" in bg, bg


@then('the chart "{cid}" draws {n:d} series, each its own colour, its legend naming "{a}" and "{b}"')
def step_chart_series_own(context, cid, n, a, b):
    """2026-12-10, the knowledge race: no master, so no line is picked — each wears its own colour"""
    box = context.page.locator(".lc-chart[data-lc-id='" + cid + "'] svg")
    expect(box).to_be_visible(timeout=15_000)
    got = context.page.evaluate(
        """(cid) => Array.from(document.querySelectorAll(".lc-chart[data-lc-id='" + cid + "'] svg polyline"))
                     .map(p => [p.getAttribute('data-series'), p.getAttribute('stroke')])""", cid)
    assert len(got) == n and len(set(g[1] for g in got)) == n, got
    legend = context.page.evaluate(
        """(cid) => Array.from(document.querySelectorAll(".lc-chart[data-lc-id='" + cid + "'] [data-legend]")).map(x => x.textContent.trim())""", cid)
    assert legend == [a, b], legend


@then('of the pages "{name}", only "{qid}" shows, with its question, "{pos}"')
def step_pages_only(context, name, qid, pos):
    for _ in range(40):
        got = context.page.evaluate("""([n, q]) => {
          const qs = [...document.querySelectorAll('.lc-quiz[pages="' + n + '"]')];
          const vis = qs.filter(x => x.offsetParent !== null).map(x => x.id);
          const me = document.getElementById(q), p = me && me.previousElementSibling;
          const nav = document.querySelector('.lc-quiz-pagenav[data-pages="' + n + '"] .lc-quiz-pgn');
          return { vis, question: !!(p && p.tagName === 'P' && p.offsetParent !== null), pos: nav ? nav.textContent : '' }; }""", [name, qid])
        if got["vis"] == [qid] and got["question"] and got["pos"] == pos:
            return
        context.page.wait_for_timeout(250)
    raise AssertionError(got)


@when('I tap "{arrow}" under the pages "{name}"')
def step_pages_arrow(context, arrow, name):
    context.page.locator(".lc-quiz-pagenav[data-pages='%s'] .lc-quiz-pg" % name, has_text=arrow).click()



@then('in the grid "{gid}" the column "{col}" wears no bar')
def step_col_no_bar(context, gid, col):
    x = _bar_cell(context, gid, col, "Detroit")
    assert x and x.get("bar") is None, x


@then("no part of the page says a column is missing")
def step_no_missing_column(context):
    context.page.wait_for_timeout(600)
    bad = context.page.evaluate("() => window.lcColumnsReport ? window.lcColumnsReport() : []")
    assert not bad, bad
    expect(context.page.locator(".lc-gate2")).to_have_count(0)


def _fth(context, gid, col):
    """the filter-row cell under a column's header"""
    return context.page.evaluate(
        """([id, col]) => {
             const g = document.querySelector('.lc-datagrid[data-lc-id="' + id + '"]');
             const inp = g && g.querySelector('.lc-dg-finput[data-fcol="' + col + '"]');
             if (!inp) return null;
             const b = inp.closest('th').querySelector('.lc-dg-barbtn');
             return b ? b.getAttribute('aria-pressed') : 'none';
           }""", [gid, col])


@then('on the grid "{gid}" the column "{col}" offers ▮ and "{other}" does not')
def step_bar_offered(context, gid, col, other):
    expect(context.page.locator(".lc-datagrid[data-lc-id='" + gid + "'] .lc-dg-finput").first).to_be_visible(timeout=15_000)
    assert _fth(context, gid, col) == "false", _fth(context, gid, col)
    assert _fth(context, gid, other) == "none", _fth(context, gid, other)


@when('on the grid "{gid}" I tap ▮ under "{col}"')
def step_tap_bar(context, gid, col):
    b = context.page.locator(".lc-datagrid[data-lc-id='" + gid + "'] .lc-dg-barbtn[data-bcol='" + col + "']")
    expect(b).to_be_visible(timeout=15_000)
    b.click()


@then('in the grid "{gid}" the column "{col}" wears bars, and "{other}" none')
def step_col_bars(context, gid, col, other):
    expect(context.page.locator(".lc-datagrid[data-lc-id='" + gid + "'] td[data-lc-bar]").first).to_be_attached(timeout=15_000)
    x, y = _bar_cell(context, gid, col, "Chicago"), _bar_cell(context, gid, other, "Chicago")
    assert x and x.get("bar") == "100" and y and y.get("bar") is None, (x, y)


def _play_state(context, cid):
    return context.page.evaluate(
        """(cid) => { const el = document.querySelector(".lc-chart[data-lc-id='" + cid + "']");
             if (!el) return null;
             const rect = el.querySelector("clipPath rect"), btn = el.querySelector(".lc-chart-play");
             const shown = Array.from(el.querySelectorAll(".lc-chart-legend [data-legend]")).filter(n => n.style.visibility !== "hidden").map(n => n.textContent.trim());
             const order = Array.from(el.querySelectorAll(".lc-chart-legend [data-legend]")).map(n => n.textContent.trim());
             return {play: el.getAttribute("data-play"), curtain: rect ? +rect.getAttribute("width") : null,
                     svgW: +el.querySelector("svg").getAttribute("width"), btn: btn && !btn.hidden ? btn.textContent : null,
                     shown: shown, order: order, clipped: el.querySelectorAll("polyline[clip-path]").length}; }""", cid)


@then('the chart "{cid}" is empty, its legend hidden, and invites to ▶ Play')
def step_play_ready(context, cid):
    expect(context.page.locator(".lc-chart[data-lc-id='" + cid + "'] .lc-chart-play")).to_be_visible(timeout=15_000)
    st = _play_state(context, cid)
    assert st["play"] == "ready" and st["btn"] == "▶ Play" and st["clipped"] == 2 and st["curtain"] <= 44 and st["shown"] == [], st


@when('I press ▶ Play on the chart "{cid}"')
def step_play_press(context, cid):
    context.page.locator(".lc-chart[data-lc-id='" + cid + "'] .lc-chart-play").click()


@then('halfway, the chart "{cid}" shows "{a}" in its legend and not yet "{b}"')
def step_play_half(context, cid, a, b):
    for _ in range(100):
        st = _play_state(context, cid)
        if st["play"] == "playing" and a in st["shown"] and b not in st["shown"] and st["curtain"] > 44:
            return
        context.page.wait_for_timeout(30)
    raise AssertionError(st)


@then('the chart "{cid}" ends whole, its legend "{a}" then "{b}", with ↺ to play again')
def step_play_end(context, cid, a, b):
    for _ in range(200):
        st = _play_state(context, cid)
        if st["play"] == "played":
            break
        context.page.wait_for_timeout(50)
    assert st["play"] == "played" and st["curtain"] >= st["svgW"] and st["order"] == [a, b] and st["shown"] == [a, b] and st["btn"] == "↺", st


@then('the chart "{cid}" plays for {n:d} seconds, as its play="{v}" says')
def step_play_secs(context, cid, n, v):
    got = context.page.locator(".lc-chart[data-lc-id='" + cid + "']").get_attribute("data-play-secs")
    assert got == str(n), got


_MX = """(s) => { const t = document.querySelector(s + ' .lc-dg-mx'); if (!t) return null;
  const tx = (e) => e.innerText.replace(/\\s+/g, ' ').trim();
  return { across: [...t.querySelectorAll('thead th')].slice(1).map(tx), down: [...t.querySelectorAll('tbody th')].map(tx),
           cells: [...t.querySelectorAll('tbody tr')].map(r => [...r.querySelectorAll('td')].map(tx)) }; }"""


def _matrix(context, gid):
    context.page.wait_for_selector(_g(gid) + " .lc-dg-mx tbody tr", timeout=20_000)
    return context.page.evaluate(_MX, _g(gid))


@then('the crossref "{gid}" reads "{across}" across and "{down}" down')
def step_mx_heads(context, gid, across, down):
    m = _matrix(context, gid)
    assert (", ".join(m["across"]), ", ".join(m["down"])) == (across, down), m


@then('in "{gid}" the cell "{r1}" × "{c1}" says "{val}", and "{r2}" × "{c2}" is empty')
def step_mx_cells(context, gid, r1, c1, val, r2, c2):
    m = _matrix(context, gid)
    at = lambda r, c: m["cells"][m["down"].index(r)][m["across"].index(c)]
    assert at(r1, c1) == val and at(r2, c2) == "", m


@when('I tap the mark "{r}" × "{c}" in "{gid}" and open its card')
def step_mx_tap(context, r, c, gid):
    context.page.locator(_g(gid) + " .lc-dg-mark[title^='%s, %s:']" % (r, c)).click()
    context.page.locator(_g(gid) + " .lc-dg-cardbtn").click()
    context.mx = gid


@then('that card says "{text}"')
def step_mx_card(context, text):
    context.page.wait_for_function("""([g, t]) => { const c = document.querySelector(".lc-dg-ondemand[data-for='" + g + "']");
      return c && (c.innerText.includes(t) || [...c.querySelectorAll('input,textarea')].some(i => i.value.includes(t))); }""", arg=[context.mx, text], timeout=10_000)


@then('the grid "{gid}" is a crossref')
def step_mx_is(context, gid):
    _matrix(context, gid)


@then('the grid "{gid}" is no crossref')
def step_mx_not(context, gid):
    context.page.wait_for_function("(s) => !document.querySelector(s + ' .lc-dg-mx') && document.querySelector(s + ' .lc-dg-col')", arg=_g(gid), timeout=10_000)


@when('I drag the first ticket of "{gid}" to another priority and another channel')
def step_mx_drag(context, gid):
    _matrix(context, gid)
    context.mx_want = context.page.evaluate("""(s) => {
      const card = document.querySelector(s + ' .lc-dg-card'), home = card.closest('.lc-dg-mcell'), dt = new DataTransfer();
      const ev = (n, t) => t.dispatchEvent(new DragEvent(n, { bubbles: true, cancelable: true, dataTransfer: dt }));
      const key = card.getAttribute('data-key').slice(2);
      ev('dragstart', card);
      const to = [...document.querySelectorAll(s + ' .lc-dg-mcell.lc-dg-col-ok')].find(c => c.dataset.val !== home.dataset.val && c.dataset.rval !== home.dataset.rval);
      if (!to) return null;
      ev('dragover', to); ev('drop', to);
      return [key, to.dataset.val, to.dataset.rval]; }""", _g(gid))
    assert context.mx_want, "no cell offers both changes"


@then("that ticket keeps both")
def step_mx_kept(context):
    context.page.wait_for_function("""([k, p, c]) => { const o = (window.lcDatasets.Ticket || []).find(r => String(r.obj) === k);
      return o && String(o.priority) === p && String(o.channel) === c; }""", arg=context.mx_want, timeout=10_000)


@then('the crossref "{gid}" scrolls in its box, its row names staying in sight')
def step_mx_phone(context, gid):
    _matrix(context, gid)
    got = context.page.evaluate("""(s) => { const b = document.querySelector(s + ' .lc-dg-mxbox'), th = b.querySelector('tbody th');
      const x0 = th.getBoundingClientRect().left; b.scrollLeft = 200;
      return { moved: b.scrollLeft, dx: Math.abs(th.getBoundingClientRect().left - x0), w: b.getBoundingClientRect().right, v: innerWidth }; }""", _g(gid))
    assert got["moved"] > 100 and got["dx"] < 4 and got["w"] <= got["v"] + 1, got


_OL = """() => { const n = document.querySelector('.lc-outline'); if (!n) return null;
  const r = n.getBoundingClientRect(), t = document.querySelector('main .lc-acc-section, main h2').getBoundingClientRect(), p = document.querySelector('.lc-slides-fab');
  const names = [...n.querySelectorAll('.lc-ol-name')].filter(x => x.getClientRects().length && x.getBoundingClientRect().width > 8).map(x => x.textContent);
  return { strip: n.classList.contains('lc-ol-strip'), left: r.left, right: r.right, bottom: r.bottom, text: t.left, pill: p ? p.getBoundingClientRect().top : 1e9,
           icons: [...n.querySelectorAll('.lc-ol-icon')].map(x => x.textContent).join(' '), names }; }"""


def _outline(context):
    context.page.wait_for_selector(".lc-outline", timeout=15_000)
    return context.page.evaluate(_OL)


@then('the outline is a strip in the left margin, its icons "{icons}", clear of the text, no name shown')
def step_ol_strip(context, icons):
    context.page.mouse.move(700, 300)
    context.page.wait_for_timeout(400)
    o = _outline(context)
    assert o["strip"] and o["icons"] == icons and o["right"] < o["text"] and not o["names"], o


@when("I hover the outline")
def step_ol_hover(context):
    context.page.locator(".lc-outline").hover()
    context.page.wait_for_timeout(400)


@then('it says "{a}" and "{b}"')
def step_ol_says(context, a, b):
    o = _outline(context)
    assert a in o["names"] and b in o["names"], o


@when('I choose "{name}" in the outline')
def step_ol_choose(context, name):
    context.page.locator(".lc-outline li button", has_text=name).first.click()


@then('the section "{sid}" is open, in sight and lit in the outline')
def step_ol_there(context, sid):
    context.page.wait_for_function("""(id) => { const w = document.getElementById(id), r = w.getBoundingClientRect(), n = document.querySelector('.lc-outline');
      const lit = n.querySelector('[aria-current] .lc-ol-name'), title = w.querySelector('summary').textContent.replace(/\\p{Extended_Pictographic}\\uFE0F?/gu, '').replace(/\\s+/g, ' ');
      return w.querySelector('details').open && r.top >= 40 && r.top < innerHeight * .9 && lit && title.includes(lit.textContent); }""", arg=sid, timeout=10_000)


@then("the page has no outline")
def step_ol_none(context):
    context.page.wait_for_timeout(1200)
    assert not context.page.evaluate("() => !!document.querySelector('.lc-outline')")


@then("the outline is a button, clear of the mode pill")
def step_ol_button(context):
    o = _outline(context)
    assert not o["strip"] and not o["names"] and o["left"] >= 0 and o["bottom"] <= o["pill"], o


@when("I tap the outline's button")
def step_ol_tap(context):
    context.page.locator(".lc-ol-open").click()


@then("the outline's list is closed")
def step_ol_closed(context):
    assert not _outline(context)["names"]


@then("no part of the page says a setting names no column")
def step_gate_quiet(context):
    context.page.wait_for_timeout(600)
    got = context.page.evaluate("() => [window.lcColumnsReport(), [...document.querySelectorAll('.lc-gate2')].map(x => x.textContent)]")
    assert got == [[], []], got


_COLW = """(s) => [...document.querySelectorAll(s + ' .lc-dg-col')].map(c => ({ v: c.dataset.val, n: c.querySelectorAll('.lc-dg-card').length,
  w: Math.round(c.getBoundingClientRect().width), said: c.querySelector('.lc-dg-chip').getBoundingClientRect().height > 15 && c.querySelector('.lc-dg-chip').textContent.trim() }))"""


def _colw(context, gid):
    context.page.wait_for_selector(_g(gid) + " .lc-dg-col", timeout=20_000)
    context.page.wait_for_timeout(500)
    return context.page.evaluate(_COLW, _g(gid))


@then('in "{gid}" every empty column is a strip that still says its name, and the others are full columns')
def step_fold_all(context, gid):
    context.page.mouse.move(2, 2)
    c = _colw(context, gid)
    assert sum(1 for x in c if not x["n"]) >= 2 and any(x["n"] for x in c), c
    assert all((x["w"] > 150) if x["n"] else (x["w"] < 60 and x["said"]) for x in c), c


@when('I hover the first folded column of "{gid}"')
def step_fold_hover(context, gid):
    context.page.locator(_g(gid) + " .lc-dg-col-empty").first.hover()
    context.fold = gid


@then("that column is as wide as the others, and folds again when I leave")
def step_fold_open(context):
    c = _colw(context, context.fold)
    full = [x["w"] for x in c if x["n"]][0]
    assert abs([x for x in c if not x["n"]][0]["w"] - full) < 4, c
    context.page.mouse.move(2, 2)
    assert [x for x in _colw(context, context.fold) if not x["n"]][0]["w"] < 60


@then('in "{gid}" the column "{a}" is folded and "{b}" is not')
def step_fold_two(context, gid, a, b):
    context.page.mouse.move(2, 2)
    w = {x["v"]: x["w"] for x in _colw(context, gid)}
    assert w[a] < 60 and w[b] > 150, w


@when('the dragged card enters the column "{v}" of "{gid}"')
def step_fold_drag(context, v, gid):
    context.page.evaluate("""([s, v]) => document.querySelector(s + " .lc-dg-col[data-val='" + v + "']").dispatchEvent(new DragEvent('dragenter', { bubbles: true, dataTransfer: new DataTransfer() }))""", [_g(gid), v])


@then('in "{gid}" the column "{v}" is open')
def step_fold_is_open(context, gid, v):
    w = {x["v"]: x["w"] for x in _colw(context, gid)}
    assert w[v] > 150, w


# 🕸 a grid as a graph ────────────────────────────────────────────────
_GRAPH = """(s) => { const b = document.querySelector(s + ' .lc-dg-graph'); if (!b) return null;
  const name = {}; b.querySelectorAll('.lc-sm-node').forEach(g => name[g.dataset.node] = g.getAttribute('aria-label').replace(/, \\d+ rows?$/, ''));
  return { nodes: Object.values(name).sort(), arrows: [...b.querySelectorAll('.lc-sm-link')].map(l => name[l.dataset.from] + '>' + name[l.dataset.to] + ' ' + (/ (\\S+)$/.exec(l.getAttribute('aria-label')) || [])[1]),
    ink: [...b.querySelectorAll('.lc-sm-link')].map(l => getComputedStyle(l.querySelector('.lc-sm-edge')).stroke) }; }"""


def _graph(context, gid):
    context.page.wait_for_selector(_g(gid) + " .lc-sm-node", timeout=20_000)
    return context.page.evaluate(_GRAPH, _g(gid))


def _split(t):
    return [x.strip() for x in t.split(",")]


def _node(context, gid, name):
    return context.page.locator(_g(gid) + " .lc-sm-node", has=context.page.locator(".lc-sm-label", has_text=name)).first


@then('the graph "{gid}" has the nodes "{nodes}" and the arrows "{arrows}"')
def step_gr_all(context, gid, nodes, arrows):
    for _ in range(40):
        got = _graph(context, gid)
        if got["nodes"] == _split(nodes) and sorted(got["arrows"]) == sorted(_split(arrows)):
            return
        context.page.wait_for_timeout(250)
    raise AssertionError(got)


@then('under "{gid}" it says "{text}"')
def step_gr_note(context, gid, text):
    assert text in context.page.locator(_g(gid) + " .lc-dg-gnote").inner_text()


@when('I tap the arrow "{pair}" of "{gid}"')
def step_gr_arrow(context, pair, gid):
    step_gr_settled(context, gid)
    a, b = pair.split(">")
    # the arrow's own line, at its number: a real click, where a finger lands
    p = context.page.evaluate("""([s, a, b]) => { const l = [...document.querySelectorAll(s + ' .lc-sm-link')].find(x => x.getAttribute('aria-label').startsWith(a + ' → ' + b));
      document.querySelector(s).scrollIntoView({ block: 'center' });
      const h = l.querySelector('.lc-sm-hit');
      /* where no other arrow crosses it: the layout is never twice the same */
      for (let k = .2; k < .85; k += .05) { const q = h.getPointAtLength(h.getTotalLength() * k).matrixTransform(h.getScreenCTM()); if (l.contains(document.elementFromPoint(q.x, q.y))) return [q.x, q.y]; }
      return null; }""", [_g(gid), a, b])
    context.page.mouse.click(*p)


@when('I tap the node "{name}" of "{gid}"')
def step_gr_node(context, name, gid):
    step_gr_settled(context, gid)
    _node(context, gid, name).locator("circle").click()


@then('"{gid}" lists "{rows}" and the form "{form}" shows "{what}"')
def step_gr_lists(context, gid, rows, form, what):
    for _ in range(30):
        got = context.page.evaluate("""([s, f]) => [[...document.querySelectorAll(s + ' .lc-dg-gitem:not([hidden]) b')].map(x => x.textContent),
          [...document.querySelectorAll("[data-lc-id='" + f + "'] input, [data-lc-id='" + f + "'] textarea")].map(x => x.value).join('|') + document.querySelector("[data-lc-id='" + f + "']").innerText]""", [_g(gid), form])
        if sorted(got[0]) == sorted(_split(rows)) and what in got[1]:
            return
        context.page.wait_for_timeout(200)
    raise AssertionError(got)


@when('I pick "{text}" in the list of "{gid}"')
def step_gr_pick(context, text, gid):
    context.page.locator(_g(gid) + " .lc-dg-gitem:visible", has_text=text).click()


@when('I reload the page and wait for the graph "{gid}"')
def step_gr_reload(context, gid):
    context.page.reload(wait_until="commit")
    _graph(context, gid)


@then('the graph "{gid}" draws {n:d} arrows')
def step_gr_n(context, gid, n):
    assert len(_graph(context, gid)["arrows"]) == n


@then('"{gid}" is a table of {n:d} rows')
def step_gr_table(context, gid, n):
    context.page.wait_for_function("([s, n]) => document.querySelectorAll(s + ' tbody tr').length === n && !document.querySelector(s + ' .lc-dg-graph')", arg=[_g(gid), n], timeout=8_000)


@then('on "{gid}" the arrows "{a}" and "{b}" have two colours')
def step_gr_ink(context, gid, a, b):
    g = _graph(context, gid)
    ink = {x.rsplit(" ", 1)[0]: c for x, c in zip(g["arrows"], g["ink"])}
    assert ink[a] != ink[b] and "156, 163, 175" not in ink[a] + ink[b], ink


@when('I open the card of the node picked in "{gid}"')
def step_gr_card(context, gid):
    context.page.locator(_g(gid) + " .lc-dg-ghead .lc-dg-refopen").click()


@then('a card of "{cls}" shows "{text}"')
def step_gr_card_is(context, cls, text):
    context.page.wait_for_function("""([c, t]) => { const h = document.querySelector(".lc-refcard[data-ref='" + c + "']");
      return h && (h.innerText.includes(t) || [...h.querySelectorAll('input,textarea')].some(x => x.value.includes(t))); }""", arg=[cls, text], timeout=10_000)


@when('the graph "{gid}" has settled')
def step_gr_settled(context, gid):
    _graph(context, gid)
    context.page.wait_for_function("(s) => document.querySelector(s + ' .lc-dg-graph')._lcElastic.resting()", arg=_g(gid), timeout=25_000)


_AT = "([s, n]) => { const g = [...document.querySelectorAll(s + ' .lc-sm-node')].find(x => x.querySelector('.lc-sm-label').textContent === n); return g.getAttribute('transform').match(/-?[\\d.]+/g).map(Number); }"


@when('I drag the node "{name}" of "{gid}"')
def step_gr_drag(context, name, gid):
    c = _node(context, gid, name).locator("circle")
    c.scroll_into_view_if_needed()
    b = c.bounding_box()
    context.at0 = context.page.evaluate(_AT, [_g(gid), name])
    context.sel0 = context.page.locator(_g(gid) + " .lc-dg-gitem.lc-dg-selected").inner_text()
    x, y = b["x"] + b["width"] / 2, b["y"] + b["height"] / 2
    context.page.mouse.move(x, y)
    context.page.mouse.down()
    context.page.mouse.move(x + 90, y + 10, steps=5)
    context.at1 = context.page.evaluate(_AT, [_g(gid), name])
    context.page.mouse.up()


@then('the node "{name}" of "{gid}" followed the hand and no other row was picked')
def step_gr_dragged(context, name, gid):
    assert context.at1[0] - context.at0[0] > 70, (context.at0, context.at1)
    assert context.page.locator(_g(gid) + " .lc-dg-gitem.lc-dg-selected").inner_text() == context.sel0
    assert context.page.locator(_g(gid) + " .lc-sm-dim").count() == 0


@when('a swap lands from "{a}" to "{b}"')
def step_gr_lands(context, a, b):
    step_gr_settled(context, "swaps_graph")
    context.at0 = context.page.evaluate(_AT, [_g("swaps_graph"), "ana"])
    context.page.evaluate("([a, b]) => window.lcSetDataset('swaps', window.lcDatasets.swaps.concat([{ what: 'Tea', by: a, taken_by: b, price: 2, unit: 'dollars' }]))", [a, b])
    context.at1 = context.page.evaluate(_AT, [_g("swaps_graph"), "ana"])


@then('the graph "{gid}" draws an arrow "{arrow}" and "{name}" did not jump')
def step_gr_landed(context, gid, arrow, name):
    assert arrow in _graph(context, gid)["arrows"], _graph(context, gid)
    assert all(abs(x - y) < 12 for x, y in zip(context.at0, context.at1)), (context.at0, context.at1)


@when('a graph grid of "{src}" is written with by="{by}"')
def step_gr_write(context, src, by):
    context.page.evaluate("""([src, by]) => { const h = document.createElement('div'); h.innerHTML = `<p class="datagrid" source="${src}" view="graph" by="${by}" id="odd_graph"><a href="#">odd</a></p>`;
      document.querySelector("[data-lc-id='swaps_graph']").before(h); window.lcScanElement(h); }""", [src, by])


@then('it says "{text}" and is a table of {n:d} rows')
def step_gr_says(context, text, n):
    context.page.wait_for_function("([t, n]) => { const g = document.querySelector(\"[data-lc-id='odd_graph']\"); return g && g.innerText.includes(t) && g.querySelectorAll('tbody tr').length === n; }", arg=[text, n], timeout=10_000)


# 👁 one button, four views ───────────────────────────────────────────
_VP = ".lc-dg-viewpanel"


@when('I open the views of "{gid}"')
def step_vp_open(context, gid):
    if context.page.evaluate("(g) => { const p = document.querySelector('.lc-dg-viewpanel'); return !!p && p._lcFor === document.querySelector(g); }", _g(gid)):
        return
    context.page.keyboard.press("Escape")
    b = context.page.locator(_g(gid) + " .lc-dg-viewbtn")
    b.wait_for(timeout=20_000)
    b.scroll_into_view_if_needed()
    b.click()
    context.page.wait_for_selector(_VP + ":not([aria-busy])", timeout=15_000)   # the places' names are read once


@when('I show "{gid}" as "{view}"')
def step_vp_show(context, gid, view):
    step_vp_open(context, gid)
    context.page.locator(_VP + " .lc-dg-vrow button", has_text=view).click()
    context.page.wait_for_timeout(500)


@when('I set "{knob}" to "{label}" in the views')
def step_vp_set(context, knob, label):
    sel = context.page.locator(_VP + f" select[data-k='{knob}']")
    v = sel.evaluate("(s, l) => [...s.options].find(o => o.textContent === l || o.textContent.startsWith(l + ' ')).value", label)
    sel.select_option(value=v)
    context.page.wait_for_timeout(500)


@when("I press swap in the views")
def step_vp_swap(context):
    context.page.locator(_VP + " .lc-dg-vswap").click()
    context.page.wait_for_timeout(500)


@when("I press Escape in the views")
def step_vp_esc(context):
    context.page.keyboard.press("Escape")
    assert context.page.locator(_VP).count() == 0
    assert context.page.evaluate("() => document.activeElement.classList.contains('lc-dg-viewbtn')"), "the button takes the focus back"


def _vp_options(context, knob):
    return context.page.evaluate("(k) => [...document.querySelectorAll('.lc-dg-viewpanel select[data-k=' + k + '] option')].filter(o => o.value).map(o => o.textContent.split(' — ')[0].replace(' (state)', ''))", knob)


@then('the views offer "{names}" for "{knob}"')
def step_vp_offer(context, names, knob):
    want = [x.strip() for x in names.split("|")] if "|" in names else _split(names)
    assert _vp_options(context, knob) == want, _vp_options(context, knob)


@then('the views offer "{names}" for "{knob}" and "{gid}" is still a table')
def step_vp_offer_table(context, names, knob, gid):
    step_vp_offer(context, names, knob)
    assert context.page.locator(_g(gid) + " tbody tr").count() > 0 and context.page.locator(_g(gid) + " .lc-dg-graph").count() == 0


@then('the views stay open, a little see-through, on "{view}"')
def step_vp_stays(context, view):
    p = context.page.evaluate("""() => { const p = document.querySelector('.lc-dg-viewpanel'); if (!p) return null;
      return [p.querySelector("[aria-pressed='true']").lastChild.textContent, getComputedStyle(p).backgroundColor]; }""")
    assert p and p[0] == view, p
    assert 0.6 < float(p[1].split(",")[-1].strip(" )")) < 1, p


@then("the reader's views are forgotten")
def step_vp_forget(context):
    context.page.evaluate("() => Object.keys(localStorage).filter(k => k.startsWith('lc_view:')).forEach(k => localStorage.removeItem(k))")


@then('the views of "{gid}" are "{names}"')
def step_vp_names(context, gid, names):
    step_vp_open(context, gid)
    got = context.page.evaluate("() => [...document.querySelectorAll('.lc-dg-viewpanel .lc-dg-vrow button')].map(b => b.lastChild.textContent)")
    context.page.keyboard.press("Escape")
    assert got == _split(names), got


@then('the grid "{gid}" has no view button')
def step_vp_none(context, gid):
    context.page.wait_for_selector(_g(gid) + " tbody tr", timeout=20_000)
    assert context.page.locator(_g(gid) + " .lc-dg-viewbtn").count() == 0


def _read(context, gid):
    """what a check's own Python reads of the grid, through the class a check gets"""
    return context.page.evaluate("""async (g) => { const m = await window.lcPageRuntime();
      m.runPython("import js\\n_g = Datagrid(js.document.querySelector(\\"[data-lc-id='" + g + "']\\"))\\njs.window._lcRead = str([_g.row_count, _g.headers, _g.rows])");
      return window._lcRead; }""", gid)


@then('in every view of "{gid}" a check reads the same count, heads and rows')
def step_vp_same(context, gid):
    want = _read(context, gid)
    assert want.startswith("[3, ") and "Login fails" in want, want
    for v in ("Columns", "Crossref", "Graph", "Chart"):
        step_vp_show(context, gid, v)
        if v == "Graph":
            step_vp_set(context, "from", "Channel")
            step_vp_set(context, "to", "Priority")
            assert context.page.locator(_g(gid) + " .lc-dg-graph").count() == 1
        assert context.page.locator(_g(gid) + " .lc-dg-table").count() == 0, v
        assert _read(context, gid) == want, (v, want, _read(context, gid))
        for n, t in ((2, "Invoice copy"), (1, "Login fails")):   # a check picks a row by its place in the table
            context.page.evaluate("""async ([g, n]) => (await window.lcPageRuntime()).runPython("import js\\nDatagrid(js.document.querySelector(\\"[data-lc-id='" + g + "']\\")).select(" + n + ")")""", [gid, n])
            assert t in _picked(context, gid), (v, n, _picked(context, gid))
    step_vp_show(context, gid, "Rows")


def _picked(context, gid):
    return context.page.evaluate("(g) => JSON.stringify(document.querySelector(g)._lcRow.current())", _g(gid))


@when('I pick the row {n:d} of "{gid}"')
def step_vp_pick(context, n, gid):
    context.page.locator(_g(gid) + " tbody tr").nth(n - 1).locator("td").last.click()
    context.page.keyboard.press("Escape")
    context.picked = _picked(context, gid)


@then('the row picked in "{gid}" is still the second')
def step_vp_still(context, gid):
    assert _picked(context, gid) == context.picked
    n = context.page.locator(_g(gid) + " .lc-dg-card.lc-dg-selected").count()
    assert n == 1, n


@when('a plain grid of "{src}" stands on the page')
def step_vp_plain(context, src):
    context.page.wait_for_selector(_g("swaps_graph"), timeout=20_000)
    context.page.evaluate("""(src) => { const h = document.createElement('div'); h.innerHTML = `<p class="datagrid" source="${src}" id="plain_swaps"><a href="#">plain</a></p>`;
      document.querySelector("[data-lc-id='swaps_graph']").before(h); window.lcScanElement(h); }""", src)


# ── 📊 a grid as a chart, ▶ play, ▥ lines (2026-12-24) ──────────────────────

def _bars(context, gid):
    return context.page.evaluate("""(g) => [...document.querySelectorAll(g + " .lc-cv-bar")].map(b =>
      b.getAttribute("aria-label").split(" — ")[0] + " " + b.getAttribute("data-value")).join(", ")""", _g(gid))


@then('the chart "{gid}" says "{want}"')
def step_cv_says(context, gid, want):
    context.page.wait_for_selector(_g(gid) + " .lc-cv-bar", timeout=20_000)
    context.page.wait_for_timeout(300)
    assert _bars(context, gid) == want, _bars(context, gid)


@when('I tap the bar "{name}" of "{gid}"')
def step_cv_tap(context, name, gid):
    context.page.locator(_g(gid) + f" .lc-cv-bar[data-bar='v:{name}']").click()


@then('under "{gid}" stand the rows "{names}"')
def step_cv_rows(context, gid, names):
    got = context.page.evaluate("(g) => [...document.querySelectorAll(g + ' .lc-dg-gitem')].filter(x => x.offsetHeight).map(x => x.querySelector('b').textContent).join(', ')", _g(gid))
    assert got == names, got


@then('"{gid}" is drawn as a line')
def step_cv_line(context, gid):
    d = context.page.evaluate("(g) => { const p = document.querySelector(g + ' .lc-dg-cview path'); return p ? p.getAttribute('d') : ''; }", _g(gid))
    assert d.count("L") == 8 and context.page.locator(_g(gid) + " rect.lc-cv-mark").count() == 0, d


@when('"{gid}" has no play button, its rows hold no date')
def step_play_none(context, gid):
    context.page.wait_for_selector(_g(gid) + " .lc-dg-viewbtn", timeout=20_000)
    assert context.page.locator(_g(gid) + " .lc-dg-playbtn").count() == 0


@when('I play "{gid}" up to "{day}"')
def step_play(context, gid, day):
    context.page.keyboard.press("Escape")
    context.page.evaluate("() => { window.lcChartPlayScale = 3; }")
    b = context.page.locator(_g(gid) + " .lc-dg-playbtn")
    b.scroll_into_view_if_needed()
    b.click()
    context.page.wait_for_function("([g, d]) => document.querySelector(g + ' .lc-dg-playbtn').textContent === '■ ' + d", arg=[_g(gid), day], timeout=30_000)


@when('I stop "{gid}"')
def step_play_stop(context, gid):
    context.page.locator(_g(gid) + " .lc-dg-playbtn").click()
    assert context.page.locator(_g(gid) + " .lc-dg-playbtn").inner_text() == "▶"


@then('a check still counts {n:d} rows in "{gid}"')
def step_play_check(context, n, gid):
    got = _read(context, gid)
    assert got.startswith(f"[{n}, "), got


def _in_sight(context, gid, sel):
    return context.page.evaluate("""([g, s]) => [...document.querySelectorAll(g + " " + s)].filter(x => { const c = getComputedStyle(x);
      return c.visibility === "visible" && c.display !== "none"; }).length""", [_g(gid), sel])


@then('{n:d} rows are in sight in "{gid}"')
def step_play_rows(context, n, gid):
    assert _in_sight(context, gid, "tbody tr") == n, _in_sight(context, gid, "tbody tr")


@then('the graph "{gid}" shows the arrows "{arrows}" and not the node "{name}"')
def step_play_graph(context, gid, arrows, name):
    got = context.page.evaluate("""(g) => { const e = document.querySelector(g + " .lc-dg-graph"), nm = {};
      const seen = x => getComputedStyle(x).visibility === "visible";
      const nodes = [...e.querySelectorAll(".lc-sm-node")].filter(seen).map(n => n.querySelector(".lc-sm-label").textContent);
      const links = [...e.querySelectorAll(".lc-sm-link")], nums = [...e.querySelectorAll(".lc-sm-num")];
      return { nodes, arrows: links.map((l, i) => [l, nums[i]]).filter(p => seen(p[0])).map(p => p[0].dataset.from.slice(2) + ">" + p[0].dataset.to.slice(2) + " " + p[1].textContent) }; }""", _g(gid))
    assert sorted(got["arrows"]) == sorted(a.strip() for a in arrows.split(",")), got
    assert name not in got["nodes"] and "dev" in got["nodes"], got


@when("the tickets get a day each")
def step_dated(context):
    context.page.evaluate("""() => { const T = window.lcDatasets.Ticket.map((r, i) => Object.assign({}, r, { day: "2026-12-0" + (i + 1) }));
      window.lcModels.TicketDated = JSON.parse(JSON.stringify(window.lcModels.Ticket)); const m = window.lcModels.TicketDated;
      m.src = ""; m.fields.day = { t: "str" }; if (m.order) m.order.push("day");
      window.lcSetDataset("TicketDated", T);
      const h = document.createElement("div"); h.innerHTML = `<p class="datagrid" source="TicketDated" id="tickets_dated"><a href="#">dated</a></p>`;
      document.querySelector("[data-lc-id=tickets_locked]").before(h); window.lcScanElement(h); }""")
    context.page.wait_for_selector(_g("tickets_dated") + " .lc-dg-playbtn", timeout=15_000)


@then('{n:d} cards are in sight in "{gid}", and its heads count {k:d}')
def step_play_cards(context, n, gid, k):
    heads = context.page.evaluate("(g) => [...document.querySelectorAll(g + ' .lc-dg-col .lc-dg-col-n, ' + g + ' .lc-dg-mx thead .lc-dg-col-n')].reduce((a, b) => a + (+b.textContent), 0)", _g(gid))
    assert (_in_sight(context, gid, ".lc-dg-card"), heads) == (n, k), (_in_sight(context, gid, ".lc-dg-card"), heads)


@then('the play of "{gid}" goes on in the new view')
def step_play_on(context, gid):
    assert context.page.locator(_g(gid) + " .lc-dg-mx").count() == 1
    assert context.page.locator(_g(gid) + " .lc-dg-playbtn").inner_text().startswith("■")
    assert _in_sight(context, gid, ".lc-dg-card") in (2, 3)


@when('the play of "{gid}" ends')
def step_play_end(context, gid):
    context.page.wait_for_selector(_g(gid) + "[data-play='played']", timeout=30_000)


@when("I am on a narrow screen")
def step_narrow(context):
    context.page.set_viewport_size({"width": 390, "height": 800})
    context.page.wait_for_timeout(400)


@then('the layer "{v}" of "{gid}" is {n:d} card high')
@then('the layer "{v}" of "{gid}" is {n:d} cards high')
def step_layer(context, v, gid, n):
    tops = context.page.evaluate("([g, v]) => new Set([...document.querySelectorAll(g + ' .lc-dg-col[data-val=\"' + v + '\"] .lc-dg-card')].map(c => Math.round(c.getBoundingClientRect().top))).size", [_g(gid), v])
    assert tops == n, tops


@when('I type "{text}" in the first ticket of "{gid}", its rows arriving again halfway')
def step_type_through(context, text, gid):
    cell = context.page.locator(_g(gid) + " tbody tr").first.locator("td.lc-dg-typed").first
    cell.dblclick()
    k = len(text) // 2
    context.page.keyboard.type(text[:k])
    context.page.evaluate("() => window.lcSetDataset('Ticket', window.lcDatasets.Ticket.map(r => Object.assign({}, r)))")
    context.page.wait_for_timeout(400)
    context.page.keyboard.type(text[k:])
    context.page.keyboard.press("Enter")
    context.page.wait_for_timeout(600)


@then('the first ticket of the list is "{text}"')
def step_type_kept(context, text):
    got = context.page.evaluate("() => window.lcDatasets.Ticket[0].ticket")
    assert got == text, got


@then('the heading "{name}" is in sight and lit in the outline')
def step_ol_heading(context, name):
    context.page.wait_for_function("""(n) => { const h = [...document.querySelectorAll('main h2')].find(x => x.textContent.includes(n)), r = h.getBoundingClientRect();
      const lit = document.querySelector('.lc-outline [aria-current]');
      return r.top >= 40 && r.top < innerHeight * .9 && lit && lit.querySelector('.lc-ol-name').textContent === n; }""", arg=name, timeout=10_000)


_TALL = """(gid) => { const g = document.querySelector(`[data-lc-id='${gid}']`);
  const boxes = [...g.querySelectorAll('.lc-dg-mxbox, .lc-dg-stack')], b = (boxes.length ? boxes : [...g.querySelectorAll('.lc-dg-col-body')]);
  return { h: Math.max(...b.map(x => x.getBoundingClientRect().height)), more: Math.max(...b.map(x => x.scrollHeight - x.clientHeight)) }; }"""


@when('the list "{cls}" is {n:d} times longer')
def step_longer(context, cls, n):
    context.page.wait_for_function("c => (window.lcDatasets || {})[c] && window.lcDatasets[c].length", arg=cls, timeout=30_000)
    context.page.evaluate("""([c, n]) => { const r = window.lcDatasets[c]; let out = [];
      for (let k = 0; k < n; k++) out = out.concat(r.map(x => Object.assign({}, x, k ? { obj: x.obj + '_' + k } : {})));
      window.lcSetDataset(c, out); }""", [cls, n])
    context.page.wait_for_timeout(500)


@when('the list "{cls}" is drawn again')
def step_again(context, cls):
    context.page.evaluate("c => window.lcSetDataset(c, window.lcDatasets[c].map(x => Object.assign({}, x)))", cls)
    context.page.wait_for_timeout(500)


@when('I drag the handle under "{gid}" up by {px:d} pixels')
def step_handle_up(context, gid, px):
    context.tall = context.page.evaluate(_TALL, gid)["h"]
    grip = context.page.locator("[data-lc-id='%s'] .lc-dg-vgrip" % gid)
    grip.evaluate("e => e.scrollIntoView({ block: 'end' })")
    context.page.wait_for_timeout(300)
    b = grip.bounding_box()
    x, y, m = b["x"] + b["width"] / 2, b["y"] + b["height"] / 2, context.page.mouse
    m.move(x, y)
    m.down()
    m.move(x, y - px, steps=6)
    m.up()


@then('"{gid}" is shorter, what it no longer shows is one scroll away')
def step_shorter(context, gid):
    got = context.page.evaluate(_TALL, gid)
    assert got["h"] < context.tall - 20 and got["more"] > 10, (context.tall, got)


@when('I double-click the handle under "{gid}"')
def step_handle_back(context, gid):
    context.page.locator("[data-lc-id='%s'] .lc-dg-vgrip" % gid).dblclick()


@then('"{gid}" is as tall as it was')
def step_as_tall(context, gid):
    got = context.page.evaluate(_TALL, gid)
    assert abs(got["h"] - context.tall) < 3, (context.tall, got)


@then("the page is no wider than the screen, and no word of code of {n:d} letters or fewer is cut in its tables")
def step_phone_fits(context, n):
    context.page.wait_for_timeout(1500)
    got = context.page.evaluate("""(n) => ({ page: document.documentElement.scrollWidth, screen: document.documentElement.clientWidth,
      cut: [...document.querySelectorAll('main table:not([class]) td > code')].filter(c => /^[\\w.#-]+$/.test(c.textContent) && c.textContent.length <= n && c.getClientRects().length > 1).map(c => c.textContent) })""", n)
    assert got["page"] <= got["screen"] + 1 and not got["cut"], got


_ACT = "([g, w]) => window.lcVerbs.act('view', document.querySelector(`[data-lc-id='${g}']`), w)"


@when('Doc shows "{gid}" as "{spec}"')
def step_doc_view(context, gid, spec):
    context.page.wait_for_function("g => (document.querySelector(`[data-lc-id='${g}']`) || {})._lcViews", arg=gid, timeout=30_000)
    assert context.page.evaluate(_ACT, [gid, spec]), spec


@then('Doc cannot show "{gid}" as "{a}" or "{b}"')
def step_doc_view_no(context, gid, a, b):
    assert [context.page.evaluate(_ACT, [gid, x]) for x in (a, b)] == [False, False]


@then('"{gid}" is seen as "{view}", from "{a}" to "{b}"')
@then('"{gid}" is seen as "{view}", from "" to ""')
def step_seen_as(context, gid, view, a="", b=""):
    context.page.wait_for_function("g => (document.querySelector(`[data-lc-id='${g}']`) || {})._lcViews", arg=gid, timeout=30_000)
    got = context.page.evaluate("g => { const V = document.querySelector(`[data-lc-id='${g}']`)._lcViews; return [V.now, V.G ? V.G.from : '', V.G ? V.G.to : '']; }", gid)
    assert got == [view, a, b], got


_DRAWN = """(gid) => { const g = document.querySelector(`[data-lc-id='${gid}']`);
  const d = g && (g.querySelector('.lc-dg-graph svg') || g.querySelector('.lc-dg-cview svg') || g.querySelector('.lc-dg-cview'));
  return d ? d.getBoundingClientRect().height : -1; }"""


@when('I drag the handle under the drawing of "{gid}" down by {px:d} pixels')
def step_drawing_down(context, gid, px):
    context.page.wait_for_function("g => (" + _DRAWN + ")(g) > 50", arg=gid, timeout=20_000)
    context.drawn = context.page.evaluate(_DRAWN, gid)
    grip = context.page.locator("[data-lc-id='%s'] .lc-dg-vgrip" % gid)
    grip.evaluate("e => e.scrollIntoView({ block: 'center' })")
    context.page.wait_for_timeout(300)
    b = grip.bounding_box()
    x, y, m = b["x"] + b["width"] / 2, b["y"] + b["height"] / 2, context.page.mouse
    m.move(x, y)
    m.down()
    m.move(x, y + px, steps=6)
    m.up()
    context.page.wait_for_timeout(400)


@then('the drawing of "{gid}" is at least {px:d} pixels taller')
def step_drawing_taller(context, gid, px):
    got = context.page.evaluate(_DRAWN, gid)
    assert got >= context.drawn + px, (context.drawn, got)


@then('the drawing of "{gid}" is as tall as it was')
def step_drawing_back(context, gid):
    context.page.wait_for_timeout(400)
    got = context.page.evaluate(_DRAWN, gid)
    assert abs(got - context.drawn) < 4, (context.drawn, got)


@then("every MicroPython the page names is the same fixed version")
def step_one_fixed_python(context):
    found = set(re.findall(r"micropython-webassembly-pyscript@([^/\"'`\s]*)", context.page.content()))
    assert len(found) == 1, "the page names %s" % (sorted(found) or "no MicroPython")
    assert re.match(r"^\d+\.\d+\.\d+", next(iter(found))), "not a fixed version: %s" % found


# 🗺️ a grid as a map (2026-12-26) ────────────────────────────────────
def _pins(context, gid):
    context.page.wait_for_selector(_g(gid) + " .lc-map-pin", state="attached", timeout=20_000)
    return context.page.evaluate("(g) => [...document.querySelectorAll(g + ' .lc-map-pin')].filter(p => getComputedStyle(p).display !== 'none').map(p => p.lastChild.textContent)", _g(gid))


@then('the map of "{gid}" has the pins "{names}"')
def step_gm_pins(context, gid, names):
    got = _pins(context, gid)
    assert sorted(got) == sorted([x.strip() for x in names.split("|")] if "|" in names else _split(names)), got


@then('"{gid}" maps the pins "{names}" and says "{head}" and "{note}"')
def step_gm_says(context, gid, names, head, note):
    step_gm_pins(context, gid, names)
    said = context.page.evaluate("(g) => ['.lc-dg-gcap', '.lc-dg-gnote'].map(s => document.querySelector(g + ' ' + s).textContent)", _g(gid))
    assert said == [head, note], said


@then('every pin of "{gid}" stands inside its map')
def step_gm_inside(context, gid):
    out = context.page.evaluate("""(g) => { const m = document.querySelector(g + ' .lc-dg-map').getBoundingClientRect();
      const ps = [...document.querySelectorAll(g + ' .lc-map-pin')].map(p => p.getBoundingClientRect());
      const xs = ps.map(p => p.left);
      return { out: ps.filter(p => p.left < m.left || p.right > m.right || p.top < m.top || p.bottom > m.bottom).length, wide: Math.max(...xs) - Math.min(...xs) }; }""", _g(gid))
    assert out["out"] == 0 and out["wide"] > 150, out


@when('I tap the pin "{name}" of "{gid}"')
def step_gm_tap(context, name, gid):
    p = context.page.locator(_g(gid) + " .lc-map-pin", has=context.page.get_by_text(name, exact=True))
    p.scroll_into_view_if_needed()
    p.click()


@then('on a phone the name of the lit pin of "{gid}" is not cut')
def step_gm_phone(context, gid):
    context.page.set_viewport_size({"width": 390, "height": 800})
    context.page.wait_for_timeout(1000)
    ok = context.page.evaluate("(g) => { const m = document.querySelector(g + ' .lc-dg-map').getBoundingClientRect(), s = document.querySelector(g + ' .lc-map-pin[aria-pressed=true] span').getBoundingClientRect(); return s.width > 0 && s.left >= m.left && s.right <= m.right; }", _g(gid))
    assert ok


@then('the lit pin of "{gid}" is "{name}"')
def step_gm_lit(context, gid, name):
    _pins(context, gid)
    got = context.page.evaluate("(g) => [...document.querySelectorAll(g + ' .lc-map-pin[aria-pressed=true]')].map(p => p.lastChild.textContent)", _g(gid))
    assert got == [name], got


@when("a grid of stops stands on the page, two at one spot and one nowhere")
def step_gm_stops(context):
    context.page.evaluate("""() => {
      window.lcDatasets.stops = [
        { stop: "Library", Latitude: "43.0389", Longitude: "-87.9065" }, { stop: "Cafe", Latitude: "43.0389", Longitude: "-87.9065" },
        { stop: "Harbor", Latitude: "43.0300", Longitude: "-87.8950" }, { stop: "Online", Latitude: "", Longitude: "" }];
      const h = document.createElement('div'); h.innerHTML = '<p class="datagrid" source="stops" id="plain_stops"><a href="#">stops</a></p>';
      document.querySelector("[data-lc-id='ballparks_map']").before(h); window.lcScanElement(h); }""")
    context.page.wait_for_selector(_g("plain_stops") + " .lc-dg-viewbtn", timeout=10_000)


@then('"{gid}" does not offer "{view}"')
def step_gm_not(context, gid, view):
    step_vp_open(context, gid)
    names = context.page.locator(_VP + " .lc-dg-vrow").inner_text()
    context.page.keyboard.press("Escape")
    assert view not in names, names


@then('"{gid}" says "{a}" and "{b}"')
def step_gm_says(context, gid, a, b):
    t = context.page.locator(_g(gid)).inner_text()
    assert a in t and b in t, t


@given("the list of places cannot be reached")
def step_gm_noplaces(context):
    context.page.route("**/assets/places.txt", lambda r: r.abort())


@then('"{gid}" is a table and says "{words}"')
def step_gm_table(context, gid, words):
    context.page.wait_for_function("([g, w]) => (document.querySelector(g) || {}).textContent?.includes(w)", arg=[_g(gid), words], timeout=20_000)
    assert context.page.locator(_g(gid) + " tbody tr").count() == 6


@given("the map engine cannot be reached")
def step_gm_down(context):
    context.page.route("**/maplibre-gl@*/dist/maplibre-gl.js", lambda r: r.abort())


@then('"{gid}" says the map cannot be drawn, and lists its {n:d} rows')
def step_gm_failed(context, gid, n):
    context.page.wait_for_function("(g) => (document.querySelector(g + ' .lc-dg-map') || {}).textContent?.includes('cannot be drawn')", arg=_g(gid), timeout=20_000)
    assert _in_sight(context, gid, ".lc-dg-gitem") == n


# 📅 a grid as a calendar (2026-12-27) ───────────────────────────────
@given('today is "{day}"')
def step_cal_today(context, day):
    y, m, d = [int(x) for x in day.split("-")]
    context.page.clock.set_fixed_time(datetime.datetime(y, m, d, 18, 0, tzinfo=datetime.timezone.utc))


def _cal(context, gid):
    context.page.wait_for_selector(_g(gid) + " .lc-dg-cchip", state="attached", timeout=20_000)
    return context.page.evaluate("""(g) => [...document.querySelectorAll(g + ' .lc-dg-cday')].map(d =>
      [d.querySelector('.lc-dg-cdn')?.textContent, [...d.querySelectorAll('.lc-dg-cchip, .lc-dg-cmore')].map(b => b.textContent).join(', ')]).filter(x => x[1]).map(x => x.join(': ')).join(' | ')""", _g(gid))


@then('the calendar "{gid}" shows "{month}" with "{days}"')
def step_cal_month(context, gid, month, days):
    got = _cal(context, gid)
    head = context.page.locator(_g(gid) + " .lc-dg-cnav b").inner_text()
    assert (head, got) == (month, days), (head, got)


@then('the week "{gid}" shows "{days}"')
def step_cal_week(context, gid, days):
    got = _cal(context, gid)
    want, _, note = days.partition('" and says "')
    assert got == want, got
    assert context.page.locator(_g(gid) + " .lc-dg-cday").count() == 7
    if note:
        said = context.page.locator(_g(gid) + " .lc-dg-gnote").inner_text()
        assert said == note, said


@when('in the calendar "{gid}" I press "{name}"')
def step_cal_press(context, name, gid):
    box = context.page.locator(_g(gid) + " .lc-dg-cal")
    context.cal_tall = box.evaluate("b => b.offsetHeight")
    context.page.locator(_g(gid)).get_by_role("button", name=name, exact=True).first.click()


@then('"{gid}" is as tall as it was in March')
def step_cal_tall(context, gid):
    now = context.page.locator(_g(gid) + " .lc-dg-cal").evaluate("b => b.offsetHeight")
    assert now == context.cal_tall, (now, context.cal_tall)


@when('I pick the row after in "{gid}"')
def step_cal_next(context, gid):
    context.page.evaluate("(g) => { document.querySelector(g)._lcRow.next(); }", _g(gid))


@then('the day picked in "{gid}" is "{words}"')
def step_cal_day(context, gid, words):
    got = context.page.locator(_g(gid) + " .lc-dg-ghead").inner_text()
    assert got == words, got


@then('the days of "{gid}" show dots, not names')
def step_cal_dots(context, gid):
    assert _in_sight(context, gid, ".lc-dg-cchip") == 0 and _in_sight(context, gid, ".lc-dg-cdots") == 1


@when('I tap the day "{day}" of "{gid}"')
def step_cal_tap(context, day, gid):
    context.page.locator(_g(gid) + f" .lc-dg-cday[data-day='{day}']").click()


@when('a grid of offers stands on the page, one of them "any evening"')
def step_cal_offers(context):
    context.page.evaluate("""() => {
      window.lcDatasets.offers = [{ what: "Guitar", when: "Wed 7 pm" }, { what: "Bike repair", when: "friday" }, { what: "Babysitting", when: "any evening" }];
      const h = document.createElement('div'); h.innerHTML = '<p class="datagrid" source="offers" id="plain_offers"><a href="#">offers</a></p>';
      document.querySelector("[data-lc-id='my_week_cal']").before(h); window.lcScanElement(h); }""")
    context.page.wait_for_selector(_g("plain_offers") + " .lc-dg-viewbtn", timeout=10_000)


@when('a grid of calls stands on the page, for "{zones}"')
def step_cal_calls(context, zones):
    context.page.evaluate("""(z) => {
      const old = document.getElementById('calls_here'); if (old) old.remove();
      window.lcDatasets.calls = [{ what: "Before", at: "2027-03-11 10:00" }, { what: "Between", at: "2027-03-15T15:00:00Z" }, { what: "Fair", at: "2027-03-28" }, { what: "Late", at: "2027-03-31 20:00" }];
      const h = document.createElement('div'); h.id = 'calls_here'; h.innerHTML = '<p class="datagrid" source="calls" view="calendar" id="plain_calls" timezones="' + z + '"><a href="#">calls</a></p>';
      document.querySelector("[data-lc-id='my_week_cal']").before(h); window.lcScanElement(h); }""", zones)
    context.page.wait_for_selector(_g("plain_calls") + " .lc-dg-cal", timeout=10_000)


@then('the hours under "{gid}" read "{words}"')
def step_cal_hours(context, gid, words):
    got = context.page.locator(_g(gid) + " .lc-dg-gitem:visible small").first.inner_text()
    assert got == words, got


@then('"{gid}" warns that "{zone}" is no time zone')
def step_cal_odd(context, gid, zone):
    said = context.page.locator(_g(gid) + " .lc-dg-gnote").inner_text()
    assert f'"{zone}" is no time zone' in said, said


def _form_says(context, g, first, where):
    context.page.wait_for_function("""([g, first, where]) => { const x = document.querySelector(g);
      return x && x.querySelector('.lc-dg-cnav b').textContent === where && (x.querySelector('.lc-form-body') || {textContent: ''}).textContent.includes(first); }""",
                                   arg=[g, first, where], timeout=20_000)


@then('the form of "{gid}" shows "{first}", "{where}"')
def step_form_shows(context, gid, first, where):
    _form_says(context, _g(gid), first, where)


@when('in "{gid}" I go to the row {way}')
def step_form_go(context, gid, way):
    context.page.locator(_g(gid) + " [aria-label='the row %s']" % way).click(force=True)   # at an end it is off, and does nothing


@when("a grid with no name shows a bare list as a form")
def step_form_bare(context):
    context.page.evaluate("""() => {
      window.lcDatasets.calls = ["Before", "Between", "Fair", "Late"].map((w, i) => ({ what: w, minutes: 10 * i }));
      const h = document.createElement('div'); h.id = 'bare_here'; h.innerHTML = '<p class="datagrid" source="calls" view="form"></p>';
      document.querySelector("[data-lc-id='ballparks_form']").before(h); window.lcScanElement(h); }""")


@then('the form of the grid with no name shows "{first}", "{where}"')
def step_form_bare_shows(context, first, where):
    _form_says(context, "#bare_here .lc-datagrid", first, where)


@then('going to the row after shows "{first}" there')
def step_form_bare_next(context, first):
    context.page.locator("#bare_here [data-step='1']").click()
    _form_says(context, "#bare_here .lc-datagrid", first, "2 of 4")


@when('I pause the show of "{gid}" and slide it to {n:d}')
def step_show_slide(context, gid, n):
    bar = context.page.locator(_g(gid) + " .lc-dg-pbar")
    bar.locator("button").first.click()
    bar.locator("input").fill(str(n - 1))


@then('the show of "{gid}" holds there, and its pace goes to "{pace}"')
def step_show_holds(context, gid, pace):
    bar, b = context.page.locator(_g(gid) + " .lc-dg-pbar"), context.page.locator(_g(gid) + " .lc-dg-playbtn")
    was = b.inner_text()
    assert bar.locator("button").first.get_attribute("aria-label") == "go on"
    bar.locator("[aria-label^=pace]").click()
    assert bar.locator("[aria-label^=pace]").inner_text() == pace
    context.page.wait_for_timeout(600)
    assert b.inner_text() == was, (was, b.inner_text())


@then('the show of "{gid}" has put its bar away')
def step_show_away(context, gid):
    assert context.page.locator(_g(gid) + " .lc-dg-pbar").count() == 0


@given("the old maps answer with a small style")
def step_old_maps(context):
    """both ways of writing a filter, as the real style has them: one badly dated and the map refuses the whole of it"""
    style = {"version": 8, "sources": {"ohm": {"type": "vector", "tiles": ["https://vtiles.openhistoricalmap.org/maps/ohm/{z}/{x}/{y}.pbf"]}}, "layers": [
        {"id": "bg", "type": "background", "paint": {"background-color": "#f8f4ec"}},
        {"id": "roads", "type": "line", "source": "ohm", "source-layer": "transport_lines", "filter": ["all", ["==", ["get", "type"], "primary"], ["has", "name"]]},
        {"id": "works", "type": "line", "source": "ohm", "source-layer": "transport_lines", "filter": ["all", ["==", "type", "subway"], ["in", "state", "on", "off"], ["!has", "gone"]]},
        {"id": "water", "type": "fill", "source": "ohm", "source-layer": "water_areas"}]}
    context.page.route("**/map-styles/main/main.json", lambda r: r.fulfill(json=style, headers={"access-control-allow-origin": "*"}))
    context.page.route("**/vtiles.openhistoricalmap.org/**", lambda r: r.fulfill(status=204, body="", headers={"access-control-allow-origin": "*"}))


@then('the map of "{gid}" is in "{year}", and offers "{years}"')
def step_map_year(context, gid, year, years):
    context.page.locator(_g(gid)).scroll_into_view_if_needed()
    context.page.wait_for_function("([g, y]) => (document.querySelector(g + ' .lc-dg-map') || document.body).getAttribute('data-year') === y", arg=[_g(gid), year], timeout=20_000)
    got = context.page.locator(_g(gid) + " .lc-map-years button").all_inner_texts()
    assert ", ".join(got) == years, got


@when('I pick the year "{year}" on the map of "{gid}"')
def step_map_pick_year(context, year, gid):
    context.page.locator(_g(gid) + " .lc-map-years button", has_text=year).click()


@then('{n:d} rows of "{gid}" travelled, and none stays in the air')
def step_morphed(context, n, gid):
    context.page.wait_for_selector(_g(gid) + "[data-morph='%d']" % n, timeout=5_000)
    context.page.wait_for_function("() => !document.querySelector('.lc-dg-ghost')", timeout=5_000)
    context.page.evaluate("g => document.querySelector(g).removeAttribute('data-morph')", _g(gid))


@when("I ask for less motion")
def step_less_motion(context):
    context.page.emulate_media(reduced_motion="reduce")


@then('no row of "{gid}" travelled this time')
def step_not_morphed(context, gid):
    context.page.wait_for_selector(_g(gid) + " .lc-dg-cal", timeout=5_000)
    assert context.page.locator(_g(gid)).get_attribute("data-morph") is None


@when('the whole of "{gid}" is in sight')
def step_whole_in_sight(context, gid):   # only rows in sight travel
    context.page.set_viewport_size({"width": 1280, "height": 1600})
    context.page.evaluate("g => document.querySelector(g).scrollIntoView({ block: 'center' })", _g(gid))


@given("the pictures of the walk are small ones of ours")
def step_walk_pictures(context):   # never Wikimedia's servers from a test
    svg = "<svg xmlns='http://www.w3.org/2000/svg' width='960' height='640'><rect width='960' height='640' fill='#94a3b8'/></svg>"
    context.page.route("**/upload.wikimedia.org/**", lambda r: r.fulfill(content_type="image/svg+xml", body=svg))


@when('I start the immersive walk of "{gid}"')
def step_walk_start(context, gid):
    context.page.evaluate("() => { window.lcChartPlayScale = 3; }")
    b = context.page.locator(_g(gid) + " .lc-dg-playbtn")
    b.scroll_into_view_if_needed()
    context.page.wait_for_selector(_g(gid) + " .lc-map-pin", timeout=30_000)
    b.click()


@then('the walk "{gid}" fills the screen and tells "{title}", "{when}", "{credit}"')
def step_walk_tells(context, gid, title, when, credit):
    context.page.wait_for_function("([g, t]) => { const h = document.querySelector(g + ' .lc-dg-story h3'); return h && h.textContent === t; }", arg=[_g(gid), title], timeout=10_000)
    got = context.page.evaluate("""(g) => { const e = document.querySelector(g), r = e.getBoundingClientRect(), s = e.querySelector('.lc-dg-story'), im = s.querySelector('img');
      const top = document.elementFromPoint(20, innerHeight / 3);
      return { full: r.left === 0 && r.top === 0 && r.width === innerWidth && r.height === innerHeight, onTop: e.contains(top), when: s.querySelector('time').textContent, credit: s.querySelector('figcaption').textContent, img: !!im }; }""", _g(gid))
    assert got["full"] and got["onTop"] and got["img"], got
    assert got["when"] == when and credit in got["credit"], got


@then('the map of "{gid}" is tilted, its place not under the card')
def step_walk_tilted(context, gid):
    context.page.wait_for_function("""(g) => { const e = document.querySelector(g), pin = e.querySelector(".lc-map-pin[aria-pressed='true']"), card = e.querySelector('.lc-dg-story').getBoundingClientRect(), n = e.querySelector('.maplibregl-ctrl-compass .maplibregl-ctrl-icon');
      const p = pin.getBoundingClientRect(); return p.left > 0 && p.right < card.left && p.top > 0 && p.bottom < innerHeight && /rotateX\\((5|6)\\d/.test(n.style.transform); }""", arg=_g(gid), timeout=20_000)


@when('I press the key "{key}" in the walk')
def step_walk_key(context, key):
    context.page.keyboard.press(key)


@then('its note has "{words}" in bold')
def step_walk_bold(context, words):
    expect(context.page.locator(".lc-dg-story strong")).to_have_text(words, timeout=15_000)


@when('I swipe the card of "{gid}" to the next stop')
def step_walk_swipe(context, gid):
    b = context.page.locator(_g(gid) + " .lc-dg-story h3").bounding_box()
    context.page.mouse.move(b["x"] + 150, b["y"] + 5)
    context.page.mouse.down()
    context.page.mouse.move(b["x"] + 20, b["y"] + 8, steps=4)
    context.page.mouse.up()


@then('the walk "{gid}" is back in its page, on "{title}"')
def step_walk_back(context, gid, title):
    got = context.page.evaluate("""(g) => { const e = document.querySelector(g), r = e.getBoundingClientRect(); return { wide: r.width === innerWidth && r.top === 0, story: !!document.querySelector('.lc-dg-story'), pop: e.hasAttribute('popover'),
      scroll: document.documentElement.style.overflow, row: e.querySelector('.lc-dg-gitem:not([hidden]) b').textContent }; }""", _g(gid))
    assert got == {"wide": False, "story": False, "pop": False, "scroll": "", "row": title}, got
    context.page.wait_for_function("(g) => document.activeElement === document.querySelector(g + ' .lc-dg-playbtn')", arg=_g(gid), timeout=5_000)


@then('the card of "{gid}" lies at the bottom, the map in sight above it')
def step_walk_phone(context, gid):
    context.page.wait_for_function("""(g) => { const e = document.querySelector(g), s = e.querySelector('.lc-dg-story'); if (!s) return false; const c = s.getBoundingClientRect(), b = e.querySelector('.lc-dg-pbar').getBoundingClientRect(), p = e.querySelector(".lc-map-pin[aria-pressed='true']").getBoundingClientRect();
      return c.top > innerHeight * .35 && c.bottom <= b.top + 1 && b.bottom <= innerHeight + 1 && p.bottom < c.top && p.top > 0 && document.documentElement.scrollWidth <= innerWidth; }""", arg=_g(gid), timeout=20_000)


@when('the walk of "{gid}" reaches its end')
def step_walk_end(context, gid):
    context.page.evaluate("() => { window.lcChartPlayScale = 0.04; }")
    context.page.wait_for_selector(_g(gid) + "[data-play='played']", timeout=20_000)


@then('"{title}" shows its old picture over the map of "{gid}", clear of the card, both credited')
def step_pair_there(context, title, gid):
    context.page.wait_for_function("""([g, t]) => { const e = document.querySelector(g), h = e.querySelector('.lc-dg-story h3'), p = e.querySelector('.lc-dg-thennow.lc-dg-seen'); if (!h || h.textContent !== t || !p) return false;
      const b = p.getBoundingClientRect(), c = e.querySelector('.lc-dg-story').getBoundingClientRect(); return b.width > 200 && b.left >= 0 && b.right <= c.left && b.top >= 0 && getComputedStyle(p).opacity === '1' && p.lastChild.style.opacity === '1'; }""", arg=[_g(gid), title], timeout=20_000)
    expect(context.page.locator(".lc-dg-story small")).to_have_text(re.compile("Then: W. H. Sherman.*Now: Freekee"))


@then("the four points of the old picture lie on those of today's")
def step_pair_match(context):
    off = context.page.evaluate("""() => { const p = document.querySelector('.lc-dg-thennow'), at = (im, x, y) => { const m = new DOMMatrix(getComputedStyle(im).transform), q = m.transformPoint(new DOMPoint(x * im.offsetWidth / 100, y * im.offsetHeight / 100)); return [q.x / q.w, q.y / q.w]; };
      const then = [[10, 40], [90, 40], [90, 78], [10, 78]], now = [[8.7, 41.2], [90.6, 40.9], [92.8, 92.1], [6.4, 89.3]];
      return Math.max(...then.map((q, k) => { const a = at(p.lastChild, ...q), b = at(p.firstChild, ...now[k]); return Math.hypot(a[0] - b[0], a[1] - b[1]); })); }""")
    assert off < 1.5, off


@when("I slide from then to now")
def step_pair_slide(context):
    context.page.locator(".lc-dg-melt input").focus()
    context.page.keyboard.press("End")


@then('today\'s picture alone is there, and the walk "{gid}" is still at stop {k:d}')
def step_pair_now(context, gid, k):
    got = context.page.evaluate("(g) => { const p = document.querySelector('.lc-dg-thennow'); return [p.lastChild.style.opacity, p.classList.contains('lc-dg-seen'), +document.querySelector(g + ' .lc-dg-pbar input').value + 1]; }", _g(gid))
    assert got == ["0", True, k], got


@then("no picture lies over the map any more")
def step_pair_gone(context):
    expect(context.page.locator(".lc-dg-thennow")).to_have_count(0, timeout=10_000)


@when('the show of "{gid}" goes on from stop {k:d}')
def step_pair_go_on(context, gid, k):
    context.page.evaluate("() => { window.lcChartPlayScale = 0.5; }")
    at = context.page.locator(_g(gid) + " .lc-dg-pbar input")
    at.evaluate("(x, k) => { x.value = k; x.dispatchEvent(new Event('input', { bubbles: true })); }", k - 1)
    context.page.locator(_g(gid) + " .lc-dg-pbar button").first.click()


@then('the picture melts by itself, then the walk flies on to "{title}"')
def step_pair_melts(context, title):
    context.page.wait_for_function("() => { const p = document.querySelector('.lc-dg-thennow.lc-dg-seen'), o = p && +p.lastChild.style.opacity; return p && o > 0.05 && o < 0.95; }", timeout=20_000, polling=50)
    context.page.wait_for_function("(t) => { const h = document.querySelector('.lc-dg-story h3'); return h && h.textContent === t && !document.querySelector('.lc-dg-thennow'); }", arg=title, timeout=20_000)


# ── an example's fence outlasts the fences it shows (2026-12-27) ────────────
@then("every example that holds a block is fenced longer than that block")
def step_fences_nest(context):
    import glob, os, re
    docs = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "docs")
    bad, seen = [], 0
    for path in sorted(glob.glob(os.path.join(docs, "**", "*.md"), recursive=True)):
        rel = os.path.relpath(path, docs)
        if rel.split(os.sep)[0].startswith("_"):
            continue
        seen += 1
        opened = None                       # (fence, line)
        for i, line in enumerate(open(path, encoding="utf-8"), 1):
            m = re.match(r"^(`{3,}|~{3,})\s*(\S*)", line)
            if not m:
                continue
            fence, info = m.groups()
            if opened is None:
                opened = (fence, i)
            elif fence[0] == opened[0][0] and len(fence) >= len(opened[0]):
                if info:
                    bad.append("%s:%d opens a block inside the one of line %d" % (rel, i, opened[1]))
                opened = None if not info else opened
    assert seen > 50, "only %d pages read" % seen
    assert not bad, "\n".join(bad[:10])


@then('under "{gid}" the first row says "{words}"')
def step_gm_first_row(context, gid, words):
    t = context.page.locator(_g(gid) + " .lc-dg-gitem").first.text_content()
    assert words in t and "town_" not in t, t


def _arrows(context, gid):
    context.page.wait_for_selector(_g(gid) + " .lc-map-pin", state="attached", timeout=20_000)
    context.page.wait_for_timeout(400)
    return context.page.evaluate("(g) => [...document.querySelectorAll(g + ' .lc-map-arrows g')].map(x => x.getAttribute('aria-label'))", _g(gid))


@then('the map "{gid}" has the arrows "{arrows}"')
def step_ma_all(context, gid, arrows):
    assert sorted(_arrows(context, gid)) == sorted(x.strip() for x in arrows.split("|")), _arrows(context, gid)


@then('the map "{gid}" has the arrow "{arrow}"')
def step_ma_one(context, gid, arrow):
    assert arrow in _arrows(context, gid), _arrows(context, gid)


@then('the map "{gid}" has no arrow')
def step_ma_none(context, gid):
    assert _arrows(context, gid) == []


@when('I tap the map\'s arrow "{name}" of "{gid}"')
def step_ma_tap(context, name, gid):
    """a real click, on the line itself, where no other arrow covers it"""
    context.page.locator(_g(gid)).scroll_into_view_if_needed()
    context.page.wait_for_timeout(700)
    at = context.page.evaluate("""([g, n]) => { const a = [...document.querySelectorAll(g + ' .lc-map-arrows g')].find(x => x.getAttribute('aria-label').startsWith(n));
      const p = a.children[3], l = p.getTotalLength(), m = p.getScreenCTM();
      for (const k of [.5, .4, .6, .3, .7, .2, .8]) { const q = p.getPointAtLength(l * k).matrixTransform(m); if (a.contains(document.elementFromPoint(q.x, q.y))) return [q.x, q.y]; } }""", [_g(gid), name])
    assert at, "the arrow is covered everywhere"
    context.page.mouse.click(*at)
    context.page.wait_for_timeout(400)


@then('the calendar "{gid}" shows by the hour "{days}"')
def step_ch_shows(context, gid, days):
    context.page.wait_for_selector(_g(gid) + " .lc-dg-chours", timeout=20_000)
    context.page.wait_for_timeout(300)
    got = context.page.evaluate("""(g) => { const b = document.querySelector(g + ' .lc-dg-chours'), say = x => [...x.children].map(c => c.textContent).join(' ') || x.textContent;
      return [...b.querySelectorAll('.lc-dg-chtop > [data-day]')].map(d => [d.querySelector('b').textContent, [...d.querySelectorAll('[data-pick]')].map(x => x.textContent)
        .concat([...b.querySelector("[data-hours='" + d.dataset.day + "']").querySelectorAll('[data-pick]')].map(x => x.firstChild.textContent + ' ' + x.lastChild.textContent)).join(', ')]).filter(x => x[1]).map(x => x.join(': ')).join(' | '); }""", _g(gid))
    assert got == days, got


def _grip(context, gid, name):
    context.page.wait_for_selector(_g(gid) + " .lc-dg-cal [data-pick]", state="attached", timeout=20_000)
    el = context.page.locator(_g(gid) + " .lc-dg-cal .lc-dg-chours [data-grab], " + _g(gid) + " .lc-dg-cal .lc-dg-cday [data-grab]").filter(has_text=name).last
    context.page.locator(_g(gid)).evaluate("e => scrollTo({ top: e.getBoundingClientRect().top + scrollY - 95, behavior: 'instant' })")
    el.scroll_into_view_if_needed()
    context.page.wait_for_timeout(300)
    b = el.bounding_box()
    return b["x"] + min(20, b["width"] / 2), b["y"] + 8


def _day_at(context, gid, day):
    b = context.page.locator(_g(gid) + " .lc-dg-cday[data-day='%s']" % day).bounding_box()
    return b["x"] + b["width"] / 2, b["y"] + b["height"] / 2


def _drag(context, a, b):
    m = context.page.mouse
    m.move(*a)
    m.down()
    m.move(a[0] + 6, a[1] + 6)
    m.move(b[0], b[1], steps=5)


@when('in "{gid}" I drag "{name}" to the day "{day}"')
def step_ch_drag(context, gid, name, day):
    a = _grip(context, gid, name)
    _drag(context, a, _day_at(context, gid, day))
    context.page.mouse.up()


@when('in "{gid}" I drag "{name}" and press Escape')
def step_ch_let_go(context, gid, name):
    a = _grip(context, gid, name)
    _drag(context, a, _day_at(context, gid, "2027-03-24"))
    context.page.keyboard.press("Escape")
    context.page.mouse.up()
    context.page.wait_for_timeout(800)


@when('in "{gid}" I drag "{name}" to "{day}" at {hour:d}:00')
def step_ch_drag_hour(context, gid, name, day, hour):
    a = _grip(context, gid, name)
    r = context.page.locator(_g(gid) + " [data-hours='%s']" % day).bounding_box()
    _drag(context, a, (r["x"] + 20, r["y"] + hour * 40 + 2))
    context.page.mouse.up()


@then('in "{ds}" the "{col}" of "{name}" is "{val}"')
def step_ch_value(context, ds, col, name, val):
    """what the list itself holds, once the edit went through"""
    read = "([d, c, n]) => { const r = (window.lcDatasets[d] || []).find(x => Object.values(x).includes(n)); return r && String(r[c]); }"
    for _ in range(30):
        got = context.page.evaluate(read, [ds, col, name])
        if got == val:
            return
        context.page.wait_for_timeout(200)
    raise AssertionError(got)


@then('in "{gid}" nothing can be dragged')
def step_ch_fixed(context, gid):
    context.page.wait_for_selector(_g(gid) + " .lc-dg-cchip", state="attached", timeout=20_000)
    assert context.page.locator(_g(gid) + " [data-grab]").count() == 0


@when("an editable grid of shifts stands on the page")
def step_ch_shifts(context):
    context.page.evaluate("""() => {
      window.lcDatasets.shifts = [{ who: "Early", when: "Mon 06:00", end: "08:00" }, { who: "Late", when: "Tue 18:00", end: "22:00" }];
      const h = document.createElement('div'); h.innerHTML = '<p class="datagrid" source="shifts" view="calendar" editable="true" id="plain_shifts"><a href="#">shifts</a></p>';
      document.querySelector("[data-lc-id='my_week_cal']").before(h); window.lcScanElement(h); }""")


@given("I am on a phone with a finger")
def step_ch_phone(context):
    """touch is on before the page loads, as on a phone"""
    context.page.set_viewport_size({"width": 390, "height": 844})
    c = context.finger = context.page.context.new_cdp_session(context.page)
    c.send("Emulation.setTouchEmulationEnabled", {"enabled": True, "maxTouchPoints": 1})


@when('in "{gid}" I hold "{name}" and carry it to the day "{day}"')
def step_ch_hold(context, gid, name, day):
    """real touch events: a short press, then the finger moves"""
    context.page.wait_for_selector(_g(gid) + " .lc-dg-chours", timeout=20_000)
    _grip(context, gid, name)
    calm = """() => new Promise(ok => { let n = 0, t = performance.now(), end = t + 20000; const f = () => { const u = performance.now();
      n = u - t < 80 ? n + 1 : 0; t = u; n > 30 || u > end ? ok(n > 30) : setTimeout(f, 40); }; f(); })"""
    assert context.page.evaluate(calm), "the page never came to rest"
    a, b = _grip(context, gid, name), _day_at(context, gid, day)
    c = context.finger
    send = lambda t, p: c.send("Input.dispatchTouchEvent", {"type": t, "touchPoints": [{"x": p[0], "y": p[1]}] if p else []})
    top = context.page.evaluate("scrollY")
    send("touchStart", a)
    context.page.wait_for_timeout(550)
    for k in range(1, 7):
        send("touchMove", (a[0] + (b[0] - a[0]) * k / 6, a[1] + (b[1] - a[1]) * k / 6))
        context.page.wait_for_timeout(30)
    assert context.page.evaluate("scrollY") == top, "the page scrolled under the finger"
    send("touchEnd", None)


@then('in "{gid}" each day stands under its name')
def step_cf_under(context, gid):
    off = context.page.evaluate("""(g) => { const b = document.querySelector(g + ' .lc-dg-chours');
      return [...b.querySelectorAll('[data-hours]')].map(d => { const h = b.querySelector(".lc-dg-chtop > [data-day='" + d.dataset.hours + "']").getBoundingClientRect(), r = d.getBoundingClientRect(); return Math.max(Math.abs(h.left - r.left), Math.abs(h.right - r.right)); }); }""", _g(gid))
    assert len(off) == 7 and max(off) < 1.5, off


@when('the hours of "{gid}" are scrolled to {h:d}:{m:d}')
def step_cf_scroll(context, gid, h, m):
    context.page.evaluate("""([g, y]) => { const b = document.querySelector(g + ' .lc-dg-chours'); b.dispatchEvent(new Event('wheel')); b.scrollTop = y; }""", [_g(gid), (h + m / 60) * 40])
    context.page.wait_for_timeout(300)


def _far(context, gid):
    return context.page.evaluate("(g) => [...document.querySelectorAll(g + ' .lc-dg-cfar')].map(b => b.textContent).join(', ')", _g(gid))


@then('"{gid}" says out of sight "{far}"')
def step_cf_says(context, gid, far):
    for _ in range(20):
        got = _far(context, gid)
        if got == far:
            return
        context.page.wait_for_timeout(150)
    raise AssertionError(got)


@when('I tap "{far}" in "{gid}"')
def step_cf_tap(context, far, gid):
    context.page.locator(_g(gid) + " .lc-dg-cfar", has_text=far).first.click()
    context.page.wait_for_timeout(900)


@then('in "{gid}" the row "{name}" is in sight')
def step_cf_seen(context, gid, name):
    assert context.page.evaluate("""([g, n]) => { const b = document.querySelector(g + ' .lc-dg-chours'), e = [...b.querySelectorAll('.lc-dg-cev')].find(x => x.textContent.includes(n)).getBoundingClientRect(), r = b.getBoundingClientRect(), t = b.querySelector('.lc-dg-chtop').getBoundingClientRect().bottom;
      return e.top >= t && e.bottom <= r.bottom; }""", [_g(gid), name])
