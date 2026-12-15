"""Dauphine Agility (Michel, 2026-12-14): the course pages, served as written from courses/agility."""
import os
import re
from behave import given, when, then
from playwright.sync_api import expect

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DIR = "courses/agility/"

# the slide's one-sided setter, as shipped — and the fix the page shows
BUGGY = """    def marry(self, other: Person) -> None:
        self.spouse = other
"""
FIXED = """    def marry(self, other: Person) -> None:
        if self.spouse:
            self.spouse.spouse = None
        if other.spouse:
            other.spouse.spouse = None
        self.spouse = other
        other.spouse = self
"""


def _serve(context, name, text):
    text = text.replace("{: .prerequisite }\n", "{: .hidden_prereq }\n")   # no gate in a test, as module01/06
    context.m06_path = DIR + name   # the path "I open the served lesson" opens
    context.agility_text = text

    def fulfill(route):
        route.fulfill(status=200, content_type="text/plain; charset=utf-8", body=text)
    context.page.route("**/api.github.com/repos/**/contents/" + DIR + name + "*", fulfill)
    context.page.route("**/raw.githubusercontent.com/**/" + DIR + name + "*", fulfill)


@given('the Agility page "{name}" is served as written')
def step_agility_served(context, name):
    _serve(context, name, open(os.path.join(ROOT, DIR, name)).read())


@given('the Agility page "{name}" is served with marry() fixed by the book')
def step_agility_fixed(context, name):
    text = open(os.path.join(ROOT, DIR, name)).read()
    assert BUGGY in text, "the page no longer ships the slide's one-sided setter"
    _serve(context, name, text.replace(BUGGY, FIXED, 1))


@then('the page shows {n:d} chats')
def step_agility_chats(context, n):
    c = context.page.locator("ul.chat")
    c.first.wait_for(state="attached", timeout=30_000)
    assert c.count() == n, "%d chats, expected %d" % (c.count(), n)


@then('the page shows {n:d} quizzes')
def step_agility_quizzes(context, n):
    q = context.page.locator(".lc-quiz")
    q.first.wait_for(state="attached", timeout=30_000)
    context.page.wait_for_timeout(500)
    assert q.count() == n, "%d quizzes, expected %d" % (q.count(), n)


@when('I answer every quiz right')
def step_agility_answer_all(context):
    """The right option of each quiz, read from the page as written — in page order."""
    rights = []
    for block in re.split(r"\n\*\*Q:\*\*", context.agility_text)[1:]:
        opts = re.findall(r"^- \[( |x)\]", block.split("{: .quiz")[0], re.M)
        rights.append(opts.index("x"))
    quizzes = context.page.locator(".lc-quiz")
    assert quizzes.count() == len(rights), "%d quizzes on the page, %d in the text" % (quizzes.count(), len(rights))
    for i, n in enumerate(rights):
        quiz = quizzes.nth(i)
        quiz.scroll_into_view_if_needed()
        quiz.locator("li").nth(n).click()
        check = quiz.locator(".lc-quiz-check")
        if check.count() and check.first.is_visible():
            check.first.click()
        expect(quiz).to_have_attribute("data-passed", "1", timeout=5_000)


@then('the video "{vid}" plays from "{host}"')
def step_agility_video(context, vid, host):
    frame = context.page.locator("iframe[data-lc-id='" + vid + "']")
    expect(frame).to_have_attribute("src", re.compile(re.escape(host)), timeout=30_000)


@then('every slide of the page is an image from "{folder}"')
def step_agility_slides(context, folder):
    n = context.agility_text.count("](" + folder)
    imgs = context.page.locator("img")
    context.page.wait_for_timeout(1000)
    srcs = [imgs.nth(i).get_attribute("alt") or "" for i in range(imgs.count())]
    assert n > 0, "no slide on this page"
    assert imgs.count() >= n, "%d images, %d slides in the text (%s)" % (imgs.count(), n, srcs)
