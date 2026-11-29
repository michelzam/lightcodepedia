Feature: A feature card says what it is, reads easily, and names the map it answers to
  Michel, 2026-11-28, reading Scentinel's three features: scenario titles in a
  line of capitals were hard to read ("from SCENARIO: A SESSION FOLLOWS THE
  REVIEWED PROTOCOL to SCENARIO: A Session Follows …"); "bring the 🦄 icon to
  make clear this is a feature"; and "make explicit the impact map it is
  connected with in the footer, also impacts there, so we can recheck the
  impact when necessary. Improve now the generic component itself."

  Scenario: The icon, the scenario titles and the map's footer, on the impact map's own page
    Given I have a clean browser page
    When I navigate to "/components/impact_map"
    And I wait for the page to be interactive
    Then the card "visit_first" wears the feature icon before its title, and its title stays "Families meet the dog before they pay"
    And the card "visit_first" shows its scenario titles in capitalized words, the keyword in capitals
    And the footer of the card "visit_first" names the map "More dogs go home, and no adoption fails after payment" and 1 impact
    And the footer of the card "visit_first" reads "She stops payments that come before a visit"

  Scenario: A card no map names has no map footer
    Given I have a clean browser page
    When I navigate to "/components/feature"
    And I wait for the page to be interactive
    Then the card "wanted_demo" has no map footer
