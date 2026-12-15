"""A fake GitHub for one learner's bench (Michel, 2026-12-15): the key, the
class's hub, the bench repo and its files — enough to prove the just-in-time
join, 💾 on a pad and on a Python editor, and the check before a save when a
partner saved since."""
import base64
import hashlib
import json
import re
from urllib.parse import urlparse, unquote
from behave import given, when, then
from playwright.sync_api import expect


def _sha(text):
    return hashlib.sha1(text.encode("utf-8")).hexdigest()


@given('a fake GitHub where "{login}" has the bench "{bench}" in "{org}"')
def step_fake_github(context, login, bench, org):
    hub = bench[: -(len(login) + 1)]
    store = {}                      # path in the bench -> text
    context.fake_bench = {"store": store, "puts": [], "org": org, "bench": bench}
    base = "/repos/%s/%s" % (org, bench)

    def handle(route):
        req = route.request
        u = urlparse(req.url)
        path = unquote(u.path)
        js = lambda body, status=200: route.fulfill(status=status, content_type="application/json", body=json.dumps(body))
        if path == "/user":
            return js({"login": login, "id": 1})
        if path == "/orgs/%s/repos" % org:
            return js([{"name": hub, "is_template": True, "fork": False, "updated_at": "2026-12-14T00:00:00Z"}])
        if path == base:
            return js({"name": bench, "default_branch": "main"})
        if path.startswith(base + "/contents/"):
            p = path[len(base + "/contents/"):]
            if req.method == "PUT":
                body = json.loads(req.post_data or "{}")
                cur = store.get(p)
                if cur is not None and body.get("sha") != _sha(cur):
                    return js({"message": "sha does not match"}, 409)
                text = base64.b64decode(body["content"]).decode("utf-8")
                store[p] = text
                context.fake_bench["puts"].append(p)
                return js({"content": {"sha": _sha(text), "path": p}}, 201)
            if p in store:
                if "raw" in (req.headers.get("accept") or ""):
                    return route.fulfill(status=200, content_type="text/plain", body=store[p])
                return js({"content": base64.b64encode(store[p].encode("utf-8")).decode(), "sha": _sha(store[p]), "path": p})
            return js({"message": "Not Found"}, 404)
        if path.startswith(base + "/commits"):
            return js([])
        return route.fallback()

    context.page.route(re.compile(r"https://api\.github\.com/(user|orgs/|repos/%s/%s)" % (re.escape(org), re.escape(bench))), handle)


def _file(context, name):
    for p, t in context.fake_bench["store"].items():
        if p.endswith("/" + name) or p == name:
            return p, t
    return None, None


@given('my device is paired with the bench "{repo}" and the key "{key}"')
def step_paired_device(context, repo, key):
    context.page.add_init_script("try { localStorage.setItem('lc_ed_repo', %s); localStorage.setItem('lc_ed_pat', %s); } catch (e) {}"
                                 % (json.dumps(repo), json.dumps(key)))


@given('the bench already holds "{path}" as')
def step_bench_has(context, path):
    context.fake_bench["store"][path] = context.text.replace('\\"', '"')


@when('my partner saves "{name}" with "{old}" changed to "{new}"')
def step_partner_saves(context, name, old, new):
    old, new = (x.replace("\\n", "\n").replace('\\"', '"') for x in (old, new))
    p, t = _file(context, name)
    assert p, "%s is not in the bench yet" % name
    assert old in t, "%r not in the bench's %s" % (old, name)
    context.fake_bench["store"][p] = t.replace(old, new)


@when('I press 💾 on the runner "{rid}"')
def step_save_runner(context, rid):
    context.page.locator("#lc-pyrun-" + rid + " .lc-pyrun-save").click()


@when('I press 💾 on the pad "{pid}"')
def step_save_pad(context, pid):
    context.page.locator("[data-lc-id='" + pid + "'] .lc-mdpad-save, [data-lc-id='" + pid + "'] ~ * .lc-mdpad-save").first.click()


@then("I am asked for my key, right here")
def step_asked_key(context):
    expect(context.page.locator(".lc-bench-ask .lc-join-key")).to_be_visible(timeout=10_000)


@when('I paste the key "{key}" and connect')
def step_paste_key(context, key):
    box = context.page.locator(".lc-bench-ask").filter(has=context.page.locator(".lc-join-key"))
    box.locator(".lc-join-key").fill(key)
    box.locator("button[type=submit]").click()


@then('the bench holds "{name}" with "{text}"')
def step_bench_holds(context, name, text):
    text = text.replace("\\n", "\n")
    for _ in range(50):
        p, t = _file(context, name)
        if p and text in t:
            return
        context.page.wait_for_timeout(200)
    raise AssertionError("bench %s: %r" % (name, _file(context, name)[1]))


@then('the device is paired with "{repo}"')
def step_paired(context, repo):
    context.page.wait_for_function("r => localStorage.getItem('lc_ed_repo') === r", arg=repo, timeout=10_000)


@then('I am told "{text}" before anything is saved')
def step_told(context, text):
    box = context.page.locator(".lc-bench-ask")
    expect(box).to_contain_text(text, timeout=10_000)
    context.fake_bench["puts_at_ask"] = len(context.fake_bench["puts"])


@when('I answer the save\'s question with "{label}"')
def step_choose(context, label):
    n = context.fake_bench.get("puts_at_ask")
    if n is not None:
        assert len(context.fake_bench["puts"]) == n, "something was written before the choice"
    context.page.locator(".lc-bench-ask button", has_text=label).first.click()


@then('the bench\'s "{name}" is still "{text}" there')
def step_bench_unchanged(context, name, text):
    context.page.wait_for_timeout(800)
    p, t = _file(context, name)
    assert t is not None and text in t, t


@when('I write into the runner "{rid}"')
def step_write_runner(context, rid):
    ta = context.page.locator("#lc-pyrun-" + rid + " .lc-pyrun-code")
    ta.wait_for(state="attached", timeout=30_000)
    ta.fill(context.text.replace('\\"', '"'))   # behave keeps \" as written in a text block
    context.page.wait_for_timeout(500)


@when('in the pad "{pid}" I replace "{old}" with "{new}"')
def step_pad_replace(context, pid, old, new):
    old, new = (x.replace("\\n", "\n").replace('\\"', '"') for x in (old, new))
    ta = context.page.locator("[data-lc-id='" + pid + "'] .lc-mdpad-in")
    ta.wait_for(state="attached", timeout=30_000)
    v = ta.input_value()
    assert old in v, "%r not in the pad" % old
    ta.fill(v.replace(old, new))
    context.page.wait_for_timeout(600)
