Feature: Component gallery behaviors

  Background:
    Given I have a clean browser page

  Scenario: Selecting a grid row fills the bound form
    When I navigate to "/components/form"
    And I wait for the page to be interactive
    And I click the grid row containing "Wanda"
    Then a form titled "Wanda" is visible

  Scenario: Footnotes inside a fenced component block render
    # kramdown never looks inside a fence, so [^x] refs written in a .block
    # stayed raw AND their page-level definitions were dropped as unreferenced
    # (three of four footnotes vanished from the Build-AI cover). The client
    # pipeline now runs the same footnote pass the runner does, so a block
    # carries its own footnotes — refs and defs together, inside the fence.
    When I navigate to "/courses/build_ai/"
    And I wait for the page to be interactive
    Then every footnote on the page resolves

  Scenario: Accordion sections open on click
    When I navigate to "/components/accordion"
    And I wait for the page to be interactive
    And I open the first accordion section
    Then the accordion section body has content

  Scenario: Liquid build-time includes render on the help archive
    When I navigate to "/archive/help"
    And I wait for the page to be interactive
    Then an embedded iframe from "onlineide" is present
    And an embedded iframe from "pythontutor" is present

  Scenario: A bound grid drives a bound-to detail chart
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    And I click the bound grid "monthly_grid" row containing "Feb"
    Then the detail chart bound to "monthly_grid" renders a canvas

  Scenario: A line follows a grid and carries bars, key points and series
    The desk's activity chart (Michel, 2026-09-15): a seat picked in the
    roster, its days as a line with saves as bars and key points as
    diamonds; the class chart draws every seat, the picked one in blue.

    When I navigate to "/components/chart"
    And I wait for the page to be interactive
    Then the chart "days_chart" draws 3 points, 3 bars and 2 marks, the first mark reading "bench forged"
    And the chart "crew_chart" draws 2 series with "ada" in blue
    When I click the bound grid "crew_grid" row containing "Bo"
    Then the chart "days_chart" draws 2 points, 2 bars and 2 marks, the first mark reading "first save"
    And the chart "crew_chart" draws 2 series with "bo" in blue
    And the chart "race_chart" draws 2 series, each its own colour, its legend naming "ada" and "bo"

  Scenario: ▶ play="true" — the chart opens empty, the lines draw left to right, the legend fills in their order
    Michel, 2026-12-10: "a play button in the line chart (knob play=true) so that the lines are drawn
    from left to right and the legend appears in the order of those lines. So at start, the chart is
    empty and invites to play".
    When I navigate to "/components/chart"
    And I wait for the page to be interactive
    Then the chart "played_chart" is empty, its legend hidden, and invites to ▶ Play
    And the chart "played_chart" plays for 6 seconds, as its play="6" says
    When I press ▶ Play on the chart "played_chart"
    Then halfway, the chart "played_chart" shows "ada" in its legend and not yet "bo"
    And the chart "played_chart" ends whole, its legend "ada" then "bo", with ↺ to play again

  Scenario: A line chart tells a journey — the valley before the summit, chips below, hints on every part
    Michel, 2026-11-09, on the desk's learning journey: "catch the green/red story a bit like
    in the snapshot, so we can see how the red was productive"; "use chips … one tool per
    line, so 3 tools will be visible"; "tooltips to explain axis, scales and different parts
    of the chart specifically, not globally". dips= dives the line to minus the setbacks
    before a point, the bottom band is chips one per line, hints= speak on hover.

    When I navigate to "/components/chart"
    And I wait for the page to be interactive
    Then the chart "car_journey_chart" draws the beads "✗ ? ✓ ✗" before "2 finance"
    And the chart "car_journey_chart" is titled "🚗 🔍 Researching and after"
    And the chart "car_journey_chart" shows the chips "dealer, bank, phone" under "2 finance"
    And the chart "car_journey_chart" explains its "y" axis with "above the line it went well"
    And the chart "car_journey_chart" explains its "bars" axis with "minutes spent"

  Scenario: The markdown pad renders a live preview
    When I navigate to "/components/text"
    And I wait for the page to be interactive
    Then the markdown pad shows an editor and a rendered preview

  Scenario: The pad has its own page, with a live pad and its proof
    When I navigate to "/components/mdpad"
    And I wait for the page to be interactive
    Then the markdown pad shows an editor and a rendered preview
    When I run the feature "pad_proof"
    Then the feature "pad_proof" is green

  Scenario: The database page lists the door's capabilities and invites a conversation, with no key
    Michel, 2026-10-19: "Don't share keys or specific providers nor a full
    working example, but list potential capabilities. Say this is an
    advanced enterprise grade feature and invite people to contact us."

    When I navigate to "/components/database"
    And I wait for the page to be interactive
    Then the page says "enterprise-grade" and "Talk to us"
    And the page names no key and no provider

  Scenario: The custom-class example shows a live Python editor
    When I navigate to "/components/examples/custom-class"
    And I wait for the page to be interactive
    Then a live Python editor is visible

  Scenario: A query aggregates a dataset into a bound grid
    When I navigate to "/components/query"
    And I wait for the page to be interactive
    Then the "by_breed" bound grid shows at least 3 rows

  Scenario: A query names the source it is waiting for, instead of answering from half its inputs
    Michel, 2026-09-16, Module 00 in Canvas: "12 dog(s) still invisible" —
    every dog, because the campuses list had not arrived when the report
    ran. A missing source is now a wait, not an empty table.

    When I navigate to "/components/query"
    And I wait for the page to be interactive
    Then the query "ghost_q" says it is waiting for "ghost"
    And the grid "ghost_grid" shows its author's empty message

  Scenario: A green says what it stands on
    When I navigate to "/components/feature"
    And I wait for the page to be interactive
    And I run the feature "notes_ready"
    Then the feature "notes_ready" is green, based on saved data

  Scenario: An editable query is a live SQL editor feeding a grid
    When I navigate to "/components/query"
    And I wait for the page to be interactive
    Then a live SQL editor is visible
    And the "live_q" bound grid shows at least 3 rows

  Scenario: Inline IAL colour classes tint text
    When I navigate to "/components/text"
    And I wait for the page to be interactive
    Then a red coloured word is rendered

  Scenario: Colour classes also work in the mdpad live preview
    When I navigate to "/components/text"
    And I wait for the page to be interactive
    Then the mdpad preview shows a red word
    And the mdpad italic text is not coloured

  # decorations="true": the preview is the page, not only the text — a
  # decorated fence becomes the live component, and follows the typing
  Scenario: A decorated mdpad preview renders components and follows typing
    When I navigate to "/components/mdpad"
    And I wait for the page to be interactive
    Then the decorated mdpad shows a live "lc-pitch"
    And the decorated mdpad shows a live "lc-cards"
    When I delete the cards decoration in the decorated mdpad
    Then the decorated mdpad no longer shows a live "lc-cards"
    And the decorated mdpad still shows a live "lc-pitch"

  # the whole library, not two hand-picked parts: each component's own
  # example, typed into the pad, must come alive (avatar and dataset have no
  # face in a preview, by design)
  Scenario: Every library component is a decoration the mdpad previews
    When I navigate to "/components/mdpad"
    And I wait for the page to be interactive
    And I type every library component into the decorated mdpad
    Then every one of them comes alive in the preview

  # The lab and every fork serve under /<repo>/, where a component that injects
  # a root-absolute path ("/assets/lab.jpg") 404s unless the scan pipeline heals
  # it. The suite serves at a domain root, so this drives the real pipeline with
  # a project base forced on. Guards the block/runner base-path regression.
  Scenario: A scanned component's root-absolute media heals under a project base
    When I navigate to "/components/block"
    And I wait for the page to be interactive
    Then a scanned subtree's root-absolute image resolves under the base path

  # End-to-end counterpart: under the base-path harness (BASE_URL .../lightcodelab)
  # the block's injected image must actually download — an unhealed /assets path
  # 404s and this fails. At a domain root it passes trivially (nothing to heal).
  Scenario: The block component's injected image actually loads
    When I navigate to "/components/block"
    And I wait for the page to be interactive
    Then the block component's image is loaded, not broken

  # The lab repo is private, so the GitHub Contents API 404s for anonymous
  # visitors. The gallery must enumerate from the build-time manifest
  # (assets/pages_index.json) with no API call — guards the .folder private-repo
  # regression (the red "HTTP 404" the API path produced on the lab).
  Scenario: The component gallery lists cards without the GitHub API
    When I navigate to "/components"
    And I wait for the page to be interactive
    Then the folder gallery shows at least 20 cards
    And the folder gallery shows no error card

  # Same private-repo fix for the sibling .sitemap graph (the "Component Map").
  Scenario: The sitemap graph builds without the GitHub API
    When I navigate to "/components/sitemap"
    And I wait for the page to be interactive
    Then the sitemap graph shows at least 20 nodes
    And clicking a sitemap node opens its page

  Scenario: A table wired to a name nothing answers to says so, and stops waiting
    An unresolved source= used to wait forever: the bind promise settles on
    the dataset's arrival alone, and nothing timed it out. So the page read
    as still loading rather than as the wiring mistake it is, and the sliver
    of "loading grid…" left almost nothing to aim a thumb at.

    Given a table gives its dataset 800ms to arrive
    And the GitHub contents API serves "courses/demo/wire.md" with the document:
      """
      # Her screen

      ```csv
      campus,dogs_adopted
      Milwaukee,12
      Ozaukee,5
      ```
      {: .dataset #adoptions }

      ```csv
      ```
      {: .datagrid #wired source="ozaukee" height="160" empty="Nothing arrives here yet." }
      """
    When I navigate to "/run.html#src=gh:acme/demo-vault/courses/demo/wire.md"
    And I wait for the page to be interactive
    Then the waiting table comes to rest on "Nothing arrives here yet."
    And that message is a tappable target

  Scenario: A chart whose source names nothing stops pretending to load
    Michel, 2026-08-05: "it should not show Loading". A chart bound to a part
    that does not exist sat on "⏳ Loading…" for ever, which reads as "the page
    is slow" rather than "this wire is broken" — exactly backwards on the page
    that teaches wiring. The title paints too, so the reader can see what
    SHOULD have been here.

    Given a table gives its dataset 800ms to arrive
    And the GitHub contents API serves "courses/demo/chartwire.md" with the document:
      """
      # Her screen

      ```csv
      name,fee
      Scout,180
      ```
      {: .dataset #dogs }

      ```csv
      ```
      {: .chart #fees type="bar" x="name" y="fee" source="adoptions" height="200" title="💵 Adoption fee, dog by dog" empty="Nothing arrives here yet." }
      """
    When I navigate to "/run.html#src=gh:acme/demo-vault/courses/demo/chartwire.md"
    And I wait for the page to be interactive
    Then the waiting chart comes to rest on "Nothing arrives here yet."
    And the waiting chart still shows its title

  Scenario: A chart whose source is empty keeps its box and its gear
    Michel, 2026-09-28: "the fees chart has no gear anymore in x-ray mode…
    the bug arrives only if the source of the chart is empty". A learner
    cleared the name in the ⚙️ and kept: source="" fell between the two
    upgraders — not bound (no name), not inline (the knob exists) — so the
    fence drew nothing and the gear, the one way back, went with it.

    Given the GitHub contents API serves "courses/demo/chartblank.md" with the document:
      """
      # Her screen

      ```csv
      name,fee
      Scout,180
      ```
      {: .dataset #dogs }

      ```csv
      ```
      {: .chart #fees type="bar" x="name" y="fee" source="" height="200" title="💵 Adoption fee, dog by dog" }
      """
    When I navigate to "/run.html?xray=1#src=gh:acme/demo-vault/courses/demo/chartblank.md"
    And I wait for the page to be interactive
    Then the waiting chart comes to rest on "names no source"
    And the waiting chart still shows its title
    And the chart "fees" offers its gear under the x-ray

  Scenario: A chart whose source does resolve draws, title and all
    Given the GitHub contents API serves "courses/demo/chartok.md" with the document:
      """
      # Her screen

      ```csv
      name,fee
      Scout,180
      Biscuit,150
      ```
      {: .dataset #dogs }

      ```csv
      ```
      {: .chart #fees type="bar" x="name" y="fee" source="dogs" height="200" title="💵 Adoption fee, dog by dog" empty="Nothing arrives here yet." }
      """
    When I navigate to "/run.html#src=gh:acme/demo-vault/courses/demo/chartok.md"
    And I wait for the page to be interactive
    Then the chart "fees" has drawn its bars
    And the waiting chart still shows its title

  Scenario: A page wears its own tags beside its title
    # The tags were on the folder card only, so a reader standing ON the page
    # saw nothing. They now ride inside the h1 — decoration, not a new line.
    When I navigate to "/components/build_loop"
    And I wait for the page to be interactive
    Then the page title shows the tags "learn, media, lifecycle"
    And the tags sit inside the page title

  Scenario: A page with no tagged feature keeps a bare title
    When I navigate to "/components/examples/chart_datagrid"
    And I wait for the page to be interactive
    Then the page title shows no tags

  Scenario: A QR can carry the page you are on
    Present mode's share button encodes location.href; here="true" gives a
    fenced .qr the same thing, so a page hands out its own address without
    anyone typing a URL (Michel, 2026-08-12).

    When I navigate to "/components/qr"
    And I wait for the page to be interactive
    Then a QR on the page encodes this page's address

  Scenario: An image embed can be a round portrait
    A face on a cover is a portrait, not a poster (Michel, 2026-08-12), and
    a page may not carry CSS of its own — so the roundness is a knob.

    When I navigate to "/components/embed_page"
    And I wait for the page to be interactive
    Then a round image embed is on the page

  Scenario: An inline chart never claims it drew nothing
    The bound chart draws SVG, so a proof counts its rects. An inline chart
    draws the same bars into a canvas — and reported zero, which failed a
    page's own check on a chart everyone could see (Michel, 2026-08-13).

    Given the GitHub contents API serves "courses/demo/mod/cost.md" with the document:
      """
      # Cost

      ```csv
      way,energy
      A rule you wrote,1
      An old prediction,2
      An AI answer,30
      ```
      {: .chart #energy_chart type="bar" x="way" y="energy" height="240" }
      """
    When I navigate to "/run.html#src=gh:acme/demo-vault/courses/demo/mod/cost.md"
    And I wait for the page to be interactive
    Then the chart "energy_chart" reports 3 bars

  Scenario: On paper a page is a document, not a screenshot of an app
    A printed page carries the prose and the evidence; nothing you could
    press belongs on it, and nothing may be folded away — a closed accordion
    prints as a hole (Michel, 2026-08-13: "export all the public pages of a
    module as pdf files").

    Given I have a clean browser page
    When I navigate to "/components/accordion"
    And I wait for the page to be interactive
    And the page is shown as it would print
    Then no button is offered on paper
    And every accordion is open on paper

  Scenario: Columns may be given proportions, not just a count
    Michel, 2026-08-13: "cols=2;1 should mean the first column is twice as
    large as the second". Prose beside a picture or a clip is rarely a
    fifty-fifty page.

    Given I have a clean browser page
    When I navigate to "/components/block"
    And I wait for the page to be interactive
    Then a weighted block splits its width two to one
    And a plain "cols" block still splits evenly

  Scenario: A title turns a block into an app window, and nothing else does
    Michel, 2026-09-02, reading the pitch elevator: "How come a block gets an
    app frame? Any block would have that?" No — only one carrying a title=,
    a knob documented nowhere until today. That is the whole switch: with a
    title it is a window, without one it stays a card.

    Given I have a clean browser page
    When I navigate to "/components/block"
    And I wait for the page to be interactive
    Then a titled block wears the window bar, and its title
    And an untitled block is still a plain card

  Scenario: A panel keeps the id its author gave it
    A tour that finds a panel by the words in its summary breaks the day the
    wording changes. `{: .accordion #author }` is an address (Michel,
    2026-08-13: "you can define ids and use them in the avatar's script").

    Given I have a clean browser page
    When I navigate to "/components/accordion"
    And I wait for the page to be interactive
    Then an accordion given an id can be opened by that id

  Scenario: A rule with a label becomes a border that says which register starts
    A page speaks in registers — the lesson, the app, the course's tools.
    A beginner cannot infer a frame nobody gave them (Michel, 2026-08-13),
    so the seam is a thematic break with a name on it: the label is the
    border, the colour only decorates.

    Given I have a clean browser page
    When I navigate to "/components/seam"
    And I wait for the page to be interactive
    Then each seam says its register out loud
    And a seam is still a rule, for a screen reader

  Scenario: A card can wear the register it belongs to
    The seam names a register out loud; tone is the same three worn quietly
    by a card, so a reader who skimmed past the line still feels the change.
    Three values and no more — an unknown word keeps the plain card
    (Michel, 2026-08-14).

    Given I have a clean browser page
    When I navigate to "/components/block"
    And I wait for the page to be interactive
    Then each tone reaches its own cards
    And an unknown tone leaves the card plain

  Scenario: input() asks in the console, and a loop asks as often as it needs
    MicroPython runs on the page's own thread, so a real input() would wait
    for a stdin the browser does not have and freeze the tab (measured,
    2026-09-01). So a pass runs to the first unanswered question and stops;
    the reader answers in the console; the script runs again from the top
    with that answer in hand. The queue is keyed by CALL ORDER — which is
    why a while-loop needs nothing special (Michel, 2026-09-02).

    When I navigate to "/components/run"
    And I wait for the page to be interactive
    And I run a program that adds numbers until a blank line
    And I answer "3", then "4", then nothing
    Then the console shows the whole conversation, ending in "total: 7"

  Scenario: Every page runs the same Python, at one fixed version
    The pages asked their CDN for the latest MicroPython: a release could
    change a learner's page overnight, nothing published (Michel, 2026-12-26:
    "go fix the MicroPython version"). The version is one line of the site's
    settings now; moving it is a decision, tested then published.

    When I navigate to "/components/run"
    And I wait for the page to be interactive
    Then every MicroPython the page names is the same fixed version

  Scenario: Two prints are two lines
    The build hands stdout one LINE at a time, without its newline, so two
    prints arrived as "ab" and expected="0\n1\n2" — which this component's
    own page teaches — could never match.

    When I navigate to "/components/run"
    And I wait for the page to be interactive
    And I run a program that prints two lines
    Then the console shows them on two lines

  Scenario: A verb's docstring is its tooltip
    A button says what it does on hover — the docstring's first line, read
    off the model's own source, then the gate. The desk's four verbs lean
    on it to say what each reads and writes (Michel, 2026-09-04).

    When I navigate to "/components/examples/model"
    And I wait for the page to be interactive
    Then the "eat" verb on the "lucky_widget" inspector explains "Reads the bowl. Writes weight — and the mood turns fed. · → fed"
    And the "bark" verb on the "lucky_widget" inspector explains "Reads nothing. Writes last_said and adopted — and celebrates. · needs: fed"

  Scenario: A verb that prints shows it in the inspector's console
    Michel, 2026-10-12, on the Pets activity: "I see nothing when I click
    on come … I would expect a console, like the one the code editor has"
    — and the card's head as a type hint, "lucky: Pet". The console echoes
    the call, then its prints.

    When I navigate to "/components/examples/model"
    And I wait for the page to be interactive
    And I press "eat" on the "lucky_widget" inspector
    And I press "bark" on the "lucky_widget" inspector
    Then the "lucky_widget" inspector's console shows ">>> lucky.bark()"
    And the "lucky_widget" inspector's console shows "Woof!"
    And the "lucky_widget" inspector's first card is headed "lucky: Dog"

  Scenario: names="code" shows the names as the class writes them
    Michel, 2026-10-12: "should we display the attribute and methods
    names non capitalized to keep it closer to the code? … a knob for
    this option". Default stays capitalized; the Pet example wears it.

    When I navigate to "/components/examples/model"
    And I wait for the page to be interactive
    Then the "pet_widget" inspector's first card shows "bestie"
    And the "play" verb on the "pet_widget" inspector reads "play()"
    And the "eat" verb on the "lucky_widget" inspector reads "Eat"

  Scenario: A terminal animation plays back, frame by frame
    Michel, 2026-10-19, on the pet race: "Hope to show the animation of
    pets getting closer to the finish line" — his loop sleeps and clears
    the terminal. The run leaves frame marks; the console plays them back;
    the last screen stays.

    When I navigate to "/components/run"
    And I wait for the page to be interactive
    And I click Run in the "countdown" editor
    Then the "countdown" console shows "🏁-----🐶" while it plays
    And the "countdown" console ends on "🏁🐶" without "🏁-----🐶"

  Scenario: The folder page's recap example folds a built folder into facts
    The recap view also runs on a built site (manifest road, no key): the
    component page's own example lists the examples folder.

    When I navigate to "/components/folder"
    And I wait for the page to be interactive
    Then the recap head reads "pages done"
    And the recap lists at least 3 pages

  Scenario: A behaviour can celebrate on its own card
    self.confetti() inside a model's method bursts on the inspector card
    that shows the object — page Python, no js in the page (Michel,
    2026-09-07: the cup says Congrats! with confetti).

    When I navigate to "/components/examples/model"
    And I wait for the page to be interactive
    And I press "eat" on the "lucky_widget" inspector
    And I press "bark" on the "lucky_widget" inspector
    Then the "lucky_widget" inspector bursts with confetti

  Scenario: The account menu hands out this page as a QR code, in any mode
    Present mode had a share button (Q); the same QR is wanted from the
    account menu on any page, any mode (Michel, 2026-09-07). One overlay,
    two doors.

    Given I have a clean browser page
    And I am signed in with my face already cached
    When I navigate to "/components/qr"
    And I wait for the page to be interactive
    And I choose "QR code of this page" in my account menu
    Then the share overlay shows this page's address
    When I press "Escape"
    Then the share overlay is closed

  Scenario: An accordion header wears the fold cue
    A bar with no marker reads as a title, not a door: who could guess
    "Markdown, in one page" unfolds? (Michel, 2026-09-07). Every header
    wears ▶, blue and at text size (Michel, 2026-10-29: "make the arrow more
    visible to show there is something folded there" — a learner missed a
    quiz under one), and the same triangle turned down once open.

    When I navigate to "/components/accordion"
    And I wait for the page to be interactive
    Then the closed accordion headers wear "▶"
    And the fold cue is blue, at text size, and not turned
    When I open the first accordion section
    Then the open accordion header wears "▶"
    And the fold cue is turned down

  Scenario: A grid prints UTC stamps on the reader's clock, UTC on hover
    The memory, the seat files and GitHub keep ISO-Z; a teacher in
    Milwaukee read 01:43Z as the middle of the night (Michel, 2026-09-09).
    The data stays UTC; the printing is local, one hover from the raw.

    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    Then the grid "joins_grid" prints the stamp "2026-09-09T01:43:04Z" on the reader's clock, UTC on hover

  Scenario: A stamp with a zone offset prints on the reader's clock too
    GitHub dates an invitation with an offset, not Z; the desk showed
    Wassim's raw beside everyone else's "Sep 4 at 1:05 PM" (2026-09-15).

    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    Then the grid "joins_grid" prints the offset stamp as UTC "2026-09-11T16:56:32.000Z" on the reader's clock

  Scenario: A grid opens in the order its sort= names
    A roster is read by last name, a work table by module (Michel,
    2026-09-11): the table opens sorted, words compared as a reader would;
    a header click still re-sorts.

    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    Then the grid "joins_grid" lists "who" as "ada | Mike | wassim | zara"

  Scenario: 🔎 filters a long grid like a spreadsheet, quiet until asked, cleared in one tap
    Michel, 2026-12-02: "is there a generic way to filter interactively a grid? You know, like
    in excel? without too much noise when we don't need that?"
    When I navigate to "/components/datagrid"
    And I wait for the page to be interactive
    Then the grid "midwest_grid" shows 12 rows and a faint 🔎
    When on the grid "midwest_grid" I filter "people" with ">500"
    Then the grid "midwest_grid" shows 5 rows
    When on the grid "midwest_grid" I filter "state" with "wi"
    Then the grid "midwest_grid" shows 1 rows
    When I tap 🔎 on the grid "midwest_grid"
    Then the grid "midwest_grid" shows 12 rows and a faint 🔎

  Scenario: ▮ databars — the biggest number wears the longest bar, a negative one a red bar, the values still read
    Michel, 2026-12-10: "a generic databar inside numeric datagrid cells to visually show
    Jessey's the best in the trader's grid"; then "make that generic, but configurable":
    databars="true" bars every column of numbers.
    When I navigate to "/components/datagrid"
    And I wait for the page to be interactive
    Then in the grid "bar_grid" the bar of "people" is 100 for "Detroit" and 17 for "Green Bay"
    And in the grid "bar_grid" the bar of "growth" for "Detroit" is red and its cell reads "-4"
    And in the grid "bar_grid" the picked row still shows its bars
    And in the grid "midwest_grid" no cell wears a bar
    And in the grid "bar_all_grid" the bar of "people" is 100 for "Detroit" and 17 for "Green Bay"
    And in the grid "bar_all_grid" the bar of "growth" for "Detroit" is red and its cell reads "-4"
    And in the grid "bar_all_grid" the column "city" wears no bar
    And no part of the page says a column is missing

  Scenario: ▮ in 🔎 — the reader turns a column's bars on and off, kept on this device
    Michel, 2026-12-10: "make them active … on the research header, when it's open" → "go ▮ in 🔎".
    When I navigate to "/components/datagrid"
    And I wait for the page to be interactive
    Then in the grid "midwest_grid" no cell wears a bar
    When I tap 🔎 on the grid "midwest_grid"
    Then on the grid "midwest_grid" the column "people" offers ▮ and "state" does not
    When on the grid "midwest_grid" I tap ▮ under "people"
    Then in the grid "midwest_grid" the column "people" wears bars, and "city" none
    When I reload the page
    And I wait for the page to be interactive
    Then in the grid "midwest_grid" the column "people" wears bars, and "city" none
    When I tap 🔎 on the grid "midwest_grid"
    And on the grid "midwest_grid" I tap ▮ under "people"
    Then in the grid "midwest_grid" no cell wears a bar

  Scenario: 🔎 offers a column's choices as a pick list, and typing still works
    Michel, 2026-12-03: "if the attribute/column is an enum or state, or object, it should
    propose a picklist, etc … even if a text based expression is also already possible".
    When I navigate to "/components/datagrid"
    And I wait for the page to be interactive
    And on the grid "midwest_grid" I filter "people" with ">500"
    Then on the grid "midwest_grid" the filter of "state" offers "=IL, =IN, =MI, =MN, =OH, =WI"
    And on the grid "midwest_grid" the filter of "people" offers nothing
    When on the grid "midwest_grid" I filter "state" with "=IL"
    Then the grid "midwest_grid" shows 1 rows

  Scenario: ☷ a class grid shows its card on demand, under itself, following the picked row
    Michel, 2026-12-06: "I would start with a simple card (master/detail) under the grid" → "go card".
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    Then the grid "tickets_bare" wears ☷ and the grid "tickets_grid" does not
    When I tap ☷ on the grid "tickets_bare"
    And I pick the row "Invoice copy" in the grid "tickets_bare"
    Then the card under "tickets_bare" shows "Invoice copy"
    When I tap ☷ on the grid "tickets_bare"
    Then no card stands under "tickets_bare"

  Scenario: ☷ held offers below, beside and behind — beside stands side by side, behind is a tab, and a tap keeps the last one
    Michel, 2026-12-07: "the button who creates a form, if pressed long, should offer 3 options:
    below, beside and behind" — the three words of the page's own layout=; then "when the form is
    beside the grid, the form needs a handler to resize at its left border, as it should always
    work for beside components".
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    And I pick the row "Invoice copy" in the grid "tickets_bare"
    Then ☷ on the grid "tickets_bare" says "the picked row's card, under the grid — hold: below, beside or behind"
    When I hold ☷ on the grid "tickets_bare"
    Then the pick list offers "below · beside · behind"
    When I choose "beside" in the pick list
    Then the card stands beside "tickets_bare", top to top, and shows "Invoice copy"
    When I drag the grip at the card's left border of "tickets_bare" 120 px to the right
    Then the grid "tickets_bare" is wider than its card
    When I hold ☷ on the grid "tickets_bare"
    And I choose "behind" in the pick list
    Then the card stands behind "tickets_bare", as a tab
    When I open the tab "card" behind "tickets_bare"
    Then the card under "tickets_bare" shows "Invoice copy"
    When I open the tab "the tickets, bare" behind "tickets_bare"
    And I tap ☷ on the grid "tickets_bare"
    Then no card stands under "tickets_bare"
    When I tap ☷ on the grid "tickets_bare"
    Then the card stands behind "tickets_bare", as a tab

  Scenario: 📏 a Rule between fields narrows the pick list, refuses a breaking edit and has its floor on the diagram
    Michel, 2026-12-06: "rules = Rule('...') so that it can be detected/scanned" → "go rule";
    "for the rule, make a separate layer (vs attr and methods) with name only and make the details visible just on hover".
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    Then the class "Meeting" publishes the rule "at_the_firm" over "contact, firm"
    When I open the "contact" pick of the meeting "Follow-up" in "meetings_grid"
    Then the pick offers "Ana, Ben" and not "Cleo"
    When the meeting "Kickoff" is given the contact "Cleo"
    Then the meeting "Kickoff" keeps the contact "Ana"
    And the page refuses it with "⛔ a meeting's contact works at the meeting's firm"
    And the diagram of "Meeting" draws "📏 at the firm" with "contact.firm == firm" on hover
    And the diagram of "Meeting" draws its enum legend "🔽"

  Scenario: ▥ a grid as columns — a card moves by its transition, by drag, by value, and glides; the corner switches the view
    Michel, 2026-12-06: "a new potential view for a grid: 'as columns', based on a given state or enum … options to move
    them (methods, drag and drop, or small icon to push to next or prev...). A bit like in Trello" → "go columns, with the
    corner toggle, and maybe some animation during movements".
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    Then the grid "families_cols" shows the columns "asked, met, home" holding "Nguyen | Diallo | Alvarez"
    And the card "Nguyen" in "families_cols" offers › to "met" and no ‹
    When I press › on the card "Nguyen" in "families_cols"
    Then the card "Nguyen" glides into "met"
    When I start dragging the card "Diallo" in "families_cols"
    Then only the column "home" lights up
    When I drop it on the column "home"
    Then the grid "families_cols" shows the columns "asked, met, home" holding " | Nguyen | Alvarez, Diallo"
    When I show "tickets_grid" as "Columns"
    Then the grid "tickets_grid" shows a column per channel, "—" first
    When I press › on the first card of the column "email" in "tickets_grid"
    Then the tickets list keeps "call" for that ticket
    When I show "tickets_grid" as "Rows"
    Then the grid "tickets_grid" shows rows again

  Scenario: ▥ empty columns fold to thin strips — hover, focus or a dragged card opens one, a card landing unfolds it
    Michel, 2026-12-22: "[multiple] empty columns could be folded by defaut and unfolded on hovering, so we can
    see data"; "Go folded columns".
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    Then in "email_cols" every empty column is a strip that still says its name, and the others are full columns
    When I hover the first folded column of "email_cols"
    Then that column is as wide as the others, and folds again when I leave
    When I press › on the card "Nguyen" in "families_cols"
    Then in "families_cols" the column "asked" is folded and "met" is not
    When I start dragging the card "Diallo" in "families_cols"
    And the dragged card enters the column "asked" of "families_cols"
    Then in "families_cols" the column "asked" is open

  Scenario: 🕸 a grid as a graph — an arrow per pair with its count, its rows listed, the form follows
    Michel, 2026-12-24: "a new view kind to a data grid: graph, where each row can be a link between 2 nodes …
    from by to taken_by"; "We could use the elastic component map … collapse the links with their count or other
    configurable aggregate"; "Go elastic graph".
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    Then the graph "swaps_graph" has the nodes "ana, ben, cleo, dev, eli" and the arrows "ana>ben 1, ben>ana 2, cleo>ana 1, dev>ben 1, ana>cleo 1, dev>cleo 1"
    And under "swaps_graph" it says "2 with no taken by, not drawn"
    And no part of the page says a setting names no column
    When I tap the arrow "ben>ana" of "swaps_graph"
    Then "swaps_graph" lists "Pasta night, Bike repair" and the form "swap_form" shows "Pasta night"
    When I pick "Bike repair" in the list of "swaps_graph"
    Then "swaps_graph" lists "Pasta night, Bike repair" and the form "swap_form" shows "Bike repair"
    When I tap the node "ana" of "swaps_graph"
    Then "swaps_graph" lists "Morning run, Pasta night, Loops in 30 min, Bike repair, Taste testers" and the form "swap_form" shows "Bike repair"
    When I tap the node "eli" of "swaps_graph"
    Then "swaps_graph" lists "A playlist" and the form "swap_form" shows "A playlist"

  Scenario: 🕸 the reader chooses the ends and the number, and it is kept
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    And I open the views of "swaps_graph"
    And I set "measure" to "sum of price" in the views
    Then the graph "swaps_graph" has the nodes "ana, ben, cleo, dev, eli" and the arrows "ana>ben 3, ben>ana 20, cleo>ana 100, dev>ben 12, ana>cleo 10, dev>cleo 40"
    When I set "from" to "Unit" in the views
    And I press swap in the views
    And I reload the page and wait for the graph "swaps_graph"
    Then the graph "swaps_graph" has the nodes "ana, ben, cleo, dollars, energy, knowledge, minutes" and the arrows "ben>energy 3, ana>dollars 20, ben>dollars 12, ana>knowledge 100, cleo>knowledge 40, cleo>minutes 10"
    When I open the views of "swaps_graph"
    And I set "measure" to "one by one" in the views
    Then the graph "swaps_graph" draws 7 arrows
    When I show "swaps_graph" as "Rows"
    Then "swaps_graph" is a table of 9 rows

  Scenario: 🕸 nodes that are objects wear their names, arrows add up and take their rows' colour
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    Then the graph "flights_graph" has the nodes "Milwaukee, New York, Paris, Rome" and the arrows "Milwaukee>New York 120, New York>Milwaukee 90, New York>Paris 420, Paris>New York 210, Paris>Rome 130"
    And on "flights_graph" the arrows "New York>Paris" and "Paris>Rome" have two colours
    When I tap the node "Rome" of "flights_graph"
    And I open the card of the node picked in "flights_graph"
    Then a card of "Town" shows "Rome"

  Scenario: 🕸 a node is dragged, picks nothing, and stays where it is when a row lands
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    And the graph "swaps_graph" has settled
    And I drag the node "dev" of "swaps_graph"
    Then the node "dev" of "swaps_graph" followed the hand and no other row was picked
    When a swap lands from "eli" to "dev"
    Then the graph "swaps_graph" draws an arrow "eli>dev 1" and "ana" did not jump

  Scenario: 🕸 a graph with a missing end says so and shows its rows
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    And a graph grid of "swaps" is written with by="by"
    Then it says "a graph needs two columns" and is a table of 9 rows

  Scenario: ▥ a card wears its verbs as buttons and folds its details
    Michel, 2026-12-09, the Spring 2027 teaser: "a one-click + Add to my résumé", "expandable details",
    "no separate oversized form".
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    Then the card "Nguyen" in "families_acts" offers the button "🤝 Meet" and not "🏠 Adopt"
    When on the card "Nguyen" in "families_acts", I press "🤝 Meet"
    Then the card "Nguyen" in "families_acts" stands in "met" and offers the button "🏠 Adopt"
    When I unfold the details of the card "Diallo" in "families_acts"
    Then that fold reads "Since"

  Scenario: ▥ labels="false" — a card's lines and its fold say the value alone
    Michel, 2026-12-10, on the Spring 2027 board: "without attribute's name (no 'Capability' label, the value is enough)".
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    Then the cards of "families_bare" name no field, and those of "families_acts" still do
    When I unfold the details of the card "Diallo" in "families_bare"
    Then that fold does not read "Since"

  Scenario: ▥ stack="true" — the columns as rows, the first on top; indent= steps them in or out: a staircase, a funnel, a Christmas tree
    Michel, 2026-12-22, on the AERS board: "looks like a funnel, but maybe we could switch it so attraction is on top";
    "go rows with indent left, and/or right to cover both cases"; "go numbers", a negative one makes the tree.
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    Then the columns of "families_cols" stand side by side
    And the columns of "moments_funnel" stack as rows, each stepping "in" on the left and "in" on the right
    And the columns of "moments_tree" stack as rows, each stepping "out" on the left and "out" on the right
    And the columns of "families_stairs" stack as rows, each stepping "in" on the left and "not" on the right
    When I start dragging the card "Poster" in "moments_funnel"
    And I drop it on the column "engage"
    Then the card "Poster" in "moments_funnel" stands in the column "engage"
    When I press ↓ on the card "Nguyen" in "families_stairs"
    Then the card "Nguyen" in "families_stairs" stands in the column "met"

  Scenario: ▥ stacked rows on a phone fit the screen, with nothing to scroll sideways
    Given the screen is a phone held upright
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    Then the columns of "moments_funnel" stack as rows, each stepping "in" on the left and "in" on the right
    And the rows of "moments_funnel" fit their board

  Scenario: ▦ by= two fields — a crossref: references as heads, a rating as a mark, an empty cell shown; the reader chooses the rows
    Michel, 2026-12-22: "a matrix view (as an extension of the columns view), where the dimensions can also be
    choosen dynamically"; "go matrix … criterion x company = rating".
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    Then the crossref "rooms_crossref" reads "Cosy, Holds 40, Costs nothing" across and "Old gym, Library, Corner café" down
    And in "rooms_crossref" the cell "Old gym" × "Cosy" says "1", and "Corner café" × "Costs nothing" is empty
    When I tap the mark "Old gym" × "Cosy" in "rooms_crossref" and open its card
    Then that card says "it echoes"
    When I open the views of "rooms_crossref"
    And I press swap in the views
    Then the crossref "rooms_crossref" reads "Old gym, Library, Corner café" across and "Cosy, Holds 40, Costs nothing" down
    And no part of the page says a setting names no column
    When I show "tickets_grid" as "Crossref"
    And I set "rows" to "Priority" in the views
    Then the grid "tickets_grid" is a crossref
    When I show "tickets_grid" as "Columns"
    Then the grid "tickets_grid" is no crossref
    When I drag the first ticket of "tickets_crossref" to another priority and another channel
    Then that ticket keeps both

  Scenario: ▦ a crossref on a phone scrolls sideways inside its own box, the rows' names in sight
    Given the screen is a phone held upright
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    Then the crossref "tickets_crossref" scrolls in its box, its row names staying in sight

  Scenario Outline: 📱 On a phone a page never scrolls sideways: a long word breaks, a short one stays whole
    Michel, 2026-12-25, on the dataset page's table of settings: "go phone fix".
    Given the screen is a phone held upright
    When I navigate to "/<page>"
    And I wait for the page to be interactive
    Then the page is no wider than the screen, and no word of code of 8 letters or fewer is cut in its tables

    Examples:
      | page                      |
      | components/dataset        |
      | components/feature        |
      | components/agent          |
      | components/business_model |
      | components/diagram        |
      | author                    |

  Scenario: ▥ a grid with several enums or states lets the reader choose which one the columns stand on
    Michel, 2026-12-06: "when a grid has multiple states and enums, a long press/tap on that button should offer
    to choose between which. Example: Touches".
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    And I show "tickets_grid" as "Columns"
    Then the views offer "Channel, Priority" for "by"
    When I set "by" to "Priority" in the views
    Then the grid "tickets_grid" shows the columns "—, ⚪ 1, 🟡 3, 🔥 5" by their labels
    And every card of the grid "tickets_grid" wears its channel as a chip, not as a line
    When I show "tickets_grid" as "Rows"
    Then the grid "tickets_grid" shows rows again
    When I show "family_grid" as "Columns"
    And I show "family_grid" as "Rows"
    Then the views stay open, a little see-through, on "Rows"
    When I show "family_grid" as "Form"
    Then the views stay open, a little see-through, on "Form"
    When I press Escape in the views
    And I show "family_grid" as "Rows"
    Then the reader's views are forgotten

  Scenario: 👁 one button offers the views a grid can take, and a check reads the same rows in each
    Michel, 2026-12-24: "grid, columns, matrix and graph are alternative views. A single discrete button should be
    able to offer the switch by default … The graph has no default pair of columns but can let the end user select
    them"; "Go view button".
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    Then the views of "tickets_grid" are "Rows, Form, Columns, Crossref, Graph, Chart"
    And the views of "tickets_two" are "Rows, Columns"
    And the grid "tickets_locked" has no view button
    And in every view of "tickets_grid" a check reads the same count, heads and rows
    When I press Escape in the views
    When I pick the row 2 of "tickets_grid"
    And I show "tickets_grid" as "Columns"
    Then the row picked in "tickets_grid" is still the second

  Scenario: 🕸 a list with no pair of its own asks for both ends, the likely ones first, then remembers
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    And a plain grid of "swaps" stands on the page
    And I show "plain_swaps" as "Graph"
    Then the views offer "By, Taken By, Unit" for "from" and "plain_swaps" is still a table
    When I set "from" to "By" in the views
    And I set "to" to "Taken By" in the views
    Then the graph "plain_swaps" has the nodes "ana, ben, cleo, dev, eli" and the arrows "ana>ben 1, ben>ana 2, cleo>ana 1, dev>ben 1, ana>cleo 1, dev>cleo 1"
    When I press Escape in the views
    And I show "plain_swaps" as "Rows"
    And I show "plain_swaps" as "Graph"
    Then the graph "plain_swaps" draws 6 arrows

  Scenario: 📊 a grid as a chart — it counts or adds up by itself, a tap on a bar lists its rows
    Michel, 2026-12-24: "How about a new dynamic vue: chart?", "Go".
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    Then the chart "swaps_chart" says "dollars 3, minutes 3, knowledge 2, energy 1"
    And the chart "flights_chart" says "on time 750, late 220"
    When I tap the bar "dollars" of "swaps_chart"
    Then under "swaps_chart" stand the rows "Pasta night, Bike repair, A logo sketch"
    When I open the views of "swaps_chart"
    And I set "bar" to "Day" in the views
    Then the chart "swaps_chart" says "Dec 1 1, Dec 2 2, Dec 3 0, Dec 4 1, Dec 5 1, Dec 6 0, Dec 7 1, Dec 8 2, Dec 9 1"
    And "swaps_chart" is drawn as a line
    When I set "measure" to "sum of price" in the views
    Then the chart "swaps_chart" says "Dec 1 3, Dec 2 108, Dec 3 0, Dec 4 12, Dec 5 12, Dec 6 0, Dec 7 10, Dec 8 55, Dec 9 5"

  Scenario: 🗺️ a grid as a map — a pin per place; the pin picks the row, the row lights the pin
    Michel, 2026-12-26: "a new view for the datagrids > maps, when gps coordinates are available" → "go map view".
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    Then the map of "ballparks_map" has the pins "Fenway Park, Wrigley Field, Dodger Stadium, Camden Yards, T-Mobile Park, American Family Field, Citi Field"
    And every pin of "ballparks_map" stands inside its map
    And the views of "ballparks_map" are "Rows, Form, Columns, Chart, Map, Calendar"
    And a check still counts 7 rows in "ballparks_map"
    And on a phone the name of the lit pin of "ballparks_map" is not cut
    When I tap the pin "American Family Field" of "ballparks_map"
    Then under "ballparks_map" stand the rows "American Family Field"
    And the lit pin of "ballparks_map" is "American Family Field"
    When I show "ballparks_map" as "Rows"
    And I press Escape in the views
    And I pick the row 2 of "ballparks_map"
    And I show "ballparks_map" as "Map"
    Then the lit pin of "ballparks_map" is "Wrigley Field"
    When I play "ballparks_map" up to "Apr 1992"
    Then the map of "ballparks_map" has the pins "Fenway Park, Wrigley Field, Dodger Stadium, Camden Yards"
    When I stop "ballparks_map"
    Then the map of "ballparks_map" has the pins "Fenway Park, Wrigley Field, Dodger Stadium, Camden Yards, T-Mobile Park, American Family Field, Citi Field"

  Scenario: 🗺️ rows at one spot share a pin, a row with no place is counted, and no coordinates means no map
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    And a grid of stops stands on the page, two at one spot and one nowhere
    And I show "plain_stops" as "Map"
    Then "plain_stops" maps the pins "Library, Harbor" and says "3 rows in 2 places" and "1 with no place, not drawn"
    When I tap the pin "Library" of "plain_stops"
    Then under "plain_stops" stand the rows "Library, Cafe"
    And the views of "tickets_two" are "Rows, Columns"
    And "swaps_chart" does not offer "Map"

  Scenario: 🗺️ a map by a place's name — a town, a country, a reference; what is not known is said
    Michel, 2026-12-28: "make the map activable while selecting fields that represent either lat/long or places
    (towns, countries, etc)" — on the flights, whose start is a town.
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    Then the map of "pals_map" has the pins "Milwaukee | Paris, TX | Paris | São Paulo"
    And "pals_map" says "5 rows in 4 places · by city" and "1 with no place, not drawn: Hogwarts"
    When I open the views of "pals_map"
    Then the views offer "City, Country" for "map"
    When I set "map" to "Country" in the views
    Then the map of "pals_map" has the pins "USA, France, Brazil, Greece"
    When I press Escape in the views
    And I show "flights_graph" as "Map"
    Then the views offer "Start, Finish" for "map"
    And the map of "flights_graph" has the pins "Milwaukee, New York, Paris"
    And under "flights_graph" the first row says "Milwaukee"
    When I set "map" to "Finish" in the views
    Then the map of "flights_graph" has the pins "New York, Milwaukee, Paris, Rome"
    When I press Escape in the views
    And I show "flights_graph" as "Graph"
    Then the reader's views are forgotten

  Scenario: ✈️ the graph over the map — arrows from place to place, there or not as the reader likes
    Michel, 2026-12-28: "Is there a way to display the graph over the map, as an option?" → "arrows on the map, as an
    option, deactivable, since it is just another way to show both graph and map".
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    Then the map "flights_map" has the arrows "Milwaukee → New York: sum of seats 120 | New York → Milwaukee: sum of seats 90 | New York → Paris: sum of seats 420 | Paris → New York: sum of seats 210 | Paris → Rome: sum of seats 130"
    When I tap the map's arrow "New York → Paris" of "flights_map"
    Then under "flights_map" stand the rows "LC3, LC5"
    When I tap the pin "Rome" of "flights_map"
    Then under "flights_map" stand the rows "LC6"
    When I open the views of "flights_map"
    Then the views offer "Finish" for "mapto"
    When I press swap in the views
    Then the map "flights_map" has the arrow "Rome → Paris: sum of seats 130"
    When I set "mapto" to "nothing" in the views
    Then the map "flights_map" has no arrow
    And the reader's views are forgotten

  Scenario: 📅 a month and a day beside it — a row dragged to another day keeps its hour, dropped on an hour it takes it
    Michel, 2026-12-28: "more calendar views (week, 2 days, month left + day right with d&d to move events, etc)".
    Given today is "2027-03-10"
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    Then the calendar "agenda_cal" shows by the hour "Wed 10: 14:00 Demo rehearsal, 14:30 Call with Paris"
    When in "agenda_cal" I drag "Call with Paris" to the day "2027-03-16"
    Then in "agenda" the "starts" of "Call with Paris" is "2027-03-16 14:30"
    When in "agenda_cal" I drag "Demo rehearsal" and press Escape
    Then in "agenda" the "starts" of "Demo rehearsal" is "2027-03-10 14:00"
    When I open the views of "agenda_cal"
    And I set "show" to "a week, by the hour" in the views
    And I press Escape in the views
    Then the calendar "agenda_cal" shows by the hour "Mon 8: 09:00 Stand-up, 10:00 Design review | Tue 9: 08:30 Dentist | Wed 10: 14:00 Demo rehearsal | Thu 11: 11:00 Board demo | Fri 12: Report due"
    When in "agenda_cal" I drag "Report due" to "2027-03-12" at 12:00
    Then in "agenda" the "starts" of "Report due" is "2027-03-12 12:00"
    When in the calendar "agenda_cal" I press "the week after"
    Then the calendar "agenda_cal" shows by the hour "Tue 16: 14:30 Call with Paris | Thu 18: 13:00 Kickoff"
    And the reader's views are forgotten

  Scenario: 📅 a move across time zones, in a typical week, with its end — and none where nothing may be edited
    Given today is "2027-03-10"
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    And in the calendar "semester_cal" I press "Paris"
    And in "semester_cal" I drag "Demo — team A" to the day "2027-03-16"
    Then in "semester" the "due" of "Demo — team A" is "2027-03-16 11:00"
    And in "my_week_cal" nothing can be dragged
    When an editable grid of shifts stands on the page
    And in "plain_shifts" I drag "Early" to the day "4"
    Then in "shifts" the "when" of "Early" is "Fri 06:00"
    And in "shifts" the "end" of "Early" is "08:00"
    And the reader's views are forgotten

  Scenario: 📅 what the hours in sight leave out is counted above, below and beside — and the days stand under their names
    Michel, 2026-12-28, on his iPhone: "Out of sight events should be indicated as being up there or down... so the
    user won't miss them". On the same picture, the names of the days had slid off their columns.
    Given today is "2027-03-10"
    And I am on a phone with a finger
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    And I open the views of "agenda_cal"
    And I set "show" to "a week, by the hour" in the views
    And I press Escape in the views
    Then in "agenda_cal" each day stands under its name
    When the hours of "agenda_cal" are scrolled to 12:30
    Then "agenda_cal" says out of sight "▲ 2, ▲ 1, ▶ 1"
    When I tap "▲ 2" in "agenda_cal"
    Then in "agenda_cal" the row "Design review" is in sight
    And "agenda_cal" says out of sight "▲ 1, ▶ 1"
    When I tap "▶ 1" in "agenda_cal"
    Then "agenda_cal" says out of sight "▲ 1, ◀ 2"
    And the reader's views are forgotten

  Scenario: 📅 on a phone, a row held a moment follows the finger
    Given today is "2027-03-10"
    And I am on a phone with a finger
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    And in "agenda_cal" I hold "Demo rehearsal" and carry it to the day "2027-03-17"
    Then in "agenda" the "starts" of "Demo rehearsal" is "2027-03-17 14:00"

  Scenario: 🗺️ when the places cannot be read, the grid says so and stays a table
    Given the list of places cannot be reached
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    Then "pals_map" is a table and says "the list of places could not be read"

  Scenario: 📅 the calendar always says which date the rows stand on
    Michel, 2026-12-28: "add calendar as option as well, where temporal fields could be picked for time dimension".
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    And I show "ballparks_map" as "Calendar"
    Then the views offer "Opened" for "cal"
    When I press Escape in the views
    And I show "ballparks_map" as "Map"
    Then the views offer "Lat, Lng | City" for "map"
    And the reader's views are forgotten

  Scenario: 🗺️ a map that cannot be drawn leaves its rows to read
    Given the map engine cannot be reached
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    Then "ballparks_map" says the map cannot be drawn, and lists its 7 rows

  Scenario: 📅 a grid as a calendar — each row on its day, the day's rows under it, the month follows the pick
    Michel, 2026-12-27: "How about a calendar view?" → "go calendar view, with the typical week".
    Given today is "2027-03-03"
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    Then the calendar "semester_cal" shows "Mar 2027" with "10: Quiz 2 | 12: Course survey, 10:00 Demo — team A, 10:30 Demo — team B, +2 more | 22: Break starts"
    And a check still counts 13 rows in "semester_cal"
    When in the calendar "semester_cal" I press "+2 more"
    Then under "semester_cal" stand the rows "Course survey, Demo — team A, Demo — team B, Demo — team C, Demo — team D"
    When in the calendar "semester_cal" I press "the month after"
    Then the calendar "semester_cal" shows "Apr 2027" with "16: Quiz 3"
    And "semester_cal" is as tall as it was in March
    When in the calendar "semester_cal" I press "Today"
    And in the calendar "semester_cal" I press "Quiz 2"
    And I pick the row after in "semester_cal"
    Then the day picked in "semester_cal" is "Friday, Mar 12, 2027 · 5"
    When I play "semester_cal" up to "Feb 12"
    Then the calendar "semester_cal" shows "Feb 2027" with "5: Team formed | 12: Quiz 1"
    When I stop "semester_cal"
    Then the calendar "semester_cal" shows "Mar 2027" with "10: Quiz 2 | 12: Course survey, 10:00 Demo — team A, 10:30 Demo — team B, +2 more | 22: Break starts"

  Scenario: 📅 it opens on the nearest month that holds rows, and on a phone a day is dots, then its rows
    Given today is "2026-12-27"
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    Then the calendar "semester_cal" shows "Jan 2027" with "25: First day of class"
    When I am on a narrow screen
    Then the days of "semester_cal" show dots, not names
    When I tap the day "2027-01-25" of "semester_cal"
    Then under "semester_cal" stand the rows "First day of class"

  Scenario: ☷ a grid as a form — one row at a time, before and after, on a class or on a bare list
    Michel, 2026-12-27: "a form view for the datagrid (with navigation next/prev)".
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    Then the form of "ballparks_form" shows "Fenway Park", "1 of 7"
    When in "ballparks_form" I go to the row after
    Then the form of "ballparks_form" shows "Wrigley Field", "2 of 7"
    When in "ballparks_form" I go to the row before
    And in "ballparks_form" I go to the row before
    Then the form of "ballparks_form" shows "Fenway Park", "1 of 7"
    And a check still counts 7 rows in "ballparks_form"
    When a grid with no name shows a bare list as a form
    Then the form of the grid with no name shows "Before", "1 of 4"
    And going to the row after shows "Between" there

  Scenario: ▶ row after row — the show turns the form's pages, and a hand can pause it, slide it, change its pace
    Michel, 2026-12-27: "animations (play) whenever possible as interactive options (useful to tell stories)".
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    And I open the views of "ballparks_form"
    And I set "play" to "row after row" in the views
    And I play "ballparks_form" up to "2 / 7"
    Then the form of "ballparks_form" shows "Wrigley Field", "2 of 7"
    When I pause the show of "ballparks_form" and slide it to 5
    Then the form of "ballparks_form" shows "T-Mobile Park", "5 of 7"
    And the show of "ballparks_form" holds there, and its pace goes to "2×"
    When I stop "ballparks_form"
    Then the show of "ballparks_form" has put its bar away

  Scenario: 🕰 the map as it was — a year picked, and each row's own year while the rows are walked
    Michel, 2026-12-27: "the map view enhancements: walk and past...".
    Given the old maps answer with a small style
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    Then the map of "ballparks_map" is in "today", and offers "today, 1955, 1900"
    When I pick the year "1900" on the map of "ballparks_map"
    Then the map of "ballparks_map" is in "1900", and offers "today, 1955, 1900"
    When I open the views of "ballparks_map"
    And I set "play" to "row after row" in the views
    And I play "ballparks_map" up to "2 / 7"
    Then the map of "ballparks_map" is in "1914", and offers "today, 1955, 1900"
    And the lit pin of "ballparks_map" is "Wrigley Field"
    When I stop "ballparks_map"
    Then the map of "ballparks_map" is in "1900", and offers "today, 1955, 1900"

  Scenario: 🎬 the immersive walk — the whole screen, a picture and a note at each stop, a hand to lead it
    Michel, 2026-12-27: "How about flyover 3D maps? and showing events with images and notes in an emersing way?",
    "Go immersive walk".
    Given the pictures of the walk are small ones of ours
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    And I start the immersive walk of "lakefront_walk"
    Then the walk "lakefront_walk" fills the screen and tells "A tower for the water", "1874", "Michael Barera, CC BY-SA 4.0"
    And the map of "lakefront_walk" is tilted, its place not under the card
    When I press the key "ArrowRight" in the walk
    And I press the key "ArrowRight" in the walk
    Then the walk "lakefront_walk" fills the screen and tells "The lighthouse steps back", "1888", "Michael Barera, CC BY-SA 4.0"
    And its note has "100 feet inland" in bold
    When I swipe the card of "lakefront_walk" to the next stop
    Then the walk "lakefront_walk" fills the screen and tells "Trains beside the lake", "1890", "public domain"
    When I press the key "Escape" in the walk
    Then the walk "lakefront_walk" is back in its page, on "Trains beside the lake"

  Scenario: 🎬 then and now — the old picture comes over the place, laid on today's by four points, and melts into it
    Michel, 2026-12-27: "position the camera as the bearing and morph them, from past to present, then fly over the
    next photo", "find or curate a few old/new overlaping photos, then add them to the example".
    Given the pictures of the walk are small ones of ours
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    And I start the immersive walk of "lakefront_walk"
    And I press the key "ArrowRight" in the walk
    Then "A banker's palace" shows its old picture over the map of "lakefront_walk", clear of the card, both credited
    And the four points of the old picture lie on those of today's
    When I slide from then to now
    Then today's picture alone is there, and the walk "lakefront_walk" is still at stop 2
    When I swipe the card of "lakefront_walk" to the next stop
    Then no picture lies over the map any more
    When the show of "lakefront_walk" goes on from stop 5
    Then the picture melts by itself, then the walk flies on to "The bridge to nowhere opens"

  Scenario: 🎬 on a phone the card comes from the bottom, and the last stop stays until the reader leaves
    Given the pictures of the walk are small ones of ours
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    And I am on a narrow screen
    And I start the immersive walk of "lakefront_walk"
    Then the card of "lakefront_walk" lies at the bottom, the map in sight above it
    When the walk of "lakefront_walk" reaches its end
    Then the walk "lakefront_walk" fills the screen and tells "A museum with wings", "2001", "Michael Hicks, CC BY 2.0"

  Scenario: The view changes, and each row travels to its new place
    Michel, 2026-12-27: "a morphing effect when the view changes".
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    And the whole of "ballparks_form" is in sight
    And I show "ballparks_form" as "Rows"
    And I show "ballparks_form" as "Columns"
    Then 7 rows of "ballparks_form" travelled, and none stays in the air
    When I show "ballparks_form" as "Chart"
    Then 7 rows of "ballparks_form" travelled, and none stays in the air
    When I ask for less motion
    And I show "ballparks_form" as "Calendar"
    Then no row of "ballparks_form" travelled this time

  Scenario: 📅 one calendar, several clocks — Milwaukee and Paris, summer time counted
    Michel, 2026-12-27: "Make sure the calendar has multiple timezones (ex mke & paris) configurables".
    Given today is "2027-03-03"
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    And a grid of calls stands on the page, for "Milwaukee: America/Chicago, Paris"
    Then the calendar "plain_calls" shows "Mar 2027" with "11: 10:00 Before | 15: 10:00 Between | 28: Fair | 31: 20:00 Late"
    When in the calendar "plain_calls" I press "Paris"
    Then the calendar "plain_calls" shows "Mar 2027" with "11: 17:00 Before | 15: 16:00 Between | 28: Fair"
    When in the calendar "plain_calls" I press "the month after"
    Then the calendar "plain_calls" shows "Apr 2027" with "1: 03:00 Late"
    When in the calendar "plain_calls" I press "03:00 Late"
    Then the hours under "plain_calls" read "03:00 Paris · 20:00 Milwaukee (Wed)"
    When a grid of calls stands on the page, for "Atlantis"
    Then "plain_calls" warns that "Atlantis" is no time zone

  Scenario: 📅 days of the week make a typical week, as a marketplace writes them
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    Then the week "my_week_cal" shows "Mon: 06:00 Early run | Tue: 16:00 Study group, 18:30 Chess club | Thu: 17:00 Pickup soccer | Sat: 09:00 Farmers market, 10:00 Gym with Riley | Sun: Family dinner"
    When a grid of offers stands on the page, one of them "any evening"
    And I show "plain_offers" as "Calendar"
    Then the week "plain_offers" shows "Wed: 19:00 Guitar | Fri: Bike repair" and says "1 with no day of the week, not drawn"
    And "tickets_grid" does not offer "Calendar"

  Scenario: ▶ the rows come in by their dates, in every view, and a check still reads them all
    Michel, 2026-12-24: "add a play button when there is a timestamp or date column to animate it … I expect
    this to work in all views, including the graph one".
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    And "tickets_grid" has no play button, its rows hold no date
    And I play "swaps_chart" up to "Dec 5"
    Then the chart "swaps_chart" says "dollars 3, minutes 0, knowledge 1, energy 1"
    And a check still counts 9 rows in "swaps_chart"
    When I stop "swaps_chart"
    Then the chart "swaps_chart" says "dollars 3, minutes 3, knowledge 2, energy 1"
    When I show "swaps_chart" as "Rows"
    And I play "swaps_chart" up to "Dec 5"
    Then 5 rows are in sight in "swaps_chart"
    And a check still counts 9 rows in "swaps_chart"
    When I play "swaps_graph" up to "Dec 5"
    Then the graph "swaps_graph" shows the arrows "ana>ben 1, ben>ana 2, cleo>ana 1, dev>ben 1" and not the node "eli"
    When I stop "swaps_graph"
    Then the graph "swaps_graph" draws 6 arrows
    When the tickets get a day each
    And I show "tickets_dated" as "Columns"
    And I play "tickets_dated" up to "Dec 2"
    Then 2 cards are in sight in "tickets_dated", and its heads count 2
    When I show "tickets_dated" as "Crossref"
    Then the play of "tickets_dated" goes on in the new view
    When the play of "tickets_dated" ends
    Then 3 cards are in sight in "tickets_dated", and its heads count 3

  Scenario: ▥ the reader stacks the columns and says how high a layer is
    Michel, 2026-12-24: "Maybe lines="1" could also enter in this dynamic customization?"
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    And I am on a narrow screen
    And I show "tickets_grid" as "Columns"
    And I set "stack" to "as stacked layers" in the views
    Then the layer "email" of "tickets_grid" is 2 cards high
    When I set "lines" to "1 line of cards" in the views
    Then the layer "email" of "tickets_grid" is 1 card high

  Scenario: What is typed in a cell survives rows that arrive in the middle of it
    Found 2026-12-24: "Ana at 10:30" was saved as "10:" — the grid redrew under the open cell, as a
    classmate's live change does.
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    And I type "Login fails again" in the first ticket of "tickets_grid", its rows arriving again halfway
    Then the first ticket of the list is "Login fails again"

  Scenario: An enum dressed like a state — the grid shows the emoji, the list keeps the value, a number stays a number
    Michel, 2026-12-06, "go enums": "let's use the enums a bit like states, with the format
    label:color:emoji, where only the label is stored … there is also a type: can be other than str".
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    Then the grid "tickets_grid" shows "✉️ email" for the first ticket's channel, keeping "email"
    And the first ticket's priority is the number 3, shown "🟡 3"
    When I pick "📞 call" for the first ticket's channel in "tickets_grid"
    Then the tickets list keeps "call" for the first ticket

  Scenario: ☷ beside a reference opens its object's card under the grid or the card — it follows the row and chains
    Michel, 2026-12-07: "what if any form with a reference … could offer a button to show the whole
    referenced object below?" → "go ref card and for the grid too, for all referenced columns,
    regardless if it's the current master or not".
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    And I tap ☷ beside "ana" in the grid "meetings_grid"
    Then a Person card stands under "meetings_grid" showing "Person ana"
    When I tap ☷ beside the firm on that Person card
    Then a Firm card stands under the Person card showing "Firm acme"
    When I pick the row "Demo" in the grid "meetings_grid"
    Then a Person card stands under "meetings_grid" showing "Person cleo"
    When I tap ☷ beside "cleo" in the grid "meetings_grid"
    Then no referenced card stands under "meetings_grid"
    When I tap ☷ on the grid "meetings_grid"
    And I pick the row "Kickoff" in the grid "meetings_grid"
    And I tap ☷ beside the contact on the card under "meetings_grid"
    Then a Person card stands under that card showing "Person ana"

  Scenario: An edit in one card shows at once in every card of that object; ✕ closes a card that was opened
    Michel, 2026-12-07: "a form open this way (dynamically) should be able to be closed also directly
    … what happens when a value changes in one of those forms or grids? Is there a propagation?"
    Every view reads the class's one list: an edit lands there, before any save, and each view repaints.
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    And I tap ☷ beside "acme" in the grid "meetings_grid"
    And I tap ☷ on the grid "meetings_grid"
    And I pick the row "Kickoff" in the grid "meetings_grid"
    And I tap ☷ beside the contact on the card under "meetings_grid"
    And I tap ☷ beside the firm on that Person card
    Then 2 Firm cards are open
    When on the first Firm card I write "Acme Corp" as its name
    Then both Firm cards show "Acme Corp", and the Firm list holds it
    When I close the first Firm card with ✕
    Then 1 Firm cards are open
    When I close the card under "meetings_grid" with ✕
    Then no card stands under "meetings_grid"
    And 1 Firm cards are open

  Scenario: A grid gated by a quiz stays shut until the right answer, then opens
    Michel, 2026-12-09: the bootcamp landing's offer opens on the fourth answer — a grid kept the gate
    its author wrote only as a paragraph, and showed from the start.
    When I navigate to "/components/datagrid"
    And I wait for the page to be interactive
    Then the grid "gated_grid" is shut
    When I pick "Minnesota" in the quiz "gate_quiz"
    Then the grid "gated_grid" is shut
    When I pick "Wisconsin" in the quiz "gate_quiz"
    Then the grid "gated_grid" opens

  Scenario: Cards by their chips — 🔎 toggles a chip's cards off and on, and an author opens a grid already filtered
    Michel, 2026-12-09: "we should add a filter for chips (a bit like for the .folder component, but nicely
    integrated) so we can choose which cards to show based on the chips"; the chips on the last line,
    between the arrows.
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    Then the grid "email_cols" holds 2 cards, every one wearing "✉️ email" between its arrows
    When I open 🔎 on the grid "email_cols"
    Then the chip toggles of "email_cols" offer "✉️ email, 📞 call, 💬 chat"
    When I tap the chip toggle "✉️ email" on the grid "email_cols"
    Then the grid "email_cols" holds 0 cards
    When I tap the chip toggle "📞 call" on the grid "email_cols"
    Then the grid "email_cols" holds 1 cards, every one wearing "📞 call" between its arrows

  Scenario: Quizzes as pages — a right answer turns the page in place, ‹ goes back
    Michel, 2026-12-10: "multipage quiz should be inplace. When you succeed, you go on the next page
    who replaces the current one (maybe with some discrete arrows to go back?)".
    When I navigate to "/components/quiz"
    And I wait for the page to be interactive
    Then of the pages "demo", only "paged_one" shows, with its question, "1 / 2"
    When I pick "A Python cell" in the quiz "paged_one"
    Then of the pages "demo", only "paged_one" shows, with its question, "1 / 2"
    When I pick "on the line after it" in the quiz "paged_one"
    Then of the pages "demo", only "paged_two" shows, with its question, "2 / 2"
    When I tap "‹" under the pages "demo"
    Then of the pages "demo", only "paged_one" shows, with its question, "1 / 2"
    When I tap "›" under the pages "demo"
    Then of the pages "demo", only "paged_two" shows, with its question, "2 / 2"


  Scenario: 🗂 A page of five sections or more, or three folded ones, wears its outline in the left margin
    Michel, 2026-12-22: "the accordions are not that easy to navigate, so I wonder if a outline on the left
    margin, displayeble on hover could help"; "Go outline".
    When I navigate to "/components/accordion"
    And I wait for the page to be interactive
    Then the outline is a strip in the left margin, its icons "👀 🛠️ 🔧 🪄 🎪 🗂 🥐 🥪 🌙 💤 🤫 ⚠️ 🏁 🔗", clear of the text, no name shown
    When I hover the outline
    Then it says "Morning" and "Evening"
    When I choose "Evening" in the outline
    Then the section "evening" is open, in sight and lit in the outline
    When I navigate to "/components/video"
    And I wait for the page to be interactive
    Then the page has no outline

  Scenario: 🗂 A long page nobody folded has its outline too: a plain heading is reached and lit, a symbol is its icon once
    Michel, 2026-12-24: "How about that index/navigator for pages? Can you publish it?"
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    And I hover the outline
    Then it says "A grid as columns" and "Knobs"
    When I choose "A grid as columns" in the outline
    Then the heading "A grid as columns" is in sight and lit in the outline

  Scenario: 🧑‍🏫 Doc borrows a grid's view and gives the reader's own back
    Michel, 2026-12-25: "a meaningful quick demo of the graph, chart and play".
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    And I show "tickets_grid" as "Columns"
    And Doc shows "tickets_grid" as "graph: channel → priority"
    Then "tickets_grid" is seen as "graph", from "channel" to "priority"
    When Doc shows "tickets_grid" as "chart: count by channel"
    Then "tickets_grid" is seen as "chart", from "" to ""
    And Doc cannot show "tickets_grid" as "graph" or "pie"
    When Doc shows "tickets_grid" as "back"
    Then "tickets_grid" is seen as "columns", from "" to ""
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    Then "tickets_grid" is seen as "columns", from "" to ""

  Scenario Outline: ↕ A grid as columns, in layers or crossed wears the lower handle too, and keeps the height it is given
    Michel, 2026-12-24: "Column and crossref modes should also have the lower resize handle..."
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    And the list "<list>" is 4 times longer
    And I drag the handle under "<grid>" up by 400 pixels
    Then "<grid>" is shorter, what it no longer shows is one scroll away
    When the list "<list>" is drawn again
    Then "<grid>" is shorter, what it no longer shows is one scroll away
    When I double-click the handle under "<grid>"
    Then "<grid>" is as tall as it was

    Examples:
      | grid           | list       |
      | families_cols  | Family     |
      | moments_tree   | Moment     |
      | rooms_crossref | RoomRating |

  Scenario Outline: ↕ A grid drawn as a graph or a chart wears the lower handle too
    Michel, 2026-12-25 (the class market as a graph): "Could you please add a resizer even when I have a chart?"
    When I navigate to "/components/dataset"
    And I wait for the page to be interactive
    And I drag the handle under the drawing of "<grid>" down by 150 pixels
    Then the drawing of "<grid>" is at least 140 pixels taller
    When I double-click the handle under "<grid>"
    Then the drawing of "<grid>" is as tall as it was

    Examples:
      | grid        |
      | swaps_graph |
      | swaps_chart |

  Scenario: 🗂 On a phone the outline is a button, its list closed again by a choice
    Given the screen is a phone held upright
    When I navigate to "/components/accordion"
    And I wait for the page to be interactive
    Then the outline is a button, clear of the mode pill
    When I tap the outline's button
    Then it says "Morning" and "Evening"
    When I choose "Noon" in the outline
    Then the section "noon" is open, in sight and lit in the outline
    And the outline's list is closed

  Scenario: No page's example closes its own box early
    Michel, 2026-12-27: "page agent in the components looks a bit strange".
    An example holding ``` blocks was itself fenced with ```: it ended at the
    first inner block, and the rest of the page fell into a code block.
    Then every example that holds a block is fenced longer than that block
