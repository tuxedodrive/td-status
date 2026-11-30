"""Failing tests for new page behavior (epic 0002, docs/evals/page.md).

These evals describe behavior JPB ruled on 2026-11-30 that the page does not
have yet, so these tests fail until the stories are built. Rendering is the
same loopback-only harness as tests/test_page.py.
"""

import re
import unittest

import upptime_adapter as system
from test_page import POLLEN_DOWN, needs_browser

HOUR_MS = 60 * 60 * 1000
WORDS = {"up": "Up", "down": "Down", "degraded": "Degraded"}


class NewPageBehavior(unittest.TestCase):
    # @spec PAGE-E2E-005
    @needs_browser
    def test_warns_when_the_newest_result_is_over_an_hour_old(self):
        """warns that results may be out of date once the newest is over an hour old (PAGE-E2E-005)"""
        newest = system.newest_result_ms()
        stale = system.render_page([], clock_ms=newest + HOUR_MS + 60_000)
        self.assertRegex(stale["text"], re.compile(r"out of date", re.I))
        fresh = system.render_page([], clock_ms=newest + HOUR_MS - 60_000)
        self.assertNotRegex(fresh["text"], re.compile(r"out of date", re.I))

    # @spec PAGE-E2E-006
    @needs_browser
    def test_shows_support_on_the_first_phone_screen(self):
        """shows the Support link on the first 390 x 844 screen without scrolling (PAGE-E2E-006)"""
        proof = system.render_page([], width=390, height=844)
        self.assertEqual(proof["viewport"], {"width": 390, "height": 844})
        support = proof["support"]
        self.assertIsNotNone(support)
        self.assertTrue(support["visible"])
        self.assertGreaterEqual(support["left"], 0)
        self.assertLessEqual(support["right"], 390)
        self.assertGreaterEqual(support["top"], 0)
        self.assertLessEqual(support["bottom"], 844)

    # @spec PAGE-INV-002
    @needs_browser
    def test_states_each_cards_state_in_words(self):
        """states each check's state in words on its card (PAGE-INV-002)"""
        proof = system.render_page(POLLEN_DOWN, down_slugs={"pollen-service"})
        self.assertEqual(len(proof["cards"]), 10)
        for card in proof["cards"]:
            with self.subTest(card=card["name"]):
                self.assertRegex(card["text"], rf"\b{WORDS[card['state']]}\b")


if __name__ == "__main__":
    unittest.main()
