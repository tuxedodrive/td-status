# Characterize the published data

## Narrative
As a consumer of the status data (the page, badges, other tools), I want its files and fields written down as evals, so that a replacement publishes data I can still read.

Subsystems: Publisher (`.upptimerc.yml` `workflowSchedule:`; uptime-monitor `readme`, `response-time`, `graphs`), Drift check.

## Acceptance Criteria
```gherkin
Feature: Published data

  Scenario: Summary
    Then history/summary.json has one entry per configured check, in order, with the same public fields

  Scenario: Badges
    Then each check has ten shields.io endpoint badges under api/<slug>/

  Scenario: Artifacts match the registry
    Then each check has exactly one history file, api folder and graphs folder, and none is stale

  Scenario: Nothing private
    Then no record holds a response body or headers
```

## EARS Specifications
- `DATA-CON-001`
- `DATA-CON-002`
- `DATA-CON-003`
- `DATA-INV-001`
- `DATA-INV-002`

## Issues
