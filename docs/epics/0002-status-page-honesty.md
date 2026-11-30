# Status page honesty

## Vision
Someone looking at status.tuxedodrive.dev can tell whether the results are current, can reach support from a phone, and can read each check's state without relying on colour.

## Context
JPB answered three product questions from the adoption epic on 2026-11-30: a warning once results are over an hour old ("1hr is fine"), Support visible without scrolling on a phone ("yes"), and each card's state in words ("yes"). The page has none of these today. It has shown 2026-05-16 results as current for six months, because monitoring stopped on 2026-05-17.

## Scope
### In Scope
- The three behaviors below, each with its eval and a test that fails today.
### Out of Scope
- Restarting the stopped monitoring; that is a separate finding in the adoption epic.
- Any design of how the page shows these; stories are built in Redesign System and Development.

## Success Criteria
`PAGE-E2E-005`, `PAGE-E2E-006` and `PAGE-INV-002` pass on the published page, and every adoption eval still passes.

## Dependencies
- The Upptime page is generated from upstream `upptime/status-page`; a change may need its customisation options, a custom status-website package, or a replacement page.

## Open Questions

## Resulting Stories
- [ ] [The page should warn when its results may be out of date](0002-status-page-honesty/0010-warn-when-results-may-be-out-of-date.md)
- [ ] [Support should be on the first phone screen](0002-status-page-honesty/0020-support-on-the-first-phone-screen.md)
- [ ] [Each card should say its state in words](0002-status-page-honesty/0030-state-in-words-on-each-card.md)
