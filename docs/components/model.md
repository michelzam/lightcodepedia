# 📐 Component Model

The typed **coder-side Python API** available in every `.feature` step and
`.button` handler. Reach any named component via `self.page.<id>` — the resolver
returns the matching wrapper below.

This diagram is generated from the wrapper classes themselves (the single source
of truth in `docs/_includes/steps_runtime.md`): each class declares its knobs and
behaviours via `@component(...)` and dumps its own node through an inherited
`to_dot()`. The same code renders **live** through the [`.diagram`](diagram)
component.

```dot
digraph component_model {
  rankdir=BT; nodesep=0.25;
  graph [penwidth=0.1, splines=ortho, fontsize=10, fontname="Source Sans Pro, sans-serif"];
  node [fontname="Source Sans Pro, sans-serif", penwidth=0.3, shape=record, style=filled, color=lightgray, fillcolor=white, fontsize=10];
  edge [fontname="Source Sans Pro, sans-serif", penwidth=0.2, arrowhead=vee, arrowsize=0.8];
  subgraph cluster_pkg_kore {
    label="⚙️ kore"; labeljust=l; fontsize=10; fontcolor="gray40";
    style=filled; fillcolor="gray98"; color="gray85"; margin=16; penwidth=0.3;
    Object [label="{◻️ Object|🔤 id\l}"]
    Page [label="{📄 Page ➭ ◻️|🔤 id\l|▸ feature\l▸ features\l}"]
    Dataset [label="{🛢️ Dataset ➭ ◻️|🔘 loaded\l🔢 count\l}"]
    Bar [label="{▮ Bar ➭ ◻️|🔢 value\l🔤 color\l}"]
    KnowledgeNode [label="{📚 KnowledgeNode ➭ ◻️|🎛️ state\l🔤 title\l🔤 goal\l🔤 use case\l⦙ key concepts\l🔢 karma\l|▹ discover ▹\l▹ design ▹\l▹ specify ▹\l▹ master ▹\l}"]
    Query [label="{🔎 Query|🔤 query\l🔘 editable\l🔘 loaded\l🔢 count\l}"]
  }
  subgraph cluster_pkg_ui {
    label="🎨 ui"; labeljust=l; fontsize=10; fontcolor="gray40";
    style=filled; fillcolor="gray98"; color="gray85"; margin=16; penwidth=0.3;
    Block [label="{🧩 Block ➭ ◻️|🔘 exists\l🔘 visible\l🔤 text\l|▸ click\l▸ has class\l}"]
    Datagrid [label="{▦ Datagrid ➭ 🧩|🔢 row count\l🔤⦙ headers\l📦⦙ rows\l|▸ header\l}"]
    Chart [label="{📈 Chart ➭ 🧩|🔤 type\l🔤 x\l🔤 y\l🔢 bar count\l🔢 point count\l}"]
    Feature [label="{🦄 Feature ➭ 🧩|🔤 title\l🔤 status\l|▸ run\l}"]
    Button [label="{🖱️ Button ➭ 🧩|🔤 text\l🔤 kind\l🔤 color\l|⚡ on click\l▸ click\l}"]
    Accordion [label="{🪗 Accordion ➭ 🧩|▸ open\l▸ close\l▸ sections\l}"]
    Agent [label="{🤖 Agent ➭ 🧩|🔡 system\l🔤 model\l🔢 temperature\l🔢 max tokens\l🔤 intro\l🔤 placeholder\l|▸ ask\l}"]
    Avatar [label="{🗣️ Avatar ➭ 🧩|🎛️ state\l🔢 size\l🔘 playing\l🔤 speech\l|▹ play ▹\l▹ stop ▹\l}"]
    AvatarTrigger [label="{▶️ AvatarTrigger ➭ 🧩|🔘 playing\l🔤 label\l}"]
    Blocks [label="{🧱 Blocks ➭ 🧩}"]
    Cards [label="{🃏 Cards ➭ 🧩|🔤 cols\l🔢 gap\l}"]
    Carousel [label="{🎠 Carousel ➭ 🧩|🔢 delay\l🔢 current\l|▸ next\l▸ prev\l▸ goto\l}"]
    Code [label="{📄 Code ➭ 🧩|🔤 path\l🔤 src\l🔤 lang\l🔤 title\l🔤 repo\l🔤 branch\l}"]
    Dropdown [label="{🔽 Dropdown ➭ 🧩|🔤 label\l|▸ open\l▸ close\l}"]
    EmbedPage [label="{🖼️ EmbedPage ➭ 🧩|🔢 height\l}"]
    Folder [label="{📁 Folder ➭ 🧩|🔤 cols\l🔘 show private\l}"]
    Form [label="{☷ Form ➭ 🧩|🔤 title\l🔤 format\l🔘 editable\l|▸ submit\l}"]
    Grid [label="{▤ Grid ➭ 🧩|🔤 cols\l🔢 gap\l🔤 headings\l}"]
    Map [label="{🗺️ Map ➭ 🧩|🔢 lat\l🔢 lng\l🔢 zoom\l🔢 height\l|▸ pan to\l▸ set zoom\l}"]
    Mdpad [label="{✍️ Mdpad ➭ 🧩|🔢 rows\l}"]
    Menu [label="{🍔 Menu ➭ 🧩|▸ items\l}"]
    ModelCheck [label="{🧪 ModelCheck ➭ 🧩|🔢 checked\l🔢 broken\l🔘 ok\l}"]
    Pytutor [label="{🔬 Pytutor ➭ 🧩|🔢 height\l🔤 master\l}"]
    Qr [label="{🔳 Qr ➭ 🧩|🔢 size\l}"]
    Quiz [label="{❓ Quiz ➭ 🧩|🎛️ state\l🔘 multi\l🔘 graded\l|▸ pick\l▹ check ▹\l}"]
    Radio [label="{📻 Radio ➭ 🧩|🔤 selected\l🔢 active\l|▸ select\l}"]
    Recorder [label="{🎥 Recorder ➭ 🧩|🎛️ state\l🔤 pip\l🔢 size\l🔢 zoom\l🔢 fps\l|▹ start ▹\l▹ stop ▹\l}"]
    Repl [label="{⌨️ Repl ➭ 🧩}"]
    Run [label="{🐍 Run ➭ 🧩|🔢 rows\l🔘 folded\l🔘 silent\l🔡 init\l🔤 bound\l🔤 expected\l|▸ run\l}"]
    Scene3d [label="{🧊 Scene3d ➭ 🧩|🔢 height\l🔘 loaded\l🔤 last log\l|▸ bark\l▸ run\l▸ wag tail\l▸ swim\l▸ blow bubble\l}"]
    Scrollable [label="{📜 Scrollable ➭ 🧩|🔢 height\l}"]
    Slides [label="{🎞️ Slides ➭ 🧩|🔢 current\l|▸ next\l▸ prev\l▸ goto\l}"]
    Stat [label="{🏷️ Stat ➭ 🧩|🔤 value\l}"]
    Tabs [label="{📑 Tabs ➭ 🧩|🔢 active\l|▸ select\l}"]
    Text [label="{🔤 Text ➭ 🧩}"]
    Video [label="{🎬 Video ➭ 🧩|🔢 height\l}"]
    Vitals [label="{📊 Vitals ➭ 🧩|🔢 samples\l🔢 heap mb\l🔢 dom nodes\l}"]
  }
  Block -> Page [color=blue, fontcolor=blue, weight=8, labeldistance=2, headlabel="page", fontsize=8]
  Datagrid -> Dataset [color=blue, fontcolor=blue, weight=8, labeldistance=2, headlabel="source", fontsize=8]
  Chart -> Dataset [color=blue, fontcolor=blue, weight=8, labeldistance=2, headlabel="source", fontsize=8]
  Chart -> Datagrid [color=blue, fontcolor=blue, weight=8, labeldistance=2, headlabel="master", fontsize=8]
  Chart -> Bar [color=blue, fontcolor=blue, weight=8, labeldistance=2, headlabel="⦙ bars", fontsize=8]
  subgraph cluster_states_Avatar {
    label="🗣️ states 🎛️"; fontsize=10;
    style="filled,rounded"; fillcolor="gray94"; color="gray85"; margin=12; nodesep=0.9;
    node [fontname="Source Sans Pro, sans-serif", shape=record, style="filled,rounded", fillcolor="white", color="gray", fontsize=10, penwidth=0.3]
    edge [style=solid, arrowhead=vee, penwidth=0.2, arrowsize=0.7, fontsize=8]
    st_Avatar_idle [label="➡️ idle"]
    st_Avatar_speaking [label="speaking"]
  }
  st_Avatar_idle -> st_Avatar_speaking [xlabel="play", fontsize=8, color="gray45", fontcolor="gray45", minlen=2, constraint=false]
  st_Avatar_speaking -> st_Avatar_idle [xlabel="stop", fontsize=8, color="gray45", fontcolor="gray45", minlen=2, constraint=false]
  st_Avatar_idle -> Avatar [style=dashed, arrowhead=none, color="gray70"]
  AvatarTrigger -> Avatar [color=blue, fontcolor=blue, weight=8, labeldistance=2, headlabel="target", fontsize=8]
  Form -> Datagrid [color=blue, fontcolor=blue, weight=8, labeldistance=2, headlabel="master", fontsize=8]
  KnowledgeNode -> KnowledgeNode [color=blue, fontcolor=blue, weight=8, labeldistance=2, headlabel="⦙ prerequisites", fontsize=8]
  KnowledgeNode -> KnowledgeNode [color=blue, fontcolor=blue, weight=8, labeldistance=2, headlabel="⦙ next", fontsize=8]
  KnowledgeNode -> Quiz [color=blue, fontcolor=blue, weight=8, labeldistance=2, headlabel="⦙ quiz", fontsize=8]
  subgraph cluster_states_KnowledgeNode {
    label="📚 states 🎛️"; fontsize=10;
    style="filled,rounded"; fillcolor="gray94"; color="gray85"; margin=12; nodesep=0.9;
    node [fontname="Source Sans Pro, sans-serif", shape=record, style="filled,rounded", fillcolor="white", color="gray", fontsize=10, penwidth=0.3]
    edge [style=solid, arrowhead=vee, penwidth=0.2, arrowsize=0.7, fontsize=8]
    st_KnowledgeNode_locked [label="➡️ locked"]
    st_KnowledgeNode_discovering [label="discovering"]
    st_KnowledgeNode_designing [label="designing"]
    st_KnowledgeNode_specifying [label="specifying"]
    st_KnowledgeNode_mastered [label="mastered"]
  }
  st_KnowledgeNode_locked -> st_KnowledgeNode_discovering [xlabel="discover", fontsize=8, color="gray45", fontcolor="gray45", minlen=2, constraint=false]
  st_KnowledgeNode_discovering -> st_KnowledgeNode_designing [xlabel="design", fontsize=8, color="gray45", fontcolor="gray45", minlen=2, constraint=false]
  st_KnowledgeNode_designing -> st_KnowledgeNode_specifying [xlabel="specify", fontsize=8, color="gray45", fontcolor="gray45", minlen=2, constraint=false]
  st_KnowledgeNode_specifying -> st_KnowledgeNode_mastered [xlabel="master", fontsize=8, color="gray45", fontcolor="gray45", minlen=2, constraint=false]
  st_KnowledgeNode_locked -> KnowledgeNode [style=dashed, arrowhead=none, color="gray70"]
  Query -> Dataset [color=blue, fontcolor=blue, weight=8, labeldistance=2, headlabel="source", fontsize=8]
  subgraph cluster_states_Quiz {
    label="❓ states 🎛️"; fontsize=10;
    style="filled,rounded"; fillcolor="gray94"; color="gray85"; margin=12; nodesep=0.9;
    node [fontname="Source Sans Pro, sans-serif", shape=record, style="filled,rounded", fillcolor="white", color="gray", fontsize=10, penwidth=0.3]
    edge [style=solid, arrowhead=vee, penwidth=0.2, arrowsize=0.7, fontsize=8]
    st_Quiz_pending [label="➡️ pending"]
    st_Quiz_graded [label="graded"]
  }
  st_Quiz_pending -> st_Quiz_graded [xlabel="check", fontsize=8, color="gray45", fontcolor="gray45", minlen=2, constraint=false]
  st_Quiz_pending -> Quiz [style=dashed, arrowhead=none, color="gray70"]
  subgraph cluster_states_Recorder {
    label="🎥 states 🎛️"; fontsize=10;
    style="filled,rounded"; fillcolor="gray94"; color="gray85"; margin=12; nodesep=0.9;
    node [fontname="Source Sans Pro, sans-serif", shape=record, style="filled,rounded", fillcolor="white", color="gray", fontsize=10, penwidth=0.3]
    edge [style=solid, arrowhead=vee, penwidth=0.2, arrowsize=0.7, fontsize=8]
    st_Recorder_idle [label="➡️ idle"]
    st_Recorder_recording [label="recording"]
    st_Recorder_stopped [label="stopped"]
  }
  st_Recorder_idle -> st_Recorder_recording [xlabel="start", fontsize=8, color="gray45", fontcolor="gray45", minlen=2, constraint=false]
  st_Recorder_recording -> st_Recorder_stopped [xlabel="stop", fontsize=8, color="gray45", fontcolor="gray45", minlen=2, constraint=false]
  st_Recorder_idle -> Recorder [style=dashed, arrowhead=none, color="gray70"]
  Query -> Dataset [arrowhead=empty, color=black, penwidth=0.3, constraint=true]
  subgraph cluster_legend {
    style=invis;
    __legend [label="{Legend|🔤 str or 🔡 long str\l🔢 int or float\l🔘 bool\l🕗 datetime\l🔒 password\l🔤 ⦙ list of 🔤\l◻️ Object from kore\l📦 any\l🐟 custom type Fish\l /  derived\l _  private\l =  default value\l⤴️ reflexive reference\l↩️ ⦙ reflexive collection\l ♢ composite or owned\l|⚡️ event or code\l ▸ method\l ▹ conditionnal method\l ▹ with transition ▹\l|🎛️ state machine\l➡️ initial state\l| ➭  inherits from\l|🛄 imported py\l}", style="filled", fillcolor="gray98", color="gray80", fontcolor="#505050", fontsize=10]
  }
}
```

```gherkin
Feature: The model renders from its own source
  As a curious lowcoder
  I want the class model drawn from the runtime's @component declarations
  So that this diagram can never drift from the code it documents

  Scenario: The page shows the model title and its class diagram
    Given this page generated from steps_runtime.md
    :::python
    self.heads: list = Object._all("h1")
    self.dia: list = Object._all(".lc-dot-diagram") or Object._all(".language-dot")
    :::
    When it has rendered
    Then it carries the model title and a diagram
    :::python
    assert any("Component Model" in h.text for h in self.heads), [h.text for h in self.heads]
    assert len(self.dia) >= 1
    :::
```
{: .feature tags="lifecycle" status="passing" }

## 🧥 The classes you write

The same runtime hosts **your** classes: a `python` fence decorated
`{: .model }` declares them, and the page dresses them — a grid on the
class, a card with its verbs, a diagram of it. What a class can say:

- **Attributes**, typed: `name = Attr(str)`, `laps = Attr(int)`,
  `hour = Attr(datetime)`; `ro=True` for one nobody types; `enum=`,
  `min=`, `max=`, `unit=`, `hint=`; `lines=6` for a long text — the card
  writes it in a box of six lines, and a card that only reads shows it as
  markdown.
- **A required attribute**: `walker = Attr(str, required=True)` — never
  blank. Off by default: only what says so is checked. A blank written
  over it is refused, and `Walk(dog="Rex")` without it says
  `Walk() needs walker`, as any Python call missing an argument; the grid
  and the card mark it ✱. A row read back blank stays as it is, marked;
  a new one waits on the page, unsaved, until it has one. On a database,
  🔄 says `🔒 walker: required`, and the table refuses blanks once every row
  has a value (the [setup](database), version 3).
- **A default** — a value or a **function given by its name**, run when
  the object is born (➕ New, or `Walk(dog=rex, walker="Ana")` in your
  code) and never when a row is read back: `Attr(datetime, datetime.now)`.
- **A state and its verbs**: `stage = State("asked", "met", "home")`,
  `@transition("asked", "met")` on the method that moves it; the grid shows
  the stage as a chip, the card's buttons are live or grey by it. Who may
  press goes on the verb itself: `@transition("taken", "retired",
  guard="taken_by == me()")` — its bare names are the object's own — or a
  function, `guard=_taken_by_me` (a method of the class, or a function
  beside it, called with the object; its docstring, *its taker*, is what
  a grey verb says). Checked before the method runs, drawn on the
  diagram's arrow; the card and the row's ⋯ grey a verb whose guard fails
  for this reader (a tap says `retire needs [its taker]`). **Delete is a
  verb too**: `@transition("open", guard=_posted_by_me)` over
  `def delete(self): super().delete()` stands for 🗑 — only from those
  states, only for whom the guard holds.
- **Another column**: `owner = Attr(str, column="_owner")` — the
  attribute reads the table's column of that name instead of making its
  own; a column starting with `_` is the table's note (`_owner`: who made
  the row, stamped on insert), read-only. `Owner()` is its shortcut. Who
  may read and write is the class line's `read=` / `write=`. A new row is
  stamped with whoever saves it — except on the database author's device,
  where a name given in that column stays (seeding rows on behalf of
  others: Build-AI's 🤖 zims); anyone else naming another owner is
  refused at 💾, never silently restamped. On a shared (unlisted) table, `write="own"`
  also shows: another's saved row is plain cells in the grid and the card,
  its 🗑 greyed ("not yours — ana's row"), its verbs pressable, each with
  its own rules; a door says no itself.
- **A dressed state**: `State("draft::✏️", "offered", "sold:green:🏷️",
  "canceled:gray")` — after the value, a colour and an icon, each optional;
  only the value is stored (`sold`), the chip, the hints and the diagram
  wear the rest. `@transition([], "canceled")` moves from any state: the
  diagram draws it out of a superstate.
- **Plain verbs**: any public method is a button, listed in the order
  written, the base class first.
- **A computed column**: `@property`; with a `.setter`, one you can edit.
- **A reference**: `dog = Attr(Dog)` — picked by name, stored by id.
- **A rule between fields**: `at_the_firm = Rule("contact.firm == firm",
  "a meeting's contact works at the meeting's firm")` — a path along the links,
  checked on every edit, the sentence as the refusal; the pick lists offer
  only what keeps it; the diagram lists it on its own floor (📏, the details
  on hover). [Worked example](dataset#-a-rule-between-fields).
- **Inheritance**: `class Sprint(Walk)` adds its own attributes and verbs;
  ➕ New offers both kinds.
- **Classes the reader writes**: `{: .model #shop editable="true" }` turns
  the fence into the site's one Python editor — the [pad](run) with its
  colours, gutter and 💡 completion — in apply mode: **▶ Apply**
  (⌘/Ctrl+Enter) where ▶ Run stands, **↺** back to the starter.
  Apply re-runs the classes in place: grids, cards, inspectors
  (`{: .inspector source="shop" bind="order" }`) and diagrams follow. The
  edit is kept in the reader's browser; a tutor `bound="shop"` reads it like
  a program. In a diagram the classes cluster under the fence's id, `shop`,
  the file they live in — `scope="shop"` draws them all. Python Module 11
  (SwiftSip) is built on it.
- **Classic classes, no Attr, no decorator**: a plain `class Order:` whose
  `__init__` sets its attributes (`self.order_id = order_id`,
  `self.state = "pending"`) is read from its own lines: what `__init__`
  sets becomes the card's fields (a hint — `order: Order`, `amount: float`
  — says the type, and a class type is an association); a method's
  **first line** `assert self.state == "paid", "…"` (or `in [...]`) is the
  state it needs, its **last line** `self.state = "cancelled"` the state it
  leads to. The card shows the states as chips and the methods as buttons,
  grey when the assert would refuse; the diagram draws the classes, their
  links and the state machine. Python Module 11 (SwiftSip) uses it.
- **A big field, beside the card**: a value too long for a card's line — a
  text of several lines, a program, a list of pictures — shows a bit, and
  **›** after its label opens the whole of it in a pane beside the card:
  text as text with its links live, Python in the [pad](run), read-only and
  still runnable, a picture as a picture. Pick another row: the pane follows.
  A read-only value is grey, with no lock; the class's description is the
  card title's tooltip.
- **A verb that waits**: a verb that starts something the page cannot see —
  a file being read, an answer on its way — says `self.busy()`; its card
  greys its buttons and turns a small wheel until `self.busy(False)`.
- **Its objects, from the class itself**: `Pet.all()` is every `Pet` on the
  page, in the order they were born — over a list, one object per row. A
  proof starts there: `self.pets = Pet.all()`, no row copied by hand.
- **Where the rows live**: `class Family(Object, source="calls")` wears a
  list on the page; `{: .model source="shelter" }` puts every class in a
  [database](database), a table each.

Worked examples on the [dataset page](dataset#a-class-as-source--the-list-dressed).

## 🔗 Related components & examples

```
/components/diagram
/components/dataset
/components/database
```
{: .related }

Browse the [🧩 component gallery](/components/) and try the [🔬 live examples](/components/examples).

Regenerate with `python tools/gen_component_diagram.py`.
