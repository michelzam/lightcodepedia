Feature: Core pages load without errors

  Background:
    Given I have a clean browser page

  Scenario: Home page loads
    When I navigate to "/"
    And I wait for the page to be interactive
    Then the LC platform is loaded
    And there are no JS console errors

  Scenario: Tutorial 101 loads
    When I navigate to "/tutorial101"
    And I wait for the page to be interactive
    Then the LC platform is loaded
    And there are no JS console errors

  Scenario: Components page loads
    When I navigate to "/components/"
    And I wait for the page to be interactive
    Then the LC platform is loaded
    And there are no JS console errors

  Scenario: Components examples page loads
    When I navigate to "/components/examples"
    And I wait for the page to be interactive
    Then the LC platform is loaded
    And there are no JS console errors

  Scenario: License page loads
    When I navigate to "/license"
    And I wait for the page to be interactive
    Then the LC platform is loaded
    And there are no JS console errors

  Scenario: The brand names the node I'm on
    When I navigate to "/"
    And I wait for the page to be interactive
    Then the topbar brand shows this node's emoji and name

  Scenario: A shelf file the server is too busy to send is asked again
    GitHub Pages answered "503, busy" to one of the 71 files the components
    shelf reads, and the nightly went red (2026-12-21). The shelf asks again
    once; the card keeps its title and the page counts no error.

    Given the server is busy the first time "components/examples/spreadsheet.md" is asked
    When I navigate to "/components/"
    And I wait for the page to be interactive
    Then the shelf asked for "components/examples/spreadsheet.md" twice
    And there are no JS console errors
