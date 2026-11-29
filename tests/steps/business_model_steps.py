"""The business model canvas (docs/_includes/business_model.md)."""
from behave import given, then, when
from playwright.sync_api import expect


def _box(page, cid, key):
    return page.evaluate("""([c, k]) => { const b = document.querySelector('#' + c + ' .lc-bmc-block[data-block="' + k + '"]');
      if (!b) return null; const r = b.getBoundingClientRect();
      return {l: r.left, r: r.right, t: r.top, b: r.bottom, y: r.top + window.scrollY}; }""", [cid, key])


@given("the screen is a phone held upright")
def step_phone(context):
    context.page.set_viewport_size({"width": 390, "height": 844})


@then('the canvas "{cid}" puts "{a}" left of "{b}"')
def step_left(context, cid, a, b):
    context.page.wait_for_selector("#" + cid + " .lc-bmc-block", timeout=20_000)
    x, y = _box(context.page, cid, a), _box(context.page, cid, b)
    assert x and y, "missing block %s or %s" % (a, b)
    assert x["r"] <= y["l"] + 2, "%s (%s) is not left of %s (%s)" % (a, x, b, y)


@then('the canvas "{cid}" puts "{a}" above "{b}"')
def step_above(context, cid, a, b):
    context.page.wait_for_selector("#" + cid + " .lc-bmc-block", timeout=20_000)
    x, y = _box(context.page, cid, a), _box(context.page, cid, b)
    assert x and y, "missing block %s or %s" % (a, b)
    assert x["b"] <= y["t"] + 2, "%s (%s) is not above %s (%s)" % (a, x, b, y)


def _map_shown(page, cid):
    return page.evaluate("c => { const m = document.querySelector('#' + c + ' .lc-bmc-map'); return !!(m && m.offsetHeight); }", cid)


@then('the canvas "{cid}" shows no map')
def step_no_map(context, cid):
    assert not _map_shown(context.page, cid), "the map shows on a wide screen"


@then('the canvas "{cid}" shows its map')
def step_map(context, cid):
    context.page.wait_for_selector("#" + cid + " .lc-bmc-block", timeout=20_000)
    assert _map_shown(context.page, cid), "no map on a phone"


@then('the canvas "{cid}" reads its blocks top to bottom as "{order}"')
def step_order(context, cid, order):
    got = context.page.evaluate("""c => [...document.querySelectorAll('#' + c + ' .lc-bmc-block')]
      .map(b => [b.getAttribute('data-block'), b.getBoundingClientRect().top, b.getBoundingClientRect().left])
      .sort((x, y) => x[1] - y[1])""", cid)
    lefts = set(round(g[2]) for g in got)
    assert len(lefts) == 1, "blocks side by side on a phone: %r" % got
    want = [w.strip() for w in order.split(",")]
    assert [g[0] for g in got] == want, [g[0] for g in got]


@when('I tap "{key}" on the map of "{cid}"')
def step_tap_map(context, key, cid):
    context.page.click("#" + cid + " .lc-bmc-map [data-go='" + key + "']")
    context.page.wait_for_timeout(1200)


@then('the block "{key}" of "{cid}" is in view')
def step_in_view(context, key, cid):
    b = _box(context.page, cid, key)
    h = context.page.evaluate("() => window.innerHeight")
    assert b and 0 <= b["t"] < h, "the block is not in view: %r (viewport %d)" % (b, h)


@given("the GitHub contents API refuses every file")
def step_api_refuses(context):
    context.page.route("**/api.github.com/repos/**/contents/**",
                       lambda route: route.fulfill(status=404, content_type="application/json", body='{"message":"Not Found"}'))


@then('the canvas "{cid}" finds every persona and hypothesis it names')
def step_finds_all(context, cid):
    context.page.wait_for_function(
        "c => { const b = document.getElementById(c); return b && b.getAttribute('data-cites') && b.getAttribute('data-missing') === ''; }",
        arg=cid, timeout=20_000)


def _canvas(context, cid):
    context.page.wait_for_selector("#" + cid + " .lc-bmc-block", timeout=20_000)
    return context.page.locator("#" + cid)


@when('I tap the face "{name}" on "{cid}"')
def step_tap_face(context, name, cid):
    _canvas(context, cid).locator(":scope > .lc-bmc-grid [data-person='%s']" % name).first.click()


@when('I tap the entry "{name}" on "{cid}"')
def step_tap_entry(context, name, cid):
    _canvas(context, cid).locator(":scope > .lc-bmc-grid .lc-bmc-obj", has_text=name).first.click()


@when('I close the panel of "{cid}"')
def step_close(context, cid):
    _canvas(context, cid).locator(".lc-bmc-close").first.click()


def _panel(context, cid):
    return context.page.locator("#" + cid + " .lc-bmc-detail").first


@then('the panel of "{cid}" shows the persona card "{name}"')
def step_panel_persona(context, cid, name):
    expect(_panel(context, cid).locator(".lc-persona .lc-persona-name")).to_have_text(name, timeout=10_000)


@then('the panel of "{cid}" reads "{text}"')
def step_panel_reads(context, cid, text):
    expect(_panel(context, cid)).to_contain_text(text, timeout=10_000)


@then('the panel of "{cid}" sits under the canvas')
def step_panel_under(context, cid):
    got = context.page.evaluate("""c => { const b = document.getElementById(c), d = b.querySelector('.lc-bmc-detail'),
      g = b.querySelector('.lc-bmc-grid'); return d && !d.hidden && d.getBoundingClientRect().top >= g.getBoundingClientRect().bottom - 4; }""", cid)
    assert got, "the panel is not under the canvas"


@then('the panel of "{cid}" holds the canvas "{other}"')
def step_panel_holds(context, cid, other):
    got = context.page.evaluate("([c, o]) => !!document.querySelector('#' + c + ' .lc-bmc-detail #' + o)", [cid, other])
    assert got, "the panel does not hold " + other


@then('the canvas "{other}" is back in its own place')
def step_back(context, other):
    got = context.page.evaluate("""o => { const e = document.getElementById(o);
      return !!e && !e.closest('.lc-bmc-detail') && document.querySelectorAll('#' + o).length === 1; }""", other)
    assert got, other + " did not come back"


@then('the entry "{name}" on "{cid}" is tagged "{status}"')
def step_tag(context, name, cid, status):
    tag = _canvas(context, cid).locator(":scope > .lc-bmc-grid .lc-bmc-obj", has_text=name).first.locator(".lc-bmc-tag")
    expect(tag).to_have_attribute("data-st", status, timeout=10_000)


@then('the panel of "{cid}" comes right after the block "{key}"')
def step_after_block(context, cid, key):
    got = context.page.evaluate("""([c, k]) => { const d = document.querySelector('#' + c + ' .lc-bmc-detail');
      const b = document.querySelector('#' + c + ' .lc-bmc-block[data-block="' + k + '"]');
      if (!d || d.hidden || !b) return null; const rd = d.getBoundingClientRect(), rb = b.getBoundingClientRect();
      return { gap: rd.top - rb.bottom, left: Math.abs(rd.left - rb.left) }; }""", [cid, key])
    assert got and -2 <= got["gap"] <= 16 and got["left"] < 4, "the panel is not right under the block: %r" % got


@then('the face "{name}" on "{cid}" lines up with the words after it')
def step_aligned(context, name, cid):
    got = context.page.evaluate("""([c, n]) => { const p = document.querySelector('#' + c + ' [data-person="' + n + '"]');
      if (!p) return null; const nameEl = p.lastChild; let t = p.nextSibling;
      while (t && !(t.nodeType === 3 && t.textContent.trim())) t = t.nextSibling;
      if (!t) return null; const r = document.createRange(); r.setStart(t, 0); r.setEnd(t, Math.min(3, t.textContent.length));
      const a = r.getClientRects()[0]; const rn = document.createRange(); rn.selectNodeContents(nameEl);
      const b = rn.getClientRects()[0]; return { words: a.bottom, name: b.bottom }; }""", [cid, name])
    assert got and abs(got["words"] - got["name"]) <= 2, "name and words not on one line: %r" % got


@then('the panel of "{cid}" lists "{label}" under "{title}"')
def step_panel_lists(context, cid, label, title):
    context.page.wait_for_function("""([c, t, l]) => {
      const d = document.querySelector('#' + c + ' .lc-bmc-detail'); if (!d) return false;
      return [...d.querySelectorAll('.lc-bmc-rel')].some(r => {
        const b = r.querySelector('b'); return b && b.textContent.trim() === t &&
          [...r.querySelectorAll('.lc-bmc-row')].some(x => x.textContent.indexOf(l) >= 0); }); }""",
        arg=[cid, title, label], timeout=10_000)


@when('I tap the hypothesis "{hid}" inside the panel of "{cid}"')
def step_panel_tap_h(context, hid, cid):
    _panel(context, cid).locator(".lc-bmc-h[data-h='%s']" % hid).first.click()


@when('I tap the row "{label}" inside the panel of "{cid}"')
def step_panel_tap_row(context, label, cid):
    _panel(context, cid).locator(".lc-bmc-row", has_text=label).first.click()


@when('I go back in the panel of "{cid}"')
def step_panel_back(context, cid):
    _panel(context, cid).locator(".lc-bmc-back").click()


@then('the panel of "{cid}" offers the hypothesis "{hid}"')
def step_panel_offers(context, cid, hid):
    expect(_panel(context, cid).locator(".lc-bmc-h[data-h='%s']" % hid).first).to_be_visible(timeout=10_000)
