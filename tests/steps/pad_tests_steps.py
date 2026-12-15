"""The pad's 🧪 Tests view, its ✏️ Rename and ✂️ Extract method, and the 💬 chat list
(Michel, 2026-12-14, for Agility module 01)."""
import re
from behave import when, then
from playwright.sync_api import expect


def _root(context, rid):
    return context.page.locator("#lc-pyrun-" + rid)


@when('I set the code of the runner "{rid}" to replace "{old}" with "{new}"')
def step_pad_patch(context, rid, old, new):
    old, new = (x.replace("\\n", "\n").replace('\\"', '"') for x in (old, new))
    ta = _root(context, rid).locator(".lc-pyrun-code")
    ta.wait_for(state="attached", timeout=30_000)
    code = ta.input_value()
    assert old in code, "%r not in %s" % (old, rid)
    ta.evaluate("(el, v) => { el.value = v; el.dispatchEvent(new Event('input', {bubbles: true})); }", code.replace(old, new))


@when('I run the runner "{rid}"')
def step_pad_run(context, rid):
    root = _root(context, rid)
    root.scroll_into_view_if_needed()
    root.locator(".lc-pyrun-run").first.click()
    expect(root.locator(".lc-pyrun-status")).not_to_have_text(re.compile(r"loading|running"), timeout=60_000)
    context.page.wait_for_timeout(300)


@then('the runner "{rid}" shows its tests tab saying "{text}"')
def step_pad_tests_tab(context, rid, text):
    root = _root(context, rid)
    expect(root.locator(".lc-pyrun-ut-body")).to_be_visible(timeout=30_000)
    expect(root.locator(".lc-pyrun-ut-sum")).to_contain_text(text)
    expect(root.locator(".lc-pyrun-out")).to_be_hidden()


@then('the tests bar of "{rid}" is {pct:d}% full')
def step_pad_bar(context, rid, pct):
    fill = _root(context, rid).locator(".lc-pyrun-ut-fill")
    expect(fill).to_have_attribute("style", re.compile(r"width:\s*%s(\.\d+)?%%" % pct))


@then('the runner "{rid}" tallies {passed:d} of {total:d} unit tests')
def step_pad_tally(context, rid, passed, total):
    expect(_root(context, rid)).to_have_attribute("data-lc-unittest", "%d/%d" % (passed, total))


@then('the test "{name}" of "{rid}" is {verdict} and says "{why}"')
def step_pad_row(context, name, rid, verdict, why):
    row = _root(context, rid).locator(".lc-pyrun-ut-row", has_text=name)
    expect(row).to_have_attribute("data-verdict", verdict)
    expect(row).to_contain_text(why)


@then('the line link of "{name}" in "{rid}" points at line {n:d}')
def step_pad_row_link(context, name, rid, n):
    link = _root(context, rid).locator(".lc-pyrun-ut-row", has_text=name).locator(".lc-pyrun-goto")
    expect(link).to_have_attribute("data-line", str(n))


@when('I open the console tab of "{rid}"')
def step_pad_console(context, rid):
    _root(context, rid).locator(".lc-pyrun-ut-tab[data-ut='console']").click()


@then('the console of "{rid}" shows "{text}"')
def step_pad_console_shows(context, rid, text):
    out = _root(context, rid).locator(".lc-pyrun-out")
    expect(out).to_be_visible()
    expect(out).to_contain_text(text)


def _select(context, rid, start, end=None):
    ta = _root(context, rid).locator(".lc-pyrun-code")
    ta.wait_for(state="attached", timeout=30_000)
    ta.evaluate("""(el, [s, e]) => {
        const v = el.value, a = v.indexOf(s);
        if (a < 0) throw new Error('no ' + s);
        let b = a + s.length;
        if (e) { const z = v.indexOf(e, a); if (z < 0) throw new Error('no ' + e); b = v.indexOf('\\n', z + e.length) + 1 || v.length; }
        else if (s.endsWith('\\n') === false && !/\\w$/.test(s)) {}
        el.focus(); if (e) el.setSelectionRange(a, b); else el.setSelectionRange(a + 1, a + 1); }""", [start, end])


@when('in the runner "{rid}" I extract the lines from "{start}" to "{end}" as "{name}"')
def step_pad_extract(context, rid, start, end, name):
    _select(context, rid, start, end)
    context.page.once("dialog", lambda d: d.accept(name))
    _root(context, rid).locator(".lc-pyrun-extract").click()


def _rename(context, rid, old, new, ticks=()):
    """✏️ asks in the page: the new name, two boxes, ✏️ Rename"""
    _select(context, rid, old)
    _root(context, rid).locator(".lc-pyrun-rename").click()
    box = context.page.locator(".lc-bench-ask").filter(has=context.page.locator(".lc-rename-to"))
    expect(box).to_be_visible(timeout=5_000)
    box.locator(".lc-rename-to").fill(new)
    for t in ticks:
        box.locator(".lc-rename-" + t).check()
    box.locator("[data-choice=rename]").click()
    expect(box).to_have_count(0)


@when('in the runner "{rid}" I rename "{old}" to "{new}"')
def step_pad_rename(context, rid, old, new):
    _rename(context, rid, old, new)


@when('in the runner "{rid}" I rename "{old}" to "{new}", also in strings, comments and related names')
def step_pad_rename_wide(context, rid, old, new):
    _rename(context, rid, old, new, ("text", "related"))


@then('the runner "{rid}" says "{text}"')
def step_pad_runner_says(context, rid, text):
    expect(_root(context, rid).locator(".lc-pyrun-status")).to_contain_text(text, timeout=5_000)


@then('the code of "{rid}" has "{text}"')
def step_pad_code_has(context, rid, text):
    expect(_root(context, rid).locator(".lc-pyrun-code")).to_have_value(re.compile(re.escape(text.replace("\\n", "\n").replace('\\"', '"'))))


@then('the code of "{rid}" has no "{text}"')
def step_pad_code_hasnt(context, rid, text):
    v = _root(context, rid).locator(".lc-pyrun-code").input_value()
    assert re.search(r"\b%s\b" % re.escape(text), v) is None, v


@when("I press undo in the runner \"{rid}\"")
def step_pad_undo(context, rid):
    _root(context, rid).locator(".lc-pyrun-code").focus()
    context.page.keyboard.press("Control+z")


@when("I present the page")
def step_present(context):
    context.page.wait_for_function("() => !!(window.lcSlides && window.lcSlides.enter)", timeout=20_000)
    context.page.evaluate("window.lcSlides.enter()")
    expect(context.page.locator("body")).to_have_class(re.compile(r"lc-slides-active"), timeout=5_000)


@when('I move to the slide holding "{sel}"')
def step_move_to(context, sel):
    for _ in range(80):
        if context.page.locator('.lc-slide[data-active="true"] ' + sel).count():
            return
        context.page.evaluate("""(sel) => { const el = document.querySelector(sel); const s = el && window.lcSlides.slideOf(el);
            if (s != null) window.lcSlides.goto(s); }""", sel)
        context.page.wait_for_timeout(200)
    raise AssertionError("no slide holds " + sel)


@then('the chat "{cid}" shows {n:d} of its lines')
def step_chat_shown(context, n, cid):
    lines = context.page.locator("#" + cid + " > li")
    shown = lines.evaluate_all("ls => ls.filter(l => getComputedStyle(l).opacity === '1').length")
    context.page.wait_for_timeout(400)
    shown = lines.evaluate_all("ls => ls.filter(l => getComputedStyle(l).opacity === '1').length")
    assert shown == n, "%d lines shown, expected %d" % (shown, n)


@then('the chat "{cid}" sits its lines left and right in turn')
def step_chat_sides(context, cid):
    xs = context.page.locator("#" + cid + " > li").evaluate_all(
        "ls => ls.map(l => getComputedStyle(l).alignSelf)")
    sides = ["left" if x.endswith("start") else "right" for x in xs]
    assert sides[:4] == ["left", "right", "left", "right"], xs


@when('I press 🗺 on the runner "{rid}"')
def step_pad_uml_open(context, rid):
    _root(context, rid).locator(".lc-pyrun-uml-btn").click()


@when('I press 🩺 on the runner "{rid}"')
def step_pad_mypy(context, rid):
    _root(context, rid).locator(".lc-pyrun-mypy").click()
    expect(_root(context, rid)).to_have_attribute("data-lc-mypy", re.compile(r"."), timeout=10_000)


@then('the runner "{rid}" shows its {which} tab')
def step_pad_tab_on(context, rid, which):
    tab = _root(context, rid).locator('.lc-pyrun-ut-tab[data-ut="%s"]' % which)
    expect(tab).to_be_visible(timeout=10_000)
    expect(tab).to_have_attribute("aria-selected", "true")


@then('the runner "{rid}" hides its diagram')
def step_pad_uml_hidden(context, rid):
    expect(_root(context, rid).locator(".lc-pyrun-uml")).to_be_hidden(timeout=10_000)
    expect(_root(context, rid).locator(".lc-pyrun-out")).to_be_visible()


@then('the diagram of "{rid}" draws "{names}"')
def step_pad_uml_classes(context, rid, names):
    expect(_root(context, rid)).to_have_attribute("data-lc-uml", names, timeout=10_000)
    svg = _root(context, rid).locator(".lc-pyrun-uml-svg svg")
    expect(svg).to_be_visible(timeout=30_000)
    for n in names.split(","):
        expect(svg).to_contain_text(n, timeout=10_000)


@then('the diagram of "{rid}" shows "{text}"')
def step_pad_uml_text(context, rid, text):
    svg = _root(context, rid).locator(".lc-pyrun-uml-svg svg")
    expect(svg).to_be_visible(timeout=30_000)
    got = re.sub(r"\s+", " ", svg.inner_text() if False else svg.evaluate("e => [...e.querySelectorAll('text')].map(t => t.textContent).join(' | ')"))
    want = re.sub(r"\s+", " ", text)
    assert all(w in got for w in want.split(" ") if w), "%r not in %r" % (text, got)
