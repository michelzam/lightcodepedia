Feature: 🧱 BUILD-AI Spring 2027 — the teaser that is itself the evidence
  Michel, 2026-12-09: a separate teaser for the spring cohort, beside the
  existing cover; then "too long, too spacious, too administrative — an
  invitation to play, discover and build". A compact hero (the poster beside
  the promise), the facts in one strip, the skills as a board by station with
  one-click ➕ Add and a fold for details, a future résumé and a red/green
  strip that follow it, the 3D journey leading to the board. Doc guides
  alone, no camera, no market stars. Source: docs/courses/build_ai/spring27.md.

  Background:
    Given I have a clean browser page

  Scenario: On a phone, the registration facts are on the first screen
    Given the screen is a phone held upright
    When I navigate to "/courses/build_ai/spring27"
    And I wait for the page to be interactive
    Then the class facts start on the first screen
    And the page reads "INFOST 491"
    And the page reads "class #47470"
    And the page reads "class #47471"
    And the page reads "junior standing or above, or eligible special student"
    And the page reads "Advanced Topics in Information Science & Technology"
    And nothing on the page asked me to connect

  Scenario: On a desktop, the first screen holds the promise and the board
    When I navigate to "/courses/build_ai/spring27"
    And I wait for the page to be interactive
    Then the page reads "Bring your passion. We'll build the skills."
    And the hero offers "Build my future résumé", "Try a real app", "Enroll" and Doc's tour
    And the first skill's ➕ Add is on the first screen

  Scenario: One click adds a skill, and the résumé and the lights follow
    When I navigate to "/courses/build_ai/spring27"
    And I wait for the page to be interactive
    Then the board shows 6 columns of 2 skills, Discover to Trade
    When I press ➕ Add on the skill "Product discovery"
    Then my future résumé reads "Ran product discovery"
    And the station "discover" turns green and 1 of 6 is covered
    And the skill "Product discovery" offers ↩ Remove instead of ➕ Add
    When I press ↩ Remove on the skill "Product discovery"
    Then my future résumé is empty again
    And the station "discover" turns red and 0 of 6 is covered

  Scenario: The résumé's check claims nothing before it runs, names the gap, then turns green
    The first cut wore status="passing" from the page itself, a green badge over
    a résumé with nothing at Trade (Michel, 2026-12-09: "investigate the apparent
    inconsistency in the current résumé coverage proof").

    When I navigate to "/courses/build_ai/spring27"
    And I wait for the page to be interactive
    And I open the accordion section "Under the hood"
    Then the page's check does not claim to pass before it runs
    When I run the page's embedded features
    Then the proof is failing about "Trade"
    When I press ➕ Add on one skill at every station
    Then the page's own promise turns green
    And every station is green and 6 of 6 is covered

  Scenario: A card unfolds its details, its evidence a link
    When I navigate to "/courses/build_ai/spring27"
    And I wait for the page to be interactive
    And I unfold the details of the skill "Product discovery"
    Then the card links its evidence to "/components/pitch"
    And the card says what you can claim: "Ran product discovery"

  Scenario: Every skill's evidence is a page the site serves
    When I navigate to "/courses/build_ai/spring27"
    And I wait for the page to be interactive
    Then every skill names its evidence, and each one answers

  Scenario: The 3D journey leads to the board
    When I navigate to "/courses/build_ai/spring27"
    And I wait for the page to be interactive
    And I open the accordion section "The journey in 3D"
    Then the build loop shows 6 station chips
    When I pin the build loop station "Trade"
    Then the board's "Trade" column is in view and flashes

  Scenario: Doc's tour stops at parts that exist
    When I navigate to "/courses/build_ai/spring27"
    And I wait for the page to be interactive
    Then every stop of the guide's tour exists on the page, and every verb is known
    And a ▶ button on top offers Doc's tour

  Scenario: The teaser passes an automated WCAG 2.1 AA check, the 3D journey open
    When I navigate to "/courses/build_ai/spring27"
    And I wait for the page to be interactive
    And I open the accordion section "The journey in 3D"
    Then an automated WCAG 2.1 AA check finds no violation
