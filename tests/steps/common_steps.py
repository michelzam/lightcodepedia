import json
import os
import re
from behave import given, when, then
from playwright.sync_api import expect

JS_ERROR_IGNORE = {
    "favicon",
    "ResizeObserver loop",
    "Non-Error promise rejection",
    # unauthenticated GitHub API calls get rate-limited from shared CI IPs;
    # the widgets handle it gracefully, but the browser still logs the 403
    "the server responded with a status of 403",
    # CDN libraries probe experimental APIs (Compute Pressure) on load;
    # Chrome logs the rejected probe as an error, functionality unaffected
    "compute-pressure",
}
# LOCAL HARNESS ONLY: a sandbox that cannot reach live services (map tile
# servers, …) adds their hostnames here via the env, comma-separated. CI
# never sets it, so a real regression cannot hide behind this.
JS_ERROR_IGNORE |= set(filter(None, os.environ.get(
    "JS_ERROR_IGNORE_EXTRA", "").split(",")))


@given("I have a clean browser page")
def step_clean_page(context):
    context.js_errors = []
    def _console(msg):
        if msg.type != "error":
            return
        # a resource error's text never names the resource — Chrome puts the
        # URL in location, and without it a 404 is undiagnosable from the
        # assertion message alone (2026-08-10)
        url = (msg.location or {}).get("url", "")
        text = msg.text + (f"  [{url}]" if url else "")
        if not any(s in text for s in JS_ERROR_IGNORE):
            context.js_errors.append(text)

    context.page.on("console", _console)
    context.page.on("pageerror", lambda err: context.js_errors.append(str(err)))
    # A server's "busy" (5xx) that the page asked again and then got is the
    # host's hiccup, not ours: GitHub Pages 503'd one of the 71 files the
    # components shelf reads, and the nightly went red (2026-12-21). Kept only
    # while the same address never comes back right.
    context.recovered = set()
    context.page.on("response", lambda r: r.ok and context.recovered.add(r.url))


@when('I navigate to "{path}"')
def step_navigate(context, path):
    context.page.goto(context.base_url + path, wait_until="domcontentloaded")


@when("I wait for the page to be interactive")
def step_wait_interactive(context):
    # Wait for the DOM, not "load": the load event waits for *every image*, so one
    # slow or dead external image (a CDN that hangs) blocks readiness even though
    # the page is fully interactive — cascading into spurious timeouts. Real
    # interactivity is verified by "the LC platform is loaded" (the runtime-injected
    # FAB) and per-component assertions. ("networkidle" is unusable too — WASM
    # downloads keep the network busy indefinitely.)
    context.page.wait_for_load_state("domcontentloaded", timeout=20_000)
    context.page.wait_for_timeout(800)


@then("the LC platform is loaded")
def step_lc_loaded(context):
    # FAB is always injected by the LC runtime — proves JS ran.
    # On pages without slides it may be hidden (data-no-slides), so check attachment only.
    expect(context.page.locator(".lc-slides-fab")).to_be_attached(timeout=10_000)


@then("there are no JS console errors")
def step_no_js_errors(context):
    recovered = getattr(context, "recovered", set())
    context.js_errors = [e for e in context.js_errors if not (
        re.search(r"status of 5\d\d", e) and any("[" + u + "]" in e for u in recovered))]
    assert not context.js_errors, (
        f"JS errors found:\n" + "\n".join(context.js_errors)
    )


@then("the topbar brand shows this node's emoji and name")
def step_brand_names_node(context):
    # The brand is dynamic (repo-derived), never static text: an emoji marking
    # the node kind (🧪 lab, 💡 pedia/forks) + the repo's short name. Assert the
    # shape, not a hardcoded site name, so the same scenario passes on every node.
    brand = context.page.locator(".lc-brand")
    expect(brand).to_be_visible()
    text = brand.inner_text().strip()
    assert re.match(r"^(🧪|💡)\s\S+$", text), f"brand looks wrong: {text!r}"


# ── the account chip's normal state ─────────────────────────────────────────
# A cached face is what every page after sign-in paints from — localStorage,
# no request at all. It lives HERE, not in material_steps.py: that module is
# lab-only (.github/rsync-excludes/tests.txt) and frame_scope.feature, which
# uses this step, ships to pedia.
@given("I am signed in with my face already cached")
def step_signed_in_cached(context):
    import json
    face = json.dumps({"login": "michelzam", "name": "Michel",
                       "avatar_url": "https://avatars.githubusercontent.com/u/1?v=4"})
    context.page.add_init_script(
        "localStorage.setItem('lc_ed_pat','ghp_author');"
        "localStorage.setItem('lc_ed_repo','michelzam/lightcodelab');"
        "localStorage.setItem('lc_gh_user'," + json.dumps(face) + ");"
        "localStorage.setItem('lc_gh_user_for','ghp_author');")


@then("the page's foot names its engine, its build time and its host")
def step_engine_foot(context):
    import re as _re
    from playwright.sync_api import expect as _expect
    foot = context.page.locator("#lc-engine")
    _expect(foot).to_be_visible(timeout=10000)
    txt = foot.inner_text()
    host = context.page.evaluate("() => location.host")
    assert _re.search(r"⚙️ engine \S+ · built \d{4}-\d\d-\d\d \d\d:\d\d UTC · " + _re.escape(host), txt), txt


# shared by trace.feature (ships to pedia) and module07 (lab only)
@given('this browser knows me as "{login}"')
def step_m07_login(context, login):
    context.page.add_init_script("localStorage.setItem('lc_gh_user', %s);" % json.dumps(json.dumps({"login": login})))


@given('my bench "{repo}" takes saves')
def step_m07_bench_saves(context, repo):
    """a save is a PUT on the bench's contents: kept, answered as GitHub does;
    every other bench request falls through to the routes before it"""
    context.bench_puts = {}

    def handle(route):
        req = route.request
        if req.method != "PUT":
            return route.fallback()
        path = req.url.split("/contents/", 1)[1].split("?")[0]
        context.bench_puts[path] = json.loads(req.post_data or "{}")
        return route.fulfill(status=201, content_type="application/json",
                             body=json.dumps({"content": {"path": path, "sha": "s%d" % len(context.bench_puts)},
                                              "commit": {"sha": "c%d" % len(context.bench_puts)}}))
    context.page.route("**/api.github.com/repos/" + repo + "/contents/**", handle)


# Shared since 2026-12-19: trace.feature (published) used it from module07_steps
# (lab-only) — 3 undefined in pedia.
@given("my bench \"{repo}\" holds nothing yet")
def step_m07_bench_empty(context, repo):
    context.page.route("**/api.github.com/repos/" + repo + "/contents/**",
                       lambda route: route.fulfill(status=404, content_type="application/json", body='{"message":"Not Found"}'))


# Shared (smoke ships to pedia): one file answers 503 the first time only.
@given('the server is busy the first time "{path}" is asked')
def step_busy_once(context, path):
    context.busy_asks = {path: 0}

    def handler(route):
        context.busy_asks[path] += 1
        if context.busy_asks[path] == 1:
            return route.fulfill(status=503, content_type="text/plain", body="busy")
        if "raw.githubusercontent.com" in route.request.url:   # the lab is private: raw would 404 here
            return route.fulfill(status=200, content_type="text/plain; charset=utf-8", body="# Lucky\n\nA good dog.\n")
        return route.continue_()
    context.page.route("**/" + path + "*", handler)


@then('the shelf asked for "{path}" twice')
def step_asked_twice(context, path):
    for _ in range(40):
        if context.busy_asks.get(path, 0) >= 2:
            break
        context.page.wait_for_timeout(250)
    assert context.busy_asks.get(path) == 2, "asked %s time(s)" % context.busy_asks.get(path)


# The lab is a private repo, pedia a public one: a scenario about pedia's own
# path says so instead of inheriting whichever site the suite runs against.
@given("the site is a public repository")
def step_site_public(context):
    context.page.add_init_script(
        "Object.defineProperty(window, 'lcRepoPrivate', { get: () => false, set: () => {}, configurable: true });")


@then('every embed on the page shows "{text}"')
def step_every_embed(context, text):
    context.page.wait_for_function(
        "t => { const e = [...document.querySelectorAll('.lc-embed')]; return e.length && e.every(x => x.textContent.includes(t)); }",
        arg=text, timeout=15_000)
