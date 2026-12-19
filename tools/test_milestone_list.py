"""Unit tests for core/.squad/tools/milestone-list.py: run `python3 -m unittest discover tools`."""
import contextlib
import importlib.util
import io
import os
import sys
import unittest
from unittest import mock

sys.dont_write_bytecode = True
SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "core", ".squad", "tools", "milestone-list.py")
_SPEC = importlib.util.spec_from_file_location("milestone_list", SCRIPT)
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)

REPO = "owner/app"


def milestone(title, state="open", description="", opened=0, closed=0, number=None):
    found = {"title": title, "state": state, "description": description, "open_issues": opened,
             "closed_issues": closed, "due_on": "2026-01-01T00:00:00Z"}
    if number is not None:
        found["number"] = number
    return found


class FakeGitHub:
    """A `gh api` stand-in: the milestones in pages, the issues by number, and the closed issues of a milestone by its
    number (`closed`)."""

    def __init__(self, found=(), issues=None, fail=False, closed=None):
        self.found = list(found)
        self.issues = issues or {}
        self.fail = fail
        self.closed = closed or {}
        self.paths = []

    def __call__(self, path):
        self.paths.append(path)
        if self.fail:
            raise tool.GitHubError("gh api: HTTP 404")
        if "/milestones?" in path:
            page = int(path.rsplit("page=", 1)[1])
            return self.found[(page - 1) * tool.PER_PAGE:page * tool.PER_PAGE]
        if "/issues?milestone=" in path:
            page = int(path.rsplit("page=", 1)[1])
            number = int(path.split("milestone=", 1)[1].split("&", 1)[0])
            return self.closed.get(number, [])[(page - 1) * tool.PER_PAGE:page * tool.PER_PAGE]
        return self.issues[int(path.rsplit("/", 1)[1])]


def run(fetch, *argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = tool.main(list(argv), fetch=fetch)
    return code, out.getvalue(), err.getvalue()


class TestMilestoneList(unittest.TestCase):
    def test_a_repository_without_any_milestone_skips_the_mode(self):
        code, out, _ = run(FakeGitHub(), "--repo", REPO, "--issue", "7")
        self.assertEqual(code, 0)
        self.assertIn("Milestones ever: no", out)
        self.assertIn("log the skip", out)
        self.assertNotIn("Issue #7", out, "no milestone to read when the repository never had one")

    def test_closed_milestones_count_as_ever_had(self):
        code, out, _ = run(FakeGitHub([milestone("1.0", state="closed")]), "--repo", REPO)
        self.assertEqual(code, 0)
        self.assertIn("Milestones ever: yes (0 open, 1 closed)", out)
        self.assertIn("Open milestones: none (a new one needs the Product Manager)", out)

    def test_open_milestones_with_description_and_counts_in_version_order(self):
        found = [milestone("1.10"), milestone("1.4.1", description="Patch:\n  table\nfixes", opened=2, closed=3),
                 milestone("1.4"), milestone("1.5"), milestone("0.9", state="closed")]
        code, out, _ = run(FakeGitHub(found), "--repo", REPO)
        self.assertEqual(code, 0)
        titles = [line.split("\"")[1] for line in out.splitlines() if line.startswith("- ")]
        self.assertEqual(titles, ["1.4", "1.4.1", "1.5", "1.10"], f"got {titles}")
        self.assertIn("- \"1.4.1\" — Patch: table fixes (open 2, closed 3)", out)
        self.assertIn("- \"1.4\" — no description (open 0, closed 0)", out)
        self.assertNotIn("2026-01-01", out, "due dates are never printed")

    def test_a_milestone_below_finished_work_of_a_higher_one_is_marked_passed(self):
        # Template#538: fixes assigned to it would ship in a smaller release than the finished work of the higher one.
        found = [milestone("1.0.1", opened=1), milestone("1.1", opened=2, closed=4), milestone("1.2", opened=3)]
        _, out, _ = run(FakeGitHub(found), "--repo", REPO)
        lines = {line.split("\"")[1]: line for line in out.splitlines() if line.startswith("- ")}
        self.assertIn('passed by the finished work of "1.1"', lines["1.0.1"])
        self.assertNotIn("passed by", lines["1.1"], "the milestone with the finished work is not passed")
        self.assertNotIn("passed by", lines["1.2"], "a higher milestone without finished work is open")

    def test_an_issue_of_a_later_milestone_asks_for_the_product_manager_while_an_earlier_one_has_open_issues(self):
        # F1-Telemetry#788: an issue of a later milestone is run by mistake while an earlier one is still open.
        found = [milestone("1.19.2", opened=3), milestone("1.20", opened=2), milestone("1.18", opened=0)]
        issues = {5: {"milestone": {"title": "1.20"}}, 6: {"milestone": {"title": "1.19.2"}}, 7: {"milestone": None}}
        _, out, _ = run(FakeGitHub(found, issues), "--repo", REPO, "--issue", "5")
        self.assertIn('Intake: issue #5 is in "1.20", above the open milestone "1.19.2" (3 open issues): ask the '
                      "Product Manager once", out)
        for number in (6, 7):
            _, out, _ = run(FakeGitHub(found, issues), "--repo", REPO, "--issue", str(number))
            self.assertNotIn("Intake:", out, f"issue {number}: the lowest milestone, or none")

    def test_a_new_milestone_may_only_go_above_the_highest_one_with_closed_issues(self):
        # Template#538: closed (released) milestones count too.
        found = [milestone("1.0", state="closed", closed=5), milestone("1.1", opened=2, closed=1),
                 milestone("1.2", opened=3)]
        _, out, _ = run(FakeGitHub(found), "--repo", REPO)
        self.assertIn('New milestones: only above "1.1"', out)
        _, out, _ = run(FakeGitHub([milestone("1.0", opened=1)]), "--repo", REPO)
        self.assertIn("New milestones: any place", out)
        _, out, _ = run(FakeGitHub([milestone("2.0", state="closed", closed=2), milestone("1.0", opened=1)]),
                        "--repo", REPO)
        self.assertIn('New milestones: only above "2.0"', out, "a release above every open milestone")

    def test_a_title_without_a_number_passes_no_version(self):
        # Review of #542: `Backlog` sorted above every version and marked them all passed.
        found = [milestone("1.4", opened=1), milestone("Backlog", opened=5, closed=3)]
        _, out, _ = run(FakeGitHub(found), "--repo", REPO)
        self.assertNotIn("passed by", out)
        self.assertIn("New milestones: any place", out)

    def test_a_released_milestone_above_an_open_one_passes_it(self):
        # Review of #542: only open milestones above were read.
        found = [milestone("1.5", opened=2), milestone("2.0", state="closed", closed=5)]
        _, out, _ = run(FakeGitHub(found), "--repo", REPO)
        self.assertIn('- "1.5" — no description (open 2, closed 0) — passed by the finished work of "2.0"', out)

    def test_a_parking_lot_title_with_a_number_passes_no_release(self):
        # Release review of #542: `M9 – Later` has a number but no version and marked the next release as passed.
        found = [milestone("M7 \u2013 Companion (v1.0.0)", state="closed", closed=9),
                 milestone("M8 \u2013 Analysis features (v1.1.0)", opened=4, closed=6),
                 milestone("M9 \u2013 Later", closed=3)]
        _, out, _ = run(FakeGitHub(found), "--repo", REPO)
        self.assertNotIn("passed by", out)
        self.assertIn('New milestones: only above "M8 \u2013 Analysis features (v1.1.0)"', out)

    def test_a_dotted_version_outside_a_release_position_passes_no_release(self):
        # Release review of #543: `After 1.0` or `Go 1.24 upgrade` are parking lots, not releases.
        for title in ("After 1.0", "Go 1.24 upgrade", "Post-v1.5 ideas", "Cleanup 2026.03", "M3 - after 1.4",
                      "Sprint 4 \u2013 Go 1.24 upgrade", "M3 1.4"):
            with self.subTest(title=title):
                found = [milestone("1.4", opened=1), milestone(title, opened=2, closed=3)]
                _, out, _ = run(FakeGitHub(found), "--repo", REPO)
                self.assertNotIn("passed by", out)
                self.assertIn("New milestones: any place (no milestone with a dotted version", out)

    def test_a_dotted_version_in_a_release_position_is_a_release(self):
        for title in ("1.4", "v1.4.0", "M8 \u2013 Analysis (v1.4.0)", "Release 1.4", "Version 1.4.0", "M3 - v1.4",
                      "M3: 1.4.0", "Sprint 4 \u2013 1.4", "Sprint 4: v1.4.0"):
            with self.subTest(title=title):
                found = [milestone("1.3", opened=1), milestone(title, state="closed", closed=2)]
                _, out, _ = run(FakeGitHub(found), "--repo", REPO)
                self.assertIn("passed by the finished work of", out)

    def test_only_issues_closed_as_completed_are_finished_work(self):
        # #546: DockerUpdateGuard v1.6.0 had one issue completed and one closed as a duplicate.
        completed, duplicate = {"state_reason": "completed"}, {"state_reason": "duplicate"}
        not_planned, merged = {"state_reason": "not_planned"}, {"pull_request": {"merged_at": "2026-01-01T00:00:00Z"}}
        unmerged = {"pull_request": {"merged_at": None}}
        found = [milestone("1.0", opened=1, number=1), milestone("1.1", opened=1, closed=2, number=2)]
        fake = FakeGitHub(found, closed={2: [duplicate, not_planned]})
        _, out, _ = run(fake, "--repo", REPO)
        self.assertNotIn("passed by", out, "issues closed as duplicate or not planned finished nothing")
        self.assertIn("New milestones: any place", out)
        self.assertIn(f"repos/{REPO}/issues?milestone=2&state=closed", " ".join(fake.paths))
        self.assertFalse([p for p in fake.paths if "milestone=1&" in p], "a milestone without closed issues is not read")
        for items in ([completed, duplicate], [merged, unmerged]):
            with self.subTest(items=items):
                _, out, _ = run(FakeGitHub(found, closed={2: items}), "--repo", REPO)
                self.assertIn('passed by the finished work of "1.1"', out, "a completed issue or merged PR is finished")
        _, out, _ = run(FakeGitHub(found, closed={2: [unmerged]}), "--repo", REPO)
        self.assertNotIn("passed by", out, "a pull request closed unmerged finished nothing")

    def test_every_page_of_closed_issues_is_read(self):
        found = [milestone("1.0", opened=1, number=1), milestone("1.1", closed=101, number=2)]
        closed = {2: [{"state_reason": "not_planned"}] * tool.PER_PAGE + [{"state_reason": "completed"}]}
        fake = FakeGitHub(found, closed=closed)
        _, out, _ = run(fake, "--repo", REPO)
        self.assertIn('passed by the finished work of "1.1"', out, "the completed issue is on the second page")
        self.assertEqual(len([p for p in fake.paths if "/issues?milestone=" in p]), 2, f"got {fake.paths}")

    def test_the_issue_milestone_is_named(self):
        fake = FakeGitHub([milestone("1.4")], issues={12: {"milestone": {"title": "1.4"}}, 13: {"milestone": None}})
        self.assertIn("Issue #12: milestone \"1.4\"", run(fake, "--repo", REPO, "--issue", "12")[1])
        self.assertIn("Issue #13: milestone none", run(fake, "--repo", REPO, "--issue", "13")[1])

    def test_every_page_is_read(self):
        found = [milestone(f"m{i}") for i in range(tool.PER_PAGE + 1)]
        fake = FakeGitHub(found)
        code, out, _ = run(fake, "--repo", REPO)
        self.assertEqual(code, 0)
        self.assertIn(f"({tool.PER_PAGE + 1} open, 0 closed)", out)
        self.assertEqual(len([p for p in fake.paths if "/milestones?" in p]), 2, f"got {fake.paths}")
        self.assertIn("state=all", fake.paths[0])

    def test_a_failed_call_exits_1(self):
        code, out, err = run(FakeGitHub(fail=True), "--repo", REPO)
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("HTTP 404", err)

    def test_a_bad_repo_argument_is_a_usage_error(self):
        fake = FakeGitHub()
        with self.assertRaises(SystemExit) as raised, contextlib.redirect_stderr(io.StringIO()):
            tool.main(["--repo", "owner/app/extra"], fetch=fake)
        self.assertEqual(raised.exception.code, 2)

    def test_the_repository_comes_from_the_origin_remote(self):
        for url, want in (("https://github.com/owner/app.git", REPO), ("git@github.com:owner/app", REPO),
                          ("http://local_proxy@127.0.0.1:5000/git/owner/app", REPO), ("/srv/repo", None)):
            self.assertEqual(tool.remote_repository(url), want, url)
        with mock.patch.object(tool, "origin_repository", return_value=None):
            code, _, err = run(FakeGitHub(), "--issue", "1")
        self.assertEqual(code, 1)
        self.assertIn("--repo owner/name", err)
        with mock.patch.object(tool, "origin_repository", return_value=REPO):
            fake = FakeGitHub()
            self.assertEqual(run(fake)[0], 0)
        self.assertTrue(fake.paths[0].startswith(f"repos/{REPO}/milestones"), fake.paths)

    def test_gh_reports_a_failure(self):
        failed = mock.Mock(returncode=1, stderr="HTTP 403", stdout="")
        with mock.patch.object(tool.subprocess, "run", return_value=failed), \
                self.assertRaises(tool.GitHubError) as raised:
            tool.gh("repos/owner/app/milestones")
        self.assertIn("HTTP 403", str(raised.exception))
        done = mock.Mock(returncode=0, stdout="[{\"title\": \"1.0\"}]", stderr="")
        with mock.patch.object(tool.subprocess, "run", return_value=done) as called:
            self.assertEqual(tool.gh("repos/owner/app/milestones"), [{"title": "1.0"}])
        self.assertEqual(called.call_args[0][0], ["gh", "api", "--", "repos/owner/app/milestones"])


if __name__ == "__main__":
    unittest.main()
