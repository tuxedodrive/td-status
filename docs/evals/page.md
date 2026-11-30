# Status page

The public page at status.tuxedodrive.dev, published on the `gh-pages` branch. Characterized from the published files, and from that page rendered in headless Chrome on 127.0.0.1 with the committed data and synthetic GitHub issues. Tests: `tests/test_page.py`.

## Contracts
- `PAGE-CON-001`: The system shall serve the status page at status.tuxedodrive.dev.

## End-to-end

### Help and scope
- `PAGE-E2E-001`: The status page shall show a Support link to `mailto:engineering@tuxedodrive.com` in its navigation, whatever the checks' states.
- `PAGE-E2E-002`: The status page shall say that external provider checks confirm reachability only and do not prove TuxedoDrive credentials or end-to-end business workflows are healthy.

### Incidents
- `PAGE-E2E-003`: While a check has an open status issue, the status page shall list that check by name under Active Incidents.
- `PAGE-E2E-004`: While no status issue is open, the status page shall say "All systems are operational".

## Invariants
- `PAGE-INV-001`: The status page shall mark each check's card with a green left border when it is up, a red one when it is down and an amber one when it is degraded.
