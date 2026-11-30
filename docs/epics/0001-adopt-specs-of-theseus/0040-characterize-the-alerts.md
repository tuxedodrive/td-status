# Characterize the alerts

## Narrative
As the team, we want what happens when a check goes down and recovers written down as evals, so that a replacement alerts us the same way.

Subsystems: Monitor (uptime-monitor `update` opens and closes issues).

## Acceptance Criteria
```gherkin
Feature: Alerts

  Scenario: A check goes down
    When the monitor records a check down
    Then it opens an unassigned issue "🛑 <name> is down" labelled status and the check's slug

  Scenario: The check recovers
    When that check is next recorded up
    Then the monitor comments "**Resolved:** <name> is back up in <commit>" and closes the issue
```

## EARS Specifications
- `ALERTS-CON-001`
- `ALERTS-CON-002`

## Issues
- [ ] **Write Evals** — Nine of the 72 issues were closed by a person before the monitor saw a recovery (#1–#7 during the first configuration, #49–#50 for checks being removed). The test names them; `ALERTS-CON-002` is checked on the other 63.
  - Answer: _..._
