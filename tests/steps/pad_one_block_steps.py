"""One block at a time: the pad's edit= (mdpad.md)."""
from behave import when, then
from playwright.sync_api import expect

NAMES = """r => { const b = r.querySelector('.nm').cloneNode(true);
  b.querySelectorAll('i, small').forEach(x => x.remove()); return b.textContent.trim(); }"""


def _pad(context, pid):
    return context.page.locator("[data-lc-id='%s'].lc-mdpad" % pid)


def _rows(context, pid):
    return _pad(context, pid).locator(".lc-mdpad-row").evaluate_all("rs => rs.map(%s)" % NAMES)


def _row(context, pid, name):
    return _pad(context, pid).locator(".lc-mdpad-row").nth(_rows(context, pid).index(name))


def _until(context, look, want, tries=40):
    got = None
    for _ in range(tries):
        got = look()
        if got == want:
            return
        context.page.wait_for_timeout(100)
    assert got == want, "wanted %r, got %r" % (want, got)


def _window(context, pid):
    """The lines a person can see in the window, read from where they stand."""
    return _pad(context, pid).evaluate("""p => {
      const w = p.querySelector('.lc-mdpad-win').getBoundingClientRect();
      return [...p.querySelectorAll('.lc-mdpad-piano .ln')].filter(l => { const r = l.getBoundingClientRect();
        return r.height && r.top + 3 >= w.top && r.bottom - 3 <= w.bottom; }).map(l => l.textContent).join('\\n').trim(); }""")


@then('the "{pid}" list reads "{names}"')
def list_reads(context, pid, names):
    _until(context, lambda: " | ".join(_rows(context, pid)), names)


@then('the "{pid}" window shows "{text}" alone')
def window_alone(context, pid, text):
    _until(context, lambda: _window(context, pid), text)


@then('the "{pid}" window shows the button with its Python, alone')
def window_button(context, pid):
    want = "[📞 Call](#)\n{: .button #call_btn }\n```python\nbutton.page.people_grid.next()\n```\n{: .onclick }"
    _until(context, lambda: _window(context, pid), want)


@when('I open the block "{name}" of the "{pid}" pad')
def open_block(context, name, pid):
    _row(context, pid, name).locator(".nm").click()


@when('I focus the block "{name}" of the "{pid}" pad')
def focus_block(context, name, pid):
    _row(context, pid, name).locator(".nm").focus()


@when('I press the keys "{keys}"')
def press_keys(context, keys):
    for k in keys.split(", "):
        context.page.keyboard.press(k)
        context.page.wait_for_timeout(60)


@when('I type "{text}" in the pad')
def type_in(context, text):
    context.page.keyboard.type(text)


@when('I undo until the "{pid}" pad holds "{text}"')
def undo_until(context, pid, text):
    for _ in range(12):
        if text in _pad(context, pid).locator(".lc-mdpad-in").input_value():
            return
        context.page.keyboard.press("ControlOrMeta+z")
        context.page.wait_for_timeout(60)
    assert False, "undo never brought %r back" % text


@when('I paste "{blocks}" as blocks in the pad')
def paste_blocks(context, blocks):
    context.page.evaluate("""t => { const ta = document.activeElement, d = new DataTransfer(); d.setData('text/plain', t);
      const e = new ClipboardEvent('paste', { clipboardData: d, bubbles: true, cancelable: true });
      if (ta.dispatchEvent(e)) document.execCommand('insertText', false, t); }""", blocks.replace("|", "\n\n"))


@then('the "{pid}" pad says "{text}"')
def pad_says(context, pid, text):
    expect(_pad(context, pid).locator(".lc-mdpad-onesay")).to_contain_text(text)


def _open_name(context, pid):
    got = _pad(context, pid).locator(".lc-mdpad-row[data-open]").evaluate_all("rs => rs.map(%s)" % NAMES)
    return " + ".join(got)


@then('the open block of the "{pid}" pad is "{name}"')
def open_is(context, pid, name):
    _until(context, lambda: _open_name(context, pid), name)
    assert context.page.evaluate("() => document.activeElement.classList.contains('lc-mdpad-in')"), "the text lost the caret"


@then('no block of the "{pid}" pad is open, and "{name}" has the focus')
def none_open(context, pid, name):
    _until(context, lambda: _open_name(context, pid), "")
    got = context.page.evaluate("() => (%s)(document.activeElement.closest('.lc-mdpad-row'))" % NAMES)
    assert got == name, got


@then('the "{pid}" pad\'s text has no hole')
def no_hole(context, pid):
    v = _pad(context, pid).locator(".lc-mdpad-in").input_value()
    assert "\n\n\n" not in v and not v.startswith("\n"), repr(v)


@when('I drag the block "{a}" onto "{b}" in the "{pid}" pad')
def drag_block(context, a, b, pid):
    h, t = _row(context, pid, a), _row(context, pid, b)
    h.scroll_into_view_if_needed()
    h.hover()
    p, q, m = h.locator(".hd").bounding_box(), t.bounding_box(), context.page.mouse
    m.move(p["x"] + p["width"] / 2, p["y"] + p["height"] / 2)
    m.down()
    m.move(p["x"] + 6, p["y"] - 10, steps=3)
    m.move(q["x"] + 20, q["y"] + q["height"] / 2, steps=8)
    m.up()


@when('I switch the mode of the "{pid}" pad')
def switch_mode(context, pid):
    _pad(context, pid).locator(".lc-mdpad-modebtn").click()


@then('the "{pid}" pad shows its whole text')
def whole_text(context, pid):
    expect(_pad(context, pid).locator(".lc-mdpad-row").first).to_be_hidden()
    h = _pad(context, pid).locator(".lc-mdpad-in").bounding_box()["height"]
    assert h > 200, h


@then('the "{pid}" pad shows its list')
def shows_list(context, pid):
    expect(_pad(context, pid).locator(".lc-mdpad-row").first).to_be_visible()


def _read(context, pid, text):
    return _pad(context, pid).locator(".lc-mdpad-body .ln", has_text=text)


@then('the "{pid}" ids read "{ids}"')
def ids_read(context, pid, ids):
    _until(context, lambda: " | ".join(_pad(context, pid).locator(".lc-mdpad-row .id").all_text_contents()), ids)


@when('I unfold the block "{name}" of the "{pid}" pad')
def unfold_block(context, name, pid):
    _row(context, pid, name).locator(".tw").click()


@then('the "{pid}" pad shows to read "{text}"')
def shows_read(context, pid, text):
    expect(_read(context, pid, text).first).to_be_visible()


@then('the "{pid}" pad no longer shows to read "{text}"')
def not_read(context, pid, text):
    expect(_read(context, pid, text)).to_have_count(0)


@when('I click "{text}" where it is read in the "{pid}" pad')
def click_read(context, text, pid):
    _read(context, pid, text).first.click()


@then('the "{pid}" pad opens on "{name}" and offers no other block, no ＋, no ✕, no mode')
def one_named(context, pid, name):
    _until(context, lambda: _open_name(context, pid), name)
    p = _pad(context, pid)
    _row(context, pid, "Call list").locator(".nm").click()          # another block: to read, never to edit
    expect(_read(context, pid, "# Call list").first).to_be_visible()
    assert _open_name(context, pid) == name
    for css in (".act", ".hd", ".lc-mdpad-addtop:visible", ".lc-mdpad-modebtn"):
        assert p.locator(css).count() == 0, css


@when('I ask the "{pid}" pad to take a code card\'s lines')
def code_card(context, pid):
    _pad(context, pid).evaluate("p => p._lcInsert('A line from a card')")


@then('the "{pid}" pad keeps its plain editor')
def plain_editor(context, pid):
    got = _pad(context, pid).evaluate("""p => { const t = p.querySelector('.lc-mdpad-in'), c = getComputedStyle(t);
      return [c.position, c.overflowY !== 'hidden', !p.querySelector('.lc-mdpad-row, .lc-mdpad-modebtn'), t.offsetHeight > 60]; }""")
    assert got == ["relative", True, True, True], got
