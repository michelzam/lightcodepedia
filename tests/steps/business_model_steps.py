"""The business model canvas (docs/_includes/business_model.md)."""
from behave import given, then, when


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
