# Support should be on the first phone screen

## Narrative
As someone on a phone who needs help, I want to see the Support link as soon as the page opens, because today it sits off the right edge of a 390 px screen and I would not know it is there.

Backlog: https://github.com/tuxedodrive/td-status/issues/95

## Acceptance Criteria
```gherkin
Feature: Support on a phone

  Scenario: Opening the page on a phone
    Given a 390 × 844 phone viewport
    When I open the status page
    Then the Support link is fully on screen without scrolling
```

## EARS Specifications
- `PAGE-E2E-006`

## Implementation Plan

## Issues
