"""📄 The file part's two doors — upload and save as (docs/_includes/file.md)."""
from behave import given, when, then
from playwright.sync_api import expect


def _file(context, fid):
    return context.page.locator('.lc-file[data-lc-id="%s"]' % fid)


@given("this browser has no Save-as dialog")
def step_no_picker(context):
    # headless Chromium cannot answer a system dialog: take the download road, the one Safari and phones take
    context.page.add_init_script("window.lcNoSavePicker = true;")


@when('I bring the file "{fname}" into "{fid}" holding')
@when('I bring the file "{fname}" into "{fid}" holding:')
@when('I bring the file "{fname}" into "{fid}" holding')   # behave 1.2.6 (pedia) strips a docstring step's colon; both spellings
def step_bring(context, fname, fid):
    box = _file(context, fid)
    box.wait_for(state="attached", timeout=30_000)
    box.locator('input[type="file"]').set_input_files(
        {"name": fname, "mimeType": "text/plain", "buffer": (context.text + "\n").encode("utf-8")})


@when('I drop the file "{fname}" on "{fid}" holding')
@when('I drop the file "{fname}" on "{fid}" holding:')
@when('I drop the file "{fname}" on "{fid}" holding')   # behave 1.2.6 (pedia) strips a docstring step's colon; both spellings
def step_drop(context, fname, fid):
    box = _file(context, fid)
    box.wait_for(state="attached", timeout=30_000)
    data = context.page.evaluate_handle(
        "([name, text]) => { const dt = new DataTransfer(); dt.items.add(new File([text], name, { type: 'text/plain' })); return dt; }",
        [fname, context.text + "\n"])
    box.dispatch_event("drop", {"dataTransfer": data})


@then('the file "{fid}" says "{text}"')
def step_says(context, fid, text):
    expect(_file(context, fid).locator(".lc-file-say")).to_contain_text(text, timeout=15_000)


@then('the file "{fid}" shows "{text}"')
def step_shows(context, fid, text):
    expect(_file(context, fid).locator("code").first).to_contain_text(text, timeout=15_000)


@then('the file "{fid}" shows no "{text}"')
def step_shows_no(context, fid, text):
    expect(_file(context, fid).locator("code").first).not_to_contain_text(text, timeout=15_000)


@then('the file "{fid}" offers "{buttons}"')
def step_offers(context, fid, buttons):
    bar = _file(context, fid).locator(".lc-file-bar")
    for label in [b.strip() for b in buttons.split(",")]:
        expect(bar.get_by_role("button", name=label)).to_be_visible(timeout=15_000)


@then('the file "{fid}" offers no way in')
def step_no_way_in(context, fid):
    box = _file(context, fid)
    box.wait_for(state="attached", timeout=30_000)
    assert box.locator('input[type="file"]').count() == 0, "a file without upload has a file input"
    assert box.locator(".lc-file-drop").count() == 0, "a file without upload shows a drop zone"


@when('on the file "{fid}" I press "{label}"')
def step_press(context, fid, label):
    _file(context, fid).locator(".lc-file-bar").get_by_role("button", name=label).click()


@when('I save the file "{fid}" to my device')
def step_save(context, fid):
    with context.page.expect_download(timeout=20_000) as got:
        _file(context, fid).locator(".lc-file-save").click()
    context.saved_name = got.value.suggested_filename
    context.saved_text = open(got.value.path(), encoding="utf-8").read()


@then('my device holds "{name}" with "{text}"')
def step_device_holds(context, name, text):
    assert context.saved_name == name, "saved as %r" % context.saved_name
    assert text in context.saved_text, "the saved file holds: %r" % context.saved_text[:300]


@then('my device\'s file holds no "{text}"')
def step_device_no(context, text):
    assert text not in context.saved_text, "the saved file holds %r: %r" % (text, context.saved_text[:300])


@then('the pad "{pid}" took the text "{text}"')
def step_pad_took(context, pid, text):
    ta = context.page.locator('[data-lc-id="%s"] .lc-mdpad-in' % pid)
    expect(ta).to_have_value(__import__("re").compile(__import__("re").escape(text)), timeout=15_000)


@then('the pad "{pid}" renders the heading "{text}"')
def step_pad_renders(context, pid, text):
    # the pad's own preview, not the file above it: a rendered heading inside the pad
    head = context.page.locator('[data-lc-id="%s"] h1' % pid, has_text=text)
    expect(head.first).to_be_visible(timeout=20_000)


@then('the buttons of the file "{fid}" are icons, their labels kept for a tooltip')
def step_icons(context, fid):
    for b in _file(context, fid).locator(".lc-file-bar button").all():
        label = b.get_attribute("aria-label") or ""
        text = (b.inner_text() or "").strip()
        assert label and b.get_attribute("title") == label, "a button has no tooltip: %r" % text
        assert len(text) <= 3 and not any(c.isalpha() for c in text), "a button shows words, not an icon: %r" % text


@when('I hold a finger on the "{label}" icon of the file "{fid}"')
def step_hold(context, label, fid):
    btn = _file(context, fid).locator(".lc-file-bar").get_by_role("button", name=label)
    btn.wait_for(state="visible", timeout=20_000)
    context.downloads_seen = []
    context.page.on("download", lambda d: context.downloads_seen.append(d))
    btn.dispatch_event("pointerdown", {"pointerType": "touch", "bubbles": True})
    context.page.wait_for_timeout(700)
    btn.dispatch_event("pointerup", {"pointerType": "touch", "bubbles": True})
    btn.dispatch_event("click", {"bubbles": True})


@then("nothing was downloaded")
def step_nothing_downloaded(context):
    context.page.wait_for_timeout(800)
    assert not context.downloads_seen, "a long press downloaded the file"
