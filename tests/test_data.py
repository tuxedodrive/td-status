"""Characterization tests for the DATA area (docs/evals/data.md).

They read what the running monitor last committed (history/, api/, graphs/),
which is the system's own published output.
"""

import unittest

import upptime_adapter as system

SUMMARY_FIELDS = {
    "name", "url", "icon", "slug", "status", "uptime", "uptimeDay", "uptimeWeek", "uptimeMonth",
    "uptimeYear", "time", "timeDay", "timeWeek", "timeMonth", "timeYear", "dailyMinutesDown",
}
HISTORY_FIELDS = {"url", "status", "code", "responseTime", "lastUpdated", "startTime", "generator"}


class PublishedData(unittest.TestCase):
    # @spec DATA-CON-001
    def test_publishes_one_summary_entry_per_check_in_configured_order(self):
        """publishes one summary entry per configured check, in configured order (DATA-CON-001)"""
        self.assertEqual([e["name"] for e in system.summary()], [s["name"] for s in system.registry()])

    # @spec DATA-CON-002
    def test_gives_every_summary_entry_the_same_public_fields(self):
        """gives every summary entry status, uptime and response-time fields (DATA-CON-002)"""
        for entry in system.summary():
            with self.subTest(entry=entry["slug"]):
                self.assertEqual(set(entry), SUMMARY_FIELDS)
                self.assertIn(entry["status"], {"up", "down", "degraded"})
                for key in ("uptime", "uptimeDay", "uptimeWeek", "uptimeMonth", "uptimeYear"):
                    self.assertRegex(entry[key], r"^\d{1,3}\.\d{2}%$")
                for key in ("time", "timeDay", "timeWeek", "timeMonth", "timeYear"):
                    self.assertIsInstance(entry[key], int)

    # @spec DATA-CON-003
    def test_publishes_uptime_and_response_time_badges_per_check(self):
        """publishes ten shields.io endpoint badges per check under api/<slug>/ (DATA-CON-003)"""
        badges = system.badge_files()
        names = {"uptime", "response-time"} | {f"{k}-{p}" for k in ("uptime", "response-time") for p in ("day", "week", "month", "year")}
        for slug in system.artifact_slugs()["api"]:
            for name in names:
                with self.subTest(badge=f"{slug}/{name}"):
                    badge = badges[f"{slug}/{name}.json"]
                    self.assertEqual(set(badge), {"schemaVersion", "label", "message", "color"})
                    self.assertEqual(badge["schemaVersion"], 1)
        self.assertEqual(len(badges), 10 * len(names))

    # @spec DATA-INV-001
    def test_keeps_exactly_one_set_of_artifacts_per_check(self):
        """keeps one history file, api folder and graphs folder per check, none stale (DATA-INV-001)"""
        slugs = {e["slug"] for e in system.summary()}
        self.assertEqual(len(slugs), 10)
        self.assertEqual(system.artifact_slugs(), {"history": slugs, "api": slugs, "graphs": slugs})

    # @spec DATA-INV-002
    def test_never_publishes_response_bodies_or_headers(self):
        """never publishes a response body or headers in a check's record (DATA-INV-002)"""
        for slug, record in system.history_records().items():
            with self.subTest(slug=slug):
                self.assertEqual(set(record), HISTORY_FIELDS)


if __name__ == "__main__":
    unittest.main()
