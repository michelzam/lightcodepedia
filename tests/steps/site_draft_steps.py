import re
from behave import then


@then('the numbers line "{lid}" shows a figure in every cell, and no warning')
def step_numbers_line(context, lid):
    # an f-string's braces broke the cells, a thousands separator printed nothing
    # in MicroPython: both left "$" alone or a warning (2026-12-08)
    sel = "[id='%s']" % lid
    context.page.wait_for_function("s => { const e = document.querySelector(s); return e && /\\d/.test(e.innerText); }", arg=sel, timeout=30000)
    text = context.page.locator(sel).inner_text()
    assert "⚠" not in text, text
    assert not re.search(r"\$\s*(·|$| a year)", text), "a $ with no figure: %s" % text


@then('the map "{mid}" shows its leaf "{name}" {glyph}')
def step_map_leaf(context, mid, name, glyph):
    # the home says its map is live: the leaf wears the state of the check just run (2026-12-08)
    sel = "[data-lc-id='%s'], #%s" % (mid, mid)
    context.page.wait_for_function("""([s, n, g]) => [...document.querySelectorAll(s)].some(m =>
      m.innerText.split('\\n').some(l => l.indexOf(n) >= 0 && l.indexOf(g) >= 0))""", arg=[sel, name, glyph], timeout=10_000)


@then('the 3D map above "{mid}" shows its features as "{states}"')
def step_map3d_states(context, mid, states):
    # view="3d": the stage stands right before the tree, its leaves following their checks (2026-12-08)
    want = ",".join(x.strip() for x in states.split(","))
    context.page.wait_for_function("""([id, w]) => { const m = document.querySelector("[data-lc-id='" + id + "'], #" + id);
      const s = m && m.previousElementSibling; return !!s && s.classList.contains('lc-imap-3d') && s.getAttribute('data-states') === w; }""",
      arg=[mid, want], timeout=10_000)
