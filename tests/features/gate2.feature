Feature: Gate 2 — does the data fit the shape?
  Michel, 2026-12-02, after a talk's four gates ("Pydantic, SHACL, SPARQL, SWRL"): "go gate 2", with
  "flexibility for expressions that might calculate those values, including structurally … escape doors,
  with their own rigor". A setting the model marks of="source" names columns of the part's source; a
  plain name is checked against the source's real columns, an expression ("= …") by what it computes.

  Scenario: A chart that names a column its data lacks says so, and an expression computes its columns
    Given I have a clean browser page
    When I navigate to "/components/chart"
    And I wait for the page to be interactive
    Then the page reports the column "Agee" of "y" on the part "gate_typo"
    And a calm line above the part "gate_typo" says "did you mean Age?"
    And the part "gate_expr" computed its "y" as "Age, Weight"
    And the page reports no column of the part "gate_expr"
