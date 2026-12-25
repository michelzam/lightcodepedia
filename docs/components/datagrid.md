# 📊 Datagrid

Sort, filter, and scroll through data — no Python, no server, no setup. Drop a YAML, JSON, or CSV block on the page and get a fully interactive table.

**This page is the tutorial.** Click 📽️ at the bottom-left to enter slide mode.


## ↔️ Columns in the reader's order

A reader drags a column's header sideways to move it — a mouse at once, a
finger after a short press (a quick swipe still scrolls). The order is kept
on that device for that grid; the page's `columns=` stays the first order,
and **↺** in the grid's corner puts it back (the widths too). Display only:
nothing changes in the list, the class or anyone else's grid.
`reorder="false"` keeps a grid's columns where the page put them.

## 👀 Try it now

Click a column header to sort. Hover the **☰** icon to filter. Drag a column border to resize.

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
- name: Bella
  age: 4
  breed: Labrador
  adopted: true
```
{: .datagrid title="Shelter dogs" }

That's a live grid. Sort by age, filter to `adopted = true`, resize the breed column.

> Predict the sort order before you click — then find the youngest dog.
> The filter question — "show me only the adopted dogs" — always lands well.
{: .speaker-note }

**Q:** You want to see only the Poodles in the grid. Which control do you use?

- [ ] Click the column header twice to filter.
- [ ] Add `filter="true"` to the IAL[^ial].
- [x] Hover the **☰** icon on the Breed column header and type "Poodle".
- [ ] You can't filter — this is just a static HTML table with CSS tricks.
{: .quiz }

## 🛠️ How to make one

Write a YAML list of objects, then put `{: .datagrid }` on the very next line:

````markdown
```yaml
- name: Lucky
  age: 3
  breed: Beagle
- name: Wanda
  age: 5
  breed: Poodle
```
{: .datagrid }
````

Each object becomes a row; its keys become the column headers. Header labels are auto-prettified — `weight_kg` becomes **Weight Kg**.

## 🔎 Filter like a spreadsheet — quiet until asked

A grid bound to a list or a class (`source="…"`) and longer than ten rows
wears a faint **🔎** in its corner. (A grid drawn straight from its own fence
keeps the spreadsheet library's column menus for now.) Tap it: a box
appears under each header. Type a word and only the rows that contain it stay;
`>60`, `<=3` compare numbers, `=Paris` matches exactly, `!closed` leaves rows
out. The boxes add up (every column must agree), the 🔎 counts what is left,
and a second tap clears it all. The reader's own view: nothing is written,
nothing is published, and a master/detail still follows the row you pick.

```yaml
- { city: Milwaukee, state: WI, people: 561 }
- { city: Madison, state: WI, people: 280 }
- { city: Green Bay, state: WI, people: 107 }
- { city: Chicago, state: IL, people: 2665 }
- { city: Springfield, state: IL, people: 113 }
- { city: Minneapolis, state: MN, people: 425 }
- { city: Saint Paul, state: MN, people: 303 }
- { city: Detroit, state: MI, people: 633 }
- { city: Grand Rapids, state: MI, people: 198 }
- { city: Columbus, state: OH, people: 913 }
- { city: Cleveland, state: OH, people: 362 }
- { city: Indianapolis, state: IN, people: 880 }
```
{: .dataset #midwest }

[Midwest cities, thousands of people — try 🔎, then >500](#)
{: .datagrid source="midwest" #midwest_grid }

## ▮ Bars in the numbers — who leads, at a glance

`databars="people"` lays a light bar behind each number of that column, as long
as its share of the column's largest: the leader shows before you read a digit.
A negative number gets a red bar, leftward from zero. The value still reads, and
a header click still re-sorts — the bars follow their rows.

```yaml
- { city: Milwaukee, people: 561, growth: 2 }
- { city: Madison, people: 280, growth: 9 }
- { city: Green Bay, people: 107, growth: 3 }
- { city: Detroit, people: 633, growth: -4 }
```
{: .dataset #bar_cities }

[Cities, thousands of people — and their growth, %](#)
{: .datagrid source="bar_cities" databars="people, growth" sort="-people" #bar_grid }

**The reader's own bars.** On a grid that wears 🔎, open it: each column of
numbers gets a small **▮** beside its filter box — tap it, that column's bars
come on (or go off). Kept on this device for this grid, like the column order;
the author's `databars=` is only where it starts. Try it on the Midwest cities
above: 🔎, then ▮ under *people*.

`databars="true"` bars every column of numbers at once — here `people` and
`growth`, never `city`:

[The same cities, every number barred](#)
{: .datagrid source="bar_cities" databars="true" #bar_all_grid }

A row whose list has a `url` column opens that address when tapped — on a
plain grid only. A grid that feeds a card (it has an `#id`, or wears a class)
selects its row instead; the card shows the address with **↗ Open**.

## 🚪 A grid that opens on an answer

Like any block, a grid can wait: `visible="= quiz.passed"` keeps it shut until
the quiz is answered right — the bootcamp landing opens its offer this way.

**Q:** Which state is Milwaukee in?

- [ ] Minnesota
  > Not quite: Minneapolis is.
- [x] Wisconsin
  > Right — the grid below opens.
- [ ] Michigan
  > Not quite: Detroit is.
{: .quiz #gate_quiz }

[Midwest cities, opened by the answer](#)
{: .datagrid source="midwest" visible="= gate_quiz.passed" #gated_grid }

## 🔧 Knobs

| Attribute | What it does |
|---|---|
| `#id` | Optional — auto-assigned if omitted; add one only to bind or reference this grid |
| `title="…"` | Title bar shown above the grid |
| `height="400"` | Grid height in pixels (default 400) |
| `resize="false"` | The grip under the grid goes. By default the reader drags it to make the grid taller or shorter while working — a double-click gives its height back. A grid that shows all its rows scrolls once it is dragged shorter. Columns, layers and a crossref wear it too: side by side, each column scrolls on its own; layers and a crossref scroll as one. On a phone, press the grip a moment, then drag; a swipe that starts on it still scrolls the page. For that visit only |
| `wrap="true"` | Long cells wrap at their words instead of stretching the table: the grid fits the page, no sideways scroll, a row grows taller instead — for a list of sentences read on a phone |
| `dates="time, city_time@tz"` | These columns print as a date and an hour, `Oct 23 12:00 PM`: a time written without a zone as written, one with a zone on the reader's clock — or, with `@tz`, in the zone the row's `tz` column names (`Europe/London`) |
| `format="yaml"` | `yaml` (default), `json`, or `csv` |
| `editable="true"` | Double-click a cell to edit in place — see below |
| `locked="a, b"` | With `editable`, these columns stay read-only — the facts stay facts, one column is the pen (the form's word too) |
| `master="<id>"` | Filter this grid by the selected row in another grid — see below |
| `save="dogs.yaml"` | The reader's edits persist in *their own* connected repo — relative lands beside the lesson, `/my/…` at the bench root; the fence stays the author's seed — see below |
| `filter="<local>=<master>"` | Required with `master`: which field to match |
| `sort="name"` · `sort="-knowledge"` | The order the table opens in; a leading `-` puts the highest first — a ranking. Numbers compare as numbers. A header click still re-sorts |
| `databars="knowledge, trades"` · `databars="true"` | Each number of these columns sits on a light bar, as long as its share of the column's largest — a ranking read at a glance; a negative one red, leftward from zero. `true`: every column of numbers but `id`. None: no bars — an id, a price or a year would read as a race |
| `columns="i_want, value"` | Show these columns, in this order; the rows keep every field, so a bound card and 💾 still see the whole row. A named column shows even before any row fills it |
| `empty="…"` | What to show when the data is empty — a bound list that starts with no rows (`[]`) shows it, then paints as soon as rows arrive. Say it plainly when the grid is *waiting* on a choice made elsewhere — the default reads like a fault |

**Q:** You have two grids on the same page and they're interfering with each other. What's missing?

- [ ] `format="yaml"` on both.
- [ ] A blank line between the two YAML blocks.
- [ ] An `#id` on each grid — otherwise they interfere.
- [x] Nothing — each grid auto-gets a unique id and stays independent.
{: .quiz }

## 📋 Other data formats

The grid accepts JSON and CSV too — just tell it which with `format=`.

**JSON:**

```json
[
  {"city": "Tokyo",      "country": "Japan",  "population": 37400068},
  {"city": "Delhi",      "country": "India",  "population": 28514000},
  {"city": "Shanghai",   "country": "China",  "population": 25582000},
  {"city": "São Paulo",  "country": "Brazil", "population": 21650000},
  {"city": "Mexico City","country": "Mexico", "population": 21581000}
]
```
{: .datagrid format="json" title="World's largest cities" height="230" }

**CSV:** numbers are auto-coerced to numeric; empty cells stay empty.

```csv
name,age,breed,adopted
Lucky,3,Beagle,true
Wanda,5,Poodle,true
Max,2,Husky,false
Bella,4,Labrador,true
Charlie,1,Pug,false
```
{: .datagrid format="csv" title="Shelter dogs (CSV)" height="230" }

## ✏️ Editable cells

Add `editable="true"` and edit a cell in place. Numbers stay numeric; booleans stay boolean. Changes are **in-memory only** — refresh discards them.

How you open a cell depends on which grid you are looking at: a grid built from a **fence** uses the full AG grid, where editing takes a **double-click**; a grid **bound to a dataset** (`source=` / `bind=`) is the lighter table, where **one tap or click** is enough — which is what a phone actually does.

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
{: .datagrid #editable_dogs editable="true" height="200" }

When a [☷ Form](/components/form) is bound to this grid (`master="editable_dogs"`), edits here repaint the form automatically.

On a grid of a class, **＋** makes a new object and selects it, its first cell open for typing — even on a busy page where the class answers late, and when a database gives the new row back as another object: the new row stays the one selected until you pick another.

A class built on a **query** (`class Trader(Object, source="trader_logins")`, where `trader_logins` is a `.query`) reads only: its rows are answers, not records. No **＋**, no 🗑 in its ⋯, no cell to type in — its properties and its own verbs stay. Nothing to write: the grid sees where the class comes from. The class marketplace's traders (Build-AI, module 10) are the example.

## 💾 Keeping edits — the two-repo contract

Plain `editable="true"` edits are in-memory. Add `save="dogs.yaml"` and they become **the reader's**, permanently: 💾 closes whatever cell is still being edited (so the last keystroke is never lost) and writes the current rows to *their own* connected repo — a relative path lands beside the lesson (the page's folder, full course path, so two courses in one bench never collide); `/my/…` means the bench root — and on the next visit the saved rows replace the fence's. The fence stays the **author's seed** — a lesson can ship deliberately broken data, let every reader repair it in their own space, and the author republishes the lesson forever without touching anyone's repair. **↺ Start over** re-loads the fence data; the reader's file survives until their next 💾. `ƒ` computed columns are stripped on save — a formula is the author's standing part, and it recomputes over the reader's rows anyway. An author testing their own lesson (paired to the source repo) saves under `__sandbox/` instead, so the seed is never rewritten.

```yaml
- name: Rex
  campus: Milwauke
- name: Lucky
  campus: Milwaukee
```
{: .datagrid #repair_me editable="true" save="/my/repairs.yaml" height="160" }

If you're connected, fix `Milwauke`, 💾, refresh — your repair is still there, and this page never changed.

**🕘 Versions** appears next to 💾 once a saved file exists: every keep is a commit in the reader's own repo, so the button lists them, **compare** shows the difference *as a grid* — only the rows that moved, as `− was` / `+ now` pairs with the changed **values** tinted red where they were and green where they are — and **bring back** loads an older set. The **first** 💾 keeps the lesson's own rows as a version first (labelled *the lesson's starter*), so your opening repair has a before to compare against. Restoring is not a rollback — the next 💾 is simply another commit. It's the same panel the [✍️ pad](/components/text) uses, attached in one call, so it can be removed from either component without touching the other.

```gherkin
Feature: A data block becomes an interactive grid
  As a lowcoder
  I want a fenced YAML/JSON/CSV block to render as a live, sortable table
  So that I get a real datagrid with no Python, no server, no setup

  Scenario: The editable dogs block renders one row per object
    Given the #editable_dogs grid above (three dogs)
    :::python
    self.grid: Datagrid = self.page.editable_dogs
    :::
    When the grid has finished rendering
    Then it shows exactly three rows
    :::python
    assert self.grid.row_count == 3, self.grid.row_count
    :::
    And each object's keys became column headers
    :::python
    assert len(self.grid.headers) >= 3, self.grid.headers
    :::

  Scenario: Selecting a master row is a verb, and the detail follows
    Given the cities grid and its dogs detail below
    :::python
    self.cities: Datagrid = self.page.md_cities
    self.dogs: Datagrid = self.page.md_dogs
    assert self.dogs.row_count == 9, self.dogs.row_count
    :::
    When row one is selected — Tokyo
    :::python
    self.cities.select(1)
    :::
    Then only Tokyo's two dogs remain in the detail
    :::python
    n: int = self.dogs.row_count
    assert n == 2, f"detail shows {n} row(s) after select"
    :::
```
{: .feature tags="data" status="passing"}

## 🔗 Master/detail — two grids linked

`master="<master-id>"` + `filter="<local-field>=<master-field>"` makes a detail grid that filters its rows by the row selected in the master. Click a city below — the dogs grid follows.

```json
[
  {"city": "Tokyo",   "country": "Japan",  "population": 37400068},
  {"city": "Delhi",   "country": "India",  "population": 28514000},
  {"city": "Shanghai","country": "China",  "population": 25582000},
  {"city": "São Paulo","country":"Brazil", "population": 21650000},
  {"city": "Mexico City","country":"Mexico","population": 21581000}
]
```
{: .datagrid #md_cities format="json" height="200" }

```json
[
  {"name":"Hachi",  "breed":"Akita",         "age":4,"city":"Tokyo"},
  {"name":"Sakura", "breed":"Shiba Inu",      "age":2,"city":"Tokyo"},
  {"name":"Raj",    "breed":"Pariah",         "age":3,"city":"Delhi"},
  {"name":"Priya",  "breed":"Mudhol Hound",   "age":5,"city":"Delhi"},
  {"name":"Bo",     "breed":"Chow Chow",      "age":6,"city":"Shanghai"},
  {"name":"Mei",    "breed":"Pekingese",      "age":1,"city":"Shanghai"},
  {"name":"Tito",   "breed":"Mutt",           "age":4,"city":"São Paulo"},
  {"name":"Coco",   "breed":"Xolo",           "age":3,"city":"Mexico City"},
  {"name":"Diego",  "breed":"Chihuahua",      "age":5,"city":"Mexico City"}
]
```
{: .datagrid #md_dogs format="json" master="md_cities" filter="city=city" height="240" }

Deselect a city row (click again) and the full dog list returns.

In a `.feature`, that same click is a **verb**: `self.page.md_cities.select(1)`
selects row one, and every master-bound form and detail grid receives it —
the diagram shows `select()` on the grid for exactly this reason.

**Filter syntax:** `filter="<local>=<master>"` — `filter="city=city"` means "show rows where *this* grid's `city` equals the *selected* row's `city`." Foreign key pattern: `filter="city_id=id"`.

> Walk through the filter rule carefully — the left side is always the detail grid's column, the right side is the master's column.
{: .speaker-note }

**Q:** You want a dogs grid to filter by the selected row of a cities grid with `id="cities"`. What attribute do you add to the dogs grid's IAL?

- [ ] `parent="cities"`
- [ ] `linked="cities"`
- [x] `master="cities"` plus `filter="city=city"`
- [ ] `filter="cities"` — one attribute covers everything
{: .quiz }

## ✅ A button writes the selected row

A datagrid on a `source=` always has one row selected — the first, until a
click picks another. A button's Python reaches it as `grid.row`: read a
field, or write one. The write lands in the **dataset** behind the grid
(through its query), so the query runs again, the grid repaints and every
count follows. `grid.next()` selects the row after it. `weekday()` gives
today's day as `Mon` … `Sun`.

```csv
task,done
Feed the dogs,
Walk Scout,
Clean the yard,
```
{: .dataset #chores }

```sql
SELECT task, done FROM chores WHERE done = ''
```
{: .query bind="chores" #todo }

[To do](#)
{: .datagrid #todo_grid source="todo" }

{= todo.count } chores to do.

[✅ Done](#)
{: .button #done_btn }
```python
grid = button.page.todo_grid
grid.row.done = weekday()
grid.next()
```
{: .onclick }

Press ✅: the selected chore gets today's day, leaves the query's answer,
the count drops by one, and the next chore is selected.

```gherkin
Feature: A button marks the selected row and moves on
  As a coordinator working down a list
  I want one press to mark the row I am on and take me to the next
  So that I never lose my place or write anything twice

  Scenario: The chore is done today, leaves the list, and the next one is selected
    Given the to-do grid, its first chore selected
    :::python
    self.grid: Datagrid = self.page.todo_grid
    self.first: str = self.grid.row.task
    self.before: int = self.page.todo.count
    :::
    When the button is pressed
    :::python
    self.page.done_btn.click()
    :::
    Then the chore is marked with today's day in the dataset
    :::python
    done: list[str] = [d for t, d in zip(self.page.chores.values("task"), self.page.chores.values("done")) if t == self.first]
    assert done == [weekday()], f"{self.first} is marked {done}, expected {weekday()}"
    :::
    And it left the list, and the next chore is selected
    :::python
    assert self.page.todo.count == self.before - 1, f"{self.page.todo.count} left, expected {self.before - 1}"
    assert self.grid.row.task not in ("", None, self.first), f"still on {self.grid.row.task}"
    :::
```
{: .feature #row_write_proof tags="data,code" visible="true" status="passing" }

## 📂 Loading from a repo file

Point `source` at a repo file with the `file:` prefix and the grid loads it live — no fenced block, no copy-paste when the file changes:

````markdown
[World cities](#)
{: .datagrid source="file:data/cities.json" title="World cities" height="300" }
````

Renders to:

[World cities](#)
{: .datagrid source="file:data/cities.json" title="World cities" height="300" }

The *(live)* or *(cdn)* tag in the title bar shows which source the data came from. The path is repo-relative; format is auto-inferred from the `.csv` / `.json` / `.yaml` extension (override with `format="…"`).

## 🐍 From a Python runner — `show.grid()`

Every runner exposes a `show.grid(rows)` helper. Pass a list of dicts or objects and get a full datagrid below the output.

```python
dogs = yaml.load("""
- name: Lucky
  age: 3
  breed: Beagle
  weight_kg: 11.2
- name: Wanda
  age: 5
  breed: Poodle
  weight_kg: 7.8
- name: Max
  age: 2
  breed: Husky
  weight_kg: 24.5
""")
show.grid(dogs, title="Dogs from Python", height=220)
print(f"{len(dogs)} rows rendered.")
```
{: .run #show_grid_demo rows="16" }

## ⚠️ Limits worth knowing

- **Array of objects only.** Each item must be a dict (or have `__dict__`). A flat list of scalars won't work as columns.
- **All data loads at once.** Smooth up to ~10k rows in-browser; beyond that you'd want server-side pagination.
- **Edits are in-memory.** Refresh discards them. No persistence layer yet.
- **No column-type overrides.** Types are inferred from values by AG Grid[^ag-grid] — useful 95% of the time, but you can't yet force a column to be "date" or "currency".

## 🏁 Final exam — boss level

**Q:** Which of these are TRUE about the datagrid? (Pick all that apply.)

- [x] YAML, JSON, and CSV are all supported with `format=`.
- [x] Editable changes are in-memory — refresh discards them.
- [ ] `master=` works without a `filter=` attribute.
- [x] `show.grid(rows)` inside a Python runner renders a datagrid below the output.
- [ ] The grid supports server-side pagination by default.
{: .quiz multi="true" }

**Q:** It's demo day. Your grid has 5000 rows and your boss is watching. Will the datagrid handle it?

- [x] Yes — AG Grid virtualizes rows, so only visible ones hit the DOM. 5k is nothing.
- [ ] No — the 500-row hard limit kicks in and truncates silently.
- [ ] Maybe — depends on the browser's karma.
- [ ] Define "handle". It'll load. It'll also melt the laptop.
{: .quiz }

## 🔗 Related components & examples

```
/components/dataset
/components/form
/components/chart
/components/query
```
{: .related }

Browse the [🧩 component gallery](/components/) and [🔬 live examples](/components/examples).

[^ial]: **IAL (Inline Attribute List)** — kramdown's `{: .class key="value" }` syntax, placed on its own line right after a block, attaches HTML attributes to that block. Every component on this site is activated this way.

[^ag-grid]: **AG Grid** — a high-performance open-source grid library (~300 KB JS + CSS) that powers the datagrid and form widgets. Loaded once from jsDelivr[^jsdelivr] and cached.

[^jsdelivr]: **jsDelivr** — a free, fast CDN (content-delivery network) that serves open-source npm packages from edge nodes worldwide. Used here for AG Grid and other JS libraries.
