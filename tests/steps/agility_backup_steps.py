"""The Agility hub = the pairs' template (hubs/agility-26) — run as a pair would."""
import os
import shutil
import subprocess
import sys
import tempfile

from behave import given, then, when

STARTER = os.path.join(os.path.dirname(__file__), "..", "..", "hubs", "agility-26")


def _run(context, *cmd):
    r = subprocess.run(cmd, cwd=context.starter, capture_output=True, text=True, timeout=120)
    return r.stdout + r.stderr


@given("a fresh copy of the Agility starter")
def step_copy(context):
    context.starter = os.path.join(tempfile.mkdtemp(), "repo")
    shutil.copytree(STARTER, context.starter, ignore=shutil.ignore_patterns("__hub.yml", "resources", "__pycache__"))


@then("its unit tests pass, 1 of 1")
def step_units(context):
    out = _run(context, sys.executable, "-m", "unittest", "discover", "-s", "tests", "-t", ".", "-v")
    assert "Ran 1 test" in out and "OK" in out, out


@then('"{word}" is still in "{a}", "{b}" and "{c}"')
def step_placeholder(context, word, a, b, c):
    for f in (a, b, c):
        assert word in open(os.path.join(context.starter, f)).read(), f


@then("its directions say how: the sheet, the template, the name, the robot")
def step_directions(context):
    readme = open(os.path.join(context.starter, "README.md")).read()
    for must in ("class sheet", "Use this template", "agility26-<your-class>", "Private", "Collaborators"):
        assert must in readme, must
    it1 = open(os.path.join(context.starter, "ITERATION_1.md")).read()
    import re, yaml
    wf = yaml.safe_load(re.search(r"```yaml\n(.*?)```", it1, re.S).group(1))
    runs = " ".join(st.get("run", "") for st in wf["jobs"]["tests"]["steps"])
    assert "unittest discover" in runs and "behave" in runs, runs


@given('a fresh copy of the Agility starter, its class renamed "{name}" with a "{method}" method')
def step_copy_renamed(context, name, method):
    step_copy(context)
    p = os.path.join(context.starter, "module_01.py")
    open(p, "w").write(f'''class {name}:
    """Guards the gold."""

    def __init__(self, name: str, gold: int) -> None:
        self.name = name
        self.gold = gold

    def {method}(self, amount: int) -> None:
        self.gold -= amount
''')


@given('the feature "{fname}" written from the guide\'s template')
def step_feature(context, fname):
    open(os.path.join(context.starter, "features", fname), "w").write('''Feature: US_001 Steal the gold
  As a thief
  I want to steal gold from the dragon
  So that I get rich

  Scenario Outline: the gold goes down
    Given a dragon with <gold> gold
    When I steal <amount>
    Then the dragon has <left> gold left

    Examples:
      | gold | amount | left |
      | 10   | 3      | 7    |
''')


@when("behave runs in the copy")
def step_behave(context):
    context.out = _run(context, sys.executable, "-m", "behave", "--no-color")


@then('behave says "{said}" and prints the skeleton "{snippet}"')
def step_behave_said_snippet(context, said, snippet):
    assert said in context.out and snippet in context.out, context.out


@then('behave says "{said}"')
def step_behave_said(context, said):
    assert said in context.out, context.out


@when("the steps are written with parameters, as the guide says")
def step_write_steps(context):
    open(os.path.join(context.starter, "features", "steps", "us_001_steps.py"), "w").write('''from behave import given, when, then

from module_01 import Dragon


@given("a dragon with {gold:d} gold")
def step_dragon(context, gold):
    context.dragon = Dragon("Smaug", gold)


@when("I steal {amount:d}")
def step_steal(context, amount):
    context.dragon.steal(amount)


@then("the dragon has {left:d} gold left")
def step_left(context, left):
    assert context.dragon.gold == left
''')
