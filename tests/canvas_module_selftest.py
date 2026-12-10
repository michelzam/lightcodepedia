#!/usr/bin/env python3
"""The module picker, checked against the twin it once raised.

Michel, 2026-08-29 in Canvas 861887: the gate matched modules on OUR exact
spelling, found no "📦 Module 01", and created one right beside his own
"📦 Module 01 — Data Quest". Two modules for one module. His ruling the next
day: "do not create a new module01, use the one I created".

So the gate files into the module already standing for that NUMBER, whatever
the teacher called it — and when two claim the number it stops and says so,
because merging is the teacher's call, not ours.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
import canvas_module as cm


def mods(*names):
    return [{"id": 100 + i, "name": n} for i, n in enumerate(names)]


def test_the_teachers_own_name_is_used():
    """The regression: his module, our run, no twin."""
    mod, clash = cm.pick_module(mods("📦 Module 01 — Data Quest"), "01")
    assert clash is None, clash
    assert mod["name"] == "📦 Module 01 — Data Quest"


def test_a_number_with_no_module_is_created():
    mod, clash = cm.pick_module(mods("📦 Module 01 — Data Quest"), "02")
    assert (mod, clash) == (None, None), (mod, clash)


def test_two_claimants_stop_the_run():
    mod, clash = cm.pick_module(
        mods("📦 Module 01", "📦 Module 01 — Data Quest"), "01")
    assert mod is None
    assert "merge them in Canvas" in clash and "Data Quest" in clash


def test_neighbours_are_not_this_module():
    """01 must not answer for 10, nor a module with no number at all."""
    rows = mods("Start here", "📦 Module 10 — Joins", "Syllabus")
    assert cm.pick_module(rows, "01") == (None, None)
    assert cm.pick_module(rows, "10")[0]["name"] == "📦 Module 10 — Joins"


def test_the_teacher_may_spell_it_any_way():
    for name in ("module 01 data quest", "Module 1: Data Quest",
                 "📦 MODULE_01", "Week 3 — Module 01"):
        mod, clash = cm.pick_module(mods(name), "01")
        assert mod and not clash, name


def test_every_spec_is_named_by_its_own_first_line():
    """The gate stopped imposing names the day it renamed Michel's."""
    assert cm.specs_of(["canvas.md"], "01") == [("canvas.md", None)]
    assert cm.specs_of(["assignment.md", "canvas.md"], "01") == [
        ("canvas.md", None), ("assignment.md", None)]


def test_the_module_check_is_always_filed_first():
    got = [n for n, _ in cm.specs_of(["a_first.md", "canvas.md", "z_last.md"], "02")]
    assert got == ["canvas.md", "a_first.md", "z_last.md"], got


def test_only_specs_count():
    """A stray file in __quiz is not a check."""
    got = cm.specs_of(["canvas.md", "notes.txt", "screenshot.png"], "01")
    assert got == [("canvas.md", None)], got


def test_a_renamed_check_keeps_the_teachers_name():
    """410: he renamed ⚙️ Quiz 01 to ⚙️ Quiz 1d — Data Quest by hand."""
    got = cm.title_for("⚙️ Quiz 1d — Data Quest", "⚙️ Quiz 01",
                       ["⚙️ Quiz 1d — Data Quest", "📍 Assignment 1c — Data Quest"])
    assert got == "⚙️ Quiz 1d — Data Quest", got


def test_a_check_created_under_the_gates_name_is_never_renamed():
    """BUILD-AI: the spec says "05 · Basement — check", Canvas says
    "⚙️ Quiz 05" — the run must update it, not rename it."""
    assert cm.title_for("05 · Basement — check", "⚙️ Quiz 05",
                        ["⚙️ Quiz 05"]) == "⚙️ Quiz 05"


def test_something_new_wears_its_own_title():
    assert cm.title_for("📍 Assignment 2a", "⚙️ Quiz 02", []) == "📍 Assignment 2a"
    assert cm.title_for("", "⚙️ Quiz 02", []) == "⚙️ Quiz 02"


def test_a_spec_beside_the_check_never_borrows_its_name():
    """Check-in 01 beside Quiz 01 (2026-09-10): the legacy name is the
    module's own check's, never a fallback for the survey next to it —
    the gate has no legacy for an extra spec, so the standing Quiz 01
    must not capture it."""
    assert cm.title_for("📍 Check-in 01 — your learning path", "", ["⚙️ Quiz 01"]) == \
        "📍 Check-in 01 — your learning path"


def test_the_frame_page_is_found_by_number_under_any_name():
    standing, page, clash = cm.page_for("01", ["📜 Module 01 — Data Quest", "ℹ️ Introduction"])
    assert (standing, page, clash) == ("📜 Module 01 — Data Quest", "🧩 Module 01 — Activity — Data Quest", None), (standing, page, clash)


def test_only_our_marked_pages_count_as_frames():
    """A course's own "📖 Module 10 — Advanced MySQL" must never be
    overwritten by a lesson frame — the marker is ours, the book is his."""
    standing, page, clash = cm.page_for("10", ["📖 Module 10 — Advanced MySQL"])
    assert (standing, page, clash) == (None, "🧩 Module 10 — Activity", None), (standing, page, clash)


def test_a_frame_is_an_activity_renamed_once():
    """Michel, 2026-09-10: the frame page is an activity, a playground —
    🧩 and the word before the teacher's own name; spelled once, kept after."""
    assert cm.activity_title("📜 Module 00", "00") == "🧩 Module 00 — Activity"
    assert cm.activity_title("🧩 Module 00 — Activity", "00") == "🧩 Module 00 — Activity"
    assert cm.activity_title("📜 Module 01 — Data Quest", "01") == "🧩 Module 01 — Activity — Data Quest"
    assert cm.activity_title("🧩 Module 01 — Activity — Data Quest", "01") == "🧩 Module 01 — Activity — Data Quest"
    standing, page, clash = cm.page_for("02", ["🧩 Module 02 — Activity"])
    assert (standing, page, clash) == ("🧩 Module 02 — Activity", "🧩 Module 02 — Activity", None)


def test_two_frames_for_one_module_stop_the_run():
    standing, page, clash = cm.page_for("01", ["📜 Module 01", "🧩 Module 01 — Activity"])
    assert page is None and "merge them in Canvas" in clash


def test_the_folders_front_page_is_not_a_check():
    """index.md is the shelf's own page everywhere else — it pushed an empty
    quiz into 861887 once, and once is the whole point of this line."""
    got = cm.specs_of(["assignment.md", "canvas.md", "index.md"], "01")
    assert [n for n, _ in got] == ["canvas.md", "assignment.md"], got


def test_a_module_without_a_quiz_folder_ships_its_page():
    """An ACTIVITY carries its check on the page (Michel, 2026-09-19):
    module 04's proof is the learner's to turn green, and the week's graded
    work is the teacher's own assignment. No __quiz folder says so."""
    import tempfile, os as _os
    d = tempfile.mkdtemp()
    mdir = _os.path.join(d, "module_04")
    _os.makedirs(mdir)
    open(_os.path.join(mdir, "index.md"), "w").write("# 04\n")
    assert not _os.path.isdir(_os.path.join(mdir, "__quiz"))
    # the rule the gate applies, stated here so it cannot drift
    assert cm.specs_of([], "04") == []


def test_a_half_written_quiz_folder_still_stops_the_run():
    """A folder that exists without canvas.md is not a decision, it is an
    unfinished check — the gate must keep refusing that one."""
    got = cm.specs_of(["assignment.md"], "04")
    assert got == [("assignment.md", None)], got


if __name__ == "__main__":
    fails = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_"):
            try:
                fn(); print("ok   " + name)
            except AssertionError as e:
                fails += 1; print("FAIL " + name + ": " + str(e)[:200])
    print("\n%d failure(s)" % fails)
    sys.exit(1 if fails else 0)


def test_the_intro_page_is_found_by_number_and_named_when_new():
    assert cm.intro_for("02", ["ℹ️ Module 02 — Intro", "🧩 Module 02 — Activity"]) == ("ℹ️ Module 02 — Intro", None)
    assert cm.intro_for("02", ["ℹ️ Module 2 — Welcome back"]) == ("ℹ️ Module 2 — Welcome back", None)
    assert cm.intro_for("03", ["ℹ️ Module 02 — Intro"]) == (None, None)
    assert cm.intro_title("03") == "ℹ️ Module 03 — Intro"
    standing, clash = cm.intro_for("02", ["ℹ️ Module 02", "ℹ️ Module 02 — Intro"])
    assert standing is None and "merge them" in clash


def test_an_intro_filed_in_the_module_is_found_whatever_its_title():
    """410's intro pages say "Week 6", not "Module 06" (Michel, 2026-10-04).
    The title alone found nothing and a twin intro was about to be created;
    the one ℹ️ page already filed in the module is the intro."""
    titles = ["ℹ️ Instructions - Week 5", "ℹ️ Instructions - Week 6", "🧩 Module 05 — Activity"]
    filed = ["ℹ️ Instructions - Week 6"]
    assert cm.intro_for("06", titles, filed) == ("ℹ️ Instructions - Week 6", None)
    # a title that names the module still wins, as before
    assert cm.intro_for("06", titles + ["ℹ️ Module 06 — Intro"], filed) == ("ℹ️ Module 06 — Intro", None)
    # nothing named, nothing filed: a new page, as before
    assert cm.intro_for("07", titles, []) == (None, None)
    # two ℹ️ pages filed in the module: stop, never guess
    standing, clash = cm.intro_for("06", titles, ["ℹ️ Instructions - Week 6", "ℹ️ Old notes"])
    assert standing is None and "2 intro pages are filed" in clash, clash


def test_a_standing_page_keeps_its_published_state():
    """2026-11-03: re-delivering six live intros would have sent published=False
    and hidden them. Only a NEW page is born unpublished."""
    assert cm.page_put("ℹ️ Module 07", "<p>x</p>", new=False) == {"wiki_page": {"title": "ℹ️ Module 07", "body": "<p>x</p>"}}
    assert cm.page_put("ℹ️ Module 07", "<p>x</p>", new=True)["wiki_page"]["published"] is False


def test_the_intro_frame_carries_its_range():
    """the intro's iframe reaches Canvas as html, its upto= intact"""
    html = cm.md_html('<iframe src="https://lightcodepedia.org/go?p=_progress&upto=6&focus=1" style="border:none"></iframe>')
    assert "upto=6" in html and "<iframe" in html, html


def test_the_little_markdown_an_intro_needs():
    html = cm.md_html("# Title\n\nHope **all** is *well* — see [the map](x).\n\n## Parts\n\n- one\n- two & three\n\n<iframe src=\"u\"></iframe>\n\nBye.")
    assert "Title" not in html.replace("<h2>", ""), html          # the title is the page's name
    assert "<p>Hope <strong>all</strong> is <em>well</em> — see <a href=\"x\">the map</a>.</p>" in html, html
    assert "<h2>Parts</h2>" in html
    assert "<ul><li>one</li><li>two &amp; three</li></ul>" in html, html
    assert "<iframe src=\"u\" allow=\"display-capture; camera; microphone\"></iframe>" in html, html   # framed pages may record
    assert html.endswith("<p>Bye.</p>")


def test_a_picture_in_an_intro_is_an_image_at_a_badge_size():
    """Michel, 2026-12-02: the Build-AI badge on Module 10's intro"""
    html = cm.md_html("# T\n\n![The BUILD-AI badge](https://lightcodepedia.org/assets/badges/build-ai.png)\n\nSee [the map](x).")
    assert '<p><img src="https://lightcodepedia.org/assets/badges/build-ai.png" alt="The BUILD-AI badge" width="220"></p>' in html, html
    assert '<a href="x">the map</a>' in html and "!<a" not in html, html


def test_the_final_project_is_a_hand_graded_assignment():
    """Michel, 2026-12-09: "a Final project score, a bit like the Milestone 1 …
    I'm the one who will input the score". Module 10's __assignment.md: its name,
    its points, the progress frame over modules 08–10 — born unpublished, no
    submission; a standing one only gets its description back."""
    mdir = os.path.join(os.path.dirname(__file__), "..", "courses", "micro_build_ai", "module_10")
    title, points, html = cm.assignment_of(mdir)
    assert title == "🚩 Final Project - Modules 08-10" and points == 12, (title, points)
    assert "since=8&upto=10" in html and "points:" not in html and "Final Project" not in html, html
    new = cm.assignment_put(title, points, html, new=True)["assignment"]
    assert new["published"] is False and new["submission_types"] == ["none"] and new["points_possible"] == 12
    assert cm.assignment_put(title, points, html, new=False) == {"assignment": {"description": html}}
    assert cm.assignment_of(os.path.join(mdir, "..", "module_09")) is None
