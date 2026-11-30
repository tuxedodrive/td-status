# Each card should say its state in words

## Narrative
As someone who cannot rely on colour, I want to read each check's state (Up, Down or Degraded) on its card, because today only the card's left-border colour shows it.

Backlog: https://github.com/tuxedodrive/td-status/issues/96

## Acceptance Criteria
```gherkin
Feature: State in words

  Scenario: One check down
    Given Pollen Service is down and the other nine checks are up
    When I open the status page
    Then Pollen Service's card says "Down"
    And every other card says "Up"
```

## EARS Specifications
- `PAGE-INV-002`

## Implementation Plan

## Issues
