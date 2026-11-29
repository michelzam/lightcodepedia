Feature: Business model — the canvas in its canonical layout, readable on a phone

  Michel, 2026-11-29, a screenshot of Strategyzer's canvas: "This visual layout is essential
  for the canvas. Make the component compliant visually. On the phone in portrait, find an
  elegant solution" — and before it: "There should be structural link with other components
  such as persona … we need a new component type / island for this!"

  Scenario: The component page's own proof passes
    Given I have a clean browser page
    When I navigate to "/components/business_model"
    And I wait for the page to be interactive
    And I run the page's embedded features
    Then every embedded feature passes

  Scenario: On a wide screen, the nine blocks sit where the paper canvas puts them
    Given I have a clean browser page
    When I navigate to "/components/business_model"
    And I wait for the page to be interactive
    Then the canvas "shelter_canvas" puts "key_partners" left of "key_activities"
    And the canvas "shelter_canvas" puts "key_activities" above "key_resources"
    And the canvas "shelter_canvas" puts "value_propositions" left of "customer_relationships"
    And the canvas "shelter_canvas" puts "customer_relationships" above "channels"
    And the canvas "shelter_canvas" puts "channels" left of "customer_segments"
    And the canvas "shelter_canvas" puts "key_partners" above "cost_structure"
    And the canvas "shelter_canvas" puts "cost_structure" left of "revenue_streams"
    And the canvas "shelter_canvas" shows no map

  Scenario: On a phone held upright, a map on top and the blocks in the order the canvas is told
    Given I have a clean browser page
    And the screen is a phone held upright
    When I navigate to "/components/business_model"
    And I wait for the page to be interactive
    Then the canvas "shelter_canvas" shows its map
    And the canvas "shelter_canvas" reads its blocks top to bottom as "customer_segments, value_propositions, channels, customer_relationships, revenue_streams, key_resources, key_activities, key_partners, cost_structure"
    When I tap "revenue_streams" on the map of "shelter_canvas"
    Then the block "revenue_streams" of "shelter_canvas" is in view

  Scenario: A static page reads its data files from beside it when the repository says no
    Michel, 2026-11-29: Dave reads the BizDev canvas through an unlisted share — a static copy
    of a private page, with no key. The data files travel with the copy; the API answers 404, and
    the page still reads them, from beside it.
    Given I have a clean browser page
    And the GitHub contents API refuses every file
    When I navigate to "/components/business_model"
    And I wait for the page to be interactive
    Then the canvas "shelter_canvas" finds every persona and hypothesis it names

  Scenario: The canvas is the master, the panel under it the detail
    Michel, 2026-11-29: "embed in the current component lower panel the selected/clicked/tapped
    personae (a bit like grid-master/detail-form) … customer segment - persona, master
    canvas/key-partner -> detail canvas".
    Given I have a clean browser page
    When I navigate to "/components/business_model"
    And I wait for the page to be interactive
    When I tap the face "Maria" on "shelter_canvas"
    Then the panel of "shelter_canvas" shows the persona card "Maria"
    And the panel of "shelter_canvas" sits under the canvas
    When I tap the entry "Riverside Vets" on "shelter_canvas"
    Then the panel of "shelter_canvas" reads "checks every dog before it is listed"
    And the panel of "shelter_canvas" holds the canvas "vet_canvas"
    When I close the panel of "shelter_canvas"
    Then the canvas "vet_canvas" is back in its own place
    And the entry "Riverside Vets" on "shelter_canvas" is tagged "signed"
    And the entry "Local pet shops" on "shelter_canvas" is tagged "prospective"

  Scenario: On a phone, the detail opens right under the block that was tapped
    Given I have a clean browser page
    And the screen is a phone held upright
    When I navigate to "/components/business_model"
    And I wait for the page to be interactive
    When I tap the face "Maria" on "shelter_canvas"
    Then the panel of "shelter_canvas" comes right after the block "customer_segments"

  Scenario: A face and the words after it sit on one line
    Michel, 2026-11-29, a screenshot: "betty" and "bootcamps" is not aligned.
    Given I have a clean browser page
    When I navigate to "/components/business_model"
    And I wait for the page to be interactive
    Then the face "Maria" on "shelter_canvas" lines up with the words after it

  Scenario: Inside the panel, every face and every id opens the next view, and ← goes back
    Michel, 2026-11-29: "I like when the info is navigable even if the original appears on
    different pages … So we can resonate and check with simple taps while having the info
    nearby, without changing the page".
    Given I have a clean browser page
    When I navigate to "/components/business_model"
    And I wait for the page to be interactive
    When I tap the face "Maria" on "shelter_canvas"
    Then the panel of "shelter_canvas" lists "Riverside Shelter" under "Shelter leads"
    When I tap the hypothesis "H1" inside the panel of "shelter_canvas"
    Then the panel of "shelter_canvas" reads "Families who meet the dog first keep it"
    When I tap the row "Riverside Shelter" inside the panel of "shelter_canvas"
    Then the panel of "shelter_canvas" reads "a two-week trial with ten families"
    When I go back in the panel of "shelter_canvas"
    And I go back in the panel of "shelter_canvas"
    Then the panel of "shelter_canvas" shows the persona card "Maria"

  Scenario: An entry written as plain text opens in the panel with its faces and ids alive
    Given I have a clean browser page
    When I navigate to "/components/business_model"
    And I wait for the page to be interactive
    When I tap the face "Maria" on "shelter_canvas"
    And I tap the hypothesis "H1" inside the panel of "shelter_canvas"
    And I tap the row "Value propositions" inside the panel of "shelter_canvas"
    Then the panel of "shelter_canvas" reads "Every family meets the dog before paying"
    And the panel of "shelter_canvas" offers the hypothesis "H1"
