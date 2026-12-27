Feature: Avatar — speaking overlay instructor

  Background:
    Given I have a clean browser page

  Scenario: Avatar examples page loads without errors
    When I navigate to "/components/examples/avatar"
    And I wait for the page to be interactive
    Then the LC platform is loaded
    And there are no JS console errors

  Scenario: The avatar overlay character appears
    When I navigate to "/components/examples/avatar"
    And I wait for the page to be interactive
    Then the avatar overlay "prof_avatar" is visible

  Scenario: The trigger starts the avatar speaking
    When I navigate to "/components/examples/avatar"
    And I wait for the page to be interactive
    And I click the avatar trigger for "prof_avatar"
    Then the avatar trigger for "prof_avatar" shows the stop label
    And the avatar "prof_avatar" is in the "speaking" state

  Scenario: Clicking the trigger again stops the avatar
    When I navigate to "/components/examples/avatar"
    And I wait for the page to be interactive
    And I click the avatar trigger for "prof_avatar"
    And I click the avatar trigger for "prof_avatar"
    Then the avatar "prof_avatar" is in the "idle" state

  Scenario: A tap on the playing face holds the tour, never kills it
    Michel, 2026-08-25: replace killing with pause. The face freezes at
    its line, the bubble stays, and the little remote floats in — prev,
    play, next, replay — gone again the moment it speaks. The trigger
    keeps its stop.

    When I navigate to "/components/examples/avatar"
    And I wait for the page to be interactive
    And I click the avatar trigger for "prof_avatar"
    And I tap the avatar face "prof_avatar"
    Then the avatar "prof_avatar" is in the "paused" state
    And the paused remote of "prof_avatar" offers prev, play, next and replay
    When I press "play" on the paused remote of "prof_avatar"
    Then the avatar "prof_avatar" is in the "speaking" state
    And the paused remote of "prof_avatar" is hidden

  Scenario: The remote steps the held tour forward
    When I navigate to "/components/examples/avatar"
    And I wait for the page to be interactive
    And I click the avatar trigger for "prof_avatar"
    And I tap the avatar face "prof_avatar"
    And I press "next" on the paused remote of "prof_avatar"
    Then the avatar "prof_avatar" is in the "speaking" state

  Scenario: The speaking guide outranks the platform chrome
    The bubble slid UNDER the topbar on a phone (Michel, 2026-08-25) —
    the guide is always foreground; only the editor drawer outranks it.

    When I navigate to "/components/examples/avatar"
    And I wait for the page to be interactive
    Then the avatar overlay "prof_avatar" rides above the topbar

  Scenario: A Rive state-machine character renders on canvas
    When I navigate to "/components/examples/avatar"
    And I wait for the page to be interactive
    Then the avatar overlay "riv_avatar" is visible
    And the avatar "riv_avatar" shows a "canvas.lc-avatar-rive" character

  Scenario: A Rive narrator guides the Lucky and Wanda playground
    When I navigate to "/components/examples/lucky3d"
    And I wait for the page to be interactive
    Then the avatar overlay "lucky_guide" is visible
    And the avatar "lucky_guide" shows a "canvas.lc-avatar-rive" character

  Scenario: X-ray identifies the Avatar component
    When I navigate to "/components/examples/avatar"
    And I wait for the page to be interactive
    And I hover over the avatar overlay "prof_avatar"
    Then an x-ray panel is visible
    And the x-ray panel mentions "Avatar"

  Scenario: The guide asks for the AI key, not a GitHub token
    The docked guide shares the agents' brain, so it must ask for the same
    key under the same keychain identity — otherwise the browser cannot
    offer the one saved at the join door, and the learner is told to paste
    a GitHub token at a Google service.

    Given I have a clean browser page
    And a marked shim is preinstalled
    And the GitHub contents API serves "courses/demo/mod/guide.md" with the document:
      """
      # Guided page

      Some prose.

      ```yaml
      bot: doc
      script:
        - say: "Hello."
      stories: {}
      ```
      {: .avatar #guide dock="true" size="115" }
      """
    When I navigate to "/run.html#src=gh:acme/demo/courses/demo/mod/guide.md"
    And I wait for the page to be interactive
    And I open the guide's ask panel
    Then the key prompt names the AI provider, not GitHub
    And the saved-password identity matches the agents'

  Scenario: With every key deactivated, the guide offers to activate one, and asks for none
    Michel, 2026-12-27: a key can rest without being removed; the guide's door
    must not then ask for a key this device already holds.

    Given I have a clean browser page
    And keys for "gemini" and "groq" are saved on this device, "groq" answering first
    And the key for "gemini" is deactivated on this device
    And the key for "groq" is deactivated on this device
    And a marked shim is preinstalled
    And the GitHub contents API serves "courses/demo/mod/guide.md" with the document:
      """
      # Guided page

      Some prose.

      ```yaml
      bot: doc
      script:
        - say: "Hello."
      stories: {}
      ```
      {: .avatar #guide dock="true" size="115" }
      """
    When I navigate to "/run.html#src=gh:acme/demo/courses/demo/mod/guide.md"
    And I wait for the page to be interactive
    And I open the guide's ask panel
    Then the ask panel offers "Activate Groq" and no box for a key
    When I take the ask panel's "Activate Groq"
    Then the ask panel is ready for a question

  Scenario: A story can show the gear on a part instead of describing where it is
    Michel, 2026-09-18: Doc has verbs, and x-ray is one. Rather than "move
    the mouse over the desk and press the gear that appears", the story
    calls x-ray on the part: the lens, and the ⚙️ on its corner. Nothing
    opens, nothing is edited — the learner presses it.

    Given I have a clean browser page
    And a marked shim is preinstalled
    And the GitHub contents API serves "courses/demo/mod/guide.md" with the document:
      """
      # Guided page

      ```yaml
      system: Review this resume.
      ```
      {: .agent #desk_one rows="3" }

      ```yaml
      bot: doc
      script:
        - say: "Hello."
      stories:
        "Where is the gear?":
          - at: desk_one
            do: xray
            say: "Here is the gear. Press it."
      ```
      {: .avatar #guide dock="true" size="115" }
      """
    When I navigate to "/run.html#src=gh:acme/demo/courses/demo/mod/guide.md"
    And I wait for the page to be interactive
    And I pick "Where is the gear?" from the guide's menu
    Then the gear is showing on "desk_one"

  Scenario: A docked idle guide is untouchable, not just invisible
    The hidden big face kept its click handler while docked — an invisible
    circle floating over the page, and a Next button underneath started
    the tour instead of navigating. Invisible means untouchable.

    Given I have a clean browser page
    And a marked shim is preinstalled
    And the GitHub contents API serves "courses/demo/mod/guide.md" with the document:
      """
      # Guided page

      Some prose.

      ```yaml
      bot: doc
      script:
        - say: "Hello."
      stories: {}
      ```
      {: .avatar #guide dock="true" size="115" }
      """
    When I navigate to "/run.html#src=gh:acme/demo/courses/demo/mod/guide.md"
    And I wait for the page to be interactive
    And I click where the hidden avatar face sits
    Then the avatar did not start playing

  Scenario: A cut-off answer is spoken but never filed
    The model stopped at max_tokens, and 📌 kept the fragment anyway — a half
    sentence ("It outlines a") and the ⚠️ notice itself landed in the page's
    stories and got voiced (2026-08-07). Showing half an answer and FILING
    half an answer are different decisions.

    Given I have a clean browser page
    And a marked shim is preinstalled
    And an energy key "gem_stub" is already saved on this device
    And the "doc" bot is available
    And the editor is connected as the author
    And the GitHub contents API serves "courses/demo/mod/guide.md" with the document:
      """
      # Guided page

      Some prose.

      ```yaml
      bot: doc
      script:
        - say: "Hello."
      stories: {}
      ```
      {: .avatar #guide dock="true" size="115" }
      """
    And the model endpoint stops mid-answer with "The page introduces a course. It outlines a"
    When I navigate to "/run.html#src=gh:acme/demo/courses/demo/mod/guide.md"
    And I wait for the page to be interactive
    And I ask the guide "Summarize this page"
    Then the guide does not offer to keep the answer
    And the guide never says "cut off"

  Scenario: A complete answer is still offered for keeping
    The control for the scenario above: 📌 must disappear because the answer
    was truncated, not because keeping quietly broke.

    Given I have a clean browser page
    And a marked shim is preinstalled
    And an energy key "gem_stub" is already saved on this device
    And the "doc" bot is available
    And the editor is connected as the author
    And the GitHub contents API serves "courses/demo/mod/guide.md" with the document:
      """
      # Guided page

      Some prose.

      ```yaml
      bot: doc
      script:
        - say: "Hello."
      stories: {}
      ```
      {: .avatar #guide dock="true" size="115" }
      """
    And the model endpoint answers in full with "The page introduces a course."
    When I navigate to "/run.html#src=gh:acme/demo/courses/demo/mod/guide.md"
    And I wait for the page to be interactive
    And I ask the guide "Summarize this page"
    Then the guide offers to keep the answer

  Scenario: A wobbling model hands the guide a 🔁 chip, and one tap recovers
    Doc answered "high demand… (HTTP 503)" and stopped there (Michel,
    2026-08-26) — the learner's only road back was reopening the panel
    to retype the question. A retry the learner has to invent is a
    retry the button should have made (the publish button learned this
    2026-08-06): a wobble gets a 🔁 chip under the face; one tap asks
    the same question again. Real refusals (401/403) stay final.

    Given I have a clean browser page
    And a marked shim is preinstalled
    And an energy key "gem_stub" is already saved on this device
    And the "doc" bot is available
    And the GitHub contents API serves "courses/demo/mod/guide.md" with the document:
      """
      # Guided page

      Some prose.

      ```yaml
      bot: doc
      script:
        - say: "Hello."
      stories: {}
      ```
      {: .avatar #guide dock="true" size="115" }
      """
    And the model endpoint wobbles out, then answers in full with "Nine families are waiting."
    When I navigate to "/run.html#src=gh:acme/demo/courses/demo/mod/guide.md"
    And I wait for the page to be interactive
    And I ask the guide "Why the hurry?"
    Then the guide offers the retry chip with a warning
    When I tap the guide's retry chip
    Then the guide speaks "families" and the chip is gone

  Scenario: A quota wall over a zero meter gets the chip too
    Michel, 2026-08-28: "I used NO energy today!" — yet the guide read
    the day as spent. Demand spikes are shed through the quota door,
    sometimes at a limit of zero; with our own meter at zero the honest
    verdict is a suspected spike, and a suspected spike is worth a 🔁 —
    not a sentence to tomorrow.

    Given I have a clean browser page
    And a marked shim is preinstalled
    And an energy key "gem_stub" is already saved on this device
    And the "doc" bot is available
    And the GitHub contents API serves "courses/demo/mod/guide.md" with the document:
      """
      # Guided page

      Some prose.

      ```yaml
      bot: doc
      script:
        - say: "Hello."
      stories: {}
      ```
      {: .avatar #guide dock="true" size="115" }
      """
    And the model endpoint answers the day-quota wall once, then in full with "Nine families are waiting."
    When I navigate to "/run.html#src=gh:acme/demo/courses/demo/mod/guide.md"
    And I wait for the page to be interactive
    And I ask the guide "Why the hurry?"
    Then the guide speaks "spent nothing today"
    And the guide offers the retry chip with a warning
    When I tap the guide's retry chip
    Then the guide speaks "families" and the chip is gone

  Scenario: A recording made on one mount plays back on another
    The voice manifest keys recordings by the rendered file's MOUNT path.
    One course mounts at courses/… in the lab, at course/… on every learner
    bench, with older pathname islands like "micro_build_ai" alongside. So a
    voice recorded in the lab was unreachable from every bench: the mp3s sat
    in the repo while the guide spoke robot TTS (the volunteer bench,
    2026-08-08). Recordings are content-addressed by the line's text, so a
    slug miss must fall back to finding the line anywhere in the manifest.

    Given I have a clean browser page
    And a marked shim is preinstalled
    And the GitHub contents API serves "course/mod/guide.md" with the document:
      """
      # Bench page

      Some prose.

      ```yaml
      script:
        - say: "Hello builders."
      ```
      {: .avatar #guide }

      [▶ Play](#)
      {: .avatar_trigger target="guide" }
      """
    And the voice manifest maps "Hello builders." to "lc-test-voice.mp3" under the mount "courses-demo-mod-guide" for avatar "guide"
    And the studio file "lc-test-voice.mp3" is served
    When I navigate to "/run.html#src=gh:acme/demo/course/mod/guide.md"
    And I wait for the page to be interactive
    And I click the avatar trigger for "guide"
    Then the avatar "guide" speaks from the studio file "lc-test-voice.mp3"

  Scenario: A studio file that never starts playing does not silence the line
    Michel, 2026-10-03: "some voices are mine, some are completely absent."
    The recordings were in the lab, not yet published where the page is
    served; iOS sits on a 404 page without raising error, so the line was
    never heard. A watchdog settles it: no sound within a few seconds and
    the line falls back to TTS, and the walk moves on.

    Given I have a clean browser page
    And a marked shim is preinstalled
    And the GitHub contents API serves "course/mod/stall.md" with the document:
      """
      # Bench page

      Some prose.

      ```yaml
      voice: off
      script:
        - say: "Hello builders."
        - say: "Second line, still here."
      ```
      {: .avatar #guide }

      [▶ Play](#)
      {: .avatar_trigger target="guide" }
      """
    And the voice manifest maps "Hello builders." to "lc-stalled.mp3" under the mount "course-mod-stall" for avatar "guide"
    And the studio file "lc-stalled.mp3" is served as a page that never plays
    When I navigate to "/run.html#src=gh:acme/demo/course/mod/stall.md"
    And I wait for the page to be interactive
    And I click the avatar trigger for "guide"
    Then the avatar "guide" speaks from the studio file "lc-stalled.mp3"
    And the guide moves on to "Second line" within 12 seconds

  Scenario: A recording under the page's own mount still plays
    The control for the scenario above: exact-slug resolution must keep
    winning before any cross-mount fallback.

    Given I have a clean browser page
    And a marked shim is preinstalled
    And the GitHub contents API serves "course/mod/guide.md" with the document:
      """
      # Bench page

      Some prose.

      ```yaml
      script:
        - say: "Hello builders."
      ```
      {: .avatar #guide }

      [▶ Play](#)
      {: .avatar_trigger target="guide" }
      """
    And the voice manifest maps "Hello builders." to "lc-test-voice.mp3" under the mount "course-mod-guide" for avatar "guide"
    And the studio file "lc-test-voice.mp3" is served
    When I navigate to "/run.html#src=gh:acme/demo/course/mod/guide.md"
    And I wait for the page to be interactive
    And I click the avatar trigger for "guide"
    Then the avatar "guide" speaks from the studio file "lc-test-voice.mp3"

  Scenario: A recording made on the course plays on its unlisted mirror
    The 410 material renders in Canvas from docs/_410/databases/… — a copy
    the publish gate makes of courses/databases/…. Michel recorded module 01
    on the source and Canvas spoke robot (2026-09-03): under docs/ the slug
    fell to the page, "run", so the studio's lines were filed and looked up
    under the wrong shelf. A mirror IS the course, rendered elsewhere: its
    slug is the source's. The decoy under "run" is what the bug would pick.

    Given I have a clean browser page
    And a marked shim is preinstalled
    And the GitHub contents API serves "docs/_410/databases/mod/guide.md" with the document:
      """
      # Mirror page

      Some prose.

      ```yaml
      script:
        - say: "Hello builders."
      ```
      {: .avatar #guide }

      [▶ Play](#)
      {: .avatar_trigger target="guide" }
      """
    And the voice manifest shelves "Hello builders." as "lc-course-voice.mp3" under "courses-databases-mod-guide" and as "lc-decoy.mp3" under "run" for avatar "guide"
    And the studio file "lc-course-voice.mp3" is served
    And the studio file "lc-decoy.mp3" is served
    When I navigate to "/run.html#src=gh:acme/demo/docs/_410/databases/mod/guide.md"
    And I wait for the page to be interactive
    And I click the avatar trigger for "guide"
    Then the avatar "guide" speaks from the studio file "lc-course-voice.mp3"

  Scenario: The guide says whose Doc is answering
    An editor key in the browser makes the guide answer as the AUTHOR's:
    direct, complete, nothing withheld (doctrine 7). Michel read that on a
    quiz page as the tutor leaking answers to learners — it was his own key.
    So the panel says which one is talking (Michel, 2026-08-13).

    Given I have a clean browser page
    And a marked shim is preinstalled
    And a builder key is connected
    And the AI provider key is connected
    And the "doc" bot is available
    And the GitHub contents API serves "courses/demo/mod/guide2.md" with the document:
      """
      # Guided page

      Some prose.

      ```yaml
      bot: doc
      script:
        - say: "Hello."
      stories: {}
      ```
      {: .avatar #guide dock="true" size="115" }
      """
    And the viewer can push to "acme/demo"
    And the model endpoint answers in full with "1. Here you go."
    When I navigate to "/run.html#src=gh:acme/demo/courses/demo/mod/guide2.md"
    And I wait for the page to be interactive
    And I open the guide's ask panel
    Then the ask panel says it is in author mode
    And the ask panel shows the day's AI spend
    When I ask "What is the answer?" in the open panel
    Then the question reached the model with the author's licence

  Scenario: A learner's own key does not make them the author
    Every learner holds an editor key — it is how their bench saves — so
    "a key is present" made every learner an author and handed them the
    direct answers. Michel, reading a course page in Canvas signed in as
    zamm-student, 2026-08-13: "I'm surprised to see I'm author". Ownership
    of the material decides, and it fails closed.

    Given I have a clean browser page
    And a marked shim is preinstalled
    And a learner key is connected to their own bench
    And the AI provider key is connected
    And the "doc" bot is available
    And the viewer cannot push to "acme/demo"
    And the model endpoint answers in full with "1. What do you think?"
    And the GitHub contents API serves "courses/demo/mod/guide3.md" with the document:
      """
      # Guided page

      Some prose.

      ```yaml
      bot: doc
      script:
        - say: "Hello."
      stories: {}
      ```
      {: .avatar #guide dock="true" size="115" }
      """
    When I navigate to "/run.html#src=gh:acme/demo/courses/demo/mod/guide3.md"
    And I wait for the page to be interactive
    And I open the guide's ask panel
    Then the ask panel is not in author mode
    And the ask panel shows the day's AI spend
    When I ask "What is the answer?" in the open panel
    Then the question reached the model without the author's licence

  Scenario: The course cover's teaser and the start page's walk point at parts that exist
    Michel, 2026-09-22: a teaser walk for Doc on the Build-AI cover, and a
    better one on the start page — verbs on components (open, play, pause,
    x-ray), the method in plain words: play, experiment with AI, and bring
    the proof. Every stop must be a real part, every verb a real verb.

    When I navigate to "/courses/build_ai/"
    And I wait for the page to be interactive
    Then every stop of the guide's tour exists on the page, and every verb is known
    And a ▶ button on top offers Doc's tour
    When I navigate to "/courses/build_ai/start"
    And I wait for the page to be interactive
    Then every stop of the guide's tour exists on the page, and every verb is known
    And a ▶ button on top offers Doc's tour

  # Michel, 2026-11-17, a screenshot of the pitch: "Doc's bubbles when they are
  # bigger (more text) and Doc is on top of the page: they get truncated."
  Scenario: A long line spoken at the top of the screen keeps its whole bubble on screen
    When I navigate to "/components/examples/avatar"
    And I wait for the page to be interactive
    And the guide "prof_avatar" stands at the top of the screen and says a long line
    Then the whole bubble is on screen, under the character

  Scenario: Doc never writes the feedback a learner must gather
    Module 09, page 4: a learner told Doc "I don't have a partner to review
    my app"; Doc answered "fake a demo round" and handed her a line to
    paste, "Alex (tester): show a loading spinner" — and "Alex, my tester"
    reached her Canvas essay (Michel, 2026-12-03: "go a"). Doc's own
    briefing forbids it, and every question carries it to the model.

    Given I have a clean browser page
    And a marked shim is preinstalled
    And a learner key is connected to their own bench
    And the AI provider key is connected
    And the "doc" bot is served from the repo
    And the viewer cannot push to "acme/demo"
    And the model endpoint answers in full with "1. Who could try it today?"
    And the GitHub contents API serves "courses/demo/mod/guide4.md" with the document:
      """
      # Demo page

      Ask one person to take a listing, and write what they would change.

      ```yaml
      bot: doc
      script:
        - say: "Hello."
      stories: {}
      ```
      {: .avatar #guide dock="true" size="115" }
      """
    When I navigate to "/run.html#src=gh:acme/demo/courses/demo/mod/guide4.md"
    And I wait for the page to be interactive
    And I open the guide's ask panel
    When I ask "I don't have anyone who will give me feedback." in the open panel
    Then the question reached the model with Doc's rule "Never invent what the learner must gather"
