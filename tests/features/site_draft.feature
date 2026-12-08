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
    When the form "grad_rule" field "every_check_green" is set to "true"
    And I run the page's embedded features
    Then the card "no_red_graduate" comes out green

  Scenario: Home — the visitor's sixty seconds: Ben, nine days waiting, is seen today once the rule says a week
    Given I have a clean browser page
    When I navigate to "/lab/site/"
    And I wait for the page to be interactive
    And I wait for the selector "[data-lc-id='week_wait']"
    And I run the page's embedded features
    Then the card "week_wait" comes out red
    When the form "clinic_rule" field "max_wait_days" is set to "7"
    And I run the page's embedded features
    Then the card "week_wait" comes out green
