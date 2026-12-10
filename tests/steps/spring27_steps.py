"""The Spring 2027 teaser: facts first, a board to build a résumé on, evidence that answers."""
import re

from behave import then, when
from playwright.sync_api import expect

BOARD = "[data-lc-id=skills_board]"
STATIONS = ["discover", "design", "prove", "build", "ship", "trade"]


@then("the class facts start on the first screen")
def step_facts_first_screen(context):
    facts = context.page.locator("#facts").first
    expect(facts).to_be_visible(timeout=20_000)
    top = facts.evaluate("e => e.getBoundingClientRect().top + window.scrollY")
    h = context.page.viewport_size["height"]
    assert top < h, "the class facts start at %dpx, below a %dpx screen" % (top, h)


@then('the hero offers "{a}", "{b}", "{c}" and Doc\'s tour')
def step_hero_actions(context, a, b, c):
    hero = context.page.locator("[data-lc-id=hero]")
    for label in (a, b, c):
        expect(hero.locator("a", has_text=label).first).to_be_visible(timeout=15_000)
    expect(hero.get_by_text("Doc, show me around").first).to_be_visible()


def _card(context, skill):
    card = context.page.locator(BOARD + " .lc-dg-card", has_text=skill).first
    card.wait_for(state="visible", timeout=30_000)
    return card


@then("the first skill's ➕ Add is on the first screen")
def step_add_first_screen(context):
    btn = _card(context, "Product discovery").locator(".lc-dg-cverb[data-verb=add]")
    expect(btn).to_be_visible(timeout=15_000)
    bottom = btn.evaluate("e => e.getBoundingClientRect().bottom")
    h = context.page.viewport_size["height"]
    assert bottom <= h, "➕ Add ends at %dpx, below a %dpx screen" % (bottom, h)


@then("the board shows 6 columns of 2 skills, Discover to Trade")
def step_board_shape(context):
    _card(context, "Product discovery")
    vals = context.page.locator(BOARD + " .lc-dg-col").evaluate_all(
        "cs => cs.map(c => c.getAttribute('data-val') + ':' + c.querySelectorAll('.lc-dg-card').length)")
    want = ["Discover:2", "Design:2", "Prove:2", "Build:2", "Ship:2", "Trade:2"]
    assert vals == want, vals


def _press(context, skill, verb):
    btn = _card(context, skill).locator(".lc-dg-cverb[data-verb=%s]" % verb)
    expect(btn).to_be_visible(timeout=15_000)
    btn.click()
    expect(_card(context, skill).locator(".lc-dg-cverb[data-verb=%s]" % verb)).to_have_count(0, timeout=15_000)


@when('I press ➕ Add on the skill "{skill}"')
def step_add(context, skill):
    _press(context, skill, "add")


@when('I press ↩ Remove on the skill "{skill}"')
def step_drop(context, skill):
    _press(context, skill, "drop")


@when("I press ➕ Add on one skill at every station")
def step_add_all(context):
    for skill in ("Product discovery", "UX design", "BDD", "AI agents", "GitHub", "Business model"):
        _press(context, skill, "add")


@then('my future résumé reads "{text}"')
def step_resume_reads(context, text):
    expect(context.page.locator("[data-lc-id=resume_lines]")).to_contain_text(text, timeout=15_000)


@then("my future résumé is empty again")
def step_resume_empty(context):
    expect(context.page.locator("[data-lc-id=resume_lines]")).to_contain_text("Nothing yet", timeout=15_000)


def _progress(context):
    return context.page.evaluate("() => ((window.lcDatasets || {}).progress || [])[0] || {}")


def _wait_progress(context, station, light, n):
    row = {}
    for _ in range(60):
        row = _progress(context)
        if row.get(station) == light and int(row.get("of_6", -1)) == n:
            return row
        context.page.wait_for_timeout(250)
    raise AssertionError("progress reads %r, wanted %s %s and %d of 6" % (row, station, light, n))


@then('the station "{station}" turns green and {n:d} of 6 is covered')
def step_green(context, station, n):
    _wait_progress(context, station, "🟢", n)
    expect(context.page.locator("[data-lc-id=progress_grid]")).to_contain_text("🟢", timeout=10_000)


@then('the station "{station}" turns red and {n:d} of 6 is covered')
def step_red(context, station, n):
    _wait_progress(context, station, "🔴", n)


@then("every station is green and 6 of 6 is covered")
def step_all_green(context):
    row = _wait_progress(context, "trade", "🟢", 6)
    assert all(row.get(s) == "🟢" for s in STATIONS), row


@then('the skill "{skill}" offers ↩ Remove instead of ➕ Add')
def step_offers_remove(context, skill):
    card = _card(context, skill)
    expect(card.locator(".lc-dg-cverb[data-verb=drop]")).to_be_visible(timeout=10_000)
    expect(card.locator(".lc-dg-cverb[data-verb=add]")).to_have_count(0)


@then("the page's check does not claim to pass before it runs")
def step_not_claiming(context):
    card = context.page.locator(".lc-feature").first
    card.wait_for(state="attached", timeout=20_000)
    st = card.get_attribute("data-status")
    assert st != "passing", "the check wears %r before anything ran" % st


@when('I unfold the details of the skill "{skill}"')
def step_unfold(context, skill):
    card = _card(context, skill)
    card.locator(".lc-dg-card-fold > summary").click()
    expect(card.locator(".lc-dg-card-fold")).to_have_attribute("open", "", timeout=5_000)


@then('the card links its evidence to "{path}"')
def step_card_evidence(context, path):
    link = context.page.locator(BOARD + " .lc-dg-card-fold[open] a[href$='%s']" % path).first
    expect(link).to_be_visible(timeout=10_000)


@then('the card says what you can claim: "{text}"')
def step_card_claim(context, text):
    expect(context.page.locator(BOARD + " .lc-dg-card-fold[open]").first).to_contain_text(text)


@then("every skill names its evidence, and each one answers")
def step_evidence_answers(context):
    _card(context, "Product discovery")
    rows = context.page.evaluate("() => (window.lcDatasets || {}).skills || []")
    assert len(rows) == 12, "%d skills, the teaser draws 12" % len(rows)
    base = context.base_url.rstrip("/")
    bad = []
    for r in rows:
        url = str(r.get("evidence") or "")
        m = re.match(r"https://lightcodepedia\.org(/\S+)$", url)
        if not m:
            bad.append("%s: %r" % (r.get("skill"), url))
            continue
        resp = context.page.request.get(base + m.group(1))
        if resp.status != 200:
            bad.append("%s: %s answers %d" % (r.get("skill"), m.group(1), resp.status))
    assert not bad, "; ".join(bad)


@then('the board\'s "{station}" column is in view and flashes')
def step_column_flash(context, station):
    col = context.page.locator(BOARD + " .lc-dg-col[data-val='%s']" % station)
    expect(col).to_have_class(re.compile(r"\blc-dg-col-flash\b"), timeout=5_000)
    context.page.wait_for_timeout(900)
    inview = col.evaluate("""c => { const r = c.getBoundingClientRect();
        return r.top < innerHeight && r.bottom > 0 && r.left < innerWidth && r.right > 0; }""")
    assert inview, "the %s column is off screen" % station


@then("an automated WCAG 2.1 AA check finds no violation")
def step_axe_clean(context):
    page = context.page
    _card(context, "Product discovery")
    page.add_script_tag(url="https://cdn.jsdelivr.net/npm/axe-core@4.10.2/axe.min.js")
    page.wait_for_function("() => !!window.axe", timeout=20_000)
    page.wait_for_timeout(1500)
    found = page.evaluate("""async () => {
      const r = await axe.run(document, {runOnly: {type: 'tag',
        values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa']}});
      return r.violations.map(v => v.id + ' (' + v.nodes.length + '): ' +
        v.nodes.slice(0, 3).map(n => n.target.join(' ')).join(' | '));
    }""")
    assert not found, "axe: " + " ;; ".join(found)


# ── ▥ a card's own buttons and fold, on the component page ──────────────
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
