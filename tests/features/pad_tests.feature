Feature: The pad shows unit tests as tests, refactors, and a chat plays line by line
  Michel, 2026-12-14: "a progression bar and something more visual for the tests …
  as an alternative tab to the console", "bring here the 2 refactoring techniques —
  extract method and rename", and "a chat between those 2 … presentation view should
  allow me to animate".

  Background:
    Given I have a clean browser page

  Scenario: Green tests fill the bar and land their tally on the block
    When I navigate to "/components/run"
    And I wait for the page to be interactive
    And I run the runner "counter_test"
    Then the runner "counter_test" shows its tests tab saying "3 of 3 passed"
    And the tests bar of "counter_test" is 100% full
    And the runner "counter_test" tallies 3 of 3 unit tests
    When I open the console tab of "counter_test"
    Then the console of "counter_test" shows "Ran 3 tests"

  Scenario: A broken method turns the bar red and names the test, its words and its line
    When I navigate to "/components/run"
    And I wait for the page to be interactive
    And I set the code of the runner "counter" to replace "self.count += n" with "self.count += 1"
    And I run the runner "counter_test"
    Then the runner "counter_test" shows its tests tab saying "1 of 3 failing"
    And the runner "counter_test" tallies 2 of 3 unit tests
    And the test "adds many" of "counter_test" is fail and says "AssertionError"
    And the line link of "adds many" in "counter_test" points at line 19

  Scenario: A run counts only the tests it defines — a renamed class leaves no ghost behind
    Found by Agility module 02: the interpreter is shared, so after a rename
    the old test class ran too ("2 of 2" for one test).
    When I navigate to "/components/run"
    And I wait for the page to be interactive
    And I run the runner "counter_test"
    Then the runner "counter_test" shows its tests tab saying "3 of 3 passed"
    When I set the code of the runner "counter_test" to replace "class TestCounter(" with "class TestTally("
    And I run the runner "counter_test"
    Then the runner "counter_test" shows its tests tab saying "3 of 3 passed"
    And the runner "counter_test" tallies 3 of 3 unit tests

  Scenario: Extract method turns lines into a method with its parameters and its return
    When I navigate to "/components/run"
    And I wait for the page to be interactive
    And in the runner "receipt" I extract the lines from "    total = 0" to "        total += price" as "sum_prices"
    Then the code of "receipt" has "    total = sum_prices(items)"
    And the code of "receipt" has "def sum_prices(items):"
    When I run the runner "receipt"
    Then the console of "receipt" shows "Total: 7"
    When I press undo in the runner "receipt"
    Then the code of "receipt" has no "sum_prices"

  Scenario: Rename changes the name, never the strings
    When I navigate to "/components/run"
    And I wait for the page to be interactive
    And in the runner "receipt" I rename "total" to "amount"
    Then the code of "receipt" has no "total"
    And the code of "receipt" has "Total:"
    And the code of "receipt" has ", amount)"

  Scenario: A chat sits left and right, and plays one line per click in slides
    When I navigate to "/components/slides"
    And I wait for the page to be interactive
    Then the chat "chat_demo" sits its lines left and right in turn
    When I present the page
    And I move to the slide holding "#chat_demo"
    Then the chat "chat_demo" shows 0 of its lines
    When I press the right arrow
    Then the chat "chat_demo" shows 1 of its lines
    When I press the right arrow
    Then the chat "chat_demo" shows 2 of its lines

  Scenario: The code's class diagram is a tab beside the console: classes, inheritance and hinted associations — live
    Michel, 2026-12-14: "class diagram should be an alternate tab to the
    console, and activated when a button is pushed in that box".
    When I navigate to "/components/run"
    And I wait for the page to be interactive
    Then the runner "school" hides its diagram
    When I press 🗺 on the runner "school"
    Then the runner "school" shows its diagram tab
    And the diagram of "school" draws "Person,Student,Course"
    And the diagram of "school" shows "spouse  0..1"
    And the diagram of "school" shows "courses  *"
    When I set the code of the runner "school" to replace "class Course:" with "class Lesson:\n    pass\n\n\nclass Course:"
    Then the diagram of "school" draws "Person,Student,Lesson,Course"
    When I open the console tab of "school"
    Then the runner "school" hides its diagram

  Scenario: ✏️ Rename asks in the page — a plain rename leaves strings and comments, the wide one takes them and the related names
    Michel, 2026-12-15: "an option to apply the rename also in strings,
    comments and other names".
    When I navigate to "/components/run"
    And I wait for the page to be interactive
    When in the runner "zoo" I rename "Dragon" to "Wyvern"
    Then the code of "zoo" has "class Wyvern:\n    \"\"\"A Dragon guards gold.\"\"\"  # Dragon"
    And the code of "zoo" has "class TestDragon:"
    And the runner "zoo" says "2 names"
    When in the runner "zoo" I rename "Wyvern" to "Basilisk", also in strings, comments and related names
    Then the code of "zoo" has "class Basilisk:"
    And the code of "zoo" has "class TestDragon:"
    When in the runner "zoo" I rename "Dragon" to "Basilisk", also in strings, comments and related names
    Then the code of "zoo" has "\"\"\"A Basilisk guards gold.\"\"\"  # Basilisk"
    And the code of "zoo" has "class TestBasilisk:\n    def test_basilisk(self) -> None:\n        basilisk = Basilisk()"
    And the runner "zoo" says "2 in strings and comments · 3 related"
