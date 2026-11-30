# The page should warn when its results may be out of date

## Narrative
As someone checking whether TuxedoDrive is having trouble, I want to be told when the page's results are more than an hour old, because a green page built on old results tells me nothing about now. Today the page has shown 2026-05-16 results as current for six months, which makes this the most urgent story in the epic.

Backlog: https://github.com/tuxedodrive/td-status/issues/94

## Acceptance Criteria
```gherkin
Feature: Out-of-date warning

  Scenario: Results over an hour old
    Given the newest check result is 61 minutes old
    When I open the status page
    Then it warns that its results may be out of date

  Scenario: Results under an hour old
    Given the newest check result is 59 minutes old
    When I open the status page
    Then it shows no out-of-date warning
```

## EARS Specifications
- `PAGE-E2E-005`

## Implementation Plan

## Issues
