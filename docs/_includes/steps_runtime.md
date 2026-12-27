<!-- © 2026 KarmicSoft — LightCode Platform. Proprietary, All Rights Reserved. License: /license -->
{%- comment -%}
Step runtime — the in-browser Python engine for .feature cards, .button handlers
and the live .diagram component (powered by MicroPython WASM). NOT a widget.

Injected as <script id="lc-steps-preamble"> before every run. It exposes:

  • a typed component model — Object (the js bridge, all helpers are _protected)
    and one wrapper class per gallery component. Each class is declared with
    @component(icon, attrs, assoc, events, methods): a SINGLE source of truth
    used both for runtime access (self.page.<id>.<knob>) and for diagrams.
  • Page         — typed resolver: self.page.<data-lc-id>
  • scenario()   — decorator registering a check
  • _run_all()   — runs built-in checks + scenarios, returns JSON
  • to_dot(scope=None, gaps=None) — emits a Graphviz DOT class diagram of the
    model. No scope → the whole model. Used by the .diagram component AND by
    tools/gen_component_diagram.py.

Auto-included by docs/_layouts/default.html.
{%- endcomment -%}

<!-- Python preamble: injected before every feature/button/diagram run -->
<script id="lc-steps-preamble" type="text/plain">
import js
import json
import re
try:
    from collections import OrderedDict as _ODict   # a row's columns keep the list's order
except ImportError:
    _ODict = dict


class datetime:
    """The standard name, on the device's clock (MicroPython ships no datetime,
    the browser knows the local time). Enough of the real one for a page:
    now(), the fields, isoformat(), strftime(), ordering (no __format__:
    MicroPython gives an f-string no format spec on objects).
    A datetime attribute — Attr(datetime, datetime.now) — reads and writes
    its table column as ISO text (Michel, 2026-10-19)."""
    _MON = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
    _DAY = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")

    def __init__(self, year, month, day, hour=0, minute=0, second=0):
        self.year, self.month, self.day = int(year), int(month), int(day)
        self.hour, self.minute, self.second = int(hour), int(minute), int(second)

    @classmethod
    def now(cls):
        d = js.Date.new()
        return cls(d.getFullYear(), d.getMonth() + 1, d.getDate(), d.getHours(), d.getMinutes(), d.getSeconds())

    @classmethod
    def fromisoformat(cls, s):
        s = str(s).strip().replace("T", " ")
        d, _, t = s.partition(" ")
        y, m, dd = d.split("-")
        parts = (t.split("+")[0].split("Z")[0].split(".")[0].split(":") + ["0", "0", "0"])[:3] if t else ["0", "0", "0"]
        return cls(y, m, dd, parts[0], parts[1], parts[2])

    def _tuple(self):
        return (self.year, self.month, self.day, self.hour, self.minute, self.second)

    def weekday(self):
        y, m, d = self.year, self.month, self.day      # Zeller, Monday = 0
        if m < 3:
            m += 12
            y -= 1
        return (d + (13 * (m + 1)) // 5 + y + y // 4 - y // 100 + y // 400 + 5) % 7

    def date(self):
        return datetime(self.year, self.month, self.day)

    def isoformat(self):
        return "%04d-%02d-%02dT%02d:%02d:%02d" % self._tuple()

    def strftime(self, fmt):
        h12 = self.hour % 12 or 12
        tab = {"Y": "%04d" % self.year, "m": "%02d" % self.month, "d": "%02d" % self.day,
               "H": "%02d" % self.hour, "M": "%02d" % self.minute, "S": "%02d" % self.second,
               "y": "%02d" % (self.year % 100), "I": "%02d" % h12, "p": "AM" if self.hour < 12 else "PM",
               "b": self._MON[self.month - 1], "a": self._DAY[self.weekday()], "%": "%"}
        out, i = "", 0
        while i < len(fmt):
            c = fmt[i]
            if c == "%" and i + 1 < len(fmt):
                out += tab.get(fmt[i + 1], "%" + fmt[i + 1])
                i += 2
            else:
                out += c
                i += 1
        return out

    def __str__(self):
        return "%04d-%02d-%02d %02d:%02d:%02d" % self._tuple()

    def __repr__(self):
        return "datetime(%d, %d, %d, %d, %d, %d)" % self._tuple()

    def __eq__(self, o):
        return _lc_isdt(o) and self._tuple() == o._tuple()

    def __lt__(self, o):
        return self._tuple() < o._tuple()

    def __le__(self, o):
        return self._tuple() <= o._tuple()

    def __gt__(self, o):
        return self._tuple() > o._tuple()

    def __ge__(self, o):
        return self._tuple() >= o._tuple()

    def __hash__(self):
        return hash(self._tuple())


def _lc_isdt(v):
    """A datetime by its shape: the preamble runs again before every feature
    or button, so an object born earlier holds an instance of an earlier
    class of the same name — isinstance would say no."""
    return hasattr(v, "isoformat") and hasattr(v, "year")

# Inspector-widget registries survive preamble re-runs (buttons re-run it on
# every click): bound instances and the new-instance capture list must persist.
try:
    _LC_INSPECT
except NameError:
    _LC_INSPECT = {}
try:
    _LC_NEW
except NameError:
    _LC_NEW = []
try:
    _LC_OBJS
except NameError:
    _LC_OBJS = []
try:
    _LC_IDX_VER       # bumped when an object is born or forgotten: the link index rebuilds
except NameError:
    _LC_IDX_VER = [0]
    _LC_IDX = [-1, {}]
try:
    _LC_GEN           # bumped whenever a list lands or a link is re-attached: a page's
except NameError:     # cache of computed values keys on it (the CRM's board, 2026-12-03)
    _LC_GEN = [0]
try:
    _LC_DECL          # model blocks: block id → the class names it declared
except NameError:
    _LC_DECL = {}
    _LC_SRC = {}          # model blocks: block id → the fence's text (declaration order)
try:
    _LC_SOURCED       # a class is a dataset: source dataset id → the class wearing it
except NameError:
    _LC_SOURCED = {}

# ════════════════════════ model metadata (single source) ═════════════════════
# Type → icon. Mirrors usecases/module_manager/backend/module_decorator.py.
ICON = {
    "str": "🔤", "long": "🔡", "int": "🔢", "float": "🔢", "bool": "🔘",
    "date": "📅", "datetime": "🕗", "password": "🔒",
    "ref": "📦", "event": "⚡", "method": "▸", "list": "⦙",
    "guard": "▹", "trans": "▹", "fsm": "🎛️", "init": "➡️",
    # an enum picks one of its list (Michel, 2026-12-06: "a different emoji for
    # enum"); a rule between fields, its own floor of the class
    "enum": "🔽", "rule": "📏",
}

# The registries persist across preamble re-runs (every button click re-runs
# the preamble): builtins re-register identically on each run, but author
# classes defined by page blocks register only once — wiping the dicts would
# drop them from diagrams, the x-ray and reference type-checks.
try:
    _MODEL
except NameError:
    _MODEL = {}        # class name → spec dict
    _CLASSES = {}      # class name → class object (for per-class to_dot dispatch)
    _TRANSITIONS = {}  # function object → (pre states, post state, axis, order)

try:
    _LC_TAKEN
except NameError:
    _LC_TAKEN = {}     # "Class.verb" → True: the arrows a real run has taken
_LC_REC = [None]       # the flow being recorded, if any
_LC_OFF = {}           # "Class.verb" → True: a guard switched off for a check
_LC_QUIET = [0]        # trying every order is not a run: nothing is counted

try:
    _GUARDS
except NameError:
    _GUARDS = {}       # function object → its guard, as the author wrote it
    _GUARD_FN = {}     # "name()" → the function given as guard= (called with the object)
    _GUARD_SAID = {}   # "name()" → that function's docstring: what a grey verb says
    _INVARIANTS = {}   # function object → True: a rule of the class, declared

# THE PAGE'S CLASSES OUTLIVE A RE-RUN (Michel, 2026-12-04, the CRM on his
# iPhone: "why is this still empty?"). A proof, a diagram or a button runs
# this preamble again in the same interpreter, and its built-in components
# are plain class lines: a page class that shares a name (the CRM's Pitch,
# the engine's .pitch) was silently replaced by the built-in — so a list that
# landed after the proof had no class to wear it. The page's classes are set
# aside here and put back at the end: the page chose the name, the page wins.
_LC_PAGE_KEEP = {}
for _ns in _LC_DECL.values():
    for _n in _ns:
        _c = _CLASSES.get(_n)
        if _c is not None and globals().get(_n) is _c:
            _LC_PAGE_KEEP[_n] = (_c, _MODEL.get(_n))

# Bases shown as a "➭ <icon>" marker in the class title instead of a drawn edge.
# Object and Block are notorious roots — almost everything descends from them,
# so arrows to them are obvious noise. The marker keeps the fact without the
# heavy fan of lines (as in the original ModuleDecorator's ➭ ◻️ convention).
_DOT_ROOT_BASES = {"Object", "Block"}


_T_ORD = [0]   # declaration counter — keeps method buttons in source order


def transition(pre=(), post=None, state=None, guard=None):
    """Decorate a method as a state transition.

    guard="ahead.free" — the condition on the arrow, as in a state diagram:
    a short expression on the object's own attributes and its neighbours'
    (Michel, 2026-11-22: "a param to the @transition for the guard, expressed
    in python, which is almost UML"). Declared, so it can be read out, drawn
    and listed; when it does not hold the method raises PreconditionError.

    @transition(["pending", "placed"], "paid")
    def pay(self): ...

    One state needs no list: @transition("asked", "met") (Michel, 2026-10-16).
    `pre` lists the states the method may be called from (guard); `post` is the
    single state it moves the object to. Read back by @component for the diagram.
    On Model classes the method is also wrapped: calling it outside `pre` raises
    PreconditionError, and `post` is applied on success. `state` names which
    State field the transition drives (default: the class's first State field).
    """
    def deco(fn):
        _T_ORD[0] += 1
        _TRANSITIONS[fn] = ([pre] if isinstance(pre, str) else list(pre), post, state, _T_ORD[0])
        g = guard
        # A FUNCTION IS A GUARD TOO (Michel, 2026-12-02: "make also this syntax
        # valid … guard=_taken_by_me"): written "name()", it is called with the
        # object — a method of the class or a function beside it — and its
        # docstring is what a grey verb says
        if callable(g):
            nm = getattr(g, "__name__", "guard")
            g = nm + "()"
            _GUARD_FN[g] = guard
            said = str(getattr(guard, "__doc__", None) or "").strip().split("\n")[0].strip()
            if said:
                _GUARD_SAID[g] = said
        if g:
            _GUARDS[fn] = str(g).strip()
        return fn
    return deco


def invariant(what):
    """A rule of the class that must always hold — said in words, answered
    True or False by the method under it:

        @invariant("A segment never holds two trains")
        def one_train_at_most(self):
            return self.trains <= 1

    Checked after each of the object's own transitions (InvariantError), listed
    by rules(), and tried over every order of events by always(). The sentence
    is given to the decorator because the page's Python keeps no docstrings;
    a bare @invariant reads the method's name."""
    if callable(what):
        _INVARIANTS[what] = True
        return what

    def deco(fn):
        _INVARIANTS[fn] = str(what).strip() or True
        return fn
    return deco


class RuleError(ValueError):
    pass


def _lc_rule_tokens(text):
    """A rule's words: paths (contact.company), literals, == != < <= > >= in,
    and or not, brackets. A call is refused: a rule reads, it never runs code."""
    toks, i, n = [], 0, len(text)
    while i < n:
        ch = text[i]
        if ch in " \t\n":
            i += 1
        elif ch.isalpha() or ch == "_":
            j = i
            while j < n and (text[j].isalpha() or text[j].isdigit() or text[j] in "_."):
                j += 1
            w = text[i:j].strip(".")
            k = j
            while k < n and text[k] == " ":
                k += 1
            if k < n and text[k] == "(":
                raise SyntaxError("a rule calls nothing: " + w + "(…)")
            if w in ("and", "or", "not", "in"):
                toks.append(("op", w))
            elif w in ("None", "True", "False"):
                toks.append(("lit", {"None": None, "True": True, "False": False}[w]))
            else:
                toks.append(("path", w))
            i = j
        elif ch.isdigit() or (ch == "-" and i + 1 < n and text[i + 1].isdigit()):
            j = i + 1
            while j < n and (text[j].isdigit() or text[j] == "."):
                j += 1
            w = text[i:j]
            toks.append(("lit", float(w) if "." in w else int(w)))
            i = j
        elif ch in "\"'":
            j = i + 1
            while j < n and text[j] != ch:
                j += 1
            toks.append(("lit", text[i + 1:j]))
            i = j + 1
        elif text[i:i + 2] in ("==", "!=", "<=", ">="):
            toks.append(("op", text[i:i + 2]))
            i += 2
        elif ch in "<>()[],":
            toks.append(("op", ch))
            i += 1
        else:
            raise SyntaxError("a rule does not know " + repr(ch))
    return toks


def _lc_rule_parse(text):
    """A rule's text → a small tree of lists, the same the page's grids read:
    ["or", a, b] ["and", a, b] ["not", a] ["cmp", op, l, r] ["path", "a.b"]
    ["lit", v] ["list", [...]]."""
    toks = _lc_rule_tokens(text)
    pos = [0]

    def peek():
        return toks[pos[0]] if pos[0] < len(toks) else (None, None)

    def take(v=None):
        t = peek()
        if v is not None and t[1] != v:
            raise SyntaxError("a rule expects " + v + " in: " + text)
        pos[0] += 1
        return t

    def p_or():
        a = p_and()
        while peek() == ("op", "or"):
            take()
            a = ["or", a, p_and()]
        return a

    def p_and():
        a = p_not()
        while peek() == ("op", "and"):
            take()
            a = ["and", a, p_not()]
        return a

    def p_not():
        if peek() == ("op", "not"):
            take()
            return ["not", p_not()]
        return p_cmp()

    def p_cmp():
        a = p_term()
        t = peek()
        if t[0] == "op" and t[1] in ("==", "!=", "<", "<=", ">", ">=", "in"):
            take()
            return ["cmp", t[1], a, p_term()]
        if t == ("op", "not") and pos[0] + 1 < len(toks) and toks[pos[0] + 1] == ("op", "in"):
            take()
            take()
            return ["cmp", "not in", a, p_term()]
        return a

    def p_term():
        t = take()
        if t[0] == "path":
            return ["path", t[1]]
        if t[0] == "lit":
            return ["lit", t[1]]
        if t == ("op", "("):
            a = p_or()
            take(")")
            return a
        if t == ("op", "["):
            items = []
            while peek() != ("op", "]"):
                items.append(p_term())
                if peek() == ("op", ","):
                    take()
            take("]")
            return ["list", items]
        raise SyntaxError("a rule cannot read: " + text)

    tree = p_or()
    if pos[0] != len(toks):
        raise SyntaxError("a rule cannot read the end of: " + text)
    return tree


def _lc_rule_heads(tree, out=None):
    """The attributes a rule starts from (contact, pitch): an edit of one of
    them is checked against it."""
    out = [] if out is None else out
    if isinstance(tree, list) and tree:
        if tree[0] == "path":
            h = tree[1].split(".")[0]
            if h == "self" and "." in tree[1]:
                h = tree[1].split(".")[1]
            if h not in out:
                out.append(h)
        else:
            for x in tree[1:]:
                if isinstance(x, list):
                    _lc_rule_heads(x, out)
    return out


def _lc_rule_val(v):
    """An object compares by its name — the grids see names too."""
    if v is not None and hasattr(v, "_v"):
        return _lc_name_of(v) or id(v)
    return v


def _lc_rule_eval(tree, obj):
    """True, False — or None when a side is not known yet (nothing picked): a
    rule with an empty side holds, it waits for both sides."""
    k = tree[0]
    if k == "lit":
        return tree[1]
    if k == "list":
        return [_lc_rule_eval(x, obj) for x in tree[1]]
    if k == "path":
        cur = obj
        for seg in tree[1].split("."):
            if seg == "self" and cur is obj:
                continue
            if cur is None:
                return None
            try:
                cur = getattr(cur, seg)
            except Exception:
                return None
        return _lc_rule_val(cur)
    if k == "not":
        v = _lc_rule_eval(tree[1], obj)
        return None if v is None else not v
    if k in ("and", "or"):
        a, b = _lc_rule_eval(tree[1], obj), _lc_rule_eval(tree[2], obj)
        a = True if a is None else bool(a)
        b = True if b is None else bool(b)
        return (a and b) if k == "and" else (a or b)
    op, l, r = tree[1], _lc_rule_eval(tree[2], obj), _lc_rule_eval(tree[3], obj)
    if l is None or r is None:
        return None
    try:
        if op == "==":
            return l == r
        if op == "!=":
            return l != r
        if op == "<":
            return l < r
        if op == "<=":
            return l <= r
        if op == ">":
            return l > r
        if op == ">=":
            return l >= r
        if op == "in":
            return l in r
        if op == "not in":
            return l not in r
    except Exception:
        return None
    return None


class Rule:
    """📏 A rule between fields, written as a path — found in the class like an
    Attr or a State (Michel, 2026-12-06: "rules = Rule('...') so that it can be
    detected/scanned"):

        class Touch(Object, source="touches"):
            contact = Attr("Contact")
            pitch = Attr("Pitch")
            one_company = Rule("contact.company == pitch.company",
                               "a touch's contact and pitch belong to one company")

    Paths follow links (pitch.company.segment); == != < <= > >= in, and or
    not; literals; no calls. Checked on every edit of an attribute it starts
    from — a grid, a card, code — the sentence is the refusal. A side not
    picked yet holds. The grids' pick lists offer only what keeps it true.
    obj.one_company reads True or False. @invariant stays for what no path
    can say."""

    def __init__(self, expr, said=""):
        self.expr = str(expr).strip()
        self.said = str(said or "").strip()
        self.tree = _lc_rule_parse(self.expr)
        self.heads = _lc_rule_heads(self.tree)
        self.n = None

    def holds(self, obj):
        return _lc_rule_eval(self.tree, obj) is not False

    def _spec(self):
        return {"n": self.n, "expr": self.expr, "said": self.said or self.expr,
                "tree": self.tree, "heads": list(self.heads)}


def _lc_rule_prop(r):
    return property(lambda self: r.holds(self))


def _prop(attr, typ, default, settable):
    """Build a property that reads (and optionally writes) a data-* attribute."""
    def fget(self):
        v = self._attr(attr)
        if v is None:
            return default
        if typ == "int":
            try:
                return int(v)
            except Exception:
                return default
        if typ == "float":
            try:
                return float(v)
            except Exception:
                return default
        if typ == "bool":
            return str(v).lower() in ("true", "1", "yes")
        return v
    if settable:
        def fset(self, val):
            if self._el is not None:
                if val is None:
                    self._el.removeAttribute(attr)
                else:
                    self._el.setAttribute(attr, str(val))
        return property(fget, fset)
    return property(fget)


# ════════════════════════ declarative fields (Attr / State) ══════════════════
# Author-defined domain classes declare their fields pydantic-style — one line
# carries type, default, constraints and UI metadata. @component harvests them
# into the same _MODEL spec the diagrams, x-ray and inspector widget consume.

class PreconditionError(Exception):
    pass


class InvariantError(Exception):
    pass


def _lc_guard_ok(obj, guard):
    """Does the guard hold for this object? Its bare names are the object's own
    attributes (ahead.free reads obj.ahead.free); self is the object."""
    if guard in _GUARD_FN:
        return bool(_GUARD_FN[guard](obj))
    ns = dict()
    ns["self"] = obj
    text = guard + " "
    i, n = 0, len(text)
    while i < n:
        ch = text[i]
        if ch.isalpha() or ch == "_":
            j = i
            while j < n and (text[j].isalpha() or text[j].isdigit() or text[j] == "_"):
                j += 1
            word = text[i:j]
            before = text[i - 1] if i else " "
            if before != "." and word not in ns and word not in ("and", "or", "not", "in", "is", "None", "True", "False"):
                try:
                    if hasattr(obj, word):
                        ns[word] = getattr(obj, word)
                except Exception:
                    pass
            i = j
        elif ch in "\"'":
            j = i + 1
            while j < n and text[j] != ch:
                j += 1
            i = j + 1
        else:
            i += 1
    return bool(eval(guard, globals(), ns))


def _lc_undress(items, typ="str", strict=False):
    """"value:color:emoji" → the values, and their dress {str(value): {color, icon}}. A
    state reads any colon ("draft::✏️", "sold:green"); an enum only an entry with two
    colons ("email:blue:✉️"), so a value like "10:30" stays a value. The value takes the
    field's type (Attr(int, enum=["1:gray:⚪", "5:green:🟢"]) stores 1 and 5) — Michel,
    2026-12-06, "go enums": an enum is a state whose transitions are all free."""
    clean, dress = [], {}
    for it in items:
        s = str(it)
        parts = s.split(":")
        if not isinstance(it, str) or (strict and len(parts) < 3) or len(parts) < 2:
            clean.append(it)
            continue
        v = parts[0].strip()
        try:
            v = int(v) if typ == "int" else (float(v) if typ == "float" else v)
        except Exception:
            pass
        clean.append(v)
        col = parts[1].strip()
        ico = ":".join(parts[2:]).strip() if len(parts) > 2 else ""
        if col or ico:
            dress[str(v)] = {"color": col, "icon": ico}
    return clean, dress


class Attr:
    """A declarative field: Attr(float, 30, min=20, max=60, unit="kg", ...).

    Knobs: min/max/step (numbers), enum (choices), ro (read-only from outside —
    only a behaviour may change it, via self._set), unit, hint (tooltip),
    secret (render as password), required (never blank), lines (a long text,
    markdown when read). Values live
    per-instance; writes validate.
    """
    _count = [0]

    def __init__(self, typ=str, default=None, min=None, max=None, step=None,
                 enum=None, ro=False, unit="", hint="", secret=False, hidden=False, was=None,
                 required=False, column=None, of=None, lines=0):
        # of="source": the value names a column (or columns, comma-separated) of the part's source —
        # gate 2 checks it against the source's real columns (Michel, 2026-12-02, "go gate 2")
        self.of = of
        Attr._count[0] += 1
        self._ord = Attr._count[0]
        self.t = typ if isinstance(typ, str) else getattr(typ, "__name__", "str")
        # a non-builtin type names a Model class → a typed reference. Use the
        # string form for forward/self references: bestie = Attr("Pet")
        self.ref = self.t not in ("int", "float", "bool", "str", "datetime")
        # Attr() with no default reads as "the empty one of its type" — a
        # blank string, a zero, a False — so name = Attr() is legal shorthand
        # (Michel, 2026-08-22). Refs keep None: an empty reference is real.
        # A DEFAULT MAY BE A FUNCTION — Attr(datetime, datetime.now): called
        # when the object is born (➕ New, Walk(...)), never when a row is read
        # back, the result coerced like any typed-in value (Michel, 2026-10-19:
        # standard Python, construction only, the attribute's type decides).
        # a default WRITTEN by the author, as opposed to the empty one of the
        # type: a component's setting keeps reading None when absent unless
        # its island wrote one — Attr(int, 400) (2026-11-14, the islands)
        self._d_given = default is not None
        if default is None and not self.ref:
            default = {"str": "", "int": 0, "float": 0.0, "bool": False}.get(self.t)
        self.d = default
        self.min = min
        self.max = max
        self.step = step
        self.enum = list(enum) if enum else None
        self.dress = {}
        if self.enum:     # dressed like a state: "email:blue:✉️" — only the value is stored
            self.enum, self.dress = _lc_undress(self.enum, self.t, strict=True)
        self.ro = bool(ro)
        self.unit = unit
        self.hint = hint
        self.secret = bool(secret)
        # hidden=True: kept by the class and its table, shown by no grid or
        # form (Michel, 2026-10-17: "it should not appear anymore in the grid")
        self.hidden = bool(hidden)
        # was="old": the attribute's former name — its table column is renamed,
        # its data kept (Michel, 2026-10-17, register P5)
        self.was = was
        # required=True: never blank (Michel, 2026-10-24: "default should be
        # False (tolerant); only an explicit value would check"). A write of a
        # blank is refused, Walk(...) without it is refused; a row read back
        # blank is kept as it is and waits on the page, never saved blank; the
        # table refuses blanks once every row has one (lc_ensure, setup v3)
        self.required = bool(required)
        # column="_owner": the table's column this attribute reads, under the
        # attribute's own name — no new column made (Michel, 2026-11-01: "map
        # owner on the _owner column without creating a new one"). A column
        # whose name starts with _ is the table's own note: read-only.
        self.col = column or None
        # lines=6: a long text, several lines — the card writes it in a box of
        # that many lines, and a card that only reads shows it as markdown, the
        # ad (Michel, 2026-12-02: "make the field description a long string,
        # multi line … and a tab to preview the ad")
        self.lines = int(lines or 0)
        if self.col and self.col.startswith("_"):
            self.ro = True
        self.is_state = False
        self.n = None
        self._get = None

    def getter(self, fn):
        """@source.getter — the field's own reading, as property.getter does:
        a component's link that needs more than its page attribute."""
        self._get = fn
        return self

    def _default(self):
        """The value a newborn gets: the default itself, or what the default
        function returns, through the attribute's type."""
        d = self.d
        if callable(d):
            d = d()
            try:
                d = self._coerce(d)
            except Exception:
                pass
        return d

    @staticmethod
    def _blank(v):
        return v is None or (isinstance(v, str) and not v.strip())

    def _coerce(self, v):
        v = self._coerce0(v)
        if self.required and Attr._blank(v):
            raise ValueError(str(self.n) + " is required")
        return v

    def _coerce0(self, v):
        if self.ref and _lc_part_type(self.t):
            # A PAGE PART, kept by its id (Michel, 2026-11-16: the backlog's
            # feature picks a .feature card): a wrapper gives its id, a name
            # is kept as written — the part may live on another page
            if v is None or v == "":
                return None
            return str(getattr(v, "id", v) if not isinstance(v, str) else v)
        if self.ref:
            # accept an instance, a bound global name, or None ("" from the widget)
            if v is None or v == "":
                return None
            if isinstance(v, str):
                v = globals().get(v)
            if v is None or not _lc_isa(v, self.t):
                raise ValueError(str(self.n) + " expects a " + self.t)
            return v
        if self.t == "datetime":
            if v is None or v == "":
                return None
            if _lc_isdt(v):
                return v
            try:
                return datetime.fromisoformat(v)
            except Exception:
                raise ValueError(str(self.n) + " expects a datetime")
        try:
            if self.t == "int":
                v = int(v)
            elif self.t == "float":
                v = float(v)
            elif self.t == "bool":
                v = v if isinstance(v, bool) else str(v).lower() in ("true", "1", "yes", "on")
            elif self.t == "str":
                v = "" if v is None else str(v)
        except Exception:
            raise ValueError(str(self.n) + " expects " + self.t)
        if self.t in ("int", "float"):
            if self.min is not None and v < self.min:
                v = self.min
            if self.max is not None and v > self.max:
                v = self.max
        if self.enum is not None and v not in self.enum:
            raise ValueError(str(self.n) + " must be one of: " + ", ".join(str(x) for x in self.enum))
        return v

    def _spec_dict(self):
        t = "password" if self.secret else ("fsm" if self.is_state else self.t)
        # a function default is shown by its name (= datetime.now), a datetime as text
        dv = self.d
        if callable(dv):
            dv = getattr(dv, "__name__", "…")
            if dv == "now":
                dv = "datetime.now"
        elif _lc_isdt(dv):
            dv = str(dv)
        d = {"n": self.n, "t": t, "d": dv,
             "ro": self.ro, "unit": self.unit, "hint": self.hint, "secret": self.secret,
             "field": True, "state": self.is_state}
        if getattr(self, "col", None):
            d["col"] = self.col
        if self.required:
            d["req"] = True
        if self.ref:
            d["ref"] = self.t
            if _lc_part_type(self.t):
                d["part"] = True
        if self.min is not None:
            d["min"] = self.min
        if self.max is not None:
            d["max"] = self.max
        if self.step is not None:
            d["step"] = self.step
        if self.enum is not None:
            d["enum"] = list(self.enum)
        if self.dress and not self.is_state:
            d["dress"] = dict(self.dress)
        return d


class State(Attr):
    """A state-machine axis: State(["hungry", "fed"]) — the first state is the
    initial one. Read-only — only behaviours move it. The first State field is
    the class's canonical state. (Legacy two-arg form still accepted.)"""

    def __init__(self, initial, *more, **kw):
        # State("asked", "met", "home") — the stages in order, no list needed
        # (Michel, 2026-10-16); State([...]) and State(initial, [...]) still hold
        states, hint = kw.get("states"), kw.get("hint", "")
        if more and isinstance(more[0], (list, tuple)):
            states = list(more[0])
        elif more:
            states = [initial] + [m for m in more if isinstance(m, str)]
        if states is None and isinstance(initial, (list, tuple)):
            states = list(initial)
            initial = states[0]
        # DRESSED STATES (Michel, 2026-11-01): "sold:green:🏷️" — the value is
        # the part before the first ":", then a colour and an icon, each
        # optional ("draft::✏️", "canceled:gray"); only the value is stored
        clean, dress = _lc_undress([str(s) for s in states])
        initial = str(initial).split(":")[0].strip()
        Attr.__init__(self, "str", initial, enum=clean, ro=True, hint=hint)
        self.is_state = True
        self.dress = dress


def Owner(hidden=False):
    """owner: str = Owner() — the shortcut for Attr(str, column="_owner"):
    the row's maker, stamped on insert by a door or the author's page."""
    return Attr(str, column="_owner", hidden=hidden)


def _lc_me():
    """The viewer's GitHub login, as this device knows it (lc_gh_user)."""
    try:
        f = getattr(js.window, "lcMeNow", None)
        return str(f() or "").lower() if f is not None else ""
    except Exception:
        return ""


def _lc_isa(obj, cls_name):
    """Class-name chain check. Walks the instance's own class chain (always
    true to the object, whatever the registry state), then falls back to the
    _MODEL bases — name-based on both paths, so it survives preamble re-runs
    where isinstance would compare stale class objects."""
    k = type(obj)
    seen = set()
    while k is not None and k.__name__ not in seen:
        if k.__name__ == cls_name:
            return True
        seen.add(k.__name__)
        bs = getattr(k, "__bases__", None)
        k = bs[0] if bs else None
    n = type(obj).__name__
    seen = set()
    while n and n not in seen:
        if n == cls_name:
            return True
        seen.add(n)
        bs = _MODEL.get(n, {}).get("bases") or []
        n = bs[0] if bs else None
    return False


def _lc_name_of(inst):
    """The bound global name of an instance (how learners know it). THE LINK
    INDEX (Michel, 2026-12-02, "go link index": the CRM's 670 ratings drew in
    9 s, every link's label a scan of the page's names): the object remembers
    its name, checked in one step; a stale one (renamed, rebound) scans again."""
    g = globals()
    try:
        k = inst._lc_nm
        if k and g.get(k) is inst:
            return k
    except Exception:
        pass
    for k in g:
        if g[k] is inst and not k.startswith("_"):
            try:
                inst._lc_nm = k
            except Exception:
                pass
            return k
    return ""


def _lc_part_type(t):
    """Is t a page part's type (a component: Feature, Datagrid…) rather than
    an author's class? A reference to a part keeps the part's id."""
    c = globals().get(t) if isinstance(t, str) else t
    return isinstance(c, type) and _lc_is_block(c)


def _lc_ref_label(f, v):
    """What a reference shows and saves: a part's id, an object's name."""
    if v is None:
        return ""
    if _lc_part_type(f.t):
        return str(v)
    return _lc_name_of(v)


def _lc_field_prop(f):
    def fget(self):
        if _LC_TRACE_ON and _LC_TRACE_STEP[0]:
            _lc_trace_attr(self, f.n, "read")
        return self._v.get(f.n, f.d)

    def fset(self, val):
        if _LC_TRACE_ON and _LC_TRACE_STEP[0]:
            _lc_trace_attr(self, f.n, "write")
        # ro guards the outside world; inside the object's OWN behaviour
        # (@transition methods bracket themselves) plain assignment works.
        if f.ro and not getattr(self, "_lc_active", 0):
            raise AttributeError(f.n + " is read-only — only a behaviour can change it")
        nv = f._coerce(val)
        rls = getattr(type(self), "_lc_rules", None)
        if rls:
            had, was = f.n in self._v, self._v.get(f.n)
            self._v[f.n] = nv
            for rn in rls:
                r = rls[rn]
                if f.n in r.heads and not r.holds(self):
                    if had:
                        self._v[f.n] = was
                    else:
                        self._v.pop(f.n, None)
                    raise RuleError(r.said or (rn + ": " + r.expr))
        self._v[f.n] = nv
        _lc_push_obj(self)
    return property(fget, fset)


def _lc_bracket(fn):
    """Mark the instance as running its own behaviour for the duration of a
    plain public method — ro/State fields accept assignment from inside,
    exactly as they do inside @transition behaviours."""
    def w(self, *a, **k):
        self._lc_active = getattr(self, "_lc_active", 0) + 1
        try:
            return fn(self, *a, **k)
        finally:
            self._lc_active -= 1
            _lc_push_obj(self)
    return w


def _lc_guard(name, fn, pre, post, sfn, guard=None):
    """Wrap a transition method: gate on the State field, apply post — and
    mark the instance as running its own behaviour, so ro fields accept
    plain assignment from inside (the lock only faces the outside world)."""
    def w(self, *a, **k):
        if sfn and pre:
            f = type(self)._lc_fmap.get(sfn)
            cur = self._v.get(sfn, f.d if f else None)
            if cur not in pre:
                raise PreconditionError(name + "() needs " + "/".join(pre)
                                        + " — " + sfn + " is " + str(cur))
        if guard and not _LC_OFF.get(type(self).__name__ + "." + name) and not _lc_guard_ok(self, guard):
            raise PreconditionError(name + "() needs [" + _GUARD_SAID.get(guard, guard) + "]")
        rec = _LC_REC[0]
        was = dict(self._v) if rec is not None else None
        self._lc_active = getattr(self, "_lc_active", 0) + 1
        try:
            r = fn(self, *a, **k)
        finally:
            self._lc_active -= 1
        if sfn and post:
            self._v[sfn] = post
        if rec is not None:
            rec._note(self, name, guard, was)
        if not _LC_QUIET[0]:
            _LC_TAKEN[type(self).__name__ + "." + name] = True
        invs = getattr(type(self), "_lc_invs", None)
        if invs:
            for iname in invs:
                if not getattr(self, iname)():
                    raise InvariantError(invs[iname])
        _lc_push_obj(self)
        return r
    return w


# a state's colour in a diagram: a pale fill and the colour itself as the
# border — named colours through a small table, #hex as given
_LC_DOT_PALE = {"red": ("#fde2e2", "#dc2626"), "green": ("#dcfce7", "#16a34a"),
                "blue": ("#dbeafe", "#2563eb"), "gray": ("#eeeeee", "#6b7280"),
                "grey": ("#eeeeee", "#6b7280"), "orange": ("#ffedd5", "#ea580c"),
                "yellow": ("#fef9c3", "#ca8a04"), "purple": ("#f3e8ff", "#9333ea"),
                "pink": ("#fce7f3", "#db2777"), "teal": ("#ccfbf1", "#0d9488"),
                "brown": ("#efe4dc", "#92400e"), "black": ("#e5e5e5", "#111111")}


def _lc_dot_color(c):
    c = str(c or "").strip().lower()
    if not c:
        return None
    if c in _LC_DOT_PALE:
        return _LC_DOT_PALE[c]
    if c.startswith("#") and len(c) in (4, 7):
        full = c if len(c) == 7 else "#" + c[1] * 2 + c[2] * 2 + c[3] * 2
        return (full + "33", full)
    return ("white", c)


def _lc_harvest(cls):
    """Collect Attr fields + transition metadata from a class body; replace the
    fields with validating properties; gate transition methods (Model only)."""
    if getattr(cls, "_lc_harvested_for", None) is cls:
        return cls._lc_fields, cls._lc_statef
    own = []
    for n in dir(cls):
        if n.startswith("_"):
            continue          # fields are public; skips harvest bookkeeping too
        try:
            v = getattr(cls, n)
        except Exception:
            continue
        # A FIELD IS A FIELD, WHICHEVER LOAD OF THE ENGINE MADE IT. A class is
        # registered at its first use; when that first use is a proof, the
        # engine has been loaded again since the class was written, and its
        # Attr is no longer "the" Attr — the class was taken for one with no
        # fields at all (found 2026-11-22, the two trains: classes declared in
        # a block that nothing on the page had used yet).
        if (isinstance(v, Attr) or type(v).__name__ in ("Attr", "State")) and v.n in (None, n):
            v.n = n
            own.append(v)
    own.sort(key=lambda f: f._ord)
    fields = list(getattr(cls, "_lc_fields", []) or []) + own
    statef = None
    for f in fields:
        if f.is_state:
            statef = f
            break
    tmeta = dict(getattr(cls, "_lc_tmeta", {}) or {})
    own_t = {}   # transitions declared in THIS class body — inherited ones are
                 # already wrapped, so they no longer match the registry
    for n in dir(cls):
        try:
            fn = getattr(cls, n)
        except Exception:
            continue
        if not callable(fn):
            continue          # only functions can carry @transition metadata
        m = _TRANSITIONS.get(fn)
        if m:
            tmeta[n] = (list(m[0]), m[1], m[2] or (statef.n if statef else None), m[3])
            own_t[n] = tmeta[n]
    # public plain methods (no underscore) are part of the author surface —
    # they become widget buttons. The framework surface (anything Object
    # itself carries) and transition methods are excluded; inherited author
    # methods arrive via the parent's _lc_pub.
    # THE ROOT IS THE CLASS'S OWN ANCESTOR, never the global of that name: a
    # class declared in a runner window was seen on a phone with all four of
    # Object's methods as buttons (Confetti · Delete · New · To Dot) — the
    # name had been rebound by the time it was harvested (Michel, 2026-10-31,
    # module 08). Walk the bases, as _lc_verbs does.
    _root = cls
    while isinstance(_root, type) and _root.__name__ != "Object":
        _root = _root.__bases__[0] if _root.__bases__ else None
    if not isinstance(_root, type):
        _root = None
    # the class's declared rules: found before any wrapping renames the functions
    invs = dict(getattr(cls, "_lc_invs", {}) or {})
    guards = dict(getattr(cls, "_lc_guards", {}) or {})
    for n in dir(cls):
        try:
            fn = getattr(cls, n)
            if callable(fn) and _INVARIANTS.get(fn):
                said = _INVARIANTS.get(fn)
                invs[n] = said if isinstance(said, str) else n.replace("_", " ")
            if callable(fn) and _TRANSITIONS.get(fn) is not None:
                # declared in THIS class: its guard is the one written here — an
                # override without a guard has none, whatever its parent said
                if _GUARDS.get(fn):
                    guards[n] = _GUARDS.get(fn)
                elif n in guards:
                    del guards[n]
        except Exception:
            continue
    cls._lc_invs = invs
    cls._lc_guards = guards
    # THE CLASS'S RULES (Rule objects), found as fields are — by their type's
    # name, whichever load of the engine made them; inherited ones come along
    rls = dict(getattr(cls, "_lc_rules", {}) or {})
    for n in dir(cls):
        if n.startswith("_"):
            continue
        try:
            v = getattr(cls, n)
        except Exception:
            continue
        if type(v).__name__ == "Rule" and hasattr(v, "tree"):
            v.n = n
            rls[n] = v
            setattr(cls, n, _lc_rule_prop(v))
    cls._lc_rules = rls
    pub = {}
    if _root is not None and cls is not _root:
        pub = dict(getattr(cls, "_lc_pub", {}) or {})
        for n in dir(cls):
            if n.startswith("_") or n in tmeta or n in invs or hasattr(_root, n):
                continue
            try:
                fn = getattr(cls, n)
            except Exception:
                continue
            if callable(fn) and not isinstance(fn, type):
                pub[n] = True
    for f in own:
        setattr(cls, f.n, _lc_field_prop(f))
    if fields:
        # ALL of the class's own methods are behaviours — public (buttons),
        # _helpers, and __init__ (constructors set initial state). Inherited
        # methods were wrapped by their declaring class; the framework surface
        # (whatever is literally Object's) is excluded by identity.
        base = cls.__bases__[0] if cls.__bases__ else None
        for n in dir(cls):
            if n in tmeta or (n.startswith("__") and n != "__init__"):
                continue
            try:
                fn = getattr(cls, n)
            except Exception:
                continue
            if not callable(fn) or isinstance(fn, type) or type(fn).__name__ == "bound_method":
                continue
            if base is not None and getattr(base, n, None) is fn:
                continue                      # inherited — wrapped where declared
            if _root is not None and getattr(_root, n, None) is fn:
                continue                      # framework surface
            setattr(cls, n, _lc_bracket(fn))
    if statef is not None:
        for n in tmeta:
            fn = getattr(cls, n, None)
            if fn is not None and _TRANSITIONS.get(fn) is not None:   # not yet wrapped
                pre, post, sfn, _o = tmeta[n]
                setattr(cls, n, _lc_guard(n, fn, pre, post, sfn, guards.get(n)))
    cls._lc_fields = fields
    cls._lc_own = own          # DRY: specs/diagrams show only own declarations
    cls._lc_own_t = own_t
    cls._lc_pub = pub
    cls._lc_fmap = {f.n: f for f in fields}
    cls._lc_statef = statef
    cls._lc_tmeta = tmeta
    cls._lc_harvested_for = cls
    return fields, statef


class _AgentResponse:
    """One answer of an agent, in the areas the page shows."""
    def __init__(self, r):
        g = (lambda k: str(getattr(r, k, "") or "")) if r is not None else (lambda k: "")
        self.text, self.direction, self.question, self.example = g("text"), g("direction"), g("question"), g("example")

    def __str__(self):
        return self.text


def _lc_did(part, verb):
    """What the learner did with a part, counted by the page (lcDid)."""
    d = getattr(js.window, "lcDid", None)
    pid = part._attr("data-lc-id") if part._el is not None else None
    if d is None or not pid:
        return 0
    return int(d.count(str(pid), verb))


def _lc_did_at(part, verb):
    """When the learner last did it — milliseconds since 1970, 0 for never."""
    d = getattr(js.window, "lcDid", None)
    pid = part._attr("data-lc-id") if part._el is not None else None
    if d is None or not pid or not hasattr(d, "at"):
        return 0
    return int(d.at(str(pid), verb) or 0)


def _lc_is_block(cls):
    """A part of the page: Block is among its ancestors (by name — Block is
    declared after this decorator) — or Dataset, a page's rows, written as a
    fence like any part (the Dataset island, 2026-11-15). An author's class
    (Object, source=…) is neither: its Attr fields stay its data."""
    c = cls
    while isinstance(c, type):
        if c.__name__ in ("Block", "Dataset"):
            return True          # Block itself too: the kore island, every part's settings
        c = c.__bases__[0] if c.__bases__ else None
    return False


def _lc_island(cls, icon, attrs, assoc, methods):
    """A LIVING ISLAND (2026-11-14): a component declares its settings as Attr
    fields, its icon first in its docstring. On a DOM wrapper an Attr field is
    exactly what attrs=[{data: True}] made — a read-only property of the page
    attribute column= (or the field's name), None when absent unless a
    default is written; a typed reference is a link (assoc), read by its
    @x.getter when it has one. The extractor (tools/component_model.py) reads
    the same lines, with their trailing comments as help."""
    own = []
    for n in dir(cls):
        if n.startswith("_"):
            continue
        try:
            v = getattr(cls, n)
        except Exception:
            continue
        if isinstance(v, Attr):
            own.append((v._ord, n, v))
    if not own:
        return icon, attrs, assoc, methods   # not an island: untouched
    own.sort(key=lambda x: x[0])
    attrs, assoc = list(attrs), list(assoc)
    for _, n, v in own:
        if v.ref:
            assoc.append({"n": n, "target": v.t})
            if v._get is not None:
                setattr(cls, n, property(v._get))
            else:
                delattr(cls, n)
            continue
        a = {"n": n, "t": v.t, "data": True, "attr": v.col or n}
        if v._d_given:
            a["d"] = v.d
        attrs.append(a)
        setattr(cls, n, property(v._get) if v._get is not None
                else _prop(a["attr"], v.t, a.get("d"), False))
        if v._get is not None:
            # A SETTING THAT IS ALSO A STATE keeps its own reading: the
            # decorator's data-* pass below must not paint the page's first
            # word over it — Feature.status read "pending" after a green run
            # (2026-11-16, the Feature island; Module 09's run_proof)
            cls._lc_keep = tuple(getattr(cls, "_lc_keep", ()) or ()) + (n,)
    if not icon:
        doc = (getattr(cls, "__doc__", None) or "").strip()
        head = doc.split(" ", 1)[0] if doc else ""
        if head and not (head[0].isalpha() or head[0].isdigit()):   # MicroPython has no isalnum
            icon = head
    if not methods:
        base = cls.__bases__[0]
        methods = sorted(n for n in dir(cls) if not n.startswith("_") and not hasattr(base, n)
                         and callable(getattr(cls, n, None)) and not isinstance(getattr(cls, n, None), type))
    return icon, attrs, assoc, methods


def component(icon="", attrs=(), assoc=(), events=(), methods=(), states=()):
    """Class decorator: generate data-* knob properties and register the spec.

    `states` is the ordered list of the class's state-machine states (first =
    initial). Methods decorated with @transition contribute guards/transitions,
    resolved here into each method's spec (pre / post).
    """
    def deco(cls):
        nonlocal icon, attrs, assoc, methods
        if _lc_is_block(cls):
            icon, attrs, assoc, methods = _lc_island(cls, icon, attrs, assoc, methods)
        fields, statef = _lc_harvest(cls)   # declarative Attr/State fields (may be none)
        for a in attrs:
            if a.get("data"):
                cname = a["n"]
                # a class may write its own property for a knob (an agent's
                # system is live configuration, not only a data-* echo)
                if cname in (getattr(cls, "_lc_keep", ()) or ()):
                    continue
                aname = a.get("attr", "data-" + cname)
                setattr(cls, cname,
                        _prop(aname, a.get("t", "str"), a.get("d"), a.get("set", False)))
        meth_specs = []
        for m in methods:
            fn = getattr(cls, m, None)
            meta = _TRANSITIONS.get(fn) or (getattr(cls, "_lc_tmeta", {}) or {}).get(m)
            pre, post = (meta[0], meta[1]) if meta else ([], None)
            meth_specs.append({"n": m, "pre": list(pre), "post": post,
                               "guard": (getattr(cls, "_lc_guards", None) or {}).get(m)})
        # transition-decorated methods declared HERE join the spec even when
        # not listed (inherited ones stay on the base class's node — DRY)
        own_t = getattr(cls, "_lc_own_t", {}) or {}
        listed = set(methods)
        for n in sorted(own_t, key=lambda k: own_t[k][3]):
            if n not in listed:
                meth_specs.append({"n": n, "pre": list(own_t[n][0]), "post": own_t[n][1],
                                   "guard": (getattr(cls, "_lc_guards", None) or {}).get(n)})
                listed.add(n)
        if fields:   # author models: own public plain methods join the node
            base = cls.__bases__[0] if cls.__bases__ else None
            for n in _lc_verbs(cls):
                if n not in listed and not (base is not None and hasattr(base, n)):
                    meth_specs.append({"n": n, "pre": [], "post": None})
        spec = {
            "icon": icon,
            "bases": [b.__name__ for b in cls.__bases__],
            "attrs": [dict(a) for a in attrs]
                     + [f._spec_dict() for f in getattr(cls, "_lc_own", [])],
            "assoc": [dict(a) for a in assoc]
                     + [{"n": f.n, "target": f.t}
                        for f in getattr(cls, "_lc_own", []) if f.ref],
            "events": list(events),
            "methods": meth_specs,
            "states": list(states) or (list(statef.enum)
                      if statef is not None and statef in getattr(cls, "_lc_own", [])
                      else []),
            "sdress": dict(getattr(statef, "dress", None) or {}) if statef is not None else {},
        }
        cls._spec = spec          # SSOT lives on the class itself
        _MODEL[cls.__name__] = spec
        _CLASSES[cls.__name__] = cls
        return cls
    return deco


# ════════════════════════ Object — the js bridge ═════════════════════════════
# Every DOM helper is _protected (leading underscore) → never shown in diagrams.

@component(icon="◻️", attrs=[{"n": "id", "t": "str"}])
class Object:
    def __init__(self, el=None, **kw):
        self._el = el
        # Everything is an Object — including author-defined domain classes,
        # which declare Attr/State fields. Undecorated subclasses self-register
        # on first use; classes with fields get per-instance storage and join
        # the live-instance registry (reference picklists, inspector cards).
        cls = type(self)
        if getattr(cls, "_lc_harvested_for", None) is not cls:
            component(icon="📦")(cls)
        if cls._lc_fields:
            self._v = {}
            for f in cls._lc_fields:
                self._v[f.n] = f._default()
            self._lc_elid = None
            self._js = None          # the list's own row, when the class wears a dataset
            if kw:
                fmap = getattr(cls, "_lc_fmap", None) or {}
                for k, v in kw.items():
                    f = fmap.get(k)
                    if f is None:
                        raise TypeError(cls.__name__ + " has no attribute " + k)
                    self._v[k] = f._coerce(v)
                # a required attribute is a required argument, as in any Python call
                missing = [f.n for f in cls._lc_fields if getattr(f, "required", False) and Attr._blank(self._v.get(f.n))]
                if missing:
                    raise TypeError(cls.__name__ + "() needs " + ", ".join(missing))
            _LC_NEW.append(self)
            _LC_OBJS.append(self)
            _LC_IDX_VER[0] += 1
            # THE CONSTRUCTOR WITH KEYWORDS IS ➕ NEW (Michel, 2026-10-19: a walk
            # made in a method "with the implicit intention to make it
            # persistent"): Walk(dog=rex, walker="Ana") takes the row, the
            # defaults fill the rest, a database class saves by itself. A bare
            # Walk() is the engine's own path for rows read back.
            if kw:
                cls._lc_born(self)

    # ── born verbs: every object can be made and unmade; a class that wears a
    # dataset adds and removes the row itself (Michel, 2026-10-16: "Delete being
    # a generic implicit method, inherited from Object") ──
    @classmethod
    def all(cls):
        """Every object of this class on the page, in the order they were
        born — a class hands out its own instances (Michel, 2026-11-27: "a
        class can deliver its instances, therefore the manual creation of
        objects based on every row of the grid looks too complicated and not
        pythonistic"). A class worn over a list: one object per row."""
        if _LC_TRACE_ON and _LC_TRACE_STEP[0]:
            at = _LC_TRACE_ATTRS.get("class " + cls.__name__) or ("", 0)
            _LC_TRACE.append({"step": _LC_TRACE_STEP[0], "kind": "class", "what": cls.__name__, "mode": "",
                              "where": at[0], "line": at[1], "depth": len(_LC_TRACE_STACK)})
            src = getattr(cls, "_lc_source", None)
            if src:
                _LC_TRACE.append({"step": _LC_TRACE_STEP[0], "kind": "wired", "what": src, "mode": "",
                                  "where": "via " + cls.__name__, "line": 0, "depth": len(_LC_TRACE_STACK) + 1})
        return [o for o in _LC_OBJS if isinstance(o, cls)]

    @classmethod
    def new(cls):
        """A fresh one, named, on the bus — a sourced class adds a row to its list."""
        return cls._lc_born(cls())

    @classmethod
    def _lc_born(cls, inst):
        if not getattr(cls, "_lc_fields", None):
            return inst
        cls._lc_seq = getattr(cls, "_lc_seq", 0) + 1
        nm = cls.__name__.lower() + "_" + str(cls._lc_seq)
        src = getattr(cls, "_lc_source", None)
        if src:
            arr = getattr(js.window.lcDatasets, src, None)
            if arr is not None:
                row = js.window.JSON.parse("{}")
                for f in cls._lc_fields:
                    if f.n == "id" and getattr(f, "src", False):
                        # the database gives the id on 💾 Save; a 0 here made a
                        # new family look like an old one (Michel, 2026-10-17)
                        inst._v["id"] = None
                        setattr(row, "id", None)
                        continue
                    v = inst._v.get(f.n, f.d)
                    setattr(row, f.n, "" if f.ref else _lc_cell(f, v))
                _lc_row_mark(row, nm)
                arr.push(row)
                inst._js = row
        globals()[nm] = inst
        _lc_push_obj(inst)
        return inst

    def delete(self):
        """Gone: from the page, the bus and its list."""
        # only a delete asked for leaves the table — never a row that merely
        # vanished from the page (Michel, 2026-10-18: an empty grid after
        # navigating away and back)
        src, rid = getattr(type(self), "_lc_source", None), getattr(self, "_v", {}).get("id")
        ok = getattr(js.window, "lcDeleteOk", None)
        if src and rid is not None and ok is not None:
            ok(src, str(rid))
        _lc_forget(self)
        _lc_publish_class(type(self))

    @classmethod
    def _all(cls, css):
        nl = js.window.document.querySelectorAll(css)
        return [cls(nl.item(i)) for i in range(int(nl.length))]

    def _q(self, css):
        el = self._el.querySelector(css) if self._el else None
        return Object(el)

    def _qq(self, css):
        if not self._el:
            return []
        nl = self._el.querySelectorAll(css)
        return [Object(nl.item(i)) for i in range(int(nl.length))]

    def _attr(self, name):
        if not self._el:
            # a part born from a row (a crew's member): its attributes are the row's columns
            row = getattr(self, "_row", None)
            if not row:
                return None
            v = row.get((name[5:] if name.startswith("data-") else name).replace("-", "_"))
            return None if v is None or v == "" else str(v)
        v = self._el.getAttribute(name)
        return str(v) if v is not None else None

    def _tap(self, css):
        if self._el is not None:
            sub = self._el.querySelector(css)
            if sub is not None:
                sub.click()
        return self

    def _set(self, name, value):
        """Protected write: behaviours use it to change ro fields (validated)."""
        f = (getattr(type(self), "_lc_fmap", None) or {}).get(name)
        self._v[name] = f._coerce(value) if f is not None else value
        _lc_push_obj(self)
        return self

    def confetti(self):
        """Celebrate from wherever this object is shown. A widget bursts on
        its own element; a MODEL instance bursts on the inspector card that
        displays it (Michel, 2026-09-07: "Congrats! and confettis" when the
        cup is guessed right) — page Python, no js in the page."""
        burst = getattr(js.window, "lcConfetti", None)
        if not burst:
            return self
        el = getattr(self, "_el", None)
        if el is None:
            for elid, pairs in _LC_INSPECT.items():
                if any(inst is self for _, inst in pairs):
                    host = js.window.document.querySelector("[data-lc-inspector='" + elid + "']")
                    # the card REDRAWS right after the verb returns, and a
                    # redraw wipes anything appended inside it — the burst
                    # lands on the card's parent, which survives
                    el = host.parentElement if host is not None else None
                    if el is not None:
                        break
        burst(el if el is not None else js.window.document.body)
        return self

    def busy(self, on=True):
        """Say that this object is waiting on something its verb started —
        a file being read, an answer on its way. Its card greys its buttons
        and turns a small wheel until busy(False). A verb that returns at
        once has nothing to say: only a wait the page cannot see needs it
        (Michel, 2026-11-25: "when a function/method takes time to be
        executed, the button should be gray, and a spinning signal should
        show it's running")."""
        fn = getattr(js.window, "_lcInspectorBusy", None)
        if fn:
            fn(_lc_name_of(self), bool(on))
        return self

    # ── the world beyond the page, reached through Object — never js in a page ──
    # (Michel, 2026-11-25, on the grading desk: "calls to js functions or
    # modules should not be visible there. Please work through Object who is
    # the bridge and encapsulates / hides js from md pages. Check doctrine!")
    @staticmethod
    def _fn_name(fn):
        return fn if isinstance(fn, str) else (getattr(fn, "__name__", "") if fn else "")

    def note(self, text):
        """A line in the console under this object's card — what a verb
        learned later, when its answer landed. Scroll the console to read
        the sitting back."""
        fn = getattr(js.window, "_lcInspectorNote", None)
        if fn:
            fn(_lc_name_of(self), str(text))
        return self

    def open_tab(self, url):
        """Open an address in a new tab."""
        if url:
            js.window.open(str(url), "_blank")
        return self

    def open_ship(self, app, who):
        """Open a learner's latest ship of an app in a new tab — their bay is
        found from their login, in this reader's cohort (runner.md)."""
        fn = getattr(js.window, "lcShipOfLearner", None)
        if fn and app and who:
            js.window.open(str(fn(str(app), str(who))), "_blank")
        return self

    def read_repo(self, repo, path, then, said=None):
        """Read a file from a GitHub repo with the reader's own key — a
        private repo too. Its text lands in then(text); a refusal or a
        missing file lands as one line in said(line)."""
        js.window.lcRepoRead(str(repo or ""), str(path), Object._fn_name(then), Object._fn_name(said))
        return self

    def write_repo(self, repo, path, text, message, said=None):
        """Write a text back to a file of a GitHub repo with the reader's
        own key — refused if the file changed since it was read. What
        happened lands as one line in said(line)."""
        js.window.lcRepoWrite(str(repo or ""), str(path), str(text), str(message), Object._fn_name(said))
        return self

    def ask_ai(self, system, text, then, tag=""):
        """One question to the reader's own AI engine, with these
        instructions. The answer lands in then(tag, reply); a refusal lands
        as a reply that starts with ✗."""
        js.window.lcDeskAsk(str(system), str(text), Object._fn_name(then), str(tag))
        return self

    def _reload_runtime(self):
        """Re-run the steps preamble in place — exactly what a button click
        does. Object is the js bridge, so author code (feature steps) calls
        this instead of touching js/DOM directly."""
        el = js.window.document.getElementById("lc-steps-preamble")
        if el is not None:
            exec(str(el.textContent), globals())
        return self

    @property
    def id(self):
        return self._attr("data-lc-id") or ""

    @classmethod
    def me(cls):
        """The viewer's GitHub login on this device, "" when not signed in —
        self.me() in any method (Michel, 2026-11-01: "I need a scope … since
        every single thing we build is an Object", no global). Read-only,
        asked afresh at each call."""
        return _lc_me()

    @property
    def owner(self):
        # who made the row — the microserver stamps the table's _owner on insert
        # (Michel, 2026-11-01, "go owners"); read-only, hidden in a grid
        # unless its columns= names it
        return getattr(self, "_lc_owner", "") or ""

    @property
    def text(self):
        # every wrapped element exposes its text — _q/_qq return Objects, so
        # sub-elements (a th, a td, a title span) need this on the base, not
        # just on Block. Block keeps declaring it for the diagram.
        return str(self._el.textContent or "").strip() if self._el else ""

    @property
    def visible(self):
        # like text: any wrapped element can report visibility. Block keeps
        # declaring it for the diagram.
        if not self._el:
            return False
        cs = js.window.getComputedStyle(self._el)
        return str(cs.display) != "none" and str(cs.visibility) != "hidden"

    def _event_src(self, name):
        """Live source of a declared event handler (for the x-ray inspector).
        Default: none. Wrappers that carry handler code override this."""
        return ""

    @property
    def state(self):
        """Current state: the first State field (models), else data-state."""
        sf = getattr(type(self), "_lc_statef", None)
        if sf is not None:
            return self._v.get(sf.n, sf.d)
        v = self._attr("data-state")
        if v:
            return v
        sts = type(self)._spec.get("states", []) if hasattr(type(self), "_spec") else []
        return sts[0] if sts else ""

    @property
    def states(self):
        """The declared list of states for this class (first = initial)."""
        return list(type(self)._spec.get("states", [])) if hasattr(type(self), "_spec") else []

    # ── per-class diagram contribution (SSOT = cls._spec, set by @component) ──
    @classmethod
    def _dot_node(cls, sel=None):
        # THE CLASS RECORD (Michel, 2026-11-01: "the property is not visible
        # … default value or required … read/write and the docstring in the
        # tooltip", then "you've changed the border style … go back"): the
        # original record — title · attributes (* required, = default, then
        # the properties as "<type> / name") · methods — and a tooltip per row.
        sp = cls._spec
        cn = cls.__name__
        def doc(m=None):
            # the docstring with its emoji (🎁 Offers) — the tooltip says both
            fn = getattr(js.window, "lcDocOf", None)
            try:
                d = fn(cn, m) if (fn is not None and m) else (fn(cn) if fn is not None else None)
                if d is None:
                    return ""
                return " ".join([x for x in [str(getattr(d, "icon", "") or ""), str(getattr(d, "text", "") or "")] if x])
            except Exception:
                return ""
        tips = []
        def row(text, tip):
            # a record row, as the original drew it; its tooltip is kept aside
            # and hung on the row's text once the SVG is drawn (diagram.md)
            tips.append([text, tip or text])
            return _dot_esc(text) + "\\l"
        _ic = _lc_dot_icon(cn, sp)
        title = ((_ic + " ") if _ic else "") + cn
        for b in sp["bases"]:                          # ➭ <icon> for root bases
            if b in _DOT_ROOT_BASES:
                title += " ➭ " + (_MODEL.get(b, {}).get("icon") or "◻️")
        rules = []
        if getattr(cls, "_lc_read", None) or getattr(cls, "_lc_write", None):
            rules.append("read=" + getattr(cls, "_lc_read", "all") + " · write=" + getattr(cls, "_lc_write", "all"))
        ttip = " — ".join([x for x in [cn, doc(), " ".join(rules)] if x])
        tips.append([title, ttip])
        rows = ""
        if sp.get("states") and not any(a.get("state") for a in sp["attrs"]):
            rows += row(ICON["fsm"] + " state", "the state")
        for a in sp["attrs"]:
            # DRY: a reference drawn as an association edge is not repeated as
            # an attribute row — the row only appears when the target class is
            # outside the diagram, so the reference is never silently lost.
            if a.get("ref") and (sel is None or a["ref"] in sel):
                continue
            text = _attr_icon(a) + " " + str(a["n"]).replace("_", " ")
            if a.get("req"):
                text += " *"
            dv = a.get("d")
            if not a.get("state") and dv not in (None, "", 0, 0.0, False) and not a.get("ref"):
                shown = str(dv).split(".")[-1] + "()" if str(dv).endswith(".now") else str(dv)
                text += " = " + (shown[:12] + "…" if len(shown) > 13 else shown)
            tip = [a["n"] + ": " + str(a.get("t", ""))]
            if a.get("req"):
                tip.append("required")
            if dv not in (None, "") and not a.get("state"):
                tip.append("default " + str(dv))
            if a.get("col"):
                tip.append("column " + a["col"])
            if a.get("ro"):
                tip.append("read-only")
            if a.get("hint"):
                tip.append(str(a["hint"]))
            rows += row(text, " · ".join(tip))
        # a property: its type's icon, then / (derived), then its name — on
        # the attributes' floor (Michel, 2026-11-01: "the / does the job")
        try:
            pt = getattr(js.window, "lcPropType", None)
            for n in _lc_props(cls):
                t = str(pt(cn, n) or "") if pt is not None else ""
                ico = _attr_icon({"t": t}) if t else "📦"
                rows += row(ico + " / " + n.replace("_", " "),
                            " — ".join([x for x in [n + ": " + (t or "any") + ", computed", doc(n)] if x]))
        except Exception:
            pass
        # 📏 THE RULES' FLOOR (Michel, 2026-12-06: "for the rule, make a separate
        # layer (vs attr and methods) with name only and make the details
        # visible just on hover, to avoid too much noise"): its own Rule
        # objects and @invariant methods, a name each; the path and the
        # sentence in the row's tooltip
        rl = ""
        base0 = cls.__bases__[0] if cls.__bases__ else None
        inh_r = getattr(base0, "_lc_rules", None) or {}
        own_r = getattr(cls, "_lc_rules", None) or {}
        for n in sorted(own_r):
            if n not in inh_r:
                r = own_r[n]
                rl += row(ICON["rule"] + " " + n.replace("_", " "),
                          " — ".join([x for x in [n + ": " + r.expr, r.said] if x]))
        inh_i = getattr(base0, "_lc_invs", None) or {}
        own_i = getattr(cls, "_lc_invs", None) or {}
        for n in sorted(own_i):
            if n not in inh_i:
                rl += row(ICON["rule"] + " " + n.replace("_", " "), n + "(), always — " + str(own_i[n]))
        meth = ""
        for e in sp["events"]:
            meth += row(ICON["event"] + " " + str(e).replace("_", " "), e)
        for m in sp["methods"]:
            lead = ICON["guard"] if m["pre"] else ICON["method"]   # ▹ guarded / ▸ plain
            line = lead + " " + str(m["n"]).replace("_", " ")
            if m["post"]:
                line += " " + ICON["trans"]                         # trailing ▹ = transition
            how = ""
            if m["post"]:
                how = (" / ".join(m["pre"]) if m["pre"] else "any state") + " → " + str(m["post"])
            meth += row(line, " — ".join([x for x in [m["n"] + "()", how, doc(m["n"])] if x]))
        _LC_DOT_TIPS[cn] = tips
        comps = [_dot_esc(title)]                   # only non-empty compartments
        if rows:
            comps.append(rows)
        if rl:
            comps.append(rl)
        if meth:
            comps.append(meth)
        return "  " + cn + ' [tooltip="' + ttip.replace('"', "'") + '", label="{' + "|".join(comps) + '}"]'

    @classmethod
    def _dot_states(cls):
        """Emit this class's state-machine cluster + transition edges (if any)."""
        sp = cls._spec
        states = sp.get("states", [])
        if not states:
            return []
        cn = cls.__name__
        def sid(s):
            return "st_" + cn + "_" + s
        # label = class icon + the State FIELD's name (mood) + 🎛️ — falls
        # back to "states" for legacy states= classes with no named field.
        # (no class name — the icon and the dashed tie identify the owner)
        _ic = _lc_dot_icon(cn, sp)
        ico = (_ic + " ") if _ic else ""
        sfn = None
        for a in sp["attrs"]:
            if a.get("state"):
                sfn = a["n"]
                break
        L = ["  subgraph cluster_states_" + cn + " {",
             '    label="' + ico + _disp(sfn or "states") + " " + ICON["fsm"] + '"; fontsize=10;',
             '    style="filled,rounded"; fillcolor="gray94"; color="gray85";'
             ' margin=12; nodesep=0.9;',
             '    node [fontname="Source Sans Pro, sans-serif", shape=record,'
             ' style="filled,rounded", fillcolor="white", color="gray",'
             ' fontsize=10, penwidth=0.3]',
             '    edge [style=solid, arrowhead=vee, penwidth=0.2,'
             ' arrowsize=0.7, fontsize=8]']
        # FROM ANY STATE (Michel, 2026-11-01: "If a method operates a transition
        # from every state (ex cancel), then the arrow should go from the
        # superstate and end in the final state"): @transition([], "canceled")
        # draws one arrow out of a dashed superstate holding every other state
        anys = [m for m in sp["methods"] if m["post"] and m["post"] in states
                and not [p for p in m["pre"] if p in states]]
        ends = [m["post"] for m in anys]
        inner = [s for s in states if s not in ends]
        dress = sp.get("sdress") or {}
        loops = {}
        for m in anys:
            loops.setdefault(m["post"], []).append(_disp(m["n"]))
        def node(i, s):
            d = dress.get(s) or {}
            name = ((d.get("icon") + " ") if d.get("icon") else "") + _disp(s)
            lbl = (ICON["init"] + " " + name) if i == 0 else name
            if s in loops:
                lbl += "\\n↺ " + ", ".join(loops[s])
            look = ""
            col = _lc_dot_color(d.get("color") or "")
            if col:
                look = ', fillcolor="' + col[0] + '", color="' + col[1] + '", penwidth=0.8'
            return sid(s) + ' [label="' + lbl + '"' + look + ']'
        if anys and inner:
            L.append("    subgraph cluster_super_" + cn + " {")
            L.append('      label=""; style="dashed,rounded"; color="gray60"; fillcolor="gray94"; margin=8;')
            for i, s in enumerate(states):
                if s in inner:
                    L.append("      " + node(i, s))
            L.append("    }")
        for i, s in enumerate(states):
            if not (anys and inner) or s not in inner:
                L.append("    " + node(i, s))
        L.append("  }")
        for m in sp["methods"]:
            if m["post"] and m["post"] in states:
                froms = [p for p in m["pre"] if p in states]
                tail = ""
                if not froms:
                    if not inner:
                        continue
                    froms = [inner[-1]]
                    tail = " ltail=cluster_super_" + cn + ","
                    # …and from the target itself (Michel, 2026-11-01: "cancel
                    # accepts also canceled"): the loop is written in the
                    # state's box (↺ cancel) — an orthogonal loop drew a frame
                for p in froms:
                    L.append("  " + sid(p) + " -> " + sid(m["post"])
                             + ' [' + tail + ' xlabel="' + _disp(m["n"])
                             + ((" [" + str(m.get("guard")).replace('"', "'") + "]") if m.get("guard") else "")
                             + '", fontsize=8,'
                             + (' color="#16a34a", fontcolor="#15803d", penwidth=1.6,' if _LC_TAKEN.get(cn + "." + m["n"])
                                else ' color="gray45", fontcolor="gray45",')
                             + ''
                             + ' minlen=2, constraint=false]')
        # tie the cluster below its class (dashed, no arrow); constraint keeps it
        # directly under the class node rather than floating off to the side.
        L.append("  " + sid(states[0]) + " -> " + cn
                 + ' [style=dashed, arrowhead=none, color="gray70"]')
        return L

    @classmethod
    def _dot_assoc(cls, sel=None):
        """Association edges — with rankdir=BT a plain owner->target edge points
        UP to the referenced class; open blue head, role as a headlabel there."""
        lines = []
        for a in cls._spec["assoc"]:
            if sel is None or a["target"] in sel:
                lbl = ("⦙ " if a.get("list") else "") + _disp(a["n"])
                # weight pulls the referenced class nearer; head inherits vee
                lines.append("  " + cls.__name__ + " -> " + a["target"]
                             + ' [color=blue, fontcolor=blue, weight=8,'
                             + ' labeldistance=2, headlabel="' + lbl
                             + '", fontsize=8]')
        return lines

    @classmethod
    def to_dot(cls, sel=None):
        """Dump THIS class's contribution: node + associations + state machine."""
        return "\n".join([cls._dot_node(sel)] + cls._dot_assoc(sel)
                         + cls._dot_states())


# ════════════════════════ Block — base of visible components ═════════════════

@component(icon="🧩",
           attrs=[{"n": "exists", "t": "bool"},
                  {"n": "visible", "t": "bool"},
                  {"n": "text", "t": "str"}],
           assoc=[{"n": "page", "target": "Page"}],
           methods=["click", "has_class", "confetti"])
class Block(Object):
    """🧩 A part of the page — every component is one, and takes these settings."""
    layout     = Attr(str, enum=["below", "beside", "behind", "wide", "float", "center"])  # where it stands: below, beside or behind the block above, the page's width, a floating panel, or centred — a beside row it starts is centred too
    beside     = Attr(bool)                    # the first spelling of layout="beside"
    resize     = Attr(bool, True)              # the reader may resize it: a grid's grip under it, a beside part's handle on its left
    shown_when = Attr(str, column="visible")   # an expression that shows or hides it — = to_call.count
    style      = Attr(str)                     # CSS on the block — kramdown's own attribute, applied by the page, read by no component

    def __bool__(self):
        return self._el is not None

    @property
    def saved_at(self):
        """When the learner last saved this part, on this page (0: never) —
        a document's 💾, a grid's save."""
        return _lc_did_at(self, "save")

    @property
    def page(self):
        """Every visible component can reach its page — and through it any
        other component by id (self.page.<data-lc-id>)."""
        return Page()

    @property
    def exists(self):
        return self._el is not None

    def has_class(self, name):
        return bool(self._el and self._el.classList.contains(name))

    def click(self):
        if self._el:
            self._el.click()
        return self

    def confetti(self):
        """Celebrate from this component — a burst the page chose to earn.
        Put it after the asserts of a final step: it only ever fires when
        everything above it survived."""
        if self._el is not None and getattr(js.window, "lcConfetti", None):
            js.window.lcConfetti(self._el)
        return self


# Author-defined domain classes inherit Object directly — everything is an
# Object. The field machinery (Attr/State storage, registries, _set) lives on
# Object itself; `Model` remains as a compatibility alias.
Model = Object


# ════════════════════════ data + leaf wrappers ══════════════════════════════

# THE KNOBS A LINE CAN WEAR ride the registry (Michel, 2026-10-20: "offer the right
# knobs in the right components"): data=True and attr=<the knob> — the pad's Ctrl+Space,
# the x-ray and tools/component_model.py read this one list; the include that reads
# the attribute stays the behaviour's home.
{% include dataset.py %}


{% include query.py %}

@component(icon="▮", attrs=[{"n": "value", "t": "float"}, {"n": "color", "t": "str"}])
class Bar(Object):
    @property
    def value(self):
        v = self._attr("data-value")
        return float(v) if v is not None else 0.0

    @property
    def color(self):
        return self._attr("fill") or "#0066cc"

    @color.setter
    def color(self, v):
        if self._el:
            self._el.setAttribute("fill", v or "#0066cc")


{% include datagrid.py %}


{% include chart.py %}


{% include feature.py %}


{% include button.py %}

{% include carousel.py %}


{% include cards.py %}


{% include dropdown.py %}


{% include folder.py %}


{% include grid.py %}


{% include map.py %}


{% include menu.py %}


{% include radio.py %}


{% include quiz.py %}


@component(icon="📚",
           attrs=[{"n": "title", "t": "str", "data": True, "d": ""},
                  {"n": "goal", "t": "str", "data": True, "d": ""},
                  {"n": "use_case", "t": "str", "data": True, "d": ""},
                  {"n": "key_concepts", "t": "list"},
                  {"n": "karma", "t": "int", "data": True, "d": 0}],
           assoc=[{"n": "prerequisites", "target": "KnowledgeNode", "list": True},
                  {"n": "next", "target": "KnowledgeNode", "list": True},
                  {"n": "quiz", "target": "Quiz", "list": True}],
           methods=["discover", "design", "specify", "master"],
           states=["locked", "discovering", "designing", "specifying", "mastered"])
class KnowledgeNode(Object):
    """A single learning topic, modelled as a stateful object.

    Encapsulates one BUILD-AI module: its from-the-future goal, the use-case
    slice it teaches, its key concepts and quiz, the karma it grants, and its
    place in the graph (prerequisites ←→ next). Its state machine *is* the
    teaching method — the three Aristotelian unities, walked in order:
    locked → discovering (place) → designing (action) → specifying (time) →
    mastered.
    """

    @transition(["locked"], "discovering")
    def discover(self):
        """Unity of place — meet the running thing as a user."""
        return self

    @transition(["discovering"], "designing")
    def design(self):
        """Unity of action — open the synchronised screen / model / code."""
        return self

    @transition(["designing"], "specifying")
    def specify(self):
        """Unity of time — reveal the specs that were there all along."""
        return self

    @transition(["specifying"], "mastered")
    def master(self):
        """Quiz passed, karma granted — the verified topic becomes a block."""
        return self


{% include tabs.py %}


class _Row(object):
    """The datagrid's selected row: grid.row.family reads a field,
    grid.row.met = "Fri" writes it into the dataset behind the grid."""
    def __init__(self, grid):
        object.__setattr__(self, "_grid", grid)

    def _door(self):
        g = self._grid
        door = getattr(g._el, "_lcRow", None) if g._el is not None else None
        if door is None:
            raise AssertionError("#" + str(g.id) + " has no rows yet")
        return door

    def __getattr__(self, name):
        if name.startswith("_"):
            raise AttributeError(name)
        cur = self._door().current()
        d = json.loads(str(js.JSON.stringify(cur))) if cur else {}
        return d.get(name)

    def __setattr__(self, name, value):
        if not self._door().set(name, value):
            raise AssertionError("#" + str(self._grid.id) + ": no selected row to write " + name + " into")


def weekday():
    """Today's weekday as the course's data writes it: Mon, Tue … Sun."""
    return ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"][int(js.Date.new().getDay())]


def clock():
    """The time now, as a person writes it: "16:05"."""
    d = js.Date.new()
    h, m = int(d.getHours()), int(d.getMinutes())
    return ("0" if h < 10 else "") + str(h) + ":" + ("0" if m < 10 else "") + str(m)


class _Attrs(object):
    """Attribute view over a dict — form.data.url returns that field's value
    (or None). Used by Form.data so handlers read self.page.<form>.data.<field>."""
    def __init__(self, d):
        self._d = d or {}

    def __getattr__(self, name):
        return self._d.get(name)


{% include form.py %}


@component(icon="🎞️", attrs=[{"n": "current", "t": "int"}],
           methods=["next", "prev", "goto"])
class Slides(Block):
    @property
    def current(self):
        v = self._attr("data-current")
        return int(v) if v is not None else 0

    def next(self):
        return self._tap(".lc-slide-next, [data-lc-next]")

    def prev(self):
        return self._tap(".lc-slide-prev, [data-lc-prev]")

    def goto(self, n):
        if self._el is not None:
            self._el.setAttribute("data-current", str(n))
        return self


{% include scrollable.py %}


{% include code.py %}


{% include agent.py %}

{% include recorder.py %}


{% include qr.py %}

{% include visits.py %}

{% include file.py %}


@component(icon="🔤")
class Text(Block):
    pass


class _Doctests:
    """What the block's 🧪 Test found, last time it was pressed: passed, failed,
    total — and green, which is what a page's proof asks (Michel, 2026-10-27:
    "the doctests could verify stuff, and the proof can verify the doctests
    are green")."""
    def __init__(self, tally):
        parts = str(tally or "").split("/")
        self.passed = int(parts[0]) if len(parts) == 2 and parts[0].isdigit() else 0
        self.total = int(parts[1]) if len(parts) == 2 and parts[1].isdigit() else 0
        self.failed = self.total - self.passed
        self.tested = bool(tally)

    @property
    def green(self):
        return self.tested and self.total > 0 and self.failed == 0

    def __repr__(self):
        return "Doctests(%d/%d)" % (self.passed, self.total) if self.tested else "Doctests(not run)"


{% include run.py %}


{% include runner.py %}


{% include import_.py %}


{% include prerequisite.py %}


{% include sitemap.py %}


{% include ship.py %}

{% include pytutor.py %}


{% include embed.py %}

{% include accordion.py %}


{% include scene3d.py %}


{% include avatar.py %}

{% include blocks.py %}

{% include repl.py %}


{% include video.py %}


{% include vitals.py %}


{% include mdpad.py %}

{% include stat.py %}


@component(icon="🧪",
           attrs=[{"n": "checked", "t": "int"}, {"n": "broken", "t": "int"},
                  {"n": "ok", "t": "bool"}])
class ModelCheck(Block):
    @property
    def checked(self):
        return int(self._attr("data-checked") or 0)

    @property
    def broken(self):
        return int(self._attr("data-broken") or 0)

    @property
    def ok(self):
        return self._attr("data-checked") is not None and self.broken == 0


{% include avatar_trigger.py %}

{% include persona.py %}


{% include retrospective.py %}


{% include business_model.py %}


{% include pitch.py %}


{% include impact_map.py %}


{% include event_flow.py %}


{% include database.py %}


{% include server.py %}


{% include crew.py %}


def _lc_agent_of(row):
    """An agent whose attribute values come from a row — data-driven: a crew's
    members are agents, their name, system, model… the columns of a csv."""
    a = Agent(None)
    a._row = row
    return a


{% include diagram.py %}


{% include model.py %}


{% include inspector.py %}


def _lc_named(expr):
    """The parts a formula names by id — a component on the page, or a
    dataset registered under that name. `form.field` names the form only."""
    out, seen, i, n = [], set(), 0, len(expr)
    ds = getattr(js.window, "lcDatasets", None)
    while i < n:
        ch = expr[i]
        if ch.isalpha() or ch == "_":
            j = i
            while j < n and (expr[j].isalpha() or expr[j].isdigit() or expr[j] == "_"):
                j += 1
            tok, after_dot = expr[i:j], i > 0 and expr[i - 1] == "."
            i = j
            if after_dot or tok in seen:
                continue
            seen.add(tok)
            el = js.window.document.querySelector("[data-lc-id='" + tok + "']")
            if el is not None:
                w = _wrap(el)
                if type(w) is not Block:
                    out.append(w)
            elif ds is not None and getattr(ds, tok, None) is not None:
                out.append(Dataset(tok))
        elif ch in "'\"":                      # a string literal names nothing
            j = expr.find(ch, i + 1)
            i = n if j < 0 else j + 1
        else:
            i += 1
    return out


@component(icon="🧮",
           attrs=[{"n": "formula", "t": "str"}, {"n": "value", "t": "str"}],
           assoc=[{"n": "reads", "target": "Block", "list": True}])
class Cell(Block):
    """An inline cell {= expr } — its formula, its value, and every part
    the formula reads (the x-ray draws one pipe each)."""
    @property
    def formula(self):
        return self._attr("data-expr") or ""

    @property
    def value(self):
        return self.text

    @property
    def reads(self):
        return _lc_named(self.formula)


# ════════════════════════ resolver ══════════════════════════════════════════

_WRAP = [
    ("lc-query", Query), ("lc-runner", Runner), ("lc-ship", Ship),
    ("lc-datagrid", Datagrid), ("lc-chart", Chart), ("lc-feature", Feature),
    ("lc-button", Button), ("button", Button), ("lc-carousel", Carousel),
    ("lc-cards", Cards), ("lc-dropdown", Dropdown), ("lc-folder", Folder),
    ("lc-grid", Grid), ("lc-map", Map), ("lc-menu", Menu),
    ("lc-radio-group", Radio), ("lc-quiz", Quiz), ("lc-tabs", Tabs),
    ("lc-form", Form), ("lc-slides", Slides), ("lc-scrollable", Scrollable),
    ("lc-code", Code), ("lc-agent", Agent), ("lc-recorder", Recorder),
    ("lc-qr", Qr), ("lc-visits", Visits), ("lc-file", File), ("lc-pyrun", Run), ("lc-pyrepl", Repl),
    ("lc-pytutor", Pytutor), ("lc-embed-page", EmbedPage),
    ("lc-embed", EmbedPage), ("lc-video", Video), ("lc-accordion", Accordion),
    ("lc-blocks", Blocks),
    ("lc-scene3d", Scene3d), ("lc-avatar-host", Avatar),
    ("lc-vitals", Vitals), ("lc-modelcheck", ModelCheck), ("lc-stat", Stat), ("lc-mdpad", Mdpad),
    ("lc-avatar-trigger", AvatarTrigger),
    ("lc-persona", Persona), ("lc-pitch", Pitch), ("lc-imap", ImpactMap), ("lc-retro", Retrospective), ("lc-bmc", BusinessModel),
    ("lc-event-flow", EventFlow), ("lc-inspector", Inspector),
    ("lc-model", Model), ("lc-cell", Cell),
    ("lc-database", Database), ("lc-server", Server), ("lc-crew", Crew),
]


def _wrap(el):
    if not el:
        return Block(None)
    c = str(el.getAttribute("class") or "")
    for token, cls in _WRAP:
        if token in c:
            return cls(el)
    return Block(el)


def _lcx_str(v):
    """Short display string for a live attribute value (used by the x-ray lens)."""
    if v is None:
        return ""
    if isinstance(v, bool):
        return "true" if v else "false"
    s = str(v)
    return s if len(s) <= 40 else s[:40] + "…"


def _lcx_target_id(tgt):
    """data-lc-id (or dataset id) of a resolved association target, else ""."""
    if tgt is None:
        return ""
    sid = getattr(tgt, "_id", None)   # id-backed wrappers (Dataset)
    if isinstance(sid, str) and sid:
        return sid
    el = getattr(tgt, "_el", None)
    if el is None:
        return ""
    if isinstance(el, str):
        return el
    try:
        return el.getAttribute("data-lc-id") or ""
    except Exception:
        return ""


def _lcx_dump(obj):
    """Live values (own + inherited), current state, and resolved association
    links (role → target id) for a wrapped object — shared by the lens calls."""
    cn = type(obj).__name__
    cur, seen, vals, roles, seen_role, evts = cn, set(), {}, [], set(), {}
    while cur and cur in _MODEL and cur not in seen:      # walk the base chain
        seen.add(cur)
        for a in _MODEL[cur]["attrs"]:
            if a["n"] not in vals:
                try:
                    vals[a["n"]] = _lcx_str(getattr(obj, a["n"]))
                except Exception:
                    vals[a["n"]] = ""
        for e in _MODEL[cur]["events"]:                   # live handler source
            if e not in evts:
                try:
                    evts[e] = obj._event_src(e)
                except Exception:
                    evts[e] = ""
        for a in _MODEL[cur]["assoc"]:
            if a["n"] not in seen_role:
                seen_role.add(a["n"])
                roles.append((a["n"], a["target"], a.get("list", False)))
        bs = _MODEL[cur]["bases"]
        cur = bs[0] if bs else None
    links = []
    for role, target, is_list in roles:
        try:
            v = getattr(obj, role)
        except Exception:
            v = None
        if is_list and isinstance(v, (list, tuple)):
            for it in v:                       # one pipe per item, its live class
                tid = _lcx_target_id(it)
                if tid:
                    links.append({"role": role, "target": type(it).__name__,
                                  "id": tid, "list": True})
            continue
        tid = _lcx_target_id(v)
        if tid:
            links.append({"role": role, "target": target, "id": tid, "list": is_list})
    sp = _MODEL.get(cn, {})
    return {"cls": cn, "vals": vals, "events": evts, "links": links,
            "state": (obj.state if (sp.get("states")
                      or getattr(type(obj), "_lc_statef", None) is not None) else "")}


def lcx_inspect():
    """Inspect the element marked [data-lcx-target] (the hovered widget)."""
    el = js.window.document.querySelector("[data-lcx-target]")
    if not el:
        return "{}"
    return json.dumps(_lcx_dump(_wrap(el)))


def lcx_target(cls_name, idv):
    """Inspect a connected object by class + id — element-backed (a widget on
    the page) or id-backed (a hidden Dataset). Lets the lens show the full
    inspector of associated objects, even invisible ones."""
    if cls_name == "Class":
        # the target IS a class — Class is a component type (inheriting
        # Object); its panel shows the declaration, docked like any other
        # page-invisible source (Michel, 2026-08-23)
        sp = _MODEL.get(idv)
        if not sp:
            return "{}"
        vals = {"name": idv,
                "attrs": " ".join(a["n"] for a in sp.get("attrs", [])),
                "states": " → ".join(sp.get("states", [])),
                "methods": " ".join(m["n"] for m in sp.get("methods", []))}
        return json.dumps({"cls": "Class", "vals": vals, "events": {},
                           "links": [], "state": ""})
    cls = _CLASSES.get(cls_name)
    if cls is None:
        return "{}"
    el = js.window.document.querySelector("[data-lc-id='" + idv + "']")
    obj = None
    if el is not None:
        w = _wrap(el)
        if type(w).__name__ == cls_name:
            obj = w
    if obj is None:
        try:
            obj = cls(idv)            # id-backed (e.g. Dataset(id))
        except Exception:
            obj = _wrap(el) if el is not None else None
    if obj is None:
        return "{}"
    return json.dumps(_lcx_dump(obj))


# every block a run reads by name — the data a proof stands on is whatever
# its steps touched, walked upstream to the block that saves it (feature.md)
_LC_TOUCHED = []
# THE PROOF TRACE (Michel, 2026-11-27: "when a proof/feature is executed, it
# will directly assess, query and interact with specific components — if we
# could … trace exactly which components are directly or indirectly touched,
# we would have that kind of web based specifically on the link with the
# proof"). One row per touch, in the order it happened: the step, a page part
# reached through self.page, or a function of the page's own classes that
# ran (the tracing build only), with the block it is written in and its line.
_LC_TRACE_ON = False
_LC_TRACE = []
_LC_TRACE_STEP = [""]
_LC_TRACE_STACK = []
_LC_TRACE_ATTRS = {}


def _lc_trace_attr(obj, name, mode):
    """an attribute of one of the page's own classes, read or written while a
    step runs — a Then that only reads still stands on what it reads (Michel,
    2026-11-27: "if we rename an attribute, the THEN section could be
    impacted … if that attribute was read")"""
    cls = type(obj).__name__
    at = _LC_TRACE_ATTRS.get(cls + "." + name) or _LC_TRACE_ATTRS.get("." + name) or ("", 0)
    _LC_TRACE.append({"step": _LC_TRACE_STEP[0], "kind": "attr", "what": cls + "." + name, "mode": mode,
                      "where": at[0], "line": at[1], "depth": len(_LC_TRACE_STACK)})


def _lc_trace_defs():
    """every def the page's own model blocks write: name → (block, Class.name, line)"""
    out = {}
    for mid in _LC_SRC:
        cls = ""
        for i, line in enumerate(_LC_SRC[mid].split("\n")):
            bare = line.lstrip()
            if line.startswith("class "):
                cls = bare[6:].split("(")[0].split(":")[0].strip()
                _LC_TRACE_ATTRS["class " + cls] = (mid, i + 1)
            elif line and not line[0] in " \t#" and not bare.startswith("def ") and not bare.startswith("@"):
                cls = ""
            if bare.startswith("def "):
                name = bare[4:].split("(")[0].strip()
                own = cls if line[0] in " \t" else ""
                out.setdefault(name, []).append((mid, (own + "." if own else "") + name, i + 1))
            elif cls and line and line[0] in " \t" and "=" in bare:
                # an attribute's own line: `distance = Attr(int)` — where a rename starts
                left, right = bare.split("=", 1)
                kind = right.strip().split("(")[0]
                if kind in ("Attr", "State", "Owner") and left.strip() and " " not in left.strip() and "." not in left.strip():
                    _LC_TRACE_ATTRS[cls + "." + left.strip()] = (mid, i + 1)
                    _LC_TRACE_ATTRS.setdefault("." + left.strip(), (mid, i + 1))
    return out


@component(icon="📄", attrs=[{"n": "id", "t": "str"}], methods=["feature", "features"])
class Page(Object):
    @property
    def id(self):
        path = str(js.window.location.pathname or "")
        name = path.rsplit("/", 1)[-1] or "index"
        if name.endswith(".html"):
            name = name[:-5]
        return name or "index"

    def __getattr__(self, name):
        if name.startswith("_"):
            raise AttributeError(name)
        _LC_TOUCHED.append(name)
        if _LC_TRACE_ON:
            _LC_TRACE.append({"step": _LC_TRACE_STEP[0], "kind": "part", "what": name, "where": "", "line": 0, "depth": 0})
        # a server or a remote model imported with a link: self.page.demo.traffic, self.page.m.Tally
        if name in _LC_REMOTE:
            return _LC_REMOTE[name]
        el = js.window.document.querySelector("[data-lc-id='" + name + "']")
        if el:
            return _wrap(el)
        ds = getattr(js.window, "lcDatasets", None)
        if ds and getattr(ds, name, None) is not None:
            return Dataset(name)
        # cross-page persisted state: Page().<node>.<component>.<field>
        st = _store_tree()
        if name in st and isinstance(st[name], dict):
            return _StoreScope(st[name])
        # AN #id IS THE AUTHOR'S NAME FOR A THING, component or not. Only
        # upgraded components carry data-lc-id, so a plain `{: .block #tally }`
        # — a list, a paragraph — was unreachable from a check even though the
        # author had named it (2026-08-06, writing module 02 page 3: the three
        # counted lines are prose, and the check has to read them). Last
        # resort, so nothing above changes meaning.
        plain = js.window.document.getElementById(name)
        if plain:
            return Block(plain)
        raise AttributeError("no component or #id='" + name + "' on this page")

    def feature(self, n=0):
        return Feature.nth(n)

    def features(self):
        return Feature._all(".lc-feature")


def this_year():
    """The year on the reader's own clock — so a story can ask for a date
    from the future without any js in the page. 0 when the clock is
    unreadable, which no honest year ever is."""
    try:
        s = str(js.window.Date())
    except Exception:
        return 0
    for w in s.replace(",", " ").split():
        if len(w) == 4 and w.isdigit():
            return int(w)
    return 0


# ════════════════════════ inspector widget bridge ════════════════════════════
# A {: .inspector } block binds Model instances to a DOM card. Python owns the
# truth: every field write / transition pushes a fresh schema to the JS
# renderer, so widget, REPL and buttons all stay in sync.

def _lc_classic_reg(meta_json):
    """A CLASSIC class (Michel, 2026-11-06: "make it kiss … not with Attr …
    without @transitions — just a self.state = 'placed' in init, then an
    assert in the first line of constrained methods and a self.state = 'paid'
    at the end of that method"): the page reads those lines (classicMeta, on
    the js side), and the class is drawn and carded like a model."""
    for m in json.loads(meta_json):
        cls = globals().get(m["n"])
        if not isinstance(cls, type) or getattr(cls, "_lc_fields", None) is not None:
            continue
        cls._lc_classic = m
        sf = m.get("sf") or ""
        attrs = []
        for a in m["attrs"]:
            st = a["n"] == sf
            d = {"n": a["n"], "t": "fsm" if st else a["t"], "d": a.get("d"), "ro": st,
                 "unit": "", "hint": "", "secret": False, "field": True, "state": st}
            if st:
                d["enum"] = list(m["states"])
            attrs.append(d)
        # an attribute typed by a class (beverage: Beverage) is an association:
        # "an order has an attribute beverage" — the arrow of the board
        assoc = [{"n": a["n"], "target": a["t"]} for a in m["attrs"]
                 if a["t"][:1].isupper() and a["t"] not in ("Any",)]
        attrs = [a for a in attrs if not (a["t"][:1].isupper())]
        spec = {"icon": m.get("icon", ""), "bases": list(m.get("bases") or []),
                "attrs": attrs, "assoc": assoc, "events": [],
                "methods": [{"n": x["n"], "pre": list(x["pre"]), "post": x["post"]} for x in m["methods"]],
                "states": list(m["states"]) if sf else [], "sdress": {}}
        cls._spec = spec
        _MODEL[m["n"]] = spec
        _CLASSES[m["n"]] = cls
        for k in ("_dot_node", "_dot_assoc", "_dot_states"):
            setattr(cls, k, Object.__dict__[k])


def _lc_classic_schema(obj, m):
    """A classic object's card: what its __init__ (and its methods) set on
    it, the state as chips, the methods as buttons — live when the first-line
    assert allows them, grey when it does not."""
    sf = m.get("sf") or ""
    names = [a["n"] for a in m["attrs"]]
    for k in list(obj.__dict__.keys()):
        if not k.startswith("_") and k not in names:
            names.append(k)
    fields, stf = [], []
    for k in names:
        if not hasattr(obj, k):
            continue
        v = getattr(obj, k)
        if k == sf:
            stf.append({"n": k, "t": "fsm", "v": v, "ro": True, "state": True,
                        "enum": list(m["states"]), "field": True, "hint": "", "unit": ""})
            continue
        t = ("bool" if isinstance(v, bool) else "int" if isinstance(v, int)
             else "float" if isinstance(v, float) else "str" if isinstance(v, str)
             else "list" if isinstance(v, list) else "any")
        plain = t in ("bool", "int", "float", "str")
        fields.append({"n": k, "t": t, "v": v if plain else (_lc_name_of(v) or str(v)),
                       "ro": not plain, "state": False, "field": True, "hint": "", "unit": ""})
    cur = getattr(obj, sf, None) if sf else None
    meths = [{"n": x["n"], "pre": list(x["pre"]), "post": x["post"], "doc": x.get("doc", ""),
              "enabled": (not x["pre"]) or (cur in x["pre"])} for x in m["methods"] if not x.get("hidden")]
    return {"cls": type(obj).__name__, "icon": m.get("icon", ""), "doc": m.get("doc", ""),
            "fields": fields + stf, "methods": meths}


def _lc_inspect_schema(obj):
    cls = type(obj)
    if getattr(cls, "_lc_fields", None) is None and getattr(cls, "_lc_classic", None) is not None:
        return _lc_classic_schema(obj, cls._lc_classic)
    sp = getattr(cls, "_spec", None) or {}
    fields = []
    for f in cls._lc_fields:
        d = f._spec_dict()
        v = obj._v.get(f.n, f.d)
        if f.ref:
            # value = the referenced instance's name; options = every live,
            # type-compatible instance (subclasses included — polymorphism)
            d["v"] = _lc_ref_label(f, v)
            d["options"] = [_lc_name_of(o) for o in _LC_OBJS
                            if o is not obj and _lc_isa(o, f.t) and _lc_name_of(o)]
        else:
            d["v"] = _lc_cell(f, v)
        fields.append(d)
    # the state axis is special — it carries the state, so it closes the card
    fields = ([f for f in fields if not f.get("state")]
              + [f for f in fields if f.get("state")])
    meths = []
    tmeta = cls._lc_tmeta or {}

    def _doc1(n):
        # the verb's own first docstring line rides to the button as its
        # tooltip — "Reads X. Writes Y." — so what a press touches is said
        # where it is pressed, and can never drift from the spec (Michel,
        # 2026-09-04: "tooltips … to explicit if it's read or write")
        try:
            d = getattr(getattr(cls, n), "__doc__", "") or ""
        except Exception:
            d = ""
        return str(d).strip().split("\n")[0].strip()

    for n in sorted(tmeta, key=lambda k: tmeta[k][3]):
        pre, post, sfn, _o = tmeta[n]
        cur = obj._v.get(sfn) if sfn else None
        meths.append({"n": n, "pre": pre, "post": post, "doc": _doc1(n),
                      "enabled": (not pre) or (cur in pre)})
    for n in _lc_verbs(cls):
        if n not in tmeta:
            meths.append({"n": n, "pre": [], "post": None, "doc": _doc1(n),
                          "enabled": True})
    return {"cls": cls.__name__, "icon": sp.get("icon", ""),
            "doc": str(getattr(cls, "__doc__", "") or ""),
            "fields": fields, "methods": meths}


def _lc_inspect_push(elid, err=""):
    pairs = _LC_INSPECT.get(elid) or []
    cards = []
    for name, inst in pairs:
        d = _lc_inspect_schema(inst)
        d["name"] = name
        cards.append(d)
    fn = getattr(js.window, "_lcInspectorRender", None)
    if fn is not None:
        fn(elid, json.dumps({"cards": cards, "error": err}))


def _lc_props(cls):
    """The class's computed columns: the @property methods its source (and
    its bases') declares, in the order written — never the engine's own
    properties (id, state, text…), which no page wrote."""
    fn = getattr(js.window, "lcPropsOf", None)
    if fn is None:
        return []
    arr = fn(cls.__name__)
    out = []
    for i in range(int(arr.length)):
        n = str(arr[i])
        try:
            if isinstance(getattr(cls, n), property):
                out.append(n)
        except Exception:
            pass
    return out


def _lc_prop_value(o, n):
    try:
        v = getattr(o, n)
    except Exception:
        return ""
    if v is None or isinstance(v, (int, float, str, bool)):
        return v
    return _lc_name_of(v) or str(v)


def _lc_rows_of(cls):
    """The class's collection as rows — NAMED instances only, so a feature's
    throwaway objects never pollute the roster. One column per Attr (state
    fields included), plus obj = the instance's bound name."""
    rows = []
    for o in _LC_OBJS:
        if isinstance(o, cls):
            nm = _lc_name_of(o)
            if not nm:
                continue
            row = _ODict()
            row["obj"] = nm
            fields = cls._lc_fields
            if type(o) is not cls:
                row["_kind"] = type(o).__name__   # a subclass rides in its parent's list,
                fields = getattr(type(o), "_lc_fields", None) or fields   # with its own fields too
            for f in fields:
                v = o._v.get(f.n)
                row[f.n] = (_lc_ref_label(f, v) or "?") if f.ref and v is not None else _lc_cell(f, v)
            for n in _lc_props(type(o)):
                if n not in row:
                    row[n] = _lc_prop_value(o, n)
            if "owner" not in row and _lc_isdb(getattr(cls, "_lc_source", None) or ""):
                row["owner"] = o.owner       # hidden; owner: str = Attr(str, column="_owner") shows it
            # the verbs whose guard fails for this reader, with their rule: the
            # card and the row's ⋯ grey them (Michel, 2026-12-02, "go guards")
            gs = getattr(type(o), "_lc_guards", None) or {}
            if gs:
                off = {}
                for gn in gs:
                    try:
                        held = _lc_guard_ok(o, gs[gn])
                    except Exception:
                        held = False
                    if not held:
                        off[gn] = _GUARD_SAID.get(gs[gn], gs[gn])
                row["_off"] = off
            rows.append(row)
    return rows


def _lc_publish_class(cls):
    """SSOT projection: the dataset bus carries the class's live collection
    under the class name, so every dataset consumer — grids, charts, forms —
    works on models with zero column declarations (Michel, 2026-08-22).
    A class that WEARS a dataset (source=) writes its objects back into the
    list's own rows first, so the list and the class are one set of rows
    and every consumer of either recounts (Michel, 2026-10-15)."""
    fn = getattr(js.window, "lcSetDataset", None)
    if fn is None or not getattr(cls, "_lc_fields", None):
        return
    src = getattr(cls, "_lc_source", None)
    if src:
        arr = getattr(js.window.lcDatasets, src, None)
        if arr is not None:
            db = _lc_isdb(src)
            for o in _LC_OBJS:
                if isinstance(o, cls) and getattr(o, "_js", None) is not None:
                    for f in cls._lc_fields:
                        v = o._v.get(f.n, f.d)
                        fc = getattr(f, "col", None)
                        if fc and fc.startswith("_"):
                            continue      # the table's own note (_owner…): read, never written back
                        if fc:
                            setattr(o._js, fc, _lc_cell(f, v))   # column="…": written under the table's name
                            continue
                        if f.n == "id" and db:
                            # the table gives the id; a new object has none — never a
                            # default (Michel, 2026-10-17: a new Sprint got id 0, read
                            # as saved, never sent, gone on refresh)
                            setattr(o._js, "id", o._v.get("id"))
                            continue
                        if f.ref and not _lc_part_type(f.t):
                            # the table keeps the id; an id not yet resolved stays as read —
                            # a list's row too; a target with no id keeps its name
                            if v is not None and hasattr(v, "_v"):
                                val = v._v.get("id")
                                if (val is None or val == "") and not db:
                                    val = _lc_name_of(v)
                            else:
                                val = (getattr(o, "_lc_raw", None) or {}).get(f.n)
                            setattr(o._js, f.n, "" if val is None else val)
                            continue
                        setattr(o._js, f.n, _lc_ref_label(f, v) if f.ref and v is not None else _lc_cell(f, v))
                    if db:
                        # which subclass this row is; the base class writes none — but a
                        # name no class answers to stays as read, for the author's 🧹
                        base = _LC_SOURCED.get(src, "")
                        if type(o).__name__ != base:
                            setattr(o._js, "_sub", type(o).__name__)
                        else:
                            cur = getattr(o._js, "_sub", None)
                            known = [c.__name__ for c in _lc_subs(type(o))] + [getattr(c, "was", None) for c in _lc_subs(type(o))]
                            if not cur or str(cur) in known:
                                setattr(o._js, "_sub", "")
            # the bus listener that adopts rows must not re-adopt our own write
            js.window._lcModelWriting = 1
            try:
                fn(src, arr)
            finally:
                js.window._lcModelWriting = 0
    _lc_model_spec_push(cls)
    rows = _lc_rows_of(cls)
    if rows or src:
        fn(cls.__name__, js.window.JSON.parse(json.dumps(rows)))
    # a subclass's object lives in its parent's list: the parent's grid recounts
    owner = globals().get(_LC_SOURCED.get(src, "")) if src else None
    if isinstance(owner, type) and owner is not cls and issubclass(cls, owner):
        _lc_publish_class(owner)


def _lc_subs(cls):
    """The page's subclasses of cls, harvested — ➕ New offers each one
    (Michel, 2026-10-16)."""
    out = []
    for k, v in list(globals().items()):
        if k.startswith("_") or not isinstance(v, type) or v is cls:
            continue
        try:
            if not issubclass(v, cls):
                continue
        except Exception:
            continue
        if getattr(v, "_lc_harvested_for", None) is not v:
            component(icon="📦")(v)
        out.append(v)
    out.sort(key=lambda c: c.__name__)
    return out


def _lc_model_spec_push(cls, subs=True):
    """What a grid needs to dress a class's rows: the fields with their type
    and lock, the state axis and its transitions, the plain verbs, and the
    subclasses ➕ New may make."""
    if getattr(js.window, "lcModels", None) is None:
        js.window.lcModels = js.window.JSON.parse("{}")
    kids = _lc_subs(cls) if subs else []
    for k in kids:
        _lc_model_spec_push(k, False)
    statef = getattr(cls, "_lc_statef", None)
    tmeta = getattr(cls, "_lc_tmeta", {}) or {}
    fields = {}
    fmap0 = set(f.n for f in cls._lc_fields)
    for f in cls._lc_fields:
        dbid = f.n == "id" and bool(getattr(f, "src", False))   # the table's own id: kept, never shown
        fields[f.n] = {"t": f.t, "enum": f.enum, "dress": dict(getattr(f, "dress", None) or {}) if not f.is_state else {}, "ro": f.ro or dbid, "state": f.is_state,
                       "src": bool(getattr(f, "src", False)), "hidden": dbid or bool(getattr(f, "hidden", False)),
                       "ref": f.t if f.ref else None, "was": getattr(f, "was", None),
                       "part": bool(f.ref and _lc_part_type(f.t)),
                       "req": bool(getattr(f, "required", False)),
                       "col": getattr(f, "col", None),
                       "lines": getattr(f, "lines", 0) or 0,
                       # its place in the class as written — the card's order
                       # (a list's own columns carry none: the file placed them)
                       "ord": None if getattr(f, "src", False) else getattr(f, "_ord", None),
                       # a plain default travels (a door gives it to a new row);
                       # a function (datetime.now) runs on the server page only
                       "d": f.d if isinstance(f.d, (str, int, float, bool)) and not f.is_state else None}
    # A COMPUTED COLUMN (Michel, 2026-10-17: "add an example of a computed
    # column — @property?"): each property is a read-only column, worked out
    # from the object, never stored
    # — and one with a setter is edited through it (Michel, 2026-10-17:
    # "go setter"): the setter writes the real attributes, those are saved
    props = _lc_props(cls)
    for n in props:
        if n not in fields:
            hs = getattr(js.window, "lcHasSetter", None)
            ro = not (hs is not None and bool(hs(cls.__name__, n)))
            bs = getattr(js.window, "lcBadSetter", None)
            bad = str(bs(cls.__name__, n) or "") if (ro and bs is not None) else ""
            if bad and (cls.__name__, n, bad) not in _LC_SETTER_SAID:
                # @who.setter over def setwho: who stays read-only — said once, plainly
                _LC_SETTER_SAID.append((cls.__name__, n, bad))
                _lc_say(cls.__name__, "⚠️ " + n + " stays read-only: its setter is named " + bad
                        + " — under @" + n + ".setter write def " + n + "(self, value):")
            fields[n] = {"t": "str", "enum": None, "ro": ro, "state": False, "src": False,
                         "hidden": False, "ref": None, "was": None, "computed": True}
    # who made the row (the table's _owner): a hidden column unless the class
    # declares owner: str = Attr(str, column="_owner") (Michel, 2026-11-01)
    if "owner" not in fields and _lc_isdb(getattr(cls, "_lc_source", None) or ""):
        fields["owner"] = {"t": "str", "enum": None, "ro": True, "state": False, "src": False,
                           "hidden": True, "ref": None, "was": None, "computed": True, "owner": True}
    trans = {}
    for n in sorted(tmeta, key=lambda k: tmeta[k][3]):
        pre, post, sfn, _o = tmeta[n]
        trans[n] = {"pre": list(pre), "post": post}
        _g = (getattr(cls, "_lc_guards", None) or {}).get(n)
        if _g:
            trans[n]["guard"] = _g
    verbs = [n for n in _lc_verbs(cls) if n not in tmeta]
    spec = {"fields": fields, "state": statef.n if statef else None,
            "states": list(statef.enum) if statef else [], "transitions": trans,
            "sdress": dict(getattr(statef, "dress", None) or {}) if statef else {},
            "verbs": verbs, "src": getattr(cls, "_lc_source", None) or "",
            # MicroPython's dict keeps no order: the transitions as declared
            "torder": [n for n in sorted(tmeta, key=lambda k: tmeta[k][3])],
            # the class's declared rules, in words (rules(), the diagram, a prover)
            "invariants": dict(getattr(cls, "_lc_invs", None) or {}),
            # its Rule objects, the tree included: a grid's pick list keeps the
            # choices that hold it (dataset.md, lcRuleOk)
            "rules": [getattr(cls, "_lc_rules")[k]._spec() for k in sorted(getattr(cls, "_lc_rules", None) or {})],
            "read": getattr(cls, "_lc_read", "all"), "write": getattr(cls, "_lc_write", "all"),
            "was": getattr(cls, "was", None) if isinstance(getattr(cls, "was", None), str) else None,
            "subs": [k.__name__ for k in kids], "order": [f.n for f in cls._lc_fields] + [n for n in props if n not in fmap0]}
    setattr(js.window.lcModels, cls.__name__, js.window.JSON.parse(json.dumps(spec)))


# ── a class is a dataset (Michel, 2026-10-15) ────────────────────────────────
# class Family(Object, source="reservations"): the list's rows become Family
# objects, its columns Family's fields, nothing redeclared; the class adds the
# state and the verbs. The runner rewrites the class line (MicroPython takes no
# keyword there) and calls _lc_source_bind after the body.

def _lc_row_mark(row, nm=None):
    """The object's name on its js row — a non-enumerable property, so no
    grid ever shows it as a column."""
    if nm is None:
        v = getattr(row, "_lcObj", None)
        return str(v) if v else ""
    js.window.Object.defineProperty(row, "_lcObj",
        js.window.JSON.parse(json.dumps({"value": nm, "configurable": True})))
    return nm


def _lc_source_fields(cls, row0, src):
    """Columns the class does not declare become its fields, typed by the
    first row — the source brings what it knows. Declared fields keep their
    column's place; the list's order is the class's order. A column whose
    name starts with "_" is the source's own note (a database's stamp): it
    never becomes a field."""
    keys = js.window.Object.keys(row0)
    order = [str(keys[i]) for i in range(int(keys.length))]
    fmap = cls._lc_fmap
    for c in order:
        if c == "obj" or c == "⚠️" or c in fmap or c.startswith("_"):
            continue
        v = getattr(row0, c, None)
        t = "bool" if isinstance(v, bool) else ("int" if isinstance(v, int)
            else "float" if isinstance(v, float) else "str")
        f = Attr(t, None, hint="a column of " + src)
        f.n = c
        f.src = True
        setattr(cls, c, _lc_field_prop(f))
        cls._lc_fields.append(f)
        fmap[c] = f
        d = f._spec_dict()
        d["src"] = True
        cls._spec["attrs"].append(d)
    # a database hands its columns back alphabetically: there the class's
    # own order wins, the table's extra columns after (Michel, 2026-10-17)
    isdb = getattr(js.window, "lcIsDb", None)
    if isdb is not None and bool(isdb(src)):
        cls._lc_fields = ([f for f in cls._lc_fields if not getattr(f, "src", False)]
                          + [fmap[c] for c in order if c in fmap and getattr(fmap[c], "src", False)])
        # a column no attribute declares (a deleted or renamed one) is kept by
        # the table and shown by no grid (register P5); 🧹 offers to drop it
        for f in cls._lc_fields:
            if getattr(f, "src", False) and f.n != "id":
                f.hidden = True
        return
    cls._lc_fields = ([fmap[c] for c in order if c in fmap]
                      + [f for f in cls._lc_fields if f.n not in order])
    # THE LIST'S COLUMNS ARE INHERITED (Michel, 2026-12-27, Build AI module 6: "if i
    # add a company … Family shows no value … the form show no inherited fields"): a
    # subclass took its copy of the fields before the list arrived, so its card
    # missed them and a value typed in its row was dropped
    for k in _lc_subs(cls):
        own = getattr(k, "_lc_fmap", None)
        if own is None or own is fmap or getattr(k, "_lc_harvested_for", None) is not k:
            continue          # not looked at yet: it will take them with the rest
        new = [f for f in cls._lc_fields if f.n not in own]
        if new:
            for f in new:
                own[f.n] = f
            k._lc_fields = [own[f.n] for f in cls._lc_fields] + [f for f in k._lc_fields if f.n not in fmap]
            _lc_model_spec_push(k)


def _lc_forget(o):
    cls = type(o)
    while o in _LC_OBJS:
        _LC_OBJS.remove(o)
    _LC_IDX_VER[0] += 1
    g = globals()
    for k in list(g):
        if g[k] is o and not k.startswith("_"):
            del g[k]
    for elid, pairs in list(_LC_INSPECT.items()):
        _LC_INSPECT[elid] = [(n, i) for n, i in pairs if i is not o]
    row = getattr(o, "_js", None)
    src = getattr(cls, "_lc_source", None)
    if row is not None and src:
        arr = getattr(js.window.lcDatasets, src, None)
        nm = _lc_row_mark(row)
        if arr is not None and nm:
            for i in range(int(arr.length)):
                if _lc_row_mark(arr[i]) == nm:
                    arr.splice(i, 1)
                    break
        o._js = None


def _lc_forget_class(name):
    """A class whose block left the page (renamed, deleted, retyped): gone
    from the registries, the globals, the bus and the diagrams — a renamed
    Company left a ghost per keystroke (Michel, 2026-10-16)."""
    cls = globals().get(name)
    for reg in (_MODEL, _CLASSES):
        if name in reg:
            del reg[name]
    if isinstance(cls, type):
        for o in list(_LC_OBJS):
            if type(o) is cls:
                _lc_forget(o)
        for src in list(_LC_SOURCED):
            if _LC_SOURCED[src] == name:
                del _LC_SOURCED[src]
        if globals().get(name) is cls:
            del globals()[name]
    for k in list(_LC_DECL):
        _LC_DECL[k] = [n for n in _LC_DECL[k] if n != name]
    w = js.window
    if getattr(w, "lcModels", None) is not None and getattr(w.lcModels, name, None) is not None:
        js.Reflect.deleteProperty(w.lcModels, name)
    if getattr(w.lcDatasets, name, None) is not None:
        js.Reflect.deleteProperty(w.lcDatasets, name)


_LC_RULE_WORDS = ("all", "signed_in", "own")


def _lc_rules(cls_name, read, write):
    """class Item(Object, read="all", write="own"): who reads and who writes
    the class's rows through a door (lc-door) — all · signed_in · own. The
    page itself (its author) is never held by them."""
    cls = globals().get(cls_name)
    if not isinstance(cls, type):
        return
    for k, v in (("read", read), ("write", write)):
        if v and v not in _LC_RULE_WORDS:
            raise ValueError(cls_name + ": " + k + "=\"" + v + "\" — one of all, signed_in, own")
        if v:
            setattr(cls, "_lc_" + k, v)
    if getattr(cls, "_lc_fields", None):
        _lc_model_spec_push(cls)


def _lc_source_bind(cls_name, src):
    cls = globals().get(cls_name)
    if not isinstance(cls, type):
        raise NameError(cls_name + " is not a class on this page")
    if getattr(cls, "_lc_harvested_for", None) is not cls:
        component(icon="📦")(cls)
    cls._lc_source = src
    cls._lc_seq = getattr(cls, "_lc_seq", 0)
    _LC_SOURCED[src] = cls_name
    # the class says what it is before its rows arrive: a table that waits
    # for the class's attributes (to make its columns) must not wait for rows
    _lc_model_spec_push(cls)
    _lc_source_sync(src)


def _lc_isdb(src):
    fn = getattr(js.window, "lcIsDb", None)
    return fn is not None and bool(fn(src))


def _lc_ref_by_id(tname, v):
    """A REFERENCE ON A DATABASE (Michel, 2026-10-17: a walk's dog, picked
    from the shelter's dogs): the table keeps the dog's id; the object holds
    the dog itself."""
    rc = globals().get(tname)
    if not isinstance(rc, type) or v is None or v == "":
        return None
    # THE LINK INDEX (Michel, 2026-12-02, "go link index"): the page's objects
    # filed by class and id, in memory only, rebuilt when an object is born or
    # forgotten; a hit is checked against the object itself, a miss with no
    # rebuild scans as before — the index can be slow, never wrong
    key = str(v)
    ver = _LC_IDX_VER[0]
    if _LC_IDX[0] != ver:
        idx = {}
        for o in _LC_OBJS:
            oid = o._v.get("id")
            if oid is not None and oid != "":
                idx.setdefault(str(oid), []).append(o)
        _LC_IDX[0], _LC_IDX[1] = ver, idx
        rebuilt = True
    else:
        rebuilt = False
    for o in _LC_IDX[1].get(key, ()):
        if isinstance(o, rc) and str(o._v.get("id")) == key:
            return o
    if rebuilt:
        return None
    for o in _LC_OBJS:
        if isinstance(o, rc) and str(o._v.get("id")) == key:
            return o
    return None


_LC_RESYNC = [False]


def _lc_source_sync(src):
    """The list moved (arrived, a bare edit, a new row): wrap the rows that
    have no object yet, refresh the ones that do, forget the ones that went.
    A raw cell wins over the type here — the bare list has no manners."""
    cls_name = _LC_SOURCED.get(src)
    cls = globals().get(cls_name) if cls_name else None
    if cls is None:
        return
    arr = getattr(js.window.lcDatasets, src, None)
    if arr is None:
        return
    n = int(arr.length)
    if n:
        _lc_source_fields(cls, arr[0], src)
    db = _lc_isdb(src)
    g = globals()
    kept = []
    # a table read again hands back new rows: the same id keeps its object —
    # its name, and the grid's selection (Michel, 2026-10-18: after run() the
    # grid went back to the first walk)
    by_id = {}
    if db:
        for o in _LC_OBJS:
            oid = o._v.get("id") if isinstance(o, cls) else None
            if oid is not None and str(oid) != "":
                by_id[str(oid)] = o
    for i in range(n):
        row = arr[i]
        if getattr(row, "⚠️", None) is not None:
            continue          # a list that failed to load says why; it is not an object
        nm = _lc_row_mark(row)
        inst = g.get(nm) if nm else None
        if inst is None and db:
            rid = getattr(row, "id", None)
            old = by_id.get(str(rid)) if rid is not None else None
            onm = _lc_name_of(old) if old is not None else ""
            if onm:
                inst, nm = old, onm
                _lc_row_mark(row, nm)
        # a row's _sub names its subclass (empty for the base class) — or a former name (was = "Run")
        k = cls
        kn = getattr(row, "_sub", None) if db else None
        if kn:
            kn = str(kn)
            k2 = g.get(kn)
            if not (isinstance(k2, type) and issubclass(k2, cls)):
                k2 = None
                for sc in _lc_subs(cls):
                    if getattr(sc, "was", None) == kn:
                        k2 = sc
            if k2 is not None:
                k = k2
        if inst is None or type(inst) is not k:
            inst = k()
            cls._lc_seq += 1
            nm = cls_name.lower() + "_" + str(cls._lc_seq)
            _lc_row_mark(row, nm)
            g[nm] = inst
        inst._js = row
        if db:
            # who made the row: the microserver stamps it, the page only reads it
            inst._lc_owner = str(getattr(row, "_owner", "") or "")
        # a subclass's row reads its own attributes too (a Sprint's laps) — on
        # top of the base class's, which hold the table's id
        # …and what the subclass declares wins over a column the base only
        # read from the table, typed by guess (Michel, 2026-10-18: laps read as
        # text from rows where it was empty — run() added 1 to a str)
        fl = list(cls._lc_fields)
        for f in (getattr(k, "_lc_fields", None) or []):
            at = [i for i, b in enumerate(fl) if b.n == f.n]
            if not at:
                fl.append(f)
            elif getattr(fl[at[0]], "src", False) and not getattr(f, "src", False):
                fl[at[0]] = f
        for f in fl:
            v = getattr(row, getattr(f, "col", None) or f.n, None)   # column="…": the table's own name
            if v is None:
                continue
            if f.ref and not _lc_part_type(f.t):
                # the table holds the id; an id whose object is not read yet waits.
                # A YAML or CSV list too (Michel, 2026-12-02, the CRM: "why the class
                # diagram has no associations" — company = Attr("Company") over
                # prospects.yml was wiped to empty): by id first, then by the
                # object's name, the way a list saved by an older page wrote it
                ref = _lc_ref_by_id(f.t, v)
                if ref is None and not db and isinstance(v, str):
                    by_name = globals().get(v)
                    ref = by_name if by_name is not None and _lc_isa(by_name, f.t) else None
                inst._v[f.n] = ref
                raw = getattr(inst, "_lc_raw", None)
                if raw is None:
                    raw = inst._lc_raw = {}
                raw[f.n] = None if ref is not None else v
                continue
            if v == "" and f.t in ("int", "float", "bool"):
                # a blank number is the attribute's default, never "" (Michel,
                # 2026-10-18: laps read "" from a column made while it was str)
                inst._v[f.n] = f.d
                continue
            try:
                inst._v[f.n] = f._coerce(v)
            except Exception:
                inst._v[f.n] = v
        kept.append(inst)
    _LC_GEN[0] += 1
    kept_ids = set(id(k) for k in kept)      # one step per object, not a scan of the kept (670² on the CRM)
    for o in list(_LC_OBJS):
        if isinstance(o, cls) and getattr(o, "_js", None) is not None and id(o) not in kept_ids:
            _lc_forget(o)
    _lc_publish_class(cls)
    # the classes that point here find their objects now (dogs read after walks)
    if not _LC_RESYNC[0]:
        _LC_RESYNC[0] = True
        try:
            for s2, cn in list(_LC_SOURCED.items()):
                c2 = globals().get(cn)
                if s2 != src and isinstance(c2, type):
                    rf = [f for f in c2._lc_fields if f.ref and f.t == cls_name]
                    if rf:
                        _lc_relink(c2, rf, _lc_isdb(s2))
            # A CLASS WITH COMPUTED COLUMNS IS DRAWN AGAIN when any list moves: its
            # @property may read any of them (Michel, 2026-12-02, the CRM on his
            # iPhone: ratings.yml landed after the companies, every score stayed 0,
            # "not screened" — the companies were never drawn again)
            # — the class whose list just landed too: it was drawn before the links
            # that point at it were re-attached (the companies landing last on a phone).
            # ONCE PER BURST (Michel, 2026-12-05: "hard refresh of crm page -> 20 secs";
            # the CRM's 12 lists and a mailbox redrew its decision-makers 21 times, 36 s)
            _lc_redraw_computed_soon()
        finally:
            _LC_RESYNC[0] = False


_LC_REDRAW = [False]


def _lc_redraw_computed():
    """Every class with computed columns, drawn again — after a burst of lists."""
    _LC_REDRAW[0] = False
    for s2, cn in list(_LC_SOURCED.items()):
        c2 = globals().get(cn)
        if isinstance(c2, type) and _lc_props(c2):
            _lc_publish_class(c2)


def _lc_redraw_computed_soon():
    if _LC_REDRAW[0]:
        return
    _LC_REDRAW[0] = True
    try:
        js.window.setTimeout(_lc_redraw_computed, 80)
    except Exception:
        _lc_redraw_computed()


def _lc_relink(cls, fields, db):
    """The list a class points at has (re)arrived: re-attach only those links,
    from the ids its rows keep — no full re-read of the pointing list (Michel,
    2026-12-02, "go link index": the CRM's 670 ratings were read four times over,
    once per list they point at). Publishes the class only when a link moved."""
    moved = False
    for o in _LC_OBJS:
        if not isinstance(o, cls):
            continue
        row = getattr(o, "_js", None)
        if row is None:
            continue
        for f in fields:
            v = getattr(row, getattr(f, "col", None) or f.n, None)
            if v is None or v == "":
                continue
            ref = _lc_ref_by_id(f.t, v)
            if ref is None and not db and isinstance(v, str):
                by_name = globals().get(v)
                ref = by_name if by_name is not None and _lc_isa(by_name, f.t) else None
            cur = o._v.get(f.n)
            if ref is cur:
                continue
            raw = getattr(o, "_lc_raw", None)
            if raw is None:
                raw = o._lc_raw = {}
            o._v[f.n] = ref
            raw[f.n] = None if ref is not None else v
            moved = True
    if moved:
        _LC_GEN[0] += 1
        _lc_publish_class(cls)


_LC_SETTER_SAID = []


def _lc_say(cls_name, msg):
    fn = getattr(js.window, "lcGridSay", None)
    if fn is not None:
        fn(cls_name, msg)


def _lc_verb(cls_name, nm, verb):
    """A verb pressed on a row — the object acts, the gate decides, the grid is told."""
    inst = globals().get(nm)
    if inst is None:
        return _lc_say(cls_name, "⚠️ " + nm + " is gone")
    try:
        getattr(inst, verb)()
    except PreconditionError as e:
        _lc_say(cls_name, "⛔ " + str(e))
    except Exception as e:
        _lc_say(cls_name, "⚠️ " + verb + "(): " + str(e))


def _lc_set(cls_name, nm, field, value):
    """A cell edited on a class-bound grid goes through the object: the type,
    the enum and the lock apply, and a refused value says why."""
    inst = globals().get(nm)
    if inst is None:
        return _lc_say(cls_name, "⚠️ " + nm + " is gone")
    raw = getattr(inst, "_lc_raw", None)
    if raw:
        raw.pop(field, None)        # a picked reference replaces the id read
    try:
        setattr(inst, field, value)
    except Exception as e:
        _lc_say(cls_name, "⛔ " + str(e))
        _lc_publish_class(type(inst))


def _lc_new(cls_name, kind=None, field=None, master=None):
    """➕ New under a class's grid: the class itself, or one of its subclasses.
    UNDER A MASTER (Michel, 2026-12-05, the CRM: "I cannot add a new company nor
    a contact"): a detail grid's ＋ gives the new object the master's picked row
    in the field it filters on — the new decision-maker belongs to the company
    picked above, so it shows where it was made instead of vanishing."""
    cls = globals().get(cls_name)
    if not isinstance(cls, type):
        return
    k = globals().get(kind) if kind else cls
    if isinstance(k, type) and issubclass(k, cls):
        o = k.new()
        if o is not None and field and master not in (None, ""):
            val = globals().get(master) if isinstance(master, str) else None
            try:
                setattr(o, field, val if val is not None else master)
            except Exception:
                try:
                    setattr(o, field, master)
                except Exception:
                    pass


def _lc_publish_all():
    seen = []
    for o in _LC_OBJS:
        c = type(o)
        if c not in seen:
            seen.append(c)
            _lc_publish_class(c)


def _lc_rows_load(cls_name, rows_json):
    """Bottom-up meets the contract: values-only rows adopted by the class.
    The header is VALIDATED against the Attrs, never declared again — a
    column the class does not know is an error naming the class."""
    cls = globals().get(cls_name)
    if not isinstance(cls, type):
        raise NameError(cls_name + " is not a model on this page")
    rows = json.loads(rows_json)
    fmap = getattr(cls, "_lc_fmap", None) or {}
    for r in rows:
        bad = [k for k in r if k not in fmap]
        if bad:
            raise ValueError(cls_name + " has no field named " + ", ".join(bad))
    g = globals()
    for i, r in enumerate(rows):
        inst = cls()
        for k, v in r.items():
            f = fmap[k]
            if f.ro or f.is_state:
                inst._set(k, v)
            else:
                setattr(inst, k, v)
        nm = str(r.get("name") or r.get("login") or "").lower()
        safe = ""
        for ch in nm:   # MicroPython: no str.isalnum
            safe += ch if ("a" <= ch <= "z" or "0" <= ch <= "9") else "_"
        g[safe or (cls_name.lower() + str(i + 1))] = inst
    _lc_publish_all()


def _lc_dot_icon(cn, sp):
    """A class's emoji ON THE DIAGRAM: its own, or — for an author's class,
    which registers with the plain box — the one its docstring opens with,
    read from the block as written (Michel, 2026-11-22: "why the class
    docstring emojis are not used in the class diagram"). The class's
    registration is left alone: changing it there broke a client's grid on
    the microserver the same day."""
    ic = sp.get("icon") or ""
    if not ic or ic == "📦":
        d = _lc_src_doc(cn)
        h = d.split(" ", 1)[0] if d else ""
        if h and not (h[0].isalpha() or h[0].isdigit()):
            return h
    return ic


def _lc_src_doc(name):
    """A class's docstring, first line, read from its block's text."""
    for mid in _LC_SRC:
        lines = _LC_SRC[mid].split("\n")
        for i in range(len(lines)):
            ln = lines[i]
            if ln.startswith("class ") and ln[6:].split("(")[0].split(":")[0].strip() == name:
                for nxt in lines[i + 1:i + 4]:
                    t = nxt.strip()
                    if not t:
                        continue
                    for q in ('"""', "'''"):
                        if t.startswith(q):
                            return t[3:].split(q)[0].strip()
                    return ""
    return ""


def _lc_decl_order(cls):
    """The names a class's own block declares with def, in the order written —
    read from the fence's text (MicroPython keeps no line numbers)."""
    name = cls.__name__
    for mid in _LC_SRC:
        src = _LC_SRC[mid]
        lines = src.split("\n")
        at = None
        out = []
        for ln in lines:
            if ln.startswith("class "):
                if at is not None:
                    break
                head = ln[6:].split("(")[0].split(":")[0].strip()
                if head == name:
                    at = True
                continue
            if at and ln.lstrip().startswith("def "):
                out.append(ln.lstrip()[4:].split("(")[0].strip())
        if at:
            return out
    return []


def _lc_verbs(cls):
    """The buttons under a card, base class first, each class's own verbs in
    the order they were written (Michel, 2026-10-19: "from base class to the
    closest one, so Start before Run"). Transitions are the state's and are
    listed by the state; what is left is sorted, so nothing is lost."""
    pub = getattr(cls, "_lc_pub", {}) or {}
    tmeta = getattr(cls, "_lc_tmeta", {}) or {}
    chain = []
    k = cls
    while isinstance(k, type) and k.__name__ != "Object":
        chain.append(k)
        k = k.__bases__[0] if k.__bases__ else None
    out = []
    for k in reversed(chain):
        for n in _lc_decl_order(k):
            if n in pub and n not in tmeta and n not in out:
                out.append(n)
    for n in sorted(pub):
        if n not in tmeta and n not in out:
            out.append(n)
    return out


def _lc_cell(f, v):
    """What a row's cell holds for a value: a datetime travels as ISO text."""
    if f.t == "datetime":
        return v.isoformat() if _lc_isdt(v) else ("" if v is None else v)
    return v


# ════════════════════════ export / import across pages ════════════════════
# The server page exports classes and functions at lc://<name>; a client
# page imports them with a link. Here: what the CLIENT's Python sees (m.Tally
# is the rows as a dataset, m.hello(...) a call whose answer lands in the
# dataset m.hello) and what the SERVER runs on a call (Michel, 2026-10-20).
try:
    _LC_REMOTE        # the preamble runs again before every button: keep the imports
except NameError:
    _LC_REMOTE = {}


class _RemoteCall:
    def __init__(self, prefix, fn):
        self._p, self._f = prefix, fn

    def __call__(self, *args):
        ops = getattr(js.window.lcRemoteOps, self._p, None)
        if ops is None:
            raise RuntimeError("nobody serves " + self._p + " yet")
        ops.call(self._f, js.JSON.parse(json.dumps(list(args))))
        return None     # the answer arrives as one row: m.<fn>.first.result


class _RemoteModel:
    """What a link-shaped model gives the page's Python: m.<Class> as a
    dataset (count, values…), m.<function>(…) as a call."""
    def __init__(self, prefix, name):
        self._prefix, self._name, self._classes, self._funcs = prefix, name, [], []

    def __getattr__(self, k):
        if k.startswith("_"):
            raise AttributeError(k)
        if k in self._classes:
            return Dataset(self._prefix + "." + k)
        if k in self._funcs:
            return _RemoteCall(self._prefix, k)
        ds = getattr(js.window, "lcDatasets", None)
        if ds is not None and getattr(ds, self._prefix + "." + k, None) is not None:
            return Dataset(self._prefix + "." + k)
        raise AttributeError("lc://" + self._name + " exports no " + k)


class _ServerObject:
    """What a .server gives the page's Python: demo.traffic, demo.clients,
    demo.contract — born with it, as delete() is born with an Object."""
    def __init__(self, sid, name):
        self._sid, self._name = sid, name

    def __getattr__(self, k):
        if k.startswith("_"):
            raise AttributeError(k)
        if k in ("traffic", "clients", "contract", "pages"):
            return Dataset(self._sid + "." + k)
        raise AttributeError("a server has traffic, clients, contract and pages — not " + k)


def _lc_server_bind(sid, name):
    r = _LC_REMOTE.get(sid)
    if r is None or not isinstance(r, _ServerObject):
        r = _LC_REMOTE[sid] = _ServerObject(sid, name)
    globals()[sid] = r


def _lc_remote_bind(prefix, name, classes_json, funcs_json):
    r = _LC_REMOTE.get(prefix)
    if r is None:
        r = _LC_REMOTE[prefix] = _RemoteModel(prefix, name)
    r._classes = json.loads(classes_json)
    r._funcs = json.loads(funcs_json)
    globals()[prefix] = r


class _LcRowView:
    """A client's row seen as an object for its class's display properties:
    the row's fields as attributes, me() the viewer's login."""

    def __init__(self, row):
        self._row = row

    def __getattr__(self, k):
        if k.startswith("_"):
            raise AttributeError(k)
        v = getattr(self._row, k, None)
        return "" if v is None else v

    @classmethod
    def me(cls):
        return _lc_me()


def _lc_client_props(dsid, cls_name, src):
    """CLIENT PROPERTIES (Michel, 2026-11-01: "go client properties"): the
    server's display properties, shipped as text, run on this client's own
    rows — mine is the viewer's, computed here. Display only: a row is read,
    never written back to the server."""
    ns = {"_LcRowView": _LcRowView}
    try:
        exec("class _LcP(_LcRowView):\n" + src, ns)
    except Exception as e:
        _lc_say(dsid, "⚠️ " + cls_name + "'s properties do not run here: " + str(e))
        return
    P = ns["_LcP"]
    names = [n for n in dir(P) if not n.startswith("_") and isinstance(getattr(P, n, None), property)]
    arr = getattr(js.window.lcDatasets, dsid, None)
    if arr is None:
        return
    for i in range(int(arr.length)):
        row = arr[i]
        o = P(row)
        for n in names:
            try:
                v = getattr(o, n)
            except Exception:
                v = ""
            if not (v is None or isinstance(v, (str, int, float, bool))):
                v = str(v)
            setattr(row, n, v)
    js.window._lcModelWriting = 1
    try:
        js.window.lcSetDataset(dsid, arr)
    finally:
        js.window._lcModelWriting = 0


def _lc_export_call(name, cid, fn, args_json):
    """The server runs an exported function for a client and answers."""
    f = globals().get(fn)
    try:
        if not callable(f) or isinstance(f, type) or fn.startswith("_"):
            raise NameError("lc://" + name + " exports no function " + fn)
        res = f(*json.loads(args_json))
        if not (res is None or isinstance(res, (str, int, float, bool))):
            res = str(res)
        js.window.lcExportAnswer(name, cid, True, res)
    except Exception as e:
        js.window.lcExportAnswer(name, cid, False, str(e))


def _lc_crew_rule(cid, fn, text):
    """A crew's rules member: the page's own function answers an action, or None."""
    f = globals().get(fn)
    try:
        if not callable(f) or isinstance(f, type) or fn.startswith("_"):
            raise NameError("no function " + fn + " on this page")
        res = f(text)
        js.window.lcCrewAnswer(cid, True, "" if res is None else str(res))
    except Exception as e:
        js.window.lcCrewAnswer(cid, False, str(e))


def _lc_crew_check(cid, fn, text, verdict, row_json):
    """A crew's checker in Python: fn(message, verdict, row) returns None to
    agree, or the reason it disagrees (Michel, 2026-10-24: "go python Chuck")."""
    f = globals().get(fn)
    try:
        if not callable(f) or isinstance(f, type) or fn.startswith("_"):
            raise NameError("no function " + fn + " on this page")
        res = f(text, verdict, json.loads(row_json))
        js.window.lcCrewAnswer(cid, True, "AGREE" if res is None or res is True else "DISAGREE — " + str(res))
    except Exception as e:
        js.window.lcCrewAnswer(cid, False, str(e))


# BATCH: every attribute set publishes its whole class to the page — right for a
# person typing, quadratic for a landing that sets seven fields on two hundred
# objects (Michel, 2026-11-10: "module rows 42345 ms · day rows 63081 ms").
# Inside `with batch():` sets are remembered, not published; the exit publishes
# each touched class once.
_LC_BATCH = [0]
_LC_BATCH_SEEN = []


class _LcBatch:
    def __enter__(self):
        _LC_BATCH[0] += 1
        return self

    def __exit__(self, *a):
        _LC_BATCH[0] -= 1
        if not _LC_BATCH[0]:
            seen = list(_LC_BATCH_SEEN)
            del _LC_BATCH_SEEN[:]
            for c in seen:
                _lc_publish_class(c)
        return False


def batch():
    """Hold the page's repaints while many objects change; publish once at the end."""
    return _LcBatch()


# ════════════════ every order of events (Michel, 2026-11-22) ════════════════
# "what other ultimate quality measure … to demonstrate that, for instance,
# 2 trains will never collapse each other". A scenario shows one order of
# events; always() tries them ALL: from where the objects stand, every
# transition any of them can take, then every one after that, until no new
# situation appears. The rule holds on each, or the answer is the shortest
# story that breaks it — written as steps, the way a scenario is.

class _LcFlow:
    """A run, written down as an event flow: who acted, the command, the guard
    that let it through, what changed. recording("name") fills the page's
    {: .event_flow source="name" }."""
    def __init__(self, name=""):
        self.name = name
        self.rows = []
        self._last = None

    def _row(self, kind, text):
        r = dict()
        r[kind] = str(text)
        self.rows.append(r)

    def _note(self, obj, verb, guard, was):
        who = ""
        try:
            who = str(obj._v.get("name") or "")
        except Exception:
            who = ""
        who = who or _lc_name_of(obj) or type(obj).__name__
        if who != self._last:
            self._row("user", who)
            self._last = who
        self._row("command", verb)
        if guard:
            self._row("rule", guard)
        changed = []
        for k in sorted(obj._v):
            a, b = (was or {}).get(k), obj._v.get(k)
            if a is not b and a != b:
                changed.append(k + ": " + _lc_say_val(a) + " → " + _lc_say_val(b))
        self._row("event", who + " — " + ("; ".join(changed) if changed else verb + ", nothing of its own changed"))

    def show(self, name=None):
        name = name or self.name
        if name:
            js.window.lcSetDataset(name, js.window.JSON.parse(json.dumps(self.rows)))
        return self

    def __enter__(self):
        self._held = _LC_REC[0]
        _LC_REC[0] = self
        return self

    def __exit__(self, *a):
        _LC_REC[0] = self._held
        self.show()
        return False


def _lc_say_val(v):
    try:
        nm = v._v.get("name")
        if nm:
            return str(nm)
    except Exception:
        pass
    return str(v)


def recording(name=""):
    """with recording("happy"): …  — the transitions run inside are written as
    an event flow, drawn by {: .event_flow source="happy" }."""
    return _LcFlow(name)


class _LcProof:
    def __init__(self, holds, seen, path, why, ends, world=None):
        self.holds = holds          # True: no order of events breaks the rule
        self.situations = seen      # how many different situations were visited
        self._steps = path          # (label, object, verb) of the story that breaks it
        self.path = [p[0] for p in path]
        self.why = why
        self.dead_ends = [[p[0] for p in e] for e in ends]   # where nothing can move any more
        self._world = world

    def __bool__(self):
        return self.holds

    @property
    def story(self):
        if self.holds:
            return ("holds in all " + str(self.situations) + " situations"
                    + (" (" + str(len(self.dead_ends)) + " where nothing can move)" if self.dead_ends else ""))
        if not self.path:
            return "broken before anything moves: " + self.why
        lines = ["When " + self.path[0]] + ["And " + p for p in self.path[1:]]
        return "\n".join(lines) + "\nThen " + self.why

    def show(self, name):
        """The story as an event flow on the page: {: .event_flow source="<name>" }.
        The moves are played again from the start, written down, then undone."""
        flow = _LcFlow(name)
        if self._steps and self._world:
            objs, start = self._world
            now = _lc_snap(objs)
            _lc_unsnap(objs, start)
            _LC_BATCH[0] += 1
            _LC_QUIET[0] += 1
            held = _LC_REC[0]
            _LC_REC[0] = flow
            try:
                for _label, o, verb in self._steps:
                    try:
                        getattr(o, verb)()
                    except InvariantError:
                        pass
            finally:
                _LC_REC[0] = held
                _LC_QUIET[0] -= 1
                _LC_BATCH[0] -= 1
                if not _LC_BATCH[0]:
                    del _LC_BATCH_SEEN[:]
                _lc_unsnap(objs, now)
        flow._row("rule", self.why if not self.holds else ((self.why + " — " if self.why else "") + self.story))
        flow.show()
        return self


def _lc_flat(objects):
    out = []
    for o in objects:
        if isinstance(o, (list, tuple)):
            out.extend(_lc_flat(o))
        elif o is not None and o not in out:
            out.append(o)
    return out


def _lc_who(obj, objs):
    nm = ""
    try:
        nm = obj._v.get("name") or ""
    except Exception:
        nm = ""
    return str(nm) or _lc_name_of(obj) or (type(obj).__name__.lower() + "_" + str(objs.index(obj) + 1))


def _lc_snap(objs):
    return [dict((k, list(v) if isinstance(v, list) else v) for k, v in o._v.items()) for o in objs]


def _lc_unsnap(objs, snap):
    for o, v in zip(objs, snap):
        o._v = dict((k, list(x) if isinstance(x, list) else x) for k, x in v.items())


def _lc_key(objs):
    def one(v):
        if isinstance(v, list):
            return "[" + ",".join(one(x) for x in v) + "]"
        if v in objs:
            return "#" + str(objs.index(v))
        return repr(v)
    parts = []
    for o in objs:
        parts.append(";".join(k + "=" + one(o._v[k]) for k in sorted(o._v)))
    return "|".join(parts)


def _lc_explore(objects, never=None, goal=None, limit=20000):
    actors = _lc_flat(objects)
    # the actors move; everything alive may change with them (a train's move
    # frees one segment and fills the next), so the whole cast is remembered
    objs = list(actors)
    for o in _LC_OBJS:
        if o not in objs and getattr(o, "_v", None) is not None:
            objs.append(o)
    start = _lc_snap(objs)
    seen = {}
    seen[_lc_key(objs)] = True
    queue = [(start, [])]
    ends = []
    found = None
    _LC_BATCH[0] += 1
    _LC_QUIET[0] += 1
    held = _LC_REC[0]
    _LC_REC[0] = None
    try:
        if never is not None and not never():
            found = ([], "the rule is already broken")
        elif goal is not None and goal():
            found = ([], "reached")
        qi = 0
        while found is None and qi < len(queue):
            snap, path = queue[qi]
            qi += 1
            moved = False
            for o in actors:
                cls = type(o)
                tmeta = getattr(cls, "_lc_tmeta", None) or {}
                for name in sorted(tmeta, key=lambda k: tmeta[k][3]):
                    _lc_unsnap(objs, snap)
                    step = (_lc_who(o, objs) + "." + name + "()", o, name)
                    try:
                        getattr(o, name)()
                    except PreconditionError:
                        continue
                    except TypeError:
                        continue            # a verb that needs an argument is not an event
                    except InvariantError as e:
                        found = (path + [step], "the rule is broken: " + str(e))
                        break
                    moved = True
                    if never is not None and not never():
                        found = (path + [step], "the rule is broken")
                        break
                    if goal is not None and goal():
                        found = (path + [step], "reached")
                        break
                    key = _lc_key(objs)
                    if key not in seen:
                        seen[key] = True
                        if len(seen) > limit:
                            raise ValueError("more than " + str(limit) + " situations — fewer objects, or a tighter model")
                        queue.append((_lc_snap(objs), path + [step]))
                if found is not None:
                    break
            if not moved and found is None:
                ends.append(path)
    finally:
        _lc_unsnap(objs, start)
        _LC_BATCH[0] -= 1
        _LC_QUIET[0] -= 1
        _LC_REC[0] = held
        if not _LC_BATCH[0]:
            del _LC_BATCH_SEEN[:]
    return found, len(seen), ends, (objs, start)


def always(rule, *objects):
    """Does the rule hold in EVERY order of events these objects can live?
    rule: an @invariant of an object (line.one_train_per_segment), or any
    function answering True/False. The answer reads as a sentence, and when
    the rule can be broken, .story is the shortest scenario that breaks it."""
    doc = ""
    if isinstance(rule, type):
        # a class: every rule it declares, on every one of its objects alive
        kls, invs = rule, getattr(rule, "_lc_invs", None) or {}
        if not invs:
            raise ValueError(kls.__name__ + " declares no @invariant")
        doc = "; ".join(invs[n] for n in sorted(invs))

        def rule():
            for o in _LC_OBJS:
                if isinstance(o, kls):
                    for n in invs:
                        if not getattr(o, n)():
                            return False
            return True
    else:
        doc = str(getattr(rule, "__doc__", "") or "").strip().split("\n")[0].strip()
    found, seen, ends, world = _lc_explore(objects, never=rule)
    if found is None:
        return _LcProof(True, seen, [], doc, ends, world)
    why = found[1] if (not doc or doc in found[1]) else doc + " — " + found[1]
    return _LcProof(False, seen, found[0], why, ends, world)


def sometimes(goal, *objects):
    """Can these objects ever get there? True with the shortest way (.path)
    when some order of events reaches the goal: the happy flow stays possible."""
    found, seen, ends, world = _lc_explore(objects, goal=goal)
    if found is None:
        return _LcProof(False, seen, [], "no order of events gets there", ends, world)
    return _LcProof(True, seen, found[0], "", ends, world)


class _LcGuards:
    def __init__(self, needed, idle):
        self.needed = needed      # guards whose removal lets the rule break
        self.idle = idle          # guards the rule does not need, or does not test

    def __bool__(self):
        return not self.idle

    @property
    def story(self):
        out = []
        for g in self.needed:
            out.append("without " + g + ", the rule breaks")
        for g in self.idle:
            out.append("without " + g + ", nothing is noticed")
        return "\n".join(out) or "no guard to take away"


def without_guards(rule, *objects):
    """Is each guard doing something? One at a time, every guard of the actors'
    classes is switched off and the rule tried again in every order of events.
    A guard whose removal breaks nothing is idle: either it is not needed, or
    the rule does not look where it matters. True when no guard is idle."""
    actors = _lc_flat(objects)
    names = []
    for o in actors:
        k = type(o)
        guards = getattr(k, "_lc_guards", None) or {}
        for n in sorted(guards):
            key = k.__name__ + "." + n
            if key not in names:
                names.append(key)
    needed, idle = [], []
    for key in names:
        _LC_OFF[key] = True
        try:
            ok = always(rule, *actors).holds
        finally:
            del _LC_OFF[key]
        label = key + " [" + (getattr(_CLASSES.get(key.split(".")[0]), "_lc_guards", None) or {}).get(key.split(".")[1], "") + "]"
        (idle if ok else needed).append(label)
    return _LcGuards(needed, idle)


def untaken(*classes):
    """The arrows no run has taken yet — transitions declared and never used
    by a scenario (trying every order does not count as a run)."""
    out = []
    for cls in classes:
        if not isinstance(cls, type):
            cls = _CLASSES.get(str(cls)) or globals().get(str(cls))
            if not isinstance(cls, type):
                continue
        tmeta = getattr(cls, "_lc_tmeta", None) or {}
        for n in sorted(tmeta, key=lambda k: tmeta[k][3]):
            if not _LC_TAKEN.get(cls.__name__ + "." + n):
                out.append(cls.__name__ + "." + n)
    return out


def rules(*classes):
    """The rules a class declares itself, one sentence each, read from the class:
    its transitions (from, to, guard) and its invariants."""
    out = []
    for cls in classes:
        if not isinstance(cls, type):
            # by name — in a {= cell } a class's name means its objects, not the class
            cls = _CLASSES.get(str(cls)) or globals().get(str(cls))
            if not isinstance(cls, type):
                continue
        if getattr(cls, "_lc_harvested_for", None) is not cls:
            component(icon="📦")(cls)       # asking for its rules is a first use
        cn = cls.__name__
        # what THIS class declares: what it inherits is said by the class it extends
        tmeta = getattr(cls, "_lc_own_t", None) or {}
        guards = getattr(cls, "_lc_guards", None) or {}
        for n in sorted(tmeta, key=lambda k: tmeta[k][3]):
            pre, post, sfn, _o = tmeta[n]
            line = cn + "." + n + ": " + ("from " + " or ".join(pre) if pre else "from any state")
            if post:
                line += " to " + str(post)
            if guards.get(n):
                line += ", only when " + guards[n]
            out.append(line)
        invs = getattr(cls, "_lc_invs", None) or {}
        base = cls.__bases__[0] if getattr(cls, "__bases__", None) else None
        inherited = getattr(base, "_lc_invs", None) or {}
        for n in sorted(invs):
            if n not in inherited:
                out.append(cn + ", always: " + invs[n])
        rls = getattr(cls, "_lc_rules", None) or {}
        inh = getattr(base, "_lc_rules", None) or {}
        for n in sorted(rls):
            if n not in inh:
                out.append(cn + "." + n + ": " + rls[n].expr + ((" — " + rls[n].said) if rls[n].said else ""))
    return out


def _lc_push_obj(obj):
    if _LC_BATCH[0]:
        c = type(obj)
        if c not in _LC_BATCH_SEEN:
            _LC_BATCH_SEEN.append(c)
        return
    elid = getattr(obj, "_lc_elid", None)
    if elid:
        _lc_inspect_push(elid)
    _lc_publish_class(type(obj))


def _lc_inspect_bind(elid, insts):
    pairs = []
    for inst in insts:
        inst._lc_elid = elid
        pairs.append((_lc_name_of(inst) or "obj" + str(len(pairs) + 1), inst))
    _LC_INSPECT[elid] = pairs
    # the widget POINTS at its class — data-source feeds the x-ray's
    # Inspector → Class pipe, and the class roster lets the lens resolve
    # a Class target that has no DOM element (Michel, 2026-08-23)
    el = js.window.document.querySelector("[data-lc-inspector='" + elid + "']")
    if el is not None and pairs:
        el.setAttribute("data-source", type(pairs[0][1]).__name__)
    try:
        js.window._lcxClasses = ",".join(list(_CLASSES.keys()))
    except Exception:
        pass
    _lc_inspect_push(elid)
    _lc_publish_all()


def _lc_inspect_bind_new(elid):
    """Bind every Model instance created by the block that just ran. A block
    that declared classes but built nothing shows one live SPECIMEN of each
    new class instead of an empty card — "the story, as classes" must show
    the classes (Michel, 2026-08-23: the widget built nothing forever)."""
    insts = list(_LC_NEW)
    _LC_NEW[:] = []
    g = globals()
    for k in list(g.keys()):       # classic objects: no registry, their names are their door
        v = g[k]
        if not k.startswith("_") and not isinstance(v, type) and getattr(type(v), "_lc_classic", None) is not None \
                and getattr(type(v), "_lc_fields", None) is None and v not in insts:
            insts.append(v)
    if not insts:
        snap = globals().get("_LC_CLS_SNAP") or set()
        for n in _CLASSES:
            if n not in snap and getattr(_CLASSES[n], "_lc_fields", None):
                insts.append(_CLASSES[n]())
        _LC_NEW[:] = []
    _lc_inspect_bind(elid, insts)


def _lc_inspect_bind_decl(elid, mid):
    """Bind an inspector to a MODEL BLOCK's declarations (source= knob): one
    live specimen per class the block declared. The code lives in the model
    block — the page's own structure — and the widget only points at it
    (Michel, 2026-08-24: 'the inspector should just use that block as source')."""
    insts = []
    g = globals()
    for n in _LC_DECL.get(mid) or []:
        cls = _CLASSES.get(n)
        if cls is not None and getattr(cls, "_lc_fields", None):
            insts.append(cls())
        elif cls is not None and getattr(cls, "_lc_classic", None) is not None:
            # a classic class: the objects its block built, by their names
            insts += [g[k] for k in list(g.keys()) if not k.startswith("_") and type(g[k]) is cls]
    _LC_NEW[:] = []
    _lc_inspect_bind(elid, insts)


def _lc_inspect_bind_names(elid, names):
    g = globals()
    want = [n.strip() for n in str(names).split(",")]
    _lc_inspect_bind(elid, [g[n] for n in want if n in g])
    _LC_NEW[:] = []


def _lc_inspect_set(elid, name, field, vjson):
    err = ""
    for nm, inst in (_LC_INSPECT.get(elid) or []):
        if nm == name:
            try:
                setattr(inst, field, json.loads(vjson))
            except Exception as e:
                err = str(e)
    _lc_inspect_push(elid, err)


def _lc_trace_snap():
    """Every object the page's inspectors show, attribute by attribute — what
    a press is about to change (Michel, 2026-11-06: "I would prefer the
    inspectors to trace instead of … the methods doing themselves with ugly
    explicit prints")."""
    snap = {}
    for pairs in _LC_INSPECT.values():
        for nm, inst in pairs:
            vals = getattr(inst, "_v", None)
            d = vals if isinstance(vals, dict) else getattr(inst, "__dict__", {})
            for k in list(d.keys()):
                if not k.startswith("_"):
                    v = d[k]
                    snap[(nm, k)] = _lc_name_of(v) if hasattr(v, "__dict__") and _lc_name_of(v) else repr(v)
    return snap


def _lc_inspect_call(elid, name, meth):
    err = ""
    before = _lc_trace_snap()
    for nm, inst in (_LC_INSPECT.get(elid) or []):
        if nm == name:
            try:
                getattr(inst, meth)()
            except Exception as e:
                err = str(e)
    after = _lc_trace_snap()
    for key in after:
        if before.get(key) != after[key]:
            was = before.get(key)
            print(key[0] + "." + key[1] + " = " + after[key] + ("    # was " + was if was is not None else ""))
    _lc_inspect_push(elid, err)


# ════════════════════════ runner infrastructure ═════════════════════════════

class _Ctx:
    def __init__(self):
        self.page = Page()

    def __getattr__(self, name):
        """The page is a class of its own: whatever a model block declares —
        classes, singletons like `gh` or `canvas` — reads as self.<name> in
        a feature step (Michel, 2026-08-24). Explicit self.x = … still wins:
        __getattr__ only fires when the instance has no such attribute."""
        if name.startswith("_"):
            raise AttributeError(name)
        g = globals()
        if name in g:
            return g[name]
        raise AttributeError(name)

_scenarios = []

def scenario(label):
    def decorator(fn):
        _scenarios.append((label, fn))
        return fn
    return decorator

def _in_editor(el):
    # the page editor renders a live preview of the page, so every component
    # exists twice (real page + #ed-drawer preview). Its copies must not count
    # toward page-level id checks, or features run in the editor falsely fail.
    # A shipped app's window is another page too (Michel, 2026-10-25: the
    # app in its pad and its shipped copy, side by side on Ship It): the
    # deployed copy's ids belong to the deployed page.
    e = getattr(el, "_el", None)
    try:
        return bool(e) and bool(e.closest("#ed-drawer, .lc-run[data-lc-ship-bay]"))
    except Exception:
        return False

def _builtin_unique_ids(ctx):
    els = [el for el in Object._all("[data-lc-id]") if not _in_editor(el)]
    ids = [el._attr("data-lc-id") for el in els]
    seen, dupes = set(), set()
    for i in ids:
        (dupes if i in seen else seen).add(i)
    assert not dupes, "duplicate component ids: " + str(dupes)

def _builtin_python_ids(ctx):
    import re as _re
    _id_re = _re.compile(r'^[A-Za-z_][A-Za-z0-9_]*$')
    els = [el for el in Object._all("[data-lc-id]") if not _in_editor(el)]
    bad = [el._attr("data-lc-id") for el in els
           if not _id_re.match(el._attr("data-lc-id") or "")]
    assert not bad, "ids must be valid Python identifiers: " + str(bad)

def _run_all():
    while _LC_TOUCHED:          # MicroPython: no slice deletion
        _LC_TOUCHED.pop()
    ctx = _Ctx()
    all_s = [
        ("component ids are unique", _builtin_unique_ids),
        ("component ids are python compatible", _builtin_python_ids),
    ] + _scenarios
    out = []
    while _LC_TRACE:
        _LC_TRACE.pop()
    tracer = None
    if _LC_TRACE_ON:
        import sys as _sys
        _lc_trace_defs()            # where each class, def and attribute of the page is written
        if hasattr(_sys, "settrace"):
            defs, stack = _lc_trace_defs(), _LC_TRACE_STACK
            while stack:
                stack.pop()

            def tracer(frame, event, arg):
                name = frame.f_code.co_name
                if name in defs:
                    if event == "call":
                        mid, qual, line = defs[name][0]
                        _LC_TRACE.append({"step": _LC_TRACE_STEP[0], "kind": "code", "what": qual,
                                          "where": mid, "line": line, "depth": len(stack)})
                        stack.append(name)
                    elif event == "return" and stack:
                        stack.pop()
                return tracer
    for lbl, fn in all_s:
        _LC_TRACE_STEP[0] = lbl
        if tracer:
            _sys.settrace(tracer)
        try:
            fn(ctx)
            out.append({"status": "pass", "label": lbl, "error": ""})
        except Exception as e:
            out.append({"status": "fail", "label": lbl,
                        "error": type(e).__name__ + ": " + str(e)})
        if tracer:
            _sys.settrace(None)
    _LC_TRACE_STEP[0] = ""          # outside a step nothing is recorded: a card redrawing reads attributes too
    if _LC_TRACE_ON and tracer is None:
        _lc_trace_defs()            # the plain build still knows where each attribute is written
    result = json.dumps(out)
    js.window._lcStepsResult = result
    js.window._lcStepsTouched = json.dumps(_LC_TOUCHED)
    if _LC_TRACE_ON:
        js.window._lcStepsTrace = json.dumps({"code": tracer is not None, "rows": _LC_TRACE,
                                              "steps": [lbl for lbl, fn in _scenarios]})
    return result


# ════════════════════════ to_dot — the diagram generator ═════════════════════
# Single generator, shared by the live .diagram component and the build script.

_DOT_ORDER = ["Object", "Block", "Page", "Dataset", "Bar",
              "Datagrid", "Chart", "Feature", "Button"]


def _dot_esc(s):
    s = str(s)
    for a, b in (("\\", "\\\\"), ('"', '\\"'), ("{", "\\{"), ("}", "\\}"),
                 ("|", "\\|"), ("<", "\\<"), (">", "\\>")):
        s = s.replace(a, b)
    return s


def _disp(name):
    # display convention: underscores read as spaces (has_class → has class)
    return _dot_esc(str(name).replace("_", " "))


def _attr_icon(a):
    t = a.get("t", "ref")
    if a.get("enum") and t != "fsm" and not a.get("state"):
        return ICON["enum"]
    # a custom type shows the referenced class's own icon (🐟 for a Fish ref)
    ico = ICON.get(t) or _MODEL.get(t, {}).get("icon") or "📦"
    if a.get("list"):
        ico = ico + ICON["list"]
    return ico


_LC_DOT_TIPS = {}   # class → [[row text, tooltip], …] for the drawn diagram


def _dot_legend():
    # Reproduces the original ModuleDecorator legend verbatim (record label).
    types_ = ("🔤 str or 🔡 long str\\l🔢 int or float\\l🔘 bool\\l🕗 datetime\\l"
              "🔒 password\\l🔽 enum, one of a list\\l🔤 ⦙ list of 🔤\\l◻️ Object from kore\\l📦 any\\l"
              "🐟 custom type Fish\\l /  derived\\l _  private\\l"
              " =  default value\\l *  required\\l⤴️ reflexive reference\\l"
              "↩️ ⦙ reflexive collection\\l ♢ composite or owned\\l")
    behav = ("📏 rule between fields\\l⚡️ event or code\\l ▸ method\\l ▹ conditionnal method\\l"
             " ▹ with transition ▹\\l")
    state = "🎛️ state machine\\l➡️ initial state\\l"
    inher = " ➭  inherits from\\l"
    imp = "🛄 imported py\\l"
    return ('"{Legend|' + types_ + "|" + behav + "|" + state + "|"
            + inher + "|" + imp + '}"')


def _lc_use_class(name, seen=None):
    """Being drawn is a use: the class a diagram names is registered if nothing
    had used it yet, with the classes its attributes point to and the ones
    that extend it — on a page that only declares and draws, the picture used
    to wait for a proof to run (2026-11-22, the two trains)."""
    seen = seen if seen is not None else []
    if name in seen:
        return
    seen.append(name)
    k = globals().get(name)
    if not isinstance(k, type):
        return
    if k is not _CLASSES.get(name) and getattr(k, "_lc_harvested_for", None) is not k:
        try:
            component(icon="📦")(k)
        except Exception:
            return
    for f in getattr(k, "_lc_fields", None) or []:
        if getattr(f, "ref", False) and isinstance(f.t, str):
            _lc_use_class(f.t, seen)
    for gk, gv in list(globals().items()):
        if gk.startswith("_") or not isinstance(gv, type) or gv is k:
            continue
        b = gv.__bases__[0] if getattr(gv, "__bases__", None) else None
        if b is k:
            _lc_use_class(gk, seen)


def _scope_set(scope):
    # "*"/"all"/empty → whole model.
    if not scope or scope in ("*", "all"):
        return set(_MODEL.keys())
    if "," not in scope:
        _lc_use_class(scope)
    # "Canvas,GH" → the union of each name's closure. Managers with no
    # inbound association need naming, or the picture omits them (Michel,
    # 2026-08-23: "surprised the class diagram is missing GH and Canvas").
    if "," in scope:
        out = set()
        for part in scope.split(","):
            part = part.strip()
            if part:
                out |= _scope_set(part)
        return out
    # a package name (e.g. "ui"/"kore") → that package's classes + their
    # ancestors (so inheritance arrows resolve to a visible base).
    if scope not in _MODEL and scope in {_pkg_of(n) for n in _MODEL}:
        sel = set()
        for n in _MODEL:
            if _pkg_of(n) == scope:
                sel.add(n)
                stack = list(_MODEL[n]["bases"])
                while stack:
                    b = stack.pop()
                    if b in _MODEL and b not in sel:
                        sel.add(b)
                        stack += _MODEL[b]["bases"]
        return sel
    # a class name → the class + ancestors + association targets + subclasses.
    # A name the model does not (yet) define selects nothing — never the whole
    # framework: the author's model may still sit in a closed fold further down
    # (Michel, 2026-10-09, 410 Module 07). The diagram waits for it.
    if scope not in _MODEL:
        return set()
    sel, stack = set(), [scope]
    while stack:
        n = stack.pop()
        if n in sel or n not in _MODEL:
            continue
        sel.add(n)
        for b in _MODEL[n]["bases"]:
            if b in _MODEL:
                stack.append(b)
        for a in _MODEL[n]["assoc"]:
            if a["target"] in _MODEL:
                stack.append(a["target"])
    for m in _MODEL:
        if scope in _MODEL[m]["bases"]:
            sel.add(m)
    return sel


def _dot_order(sel):
    out = [n for n in _DOT_ORDER if n in sel]
    out += sorted(n for n in sel if n not in _DOT_ORDER)
    return out


# ── packages (scopes) ────────────────────────────────────────────────────────
# Default package == intended docs folder: the Block subtree is the UI kit;
# Object and its non-Block descendants (Dataset, Bar, Page) are the kore. Both
# build (CPython) and live (MicroPython) run this same code, so clusters match.
# A build step may later override this from the actual docs/<folder>/ layout.
_PKG_ICON = {"ui": "🎨", "kore": "⚙️"}


def _pkg_of(name):
    # AN AUTHOR'S CLASSES ARE THEIR OWN PACKAGE, NAMED AFTER THEIR FENCE
    # (Michel, 2026-11-06: "the package name should not be kore, but
    # swiftsip, like the filename"): the model block's id is the module —
    # and scope="swiftsip" draws that file's classes, the Assistant included.
    for mid in _LC_DECL:
        if name in _LC_DECL[mid]:
            return mid
    stack, seen = [name], set()
    while stack:
        n = stack.pop()
        if n in seen:
            continue
        seen.add(n)
        if n == "Block":
            return "ui"
        stack += _MODEL.get(n, {}).get("bases", [])
    return "kore"


def to_dot(scope=None, gaps=None, packages=None, statemachines=True):
    # Assembler: wraps the graph, groups class nodes into package clusters, then
    # adds the cross-class concerns (associations, inheritance, legend, gaps).
    # statemachines=False hides the state-machine clusters (a display knob).
    # `packages` optionally overrides the default _pkg_of mapping (e.g. from the
    # docs folder layout, supplied by the build step).
    # A CLASS WRITTEN AGAIN IS DRAWN AGAIN (Michel, 2026-11-22, the two trains:
    # he added two states and a transition in the pad, pressed ▶ Apply, and the
    # diagram kept the old class). A class is registered at its first use; on a
    # page where nothing uses it yet, the new one stayed unknown and the picture
    # showed the one it replaced. Being drawn is a use.
    for _n in list(_MODEL.keys()):
        _k = globals().get(_n)
        if isinstance(_k, type) and _k is not _CLASSES.get(_n) and getattr(_k, "_lc_harvested_for", None) is not _k:
            try:
                component(icon="📦")(_k)
            except Exception:
                pass
    sel = set(_MODEL.keys()) if not scope else _scope_set(scope)
    # Graph/node/edge defaults mirror ModuleDecorator.get_diagram exactly:
    # square filled records, sans-serif @12, hairline edges.
    L = ["digraph component_model {",
         "  rankdir=BT; nodesep=0.25; compound=true;",
         '  graph [penwidth=0.1, splines=ortho, fontsize=10,'
         ' fontname="Source Sans Pro, sans-serif"];',
         '  node [fontname="Source Sans Pro, sans-serif", penwidth=0.3, shape=record,'
         ' style=filled, color=lightgray, fillcolor=white, fontsize=10];',
         '  edge [fontname="Source Sans Pro, sans-serif", penwidth=0.2,'
         ' arrowhead=vee, arrowsize=0.8];']

    # class nodes, grouped into package (scope) clusters
    pkg_of = (lambda n: packages.get(n, "kore")) if packages else _pkg_of
    groups = {}
    for n in _dot_order(sel):
        groups.setdefault(pkg_of(n), []).append(n)
    for p in sorted(groups):
        icon = _PKG_ICON.get(p) or ("🐍" if p in _LC_DECL else "📦")
        L.append('  subgraph "cluster_pkg_' + p + '" {')
        L.append('    label="' + _dot_esc(icon + " " + p) + '"; labeljust=l;'
                 ' fontsize=10; fontcolor="gray40";')
        L.append('    style=filled; fillcolor="gray98"; color="gray85";'
                 ' margin=16; penwidth=0.3;')
        for n in groups[p]:
            L.append("  " + _CLASSES[n]._dot_node(sel))
        L.append("  }")

    # associations + state machines (kept at top level, may cross clusters)
    for n in _dot_order(sel):
        L += _CLASSES[n]._dot_assoc(sel)
        if statemachines:
            L += _CLASSES[n]._dot_states()

    # inheritance — direct child→base edges (no junction merging); let dot route
    # them as orthogonal stairs. constraint=true keeps parents above children.
    for n in _dot_order(sel):
        for b in _MODEL[n]["bases"]:
            if b in sel and b not in _DOT_ROOT_BASES:   # Object → ➭ marker, no edge
                L.append("  " + n + " -> " + b
                         + " [arrowhead=empty, color=black, penwidth=0.3,"
                         + " constraint=true]")

    # legend (invisible cluster, like the reference)
    L.append("  subgraph cluster_legend {")
    L.append("    style=invis;")
    L.append('    __legend [label=' + _dot_legend() +
             ', style="filled", fillcolor="gray98", color="gray80",'
             ' fontcolor="#505050", fontsize=10]')
    L.append("  }")

    # gap report (build-time only — needs the docs listing)
    if gaps and not scope:
        ROW = 4
        parts = [" · ".join(_dot_esc(g) for g in gaps[i:i + ROW])
                 for i in range(0, len(gaps), ROW)]
        body = "\\l".join(parts) + "\\l"
        L.append('  __gap [label="{🏗️ builder — no typed wrapper yet|' + body +
                 '}", style="filled,dashed", fillcolor="lightyellow",'
                 ' color="gray60", fontsize=10]')
        L.append('  __gap -> Block [style=dashed, arrowhead=open, color="gray60",'
                 ' constraint=false]')

    L.append("}")
    return "\n".join(L)


# ════════════════════════ structural Store (browser-instance) ════════════════
# Learner state lives in this browser (window.lcStore -> localStorage), keyed by
# the structural path node.component.field. Files/inline are design-time seeds;
# only learner edits reach the Store. Reads are Store-over-seed, and an unset
# path is empty — never an error. The same path works in cells, Python and
# storage. The whole tree is injected as nested namespaces so build_ai.profile
# .nickname resolves as plain attribute access (and Page().build_ai... too).

class _StoreScope:
    def __init__(self, d):
        for _k, _v in (d.items() if isinstance(d, dict) else []):
            setattr(self, _k, _StoreScope(_v) if isinstance(_v, dict) else _v)
    def __getattr__(self, name):
        if name.startswith("_"):
            raise AttributeError(name)
        return ""                       # unset structural field -> empty

def _store_tree():
    try:
        raw = js.window.lcStore.tree()
        return json.loads(str(raw)) if raw else {}
    except Exception:
        return {}

class _Store:
    def get(self, path, default=""):
        node = _store_tree()
        for seg in str(path).split("."):
            if isinstance(node, dict) and seg in node:
                node = node[seg]
            else:
                return default
        return node
    def set(self, path, value):
        try:
            js.window.lcStore.set(path, value)
        except Exception:
            pass
        _inject_store()                 # refresh the bare namespaces after a write
    def reset(self):
        try:
            js.window.lcStore.reset()
        except Exception:
            pass
        _inject_store()
    def tree(self):
        return _store_tree()

Store = _Store()

def eval_cell(expr):
    """Evaluate a {= cell } expression in the page's namespace (store + defs)."""
    return eval(str(expr), globals())

_STORE_KEYS = set()
def _inject_store():
    global _STORE_KEYS
    _g = globals()
    tree = _store_tree()
    for _k in list(_STORE_KEYS):        # drop namespaces no longer in the store
        if _k not in tree and _k in _g:
            del _g[_k]
    _STORE_KEYS = set()
    for _k, _v in tree.items():
        _g[_k] = _StoreScope(_v) if isinstance(_v, dict) else _v
        _STORE_KEYS.add(_k)

_inject_store()

for _n in _LC_PAGE_KEEP:           # the page's classes, back over the built-ins
    _c, _m = _LC_PAGE_KEEP[_n]
    globals()[_n] = _c
    _CLASSES[_n] = _c
    if _m is not None:
        _MODEL[_n] = _m
</script>

<style>
/* ── .inspector — auto-widget generated from a Model class ─────────────── */
.lc-inspector { margin: 1em 0; display: flex; flex-wrap: wrap; gap: 12px; font-size: 0.92em; }
.lc-ins-card { flex: 1 1 260px; max-width: 420px; border: 1px solid #d8dee6; border-radius: 10px; padding: 12px 14px; background: #fff; }
.lc-ins-head { font-weight: 600; margin-bottom: 8px; color: #1e293b; }
.lc-ins-head .lc-ins-cls { color: #64748b; font-weight: 400; }
.lc-ins-doc { font-size: 0.85em; color: #64748b; margin: -4px 0 8px; }
.lc-ins-chips { display: flex; align-items: center; flex-wrap: wrap; gap: 5px; margin: 6px 0 10px; }
.lc-ins-chips .lc-ins-axis { font-family: monospace; font-size: 0.85em; color: #64748b; margin-right: 2px; }
.lc-ins-chip { font-family: monospace; font-size: 0.82em; padding: 2px 9px; border-radius: 999px; background: #e5e7eb; color: #6b7280; }
.lc-ins-chip.active { background: #dc2626; color: #fff; font-weight: 600; box-shadow: 0 0 0 2px rgba(220,38,38,0.18); }
.lc-ins-row { display: flex; align-items: center; gap: 8px; padding: 3px 0; }
.lc-ins-row > label { flex: 0 0 40%; font-family: monospace; font-size: 0.88em; color: #334155; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.lc-ins-row > label .lc-ins-unit { color: #94a3b8; }
.lc-ins-ctl { flex: 1; display: flex; align-items: center; gap: 6px; min-width: 0; }
.lc-ins-ctl input[type=range] { flex: 1; min-width: 0; }
.lc-ins-ctl input[type=text], .lc-ins-ctl input[type=password], .lc-ins-ctl input[type=number], .lc-ins-ctl select {
  flex: 1; min-width: 0; font: inherit; font-size: 0.88em; padding: 2px 6px; border: 1px solid #cbd5e1; border-radius: 5px; }
.lc-ins-ctl output { font-family: monospace; font-size: 0.85em; color: #0066cc; min-width: 3.5em; text-align: right; }
.lc-ins-ro { font-family: monospace; font-size: 0.88em; color: #64748b; }
.lc-ins-meths { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 10px; }
.lc-ins-meths button { font-family: monospace; font-size: 0.86em; padding: 4px 12px; border: none; border-radius: 6px;
  cursor: pointer; background: #0066cc; color: #fff; }
.lc-ins-meths button:hover:not(:disabled) { background: #0052a3; }
.lc-ins-meths button:disabled { background: #cbd5e1; color: #eef2f7; cursor: not-allowed; }
.lc-ins-meths button .lc-ins-post { opacity: 0.75; font-size: 0.9em; }
.lc-ins-err { flex-basis: 100%; font-family: monospace; font-size: 0.85em; color: #b91c1c; background: #fef2f2;
  border: 1px solid #fecaca; border-radius: 6px; padding: 5px 10px; }
.lc-ins-dl { display: grid; grid-template-columns: max-content 1fr; gap: 0.15em 0.9em; font-size: 0.86em; margin: 0.3em 0 0.5em; }
.lc-ins-dl dt { color: #6b7280; } .lc-ins-dl dd { margin: 0; color: #1f2937; }
.lc-ins-h { font-size: 0.8em; color: #6b7280; margin: 0.6em 0 0.15em; font-weight: 600; text-transform: none; }
.lc-ins-p { margin: 0; font-size: 0.92em; line-height: 1.45; white-space: pre-wrap; }
.lc-ins-loading { color: #94a3b8; font-size: 0.9em; padding: 8px 0; }
/* a big field shows a bit; › after its label opens the whole of it beside the card */
.lc-ins-dig { cursor: pointer; color: #0066cc; font-weight: 700; margin-left: 4px; text-decoration: none; }
.lc-ins-dig.on { color: #dc2626; }
.lc-ins-more { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; min-width: 0; }
.lc-ins-side { flex: 2 1 320px; min-width: 0; max-height: 75vh; overflow: auto; border: 1px solid #d8dee6; border-radius: 10px; padding: 10px 14px; background: #fff; }
.lc-ins-side-head { display: flex; justify-content: space-between; align-items: center; font-weight: 600; color: #1e293b; margin-bottom: 8px; }
.lc-ins-side-head button { border: none; background: none; cursor: pointer; font-size: 1.05em; color: #64748b; }
.lc-ins-side-text { white-space: pre-wrap; overflow-wrap: anywhere; font-size: 0.95em; line-height: 1.5; margin: 0; }
.lc-ins-side img { max-width: 100%; height: auto; display: block; margin: 0 0 10px; border: 1px solid #e2e8f0; border-radius: 6px; }
.lc-ins-side-empty { color: #94a3b8; font-style: italic; }
/* a card whose object waits: its buttons grey, a small wheel turns */
.lc-ins-card.lc-ins-busy .lc-ins-meths button { background: #cbd5e1; color: #eef2f7; cursor: progress; }
.lc-ins-spin { display: inline-block; width: 14px; height: 14px; align-self: center; border: 2px solid #cbd5e1; border-top-color: #0066cc; border-radius: 50%; animation: lc-ins-spin 0.9s linear infinite; }
@keyframes lc-ins-spin { to { transform: rotate(360deg); } }
@media (prefers-reduced-motion: reduce) { .lc-ins-spin { animation-duration: 4s; } }
/* the console under the cards — the editor's own, so a verb that prints
   shows it, prompt and all (Michel, 2026-10-12: "I see nothing when I
   click on come … I would expect a console") */
/* it scrolls: a sitting's lines stay readable (Michel, 2026-11-25: "make the console scrollable, so I can check the content") */
.lc-ins-console { border-radius: 8px; margin: -0.4em 0 1em; max-height: 14em; overflow-y: auto; }
/* a MODEL block is invisible on the page — like a dataset: structure, not
   ink. The widgets that use it show it; the x-ray docks it (2026-08-24).
   The pre-upgrade selectors too, so the code never flashes before hiding. */
.lc-model, .highlighter-rouge.model, pre.model { display: none; }
/* a server line its host runs follows the host as a model, and still shows where it runs */
.lc-server[data-lc-hosted] { display: block; }
</style>

<script>
(function () {
  if (window._lcInspectorReady) return;
  window._lcInspectorReady = true;

  var INS_N = 0;

  function mpReady() {
    if (!window._lcMpReady) {
      window._lcMpReady = window.lcMpy ? window.lcMpy()
        : import("https://cdn.jsdelivr.net/npm/@micropython/micropython-webassembly-pyscript@{{ site.micropython.version }}/micropython.mjs")
        .then(function (mjs) { return mjs.loadMicroPython({ stdout: function () {}, stderr: function () {} }); });
    }
    return window._lcMpReady;
  }
  function runPy(mp, code) {
    var fn = mp.runPython || mp.exec || mp.pyexec || mp.run;
    if (fn) fn.call(mp, code);
  }
  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  /* verb tooltips come from the docstring's FIRST LINE. MicroPython keeps no
     docstrings at runtime, so the inspector reads them off the model block's
     own source (the pre-upgrade snapshot) — the page text stays the single
     source of "what does this verb read and write" (Michel, 2026-09-04). */
  function verbDocs(sourceId) {
    var out = {};
    if (!sourceId || !window.lcSourceOf) return out;
    var html = window.lcSourceOf(sourceId);
    if (!html) return out;
    var box = document.createElement("div"); box.innerHTML = html;
    var lines = (box.textContent || "").split("\n"), cls = null;
    lines.forEach(function (line, i) {
      var mc = line.match(/^\s*class\s+(\w+)/); if (mc) { cls = mc[1]; return; }
      var md = line.match(/^\s+def\s+(\w+)\s*\(/);
      if (!md || !cls) return;
      for (var j = i + 1; j < lines.length && j <= i + 3; j++) {
        var l = lines[j].trim();
        if (!l) continue;
        var mq = l.match(/^[rRuU]?("""|''')\s*(.*)$/);
        if (mq) {
          var first = mq[2];
          for (var k = j + 1; !first.trim() && k < lines.length; k++) first = lines[k];
          out[cls + "." + md[1]] = first.replace(/("""|''').*$/, "").trim();
        }
        break;
      }
    });
    return out;
  }

  /* the Python side pushes a fresh schema here after every change */
  window._lcInspectorRender = function (elid, payload) {
    var host = document.querySelector("[data-lc-inspector='" + elid + "']");
    if (!host) return;
    /* while a verb's frames play, the cards wait for the last one — a card
       showing the finish while the console still shows the start reads as
       a bug (the race, 2026-10-19) */
    if (host._lcHold) { host._lcPending = payload; return; }
    var d;
    try { d = JSON.parse(payload); } catch (e) { return; }
    /* source="…" points at a model block; without it the fence IS the model */
    var docs = verbDocs(host.getAttribute("data-bind") || elid);
    /* a readonly widget is a MONITOR: every field renders disabled — the
       identity belongs to the roster, not the reader. Verbs stay live. */
    var allRo = host.hasAttribute("data-lc-ro");
    var h = "";
    host._lcLast = d;
    (d.cards || []).forEach(function (c) {
      var busy = !!(window._lcBusy && window._lcBusy[c.name]);
      h += "<div class='lc-ins-card" + (busy ? " lc-ins-busy" : "") + "' data-card='" + esc(c.name) + "'>";
      /* the class's description is the head's tooltip, not a paragraph on
         every card (Michel, 2026-11-25: "the inspector description should be
         available as tooltip, so it won't bring noise there") */
      h += "<div class='lc-ins-head'" + (c.doc ? " title='" + esc(c.doc) + "'" : "") + ">" + esc(c.icon) + " " + esc(c.name)
        + "<span class='lc-ins-cls'>: " + esc(c.cls) + "</span></div>";
      /* labels speak the diagram's dialect: Capitalized, type-emoji prefixed */
      function cap(n) { n = String(n).replace(/_/g, " "); return n.charAt(0).toUpperCase() + n.slice(1); }
      /* names="code": the names as the class writes them — `distance`,
         `come()` — so a card reads like the code it stands for (Michel,
         2026-10-12: "non capitalized to keep it closer to the code") */
      var codeNames = host.getAttribute("data-lc-names") === "code";
      function label(n) { return codeNames ? String(n) : cap(n); }
      function tmoji(f) {
        if (f.ref) return "📦";
        if (f.secret) return "🔒";
        return { str: "🔤", int: "🔢", float: "🔢", bool: "🔘" }[f.t] || "🔤";
      }
      (c.fields || []).forEach(function (f) {
        if (f.state) return;
        var unit = f.unit ? " <span class='lc-ins-unit'>(" + esc(f.unit) + ")</span>" : "";
        /* A BIG FIELD shows a bit; › after its label opens the whole of it
           in a pane beside the card — text as text, links live, Python in
           the pad, a picture as a picture (Michel, 2026-11-25: "if the
           field is too big, we should only show a bit and have an
           additional pane (sidecar) that can open the full content, on
           demand (click on the field's '>' label postfix to zoom/dig)") */
        var big = isBig(f);
        h += "<div class='lc-ins-row'" + (f.hint ? " title='" + esc(f.hint) + "'" : "") + ">"
          + "<label>" + tmoji(f) + " " + esc(label(f.n)) + unit
          + (big ? "<a class='lc-ins-dig" + (host._lcSide === f.n ? " on" : "") + "' data-dig='" + esc(f.n)
                 + "' role='button' tabindex='0' title='open the whole content beside the card'>›</a>" : "")
          + "</label><div class='lc-ins-ctl'>";
        var dis = (f.ro || allRo) ? " disabled" : "";
        if (f.ref) {
          /* typed reference → picklist of live, type-compatible instances */
          h += "<select data-f='" + esc(f.n) + "' data-t='str' aria-label='" + esc(label(f.n)) + "'" + dis + "><option value=''>None</option>";
          (f.options || []).forEach(function (o) {
            h += "<option" + (o === f.v ? " selected" : "") + ">" + esc(o) + "</option>";
          });
          h += "</select><span class='lc-ins-ro'>:" + esc(f.ref) + "</span>";
        } else if (f.t === "bool") {
          h += "<input type='checkbox' data-f='" + esc(f.n) + "' data-t='bool'" + (f.v ? " checked" : "") + dis + ">";
        } else if (f.ro || allRo) {
          var w = window.lcWhen ? window.lcWhen(f.v) : null;      /* a stamp, on the reader's clock */
          /* a read-only value is grey, and that is enough: no lock beside it
             (Michel, 2026-11-25: "we don't need to display locks for r/o
             fields. the gray fontcolor should be enough") */
          h += "<span class='lc-ins-ro" + (big ? " lc-ins-more" : "") + "'" + (w ? " title='" + esc(w.utc) + "'" : "") + ">"
            + esc(w ? w.text : (big ? excerpt(f.v) : f.v)) + "</span>";
        } else if (f.enum) {
          h += "<select data-f='" + esc(f.n) + "' data-t='str' aria-label='" + esc(label(f.n)) + "'>";
          f.enum.forEach(function (o) {
            h += "<option" + (o === f.v ? " selected" : "") + ">" + esc(o) + "</option>";
          });
          h += "</select>";
        } else if ((f.t === "int" || f.t === "float") && f.min != null && f.max != null) {
          var step = f.step != null ? f.step : (f.t === "int" ? 1 : (f.max - f.min) / 100);
          h += "<input type='range' data-f='" + esc(f.n) + "' data-t='num' min='" + f.min
            + "' max='" + f.max + "' step='" + step + "' value='" + f.v + "'>"
            + "<output>" + esc(f.v) + "</output>";
        } else if (f.t === "int" || f.t === "float") {
          h += "<input type='number' data-f='" + esc(f.n) + "' data-t='num' value='" + esc(f.v) + "'>";
        } else {
          h += "<input type='" + (f.secret ? "password" : "text") + "' data-f='" + esc(f.n)
            + "' data-t='str' value='" + esc(f.v) + "'>";
        }
        h += "</div></div>";
      });
      (c.fields || []).forEach(function (f) {          /* the state axis closes the card */
        if (!f.state) return;
        h += "<div class='lc-ins-chips'><span class='lc-ins-axis'>🎛️ " + esc(label(f.n)) + "</span>";
        (f.enum || []).forEach(function (s) {
          h += "<span class='lc-ins-chip" + (s === f.v ? " active" : "") + "'>" + esc(String(s).replace(/_/g, " ")) + "</span>";
        });
        h += "</div>";
      });
      if ((c.methods || []).length) {
        h += "<div class='lc-ins-meths'>";
        c.methods.forEach(function (m) {
          /* the verb, not the mechanics: no end-state on the button — the
             destination lives in the tooltip (Michel, 2026-08-22; his
             original Lightcode drew them exactly so) */
          var gate = m.enabled ? (m.post ? "→ " + m.post : "") : "needs: " + (m.pre || []).join(" / ");
          var doc = m.doc || docs[c.cls + "." + m.n] || "";
          var tip = doc ? (doc + (gate ? " · " + gate : "")) : gate;
          h += "<button data-m='" + esc(m.n) + "'" + (m.enabled && !busy ? "" : " disabled")
            + (tip ? " title='" + esc(tip) + "'" : "") + ">" + esc(codeNames ? m.n + "()" : cap(m.n)) + "</button>";
        });
        if (busy) h += "<span class='lc-ins-spin' role='status' aria-label='running'></span>";
        h += "</div>";
      }
      h += "</div>";
    });
    if (d.error) h += "<div class='lc-ins-err'>⚠️ " + esc(d.error) + "</div>";
    host.innerHTML = h;
    drawSide(host);
  };

  /* a line an object adds to its card's console, any time (Object.note) */
  window._lcInspectorNote = function (name, text) {
    document.querySelectorAll("[data-lc-inspector]").forEach(function (host) {
      var shows = (host._lcLast && host._lcLast.cards || []).some(function (c) { return c.name === name; });
      var con = host._lcCon;
      if (!shows || !con) return;
      if (con.classList.contains("lc-empty")) { con.textContent = ""; con.classList.remove("lc-empty"); }
      con.textContent += (con.textContent && !/\n$/.test(con.textContent) ? "\n" : "") + text + "\n";
      con.scrollTop = con.scrollHeight;
    });
  };

  /* an object says it waits (Object.busy): every card showing it follows */
  window._lcInspectorBusy = function (name, on) {
    window._lcBusy = window._lcBusy || {};
    if (on) window._lcBusy[name] = 1; else delete window._lcBusy[name];
    document.querySelectorAll("[data-lc-inspector]").forEach(function (host) {
      var shows = (host._lcLast && host._lcLast.cards || []).some(function (c) { return c.name === name; });
      if (shows && !host._lcHold) window._lcInspectorRender(host.getAttribute("data-lc-inspector"), JSON.stringify(host._lcLast));
    });
    /* …and every card (form) showing it (2026-12-06) */
    if (window._lcFormBusy) document.querySelectorAll(".lc-form-verbs[data-obj]").forEach(function (bar) {
      if (bar.getAttribute("data-obj") === name) window._lcFormBusy(bar, on);
    });
  };

  /* ── the sidecar: a big field, whole, beside its card ─────────────────── */
  function isBig(f) {
    if (f.ref || f.state || f.enum || f.secret || typeof f.v !== "string") return false;
    return f.v.length > 60 || f.v.indexOf("\n") >= 0;
  }
  function excerpt(v) {
    var first = String(v).split("\n").filter(function (l) { return l.trim(); })[0] || "";
    return (first.length > 44 ? first.slice(0, 44) : first) + " …";
  }
  var IMG_EXT = /\.(png|jpe?g|gif|webp|svg)(\?.*)?$/i;
  function isUrl(l) { return /^https?:\/\/\S+$/.test(l); }
  function isRepoFile(l) { return /^https:\/\/api\.github\.com\/repos\/[^\/]+\/[^\/]+\/contents\//.test(l); }
  function sideKind(v) {
    var lines = String(v).split("\n").map(function (l) { return l.trim(); }).filter(Boolean);
    if (lines.length && lines.every(function (l) { return isRepoFile(l) || (isUrl(l) && IMG_EXT.test(l)); })) return "pictures";
    if (v.indexOf("\n") >= 0 && /^\s*(def |class |import |from \w[\w.]* import |if __name__|print\()/m.test(v)) return "python";
    return "text";
  }
  /* a file in a private repo is read with the reader's key, and shown as a
     picture when its first bytes say it is one — a name may lack its extension */
  function sniff(bytes) {
    var b = new Uint8Array(bytes.slice(0, 12));
    if (b[0] === 0x89 && b[1] === 0x50) return "image/png";
    if (b[0] === 0xff && b[1] === 0xd8) return "image/jpeg";
    if (b[0] === 0x47 && b[1] === 0x49) return "image/gif";
    if (b[0] === 0x52 && b[1] === 0x49 && b[8] === 0x57) return "image/webp";
    return "";
  }
  function repoPicture(url, slot) {
    var key = ""; try { key = localStorage.getItem("lc_ed_pat") || ""; } catch (e) {}
    var h = { Accept: "application/vnd.github.raw" };
    if (key) h.Authorization = "Bearer " + key;
    fetch(encodeURI(url), { headers: h }).then(function (r) {
      if (!r.ok) throw new Error("HTTP " + r.status);
      return r.arrayBuffer();
    }).then(function (buf) {
      var type = sniff(buf);
      if (!type) { slot.innerHTML = "<a href='" + esc(url) + "' target='_blank' rel='noopener'>" + esc(url.split("/").pop()) + "</a> — not a picture"; return; }
      var img = document.createElement("img");
      img.alt = decodeURIComponent(url.split("/").pop());
      img.src = URL.createObjectURL(new Blob([buf], { type: type }));
      slot.textContent = ""; slot.appendChild(img);
    }).catch(function (e) { slot.textContent = "⚠️ " + url.split("/").pop() + ": " + e.message; });
  }
  function drawSide(host) {
    var old = host.querySelector(".lc-ins-side"); if (old) old.remove();
    var name = host._lcSide; if (!name) return;
    var d = host._lcLast || {}, f = null;
    (d.cards || []).forEach(function (c) { (c.fields || []).forEach(function (x) { if (!f && x.n === name) f = x; }); });
    var side = document.createElement("div");
    side.className = "lc-ins-side";
    side.setAttribute("data-side", name);
    var title = String(name).replace(/_/g, " ");
    side.innerHTML = "<div class='lc-ins-side-head'><span>" + esc(title.charAt(0).toUpperCase() + title.slice(1))
      + "</span><button type='button' data-side-close='1' title='close' aria-label='close'>✕</button></div>";
    var body = document.createElement("div");
    side.appendChild(body);
    host.appendChild(side);
    var v = f && typeof f.v === "string" ? f.v : "";
    if (!v.trim()) { body.innerHTML = "<p class='lc-ins-side-empty'>Nothing here.</p>"; return; }
    var kind = sideKind(v);
    if (kind === "pictures") {
      v.split("\n").map(function (l) { return l.trim(); }).filter(Boolean).forEach(function (url) {
        var slot = document.createElement("div");
        slot.textContent = "⏳ " + url.split("/").pop();
        body.appendChild(slot);
        if (isRepoFile(url)) repoPicture(url, slot);
        else { slot.innerHTML = "<img alt='' src='" + esc(url) + "'>"; }
      });
    } else if (kind === "python") {
      /* the pad is THE Python editor: read-only here, and it still runs */
      var pre = document.createElement("pre");
      pre.className = "run";
      pre.setAttribute("readonly", "true");
      pre.setAttribute("title", title);
      var code = document.createElement("code");
      code.textContent = v;
      pre.appendChild(code);
      body.appendChild(pre);
      try { if (window.lcScanElement) window.lcScanElement(body); } catch (e) {}
    } else {
      var p = document.createElement("p");
      p.className = "lc-ins-side-text";
      p.innerHTML = esc(v).replace(/https?:\/\/[^\s<]+/g, function (u) {
        return "<a href='" + u + "' target='_blank' rel='noopener'>" + u + "</a>";
      });
      body.appendChild(p);
    }
  }

  /* run code with stdout routed to this widget's console; `echo` is the
     line the learner would have typed — `>>> lucky.come()` — so the card
     teaches the call it stands for */
  function runIn(host, mp, code, echo) {
    var buf = "", fr = window.lcFrames;
    window._lcMpyOut = function (t) { buf += t; };
    /* a verb may animate (time.sleep + os.system('clear')): the frames
       play in this console, like the editor's (pyrun.md, FRAMES) */
    if (fr && window.LC_FRAMES_ON) { try { runPy(mp, window.LC_FRAMES_ON); } catch (e) {} }
    if (host) host._lcHold = true;
    /* a verb's confetti waits for its last frame too (Michel, 2026-10-19:
       "Confetti should only appear at the end of the race") — the burst
       is queued while the verb runs and fired on release */
    var realBurst = window.lcConfetti, bursts = [];
    if (realBurst) window.lcConfetti = function (el) { bursts.push(el); };
    var released = false;
    function release() {
      if (!host || released) return;
      released = true;
      host._lcHold = false;
      var p = host._lcPending;
      host._lcPending = null;
      if (p) window._lcInspectorRender(host.getAttribute("data-lc-inspector"), p);
      if (realBurst) bursts.forEach(function (el) { try { realBurst(el); } catch (e) {} });
    }
    try { runPy(mp, code); } catch (e) { release(); throw e; } finally {
      if (realBurst) window.lcConfetti = realBurst;
      if (fr && window.LC_FRAMES_OFF) { try { runPy(mp, window.LC_FRAMES_OFF); } catch (e) {} }
      window._lcMpyOut = null;
    }
    var con = host && host._lcCon;
    if (!con || (!buf && !echo)) { release(); return; }
    if (con.classList.contains("lc-empty")) { con.textContent = ""; con.classList.remove("lc-empty"); }
    var before = con.textContent + (echo ? ">>> " + echo + "\n" : "");
    if (fr && fr.has(buf)) {
      fr.play(con, buf, function (scr) { con.textContent = scr; con.scrollTop = con.scrollHeight; }, before, release);
      return;
    }
    release();
    con._lcPlay = null;
    con.textContent = before + buf;
    con.scrollTop = con.scrollHeight;
  }
  function pySend(code, host, echo) {
    mpReady().then(function (mp) {
      try { runIn(host, mp, code, echo); } catch (e) { console.error("[lc-inspector]", e); }
    });
  }

  /* {: .dataset of="Learner" } — the bottom-up on-ramp meeting the contract:
     a values-only csv/yaml fence, hydrated into instances by the class,
     header validated against the Attrs, never declared twice. */
  function upgradeRows(el) {
    if (el.dataset.lcRowsDone) return;
    el.dataset.lcRowsDone = "1";
    var of = el.getAttribute("of") || "";
    var raw = (el.querySelector("code") || el).textContent;
    var host = document.createElement("div");
    host.className = "lc-rows-seed";
    if (el.id) host.setAttribute("data-lc-id", el.id);
    host.innerHTML = "<span style='font-size:.8em;color:#888'>🌱 seeding…</span>";
    el.parentNode.replaceChild(host, el);
    if (!of) { host.innerHTML = "<span style='font-size:.8em;color:#b00'>⚠ rows needs of=\"SomeModel\"</span>"; return; }
    /* the IAL eats the fence's language class, so sniff the content:
       a first line of comma-separated bare words is csv; [ or { is json;
       anything else goes to yaml. format= overrides the sniff. */
    var fmt = el.getAttribute("format") || "";
    if (!fmt) {
      var head = (raw.trim().split("\n")[0] || "");
      fmt = /^[\[{]/.test(raw.trim()) ? "json"
          : (head.indexOf(",") > 0 && head.indexOf(":") < 0) ? "csv" : "";
    }
    window.lcParseDataText(raw, fmt).then(function (data) {
      if (!Array.isArray(data)) { host.innerHTML = "<span style='font-size:.8em;color:#b00'>⚠ rows must be a list</span>"; return; }
    var preamble = (document.getElementById("lc-steps-preamble") || {}).textContent || "";
      var tries = 0;
      (function attempt() {
        mpReady().then(function (mp) {
          try {
            runPy(mp, preamble + "\n_lc_rows_load(" + JSON.stringify(of) + "," + JSON.stringify(JSON.stringify(data)) + ")");
            host.innerHTML = "<span style='font-size:.8em;color:#3a7'>🌱 " + data.length + " " + esc(of) + " row(s) adopted</span>";
          } catch (e) {
            /* the class's own fence may still be on its way through mpReady */
            if (++tries < 25 && /NameError/.test(String(e))) { setTimeout(attempt, 400); return; }
            host.innerHTML = "<span style='font-size:.8em;color:#b00'>⚠ " + esc(String(e.message || e).slice(-260)) + "</span>";
          }
        });
      })();
    }, function (e) { host.innerHTML = "<span style='font-size:.8em;color:#b00'>⚠ " + esc(String(e.message || e)) + "</span>"; });
  }

  function upgradeInspector(el) {
    if (el.dataset.lcInsDone) return;
    el.dataset.lcInsDone = "1";
    var code = (el.querySelector("code") || el).textContent;
    var elid = el.id || ("_insp" + (++INS_N));
    var bind = el.getAttribute("bind") || "";
    var follow = el.getAttribute("follow") || "";
    var host = document.createElement("div");
    host.className = "lc-inspector";
    host.id = elid;
    host.setAttribute("data-lc-id", elid);
    host.setAttribute("data-lc-inspector", elid);
    /* follow= is a master/detail bond — data-bound-to is the attribute the
       x-ray already reads, so the inspector ⇄ grid pipe comes for free */
    if (follow) host.setAttribute("data-bound-to", follow);
    /* readonly="true": a MONITOR — identity fields come from the roster
       (Canvas owns them), so nothing here is typable; verbs stay live
       (Michel, 2026-08-24: the join wizard must not let name/email move) */
    if (el.getAttribute("readonly") === "true") host.setAttribute("data-lc-ro", "1");
    if (el.getAttribute("names") === "code") host.setAttribute("data-lc-names", "code");
    host.innerHTML = "<div class='lc-ins-loading'>⏳ Building the model widget…</div>";
    el.parentNode.replaceChild(host, el);
    var con = document.createElement("pre");
    con.className = "lc-pyrun-out lc-ins-console lc-empty";
    con.setAttribute("data-lc-console", elid);
    con.setAttribute("aria-live", "polite");
    con.textContent = "Press a button — what it prints lands here.";
    host.parentNode.insertBefore(con, host.nextSibling);
    if (el.getAttribute("readonly") === "true") con.hidden = true;   /* a monitor prints nothing */
    host._lcCon = con;

    /* widget edits → Python setters (validation lives there) */
    host.addEventListener("change", function (ev) {
      var t = ev.target, f = t.getAttribute && t.getAttribute("data-f");
      if (!f) return;
      var card = t.closest("[data-card]"); if (!card) return;
      var v = t.type === "checkbox" ? t.checked : (t.getAttribute("data-t") === "num" ? Number(t.value) : t.value);
      var shown = typeof v === "string" ? JSON.stringify(v) : (v === true ? "True" : v === false ? "False" : String(v));
      pySend("_lc_inspect_set(" + JSON.stringify(elid) + "," + JSON.stringify(card.getAttribute("data-card"))
        + "," + JSON.stringify(f) + "," + JSON.stringify(JSON.stringify(v)) + ")",
        host, card.getAttribute("data-card") + "." + f + " = " + shown);
    });
    host.addEventListener("input", function (ev) {   /* live slider label */
      var t = ev.target;
      if (t.type === "range" && t.nextElementSibling) t.nextElementSibling.textContent = t.value;
    });
    function dig(ev) {
      var a = ev.target.closest && ev.target.closest(".lc-ins-dig");
      if (a) {
        ev.preventDefault();
        host._lcSide = host._lcSide === a.getAttribute("data-dig") ? null : a.getAttribute("data-dig");
        host.querySelectorAll(".lc-ins-dig").forEach(function (x) { x.classList.toggle("on", x.getAttribute("data-dig") === host._lcSide); });
        drawSide(host);
        return true;
      }
      if (ev.target.closest && ev.target.closest("[data-side-close]")) {
        host._lcSide = null;
        host.querySelectorAll(".lc-ins-dig.on").forEach(function (x) { x.classList.remove("on"); });
        drawSide(host);
        return true;
      }
      return false;
    }
    host.addEventListener("keydown", function (ev) { if (ev.key === "Enter" || ev.key === " ") dig(ev); });
    host.addEventListener("click", function (ev) {
      if (dig(ev)) return;
      var b = ev.target.closest("button[data-m]");
      if (!b || b.disabled) return;
      var card = b.closest("[data-card]"); if (!card) return;
      pySend("_lc_inspect_call(" + JSON.stringify(elid) + "," + JSON.stringify(card.getAttribute("data-card"))
        + "," + JSON.stringify(b.getAttribute("data-m")) + ")",
        host, card.getAttribute("data-card") + "." + b.getAttribute("data-m") + "()");
    });

    var preamble = (document.getElementById("lc-steps-preamble") || {}).textContent || "";
    /* source="<model-id>": the code lives in a MODEL BLOCK — the page's own
       structure — and this widget only points at it: wait for that block to
       run, then show one specimen per class it declared (Michel, 2026-08-24). */
    var source = el.getAttribute("source") || "";
    if (source) {
      host.setAttribute("data-bind", source);   // the x-ray's source pipe
      mpReady().then(function () {
        var tries = 0;
        (function waitM() {
          if ((window._lcModelReady || {})[source]) {
            /* bind= alongside source=: the model is the WHEN, the names are
               the WHAT — cards for its live singletons, not specimens */
            var bindNow = function () {
              pySend(bind
                ? "_lc_inspect_bind_names(" + JSON.stringify(elid) + "," + JSON.stringify(bind) + ")"
                : "_lc_inspect_bind_decl(" + JSON.stringify(elid) + "," + JSON.stringify(source) + ")");
            };
            bindNow();
            /* an editable model re-ran (▶ Apply): its new objects, its new classes */
            document.addEventListener("lc-model-rerun", function (ev) { if (ev.detail === source && host.isConnected) bindNow(); });
          } else if (++tries < 150) setTimeout(waitM, 120);
          else host.innerHTML = "<div class='lc-ins-err'>⚠️ model block #" + esc(source) + " never ran</div>";
        })();
      }).catch(function () {
        host.innerHTML = "<div class='lc-ins-err'>⚠️ Python runtime failed to load</div>";
      });
      return;
    }
    /* follow="<grid-id>": the inspector waits for the CLAIMED grid's
       selection and binds that row's instance — the detail form is the
       object itself, verbs and all (Michel, 2026-08-22: one SSOT). */
    var tail = follow ? "\n"
      : bind
      ? "\n_lc_inspect_bind_names(" + JSON.stringify(elid) + ", " + JSON.stringify(bind) + ")\n"
      : "\n_lc_inspect_bind_new(" + JSON.stringify(elid) + ")\n";
    mpReady().then(function (mp) {
      try {
        runIn(host, mp, preamble + "\n_LC_NEW[:] = []\n_LC_CLS_SNAP = set(_CLASSES)\n" + code + classicReg(code) + tail);
        if (follow) {
          host.innerHTML = "<div class='lc-ins-loading'>👉 click a row to open its object</div>";
          if (window.lcMasterDetail) window.lcMasterDetail.subscribe(follow, function (row) {
            if (!row) return;
            /* A DATASET ROW HAS NO OBJECT: it opens as a read card — every field,
               the long ones as paragraphs (Michel, 2026-11-10: "which narration?
               which inspector???" — the desk's module rows are a plain dataset
               since the 9th and the inspector stayed on its hint). */
            if (!row.obj) { host.innerHTML = rowCard(row); return; }
            pySend("_lc_inspect_bind_names(" + JSON.stringify(elid) + "," + JSON.stringify(String(row.obj)) + ")");
          });
        }
        /* page diagrams redraw so freshly-declared classes join the picture */
        document.dispatchEvent(new CustomEvent("lc-model-changed"));
      }
      catch (e) {
        host.innerHTML = "<div class='lc-ins-err'>⚠️ " + esc(e.message || e) + "</div>";
        console.error("[lc-inspector]", e);
      }
    }).catch(function (e) {
      host.innerHTML = "<div class='lc-ins-err'>⚠️ Python runtime failed to load</div>";
      console.error("[lc-inspector]", e);
    });
  }

  /* a plain row as a read card: short values in a two-column list, long texts
     (a story, a narration) as paragraphs under their name, in the row's order */
  function rowCard(row) {
    var keys = Object.keys(row).filter(function (k) { return k[0] !== "_" && row[k] !== undefined && row[k] !== null && String(row[k]) !== "" && !/^[\[{]/.test(String(row[k])); });
    var short = keys.filter(function (k) { return String(row[k]).length <= 60; }), long = keys.filter(function (k) { return String(row[k]).length > 60; });
    var html = "<div class='lc-ins-row' data-row-card='1'>";
    if (short.length) html += "<dl class='lc-ins-dl'>" + short.map(function (k) { return "<dt>" + esc(k) + "</dt><dd>" + esc(String(row[k])) + "</dd>"; }).join("") + "</dl>";
    long.forEach(function (k) { html += "<h4 class='lc-ins-h'>" + esc(k) + "</h4><p class='lc-ins-p' data-field='" + esc(k) + "'>" + esc(String(row[k])) + "</p>"; });
    return html + "</div>";
  }

  /* ── the MODEL block: the page's classes as a first-class structural
     element. {: .model #id } on a python fence — the code STAYS VISIBLE
     (it IS the declaration), runs once in the shared interpreter, and
     records what it declared so inspectors can point at it with source=
     and the Blocks tab shows it as a key piece (Michel, 2026-08-24). */
  /* DOCSTRING ICONS (Michel, 2026-10-17, register P4): a one-line docstring
     that starts with an emoji gives a class or a method its icon, the rest
     its description — """🔔 Remind the walker.""". The menus, the form's
     buttons and the grid's title wear them. MicroPython drops docstrings, so
     they are read here, from the text, before it runs. */
  var DOCS = window.lcDocs = window.lcDocs || {};
  var EMOJI = /^((?:\p{Extended_Pictographic}|\p{Emoji_Presentation})(?:\uFE0F|\u200D(?:\p{Extended_Pictographic}|\p{Emoji_Presentation})|[\u{1F3FB}-\u{1F3FF}])*)\s*([\s\S]*)$/u;
  function docSplit(t) {
    t = String(t).trim();   /* """ 💰 Buys time""" — a space before the emoji is fine (Michel, 2026-10-17) */
    var m = EMOJI.exec(t);
    return m ? { icon: m[1], text: m[2].trim() } : { icon: "", text: t.trim() };
  }
  /* a class's @property blocks, as written, for a client to run (display
     only); a block that reaches beyond its row is not sent */
  var PROP_UNSAFE = /\bimport\b|\bjs\b|__|\beval\b|\bexec\b|\bopen\s*\(|\bglobals\b|\blocals\b|\bgetattr\b|\bsetattr\b|\bcompile\b/;
  function propsSrcOf(code, cls) {
    var lines = String(code || "").split("\n"), out = [], inCls = false, clsInd = 0, i = 0;
    for (; i < lines.length; i++) {
      var c = /^(\s*)class\s+(\w+)/.exec(lines[i]);
      if (c) { inCls = c[2] === cls; clsInd = c[1].length; continue; }
      if (!inCls) continue;
      if (lines[i].trim() && (lines[i].match(/^\s*/)[0].length <= clsInd)) { inCls = false; continue; }
      if (!/^\s*@property\s*$/.test(lines[i])) continue;
      /* @property, its def, then every line indented deeper than the def */
      var ind = lines[i].match(/^\s*/)[0].length, block = [lines[i]], j = i + 1;
      if (j < lines.length && /^\s*def\s/.test(lines[j])) { block.push(lines[j]); j++; }
      for (; j < lines.length; j++) {
        var L = lines[j];
        if (L.trim() && L.match(/^\s*/)[0].length <= ind) break;
        block.push(L);
      }
      while (block.length && !block[block.length - 1].trim()) { block.pop(); j--; }
      var text = block.join("\n");
      if (!PROP_UNSAFE.test(text.replace(/("""|\'\'\')[\s\S]*?\1/g, ""))) out.push(text.replace(new RegExp("^ {" + ind + "}", "mg"), "    "));
      i = j - 1;
    }
    return out.join("\n");
  }
  window.lcPropsSrcOf = propsSrcOf;
  function readDocs(code) {
    var lines = code.split("\n"), cur = null;
    var docAfter = function (i) {
      for (var k = i + 1; k < lines.length; k++) {
        if (!lines[k].trim()) continue;
        var m = /^\s*(?:\"\"\"|''')(.*?)(?:\"\"\"|''')\s*$/.exec(lines[k]);
        return m ? m[1] : null;
      }
      return null;
    };
    lines.forEach(function (ln, i) {
      var c = /^class\s+(\w+)\s*(?:\(([^)]*)\))?\s*:/.exec(ln);
      if (c) {
        cur = c[1];
        var d = docAfter(i), sp = d == null ? { icon: "", text: "" } : docSplit(d);
        DOCS[cur] = { icon: sp.icon, text: sp.text, base: ((c[2] || "").split(",")[0] || "").trim(), m: {}, props: [] };
        return;
      }
      var f = /^\s+def\s+(\w+)\s*\(/.exec(ln);
      if (f && cur) {
        var d2 = docAfter(i); if (d2 != null) DOCS[cur].m[f[1]] = docSplit(d2);
        /* @property on the line above: a computed column, in the order written */
        for (var b = i - 1; b >= 0 && /^\s*@/.test(lines[b]); b--) {
          if (/^\s*@property\s*$/.test(lines[b]) && DOCS[cur].props.indexOf(f[1]) < 0) {
            DOCS[cur].props.push(f[1]);
            /* def mine(self) -> bool: the diagram draws the type's icon */
            var rt = /\)\s*->\s*([\w.]+)\s*:/.exec(ln);
            if (rt) (DOCS[cur].ptypes = DOCS[cur].ptypes || {})[f[1]] = rt[1];
          }
          /* @who.setter: the column is typed in, through the setter */
          /* …and only when its def keeps the property's name: @who.setter over
             def setwho makes a second property, who stays read-only (Michel,
             2026-10-18) — that slip is kept, to be said in plain words */
          var st = /^\s*@(\w+)\.setter\s*$/.exec(lines[b]);
          if (st && st[1] === f[1]) (DOCS[cur].setters = DOCS[cur].setters || {})[st[1]] = 1;
          else if (st) (DOCS[cur].badSetters = DOCS[cur].badSetters || {})[st[1]] = f[1];
        }
      }
    });
  }
  /* a property's return hint (-> bool), up the bases, or "" */
  window.lcPropType = function (cls, prop) {
    var d = DOCS[cls], n = 0;
    while (d && n++ < 8) { if (d.ptypes && d.ptypes[prop]) return d.ptypes[prop]; d = DOCS[d.base]; }
    return "";
  };
  /* the @property names a class (and its bases) declare, as written */
  window.lcPropsOf = function (cls) {
    var out = [], d = DOCS[cls], n = 0;
    var chain = [];
    while (d && n++ < 8) { chain.unshift(d); d = DOCS[d.base]; }
    chain.forEach(function (x) { (x.props || []).forEach(function (p) { if (out.indexOf(p) < 0) out.push(p); }); });
    return out;
  };
  /* does a property of the class (or a base) have a setter — MicroPython's
     property does not say, the source does */
  /* a setter written under another name: what it was called, or "" */
  window.lcBadSetter = function (cls, prop) {
    var d = DOCS[cls], n = 0;
    while (d && n++ < 8) { if (d.badSetters && d.badSetters[prop]) return d.badSetters[prop]; d = DOCS[d.base]; }
    return "";
  };
  window.lcHasSetter = function (cls, prop) {
    var d = DOCS[cls], n = 0;
    while (d && n++ < 8) { if (d.setters && d.setters[prop]) return true; d = DOCS[d.base]; }
    return false;
  };
  /* a class's doc, or a method's — found up the class's bases */
  /* an imported class wears its server's docstrings — icons and words of the
     class and of each verb travel with the spec (Michel, 2026-11-01: "how
     come the icons are not available in the client, while the new method is?") */
  window.lcSetDoc = function (name, doc) {
    if (!doc || typeof doc !== "object") return;
    DOCS[name] = { icon: doc.icon || "", text: doc.text || "", base: "", m: doc.m || {}, props: doc.props || [] };
  };
  /* what a guard says (Michel, 2026-12-02): guard=_taken_by_me arrives as
     "_taken_by_me()" — MicroPython keeps no docstrings, the page's reading
     of the class does: "its taker"; an expression says itself */
  window.lcGuardSaid = function (cls, g) {
    var m = /^([A-Za-z_]\w*)\(\)$/.exec(String(g || "")), d = m && window.lcDocOf(cls, m[1]);
    return d && d.text ? d.text : String(g || "");
  };
  window.lcDocOf = function (cls, method) {
    var d = DOCS[cls], n = 0;
    while (d && n++ < 8) {
      if (!method) return d;
      if (d.m[method]) return d.m[method];
      d = DOCS[d.base];
    }
    return null;
  };

  /* THE CLASSIC READER (Michel, 2026-11-06): a plain class, read from its
     own lines — what __init__ sets (self.x = …), the state attribute (the one
     an assert names, else state/status) and, per method, the first-line
     assert (the states it needs) and the last self.state = "…" (where it
     leads). Classes on Object are left to the model machinery. */
  function classicMeta(code) {
    var lines = String(code).split("\n"), out = [], cur = null, meth = null, byName = {};
    var strs = function (t) { var r = [], m, re = /(["'])((?:(?!\1).)*)\1/g; while ((m = re.exec(t))) r.push(m[2]); return r; };
    var typeOf = function (rhs, params) {
      rhs = rhs.trim();
      if (/^(["']).*\1$/.test(rhs)) return ["str", strs(rhs)[0]];
      if (/^-?\d+$/.test(rhs)) return ["int", parseInt(rhs, 10)];
      if (/^-?\d*\.\d+$/.test(rhs)) return ["float", parseFloat(rhs)];
      if (rhs === "True" || rhs === "False") return ["bool", rhs === "True"];
      if (/^\[/.test(rhs)) return ["list", null];
      if (params[rhs]) return params[rhs];
      return ["any", null];
    };
    var DOC = /^("""|''')(.*?)\1$/;
    var finish = function () {
      if (!cur) return;
      var st = [];
      var add = function (v) { if (v != null && st.indexOf(v) < 0) st.push(v); };
      add(cur.init);
      cur.methods.forEach(function (x) { x.pre.forEach(add); add(x.post); });
      cur.states = cur.sf ? st : [];
      out.push(cur); byName[cur.n] = cur;
    };
    lines.forEach(function (l) {
      var cm = /^class\s+(\w+)\s*(?:\(([^)]*)\))?\s*:/.exec(l);
      if (cm) {
        finish(); meth = null;
        var bases = (cm[2] || "").split(",").map(function (b) { return b.trim(); }).filter(Boolean);
        if (bases.some(function (b) { return !byName[b] && b !== "object"; })) { cur = null; return; }   /* Object & co: the model's */
        cur = { n: cm[1], bases: bases.filter(function (b) { return byName[b]; }), attrs: [], methods: [], sf: "", init: null, icon: "", doc: "" };
        cur.bases.forEach(function (b) {
          var B = byName[b];
          cur.attrs = B.attrs.slice(); cur.methods = B.methods.map(function (x) { return JSON.parse(JSON.stringify(x)); });
          cur.sf = B.sf; cur.init = B.init;
        });
        return;
      }
      if (!cur) return;
      if (/^\S/.test(l)) { finish(); cur = null; meth = null; return; }
      var dm = /^    def\s+(\w+)\s*\(([^)]*)\)/.exec(l);
      if (dm) {
        var params = {};
        dm[2].split(",").forEach(function (p) {
          var pm = /^\s*(\w+)\s*(?::\s*(\w+))?\s*(?:=\s*(.+))?$/.exec(p);
          if (!pm || pm[1] === "self") return;
          var t = pm[2] || (pm[3] ? typeOf(pm[3], {})[0] : "any"), d = pm[3] ? typeOf(pm[3], {})[1] : null;
          params[pm[1]] = [{ str: "str", int: "int", float: "float", bool: "bool", list: "list" }[t] || (/^[A-Z]\w*$/.test(t) ? t : "any"), d];
        });
        meth = { n: dm[1], pre: [], post: null, doc: "", first: true, params: params };
        /* a _private method is no button (Michel, 2026-11-06: "declare Order._pay
           private, so no button for it") — but its transition is still drawn */
        if (dm[1].charAt(0) === "_" && dm[1].slice(0, 2) !== "__") meth.hidden = true;
        if (dm[1].slice(0, 2) !== "__") {
          var had = cur.methods.filter(function (x) { return x.n === dm[1]; })[0];
          if (had) cur.methods.splice(cur.methods.indexOf(had), 1);
          cur.methods.push(meth);
        }
        return;
      }
      var body = l.trim();
      if (!body) return;
      if (!meth) {   /* the class's own docstring: its icon and its words */
        var cd = DOC.exec(body);
        if (cd && !cur.doc) { cur.doc = cd[2]; var ic = /^(\S+)\s/.exec(cd[2]); if (ic && !/\w/.test(ic[1])) cur.icon = ic[1]; }
        return;
      }
      var ds = DOC.exec(body);
      if (ds && meth.first && !meth.doc) { meth.doc = ds[2]; return; }
      var am = /^assert\s+self\.(\w+)\s*(==|in)\s*(.+)$/.exec(body);
      if (meth.first && am) {
        var rhs = am[3];
        if (am[2] === "==") meth.pre = strs(rhs).slice(0, 1);
        else { var lm = /^\[([^\]]*)\]/.exec(rhs.trim()); meth.pre = lm ? strs(lm[1]) : []; }
        if (!cur.sf) cur.sf = am[1];
        meth.first = false;
        return;
      }
      meth.first = false;
      var sm = /^self\.(\w+)\s*(?::\s*(\w+))?\s*=\s*(.+)$/.exec(body);
      if (sm) sm = [sm[0], sm[1], sm[3], sm[2]];   /* [_, name, value, hint] — a hint says the type */
      if (!sm) return;
      if (meth.n === "__init__") {
        var tv = typeOf(sm[2], meth.params);
        if (sm[3]) tv = [{ str: "str", int: "int", float: "float", bool: "bool", list: "list" }[sm[3]] || (/^[A-Z]\w*$/.test(sm[3]) ? sm[3] : "any"), tv[1]];
        if (!cur.attrs.some(function (a) { return a.n === sm[1]; })) cur.attrs.push({ n: sm[1], t: tv[0], d: tv[1] });
        if ((sm[1] === "state" || sm[1] === "status") && /^(["'])/.test(sm[2].trim())) {
          if (!cur.sf) cur.sf = sm[1];
          if (sm[1] === cur.sf) cur.init = strs(sm[2])[0];
        }
      } else if ((sm[1] === cur.sf || (!cur.sf && (sm[1] === "state" || sm[1] === "status"))) && /^(["'])/.test(sm[2].trim())) {
        if (!cur.sf) cur.sf = sm[1];
        meth.post = strs(sm[2])[0];
      }
    });
    finish();
    out.forEach(function (c) { c.methods.forEach(function (x) { delete x.first; delete x.params; }); });
    return out;
  }
  function classicReg(code) {
    var meta = classicMeta(code);
    return meta.length ? "\n_lc_classic_reg(" + JSON.stringify(JSON.stringify(meta)) + ")\n" : "";
  }
  window.lcClassicMeta = classicMeta;

  /* THE EDITABLE MODEL'S EDITOR IS THE PAD (Michel, 2026-11-06: "it should
     not create new components without asking permission … kiss and frugal,
     reduce cognitive load, maintenance burden"): the fence becomes the one
     Python editor of the site (pyrun.md) in apply mode — colours, gutter,
     💡 completion, 💬 subtitles, ▶ Apply in ▶ Run's place, ↺ Starter beside
     it. Its root is lc-pyrun-<id>, so a tutor bound="<id>" reads the classes
     and the last verdict as it reads any program. */
  function modelEditor(el, mid, starter) {
    if (el._lcEd) return el._lcEd.value;
    if (!window.lcBuildRunner) { console.error("[lc-model] no pad on this page (pyrun.md)"); return starter; }
    var key = "lc_model_edit:" + ((location.hash.match(/src=([^&]+)/) || [])[1] || location.pathname) + ":" + mid;
    /* A KEPT EDIT BELONGS TO ITS STARTER (Michel, 2026-11-06: the page
       turned classic, his browser kept showing the old Attr/@transition
       classes): the edit is stored with a fingerprint of the starter it was
       made on; a new starter wins, the old edit stays one click away. */
    var fp = function (t) { var h = 0; for (var i = 0; i < t.length; i++) h = (h * 31 + t.charCodeAt(i)) | 0; return String(h); };
    var saved = null, stale = null;
    try {
      var raw = localStorage.getItem(key), rec = null;
      try { rec = raw ? JSON.parse(raw) : null; } catch (e) { rec = null; }
      if (rec && typeof rec === "object" && rec.code != null) {
        if (rec.starter === fp(starter)) saved = rec.code; else stale = rec.code;
      } else if (raw) stale = raw;          /* the first format: no fingerprint, so an older starter */
    } catch (e) {}
    function apply(code) {
      try { if (code === starter) localStorage.removeItem(key); else localStorage.setItem(key, JSON.stringify({ starter: fp(starter), code: code })); } catch (e) {}
      var c = el.querySelector("code") || el;
      c.textContent = code;
      delete el.dataset.lcModelDone;
      upgradeModel(el);
    }
    var opts = { id: mid, code: saved != null ? saved : starter, rows: 0, apply: apply,
                 title: el.getAttribute("title") || "🧬 your classes" };
    var wrap = window.lcBuildRunner(opts);
    wrap.classList.add("lc-model-ed");
    wrap.removeAttribute("data-lc-id");       /* self.page.<id> is the model, not its editor */
    wrap.setAttribute("data-lc-model-ed", mid);
    el.parentNode.insertBefore(wrap, el);
    el.style.display = "none";
    window.lcAttachRunner(wrap.id, opts);
    var ta = wrap.querySelector(".lc-pyrun-code");
    var showStale = function () {};
    if (stale != null && stale !== starter) {
      showStale = function () {               /* the link outlives the first ▶ Apply's "applied" */
        var st = wrap.querySelector(".lc-pyrun-status");
        st.innerHTML = "🆕 new starter — <a href='#' class='lc-model-old'>your earlier version</a>";
        st.querySelector(".lc-model-old").addEventListener("click", function (ev) {
          ev.preventDefault(); wrap._lcSetCode(stale); showStale = function () {};
        });
      };
      showStale();
    }
    wrap.querySelector(".lc-pyrun-reset").addEventListener("click", function () {
      if (ta.value !== starter && !confirm("Put the starter back? Your classes here are replaced.")) return;
      wrap._lcSetCode(starter); apply(starter);
    });
    el._lcEd = ta;
    el._lcAfterRun = function (err, names) {
      wrap._lcSetOut(err ? "⚠️ " + err : "✅ applied: " + (names || []).join(", "), !!err);
      showStale();
      if (!err) try { document.dispatchEvent(new CustomEvent("lc-model-rerun", { detail: mid })); } catch (e) {}
    };
    var c0 = el.querySelector("code") || el;
    c0.textContent = ta.value;
    return ta.value;
  }

  function upgradeModel(el) {
    if (el.dataset.lcModelDone) return;
    el.dataset.lcModelDone = "1";
    /* THE REMOTE MODEL IS A LINK (Michel, 2026-10-20): [the demo](lc://demo)
       {: .model #m } imports the classes and functions another running page
       exports — no Python on this side */
    var lnk = el.tagName !== "PRE" && el.querySelector("a[href^='lc://']");
    if (lnk) { importModel(el, lnk.getAttribute("href")); return; }
    var code = (el.querySelector("code") || el).textContent;
    var mid = el.id || ("_model" + (++INS_N));
    el.setAttribute("data-lc-id", mid);
    el.classList.add("lc-model");
    /* editable="true": THE CLASSES ARE THE STUDENT'S TO WRITE, no pad
       (Michel, 2026-11-06, Python Module 11: "the python editors can define
       classes with states, colors, emojis, and allow UI components to
       follow"). The fence becomes an editor; ▶ Apply re-runs the classes in
       place and every grid, card and inspector on them follows. The edit is
       kept in this browser (the course is account-free); ↺ is the starter. */
    if (el.getAttribute("editable") === "true") code = modelEditor(el, mid, code);
    /* A CLASS IS A DATASET (Michel, 2026-10-15): class Family(Object,
       source="reservations") — MicroPython takes no keyword on a class line,
       so the runner lifts it: the class is declared plain, then bound to its
       list; the list's later moves (arrival, a bare edit) re-sync the objects. */
    var sourced = [], rules = [];
    /* the class line's knobs — source=, and who reads and who writes its rows
       through a door: read= / write= = all · signed_in · own (Michel,
       2026-11-01, "go owners"). MicroPython takes no keyword on a class
       line: they are lifted here and set after the body. */
    code = code.replace(/^([ \t]*)class\s+(\w+)\s*\(([^)]*)\)\s*:/mg, function (all, ind, name, inside) {
      var kw = {}, rest = [];
      inside.split(",").forEach(function (part) {
        var k = /^\s*(source|read|write)\s*=\s*(["'])([^"']*)\2\s*$/.exec(part);
        if (k) kw[k[1]] = k[3]; else if (part.trim()) rest.push(part.trim());
      });
      if (!kw.source && !kw.read && !kw.write) return all;
      if (kw.source) sourced.push([name, kw.source]);
      if (kw.read || kw.write) rules.push([name, kw.read || "", kw.write || ""]);
      return ind + "class " + name + "(" + rest.join(", ") + "):";
    });
    /* A MODEL ON A DATABASE (Michel, 2026-10-17, register P3):
       {: .model source="shelter" } — each class of Object is its table
       (Walk ↔ walk, FosterFamily ↔ foster_family); source= names the table
       only when it is named otherwise. No dataset to declare. */
    /* ONE WORD, source= (Michel, 2026-10-17, register P6: "more polymorphic,
       while reducing the cognitive load"): a .database → a table per class;
       a list → the model's one class wears it (several: the page says which
       question to answer); a class's own source= always wins */
    var mSrc = el.getAttribute("source") || "";
    var mEl = mSrc ? document.getElementById(mSrc) : null;
    var isDbSrc = !!mSrc && (!!(window.lcDatabases || {})[mSrc] || !!(mEl && /(^|\s)(lc-)?database(\s|$)/.test(mEl.className)));
    var dbAttr = isDbSrc ? mSrc : "";
    var srcWarn = "";
    if (mSrc && !isDbSrc) {
      var plain = [];
      code.replace(/^class\s+(\w+)\s*\(\s*Object\s*\)\s*:/mg, function (_, name) {
        if (!sourced.some(function (p) { return p[0] === name; })) plain.push(name);
        return _;
      });
      if (plain.length === 1) sourced.push([plain[0], mSrc]);
      else if (plain.length > 1) srcWarn = "source=\"" + mSrc + "\" is one list — which class wears it? Put source= on that class.";
    }
    if (dbAttr && window.lcDatabaseTable) {
      sourced = sourced.map(function (p) {
        return document.getElementById(p[1]) ? p : [p[0], window.lcDatabaseTable(dbAttr, p[1], el)];
      });
      code.replace(/^class\s+(\w+)\s*\(\s*Object\s*\)\s*:/mg, function (_, name) {
        if (!sourced.some(function (p) { return p[0] === name; })) {
          var table = name.replace(/([a-z0-9])([A-Z])/g, "$1_$2").toLowerCase();
          sourced.push([name, window.lcDatabaseTable(dbAttr, table, el)]);
        }
        return _;
      });
    }
    var bind = rules.map(function (r) { return "\n_lc_rules(" + r.map(function (x) { return JSON.stringify(x); }).join(", ") + ")"; }).join("") +
      sourced.map(function (p) { return "\n_lc_source_bind(" + JSON.stringify(p[0]) + ", " + JSON.stringify(p[1]) + ")"; }).join("");
    sourced.forEach(function (p) {
      var L = window.lcDatasetListeners = window.lcDatasetListeners || {};
      var sync = function () {
        if (window._lcModelWriting) return;   /* our own write-back, not a move */
        pySend("_lc_source_sync(" + JSON.stringify(p[1]) + ")");
      };
      sync._lcEl = el;                        /* gone with its block (dataset.md) */
      (L[p[1]] = L[p[1]] || []).push(sync);
    });
    readDocs(code);
    var preamble = (document.getElementById("lc-steps-preamble") || {}).textContent || "";
    /* THE SAME CLASSES ARE NOT RE-RUN. A pad re-renders on every pause in
       typing; re-running the runtime and the classes each time froze the
       typing (Michel, 2026-10-16). When every class this block declares was
       last declared by this very text, the classes stand: only the lists are
       re-bound (their rows were re-read) and the page republished. */
    var names = [], nm, reCls = /^[ \t]*class\s+(\w+)/mg;
    while ((nm = reCls.exec(code))) names.push(nm[1]);
    var by = window._lcClassBy = window._lcClassBy || {};
    var same = names.length && names.every(function (n) { return by[n] === code; });
    el.setAttribute("data-lc-classes", names.join(" "));
    if (sourced.length) el.setAttribute("data-bind", sourced[0][1]);   /* the x-ray's source pipe */
    /* the classes of a block that has left the page — and that no block on
       the page declares any more — are forgotten before this one runs */
    var blocks = window._lcModelEls = (window._lcModelEls || []).filter(function (b) { return b.el !== el; });
    var gone = [];
    blocks = blocks.filter(function (b) {
      if (b.el.isConnected) return true;
      b.names.forEach(function (n) { if (gone.indexOf(n) < 0) gone.push(n); });
      return false;
    });
    blocks.push({ el: el, names: names });
    window._lcModelEls = blocks;
    gone = gone.filter(function (n) {
      return names.indexOf(n) < 0 && !blocks.some(function (b) { return b.el.isConnected && b.names.indexOf(n) >= 0; });
    });
    var purge = gone.length ? gone.map(function (n) { delete by[n]; return "_lc_forget_class(" + JSON.stringify(n) + ")\n"; }).join("") : "";
    mpReady().then(function (mp) {
      if (same) {
        try {
          runPy(mp, purge + "_LC_DECL[" + JSON.stringify(mid) + "] = " + JSON.stringify(names) + "\n_LC_SRC[" + JSON.stringify(mid) + "] = " + JSON.stringify(code) + bind + "\n_lc_publish_all()\n");
          (window._lcModelReady = window._lcModelReady || {})[mid] = 1;
          document.dispatchEvent(new CustomEvent("lc-model-changed"));
          if (window.lcWarn) window.lcWarn(el, srcWarn);
          el._lcModelNames = names; el._lcModelCode = code;    /* a .server reads them */
          if (el._lcAfterRun) el._lcAfterRun("", names);
          return;
        } catch (e) { names.forEach(function (n) { delete by[n]; }); }
      }
      /* THE RUNTIME LOADS ONCE PER INTERPRETER (Michel, 2026-10-16: "a
         syntax error in the editor blocks the page"): each class edit in a
         pad re-ran the whole engine before the class — 0.7–1 s frozen per
         pause. Its registries survive anyway; the class runs alone after
         the first time. */
      var pre = window._lcModelPreIn === mp ? "" : preamble;
      try {
        if (purge) runPy(mp, purge);
        /* the fence's text is known BEFORE its classes run: the first publish
           already orders the verbs as written */
        runPy(mp, pre + "\n_LC_SNAP_M = set(_CLASSES)\n_LC_SRC[" + JSON.stringify(mid) + "] = " + JSON.stringify(code) + "\n" + code + classicReg(code) + bind +
          "\n_LC_DECL[" + JSON.stringify(mid) + "] = [n for n in _CLASSES if n not in _LC_SNAP_M or n in " + JSON.stringify(names) + "]\n" +
          "_LC_NEW[:] = []\n_lc_publish_all()\n");
        window._lcModelPreIn = mp;
        (window._lcModelReady = window._lcModelReady || {})[mid] = 1;
        names.forEach(function (n) { by[n] = code; });
        document.dispatchEvent(new CustomEvent("lc-model-changed"));
        if (window.lcWarn) window.lcWarn(el, srcWarn);
        el._lcModelNames = names; el._lcModelCode = code;      /* a .server reads them */
        if (el._lcAfterRun) el._lcAfterRun("", names);
      } catch (e) {
        names.forEach(function (n) { delete by[n]; });
        console.error("[lc-model]", e);
        if (el._lcAfterRun) el._lcAfterRun(window.lcPyError ? window.lcPyError(e, (window._lcModelPreIn === mp ? 0 : preamble.split("\n").length + 1) || 2) : String(e && e.message || e), names);
        /* a class that does not run says so beside itself, on ITS line —
           not only in the console (Michel, 2026-10-16) */
        if (pre) window._lcModelPreIn = null;
        if (window.lcWarn) window.lcWarn(el, window.lcPyError ? window.lcPyError(e, pre ? pre.split("\n").length + 1 : 2) : String(e));
      }
    }).catch(function (e) { console.error("[lc-model]", e); });
  }

  /* ── SERVER / CLIENT: two running pages, one browser (Michel, 2026-10-20;
     hq/architecture/distributed.md, "The simplest example"). Inside a page an
     id is free for its neighbours; reaching OTHER pages is an explicit
     intent, a line of its own: [the demo](lc://demo) {: .server #demo
     model="tally_model" }. The server joins a channel of that name and
     serves the model's classes and functions — spec and rows on follow and
     on every change; new, set, verb and a function call through the same
     door its own grid uses. Its id is a dataset: one row per request, the
     monitor is a grid on it. A client imports with the same link on a
     .model: its grids, forms and buttons never know where the object lives.
     One server per name: a newcomer claims, the holder says taken, the
     newcomer stands by. One loop, one queue, in order. Transport today: the
     browser's own channel (same site, same browser). */
  function lcChan(name) { return new BroadcastChannel("lc://" + name); }
  function upgradeServer(el) {
    if (el.dataset.lcServerDone) return;
    el.dataset.lcServerDone = "1";
    var lnk = el.querySelector("a[href^='lc://']"), m = lnk && /^lc:\/\/([\w.-]+)$/.exec(lnk.getAttribute("href") || "");
    var dm = lnk && /^lc:\/\/([\w.-]+(?::\d+)?)\/([\w.-]+)$/.exec(lnk.getAttribute("href") || "");
    if (dm) { doorServer(el, dm[1], dm[2]); return; }
    if (!m) { if (window.lcWarn) window.lcWarn(el, "a server is a link: [the demo](lc://<name>) {: .server #id model=\"<model id>\" }"); return; }
    var sid = el.id || ("_server" + (++INS_N));
    el.setAttribute("data-lc-id", sid); el.classList.add("lc-server");
    /* THE HOST ALREADY RUNS IT (Michel, 2026-10-22: "how come on site.md I
       see 6 grids? They are NOT in the source"). A page a host serves names
       the servers that host runs; this line is one of them, so it stands by
       — no second server in the tab, no lc:// link a browser cannot open —
       and says where it runs. The page shows as it is written, and its
       books read the host: the line follows lc://here/<name> under its own
       id, so site.pages, site.Visit, site.contract hold the host's rows
       (Michel, 2026-10-22, "That's all?" → "go"). */
    var hostRuns = document.querySelector('meta[name="lc-host-serves"]');
    if (hostRuns && ("," + hostRuns.getAttribute("content") + ",").indexOf("," + m[1] + ",") >= 0) {
      el.setAttribute("data-lc-hosted", "1");
      el.textContent = "📡 lc://" + m[1] + " — served by this host";
      el.title = (lnk.textContent || m[1]) + ": runs on the host this page came from, not in this tab";
      importModel(el, "lc://here/" + m[1]);
      return;
    }
    var want = el.getAttribute("model") || "";
    var modelOf = function () {
      if (want) return document.querySelector(".lc-model[data-lc-id='" + want + "']");
      var all = [].slice.call(document.querySelectorAll(".lc-model")).filter(function (e) { return !e.hasAttribute("data-lc-remote") && e.isConnected; });
      return all[0] || null;
    };
    /* born with the server, like delete() with an Object: demo.traffic,
       demo.clients, demo.contract (Michel, 2026-10-20: "the traffic dataset
       remains implicit and this bugs me") */
    ["traffic", "clients", "contract", "pages"].forEach(function (k) { window.lcSetDataset(sid + "." + k, []); });
    /* THE SIMPLEST SERVER SERVES PAGES (Michel, 2026-10-22): pages="<dataset id>"
       names rows of path and file; with it, no model is needed — the server
       stands with an empty contract and answers paths. */
    var pagesId = el.getAttribute("pages") || "";
    var tries = 0;
    (function wait() {
      /* pages= and no model=: a server of pages only — it never borrows the
         page's first model (Michel, 2026-10-22: the annex repeated the site's
         rows and contract), and it stands at once */
      if (pagesId && !want) { serveModel(el, m[1], sid, function () { return null; }, pagesId); return; }
      var me = modelOf();
      if (me && me._lcModelNames) { serveModel(el, m[1], sid, modelOf, pagesId); return; }
      if (++tries > 60) {
        if (pagesId) { serveModel(el, m[1], sid, function () { return null; }, pagesId); return; }
        if (window.lcWarn) window.lcWarn(el, "no model to serve" + (want ? ": #" + want : "") + " — a .model on this page, ready");
        return;
      }
      if (!want && !me && pagesId && tries > 4) { serveModel(el, m[1], sid, function () { return null; }, pagesId); return; }
      setTimeout(wait, 250);
    })();
  }
  /* A SERVER ON A DOOR (Michel, 2026-11-01: "a server side with a distant
     db, a business class exposing a model; a client pointing to the server
     with a grid on a class the server exposes"). [the shop](lc://<door>/shop)
     {: .server #shop model="shop_model" } — the address names a door (one
     Worker for every server page, packages/lc-door), not this tab: the page
     serves nothing itself; 🚀 ship registers the model there, with the
     shipper's GitHub token, and each class's table (the database line's
     address, public key and unlisted name). Clients import the same link. */
  function doorServer(el, host, name) {
    var sid = el.id || ("_server" + (++INS_N));
    el.setAttribute("data-lc-id", sid); el.classList.add("lc-server");
    el.setAttribute("data-lc-door", host + "/" + name);
    var a = el.querySelector("a");
    var say = el.querySelector(".lc-door-say");
    if (!say) { say = document.createElement("span"); say.className = "lc-door-say"; el.appendChild(document.createTextNode(" ")); el.appendChild(say); }
    if (a) a.textContent = "📡 lc://" + host + "/" + name;
    say.textContent = "— on the microserver: 🚀 ship registers the model";
    var base = (/^https?:\/\//.test(host) ? host : location.protocol + "//" + host) + "/lc/" + name;
    el._lcDoorRegister = function () {
      var want = el.getAttribute("model") || "";
      var mEl = want ? document.querySelector(".lc-model[data-lc-id='" + want + "']")
                     : [].slice.call(document.querySelectorAll(".lc-model")).filter(function (e) { return !e.hasAttribute("data-lc-remote"); })[0];
      var names = (mEl && mEl._lcModelNames) || [], classes = {}, tables = {}, contract = [], miss = [];
      names.forEach(function (n) {
        var s = (window.lcModels || {})[n]; if (!s) return;
        var dc = window.lcDocOf ? window.lcDocOf(n) : null;
        classes[n] = Object.assign({}, s, { doc: dc ? { icon: dc.icon, text: dc.text, m: dc.m } : null,
                                            props_src: propsSrcOf(mEl && mEl._lcModelCode, n) });
        var u = ((window.lcRemote || {})[s.src] || {}).unl;
        if (!u || !u.share || !u.base) { miss.push(n); return; }
        tables[n] = { base: u.base, key: u.key || "", share: u.share, tbl: u.tbl };
        var f = s.fields || {};
        contract.push({ name: n, kind: "class", signature: n + "(" + (s.order || Object.keys(f)).filter(function (k) { return f[k] && !f[k].hidden; }).join(", ") + ")" });
        window.lcTransOrder(s).forEach(function (v) { var t = s.transitions[v]; contract.push({ name: n + "." + v, kind: "verb", signature: n + "." + v + "()  " + (t.pre || []).join("/") + " → " + (t.post || "") }); });
      });
      if (!names.length) return Promise.reject(new Error("no model to serve" + (want ? ": #" + want : "")));
      if (miss.length) return Promise.reject(new Error(miss.join(", ") + ": not on a database yet — {: .model source=\"<database>\" }, its table read once"));
      var pat = ""; try { pat = localStorage.getItem("lc_ed_pat") || ""; } catch (e) {}
      if (!pat) return Promise.reject(new Error("sign in first: the microserver takes the model from its owner's GitHub token"));
      return fetch(base + "/register", { method: "POST", headers: { "Content-Type": "application/json", Authorization: "Bearer " + pat },
                                         body: JSON.stringify({ classes: classes, tables: tables, contract: contract }) })
        .then(function (r) { return r.json().catch(function () { return { ok: false, error: "HTTP " + r.status }; }); })
        .then(function (j) { if (!j.ok) throw new Error(j.error || "refused"); return j; });
    };
    var hhmm = function () { var d = new Date(), p = function (k) { return (k < 10 ? "0" : "") + k; }; return p(d.getHours()) + ":" + p(d.getMinutes()); };
    var onShip = function () {
      if (!el.isConnected) { window.removeEventListener("lc_shipped", onShip); return; }
      say.textContent = "— registering…";
      el._lcDoorRegister().then(function (j) {
        say.textContent = "— ✅ on the microserver, version " + j.version + " · " + j.classes.join(", ") + " · " + hhmm();
        el.setAttribute("data-lc-door-version", String(j.version));
      }, function (e) { say.textContent = "— ⚠️ " + e.message; el.setAttribute("data-lc-door-error", e.message); });
    };
    if (el._lcDoorShip) window.removeEventListener("lc_shipped", el._lcDoorShip);
    el._lcDoorShip = onShip;
    window.addEventListener("lc_shipped", onShip);
  }
  /* THE PAGES A SERVER SERVES (Michel, 2026-10-22): rows of path and file,
     like today's site — a path is a page, or a folder whose index.md answers
     the folder itself; a file is a repo path to the markdown (served as the
     site serves it, or through the runner when the server runs there), or
     another server (lc://<name>), which is asked in turn. */
  function pageRows(pagesId) {
    return ((window.lcDatasets || {})[pagesId] || []).filter(function (r) { return r && !r["⚠️"] && r.path != null; });
  }
  function resolvePage(rows, path) {
    var p = "/" + String(path || "").replace(/^\/+/, "");
    var best = null, bestLen = -1;
    rows.forEach(function (r) {
      var rp = ("/" + String(r.path || "").replace(/^\/+/, "")).replace(/\/+$/, ""), f = String(r.file || "").trim();   /* the root row reads "" */
      var folder = /\/$/.test(f) || /^lc:\/\/[\w.-]+$/.test(f);
      if (!folder && p.replace(/\/+$/, "") === rp) { if (rp.length > bestLen) { best = { file: f, rest: "" }; bestLen = rp.length; } return; }
      if (folder && (p === rp || p === rp + "/" || p.indexOf(rp + "/") === 0 || rp === "")) {
        var rest = rp === "" ? p.slice(1) : p.slice(rp.length + 1);
        if (rp.length >= bestLen) { best = { file: f, rest: rest }; bestLen = rp.length; }
      }
    });
    if (!best) return null;
    if (/^lc:\/\//.test(best.file)) return { via: best.file.replace(/^lc:\/\//, ""), path: "/" + best.rest };
    var f = best.file;
    if (/\/$/.test(f)) f += (best.rest === "" || /\/$/.test(best.rest)) ? best.rest + "index.md" : best.rest + (/\.md$/i.test(best.rest) ? "" : ".md");
    return { file: f };
  }
  function pageUrl(file) {
    /* the file as the browser reaches it: the runner's door when the server
       page runs there (a private repo), else the site's own path */
    var run = document.querySelector(".lc-run[data-lc-src-repo]");
    if (run && run.getAttribute("data-lc-src-repo")) return "/run.html#src=gh:" + run.getAttribute("data-lc-src-repo") + "/" + file;
    return "/" + file.replace(/^docs\//, "").replace(/\.md$/i, "");
  }
  function serveModel(el, name, sid, modelOf, pagesId) {
    /* ONE SERVER PER NAME PER PAGE (Michel, 2026-10-20: "each bump adds 8"):
       a pad or the editor re-renders its blocks, and every render had opened
       one more channel on the same name — a verb then ran once per stale
       listener. The newest render takes the name; the old one closes. */
    var exportsOf = function () { return String(el.getAttribute("exports") || "").split(",").map(function (x) { return x.trim(); }).filter(Boolean); };
    var reg = window._lcExports = window._lcExports || {};
    if (reg[name]) { try { reg[name].ch.close(); } catch (e) {} document.removeEventListener("lc-model-changed", reg[name].onChange); }
    var ch = lcChan(name), me = "srv-" + Math.random().toString(36).slice(2, 7);
    el._lcExport = ch;
    el.setAttribute("data-lc-export", name);
    var said = (reg[name] && reg[name].said) || 0, seen = (reg[name] && reg[name].seen) || {}, standby = false;
    var hhmm = function () { var d = new Date(), p = function (n) { return (n < 10 ? "0" : "") + n; }; return p(d.getHours()) + ":" + p(d.getMinutes()) + ":" + p(d.getSeconds()); };
    function client(from) {
      /* demo.clients: who follows, since when, last seen, how many requests */
      if (!from) return;
      var rows = (window.lcDatasets[sid + ".clients"] || []).filter(function (r) { return r && !r["⚠️"]; }).slice();
      var hit = rows.filter(function (r) { return r.id === from; })[0];
      if (!hit) { hit = { id: from, since: hhmm(), seen: hhmm(), requests: 0 }; rows.push(hit); }
      hit = Object.assign({}, hit, { seen: hhmm(), requests: (hit.requests || 0) + 1 });
      window.lcSetDataset(sid + ".clients", rows.map(function (r) { return r.id === from ? hit : r; }));
    }
    function traffic(what, from) {
      /* demo.traffic: one row per request — follow once per client, then its
         verbs, edits, New and calls; the heartbeat (ping) never; the last 50 rows stay */
      var rows = (window.lcDatasets[sid + ".traffic"] || []).filter(function (r) { return r && !r["⚠️"]; });
      rows.push({ n: ++said, at: hhmm(), from: from || "", what: what });
      reg[name] && (reg[name].said = said);
      window.lcSetDataset(sid + ".traffic", rows.slice(-50));
      client(from);
    }
    function funcsOf(code) {
      var f = [];
      String(code || "").replace(/^def\s+([A-Za-z]\w*)\s*\(([^)]*)\)/mg, function (_, n, args) { f.push({ n: n, sig: n + "(" + args.trim() + ")" }); return _; });
      return f;
    }
    function contractOf(classes, funcs) {
      /* demo.contract: what is served — name · kind · signature · doc — the
         interface without the implementation; the client mirrors it as m.contract */
      var rows = [], doc = function (c, v) { var d = window.lcDocOf ? window.lcDocOf(c, v) : null; return (d && d.text) || ""; };
      Object.keys(classes).forEach(function (c) {
        var m = classes[c], fields = (m.order || Object.keys(m.fields || {})).filter(function (k) { return m.fields[k] && !m.fields[k].hidden; });
        rows.push({ name: c, kind: "class", signature: c + "(" + fields.join(", ") + ")", doc: doc(c) });
        window.lcTransOrder(m).forEach(function (v) { rows.push({ name: c + "." + v, kind: "verb", signature: c + "." + v + "()  " + (m.transitions[v].pre || []).join("/") + " → " + (m.transitions[v].post || ""), doc: doc(c, v) }); });
        (m.verbs || []).forEach(function (v) { rows.push({ name: c + "." + v, kind: "verb", signature: c + "." + v + "()", doc: doc(c, v) }); });
      });
      funcs.forEach(function (f) { rows.push({ name: f.n, kind: "function", signature: f.sig, doc: "" }); });
      return rows;
    }
    function spec() {
      var mEl = modelOf(), names = (mEl && mEl._lcModelNames) || [], classes = {}, rows = {};
      names.forEach(function (n) {
        if ((window.lcModels || {})[n]) {
          var dc = window.lcDocOf ? window.lcDocOf(n) : null;
          classes[n] = Object.assign({}, window.lcModels[n], { doc: dc ? { icon: dc.icon, text: dc.text, m: dc.m } : null,
                                                             props_src: propsSrcOf(mEl && mEl._lcModelCode, n) });
          rows[n] = (window.lcDatasets || {})[n] || [];
        }
      });
      var funcs = funcsOf(mEl && mEl._lcModelCode), contract = contractOf(classes, funcs);
      /* exports="totals,cities": datasets and query results handed out by name, as on a host */
      var datasets = {};
      exportsOf().forEach(function (k) {
        var r = (window.lcDatasets || {})[k]; datasets[k] = Array.isArray(r) ? r : [];
        contract.push({ name: k, kind: "dataset", signature: k + "(" + Object.keys(datasets[k][0] || {}).join(", ") + ")", doc: "" });
      });
      window.lcSetDataset(sid + ".contract", contract);
      var pages = pagesId ? pageRows(pagesId) : [];
      var mine = JSON.stringify(pages);
      if (JSON.stringify((window.lcDatasets || {})[sid + ".pages"] || []) !== mine) window.lcSetDataset(sid + ".pages", JSON.parse(mine));
      return { t: "spec", name: name, classes: classes, funcs: funcs.map(function (f) { return f.n; }), contract: contract, rows: rows, pages: pages, datasets: datasets };
    }
    function servePage(d, from) {
      /* a client asks a path; the answer names the file and where the
         browser reaches it — or says what is not served. A file that is
         another server is asked in turn, the answer relayed as is. */
      traffic("page " + d.path, from);
      var hit = pagesId ? resolvePage(pageRows(pagesId), d.path) : null;
      var answer = function (ok, msg) { try { ch.postMessage(Object.assign({ t: ok ? "served" : "refused", id: d.id, path: d.path }, msg)); } catch (e) {} };
      if (!hit) { answer(false, { result: "lc://" + name + " serves no page " + d.path }); return; }
      if (!hit.via) { answer(true, { file: hit.file, url: pageUrl(hit.file) }); return; }
      var up = lcChan(hit.via), id = me + "#page#" + Math.random().toString(36).slice(2, 7), done = false;
      var quiet = setTimeout(function () { if (done) return; done = true; try { up.close(); } catch (e) {} answer(false, { result: "lc://" + hit.via + " answers nothing for " + hit.path }); }, 1500);
      up.onmessage = function (ev) {
        var r = ev.data || {};
        if (r.id !== id || done) return;
        done = true; clearTimeout(quiet); try { up.close(); } catch (e) {}
        answer(r.t === "served", r.t === "served" ? { file: r.file, url: r.url, via: hit.via } : { result: r.result });
      };
      try { up.postMessage({ t: "page", path: hit.path, id: id, from: me }); } catch (e) {}
    }
    var soon = null, last = "";
    function push(force) {
      if (standby) return;
      clearTimeout(soon);
      soon = setTimeout(function () {
        var s = spec(), j = JSON.stringify(s);
        if (force || j !== last) { last = j; try { ch.postMessage(s); } catch (e) {} }
      }, 40);
    }
    var L = window.lcDatasetListeners = window.lcDatasetListeners || {};
    var hook = function () { push(); }; hook._lcEl = el;
    (modelOf() && modelOf()._lcModelNames || []).forEach(function (n) { (L[n] = L[n] || []).push(hook); });
    if (pagesId) (L[pagesId] = L[pagesId] || []).push(hook);     /* a page added to the list is served at once */
    exportsOf().forEach(function (k) { (L[k] = L[k] || []).push(hook); });   /* an exported list that moves is sent again */
    var onChange = function () {
      /* the model re-rendered (a pad): its new classes get the hook too */
      (modelOf() && modelOf()._lcModelNames || []).forEach(function (n) { if ((L[n] || []).indexOf(hook) < 0) (L[n] = L[n] || []).push(hook); });
      push();
    };
    document.addEventListener("lc-model-changed", onChange);
    reg[name] = { ch: ch, onChange: onChange, el: el, said: said, seen: seen, me: me };
    function standDown() {
      standby = true;
      el.setAttribute("data-lc-standby", "1");
      if (reg[name] && reg[name].ch === ch) delete reg[name];
      document.removeEventListener("lc-model-changed", onChange);
      try { ch.close(); } catch (e) {}
      window.lcSetDataset(sid + ".traffic", [{ n: 0, at: hhmm(), from: "", what: "stands by — lc://" + name + " is served by another page" }]);
      if (window.lcWarn) window.lcWarn(el, "lc://" + name + " is served by another page — this one stands by");
    }
    ch.onmessage = function (ev) {
      if (standby) return;
      if (reg[name] && reg[name].ch !== ch) { try { ch.close(); } catch (e) {} return; }   /* replaced */
      var d = ev.data || {}, from = d.from || "";
      if (d.t === "claim") { try { ch.postMessage({ t: "taken", to: from, name: name }); } catch (e) {} return; }
      if (d.t === "taken" && d.to === me) { standDown(); return; }
      if (d.t === "ping") { try { ch.postMessage({ t: "pong", name: name }); } catch (e) {} return; }
      if (d.t === "follow") { if (!seen[from]) { seen[from] = 1; traffic("follow", from); } push(true); return; }
      if (d.t === "page") { servePage(d, from); return; }
      if (d.t === "verb") { traffic(d.cls + "." + d.obj + "." + d.verb + "()", from);
        pySend("_lc_verb(" + JSON.stringify(d.cls) + "," + JSON.stringify(d.obj) + "," + JSON.stringify(d.verb) + ")"); return; }
      if (d.t === "new") { traffic("new " + (d.kind || d.cls), from);
        pySend("_lc_new(" + JSON.stringify(d.cls) + (d.kind && d.kind !== d.cls ? "," + JSON.stringify(d.kind) : "") + ")"); return; }
      if (d.t === "set") { traffic(d.cls + "." + d.obj + "." + d.col + " = " + JSON.stringify(d.val), from);
        pySend("_lc_set(" + JSON.stringify(d.cls) + "," + JSON.stringify(d.obj) + "," + JSON.stringify(d.col) + "," + JSON.stringify(d.val) + ")"); return; }
      if (d.t === "call") { traffic(d.fn + "(" + (d.args || []).map(function (a) { return JSON.stringify(a); }).join(", ") + ")", from);
        pySend("_lc_export_call(" + JSON.stringify(name) + "," + JSON.stringify(d.id) + "," + JSON.stringify(d.fn) + "," + JSON.stringify(JSON.stringify(d.args || [])) + ")"); return; }
    };
    /* the claim: a holder answers taken within the moment; else the name is ours */
    try { ch.postMessage({ t: "claim", from: me }); } catch (e) {}
    setTimeout(function () { if (!standby) push(true); }, 300);
    mpReady().then(function (mp) {
      var preamble = (document.getElementById("lc-steps-preamble") || {}).textContent || "";
      var pre = window._lcModelPreIn === mp ? "" : preamble + "\n";
      runPy(mp, pre + "_lc_server_bind(" + JSON.stringify(sid) + "," + JSON.stringify(name) + ")");
      window._lcModelPreIn = mp;
    }).catch(function () {});
  }
  /* python answers a call through here: done with the result, or refused with the words */
  window.lcExportAnswer = function (name, id, ok, result) {
    var el = document.querySelector("[data-lc-export='" + name + "']");
    if (el && el._lcExport) el._lcExport.postMessage({ t: ok ? "done" : "refused", id: id, result: result });
  };
  /* THE CARRIER IS PICKED FROM THE ADDRESS (Michel, 2026-10-22, the host's run
     mode): lc://<name> is the browser's own channel, same device, as above;
     lc://<host:port>/<name> is a host on the network serving the page, and
     "here" is the origin this page was served from. Same messages, same
     answers — one request per message, the spec on a stream — so a client
     page never knows which carrier it rides. */
  function lcNetChan(where, name, token) {
    var base = (where === "here" ? location.origin : (/^https?:\/\//.test(where) ? where : location.protocol + "//" + where)) + "/lc/" + name;
    var self = { onmessage: null, closed: false }, es = null, origin = base.replace(/\/lc\/[\w.-]+$/, ""), poll = null;
    var deliver = function (d) {
      /* a page the host serves lives on the host: its path resolves there, not
         against the site the served page is based on (Michel, 2026-10-23: the
         annex card opened the site's /annex, a 404) */
      if (d && d.t === "served" && typeof d.url === "string" && d.url.charAt(0) === "/") d.url = origin + d.url;
      if (!self.closed && self.onmessage && d) self.onmessage({ data: d });
    };
    function listen() {
      try { es = new EventSource(base + "/events"); } catch (e) { es = null; return; }
      es.onmessage = function (ev) { try { deliver(JSON.parse(ev.data)); } catch (e) {} };
      es.onerror = function () {};   /* a host away answers nothing: the client says so by itself */
    }
    self.postMessage = function (msg) {
      if (self.closed) return;
      /* SIGNED IN (sign_in="true", a door with read=/write= rules, 2026-11-01):
         a stream cannot carry the token, so a signed client asks again every
         20 s instead — the rows it reads are the ones its login may see */
      if (msg.t === "follow" && token && !poll) poll = setInterval(function () { if (!self.closed) self.postMessage({ t: "follow", from: msg.from }); }, 20000);
      else if (msg.t === "follow" && !token && !es) listen();
      /* a request the network drops (a connection closed under it — Safari)
         is sent once more before silence means nobody (Michel, 2026-10-22) */
      var hd = { "Content-Type": "application/json" };
      if (token) hd.Authorization = "Bearer " + token;
      var send = function () { return fetch(base, { method: "POST", headers: hd, body: JSON.stringify(msg) }); };
      send().catch(function () { return send(); })
        .then(function (r) { return r.json(); }).then(deliver).catch(function () {});
    };
    self.close = function () { self.closed = true; if (poll) { clearInterval(poll); poll = null; } if (es) { try { es.close(); } catch (e) {} es = null; } };
    return self;
  }
  function importModel(el, href) {
    var m = /^lc:\/\/(?:([\w.-]+(?::\d+)?)\/)?([\w.-]+)$/.exec(href);
    if (!m) { if (window.lcWarn) window.lcWarn(el, "a remote model is a link: lc://<name>, or lc://<host:port>/<name> for a host on the network"); return; }
    /* sign_in="true": the client's GitHub token goes with every message, so a
       door knows who asks (read=/write= own · signed_in). Only to the address
       this line names, only when the line says so: a door reads the login and
       keeps nothing (lc-door, 2026-11-01). */
    var tok = "";
    if (m[1] && el.getAttribute("sign_in") === "true") { try { tok = localStorage.getItem("lc_ed_pat") || ""; } catch (e) {} }
    var name = m[2], prefix = el.id || "m", ch = m[1] ? lcNetChan(m[1], name, tok) : lcChan(name), me = "";
    /* the tab's id survives a reload: the same tab reads as the same client
       (Michel, 2026-10-20: "why a refresh on a tab would create a new entry") */
    try { me = sessionStorage.getItem("lc_tab") || ""; if (!me) { me = "tab-" + Math.random().toString(36).slice(2, 7); sessionStorage.setItem("lc_tab", me); } }
    catch (e) { me = "tab-" + Math.random().toString(36).slice(2, 7); }
    el.setAttribute("data-lc-id", prefix); el.setAttribute("data-lc-remote", name); el.classList.add("lc-model");
    var known = [], quiet = null, lastSpec = "", gone = false, tick = null;
    /* ONE IMPORT PER NAME ON A PAGE (Michel, 2026-10-22, Safari: "nobody
       serves lc://site" three seconds after load, rows from the host on
       screen). A pad redraws its preview and every redraw imported again,
       each with its own stream to the host; Safari keeps six connections
       per host, so the heartbeat waited behind the streams and missed its
       moment. The newest import of a prefix takes it; the one before closes
       at once and says nothing more. */
    var live = window._lcImports = window._lcImports || {};
    if (live[prefix]) live[prefix]();
    var stop = function () { gone = true; clearTimeout(quiet); if (tick) clearInterval(tick); try { ch.close(); } catch (e) {} };
    live[prefix] = stop;
    /* the network's answer takes a round trip, the tab's a moment */
    var patience = m[1] ? 3000 : 1500;
    function nobody() {
      /* a line the page re-rendered away (a pad redraws its preview) is not
         the page's import any more: it says nothing over the live one's grids
         (Michel, 2026-10-22: "nobody serves lc://site" under rows from the host) */
      if (gone || !el.isConnected) return;
      el.setAttribute("data-lc-nobody", "1");
      document.querySelectorAll(".lc-datagrid[data-bind^='" + prefix + ".']").forEach(function (g) {
        if (window.lcGridSay) window.lcGridSay(g.getAttribute("data-bind"), "🔌 nobody serves lc://" + name + " — open its server page");
      });
    }
    ch.onmessage = function (ev) {
      if (gone) return;
      var d = ev.data || {};
      if (d.t === "pong" && d.name === name) { clearTimeout(quiet); el.removeAttribute("data-lc-nobody"); return; }
      if (d.t === "spec" && d.name === name) {
        clearTimeout(quiet); el.removeAttribute("data-lc-nobody");
        var j = JSON.stringify(d); if (j === lastSpec) return; lastSpec = j;
        window.lcModels = window.lcModels || {};
        (window.lcRemoteSpec = window.lcRemoteSpec || {})[prefix] = { classes: Object.keys(d.classes), funcs: d.funcs || [] };
        window.lcSetDataset(prefix + ".contract", d.contract || []);     /* m.contract — what was imported */
        window.lcSetDataset(prefix + ".pages", d.pages || []);           /* m.pages — what the server serves as pages */
        /* m.<name> — what the server exports by name: a dataset, a query's result (Michel, 2026-10-22) */
        Object.keys(d.datasets || {}).forEach(function (k) { window.lcSetDataset(prefix + "." + k, d.datasets[k] || []); });
        Object.keys(d.classes).forEach(function (n) {
          var s = d.classes[n]; s.remote = { name: name, cls: n, prefix: prefix };
          if (s.doc) window.lcSetDoc(prefix + "." + n, s.doc);
          window.lcModels[prefix + "." + n] = s;
          if (known.indexOf(n) < 0) known.push(n);
          window.lcSetDataset(prefix + "." + n, d.rows[n] || []);
        });
        /* the server's display properties run here, on these rows, for this viewer */
        var withProps = Object.keys(d.classes).filter(function (n) { return d.classes[n].props_src; });
        if (withProps.length) {
          var runProps = function () {
            mpReady().then(function (mp) {
              var preamble = (document.getElementById("lc-steps-preamble") || {}).textContent || "";
              var pre = window._lcModelPreIn === mp ? "" : preamble + "\n";
              window._lcModelPreIn = mp;
              runPy(mp, pre + withProps.map(function (n) {
                return "_lc_client_props(" + JSON.stringify(prefix + "." + n) + "," + JSON.stringify(n) + "," + JSON.stringify(d.classes[n].props_src) + ")";
              }).join("\n"));
            }).catch(function (e) { console.error("[lc client props]", e); });
          };
          if (tok && !window.lcMeNow() && window.lcMyLogin) window.lcMyLogin().then(runProps); else runProps();
        }
        mpReady().then(function (mp) {
          /* a client page may run no Python of its own yet: the runtime goes in first, once */
          var preamble = (document.getElementById("lc-steps-preamble") || {}).textContent || "";
          var pre = window._lcModelPreIn === mp ? "" : preamble + "\n";
          runPy(mp, pre + "_lc_remote_bind(" + JSON.stringify(prefix) + "," + JSON.stringify(name) + "," +
            JSON.stringify(JSON.stringify(Object.keys(d.classes))) + "," + JSON.stringify(JSON.stringify(d.funcs || [])) + ")");
          window._lcModelPreIn = mp;
        }).catch(function (e) { console.error("[lc-model import]", e); });
        document.dispatchEvent(new CustomEvent("lc-model-changed"));
        return;
      }
      if ((d.t === "served" || d.t === "refused") && typeof d.id === "string" && d.id.indexOf(me + "#page#") === 0) {
        /* a page's answer: where the browser reaches it, or why not — one row
           anyone can read (m.page), and the promise the asker holds */
        var ok = d.t === "served";
        window.lcSetDataset(prefix + ".page", [{ path: d.path || "", file: ok ? (d.file || "") : "", url: ok ? (d.url || "") : "", via: d.via || "", error: ok ? "" : (d.result || "") }]);
        var w = asked[d.id]; delete asked[d.id];
        if (w) { clearTimeout(w.quiet); ok ? w.ok(d) : w.no(new Error(d.result || "not served")); }
        return;
      }
      /* a door refuses an edit or a verb by its rule (lc-door, 2026-11-01): the
         grid says why and reads the spec again, so the cell shows what holds */
      if (d.t === "refused" && d.cls && !d.id) {
        if (window.lcGridSay) window.lcGridSay(prefix + "." + d.cls, "⛔ " + (d.result || "refused"));
        lastSpec = ""; follow();
        return;
      }
      if ((d.t === "done" || d.t === "refused") && typeof d.id === "string" && d.id.indexOf(me + "#") === 0) {
        var fn = d.id.slice(me.length + 1);
        /* a function's answer is one row anyone can read: a grid, a cell, a proof */
        window.lcSetDataset(prefix + "." + fn, [{ result: d.t === "done" ? d.result : "", error: d.t === "refused" ? d.result : "" }]);
      }
    };
    function follow() {
      try { ch.postMessage({ t: "follow", from: me }); } catch (e) {}
      clearTimeout(quiet); quiet = setTimeout(nobody, patience);
    }
    function ping() {
      /* the heartbeat: a server that left answers nothing; one that is there says pong, no spec */
      try { ch.postMessage({ t: "ping", from: me }); } catch (e) {}
      clearTimeout(quiet); quiet = setTimeout(nobody, patience);
    }
    window.lcRemoteOps = window.lcRemoteOps || {};
    var asked = {};
    window.lcRemoteOps[prefix] = {
      send: function (msg) { msg.from = me; try { ch.postMessage(msg); } catch (e) {} },
      call: function (fn, args) { var id = me + "#" + fn; this.send({ t: "call", fn: fn, args: args, id: id }); return id; },
      page: function (path) {
        /* ask the server for a path: a promise of {file, url} — refused, or
           nobody answering within the moment, rejects with the words */
        var self = this, id = me + "#page#" + Math.random().toString(36).slice(2, 7);
        return new Promise(function (ok, no) {
          asked[id] = { ok: ok, no: no, quiet: setTimeout(function () { delete asked[id]; no(new Error("nobody serves lc://" + name + " — open its server page")); }, 2500) };
          self.send({ t: "page", path: path, id: id });
        });
      }
    };
    follow();
    /* a server that leaves says no goodbye: ask again now and then; silence says it */
    tick = setInterval(function () { if (gone) return; if (!el.isConnected) { live[prefix] && live[prefix] === stop && delete live[prefix]; stop(); return; } if (el.hasAttribute("data-lc-nobody")) follow(); else ping(); }, 4000);
  }

  if (window.lcRegisterUpgrader) {
    window.lcRegisterUpgrader(".highlighter-rouge.inspector, pre.inspector", upgradeInspector);
    window.lcRegisterUpgrader(".highlighter-rouge.model, pre.model, p.model", upgradeModel);
    window.lcRegisterUpgrader("p.server", upgradeServer);
    window.lcAdoptRows = upgradeRows;   /* dataset.md delegates of= here — one grammar */
    window.lcPySend = pySend;           /* console bridges hand verdicts to page python */
  }
})();
</script>
