# 📊 Dataset

Invisible data block that `.datagrid` and `.chart` bind to. Declare data once, reuse across multiple views.

## JSON example

```json
[
  {"month":"Jan","revenue":4200,"costs":2800},
  {"month":"Feb","revenue":5100,"costs":3100},
  {"month":"Mar","revenue":4800,"costs":2950},
  {"month":"Apr","revenue":6300,"costs":3400},
  {"month":"May","revenue":5900,"costs":3200},
  {"month":"Jun","revenue":7100,"costs":3800}
]
```
{: .dataset #monthly }

[Revenue by month](#)
{: .chart source="monthly" type="bar" x="month" y="revenue" title="Revenue (€)" }

[Costs trend](#)
{: .chart source="monthly" type="line" x="month" y="costs" title="Costs (€)" }

[Full table](#)
{: .datagrid source="monthly" rows="4" }

## Databricks — a SQL statement on a warehouse

Apply `{: .dataset }` to a **SQL fence** with `dbx="<warehouse id>"`. The
statement runs on that warehouse through a same-origin proxy (`host=`, default
`/dbx`) that forwards **this browser's own token** and stores nothing. The
token is pasted once, in the bar under the fence, and lives on this device
like every other key here. Rows land on the bus like any dataset: grids,
charts, queries and proofs read them without knowing where they came from.

````markdown
```sql
SELECT region, SUM(arr_kusd) AS arr_kusd FROM finance.accounts GROUP BY region
```
{: .dataset #arr dbx="0123456789abcdef" }

[ARR by region](#)
{: .datagrid source="arr" #arr_grid height="200" }
````

The proxy is one block in the host's reverse proxy, no secret in it:

```nginx
location /dbx/ {
  proxy_pass https://<workspace>.cloud.databricks.com/;
  proxy_set_header Authorization $http_authorization;
}
```

Numeric columns arrive as numbers, results in chunks are followed to the
end, `refresh="60"` re-runs the statement every minute, and a refused token
says so in the bar instead of failing silently.

**A host that signs its users in** needs no paste at all. With no token on
the device, the page asks the host once without one: a host behind the
company's own sign-in (Lightcode Local in a container, behind Entra ID)
forwards the user's own token, and the bar stays quiet; a plain pass-through
refuses, and only then the bar asks.

## Master/detail — dataset → grid → chart

Give the bound grid an **id** and it becomes a master/detail source: clicking
a row publishes it, and a `master` chart renders that row's numeric fields.
One dataset, declared once — the grid is its list view, the chart the detail
view of your selection.

[Pick a month](#)
{: .datagrid source="monthly" rows="6" #monthly_grid }

[Selected month](#)
{: .chart master="monthly_grid" x="month" height="240" }

```gherkin
Feature: One dataset feeds many bound views
  As a lowcoder
  I want to declare data once and bind several grids and charts to it
  So that every view stays in sync without copy-pasting the data

  Scenario: A dataset declared once is shared by every bound view
    Given the #monthly dataset declared once above
    :::python
    self.ds: Dataset = self.page.monthly
    :::
    When a grid binds to it with source="monthly"
    :::python
    self.grid: Datagrid = self.page.monthly_grid
    :::
    Then the dataset holds all six months
    :::python
    assert self.ds.count == 6, self.ds.count
    :::
    And the bound grid renders every row
    :::python
    assert self.grid.row_count == 6, self.grid.row_count
    :::

  Scenario: Any bound grid row is selectable
    Given the #monthly_grid bound grid above
    :::python
    self.trs: list = self.page.monthly_grid._qq("tbody tr")
    :::
    When I click its second row
    :::python
    self.trs[1]._el.click()
    :::
    Then that row is the only selected row
    :::python
    assert self.trs[1]._el.classList.contains("lc-dg-selected")
    assert not self.trs[0]._el.classList.contains("lc-dg-selected")
    :::
```
{: .feature tags="data" status="passing"}

## Timestamps read on your clock

A cell holding a UTC stamp (`2026-09-09T01:43:04Z`) prints in the reader's local time; hover it for the UTC. A stamp with a zone offset (`2026-09-11T11:56:32.000-05:00`, the way GitHub dates an invitation) prints the same way, and the hover shows its UTC. The data keeps what it was given — only the printing changes, in grids and in the read-only fields of a card.

```json
[
  {"who":"zara","joined":"2026-09-04T18:05:49Z"},
  {"who":"ada","joined":"2026-09-09T01:43:04Z"},
  {"who":"Mike","joined":"2026-09-10T14:32:45Z"},
  {"who":"wassim","joined":"2026-09-11T11:56:32.000-05:00"}
]
```
{: .dataset #joins }

[Who joined when — opened in name order](#)
{: .datagrid source="joins" #joins_grid sort="who" }

## CSV example

```csv
name,score,attempts
Alice,92,3
Bob,78,5
Carol,88,2
Dave,65,7
Eve,95,1
Frank,71,4
```
{: .dataset #scores }

[Scores](#)
{: .datagrid source="scores" rows="3" }

## Remote / URL source

Apply `{: .dataset }` to a **link** — the href is fetched and parsed as JSON or CSV. The datagrid shows `⏳ Loading…` until data arrives (charts too).

[todos — jsonplaceholder](https://jsonplaceholder.typicode.com/todos?_limit=8)
{: .dataset #todos }

[Todo list](#)
{: .datagrid source="todos" rows="5" }

````markdown
[todos — jsonplaceholder](https://jsonplaceholder.typicode.com/todos?_limit=8)
{: .dataset #todos }

[Todo list](#)
{: .datagrid source="todos" rows="5" }
````

## A list that writes back — a sheet, by its key

A link can also **take** rows. Write `key:<name>` instead of an address:
the real address of a sheet that takes writes is a key, so it lives on
the device, never in the page. The first time, the page asks for it in a
small field and keeps it. In Python, `append` adds one row: the row shows
at once, is sent to the sheet, and the sheet is read back.

````markdown
[the walk sheet](key:walk_sheet)
{: .dataset #walks }

[🐾 I walked a dog](#)
{: .button }
```python
button.page.walks.append({"dog": "Biscuit", "walker": "Ada", "at": weekday() + " " + clock()})
```
{: .onclick }
````

The sheet itself is any service that answers a GET with the rows (JSON
or CSV) and takes a POST of `{"append": {…}}`, a Google Sheet with a
small Apps Script web app for instance. Module 06's *Who Walked Whom*
uses one. `clock()` gives the time as a person writes it (`16:05`),
the way `weekday()` gives the day.

A button can also **put** a row by its key: the row whose key matches
takes the new fields, and when none matches, the row is added —
`button.page.features.put({"what": "The gate", "value": 0.9}, key="what")`.
The key keeps its own spelling; the match ignores capitals and spaces.
Module 08 assigns a stakeholder's values to each feature this way. And
**replace** makes the list exactly the rows given, in that order —
`button.page.features.replace(rows)`: module 08 imports one row per
feature of the map, keeping what was said about each, and nothing else. A
sentence or an agent reads a whole list as **rows**: `{= wanted.rows }`.

A list read from elsewhere is read again when the reader comes back to the
page (from the sheet's tab, say), on its grid's **↻**, and every N seconds
with `refresh="N"` on the dataset. A Google Sheet's own link
(`…/spreadsheets/d/<id>/edit…`) reads as rows when the sheet is shared
"anyone with the link can view"; writing still goes through its script.
`sheet="Sheet1"` on the dataset names the tab to read (and, through the
script, to write); without it, the first tab.

A sentence can also read the **first** row of any list, not only count
them: **{= todos.first.title }** is the first todo above
(`{= todos.first.title }`).

## A list in a database — one `.database`, a table per class

A `.database` line names a database by a short name; the link's scheme
says what kind it is. A model on it makes each class a table of the same
name (`Walk` ↔ `walk`, `FosterFamily` ↔ `foster_family`; `source=` only
when the table is named otherwise). Nobody writes a line of database code.

````markdown
[the shelter](supabase://shelter)
{: .database #shelter unlisted="…" }

```python
class Walk(Object):
    dog = Attr(str)
    walker = Attr(str)
    hour = Attr(str)
```
{: .model source="shelter" }

[the walks](#)
{: .datagrid source="Walk" #walks }
````

No address and no key in the page: a `databases.yml` in the course folder
(or any folder above the page) gives them, for every page below it.

```yaml
shelter:
  url: https://<project>.supabase.co
  key: sb_publishable_…
```

`unlisted="…"` is the database's unlisted name, like a document shared
"anyone with the link": whoever has the page reads and writes, nobody else
sees the tables. The database is set up once (one SQL script); after that
the author's device, which holds the author key, lets each class create its
table and add the columns it gains, and tells the author the name to write
on the `.database` line.

At the grid's top right: **＋** makes an object, the save state shows
**✓** saved, **●** waiting, **⟳** saving, **⚠** refused (tap to retry), and
**↻** (on hover) reads the tables again. Changes save **by themselves**: a
closed cell, a deletion, a new object once it holds a value. A class with no
state opens its methods from a light **⋯** in each row's gutter.

A reference — `dog = Attr(Dog)` — shows the referenced object's name
(its first text attribute) and a ⌄ that opens the list of its class's
objects; the table keeps its `id`. A `@property` is a computed column:
read-only, worked out each time, never stored.

```python
class Walk(Object):
    dog = Attr(Dog)
    walker = Attr(str)

    @property
    def who(self):
        return (self.dog.name if self.dog else "?") + " & " + self.walker
```

An attribute declared `hidden=True` shows in no grid or form; `was="old"`
renames its column, data kept. A column no attribute declares any more is
hidden, never dropped unasked — the author's 🧹 drops it.

A class and its methods wear an icon from their one-line docstring: the
emoji that starts it is the icon, the rest its description. The grid's
title shows the class's icon instead of ▦, the row menu and the form's
buttons show each method's.

```python
class Walk(Object):
    """🦮 One walk of a shelter dog."""
    dog = Attr(str)

    def remind(self):
        """🔔 Remind the walker."""
```

The table keeps its own notes on every line, in columns whose names start
with `_` (when it last changed, how, from where): the page never shows
them and never sends them. When the database cannot be reached, the grid
says so under its columns, and stays ready.

The same line serves a warehouse: `[the warehouse](databricks://acme/<warehouse id>)`
`{: .database #warehouse }`, and a SQL fence with `{: .dataset #arr source="warehouse" }`
runs there (see Databricks above; the proxy root comes from `databases.yml`,
`/dbx` by default). A lone dataset may also name its table itself:
`[walks](supabase://shelter/walk)` `{: .dataset #walks unlisted="…" }`.

## 📬 A mailbox as a list — Gmail, read only

`gmail://me` is a list like any other: the reader's own Gmail, **read only**,
in their browser. A **🔑 Connect Gmail** button asks Google for read-only
access; the token stays in that tab (about an hour), and the messages'
heads arrive as rows — `id`, `thread`, `at`, `sender`, `to`, `subject`,
`snippet`, `direction` (sent or received). Nothing of a mail is ever saved:
a class over the rows decides what becomes a trace (the lab's CRM turns a
pitch's sent mail and its replies into touches, keeping a date, a sender, a
subject and the message's id).

```markdown
[my mailbox](gmail://me?q=newer_than:30d&max=100)
{: .dataset #mailbox }
```

```python
class Message(Object, source="mailbox"):
    id = Attr(str)
    thread = Attr(str)
    at = Attr(str)
    sender = Attr(str)          # "from" is a Python word, hence sender
    to = Attr(str)
    subject = Attr(str)
    snippet = Attr(str)
    direction = Attr(str, enum=["sent", "received"])
```

`q=` is Gmail's own search (`from:`, `label:`, `newer_than:`…), `max=` caps
the messages read (500 at most). The sign-in needs the site's Google client
(`_data/gmail_door.yml`, the lab only for now) or the page's own
(`window.lcGmailClient`); without one the button says so.

## Clickable rows

Add a `url` field to any row — the column is **hidden** and the whole row becomes a clickable link (opens in a new tab).

```json
[
  {"name":"Google","type":"Search","url":"https://google.com"},
  {"name":"GitHub","type":"Code","url":"https://github.com"},
  {"name":"MDN","type":"Docs","url":"https://developer.mozilla.org"}
]
```
{: .dataset #links }

[Sites](#)
{: .datagrid source="links" }

## A few columns shown, the whole row published

`columns="topic, title"` on a bound grid shows those columns, in that order,
and nothing else — the row it publishes on a click is still the whole row.
So a narrow list can sit beside a card that reads every field.

```json
[
  {"topic":"Chipmaking","title":"India brings five new plants into production","summary":"Twelve projects approved, five producing.","quote":"We can jump ahead."},
  {"topic":"Diabetes","title":"Lilly wins approval for one dose each week","summary":"A weekly insulin shot.","quote":"Fewer injections."}
]
```
{: .dataset #stories_few }

[Two columns, click one](#)
{: .datagrid source="stories_few" #few_grid columns="topic, title" }

[The whole story](#)
{: .form master="few_grid" #few_card }

```gherkin
Feature: A grid shows a few columns and publishes the whole row
  As an author
  I want a narrow list beside a card that reads every field
  So that the list stays scannable and the detail stays complete

  Scenario: Only the named columns are drawn
    Given the grid with columns="topic, title"
    :::python
    self.grid: Datagrid = self.page.few_grid
    :::
    Then it draws two headers, in the order named
    :::python
    heads = [h._el.textContent.strip() for h in self.grid._qq("thead th")]
    assert heads == ["Topic", "Title"], heads
    :::

  Scenario: The published row keeps the hidden fields
    Given the grid and its bound card
    :::python
    self.trs: list = self.page.few_grid._qq("tbody tr")
    :::
    When I click the second row
    :::python
    self.trs[1]._el.click()
    :::
    Then the card holds the summary the grid never drew
    :::python
    card: Form = self.page.few_card
    assert card.data.summary == "A weekly insulin shot.", card.data.summary
    :::
```
{: .feature #columns_proof tags="data" visible="true" status="passing" }

## 🎨 An enum, dressed like a state

An enum is a state whose moves are all free. It takes the same spelling,
`"value:color:emoji"`, and only the **value** is stored; grids and cards
show the emoji and a tint of the colour, the pick list stays free. The value
takes the field's type: `Attr(int, enum=["1:gray:⚪", …])` stores the number.
An entry dresses only with two colons, so a value like `10:30` stays a value.

```csv
ticket,channel,priority
Login fails,email,3
Invoice copy,call,1
Outage,email,5
```
{: .dataset #tickets }

```python
class Ticket(Object, source="tickets"):
    ticket = Attr(str)
    channel = Attr(str, enum=["email:blue:✉️", "call:green:📞", "chat:purple:💬"])
    priority = Attr(int, enum=["1:gray:⚪", "3:gold:🟡", "5:orange:🔥"])
```
{: .model }

[the tickets](#)
{: .datagrid source="Ticket" #tickets_grid }

[the ticket](#)
{: .form master="tickets_grid" #ticket_card }

## ☷ A card on demand

A grid on a class, with an id, wears **☷** in its corner: a tap shows the
card of the picked row under the grid, a second tap hides it. Nothing to
write — it is the same card a page declares with `master=`. A grid that a
written card already follows does not need one, so it shows no ☷.
**Hold** ☷ (or right-click) to choose where the card stands — **below**,
**beside** or **behind** the grid, the three words of a page's `layout=`;
beside wears the grip every beside part has, at the card's left border; behind makes the grid and its card two tabs. A tap then keeps the last
choice, on this device.

[the tickets, bare](#)
{: .datagrid source="Ticket" #tickets_bare }

## 📏 A rule between fields

A class says how its links agree with a **`Rule`**: a path along the links,
compared, in one line, with the sentence a person reads. It is found in the
class as an `Attr` or a `State` is, under the name you give it.

```yaml
- { id: acme, name: Acme }
- { id: bolt, name: Bolt }
```
{: .dataset #firms }

```yaml
- { id: ana, name: Ana, firm: acme }
- { id: ben, name: Ben, firm: acme }
- { id: cleo, name: Cleo, firm: bolt }
```
{: .dataset #people }

```yaml
- { subject: Kickoff, firm: acme, contact: ana }
- { subject: Demo, firm: bolt, contact: cleo }
- { subject: Follow-up, firm: acme }
```
{: .dataset #meetings }

```python
class Firm(Object, source="firms"):
    name = Attr(str)
    id = Attr(str)


class Person(Object, source="people"):
    name = Attr(str)
    id = Attr(str)
    firm = Attr("Firm")


class Meeting(Object, source="meetings"):
    subject = Attr(str)
    firm = Attr("Firm")
    contact = Attr("Person")
    at_the_firm = Rule("contact.firm == firm", "a meeting's contact works at the meeting's firm")
```
{: .model }

[the meetings](#)
{: .datagrid source="Meeting" #meetings_grid }

- **The pick list keeps the rule**: *Follow-up* is with Acme, so its
  contact offers Ana and Ben, never Cleo.
- **An edit that breaks it is refused**, from the grid, a card or code,
  with the sentence as the reason; the value stays as it was.
- **A side not picked yet holds**: a meeting with no contact keeps the rule.
- `meeting.at_the_firm` reads `True` or `False`; `rules(Meeting)` lists it.
- **The paths**: `contact.firm.name`, `self.x`; `==` `!=` `<` `<=` `>` `>=`
  `in` `not in`, `and` `or` `not`, numbers, text, `None`, lists. No calls: a
  rule reads, it runs nothing. `@invariant` stays for what no path says.
- **On the class diagram** the rules have their own floor, between the
  attributes and the methods: 📏 and the name; the path and the sentence on
  hover. An enum wears 🔽.

[Meeting](#)
{: .diagram scope="Meeting" }

## ☷ A referenced object's card

Every reference wears a small **☷** beside its name, in a grid's cell and on
a card's row: a tap opens the referenced object's own card under it, a second
tap closes it. A meeting's *contact* opens Ana's card; on it, Ana's *firm*
opens Acme's — a chain, one card under the other. The card follows the row:
pick another meeting and it shows that meeting's contact. It edits like any
card, and its title says how many objects point at it, since an edit there
moves them all.

**✕** closes a card that was opened rather than written — a ☷ card and a
referenced object's card — right where it stands.

**One list, every view.** A grid, its card, a referenced card: each shows
the class's one list. An edit made in any of them lands in that list at
once, before any save, and every other view of the same object repaints. A
list with `save=` then turns its grid's 💾 amber (or saves itself with
`autosave="true"`), whichever view the edit came from; a list without
`save=` keeps the edit in the page only, until reload.

## 🧥 A class as source — the list, dressed

A class **is** a dataset: its name is a dataset id. Say `source="<dataset>"`
on the class and the list's rows become its objects, the list's columns its
fields, nothing redeclared. The class adds what a list cannot say: a
**state**, and the **verbs** that move it.

```csv
family,dog,stage,since
Nguyen,Biscuit,asked,Tue
Diallo,Scout,met,Tue
Alvarez,Scout,home,Sat
```
{: .dataset #calls }

```python
class Family(Object, source="calls"):
    stage = State("asked", "met", "home")

    @transition("asked", "met")
    def meet(self):
        self.since = weekday()

    @transition("met", "home")
    def adopt(self):
        self.since = weekday()


class Foster(Family):
    until = Attr(str)

    def give_back(self):
        self.since = weekday()
```
{: .model }

[the families](#)
{: .datagrid source="Family" #family_grid }

[the family](#)
{: .form master="family_grid" #family_card }

Three things to see: the `stage` cell wears a chip, and the row's gutter
**⋯** opens the verbs — those this stage allows are live, the others grey
and say what they need; a tap
on a row selects it (a row is always selected), and a **double click** on
another cell — or a second tap on the selected row — opens it for typing,
the old value selected, the edit going through the object
(`editable="false"` closes them, and takes ➕ New away: a board to read, not to fill); **➕ New** and **🗑 Delete** are there
without a line of yours, every object is born with them. A class with
subclasses on the page — `Foster(Family)` here — makes ➕ New a pick: a
Family or a Foster, and the new row is selected. A Foster's gutter carries its
own verb, *give back*, and its card its own field, *until*. `State("asked", "met", "home")` lists the stages in
order, `@transition("asked", "met")` goes from one to the other: no
brackets needed for one state. Click a row: the form shows the object, its state as a chip beside
the same verbs as buttons, the rest editable through the object. And the
class *is* the list: a cell counts **{= Family.count }** families, the
same **{= calls.count }** rows.

```gherkin
Feature: A class wears a dataset
  As a page author
  I want a class over my list, with a state and verbs, without redeclaring its columns
  So that a grid on the class refuses what the stage forbids and counts what the list counts

  Scenario: The rows are the objects, the columns their fields
    Given the dressed list
    :::python
    self.fam: Dataset = self.page.Family
    self.calls: Dataset = self.page.calls
    :::
    Then the class counts what the list counts
    :::python
    assert self.fam.count == self.calls.count == 3, (self.fam.count, self.calls.count)
    :::
    And a row is an object with the list's columns and the class's state
    :::python
    self.nguyen: Family = self.fam.row(family="Nguyen")
    assert self.nguyen.dog == "Biscuit" and self.nguyen.stage == "asked"
    :::

  Scenario: What the stage forbids is refused, in code as in the grid
    Given a fresh family, nobody met it yet
    :::python
    self.fam: Family = Family.new()
    self.fam.family = "Proof"
    assert self.fam.stage == "asked"
    :::
    When the dog is sent home too early
    :::python
    self.refused: str = ""
    try:
        self.fam.adopt()
    except PreconditionError as e:
        self.refused = str(e)
    :::
    Then the verb is refused and names the missing stage
    :::python
    assert "met" in self.refused, self.refused
    :::
    And after meeting, the list itself moved
    :::python
    self.fam.meet()
    assert self.page.calls.row(family="Proof")["stage"] == "met", "the class moved, the list did not"
    self.fam.delete()
    :::

  Scenario: Born verbs — the list grows and shrinks
    Given the families as they are
    :::python
    self.n: int = self.page.Family.count
    :::
    When one is added, then removed
    :::python
    self.fresh: Family = Family.new()
    assert self.page.calls.count == self.n + 1 and self.fresh.stage == "asked"
    self.fresh.delete()
    :::
    Then the count is back
    :::python
    assert self.page.Family.count == self.n == self.page.calls.count
    :::
```
{: .feature #class_source_proof visible="true" status="pending" tags="model" }

## 👁 One button for every view

The same rows can be seen eight ways, and one discreet button in the grid's
corner offers them. It wears the icon of the view that is on; tap it, and
each row travels from its old place to its new one:

| View | Offered when | What the reader picks |
|---|---|---|
| ▤ **Rows** | always | nothing |
| ☷ **Form** | always | nothing |
| ▥ **Columns** | the class has a state or an enum | the one the columns stand on; side by side or stacked, and how high |
| ▦ **Crossref** | two of these, or references to other classes | the columns and the rows, ⇄ swap |
| 🕸 **Graph** | two columns can be the ends of a link | where each row starts and ends, ⇄, what an arrow says |
| 📊 **Chart** | a state, an enum, a reference, a date or a text that comes back | one bar per what, its height, bars or a line |
| 🗺️ **Map** | the rows hold a `lat` and a `lng`, or a column of places: towns, countries | what says where each row stands, and where it goes: an arrow |
| 📅 **Calendar** | the rows hold a date, or a day of the week | the date each row stands on, and what it shows: a month, a month and a day, a week, 2 days |

The panel stays open while you try one view after another, a little see-through
so the rows show behind it; a tap elsewhere closes it.

Nothing to write: every grid with a `source=` that holds rows has it. The reader's choice is kept on their device, and a check reads the
same rows whatever view is on. For you, the author:

- **`view=`** and **`by=`** say where it starts: `view="columns" by="stage"`,
  `view="crossref" by="columns, rows"`, `view="graph" by="start, end"`,
  `view="chart" by="unit"`, `view="map" by="city"`;
- **`views="rows, columns"`** offers only those; **`views="rows"`** takes the
  button away.

A graph is never guessed: with no pair of yours, the reader chooses both ends,
the likely ones first — two texts that share names, two references to one class.

[the tickets, rows or columns only](#)
{: .datagrid source="Ticket" views="rows, columns" #tickets_two }

[the tickets, rows and nothing else](#)
{: .datagrid source="Ticket" views="rows" #tickets_locked }

## ☷ A grid as a form

One row at a time, in the page's own [Form](/components/form): **‹ ›** go to the
row before and the row after, and "3 of 7" says where you are. On a class, the
form has the class's shape, its pick lists and its verbs, and an edit goes to the
row. Offered on every grid; **`view="form"`** starts there.

[the ballparks, one by one](#)
{: .datagrid source="Ballpark" view="form" editable="false" #ballparks_form }

- The row picked is the one shown: change the view, the same row stays.
- **▶** turns the pages by itself, see [Play the rows](#-play-the-rows-in-any-view).
- To keep the list in sight with the form beside it, use **☷** in the corner.

## ▥ A grid as columns

`view="columns"` shows a class's rows as cards, one column per value of a
state or an enum — `by="stage"`, else the class's state, else its first
enum. The columns keep the class's order and wear its dress, with a count.
A card shows the grid's columns, the first as its title — every state or
dressed enum as a **chip** on its last line, between ‹ and ›, as the columns'
heads wear them — and moves:

- **‹ ›** take it to the column before or after — for a state, through the
  transition that leads there (greyed, with what it needs, when its guard
  says no; absent when no transition leads there); for an enum, by value;
- **drag** it (with a mouse): only the columns a move reaches light up; the
  drop makes the move, a small menu asks when two transitions lead there;
- **⋯** opens its verbs, as in a row's gutter.

**An empty column folds** to a thin strip, its name upright, so the ones that
hold cards get the room; hover it, tap it, or drag a card onto it and it opens.
It unfolds by itself when a card lands there. A board with no card at all
keeps its columns open.

The cards glide to their new place. Everything else is the grid's: a tap
selects (the card that follows the grid follows), ＋ adds, ☷ shows the card,
🔎 filters the cards. The reader changes the view with one button, below.

[the families, as columns](#)
{: .datagrid source="Family" view="columns" by="stage" #families_cols }

**Cards by their chips.** In columns, 🔎 also shows every chip value the cards
wear as a toggle: tap one to hide its cards, again to bring them back — kept
for this reader, beside the view. The author may open a grid already filtered:
`chips="channel: email"` shows only those values (several: `"a: x, y; b: z"`).
A filter on a field the cards do not show stays fixed, with no toggle: a
reader cannot bring back what no chip names.

[the tickets sent by email, by priority](#)
{: .datagrid source="Ticket" view="columns" by="priority" chips="channel: email" columns="ticket, channel" #email_cols }

### ▥ A card's own buttons, and its fold

Three knobs make the cards a board people act on without a menu:

- **`verbs="meet:🤝 Meet, adopt:🏠 Adopt"`** — those verbs of the class's
  state, as buttons on the card: shown while the card's state allows the
  verb, grey with what it needs when its guard says no, gone otherwise. The
  word after `:` is the button's label; without one, the verb's own name.
  One click, the verb runs, the card moves.
- **`fold="since"`** — those fields behind a **details** fold on the card;
  a web address there is a link, a page of the site (`/lab/site/bootcamps#try`)
  a ▶ link that opens here, and a `mailto:` a ✉️ link that shows its subject,
  never an address. The card stays short until a reader asks.
- **`col_width="12em"`** — a narrower or wider column, so six fit a page.
- **`labels="false"`** — the value alone on a card's lines and in its fold,
  without the field's name: for a reader who needs the words, not the form.

An enum that is `required=True` draws no **—** column: every card has a
value.

[the families, a button on each card](#)
{: .datagrid source="Family" view="columns" by="stage" verbs="meet:🤝 Meet, adopt:🏠 Adopt" fold="since" col_width="12em" #families_acts }

[the same families, the values alone](#)
{: .datagrid source="Family" view="columns" by="stage" fold="since" col_width="12em" labels="false" #families_bare }

### ▥ The columns as rows, and as a funnel

**`stack="true"`** lays each column as a full-width row, the first on top, its
cards side by side: better than columns when one of them is much longer than
the others. A card moves with ↑ and ↓, or dragged to another row.
**`indent="6, 6"`** steps the rows in from the left and from the right, in
percent of the width, one step a row:

| `indent=` | shape |
|---|---|
| `"6, 6"`, or `"6"` | a funnel: each row narrower than the one above |
| `"-6, -6"` | a Christmas tree: each row wider, the last one full |
| `"6, 0"` | a staircase from the left; `"0, 6"` from the right |
| `"6, -6"` | a slant: every row as wide, each further right |

The steps follow the order of the values, never the number of cards; when
they would leave the narrowest row under 40 % of the width, they all shrink
alike. There, `col_width=` is the least width of a card. **`lines="1"`** keeps
each row one card high, the others reached sideways; the reader changes both,
layout and lines, from the view's panel.

```csv
moment,what,phase
Open house,a visitor builds something in minutes,attract
Poster,one line you can read from the door,attract
First app,iPad or laptop: it runs the same day,engage
Portfolio,work an employer can open and run,succeed
```
{: .dataset #moments }

```python
class Moment(Object, source="moments"):
    moment = Attr(str)
    what = Attr(str)
    phase = Attr(str, enum=["attract:blue:🧲", "engage:gold:🔥", "succeed:purple:🏅"], required=True)
```
{: .model }

[a learner's road, as a funnel](#)
{: .datagrid source="Moment" view="columns" by="phase" stack="true" indent="6, 6" labels="false" #moments_funnel }

[the same road, as a Christmas tree](#)
{: .datagrid source="Moment" view="columns" by="phase" stack="true" indent="-6, -6" labels="false" #moments_tree }

[the families, as a staircase](#)
{: .datagrid source="Family" view="columns" by="stage" stack="true" indent="6, 0" #families_stairs }

### ▦ Two fields: a crossref

**`view="crossref" by="criterion, room"`** names two fields: the first makes the columns, the
second the rows, and a cell holds what stands at the crossing. Each may be a
state, an enum, or a **reference** to another class: its objects then become
the heads, by name. With **one field left** in `columns=` a cell is a small
mark in that field's dress, so a rating reads as a colour; with more, it is
the usual card. An empty cell shows as one: it is a question nobody answered.

```csv
id,name
cosy,Cosy
big,Holds 40
free,Costs nothing
```
{: .dataset #room_criteria }

```csv
id,name,seats
library,Library,60
cafe,Corner café,15
gym,Old gym,200
```
{: .dataset #rooms }

```csv
room,criterion,rating,why
library,cosy,3,quiet but formal
library,big,5,
library,free,5,the town lends it
cafe,cosy,5,
cafe,big,1,fifteen seats
gym,cosy,1,it echoes
gym,big,5,
gym,free,3,cleaning is ours
```
{: .dataset #room_ratings }

```python
class RoomCriterion(Object, source="room_criteria"):
    name = Attr(str)

class Room(Object, source="rooms"):
    name = Attr(str)
    seats = Attr(int)

class RoomRating(Object, source="room_ratings"):
    room = Attr(Room)
    criterion = Attr(RoomCriterion)
    rating = Attr(str, enum=["1:red:", "3:gold:", "5:green:"])
    why = Attr(str)
```
{: .model }

[which room for the open house?](#)
{: .datagrid source="RoomRating" view="crossref" by="criterion, room" columns="criterion, room, rating" sort="-room.seats" #rooms_crossref }

[the tickets, by priority and channel](#)
{: .datagrid source="Ticket" view="crossref" by="priority, channel" columns="ticket, priority, channel" col_width="11em" #tickets_crossref }

The reader chooses both fields too, and swaps them, from the view's button. A tap on a mark or a card selects it, and ☷ opens its card, to read
the reason or change the value. Dragging a card to another cell changes both
fields, each by its own rule; a reference never changes by a drop. The rows
follow the grid's `sort=` when they are references; `sort="room.name"` reads
the field on the room itself and orders the rooms wherever they stand, rows or
columns, and `filter="room.town=obj"` follows the reference the same way.
`height=` keeps the heads in sight while it scrolls; `stack=` has no effect here.

## 🕸 A grid as a graph

`view="graph"` reads each row as a **link**: `by="start, end"` names the
column where it starts and the column where it ends. Every name met in either
column is one node; the nodes push apart, the links pull, and you can drag
them. A plain list is enough, no class needed:

```csv
what,by,taken_by,price,unit,day
Morning run,ana,ben,3,energy,2026-12-01
Pasta night,ben,ana,8,dollars,2026-12-02
Loops in 30 min,cleo,ana,100,knowledge,2026-12-02
Bike repair,ben,ana,12,dollars,2026-12-04
A logo sketch,dev,ben,12,dollars,2026-12-05
Taste testers,ana,cleo,10,minutes,2026-12-07
Feedback on a poster,dev,cleo,40,knowledge,2026-12-08
Guitar lesson,cleo,,15,minutes,2026-12-08
A playlist,eli,,5,minutes,2026-12-09
```
{: .dataset #swaps }

[who trades with whom](#)
{: .datagrid source="swaps" view="graph" by="by, taken_by" height="340" #swaps_graph }

[One swap](#)
{: .form master="swaps_graph" #swap_form }

- **One arrow per pair and direction**, with its number: how many rows. Two
  people who took from each other wear two arrows.
- **Tap an arrow**: its rows are listed under the graph; pick one and the form
  follows, as in any grid. **Tap a node** to see everything it is part of.
- **A row with no end draws no arrow**: it is counted under the graph, and the
  node it starts from still shows.

**`measure=`** says what an arrow tells: `count` (the default), `sum(price)`,
`avg(price)`, `min(price)`, `max(price)`, or `rows` for one arrow per row. Add
up only what shares a unit: the prices above are all in dollars.

A column that is a **reference** gives nodes that are objects: their name, their
class's icon, and ☷ to open their card. Rows that all wear the same color lend
it to their arrow.

```csv
id,name
mke,Milwaukee
par,Paris
nyc,New York
rome,Rome
```
{: .dataset #graph_towns }

```csv
number,start,finish,seats,status
LC1,mke,nyc,120,on time
LC2,nyc,mke,90,late
LC3,nyc,par,240,on time
LC4,par,nyc,210,on time
LC5,nyc,par,180,on time
LC6,par,rome,130,late
```
{: .dataset #graph_flights }

```python
class Town(Object, source="graph_towns"):
    """📍 A town with an airport."""
    name = Attr(str)

class Flight(Object, source="graph_flights"):
    """✈️ One flight, from a town to another."""
    number = Attr(str)
    start = Attr(Town)
    finish = Attr(Town)
    seats = Attr(int)
    status = Attr(str, enum=["on time:green:", "late:crimson:"])
```
{: .model }

[the seats between towns](#)
{: .datagrid source="Flight" view="graph" by="start, finish" measure="sum(seats)" height="320" #flights_graph }

The line above the graph says how to read it. Tap it, or the view's button, for
another start, another end, **⇄** or another number. The graph only shows; the rows are changed in the table, the
form, or by their verbs. Past some forty nodes it becomes a hairball: 🔎
filter it, or use a crossref, which takes the same pair.

## 📊 A grid as a chart

`view="chart" by="unit"` gathers the rows by one field and draws a bar for
each value. No query to write: the grid counts, or adds up.

[what is traded, in how many swaps](#)
{: .datagrid source="swaps" view="chart" by="unit" height="230" #swaps_chart }

- **`by=`** is a state, an enum, a reference, a text that comes back, or a
  **date**: then it is a line, one point a day (a month or a year when the
  dates spread wide), the empty days included.
- **`measure=`** is the height: `count` (the default), `sum(price)`,
  `avg(price)`, `min(price)`, `max(price)`; the same word as on a graph.
- **`type="line"`** or **`type="bar"`** says how it is drawn.
- A state or an enum keeps its own order and colors, and its empty values
  show; names and texts go from the highest down, thirty at most.
- **Tap a bar**: its rows are listed under it; pick one and the form follows.

[the seats, by status](#)
{: .datagrid source="Flight" view="chart" by="status" measure="sum(seats)" height="230" #flights_chart }

A `.chart` stays the tool for a drawing beside a grid, one that follows it, or
a journey: see [Chart](/components/chart). This view is a look at the rows you
already have.

## 🗺️ A grid as a map

Rows that hold a **`lat`** and a **`lng`** can be seen on a map: the view's
button offers it by itself, and `view="map"` starts there.

```yaml
- { name: Fenway Park, city: Boston, opened: "1912-04-20", roof: open, lat: 42.3467, lng: -71.0972 }
- { name: Wrigley Field, city: Chicago, opened: "1914-04-23", roof: open, lat: 41.9484, lng: -87.6553 }
- { name: Dodger Stadium, city: Los Angeles, opened: "1962-04-10", roof: open, lat: 34.0739, lng: -118.2400 }
- { name: Camden Yards, city: Baltimore, opened: "1992-04-06", roof: open, lat: 39.2839, lng: -76.6217 }
- { name: T-Mobile Park, city: Seattle, opened: "1999-07-15", roof: retractable, lat: 47.5914, lng: -122.3325 }
- { name: American Family Field, city: Milwaukee, opened: "2001-04-06", roof: retractable, lat: 43.0280, lng: -87.9712 }
- { name: Citi Field, city: New York, opened: "2009-04-13", roof: open, lat: 40.7571, lng: -73.8458 }
```
{: .dataset #ballparks format="yaml" }

```python
class Ballpark(Object, source="ballparks"):
    """⚾ A baseball park, and the day of its first game."""
    name = Attr(str)
    city = Attr(str)
    opened = Attr(str)
    roof = Attr(str, enum=["open:seagreen:", "retractable:royalblue:"])
    lat = Attr(float)
    lng = Attr(float)
```
{: .model }

[seven ballparks](#)
{: .datagrid source="Ballpark" view="map" past="today, 1955, 1900" height="340" #ballparks_map }

- **Tap a pin**: its row is listed under the map and picked, so a form that
  follows the grid follows the pin. Pick a row elsewhere: its pin lights up.
- Rows at the same spot share one pin, with their number on it.
- A pin wears its row's color, a state's or an enum's.
- `latitude`, `longitude` and `lon` are read too. A row with no place is
  counted under the map.
- **▶** works here as everywhere: the parks above appear by opening day.

### Places by their name

No coordinates? A column of **places** does as well: towns, countries, US
states. Open the views, tap 🗺️ **Map**, and pick the column each row stands at;
or write it: `view="map" by="city"`.

```csv
who,city,country,since
Ana,Milwaukee,USA,2024-02-10
Ben,"Paris, TX",USA,2025-06-01
Cleo,Paris,France,2023-09-15
Dev,São Paulo,Brazil,2026-01-20
Eli,Milwaukee,USA,2026-03-04
Fay,Hogwarts,Greece,2025-11-11
```
{: .dataset #pen_pals }

[the pen pals, by city](#)
{: .datagrid source="pen_pals" view="map" by="city" height="300" #pals_map }

- **Two towns, one name**: the larger one, unless the text says which:
  `Paris, TX`, `Portland, Maine`. An address that ends with its town and state
  stands at the town.
- A town has more than 15,000 people to be known. What is not found is named
  under the map, never placed by guess.
- Airports' and cities' codes (`MKE`, `NYC`), `43.03, -87.90` in one cell, and a
  second pair of columns such as `start_lat`, `start_lng` are read too.
- A **reference** stands where its object does: by its own `lat` and `lng`, else
  by its name. The flights above can be seen by start or by finish.
- The names are looked up in the page itself: none is sent anywhere.

### Arrows on the map

The graph over the map: in the views, **and goes to** joins two columns of
places with arrows; **nothing** takes them away. To start there, `by=` names both columns:

[the flights, over the map](#)
{: .datagrid source="Flight" view="map" by="start, finish" measure="sum(seats)" height="340" #flights_map }

- An arrow says what a [graph](#-a-grid-as-a-graph)'s does: how many rows, or a
  number summed or averaged (`measure=`). **⇄** turns them round.
- **Tap an arrow**: its rows are listed. Tap a town: all that leave it or reach it.
- **▶** row after row follows each arrow in turn; by a date, they come as they did.
- Past sixty arrows, the most travelled are drawn, and it is said.
- Two pairs of coordinates do as well: `by="start_lat, start_lng, end_lat, end_lng"`.

### The walk

In the views, set **▶ plays** to **row after row**, or write **`play="rows"`**:
the map flies from pin to pin, in the grid's order, and stops at each about four
seconds. `play="rows, 60"` makes the whole walk last a minute. A row may say how
it is seen, with columns named `zoom`, `pitch` and `bearing`.

### The past

**`past="today, 1955, 1900"`** puts these years on the map, a word each; the
first one written opens. Any year will do, anywhere in the world.

- While **▶** plays, the map takes each row's own year: Fenway Park comes on
  the map of 1912.
- The old maps are drawn by volunteers, at
  [OpenHistoricalMap](https://www.openhistoricalmap.org/): rich in some cities,
  nearly empty elsewhere. Look at your place before you count on it.
- [Map](/components/map) takes `past=` too.

For places with no grid, or a point that moves, use [Map](/components/map).

### The immersive walk

With **`flyover="true"`**, ▶ takes the whole screen. The map glides low over the
buildings, in 3D, and turns slowly round each place; the row's picture and note
come beside it, or under it on a phone.

```yaml
- title: A tower for the water
  year: 1874
  note: "In service on September 14, 1874. Behind the stone, a pipe 120 feet tall calmed the pumps of the city's first waterworks. It worked until 1963."
  credit: "Michael Barera, CC BY-SA 4.0"
  photo: https://upload.wikimedia.org/wikipedia/commons/thumb/e/e1/Milwaukee_August_2023_30_%28North_Point_Water_Tower%29.jpg/500px-Milwaukee_August_2023_30_%28North_Point_Water_Tower%29.jpg
  lat: 43.05971
  lng: -87.87987
- title: A banker's palace
  year: 1876
  note: "Built of grey sandstone for Alexander Mitchell, who came from Scotland and made a fortune here. The telegraph poles, the horses and the mud are gone; **the building is not**."
  credit: "W. H. Sherman, 19th century, public domain"
  now_credit: "Freekee, 2009, public domain"
  photo: https://upload.wikimedia.org/wikipedia/commons/thumb/b/bd/Milwaukee_Mitchell_Building.jpg/960px-Milwaukee_Mitchell_Building.jpg
  now: https://upload.wikimedia.org/wikipedia/commons/thumb/b/b8/Mitchell_Building_Mke_May09.jpg/960px-Mitchell_Building_Mke_May09.jpg
  match: "10 40, 90 40, 90 78, 10 78 = 8.7 41.2, 90.6 40.9, 92.8 92.1, 6.4 89.3"
  bearing: 140
  lat: 43.03722
  lng: -87.90861
- title: The lighthouse steps back
  year: 1888
  note: "The bluff was wearing away, so a new tower rose **100 feet inland**, with the lantern room of 1855 on top. In 1912 it was raised again, above the trees."
  credit: "Michael Barera, CC BY-SA 4.0"
  photo: https://upload.wikimedia.org/wikipedia/commons/thumb/d/d9/Lake_Park_July_2022_07_%28North_Point_Lighthouse%29.jpg/960px-Lake_Park_July_2022_07_%28North_Point_Lighthouse%29.jpg
  lat: 43.06556
  lng: -87.87139
- title: Trains beside the lake
  year: 1890
  note: "The Lake Front Depot and its clock tower, 234 feet high, saw up to 98 trains a day. The last one left in 1966; two years later the building was gone."
  credit: "Detroit Publishing Co., about 1898, public domain"
  photo: https://upload.wikimedia.org/wikipedia/commons/thumb/8/88/Lake_Front_Depot_1898_LOC_ds.00203.jpg/960px-Lake_Front_Depot_1898_LOC_ds.00203.jpg
  lat: 43.03894
  lng: -87.89972
- title: A tower for the city
  year: 1895
  note: "City Hall stayed the tallest building in Milwaukee until 1973. Same street, same tower: the shop signs left, the cars came."
  credit: "Detroit Photographic Co., about 1900, public domain"
  now_credit: "Zonafan39, 2013, CC BY-SA 3.0"
  photo: https://upload.wikimedia.org/wikipedia/commons/4/4f/Milwaukee_City_Hall_Old_Public_Domain_Photo.jpg
  now: https://upload.wikimedia.org/wikipedia/commons/thumb/1/14/Milwaukee_City_Hall_from_the_south.jpg/960px-Milwaukee_City_Hall_from_the_south.jpg
  match: "43.3 34, 50.6 34, 49.3 66.2, 44 66.2 = 42.5 26.1, 58.3 26, 55.3 75.2, 43.4 75.2"
  bearing: -34
  lat: 43.0417
  lng: -87.9098
- title: The bridge to nowhere opens
  year: 1977
  note: "Built from 1970 to 1972, the Hoan Bridge waited five years for its roads. People called it *the bridge to nowhere*."
  credit: "Milwaukee 148, CC BY-SA 4.0"
  photo: https://upload.wikimedia.org/wikipedia/commons/thumb/5/5a/Hoan_Bridge_viewed_from_Discovery_World.jpg/960px-Hoan_Bridge_viewed_from_Discovery_World.jpg
  lat: 43.025
  lng: -87.89889
- title: A museum with wings
  year: 2001
  note: "The art museum opens its new pavilion, drawn by Santiago Calatrava, on the shore where the trains once ran."
  credit: "Michael Hicks, CC BY 2.0"
  photo: https://upload.wikimedia.org/wikipedia/commons/thumb/7/79/Milwaukee_Art_Museum_1_%28Mulad%29.jpg/960px-Milwaukee_Art_Museum_1_%28Mulad%29.jpg
  lat: 43.0400
  lng: -87.8972
```
{: .dataset #lakefront format="yaml" }

[Milwaukee, then and now](#)
{: .datagrid source="lakefront" view="map" flyover="true" height="300" #lakefront_walk }

- **The columns** it reads: `title` (or `name`), `photo` (or `image`), `note`,
  `credit`, and a date or a `year`; only `lat` and `lng` are needed. A `note` takes
  **bold**, *italics* and links. Say in `alt` what a picture shows, for those who
  cannot see it.
- **To tell it live**: ❚❚ holds the show and the turn, **← →** or a swipe on the
  card go from stop to stop, **✕** or Escape leaves. The last stop stays until
  you do.
- Each stop lasts ten seconds, fourteen when the walk has a then and now;
  `play="rows, 90"` makes the whole walk last 90.
- `zoom`, `pitch` and `bearing` columns say how one place is seen.
- Any walk on a map can go there: **⛶** in the bar, while it plays.
- **Then and now**: a row with a `now` picture beside its `photo` — the same view,
  today. The map gets there and looks the same way (`bearing`, 0 is north), the
  old picture comes over it, melts into today's, and the walk flies on. The slider
  in the card goes back and forth between the two. Two rows here do it: *A banker's
  palace* and *A tower for the city*.
- **To lay one picture on the other**, give `match` four points seen on both, in %
  from the left and from the top: `"x y, x y, x y, x y = x y, x y, x y, x y"`, the
  old picture first. Take them on one flat side, such as the corners of a façade.
  `now_credit` says who took today's.
- The buildings are plain volumes, and today's only: on a map of the
  [past](#the-past) the ground is flat.

## 📅 A grid as a calendar

Rows that hold a **date** can be seen on their days: the view's button offers it
by itself, and `view="calendar" by="due"` starts there, on that column.

```yaml
- { what: First day of class, due: "2027-01-25", kind: class }
- { what: Team formed, due: "2027-02-05", kind: project }
- { what: Quiz 1, due: "2027-02-12", kind: quiz }
- { what: Pitch, due: "2027-02-26", kind: project }
- { what: Quiz 2, due: "2027-03-10", kind: quiz }
- { what: Demo — team A, due: "2027-03-12 10:00", kind: project }
- { what: Demo — team B, due: "2027-03-12 10:30", kind: project }
- { what: Demo — team C, due: "2027-03-12 11:00", kind: project }
- { what: Demo — team D, due: "2027-03-12 11:30", kind: project }
- { what: Course survey, due: "2027-03-12", kind: class }
- { what: Break starts, due: "2027-03-22", kind: class }
- { what: Quiz 3, due: "2027-04-16", kind: quiz }
- { what: Final project, due: "2027-05-07", kind: project }
```
{: .dataset #semester format="yaml" }

```python
class Deadline(Object, source="semester"):
    """⏰ Something due, on its day."""
    what = Attr(str)
    due = Attr(str)
    kind = Attr(str, enum=["class:slategray:", "quiz:crimson:", "project:royalblue:"])
```
{: .model }

[the semester's deadlines](#)
{: .datagrid source="Deadline" view="calendar" by="due" timezones="Milwaukee: America/Chicago, Paris: Europe/Paris" #semester_cal }

- **Tap a row** to pick it: its day's rows are listed under the calendar, and a
  form that follows the grid follows it. Tap a day, or **+2 more**, for the whole day.
- **‹ ›** change the month and **Today** comes back. It opens on this month when
  it holds rows, else on the nearest one that does.
- On a phone a day shows dots; tap it to read its rows.
- A row wears its color, a state's or an enum's, and its time when it has one.
  A row with no date is counted under the calendar.

### By the hour, and moved by hand

**`show=`** says what the calendar opens on, and the reader changes it in the
views: `month`, `month, day` (the month, and the picked day beside it), `week`,
`2 days` (or `3 days`…).

```yaml
- { what: Stand-up, starts: "2027-03-08 09:00", minutes: 15, kind: team }
- { what: Design review, starts: "2027-03-08 10:00", minutes: 90, kind: team }
- { what: Dentist, starts: "2027-03-09 08:30", minutes: 45, kind: me }
- { what: Demo rehearsal, starts: "2027-03-10 14:00", minutes: 60, kind: team }
- { what: Call with Paris, starts: "2027-03-10 14:30", minutes: 30, kind: client }
- { what: Board demo, starts: "2027-03-11 11:00", minutes: 120, kind: client }
- { what: Report due, starts: "2027-03-12", kind: me }
- { what: Kickoff, starts: "2027-03-18 13:00", minutes: 60, kind: client }
```
{: .dataset #agenda format="yaml" }

```python
class Appointment(Object, source="agenda"):
    """🗓️ Something on the agenda, and how long it lasts."""
    what = Attr(str)
    starts = Attr(str)
    minutes = Attr(int)
    kind = Attr(str, enum=["team:royalblue:", "client:seagreen:", "me:slategray:"])
```
{: .model }

[the agenda](#)
{: .datagrid source="Appointment" view="calendar" by="starts" show="month, day" #agenda_cal }

- **Drag a row** to another day: it keeps its hour. Drop it on an hour: it takes
  that too, by quarters of an hour. On a phone, hold it a moment first. Escape
  lets go.
- It moves where the grid may be edited, and is kept as any edit is. The
  date can always be typed in the table or the form instead.
- **How long it lasts** is a column `minutes`, `duration` or `hours`, or an
  `end`; an hour is drawn when none says it. An `end` moves along.
- A row with no hour stands on top of its day.
- **▲ 2** or **▼ 1** on a day: rows earlier or later than the hours in sight; **◀ ▶**
  on the sides, for days out of sight. A tap goes there.

### Several time zones

A class in Milwaukee, a guest in Paris: **`timezones="Milwaukee: America/Chicago,
Paris: Europe/Paris"`** puts one button per place on the calendar. Tap Paris, and
every hour, and its day when it changes, is Paris's; the choice is kept on the
reader's device. The list under the calendar says the hour in every place.

- The **first** zone is the one the times are written in. A time that carries its
  own zone (`2027-03-12T16:00Z`) is read as such.
- The name before `:` is yours. A zone named after the city needs none: `Paris`.
- Summer time is counted, on each date. A day with no hour is the same day everywhere.

### A typical week

When the column says a **day of the week** (`Mon 18:00`, `Saturday`, `Fri 6 pm`), the
same view draws one week, Monday to Sunday, each day by the hour.

```
what,when,where
Early run,Mon 06:00,lake path
Chess club,Tue 18:30,library
Study group,Tue 16:00,library
Pickup soccer,Thu 17:00,north field
Farmers market,Sat 09:00,main street
Gym with Riley,Sat 10:00,campus gym
Family dinner,Sunday,home
```
{: .dataset #my_week format="csv" }

[my week](#)
{: .datagrid source="my_week" view="calendar" by="when" #my_week_cal }

`show="week"` draws it by the hour. Where the grid may be edited, drag a row to change its day.

## ▶ Play the rows, in any view

A grid whose rows hold a **date** wears **▶** beside its view's button. A tap,
and the rows come in one after another, in the order of their dates: lines in a
table, cards in their columns, arrows in the graph above, bars that grow. The
button shows the date and stops the show. Change the view while it plays: it
goes on.

- The column is the first one that holds dates; **`play="day"`** names it, and
  the view's panel offers the others.
- Each different date gets the same time, about ten seconds in all;
  **`play="20"`** says how many, `play="day, 20"` both, **`play="false"`** takes
  the button away.
- A row with no date is there from the start.
- **Row after row**: with **`play="rows"`**, or in the views' panel, the show
  picks each row in turn, dates or not. The form turns its pages, the map flies,
  the graph and the chart light up. `play="rows, 30"` lasts thirty seconds.
- **While it plays**, a thin bar holds the show: ❚❚ pauses while you talk, the
  slider goes to any moment, and the pace is ½×, 1× or 2×.
- A grid on a live table can also follow each row's **last change**, which the
  table stamps by itself.

Nothing is changed by a play: a check, a count and the form read every row.

## 🕗 Born with a default — a value, or a function

An attribute's default is what a newborn gets: `note = Attr(str, default="hello")`,
or positional, `Attr(str, "hello")`. It may be a **function** — given by its
name, not called — and the class calls it when the object is **born**: ➕ New,
or `DropIn(note="by code")` in your own code, which is the same thing (the row is
taken, the rest filled in, a database class saves by itself). A row read back
from its list or its table is what it is: no default is ever applied on load —
the rule `dataclasses` and Django follow. The result goes through the
attribute's type like a typed-in value.

`datetime` is on the page, the standard name on the device's clock
(`now()`, the fields, `strftime("%H:%M")`, `isoformat()`; no f-string
format spec — MicroPython has none); a `datetime` attribute shows as `Oct 18 13:15`, its date always —
and its column holds ISO text. `ro=True` keeps it stamped: born, displayed,
never typed.

```csv
note,at
first look,2026-10-18T09:30:00
again,
```
{: .dataset #drop_ins }

```python
class DropIn(Object, source="drop_ins"):
    note = Attr(str, default="hello")
    at = Attr(datetime, datetime.now, ro=True)
```
{: .model }

[the drop-ins](#)
{: .datagrid source="DropIn" #drop_in_grid }

```gherkin
Feature: A default can be a function
  As an author
  I want a newborn stamped by the clock
  So that nobody types the hour

  Scenario: A drop-in made in code is born with the hour, and the row loaded without one stays blank
    Given the drop-ins
    :::python
    self.n: int = self.page.DropIn.count
    :::
    When one is made in code
    :::python
    self.v: DropIn = DropIn(note="by code")
    :::
    Then it carries the clock and the note, and the list grew
    :::python
    assert self.v.at is not None and self.v.at.hour == datetime.now().hour
    assert self.v.note == "by code" and self.page.drop_ins.count == self.n + 1
    assert len(self.v.at.strftime("%H:%M")) == 5
    self.v.delete()
    :::
```
{: .feature #born_proof visible="true" status="pending" tags="model" }

## 🥸 How to write one

````markdown
```json
[{"x":"A","y":10},{"x":"B","y":20}]
```
{: .dataset #mydata }

[Chart](#)
{: .chart source="mydata" type="bar" x="x" y="y" title="My chart" }

[Table](#)
{: .datagrid source="mydata" rows="10" }
````

- The `.dataset` block is **hidden** — it only registers the data.
- Apply to a **link** (`[Label](https://…)`) to fetch from a URL instead.
- A **relative** link (`[dogs](../module_00/dogs.yaml)`) names a file beside the page: the reader's own bench copy when they saved one, the page's repository copy otherwise — a pile declared by its file, no rows retyped.
- `source="id"` wires a view to the dataset; multiple views can share one dataset.
- `class X(Object, source="id")` makes the dataset a class: a grid on `X` dresses the same rows (see above).
- **A reference to a page part** — `feature = Attr(Feature)` on a class: its card picks among the page's own proofs, by their titles, and the row keeps the proof's **id** (`feature_01`), saved and read back as written — a proof on another page stays named, never blanked. The same for any part: `Attr(Datagrid)`, `Attr(Mdpad)`.
- A class over a **learner's file** — `{: .dataset #id save="their/file.yaml" }`, read from their bench — puts a **💾** in its grid's corner: the objects' rows go back to that file (their fields, never the engine's marks), and the card's picks with them. 💾 turns amber while the list holds changes, and stays grey while there is nothing new to save.
- Click any **column header** to sort. Sorting persists through pagination.
- Add a **`url` column** to make rows clickable links.

## 🎛️ Knobs

| Block | Attribute | Values | What it does |
|---|---|---|---|
| `.dataset` | `#id` | snake_case | Registers data under this key |
| `.dataset` | _(applied to a link)_ | `https://…` href | Fetches JSON or CSV from the URL |
| `.dataset` | `dbx="…"` + `host="…"` | warehouse id, proxy root (default `/dbx`) | The fence is a SQL statement run on a Databricks warehouse with this device's token — see above |
| `.database` | _(applied to a link)_ | `supabase://<name>` · `databricks://<name>/<warehouse>` | A database by a short name; its address and key come from the folder's `databases.yml` |
| `.database` | `unlisted="…"` | the database's unlisted name | Whoever has the page reads and writes its tables |
| `.model` | `source="…"` | a `.database` id, or a list | A database: each class is a table of the same name; a list: the model's class wears it |
| `.dataset` | `source="…"` | a `.database` id | A SQL fence runs on that database |
| `.dataset` | `refresh="…"` | seconds (≥10) | Live mode: re-fetch on a timer (cache-busted); every bound grid/stat/chart repaints itself — no page reload |
| `.model` | `class X(Object, source="…")` | dataset id | The dataset's rows become X's objects, its columns X's fields; X adds a `State` and verbs — and X is a dataset id itself |
| `.datagrid` | `source="…"` | dataset id, or a class | Which dataset to display; a class dresses its rows: a chip for the state, the gutter ⋯ drops the row's verbs, typed cells, ➕ New |
| `.datagrid` | `rows="…"` | number | Rows per page (0 = all) |
| `.datagrid` | `columns="…"` | `a, b, c` | Draw only these columns, in this order; the published row is still whole (bound grids) |
| `.datagrid` | `height="…"` | px | A scrolling table with a sticky header instead of pages — wins over `rows` |
| `.datagrid` | `url` column | URL string | Hidden column; makes rows clickable links |
| `.datagrid` | UTC stamp cells | `…T…Z` strings | Print in the reader's local time, UTC on hover (data unchanged) |
| `.datagrid` | `views="…"` | `rows, columns, crossref, graph, chart, map, calendar` | The views its corner button offers; all it can take unless said; one alone: no button |
| `.datagrid` | `view="graph"` + `by="start, end"` | two columns | Each row a link between two nodes — see [A grid as a graph](#-a-grid-as-a-graph) |
| `.datagrid` | `view="chart"` + `by="col"` | a field, or a date | A bar per value, or a line over the days — see [A grid as a chart](#-a-grid-as-a-chart) |
| `.datagrid` | `view="form"` | — | One row at a time, ‹ › — see [A grid as a form](#-a-grid-as-a-form) |
| `.datagrid` | `flyover="true"` | — | A map's ▶ takes the whole screen, over 3D buildings, with pictures and notes — see [The immersive walk](#the-immersive-walk) |
| `.datagrid` | `past="…"` | years, `today` | The map view as it was then, the first one opens — see [The past](#the-past) |
| `.datagrid` | `view="map"` | `by="city"` | A pin per place, for rows with `lat` and `lng`, or a column of towns or countries; `by="start, finish"` joins them with [arrows](#arrows-on-the-map) — see [A grid as a map](#-a-grid-as-a-map) |
| `.datagrid` | `show="…"` | `month`, `month, day`, `week`, `2 days` | What a calendar opens on — see [By the hour](#by-the-hour-and-moved-by-hand) |
| `.datagrid` | `timezones="…"` | `Milwaukee: America/Chicago, Paris: Europe/Paris` | A calendar's clocks, the first the one its times are written in — see [Several time zones](#several-time-zones) |
| `.datagrid` | `view="calendar"` + `by="due"` | a date, or a weekday | Each row on its day, in a month or a typical week — see [A grid as a calendar](#-a-grid-as-a-calendar) |
| `.datagrid` | `measure="…"` | `count` · `sum(col)` · `avg(col)` · `min(col)` · `max(col)` · `rows` | What a graph's arrow or a chart's bar says; `rows` draws one arrow per row |
| `.datagrid` | `type="…"` | `bar`, `line` | How a chart is drawn |
| `.datagrid` | `play="…"` | a column, `rows`, seconds, `false` | ▶ the rows come in by date, in any view; there by itself when a column holds dates |
| `.datagrid` | `lines="…"` | a number | Stacked rows at most this many cards high, the rest sideways |
| `.datagrid` | `sort="…"` | column name | The order the table opens in, ascending, words compared case-insensitively; a header click still re-sorts |
| `.chart` | `source="…"` | dataset id | Which dataset to plot |
| `.chart` | `type="…"` | `bar` · `line` | Chart type |
| `.chart` | `x="…"` | column name | Horizontal axis column |
| `.chart` | `y="…"` | column name | Vertical axis column |
| `.chart` | `title="…"` | string | Label above the chart |

## 🔗 Related components & examples

```
/components/datagrid
/components/chart
/components/query
/components/form
```
{: .related }

Browse the [🧩 component gallery](/components/) and [🔬 live examples](/components/examples).


## 🧠 Quick check

**Q:** A `.dataset` block renders nothing on the page. Where did your data go?

- [x] Registered in memory under its `#id` — invisible isn't gone; grids and charts read it.
- [ ] It evaporated. Data is a gas at room temperature.
- [ ] Hiding behind the chart. It's shy around strangers.
- [ ] You forgot to feed it. Hungry datasets sulk and hide.
{: .quiz }

## Reading rows in a check

`count` says how many; `values("field")` says what is in them — so a
proof can assert on content, not just size. Missing values read as `""`.

```csv
family,dog,met
Nguyen,Biscuit,
Alvarez,Scout,Wed
Kaur,Scout,
```
{: .dataset #visits }

```sql
SELECT family, met FROM visits WHERE met = ''
```
{: .query bind="visits" #waiting }

[Still waiting](#)
{: .datagrid source="waiting" rows="5" title="Waiting for a visit" }

```gherkin
Feature: A check can read the rows, not just count them
  Scenario: The filtered pile holds only families still waiting
    Given the question and its answer
    :::python
    self.all: Dataset = self.page.visits
    self.waiting: Query = self.page.waiting
    :::
    Then nobody who already met a dog is in the answer
    :::python
    assert self.all.count == 3, self.all.count
    assert self.waiting.count == 2, self.waiting.count
    mets: list[str] = self.waiting.values("met")
    names: list[str] = self.waiting.values("family")
    bad: list[str] = [n for n, m in zip(names, mets) if m]
    assert not bad, "already met: " + str(bad)
    assert "Nguyen" in names, names
    :::
```
{: .feature #values_proof tags="data" visible="true" status="passing" }

[^dataset]: **dataset** — a pile of rows registered under an `#id`. It
    renders nothing; the faces that name it do.

[^query]: **query** — a question asked of a pile in SQL. Its answer is a
    pile of its own, re-asked whenever an input changes.
