import re
import base64
import json

from behave import given, when, then
from playwright.sync_api import expect

# The two-repo contract (save="my/…"): the page renders from the AUTHOR's
# repo (acme/demo, stubbed by the shared contents-API step), the learner's
# work reads/writes THEIR bench (stub/bench). These steps stub the bench
# side and record every write, so the scenarios can assert not just that a
# save happened, but WHICH repo received it — the whole point of the design.

BENCH = "stub/bench"


def _stub_bench(context, files, bench=BENCH):
    """Route the bench repo's contents API: GET serves `files`, PUT records."""
    repo_name = bench
    context.bench_commits = []
    context.author_commits = []
    context.bench_reads = []
    context.bench_files = files   # a later step may change what the bench holds

    def bench(route, req):
        path = req.url.split("/contents/", 1)[1].split("?")[0]
        if req.method == "GET":
            context.bench_reads.append(path)
            if path in files:
                route.fulfill(json={
                    "content": base64.b64encode(files[path].encode()).decode(),
                    "sha": "bench-sha-1",
                })
            else:
                route.fulfill(status=404, json={"message": "Not Found"})
        elif req.method == "PUT":
            body = json.loads(req.post_data)
            context.bench_commits.append({
                "path": path,
                "text": base64.b64decode(body.get("content", "")).decode(),
                "message": body.get("message", ""),
            })
            route.fulfill(json={"content": {"sha": "bench-sha-2"}})
        else:
            route.continue_()

    def author_put(route, req):
        # the author's repo must never see a write from a learner page.
        # GETs fall back to the earlier stub that serves the page document —
        # continue_() would go to the real network instead.
        if req.method == "PUT":
            context.author_commits.append(req.url)
            route.fulfill(status=403, json={"message": "forbidden"})
        else:
            route.fallback()

    def bench_tree(route, req):
        # the tree answers "what exists" so optional files (margins,
        # progress) are never read blindly — see lcBench.peek
        tree = [{"path": p, "type": "blob", "sha": "x" * 40} for p in files]
        route.fulfill(json={"sha": "HEAD", "tree": tree, "truncated": False})

    context.page.route("https://api.github.com/repos/" + repo_name + "/contents/**", bench)
    context.page.route("https://api.github.com/repos/" + repo_name + "/git/trees/**", bench_tree)
    context.page.route("https://api.github.com/repos/acme/demo-vault/contents/**", author_put)
    # a re-pairing later in the scenario sets the repo by hand; the init
    # script must not put the first bench back on every navigation
    context.page.add_init_script(
        "localStorage.setItem('lc_ed_pat', 'ghp_stub');"
        "if (!localStorage.getItem('lc_ed_repo')) localStorage.setItem('lc_ed_repo', '" + repo_name + "');"
    )


@given('a connected bench whose "{path}" does not exist yet')
def step_bench_empty(context, path):
    _stub_bench(context, {})


@given('a connected bench whose "{path}" holds "{text}"')
def step_bench_with(context, path, text):
    _stub_bench(context, {path: text.replace("\\n", "\n")})


@given('a connected bench whose "{path}" holds the document')
def step_bench_with_doc(context, path):
    """Same, with the file's body in a docstring — a page in their space can
    be several lines and carry components of its own."""
    _stub_bench(context, {path: context.text})


@when("the page flips into x-ray")
def step_flip_xray(context):
    # the margin loads on mode change — the moment the 404s used to fire
    context.page.evaluate("window.lcMode && window.lcMode.set('xray')")
    context.page.wait_for_function(
        "() => window.lcMode && window.lcMode.current() === 'xray'", timeout=5_000)


@then("no read was issued for any notes file")
def step_no_blind_notes_read(context):
    context.page.wait_for_timeout(1500)   # give the margin loader its beat
    hits = [p for p in context.bench_reads if ".notes.md" in p]
    assert not hits, "blind margin reads: %r" % hits


@then("the pad shows the author's starter")
def step_pad_starter(context):
    ta = context.page.locator(".lc-mdpad-in").first
    expect(ta).to_be_visible(timeout=15_000)
    expect(ta).to_have_value("# Starter résumé — replace me", timeout=10_000)


@then('the pad shows "{text}"')
def step_pad_shows(context, text):
    # trailing newline: a file ends with one, the pad does not add one, and
    # it is not a difference the learner can see — compare what is readable
    loc = context.page.locator(".lc-mdpad-in").first
    expect(loc).not_to_have_value("", timeout=10_000)
    got = (loc.input_value() or "").strip()
    assert got == text.strip(), "pad holds %r, expected %r" % (got, text)


@then("the pad's save button offers to connect the key")
def step_pad_save_offers_key(context):
    # Just in time (Michel 2026-12-15): 💾 stays live and asks the key on click.
    btn = context.page.locator(".lc-mdpad-save").first
    expect(btn).to_be_visible(timeout=10_000)
    expect(btn).to_be_enabled()
    assert "key" in (btn.get_attribute("title") or "").lower(), \
        "live without saying it asks a key: %r" % btn.get_attribute("title")


@then("the pad is marked as the reader's own")
def step_pad_mine(context):
    expect(context.page.locator(".lc-mdpad[data-lc-mine='1']").first) \
        .to_be_visible(timeout=10_000)
    expect(context.page.locator(".lc-mdpad-mine").first).to_be_visible()


@then("the pad is not marked as the reader's own")
def step_pad_not_mine(context):
    context.page.wait_for_timeout(800)   # give a (wrong) override time to land
    assert context.page.locator(".lc-mdpad[data-lc-mine='1']").count() == 0


@when('I type "{text}" into the pad and save')
def step_type_and_save(context, text):
    ta = context.page.locator(".lc-mdpad-in").first
    ta.wait_for(state="visible", timeout=15_000)
    ta.fill(text)
    btn = context.page.locator(".lc-mdpad-save").first
    expect(btn).to_be_enabled(timeout=10_000)
    btn.click()
    context.page.wait_for_timeout(800)


def _open_versions(context, pad_sel=".lc-mdpad"):
    """↺ Start over lives at the head of 🕘 Versions (Michel, 2026-10-11) —
    open the panel when it is not open yet, and wait for its head."""
    vbtn = context.page.locator(pad_sel + " ~ .lc-mdpad-bar .lc-ver-btn").first
    vbtn.wait_for(state="visible", timeout=15_000)
    if vbtn.get_attribute("aria-pressed") != "true":
        vbtn.click()
    context.page.locator(pad_sel + " ~ .lc-ver-panel .lc-mdpad-reset").first.wait_for(state="attached", timeout=15_000)
    return context.page.locator(pad_sel + " ~ .lc-ver-panel .lc-mdpad-reset").first


@when("I press the pad's start-over button")
def step_pad_reset(context):
    btn = _open_versions(context)
    expect(btn).to_be_visible(timeout=15_000)
    btn.click()
    context.page.wait_for_timeout(400)


@then('the bench received a commit to "{path}" containing "{text}"')
def step_bench_commit(context, path, text):
    # a save reads the bench before it writes (the ✋ check): wait for the commit
    for _ in range(40):
        hits = [c for c in context.bench_commits if c["path"] == path and text in c["text"]]
        if hits:
            break
        context.page.wait_for_timeout(250)
    hits = [c for c in context.bench_commits if c["path"] == path]
    assert hits, "no commit to %s — bench saw: %r" % (
        path, [c["path"] for c in context.bench_commits])
    assert text in hits[-1]["text"], hits[-1]["text"][:400]


@then("the bench received no commit")
def step_bench_no_commit(context):
    assert not context.bench_commits, context.bench_commits


@then("the author's repo received no commit")
def step_author_untouched(context):
    assert not context.author_commits, context.author_commits


@then('the dogs grid shows "{text}"')
def step_grid_shows(context, text):
    cell = context.page.locator(".lc-datagrid .ag-cell", has_text=text).first
    expect(cell).to_be_visible(timeout=20_000)


@then("the grid is marked as the reader's own")
def step_grid_mine(context):
    expect(context.page.locator(".lc-datagrid[data-lc-mine='1']").first) \
        .to_be_visible(timeout=10_000)
    expect(context.page.locator(".lc-dg-mine").first).to_be_visible()


@when("I press the grid's keep button")
def step_grid_keep(context):
    btn = context.page.locator(".lc-dg-save").first
    btn.wait_for(state="visible", timeout=20_000)
    expect(btn).to_be_enabled(timeout=10_000)
    btn.click()
    context.page.wait_for_timeout(800)


@when('the dataset "{name}" is repaired elsewhere')
def step_repair_dataset(context, name):
    # a repair arriving from ANYWHERE upstream — an edit, a query recompute,
    # a saved copy landing. The derived view must follow it either way.
    context.page.wait_for_selector(".lc-datagrid .ag-cell", timeout=20_000)
    context.page.evaluate(
        """(id) => {
             const rows = (window.lcDatasets[id] || []).map(
               r => Object.assign({}, r, { campus: 'Milwaukee' }));
             window.lcSetDataset(id, rows);
           }""",
        name,
    )
    context.page.wait_for_timeout(700)


@then('no grid cell still shows "{text}"')
def step_no_stale_cell(context, text):
    stale = context.page.evaluate(
        """(t) => Array.from(document.querySelectorAll('.lc-datagrid .ag-cell'))
                   .filter(c => (c.textContent || '').trim() === t).length""",
        text,
    )
    assert stale == 0, "%d cell(s) still showing the stale value %r" % (stale, text)


@then('the dataset "{name}" now reads "{text}"')
def step_dataset_reads(context, name, text):
    got = context.page.evaluate(
        "(id) => JSON.stringify(window.lcDatasets[id] || [])", name
    )
    assert text in got, "dataset %s does not carry %r: %s" % (name, text, got[:300])


@given('a learner connected to bench "{bench}" reading the class hub "{other}"')
def step_bench_vs_connected(context, bench, other):
    # the Canvas shape: ONE hub url framed for the whole class, each
    # learner connected to their own bench. Both repos record their
    # writes, so the assertion can say where the work actually landed.
    import base64 as _b64
    import json as _json
    context.bench_commits = []
    context.other_commits = []

    def record(bucket, own):
        def handler(route, req):
            path = req.url.split("/contents/", 1)[1].split("?")[0]
            if req.method == "PUT":
                body = _json.loads(req.post_data)
                bucket.append({
                    "path": path,
                    "text": _b64.b64decode(body.get("content", "")).decode(),
                })
                route.fulfill(json={"content": {"sha": "sha-x"}})
            elif req.method == "GET" and ("/contents/my/" in req.url or own):
                # the bench holds nothing yet: the save's ✋ check reads it
                # first, and must not reach the real GitHub (a 403 there
                # stopped the save in CI, 2026-12-19)
                route.fulfill(status=404, json={"message": "Not Found"})
            else:
                route.fallback()   # the earlier stub serves the document
        return handler

    context.page.route("https://api.github.com/repos/" + bench + "/contents/**",
                       record(context.bench_commits, True))
    context.page.route("https://api.github.com/repos/" + other + "/contents/**",
                       record(context.other_commits, False))
    context.page.add_init_script(
        "localStorage.setItem('lc_ed_pat', 'ghp_stub');"
        "localStorage.setItem('lc_ed_repo', '" + bench + "');"
    )


@then('the repo "{repo}" received no commit')
def step_other_untouched(context, repo):
    assert not context.other_commits, context.other_commits


@when("I open a cell editor in the dogs grid")
def step_open_cell_editor(context):
    cell = context.page.locator(".lc-datagrid .ag-cell").first
    cell.wait_for(state="visible", timeout=20_000)
    cell.dblclick()
    context.page.wait_for_selector('.lc-datagrid input[type="text"]', timeout=10_000)


@then("the cell editor refuses autofill")
def step_editor_refuses_autofill(context):
    attrs = context.page.evaluate(
        """() => {
          const i = document.querySelector('.lc-datagrid input[type=\"text\"]');
          return i && { ac: i.getAttribute('autocomplete'),
                        name: i.getAttribute('name'),
                        lp: i.getAttribute('data-lpignore') };
        }"""
    )
    assert attrs, "no editor input found"
    assert attrs["ac"] == "off" and attrs["name"] == "lc-cell" and attrs["lp"] == "true", attrs


@given('the bench remembers two earlier versions of "{path}", each with a kept paragraph')
def step_bench_history_kept(context, path):
    step_bench_history(context, path, kept=True)


@given('the bench remembers two earlier versions of "{path}"')
def step_bench_history(context, path, kept=False):
    # the commit list and the by-ref reads that back it — the shape the
    # GitHub API answers with, so the panel exercises the real contract
    # a version's content follows the FILE's kind — prose for a pad, rows
    # for a grid — so each component's diff reads real data of its own shape
    if path.endswith((".yaml", ".yml", ".json")):
        VERSIONS = {"sha-old": "- name: Rex\n  campus: Milwauke\n",
                    "sha-mid": "- name: Rex\n  campus: MKE\n"}
    elif kept:   # a second block the versions share: the replay must keep its element
        VERSIONS = {"sha-old": "# Draft one\n\nKept line.\n", "sha-mid": "# Draft two\n\nKept line.\n"}
    else:
        VERSIONS = {"sha-old": "# Draft one\n", "sha-mid": "# Draft two\n"}

    def commits(route, req):
        route.fulfill(json=[
            {"sha": "sha-mid",
             "commit": {"author": {"date": "2026-08-02T09:00:00Z"},
                        "message": "\u270d\ufe0f cv"}},
            {"sha": "sha-old",
             "commit": {"author": {"date": "2026-08-01T09:00:00Z"},
                        "message": "\u270d\ufe0f cv"}},
        ])

    def at_ref(route, req):
        for sha, text in VERSIONS.items():
            if "ref=" + sha in req.url:
                route.fulfill(status=200, content_type="text/plain", body=text)
                return
        route.fallback()

    context.page.route("https://api.github.com/repos/" + BENCH + "/commits*", commits)
    # REGEX, not a glob. Playwright compiles "contents/**?ref=*" down to
    # "contents/([^/]*).ref=([^/]*)" — the ** collapses to single-star,
    # no-slash semantics once a ? follows it, so it could never match a path
    # with a folder in it. This route silently never fired: the plain
    # contents/** stub answered instead, with the CURRENT file's JSON
    # envelope, and three scenarios have been failing on that ever since —
    # the pad "restored" a version by displaying {"content": "…"} verbatim,
    # and the grid diffed its live rows against that same envelope, so every
    # row read as added and no was/now pair could exist. The engine was
    # right throughout: readAt asks for ?ref= with Accept: raw, which is
    # exactly what GitHub answers with.
    context.page.route(
        re.compile(r"https://api\.github\.com/repos/" + re.escape(BENCH)
                   + r"/contents/.*[?&]ref="),
        at_ref)


@when("I open the pad's version list")
def step_open_versions(context):
    btn = context.page.locator(".lc-mdpad-bar .lc-ver-btn").first
    expect(btn).to_be_visible(timeout=15_000)
    btn.click()
    context.page.wait_for_selector(".lc-ver-panel li", timeout=10_000)


@then("the list shows {n:d} saved versions")
def step_version_count(context, n):
    expect(context.page.locator(".lc-ver-panel li")).to_have_count(n, timeout=10_000)


@when("I compare the oldest version")
def step_compare_oldest(context):
    context.page.locator(".lc-ver-panel li").last.locator(
        "button", has_text="compare").click()
    context.page.wait_for_timeout(700)


@then("the difference is shown line by line")
def step_diff_shown(context):
    box = context.page.locator(".lc-ver-diff")
    expect(box).to_be_visible(timeout=10_000)
    assert box.locator(".del").count() > 0, "no removed line marked"
    assert box.locator(".add").count() > 0, "no added line marked"


@when("I bring back the oldest version")
def step_bring_back(context):
    context.page.locator(".lc-ver-panel li").last.locator(
        "button", has_text="bring back").click()
    context.page.wait_for_timeout(800)


@when("I open the grid's version list")
def step_open_grid_versions(context):
    btn = context.page.locator(".lc-dg-savebar .lc-ver-btn").first
    expect(btn).to_be_visible(timeout=20_000)
    btn.click()
    context.page.wait_for_selector(".lc-ver-panel li", timeout=10_000)


@when('I type "{text}" into a grid cell without leaving it')
def step_type_cell_open(context, text):
    # deliberately NO Enter, NO Tab, no click elsewhere — the editor stays
    # open, which is the state that used to lose the change
    cell = context.page.locator(".lc-datagrid .ag-cell").nth(1)
    cell.wait_for(state="visible", timeout=20_000)
    cell.dblclick()
    inp = context.page.locator('.lc-datagrid input[type="text"]').first
    inp.wait_for(state="visible", timeout=10_000)
    inp.fill(text)


@then("the difference is a grid showing only the changed rows")
def step_diff_is_grid(context):
    box = context.page.locator(".lc-ver-diff")
    expect(box).to_be_visible(timeout=15_000)
    grid = box.locator(".lc-datagrid")
    expect(grid).to_be_visible(timeout=15_000)
    cells = box.locator(".ag-cell")
    expect(cells.first).to_be_visible(timeout=15_000)
    txt = box.inner_text()
    assert "was" in txt and "now" in txt, "no was/now pair in the difference: %s" % txt[:200]


@then('the bench received {n:d} commits to "{path}"')
def step_commit_count(context, n, path):
    hits = [c for c in context.bench_commits if c["path"] == path]
    assert len(hits) == n, "expected %d commit(s) to %s, saw %d: %r" % (
        n, path, len(hits), [c["text"][:30] for c in hits])
    context.lc_hits = hits


@then("the first of them is the lesson's starter")
def step_first_is_starter(context):
    first = context.lc_hits[0]
    assert "Starter" in first["text"] or "starter" in first["text"], \
        "the first commit is not the author's seed: %r" % first["text"][:80]
    assert first.get("message", "").startswith("\U0001f4c4 starter"), \
        "the starter commit is not labelled as one: %r" % first.get("message")


@then('the last of them holds "{text}"')
def step_last_holds(context, text):
    assert text in context.lc_hits[-1]["text"], context.lc_hits[-1]["text"][:120]


@given('the bench remembers a starter and a change for "{path}"')
def step_history_with_starter(context, path):
    def commits(route, req):
        route.fulfill(json=[
            {"sha": "sha-mine",
             "commit": {"author": {"date": "2026-08-02T09:00:00Z"},
                        "message": "\u270d\ufe0f cv"}},
            {"sha": "sha-seed",
             "commit": {"author": {"date": "2026-08-01T09:00:00Z"},
                        "message": "\U0001f4c4 starter — before my first change"}},
        ])
    context.page.route("https://api.github.com/repos/" + BENCH + "/commits*", commits)


@then("the oldest version is labelled as the lesson's starter")
def step_starter_labelled(context):
    last = context.page.locator(".lc-ver-panel li").last
    expect(last).to_contain_text("starter", timeout=10_000)
    assert "starter" in (last.get_attribute("class") or ""), \
        "the starter row is not marked apart from the learner's own versions"


@then("the changed value is marked red where it was and green where it is")
def step_values_coloured(context):
    box = context.page.locator(".lc-ver-diff")
    expect(box.locator(".ag-cell.lc-dg-was").first).to_be_visible(timeout=15_000)
    expect(box.locator(".ag-cell.lc-dg-now").first).to_be_visible(timeout=10_000)


@then("the slot shows the lesson's seed")
def step_slot_seed(context):
    slot = context.page.locator(".lc-bench-slot").first
    expect(slot).to_contain_text("Wire me", timeout=15_000)


@then('the slot shows "{text}"')
def step_slot_shows(context, text):
    expect(context.page.locator(".lc-bench-slot").first).to_contain_text(
        text, timeout=15_000)


@then('the slot commits to "{path}"')
def step_slot_target(context, path):
    # the whole trick: the region is its OWN source, so the editor's
    # closest() lands on the bench instead of the read-only lesson
    slot = context.page.locator(".lc-bench-slot").first
    expect(slot).to_have_attribute("data-lc-src-path", path, timeout=10_000)
    repo = slot.get_attribute("data-lc-src-repo")
    assert repo == BENCH, "the slot points at %r, not the learner's bench" % repo


@then("the slot is marked as the reader's own")
def step_slot_mine(context):
    expect(context.page.locator(".lc-bench-slot[data-lc-mine='1']").first
           ).to_be_visible(timeout=15_000)


@given('the signed-in learner is "{login}"')
def step_signed_in(context, login):
    """The topbar caches the account; the bench stripe reads it from there."""
    context.page.add_init_script(
        "localStorage.setItem('lc_gh_user', JSON.stringify(%s))"
        % json.dumps({"login": login, "avatar_url": ""})
    )


@then('the slot\'s stripe names "{who}"')
def step_stripe_who(context, who):
    expect(context.page.locator(".lc-bench-head .lc-bench-who").first).to_have_text(
        who, timeout=15_000
    )


@then("the slot's stripe says it is still the lesson's copy")
def step_stripe_seed(context):
    expect(context.page.locator(".lc-bench-head .lc-bench-seed").first).to_be_visible(
        timeout=15_000
    )


@then('the slot is in the "{state}" state')
def step_slot_state(context, state):
    slot = context.page.locator(".lc-bench-slot").first
    expect(slot).to_have_attribute("data-state", state, timeout=15_000)


@when("the lesson's check on the slot passes")
def step_marker_passes(context):
    """The runner's own path: a settled status announces itself on the bus."""
    context.page.evaluate(
        """() => { const f = document.querySelector('.lc-feature[data-grades]');
                   f.setAttribute('data-status', 'passing');
                   document.dispatchEvent(new CustomEvent('lc-model-changed')); }"""
    )
    context.page.wait_for_timeout(400)


@then('the slot offers "{label}"')
def step_slot_save_button(context, label):
    b = context.page.locator(".lc-bench-save").first
    expect(b).to_be_visible(timeout=15_000)
    expect(b).to_contain_text(label.replace("💾 ", ""))


@then('a bench stripe names "{path}"')
def step_stripe_path(context, path):
    stripe = context.page.locator(".lc-bench-lite .lc-bench-path", has_text=path).first
    expect(stripe).to_be_visible(timeout=15_000)
    context._lc_stripe = stripe


@then('that stripe keeps the full path "{path}" in its tooltip')
def step_stripe_title(context, path):
    """The chip shows the address inside the course; the whole path is one
    hover away, for the moment a learner needs to find the file in their repo."""
    got = context._lc_stripe.get_attribute("title")
    assert got == path, f"tooltip is {got!r}, expected {path!r}"


@then('that stripe reads "{label}"')
def step_stripe_state(context, label):
    chip = context.page.locator(".lc-bench-lite .lc-bench-state").first
    expect(chip).to_have_text(label, timeout=15_000)


@when("I open the slot's menu")
def step_open_slot_menu(context):
    btn = context.page.locator(".lc-bench-more").first
    btn.wait_for(state="visible", timeout=15_000)
    btn.click()
    context.page.wait_for_selector(".lc-bench-menu", timeout=5_000)


@when('I choose "{label}"')
def step_menu_choose(context, label):
    context.page.locator(".lc-bench-menu button", has_text=label).first.click()
    context.page.wait_for_selector(".lc-ver-panel li", timeout=10_000)


@then('"{label}" is offered')
def step_menu_enabled(context, label):
    b = context.page.locator(".lc-bench-menu button", has_text=label).first
    expect(b).to_be_enabled(timeout=5_000)


@then('"{label}" is greyed out')
def step_menu_disabled(context, label):
    b = context.page.locator(".lc-bench-menu button", has_text=label).first
    expect(b).to_be_disabled(timeout=5_000)


@then("merging a behind device never lowers the record")
def step_merge_monotonic(context):
    got = context.page.evaluate("""() => {
      const P = window.lcProgress;
      const laptop = { "gh:a/b/one": { won: 3, total: 4, green: 2, feats: 2, ts: "2026-08-11T12:00Z" } };
      const phone  = { "gh:a/b/one": { won: 1, total: 2, green: 0, feats: 2, ts: "2026-08-10T09:00Z" } };
      const m1 = P.merge(laptop, phone), m2 = P.merge(phone, laptop);
      return [m1["gh:a/b/one"], m2["gh:a/b/one"]];
    }""")
    for side in got:
        assert side["won"] == 3 and side["total"] == 4 and side["green"] == 2, side
        assert side["ts"] == "2026-08-11T12:00Z", side


@then("a progress file it wrote reads back intact")
def step_progress_intact(context):
    ok = context.page.evaluate("""() => {
      const P = window.lcProgress;
      const text = P.serialise({ "gh:a/b/one": { won: 2, total: 3, green: 1, feats: 1, ts: "2026-08-11T10:00Z" } });
      const back = P.parse(text);
      return back.intact && back.map["gh:a/b/one"].won === 2;
    }""")
    assert ok, "a file the engine wrote did not read back intact"


@then("the same file with a typed-in line does not")
def step_progress_tampered(context):
    flagged = context.page.evaluate("""() => {
      const P = window.lcProgress;
      const text = P.serialise({ "gh:a/b/one": { won: 2, total: 3, green: 1, feats: 1, ts: "2026-08-11T10:00Z" } });
      const hand = text.replace("2/3", "3/3");
      return !P.parse(hand).intact;
    }""")
    assert flagged, "a hand-edited file still matched its checksum"


@when("a quiz on this page is answered")
def step_fake_quiz(context):
    """Write the record score.md would write — the page under test has no
    quiz of its own, and what is being proved is the RIDE, not the quiz."""
    context.page.evaluate("""() => {
      const key = window.lcPageScores.norm();
      const all = JSON.parse(localStorage.getItem("lc_scores") || "{}");
      all[key] = { won: 1, total: 1, quizzes: 1, ts: "2026-08-11T10:00:00Z" };
      localStorage.setItem("lc_scores", JSON.stringify(all));
    }""")


@then("the page shows {n:d} bench stripe")
@then("the page shows {n:d} bench stripes")
def step_stripe_count(context, n):
    """One frame per space, not one per file: a saving block inside a bench
    slot renders bare — the frame around it already named the owner."""
    context.page.wait_for_timeout(600)
    got = context.page.locator(".lc-bench-slot").count()
    assert got == n, f"expected {n} bench frame(s), found {got}"


@then("the persona inside it still rendered")
def step_nested_persona(context):
    expect(context.page.locator(".lc-persona").first).to_be_visible(timeout=15_000)


@then('the bench was read at "{path}"')
def step_bench_read_path(context, path):
    """WHERE a document is read from is the whole contract: written to the
    lesson folder and read from the bench root is the same file name and two
    different files."""
    reads = getattr(context, "bench_reads", [])
    assert path in reads, "the bench was read at %r, never at %r" % (reads, path)


@when("the learner leaves the page without saving")
def step_leave_page(context):
    """the tab goes hidden — what iOS fires when a learner switches away,
    and what progress.md listens to; then the write is given time to land"""
    context.page.evaluate("""() => {
      Object.defineProperty(document, "visibilityState", { configurable: true, get: () => "hidden" });
      document.dispatchEvent(new Event("visibilitychange"));
    }""")
    context.page.wait_for_timeout(1500)


@when('I type "{text}" into the pad')
def step_type_only(context, text):
    ta = context.page.locator(".lc-mdpad-in").first
    ta.wait_for(state="visible", timeout=15_000)
    ta.fill(text)
    context.page.wait_for_timeout(500)


@when("I press the pad's 💾")
def step_press_pad_save(context):
    btn = context.page.locator(".lc-mdpad-save").first
    expect(btn).to_be_enabled(timeout=10_000)
    btn.click()


@given('the key is re-paired to the bench "{bench}" holding nothing')
def step_repair_bench(context, bench):
    """a second learner on the same browser, or the same learner's real bench
    after a misdirected first pairing — the record must follow the bench"""
    _stub_bench(context, {}, bench=bench)
    context.page.evaluate("(b) => localStorage.setItem('lc_ed_repo', b)", bench)
    # registered last, runs last: the re-pairing wins on the next navigation
    context.page.add_init_script("localStorage.setItem('lc_ed_repo', '" + bench + "');")


@given("the key is paired to the site's own repo")
def step_pair_site(context):
    """whichever repo THIS site was built from — the lab on the rig, pedia in
    its own suite; pointing the key at it is exactly what put a public copy
    of Michel's record at pedia's root"""
    context.page.goto(context.base_url + "/run.html")
    context.page.wait_for_function("() => typeof window.lcSiteRepo === 'string'", timeout=20_000)
    site = context.page.evaluate("() => window.lcSiteRepo") or "michelzam/lightcodelab"
    _stub_bench(context, {}, bench=site)


@then('the bench received a commit to "{path}" without "{text}"')
def step_bench_commit_without(context, path, text):
    hits = [c for c in context.bench_commits if c["path"] == path]
    assert hits, "no commit to %s — bench saw: %r" % (path, [c["path"] for c in context.bench_commits])
    assert text not in hits[-1]["text"], "a foreign row travelled:\n" + "\n---\n".join(
        c["message"] + " @ " + c["path"] + "\n" + c["text"][:300] for c in context.bench_commits)


@given('the key is paired to ada\'s own fork "{fork}" whose record holds a vault row for "{page}"')
def step_pair_fork(context, fork, page):
    """the misdirected pairing: the learner's own fork of the hub, with the
    record the app wrote there — never to be written again"""
    import zlib
    body = "# lc-progress v1\ngh:acme/demo-vault/" + page + "\t2/2\t0/0\t2026-09-10T15:00:00Z\n"
    record = body + "crc %08x\n" % (zlib.crc32(body.encode()) & 0xFFFFFFFF)
    context.fork_commits = []

    def fork_api(route, req):
        if req.method == "PUT":
            context.fork_commits.append(req.url)
            route.fulfill(status=200, json={"content": {"sha": "fork-sha"}})
        elif req.url.split("/contents/", 1)[1].split("?")[0] == "__progress.txt":
            context.fork_reads = getattr(context, "fork_reads", 0) + 1
            route.fulfill(json={"content": base64.b64encode(record.encode()).decode(), "sha": "fork-p1"})
        else:
            route.fulfill(status=404, json={"message": "Not Found"})

    context.page.route("https://api.github.com/repos/" + fork + "/contents/**", fork_api)
    # the key names its owner — the one fact the repair needs
    context.page.route("https://api.github.com/user",
                       lambda route, req: route.fulfill(json={"login": fork.split("/")[0], "avatar_url": ""}))
    context.page.add_init_script(
        "localStorage.setItem('lc_ed_pat', 'ghp_stub');"
        "if (!localStorage.getItem('lc_ed_repo')) { localStorage.setItem('lc_ed_repo', '" + fork + "'); localStorage.setItem('lc_ed_session', 'demo'); }"
    )


@given('the org bench "{bench}" exists and is empty')
def step_org_bench_exists(context, bench):
    context.page.route("https://api.github.com/repos/" + bench,
                       lambda route, req: route.fulfill(json={"full_name": bench, "private": True}))
    _stub_bench(context, {}, bench=bench)


@then("the fork received no commit")
def step_fork_untouched(context):
    assert not context.fork_commits, context.fork_commits


@then('the key is now paired to "{bench}"')
def step_paired_now(context, bench):
    got = context.page.evaluate("() => localStorage.getItem('lc_ed_repo')")
    assert got == bench, "paired to %r" % got


@given('the key is paired as the material\'s author to "{repo}"')
def step_pair_author(context, repo):
    """the author's own connection: the paired repo IS the source repo, and
    the pairing wears the lc:author stamp the editor gives it. PUTs are
    recorded like a bench's; GETs fall back to the page stub."""
    context.bench_commits = []
    context.bench_reads = []

    def source(route, req):
        path = req.url.split("/contents/", 1)[1].split("?")[0]
        if req.method == "PUT":
            body = json.loads(req.post_data)
            context.bench_commits.append({
                "path": path,
                "text": base64.b64decode(body.get("content", "")).decode(),
                "message": body.get("message", ""),
            })
            route.fulfill(json={"content": {"sha": "src-sha-2"}})
        elif req.method == "GET" and path.startswith("__sandbox/"):
            context.bench_reads.append(path)
            route.fulfill(status=404, json={"message": "Not Found"})
        else:
            route.fallback()

    def tree(route, req):
        route.fulfill(json={"sha": "HEAD", "tree": [], "truncated": False})

    context.page.route("https://api.github.com/repos/" + repo + "/contents/**", source)
    context.page.route("https://api.github.com/repos/" + repo + "/git/trees/**", tree)
    context.page.add_init_script(
        "localStorage.setItem('lc_ed_pat', 'ghp_stub');"
        "localStorage.setItem('lc_ed_repo', '" + repo + "');"
        "localStorage.setItem('lc_ed_session', 'lc:author');"
    )


@given('the bench is paired to the class "{session}"')
def step_pair_class(context, session):
    context.page.add_init_script(
        "localStorage.setItem('lc_ed_session', '" + session + "');"
    )


@then("the source received no commit outside the sandbox")
def step_source_untouched(context):
    stray = [c["path"] for c in context.bench_commits if not c["path"].startswith("__sandbox/")]
    assert not stray, "the course source was written: %r" % stray


@then('the bench received no commit under "{prefix}"')
def step_bench_no_commit_under(context, prefix):
    hits = [c["path"] for c in context.bench_commits if c["path"].startswith(prefix)]
    assert not hits, "a learner's save went under %s: %r" % (prefix, hits)



# ── 🎞 replay ──────────────────────────────────────────────────────────
PAD = '[data-lc-id="cv"]'


@when("I press the pad's replay button")
def step_press_replay(context):
    """🎞 lives at the head of the 🕘 Versions list (Michel, 2026-10-06):
    open the list if it is folded, then press."""
    if context.page.locator(".lc-ver-panel").count() == 0:
        hist = context.page.locator(".lc-mdpad-bar .lc-ver-btn").first
        expect(hist).to_be_visible(timeout=15_000)
        hist.click()
    btn = context.page.locator(".lc-ver-panel .lc-ver-play").first
    expect(btn).to_be_visible(timeout=15_000)
    btn.click()
    context.page.wait_for_selector(PAD + "[data-lc-replay]", timeout=10_000)


@then("the replay holds {n:d} frames and opens on the first")
def step_replay_frames(context, n):
    pad = context.page.locator(PAD)
    expect(pad).to_have_attribute("data-lc-frames", str(n), timeout=10_000)
    expect(pad).to_have_attribute("data-lc-frame", "0", timeout=10_000)
    expect(context.page.locator(".lc-mdpad-replaybar input[type=range]")).to_be_visible(timeout=5_000)


@then("the pad's editor is hidden behind the diff pane")
def step_editor_hidden(context):
    expect(context.page.locator(PAD + " .lc-mdpad-diff")).to_be_visible(timeout=5_000)
    expect(context.page.locator(PAD + " .lc-mdpad-in")).to_be_hidden(timeout=5_000)


@when("I scrub the replay to frame {n:d}")
def step_scrub(context, n):
    s = context.page.locator(".lc-mdpad-replaybar input[type=range]")
    s.evaluate("(e, v) => { e.value = v; e.dispatchEvent(new Event('input', { bubbles: true })); }", str(n - 1))
    expect(context.page.locator(PAD)).to_have_attribute("data-lc-frame", str(n - 1), timeout=5_000)


@then('the diff pane marks "{added}" as added and "{removed}" as removed')
def step_diff_cues(context, added, removed):
    diff = context.page.locator(PAD + " .lc-mdpad-diff")
    expect(diff.locator(".add")).to_contain_text(added, timeout=5_000)
    expect(diff.locator(".del")).to_contain_text(removed, timeout=5_000)


@then('the pad\'s preview shows "{text}"')
def step_preview_shows(context, text):
    expect(context.page.locator(PAD + " .lc-mdpad-out")).to_contain_text(text, timeout=5_000)


@then('the word "{word}" is marked inside the added line')
def step_word_marked(context, word):
    expect(context.page.locator(PAD + " .lc-mdpad-diff .add b")).to_have_text(word, timeout=5_000)


@then("the diff pane's text carries no sign")
def step_no_sign_in_text(context):
    """The + and − live in the gutter as drawn marks: what a reader selects
    and copies is the frame's text, nothing else."""
    text = context.page.locator(PAD + " .lc-mdpad-diff").inner_text()
    lines = [l for l in text.split("\n") if l.strip()]
    assert lines and all(not l.lstrip().startswith(("+", "−", "-")) for l in lines), lines


@when("I press the moonwalk")
def step_moonwalk(context):
    context.page.locator(".lc-mdpad-replaybar .lc-mdpad-back").click()


@when("I press play")
def step_play(context):
    context.pad_height = context.page.locator(PAD).bounding_box()["height"]
    context.page.locator(".lc-mdpad-replaybar .lc-mdpad-play").click()


@then("every added line has finished unfolding")
def step_unfolded(context):
    expect(context.page.locator(PAD)).not_to_have_attribute("data-lc-animating", "1", timeout=10_000)
    adds = context.page.locator(PAD + " .lc-mdpad-diff .add")
    assert adds.count() > 0, "no added line in the frame"
    for i in range(adds.count()):
        expect(adds.nth(i)).to_have_css("opacity", "1", timeout=5_000)
        assert adds.nth(i).bounding_box()["height"] > 4, "an added line is still folded"


@then("the pad kept its height")
def step_height_kept(context):
    h = context.page.locator(PAD).bounding_box()["height"]
    assert abs(h - context.pad_height) < 2, (h, context.pad_height)


@then("the replay lands on frame {n:d}")
def step_lands(context, n):
    expect(context.page.locator(PAD)).to_have_attribute("data-lc-frame", str(n - 1), timeout=10_000)


@when("I stop the replay")
def step_stop_replay(context):
    context.page.locator(".lc-ver-panel .lc-ver-play").first.click()
    context.page.wait_for_selector(PAD + ":not([data-lc-replay])", timeout=5_000)
    expect(context.page.locator(PAD + " .lc-mdpad-in")).to_be_visible(timeout=5_000)


# ── 💾 Save… (comment="true"), and buttons that are off when they would do
#    nothing (Michel, 2026-10-06) ─────────────────────────────────────────

def _diary_pad(context):
    return context.page.locator(".lc-mdpad[data-lc-id='diary']").first


def _diary_bar(context):
    return context.page.locator(".lc-mdpad[data-lc-id='diary'] ~ .lc-mdpad-bar").first


@then('the diary pad\'s save button reads "{text}"')
def step_diary_save_reads(context, text):
    btn = _diary_bar(context).locator(".lc-mdpad-save")
    expect(btn).to_have_text(text, timeout=10_000)


@when('I type "{text}" into the diary pad and press Save…')
def step_diary_type_save(context, text):
    ta = _diary_pad(context).locator(".lc-mdpad-in")
    ta.wait_for(state="visible", timeout=15_000)
    ta.fill(text)
    btn = _diary_bar(context).locator(".lc-mdpad-save")
    expect(btn).to_be_enabled(timeout=10_000)
    btn.click()
    context.page.wait_for_timeout(300)


@when('I type "{text}" into the diary pad')
def step_diary_type(context, text):
    ta = _diary_pad(context).locator(".lc-mdpad-in")
    ta.wait_for(state="visible", timeout=15_000)
    ta.fill(text)
    context.page.wait_for_timeout(300)


@then("the diary pad asks what I just did")
def step_diary_asks(context):
    box = context.page.locator(".lc-mdpad-commentbar input").first
    expect(box).to_be_visible(timeout=10_000)
    expect(box).to_be_focused()
    # the question is open: a second 💾 would make no sense, so it is off
    expect(_diary_bar(context).locator(".lc-mdpad-save")).to_be_disabled()
    # and nothing has been written yet
    assert not context.bench_commits, "the question is still open, yet something was written"


@then("the question is not a sign-in for the password manager")
def step_diary_not_signin(context):
    # Michel 2026-10-13: Chrome offered to save "the password" after a
    # Save… — the typed line sat loose beside the page's key box.
    got = context.page.evaluate("""() => {
      const i = document.querySelector('.lc-mdpad-commentbar input');
      const f = i && i.form;
      return { form: !!f, keys: f ? f.querySelectorAll('input[type=password]').length : -1,
               ac: i ? i.getAttribute('autocomplete') : null };
    }""")
    assert got["form"], "the line is a loose field — the browser pairs it with the key box"
    assert got["keys"] == 0, "the line's form holds a key field"
    assert got["ac"] == "off", "the line is not marked as data (autocomplete=%r)" % got["ac"]


@when('I answer "{line}" and keep')
def step_diary_answer(context, line):
    box = context.page.locator(".lc-mdpad-commentbar input").first
    box.fill(line)
    box.press("Enter")
    context.page.wait_for_timeout(1000)


@when("I cancel the question")
def step_diary_cancel(context):
    box = context.page.locator(".lc-mdpad-commentbar input").first
    box.press("Escape")
    context.page.wait_for_timeout(300)
    assert context.page.locator(".lc-mdpad-commentbar").count() == 0, "the question did not close"


@then('the bench received a commit to "{path}" with the message "{message}"')
def step_bench_commit_message(context, path, message):
    hits = [c for c in context.bench_commits if c["path"] == path]
    assert hits, "no commit to %s — bench saw: %r" % (path, [c["path"] for c in context.bench_commits])
    got = hits[-1]["message"]
    assert got == message, "the version is named %r, expected %r" % (got, message)


@then("the diary pad's save button is on again")
def step_diary_save_on(context):
    expect(_diary_bar(context).locator(".lc-mdpad-save")).to_be_enabled(timeout=5_000)


@then("the diary pad's start-over is off, saying why, and its save keeps the lesson's copy")
def step_diary_buttons_off(context):
    bar = _diary_bar(context)
    save, reset = bar.locator(".lc-mdpad-save"), _open_versions(context, ".lc-mdpad[data-lc-id='diary']")
    expect(reset).to_be_disabled(timeout=10_000)
    assert "starter" in (reset.get_attribute("title") or "").lower(), reset.get_attribute("title")
    # the starter can be kept as it is (Michel, 2026-10-25): 💾 is on, and says so
    expect(save).to_be_enabled()
    assert "lesson's copy" in (save.get_attribute("title") or ""), save.get_attribute("title")


@then("the diary pad's save and start-over buttons are on")
def step_diary_buttons_on(context):
    bar = _diary_bar(context)
    expect(bar.locator(".lc-mdpad-save")).to_be_enabled(timeout=5_000)
    expect(_open_versions(context, ".lc-mdpad[data-lc-id='diary']")).to_be_enabled()


@then("the pad's versions button reads {state}")
def step_versions_pressed(context, state):
    btn = context.page.locator(".lc-mdpad-bar .lc-ver-btn").first
    btn.wait_for(state="visible", timeout=15_000)
    want = "true" if state == "on" else "false"
    expect(btn).to_have_attribute("aria-pressed", want, timeout=5_000)


@then("every version row shows its name")
def step_versions_names(context):
    rows = context.page.locator(".lc-ver-panel li")
    expect(rows.first).to_be_visible(timeout=15_000)
    n = rows.count()
    for i in range(n):
        li = rows.nth(i)
        if "starter" in (li.get_attribute("class") or ""):
            continue
        assert li.locator(".lc-ver-msg").count() == 1, "row %d has no name column" % i


@when("I close the pad's version list")
def step_close_versions(context):
    btn = context.page.locator(".lc-mdpad-bar .lc-ver-btn").first
    btn.click()
    context.page.wait_for_timeout(300)
    assert context.page.locator(".lc-ver-panel").count() == 0, "the list is still open"


@then("the pad's bar carries no replay button")
def step_no_replay_in_bar(context):
    assert context.page.locator(".lc-mdpad-bar .lc-mdpad-replay").count() == 0, \
        "🎞 is still in the bar — it belongs at the head of 🕘 Versions"


@when('I click the version row named "{name}"')
def step_click_version_row(context, name):
    row = context.page.locator(".lc-ver-panel li", has=context.page.locator(".lc-ver-msg", has_text=name)).first
    expect(row).to_be_visible(timeout=10_000)
    row.click()
    context.page.wait_for_selector(PAD + "[data-lc-replay]", timeout=10_000)
    context.page.wait_for_timeout(600)


@then('the version row named "{name}" is the selected one')
def step_version_row_selected(context, name):
    sel = context.page.locator(".lc-ver-panel li.selected")
    expect(sel).to_have_count(1, timeout=5_000)
    expect(sel.locator(".lc-ver-msg")).to_have_text(name)


@then("the list is still open")
def step_list_open(context):
    assert context.page.locator(".lc-ver-panel").count() == 1, "the list folded"
    expect(context.page.locator(".lc-mdpad-bar .lc-ver-btn").first).to_have_attribute("aria-pressed", "true")


# ── 📱 a phone: the pad stacks, preview above source ─────────────────────

@given("the screen is a phone")
def step_phone_screen(context):
    context.page.set_viewport_size({"width": 390, "height": 844})


def _geometry(context):
    return context.page.evaluate(
        """() => {
             const pad = document.querySelector('[data-lc-id="cv"]');
             const r = el => el ? Math.round(el.getBoundingClientRect().height) : 0;
             return { pad: r(pad), out: r(pad.querySelector('.lc-mdpad-out')),
                      diff: r(pad.querySelector('.lc-mdpad-diff')),
                      src: r(pad.querySelector('.lc-mdpad-src') || pad.querySelector('.lc-mdpad-in')),
                      outStyle: pad.querySelector('.lc-mdpad-out').style.height };
           }""")


@when("I note the pad's geometry")
def step_note_geometry(context):
    context.geo = _geometry(context)


@then("the diff pane is as tall as the editor was")
def step_diff_tall(context):
    now = _geometry(context)
    assert now["diff"] >= context.geo["src"] - 2, \
        "the diff pane is %d px tall, the editor was %d — squeezed" % (now["diff"], context.geo["src"])


@then("the preview kept its height")
def step_preview_kept(context):
    now = _geometry(context)
    assert abs(now["out"] - context.geo["out"]) < 2, \
        "the preview is %d px, it was %d — the pad jumped" % (now["out"], context.geo["out"])


@then("the preview breathes again")
def step_preview_free(context):
    now = _geometry(context)
    assert now["outStyle"] == "", "the preview is still pinned at %r" % now["outStyle"]


@when("I pick two version rows one right after the other")
def step_pick_two_rows(context):
    rows = context.page.locator(".lc-ver-panel li.pick")
    expect(rows.nth(1)).to_be_visible(timeout=10_000)
    rows.nth(0).click()
    rows.nth(1).click()           # no wait between: the frames are still loading
    context.page.wait_for_selector(PAD + "[data-lc-replay]", timeout=10_000)
    context.page.wait_for_timeout(1200)


@then("there is one replay, one diff pane, one slider")
def step_one_replay(context):
    pad = context.page.locator(PAD)
    assert pad.locator(".lc-mdpad-diff").count() == 1, "%d diff panes" % pad.locator(".lc-mdpad-diff").count()
    assert context.page.locator(".lc-mdpad-replaybar").count() == 1, \
        "%d slider bars" % context.page.locator(".lc-mdpad-replaybar").count()
    h = pad.locator(".lc-mdpad-diff").bounding_box()["height"]
    assert h > 60, "the diff pane is a %d px strip" % h


@then('the diff pane paints "{text}" as the editor does')
def step_diff_painted(context, text):
    diff = context.page.locator(PAD + " .lc-mdpad-diff")
    expect(diff.locator(".md-h")).to_contain_text(text, timeout=5_000)


@then('the replay\'s subtitle reads "{text}"')
def step_replay_subtitle(context, text):
    sub = context.page.locator(PAD + " .lc-mdpad-sub.on")
    expect(sub).to_have_text(text, timeout=5_000)


@then("the subtitle floats on the editor, under the change")
def step_subtitle_on_editor(context):
    box = context.page.evaluate("""(pad) => {
      const w = document.querySelector(pad), s = w.querySelector('.lc-mdpad-sub.on'),
            d = w.querySelector('.lc-mdpad-diff'), c = d.querySelector('.ln.add, .ln.del');
      if (!s || !d) return null;
      const S = s.getBoundingClientRect(), D = d.getBoundingClientRect();
      return { cx: S.left + S.width / 2, dl: D.left, dr: D.right, top: S.top,
               change: c ? c.getBoundingClientRect().top : null };
    }""", PAD)
    assert box, "no subtitle over the pad"
    assert box["dl"] <= box["cx"] <= box["dr"], "the subtitle is not over the editor: %r" % box
    if box["change"] is not None:
        assert box["top"] >= box["change"], "the subtitle sits above the change: %r" % box


@then("the pad's bar shows no start-over button")
def step_bar_no_reset(context):
    bar = context.page.locator(".lc-mdpad ~ .lc-mdpad-bar").first
    bar.wait_for(state="visible", timeout=15_000)
    expect(bar.locator(".lc-mdpad-reset")).to_be_hidden()


def _pad_word(context, word):
    """The Python model's word, read as a proof would (Mdpad.versions /
    .replayed — Michel, 2026-10-11: the final check reads what was done)."""
    return context.page.evaluate("""(w) => {
      const pad = document.querySelector('.lc-mdpad');
      if (w === 'versions') return (pad._lcHist || []).length;
      return window.lcDid ? window.lcDid.count(pad.getAttribute('data-lc-id'), 'replay') : -1;
    }""", word)


@then("the pad's proof word versions holds {n:d} names")
def step_pad_versions(context, n):
    context.page.wait_for_function(
        "(n) => (document.querySelector('.lc-mdpad')._lcHist || []).length === n", arg=n, timeout=10_000)


@then("the pad's proof word replayed reads {n:d}")
def step_pad_replayed(context, n):
    got = _pad_word(context, "replayed")
    assert got == n, "replayed = %r" % got


_MIRROR_JS = """id => [...document.querySelector("[data-lc-id='" + id + "']")
                 .querySelectorAll('.lc-mdpad-piano .ln')].map(l => l.textContent).join('\\n')"""


@then('the "{pad_id}" pad shows its saved copy before any click, with "{text}"')
def step_pad_paints_saved(context, pad_id, text):
    ta = context.page.locator("[data-lc-id='%s'] .lc-mdpad-in" % pad_id)
    expect(ta).to_have_value(re.compile(re.escape(text)), timeout=10_000)
    # what the learner SEES is the painted mirror; the textarea's ink is transparent
    context.page.wait_for_function(
        "([id, t]) => { const m = (" + _MIRROR_JS + ")(id);"
        " return m.indexOf(t) >= 0 && m.indexOf('…') < 0; }",
        arg=[pad_id, text], timeout=5_000)
    painted = context.page.evaluate(_MIRROR_JS, pad_id)
    assert painted.rstrip() == ta.input_value().rstrip(), \
        "the pad paints %r but holds %r" % (painted, ta.input_value())


@then('the "{pad_id}" pad paints the starter')
def step_pad_paints_starter(context, pad_id):
    context.page.wait_for_function(
        "id => (" + _MIRROR_JS + ")(id).indexOf('…') >= 0", arg=pad_id, timeout=5_000)


@then("the replay is still on frame {n:d} after {secs:f} seconds")
def step_still_on_frame(context, n, secs):
    context.page.wait_for_timeout(int(secs * 1000))
    got = context.page.locator(PAD).get_attribute("data-lc-frame")
    assert got == str(n - 1), "the frame moved on too soon — on frame %s after %ss" % (int(got) + 1, secs)


@then('the "{pad_id}" pad opens folded, its save bar hidden')
def step_opens_folded(context, pad_id):
    pad = context.page.locator("[data-lc-id='%s']" % pad_id)
    expect(pad).to_have_attribute("data-lc-folded", "1", timeout=15_000)
    expect(pad.locator(".lc-mdpad-in")).to_be_hidden()
    bar = context.page.locator("[data-lc-id='%s'] ~ .lc-mdpad-bar, [data-lc-id='%s'] .lc-mdpad-bar" % (pad_id, pad_id)).first
    expect(bar).to_be_hidden()


@when('I press ✎ on the "{pad_id}" pad')
def step_press_pen(context, pad_id):
    context.page.locator("[data-lc-id='%s'] .lc-mdpad-fold" % pad_id).click()
    context.page.wait_for_timeout(700)


@then('the "{pad_id}" pad shows its editor and its save bar')
def step_shows_editor(context, pad_id):
    pad = context.page.locator("[data-lc-id='%s']" % pad_id)
    expect(pad.locator(".lc-mdpad-in")).to_be_visible(timeout=5_000)
    bar = context.page.locator("[data-lc-id='%s'] ~ .lc-mdpad-bar, [data-lc-id='%s'] .lc-mdpad-bar" % (pad_id, pad_id)).first
    expect(bar).to_be_visible()


@when("I note the replay's preview and diff heights")
def step_note_replay_heights(context):
    context.page.wait_for_timeout(500)
    context.rp_h0 = context.page.evaluate("""() => { const w = document.querySelector('.lc-mdpad[data-lc-replay]');
      return [w.querySelector(':scope > .lc-mdpad-out').getBoundingClientRect().height,
              w.querySelector(':scope > .lc-mdpad-diff').getBoundingClientRect().height]; }""")


@then("the replay's preview and diff both grew by about {dy:d}px")
def step_replay_grew(context, dy):
    h1 = context.page.evaluate("""() => { const w = document.querySelector('.lc-mdpad[data-lc-replay]');
      return [w.querySelector(':scope > .lc-mdpad-out').getBoundingClientRect().height,
              w.querySelector(':scope > .lc-mdpad-diff').getBoundingClientRect().height]; }""")
    for a, b in zip(context.rp_h0, h1):
        assert b - a > dy * 0.6, (context.rp_h0, h1)


@then("the diff pane is hidden too")
def step_diff_hidden(context):
    expect(context.page.locator(PAD + " .lc-mdpad-diff")).to_be_hidden(timeout=5_000)


@then("the subtitle floats on the preview, under the lit block")
def step_subtitle_on_preview(context):
    box = context.page.evaluate("""(pad) => {
      const w = document.querySelector(pad), s = w.querySelector('.lc-mdpad-sub.on'),
            o = w.querySelector('.lc-mdpad-out'), lit = o.querySelector('.lc-mdpad-focus');
      if (!s || !o) return null;
      const S = s.getBoundingClientRect(), O = o.getBoundingClientRect();
      return { cx: S.left + S.width / 2, ol: O.left, or: O.right, top: S.top, ob: O.bottom,
               litb: lit ? lit.getBoundingClientRect().bottom : null };
    }""", PAD)
    assert box, "no subtitle on"
    assert box["ol"] < box["cx"] < box["or"], "the words are not over the preview: %s" % box
    assert box["top"] <= box["ob"], box
    if box["litb"] is not None:
        assert box["top"] >= box["litb"] - 2, "the words sit above the lit block: %s" % box
    head = context.page.locator(PAD + " .lc-mdpad-apphead")
    if head.count():
        assert box["top"] >= head.bounding_box()["y"] + head.bounding_box()["height"] - 1, "the words sit on the app's title: %s" % box


@then('the words said are those of the frame left behind, "{sha}"')
def step_said_sha(context, sha):
    expect(context.page.locator(PAD)).to_have_attribute("data-lc-said", sha, timeout=5_000)


@when("I remember the kept paragraph's element in the pad's preview")
def step_remember_kept(context):
    p = context.page.locator(PAD + " .lc-mdpad-out p", has_text="Kept line.").first
    expect(p).to_be_visible(timeout=10_000)
    p.evaluate("e => { e.__lcKept = 1; }")


@then("the kept paragraph's element is still the one remembered")
def step_kept_same(context):
    context.page.wait_for_timeout(800)
    same = context.page.evaluate("pad => { const p = [...document.querySelectorAll(pad + ' .lc-mdpad-out p')].find(e => e.textContent.trim() === 'Kept line.'); return !!(p && p.__lcKept); }", PAD)
    assert same, "the kept paragraph was rebuilt with the frame"


@when('the bench\'s "{path}" becomes "{text}" and the write is announced')
def step_bench_changes(context, path, text):
    """another component wrote the file (the recorder's insert, a second pad):
    the bench holds the new text and the page hears lc-bench-write"""
    context.bench_files[path] = text.replace("\\n", "\n")
    context.page.evaluate("(p) => document.dispatchEvent(new CustomEvent('lc-bench-write', { detail: { path: p } }))", path)
    context.page.wait_for_timeout(1500)


@given('the bench serves the picture "{path}"')
def step_bench_picture(context, path):
    """a 1×1 PNG, as the contents API hands a binary: a JSON envelope with base64"""
    import json as _json
    body = _json.dumps({"content": "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==", "encoding": "base64", "sha": "pic-sha"})
    context.page.route("**/api.github.com/repos/**/contents/" + path + "*",
                       lambda r: r.fulfill(status=200, content_type="application/json", body=body))


@then('the pad\'s preview shows the picture "{name}" from the bench')
def step_pad_picture(context, name):
    try:
        context.page.wait_for_function(
            """(n) => { const i = Array.from(document.querySelectorAll('.lc-mdpad-out img')).find(x => (x.getAttribute('alt') || '') === n || /blob:/.test(x.src));
                        return !!(i && i.src.indexOf('blob:') === 0 && i.naturalWidth > 0); }""", arg=name, timeout=10_000)
    except Exception:
        got = context.page.evaluate("""() => ({ imgs: Array.from(document.querySelectorAll('.lc-mdpad-out img')).map(x => [x.getAttribute('alt'), x.src.slice(0, 60), x.naturalWidth]),
            heal: typeof window.lcHealImages, reads: performance.getEntriesByType('resource').map(r => r.name).filter(n => /contents/.test(n)).slice(-6) })""")
        raise AssertionError("no picture from the bench: %r" % (got,))


@then('the pad\'s text contains "{text}"')
def step_pad_contains(context, text):
    got = context.page.evaluate("() => document.querySelector('.lc-mdpad-in').value")
    assert text in got, "pad holds %r" % got


@then('the picture "{name}" was read from the bench once')
def step_picture_once(context, name):
    """a render on every keystroke must not fetch the picture again (2.5 MB on Michel's CV)"""
    n = context.page.evaluate("(n) => performance.getEntriesByType('resource').filter(r => r.name.indexOf('/contents/') > 0 && r.name.indexOf(n) > 0).length", name)
    assert n == 1, "the picture was read %d times" % n


@when("the page-level pass heals the whole page against the vault")
def step_runner_heals_again(context):
    """what the runner does after a render, and again on a late subtree: Michel's Fern took the vault's address from it"""
    context.page.evaluate("() => window.lcHealImages(document.getElementById('lc-run') || document.body, 'acme/demo-vault', 'courses/demo/mod/work.md')")
    context.page.wait_for_timeout(800)


@then('the picture "{name}" was never asked from the vault')
def step_picture_not_vault(context, name):
    got = context.page.evaluate("(n) => performance.getEntriesByType('resource').map(r => r.name).filter(u => u.indexOf(n) > 0 && u.indexOf('demo-vault') > 0)", name)
    assert not got, got
    src = context.page.evaluate("() => (document.querySelector('.lc-mdpad-out img') || {}).src || ''")
    assert src.startswith("blob:"), src


@then("the picture fits the preview's width")
def step_picture_fits(context):
    """a 2000-px photo must not widen the pad (Michel, 2026-10-29: "Fern is not autosized")"""
    got = context.page.evaluate("""() => { const img = document.querySelector('.lc-mdpad-out img'), out = img.closest('.lc-mdpad-out');
        const cs = getComputedStyle(img); return { maxw: cs.maxWidth, h: cs.height === 'auto' || img.style.height === '' , w: img.getBoundingClientRect().width, ow: out.getBoundingClientRect().width }; }""")
    assert got["maxw"] == "100%" and got["w"] <= got["ow"], got


# ── the stamps (2026-11-08): a proof's line, a quiz's moments ──────────────────

def _record_lines(context):
    puts = [c for c in context.bench_commits if c["path"].endswith("progress.txt")]
    assert puts, "no record was written"
    return [l.split("\t") for l in puts[-1]["text"].split("\n") if "\t" in l]


@then('the record commit carries a proof line for "{fid}" tagged "{tags}", "{status}", with a first green')
def step_record_proof_line(context, fid, tags, status):
    rows = [p for p in _record_lines(context) if p[0].endswith("#" + fid) and len(p) > 1 and p[1] == "f"]
    assert rows, "no proof line for %s in %r" % (fid, _record_lines(context))
    p = rows[-1]
    assert p[2] == tags and p[3] == status, p
    assert p[5].startswith("20"), "no first green stamp: %r" % (p,)


@then('the record commit carries a quiz line for "{qid}" with seen, first answer and correct')
def step_record_quiz_line(context, qid):
    rows = [p for p in _record_lines(context) if p[0].endswith("#q:" + qid) and len(p) > 1 and p[1] == "q"]
    assert rows, "no quiz line for %s in %r" % (qid, _record_lines(context))
    p = rows[-1]
    assert p[2].startswith("20") and p[3].startswith("20") and p[4].startswith("20"), "moments missing: %r" % (p,)
