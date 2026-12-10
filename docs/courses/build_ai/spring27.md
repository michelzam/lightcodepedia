# 🧱 BUILD-AI — Spring 2027

**INFOST 491 · 3 credits · Spring 2027** · 🏫 Thu 1–2:15 p.m., NWQD 2830, class #47470 · 💻 online, asynchronous, class #47471 · 🎟️ junior standing or above, or eligible special student · listed as *Advanced Topics in Information Science & Technology*
{: #facts }

````
### 🧱 Builders wanted
[AI is reshaping the world. Builders wanted. — UWM School of Information Studies, a LEGO poster of students building with AI](/courses/AI-Builders.png)
{: .embed image="true" width="100%" #poster }

### 🚀 Bring your passion. We'll build the skills.
Don't just write your résumé. **Build it.**

[🧱 Build my future résumé](#resume){: .button } [🎮 Try a real app](/courses/build_ai/start){: .button } [🎟️ Enroll](#join){: .button kind="outline" }

[▶️ Doc, show me around](#)
{: .avatar_trigger target="guide" label-stop="⏹ Stop the tour" }
````
{: .blocks cols="1;2" #hero }


## 🧱 Build my future résumé {#resume}

```yaml
- station: Discover
  skill: 🔎 Product discovery
  capability: Problems worth solving
  status: idea
  you_do: meet someone with a problem, then write their persona and pitch
  you_can_claim: Ran product discovery — persona, pitch, problem fit
  evidence: https://lightcodepedia.org/components/pitch
- station: Discover
  skill: 🎯 Agile delivery
  capability: Ship value in small slices
  status: idea
  you_do: map the impact you want, then deliver it one slice at a time
  you_can_claim: Planned and delivered in small increments with an impact map
  evidence: https://lightcodepedia.org/components/impact_map
- station: Design
  skill: 🎨 UX design
  capability: Screens people understand
  status: idea
  you_do: lay out grids, forms, charts and maps for phone and desktop
  you_can_claim: Designed data-driven interfaces for phone and desktop
  evidence: https://lightcodepedia.org/components/form
- station: Design
  skill: 🧩 Domain-driven design
  capability: Name what your app is about
  status: idea
  you_do: model the things of your domain as classes and relationships
  you_can_claim: Modeled a domain as classes and relationships
  evidence: https://lightcodepedia.org/components/diagram
- station: Prove
  skill: ✅ BDD
  capability: Checks that turn red to green
  status: idea
  you_do: write what the app must do as executable specifications
  you_can_claim: Wrote executable specifications (BDD)
  evidence: https://lightcodepedia.org/courses/build_ai/start
- station: Prove
  skill: 🗃️ Data
  capability: One source, every view follows
  status: idea
  you_do: keep data as text, query it with SQL, chart it
  you_can_claim: Queried and visualized data with CSV, YAML and SQL
  evidence: https://lightcodepedia.org/components/query
- station: Build
  skill: 🤖 AI agents
  capability: AI at your side, you in control
  status: idea
  you_do: give an agent the right context, then check what it returns
  you_can_claim: Built and verified features with AI agents, staying in control
  evidence: https://lightcodepedia.org/components/agent
- station: Build
  skill: 🔌 APIs
  capability: Live data in your app
  status: idea
  you_do: bring live services and data into a page
  you_can_claim: Integrated web APIs into apps
  evidence: https://lightcodepedia.org/components/map
- station: Ship
  skill: 🐙 GitHub
  capability: Version, share, review
  status: idea
  you_do: keep every page you build versioned and shared
  you_can_claim: Versioned and published projects on GitHub
  evidence: https://lightcodepedia.org/components/deploys
- station: Ship
  skill: 📱 Deployment
  capability: Your app on a phone
  status: idea
  you_do: put your app one link away, on any screen
  you_can_claim: Deployed a phone-ready web app
  evidence: https://lightcodepedia.org/components/ship
- station: Trade
  skill: 💼 Business model
  capability: Who it serves, and how
  status: idea
  you_do: say who your app serves, what it costs and what it brings
  you_can_claim: Pitched an app with its business model
  evidence: https://lightcodepedia.org/components/business_model
- station: Trade
  skill: 🌱 Responsible, frugal AI
  capability: AI only where it is worth it
  status: idea
  you_do: weigh what AI costs — money, energy, data — against what it brings
  you_can_claim: Chose when AI was worth it, and kept a human in charge
  evidence: https://lightcodepedia.org/components/agent
```
{: .dataset #skills format="yaml" }

```python
class Skill(Object, source="skills"):
    station = Attr(str, enum=["Discover:#f59e0b:🧭", "Design:#ec4899:🎨", "Prove:#16a34a:✅",
                              "Build:#2563eb:🧱", "Ship:#7c3aed:🚀", "Trade:#0d9488:🤝"],
                   ro=True, required=True)
    status = State("idea:#94a3b8:💭", "aspiring:#2563eb:🎯", "demonstrated:#16a34a:✅")

    @transition("idea", "aspiring")
    def add(self):
        pass

    @transition("aspiring", "idea")
    def drop(self):
        pass
```
{: .model }

[➕ Add what you want on your résumé · ▸ details: what you would do, and its proof](#)
{: .datagrid source="Skill" #skills_board view="columns" by="station" columns="skill, capability" verbs="add:➕ Add to my résumé, drop:↩ Remove" fold="you_do, you_can_claim, evidence" col_width="10.6em" editable="false" }

```sql
SELECT CASE WHEN SUM(CASE WHEN station = 'Discover' AND status <> 'idea' THEN 1 ELSE 0 END) > 0 THEN '🟢' ELSE '🔴' END AS discover,
       CASE WHEN SUM(CASE WHEN station = 'Design' AND status <> 'idea' THEN 1 ELSE 0 END) > 0 THEN '🟢' ELSE '🔴' END AS design,
       CASE WHEN SUM(CASE WHEN station = 'Prove' AND status <> 'idea' THEN 1 ELSE 0 END) > 0 THEN '🟢' ELSE '🔴' END AS prove,
       CASE WHEN SUM(CASE WHEN station = 'Build' AND status <> 'idea' THEN 1 ELSE 0 END) > 0 THEN '🟢' ELSE '🔴' END AS build,
       CASE WHEN SUM(CASE WHEN station = 'Ship' AND status <> 'idea' THEN 1 ELSE 0 END) > 0 THEN '🟢' ELSE '🔴' END AS ship,
       CASE WHEN SUM(CASE WHEN station = 'Trade' AND status <> 'idea' THEN 1 ELSE 0 END) > 0 THEN '🟢' ELSE '🔴' END AS trade,
       (CASE WHEN SUM(CASE WHEN station = 'Discover' AND status <> 'idea' THEN 1 ELSE 0 END) > 0 THEN 1 ELSE 0 END) + (CASE WHEN SUM(CASE WHEN station = 'Design' AND status <> 'idea' THEN 1 ELSE 0 END) > 0 THEN 1 ELSE 0 END) + (CASE WHEN SUM(CASE WHEN station = 'Prove' AND status <> 'idea' THEN 1 ELSE 0 END) > 0 THEN 1 ELSE 0 END) + (CASE WHEN SUM(CASE WHEN station = 'Build' AND status <> 'idea' THEN 1 ELSE 0 END) > 0 THEN 1 ELSE 0 END) + (CASE WHEN SUM(CASE WHEN station = 'Ship' AND status <> 'idea' THEN 1 ELSE 0 END) > 0 THEN 1 ELSE 0 END) + (CASE WHEN SUM(CASE WHEN station = 'Trade' AND status <> 'idea' THEN 1 ELSE 0 END) > 0 THEN 1 ELSE 0 END) AS of_6
FROM skills
```
{: .query source="skills" #progress }

```sql
SELECT CASE WHEN status = 'demonstrated' THEN '✅' ELSE '🎯' END AS how, station, you_can_claim AS claim
FROM skills WHERE status <> 'idea'
```
{: .query source="skills" #my_resume }

``````
### 📄 My future résumé
[My future résumé](#)
{: .datagrid source="my_resume" #resume_lines columns="how, claim" empty="Nothing yet — ➕ Add a skill above, and your résumé writes itself." }

[Stations covered](#)
{: .datagrid source="progress" #progress_grid columns="discover, design, prove, build, ship, trade, of_6" }

🎯 aspiring: you want it · ✅ demonstrated: its proof turned green in your own bench, during the course.
`````
### 🔬 Under the hood — the check, the data, the text
```gherkin
Feature: My résumé covers the whole journey
  Scenario: Every station has a skill on my résumé
    Given my future résumé
    :::python
    self.skills: Dataset = self.page.skills
    :::
    Then every station has at least one skill I aspire to or demonstrated
    :::python
    stations: list = self.skills.values("station")
    status: list = self.skills.values("status")
    covered: set = {s for s, st in zip(stations, status) if st != "idea"}
    missing: list = [s for s in dict.fromkeys(stations) if s not in covered]
    assert not missing, "no skill yet at: " + ", ".join(missing)
    :::
```
{: .feature #resume_proof visible="true" status="pending" celebration="true" }

The board, the résumé, the lights and this check read **one list**. The
gear opens its text: data, Markdown, a class, a query.

### 🧭 The journey in 3D — tap a station, the board follows
```
Discover: find a real person's problem worth solving
Design: shape it into screens, data and a model you can hold
Prove: write what it must do as checks that go from red to green
Build: assemble reusable parts, like bricks, with AI agents at your side
Ship: put it on a phone, in someone's hands
Trade: show it, swap it, and learn from what others built
```
{: .build_loop height="300" #journey_ring board="skills_board" }
`````
{: .accordion #journey }

### 🎮 Try a real app
[Shelter Desk](#)
{: .runner src="app_shelter.md" title="🐕 Shelter Desk" #shelter }

**Nova has no fee yet.** Tap her fee, type a number, press Enter: the chart
follows. [The two-minute game →](/courses/build_ai/start)
``````
{: .blocks cols="2" #resume_live }

## 🌱 How you learn {#learn}

```
### 🧡 Your passion
Start from what you care about. No coding needed; weekly effort is.

### 🔴 Red is a step
A check names what is missing, then turns green.

### 🤝 You decide
Doc on every page. AI agents help; you stay in control.

### 🗂️ Portfolio
From day one, versioned on GitHub.

### 🧭 Your path
Build, experiment, collaborate, within the schedule.

### 🏅 Badge
[The BUILD-AI microcredential badge: Building AI App Builders, UWM School of Information Studies](/assets/badges/build-ai.png)
{: .embed image="true" width="64" align="left" #badge }

Meet its requirements, earn the BUILD-AI microcredential.
```
{: .blocks cols="3" #how }

## 🚀 Join us. Become a builder. {#join}

**INFOST 491 · 3 credits · Spring 2027** · 🏫 Thursdays 1–2:15 p.m., NWQD 2830, **class #47470** · 💻 online, asynchronous, **class #47471** · junior standing or above, or eligible special student status · listed as *Advanced Topics in Information Science & Technology*
{: #doors }

[🎟️ How to enroll](https://uwm.edu/registrar/enrollment/){: .button } [✉️ Ask us: build-ai@uwm.edu](mailto:build-ai@uwm.edu){: .button kind="outline" }

```yaml
bot: doc
face:
  zoom: 1.2
script:
  - say: "Hi, I'm Doc. This is BUILD-AI, Spring 2027. Press me to pause."
  - at: facts
    say: "INFOST 491, three credits. In person on Thursdays, or online."
  - at: skills_board
    do: read
    say: "Six stations, two skills each. Press Add on the ones you want on your résumé. Open details for the page that proves it."
  - at: resume_lines
    say: "Your future résumé writes itself as you add."
  - at: progress_grid
    say: "Red means a station is still empty. That is a step, not a verdict."
  - at: journey
    do: open
    with: "🧭 The journey in 3D — tap a station, the board follows"
    say: "The journey in 3D. Tap a station, and the board brings its skills."
    pause: 1
  - at: skills_board
    do: xray
    say: "All of this is text. The gear opens it. Building pages like this is what you learn."
    pause: 2
  - at: shelter
    say: "A real app. Change Nova's fee, and the chart follows."
  - at: how
    say: "Start with what you care about. Build every week. I will be on every page."
  - at: join
    say: "Class 47470 in person, or 47471 online. See you in the spring."
stories: {}
```
{: .avatar #guide dock="true" size="115" }
