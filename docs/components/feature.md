# 🦄 Feature

Render Gherkin BDD scenarios as styled cards. Embed `:::python ... :::` blocks directly after each step to attach a runnable implementation — the card gets a **▶ Run** button and the code appears as expandable step panels. `self.page`, `Dataset`, `Block`, `Datagrid`, `Chart`, and `Feature` are available in every step.

> **Visibility:** a `.feature` is **hidden by default** — it's a spec/test, not learner-facing content, so it stays out of sight and out of the page's flow. Add `visible="true"` (or a `.visible` class) to show a card; every example on this page opts in explicitly. Inside the **editor preview**, features always show so you can author them.

## 📺 Display-only (no runner)

```gherkin
Feature: User login
    As a curious lowcoder to be
    I want to see the dashboard 
    So that I can decide quickly
  Scenario: Successful login
    Given I am on the login page
    When I enter valid credentials
    Then I should see the dashboard
```
{: .feature visible="true" tags="spec" }

## 🏃🏻‍♀️ With runnable steps

Click a step row to see its implementation. Click **▶ Run** to execute all steps.

```gherkin
Feature: Temperature converter
  As a developer working with temperature data
  I want to convert between Celsius and Fahrenheit
  So that I can display temperatures in the right unit
  Scenario: Celsius to Fahrenheit
    Given a temperature of 100 degrees Celsius
    :::python
    self.celsius: int = 100
    :::
    When converted to Fahrenheit using (C × 9/5) + 32
    :::python
    self.fahrenheit: float = (self.celsius * 9 / 5) + 32
    :::
    Then the result should be 212
    :::python
    assert self.fahrenheit == 212.0, f"Got {self.fahrenheit}"
    :::
    And zero Celsius equals 32 Fahrenheit
    :::python
    assert (0 * 9 / 5) + 32 == 32.0
    :::
```
{: .feature visible="true" #temp_feature status="passing" tags="lifecycle" celebration="true" }

`self` is shared across all steps in a run — state set in one step (`self.celsius`) is available in later ones.

## 🔍 Negative assertion

```gherkin
Feature: List validator
  As a data validation engineer
  I want to detect empty lists early
  So that invalid data does not propagate downstream
  Scenario: Reject empty lists
    Given an empty list
    :::python
    self.items: list = []
    :::
    When I check if it is valid
    :::python
    self.result: int = len(self.items) > 0
    :::
    Then validation should fail
    :::python
    assert self.result == False, "Expected validation to fail for empty list"
    :::
```
{: .feature visible="true" #list_feature status="pending" tags="spec" }

## 🔬 Page access probe

Steps can reach any component on the page via `self.page.<id>`. The dataset and chart below have ids — the card probes them.

```json
[{"label":"A","value":3},{"label":"B","value":7},{"label":"C","value":5}]
```
{: .dataset #probe_data }

[Probe chart](#)
{: .chart bind="probe_data" type="bar" x="label" y="value" #probe_chart }

```gherkin
Feature: Page component access
  As a test author
  I want to reach any named component via self.page
  So that I can assert on the UI without leaving Python
  Scenario: Access probe_chart from Python steps
    Given probe_chart is on this page
    :::python
    assert self.page.probe_chart, "probe_chart not found — is id set?"
    :::
    And it is visible
    :::python
    assert self.page.probe_chart.visible, "probe_chart not visible"
    :::
    And its type and axes match the knobs
    :::python
    assert self.page.probe_chart.type == "bar",   f"type: {self.page.probe_chart.type}"
    assert self.page.probe_chart.x    == "label", f"x: {self.page.probe_chart.x}"
    assert self.page.probe_chart.y    == "value", f"y: {self.page.probe_chart.y}"
    :::
    And its source references probe_data
    :::python
    assert self.page.probe_chart.source == self.page.probe_data, \
        f"source mismatch: {self.page.probe_chart.source._id!r}"
    :::
    Then it has rendered bars
    :::python
    assert self.page.probe_chart.bar_count > 0, f"got {self.page.probe_chart.bar_count} bars"
    :::
    And bar heights reflect the data order (A < C < B)
    :::python
    bars: list = self.page.probe_chart.bars
    assert bars[0].value < bars[2].value < bars[1].value, \
        f"expected 3 < 5 < 7, got {[b.value for b in bars]}"
    :::
```
{: .feature visible="true" #page_probe status="pending" tags="spec" }

## 🖱️ Button with Python handler

Click the button to highlight the tallest bar; click again to reset. The `:::python:::` fence after the `.button` IAL defines the click handler; `button.page` gives full page access.

[Highlight max bar ▶](#)
{: .button #highlight_btn }

```python
def on_click(button):
    bars = button.page.probe_chart.bars
    max_bar = max(bars, key=lambda b: b.value)
    if max_bar.color == "orange":          # already highlighted → reset
        for bar in bars:
            bar.color = "#0066cc"
        button.text = "Highlight max bar ▶"
        button.color = ""
    else:                                  # highlight the tallest bar
        max_bar.color = "orange"
        button.text = f"Max is {int(max_bar.value)} — click to reset"
        button.color = "muted"
```
{: .onclick }

```gherkin
Feature: Button handler
  As a page author
  I want to attach Python to a button
  So that clicking it modifies the chart without writing JavaScript
  Scenario: Clicking the button highlights the tallest bar
    Given the button and chart are present
    :::python
    assert self.page.highlight_btn, "highlight_btn not found"
    assert self.page.probe_chart,   "probe_chart not found"
    :::
    When the button is clicked from a clean state
    :::python
    for bar in self.page.probe_chart.bars:   # reset so one click highlights
        bar.color = "#0066cc"
    self.page.highlight_btn.click()
    :::
    Then bar B is painted orange
    :::python
    err: str = self.page.highlight_btn._attr("data-lc-err") or ""
    bars: list = self.page.probe_chart.bars
    self.max_bar: Object = max(bars, key=lambda b: b.value)
    assert self.max_bar.color == "orange", f"expected orange, got {self.max_bar.color!r} | click_err={err!r}"
    :::
    And the button label shows the max value
    :::python
    assert "Max is 7" in self.page.highlight_btn.text, \
        f"unexpected label: {self.page.highlight_btn.text!r}"
    :::
    And it is bar B not A or C
    :::python
    bars: list = self.page.probe_chart.bars
    assert self.max_bar.value > bars[0].value
    assert self.max_bar.value > bars[2].value
    :::
```
{: .feature visible="true" #btn_handler status="pending" tags="code" }

## 🎉 Celebration & state — green that opens doors

Two knobs and a verb make a feature card the page's heartbeat:

- **State**: a card with an `#id` publishes `id.passing` / `id.status` to
  the page's [cells](/components/cells) — any block can wear
  `visible="= audit.passing"` and unfold the moment the run turns green.
- **`celebration="true"`**: every honest red→green crossing earns a
  confetti burst. Re-running an already-green card celebrates nothing, and
  reduced-motion users get a quiet ✨ instead of the storm. The **Celsius
  card above wears it** — press its ▶ Run and watch; press it again and
  nothing falls, because nothing was earned the second time.
- **`confetti()`**: the authored version — any component speaks it from a
  step (`self.page.audit.confetti()`), a `.button`, anywhere. Put it after
  the asserts of a final step: it only fires when everything above survived.
- **`pace="ms"`**: the checks land **one at a time**, a thin green bar filling
  with them — 300 ms a step by default, so a learner watches the proof arrive.
  `pace="0"` shows everything at natural speed; a bigger number slows a lesson
  down on purpose. A reader whose system asks for reduced motion gets natural
  speed and no bar, whatever the page says.

The engine never celebrates on its own — like scores, celebrations belong
to the page.

## 🥸 How to write one

After each Gherkin step, add a `:::python ... :::` block with the implementation:

````markdown
```gherkin
Feature: My feature
  Scenario: A scenario
    Given some precondition
    :::python
    self.x: int = 42
    :::
    When an action happens
    :::python
    self.y: int = self.x * 2
    :::
    Then the result is correct
    :::python
    assert self.y == 84
    :::
```
{: .feature visible="true" #my_feature status="pending" tags="spec" }
````

- `:::python ... :::` is parsed from the Gherkin block — not rendered as a separate code block.
- **Shared context**: `self` is the same object across all steps in a run.
- Available without import: `self.page`, `Dataset`, `Block`, `Datagrid`, `Chart`, `Feature`. Inherit from `Block` for custom wrappers.
- Give the `.feature` card an `id` to make it reachable as `self.page.my_feature` from any feature step.
- Click a step row to **expand its implementation** inline.

## 🎨 Given/When/Then, in the flow's colours

A step's words carry the same grammar an [event flow](/components/event_flow)
draws, so they wear the same paint. The **keyword** decides the colour —
nothing is guessed from the words themselves — and only **marked** words are
painted, so the author chooses what matters:

| keyword | paints marked words as |
|---|---|
| `Given` | ⚡ `event` — a state that already became true, shown on a 🖥️  **ui**{: .ui } (mark a word `{: .data }` for 📦 data) |
| `When` | 🗣️ `command` — what **someone**{: .user } does |
| `Then` | ⚡ `event` — what became true |

`And` / `But` inherit the last real keyword. Mark a word with **`**bold**`**
or `` `backticks` ``, and override the colour with an IAL right after it:

```gherkin
Feature: A step says what it means
  Scenario: The colours follow the keyword
    Given `Biscuit` is shown on the **dog_grid**{: .ui }
    :::python
    self.here: bool = True
    :::
    When **the family**{: .user } **names a dog**
    :::python
    self.named: bool = True
    :::
    Then `Biscuit`{: .data } **is open**{: .event } for a visit
    :::python
    assert self.here and self.named
    :::
```
{: .feature #paint_demo visible="true" status="pending" tags="code" }

Unmarked words stay plain; a marked word with no colour in play renders as
ordinary **bold** or `code`. That is the whole rule — a check is one beat of
the workflow, written down.

## 🏷️ Where the tags show up

A page's tags come from its feature cards — including the hidden ones. They
now appear in three places, all from that one source:

| Where | Looks like |
|---|---|
| Beside the page title | small grey pills inside the `<h1>`, on the same line |
| On the folder card | blue chips that also **filter** the folder |
| In the card header | one chip per tag on a visible card |

Nothing to write for the first two — tag a feature and the page wears it. A
page with no tagged feature keeps a bare title, which is the honest signal
that it has nothing claimed about it yet.

## 💾 A green says what it stands on

A proof reads blocks — a grid, a pad, a report grid fed by a query. The run
records what its steps read and walks upstream to the block that **saves**
it: the report grid to its query, the query to its datasets, the dataset to
the grid with `save=`; a pad with `save=` is reached directly. One line
under the verdict then says the truth, the same on every page:

- *✓ green, based on saved data* — nothing it read has changed since its last 💾
- *✓ green, but 🐕 All our dogs is not saved. Press 💾 to keep this.* — a green
  the bench does not hold yet. It is **not booked** in the progress record
  until the save; the save re-runs the check, and then it books.

A red says nothing about saving: red is about the data. The example below
reads the pad above it — edit the pad, run, and the line changes.

```md
Three lines, one word each: ready.
```
{: .mdpad #notes rows="3" save="notes.md" }

```gherkin
Feature: The notes are ready
  Scenario: The pad says so
    Given the notes
    :::python
    self.notes: Mdpad = self.page.notes
    :::
    Then they say ready
    :::python
    assert "ready" in self.notes.source, "the notes do not say ready"
    :::
```
{: .feature #notes_ready visible="true" status="pending" }

## 👀 How a card reads

- **🦄 before the title.** Every card wears the feature's own icon, the one
  an impact map's leaf wears.
- **Scenario titles in capitalized words.** The keyword stays in capitals,
  the title takes a capital on each word: *SCENARIO: The Family Pays Before
  Any Visit*. You write the sentence as you like; the card dresses it.
- **The map it answers to, in the footer.** When an [impact map](impact_map)
  on the page names the card on a leaf, the card's footer says so: the map,
  by its goal, and each impact the feature is there for, with its target. A
  click goes back to the map. A card no map names has no such footer.

## 📝 A wanted feature

The problem space writes the request; the solution implements it. A card
with `status="wanted"` holds Given/When/Then in the user's words and no
step bodies yet: dashed border, a badge, no ▶. Tag it `app` and an impact
map's leaf can name it, read its title and show where it stands.

```gherkin
Feature: No payment before a visit
  As the shelter's coordinator
  I want no family to pay before they have met the dog
  So that no adoption fails after payment

  Scenario: Paying before any visit
    Given a family that has chosen Biscuit
    And nobody has booked a visit yet
    When the family offers to pay
    Then the shelter does not take the payment
```
{: .feature #wanted_demo visible="true" status="wanted" tags="app" }

A cell reads it like any document — `{= wanted_demo.title }` says
**{= wanted_demo.title }** — and so can an agent bound to it.

## 🔁 Another lesson's proof, run here

A later lesson can re-run an earlier lesson's proof without copying it —
one source of truth. Name the page and the proof's id; the card is built
from that page's `gherkin` fence exactly as if it were written here, and
its steps read **this** page's blocks (`self.page.<id>`).

```markdown
[The list's proof](02_list.md#list_proof)
{: .feature src="02_list.md#list_proof" visible="true" }
```

The path is relative to the current page, read with the same key as the
page itself — so it works on course pages (opened through the runner).
The card's id is `list_proof` unless the line gives its own `#id`; its
knobs (`visible`, `tags`, `grades`, `celebration`…) are this line's. A
missing page or id says so in one line instead of a card.

## 🎛️ Knobs

| Block | Attribute | Values | What it does |
|---|---|---|---|
| `.feature` | `status="…"` | `passing` · `failing` · `pending` · `wanted` | Border colour and badge; updated live after a run. `wanted` is the problem space's word: steps written, none implemented — dashed border, no ▶; the solution brings the bodies later |
| `.feature` | `tags="app"` | | The app's own feature, as opposed to a lesson's check: an impact map lists these, never the checks |
| `.feature` | `tags="…"` | comma-separated | Chips in the card header, and beside the page's title |
| `.feature` | `tags="confidential"` | | That title chip is drawn in ink, not grey: a page that must not travel says so (a hidden proof can carry it, e.g. "no contact details on this page") |
| `.feature` | `#<id>` | Python-compatible id | Makes the card reachable as `self.page.<id>` in any step |
| `.feature` | `src="page.md#proof_id"` | relative path + id | Embeds that page's proof (course pages): its steps, run against this page's blocks |
| `.feature` | `saves="a, b"` | block ids | Data a step reads *indirectly* that a green still stands on — the direct case needs nothing |
| `.feature` | `tools="impact"` | plug-in names | The plug-ins the card wears, as a pad's `tools=`. 🎄 **impact** (a Pro plug-in: the lab and licensed courses): after a run, the card shows what each step touched — the page parts it reached with their wiring, the functions of the page's own classes nested as they called each other, with their block and line — and the same rows are the dataset `<id>.impact`. Without the plug-in the setting does nothing |

## 🧠 Quick check

**Q:** A `.feature` is hidden by default. Why hide your beautiful specs?

- [x] They're tests, not lesson content — they run quietly and prove things still work.
- [ ] Specs are introverts.
- [ ] To build suspense before the big reveal.
- [ ] The author is embarrassed by their Gherkin.
{: .quiz }
