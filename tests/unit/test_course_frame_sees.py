"""Every course page's own proofs and quizzes are seen by 🏁 Where you are (the Canvas frame
the teacher grades from). Michel, 2026-12-23 (Skander's Take One): a python string on 09·3 held
three backticks, the frame's fence pairing shifted, and the page's proof and quiz vanished from
its count — the page read ✅ with its quiz not won. Proofs in a learner's pad or saved file (.embed) are not the page's.
Run: python3 -m pytest tests/unit -q"""
import glob, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import score  # noqa: E402

IDS = re.compile(r"\{:\s*\.(feature|quiz)\b[^}]*?#(\w+)")


def strip_fences_by_line(text):
    """markdown's own reading: a fence opens at the start of a line and closes only on a line
    that is its marker alone — so three backticks inside a string never close anything"""
    out, fence = [], None
    for line in text.split("\n"):
        m = re.match(r"^(`{3,})", line)
        if fence is None:
            if m:
                fence = m.group(1)
            else:
                out.append(line)
        elif line.rstrip() == fence:
            fence = None
    return "\n".join(out)


def test_every_page_own_proof_and_quiz_is_seen_by_the_frame():
    drift = []
    for p in sorted(glob.glob(os.path.join(ROOT, "courses", "micro_build_ai", "module_*", "[0-9]*.md"))):
        page = score.unfold(open(p, encoding="utf-8").read())
        declared = {i for _, i in IDS.findall(strip_fences_by_line(page))}
        seen = {i for _, i in IDS.findall(re.sub(r"(`{3,})[^\n]*\n[\s\S]*?\1", "", page))}   # folder.md's scan
        if declared != seen:
            drift.append("%s: hidden %s, phantom %s" % (os.path.relpath(p, ROOT), sorted(declared - seen), sorted(seen - declared)))
    assert not drift, "the frame counts other proofs than the page declares: " + " · ".join(drift)
