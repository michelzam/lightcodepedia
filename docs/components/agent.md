# 🤖 Agent

An AI chat panel that lives right on the page — no server, no shared API key, no back-end code. Each learner uses their **own engine key**[^key] to call the model directly from the browser. The engines are configuration, not code: a **ring** of them — Gemini, OpenRouter, Groq, all with a free tier — declared in one file, and the learner holds a key for any of them; `base_url:` points a page anywhere that speaks the OpenAI-compatible dialect.

**This page is the tutorial.** Click 📽️ at the bottom-left to enter slide mode, then press → to advance. Live agent panels throughout the page let you chat with the examples as you read.

## 🧠 What actually happens

No magic — just a direct HTTPS call you could paste into `curl`.

- You type a question.
- The widget sends it (plus a system prompt) straight to the engine's endpoint — the one you starred on the ring, `api.groq.com` for Groq, `generativelanguage.googleapis.com` for Gemini.
- The response comes back as JSON. The widget renders it.
- Your key travels from your browser to that provider — never to ours.

This site has no server-side code, no shared API key, and no request log. Zero.

> Ask yourself: "where does your API key go when you click Ask?" before the demo.
> Five hands always go up. Walk through the answer: browser → GitHub. That's it.
{: .speaker-note }

**Q:** Who holds your PAT while the agent runs?

- [ ] The lightcodepedia server stores it in a session cookie.
- [ ] It's baked into the page's JavaScript bundle at build time.
- [x] Only your browser — it goes straight to the AI provider you configured.
- [ ] The NSA has it. (And all those emojis you've been sending.)
{: .quiz }

## 🔑 Getting your keys

Two badges, two jobs — and they are different keys on purpose:

| Use case | What it calls | The key |
|---|---|---|
| 🤖 **Agent chat** | An AI engine (OpenAI-compatible dialect) | that engine's own key — any of the ring: **Gemini** ([aistudio.google.com/apikey](https://aistudio.google.com/apikey)), **OpenRouter** ([openrouter.ai/keys](https://openrouter.ai/keys)), **Groq** ([console.groq.com/keys](https://console.groq.com/keys)); all free tiers |
| ✏️ **Page editor** (✏️ FAB) | GitHub Contents API (your repo files) | a GitHub PAT — `repo` (classic) or Contents → Read + Write (fine-grained) |

> **History note (2026-07-30):** the agent used to ride GitHub Models with a
> plain PAT — GitHub retired that service overnight (HTTP 410). The desk
> survived because the engine is *configuration*: the ring file names
> the engines, `provider:` suggests one, `base_url:` points anywhere that
> speaks the OpenAI-compatible dialect — including a future class gateway.
> A dead engine costs one yaml line, never a course.

```
### 🤖 Agent only — the energy key

1. Press 🔑 on any agent: the **ring** lists every engine, each with a
   *get a key* link (any Google account for Gemini, a GitHub or email
   sign-in for OpenRouter and Groq; the free tiers are plenty for a course).
2. Get one key, paste it in its row, *Save* — the desk opens. One key covers
   every agent on every page, and your browser offers to remember it.
3. Get a second one on another row. Now a busy engine never stops you: the
   ★ one answers first, the other steps in when it is down — with your
   consent, once per sitting — and the desk says who answered.

The free quota IS the energy lesson: every question spends a little —
fewer, better questions.

### ✏️ Editor only (fork + edit pages)
You need write access to your own forked repo.

**Route A — Classic PAT with `repo` scope:**

1. Go to [github.com/settings/tokens](https://github.com/settings/tokens)
2. Click *Generate new token (classic)*
3. Give it a name. Check the **`repo`** scope (top-level — covers all sub-scopes).
4. Click Generate → copy.
5. Open **✏️ Edit** from the Modes pill (bottom-left) — or press **⌥E** — then paste the token and your repo name (`owner/repo`).

**Route B — Fine-grained PAT:**

1. Go to [github.com/settings/personal-access-tokens](https://github.com/settings/personal-access-tokens)
2. Create a new token scoped to **your fork only**.
3. Under *Permissions → Repository permissions*, enable **Contents → Read and write**.
4. Click Generate → copy.

> Use your **fork**, not the original repo. The PAT must have push access — the editor
> verifies this on connect and before every save. A read-only PAT will be rejected
> with a clear error message.

### 🤖 + ✏️ Both — two badges, and that's the point
Since GitHub retired its model service, no single key covers both jobs:
the **work badge** (GitHub PAT) stores what you build, the **energy badge**
(provider key) pays the AI's way. They fail differently, they rotate
independently, and neither can leak the other's power — least privilege
by construction.
```
{: .radio }

> Walk learners through the table first — "which row is yours?" —
> then send them to the matching tab. The two-badges framing prevents the
> #1 support question (pasting the GitHub key into the agent).
{: .speaker-note }

**Q:** You want to chat with the Agent AND edit pages in your fork. What do you need?

- [ ] One GitHub PAT with every scope — the master key approach.
- [x] Two keys: a GitHub PAT for the editor, an engine key (Gemini, OpenRouter or Groq)
  for the agent — each does one job.
- [ ] A fine-grained PAT with Models → Read-only. (That service is retired.)
- [ ] No key needed — the site uses a shared server-side key.
{: .quiz }

## 🛠️ Tiniest agent

Drop `{: .agent }` after a fenced YAML block. That's the whole syntax.

The panel shows the last exchange — 💬 your question, 🤖 the answer — and
**⤵** on an answer arms a **follow-up**: that question and that answer travel
with your next question, once, so a sub-question ("and how do I iterate?")
keeps its context on a single-shot desk. A chip above the box says so; × drops it.
**↩** on the question puts it back in the box, so you can change something
on the page and ask the same thing again without retyping it.

````markdown
```yaml
system: You are a Python tutor. Keep answers short.
```
{: .agent }
````

Live demo — paste your PAT and ask it something:

```yaml
system: You are a cheerful Python tutor. Keep answers short and practical.
intro: "Paste your PAT above, then ask me anything about Python."
```
{: .agent #demo_tutor }

```gherkin
Feature: An AI tutor runs right on the page
  As a learner
  I want to chat with an AI about the lesson where I am reading
  So that I learn interactively, using my own key, with no server

  Scenario: The block upgrades into an agent panel
    Given the agent above
    :::python
    self.agent: Object = Object._all(".lc-agent")[0]
    :::
    When the page has upgraded it
    Then it is a visible agent panel
    :::python
    assert self.agent.visible
    :::
```
{: .feature tags="ai,learn" status="passing" }

On first use the panel shows the ring. Paste a key in any engine's row, click **Save**, and your browser offers to remember it in the OS keychain, filed under that engine's name. Next visit the desk opens by itself.

> Walk through the ring live — pick an engine, paste,
> click Save. Show the browser's "save password?" prompt
> and explain that this is the OS keychain, not localStorage.
{: .speaker-note }

## 🎛️ Knobs to turn

All configuration goes in the YAML block.

| Key | Default | What it does |
|---|---|---|
| `system` | "You are a helpful assistant." | The system prompt — defines the persona |
| `level` | (none) | The declared pedagogical level — `direct`, `aristotelian`, `socratic`, `silent`: one fixed template appended to the briefing, stamped on the panel and written into every trace line, so a later read can tell what kind of help a save had |
| `provider` | the ring's default (`groq`) | The author's *suggestion* of an engine — a learner's ★ on the ring outranks it |
| `model` | the engine's own preset (`openai/gpt-oss-120b`, `gemini-flash-latest`…) | Any model that engine serves — applies on that engine only; on another, the ring's preset answers |
| `model_fallback` | (the fallback preset's own) | Model to ask a fallback engine for, when its preset's default is not what you want |
| `temperature` | `0.7` | 0 = deterministic oracle, 1 = jazz improvisation |
| `max_tokens` | `500` | Caps response length (and API cost) |
| `fallback` | (the keys on the keyring) | Engines to offer when the first one is busy, in order — `fallback: openrouter`. Only engines the reader already has a key for are offered, and the switch is always **asked** first: another engine can be another bill. The answer is remembered for that sitting |
| `name` | `Agent` | The panel's title — who answers |
| `icon` | `🤖` | The face on every answer, one emoji — `icon: 🤓` |
| `intro` | (none) | A hint rendered above the input |
| `placeholder` | "Ask anything..." | The agent's hint in the empty box, in its own voice ("Which part do you want?") — never a chip |
| `prompts` | (none) | The learner's lines, a list or `a \| b` — each a 💬 chip under the box, Tab in the empty box takes the first. Write them as the learner would say them |
| `placeholder_next` | "Your answer — then press Ask" | What the prompt field invites from the second turn on — the opening line is said once, then the box asks for the next move |

Every reply signs itself under the answer, beside the token count: the
**provider and the model** that actually answered — the ring's fallback or a
healed model included, and the provider's own model name when it says one.
A healed model is this device's memory, not the author's word: the moment it
fails (gone, or suddenly billed), it is forgotten and the ring's preset is
asked again; a ring marked free never heals onto a paid model, and a
"credits" answer (402) moves on to the next engine on the ring.
Agents are not deterministic and engines change hands; two verdicts from
two engines are not a difference of sheets. The hidden log keeps the same
two facts on each entry, so a proof can tell who wrote a line.

A fully-dressed example:

````markdown
```yaml
system: |
  You are a concise English→French translator.
  Reply with the translation ONLY — no preamble, no explanation.
model: gemini-flash-latest
intro: "Type any English sentence — get French back."
placeholder: "Hello, how are you?"
temperature: 0.3
```
{: .agent #fr }
````

Renders to:

```yaml
system: |
  You are a concise English→French translator.
  Reply with the translation ONLY — no preamble, no explanation.
model: gemini-flash-latest
intro: "Type any English sentence — get French back."
placeholder: "Hello, how are you?"
temperature: 0.3
```
{: .agent #fr }

**Q:** You want the model's output to be as creative and unpredictable as possible. Which `temperature` do you set?

- [ ] `0` — maximum creativity.
- [ ] `0.3` — the bold choice.
- [x] `1.0` — full jazz.
- [ ] `42` — works great, trust the universe.
{: .quiz }

### 🔌 `bound="{=expr}"` — wire the agent to any component

`bound=` has a second grammar, told apart by syntax so the editor binding
above is never touched: give it a **cell expression** and the agent reads
that VALUE at Ask time — no copy-paste, always current.

````markdown
```markdown
(the learner's draft)
```
{: .mdpad #cv1 rows="8" }

```yaml
system: You are the coordinator. End with VERDICT: n/8.
```
{: .agent #desk bound="{=cv1.source}" }
````

The header says, in one line, what the agent reads — `🔗 reads cv1 ⓘ`, the
components its expression reaches. Hover it, or tap it on a phone, and the
expression opens with its value right now. Every Ask hands the model the pad's
current text. Anything the page's [cells](/components/cells) can see works:
a form field (`{=inputs.pitch}`), a pad, a store node.

### 📏 Ask the agent questions — from a `.feature`

Give the agent an `#id` and a page's feature can audit it: `system` reads
the briefing it currently runs under, `model` names the engine, and
`replies` returns **every answer of the sitting** — the visible panel shows
one exchange at a time, but a hidden ledger keeps them all. That's how a
rubric can, say, compare the `VERDICT:` lines two versions of a document
earned, deterministically, out of stochastic text: force the format in the
briefing, then parse it in the proof.

## 🧪 A part others act on

An agent is a part like any other: a proof, a guide or another agent can
read it, set it and run it. In a `.feature`, `self.page.<id>` is an `Agent`:

| member | what it does |
|---|---|
| `system` | its brain — read it, or **set it**: the next `ask` runs under the new instructions |
| `ask(text)` | send a message, as a person would, and wait for the answer; `ask(text, wait=False)` only presses Ask |
| `replies` · `last` | every answer this sitting, or the latest one |
| `clear()` | forget the sitting, so the next verdict is read alone |
| `asked` | how many questions a learner asked it on this page, on this device — a lesson's last check can ask whether the helper was used |

That is the shape of an assignment: disturb the agent with an edge case,
rewrite its brain, ask again, and let the scenario say whether the change
helped — red before, green after.

```gherkin
Feature: The intake agent trusts the cards over the message
  Scenario: A message that claims a visit the card does not know
    Given the intake agent, told to trust the cards
    :::python
    self.intake: Agent = self.page.intake
    self.intake.system = self.intake.system + " When the message and the cards disagree, the cards win."
    :::
    When a family writes that they met the dog, and no visit is booked
    :::python
    self.intake.ask("We met Biscuit on Thursday and want to pay.")
    :::
    Then the verdict is a visit, not a payment
    :::python
    assert "VERDICT: VISIT" in self.intake.last, self.intake.last
    :::
```

`ask` waits: the panel hands the runtime the exact request it would send,
the runtime carries it and files the reply in the panel's box and ledger,
so the next line of the scenario reads `last`. A bound agent is asked with
its document, read from the page as it stands when the step runs — set a
card in Given, ask in When, read the verdict in Then.

## 🧑‍⚕️ Bots — one persona, many pages

A **bot** is a persona many pages share: its name, its engine and its
**knowledge** — the course pages it reads along with every question, `self`
being *the page the learner is on*. One line summons it anywhere:

````markdown
Ask Doc — he knows this page.
{: .agent bot="doc" }
````

Try the live one (it runs on **your** PAT, like every agent):

Ask Doc — he knows this page.
{: .agent bot="doc" #doc_demo }

- The page can still override any knob (`model:`, `temperature:`…) in a fence
  next to `bot=` — the page wins, the bot provides the defaults.
- Improve the bot once and every lesson that summons it levels up.
- Knowledge is honest **context-stuffing**, not embeddings: listed pages ride
  along with every question (trimmed to a budget — `knowledge_budget:` chars,
  default 16000 — with a visible "(trimmed)" note). Keep a bot's list to a few
  focused pages.
- On a **runner render** (a course opened through `/run`), `self` means the
  **rendered course file** — plus the `{: .embed }` fragments it composes
  from — never the runner shell. Each rendered module gets its own knowledge,
  fetched from the render's own repo with your key.

## 🐍 Bound to a runner

Add `bound="run-id"` to tie an agent to a Python editor. Every question automatically carries the editor's **current code** and **last output**. The agent can write code straight back into the editor.

````markdown
```python
# fix me — this errors
print('hello'
```
{: .run #buggy rows="4" }

```yaml
system: |
  You are a Python tutor. When asked to fix code, reply with the
  COMPLETE fixed code in a single python fenced block. Keep prose short.
```
{: .agent bound="buggy" #tutor }
````

Renders to:

```python
# fix me — this errors
print('hello'
```
{: .run #buggy rows="4" }

```yaml
system: |
  You are a Python tutor. When asked to fix code, reply with the
  COMPLETE fixed code in a single python fenced block. Keep prose short.
```
{: .agent bound="buggy" #tutor }

**Try it:**

- Hit ▶ Run — it errors.
- Type "fix it" and click ▶ Ask.
- Click **⬇ Apply to #buggy** next to the code block in the response.
- Hit ▶ Run again. Fixed.
- **↺ Revert** appears for ~10 s if you change your mind.

> Killer live demo: after fixing the syntax error, ask "add a loop that prints 1 to 5".
> Apply. Then ask "make it count down instead". Apply again.
> The agent sees the latest editor contents every time — that's the persistent state.
{: .speaker-note }

**What the agent actually receives** (built automatically, you never type this):

````
The learner is editing this Python code in editor #buggy:
```python
<current editor contents>
```
The last run produced this output:
```
<last stdout / stderr>
```
The learner asks:
<your typed question>
````

Code > 4000 chars is truncated. Empty editor and no-run-yet silently drop those sections.

**Q:** You apply the agent's fix to the editor and immediately regret it. What do you do?

- [ ] Close the browser tab. Works every time.
- [x] Click **↺ Revert** — it appears for ~10 seconds after Apply.
- [ ] `git blame` the agent.
- [ ] File a strongly-worded bug report against your own PAT.
{: .quiz }

## ⚡ An event: on_response

A Python fence tagged `{: .on_response }`, right under the agent, runs
after every answer, with `agent` in scope. `agent.response` is the answer
in its areas — `.text`, `.direction`, `.question`, `.example` (the lines it
offers). The agent itself acts on nothing; these lines, the page author's,
decide where an answer goes — here, into a code card that offers it to a
pad:

````markdown
```python
agent.page.lines.text = agent.response.example
```
{: .on_response }
````

Verbs are what a page does to a part (`play`, `fold`, `type`); events are
what a part says happened (`on_click`, `on_response`). Lines that fail show
⚠️ beside the agent, and why, on hover.

## 🎯 A tutor — two elements, no new knob

A tutor should aim, not type over. The teacher names two elements with
words the agent already has: `bound="<run id>"`, the editor, and
`target="<feature id>"`, the check. That pair makes the agent a tutor:

- the learner asks in their own words; the program, its last output and
  the check's status ride along, so the tutor aims at the step that fails;
- a piece of code the tutor suggests gets a button that puts it **where the
  learner says** — at the cursor, or over the selection. The label says
  which before the click; nothing is applied behind the learner's back.

````markdown
```python
def shift(letter: str) -> str:
    # TODO: shift one letter
    return letter

# TODO: wrap z to a
print(shift('a'))
```
{: .run #todo_editor rows="7" }

```yaml
name: Coach
icon: 🧑‍🏫
system: You are a coach for this exercise. Point the way; never the whole answer.
```
{: .agent bound="todo_editor" target="coach_check" #coach }
````

Renders to:

```python
def shift(letter: str) -> str:
    # TODO: shift one letter
    return letter

# TODO: wrap z to a
print(shift('a'))
```
{: .run #todo_editor rows="7" }

```yaml
name: Coach
icon: 🧑‍🏫
system: You are a coach for this exercise. Point the way; never the whole answer.
```
{: .agent bound="todo_editor" target="coach_check" #coach }

The check the coach reads:

```gherkin
Feature: The shift is written
  As a learner on the coach's example
  I want to know what is left
  So that the coach aims at it

  Scenario: The shift keeps its contract
    Given the editor
    :::python
    self.src = str(Object._all("#lc-pyrun-todo_editor .lc-pyrun-code")[0]._el.value)
    :::
    When the learner works on the shift
    Then the function is still there, one letter in, one letter out
    :::python
    assert "def shift(letter: str) -> str:" in self.src, "shift's signature changed — one letter in, one letter out"
    :::
```
{: .feature #coach_check visible="true" status="pending" tags="ai" }


### 🧱 A builder for a page — the same two knobs, on a pad

A learner's app is a pad. The **builder** beside it hands out the lines of
a part the course has taught: `bot="builder"` for the role, `bound="<pad
id>"` for the page, `target="<check id>"` for what the page should become.
⬇ puts the lines at the learner's cursor; placeholder ids show as broken
wires until the learner puts their own in.

`````markdown
# 📞 The Follow-Up List

```csv
family,dog,asked
Kaur,Scout,Thu
Mbeki,Biscuit,Fri
```
{: .dataset #waiting }

[Families](#)
{: .datagrid source="waiting" }

- [ ] a button to call the next family
`````
{: .mdpad #my_app decorations="true" rows="12" }

```yaml
provider: groq
```
{: .agent bot="builder" bound="my_app" target="app_check" #builder rows="3" }

```gherkin
Feature: The families are on screen
  Scenario: The page shows the waiting families
    Given my page
    :::python
    self.pad: Mdpad = self.page.my_app
    :::
    Then a table reads the dataset
    :::python
    assert "datagrid" in self.pad.components, \
        "no table yet — [Families](#) and {: .datagrid source=\"waiting\" } under the dataset"
    :::
```
{: .feature #app_check visible="true" status="pending" tags="ai" }

```gherkin
Feature: A TODO-driven agent sees the program's TODOs
  As a learner with a program full of TODOs
  I want the tutor to know them without my listing them
  So that my question in plain words lands on the step I am on

  Scenario: The agent sees the editor's TODOs
    Given the coach bound to the TODO editor
    :::python
    self.coach: Agent = self.page.coach
    :::
    When the page has settled
    Then the coach sees the two TODOs of the editor
    :::python
    assert self.coach.todos == ["shift one letter", "wrap z to a"], self.coach.todos
    :::
```
{: .feature tags="ai" status="pending" }

## 💍 The keyring — engines declared in one file

The 🔑 on any desk opens the **ring**: one row per engine, each with where
to get a key. Paste one and the desk opens; paste two and a busy engine
never stops you — the ★ one answers first, and when it is down (a 503, a
quota wall) the desk retries, then asks the next key you hold, with your
consent once per sitting, and says who answered.

Which engines exist is **declared, not coded**: `docs/bots/providers.yml`
lists each one's name, endpoint, model and key page — never a key. Adding
an engine that speaks the OpenAI-compatible dialect, or Claude's
(`dialect: anthropic`), is one entry there.
Your ★ outranks a page's `provider:`, which is only the author's
suggestion; a page's `model:` applies on that provider alone, the ring's
own preset answers elsewhere. Keys live in this browser, per device and
per engine, and are sent to their own engine only.

**Presets rot.** Engines retire model ids without notice. Each entry also
lists `models:` in order of preference; when an engine answers "no such
model", the desk asks the engine for its own list, takes the first
preference it serves (or the first free one), remembers it on this device,
and says so under the answer. Steer it by editing the list — nothing breaks
meanwhile.

```yaml
default: groq
providers:
  groq:
    name: Groq
    base: https://api.groq.com/openai/v1
    model: openai/gpt-oss-120b
    models: [openai/gpt-oss-120b, llama-3.3-70b-versatile, llama-3.1-8b-instant]
    key_name: Groq key
    key_url: https://console.groq.com/keys
    key_hint: gsk_...
    free: true
```

### 🧪 Test a key, or give it a rest

Each key you hold has two more buttons on the ring:

- **test** asks that engine one tiny question with that key, and answers on
  the row: **✓ works**, with the model and the time it took, or **✗** and the
  engine's own reason. It costs a few tokens. A refused key is kept.
- **deactivate** keeps the key and stops using it: no agent, no crew and no
  Doc asks that engine, even when the others are busy. **activate** brings it
  back, with its ★ if it had one. You can test a deactivated key.

**forget** is the one that removes a key. With every key deactivated, the desk
says so, and waits for you to activate one.

### 🖥 Your own engines, on this device only

A model you serve yourself (on this computer, on another machine of yours,
or a server you rent) joins the ring without touching any file. Open the 🔑,
then **＋ Your own engine**: a name, the address (it ends with `/v1`, where
`/chat/completions` would follow), the model, and the key (leave it empty if
the server needs none). Save, and that engine answers first on every desk of
this browser.

Add as many as you need: each has its own row, with **★ answer first**,
**edit** (the same boxes, filled in; an empty key keeps the one saved) and
**remove engine**. Like any engine on the ring, when the ★ one is down the
desk offers the next one you hold.

**The model is a picklist** as soon as the server gives its list, each time
the boxes open: 🟢 is already in memory (it answers at once), ⏳ is loading,
the others load when first asked. When the server says so, each model
shows its size, and the line under the boxes the memory its models hold
(and, for oMLX, the most it lets them). **✎ type another name…** brings the box
back. Known servers:

| Server | Address | 🟢 in memory |
|---|---|---|
| oMLX | `http://localhost:8000/v1` | yes |
| LM Studio | `http://localhost:1234/v1` | yes |
| Ollama | `http://localhost:11434/v1` | yes |
| llama.cpp | `http://localhost:8080/v1` | yes, when it serves several models |
| Open WebUI | `https://…/api` | over Ollama, yes; over oMLX, no: it does not pass it on, use oMLX's own address |
| another | ends with `/v1` | the list; no sign when the server does not say |

They stay on this device: addresses, models and keys live in this browser,
not in `providers.yml`, so nobody else sees them, and each key goes to its
own address alone. What the server must do, or the browser refuses the call
before it leaves:

- **Allow this site.** The server answers the browser's preflight (an
  `OPTIONS` request) with `Access-Control-Allow-Origin` for the site you
  learn on, and allows the `authorization` and `content-type` headers.
- **HTTPS, unless it is this computer.** A page served over https may not
  call a plain `http://` address elsewhere. The ring keeps one anyway,
  marked **⚠ http**: Chrome lets it through once you allow insecure content
  for this site (the icon left of the address → Site settings → Insecure
  content → Allow); Safari never does.

**A model on this computer** is the simplest case: `http://localhost:…/v1`,
no key, no https needed. Let the local server accept this site — Ollama:
start it with `OLLAMA_ORIGINS=https://lightcodepedia.org` (address
`http://localhost:11434/v1`); LM Studio: switch on *Enable CORS* in its
server settings (address `http://localhost:1234/v1`). Chrome may ask once
whether this site may reach apps on your device: allow it.

To share an engine with a class, declare it in `providers.yml` instead:
one entry, like any other engine.

### 🧠 Claude, when the job needs judgment

The free engines answer most questions well. When a role needs
**frontier judgment** (checking a conversation against a method, weighing
evidence, drafting what goes out under your name), hold an **Anthropic
key** on the ring and ★ it, or suggest it on the agent itself:

````markdown
```yaml
system: You check a draft email against the Mom Test. Say what to cut.
provider: anthropic
model: claude-haiku-5-5
reasoning_effort: low
```
{: .agent }
````

Claude speaks its own dialect (the Messages API), so its ring entry says
`dialect: anthropic`; the desk translates. Two things change for the
author: Claude takes no `temperature` (it is dropped), and
`reasoning_effort` (low, medium, high) sets how hard it thinks. The ring
presets the most capable model, `claude-opus-5-5`. Name
`claude-haiku-5-5` for routine sorting and extraction, at a fraction of
the price. Claude is **not free**: every ask is paid on your own key, and
the desk's usage line counts its tokens like any other engine's.

```yaml
  anthropic:
    name: Anthropic Claude
    dialect: anthropic
    base: https://api.anthropic.com/v1
    model: claude-opus-5-5
    models: [claude-opus-5-5, claude-sonnet-5-5, claude-haiku-5-5]
    key_name: Anthropic API key
    key_url: https://console.anthropic.com/settings/keys
    key_hint: sk-ant-...
```

## 🔐 How your token stays safe

Three layers, nothing exotic.

- **In-memory by default.** The PAT lives in a JS closure. Page reload clears it — nothing persists on disk without your browser asking first.
- **Browser password manager.** The input is a real `type="password"` field inside a real `<form>` with a hidden `<input name="username">`. Browsers recognize this pattern and offer to save the credential to the OS keychain (Apple Keychain / Windows Credential Manager). Next visit: autofill. No JS reads or writes any storage we control.
- **One token for the whole page.** Multiple agent panels share a single PAT. Enter it once; all panels unlock together. The 🔑 button on any panel clears it everywhere at once.

**Never** localStorage. **Never** cookies. **Never** a repo file. **Never** a generated bundle.

> Pause here and ask: "between page loads, where do you think the PAT is stored?"
> The answer — OS keychain, managed entirely by the browser — surprises everyone.
> Follow up: "so who wrote the code that stores it?" The browser vendor, not us.
{: .speaker-note }

**Q:** Which of these are TRUE about how the PAT is stored? (Pick all that apply.)

- [x] In memory only — page reload clears it.
- [x] The browser password manager handles on-disk encryption in the OS keychain.
- [ ] The widget writes it to `localStorage` for convenience.
- [x] All agent panels on the page share the same token.
- [ ] It's base64-encoded and stored in a session cookie.
{: .quiz multi="true" }

## ⚠️ Limits of v1

Know these before you build a 300-slide AI curriculum on top of it.

- **Stateless single-shot.** Each ▶ Ask is one independent request. No memory across questions — unless `bound=` is set, in which case the editor content IS the persistent state.
- **No streaming.** The full response arrives at once. Long answers feel slow.
- **No tool use yet.** The agent can write code back into an editor but can't run it itself. v2 plan: after Apply, auto-run the result and feed stdout into the next turn.
- **Free-tier rate limits.** Every free tier caps requests per minute and per day (Gemini's reset around midnight US Pacific). The panel surfaces the API error if you hit the ceiling.
- **First python block only gets Apply.** Multiple code blocks in one response → only the first gets the ⬇ button. Copy/paste the rest.

## 🏁 Final exam — boss level

**Q:** Which of these are TRUE about the agent widget? (Pick all that apply.)

- [x] Each learner uses their own provider key — no key is shared server-side.
- [x] Bound mode attaches the editor's current code to every Ask automatically.
- [ ] Conversation history accumulates across asks in the same session.
- [x] The 🔑 button clears the token for all panels on the page at once.
- [ ] The key is encrypted server-side and returned to you as a JWT.
{: .quiz multi="true" }

**Q:** Class starts in 2 minutes and a learner says "I get a 401 error". What's the most likely fix?

- [ ] Refresh the page fourteen times. Persistence pays.
- [ ] Switch to Firefox. Edge is the problem.
- [x] Generate a fresh provider key — the old one is wrong, expired, or was revoked.
- [ ] The provider is down. Accept your fate and pivot to flashcards.
{: .quiz }

> 401 = authentication failure. A fresh key from the provider's console fixes 95 % of these.
{: .speaker-note }

**Q:** You want the agent to always see what the learner is currently coding. Which IAL attribute do you add to `{: .agent }`?

- [ ] `linked="run-id"`
- [x] `bound="run-id"`
- [ ] `attach="run-id"`
- [ ] `soul="run-id"` — the mystical approach
{: .quiz }

> `bound=` is the magic word. Point it at the runner's `id` and every Ask carries the editor state.
{: .speaker-note }

[^key]: **Engine key** = the credential an AI engine issues to *you*: Gemini (`AIza…`), OpenRouter (`sk-or-…`), Groq (`gsk_…`), each with a free tier; a `base_url:` of your own points a page elsewhere. Every key lives in this browser, per engine, and is sent to its own engine only.

[^pat]: **PAT** = Personal Access Token, the credential GitHub uses for API authentication — the ✏️ page editor's key, not the agent's. Classic PATs with `repo` work out of the box; fine-grained ones need Contents → Read + Write.
