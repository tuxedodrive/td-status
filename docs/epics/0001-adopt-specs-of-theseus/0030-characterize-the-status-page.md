# Characterize the status page

## Narrative
As someone checking whether TuxedoDrive is having trouble, I want what the status page shows written down as evals, so that a replacement page tells me the same things.

Subsystems: Status site (`.upptimerc.yml` `status-website:`; uptime-monitor `site`, `gh-pages`).

## Acceptance Criteria
```gherkin
Feature: Status page

  Scenario: Where and help
    Then the page is served at status.tuxedodrive.dev
    And its navigation has a Support link to engineering@tuxedodrive.com
    And it says provider checks prove reachability only

  Scenario: An incident
    Given Pollen Service has an open status issue and is down
    Then the page lists Pollen Service under Active Incidents
    And only Pollen Service's card has a red left border

  Scenario: No incident
    Given no status issue is open
    Then the page says "All systems are operational"
```

## EARS Specifications
- `PAGE-CON-001`
- `PAGE-E2E-001`
- `PAGE-E2E-002`
- `PAGE-E2E-003`
- `PAGE-E2E-004`
- `PAGE-INV-001`

## Issues
