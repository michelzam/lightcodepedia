Feature: The website draft in the lab
  Michel, 2026-12-08: "make a linkedin page draft and landing pages attached
  to a drafted website, for now only in the lab, so we can assess it and
  improve it before we decide where to publish it. The more interactive,
  spectacular, the better." One landing per buyer, the same skeleton: the
  pain, the offer, a live app of their own world whose check the visitor
  turns from red to green, their numbers, the pilot, one ask.
  Lab only: docs/lab/ never travels.

  Scenario: Bootcamps — a graduate with a red check fails the rule, the visitor's rule turns it green
    Given I have a clean browser page
    When I navigate to "/lab/site/bootcamps"
    And I wait for the page to be interactive
    And I wait for the selector "[data-lc-id='no_red_graduate']"
    And I run the page's embedded features
    Then the card "no_red_graduate" comes out red
    And the numbers line "margin" shows a figure in every cell, and no warning
    When the form "grad_rule" field "every_check_green" is set to "true"
    And I run the page's embedded features
    Then the card "no_red_graduate" comes out green

  Scenario: Home — the visitor's sixty seconds: Ben, nine days waiting, dragged to Today, keeps the promise
    Given I have a clean browser page
    When I navigate to "/lab/site/"
    And I wait for the page to be interactive
    And I wait for the selector "[data-lc-id='week_wait']"
    Then the grid "board" shows the columns "waiting, today, seen" holding "Ana, Ben, Cleo | Dev | Eve"
    When I run the page's embedded features
    Then the card "week_wait" comes out red
    And the map "clinic_map" shows its leaf "Nobody waits more than a week" 🔴
    And the 3D map above "clinic_map" shows its features as "failing, missing, missing"
    When I start dragging the card "Ben" in "board"
    Then only the column "today" lights up
    When I drop it on the column "today"
    Then the grid "board" shows the columns "waiting, today, seen" holding "Ana, Cleo | Ben, Dev | Eve"
    When I run the page's embedded features
    Then the card "week_wait" comes out green
    And the map "clinic_map" shows its leaf "Nobody waits more than a week" 🟢
    And the 3D map above "clinic_map" shows its features as "passing, missing, missing"

  Scenario: Home — Doc carries Ben to Today, through the card's own ›, and the check decides
    Given I have a clean browser page
    When I navigate to "/lab/site/"
    And I wait for the page to be interactive
    And I wait for the selector "[data-lc-id='week_wait']"
    Then the grid "board" shows the columns "waiting, today, seen" holding "Ana, Ben, Cleo | Dev | Eve"
    When the avatar verb "move" fires at "board" with "Ana → seen"
    Then the grid "board" shows the columns "waiting, today, seen" holding "Ana, Ben, Cleo | Dev | Eve"
    When I pick the guide's story "Doc, carry Ben to Today"
    Then the grid "board" shows the columns "waiting, today, seen" holding "Ana, Cleo | Ben, Dev | Eve"
    When I run the page's embedded features
    Then the card "week_wait" comes out green

  Scenario Outline: Each buyer's landing — their own check red, the visitor's rule turns it green
    Given I have a clean browser page
    When I navigate to "/lab/site/<page>"
    And I wait for the page to be interactive
    And I wait for the selector "[data-lc-id='<check>']"
    And I run the page's embedded features
    Then the card "<check>" comes out red
    And the numbers line "margin" shows a figure in every cell, and no warning
    When the form "<rule>" field "<field>" is set to "<value>"
    And I run the page's embedded features
    Then the card "<check>" comes out green

    Examples:
      | page         | check           | rule        | field                  | value |
      | universities | no_silent_drift | nudge_rule  | nudge_after_days       | 14    |
      | employers    | manager_sees    | approval    | auto_approve_below     | 500   |
      | training     | labs_checked    | listing     | every_lab_checked      | true  |
      | publishers   | title_ready     | release     | every_exercise_checked | true  |
