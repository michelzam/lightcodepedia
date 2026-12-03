# ☷ Form

Display a single object's attributes as a labeled two-column view. Pair it with a [📊 Datagrid](/components/datagrid) to drill into a selected row — click a row, the form fills. Works standalone too.

**This page is the tutorial.** Click 📽️ at the bottom-left to enter slide mode.

## 👀 Try it now

Here's a form showing one dog's full profile.

```yaml
name: Lucky
age: 3
breed: Beagle
weight_kg: 11.2
adopted: true
favorite_toys:
  - squeaky bone
  - tennis ball
vet:
  name: Dr. Patel
  phone: "555-0142"
notes: null
```
{: .form }

Notice how different types render differently: numbers in green, booleans as checkboxes, lists as pills, nested dicts as a labeled button (hover it for the full JSON), and `null` as an italic dash.

> Ask yourself: "What happens when you hover the Vet button?"
> Walk through each type rendering. The type-awareness is the point.
{: .speaker-note }

**Q:** Which value type renders as interactive pills?

- [ ] Strings — they're the most common.
- [x] Lists (arrays) — shown as compact pill tags.
- [ ] Booleans — click to toggle, so pills make sense.
- [ ] Nulls — empty pills for empty values.
{: .quiz }

## 🛠️ How to make one

Write a YAML block describing **one object** (not a list), then put `{: .form }` on the very next line:

````markdown
```yaml
name: Lucky
age: 3
breed: Beagle
```
{: .form }
````

Keys become the left-column labels (auto-prettified: `weight_kg` → **Weight Kg**). The title bar auto-picks the object's `name`, `title`, `label`, or `id` field — override with `title="…"`.

## 🔧 Knobs

| Attribute | What it does |
|---|---|
| `#id` | Optional — auto-assigned if omitted; add one only to reference this form from elsewhere |
| `title="…"` | Title bar — overrides the auto-inferred name/title/label/id |
| `format="yaml"` | `yaml` (default) or `json` |
| `master="<grid-id>"` | Link to a datagrid — form fills when a row is selected |
| `editable="true"` | Make primitive fields editable — see below |
| `locked="a, b"` | With `master=` and `editable`: these fields show, read-only — the givens of a card |
| `fields="headline, as_a, value: int"` | With `master=`: the card's fields in this order, first; a listed field the row does not hold yet shows empty, ready to type — `: int` (or `float`) makes it take a number. The rest follow. On a grid of a **class**, the card shows those fields only — a second card behind the first, `editable="false" fields="what, description"`, is an ad |
| a long text | A class attribute `Attr(str, lines=6)` is written in a box of that many lines (Enter is a new line); a card that only reads shows it as **markdown** — bold, lists, links, pictures; scripts and handlers are dropped |
| (a class) | With `master=` on a grid whose source is a class: the class is the card's shape — its order, every attribute, `enum=` as a pick list; see [🏛️ A card on a class](#a-card-on-a-class--the-class-is-its-shape) |
| `compute="photo = '…' + str(pic)"` | ƒ fields the form derives from the row it shows — `col = expr; col2 = expr2`, the grid's spelling; the row it reads is never changed |

**Q:** You put two forms on a page and only one shows up. What did you forget?

- [ ] A `format="yaml"` on the second one.
- [ ] An `#id` on each form — otherwise only one shows.
- [x] Nothing — each form auto-gets a unique id and renders independently.
- [ ] To feed the page. It gets cranky when hungry.
{: .quiz }

## ✏️ Editable form — `editable="true"`

Add `editable="true"` and primitive fields become inputs. Click a string or number cell to edit. Booleans toggle via their checkbox with no extra step. Changes are **in-memory only** — refresh discards them.

```yaml
name: Lucky
age: 3
breed: Beagle
weight_kg: 11.2
adopted: true
```
{: .form editable="true" #edit_form_demo }

Numbers stay numeric — the editor rejects non-numeric input by reverting to the previous value. Lists and nested dicts stay read-only for now.

## 🎚️ Interactive fields — sliders & pick-lists

A field renders as a **slider** or a **pick-list** when you describe it with a small config object right in the fence — so the field and its range live together, declared once:

- `{value, min, max, step}` → a **slider**. `step` sets the granularity; `value` is the starting position (omit it to start at `min`).
- `{value, options: [...]}` → a **pick-list** dropdown. `value` is the current choice (omit it to start at the first option).

````markdown
```yaml
lat:   {value: 43.06, min: 43.05, max: 43.075, step: 0.005}
place: {value: Lake Park, options: [Lake Park, Riverside Park, Estabrook Park]}
```
{: .form editable="true" }
````

The widget is inferred from the keys — no separate attribute needed — and the published value is always the plain scalar (`lat` reads back as `43.06`, not the config object), so cells and Python see a clean number or string:

```yaml
lat:   {value: 43.06, min: 43.05, max: 43.075, step: 0.005}
lon:   {value: -87.88, min: -87.89, max: -87.865, step: 0.005}
place: {value: Lake Park, options: [Lake Park, Riverside Park, Estabrook Park]}
```
{: .form editable="true" #interactive_demo title="Scene" }

The older attribute form still works as a fallback (`sliders="lat:43.05:43.075:0.005"`, `options="place=A|B|C"`), but it repeats the field name — prefer the fence.

**Q:** How does a field become a slider?

- [ ] Add `type="slider"` to the `.form` IAL.
- [x] Give its value a `{min, max, step}` config object in the fence.
- [ ] Sliders are automatic for any number field.
- [ ] You can't — numbers are always text inputs.
{: .quiz }

## 🔗 Linked to a datagrid — master/detail

An empty `{: .form master="<id>" }` waits for a row to be clicked in the named datagrid, then fills itself with that row's data. The grid is the list view; the form is the detail view.

A card that follows a table has no words of its own, so it needs no fence: a link paragraph is enough, spelled like a chart or a grid —

```markdown
[The dog](#)
{: .form master="dog_grid" }
```

(the fence form below still works, and is the way to seed a card with its own rows).

```yaml
- name: Lucky
  age: 3
  breed: Beagle
  weight_kg: 11.2
  adopted: true
- name: Wanda
  age: 5
  breed: Poodle
  weight_kg: 7.8
  adopted: true
- name: Max
  age: 2
  breed: Husky
  weight_kg: 24.5
  adopted: false
```
{: .datagrid #dogs height="200" }

```yaml
```
{: .form master="dogs" }

Click a dog in the grid above — the form fills. Click another dog — the form updates. Click the same row again to deselect.

> Key selling point: order doesn't matter. The form can sit above the grid in the source
> and it still works — subscription is by id.
{: .speaker-note }

**Q:** You put the form above the datagrid in the markdown source. Does the binding still work?

- [ ] No — the form subscribes at render time, so it must come after the grid.
- [x] Yes — the form subscribes by id. Source order doesn't matter.
- [ ] Only if you add `order="after"` to the form's IAL.
- [ ] Depends on the browser. Safari is always the exception.
{: .quiz }

## ↔️ Beside a datagrid — the labels fit, the line moves

A card beside a datagrid has little room. Its label column fits the longest
label — never more than half the card — so the values keep the rest. The
line between labels and values is a grip: drag it, and it stays where you
put it, row after row.

```yaml
- name: Lucky
  breed: Beagle
  campus: Milwaukee
- name: Wanda
  breed: Poodle
  campus: Racine
```
{: .datagrid #narrow_grid layout="beside" }

[The dog](#)
{: .form #narrow_form master="narrow_grid" layout="beside" }

## ✏️🔗 Edit a grid row through the form

Combine `editable="true"` AND `master="<id>"`: edits in the form flow back to the grid row immediately.

```yaml
- name: Lucky
  age: 3
  breed: Beagle
  adopted: true
- name: Wanda
  age: 5
  breed: Poodle
  adopted: true
- name: Max
  age: 2
  breed: Husky
  adopted: false
```
{: .datagrid #edit_md_dogs height="180" }

```yaml
```
{: .form master="edit_md_dogs" editable="true" #edit_form_bound }

Click a dog, change a field in the form — the grid cell updates in place. If the grid is also `editable="true"`, double-clicking a grid cell repaints the form too.

## 🏛️ A card on a class — the class is its shape

When the grid shows a **class** (`source="<Class>"`), its card follows the
class: the attributes in the order the class declares them, **every** one of
them — empty until typed, even when the row does not hold it yet — and an
attribute with `enum=` is a **pick list**. The list's own columns come after,
in the file's order. No `fields=` needed: the class says it once.

```csv
what,price
Logo design,80
Flyer text,25
```
{: .dataset #offers }

```python
class Offer(Object, source="offers"):
    what = Attr(str)
    side = Attr(str, enum=["offer", "request"])
    unit = Attr(str, enum=["dollars", "minutes", "energy", "knowledge"])
    taken_by = Attr(str)
```
{: .model }

[the offers](#)
{: .datagrid source="Offer" #offer_grid }

[the offer](#)
{: .form master="offer_grid" #offer_card }

The file holds `what` and `price` only; the card shows *what · side · unit ·
taken by* as the class declares them, then *price*. Pick a side: the row takes it.

```gherkin
Feature: A card on a class follows its class
  Scenario: The class's order, every attribute, an enum as a pick list
    Given the card on the first offer
    :::python
    self.page.offer_grid.select(1)
    self.card: Form = self.page.offer_card
    :::
    When I pick its side
    :::python
    self.card.side = "request"
    :::
    Then the card holds every attribute, and the side I picked
    :::python
    d = self.card.data
    assert d.what == "Logo design", d.what
    assert d.side == "request", d.side
    assert d.taken_by == "", d.taken_by
    :::
```
{: .feature #class_card_proof tags="form" visible="true" status="pending" }

## ↗ A web address opens when asked

A field holding a web address (`https://…`) shows it with a small **↗ Open**
beside it: the site opens in a new tab only when that button is tapped, never
on a tap of the card or its grid row (the CRM's companies, 2026-12-02).

## 📷 Photo fields — a URL becomes the picture

A value that *is* an image — an image-extension URL, or any URL in a field
named `photo` / `image` / `pic` / `avatar` — renders as the picture itself,
not the string. A detail view earns its name:

```yaml
name: Scout
breed: Husky mix
photo: https://placedog.net/400/240?id=17
```
{: .form #photo_form }

A dataset rarely carries the address itself — a `pic` number, say, and a
site that serves pictures by number. `compute=` lets the card build the
address from the row it shows, in the grid's own formula spelling: the
`photo` below exists only on the card, never on the row.

```yaml
name: Scout
breed: Husky mix
pic: 17
```
{: .form #computed_photo_form compute="photo = 'https://placedog.net/400/240?id=' + str(pic)" }

Combined with `master="<grid-id>"`, clicking a row shows that row's photo
— the Adoption Day pattern, the table untouched: a list is a list, a face
is the detail's business.

A formula is any Python expression — an f-string reads best:
`compute="photo = f'https://placedog.net/400/240?id={pic}'"`. In a pad or
the runner that is the whole story. On a page built by the site, write the
closing brace as `\}` — the decoration's own `}` would otherwise end at
the f-string's.

```gherkin
Feature: A photo field shows the photo
  As a reader
  I want an image URL rendered as the image
  So that the detail view shows a face, not a string

  Scenario: The photo row renders an img
    Given the photo form above
    :::python
    self.form: Object = Object._all("#photo_form, [data-lc-id='photo_form']")[0]
    :::
    Then the photo field holds a real image element
    :::python
    assert self.form._q("img")._el is not None
    :::

  Scenario: A computed photo is worn too
    Given the form that computes its photo from a number
    :::python
    self.computed: Object = Object._all("#computed_photo_form, [data-lc-id='computed_photo_form']")[0]
    :::
    When the formula has run
    Then the card shows the picture the formula built
    :::python
    img = self.computed._q("img")
    assert img._el is not None, "no picture — compute= did not derive a photo from pic"
    assert "placedog.net/400/240?id=17" in str(img._attr("src")), f"wrong address: {img._attr('src')}"
    :::
```
{: .feature tags="ui" status="pending" }

## 📂 Loading from a repo file

Point `source` at a repo file with the `file:` prefix — an empty `{: .form }` block loads and renders it live, always showing the current file content:

`````markdown
```
```
{: .form source="file:data/lucky.json" }
`````

Renders to:

```
```
{: .form source="file:data/lucky.json" }

The path is repo-relative; format is auto-inferred from the `.json` / `.yaml` extension (override with `format="…"`). The title-bar *(live)* / *(cdn)* tag shows which source the data came from.

## 🛢️ Fed by a dataset

`source="<dataset id>"` — the card shows that dataset's current row: the one
picked in a grid that shows it, else its first, and it follows the picks.
Read-only unless `editable="true"`.

```csv
Name,Age
Max,2
Bella,4
```
{: .dataset #form_dogs }

[The dogs](#)
{: .datagrid source="form_dogs" #form_dogs_grid }

[This dog](#)
{: .form source="form_dogs" #form_dog_card }

## 🐍 From a Python runner — `show.form()`

Every runner exposes a `show.form(obj)` helper alongside `show()` and `show.grid()`.

```python
class Dog:
    def __init__(self, name, age, breed, adopted):
        self.name = name
        self.age = age
        self.breed = breed
        self.adopted = adopted

lucky = Dog("Lucky", 3, "Beagle", True)
show.form(lucky)

show.form({
    "city": "Tokyo",
    "country": "Japan",
    "population": 37400068
}, title="Tokyo")
```
{: .run #show_form_demo rows="14" }

```python
show.form(obj, title=None)
```

- `obj` — a dict, or any object with `__dict__`. Other types are wrapped as `{'value': str(obj)}`.
- `title` — optional; defaults to `obj.name` / `obj.title` / `obj.label` / `obj.id` if present.

## ⚠️ Limits worth knowing

- **Single record only.** For lists, use `.datagrid`. They pair naturally: grid as overview, form as detail.
- **Lists and dicts are read-only** in v1. Editing a pill list or a nested dict needs richer UI — deferred.
- **Edits are in-memory.** Refresh discards them. No persistence layer yet.
- **Sliders & pick-lists** come from a field's `{min, max, step}` / `{options: […]}` config in the fence (see above). Other validation (`pattern=`, `required=`) — ask.

## 🏁 Final exam — boss level

**Q:** Which of these are TRUE about the form widget? (Pick all that apply.)

- [x] `master="grid-id"` links the form to a datagrid by id.
- [x] Source order doesn't matter — a form above the grid still binds.
- [ ] `null` values render as empty strings.
- [x] `editable="true"` + `master=` makes edits flow back to the grid row.
- [ ] Multiple forms can't bind to the same datagrid.
{: .quiz multi="true" }

**Q:** A learner double-clicks a number cell in an editable form, types `"banana"`, and presses Enter. What happens?

- [ ] The cell turns red and shows a validation error.
- [x] The editor rejects the input and reverts to the previous number.
- [ ] `"banana"` is saved as a string — form doesn't care about types.
- [ ] The whole grid refreshes. Banana clears the cache.
{: .quiz }

```gherkin
Feature: A single object becomes a labeled form
  As a lowcoder
  I want one YAML object rendered as a two-column labeled view
  So that I can show a record's details without writing any HTML

  Scenario: The dog profile at the top renders as a form
    Given the standalone form at the top of this page
    :::python
    self.form: Form = Form(Object._all(".lc-form")[0]._el)
    :::
    When it has finished rendering
    Then it is visible
    :::python
    assert self.form.visible
    :::
    And it shows the dog's name and breed
    :::python
    assert "Lucky" in self.form.text, self.form.text
    assert "Beagle" in self.form.text, self.form.text
    :::
```
{: .feature tags="data" status="passing"}

## 🔗 Related components & examples

```
/components/datagrid
/components/dataset
/components/chart
```
{: .related }

Browse the [🧩 component gallery](/components/) and [🔬 live examples](/components/examples).

[^ial]: **IAL (Inline Attribute List)** — kramdown's `{: .class key="value" }` syntax, placed on its own line right after a block, attaches HTML attributes to that block. See [✍️ Text](/components/text).
