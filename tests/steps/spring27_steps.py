"""The Spring 2027 teaser: facts first, a résumé to build, evidence that answers."""
import re

from behave import then, when
from playwright.sync_api import expect


@then("the in-person facts start on the first screen")
def step_facts_first_screen(context):
    card = context.page.locator("[data-lc-id=facts]").get_by_text("Thursdays, 1–2:15 p.m.").first
    expect(card).to_be_visible(timeout=20_000)
    top = card.evaluate("e => e.getBoundingClientRect().top + window.scrollY")
    h = context.page.viewport_size["height"]
    assert top < h, "the class hours start at %dpx, below a %dpx screen" % (top, h)


def _mine_cell(context, skill):
    row = context.page.locator("[data-lc-id=resume_grid] tbody tr", has_text=skill).first
    row.wait_for(state="visible", timeout=20_000)
    return row.locator("td[data-col=mine]")


@when('I mark the skill "{skill}" as mine')
def step_mark_mine(context, skill):
    cell = _mine_cell(context, skill)
    cell.click()
    context.page.keyboard.press("Control+A")
    context.page.keyboard.type("yes")
    context.page.keyboard.press("Enter")
    context.page.wait_for_timeout(800)


@then('the résumé chart counts {n:d} skill at "{station}"')
@then('the résumé chart counts {n:d} skills at "{station}"')
def step_chart_counts(context, n, station):
    got = None
    for _ in range(40):
        got = context.page.evaluate(
            "(st) => ((window.lcDatasets || {}).by_station || [])"
            ".filter(r => r.station === st).map(r => Number(r.skills))[0]", station)
        if got == n:
            break
        context.page.wait_for_timeout(250)
    assert got == n, "the query counts %r skills at %s, expected %d" % (got, station, n)


@when('I tap the skill "{skill}"')
def step_tap_skill(context, skill):
    row = context.page.locator("[data-lc-id=resume_grid] tbody tr", has_text=skill).first
    row.wait_for(state="visible", timeout=20_000)
    row.locator("td[data-col=skill]").click()
    context.page.keyboard.press("Escape")


@then('the skill card links its evidence to "{path}"')
def step_card_evidence(context, path):
    link = context.page.locator("[data-lc-id=skill_card] a[href$='%s']" % path).first
    expect(link).to_be_visible(timeout=10_000)


@then("every skill names its evidence, and each one answers")
def step_evidence_answers(context):
    rows = context.page.evaluate("() => (window.lcDatasets || {}).skills || []")
    assert len(rows) == 12, "%d skills, the teaser draws 12" % len(rows)
    base = context.base_url.rstrip("/") if hasattr(context, "base_url") else ""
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


@then("an automated WCAG 2.1 AA check finds no violation")
def step_axe_clean(context):
    page = context.page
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

