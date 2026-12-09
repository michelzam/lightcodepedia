# 🧱 BUILD-AI — Spring 2027

![AI is reshaping the world. Builders wanted. — UWM School of Information Studies, a LEGO poster of students building with AI](/courses/AI-Builders.png){: .lc-banner }

[▶️ Doc, show me around](#)
{: .avatar_trigger target="guide" label-stop="⏹ Stop the tour" }

**AI is reshaping the world. Builders wanted.**
Bring your passion. We'll build the skills.

```
### 🏫 In person
**INFOST 491 — BUILD-AI**, 3 credits
- Thursdays, 1–2:15 p.m.
- NWQD 2830
- Class #47470

### 💻 Online, asynchronous
**INFOST 491 — BUILD-AI**, 3 credits
- Class #47471
- Your own path, within the course schedule

### 🎟️ Who can enroll
- Junior standing or above, or eligible special student status
- In the Schedule of Classes, BUILD-AI is listed as INFOST 491, *Advanced Topics in Information Science & Technology*

[🎟️ How to enroll →](https://uwm.edu/registrar/enrollment/)
{: .button }
```
{: .blocks cols="3" #facts }

## 💼 Don't just write your résumé. Build it. {#resume}

Imagine your résumé from the future. Then build, page by page, the evidence
that makes it real. Below are the twelve skills of the journey, each with a
place where you could prove it.

**Make it yours:** tap a row to read the skill and open its evidence. To add a
skill, tap its **mine** cell, type `yes`, and press Enter. The chart and the
check below follow.

```yaml
- step: 1
  station: Discover
  skill: Product discovery
  mine: "yes"
  you_do: meet someone with a problem, then write their persona and pitch
  resume: Ran product discovery — persona, pitch, problem fit
  evidence: https://lightcodepedia.org/components/pitch
- step: 1
  station: Discover
  skill: Agile delivery
  mine: "no"
  you_do: map the impact you want, then ship it in small slices
  resume: Planned and delivered in small increments with an impact map
  evidence: https://lightcodepedia.org/components/impact_map
- step: 2
  station: Design
  skill: UX design
  mine: "yes"
  you_do: lay out grids, forms, charts and maps that people understand
  resume: Designed data-driven interfaces for phone and desktop
  evidence: https://lightcodepedia.org/components/form
- step: 2
  station: Design
  skill: Domain-driven design
  mine: "no"
  you_do: name the things your app is about, and how they relate
  resume: Modeled a domain as classes and relationships
  evidence: https://lightcodepedia.org/components/diagram
- step: 3
  station: Prove
  skill: BDD — executable specifications
  mine: "yes"
  you_do: write what the app must do as checks that go from red to green
  resume: Wrote executable specifications (BDD)
  evidence: https://lightcodepedia.org/courses/build_ai/start
- step: 3
  station: Prove
  skill: Data
  mine: "no"
  you_do: keep data as text, query it with SQL, let every view follow
  resume: Queried and visualized data with CSV, YAML and SQL
  evidence: https://lightcodepedia.org/components/query
- step: 4
  station: Build
  skill: AI agents
  mine: "yes"
  you_do: give an agent the right context, then check what it returns
  resume: Built and verified features with AI agents, staying in control
  evidence: https://lightcodepedia.org/components/agent
- step: 4
  station: Build
  skill: APIs
  mine: "no"
  you_do: bring live data and services into a page
  resume: Integrated web APIs into apps
  evidence: https://lightcodepedia.org/components/map
- step: 5
  station: Ship
  skill: GitHub
  mine: "yes"
  you_do: version, share and review your work
  resume: Versioned and published projects on GitHub
  evidence: https://lightcodepedia.org/components/deploys
- step: 5
  station: Ship
  skill: Deployment
  mine: "no"
  you_do: put your app on a phone, one link away
  resume: Deployed a phone-ready web app
  evidence: https://lightcodepedia.org/components/ship
- step: 6
  station: Trade
  skill: Business model
  mine: "no"
  you_do: say who your app serves, what it costs and what it brings
  resume: Pitched an app with its business model
  evidence: https://lightcodepedia.org/components/business_model
- step: 6
  station: Trade
  skill: Responsible, frugal AI
  mine: "no"
  you_do: weigh what AI costs — money, energy, data — against what it brings
  resume: Chose when AI was worth it, and kept a human in charge
  evidence: https://lightcodepedia.org/components/agent
```
{: .dataset #skills format="yaml" }

[My résumé from the future](#)
{: .datagrid source="skills" #resume_grid editable="true" columns="mine, station, skill" }

[The skill, and its evidence](#)
{: .form master="resume_grid" #skill_card fields="skill, you_do, resume, evidence" }

```sql
SELECT station, step, SUM(CASE WHEN mine = 'yes' THEN 1 ELSE 0 END) AS skills
FROM skills GROUP BY station, step ORDER BY step
```
{: .query source="skills" #by_station }

[Skills on my résumé, station by station](#)
{: .chart source="by_station" #resume_chart type="bar" x="station" y="skills" height="220" title="Skills on my résumé, station by station" }

```gherkin
Feature: My résumé covers the whole journey
  Scenario: Every station has a skill on my résumé
    Given my résumé from the future
    :::python
    self.skills: Dataset = self.page.skills
    :::
    Then every station has at least one skill marked mine
    :::python
    stations: list = self.skills.values("station")
    mine: list = self.skills.values("mine")
    covered: set = {s for s, m in zip(stations, mine) if m.strip().lower() == "yes"}
    missing: list = [s for s in dict.fromkeys(stations) if s not in covered]
    assert not missing, "no skill yet at: " + ", ".join(missing)
    :::
```
{: .feature #resume_proof visible="true" status="passing" celebration="true" }

Press ▶. Red until a skill at **Trade** says `yes`. A red check is a step,
not a verdict: it tells you what to build next.

Everything above is text: the skills, the grid, the chart, the check. The
gear opens it. Building pages like this one is what the course teaches.

## 🧭 The journey {#journey}

Discover → Design → Prove → Build → Ship → Trade. The skills arrive station
by station, and every app you ship starts the next turn.

```
Discover: find a real person's problem worth solving
Design: shape it into screens, data and a model you can hold
Prove: write what it must do as checks that go from red to green
Build: assemble reusable parts, like bricks, with AI agents at your side
Ship: put it on a phone, in someone's hands
Trade: show it, swap it, and learn from what others built
```
{: .build_loop height="400" #journey_ring }

Under the hood, in that order: **components first, data next, syntax last.**

## 🎮 Try a real app — two minutes {#try}

No account, no key, nothing to install. Change one number in a running app
and watch the page prove itself.

[🎮 Join the game →](/courses/build_ai/start)
{: .button #join_btn }

## 🌱 How you learn {#learn}

```
### 🧡 Start from what you care about
Your first app is about something you already know and care about.
No coding experience needed. Weekly effort is.

### 🔴 A red check is a step
Mistakes are part of the work. Each check tells you what is missing,
and turns green when you have built it.

### 🤝 Guided, and in control
Doc walks you through every page. Specialized AI agents help you build.
You review what they produce, and you decide.

### 🗂️ A portfolio from day one
Every page you build lives in your own space, versioned on GitHub, ready
to show.

### 🧭 Your own path
Learn by building, experimenting and collaborating, at your pace, within
the course schedule.

### 🏅 A microcredential
Meet the course's requirements and earn the BUILD-AI microcredential.

[The BUILD-AI microcredential badge: Building AI App Builders, UWM School of Information Studies](/assets/badges/build-ai.png)
{: .embed image="true" width="120" #badge }
```
{: .blocks cols="3" #how }

## 🚀 Join us. Become a builder. {#join}

**INFOST 491 — BUILD-AI**, 3 credits, Spring 2027. In person: Thursdays,
1–2:15 p.m., NWQD 2830, class #47470. Online asynchronous: class #47471.
Junior standing or above, or eligible special student status. Listed as
*Advanced Topics in Information Science & Technology*.

```
### 🎟️ Enroll
Register for class #47470 or #47471.

[🎟️ How to enroll →](https://uwm.edu/registrar/enrollment/)
{: .button }

### ✉️ Questions
Write to us before you register.

[✉️ build-ai@uwm.edu](mailto:build-ai@uwm.edu)
{: .button }
```
{: .blocks cols="2" #doors }

```yaml
bot: doc
face:
  zoom: 1.2
script:
  - say: "Hi, I'm Doc. This is BUILD-AI for Spring 2027. Press me to pause."
  - at: facts
    say: "INFOST 491, three credits. In person on Thursdays, or online. Junior standing or above."
  - at: resume
    say: "Imagine your résumé from the future. Here, you build it."
  - at: resume_grid
    do: read
    say: "Twelve skills, six stations. Tap a row to see the skill and its evidence. Type yes in the mine column to add it."
  - at: resume_chart
    say: "The chart reads the same data. Change a row, and it follows."
  - at: resume_proof
    say: "Press play. Red means a station is still empty. That is a step, not a verdict."
  - at: resume_grid
    do: xray
    say: "All of this is text. The gear opens it. Building pages like this is what you learn."
    pause: 2
  - at: journey_ring
    say: "Discover. Design. Prove. Build. Ship. Trade. Then around again."
    pause: 1
  - at: how
    say: "Start with what you care about. Build every week. I will be there on every page."
  - at: join
    say: "Class 47470 in person, or 47471 online. See you in the spring."
stories: {}
```
{: .avatar #guide dock="true" size="115" }
