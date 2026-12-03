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
