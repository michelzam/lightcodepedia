#!/usr/bin/env python3
"""The tell detector, checked against the ways a quiz leaks.

Michel found the leak in my own drafts on 2026-08-19 — "the right answer is
the longest and sometimes with some bold 🤭" — so each case below is a way
to score without the material, and the detector must name it.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
import canvas_quiz as cq
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")


def q(answers, text="Which fix works on the reservations list?", **kw):
    return {"questions": [{"name": "t", "text": text,
                           "answers": answers, **kw}], "anchors": ["reservations"]}


def only(quiz, needle):
    hits = [b for b in cq.tells(quiz) if needle in b]
    assert hits, "missed: %s\nsaw: %r" % (needle, cq.tells(quiz))
    return hits


def test_longest_key():
    only(q([{"text": "Sort it"}, {"text": "Delete rows"},
            {"text": "Add WHERE met = '' so only the families still waiting remain here",
             "correct": True}]), "longest option")


def _slightly_longest(n_long, n_all):
    """n_all questions whose key is longest by only 3 characters in n_long
    of them — under rule 1's 8-character bar every single time."""
    qs = []
    for i in range(n_all):
        key = "Add WHERE met to the query %d" % i
        pad = "" if i < n_long else "and more words here"
        qs.append({"name": "q%d" % i, "text": "Which fix works on the reservations list?",
                   "answers": [{"text": "Sort the grid by met %d" % i, "why": "no"},
                               {"text": key, "correct": True, "why": "yes"},
                               {"text": "Delete the rows now %d%s" % (i, pad), "why": "no"},
                               {"text": "Call the families %d" % i, "why": "no"}]})
    # the key moves around, so rule 7 (position) stays quiet
    for i, qq in enumerate(qs):
        a = qq["answers"]; a.insert(i % 4, a.pop(1))
    return {"questions": qs, "anchors": ["reservations"]}


def test_a_key_always_a_little_longest_is_a_pattern():
    """Michel, 2026-09-26, Assignment 5a: "the good answers are easy to
    spot: they are the longest always". Each key beat the longest
    distractor by a few characters only, so rule 1 never fired; the pattern
    is across the quiz, and so is the rule."""
    quiz = _slightly_longest(4, 8)
    assert not [b for b in cq.tells(quiz) if "longest option by" in b], cq.tells(quiz)
    only(quiz, "the key is the longest option in 4 of 8 questions")


def test_a_key_sometimes_longest_is_chance():
    """A quarter of the time is what chance gives among four options."""
    quiz = _slightly_longest(2, 8)
    assert not [b for b in cq.tells(quiz) if "longest option in" in b], cq.tells(quiz)


def test_a_check_all_question_is_judged_on_its_longest_key():
    """Several keys on purpose: the rule weighs the longest of them against
    the longest distractor."""
    quiz = _slightly_longest(0, 3)
    quiz["questions"][0]["type"] = "multiple_answers"
    quiz["questions"][0]["answers"][0]["correct"] = True
    assert not [b for b in cq.tells(quiz) if "correct options marked" in b], cq.tells(quiz)


def test_formatting_only_on_key():
    only(q([{"text": "Sort the reservations grid by met"},
            {"text": "Delete the five rows from data"},
            {"text": "**Add the WHERE clause to it**", "correct": True}]), "bold/code/emoji")


def test_absolutes_in_distractors():
    only(q([{"text": "Always call every family listed"},
            {"text": "Add WHERE met to the query", "correct": True},
            {"text": "Never call a family in list"}]), "always/never/all")


def test_all_of_the_above():
    only(q([{"text": "Sort the reservations by met"},
            {"text": "Add the WHERE clause", "correct": True},
            {"text": "All of the above"}]), "other options")


def test_stem_without_an_anchor():
    """A question answerable from general knowledge is the whole failure."""
    only({"anchors": ["reservations", "Diallo"],
          "questions": [{"name": "generic", "text": "What does SQL WHERE do?",
                         "answers": [{"text": "Filters rows", "correct": True},
                                     {"text": "Sorts rows"}, {"text": "Joins tables"}]}]},
         "names nothing from the module")


def test_key_always_in_the_same_slot():
    quiz = {"anchors": ["reservations"], "questions": []}
    for i in range(4):
        quiz["questions"].append({"name": str(i), "text": "reservations question",
                                  "answers": [{"text": "aaa aaa"}, {"text": "bbb bbb"},
                                              {"text": "ccc ccc", "correct": True}]})
    only(quiz, "key sits in position")


def test_a_clean_quiz_passes():
    quiz = cq.load(os.path.join(os.path.dirname(__file__), "..", "courses",
                                "micro_build_ai", "module_05", "__quiz", "canvas.md"))
    assert cq.tells(quiz) == [], cq.tells(quiz)


def test_an_option_that_explains_nothing():
    """The quiz is the module's last lesson — a silent option teaches nobody."""
    only(q([{"text": "Sort the reservations grid", "why": "The view, not the question."},
            {"text": "Add the WHERE clause to it", "correct": True},
            {"text": "Delete the five rows again", "why": "The data is true."}]),
         "explain nothing")


def test_a_key_the_course_already_marks():
    """Enrolled learners hold read on the vault: they can grep for "- [x]"."""
    import tempfile, os as _os
    d = tempfile.mkdtemp()
    _os.makedirs(_os.path.join(d, "m5"))
    open(_os.path.join(d, "m5", "page.md"), "w").write(
        "**Q:** Was it broken?\n\n"
        "- [ ] No, every part rendered\n"
        "- [x] Yes, and nothing could tell you. The parts all worked; the page\n"
        "  answered the wrong question\n")
    quiz = {"anchors": ["reservations"], "questions": [{
        "name": "leak", "text": "reservations: was the page broken?",
        "answers": [{"text": "No the parts rendered fine here", "why": "x"},
                    {"text": "Yes and nothing could tell you the parts all worked "
                             "the page answered the wrong question", "correct": True, "why": "x"},
                    {"text": "No the data was wrong instead", "why": "x"}]}]}
    hits = cq.leaks(quiz, d)
    assert hits and "grep" in hits[0], hits


def test_every_explanation_rides_its_own_option():
    """Per-option only, by decision: the question-level comment slots stay
    empty — a second, vaguer voice after the picked option's own why, and
    "go fix it" is empty advice after the last attempt (Michel, 2026-08-21)."""
    q = {"name": "Q1", "text": "why?",
         "answers": [{"text": "a", "correct": True, "why": "the one"},
                     {"text": "b", "why": "not this"}]}
    body = cq.to_canvas_question(q, 1)["question"]
    assert body["answers"][0]["comments"] == "the one"
    assert body["answers"][1]["comments"] == "not this"
    # comments_html is the field the RESULTS PAGE renders — plain comments
    # stored fine and displayed nowhere (2026-08-21)
    assert body["answers"][0]["comments_html"] == "<p>the one</p>"
    assert "correct_comments" not in body and "incorrect_comments" not in body


def test_markdown_reads_as_the_same_spec():
    """One grammar, two readers: the md road must carry everything the yaml
    carried — knobs, notes, whys — and points defaults to 1 (Michel,
    2026-08-21: "make points = 1 by default")."""
    md = (
        '# T\n{: .canvas_quiz attempts="2" anchors="met, Diallo" }\n\n'
        'About the list.\n\n'
        '### q1\n\nWhat does met hold for Diallo?\n\n'
        '- [ ] a\n\n  > no\n\n'
        '- [x] b\n\n  > yes\n  > really\n\n'
        '{: .quiz }\n')
    sp = cq.parse_md(md)
    assert sp["title"] == "T" and sp["attempts"] == 2
    assert sp["anchors"] == ["met", "Diallo"]
    assert sp["description"] == "About the list."
    q = sp["questions"][0]
    assert q["text"] == "What does met hold for Diallo?"
    assert q["answers"][1].get("correct") and q["answers"][1]["why"] == "yes really"
    body = cq.to_canvas_question(q, 1)["question"]
    assert body["points_possible"] == 1


def test_a_survey_of_open_questions_passes_the_lint():
    """A screenshot and a sentence hold no key — nothing to pattern-match
    (Michel, 2026-08-30: Assignment 1a asks for a TryIt screenshot)."""
    spec = cq.parse_md(
        '# 📍 Assignment 1a — DataQuest\n{: .canvas_quiz kind="survey" attempts="1" }\n\n'
        'Run it yourself and show me.\n\n'
        '### Your screenshot\n\nUpload the editor and the result.\n\n'
        '{: .quiz kind="upload" points="6" }\n\n'
        '### The SQL you ran\n\nPaste it, and the row count.\n\n'
        '{: .quiz kind="essay" points="2" }\n')
    assert spec["quiz_type"] == "graded_survey", spec.get("quiz_type")
    assert spec["attempts"] == 1
    assert cq.tells(spec) == [], cq.tells(spec)
    kinds = [cq.to_canvas_question(q, i)["question"]["question_type"]
             for i, q in enumerate(spec["questions"], 1)]
    assert kinds == ["file_upload_question", "essay_question"], kinds
    first = cq.to_canvas_question(spec["questions"][0], 1)["question"]
    assert first["answers"] == [] and first["points_possible"] == 6, first


def test_a_survey_of_choices_passes_the_lint():
    """A survey's choices are answers, not keys: every option ticked, no why,
    one choice or many (Michel, 2026-12-06, BUILD-AI ⚙️ Building skills) —
    the same options in a graded quiz are still refused."""
    body = ('\n\n### Pace\n\nHow did it feel?\n\n'
            '- [x] Too fast\n- [x] Just right\n- [x] Too slow\n{: .quiz points="2" }\n\n'
            '### Proud of\n\nWhich would you put on your resume?\n\n'
            '- [x] Impact mapping\n- [x] BDD\n- [x] Deployment\n{: .quiz multi="true" points="2" }\n')
    survey = cq.parse_md('# ⚙️ Building skills\n{: .canvas_quiz kind="survey" attempts="1" }' + body)
    assert survey["quiz_type"] == "graded_survey"
    assert cq.tells(survey) == [], cq.tells(survey)
    quiz = cq.parse_md('# ⚙️ Quiz\n{: .canvas_quiz attempts="2" }' + body)
    assert cq.tells(quiz), "a graded quiz with every option a key went unjudged"
    assert not cq.needs_why(survey), "a survey's answers were asked to explain themselves"
    real = cq.load(os.path.join(ROOT, "courses/micro_build_ai/module_10/__quiz/building_skills.md"))
    found = cq.tells(real) + cq.leaks(real, os.path.join(ROOT, "courses/micro_build_ai"))
    assert found == [], found
    assert cq.needs_why(quiz), "a quiz's options stopped owing their why"


def test_a_multiple_choice_quiz_is_still_judged():
    """The exemption is for open questions only — options still get read."""
    bad = cq.tells(q([{"text": "Sort it"}, {"text": "Delete rows"},
                      {"text": "Add WHERE met = '' so only the families still waiting remain",
                       "correct": True}]))
    assert bad, "the tell detector went quiet on a multiple-choice key"


MATCH = (
    '# 📍 Assignment 2a — Data Quest 2\n'
    '{: .canvas_quiz attempts="unlimited" anchors="Customers, TryIt, Thomas" }\n\n'
    'Say it in English, then match the SQL.\n\n'
    '### Say it in SQL\n\n'
    'Match each sentence with the SQL that answers it on TryIt.\n\n'
    '| English | SQL |\n'
    '|---|---|\n'
    '| Select all customers | SELECT * FROM Customers; |\n'
    "| Select London customers | SELECT * FROM Customers WHERE City = 'London'; |\n"
    '| Select names and cities | SELECT ContactName, City FROM Customers; |\n'
    '|  | SELECT ContactName AND City FROM Customers; |\n\n'
    '> A comma lists columns; AND joins conditions, never columns.\n\n'
    '{: .quiz kind="matching" points="5" }\n')


def test_a_matching_question_is_a_table():
    """Michel, 2026-09-04: "NOT multiple choices BUT a classic quiz with
    Matching questions" — sentences left, SQL right, one table per
    question, an empty left cell for a distractor."""
    sp = cq.parse_md(MATCH)
    q = sp["questions"][0]
    assert q["type"] == "matching" and sp["attempts"] == -1
    assert q["text"] == "Match each sentence with the SQL that answers it on TryIt."
    assert [p["left"] for p in q["pairs"]] == [
        "Select all customers", "Select London customers", "Select names and cities"]
    assert q["pairs"][1]["right"] == "SELECT * FROM Customers WHERE City = 'London';"
    assert q["distractors"] == ["SELECT ContactName AND City FROM Customers;"]
    assert q["why"].startswith("A comma lists columns")
    assert cq.tells(sp) == [], cq.tells(sp)


def test_a_matching_question_pushes_as_canvas_matching():
    """One answer per pair, distractors in the incorrect-matches box, the
    why as the question's neutral comment in both fields Canvas reads."""
    q = cq.parse_md(MATCH)["questions"][0]
    body = cq.to_canvas_question(q, 1)["question"]
    assert body["question_type"] == "matching_question"
    assert body["points_possible"] == 5
    assert body["answers"][0] == {"answer_match_left": "Select all customers",
                                  "answer_match_right": "SELECT * FROM Customers;",
                                  "answer_weight": 100}
    assert body["matching_answer_incorrect_matches"] == \
        "SELECT ContactName AND City FROM Customers;"
    assert body["neutral_comments"] == q["why"]
    assert body["neutral_comments_html"] == "<p>" + q["why"] + "</p>"


def test_a_matching_question_has_its_own_tells():
    """Too few pairs, a right side shared by two lefts, a silent table, and
    a table under a question that never said kind="matching"."""
    thin = MATCH.replace("| Select names and cities | SELECT ContactName, City FROM Customers; |\n", "")
    assert any("at least 3" in b for b in cq.tells(cq.parse_md(thin)))
    twice = MATCH.replace("SELECT ContactName, City FROM Customers;", "SELECT * FROM Customers;")
    assert any("matches two lefts" in b for b in cq.tells(cq.parse_md(twice)))
    mute = MATCH.replace("> A comma lists columns; AND joins conditions, never columns.\n\n", "")
    assert any("no why" in b for b in cq.tells(cq.parse_md(mute)))
    unsaid = MATCH.replace('{: .quiz kind="matching" points="5" }', "{: .quiz }")
    assert any('kind="matching"' in b for b in cq.tells(cq.parse_md(unsaid)))
    generic = MATCH.replace('anchors="Customers, TryIt, Thomas"', 'anchors="Diallo, reservations"')
    assert any("names nothing" in b for b in cq.tells(cq.parse_md(generic)))


def test_markdown_reaches_canvas_as_html():
    """Michel, 2026-09-19: "the quiz's text is ugly! no formatting". Canvas
    stores HTML, so the push renders the page's markdown instead of showing
    students the asterisks."""
    md = """# Pretty
{: .canvas_quiz anchors="Customers" }

**Read this first.** Open the [shop](https://example.org/x?a=1&b=2).

A second paragraph.

### The cheapest

Run `SELECT * FROM Customers;` then `SELECT * FROM Products;` — the *first* row.

- [x] `SELECT TOP 1 * FROM Customers;`

  > TOP keeps one row, and `ORDER BY` decides which.

- [ ] `SELECT MIN(Price) FROM Customers;`

  > A number, not a row.

- [ ] Scroll the grid until the Customers row shows

  > Scrolling is not a query.
{: .quiz }
"""
    sp = cq.parse_md(md)
    desc = cq.md_html(sp["description"])
    assert desc.count("<p>") == 2, desc                      # a blank line is a paragraph
    assert "<strong>Read this first.</strong>" in desc, desc
    assert '<a href="https://example.org/x?a=1&amp;b=2">shop</a>' in desc, desc

    body = cq.to_canvas_question(sp["questions"][0], 1)["question"]
    # the star in SELECT * is punctuation — two code spans in one sentence
    # must not italicise everything between them
    assert body["question_text"] == (
        "<p>Run <code>SELECT * FROM Customers;</code> then "
        "<code>SELECT * FROM Products;</code> — the <em>first</em> row.</p>"), body["question_text"]
    assert body["answers"][0]["answer_html"] == \
        "<code>SELECT TOP 1 * FROM Customers;</code>", body["answers"][0]
    # the plain twin carries no markers: if Canvas ever ignores the html
    # field, a student still reads SQL, not backticks
    assert body["answers"][0]["answer_text"] == "SELECT TOP 1 * FROM Customers;"
    assert "<code>ORDER BY</code>" in body["answers"][0]["comments_html"]
    # a plain option renders as itself, with nothing added
    assert body["answers"][2]["answer_html"] == \
        "Scroll the grid until the Customers row shows"


def test_html_in_a_spec_is_escaped_not_run():
    """A page is markdown; anything that looks like a tag is text."""
    assert cq.md_html("a <script>alert(1)</script> b") == \
        "<p>a &lt;script&gt;alert(1)&lt;/script&gt; b</p>"


def test_every_question_can_be_worth_one_point():
    """Michel, 2026-09-19: "each question should bring just 1 point" — a
    matching question included, which otherwise counts one per pair."""
    one = MATCH.replace('points="5"', 'points="1"')
    body = cq.to_canvas_question(cq.parse_md(one)["questions"][0], 1)["question"]
    assert body["points_possible"] == 1, body["points_possible"]


def test_a_pipe_inside_a_cell_survives():
    assert cq._cells(r"| a \| b | c |") == ["a | b", "c"]


def test_a_checkin_frame_reaches_canvas_as_a_frame_that_may_record():
    """The quiz file's own <iframe> line: html in, a granted frame out — never the tag as text."""
    html = cq.grant_frames(cq.md_html('<iframe src="https://lightcodepedia.org/go?p=module_07/_recap&focus=1" width="100%" height="900"></iframe>\n\nTwo boxes, *your* words.'))
    assert html.startswith('<iframe src="https://lightcodepedia.org/go?p=module_07/_recap&focus=1"'), html
    assert "&lt;iframe" not in html, html
    assert 'allow="display-capture; camera; microphone"' in html, html
    assert html.endswith("<p>Two boxes, <em>your</em> words.</p>"), html


def test_every_frame_a_gate_sends_may_record():
    """2026-11-03: 📍 Assignment 07's frame could not record, the Activity's could."""
    g = cq.grant_frames
    out = g('<p><iframe src="https://lightcodepedia.org/go?p=module_07/_recap&amp;focus=1" width="100%" height="900"></iframe> Two boxes.</p>')
    assert 'allow="display-capture; camera; microphone"' in out, out
    assert out.count("allow=") == 1
    mine = '<iframe src="x" allow="fullscreen"></iframe>'
    assert g(mine) == mine, "an author's own allow= is theirs"
    assert g("<p>no frame</p>") == "<p>no frame</p>"
    assert "allow=" in g('<IFRAME src="y"/>'), g('<IFRAME src="y"/>')


def test_module_08s_check_names_its_quiz_and_the_title_its_neighbours_wear():
    """2026-11-04: Canvas listed "⚙️ Quiz 00…07" and then "08 · New Project — check".
    retitle puts the spec's title on the quiz its id names — both must be there."""
    spec = cq.load(os.path.join(os.path.dirname(__file__), "..", "courses", "micro_build_ai",
                                "module_08", "__quiz", "canvas.md"))
    assert spec["title"] == "⚙️ Quiz 08", spec["title"]
    assert spec.get("quiz_id") == 2160533, spec.get("quiz_id")



def test_an_attendance_tick_is_true_false_and_passes_the_linter():
    """2026-11-17: the module gate refused 🗓️ Attendance 12 — "only 2 options, a coin-flip".
    Attendance is presence, not knowledge: kind="true_false" is Canvas's true/false question,
    and the linter lets it through; two plain options still read as a coin-flip."""
    spec = cq.parse_md("# 🗓️ Attendance 12\n{: .canvas_quiz attempts=\"1\" }\n\n### Question\n\nReady?\n\n"
                       "- [x] True\n- [ ] False\n\n{: .quiz kind=\"true_false\" }\n")
    assert spec["questions"][0]["type"] == "true_false", spec["questions"][0]
    assert cq.to_canvas_question(spec["questions"][0], 1)["question"]["question_type"] == "true_false_question"
    assert not cq.tells(spec), cq.tells(spec)
    plain = cq.parse_md("# x\n\n### Q\n\nReady?\n\n- [x] True\n- [ ] False\n\n{: .quiz }\n")
    assert any("coin-flip" in t for t in cq.tells(plain)), cq.tells(plain)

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
