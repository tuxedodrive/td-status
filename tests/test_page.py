"""Characterization tests for the PAGE area (docs/evals/page.md).

The static tests read the published site from the gh-pages branch. The browser
tests render that same page in headless Chrome on 127.0.0.1, fed the committed
summary.json (or a synthetic copy) and synthetic GitHub issues; no request
leaves the machine. Without Chrome they are skipped, unless
TD_STATUS_REQUIRE_BROWSER=1 (the full eval suite sets it), when they fail.
"""

import os
import re
import unittest

import upptime_adapter as system

CAVEAT = ("External provider checks are reachability checks unless otherwise stated. They confirm provider "
          "endpoints are responding with expected statuses; they do not prove TuxedoDrive credentials or "
          "end-to-end business workflows are healthy.")
UP_GREEN, DOWN_RED, DEGRADED_AMBER = "#20bf6b", "#eb3b5a", "#f7b731"


def needs_browser(test):
    if system.chrome() or os.environ.get("TD_STATUS_REQUIRE_BROWSER") == "1":
        return test
    return unittest.skip("no Chrome; set TD_STATUS_CHROME or TD_STATUS_REQUIRE_BROWSER=1")(test)


def rgb(hex_colour):
    return "rgb({}, {}, {})".format(*(int(hex_colour[i:i + 2], 16) for i in (1, 3, 5)))


POLLEN_DOWN = [{
    "number": 9001, "title": "🛑 🌸 Pollen Service is down", "state": "open",
    "labels": [{"name": "status"}, {"name": "pollen-service"}], "created_at": "2026-11-30T12:00:00Z",
    "updated_at": "2026-11-30T12:00:00Z", "html_url": "http://127.0.0.1/synthetic", "body": "synthetic",
    "comments": 0, "user": {"login": "synthetic"},
}]


class StatusPage(unittest.TestCase):
    # @spec PAGE-CON-001
    def test_serves_the_page_at_status_tuxedodrive_dev(self):
        """serves the status page at status.tuxedodrive.dev (PAGE-CON-001)"""
        self.assertEqual(system.site_hosts(), {"status.tuxedodrive.dev"})

    # @spec PAGE-E2E-001
    def test_shows_a_support_link_in_the_navigation(self):
        """shows a Support link to engineering@tuxedodrive.com in the navigation (PAGE-E2E-001)"""
        page = system.published_file("index.html")
        nav = re.search(r"<nav.*?</nav>", page, re.S).group(0)
        self.assertRegex(nav, r"<a href=mailto:engineering@tuxedodrive\.com [^>]*>Support</a>")

    # @spec PAGE-E2E-002
    def test_says_provider_checks_prove_reachability_only(self):
        """says provider checks prove reachability, not credentials or workflows (PAGE-E2E-002)"""
        page = re.sub(r"<[^>]+>", "", system.published_file("index.html"))
        self.assertIn(CAVEAT, page)

    # @spec PAGE-E2E-003
    @needs_browser
    def test_lists_an_open_status_issue_under_active_incidents(self):
        """lists a check with an open status issue under Active Incidents (PAGE-E2E-003)"""
        proof = system.render_page(POLLEN_DOWN, down_slugs={"pollen-service"})
        self.assertEqual(proof["incidents"], 1)
        self.assertIn("🌸 Pollen Service is down", proof["text"])
        self.assertNotIn("All systems are operational", proof["text"])

    # @spec PAGE-E2E-004
    @needs_browser
    def test_says_all_systems_operational_when_no_status_issue_is_open(self):
        """says All systems are operational when no status issue is open (PAGE-E2E-004)"""
        proof = system.render_page([])
        self.assertIn("All systems are operational", proof["text"])
        self.assertEqual(proof["incidents"], 0)

    # @spec PAGE-INV-001
    @needs_browser
    def test_marks_each_card_green_when_up_and_red_when_down(self):
        """marks each check's card green when up and red when down (PAGE-INV-001)"""
        proof = system.render_page(POLLEN_DOWN, down_slugs={"pollen-service"})
        self.assertEqual(len(proof["cards"]), 10)
        for card in proof["cards"]:
            with self.subTest(card=card["name"]):
                self.assertEqual(card["borderLeft"], rgb(DOWN_RED if card["state"] == "down" else UP_GREEN))
        self.assertEqual([c["state"] for c in proof["cards"]].count("down"), 1)
        for theme in ("themes/light.css", "themes/dark.css"):
            css = system.published_file(theme)
            self.assertIn(f"--degraded-border-left-color: {DEGRADED_AMBER};", css)


if __name__ == "__main__":
    unittest.main()
