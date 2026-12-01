"""Characterization tests for the CHECKS area (docs/evals/checks.md)."""

import unittest

import upptime_adapter as system

TEN_CHECKS = [
    ("🚗 Production Application", "https://tuxedodrive.com/health", [200]),
    ("📡 Edge API", "https://api.tuxedodrive.com/health", [200]),
    ("💰 Payments", "https://api.stripe.com/v1/charges", [400, 401]),
    ("📬 Email Delivery", "https://api.postmarkapp.com/deliverystats", [401, 422]),
    ("💬 SMS Notifications", "https://api.twilio.com/", [200, 401, 403]),
    ("🔑 Authentication", "https://accounts.google.com/.well-known/openid-configuration", [200]),
    ("🌤️ Weather Service", "https://api.openweathermap.org/data/2.5/weather", [401]),
    ("🌸 Pollen Service", "https://pollen.googleapis.com/v1/forecast:lookup", [403]),
    ("🚀 Hosting Platform", "https://status.render.com/", [200]),
    ("🛡️ Secrets Management", "https://api.doppler.com/", [200, 302, 400, 401]),
]


class Checks(unittest.TestCase):
    # @spec CHECKS-CON-001
    def test_probes_exactly_the_ten_configured_checks_by_get(self):
        """probes exactly the ten configured checks, each by GET to its URL (CHECKS-CON-001)"""
        sites = system.registry()
        self.assertEqual([(s["name"], s["url"]) for s in sites], [(n, u) for n, u, _ in TEN_CHECKS])
        self.assertEqual({s.get("method", "GET") for s in sites}, {"GET"})

    # @spec CHECKS-CON-002
    def test_records_up_when_the_code_is_one_of_the_expected_codes(self):
        """records a check up when its code is one of its expected codes (CHECKS-CON-002)"""
        expected = {n: codes for n, _, codes in TEN_CHECKS}
        self.assertEqual({s["name"]: s["expectedStatusCodes"] for s in system.registry()}, expected)
        # Observed output: every committed result the monitor wrote agrees with the rule.
        by_url = {u: codes for _, u, codes in TEN_CHECKS}
        records = system.history_records()
        self.assertEqual(len(records), 10)
        for slug, record in records.items():
            with self.subTest(slug=slug):
                self.assertEqual(record["status"] == "up", record["code"] in by_url[record["url"]])

    # @spec CHECKS-CON-003
    def test_records_down_in_the_same_run_after_two_failed_retries(self):
        """records a check down in the run whose probe and two retries fail (CHECKS-CON-003)"""
        # The engine is upptime/uptime-monitor; this behavior is its update.ts at the
        # pinned version (retries after 2 s and 10 s at lines 632-667 of v1.46.5 src/update.ts;
        # no threshold key read).
        # A version bump must re-characterize, so the pin is part of the eval.
        self.assertEqual(system.engine_versions(), {"v1.46.5"})
        # Not executed here: running the engine needs GitHub credentials. The pin is
        # what this test can hold; issue durations cannot show the absence of a
        # threshold, so they are not used as evidence.

    # @spec CHECKS-INV-001
    def test_never_sends_credentials_headers_or_a_body(self):
        """never sends credentials, headers or a request body with a probe (CHECKS-INV-001)"""
        for site in system.registry():
            with self.subTest(site=site["name"]):
                self.assertNotIn("@", site["url"].split("/")[2])
                forbidden = {"headers", "body"} | {k for k in site if k.startswith("__dangerous__")}
                self.assertFalse(forbidden & set(site))
                self.assertNotIn("$", site["url"])  # no secret substitution in the URL

    # @spec CHECKS-MON-001
    def test_schedules_checks_every_fifteen_minutes(self):
        """schedules a probe of every check every 15 minutes (CHECKS-MON-001)"""
        declared, workflow = system.check_schedule()
        self.assertEqual((declared, workflow), ("*/15 * * * *", "*/15 * * * *"))


if __name__ == "__main__":
    unittest.main()
