import re
from behave import given, when, then
from playwright.sync_api import expect


def _host(context, avatar_id):
    """The fixed overlay element the include appends to <body>."""
    return context.page.locator("#lc-avatar-" + avatar_id)


def _trigger(context, avatar_id):
    return context.page.locator("[data-avt-target='" + avatar_id + "']").first


@then('the avatar overlay "{avatar_id}" is visible')
def step_overlay_visible(context, avatar_id):
    expect(_host(context, avatar_id)).to_be_visible(timeout=15_000)


@when('I click the avatar trigger for "{avatar_id}"')
def step_click_trigger(context, avatar_id):
    # the trigger is a no-op until the avatar has registered itself
    expect(_host(context, avatar_id)).to_be_visible(timeout=15_000)
    trig = _trigger(context, avatar_id)
    trig.wait_for(state="visible", timeout=15_000)
    trig.click()
    context.page.wait_for_timeout(300)


@when('I tap the avatar face "{avatar_id}"')
def step_tap_face(context, avatar_id):
    # the face glides between anchors (1.6s transitions) — a tap mid-air
    # is exactly the user's gesture, so skip the stability wait
    _host(context, avatar_id).locator(".lc-avatar-char").click(force=True)
    context.page.wait_for_timeout(300)


@then('the paused remote of "{avatar_id}" offers prev, play, next and replay')
def step_remote_offers(context, avatar_id):
    ctl = _host(context, avatar_id).locator(".lc-avatar-ctl")
    expect(ctl).to_be_visible(timeout=5_000)
    for verb in ("prev", "play", "next", "replay"):
        expect(ctl.locator("[data-avt='%s']" % verb)).to_be_visible()


@when('I press "{verb}" on the paused remote of "{avatar_id}"')
def step_press_remote(context, verb, avatar_id):
    _host(context, avatar_id).locator("[data-avt='%s']" % verb).click()
    context.page.wait_for_timeout(300)


@then('the paused remote of "{avatar_id}" is hidden')
def step_remote_hidden(context, avatar_id):
    expect(_host(context, avatar_id).locator(".lc-avatar-ctl")).to_be_hidden()


@then('the avatar overlay "{avatar_id}" rides above the topbar')
def step_above_topbar(context, avatar_id):
    z = context.page.evaluate(
        """(id) => {
             const host = document.getElementById('lc-avatar-' + id);
             const bar = document.getElementById('lc-topbar');
             return { host: parseInt(getComputedStyle(host).zIndex || 0),
                      bar: bar ? parseInt(getComputedStyle(bar).zIndex || 0) : 0 };
           }""", avatar_id)
    assert z["host"] > z["bar"], "guide z %s under topbar z %s" % (z["host"], z["bar"])


@then('the avatar trigger for "{avatar_id}" shows the stop label')
def step_trigger_stop_label(context, avatar_id):
    expect(_trigger(context, avatar_id)).to_have_class(
        re.compile(r"playing"), timeout=5_000
    )


@then('the avatar "{avatar_id}" shows a "{selector}" character')
def step_avatar_char_kind(context, avatar_id, selector):
    # the character graphic appears only after its runtime (Rive/Lottie)
    # loads from the CDN — allow time for that round trip
    expect(_host(context, avatar_id).locator(selector)).to_be_visible(
        timeout=20_000
    )


@then('the avatar "{avatar_id}" is in the "{state}" state')
def step_avatar_state(context, avatar_id, state):
    expect(_host(context, avatar_id)).to_have_attribute(
        "data-state", state, timeout=5_000
    )


@when("I open the guide's ask panel")
def step_open_ask_panel(context):
    # the learner's path: tap the docked guide, then its 💬 Ask item
    # the menu opens from the guide's own seed button (clicking elsewhere on
    # the host builds the menu but leaves it closed)
    seed = context.page.locator(".lc-guide-seed").first
    seed.wait_for(state="visible", timeout=20_000)
    seed.click()
    ask = context.page.get_by_text("💬 Ask", exact=False).first
    ask.wait_for(state="visible", timeout=10_000)
    ask.click()
    context.page.wait_for_selector(".lc-guide-ask", timeout=10_000)


@then("the key prompt names the AI provider, not GitHub")
def step_prompt_names_provider(context):
    txt = context.page.locator(".lc-guide-ask").inner_text()
    ph = context.page.get_attribute(".lc-guide-ask input[type=password]", "placeholder") or ""
    assert "GitHub" not in txt, "the guide still asks for a GitHub token: %s" % txt
    assert not ph.startswith("ghp_"), "placeholder still a GitHub PAT: %s" % ph


@then("the saved-password identity matches the agents'")
def step_identity_matches(context):
    user = context.page.get_attribute(".lc-guide-ask input[name=username]", "value")
    assert user and user.startswith("lc-"), \
        "keychain identity is %r — autofill will not find the saved key" % user


@when("I click where the hidden avatar face sits")
def step_click_ghost(context):
    host = context.page.locator(".lc-avatar-host").first
    host.wait_for(state="attached", timeout=20_000)
    # docked idle: the host is opacity 0 but still laid out at fixed
    # coordinates — a real mouse click at its center is exactly what a
    # learner aiming at a button underneath delivers
    box = context.page.evaluate(
        """() => { const c = document.querySelector('.lc-avatar-char');
                   const r = c.getBoundingClientRect();
                   return { x: r.left + r.width / 2, y: r.top + r.height / 2 }; }"""
    )
    context.page.mouse.click(box["x"], box["y"])
    context.page.wait_for_timeout(600)


@then("the avatar did not start playing")
def step_avatar_not_playing(context):
    playing = context.page.evaluate(
        """() => { const a = window._lcAvatars && window._lcAvatars.guide;
                   return !!(a && a.playing); }"""
    )
    assert not playing, "the ghost face swallowed the click and started the tour"


# ── a cut-off answer must never be filed ──────────────────────────────────
# The model can stop at max_tokens mid-sentence. Speaking the fragment is
# fine; committing it into the page (and voicing it) is not.

def _stub_completion(context, text, finish_reason):
    import json as _json

    body = _json.dumps({
        "choices": [{
            "message": {"content": text},
            "finish_reason": finish_reason,
        }],
        "usage": {"total_tokens": 11},
    })
    # WHAT WAS SENT matters as much as what came back: author mode is a
    # sentence added to the system prompt, so the request body is where a
    # learner-turned-author shows up.
    context.model_calls = []

    def _answer(route):
        try:
            context.model_calls.append(route.request.post_data or "")
        except Exception:
            pass
        route.fulfill(status=200, content_type="application/json", body=body)

    context.page.route("**/chat/completions*", _answer)


@given('the model endpoint stops mid-answer with "{text}"')
def step_stub_truncated(context, text):
    _stub_completion(context, text, "length")


@given('the model endpoint answers in full with "{text}"')
def step_stub_complete(context, text):
    _stub_completion(context, text, "stop")


# ── a wobble ends in a 🔁 chip, not a dead end ────────────────────────────
# The ladder already retries a 5xx twice on its own (agent.md, RETRY_MS) —
# so any wobble the GUIDE ever surfaces is three failed calls in a row.
# The stub serves exactly that shape: the first ask burns out in 503s,
# and the next call — the learner's 🔁 tap — gets the answer.

@given('the model endpoint wobbles out, then answers in full with "{text}"')
def step_stub_wobble(context, text):
    import json as _json

    ok = _json.dumps({
        "choices": [{"message": {"content": text}, "finish_reason": "stop"}],
        "usage": {"total_tokens": 11},
    })
    err = _json.dumps({"error": {"message": "The model is overloaded."}})
    context.model_calls = []

    def _answer(route):
        try:
            context.model_calls.append(route.request.post_data or "")
        except Exception:
            pass
        if len(context.model_calls) <= 3:
            route.fulfill(status=503, content_type="application/json", body=err)
        else:
            route.fulfill(status=200, content_type="application/json", body=ok)

    context.page.route("**/chat/completions*", _answer)


@given('the model endpoint answers the day-quota wall once, then in full with "{text}"')
def step_stub_quota_once(context, text):
    """A 429 is never retried by the ladder — one call, one wall — so the
    stub only has to fail once before the 🔁 tap finds the answer."""
    import json as _json

    ok = _json.dumps({
        "choices": [{"message": {"content": text}, "finish_reason": "stop"}],
        "usage": {"total_tokens": 11},
    })
    wall = _json.dumps([{"error": {
        "code": 429, "status": "RESOURCE_EXHAUSTED",
        "message": "Quota exceeded for quota metric 'Generate requests per day'"}}])
    context.model_calls = []

    def _answer(route):
        try:
            context.model_calls.append(route.request.post_data or "")
        except Exception:
            pass
        if len(context.model_calls) <= 1:
            route.fulfill(status=429, content_type="application/json", body=wall)
        else:
            route.fulfill(status=200, content_type="application/json", body=ok)

    context.page.route("**/chat/completions*", _answer)


@then('the guide speaks "{snippet}"')
def step_guide_speaks(context, snippet):
    context.page.wait_for_function(
        """(w) => {
          const b = document.querySelector('.lc-avatar-speech');
          return !!(b && b.textContent.indexOf(w) >= 0);
        }""",
        arg=snippet, timeout=20_000)


@then("the guide offers the retry chip with a warning")
def step_retry_chip_offered(context):
    # the ladder's own two retries (1.5s + 4s) run first — wait them out
    context.page.wait_for_selector(
        ".lc-avatar-retry [data-avt=retry]", timeout=20_000)
    bubble = context.page.locator(".lc-avatar-speech").first.inner_text()
    assert "⚠" in bubble, "no warning spoken; bubble was %r" % bubble
    assert "🔁" in bubble, "the bubble never points at the chip: %r" % bubble


@when("I tap the guide's retry chip")
def step_tap_retry(context):
    context.page.click(".lc-avatar-retry [data-avt=retry]")


@then('the guide speaks "{word}" and the chip is gone')
def step_retry_recovered(context, word):
    context.page.wait_for_function(
        """(w) => {
          const b = document.querySelector('.lc-avatar-speech');
          return !!(b && b.textContent.indexOf(w) >= 0) &&
                 !document.querySelector('.lc-avatar-retry');
        }""",
        arg=word, timeout=20_000)


@given("the editor is connected as the author")
def step_editor_connected(context):
    context.page.add_init_script(
        "localStorage.setItem('lc_ed_pat','ghp_author');"
        "localStorage.setItem('lc_ed_repo','acme/demo');"
    )


@when('I ask the guide "{question}"')
def step_ask_guide(context, question):
    context.execute_steps("When I open the guide's ask panel")
    panel = context.page.locator(".lc-guide-ask")
    panel.locator("textarea").fill(question)
    panel.locator("button").click()
    # let the stubbed answer arrive and the guide start speaking
    context.page.wait_for_timeout(1_200)


def _open_dock_menu(context):
    """The seed TOGGLES the menu, so clicking blind can close one that is
    already open and read an empty menu as 'the item is absent'."""
    seed = context.page.locator(".lc-guide-seed").first
    seed.wait_for(state="visible", timeout=20_000)
    menu = context.page.locator(".lc-guide-menu.open")
    for _ in range(3):
        if menu.count():
            return
        seed.click()
        context.page.wait_for_timeout(400)
    assert menu.count(), "the guide's dock menu never opened"


def _dock_menu_text(context):
    """The dock menu renders its items as one run of text, so read the menu
    rather than trying to locate an item by its own label."""
    _open_dock_menu(context)
    return context.page.evaluate(
        "() => Array.from(document.querySelectorAll('.lc-guide-menu'))"
        ".map(m => m.textContent).join(' ')"
    ) or ""


@then("the guide does not offer to keep the answer")
def step_no_keep(context):
    menu = _dock_menu_text(context)
    assert "Keep & voice" not in menu, (
        f"a cut-off answer was offered for keeping; menu was {menu!r}")


@then("the guide offers to keep the answer")
def step_offers_keep(context):
    menu = _dock_menu_text(context)
    assert "Keep & voice" in menu, (
        f"a complete answer was not offered for keeping; menu was {menu!r}")


@then('the guide never says "{snippet}"')
def step_never_says(context, snippet):
    spoken = context.page.evaluate(
        "() => Array.from(document.querySelectorAll('.lc-avatar-speech'))"
        ".map(n => n.textContent).join(' ')"
    )
    assert snippet.lower() not in (spoken or "").lower(), (
        f"the guide read the truncation notice aloud: {spoken!r}")


@given('the "{name}" bot is available')
def step_stub_bot(context, name):
    """loadBot fetches <name>.md (course _bots/, lab bots/, site docs/bots/) — stub it
    or the guide answers 'bot could not be loaded' and never reaches the model."""
    body = (
        "# Stub bot\n\n"
        "```yaml\n"
        f"name: {name}\n"
        "temperature: 0.2\n"
        "max_tokens: 700\n"
        "```\n\n"
        "You are a stub tutor used by the test suite.\n"
    )

    def fulfill(route):
        route.fulfill(status=200, content_type="text/plain; charset=utf-8",
                      body=body)

    # every place the engine looks: a course's _bots/, the lab's bots/, docs/bots/
    context.page.route(re.compile(r".*(raw\.githubusercontent\.com|api\.github\.com/repos)/.*\b_?bots/"
                                  + re.escape(name) + r"\.md([?#].*)?$"), fulfill)


# ── studio voice resolution across mounts ─────────────────────────────────
# The manifest namespaces recordings by the page's mount path; benches mount
# the same course elsewhere. These steps pin that a recording survives the
# move — and that only URL RESOLUTION is asserted, not decode: the fixture
# mp3 is a stub, and the src being set is what separates studio from TTS.

import hashlib
import json as _json

# 12 sync-framed bytes repeated — enough for <audio> to accept a src;
# playback decode is not part of the contract under test.
_SILENT_MP3 = (bytes([0xFF, 0xE3, 0x18, 0xC4]) + bytes(20)) * 12


@given('the voice manifest maps "{text}" to "{file}" under the mount "{slug}" for avatar "{aid}"')
def step_vox_manifest(context, text, file, slug, aid):
    key = hashlib.sha1(text.strip().encode()).hexdigest()[:16]
    body = _json.dumps({slug: {aid: {key: file}}})
    context.page.route(
        "**/assets/audio/vox.json*",
        lambda r: r.fulfill(status=200, content_type="application/json",
                            body=body),
    )


@given('the voice manifest shelves "{text}" as "{file}" under "{slug}" and as "{file2}" under "{slug2}" for avatar "{aid}"')
def step_vox_manifest_two(context, text, file, slug, file2, slug2, aid):
    """two shelves for the same line — the exact slug must win, so the one the
    engine computes is visible in which file it picks"""
    key = hashlib.sha1(text.strip().encode()).hexdigest()[:16]
    body = _json.dumps({slug: {aid: {key: file}}, slug2: {aid: {key: file2}}})
    context.page.route(
        "**/assets/audio/vox.json*",
        lambda r: r.fulfill(status=200, content_type="application/json",
                            body=body),
    )


@given('the studio file "{file}" is served')
def step_serve_mp3(context, file):
    context.page.route(
        "**/assets/audio/" + file + "*",
        lambda r: r.fulfill(status=200, content_type="audio/mpeg",
                            body=_SILENT_MP3),
    )


@given('the studio file "{file}" is served as a page that never plays')
def step_serve_stalled(context, file):
    """what a not-yet-published mp3 looks like from the page: a 200 that is
    not audio — some browsers never raise `error` on it"""
    context.page.route(
        "**/assets/audio/" + file + "*",
        lambda r: r.fulfill(status=200, content_type="text/html",
                            body="<html><body>not here yet</body></html>"),
    )


@then('the guide moves on to "{snippet}" within {secs:d} seconds')
def step_guide_moves_on(context, snippet, secs):
    context.page.wait_for_function(
        """(w) => {
          const b = document.querySelector('.lc-avatar-speech');
          return !!(b && b.textContent.indexOf(w) >= 0);
        }""",
        arg=snippet, timeout=secs * 1000)


@then('the avatar "{avatar_id}" speaks from the studio file "{file}"')
def step_speaks_from_studio(context, avatar_id, file):
    """The line resolved to the committed mp3 — TTS never sets audioEl.src."""
    context.page.wait_for_function(
        """([id, f]) => {
          const av = window._lcAvatars && window._lcAvatars[id];
          const a = av && (av.audioEl || av.voiceAudio);
          return !!(a && a.src && a.src.indexOf(f) >= 0);
        }""",
        arg=[avatar_id, file],
        timeout=15_000,
    )


@given("the AI provider key is connected")
def step_provider_key(context):
    """lcBotAsk keeps the model key under its own keychain identity; the
    guide only offers a question box once it is there."""
    context.page.add_init_script(
        "localStorage.setItem('lc_ai_key_gemini', 'test-key');"
        "localStorage.setItem('lc_agent_key', 'test-key');"
    )


@then("the ask panel says it is in author mode")
def step_author_mode_hint(context):
    # ownership is a request: the line is written when GitHub has answered, so
    # wait for it (pedia read the panel before the answer, 2026-12-26)
    expect(context.page.locator(".lc-guide-ask")).to_contain_text(
        re.compile("author mode", re.I), timeout=10_000)


@then("the ask panel shows the day's AI spend")
def step_panel_spend(context):
    """The author is the heaviest user of every page they write, so the count
    is in front of them before they ask again."""
    txt = context.page.locator(".lc-guide-ask").inner_text()
    assert "📊" in txt, txt
    assert "question" in txt.lower() or "token" in txt.lower(), txt


# ── author mode is ownership, not a key ────────────────────────────────────
# Every onboarded learner holds an editor key — it is how their own bench
# saves. The question that separates them from the author is the one X-ray
# already asks: can this viewer PUSH to the repo the material came from?

def _stub_repo_push(context, repo, can_push):
    context.page.route(
        "**/api.github.com/repos/" + repo,
        lambda r: r.fulfill(status=200, content_type="application/json",
                            body=_json.dumps({"permissions": {"push": can_push}})))


@given('the viewer can push to "{repo}"')
def step_can_push(context, repo):
    _stub_repo_push(context, repo, True)


@given('the viewer cannot push to "{repo}"')
def step_cannot_push(context, repo):
    _stub_repo_push(context, repo, False)


@given("a learner key is connected to their own bench")
def step_learner_key(context):
    context.page.add_init_script(
        "localStorage.setItem('lc_ed_pat','ghp_learner');"
        "localStorage.setItem('lc_ed_repo','zamm-learner/bench');")


@then("the ask panel is not in author mode")
def step_no_author_hint(context):
    context.page.wait_for_timeout(600)   # the ownership answer is a request
    txt = context.page.locator(".lc-guide-ask").inner_text()
    assert "author mode" not in txt.lower(), txt


@then("the question reached the model without the author's licence")
def step_no_direct_licence(context):
    calls = getattr(context, "model_calls", [])
    assert calls, "the model was never asked"
    joined = " ".join(calls)
    assert "course AUTHOR" not in joined, joined[:400]


@then('the question reached the model with Doc\'s rule "{rule}"')
def step_doc_rule(context, rule):
    calls = getattr(context, "model_calls", [])
    assert calls, "the model was never asked"
    joined = " ".join(calls).replace("**", "")
    assert rule in joined, "Doc's briefing lost the rule: " + joined[:400]


@then("the question reached the model with the author's licence")
def step_direct_licence(context):
    calls = getattr(context, "model_calls", [])
    assert calls, "the model was never asked"
    joined = " ".join(calls)
    assert "course AUTHOR" in joined, joined[:400]


@when('I ask "{question}" in the open panel')
def step_ask_in_open_panel(context, question):
    """The panel is already open (a hint was just read off it) — opening it
    again would click a menu the open panel covers."""
    panel = context.page.locator(".lc-guide-ask")
    panel.locator("textarea").fill(question)
    panel.locator("button").first.click()
    context.page.wait_for_timeout(1_200)


@when('I pick "{title}" from the guide\'s menu')
def step_pick_story(context, title):
    _open_dock_menu(context)
    item = context.page.locator(".lc-guide-menu.open button", has_text=title).first
    expect(item).to_be_visible(timeout=5_000)
    item.click()


@then('the gear is showing on "{elid}"')
def step_gear_on(context, elid):
    """the ⚙️ badge sits on the part's corner, the page in X-ray, nothing opened"""
    gear = context.page.locator("#lcx-gear")
    expect(gear).to_be_visible(timeout=10_000)
    expect(gear).to_have_text("⚙️")
    near = context.page.evaluate("""(id) => {
      const g = document.getElementById('lcx-gear').getBoundingClientRect();
      const el = document.querySelector('[data-lc-id="' + id + '"]').getBoundingClientRect();
      return Math.abs(g.left - el.right) < 40 && Math.abs(g.top - el.top) < 40; }""", elid)
    assert near, "the gear is not on the part's corner"
    assert context.page.locator("#lcx-content").count() == 0 or not context.page.locator("#lcx-content").is_visible(), "the editor opened by itself"


@then("every stop of the guide's tour exists on the page, and every verb is known")
def step_tour_stops_exist(context):
    context.page.wait_for_function("() => window._lcAvatars && window._lcAvatars.guide && window._lcAvatars.guide.script.length", timeout=20_000)
    # folded sections render lazily: unfold them all, as the tour's own open verb would
    context.page.evaluate("() => document.querySelectorAll('.lc-accordion details').forEach(d => { d.open = true; })")
    context.page.wait_for_timeout(1500)
    got = context.page.evaluate("""() => {
      const av = window._lcAvatars.guide;
      const missing = [], unknown = [];
      av.script.forEach(l => {
        if (l.at && !window.lcAvatarResolve(l.at)) missing.push(l.at);
        if (l.do && !(window.lcVerbs && window.lcVerbs.has ? window.lcVerbs.has(l.do) : true)) unknown.push(l.do);
      });
      return { n: av.script.length, missing, unknown }; }""")
    assert got["n"] >= 6, got
    assert not got["missing"], "stops the page lacks: " + ", ".join(got["missing"])
    assert not got["unknown"], "verbs the engine lacks: " + ", ".join(got["unknown"])


@then("a ▶ button on top offers Doc's tour")
def step_trigger_on_top(context):
    trig = context.page.locator(".lc-avatar-trigger, [data-lc-avatar-trigger], .avatar_trigger").first
    expect(trig).to_be_visible(timeout=10_000)
    expect(trig).to_contain_text("Doc")
    # on top: before the first h2 of the page
    above = context.page.evaluate("""() => { const t = document.querySelector('.lc-avatar-trigger, [data-lc-avatar-trigger], .avatar_trigger');
      const h = document.querySelector('.markdown-body h2'); return !!(t && h) && !!(t.compareDocumentPosition(h) & Node.DOCUMENT_POSITION_FOLLOWING); }""")
    assert above, "the tour button is not above the first section"


@when('I pick the guide\'s story "{title}"')
def step_pick_story(context, title):
    _open_dock_menu(context)
    item = context.page.locator(".lc-guide-menu.open *", has_text=title).last
    item.click()
    context.page.wait_for_timeout(800)


@when('the guide "{avatar_id}" stands at the top of the screen and says a long line')
def step_long_line_at_top(context, avatar_id):
    context.page.wait_for_function("(id) => !!(window._lcAvatars && window._lcAvatars[id])", arg=avatar_id, timeout=20_000)
    context.page.evaluate("""(id) => {
      const av = window._lcAvatars[id];
      av.host.style.display = 'block'; av.host.style.opacity = '1';
      av.host.style.bottom = 'auto'; av.host.style.top = '6px'; av.host.style.left = '40vw';
      av.bubble.textContent = 'We ask no gold of you. We ask your hand. You know who teaches workers in this land: ' +
        'the trainers, colleges, the workforce crews. Bring us to them. That is all we ask of you.';
      av.bubble.classList.add('visible');
    }""", avatar_id)
    context.page.wait_for_timeout(900)
    context.lc_bubble_of = avatar_id


@then("the whole bubble is on screen, under the character")
def step_bubble_on_screen(context):
    got = context.page.evaluate("""(id) => {
      const av = window._lcAvatars[id];
      const b = av.bubble.getBoundingClientRect(), c = av.char.getBoundingClientRect();
      return { top: b.top, bottom: b.bottom, charBottom: c.bottom, h: window.innerHeight };
    }""", context.lc_bubble_of)
    assert got["top"] >= 0, "the bubble is cut at the top of the screen: %r" % got
    assert got["top"] >= got["charBottom"] - 2 and got["bottom"] <= got["h"], "the bubble did not move under the character: %r" % got


# ── keys kept but deactivated, at the guide's door (2026-12-27) ─────────────
@then('the ask panel offers "{label}" and no box for a key')
def step_panel_offers(context, label):
    panel = context.page.locator(".lc-guide-ask")
    expect(panel.get_by_role("button", name=label)).to_be_visible()
    expect(panel.locator("input")).to_have_count(0)


@when('I take the ask panel\'s "{label}"')
def step_panel_take(context, label):
    context.page.locator(".lc-guide-ask").get_by_role("button", name=label).click()


@then("the ask panel is ready for a question")
def step_panel_ready(context):
    expect(context.page.locator(".lc-guide-ask textarea")).to_be_visible()
