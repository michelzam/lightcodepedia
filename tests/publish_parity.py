#!/usr/bin/env python3
"""A feature that SHIPS may not lean on a step that stays home.

The lab publishes tests/ to pedia, minus the lab-only pieces listed in
.github/rsync-excludes/tests.txt — the classroom and shelf suites, whose pages
(/lab/…) exist only here. Pedia's free full run is the authority, so a
published feature using a step defined in an excluded module is not a bug that
shows up locally: it is green in the lab and red in pedia, with the useless
message "<unknown>".

That happened on 2026-08-13: frame_scope.feature (published) borrowed
"I am signed in with my face already cached" from material_steps.py
(lab-only). This check would have caught it before the publish.

Run: python3 tests/publish_parity.py
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXCLUDES = os.path.join(ROOT, ".github", "rsync-excludes", "tests.txt")
DOCS_EXCLUDES = os.path.join(ROOT, ".github", "rsync-excludes", "docs.txt")
UX_WORKFLOW = os.path.join(ROOT, ".github", "workflows", "ux-tests.yml")
# every docs/assets/… path the test bot WRITES, as the workflow spells it
BOT_ASSET = re.compile(r"docs/assets/([\w.-]+\.(?:json|html))")
FEATURES = os.path.join(ROOT, "tests", "features")
STEPS = os.path.join(ROOT, "tests", "steps")

# @given("...") / @when('...') / @then("..."), the phrase as behave sees it
# …and @step(…), which matches any keyword: module08's "the proof … is green,
# or says why" slipped past this check into a published feature (2026-11-16)
# …and escaped quotes inside the phrase: 'my bench \"{repo}\" holds nothing yet'
# read as 'my bench \' and matched nothing, so trace.feature shipped leaning on
# module07's step — 3 undefined in pedia (2026-12-19)
DECOR = re.compile(r"^@(?:given|when|then|step)\(\s*(['\"])((?:\\.|(?!\1).)+)\1\s*\)", re.M)
# a step line in a feature file, minus its keyword
STEP_LINE = re.compile(r"^\s*(?:Given|When|Then|And|But)\s+(.*?)\s*$", re.M)
# {placeholders} become a wildcard so parametrised steps still match
PLACEHOLDER = re.compile(r"\{[^}]*\}")


def excluded_names():
    """The lab's own exclude list. It does NOT travel — publish.yml copies
    .github/workflows/, not .github/rsync-excludes/ — so in pedia there is
    no list to read, and nothing to check: the excluded files are already
    absent there. Missing list = nothing to say, not a failure (2026-08-13:
    this check red-lit pedia's whole suite before the browser even started)."""
    if not os.path.isfile(EXCLUDES):
        return None
    names = set()
    with open(EXCLUDES) as fh:
        for line in fh:
            line = line.strip()
            if line and not line.startswith("#"):
                names.add(line)
    return names


# Some tools are private to the lab; a test that loads one stays home with it. Their names
# are in a list that does not travel either (2026-12-29).
PRIVATE_TOOLS = os.path.join(ROOT, ".github", "rsync-excludes", "private_tools.txt")


def private_tools_that_travel(excluded):
    import fnmatch
    if not os.path.isfile(PRIVATE_TOOLS):
        return []
    with open(PRIVATE_TOOLS) as fh:
        names = [l.strip() for l in fh if l.strip() and not l.startswith("#")]
    loads = re.compile(r"^\s*(?:import|from)\s+(?:%s)\b" % "|".join(n.replace("*", r"\w+") for n in names), re.M)
    out = []
    for base, _, files in os.walk(os.path.join(ROOT, "tests")):
        for f in sorted(files):
            if not f.endswith(".py") or any(fnmatch.fnmatch(f, x) for x in excluded):
                continue
            with open(os.path.join(base, f), encoding="utf-8") as fh:
                if loads.search(fh.read()):
                    out.append(f)
    return out


def phrases(path):
    with open(path, encoding="utf-8") as fh:
        return [re.sub(r"\\(.)", r"\1", m.group(2)) for m in DECOR.finditer(fh.read())]


def as_pattern(phrase):
    return re.compile("^" + PLACEHOLDER.sub(".+?", re.escape(phrase)
                                            .replace(r"\{", "{").replace(r"\}", "}")) + "$")


# A LAB PAGE, or a private tree read off the working tree. Both are precise
# on purpose: a stubbed repo path in a runner URL ("gh:acme/demo/courses/…")
# is not our courses/ and must not be flagged.
LAB_PAGE = re.compile(r'["\'#][^"\'\s]*/lab/')
FROM_DISK = re.compile(
    r'(?:ROOT|__file__)[^\n]*["\'](?:tools|local|hq|courses|hubs)["\']')
# the lab's own share folder: publish-excluded, and the row that fills it
# is painted for lab builds only (2026-09-30: rt_share, 4 reds a night in
# pedia since 09-24, green in the lab all along)
LAB_TREE = re.compile(r'docs/share/')


def lab_only_travellers(excluded):
    """A suite that reaches something only the lab has cannot run in pedia.

    Every scenario in it fails there with a 404 — or a missing file — that
    nobody reads as a missing exclusion: 25 of the reds on 2026-09-02 were
    exactly this, green in the lab all along (classroom4 and the triptych
    driving /lab/ pages, the quiz desk reaching /lab/canvas_desk from its
    STEPS, and the bundle suite reading tools/ off the working tree).

    So the search covers a feature AND its companion steps module: the
    address is as often in one as the other.
    """
    out = []
    for name in sorted(os.listdir(FEATURES)):
        if not name.endswith(".feature") or name in excluded:
            continue
        texts = []
        with open(os.path.join(FEATURES, name), encoding="utf-8") as fh:
            texts.append(fh.read())
        steps = name[:-len(".feature")] + "_steps.py"
        if steps not in excluded and os.path.isfile(os.path.join(STEPS, steps)):
            with open(os.path.join(STEPS, steps), encoding="utf-8") as fh:
                texts.append(fh.read())
        if any(LAB_PAGE.search(t) or FROM_DISK.search(t) or LAB_TREE.search(t) for t in texts):
            out.append(name)
    return out


def bot_assets_that_travel():
    """A result file is written by whichever node ran the tests, so it must
    never ride the gate: a lab verdict landing on pedia sits on the board for
    ever, foreign and stale. ux-fast.json did exactly that — every sibling was
    listed, that one was not (Michel, 2026-09-02: "not for the fast check").
    Anything the UX workflow writes under docs/assets must be excluded."""
    if not os.path.isfile(DOCS_EXCLUDES) or not os.path.isfile(UX_WORKFLOW):
        return []                        # not the lab — nothing to check
    with open(DOCS_EXCLUDES, encoding="utf-8") as fh:
        listed = {ln.strip() for ln in fh if ln.strip() and not ln.startswith("#")}
    with open(UX_WORKFLOW, encoding="utf-8") as fh:
        written = set(BOT_ASSET.findall(fh.read()))
    return sorted(n for n in written if ("assets/" + n) not in listed)


def gmail_door_that_travels():
    """The Gmail door (the OAuth client the CRM's mailbox signs in with) stays in the
    lab, as the visits door does (Michel, 2026-12-05, step 2): listed in docs.txt."""
    door = os.path.join(ROOT, "docs", "_data", "gmail_door.yml")
    if not os.path.isfile(DOCS_EXCLUDES) or not os.path.isfile(door):
        return []
    with open(DOCS_EXCLUDES, encoding="utf-8") as fh:
        listed = [ln.strip() for ln in fh if ln.strip() and not ln.startswith("#")]
    return [] if "_data/gmail_door.yml" in listed else ["docs/_data/gmail_door.yml (not listed in docs.txt)"]


PKG_EXCLUDES = os.path.join(ROOT, ".github", "rsync-excludes", "packages.txt")
WORKFLOWS = os.path.join(ROOT, ".github", "workflows")


def unguarded_lab_packages():
    """A shared workflow that touches a lab-only package (packages.txt) must
    skip itself where the package is absent — pedia never receives it. The
    lc-host install step had no such guard and every pedia run died before
    the browser started (2026-12-19). A step is guarded when its `if:` asks
    hashFiles('packages/<name>/…') — the file's presence, not the repo's name."""
    if not os.path.isfile(PKG_EXCLUDES):
        return []
    with open(PKG_EXCLUDES, encoding="utf-8") as fh:
        pkgs = [ln.strip().rstrip("/") for ln in fh
                if ln.strip().endswith("/") and not ln.startswith("#")]
    wf_list = os.path.join(ROOT, ".github", "rsync-excludes", "workflows.txt")
    home = set()
    if os.path.isfile(wf_list):
        with open(wf_list, encoding="utf-8") as fh:
            home = {ln.strip() for ln in fh if ln.strip() and not ln.startswith("#")}
    out = []
    for wf in sorted(os.listdir(WORKFLOWS)):
        if not wf.endswith((".yml", ".yaml")) or wf in home:   # lab-only workflows stay home
            continue
        with open(os.path.join(WORKFLOWS, wf), encoding="utf-8") as fh:
            steps = re.split(r"\n\s*- (?=name:|uses:|run:|if:)", fh.read())
        for step in steps:
            for pkg in pkgs:
                if re.search(r"packages/%s\b" % re.escape(pkg), step) and \
                        not re.search(r"hashFiles\(\s*'packages/%s/" % re.escape(pkg), step):
                    head = step.strip().splitlines()[0][:70]
                    out.append("%s: step \"%s\" uses packages/%s" % (wf, head, pkg))
    return out


def store_address_that_travels():
    """The visits door TRAVELS since 2026-12-06 (Michel: "publish the door" —
    the learners study on pedia; the pair is write-only and capped, and it was
    already on the lab's unlisted pages). Before that it stayed in the lab
    (2026-11-27, "not before a dedicated microserver" — that server is now
    Next). What must never travel is a key that READS: this check refuses a
    door whose key is not a publishable one (Supabase's sb_publishable_…, or
    a legacy anon JWT)."""
    import base64, json as _json
    door = os.path.join(ROOT, "docs", "_data", "visits_door.yml")
    if not os.path.isfile(door):
        return []
    key = ""
    with open(door, encoding="utf-8") as fh:
        for ln in fh:
            if ln.startswith("key:"):
                key = ln.split(":", 1)[1].strip().strip('"')
    if not key or key.startswith("sb_publishable_"):
        return []
    try:
        claims = _json.loads(base64.urlsafe_b64decode(key.split(".")[1] + "==="))
        if claims.get("role") == "anon":
            return []
    except Exception:
        pass
    return ["docs/_data/visits_door.yml (its key is not a publishable one)"]


def python_versions_that_move():
    """The pages, the rig and the host run ONE MicroPython, fixed in
    docs/_config.yml (Michel, 2026-12-26: "go fix the MicroPython version").
    @latest, a range or another number would let a release change a learner's
    page overnight, or test a Python the pages do not run."""
    import json as _json
    with open(os.path.join(ROOT, "docs", "_config.yml"), encoding="utf-8") as fh:
        m = re.search(r'^micropython:\n\s+version:\s*"(\d+\.\d+\.\d+[\w.-]*)"', fh.read(), re.M)
    if not m:
        return ["docs/_config.yml names no fixed micropython version"]
    want, out = m.group(1), []
    for base in ("docs/_includes", "docs/_layouts"):
        for d, _, files in os.walk(os.path.join(ROOT, base)):
            for f in files:
                with open(os.path.join(d, f), encoding="utf-8", errors="replace") as fh:
                    for v in re.findall(r"micropython-webassembly-pyscript@([^/\"']+)", fh.read()):
                        if v != "{{ site.micropython.version }}":
                            out.append("%s/%s asks for MicroPython @%s, not the site's {{ site.micropython.version }}" % (base, f, v))
    host = os.path.join(ROOT, "packages", "lc-host", "package.json")
    if os.path.isfile(host):
        with open(host, encoding="utf-8") as fh:
            v = _json.load(fh).get("dependencies", {}).get("@micropython/micropython-webassembly-pyscript")
        if v != want:
            out.append("packages/lc-host/package.json runs MicroPython %s, the pages run %s" % (v, want))
    return out


def colon_steps_without_twin():
    """A docstring step written "…with this text:" matches on behave 1.3 (the
    rig) and is UNDEFINED on behave 1.2.6 (pedia pins it): 1.2.6 strips the
    trailing colon before a docstring, 1.3 keeps it. 12 scenarios red on every
    pedia run, green on the rig, until 2026-10-16. Both spellings must be
    registered — this names any colon step that lacks its twin."""
    lonely = []
    for name in sorted(os.listdir(STEPS)):
        if not name.endswith(".py"):
            continue
        ps = phrases(os.path.join(STEPS, name))
        for p in ps:
            if p.endswith(":") and p[:-1] not in ps:
                lonely.append((name, p))
    return lonely


def main():
    excluded = excluded_names()
    if excluded is None:
        print("publish parity: no exclude list here — this check belongs to the lab")
        return 0
    home_only = {}                       # phrase → module that defines it
    for name in sorted(os.listdir(STEPS)):
        if name.endswith(".py") and name in excluded:
            for p in phrases(os.path.join(STEPS, name)):
                home_only[p] = name
    patterns = [(as_pattern(p), p, mod) for p, mod in home_only.items()]

    problems = []
    for name in sorted(os.listdir(FEATURES)):
        if not name.endswith(".feature") or name in excluded:
            continue          # a lab-only feature may use lab-only steps
        with open(os.path.join(FEATURES, name), encoding="utf-8") as fh:
            text = fh.read()
        for used in STEP_LINE.findall(text):
            for pat, phrase, mod in patterns:
                if pat.match(used):
                    problems.append((name, used, mod))

    for feature, used, mod in problems:
        print("%s uses \"%s\" — defined in %s, which never reaches pedia"
              % (feature, used, mod))
    travellers = lab_only_travellers(excluded)
    for name in travellers:
        print("%s reaches something only the lab has (a /lab/ page, or a "
              "private tree the gate never copies) — every scenario in it "
              "fails in pedia. List it and its steps in tests.txt." % name)

    lonely = colon_steps_without_twin()
    for mod, phrase in lonely:
        print("%s defines \"%s\" with a trailing colon and no colon-free twin — "
              "behave 1.2.6 (pedia's) strips the colon before a docstring, 1.3 "
              "keeps it: stack both decorators." % (mod, phrase))

    strays = bot_assets_that_travel()
    for name in strays:
        print("docs/assets/%s is written by the test bot but is not in "
              "docs.txt — this node's verdict would be published onto the "
              "next one's board." % name)

    leaks = store_address_that_travels()
    for name in leaks:
        print("%s would carry a visits key that can READ to pedia — only a "
              "publishable (add-only) key may travel." % name)
    gleaks = gmail_door_that_travels()
    for name in gleaks:
        print("%s would carry the Gmail door to pedia — it stays in the lab." % name)
    leaks = leaks + gleaks
    private = private_tools_that_travel(excluded_names() or set())
    for name in private:
        print("tests/%s loads a tool private to the lab — list it in tests.txt." % name)
    leaks = leaks + private

    if problems:
        print("\n%d published step(s) with no definition in pedia. "
              "Move the step to a module that ships (e.g. common_steps.py)."
              % len(problems))
    import subprocess
    stale = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "component_model.py"), "--check"],
                           capture_output=True, text=True).returncode != 0
    if stale:
        print("docs/assets/component-model.json is older than the registry in steps_runtime.md — "
              "run python3 tools/component_model.py and commit it (the pad's completion and the x-ray read it).")
    moving = python_versions_that_move()
    for line in moving:
        print(line)
    unguarded = unguarded_lab_packages()
    for line in unguarded:
        print("%s — a lab-only package pedia never receives; guard the step with "
              "if: hashFiles('packages/<name>/package.json') != ''" % line)
    if problems or travellers or strays or lonely or stale or leaks or unguarded or moving:
        return 1
    print("publish parity: every published feature's steps ship with it, "
          "no lab-only page is tested abroad, and no verdict travels")
    return 0


if __name__ == "__main__":
    sys.exit(main())
