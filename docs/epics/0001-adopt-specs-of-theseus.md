# Adopt Specs of Theseus

## Vision
Write down, as evals, what the status service does today, so any replacement (such as the td-meta#176 clean-room candidates) is judged against the real app's behavior rather than against a grading script nobody reviewed.

## Context
td-meta#176 regrew a status service from prose (run 006) and from numbered obligations (run 007). Run 007's browser stages failed on three checks that no contract stated: a `.state` font of at least 16px, every `[data-service-id]` element counted as a card, and state colour read from text only. The grader was the real spec. Specs of Theseus says evals are the spec, so this epic reads the first evals out of the existing app.

The existing app is Upptime: `.upptimerc.yml` drives `upptime/uptime-monitor` (v1.41.0 every 15 minutes in `upptime-checks.yml`, v1.41.3 every 4 hours in `uptime.yml`), which probes ten URLs, commits `history/`, `api/` and `graphs/` to main and opens GitHub issues; `site.yml` publishes a Sapper page to `gh-pages`, which fetches `history/summary.json` and status issues from GitHub in the browser.

Survey of edges: probes to ten HTTP endpoints (2 first-party, 8 providers); committed data files and shields.io badge JSON; the page at status.tuxedodrive.dev; GitHub issues as alerts; an email alert declared in config. Existing protection: `scripts/validate-upptime-config.py` (run by `config-validation.yml` on every push) checks the service count comment, the check cron against the workflow, and artifact folders against the registry. There was no test directory. Thin areas: nothing exercised probe judgment, the page, or alerts.

Survey of state: no check result has been committed since 2026-05-17. Since then `Upptime Checks` and `Uptime CI` end `action_required` and `Summary CI` and `Static Site CI` fail daily. The page still shows the 2026-05-16 results with no age warning. Characterization therefore pins the behavior the system showed while it ran.

Fate of the three hidden grader checks, from rendering the real page: (1) `.state` font of at least 16px is dropped; the real page has no `.state` element and no state word on its cards, and no one stated a size, so legibility waits on product question P5. (2) "every `[data-service-id]` is a card" becomes `DATA-CON-001` and the ten-card count in `PAGE-INV-001`; which elements are cards is the adapter's business, not the eval's. (3) "colour read from text" becomes `PAGE-INV-001` on what the real page colours (each card's left border); where the colour sits is left to the implementation.

## Scope
### In Scope
- One Characterize story per product area: checks, published data, status page, alerts.
- `@subsystem` comments, tool commands in `AGENTS.md`, eval files and characterization tests.
### Out of Scope
- Any behavior change, workflow change, production change, real probe, notification or deployment.
- The run 006 and run 007 candidates; they are judged against these evals later.

## Success Criteria
Every marked subsystem is covered by a Characterize story, every eval has a passing test, and `scripts/check-eval-links.sh` passes.

## Dependencies
- A local Chrome for the three browser-rendered page evals. Upstream `upptime/uptime-monitor` source at v1.41.0 and v1.41.3 for one source-read eval.

## Open Questions
- [ ] **Survey** — Monitoring stopped on 2026-05-17 (runs end `action_required`; Summary and Static Site CI fail daily), so the public page has shown six-month-old results as current. This looks unintended. Offer: a story to restore the scheduled runs, ranked by the PM.
  - Answer: _..._
- [ ] **Survey** — Five settings in `.upptimerc.yml` are read by nothing: `checkKeywords` (the Production Application check never requires "healthy"), per-site `timeout: 5000` (the engine uses 10 s connect / 30 s total on v1.41.0 and 30 s / 60 s on v1.41.3), `threshold: 5` (so the README's "up to about 75 minutes" is wrong), `colors`, and the `notifications` block (real issue titles are "🛑 … is down", unassigned). The evals pin what runs. Offer: a story to make the config and README say what runs.
  - Answer: _..._
- [ ] **Survey** — Email alerts need `NOTIFICATION_EMAIL*` repository secrets; this seat cannot list secrets, so whether any alert email was ever sent is unknown. No eval covers email.
  - Answer: _..._
- [ ] **Survey** — At 390 px wide the navigation overflows and the Support link sits at x≈687, off screen; the address appears in the intro text, but not as a link. See product question P3.
  - Answer: _..._
- [ ] **Survey** — The page's "All systems are operational" banner comes from open status issues, while the cards come from `summary.json`. With checks down but no issue open, the page shows red cards under "All systems are operational" (seen in a synthetic render).
  - Answer: _..._
- [ ] **Survey** — The validator's `slugify` differs from Upptime's for names containing "APIs" (Upptime: `code-repository-ap-is`). No current check is affected.
  - Answer: _..._
- [ ] **Record Tools** — No property-testing or mutation-testing tool exists for this repo. Proposal: none until a story changes code here; the eval tests are characterization tests over config and committed output. The developer decides.
  - Answer: _..._
- [x] **Product P1** — How old may the newest published result be before the page must say it may be out of date? Today the page never says so. Recommended: one hour (four missed 15-minute runs).
  - Answer (JPB, 2026-11-30): "1hr is fine". New story: [The page should warn when its results may be out of date](0002-status-page-honesty/0010-warn-when-results-may-be-out-of-date.md), eval `PAGE-E2E-005`.
- [x] **Product P2** — Should one failed run (a probe plus two quick retries) mark a check down, or should it take several runs in a row? Today one run does; the README says five. Recommended: keep one run and correct the README.
  - Answer (JPB, 2026-11-30): "keep one and update readme". `CHECKS-CON-003` stands; the README now says one failed run marks a check down, and the unread `threshold: 5` is removed from `.upptimerc.yml` with a comment saying why.
- [x] **Product P3** — Must the Support link be visible without scrolling on a phone? Today it is off screen at 390 px. Recommended: yes, as a new story with its own eval.
  - Answer (JPB, 2026-11-30): "yes". New story: [Support should be on the first phone screen](0002-status-page-honesty/0020-support-on-the-first-phone-screen.md), eval `PAGE-E2E-006`.
- [x] **Product P4** — May the public data name the URLs we probe? Today summary.json, history files and issue bodies publish all ten, including the two first-party /health URLs; the run 006 contract forbade it. Recommended: yes, they are unauthenticated public endpoints.
  - Answer (JPB, 2026-11-30): "allow. reconcile contract". Recorded in `docs/decisions/probe-urls-public.yml` (approved_by JPB 2026-11-30), which supersedes the run 006 contract's two clauses and run 007's `status.service.I4`.
- [x] **Product P5** — Must each card say its state in words, not only by border colour? Today only the incident list uses words ("is down"). Recommended: yes, as a new story with its own eval.
  - Answer (JPB, 2026-11-30): "yes". New story: [Each card should say its state in words](0002-status-page-honesty/0030-state-in-words-on-each-card.md), eval `PAGE-INV-002`.

## Resulting Stories
- [ ] [Characterize the checks](0001-adopt-specs-of-theseus/0010-characterize-the-checks.md)
- [ ] [Characterize the published data](0001-adopt-specs-of-theseus/0020-characterize-the-published-data.md)
- [ ] [Characterize the status page](0001-adopt-specs-of-theseus/0030-characterize-the-status-page.md)
- [ ] [Characterize the alerts](0001-adopt-specs-of-theseus/0040-characterize-the-alerts.md)
