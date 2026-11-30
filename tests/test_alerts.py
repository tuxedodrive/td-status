"""Characterization tests for the ALERTS area (docs/evals/alerts.md).

They read the status issues the running monitor opened and closed, frozen in
tests/fixtures/alert-issues.json (the fixture names its producer).
"""

import re
import unittest

import upptime_adapter as system


class Alerts(unittest.TestCase):
    # @spec ALERTS-CON-001
    def test_opens_a_labelled_unassigned_issue_when_a_check_goes_down(self):
        """opens an issue "🛑 <name> is down", labelled status and the slug, unassigned (ALERTS-CON-001)"""
        issues = system.alert_issues()
        self.assertGreater(len(issues), 0)
        slug_of = {e["name"]: e["slug"] for e in system.summary()}
        for issue in issues:
            with self.subTest(issue=issue["number"]):
                name = re.fullmatch(r"🛑 (.+) is down", issue["title"]).group(1)
                self.assertEqual(issue["labels"][0], "status")
                self.assertEqual(len(issue["labels"]), 2)
                if name in slug_of:  # checks since retired keep their own slug
                    self.assertEqual(issue["labels"][1], slug_of[name])
                self.assertEqual(issue["assignees"], [])

    # @spec ALERTS-CON-002
    def test_comments_and_closes_the_issue_when_the_check_is_back_up(self):
        """comments "**Resolved:** <name> is back up in <commit>" and closes the issue (ALERTS-CON-002)"""
        issues = system.alert_issues()
        closed_by_hand = {i["number"] for i in issues if not i["first_comment"].startswith("**Resolved:**")}
        # People closed these before the monitor saw a recovery: #1-#7 while fixing the
        # first configuration, #49-#50 for checks being removed.
        self.assertEqual(closed_by_hand, {1, 2, 3, 4, 5, 6, 7, 49, 50})
        for issue in issues:
            if issue["number"] in closed_by_hand:
                continue
            with self.subTest(issue=issue["number"]):
                name = issue["title"][2:-len(" is down")]
                self.assertEqual(issue["state"], "closed")
                self.assertRegex(issue["first_comment"], rf"^\*\*Resolved:\*\* {re.escape(name)} is back up in \[`[0-9a-f]{{7}}`$")


if __name__ == "__main__":
    unittest.main()
