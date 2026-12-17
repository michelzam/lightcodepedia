# 🔬 Runner

The **runner** renders raw markdown into live components in the browser — no
Jekyll build. It reuses the exact pipeline the editor preview uses
(`marked → inline IAL → block IAL → lcScanElement`), so a page runs the same
whether Jekyll built it or the runner rendered it. This is the engine behind
instant benches: a private repo's markdown, fetched and run on the spot.

- **The `/run` page** takes its source from the URL hash: `/run#src=<url>`.
  Short form for a file of this site: `/run#demo` is `/run#src=/demo.md`,
  `/run#run_samples/teams` is `/run_samples/teams.md`.
- **Embedded** anywhere with a `src` attribute — the live demo below is one.

**Modes** work on a rendered page like on a built one: after each `/run`
render the deck re-partitions around the rendered sections (one slide per
`##`), so 📽️ **Present** and 📲 **Reel** in the bottom-left pill drive the
rendered course. Embedded runner demos never affect their host page's deck.

**An embedded runner wears a border.** It is another file, injected — and a
reader who cannot see where the page stops and the injected file starts is
back to the blurry mixture the [seam](/components/seam) went after. So an embedded
render sits in a bordered box, and the injected file's own `#` title is
hidden: that title names the file to whoever opens it alone, while inside a
lesson the lesson's heading already said it. The page-level runner *is* the
page, and gets neither.

This is what lets a course keep the app in its own file:

```
## 🐕 The dogs in our care

Double-click any box to change what it says.

[Dogs](#)
{: .runner src="_app_dogs.md" }
```
{: .code }

The lesson keeps its commentary, the app file holds nothing but the app, and
`_app_dogs.md` still runs on its own.

**Give it `title=` and the box becomes a window.** A border says *another
file*; a title bar says *an application*. Same box, one strip on top — so a
lesson can show a real app looking like one, mid-page.

```
[Dogs](#)
{: .runner src="_app_dogs.md" title="Adoption Day" }
```
{: .code }

[Dogs](#)
{: .runner src="/run_samples/probe.txt" title="Adoption Day" }

Write `title=""` and the window takes the injected file's own `#` heading
instead — one less name to keep in step when the file is renamed.

[Dogs](#)
{: .runner src="/run_samples/probe.txt" title="" }

The three dots are **paint, not buttons**: nothing closes, minimises or
zooms. They carry no cursor and no focus, and screen readers skip them — a
control that looks like a control and does nothing is a lie told to a
beginner. Everything pressable stays inside the window.

**A learner's own file**: `bench="true"` reads the reader's bench first —
the same path, the way a `save=` block reads it — and the rendered file
after. A course app's *Hire me!* tab shows the CV each learner wrote; in a
shipped copy, where the reader has no such file, the shipped one shows.
Nothing saved and nothing shipped: the window says it is not written yet.

```
[My CV](#)
{: .runner src="../module_01/cv.md" bench="true" title="" }
```
{: .code }

**Data, no window: `import`**. A page that needs a file's data — its
datasets, classes and queries — but not its window imports it: the link
names the file, and nothing is drawn. `bench="true"` reads the learner's
copy first, as a runner does. (It is a runner with `quiet="true"`: one
engine, two words — a runner shows a file, an import brings what it
declares.) A file is imported **once** per page: an app that imports a
file, and runs a page importing it too, gets its classes and parts once —
the second import stays a quiet marker.

In a pad, a runner (or an import) is not run again while you type: a
redraw of the whole preview — an app's tabs — puts back each runner asked
the same, with the same file and the same settings, as it was drawn.
Change its line and it runs anew.

[Teams](/run_samples/teams.md)
{: .import #teams_data }

The teams file above ran unseen; this sentence reads it: {= teams.count }
teams, the first in {= teams.first.city }.
{: #quiet_sentence }

**Images**: a relative `![…](pic.png)` in a rendered page resolves against
the rendered file's folder and is fetched with your key — so pictures in a
private course render like anywhere else. Site-absolute and external image
URLs pass through untouched.

```
[demo](#)
{: .runner src="/run_samples/probe.txt" }
```
{: .code }

## Live

The markdown at `/run_samples/probe.txt` — a heading, bold text, and a `.block`
component — rendered by the runner, not by Jekyll:

[demo](#)
{: .runner src="/run_samples/probe.txt" }

```gherkin
Feature: The runner renders markdown into live components
  As the platform
  I want raw markdown to run client-side with full component parity
  So that private benches need no Jekyll build

  Scenario: The embedded runner mounts and upgrades a component
    Given the runner demo on this page
    :::python
    self.runner: list = Object._all(".lc-runner")
    self.blocks: list = Object._all(".lc-runner .lc-block")
    :::
    When the engine has loaded
    Then the runner mounted and rendered a block card from the source
    :::python
    assert self.runner, "runner did not mount"
    assert self.blocks, "the .block component did not upgrade via the runner"
    assert any("Lucky" in b.text for b in self.blocks), [b.text[:30] for b in self.blocks]
    :::
```
{: .feature #runner_feature tags="learn" status="passing" }
