Feature: Dauphine Agility, module 02 — the pair's three files, saved just in time
  Michel, 2026-12-15: their own class (YOUR_CLASS, no main section), the
  story in a pad with its preview, files almost empty — "They have to fill
  those files, NOT you"; story_01.md, module_01.py, test_module_01.py, kept
  in the bench ("it should be saved in the repo"), the key asked at the first
  💾 ("just in time"), and a partner's save signalled BEFORE anything is
  saved or merged.

  Background:
    Given I have a clean browser page

  Scenario: The brief — YOUR_CLASS waits for its name, the story for its lines
    Given the Agility page "module_02/01_brief.md" is served as written
    When I open the served lesson
    And I wait for the page to be interactive
    Then the page shows 3 quizzes
    When I run the runner "test_module_01"
    Then the runner "test_module_01" shows its tests tab saying "1 of 1 passed"
    When I run the feature "brief_proof"
    Then the feature "brief_proof" is red and names "answer the check"
    When I answer every quiz right
    And I run the feature "brief_proof"
    Then the feature "brief_proof" is red and names "rename YOUR_CLASS"
    When in the runner "module_01" I rename "YOUR_CLASS" to "Dragon", also in strings, comments and related names
    Then the runner "module_01" says "3 names · 1 in strings and comments · 1 related — 3 editors"
    And the code of "test_module_01" has "from module_01 import Dragon"
    And the code of "test_module_01" has "class TestDragon(unittest.TestCase):"
    And the pad "story" took the text "# Dragon — a tutorial"
    When I run the runner "test_module_01"
    Then the runner "test_module_01" shows its tests tab saying "1 of 1 passed"
    When I run the feature "brief_proof"
    Then the feature "brief_proof" is red and names "fill in every …"
    When in the pad "story" I replace "*By … and …*" with "*By Ana and Léo*"
    And in the pad "story" I replace "## 🌅 Once upon a time\n\n…" with "## 🌅 Once upon a time\n\nA dragon guards its gold."
    And I run the feature "brief_proof"
    Then the feature "brief_proof" is green

  Scenario: The first 💾 asks for the key right there, finds the bench, and saves
    Given a fake GitHub where "ada" has the bench "agility-26-ada" in "acme"
    And the Agility page "module_02/01_brief.md" is served as written
    When I open the served lesson
    And I wait for the page to be interactive
    And in the runner "module_01" I rename "YOUR_CLASS" to "Dragon"
    And I press 💾 on the runner "module_01"
    Then I am asked for my key, right here
    When I paste the key "ghp_fake_ada" and connect
    Then the device is paired with "acme/agility-26-ada"
    And the bench holds "module_01.py" with "class Dragon:"
    When I press 💾 on the pad "story"
    Then the bench holds "story_01.md" with "# YOUR_CLASS — a tutorial"

  Scenario: The bench's copy comes back; a partner's save is signalled before anything is written
    Given a fake GitHub where "ada" has the bench "agility-26-ada" in "acme"
    And my device is paired with the bench "acme/agility-26-ada" and the key "ghp_fake_ada"
    And the bench already holds "courses/agility/module_02/module_01.py" as
      """
      class Dragon:
          \"\"\"Who it is, in one line.\"\"\"
      """
    And the Agility page "module_02/02_one_class.md" is served as written
    When I open the served lesson
    And I wait for the page to be interactive
    Then the code of "module_01" has "class Dragon:"
    When my partner saves "module_01.py" with "Who it is, in one line." changed to "A dragon who guards its gold."
    And in the runner "module_01" I rename "Dragon" to "Wyvern"
    And I press 💾 on the runner "module_01"
    Then I am told "touch different lines" before anything is saved
    When I answer the save's question with "Merge both"
    Then the bench holds "module_01.py" with "class Wyvern:\n    """A dragon who guards its gold."
    When my partner saves "module_01.py" with "class Wyvern:" changed to "class Drake:"
    And in the runner "module_01" I rename "Wyvern" to "Basilisk"
    And I press 💾 on the runner "module_01"
    Then I am told "You both changed line 1" before anything is saved
    When I answer the save's question with "Take theirs"
    Then the code of "module_01" has "class Drake:"
    And the bench's "module_01.py" is still "class Drake:" there

  Scenario: One class, green — the pair's own class, tested and 🩺 clean
    Given the Agility page "module_02/02_one_class.md" is served as written
    When I open the served lesson
    And I wait for the page to be interactive
    Then the page shows 2 quizzes
    When I answer every quiz right
    And I run the feature "class_proof"
    Then the feature "class_proof" is red and names "attribute(s)"
    When I write into the runner "module_01"
      """
      class Dragon:
          \"\"\"A dragon who guards a hoard.\"\"\"

          def __init__(self, name: str) -> None:
              self.name = name
              self.gold = 0
              self.fire = 3

          @property
          def rich(self) -> bool:
              \"\"\"It has gold.\"\"\"
              return self.gold > 0

          def hoard(self, coins: int) -> None:
              \"\"\"Coins in, one breath of fire out.\"\"\"
              self.gold += coins
              self.fire -= 1
      """
    And I write into the runner "test_module_01"
      """
      import unittest
      from module_01 import Dragon


      class TestDragon(unittest.TestCase):

          def setUp(self) -> None:
              self.smok = Dragon("Smok")

          def test_a_new_dragon_is_poor(self) -> None:
              self.assertFalse(self.smok.rich)

          def test_hoarding_costs_fire(self) -> None:
              self.smok.hoard(10)
              self.assertTrue(self.smok.rich)
              self.assertEqual(self.smok.fire, 2)


      unittest.main()
      """
    And I run the runner "test_module_01"
    Then the runner "test_module_01" shows its tests tab saying "2 of 2 passed"
    When I press 🩺 on the runner "module_01"
    And I press 🩺 on the runner "test_module_01"
    And I run the feature "class_proof"
    Then the feature "class_proof" is green

  Scenario: Two classes — a link one way, 0..1, on a fixture
    Given the Agility page "module_02/03_two_classes.md" is served as written
    When I open the served lesson
    And I wait for the page to be interactive
    Then the page shows 2 quizzes
    When I answer every quiz right
    And I write into the runner "module_01"
      """
      class Dragon:
          \"\"\"A dragon who guards a hoard.\"\"\"

          def __init__(self, name: str) -> None:
              self.name = name
              self.gold = 10

          def give(self, coins: int) -> int:
              \"\"\"Give some gold, as much as it has.\"\"\"
              given = min(coins, self.gold)
              self.gold -= given
              return given


      class Knight:
          \"\"\"A knight who bargains with a dragon (0..1).\"\"\"

          def __init__(self, name: str) -> None:
              self.name = name
              self.dragon: Dragon | None = None
              self.purse = 0

          def bargain(self, coins: int) -> str:
              \"\"\"Both objects make the result.\"\"\"
              if self.dragon:
                  self.purse += self.dragon.give(coins)
              return f"{self.name} has {self.purse}"
      """
    And I write into the runner "test_module_01"
      """
      import unittest
      from module_01 import Dragon, Knight


      class TestBargain(unittest.TestCase):

          def setUp(self) -> None:
              self.smok = Dragon("Smok")
              self.krak = Knight("Krak")
              self.krak.dragon = self.smok

          def test_a_bargain_moves_gold(self) -> None:
              self.assertEqual(self.krak.bargain(4), "Krak has 4")

          def test_no_more_than_the_hoard(self) -> None:
              self.assertEqual(self.krak.bargain(50), "Krak has 10")

          def test_no_dragon_no_gold(self) -> None:
              self.assertEqual(Knight("Ola").bargain(5), "Ola has 0")


      unittest.main()
      """
    And I run the runner "test_module_01"
    Then the runner "test_module_01" shows its tests tab saying "3 of 3 passed"
    When I press 🗺 on the runner "module_01"
    Then the diagram of "module_01" draws "Dragon,Knight"
    And the diagram of "module_01" shows "dragon  0..1"
    When I press 🩺 on the runner "module_01"
    And I press 🩺 on the runner "test_module_01"
    And I run the feature "link_proof"
    Then the feature "link_proof" is green

  Scenario: The second iteration — both ways, robust, and the story ends
    Given the Agility page "module_02/04_conclusion.md" is served as written
    When I open the served lesson
    And I wait for the page to be interactive
    Then the page shows 9 quizzes
    When I answer every quiz right
    And I write into the runner "module_01"
      """
      class Cave:
          \"\"\"A cave that shelters many dragons (*).\"\"\"

          def __init__(self, name: str) -> None:
              self.name = name
              self._dragons: list[Dragon] = []

          @property
          def dragons(self) -> list["Dragon"]:
              \"\"\"A copy, to read, never to change.\"\"\"
              return list(self._dragons)


      class Dragon:
          \"\"\"A dragon, in one cave at most (0..1).\"\"\"

          def __init__(self, name: str) -> None:
              self.name = name
              self.cave: Cave | None = None

          def move_to(self, cave: Cave | None) -> None:
              \"\"\"Leave my cave, join the new one: both sides at once.\"\"\"
              if self.cave:
                  self.cave._dragons.remove(self)
              self.cave = cave
              if cave:
                  cave._dragons.append(self)
      """
    And I write into the runner "test_module_01"
      """
      import unittest
      from module_01 import Cave, Dragon


      class TestCave(unittest.TestCase):

          def setUp(self) -> None:
              self.wawel = Cave("Wawel")
              self.etna = Cave("Etna")
              self.smok = Dragon("Smok")
              self.puff = Dragon("Puff")

          def test_both_sides_know(self) -> None:
              self.smok.move_to(self.wawel)
              self.assertIs(self.smok.cave, self.wawel)
              self.assertEqual(self.wawel.dragons, [self.smok])

          def test_one_cave_many_dragons(self) -> None:
              self.smok.move_to(self.wawel)
              self.puff.move_to(self.wawel)
              self.assertEqual(self.wawel.dragons, [self.smok, self.puff])

          def test_twice_counts_once(self) -> None:
              self.smok.move_to(self.wawel)
              self.smok.move_to(self.wawel)
              self.assertEqual(self.wawel.dragons, [self.smok])

          def test_it_moves(self) -> None:
              self.smok.move_to(self.wawel)
              self.smok.move_to(self.etna)
              self.assertEqual(self.wawel.dragons, [])

          def test_it_leaves(self) -> None:
              self.smok.move_to(self.wawel)
              self.smok.move_to(None)
              self.assertIsNone(self.smok.cave)


      unittest.main()
      """
    And I run the runner "test_module_01"
    Then the runner "test_module_01" shows its tests tab saying "5 of 5 passed"
    When I press 🩺 on the runner "module_01"
    And I press 🩺 on the runner "test_module_01"
    And I run the feature "iteration_proof"
    Then the feature "iteration_proof" is red and names "♻️ 🦠 🍞"
    When in the pad "story" I replace "…" with "A dragon moves.\n\n## ♻️ Refactored\n\nmove_to, extracted.\n\n## 🦠 Infected\n\nCaves that merge.\n\n## 🍞 Murphy\n\nThe dragon left."
    And I run the feature "iteration_proof"
    Then the feature "iteration_proof" is green
