# 📐 Business model

Osterwalder and Pigneur's **Business Model Canvas**: nine blocks, each in its
usual place — partners, activities and resources on the left, the value in
the middle, relationships, channels and segments on the right, costs and
revenue along the bottom. One YAML fence, one canvas.

Two links make it more than a drawing. **`@Maria`** names a persona: her face
and name appear in the block, and a tap walks to her card. **`{H1}`** names a
hypothesis: its status shows beside the id (⚪ hypothesis · 🟡 under
investigation · 🔵 indication · 🟢 validated · ⚫ invalidated), so when a
test changes a status, every canvas that cites it changes too.

[shelter_people.yml](shelter_people.yml)
{: .dataset #shelter_people }

[shelter_bets.yml](shelter_bets.yml)
{: .dataset #shelter_bets }

[shelter_leads.yml](shelter_leads.yml)
{: .dataset #shelter_leads }

```yaml
title: Adopt Wanda — the visit planner
designed_for: Riverside Shelter
designed_by: The build team
date: 2026-11-29
version: 1
key_partners:
  - name: Riverside Vets
    role: health checks
    contribution: checks every dog before it is listed
    importance: high
    relationship: a fee per check, written agreement
    type: contracted commercial partner
    canvas: vet_canvas
  - name: Local pet shops
    role: reach
    contribution: flyers at the till
    importance: low
    relationship: none yet
    type: prospective commercial partner
key_activities:
  - Matching families and dogs
  - Planning visits
key_resources:
  - The planner app
  - The dogs' records
value_propositions:
  - Every family meets the dog before paying {H1}
  - No adoption fails after payment
customer_relationships:
  - A volunteer calls after the first week
channels:
  - The shelter's website
  - Phone {H3}
customer_segments:
  - "@Maria — shelters with more than twenty dogs"
  - "@Sam — the volunteers who run the visits"
cost_structure:
  - Hosting
  - Volunteer time
revenue_streams:
  - A monthly fee per shelter {H2}
```
{: .business_model #shelter_canvas personas="shelter_people" hypotheses="shelter_bets" related="shelter_leads" }

**The panel is a small browser.** Under each view comes what relates to
it: a persona's hypotheses, the rows of the `related=` lists that name her,
the entries of this canvas that cite her; a hypothesis's leads and entries.
Every face and every id inside the panel opens the next view, and ← goes
back — the whole story checked with a few taps, without leaving the page.

Tap anything that leads further — a face, a coloured id, an entry with a
›. The canvas is the master, the **panel under it** the detail: a face
shows the persona's card, an id the hypothesis, an entry all its fields.
An entry that names another canvas (`canvas: vet_canvas`) brings that
canvas into the panel — the very same one, moved, and put back when the
panel closes (✕, or a second tap).

```yaml
title: Riverside Vets — their side of the deal
designed_for: Riverside Vets
key_partners:
  - Riverside Shelter
key_activities:
  - A health check per dog
value_propositions:
  - Families who come back for every vaccine
customer_segments:
  - "@Maria shelters that list checked dogs"
revenue_streams:
  - A fixed fee per check
cost_structure:
  - The vet's time
```
{: .business_model #vet_canvas personas="shelter_people" }

**On a phone held upright** the nine blocks cannot share a row. The canvas
then shows a **map of itself** on top — tap a block to go to it — and the
blocks follow one under the other, in the order a canvas is told: segments,
value, channels, relationships, revenue, resources, activities, partners,
costs. Each one wears a small locator of its place in the grid. Turn the
phone and the whole canvas comes back.

## Knobs

| knob | meaning |
|---|---|
| `#id` | the canvas's id; each block is also `<id>_<block>` (`shelter_canvas_value_propositions`), so a guide can stop on it |
| `personas="id"` | the dataset whose rows a `@Name` points at — `name`, `photo`, `role` |
| `hypotheses="id"` | the dataset whose rows a `{H1}` points at — `id`, `status`, `claim` |
| `title`, `designed_for`, `designed_by`, `date`, `version` (fields) | the header, as on the paper canvas |
| `related="a, b"` | other lists (datasets) whose rows the panel shows when they mention the tapped name or id — the backlinks nobody writes |
| an entry as an object | `name` (or `text`) is the line; `type` shows as a tag — operational supplier, technical integration, referral source, prospective commercial partner (dashed), contracted commercial partner or strategic partner (solid, dark); using a supplier's service is not a partnership; `role` follows the name; `cites: "{H1}"` adds hypothesis chips; every other field (`contribution`, `importance`, `relationship`…) waits in the panel; `canvas: <id>` embeds that canvas in the panel |
| `key_partners`, `key_activities`, `key_resources`, `value_propositions`, `customer_relationships`, `channels`, `customer_segments`, `cost_structure`, `revenue_streams` (fields) | one line or a list each; an empty block says so |

Both datasets are files beside this page (`shelter_people.yml`,
`shelter_bets.yml`, declared by a link and `{: .dataset }`), so a personas
page, an evidence page and every canvas read the same rows — one truth.
On a shared copy of a private page, the files travel with it and are read
from beside it.

Every partner says what it brings: a Key Partner is someone who
contributes an essential resource, activity or capability; a customer
segment is who buys or receives the value; a channel is how the value
reaches them. One organisation may play several roles — each one written
where it belongs, with its contribution explicit.

A name or an id nobody answers to shows as ❔ and is counted in
`missing`: a proof asserts there are none.

## Proof

```gherkin
Feature: The canvas draws its nine blocks and follows its links
  Scenario: Nine blocks, in their places
    Given the shelter's canvas
    :::python
    self.canvas: BusinessModel = self.page.shelter_canvas
    :::
    Then every block is there, with its items
    :::python
    for name in ("Key Partners", "Key Activities", "Key Resources", "Value Propositions",
                 "Customer Relationships", "Channels", "Customer Segments",
                 "Cost Structure", "Revenue Streams"):
        assert name in self.canvas.text, f"no {name} block"
    assert "Every family meets the dog" in self.canvas.block("value_propositions").text
    :::

  Scenario: Personas and hypotheses are linked, none missing
    Given the shelter's canvas
    :::python
    self.canvas: BusinessModel = self.page.shelter_canvas
    :::
    Then it cites three hypotheses and finds every name
    :::python
    assert self.canvas.cites == ["H1", "H3", "H2"], self.canvas.cites
    assert self.canvas.missing == [], self.canvas.missing
    :::
    And a hypothesis shows its status
    :::python
    assert "🔵 H1" in self.canvas.block("value_propositions").text
    assert "⚫ H3" in self.canvas.block("channels").text
    :::
    And a persona shows her name in the segments
    :::python
    assert "Maria" in self.canvas.block("customer_segments").text
    :::
```
{: .feature #business_model_proof tags="spec" visible="true" status="passing" }
