"""🚀 Ship — the author-designed deployment component.

The bay is a PUBLIC repo (or a folder inside one, bay="owner/repo/base").
These steps stub both sides of a ship: the source repo the assignment
renders from, and the bay's contents API + raw host. PUTs are captured so
the scenario can assert exactly what crossed the wire — the discipline of
rt_save, applied to deployment.
"""
import json
import re

from behave import given, when, then
from playwright.sync_api import expect


@given("I am signed in with a course key")
def step_course_key(context):
    context.page.add_init_script("localStorage.setItem('lc_ed_pat','ghp_stub');")


@given('the bench HEAD commit is "{sha}"')
def step_head_commit(context, sha):
    body = json.dumps([{"sha": sha}])

    def fulfill(route):
        route.fulfill(status=200, content_type="application/json", body=body)
    context.page.route("**/api.github.com/repos/**/commits*", fulfill)


@given('the bay "{repo}" accepts writes')
def step_bay_repo_accepts(context, repo):
    import os
    # {site}: the repository this suite's site is built from (the lab here, pedia there)
    site = os.environ.get("GITHUB_REPOSITORY") or os.environ.get("PAGES_REPO_NWO") or "michelzam/lightcodelab"
    step_bay_accepts(context, repo.replace("{site}", site))


@given("the bay accepts writes")
def step_bay_accepts(context, repo="acme/bay"):
    """Capture every PUT to the bay; GET of a not-yet-written path 404s the
    way a fresh bay would. The manifest is served from what ship PUT there,
    so the manifest assertion reads what actually crossed the wire."""
    context.bay_puts = {}

    def handle(route):
        req = route.request
        path = req.url.split("/contents/", 1)[1].split("?")[0]
        if req.method == "PUT":
            context.bay_puts[path] = json.loads(req.post_data or "{}")
            return route.fulfill(status=201, content_type="application/json",
                                 body=json.dumps({"content": {"path": path}}))
        if path in context.bay_puts:
            import base64
            raw = context.bay_puts[path].get("content", "")
            return route.fulfill(status=200, content_type="text/plain; charset=utf-8",
                                 body=base64.b64decode(raw).decode("utf-8"))
        return route.fulfill(status=404, content_type="application/json",
                             body='{"message":"Not Found"}')
    context.page.route("**/api.github.com/repos/" + repo + "/contents/**", handle)


@given('the bay manifest points "{app}" at "{sha}" with entry "{entry}"')
def step_bay_manifest(context, app, sha, entry):
    body = json.dumps({app: {"sha": sha, "entry": entry, "files": [entry]}})

    def fulfill(route):
        route.fulfill(status=200, content_type="application/json", body=body)
    # the ledger is read through the contents API (fresh), the raw host as the fallback
    context.page.route("**/raw.githubusercontent.com/acme/bay/**/manifest.json*", fulfill)
    context.page.route("**/api.github.com/repos/acme/bay/contents/**/manifest.json*", fulfill)


@given("the bay has no manifest")
def step_bay_no_manifest(context):
    def fulfill(route):
        route.fulfill(status=404, content_type="text/plain", body="404")
    context.page.route("**/raw.githubusercontent.com/acme/bay/**/manifest.json*", fulfill)
    context.page.route("**/api.github.com/repos/acme/bay/contents/**/manifest.json*", fulfill)


@given('the bay serves "{path}" with the document')
@given('the bay serves "{path}" with the document:')
@given('the bay serves "{path}" with the document')   # behave 1.2.6 (pedia) strips a docstring step's colon; both spellings
def step_bay_serves(context, path):
    body = context.text

    def fulfill(route):
        route.fulfill(status=200, content_type="text/plain; charset=utf-8", body=body)
    context.page.route("**/api.github.com/repos/acme/bay/contents/" + path + "*", fulfill)
    context.page.route("**/raw.githubusercontent.com/acme/bay/**/" + path.split("/")[-1] + "*", fulfill)


@then("the ship button is disarmed with a reason")
def step_ship_disarmed(context):
    btn = context.page.locator(".lc-ship button").first
    expect(btn).to_be_visible(timeout=15_000)
    expect(btn).to_be_disabled()
    reason = context.page.locator(".lc-ship .lc-ship-status").first
    assert reason.inner_text().strip(), "a disarmed button must say why"


@when("I press the ship button")
def step_press_ship(context):
    btn = context.page.locator(".lc-ship button").first
    expect(btn).to_be_enabled(timeout=15_000)
    btn.click()
    context.page.wait_for_timeout(1500)


@then('the bay received "{path}"')
def step_bay_received(context, path):
    assert path in context.bay_puts, \
        "bay got %r" % (sorted(context.bay_puts.keys()),)


@then('the bay manifest now points "{app}" at "{sha}"')
def step_manifest_updated(context, app, sha):
    puts = {p: b for p, b in context.bay_puts.items() if p.endswith("manifest.json")}
    assert puts, "no manifest was written: %r" % (sorted(context.bay_puts.keys()),)
    import base64
    body = json.loads(base64.b64decode(list(puts.values())[0]["content"]).decode("utf-8"))
    assert app in body and body[app]["sha"] == sha, body


@then("the ship button reports the shipped link")
def step_ship_reports(context):
    status = context.page.locator(".lc-ship .lc-ship-status").first
    expect(status).to_contain_text("Shipped", timeout=15_000)
    link = context.page.locator(".lc-ship .lc-ship-status a").first
    href = link.get_attribute("href") or ""
    assert "#src=gh:acme/bay/" in href, href


@then('the ship embed renders "{text}"')
def step_ship_embed_renders(context, text):
    inner = context.page.locator(".lc-runner-embed .lc-run[data-lc-ship-bay]").first   # the ship: window, not an embed inside a pad
    expect(inner).to_contain_text(text, timeout=20_000)


@then("the ship embed says nothing is shipped yet")
def step_ship_embed_waiting(context):
    status = context.page.locator(".lc-runner-embed .lc-run-status").first
    expect(status).to_contain_text("othing shipped yet", timeout=20_000)


@given("the bay requires an accepted invitation before it takes writes")
def step_bay_invite_gate(context):
    """PUTs 404 until the invitation is accepted — exactly GitHub's shape:
    a write without push answers Not Found, not Forbidden."""
    context.bay_puts = {}
    context.invite_accepted = False

    def contents(route):
        req = route.request
        path = req.url.split("/contents/", 1)[1].split("?")[0]
        if req.method == "PUT":
            if not context.invite_accepted:
                return route.fulfill(status=404, content_type="application/json",
                                     body='{"message":"Not Found"}')
            context.bay_puts[path] = json.loads(req.post_data or "{}")
            return route.fulfill(status=201, content_type="application/json",
                                 body=json.dumps({"content": {"path": path}}))
        return route.fulfill(status=404, content_type="application/json",
                             body='{"message":"Not Found"}')
    context.page.route("**/api.github.com/repos/acme/bay/contents/**", contents)

    def invitations(route):
        req = route.request
        if req.method == "GET":
            return route.fulfill(status=200, content_type="application/json",
                                 body=json.dumps([{"id": 77, "repository": {"full_name": "acme/bay"}}]))
        if req.method == "PATCH":
            context.invite_accepted = True
            return route.fulfill(status=204, body="")
        return route.fulfill(status=404, body="{}")
    context.page.route("**/api.github.com/user/repository_invitations*", invitations)
    context.page.route("**/api.github.com/user/repository_invitations/**", invitations)


@then("the bay invitation was accepted")
def step_invite_accepted(context):
    assert context.invite_accepted, "the button never accepted the invitation"


@given('this browser is paired to the bench "{repo}"')
def step_paired_bench(context, repo):
    context.page.add_init_script(
        "localStorage.setItem('lc_ed_repo', %s);" % json.dumps(repo))


@then("the reason names the foreign pairing")
def step_reason_foreign(context):
    text = context.page.locator(".lc-ship .lc-ship-status").first.inner_text()
    assert "michelzam/lightcodepedia" in text, text
    assert "join" in text.lower(), "no way back offered: %r" % text


@then('the ship qr encodes "{tail}"')
def step_ship_qr_encodes(context, tail):
    qr = context.page.locator(".lc-qr-ship").first
    expect(qr).to_have_attribute("data-lc-text", re.compile(".*" + re.escape(tail) + "$"), timeout=20_000)


@then("the ship qr says nothing is shipped yet")
def step_ship_qr_waiting(context):
    qr = context.page.locator(".lc-qr-ship").first
    expect(qr).to_contain_text("othing shipped yet", timeout=20_000)
    assert qr.get_attribute("data-lc-text") is None, "no address before a ship"


@then('inside the shipped app "{part}" has no frame and "{inner}" keeps only its title')
def step_ship_frames(context, part, inner):
    app = context.page.locator(".lc-run[data-lc-ship-bay]").first
    p = app.locator(".lc-runner-embed", has_text=part).last
    i = app.locator(".lc-runner-embed", has_text=inner).last
    expect(p).to_be_visible(timeout=20_000)
    assert p.evaluate("e => getComputedStyle(e).borderTopWidth") == "0px", "a part drew its own box"
    assert i.evaluate("e => getComputedStyle(e).borderTopWidth") == "0px", "a frame inside the app's frame"
    assert i.locator(".lc-win-dots").evaluate("e => e.offsetWidth") == 0, "the inner window kept its dots"
    expect(i.locator(".lc-win-title")).to_be_visible()


@then('the shipped app\'s title "{title}" stays on top as the page scrolls')
def step_ship_sticky_title(context, title):
    h1 = context.page.locator(".lc-app-bar").first
    expect(h1).to_contain_text(title, timeout=20_000)
    assert h1.evaluate("e => getComputedStyle(e).position") == "fixed", "the app's title scrolls away"
    expect(context.page.locator(".lc-run[data-lc-app] h1")).to_have_count(0)


@then('the ship button reads "{text}"')
def step_ship_btn_reads(context, text):
    assert context.page.locator(".lc-ship button").first.inner_text().strip() == text


@then("the ship asks for one line")
def step_ship_asks(context):
    context.page.wait_for_selector(".lc-ship .lc-ship-commentbar input", timeout=5000)


@when('I write the ship line "{text}" and press Enter')
def step_ship_line(context, text):
    inp = context.page.locator(".lc-ship .lc-ship-commentbar input")
    inp.fill(text)
    inp.press("Enter")
    context.page.wait_for_timeout(1500)


@then('the bay\'s commit for "{path}" ends with "{tail}"')
def step_bay_received_msg(context, path, tail):
    assert path in context.bay_puts, "bay got %r" % (sorted(context.bay_puts.keys()),)
    msg = context.bay_puts[path].get("message", "")
    assert msg.endswith(tail), msg


@then('the bay manifest\'s "{app}" history starts with the note "{note}"')
def step_manifest_note(context, app, note):
    import base64
    puts = {p: b for p, b in context.bay_puts.items() if p.endswith("manifest.json")}
    assert puts, "no manifest was written"
    body = json.loads(base64.b64decode(list(puts.values())[0]["content"]).decode("utf-8"))
    assert body[app]["history"][0].get("note") == note, body[app]["history"][0]


@when('I press the ship button and write the line "{text}"')
def step_press_ship_with_line(context, text):
    """comment="true" on the lesson's ship: the press opens the one-line box; the line ships"""
    btn = context.page.locator(".lc-ship button").first
    expect(btn).to_be_enabled(timeout=15_000)
    btn.click()
    inp = context.page.locator(".lc-ship .lc-ship-commentbar input")
    inp.wait_for(state="visible", timeout=5000)
    inp.fill(text)
    inp.press("Enter")
    context.page.wait_for_timeout(1500)


@given('the bench\'s history for "{path}" reads "{first}" then "{second}"')
def step_bench_history(context, path, first, second):
    """the commits API for that path, newest first — registered after the HEAD stub, so it wins for ?path="""
    body = json.dumps([{"sha": "h1", "commit": {"message": first}}, {"sha": "h2", "commit": {"message": second}}])

    def fulfill(route):
        if "path=" in route.request.url:
            route.fulfill(status=200, content_type="application/json", body=body)
        else:
            route.fallback()
    context.page.route("**/api.github.com/repos/**/commits*", fulfill)


@then('the ship\'s line is pre-filled with "{text}"')
def step_ship_prefill(context, text):
    inp = context.page.locator(".lc-ship .lc-ship-commentbar input")
    expect(inp).to_have_value(text, timeout=5_000)


@then('the ship "{shut}" is hidden and the ship "{shown}" is shown')
def step_ship_visible(context, shut, shown):
    expect(context.page.locator('.lc-ship[data-lc-id="%s"]' % shown)).to_be_visible(timeout=15_000)
    expect(context.page.locator('.lc-ship[data-lc-id="%s"]' % shut)).to_be_hidden()


@then('the ship button links the site page "{path}", no key needed')
def step_ship_site_link(context, path):
    status = context.page.locator(".lc-ship .lc-ship-status").first
    expect(status).to_contain_text("Shipped", timeout=15_000)
    href = context.page.locator(".lc-ship .lc-ship-status a").first.get_attribute("href") or ""
    assert href.endswith(path) and "#src=gh:" not in href, href


@when('I open the ship embed\'s tab "{name}"')
def step_ship_embed_tab(context, name):
    inner = context.page.locator(".lc-runner-embed .lc-run[data-lc-ship-bay]").first
    inner.locator(".lc-tab-bar button, .lc-tab-bar [role=tab]", has_text=name).first.click()
    context.page.wait_for_timeout(800)



@when('I open the shipped app\'s tab "{name}"')
def step_shipped_app_tab(context, name):
    """an app opened on its own wears its tabs in its own bar"""
    context.page.get_by_text(name, exact=False).first.click()
    context.page.wait_for_timeout(800)


@then('the bay never received "{path}"')
def step_bay_never_received(context, path):
    assert path not in getattr(context, "bay_puts", {}), "the bay got %s" % path



@given('this browser sits in the session "{session}" with the bench "{bench}"')
def step_paired_bench(context, bench, session):
    context.page.add_init_script(
        "try { localStorage.setItem('lc_ed_repo', %s); localStorage.setItem('lc_ed_session', %s); } catch (e) {}"
        % (json.dumps(bench), json.dumps(session)))


@given('the bay "{repo}" has "{app}" at "{sha}" with entry "{entry}", whose text is "{text}"')
def step_learner_bay(context, repo, app, sha, entry, text):
    ledger = json.dumps({app: {"sha": sha, "entry": entry, "files": [entry]}})
    page = "# " + text + "\n\n" + text + "\n"

    def manifest(route):
        route.fulfill(status=200, content_type="application/json", body=ledger)

    def body(route):
        route.fulfill(status=200, content_type="text/plain; charset=utf-8", body=page)
    context.page.route("**/api.github.com/repos/" + repo + "/contents/manifest.json*", manifest)
    context.page.route("**/raw.githubusercontent.com/" + repo + "/**/manifest.json*", manifest)
    path = app + "_" + sha + "/" + entry
    context.page.route("**/api.github.com/repos/" + repo + "/contents/" + path + "*", body)
    context.page.route("**/raw.githubusercontent.com/" + repo + "/**/" + path + "*", body)


@given('the public repos named like "{name}" are "{repos}"')
def step_repo_search(context, name, repos):
    items = [{"full_name": r.strip(), "name": r.strip().split("/")[1], "owner": {"login": r.strip().split("/")[0]},
              "pushed_at": "2026-12-0%dT00:00:00Z" % (i + 1)} for i, r in enumerate(repos.split(","))]

    def fulfill(route):
        route.fulfill(status=200, content_type="application/json", body=json.dumps({"items": items}))
    context.page.route("**/api.github.com/search/repositories*", fulfill)


@then('the page shows "{text}"')
def step_page_shows(context, text):
    # 'the page shows "X" in "id"' is module08's narrower step: this one, a
    # then-step, is matched first and would read the whole tail as text.
    if '" in "' in text:
        text, cid = text.split('" in "', 1)
        expect(context.page.locator('[data-lc-id="%s"]' % cid).first).to_contain_text(text, timeout=20_000)
        return
    expect(context.page.locator("body")).to_contain_text(text, timeout=20_000)
