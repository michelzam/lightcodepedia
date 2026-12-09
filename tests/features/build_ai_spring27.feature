Feature: 🧱 BUILD-AI Spring 2027 — the teaser that is itself the evidence
  Michel, 2026-12-09: a separate teaser for the spring cohort, beside the
  existing cover. Within 15 seconds a visitor knows why and how to enroll;
  within 60 seconds they build something without an account or a key; the
  résumé from the future shows each skill with a page that proves it.
  Doc guides alone, no camera, no market stars. Source:
  docs/courses/build_ai/spring27.md.

  Background:
    Given I have a clean browser page

  Scenario: On a phone, the registration facts are on the first screen
    Given the screen is a phone held upright
    When I navigate to "/courses/build_ai/spring27"
    And I wait for the page to be interactive
    Then the in-person facts start on the first screen
    And the page reads "INFOST 491"
    And the page reads "#47470"
    And the page reads "#47471"
    And the page reads "Junior standing or above, or eligible special student status"
    And the page reads "Advanced Topics in Information Science & Technology"
    And nothing on the page asked me to connect

  Scenario: The résumé's check starts red at Trade, one tap turns it green
    When I navigate to "/courses/build_ai/spring27"
    And I wait for the page to be interactive
    And I run the page's embedded features
    Then the proof is failing about "Trade"
    When I mark the skill "Business model" as mine
    Then the résumé chart counts 1 skill at "Trade"
    And the page's own promise turns green

  Scenario: A skill opens its evidence
    When I navigate to "/courses/build_ai/spring27"
    And I wait for the page to be interactive
    And I tap the skill "Product discovery"
    Then the skill card links its evidence to "/components/pitch"

  Scenario: Every skill's evidence is a page the site serves
    When I navigate to "/courses/build_ai/spring27"
    And I wait for the page to be interactive
    Then every skill names its evidence, and each one answers

  Scenario: Doc's tour stops at parts that exist, and the journey has six stations
    When I navigate to "/courses/build_ai/spring27"
    And I wait for the page to be interactive
    Then every stop of the guide's tour exists on the page, and every verb is known
    And a ▶ button on top offers Doc's tour
    And the build loop shows 6 station chips
    And the build loop chips include "Trade"

  Scenario: The teaser passes an automated WCAG 2.1 AA check
    When I navigate to "/courses/build_ai/spring27"
    And I wait for the page to be interactive
    Then an automated WCAG 2.1 AA check finds no violation
