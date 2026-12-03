"""resize=: the grip under a grid, the handle on a beside part's left."""
from behave import when, then
from playwright.sync_api import expect


def _grip(context, gid):
    g = context.page.locator("[data-lc-id='%s'] .lc-dg-vgrip" % gid).first
    expect(g).to_be_visible(timeout=15_000)
    return g


def _drag(context, loc, dx, dy):
    context.page.wait_for_timeout(800)   # the page settles: late parts still fold in
    loc.scroll_into_view_if_needed()
    b = loc.bounding_box()
    x, y = b["x"] + b["width"] / 2, b["y"] + b["height"] / 2
    m = context.page.mouse
    m.move(x, y)
    m.down()
    for k in range(1, 6):
        m.move(x + dx * k / 5, y + dy * k / 5)
    m.up()
    context.page.wait_for_timeout(200)


@then('the grid "{gid}" is {px:d} pixels tall at most')
def step_max(context, gid, px):
    box = context.page.locator("[data-lc-id='%s'] .lc-dg-scroll" % gid).first
    expect(box).to_be_visible(timeout=15_000)
    got = box.evaluate("e => getComputedStyle(e).maxHeight")
    assert got == "%dpx" % px, got


@when('I drag the grip under the grid "{gid}" down by {px:d} pixels')
def step_drag_down(context, gid, px):
    _drag(context, _grip(context, gid), 0, px)


@when('I double-click the grip under the grid "{gid}"')
def step_dbl(context, gid):
    _grip(context, gid).dblclick()
    context.page.wait_for_timeout(200)


@then('the grid "{gid}" has no grip under it')
def step_no_grip(context, gid):
    expect(context.page.locator("[data-lc-id='%s'] .lc-dg-scroll" % gid).first).to_be_visible(timeout=15_000)
    assert context.page.locator("[data-lc-id='%s'] .lc-dg-vgrip" % gid).count() == 0


@then('the fenced grid "{gid}" is {px:d} pixels tall')
def step_fenced(context, gid, px):
    g = context.page.locator("[data-lc-id='%s'] .lc-datagrid-grid" % gid).first
    h = g.evaluate("e => Math.round(e.getBoundingClientRect().height)")
    assert abs(h - px) <= 2, h


def _handle(context, gid):
    return context.page.locator(".lc-blocks[data-lc-beside] .lc-beside-grip:has(+ [data-lc-id='%s'])" % gid).first


@then('the beside row has {n:d} handle, on the left of "{gid}"')
def step_handles(context, n, gid):
    expect(context.page.locator("[data-lc-id='steady']")).to_be_visible(timeout=15_000)
    assert context.page.locator(".lc-blocks[data-lc-beside] .lc-beside-grip").count() == n
    expect(_handle(context, gid)).to_have_count(1)


@when('I drag the handle on the left of "{gid}" right by {px:d} pixels')
def step_drag_right(context, gid, px):
    _drag(context, _handle(context, gid), px, 0)


@when('I double-click the handle on the left of "{gid}"')
def step_dbl_handle(context, gid):
    _handle(context, gid).dblclick()
    context.page.wait_for_timeout(200)


def _w(context, gid):
    return context.page.locator("[data-lc-id='%s']" % gid).first.evaluate("e => e.getBoundingClientRect().width")


@then('"{a}" is wider than "{b}"')
def step_wider(context, a, b):
    wa, wb = _w(context, a), _w(context, b)
    assert wa > wb + 100, (wa, wb)


@then('"{a}" and "{b}" are as wide as each other')
def step_same(context, a, b):
    wa, wb = _w(context, a), _w(context, b)
    assert abs(wa - wb) < 2, (wa, wb)


@when('I drag the grip under the grid "{gid}" up by {px:d} pixels')
def step_drag_up(context, gid, px):
    _drag(context, _grip(context, gid), 0, -px)


@then('the grid "{gid}" scrolls, shorter than its rows')
def step_scrolls(context, gid):
    got = context.page.locator("[data-lc-id='%s'] .lc-dg-scroll" % gid).first.evaluate("e => [e.clientHeight, e.scrollHeight]")
    assert got[0] + 100 < got[1], got


@then('the grid "{gid}" shows every row again')
def step_all_rows(context, gid):
    got = context.page.locator("[data-lc-id='%s'] .lc-dg-scroll" % gid).first.evaluate("e => [e.clientHeight, e.scrollHeight, getComputedStyle(e).maxHeight]")
    assert got[2] == "none" and got[0] >= got[1] - 1, got


# ── the phone: real touches through Chromium's input pipeline (CDP), so a
# prevented touchmove truly blocks the scroll, as on the phone ────────────
def _touch_path(context, gid, dy, hold_ms, step_ms):
    g = _grip(context, gid)
    g.scroll_into_view_if_needed()
    context.page.evaluate("() => window.scrollBy(0, 200)")   # the grip in the middle of the screen
    context.page.wait_for_timeout(300)
    b = g.bounding_box()
    x, y = b["x"] + b["width"] / 2, b["y"] + b["height"] / 2
    context.scroll0 = context.page.evaluate("() => window.scrollY")
    cdp = context.page.context.new_cdp_session(context.page)
    cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": x, "y": y}]})
    if hold_ms:
        context.page.wait_for_timeout(hold_ms)
    for k in range(1, 7):
        cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": x, "y": y + dy * k / 6}]})
        context.page.wait_for_timeout(step_ms)
    cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
    context.page.wait_for_timeout(700)


@when('on the phone I swipe up from the grip under the grid "{gid}"')
def step_swipe(context, gid):
    _touch_path(context, gid, -240, 0, 20)


@when('on the phone I press the grip under the grid "{gid}", hold it, and drag it down by {px:d} pixels')
def step_hold_drag(context, gid, px):
    _touch_path(context, gid, px, 400, 40)


@then("the page scrolled past the grip")
def step_scrolled(context):
    now = context.page.evaluate("() => window.scrollY")
    assert now > context.scroll0 + 50, (context.scroll0, now)


@then("no text on the page is selected")
def step_no_sel(context):
    sel = context.page.evaluate("() => String(window.getSelection())")
    assert not sel.strip(), repr(sel)
