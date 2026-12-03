Feature: ↕ ↔ The reader resizes a grid, and a beside row — resize= is on by default
  Michel, 2026-12-03: "a knob to resize vertically while using the grid
  (just like the height for mdpads), True by default; same for the
  components with layout=beside: a handle on the left side". One knob,
  resize=; resize="false" keeps the part as the page drew it.

  Background:
    Given I have a clean browser page
    And a marked shim is preinstalled
    And the GitHub contents API serves "courses/demo/mod/sizes.md" with the document:
      """
      # Sizes

      ```
      name,breed
      Lucky,Beagle
      Wanda,Poodle
      Hazel,Lab mix
      Peanut,Chihuahua
      Bo,Terrier
      Rex,Boxer
      Tweety,Canary
      Nemo,Clownfish
      Dory,Tang
      Max,Pug
      ```
      {: .dataset #dogs }

      [The dogs](#)
      {: .datagrid #tall source="dogs" height="160" }

      [Every dog](#)
      {: .datagrid #all source="dogs" rows="0" }

      [The same dogs](#)
      {: .datagrid #fixed source="dogs" height="160" resize="false" }

      ```yaml
      - name: Lucky
        age: 3
      - name: Wanda
        age: 5
      ```
      {: .datagrid #fenced height="200" }

      [Left](#)
      {: .datagrid #left source="dogs" height="120" }

      [Right](#)
      {: .datagrid #right source="dogs" height="120" layout="beside" }

      [Steady](#)
      {: .datagrid #steady source="dogs" height="120" layout="beside" resize="false" }
      """
    When I navigate to "/run.html#src=gh:acme/demo/courses/demo/mod/sizes.md"
    And I wait for the page to be interactive

  Scenario: A scrolling grid wears a grip under it; dragging it makes the grid taller, a double-click gives its height back
    Then the grid "tall" is 160 pixels tall at most
    When I drag the grip under the grid "tall" down by 120 pixels
    Then the grid "tall" is 280 pixels tall at most
    When I double-click the grip under the grid "tall"
    Then the grid "tall" is 160 pixels tall at most

  Scenario: resize="false" keeps a grid at its height, with no grip
    Then the grid "fixed" has no grip under it

  Scenario: A fenced grid wears the grip too, and grows with it
    When I drag the grip under the grid "fenced" down by 100 pixels
    Then the fenced grid "fenced" is 300 pixels tall

  Scenario: A beside part wears a handle on its left; dragging it widens the part before it
    Then the beside row has 1 handle, on the left of "right"
    When I drag the handle on the left of "right" right by 80 pixels
    Then "left" is wider than "right"
    When I double-click the handle on the left of "right"
    Then "left" and "right" are as wide as each other

  Scenario: A grid that shows all its rows wears the grip too: dragged up, it scrolls; a double-click shows every row again
    # Michel 2026-12-03, the CRM: "I don't see the vertically resizable grids" — its grids show every row, no height=
    When I drag the grip under the grid "all" up by 150 pixels
    Then the grid "all" scrolls, shorter than its rows
    When I double-click the grip under the grid "all"
    Then the grid "all" shows every row again

  @mobile
  Scenario: On a phone, a swipe that starts on the grip scrolls the page and leaves the grid as it was
    # Michel 2026-12-03, on his phone: "hard to catch with the finger, and it interferes with scrolling and selecting text"
    When on the phone I swipe up from the grip under the grid "tall"
    Then the page scrolled past the grip
    And the grid "tall" is 160 pixels tall at most

  @mobile
  Scenario: On a phone, the grip is pressed a moment, then dragged: the grid grows, and no text is selected
    When on the phone I press the grip under the grid "tall", hold it, and drag it down by 120 pixels
    Then the grid "tall" is 280 pixels tall at most
    And no text on the page is selected
