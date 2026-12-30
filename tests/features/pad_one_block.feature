Feature: ☰ The pad opens one block at a time
  Michel, 2026-12-30: "we need a folding r/o mode for the editor in the pad to hide
  complexity and also to avoid copy/pasting a lot of text from other ai. Modes should be
  configurable, and even constrained"; "in one mode, only one block should be allowed in that
  small editor. Add, remove, and d&d should be allowed. Keyboard shortcuts should let us
  navigate between blocks".

  Background:
    Given I have a clean browser page
    When I navigate to "/components/mdpad"
    And I wait for the page to be interactive
    And I wait for the selector "[data-lc-id='one_pad'] .lc-mdpad-row"

  Scenario: The list shows every block, and only the open one as text
    Then the "one_pad" list reads "Call list | Six people to call before Thursday. | dataset | People | 📞 Call"
    And the "one_pad" window shows "# Call list" alone
    When I open the block "📞 Call" of the "one_pad" pad
    Then the "one_pad" window shows the button with its Python, alone

  Scenario: The keyboard walks the blocks, from the list and from the text
    When I focus the block "Call list" of the "one_pad" pad
    And I press the keys "ArrowDown, ArrowDown, ArrowDown, Enter"
    Then the open block of the "one_pad" pad is "People"
    When I press the keys "ArrowDown, ArrowDown"
    Then the open block of the "one_pad" pad is "📞 Call"
    When I press the keys "ArrowUp"
    Then the open block of the "one_pad" pad is "People"
    When I press the keys "Escape"
    Then no block of the "one_pad" pad is open, and "People" has the focus

  Scenario: Typing, selecting all and deleting stay inside the open block
    When I open the block "Six people to call before Thursday." of the "one_pad" pad
    And I press the keys "ControlOrMeta+a, Backspace, Backspace, Backspace"
    And I type "Seven people." in the pad
    Then the "one_pad" list reads "Call list | Seven people. | dataset | People | 📞 Call"
    When I undo until the "one_pad" pad holds "Six people to call"
    Then the "one_pad" list reads "Call list | Six people to call before Thursday. | dataset | People | 📞 Call"

  Scenario: A paste of several blocks is refused, a single one is taken
    When I open the block "Six people to call before Thursday." of the "one_pad" pad
    And I paste "One|Two|Three" as blocks in the pad
    Then the "one_pad" pad says "This holds 3 blocks"
    And the "one_pad" list reads "Call list | Six people to call before Thursday. | dataset | People | 📞 Call"
    When I press the keys "ControlOrMeta+a"
    And I paste "One" as blocks in the pad
    Then the "one_pad" list reads "Call list | One | dataset | People | 📞 Call"

  Scenario: Adding: + on the list, or Enter twice at the end of a block
    When I focus the block "Call list" of the "one_pad" pad
    And I press the keys "+"
    And I type "First" in the pad
    And I press the keys "Enter, Enter"
    And I type "Second" in the pad
    Then the "one_pad" list reads "Call list | First | Second | Six people to call before Thursday. | dataset | People | 📞 Call"
    When I press the keys "Enter, Enter, Escape"
    Then the "one_pad" list reads "Call list | First | Second | Six people to call before Thursday. | dataset | People | 📞 Call"
    And the "one_pad" pad's text has no hole

  Scenario: Removing a block others read from asks once more, and undo brings it back
    When I focus the block "dataset" of the "one_pad" pad
    And I press the keys "Delete"
    Then the "one_pad" pad says "1 block reads from this one"
    When I press the keys "Delete"
    Then the "one_pad" list reads "Call list | Six people to call before Thursday. | People | 📞 Call"
    When I press the keys "ControlOrMeta+z"
    Then the "one_pad" list reads "Call list | Six people to call before Thursday. | dataset | People | 📞 Call"

  Scenario: Moving, by key and by hand
    When I focus the block "📞 Call" of the "one_pad" pad
    And I press the keys "Alt+ArrowUp"
    Then the "one_pad" list reads "Call list | Six people to call before Thursday. | dataset | 📞 Call | People"
    When I drag the block "📞 Call" onto "Call list" in the "one_pad" pad
    Then the "one_pad" list reads "📞 Call | Call list | Six people to call before Thursday. | dataset | People"
    And the "one_pad" pad's text has no hole

  Scenario: Full text is one press away, and back
    When I switch the mode of the "one_pad" pad
    Then the "one_pad" pad shows its whole text
    When I switch the mode of the "one_pad" pad
    Then the "one_pad" pad shows its list

  Scenario: One named block: the rest stays as the lesson wrote it
    Then the "only_pad" pad opens on "📞 Call" and offers no other block, no ＋, no ✕, no mode
    When I ask the "only_pad" pad to take a code card's lines
    Then the "only_pad" pad says "changes here"
    And the "only_pad" list reads "Call list | 📞 Call"

  Scenario: Read only: every block opens, none changes
    When I open the block "A pad to look at." of the "read_pad" pad
    Then the "read_pad" pad shows to read "A pad to look at."
    When I type "x" in the pad
    And I ask the "read_pad" pad to take a code card's lines
    Then the "read_pad" list reads "Read me | A pad to look at."
    And the "read_pad" pad says "This pad is to read"

  Scenario: Every row shows its id, and each block folds by itself, to read
    Michel, 2026-12-30: "every folded block should expose its id, and be independently
    foldable/unfoldable".
    Then the "one_pad" ids read "#people | #people_grid | #call_btn"
    When I unfold the block "dataset" of the "one_pad" pad
    And I unfold the block "People" of the "one_pad" pad
    And I open the block "📞 Call" of the "one_pad" pad
    Then the "one_pad" pad shows to read "Nguyen,campus"
    And the "one_pad" pad shows to read "[People](#)"
    And the open block of the "one_pad" pad is "📞 Call"
    When I unfold the block "dataset" of the "one_pad" pad
    Then the "one_pad" pad no longer shows to read "Nguyen,campus"
    And the "one_pad" pad shows to read "[People](#)"
    When I click "[People](#)" where it is read in the "one_pad" pad
    Then the open block of the "one_pad" pad is "People"
    When I press the keys "Escape, ArrowUp, ArrowRight"
    Then the "one_pad" pad shows to read "Nguyen,campus"
    When I press the keys "ArrowLeft"
    Then the "one_pad" pad no longer shows to read "Nguyen,campus"

  Scenario: A pad without edit= is the pad as it was: whole text, scrolling, in its own place
    The list's styles once matched every pad: the text lay over its neighbours and did not scroll.
    Then the "pad_demo" pad keeps its plain editor
