Feature: Agility, module 01 — the deck becomes four pages that run
  Michel, 2026-12-14 (Dauphine, the first session): "follow a similar structure to
  BUILD-AI … extracting images from the slides: only 4 pages / module, with practice
  quizzes, and proofs … the last one as a conclusion." Then: sections small enough
  to present, the slides in English, unit tests seen as tests, rename and extract
  method in the editor, the skeptic's dialogue as a chat, a global practice quiz.

  Background:
    Given I have a clean browser page

  Scenario: The step-by-step tests ship red — the slide's one-sided setter
    Given the Agility page "module_01/03_step_by_step.md" is served as written
    When I open the served lesson
    And I wait for the page to be interactive
    Then the page shows 3 quizzes
    When I press 🗺 on the runner "person"
    Then the diagram of "person" draws "Person"
    When I run the runner "person_test"
    Then the runner "person_test" shows its tests tab saying "2 of 3 failing"
    And the test "a marriage goes both ways" of "person_test" is fail and says "AssertionError"
    When I run the feature "tests_proof"
    Then the feature "tests_proof" is red and names "still red"

  Scenario: The proof wants the tests run before it says anything
    Given the Agility page "module_01/03_step_by_step.md" is served as written
    When I open the served lesson
    And I wait for the page to be interactive
    When I run the feature "tests_proof"
    Then the feature "tests_proof" is red and names "press ▶ Run on the unit tests"

  Scenario: The page's own steps — fix, then extract divorce() and rename Bluto — green, and it stays green
    Given the Agility page "module_01/03_step_by_step.md" is served with marry() fixed by the book
    When I open the served lesson
    And I wait for the page to be interactive
    And I run the runner "person_test"
    Then the runner "person_test" shows its tests tab saying "3 of 3 passed"
    When in the runner "person" I extract the lines from "        if self.spouse:" to "            self.spouse.spouse = None" as "divorce"
    Then the code of "person" has "        self.divorce()"
    And the code of "person" has "    def divorce(self) -> None:"
    When I set the code of the runner "person" to replace "        if other.spouse:\n            other.spouse.spouse = None" with "        other.divorce()"
    And I run the runner "person_test"
    Then the runner "person_test" shows its tests tab saying "3 of 3 passed"
    When in the runner "person_test" I rename "bluto" to "brutus"
    And in the runner "person_test" I rename "test_bluto_kidnaps_olive" to "test_brutus_kidnaps_olive"
    And I set the code of the runner "person_test" to replace "\"Bluto\"" with "\"Brutus\""
    And I run the runner "person_test"
    Then the runner "person_test" shows its tests tab saying "3 of 3 passed"
    When I run the feature "tests_proof"
    Then the feature "tests_proof" is red and names "press 🩺 on person"
    When I press 🩺 on the runner "person"
    And I press 🩺 on the runner "person_test"
    Then the console of "person" shows "no type errors"
    And the runner "person_test" tallies 3 of 3 unit tests
    When I run the feature "tests_proof"
    Then the feature "tests_proof" is green

  Scenario: The manifesto plays the TED talk in the page, and its proof waits for the answers
    Given the Agility page "module_01/01_manifesto.md" is served as written
    When I open the served lesson
    And I wait for the page to be interactive
    Then the page shows 3 quizzes
    And the video "ramachandran" plays from "embed.ted.com"
    And every slide of the page is an image from "_slides/"
    When I run the feature "manifesto_proof"
    Then the feature "manifesto_proof" is red and names "answer"
    When I answer every quiz right
    And I run the feature "manifesto_proof"
    Then the feature "manifesto_proof" is green

  Scenario: XP, from Beck's box — its proof turns green on the right answers
    Given the Agility page "module_01/02_xp.md" is served as written
    When I open the served lesson
    And I wait for the page to be interactive
    Then the page shows 3 quizzes
    And every slide of the page is an image from "_slides/"
    When I answer every quiz right
    And I run the feature "xp_proof"
    Then the feature "xp_proof" is green

  Scenario: The conclusion — the skeptic's chats, and twelve words to practice
    Given the Agility page "module_01/04_conclusion.md" is served as written
    When I open the served lesson
    And I wait for the page to be interactive
    Then the page shows 15 quizzes
    And the page shows 6 chats
    When I run the feature "words_proof"
    Then the feature "words_proof" is red and names "12 word(s) left"
    When I answer every quiz right
    And I run the feature "words_proof"
    Then the feature "words_proof" is green
