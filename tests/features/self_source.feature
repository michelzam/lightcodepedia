Feature: A piped text and a piped card — self.source in cells, a form fed by a dataset
  Michel, 2026-11-30, from the bricks: "pipes from datasource to some text makes perfectly sense so
  any cell can use the source. And also, we can switch the type to form and keep the source".
  A paragraph with source="<dataset>" reads it in its cells as self.source; a form with
  source="<dataset>" shows that dataset's current row. Both follow the row picked in a grid.

  Scenario: A sentence piped from a dataset follows the picked row
    Given I have a clean browser page
    When I navigate to "/components/cells"
    And I wait for the page to be interactive
    Then the block "shelter_line" reads "3 dogs wait for a home; the one picked is Max, 2 years old."
    When I click the bound grid "shelter_grid" row containing "Rocky"
    Then the block "shelter_line" reads "3 dogs wait for a home; the one picked is Rocky, 7 years old."

  Scenario: A card fed by a dataset shows its current row
    Given I have a clean browser page
    When I navigate to "/components/form"
    And I wait for the page to be interactive
    Then the card "form_dog_card" fed by its dataset shows "Max"
    When I click the bound grid "form_dogs_grid" row containing "Bella"
    Then the card "form_dog_card" fed by its dataset shows "Bella"
