# Published data

The status data the monitor commits for the page and for badges: `history/`, `api/` and `graphs/`. Characterized from the files the running system last wrote (2026-05-16). Tests: `tests/test_data.py`.

## Contracts
- `DATA-CON-001`: The system shall publish `history/summary.json` with one entry per configured check, in configured order.
- `DATA-CON-002`: The system shall give every summary entry the check's name, URL, icon, slug, status (up, down or degraded), five uptime percentages, five average response times and its daily minutes down.
- `DATA-CON-003`: The system shall publish each check's uptime and response time, overall and for the last day, week, month and year, as shields.io endpoint badges under `api/<slug>/`.

## Invariants
- `DATA-INV-001`: The system shall keep exactly one history file, one api folder and one graphs folder per configured check.
- `DATA-INV-002`: The system shall never publish a probe's response body or headers.
