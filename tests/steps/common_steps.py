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
