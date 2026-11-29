"""🦄 How a feature card reads: its icon, its scenario titles, the map it answers to."""
from behave import then
from playwright.sync_api import expect


def _card(context, fid):
    return context.page.locator('.lc-feature[data-lc-id="%s"]' % fid)


@then('the card "{fid}" wears the feature icon before its title, and its title stays "{title}"')
def step_icon(context, fid, title):
    name = _card(context, fid).locator(".lc-feature-name")
    expect(name).to_have_text(title, timeout=30_000)           # the text a cell or a map reads: unchanged
    before = name.evaluate("e => getComputedStyle(e, '::before').content")
    assert "\U0001F984" in before, "no 🦄 before the title: %r" % before


@then('the card "{fid}" shows its scenario titles in capitalized words, the keyword in capitals')
def step_scenario_style(context, fid):
    line = _card(context, fid).locator(".lc-feature-scenario").first
    line.wait_for(state="attached", timeout=30_000)
    kw = line.locator(".lc-feature-scenario-kw").evaluate("e => getComputedStyle(e).textTransform")
    title = line.locator(".lc-feature-scenario-title").evaluate("e => getComputedStyle(e).textTransform")
    assert kw == "uppercase", "the keyword is %s" % kw
    assert title == "capitalize", "the title is %s, a line of capitals is hard to read" % title


@then('the footer of the card "{fid}" names the map "{goal}" and {n:d} impacts')
@then('the footer of the card "{fid}" names the map "{goal}" and {n:d} impact')
def step_footer(context, fid, goal, n):
    foot = _card(context, fid).locator(".lc-feature-map-foot")
    expect(foot.first).to_contain_text(goal, timeout=30_000)
    expect(foot.first).to_have_attribute("data-impacts", str(n), timeout=10_000)
    assert foot.first.locator("li").count() == n, "the footer lists %d impacts" % foot.first.locator("li").count()


@then('the footer of the card "{fid}" reads "{text}"')
def step_footer_reads(context, fid, text):
    expect(_card(context, fid).locator(".lc-feature-map-foot").first).to_contain_text(text, timeout=30_000)


@then('the card "{fid}" has no map footer')
def step_no_footer(context, fid):
    card = _card(context, fid)
    card.wait_for(state="attached", timeout=30_000)
    context.page.wait_for_timeout(2500)
    assert card.locator(".lc-feature-map-foot").count() == 0, "a card no map names wears a map footer"
