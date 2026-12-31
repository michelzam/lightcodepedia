import os
import re
import json

from behave import given, then, when
from playwright.sync_api import expect

# bound= regression net: the legacy editor binding is pinned by asserting on
# the REQUEST the agent sends (the augmented prompt must carry the editor's
# code) and on the Apply write-back. The expression form asserts the same
# request now carries the evaluated cell value instead.


@given('the recording model endpoint replies with a python fix "{code}"')
def step_recording_model(context, code):
    context.model_asks = []

    def fulfill(route):
        try:
            context.model_asks.append(route.request.post_data or "")
        except Exception:
            context.model_asks.append("")
        body = json.dumps({
            "choices": [{"message": {
                "content": "Try this:\n\n```python\n" + code + "\n```"}}],
            "usage": {"total_tokens": 7},
            "model": "stub-model-9",
        })
        route.fulfill(status=200, content_type="application/json", body=body)

    context.page.route("**/chat/completions*", fulfill)


@when('I ask the "{agent_id}" agent "{prompt}"')
def step_ask_named_agent(context, agent_id, prompt):
    panel = context.page.locator('[data-lc-id="' + agent_id + '"]')
    panel.wait_for(state="attached", timeout=20_000)
    before = panel.locator(".lc-agent-log-entry").count()
    panel.locator(".lc-agent-prompt").fill(prompt)
    panel.locator(".lc-agent-send").click()
    # the visible panel is single-shot; the sitting's ledger appends
    expect(panel.locator(".lc-agent-log-entry")).to_have_count(
        before + 1, timeout=20_000)


@then('the model request carried the editor code "{snippet}"')
def step_request_carried(context, snippet):
    assert context.model_asks, "no model request was recorded"
    assert snippet in context.model_asks[-1], context.model_asks[-1][:600]


@when("I apply the agent's fix")
def step_apply_fix(context):
    btn = context.page.locator(".lc-agent-apply").first
    btn.wait_for(state="visible", timeout=10_000)
    btn.click()


@then('the "{run_id}" editor now holds "{code}"')
def step_editor_holds(context, run_id, code):
    ta = context.page.locator("#lc-pyrun-" + run_id + " .lc-pyrun-code")
    expect(ta).to_have_value(code, timeout=10_000)


@given('the model endpoint rejects with an array-wrapped 404 saying "{message}"')
def step_stub_array_error(context, message):
    body = json.dumps([{"error": {"code": 404, "message": message,
                                  "status": "NOT_FOUND"}}])
    context.page.route(
        "**/chat/completions*",
        lambda r: r.fulfill(status=404, content_type="application/json",
                            body=body))


@then('the desk relays "{message}"')
def step_desk_relays(context, message):
    status = context.page.locator('[data-lc-id="desk"] .lc-agent-status')
    expect(status).to_contain_text(message, timeout=15_000)


@given("this browser already spent AI energy today")
def step_energy_spent_today(context):
    """The day-quota verdict is believed only when OUR meter agrees —
    seed the meter so the wall is real, not a suspected spike."""
    context.page.add_init_script(
        "localStorage.setItem('lc_tokens', JSON.stringify("
        "{day: new Date().toISOString().slice(0,10), tokens: 1200, asks: 3}));")


@given('the model endpoint answers 429 saying "{message}"')
def step_stub_429(context, message):
    body = json.dumps([{"error": {"code": 429, "message": message,
                                  "status": "RESOURCE_EXHAUSTED"}}])
    context.page.route(
        "**/chat/completions*",
        lambda r: r.fulfill(status=429, content_type="application/json",
                            body=body))


# ── the energy key's life on a device ────────────────────────────────────
# Michel, 2026-08-05: the key had to be pasted again after every refresh.
# Storage was never the problem — three paths THREW A VALID KEY AWAY:
# a 403 at any desk, a 403 at the join door, and the door's network catch.
# These pin the survival rules, because a discarded key is invisible until
# a learner is asked for it again.

KEY_SLOT = "lc_ai_key_gemini"


@given('an energy key "{key}" is already saved on this device')
def step_key_preinstalled(context, key):
    context.page.add_init_script(
        "localStorage.setItem(%s, %s);" % (json.dumps(KEY_SLOT), json.dumps(key))
    )


@given('the model endpoint answers with status {status:d} saying "{message}"')
def step_stub_status(context, status, message):
    body = json.dumps([{"error": {"code": status, "message": message}}])
    context.page.route(
        "**/chat/completions*",
        lambda r: r.fulfill(status=status, content_type="application/json",
                            body=body))


@then("the energy key is still saved on this device")
def step_key_kept(context):
    # poll: the wipe happened inside the ask's promise chain, so a bare read
    # could pass simply by looking too early
    context.page.wait_for_timeout(700)
    got = context.page.evaluate("k => localStorage.getItem(k)", KEY_SLOT)
    assert got, "the key was thrown away — a 403 says nothing about the key itself"


@then("the energy key is gone from this device")
def step_key_dropped(context):
    context.page.wait_for_function(
        "k => localStorage.getItem(k) === null", arg=KEY_SLOT, timeout=15_000)


@then("the desk is still connected")
def step_desk_connected(context):
    panel = context.page.locator('[data-lc-id="desk"]')
    expect(panel.locator(".lc-agent-body")).to_be_visible(timeout=15_000)
    expect(panel.locator(".lc-agent-auth")).to_be_hidden(timeout=5_000)


@then("every desk on the page is connected")
def step_all_desks_connected(context):
    panels = context.page.locator(".lc-agent")
    n = panels.count()
    assert n, "no agent panel rendered"
    for i in range(n):
        expect(panels.nth(i).locator(".lc-agent-body")).to_be_visible(timeout=15_000)


@then('the desk asks for a key and explains "{needle}"')
def step_desk_asks_with_reason(context, needle):
    panel = context.page.locator('[data-lc-id="desk"]')
    expect(panel.locator(".lc-agent-auth")).to_be_visible(timeout=15_000)
    # the reason must be ON THE FORM: the chat status line it used to be
    # written to is hidden the moment the key is dropped
    msg = panel.locator(".lc-agent-authmsg")
    expect(msg).to_be_visible(timeout=10_000)
    expect(msg).to_contain_text(needle, timeout=5_000)


@then("course material for a tutor keeps the question and drops the answer")
def step_redaction(context):
    """Every page a tutor reads goes through this rule before it is sent. The
    options survive stripped of their [x]; the note that explains them does
    not, because that note IS the answer in prose."""
    out = context.page.evaluate(
        """() => window.lcRedactAnswers([
             '**Q:** Which part decides whether a card shows?',
             '',
             '- [ ] A form.',
             '- [x] A gate.',
             '- [ ] A query.',
             '',
             '  > The gate reads the date and opens the card.',
             '{: .quiz #which_quiz }'
           ].join('\\n'))""")
    assert out is not None, "the redaction rule is not exposed"
    assert "[x]" not in out and "[X]" not in out, out
    assert "The gate reads the date" not in out, out
    assert "Which part decides" in out, out
    assert "A gate." in out, out


@then("the day's ledger counted {n:d} question")
def step_ledger_count(context, n):
    got = context.page.evaluate("() => window.lcTokens && window.lcTokens.today()")
    assert got, "no ledger"
    assert got["asks"] == n, got
    assert got["tokens"] > 0, got


@then("the ledger's sentence warns that the free key is limited")
def step_ledger_line(context):
    line = context.page.evaluate("() => window.lcTokens.line()")
    assert "token" in line.lower(), line
    assert "limited" in line.lower(), line


@given('the model endpoint refuses on tokens per minute once, waiting {wait}, then answers "{message}"')
def step_stub_tpm_then_ok(context, wait, message):
    """Groq's free-tier wall (Michel, 2026-10-14): the first ask spent most
    of the minute's tokens, the second is refused for a second or two."""
    state = {"n": 0}

    def fulfill(route):
        state["n"] += 1
        if state["n"] == 1:
            route.fulfill(status=429, content_type="application/json",
                          body=json.dumps({"error": {"code": "rate_limit_exceeded", "message":
                              "Rate limit reached for model `openai/gpt-oss-120b` in organization `org_x` "
                              "service tier `on_demand` on tokens per minute (TPM): Limit 8000, Used 5062, "
                              "Requested 5063. Please try again in " + wait + ". Need more tokens?"}}))
        else:
            route.fulfill(status=200, content_type="application/json",
                          body=json.dumps({"choices": [
                              {"message": {"content": message},
                               "finish_reason": "stop"}]}))

    context.page.route("**/chat/completions*", fulfill)


@given('the model endpoint 503s once, then answers "{message}"')
def step_stub_503_then_ok(context, message):
    """A demand spike: the first call wobbles, the next one works."""
    state = {"n": 0}

    def fulfill(route):
        state["n"] += 1
        if state["n"] == 1:
            route.fulfill(status=503, content_type="application/json",
                          body=json.dumps({"error": {"code": 503,
                              "message": "The model is overloaded."}}))
        else:
            route.fulfill(status=200, content_type="application/json",
                          body=json.dumps({"choices": [
                              {"message": {"content": message},
                               "finish_reason": "stop"}]}))

    context.page.route("**/chat/completions*", fulfill)


@given("the learner also holds an openrouter key")
def step_hold_openrouter(context):
    context.page.add_init_script(
        "localStorage.setItem('lc_ai_key_openrouter','sk-or-test')")


@given('the model endpoint always 503s, but openrouter answers "{message}"')
def step_stub_503_forever_openrouter_ok(context, message):
    context.engine_calls = []

    def fulfill(route):
        context.engine_calls.append(route.request.url)
        if "openrouter.ai" in route.request.url:
            route.fulfill(status=200, content_type="application/json",
                          body=json.dumps({"choices": [
                              {"message": {"content": message},
                               "finish_reason": "stop"}]}))
        else:
            route.fulfill(status=503, content_type="application/json",
                          body=json.dumps({"error": {"code": 503,
                              "message": "The model is overloaded."}}))

    context.page.route("**/chat/completions*", fulfill)


@then('the desk answers "{message}"')
def step_desk_answers(context, message):
    bot = context.page.locator('[data-lc-id="desk"] .lc-agent-msg-bot')
    expect(bot).to_contain_text(message, timeout=30_000)


@then("the desk says which engine answered")
def step_desk_names_engine(context):
    status = context.page.locator('[data-lc-id="desk"] .lc-agent-status')
    expect(status).to_contain_text("openrouter.ai", timeout=15_000)


@then("the desk offers the other engine and names whose key pays")
def step_offer_shown(context):
    status = context.page.locator('[data-lc-id="desk"] .lc-agent-status')
    expect(status).to_contain_text("openrouter.ai", timeout=20_000)
    expect(status).to_contain_text("your spending", timeout=5_000)


@when("I accept the other engine")
def step_accept_fallback(context):
    context.page.click('[data-lc-id="desk"] .lc-agent-fallback-yes')


@when("I decline the other engine")
def step_decline_fallback(context):
    context.page.click('[data-lc-id="desk"] .lc-agent-fallback-no', timeout=20_000)
    context.page.wait_for_timeout(1500)


@then("no call reached the other engine")
def step_no_paid_call(context):
    hits = [u for u in getattr(context, "engine_calls", []) if "openrouter.ai" in u]
    assert not hits, "a paid engine was called without consent: %r" % hits


# ── the ring ──────────────────────────────────────────────────────────────

def _ok_reply(text, finish=None):
    choice = {"message": {"content": text}}
    if finish:
        choice["finish_reason"] = finish
    return json.dumps({"choices": [choice], "usage": {"total_tokens": 3}, "model": "stub-model-9"})


@given("the recording model endpoint replies, cut off, with this text:")
@given("the recording model endpoint replies, cut off, with this text")   # behave 1.2.6 (pedia) strips the colon before a docstring; 1.3 keeps it
def step_recording_model_cut(context):
    text = context.text
    context.sent_bodies = []

    def fulfill(route):
        context.sent_bodies.append(json.loads(route.request.post_data or "{}"))
        route.fulfill(status=200, content_type="application/json", body=_ok_reply(text, "length"))

    context.page.route("**/chat/completions*", fulfill)


@then("the desk's ring offers {names}")
def step_ring_offers(context, names):
    want = re.findall(r'"([^"]+)"', names)
    rows = context.page.locator('[data-lc-id="desk"] .lc-agent-ring-row')
    expect(rows).to_have_count(len(want), timeout=20_000)
    got = [rows.nth(i).get_attribute("data-pid") for i in range(len(want))]
    assert got == want, got


@when('I paste "{key}" as the "{pid}" key on the desk')
def step_paste_ring_key(context, key, pid):
    row = context.page.locator('[data-lc-id="desk"] .lc-agent-ring-row[data-pid="%s"]' % pid)
    row.locator("input[type=password]").fill(key)
    row.locator("button[type=submit]").click()


@then('the desk is connected through "{host}"')
def step_connected_through(context, host):
    panel = context.page.locator('[data-lc-id="desk"]')
    expect(panel.locator(".lc-agent-body")).to_be_visible(timeout=10_000)
    expect(panel).to_have_attribute("data-engine", host)
    expect(panel.locator(".lc-agent-warn")).to_contain_text(host)


@given('keys for "{a}" and "{b}" are saved on this device, "{first}" answering first')
def step_two_keys(context, a, b, first):
    context.page.add_init_script(
        "localStorage.setItem('lc_ai_key_%s','k-%s');"
        "localStorage.setItem('lc_ai_key_%s','k-%s');"
        "localStorage.setItem('lc_ai_first','%s');" % (a, a, b, b, first))


@given('keys for "{a}", "{b}" and "{c}" are saved on this device, none answering first')
def step_three_keys(context, a, b, c):
    context.page.add_init_script("".join(
        "localStorage.setItem('lc_ai_key_%s','k-%s');" % (x, x) for x in (a, b, c)))


@then('the guide\'s brain speaks to "{engine}"')
def step_guide_engine(context, engine):
    got = context.page.evaluate("() => window.lcBotAsk.engine().id")
    assert got == engine, got


def _record_hosts(context):
    if not hasattr(context, "asked_hosts"):
        context.asked_hosts = []


@given('every engine answers "{text}" and records who was asked')
def step_every_engine(context, text):
    _record_hosts(context)

    def fulfill(route):
        context.asked_hosts.append(route.request.url.split("/")[2])
        route.fulfill(status=200, content_type="application/json", body=_ok_reply(text))

    context.page.route("**/chat/completions*", fulfill)


@given('"{down}" answers 503 while "{up}" answers "{text}"')
def step_one_down(context, down, up, text):
    _record_hosts(context)

    def fulfill(route):
        host = route.request.url.split("/")[2]
        context.asked_hosts.append(host)
        if host == down:
            route.fulfill(status=503, content_type="application/json",
                          body=json.dumps({"error": {"message": "The service is currently unavailable."}}))
        else:
            route.fulfill(status=200, content_type="application/json", body=_ok_reply(text))

    context.page.route("**/chat/completions*", fulfill)


@then('the question went to "{host}" and never to "{other}"')
def step_went_to(context, host, other):
    assert host in context.asked_hosts, context.asked_hosts
    assert other not in context.asked_hosts, context.asked_hosts


@when('I ask the "{agent_id}" agent "{prompt}", accepting the other engine when offered')
def step_ask_accepting(context, agent_id, prompt):
    panel = context.page.locator('[data-lc-id="' + agent_id + '"]')
    panel.locator(".lc-agent-prompt").fill(prompt)
    import time
    t0 = time.time()
    panel.locator(".lc-agent-send").click()
    # one silent retry (1.5s), then the offer
    yes = panel.locator(".lc-agent-fallback-yes")
    expect(yes).to_be_visible(timeout=20_000)
    context.offer_after = time.time() - t0
    yes.click()
    expect(panel.locator(".lc-agent-log-entry")).to_have_count(1, timeout=20_000)


@then('the agent says "{text}"')
def step_agent_says(context, text):
    expect(context.page.locator('[data-lc-id="desk"] .lc-agent-status')).to_contain_text(text, timeout=10_000)


@then('the question went to "{host}" and never to "{other}" for the answer')
def step_went_to_for_answer(context, host, other):
    # the first engine was asked (and retried) before the switch; the answer came from the other
    assert context.asked_hosts[-1] == host, context.asked_hosts
    assert other in context.asked_hosts, context.asked_hosts


@given('"{down}" answers 503 and "{other}" answers {code:d} "{msg}"')
def step_both_down(context, down, other, code, msg):
    _record_hosts(context)

    def fulfill(route):
        host = route.request.url.split("/")[2]
        context.asked_hosts.append(host)
        status = 503 if host == down else code
        text = "The service is currently unavailable." if host == down else msg
        route.fulfill(status=status, content_type="application/json",
                      body=json.dumps({"error": {"message": text}}))

    context.page.route("**/chat/completions*", fulfill)


@when('I ask the "{agent_id}" agent "{prompt}", accepting the other engine, and it fails too')
def step_ask_accept_fail(context, agent_id, prompt):
    panel = context.page.locator('[data-lc-id="' + agent_id + '"]')
    panel.locator(".lc-agent-prompt").fill(prompt)
    panel.locator(".lc-agent-send").click()
    yes = panel.locator(".lc-agent-fallback-yes")
    expect(yes).to_be_visible(timeout=20_000)
    yes.click()
    expect(panel.locator(".lc-agent-err")).to_be_visible(timeout=20_000)


@then('the agent\'s trail names "{a}" and "{b}"')
def step_trail(context, a, b):
    trail = context.page.locator('[data-lc-id="desk"] .lc-agent-trail')
    expect(trail).to_be_visible(timeout=5_000)
    expect(trail).to_contain_text(a)
    expect(trail).to_contain_text(b)


@given('"{host}" serves only "{model}" and answers "{text}" on it')
def step_engine_serves_only(context, host, model, text):
    _record_hosts(context)
    context.asked_models = []

    def chat(route):
        context.asked_hosts.append(route.request.url.split("/")[2])
        body = json.loads(route.request.post_data or "{}")
        context.asked_models.append(body.get("model"))
        if body.get("model") == model:
            route.fulfill(status=200, content_type="application/json", body=_ok_reply(text))
        else:
            route.fulfill(status=404, content_type="application/json",
                          body=json.dumps({"error": {"message": "The model `%s` does not exist or you do not have access to it." % body.get("model")}}))

    def models(route):
        route.fulfill(status=200, content_type="application/json",
                      body=json.dumps({"data": [{"id": "whisper-large-v3"}, {"id": model}]}))

    context.page.route("https://" + host + "/**/chat/completions*", chat)
    context.page.route("https://" + host + "/**/models*", models)


@then('the desk answered "{text}" with the model "{model}"')
def step_answered_with_model(context, text, model):
    panel = context.page.locator('[data-lc-id="desk"]')
    expect(panel.locator(".lc-agent-msg-bot")).to_contain_text(text, timeout=20_000)
    assert context.asked_models[-1] == model, context.asked_models


@then('the device remembers "{model}" for "{pid}"')
def step_remembers_model(context, model, pid):
    got = context.page.evaluate("(k) => localStorage.getItem(k)", "lc_ai_model_" + pid)
    assert got == model, got


@then('the "{agent_id}" agent\'s box invites the opening line')
def step_box_first(context, agent_id):
    box = context.page.locator('[data-lc-id="' + agent_id + '"] .lc-agent-prompt')
    context.first_placeholder = box.get_attribute("placeholder") or ""
    assert context.first_placeholder, "the box has no placeholder at all"


@then('the "{agent_id}" agent\'s box invites the next move instead')
def step_box_next(context, agent_id):
    box = context.page.locator('[data-lc-id="' + agent_id + '"] .lc-agent-prompt')
    expect(box).not_to_have_attribute("placeholder", context.first_placeholder, timeout=10_000)
    got = box.get_attribute("placeholder") or ""
    assert "Ask" in got and got != context.first_placeholder, got


@then('the "{agent_id}" agent\'s reply is signed by its provider and the model "{model}"')
def step_reply_signed(context, agent_id, model):
    """who answered, beside the tokens — the provider's own model name"""
    panel = context.page.locator('[data-lc-id="' + agent_id + '"]')
    usage = panel.locator(".lc-agent-usage")
    expect(usage).to_contain_text(model, timeout=10_000)
    expect(usage).to_contain_text("tokens")
    assert (usage.get_attribute("data-provider") or ""), "no provider on the usage line"
    entry = panel.locator(".lc-agent-log-entry").last
    assert entry.get_attribute("data-model") == model, entry.get_attribute("data-model")


@then('the first engine "{host}" was asked twice, no more, and the offer came within {secs:d} seconds')
def step_one_retry(context, host, secs):
    """one silent retry, then the next engine — six seconds of nothing was
    the "slow" everyone felt (Michel, 2026-09-19)"""
    n = [h for h in context.asked_hosts if h == host]
    assert len(n) == 2, "the first engine was asked %d times: %r" % (len(n), context.asked_hosts)
    assert context.offer_after <= secs, "the offer took %.1fs" % context.offer_after


@then('the model request carried the instruction "{text}"')
def step_request_carried_system(context, text):
    # ask() leaves the page asynchronously; give the request a moment to go out
    for _ in range(40):
        if any(text in a for a in context.model_asks):
            return
        context.page.wait_for_timeout(250)
    assert False, "no model request carried %r: %r" % (text, [a[:300] for a in context.model_asks])


# ── 🎯 TODO-driven (Michel, 2026-10-06) ──────────────────────────────────

@given("the recording model endpoint replies with this text:")
@given("the recording model endpoint replies with this text")   # behave 1.2.6 (pedia) strips the colon before a docstring; 1.3 keeps it
def step_recording_model_text(context):
    text = context.text
    context.model_asks = []

    def fulfill(route):
        try:
            context.model_asks.append(route.request.post_data or "")
        except Exception:
            context.model_asks.append("")
        body = json.dumps({
            "choices": [{"message": {"content": text}}],
            "usage": {"total_tokens": 7},
            "model": "stub-model-9",
        })
        route.fulfill(status=200, content_type="application/json", body=body)

    context.page.route("**/chat/completions*", fulfill)


@then('the model request named the TODO lines "{a}" and "{b}"')
def step_request_named_todos(context, a, b):
    assert context.model_asks, "no request reached the model"
    ask = context.model_asks[-1]
    assert "The TODO lines in the program" in ask and a in ask and b in ask, ask[-700:]


@then('the "{agent_id}" agent offers no Apply button')
def step_no_apply(context, agent_id):
    assert context.page.locator('[data-lc-id="' + agent_id + '"] .lc-agent-apply').count() == 0, \
        "an Apply button — a TODO-driven tutor never replaces code"


@then('the "{agent_id}" agent offers to add the piece under "{todo}"')
def step_offers_piece(context, agent_id, todo):
    btn = context.page.locator('[data-lc-id="' + agent_id + '"] .lc-agent-add-todos').first
    expect(btn).to_be_visible(timeout=10_000)
    expect(btn).to_contain_text("under «" + todo + "»")


@when("I add the agent's piece to the editor")
def step_add_piece(context):
    btn = context.page.locator(".lc-agent-add-todos").first
    btn.wait_for(state="visible", timeout=10_000)
    btn.click()
    context.page.wait_for_timeout(500)


@then('the "{run_id}" editor holds, in order, "{a}", "{b}", "{c}", "{d}"')
def step_editor_order(context, run_id, a, b, c, d):
    ta = context.page.locator("#lc-pyrun-" + run_id + " .lc-pyrun-code")
    code = ta.input_value()
    pos = [code.find(x) for x in (a, b, c, d)]
    assert all(p >= 0 for p in pos), "missing line(s): %r in\n%s" % ([x for x, p in zip((a, b, c, d), pos) if p < 0], code)
    assert pos == sorted(pos), "lines out of order: %r in\n%s" % (pos, code)
    assert ("\n    " + b) in code, "the piece did not take the indentation of the TODO it quotes:\n" + code


@then('the "{run_id}" editor still holds "{line}"')
def step_editor_still(context, run_id, line):
    code = context.page.locator("#lc-pyrun-" + run_id + " .lc-pyrun-code").input_value()
    assert line in code, "a line of the student's was lost: %r\n%s" % (line, code)


@when('I run the check "{fid}"')
def step_run_check(context, fid):
    """Press ▶ on one feature card and wait for its verdict — the learner's act."""
    card = context.page.locator('.lc-feature[data-lc-id="' + fid + '"]').first
    card.wait_for(state="attached", timeout=20_000)
    context.page.evaluate("""() => document.querySelectorAll('.lc-slide').forEach(s => { s.removeAttribute('hidden'); s.style.display='block'; })""")
    card.locator(".lc-feature-run, .lc-feature-run-btn").first.click(timeout=10_000)
    import time
    for _ in range(60):
        if (card.get_attribute("data-status") or "") in ("passing", "failing"):
            return
        context.page.wait_for_timeout(500)
    raise AssertionError("the check never settled: %r" % card.get_attribute("data-status"))


@then('the model request carried the check "{fid}" as RED with the step "{needle}"')
def step_request_carried_check(context, fid, needle):
    assert context.model_asks, "no request reached the model"
    ask = context.model_asks[-1]
    assert ("check (#" + fid + "): RED") in ask, ask[-900:]
    assert needle in ask, "the red step's message is not in the request: " + ask[-900:]


@then('the model request carried the check "{fid}" as GREEN')
def step_request_carried_green(context, fid):
    assert context.model_asks, "no request reached the model"
    ask = context.model_asks[-1]
    assert ("check (#" + fid + "): GREEN") in ask, ask[-900:]


# ── ⤵ follow-up ──────────────────────────────────────────────────────────

@when('I follow up on the "{agent_id}" agent\'s answer')
def step_follow_up(context, agent_id):
    btn = context.page.locator('[data-lc-id="' + agent_id + '"] .lc-agent-followup').first
    btn.wait_for(state="visible", timeout=10_000)
    btn.click()
    expect(context.page.locator('[data-lc-id="' + agent_id + '"] .lc-agent-followup-note')).to_be_visible(timeout=5_000)


@then('the model request carried the follow-up "{q}" with its answer "{a}" and the new question "{n}"')
def step_request_followup(context, q, a, n):
    assert len(context.model_asks) >= 2, "two requests were expected, got %d" % len(context.model_asks)
    ask = context.model_asks[-1]
    for needle in ("Earlier I asked: " + q, "You answered:", a, "Now I ask: " + n):
        assert needle in ask, "missing %r in the request:\n%s" % (needle, ask[-900:])


@then("the follow-up chip is gone")
def step_followup_gone(context):
    assert context.page.locator(".lc-agent-followup-note").count() == 0, "the follow-up chip is still armed"


@then('the "{agent_id}" agent\'s answer shows three areas: a direction, a question back, an example')
def step_three_areas(context, agent_id):
    bot = context.page.locator('[data-lc-id="' + agent_id + '"] .lc-agent-msg-bot.lc-agent-tutor').first
    expect(bot).to_be_visible(timeout=10_000)
    d = bot.locator(".lc-agent-direction"); q = bot.locator(".lc-agent-question"); x = bot.locator(".lc-agent-example")
    assert d.count() == 1 and "ruler" in d.inner_text(), "no direction area: %r" % bot.inner_text()[:300]
    assert q.count() == 1 and "for loop" in q.inner_text(), "no question area: %r" % bot.inner_text()[:300]
    assert x.count() == 1 and "alphabet" in x.inner_text(), "no example area: %r" % bot.inner_text()[:300]
    # the ⬇ Add button sits inside the example area, not under the whole bubble
    assert x.locator(".lc-agent-add-todos").count() == 1, "the add button is not in the example area"
    # the model's own "## Direction" headings are the areas' labels — never shown twice
    assert bot.locator("h1, h2, h3, h4").count() == 0, "a heading survived inside an area: %r" % bot.inner_text()[:300]


# ── 🔋 what is left, and when it refills ─────────────────────────────────

@given('a quota-telling model endpoint replies with a python fix "{code}", "{asks}" and "{tokens}"')
def step_recording_model_quota(context, code, asks, tokens):
    """asks = "987/1000 asks, 2h10m5s" · tokens = "6400/8000 tokens, 42.5s" — Groq's headers."""
    import re as _re
    a = _re.match(r"(\d+)/(\d+) asks, (\S+)", asks); t = _re.match(r"(\d+)/(\d+) tokens, (\S+)", tokens)
    headers = {
        "x-ratelimit-remaining-requests": a.group(1), "x-ratelimit-limit-requests": a.group(2), "x-ratelimit-reset-requests": a.group(3),
        "x-ratelimit-remaining-tokens": t.group(1), "x-ratelimit-limit-tokens": t.group(2), "x-ratelimit-reset-tokens": t.group(3),
        "access-control-expose-headers": "x-ratelimit-remaining-requests, x-ratelimit-limit-requests, x-ratelimit-reset-requests, x-ratelimit-remaining-tokens, x-ratelimit-limit-tokens, x-ratelimit-reset-tokens",
    }
    context.model_asks = []

    def fulfill(route):
        context.model_asks.append(route.request.post_data or "")
        body = json.dumps({"choices": [{"message": {"content": "Try this:\n\n```python\n" + code + "\n```"}}],
                           "usage": {"total_tokens": 7}, "model": "stub-model-9"})
        route.fulfill(status=200, content_type="application/json", headers=headers, body=body)

    context.page.route("**/chat/completions*", fulfill)


@then('the "{agent_id}" desk says "{a}" and "{b}"')
def step_desk_quota(context, agent_id, a, b):
    line = context.page.locator('[data-lc-id="' + agent_id + '"] .lc-agent-quota').first
    expect(line).to_be_visible(timeout=10_000)
    text = line.inner_text()
    assert a in text and b in text, "quota line: %r" % text


@then("the last quota reading is kept on this device for the engine")
def step_quota_kept(context):
    kept = context.page.evaluate("() => JSON.parse(localStorage.getItem('lc_quota') || '{}')")
    assert kept, "nothing kept"
    q = list(kept.values())[0]
    assert q.get("asks_left") == 987 and q.get("tokens_left") == 6400 and q.get("asks_reset_at"), q


# ── where the piece goes: the cursor, or the selection ───────────────────

def _place(context, run_id, line, select):
    context.page.evaluate(
        """([rid, line, select]) => {
             const ta = document.querySelector('#lc-pyrun-' + rid + ' .lc-pyrun-code');
             const i = ta.value.indexOf(line);
             if (i < 0) throw new Error('line not found: ' + line);
             const ls = ta.value.lastIndexOf('\\n', i) + 1, le = ta.value.indexOf('\\n', i);
             ta.focus();
             if (select) ta.setSelectionRange(ls, le < 0 ? ta.value.length : le);
             else ta.setSelectionRange(i + line.length, i + line.length);
             ta.dispatchEvent(new Event('select')); ta.dispatchEvent(new Event('keyup'));
           }""", [run_id, line, select])
    context.page.wait_for_timeout(200)


@when('I put the cursor on the line "{line}" of the "{run_id}" editor')
def step_cursor_on(context, line, run_id):
    _place(context, run_id, line, False)


@when('I select the line "{line}" of the "{run_id}" editor')
def step_select_line(context, line, run_id):
    _place(context, run_id, line, True)


@then('the "{agent_id}" agent\'s button reads "{label}"')
def step_button_reads(context, agent_id, label):
    btn = context.page.locator('[data-lc-id="' + agent_id + '"] .lc-agent-add-todos').first
    expect(btn).to_contain_text(label, timeout=5_000)


@then('the "{run_id}" editor no longer holds "{line}"')
def step_editor_lost(context, run_id, line):
    code = context.page.locator("#lc-pyrun-" + run_id + " .lc-pyrun-code").input_value()
    assert line not in code, "still there: %r\n%s" % (line, code)


@when('I undo in the "{run_id}" editor')
def step_undo_in_editor(context, run_id):
    ta = context.page.locator("#lc-pyrun-" + run_id + " .lc-pyrun-code")
    ta.focus()
    context.page.keyboard.press("Control+z")
    context.page.wait_for_timeout(300)


@then('the "{agent_id}" agent\'s answer wears its face "{icon}"')
def step_answer_face(context, agent_id, icon):
    bot = context.page.locator('[data-lc-id="' + agent_id + '"] .lc-agent-msg-bot').first
    expect(bot).to_be_visible(timeout=10_000)
    assert bot.inner_text().lstrip().startswith(icon), "the answer opens with %r" % bot.inner_text()[:12]


@given('a key for "{pid}" is saved on this device')
def step_one_key(context, pid):
    context.page.add_init_script(
        "localStorage.setItem('lc_ai_key_%s','k-%s'); localStorage.setItem('lc_ai_first','%s');" % (pid, pid, pid))


@given('the device remembered "{model}" for "{pid}"')
def step_remembered_model(context, model, pid):
    context.page.add_init_script("localStorage.setItem('lc_ai_model_%s', %s);" % (pid, json.dumps(model)))


@given('"{host}" wants credits for "{paid}" and answers "{text}" on "{free}"')
def step_engine_bills_one(context, host, paid, text, free):
    _record_hosts(context)
    context.asked_models = []

    def chat(route):
        context.asked_hosts.append(route.request.url.split("/")[2])
        body = json.loads(route.request.post_data or "{}")
        context.asked_models.append(body.get("model"))
        if body.get("model") == free:
            route.fulfill(status=200, content_type="application/json", body=_ok_reply(text))
        elif body.get("model") == paid:
            route.fulfill(status=402, content_type="application/json",
                          body=json.dumps({"error": {"message": "Insufficient credits. This account never purchased credits. Make sure your key is on the correct account or org, and if so, purchase more at https://openrouter.ai/settings/credits", "code": 402}}))
        else:
            route.fulfill(status=404, content_type="application/json",
                          body=json.dumps({"error": {"message": "No endpoints found for %s." % body.get("model")}}))

    def models(route):
        route.fulfill(status=200, content_type="application/json",
                      body=json.dumps({"data": [{"id": paid, "pricing": {"prompt": "0.0000003", "completion": "0.0000012"}},
                                                {"id": free, "pricing": {"prompt": "0", "completion": "0"}}]}))

    context.page.route("https://" + host + "/**/chat/completions*", chat)
    context.page.route("https://" + host + "/**/models*", models)


@then('the device no longer remembers a model for "{pid}"')
def step_forgot_model(context, pid):
    got = context.page.evaluate("(k) => localStorage.getItem(k)", "lc_ai_model_" + pid)
    assert got is None, got


@then('the "{pad_id}" pad holds, in order, "{a}", "{b}", "{c}", "{d}"')
def step_pad_order(context, pad_id, a, b, c, d):
    ta = context.page.locator("[data-lc-id='" + pad_id + "'] .lc-mdpad-in")
    code = ta.input_value()
    pos = [code.find(x) for x in (a, b, c, d)]
    assert all(p >= 0 for p in pos), "missing line(s): %r in\n%s" % ([x for x, p in zip((a, b, c, d), pos) if p < 0], code)
    assert pos == sorted(pos), "lines out of order: %r in\n%s" % (pos, code)


@then('the "{pad_id}" pad\'s preview shows a button')
def step_pad_button(context, pad_id):
    pad = context.page.locator("[data-lc-id='" + pad_id + "']")
    expect(pad.locator(".lc-mdpad-out .button, .lc-mdpad-out .lc-button").first).to_be_visible(timeout=5_000)


def _bot_route(file):
    """Every place the engine looks for a bot (agent.md botText): a course's
    _bots/, the lab's private bots/, the site's docs/bots/ — raw or contents."""
    import re as _re
    return _re.compile(r".*(raw\.githubusercontent\.com|api\.github\.com/repos)/.*\b_?bots/"
                       + _re.escape(file) + r"([?#].*)?$")


@given('the "{name}" bot is served from the repo')
def step_real_bot(context, name):
    """loadBot fetches docs/bots/<name>.md from GitHub — serve the real file,
    so the role's own words, face and ceiling are what the test reads."""
    import pathlib
    body = pathlib.Path("docs/bots/" + name + ".md").read_text(encoding="utf-8")

    def fulfill(route):
        route.fulfill(status=200, content_type="text/plain; charset=utf-8", body=body)

    context.page.route(_bot_route(name + ".md"), fulfill)


@then('the "{agent_id}" agent\'s example holds "{text}" and its question does not')
def step_example_holds(context, agent_id, text):
    bot = context.page.locator('[data-lc-id="' + agent_id + '"] .lc-agent-msg-bot.lc-agent-tutor').first
    expect(bot).to_be_visible(timeout=10_000)
    x = bot.locator(".lc-agent-example"); q = bot.locator(".lc-agent-question")
    assert x.count() == 1 and text in x.inner_text(), "the example lost its fence: %r" % bot.inner_text()[:300]
    assert "{: .query" in x.inner_text(), "the piece's decoration is not in the example: %r" % x.inner_text()[:200]
    assert q.count() == 1 and text not in q.inner_text() and "```" not in q.inner_text(), \
        "the fence leaked into the question: %r" % q.inner_text()[:200]


@then('the "{agent_id}" agent\'s answer has no question area and its lines hold "{text}"')
def step_doer_shape(context, agent_id, text):
    bot = context.page.locator('[data-lc-id="' + agent_id + '"] .lc-agent-msg-bot.lc-agent-tutor').first
    expect(bot).to_be_visible(timeout=10_000)
    assert bot.locator(".lc-agent-question").count() == 0, "a question area appeared: %r" % bot.inner_text()[:300]
    x = bot.locator(".lc-agent-example pre")
    assert x.count() == 1 and text in x.inner_text(), "the lines are not drawn whole: %r" % bot.inner_text()[:300]
    assert "`" not in x.inner_text(), "a backtick leaked into the lines: %r" % x.inner_text()[:200]


@then('the "{agent_id}" agent\'s direction holds no line of the piece')
def step_direction_clean(context, agent_id):
    bot = context.page.locator('[data-lc-id="' + agent_id + '"] .lc-agent-msg-bot.lc-agent-tutor').first
    d = bot.locator(".lc-agent-direction").inner_text()
    for bad in ("- [ ]", "](#)", "{:", ">>>", "<<<", "`"):
        assert bad not in d, "the direction leaked %r: %r" % (bad, d[:200])


@then('the "{agent_id}" agent\'s lines hold "{text}" and the cut-off note shows once under them')
def step_cut_lines(context, agent_id, text):
    bot = context.page.locator('[data-lc-id="' + agent_id + '"] .lc-agent-msg-bot.lc-agent-tutor').first
    expect(bot).to_be_visible(timeout=10_000)
    x = bot.locator(".lc-agent-example pre")
    assert x.count() == 1 and text in x.inner_text(), "the lines that arrived are not shown: %r" % bot.inner_text()[:300]
    assert ">>>" not in bot.locator(".lc-agent-direction").inner_text(), "the marker leaked into the direction"
    assert bot.locator(".lc-agent-cut").count() == 1, "the cut-off note is not shown once"
    assert "cut off" not in x.inner_text(), "the note leaked into the lines"


@then('the request asked for "{key}" "{value}"')
def step_request_key(context, key, value):
    body = context.sent_bodies[-1]
    assert str(body.get(key)) == value, "%s=%r in %r" % (key, body.get(key), sorted(body.keys()))


@given('the "{name}" catalogue is served from the repo')
def step_real_catalogue(context, name):
    import pathlib
    body = pathlib.Path("docs/bots/" + name + ".yml").read_text(encoding="utf-8")

    def fulfill(route):
        route.fulfill(status=200, content_type="text/plain; charset=utf-8", body=body)

    context.page.route(_bot_route(name + ".yml"), fulfill)


@then('the "{agent_id}" agent\'s lines are exactly the catalogue\'s "{key}" and the direction says where it was learned')
def step_catalogue_lines(context, agent_id, key):
    import pathlib, yaml
    cat = yaml.safe_load(pathlib.Path("docs/bots/parts.yml").read_text(encoding="utf-8"))
    want = cat[key]["lines"].rstrip()
    bot = context.page.locator('[data-lc-id="' + agent_id + '"] .lc-agent-msg-bot.lc-agent-tutor').first
    expect(bot).to_be_visible(timeout=10_000)
    got = bot.locator(".lc-agent-example pre").inner_text().rstrip()
    assert got == want, "lines differ from the catalogue:\n%r\n!=\n%r" % (got, want)
    d = bot.locator(".lc-agent-direction").inner_text()
    assert cat[key]["module"] in d, "the module is not named: %r" % d[:200]
    assert "part:" not in d.lower(), "the key line leaked: %r" % d[:200]


@then('the "{pad_id}" pad\'s wires are "{label}"')
def step_pad_wires(context, pad_id, label):
    pad = context.page.locator("[data-lc-id='" + pad_id + "']")
    expect(pad.locator(".lc-mdpad-wires")).to_contain_text(label, timeout=5_000)


@then('the "{agent_id}" agent says "{text}" and offers no lines')
def step_no_part(context, agent_id, text):
    bot = context.page.locator('[data-lc-id="' + agent_id + '"] .lc-agent-msg-bot').first
    expect(bot).to_contain_text(text, timeout=10_000)
    assert bot.locator(".lc-agent-example").count() == 0, "lines were offered for no part"


@then('the "{aid}" agent counts {n:d} question asked')
def step_agent_asked(context, aid, n):
    """Agent.asked — what the final check of a lesson reads (Michel,
    2026-10-11: "checks the students did a bit all of that")."""
    got = context.page.evaluate("(a) => window.lcDid ? window.lcDid.count(a, 'ask') : -1", aid)
    assert got == n, "asked = %r" % got


@then('the "{card_id}" card reads "{text}"')
def step_card_reads(context, card_id, text):
    from playwright.sync_api import expect
    expect(context.page.locator("[data-lc-id='%s'] .lc-code-empty" % card_id)).to_have_text(text, timeout=10_000)


@then('the "{card_id}" card shows "{text}"')
def step_card_shows(context, card_id, text):
    from playwright.sync_api import expect
    expect(context.page.locator("[data-lc-id='%s'] .lc-code-md" % card_id)).to_contain_text(text, timeout=20_000)


@when('I press the "{card_id}" card\'s add button')
def step_card_add(context, card_id):
    context.page.locator("[data-lc-id='%s'] .lc-code-add" % card_id).click()
    context.page.wait_for_timeout(400)


@then('the page\'s bot "{file}" reads "{text}"')
def step_bot_reads(context, file, text):
    got = context.page.evaluate("f => window.lcBotText(f)", file)
    assert text in got, "the bot came from elsewhere: %r" % got[:200]


@when('I ask the "{agent_id}" agent "{prompt}" again, nothing changed')
def step_ask_again_unchanged(context, agent_id, prompt):
    panel = context.page.locator('[data-lc-id="' + agent_id + '"]')
    panel.locator(".lc-agent-prompt").fill(prompt)
    panel.locator(".lc-agent-send").click()
    expect(panel.locator(".lc-agent-held")).to_be_visible(timeout=10_000)


@then('the "{agent_id}" agent held its verdict: one model call, and it says "{text}"')
def step_held_verdict(context, agent_id, text):
    panel = context.page.locator('[data-lc-id="' + agent_id + '"]')
    expect(panel.locator(".lc-agent-held")).to_contain_text(text)
    assert len(context.model_asks) == 1, "the model was asked %d times for the same question" % len(context.model_asks)
    expect(panel.locator(".lc-agent-msg-bot")).to_be_visible()        # the last answer stays on show
    expect(panel.locator(".lc-agent-log-entry")).to_have_count(1)     # the ledger took no second entry


@when('the "{run_id}" editor is changed to "{code}"')
def step_editor_changed(context, run_id, code):
    ta = context.page.locator("#lc-pyrun-" + run_id + " .lc-pyrun-code")
    ta.fill(code)
    ta.dispatch_event("input")


@then("the model was asked {n:d} times")
def step_model_asked_n(context, n):
    assert len(context.model_asks) == n, "the model was asked %d times, not %d" % (len(context.model_asks), n)


@then('the "{agent_id}" agent\'s areas read "{direction}" and "{question}" with no stray stars')
def step_areas_no_stars(context, agent_id, direction, question):
    bot = context.page.locator('[data-lc-id="' + agent_id + '"] .lc-agent-msg-bot.lc-agent-tutor').first
    expect(bot).to_be_visible(timeout=10_000)
    d = bot.locator(".lc-agent-direction").inner_text()
    q = bot.locator(".lc-agent-question").inner_text()
    assert direction in d, "direction area: %r" % d
    assert question in q, "question area: %r" % q
    for area in (d, q):
        assert "**" not in area, "stray stars: %r" % area
    assert "Direction –" not in d and "Question back –" not in q, "the label stayed in the sentence: %r / %r" % (d, q)


def _agent_box(context, aid):
    return context.page.locator('[data-lc-id="%s"] .lc-agent-prompt' % aid)


@when('I press Tab in the empty box of the agent "{aid}"')
def step_agent_tab(context, aid):
    box = _agent_box(context, aid)
    expect(box).to_be_visible(timeout=15_000)
    box.click()
    box.press("Tab")


@when('I empty the box of the agent "{aid}" and tap its suggestion')
def step_agent_tap(context, aid):
    box = _agent_box(context, aid)
    box.fill("")
    box.dispatch_event("input")
    context.page.locator('[data-lc-id="%s"] .lc-agent-suggest' % aid).click()


@then('the box of the agent "{aid}" holds "{text}"')
def step_agent_box_holds(context, aid, text):
    expect(_agent_box(context, aid)).to_have_value(text)


@given("an AI key is saved on this device")
def step_agent_key_saved(context):
    """the box to type in shows once a key is there; without one, the key form does"""
    context.page.add_init_script("localStorage.setItem('lc_ai_key_groq', 'gsk-tab-test');")


@when('I tap the chip "{words}" of the agent "{aid}"')
def step_agent_chip(context, aid, words):
    context.page.locator('[data-lc-id="%s"] .lc-agent-suggest' % aid, has_text=words).first.click()


@then('the agent "{aid}" offers no chip')
def step_agent_no_chip(context, aid):
    expect(_agent_box(context, aid)).to_be_visible(timeout=15_000)
    context.page.wait_for_timeout(500)
    chips = context.page.locator('[data-lc-id="%s"] .lc-agent-suggest' % aid)
    assert chips.count() == 0, "the agent offers chips: %r" % chips.all_inner_texts()


@then('the box of the agent "{aid}" hints "{text}"')
def step_agent_box_hints(context, aid, text):
    expect(_agent_box(context, aid)).to_have_attribute("placeholder", text)


@then('the box of the agent "{aid}" stays empty')
def step_agent_box_empty(context, aid):
    context.page.wait_for_timeout(300)
    expect(_agent_box(context, aid)).to_have_value("")



# ── Claude's own dialect (Michel, 2026-12-12) ────────────────────────────
@given('Claude answers "{text}" and records the request')
def step_claude_answers(context, text):
    context.claude_asks = []
    _record_hosts(context)

    def fulfill(route):
        req = route.request
        context.asked_hosts.append(req.url.split("/")[2])
        context.claude_asks.append({"url": req.url, "headers": req.headers,
                                    "body": json.loads(req.post_data or "{}")})
        route.fulfill(status=200, content_type="application/json", body=json.dumps({
            "id": "msg_1", "type": "message", "role": "assistant", "model": "claude-opus-5-5",
            "content": [{"type": "thinking", "thinking": ""}, {"type": "text", "text": text}],
            "stop_reason": "end_turn", "usage": {"input_tokens": 12, "output_tokens": 4}}))

    context.page.route("**/api.anthropic.com/v1/messages*", fulfill)
    context.page.route("**/chat/completions*", lambda r: (context.asked_hosts.append(r.request.url.split("/")[2]),
                                                          r.fulfill(status=500, body="{}"))[1])


@then('the desk shows "{text}"')
def step_desk_shows(context, text):
    expect(context.page.locator('[data-lc-id="desk"] .lc-agent-msg-bot')).to_contain_text(text, timeout=20_000)


@then('Claude was asked with its key in x-api-key, the brain as system, effort "{effort}" and no temperature')
def step_claude_wire(context, effort):
    assert context.claude_asks, "Claude was never asked"
    ask = context.claude_asks[-1]
    h, b = ask["headers"], ask["body"]
    assert ask["url"].endswith("/v1/messages"), ask["url"]
    assert h.get("x-api-key") == "k-anthropic", h
    assert "authorization" not in h, h
    assert h.get("anthropic-version") and h.get("anthropic-dangerous-direct-browser-access") == "true", h
    assert b.get("model") == "claude-opus-5-5", b
    assert b.get("system") == "You sort family messages.", b
    assert [m["role"] for m in b["messages"]] == ["user"], b
    assert b.get("output_config", {}).get("effort") == effort, b
    assert "temperature" not in b and "reasoning_effort" not in b, b
    assert int(b.get("max_tokens") or 0) > 0, b


@then('the question never went to "{host}"')
def step_never_host(context, host):
    assert host not in context.asked_hosts, context.asked_hosts


# ── 🖥 your own engine (2026-12-25) ─────────────────────────────────────────

@given('every engine answers "{text}" and records what it was sent')
def step_every_engine_sent(context, text):
    context.sent = []

    def fulfill(route):
        r = route.request
        context.sent.append({"host": r.url.split("/")[2], "auth": r.headers.get("authorization", ""),
                             "body": json.loads(r.post_data or "{}")})
        route.fulfill(status=200, content_type="application/json", body=_ok_reply(text))

    context.page.route("**/chat/completions*", fulfill)


@when("I open the desk's ring")
def step_open_ring(context):
    panel = context.page.locator('[data-lc-id="desk"]')
    auth = panel.locator(".lc-agent-auth")
    if not auth.is_visible():
        panel.locator(".lc-agent-key").first.click()
    expect(auth).to_be_visible(timeout=10_000)


@when('I add my own engine "{name}" at "{base}" serving "{model}" with key "{key}"')
def step_add_own(context, name, base, model, key):
    panel = context.page.locator('[data-lc-id="desk"]')
    own = panel.locator(".lc-agent-own")
    own.locator("summary").click()
    form = own.locator("form")
    form.locator("[name=own_name]").fill(name)
    form.locator("[name=own_base]").fill(base)
    form.locator("[name=own_model]").fill(model)
    form.locator("[name=password]").fill(key)
    form.locator("button[type=submit]").click()


@then('"{host}" was sent model "{model}" and key "{key}", and no other engine was asked')
def step_own_sent(context, host, model, key):
    assert context.sent, "no engine was asked"
    hosts = {s["host"] for s in context.sent}
    assert hosts == {host}, hosts
    assert all(s["body"].get("model") == model for s in context.sent), [s["body"].get("model") for s in context.sent]
    assert all(s["auth"] == "Bearer " + key for s in context.sent), [s["auth"] for s in context.sent]


@then("my own engine lives on this device and nowhere in the ring file")
def step_own_local(context):
    owns = context.page.evaluate("() => JSON.parse(localStorage.getItem('lc_ai_owns') || '[]')")
    assert len(owns) == 1 and owns[0].get("base") and "key" not in owns[0], owns
    own = owns[0]
    ring = open(os.path.join(os.path.dirname(__file__), "..", "..", "docs", "bots", "providers.yml")).read()
    assert own["base"] not in ring


@then("the own engine form shows a box for its name, address, model and key")
def step_own_boxes(context):
    own = context.page.locator('[data-lc-id="desk"] .lc-agent-own')
    own.locator("summary").click()
    for n in ("own_name", "own_base", "own_model", "password"):
        box = own.locator("[name=%s]" % n)
        expect(box).to_be_visible()
        b = box.bounding_box()
        assert b and b["x"] >= 0 and b["width"] > 40, (n, b)   # on screen, not parked at -9999px
    own.locator("summary").click()


@then('my own engine\'s row warns "{text}"')
def step_own_warns(context, text):
    expect(context.page.locator('[data-lc-id="desk"] .lc-agent-ring-row[data-pid="own"] .lc-agent-own-http')).to_contain_text(text)


@given('my own engine "{name}" at "{base}" serving "{model}" is saved on this device, answering first')
def step_own_saved(context, name, base, model):
    context.page.add_init_script(
        "localStorage.setItem('lc_ai_own', %s);"
        "localStorage.setItem('lc_ai_key_own','sk-mine');"
        "localStorage.setItem('lc_ai_first','own');"
        % json.dumps(json.dumps({"name": name, "base": base, "model": model})))


@when("I remove my own engine")
def step_remove_own(context):
    context.page.locator('[data-lc-id="desk"] [data-own-remove]').first.click()


@when('I edit my own engine "{pid}" to "{base}" serving "{model}", keeping its key')
def step_edit_own(context, pid, base, model):
    panel = context.page.locator('[data-lc-id="desk"]')
    panel.locator('[data-own-edit="%s"]' % pid).click()
    form = panel.locator(".lc-agent-own-form")
    expect(form.locator("[name=own_id]")).to_have_value(pid)
    form.locator("[name=own_base]").fill(base)
    form.locator("[name=own_model]").fill(model)
    form.locator("button[type=submit]").click()


@then('my own engines are {names}')
def step_own_names(context, names):
    want = re.findall(r'"([^"]+)"', names)
    got = context.page.evaluate("() => JSON.parse(localStorage.getItem('lc_ai_owns') || '[]').map(o => o.id + ':' + o.name)")
    assert got == want, got


@then('"{host}" was asked with no key, for model "{model}"')
def step_no_key_sent(context, host, model):
    hits = [x for x in context.sent if x["host"] == host]
    assert hits, [x["host"] for x in context.sent]
    assert all(x["auth"] == "" for x in hits), [x["auth"] for x in hits]
    assert all(x["body"].get("model") == model for x in hits), [x["body"].get("model") for x in hits]


@then('the last question went to "{host}" for model "{model}" with key "{key}"')
def step_last_went(context, host, model, key):
    x = context.sent[-1]
    assert x["host"] == host and x["body"].get("model") == model and x["auth"] == "Bearer " + key, x


@then("nothing of my own engine is left on this device")
def step_own_gone(context):
    left = context.page.evaluate("() => [localStorage.getItem('lc_ai_own'), JSON.parse(localStorage.getItem('lc_ai_owns') || '[]').length, localStorage.getItem('lc_ai_key_own'), localStorage.getItem('lc_ai_first')]")
    assert left == [None, 0, None, None], left


@given('no answer gets through from "{host}"')
def step_no_answer_host(context, host):
    context.page.route("**://" + host + "/**", lambda route: route.abort("failed"))


@then('the agent never says "{text}"')
def step_agent_never_says(context, text):
    expect(context.page.locator('[data-lc-id="desk"] .lc-agent-status')).not_to_contain_text(text)


@when('I add my own engine "{name}" at "{base}" serving "{model}" with no key')
def step_add_own_nokey(context, name, base, model):
    panel = context.page.locator('[data-lc-id="desk"]')
    own = panel.locator(".lc-agent-own")
    own.locator("summary").click()
    form = own.locator("form")
    form.locator("[name=own_name]").fill(name)
    form.locator("[name=own_base]").fill(base)
    form.locator("[name=own_model]").fill(model)
    form.locator("button[type=submit]").click()


@when('I make "{pid}" answer first on the desk\'s ring')
def step_make_first(context, pid):
    context.page.locator('[data-lc-id="desk"] [data-first="%s"]' % pid).click()


# ── 🧪 test and ⏸ deactivate, per key (2026-12-27) ──────────────────────────
def _ring_row(context, pid):
    return context.page.locator('[data-lc-id="desk"] .lc-agent-ring-row[data-pid="%s"]' % pid)


@given('the key for "{pid}" is deactivated on this device')
def step_key_off(context, pid):
    context.page.add_init_script("localStorage.setItem('lc_ai_off_%s','1');" % pid)


@when('I press "{label}" on the ring\'s "{pid}" row')
def step_ring_press(context, label, pid):
    row = _ring_row(context, pid)
    if not row.is_visible():
        step_open_ring(context)
    row.get_by_role("button", name=label, exact=True).click()
    expect(row).to_be_visible()      # the ring stays open under the hand


@then('the ring\'s "{pid}" row reads "{text}" and its key is still on this device')
def step_ring_reads(context, pid, text):
    expect(_ring_row(context, pid).locator(".lc-agent-ring-held")).to_contain_text(text)
    assert context.page.evaluate("k => localStorage.getItem(k)", "lc_ai_key_" + pid) == "k-" + pid


@then('the ring\'s "{pid}" row says "{text}"')
def step_ring_says(context, pid, text):
    expect(_ring_row(context, pid).locator(".lc-agent-ring-test")).to_contain_text(text, timeout=10_000)


@then('only "{host}" was asked')
def step_only_asked(context, host):
    assert {s["host"] for s in context.sent} == {host}, context.sent


@then('"{host}" was never asked')
def step_never_asked(context, host):
    assert context.asked_hosts and not any(host in h for h in context.asked_hosts), context.asked_hosts


@then('the guide has no key to use, and offers to activate "{ids}"')
def step_guide_resting(context, ids):
    got = context.page.evaluate("() => [window.lcBotAsk.ready(), window.lcBotAsk.resting().map(e => e.id).join(', ')]")
    assert got == [False, ids], got


# ── the model's picklist (2026-12-31): each server answers in the shape its own documentation gives ──
NAMES = ["big-95b", "mid-24b", "small-8b"]
GB = 1073741824
WEIGHT = {"big-95b": 52 * GB, "mid-24b": 14 * GB, "small-8b": 5 * GB}


def _served(server, path):
    """what that server answers at that path: a body, or None for a 404"""
    held = lambda n: n == "small-8b"
    plain = lambda who: {"object": "list", "data": [{"id": n, "object": "model", "owned_by": who} for n in NAMES]}
    omlx = {"models": [{"id": n, "loaded": held(n), "is_loading": n == "mid-24b", "model_type": "llm",
                         "estimated_size": WEIGHT[n], "actual_size": WEIGHT[n] if held(n) else None} for n in NAMES]
            + [{"id": "embedder", "loaded": True, "is_loading": False, "model_type": "embedding"}], "loaded_count": 1,
            "current_model_memory": 5.5 * GB, "final_ceiling": 96 * GB}
    if server == "oMLX":
        more = plain("omlx")
        more["data"].append({"id": "embedder", "owned_by": "omlx", "model_type": "embedding"})
        return {"/v1/models": more, "/v1/models/status": omlx}.get(path)
    if server == "LM Studio":
        return {"/v1/models": plain("organization_owner"), "/api/v1/models": {"models": [
            {"type": "llm", "key": n, "size_bytes": WEIGHT[n], "loaded_instances": [{"id": n}] if held(n) else []} for n in NAMES]}}.get(path)
    if server == "Ollama":
        return {"/v1/models": plain("library"), "/api/ps": {"models": [{"name": "small-8b", "size_vram": 5 * GB, "expires_at": "2027-01-01T00:00:00Z"}]}}.get(path)
    if server == "llama.cpp":
        return {"/v1/models": {"data": [{"id": n, "status": {"value": "loaded" if held(n) else "unloaded"}} for n in NAMES]}}.get(path)
    if server == "Open WebUI over Ollama":
        return {"/api/models": {"data": [{"id": n, "name": n, "owned_by": "ollama", "ollama": {"size": WEIGHT[n]}, "loaded": held(n)} for n in NAMES]}}.get(path)
    if server == "Open WebUI over oMLX":
        return {"/api/models": plain("openai")}.get(path)
    return None


@given('"{server}" serves the models at "{base}"')
def step_serves_models(context, server, base):
    host = base.split("/")[2]
    context.asked = getattr(context, "asked", [])

    def answer(route):
        path = "/" + route.request.url.split("/", 3)[3]
        context.asked.append((host, path, route.request.headers.get("authorization", "")))
        body = _served(server, path)
        route.fulfill(status=200 if body else 404, content_type="application/json", body=json.dumps(body or {"detail": "no"}))

    context.page.route(re.compile(re.escape("://" + host + "/")), answer)


def _own_form(context):
    return context.page.locator('[data-lc-id="desk"] .lc-agent-own-form')


@when('I open the boxes of my own engine "{pid}"')
def step_open_boxes(context, pid):
    context.page.locator('[data-lc-id="desk"] [data-own-edit="%s"]' % pid).click()
    expect(_own_form(context).locator("[name=own_id]")).to_have_value(pid)


@then('its models read "{models}"')
def step_models_read(context, models):
    pick = _own_form(context).locator("select")
    expect(pick).to_be_visible(timeout=10_000)
    got = [t for t in pick.locator("option").all_text_contents() if not t.startswith("✎")]
    assert ", ".join(got) == models, got
    assert pick.input_value() == "big-95b", pick.input_value()


@then('its models line says "{text}"')
def step_models_line(context, text):
    expect(_own_form(context).locator(".lc-agent-own-models")).to_contain_text(text, timeout=10_000)


@when('I pick the model "{model}" and save')
def step_pick_model(context, model):
    _own_form(context).locator("select").select_option(model)
    _own_form(context).locator("button[type=submit]").click()


@then('my own engine "{pid}" serves "{model}"')
def step_own_serves(context, pid, model):
    got = context.page.evaluate("(id) => JSON.parse(localStorage.getItem('lc_ai_owns')).find(o => o.id === id).model", pid)
    assert got == model, got


@when('I type the address "{base}" in its boxes')
def step_type_address(context, base):
    _own_form(context).locator("[name=own_base]").fill(base)
    _own_form(context).locator("[name=own_base]").blur()


@then("the model is a box to type in")
def step_model_box(context):
    expect(_own_form(context).locator("[name=own_model]")).to_be_visible()
    expect(_own_form(context).locator("select")).to_have_count(0)


@then('"{one}" got the key "{key}" and "{other}" got none')
def step_who_got_key(context, one, key, other):
    keys = {h: {a for hh, _, a in context.asked if hh == h} for h in (one, other)}
    assert keys == {one: {"Bearer " + key}, other: {""}}, keys
