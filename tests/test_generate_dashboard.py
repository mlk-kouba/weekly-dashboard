import importlib.util
import pathlib
import unittest
from unittest import mock


REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
MODULE_PATH = REPO_ROOT / "scripts" / "generate_dashboard.py"


spec = importlib.util.spec_from_file_location("generate_dashboard", MODULE_PATH)
generate_dashboard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(generate_dashboard)


class ValidateJiraAccessTests(unittest.TestCase):
    def test_validate_jira_access_checks_dashboard_search_permissions(self):
        with (
            mock.patch.object(generate_dashboard, "jira_post") as jira_post,
            mock.patch.object(generate_dashboard, "jira_get") as jira_get,
        ):
            generate_dashboard.validate_jira_access()

        jira_post.assert_called_once_with(
            "search/jql",
            {
                "jql": 'project in (LEF, LEM) AND created >= "2026-01-01" ORDER BY created DESC',
                "maxResults": 1,
                "fields": ["summary"],
            },
        )
        jira_get.assert_not_called()


def _issue(key, labels=None, parent=None, status="In Progress", assignee=None):
    fields = {
        "summary": key,
        "status": {"name": status, "statusCategory": {"key": "indeterminate"}},
        "labels": labels or [],
        "assignee": {"displayName": assignee} if assignee else None,
        "issuetype": {"name": "Story"},
    }
    if parent:
        fields["parent"] = {"key": parent}
    return {"key": key, "fields": fields}


class TexasEditionSplitTests(unittest.TestCase):
    def test_split_by_epic_label_and_epic_itself(self):
        epics = ["LEM-8474"]
        issues = [
            _issue("LEM-1", parent="LEM-8474"),
            _issue("LEM-2", labels=["TX-Specific"]),
            _issue("LEM-8474"),
            _issue("LEM-3", parent="LEM-9999"),
            _issue("LEM-4"),
        ]
        maintenance, texas = generate_dashboard.split_texas_edition(issues, epics)
        self.assertEqual([i["key"] for i in texas], ["LEM-1", "LEM-2", "LEM-8474"])
        self.assertEqual([i["key"] for i in maintenance], ["LEM-3", "LEM-4"])

    def test_te_jql_clause(self):
        self.assertEqual(
            generate_dashboard.te_jql_clause(["LEM-1", "LEM-2"]),
            '(parent in (LEM-1, LEM-2) OR key in (LEM-1, LEM-2) OR labels in ("TX-Specific"))',
        )


class LefOngoingTests(unittest.TestCase):
    def test_lef_has_no_deadline(self):
        self.assertFalse(generate_dashboard.LEF_HAS_DEADLINE)
        self.assertIsNone(generate_dashboard.active_mvp_label())

    def test_render_has_te_card_and_no_deadline(self):
        all_issues = {
            "LEF": [_issue("LEF-1", assignee="A B")],
            "LEM": [_issue("LEM-3")],
            "TE": [_issue("LEM-1", parent="LEM-8474")],
        }
        html = generate_dashboard.render_html(
            all_issues, "December 2, 2026", generate_dashboard.datetime.date(2026, 12, 2),
            prev_stats={"LEF": {"done": 45}, "LEM": {"done": 49}, "LRF": {"done": 7}},
            prev_slug="261125",
            mvp_totals={"LEM_backlog": 10, "TE_backlog": 5, "LEF_overall_done": 100},
            prev_lef_release_label="AugustPrio",
        )
        self.assertIn("Texas Edition (LEM)", html)
        self.assertIn("Boards: LEF &middot; LEM &middot; TE", html)
        self.assertNotIn("deadline</span>", html)
        self.assertNotIn("Literacy Integration", html)
        self.assertIn("Texas Edition split out to TE this week", html)


if __name__ == "__main__":
    unittest.main()
