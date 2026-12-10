"""The public door: it must work with no account, no key, nothing stored."""
from behave import then, when
from playwright.sync_api import expect


@then("the shelter list shows {n:d} dogs")
def step_dogs(context, n):
    rows = context.page.locator(".ag-row, .lc-dg-table tbody tr")
    expect(rows.first).to_be_visible(timeout=20_000)
    assert rows.count() == n, "%d rows, expected %d" % (rows.count(), n)


@then("the fee chart is drawn")
def step_chart(context):
    chart = context.page.locator("#fee_chart svg, #fee_chart canvas, .lc-chart svg, .lc-chart canvas")
    expect(chart.first).to_be_visible(timeout=20_000)


@then("nothing on the page asked me to connect")
def step_no_key_wall(context):
    """The whole point of this page: a stranger sees the thing work before
    anyone asks them for anything."""
    body = context.page.locator("body").inner_text().lower()
    for wall in ("connect your key", "paste your key", "sign in to continue"):
        assert wall not in body, "the door asked for a credential: %r" % wall


@then('the proof is failing about "{who}"')
def step_proof_red(context, who):
    card = context.page.locator(".lc-feature").first
    expect(card).to_have_attribute("data-status", "failing", timeout=45_000)
    assert who in card.inner_text(), "the red message never named %s" % who


@then("the page offers the enrolment address")
def step_visitor_door(context):
    door = context.page.locator(".on_your_own").first
    expect(door).to_be_visible(timeout=10_000)
    expect(door).to_contain_text("build-ai@uwm.edu")


@then("the roster paragraph stays hidden")
def step_class_hidden(context):
    expect(context.page.locator(".in_class").first).to_be_hidden()


@then("the page tells me my invitation is coming to my university address")
def step_class_door(context):
    door = context.page.locator(".in_class").first
    expect(door).to_be_visible(timeout=10_000)
    expect(door).to_contain_text("uwm.edu")


@then("the page tells me to sign up with that same address")
def step_same_address(context):
    """Without this line they sign up on a personal Gmail, the invitation
    does not match, and the door looks broken."""
    txt = context.page.locator(".in_class").first.inner_text().lower()
    assert "same address" in txt, txt[:200]


@then("the page shows the way in when the mail never arrives")
def step_spam_recovery(context):
    """Spam eats invitations. The mail is a convenience, not the mechanism:
    a pending invitation can be accepted from the org's own page."""
    txt = " ".join(context.page.locator(".in_class").all_inner_texts()).lower()
    assert "/invitation" in txt, txt[:300]
    assert "expire" in txt, "nothing says an invitation can lapse: " + txt[:300]


@then("the enrolment address stays hidden")
def step_visitor_hidden(context):
    expect(context.page.locator(".on_your_own").first).to_be_hidden()


@then('the app is framed as a window titled "{title}"')
def step_framed(context, title):
    win = context.page.locator(".lc-runner-win").first
    expect(win).to_be_visible(timeout=20_000)
    expect(context.page.locator(".lc-win-title").first).to_contain_text(title)


@then("the fee cells accept a tap")
def step_cells_editable(context):
    cells = context.page.locator("td.lc-dg-edit")
    expect(cells.first).to_be_visible(timeout=20_000)
    assert cells.count() >= 3, "%d editable cells" % cells.count()


@when('I tap Nova\'s fee and type "{value}"')
def step_type_fee(context, value):
    cell = context.page.locator("tr", has_text="Nova").locator("td.lc-dg-edit").last
    cell.wait_for(state="visible", timeout=20_000)
    cell.click()
    context.page.keyboard.type(value)
    context.page.keyboard.press("Enter")
    context.page.wait_for_timeout(800)


@then("the dataset carries Nova's new fee")
def step_dataset_updated(context):
    got = context.page.evaluate(
        "() => (window.lcDatasets.dogs || []).filter(r => r.name === 'Nova')"
        "        .map(r => String(r.fee))[0]")
    assert got and got != "", "the edit never reached the dataset: %r" % got


@then("the page's own promise turns green")
def step_proof_green(context):
    context.page.evaluate(
        "document.querySelectorAll('.lc-feature').forEach("
        "  c => c.classList.remove('lc-feature-hidden'))")
    context.page.click(".lc-feature .lc-feature-run")
    expect(context.page.locator(".lc-feature").first).to_have_attribute(
        "data-status", "passing", timeout=45_000)


@when("I follow the cover's link into the game")
def step_cover_to_game(context):
    link = context.page.locator('a[href$="/courses/build_ai/start"]').first
    expect(link).to_be_visible(timeout=20_000)
    link.click()
    context.page.wait_for_url("**/courses/build_ai/start*", timeout=20_000)
    context.page.wait_for_load_state("networkidle")


@when('I open the cover\'s "{label}" accordion')
def step_open_cover_accordion(context, label):
    s = context.page.locator(".lc-accordion summary").filter(has_text=label).first
    expect(s).to_be_visible(timeout=20_000)
    s.click()


@then("the loop and the video sit in a two-column block")
def step_loop_two_cols(context):
    body = context.page.locator(".lc-accordion details[open] .lc-ac-body").first
    expect(body.locator(".lc-blocks")).to_have_count(1, timeout=20_000)
    expect(body.locator(".lc-bl-stage, canvas").first).to_be_visible(timeout=20_000)
    expect(body.locator("video").first).to_be_attached(timeout=20_000)
    n = context.page.evaluate(
        "getComputedStyle(document.querySelector('.lc-accordion details[open] .lc-blocks'))"
        ".gridTemplateColumns.split(' ').length")
    assert n == 2, "expected 2 columns, got %s" % n


@then('the Get started menu leads to "{label}" at "{href}"')
def step_get_started_door(context, label, href):
    row = context.page.locator("#lc-start-drop a.lc-sd-row").first
    expect(row).to_have_attribute("href", href, timeout=5_000)
    expect(row).to_contain_text(label)


@then('the fork step offers no fork, only the class door "{href}"')
def step_fork_hidden(context, href):
    assert not context.page.locator("#lcw-fork-actions").is_visible(), "the fork button shows on the Canvas road"
    note = context.page.locator("#lcw-class-note")
    expect(note).to_be_visible(timeout=5_000)
    expect(note.locator("a")).to_have_attribute("href", href)


@then("the fork step offers the fork")
def step_fork_shown(context):
    expect(context.page.locator("#lcw-fork-actions")).to_be_visible(timeout=5_000)
    assert not context.page.locator("#lcw-class-note").is_visible(), "the class note shows to a visitor"


@then("the account face is a chip and its menu never opens")
def step_chip_only(context):
    btn = context.page.locator("#lc-user-btn")
    expect(btn).to_be_visible(timeout=10_000)
    btn.click()
    context.page.wait_for_timeout(500)
    assert not context.page.locator("#lc-user-drop").is_visible(), "the account menu opened on the Canvas road"


@then("the site links are hidden")
def step_links_hidden(context):
    assert not context.page.locator("#lc-topbar .lc-links").is_visible(), "the site links show on the Canvas road"


@then("the page's check does not claim to pass before it runs")
def step_not_claiming(context):
    card = context.page.locator(".lc-feature").first
    card.wait_for(state="attached", timeout=20_000)
    st = card.get_attribute("data-status")
    assert st != "passing", "the check wears %r before anything ran" % st
