class _Check:
    """A check's verdict as the block keeps it: "" unchecked, "clean", or a count."""
    def __init__(self, raw):
        raw = str(raw or "")
        self.checked = raw != ""
        self.clean = raw == "clean"
        self.errors = 0 if raw in ("", "clean") else int(raw)

    def __repr__(self):
        return "clean" if self.clean else ("unchecked" if not self.checked else str(self.errors) + " error(s)")


@component(icon="🐍", attrs=[{"n": "output", "t": "str"},
                  {"n": "played", "t": "int"},
                  {"n": "last_note", "t": "str"},
                  {"n": "doctests", "t": "str"},
                  {"n": "unittests", "t": "str"},
                  {"n": "code", "t": "str"},
                  {"n": "classes", "t": "list"},
                  {"n": "type_check", "t": "str"},
                  {"n": "style_check", "t": "str"}],
           methods=["run", "test"])
class Run(Block):
    rows       = Attr(int, 6)               # the code's height, in lines
    folded     = Attr(bool)                 # it opens folded
    silent     = Attr(bool)                 # it runs without showing its output
    readonly   = Attr(bool)                 # the code can be run, not changed
    init       = Attr(str)                  # code that runs first, unseen — the setup
    expected   = Attr(str)                  # the output it should print — compared after each run
    bound      = Attr(str)                  # what its code reads from the page
    mypy       = Attr(str)                  # its code checked with mypy
    refactor   = Attr(bool)                 # ✏️ Rename and ✂️ Extract method on its bar
    diagram    = Attr(bool)                 # 🗺 its classes drawn under the editor, live
    pep8       = Attr(bool)                 # its code checked for PEP 8 style
    kept_in    = Attr(str, column="save")   # the learner's file it is read from, and 💾 kept in
    subtitles  = Attr(str)                  # lines shown while it plays
    outside_in = Attr(bool)                 # the test first, then the code
    """A Python runner, by its id: self.page.coin.played, .last_note, .output,
    .doctests.green — what the block itself records; no selector in a step."""
    def run(self):
        return self._tap(".lc-pyrun-run, .lc-run-btn, [data-lc-run]")

    def test(self):
        """Press 🧪 Test, as a person would; the tally lands on the block."""
        return self._tap(".lc-pyrun-test")

    @property
    def output(self):
        o = self._q(".lc-pyrun-out")
        return str(o._el.textContent) if o and o._el is not None else ""

    @property
    def played(self):
        """Notes play() queued since the page opened (song.md)."""
        return int(self._attr("data-lc-played") or 0)

    @property
    def last_note(self):
        return str(self._attr("data-lc-last-note") or "")

    @property
    def doctests(self):
        return _Doctests(self._attr("data-lc-doctest"))

    @property
    def unittests(self):
        """The last ▶ Run's unittest report, read by the block's 🧪 Tests view:
        passed, failed, total, green — the proof checks the tests are green."""
        return _Doctests(self._attr("data-lc-unittest"))

    @property
    def classes(self):
        """The classes its 🗺 diagram draws (diagram="true"), in the code's order."""
        return [c for c in str(self._attr("data-lc-uml") or "").split(",") if c]

    @property
    def type_check(self):
        """The last 🩺 Dr. mypy on the code as it stands: checked, clean,
        errors — an edit since makes it unchecked again."""
        return _Check(self._attr("data-lc-mypy"))

    @property
    def style_check(self):
        """The last 🛁 PEP 8 on the code as it stands: checked, clean, errors."""
        return _Check(self._attr("data-lc-pep8"))

    @property
    def code(self):
        """The program in the editor, as the learner left it."""
        c = self._q(".lc-pyrun-code")
        return str(c._el.value) if c and c._el is not None else ""
