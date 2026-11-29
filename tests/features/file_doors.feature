Feature: A file on the page has two doors to the visitor's device
  Michel, 2026-11-28: "a user to be able to upload the file … a visual
  component … other component on the same page could use a knob called source
  to point out to that upload component", then "why not merge all of them in
  just one component? … in file a upload and a download knobs", "go file,
  with a small button too to pick the file from the finder or explorer", then
  "I like download better, and an icon is even better (with tooltip or longtap
  showing the label)". One part, the file that already existed: upload brings
  a file in (an icon or a drop), download takes it out, and whatever names it
  as source follows. Nothing leaves the browser.

  Scenario: The page's own file shows both doors, and the table reads it
    Given I have a clean browser page
    When I navigate to "/components/file"
    And I wait for the page to be interactive
    Then the file "my_dogs" offers "Upload a file, Download dogs.csv"
    And the buttons of the file "my_dogs" are icons, their labels kept for a tooltip
    And the file "my_dogs" shows "Biscuit,Beagle,3"
    And the grid "dog_rows" shows 2 rows

  Scenario: A file chosen from the device replaces it; the table and Python follow
    Given I have a clean browser page
    When I navigate to "/components/file"
    And I wait for the page to be interactive
    And I bring the file "shelter.csv" into "my_dogs" holding:
      """
      name,breed,age
      Nova,Husky,2
      Rex,Boxer,7
      Luna,Poodle,4
      """
    Then the file "my_dogs" says "✓ shelter.csv"
    And the file "my_dogs" shows "Rex,Boxer,7"
    And the file "my_dogs" shows no "Biscuit"
    And the grid "dog_rows" shows 3 rows
    When I click Run in the "count_dogs" editor
    Then the "count_dogs" editor's output ends with "3 dogs, first line: name,breed,age"
    When on the file "my_dogs" I press "Back to the page's own"
    Then the file "my_dogs" shows "Biscuit,Beagle,3"
    And the grid "dog_rows" shows 2 rows

  Scenario: A file dropped on the box is taken the same way
    Given I have a clean browser page
    When I navigate to "/components/file"
    And I wait for the page to be interactive
    And I drop the file "one.csv" on "my_dogs" holding:
      """
      name,breed,age
      Solo,Corgi,9
      """
    Then the file "my_dogs" says "✓ one.csv"
    And the grid "dog_rows" shows 1 rows

  Scenario: A kind the file does not accept is refused, and nothing changes
    Given I have a clean browser page
    When I navigate to "/components/file"
    And I wait for the page to be interactive
    And I drop the file "notes.txt" on "my_dogs" holding:
      """
      not a table
      """
    Then the file "my_dogs" says "notes.txt is not one of .csv"
    And the file "my_dogs" shows "Biscuit,Beagle,3"
    And the grid "dog_rows" shows 2 rows

  Scenario: Download hands the file to the device; a result file carries its source
    Given I have a clean browser page
    And this browser has no Save-as dialog
    When I navigate to "/components/file"
    And I wait for the page to be interactive
    And I bring the file "shelter.csv" into "my_dogs" holding:
      """
      name,breed,age
      Nova,Husky,2
      Rex,Boxer,7
      """
    Then the grid "dog_rows" shows 2 rows
    When I save the file "my_dogs" to my device
    Then my device holds "dogs.csv" with "Rex,Boxer,7"
    And the file "seniors_file" shows "Rex,7"
    When I save the file "seniors_file" to my device
    Then my device holds "seniors.csv" with "Rex,7"
    And my device's file holds no "Nova"
    And the file "seniors_file" offers no way in

  Scenario: A pad that names a file as its source absorbs what the visitor brings
    Given I have a clean browser page
    When I navigate to "/components/file"
    And I wait for the page to be interactive
    And I bring the file "mine.md" into "my_page" holding:
      """
      # My own page

      Brought from my device.
      """
    Then the file "my_page" says "✓ mine.md"
    And the pad "absorbed" took the text "Brought from my device."
    And the pad "absorbed" renders the heading "My own page"

  Scenario: The component page proves itself
    Given I have a clean browser page
    When I navigate to "/components/file"
    And I wait for the page to be interactive
    And I run the page's embedded features
    Then every embedded feature passes

  Scenario: On a touch screen, a long press says what an icon does, and does nothing else
    Given I have a clean browser page
    When I navigate to "/components/file"
    And I wait for the page to be interactive
    And I hold a finger on the "Download dogs.csv" icon of the file "my_dogs"
    Then the file "my_dogs" says "Download dogs.csv"
    And nothing was downloaded
