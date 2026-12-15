Feature: Dauphine Agility 2026 — the hub is the pairs' template: their own repository, no engine
  Michel, 2026-12-15: "a backup for the project, so students can create their
  own GH repo, outside the organization" — iteration 0 (the OO tutorial, unit
  tests, locally, in markdown with snapshots), iteration 1 (the story poured
  into a .feature and implemented in behave, deck 4 p. 40 steps 1–5).
  Then (same day): "This is a backup of using pedia … they'll have to create
  agility26-fetish_class benches, using our template": the hub agility-26 is
  that template — directions, starter, decks.

  Scenario: The starter runs green as shipped, and waits for its name
    Given a fresh copy of the Agility starter
    Then its unit tests pass, 1 of 1
    And "YOUR_CLASS" is still in "module_01.py", "tests/test_module_01.py" and "tutorial/episode_01.md"
    And its directions say how: the sheet, the template, the name, the robot

  Scenario: Iteration 1's road — undefined steps come with their skeletons, then go green
    Given a fresh copy of the Agility starter, its class renamed "Dragon" with a "steal" method
    And the feature "us_001_steal.feature" written from the guide's template
    When behave runs in the copy
    Then behave says "3 undefined" and prints the skeleton "@given(u'a dragon with 10 gold')"
    When the steps are written with parameters, as the guide says
    And behave runs in the copy
    Then behave says "1 scenario passed"
