# Alerts

What the monitor does when a check goes down and comes back. Characterized from the 72 status issues it opened in tuxedodrive/td-status, frozen in `tests/fixtures/alert-issues.json`. Tests: `tests/test_alerts.py`.

## Contracts
- `ALERTS-CON-001`: When the system records a check down, the system shall open an unassigned GitHub issue in tuxedodrive/td-status titled "🛑 <check name> is down" and labelled `status` and the check's slug.
- `ALERTS-CON-002`: When a check with an open status issue is next recorded up, the system shall comment "**Resolved:** <check name> is back up in <commit>" and close the issue.
