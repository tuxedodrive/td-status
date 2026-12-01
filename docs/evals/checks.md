# Checks

What the monitor probes and how it judges each result. Characterized from `.upptimerc.yml`, the probe workflows and the committed results, as the system ran until 2026-05-17. Tests: `tests/test_checks.py`.

## Contracts
- `CHECKS-CON-001`: The system shall probe exactly ten checks, each by an HTTP GET to its configured URL: Production Application, Edge API, Payments, Email Delivery, SMS Notifications, Authentication, Weather Service, Pollen Service, Hosting Platform and Secrets Management.
- `CHECKS-CON-002`: When a probe returns one of its check's expected status codes, the system shall record the check up.
- `CHECKS-CON-003`: If a probe and both of its retries (after 2 s and 10 s) return no expected status code, then the system shall record the check down in that same run.

## Invariants
- `CHECKS-INV-001`: The system shall never send credentials, custom headers or a request body with a probe.

## Monitors
- `CHECKS-MON-001`: The system shall schedule a probe of every check every 15 minutes.
