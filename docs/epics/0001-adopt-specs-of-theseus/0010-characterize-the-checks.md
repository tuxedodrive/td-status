# Characterize the checks

## Narrative
As the team, we want the checks the monitor runs and how it judges them written down as evals, so that a replacement monitor probes the same things and agrees on up and down.

Subsystems: Monitor (`.upptimerc.yml` `sites:`; uptime-monitor `update`), Drift check (`scripts/validate-upptime-config.py`).

## Acceptance Criteria
```gherkin
Feature: Checks

  Scenario: The registry
    Given the configured checks
    Then the monitor probes ten URLs, each by GET, with no credentials, headers or body

  Scenario: An expected code
    When a probe returns one of its check's expected codes
    Then the check is recorded up

  Scenario: No expected code
    When a probe and both immediate retries return no expected code
    Then the check is recorded down in that run

  Scenario: Cadence
    Then a probe of every check is scheduled every 15 minutes
```

## EARS Specifications
- `CHECKS-CON-001`
- `CHECKS-CON-002`
- `CHECKS-CON-003`
- `CHECKS-INV-001`
- `CHECKS-MON-001`

## Issues
- [ ] **Write Evals** — `CHECKS-CON-003` cannot be run here: the engine needs GitHub credentials and commits to main. Its test holds the engine version pins, and the eval text comes from reading `src/update.ts` at v1.41.0 (lines 496–511) and v1.41.3, re-read at v1.46.5 (lines 632–667) after the 2026-11-30 engine bump: same rule, retries now wait 2 s and 10 s. Accept this as the proof, or ask for a harness?
  - Answer: _..._
