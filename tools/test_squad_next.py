"""Unit tests for core/.squad/tools/squad-next.py: run `python3 -m unittest discover tools`."""
import importlib.util
import json
import os
import sys
import tempfile
import types
import unittest
from unittest import mock

sys.dont_write_bytecode = True
_SPEC = importlib.util.spec_from_file_location(
    "gate_stamp_tests", os.path.join(os.path.dirname(os.path.abspath(__file__)), "test_gate_stamp.py"))
fixtures = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(fixtures)
load, plan_text, row, run_main = fixtures.load, fixtures.plan_text, fixtures.row, fixtures.run_main

INTAKE = row("1 Intake", "Orchestrator", "bug: no feature label")
PLANNED = row("2 Plan", "Lead", "RESULT: DONE", 50000)
SKIPPED = row("2 Challenge skipped", "Orchestrator", "challenge skipped — one option and no new decision record")
TEST_FILE = "# AC1 test_expired_refused\n"
SPEC = """# Spec: Export

Source: Issue #7
Status: Approved by Lead

## Problem

Users cannot export.

## Scenarios

- S1: Given a library, when the user exports, then a CSV is written.

## Errors and edge cases

- E1: An empty library writes the header only.

## Non-functional requirements

none

## Acceptance criteria

- AC1: an export writes a CSV (S1)
- AC2: an empty library writes the header only (E1)

## Out of scope

none

## Open questions

none

## Area documents

none
"""
TASKS = """# Tasks: Export

Plan: [plan.md](plan.md)

| # | Group | Task | Files | Criteria | Depends on | Owner | Done |
| - | ----- | ---- | ----- | -------- | ---------- | ----- | ---- |
| 1 | G1 | Skeleton of export | src/e.py | AC1 | — | Dev | [ ] |
| 2 | G1 | export | src/e.py | AC1 | 1 | Dev | [ ] |
| 3 | G2 | Skeleton of header | src/e.py | AC2 | 2 | Dev | [ ] |
| 4 | G2 | header | src/e.py | AC2 | 3 | Dev | [ ] |
"""


def feature_plan(tier="standard"):
    text = plan_text(tier, signatures="- `def export(library) -> str`\n- `def header() -> str`")
    text = text.replace("Source: Issue #5", "Source: [spec.md](spec.md)")
    text = text.replace("- AC1: The check refuses an expired value.", "The criteria are the spec's.")
    return text.replace("| AC1 | test_expired_refused | tests/test_a.py |",
                        "| AC1 | test_export | tests/test_e.py |\n| AC2 | test_empty | tests/test_e.py |")


class NextTest(fixtures.RepoTest):
    def setUp(self):
        super().setUp()
        self.tool = load("squad-next")

    def next(self, *argv, stdin=None):
        code, out, err = run_main(self.tool, [self.folder, *argv], stdin)
        self.assertEqual(code, 0, out + err)
        return out

    def reviewed(self, step, verdict, tokens, **kwargs):
        """A Reviewer row whose verdict line names the code SHA it reviewed: the head."""
        return row(step, "Reviewer", f"{verdict} on {self.repo.git('rev-parse', 'HEAD')}", tokens, **kwargs)

    def stamp(self, *argv):
        code, out, _ = run_main(load("gate-stamp"), [self.folder, *argv])
        self.assertEqual(code, 0, out)
        self.repo.commit("stamp")

    def implemented(self, tier="standard", areas="none", **plan):
        """A bug fix through step 6 on the given tier, its code committed."""
        self.repo.write(f"specs/{self.folder}/plan.md", plan_text(tier, areas, **plan))
        if tier == "security":
            self.repo.log(row("2 Plan challenge", "Devil's Advocate", "VERDICT: NO OBJECTIONS", 9000),
                          row("3 Plan security", "Security", "VERDICT: APPROVED", 9000))
        self.repo.log(INTAKE, PLANNED, SKIPPED, row("4 Skeleton", "Dev", "done", 30000, "sonnet/medium"),
                      row("5 Tests first", "Tester", "red", 30000, "sonnet/medium"),
                      row("6 Implement", "Dev", "green", 30000, "sonnet/medium"),
                      row("6 Coverage skipped", "Orchestrator", "the gate passes"))
        self.repo.write("src/a.py", "x = 2\n")
        self.repo.write("tests/test_a.py", TEST_FILE)
        self.repo.commit("implement")


class TestPlanSteps(NextTest):
    def test_a_security_run_starts_challenge_and_review_in_parallel_with_the_tester_on_opus(self):
        self.assertIn("Next: step 1 — Intake", self.next())
        self.repo.log(INTAKE)
        self.assertIn("Launch: squad-lead, mode plan\n  Model: opus/medium", self.next())
        self.repo.write("specs/issue-5/plan.md", plan_text("security", "authentication"))
        self.repo.log(PLANNED)
        out = self.next()
        self.assertIn("tier security · review set: squad-reviewer (review) + squad-security (diff) · Tester model "
                      "opus/medium", out)
        self.assertIn("Next: step 2 — Plan challenge (tier security)", out)
        self.assertIn("Next: step 3 — Plan security review (Security areas touched: authentication)", out)
        self.assertIn("the two run in parallel on the same plan commit", out)
        self.repo.log(row("2 Plan challenge", "Devil's Advocate", "VERDICT: OBJECTIONS 1 major, 1 minor", 40000),
                      row("3 Plan security", "Security", "VERDICT: CHANGES_REQUIRED", 40000))
        out = self.next()
        self.assertIn("Next: step 2 — Lead revision", out)
        self.assertIn('continue the agent of "2 Plan" (0 continuation(s), 50,000 tokens; cap at 5 continuations or '
                      '250,000 tokens)', out)
        self.assertIn('"2 Plan revise" "Lead" "<its RESULT line>, then the result" --agent-id <id> --continued', out)
        self.repo.log(row("2 Plan revise", "Lead", "RESULT: DONE", 20000, continued=True))
        self.assertIn("Next: step 3 — Security delta confirmation", self.next())
        self.repo.log(row("3 Plan security delta", "Security", "VERDICT: CHANGES_REQUIRED", 20000, continued=True))
        out = self.next()
        self.assertIn("the 2nd CHANGES_REQUIRED", out)
        self.assertIn("Launch: squad-lead, mode decide", out)
        self.assertIn("Agent: fresh launch, a new agent (no SendMessage to an earlier one) — the first launch of mode "
                      "decide", out)
        self.repo.log(row("3 Decide", "Lead", "RESULT: DECIDED — accept the complete fix", 20000))
        self.assertIn("Security delta confirmation", self.next(), "one confirmation of the accepted fix")
        self.repo.log(row("3 Plan security delta", "Security", "VERDICT: CHANGES_REQUIRED", 20000, continued=True))
        self.assertIn("escalate to the Product Manager", self.next())
        self.repo.log(row("3 Answer", "Product Manager", "narrow the scope"),
                      row("3 Plan security delta", "Security", "VERDICT: APPROVED", 20000, continued=True))
        out = self.next()
        self.assertIn("Next: step 4 — Skeleton", out)
        self.repo.log(row("4 Skeleton", "Dev", "done", 30000, "sonnet/medium"))
        out = self.next()
        self.assertIn("Launch: squad-tester, mode tests-first\n  Model: opus/medium (*Launch model*", out)
        self.assertIn("pass it explicitly on this launch", out)

    def test_plan_check_findings_go_to_the_lead_twice_then_to_decide(self):
        self.repo.write("specs/issue-5/plan.md", "# Plan: <title>\n\nTier: standard\n")
        self.repo.log(INTAKE, PLANNED)
        out = self.next()
        self.assertIn("Next: step 2 — plan-check.py findings", out)
        self.assertIn("  Finding: ", out)
        self.assertIn('"2 Plan revise (plan-check)"', out)
        self.repo.log(row("2 Plan revise (plan-check)", "Lead", "RESULT: DONE", 9000, continued=True),
                      row("2 Plan revise (plan-check)", "Lead", "RESULT: DONE", 9000, continued=True))
        out = self.next()
        self.assertIn("Launch: squad-lead, mode decide", out)
        self.assertIn('"2 Decide (plan-check)"', out)

    def test_one_revision_answers_plan_check_and_challenge_that_came_back_together(self):
        # DockerUpdateGuard#439: the combined revision, logged as the plan-check revise, answers the challenge too.
        self.repo.write("specs/issue-5/plan.md", "# Plan: <title>\n\nTier: standard\n")
        self.repo.log(INTAKE, PLANNED,
                      row("2 Plan challenge", "Devil's Advocate", "VERDICT: OBJECTIONS 1 major, 0 minor", 40000))
        out = self.next()
        self.assertIn('"2 Plan revise (plan-check)"', out)
        self.assertIn("one revision answers them together", out)
        self.repo.write("specs/issue-5/plan.md", plan_text("standard"))
        self.repo.log(row("2 Plan revise (plan-check)", "Lead", "RESULT: DONE", 9000, continued=True))
        self.assertNotIn("Lead revision", self.next(), "no second revision for the challenge")

    def test_a_plan_check_revise_after_clean_verdicts_needs_no_security_confirmation(self):
        self.repo.write("specs/issue-5/plan.md", plan_text("security", "authentication"))
        self.repo.log(INTAKE, PLANNED, row("2 Plan challenge", "Devil's Advocate", "VERDICT: NO OBJECTIONS", 9000),
                      row("3 Plan security", "Security", "VERDICT: APPROVED", 9000),
                      row("2 Plan revise (plan-check)", "Lead", "RESULT: DONE", 9000, continued=True))
        self.assertIn("Next: step 4 — Skeleton", self.next(), "the revise answered findings only")

    def test_security_notes_that_recommend_fix_now_go_to_the_lead_before_the_skeleton(self):
        # Censio#38: the notes were appended to plan.md, no step sent them to the Lead, the Tester found the gap.
        self.repo.write("specs/issue-5/plan.md", plan_text("security", "authentication")
                        + "\n## Security notes\n\n1. The loader's error and thread rule is missing. Recommendation: fix now.\n")
        self.repo.log(INTAKE, PLANNED, row("2 Plan challenge", "Devil's Advocate", "VERDICT: NO OBJECTIONS", 9000),
                      row("3 Plan security", "Security", "VERDICT: APPROVED", 9000))
        out = self.next()
        self.assertIn("Next: step 2 — Lead revision for Security's `fix now` notes", out)
        self.assertIn("Launch: squad-lead, mode revise", out)
        self.repo.log(row("2 Plan revise (security notes)", "Lead", "RESULT: DONE", 9000, continued=True))
        self.assertIn("Next: step 3 — Security delta confirmation", self.next(), "the revised plan is confirmed once")
        self.repo.log(row("3 Plan security delta", "Security", "VERDICT: APPROVED", 9000, continued=True))
        self.assertIn("Next: step 4 — Skeleton", self.next(), "one revision answers the notes")

    def test_the_notes_of_a_delta_approval_are_appended_and_revised_before_the_skeleton(self):
        # Vandox#514: `APPROVED | NON-BLOCKING 3` with `fix now` notes, not yet in plan.md; the skeleton came first.
        plan = plan_text("security", "authentication")
        self.repo.write("specs/issue-5/plan.md", plan)
        self.repo.log(INTAKE, PLANNED, row("2 Plan challenge", "Devil's Advocate", "VERDICT: NO OBJECTIONS", 9000),
                      row("3 Plan security", "Security", "VERDICT: CHANGES_REQUIRED", 9000),
                      row("2 Plan revise", "Lead", "RESULT: DONE", 9000, continued=True),
                      row("3 Plan security delta", "Security", "VERDICT: APPROVED | NON-BLOCKING 3", 9000,
                          continued=True))
        out = self.next()
        self.assertIn("Next: step 3 — append Security's 3 non-blocking note(s) to plan.md; step 4 waits for them", out)
        self.assertIn("squad-notes.py issue-5 security --agent-id", out)
        self.assertIn('"3 Security notes" Orchestrator', out)
        self.assertNotIn("Next: step 4", out)
        self.repo.write("specs/issue-5/plan.md", plan + "\n## Security notes\n\n1. A gap. Recommendation: fix now.\n")
        self.repo.log(row("3 Security notes", "Orchestrator", "notes appended verbatim to plan.md"))
        out = self.next()
        self.assertIn("Lead revision for Security's `fix now` notes", out)
        self.repo.log(row("2 Plan revise (security notes)", "Lead", "RESULT: DONE", 9000, continued=True))
        self.assertIn("Next: step 3 — Security delta confirmation", self.next())
        self.repo.log(row("3 Plan security delta", "Security", "VERDICT: APPROVED", 9000, continued=True))
        self.assertIn("Next: step 4 — Skeleton", self.next())

    def test_notes_of_a_first_approval_already_in_plan_md_need_no_append_row(self):
        self.repo.write("specs/issue-5/plan.md", plan_text("security", "authentication")
                        + "\n## Security notes\n\n1. A wording. Recommendation: issue\n")
        self.repo.log(INTAKE, PLANNED, row("2 Plan challenge", "Devil's Advocate", "VERDICT: NO OBJECTIONS", 9000),
                      row("3 Plan security", "Security", "VERDICT: APPROVED | NON-BLOCKING 1", 9000))
        self.assertIn("Next: step 4 — Skeleton", self.next())

    def test_a_plain_approval_that_says_fix_now_in_prose_holds_nothing(self):
        # Release review of v2026.12: "the fix now rejects …" counted as a note and held the run at step 3.
        self.repo.write("specs/issue-5/plan.md", plan_text("security", "authentication"))
        self.repo.log(INTAKE, PLANNED, row("2 Plan challenge", "Devil's Advocate", "VERDICT: NO OBJECTIONS", 9000),
                      row("3 Plan security", "Security", "VERDICT: APPROVED \u2014 the fix now rejects paths outside "
                          "the root", 9000))
        self.assertIn("Next: step 4 — Skeleton", self.next())

    def test_a_negated_non_blocking_beside_fix_now_in_prose_holds_nothing(self):
        # Template#529: "no non-blocking findings; the fix now rejects …" is no note.
        self.repo.write("specs/issue-5/plan.md", plan_text("security", "authentication"))
        self.repo.log(INTAKE, PLANNED, row("2 Plan challenge", "Devil's Advocate", "VERDICT: NO OBJECTIONS", 9000),
                      row("3 Plan security", "Security", "VERDICT: APPROVED \u2014 no non-blocking findings; the fix now "
                          "rejects paths outside the root", 9000))
        self.assertIn("Next: step 4 — Skeleton", self.next())

    def test_a_negation_a_word_before_non_blocking_holds_nothing(self):
        # Review of #542: "zero non-blocking" and "no further non-blocking" were still read as a note.
        for verdict in ("VERDICT: APPROVED \u2014 zero non-blocking findings; the fix now rejects paths outside the root",
                        "VERDICT: APPROVED \u2014 no further non-blocking findings; the fix now rejects paths"):
            with self.subTest(verdict=verdict):
                self.setUp()
                self.repo.write("specs/issue-5/plan.md", plan_text("security", "authentication"))
                self.repo.log(INTAKE, PLANNED, row("2 Plan challenge", "Devil's Advocate", "VERDICT: NO OBJECTIONS",
                                                   9000), row("3 Plan security", "Security", verdict, 9000))
                self.assertIn("Next: step 4 — Skeleton", self.next())

    def test_nothing_but_non_blocking_is_a_note(self):
        # #545: "nothing but non-blocking notes" was read as a negation and the note was lost.
        tool = self.tool
        for verdict in ("VERDICT: APPROVED \u2014 nothing but non-blocking notes; fix now: reject paths outside the root",
                        "VERDICT: APPROVED \u2014 none except non-blocking ones; fix now: reject paths outside the root"):
            with self.subTest(verdict=verdict):
                self.assertEqual(tool.plan_notes_count(tool.Row(0, "3 Plan security", "3", "Security", verdict)), 1,
                                 "a 'but'/'except' after the negation keeps the non-blocking note")
        negated = "VERDICT: APPROVED \u2014 nothing non-blocking; the fix now rejects paths outside the root"
        self.assertEqual(tool.plan_notes_count(tool.Row(0, "3 Plan security", "3", "Security", negated)), 0,
                         "a plain negation is still no note")

    def test_a_run_past_the_plan_is_not_sent_back_for_security_notes(self):
        # Release review of v2026.12: a run refreshed during steps 4-5 was sent back to the step-3 append.
        self.repo.write("specs/issue-5/plan.md", plan_text("security", "authentication")
                        + "\n## Security notes\n\n1. A wording. Recommendation: issue\n2. A log. Recommendation: issue\n")
        self.repo.log(INTAKE, PLANNED, row("2 Plan challenge", "Devil's Advocate", "VERDICT: NO OBJECTIONS", 9000),
                      row("3 Plan security", "Security", "VERDICT: CHANGES_REQUIRED \u2014 1 blocking; [NON-BLOCKING] "
                          "log wording", 9000),
                      row("2 Plan revise", "Lead", "RESULT: DONE", 9000, continued=True),
                      row("3 Plan security delta", "Security", "VERDICT: APPROVED | NON-BLOCKING 1", 9000,
                          continued=True),
                      row("4 Skeleton", "Dev", "skeleton written", 30000, "sonnet/medium"))
        self.assertNotIn("append Security's", self.next())

    def test_fix_now_notes_of_a_delta_review_after_a_rejection_still_reach_the_lead(self):
        self.repo.write("specs/issue-5/plan.md", plan_text("security", "authentication")
                        + "\n## Security notes\n\n1. A gap. Recommendation: fix now.\n")
        self.repo.log(INTAKE, PLANNED, row("2 Plan challenge", "Devil's Advocate", "VERDICT: NO OBJECTIONS", 9000),
                      row("3 Plan security", "Security", "VERDICT: CHANGES_REQUIRED", 9000),
                      row("2 Plan revise", "Lead", "RESULT: DONE", 9000, continued=True),
                      row("3 Plan security delta", "Security", "VERDICT: APPROVED", 9000, continued=True))
        self.assertIn("Lead revision for Security's `fix now` notes", self.next())

    def test_fix_now_notes_of_a_later_delta_approval_reach_the_lead(self):
        # #441: the anchor was the first approval, so the notes of a delta approval after a revision were lost.
        self.repo.write("specs/issue-5/plan.md", plan_text("security", "authentication")
                        + "\n## Security notes\n\n1. A new gap. Recommendation: fix now.\n")
        self.repo.log(INTAKE, PLANNED, row("2 Plan challenge", "Devil's Advocate", "VERDICT: NO OBJECTIONS", 9000),
                      row("3 Plan security", "Security", "VERDICT: APPROVED", 9000),
                      row("2 Plan revise", "Lead", "RESULT: DONE", 9000, continued=True),
                      row("3 Plan security delta", "Security", "VERDICT: APPROVED", 9000, continued=True))
        self.assertIn("Lead revision for Security's `fix now` notes", self.next())

    def test_a_security_notes_revision_is_not_asked_again_after_its_delta_approval(self):
        self.repo.write("specs/issue-5/plan.md", plan_text("security", "authentication")
                        + "\n## Security notes\n\n1. A gap. Recommendation: fix now.\n")
        self.repo.log(INTAKE, PLANNED, row("2 Plan challenge", "Devil's Advocate", "VERDICT: NO OBJECTIONS", 9000),
                      row("3 Plan security", "Security", "VERDICT: APPROVED", 9000),
                      row("2 Plan revise (security notes)", "Lead", "RESULT: DONE", 9000, continued=True),
                      row("3 Plan security delta", "Security", "VERDICT: APPROVED", 9000, continued=True))
        self.assertNotIn("`fix now` notes", self.next(), "the delta approval confirms the revision, no loop")

    def test_only_the_recommendation_tag_asks_for_fix_now(self):
        # Release reviews: no reading of negations around "fix now"; the tag is the format (squad-security.md).
        for line in ("1. [NON-BLOCKING] The session token never expires. Recommendation: fix now.",
                     "2. Logs do not redact the header. Recommendation: Fix now"):
            self.assertTrue(self.tool.fix_now_asked(line), line)
        for line in ("A linked issue, not a fix now. Recommendation: issue", "Recommendation: issue #5 rather than fix now"):
            self.assertFalse(self.tool.fix_now_asked(line), line)

    def test_a_private_check_row_is_read_by_its_capital_verdict_alone(self):
        for result in ("AC1 PASS", "AC1 PASS \u2014 12 samples, failed: 0", "AC1 PASS (0 of 12 samples failed)"):
            self.assertEqual(self.tool.private_verdict(result), "PASS", result)
        for result in ("AC1 FAIL", "AC1 PASS, AC2 FAIL", "AC1 FAILED: the recording is rejected"):
            self.assertEqual(self.tool.private_verdict(result), "FAIL", result)
        for result in ("AC1 passed, 0 failed", "no tests failed", "AC1 failed: rejected"):
            self.assertIsNone(self.tool.private_verdict(result), result)

    def test_a_mixed_fix_goes_to_the_dev_and_then_to_the_tester(self):
        self.implemented()
        self.repo.log(row("6 Decide", "Lead", "RESULT: DECIDED \u2014 FIX: Dev \u2014 x; Tester \u2014 y; ISSUE: none", 9000))
        self.assertIn("Launch: squad-dev, mode implement", self.next())
        self.repo.log(row("6 Implement (decide)", "Dev", "fixed", 9000, "sonnet/medium"))
        out = self.next()
        self.assertIn("Launch: squad-tester, mode coverage", out)
        self.assertIn('"6 Coverage (decide)"', out)
        self.repo.log(row("6 Coverage (decide)", "Tester", "done", 9000, "sonnet/medium"))
        self.assertNotIn("the work the Lead's decision orders", self.next())

    def test_a_negated_fix_now_in_the_security_notes_launches_no_revision(self):
        self.repo.write("specs/issue-5/plan.md", plan_text("security", "authentication")
                        + "\n## Security notes\n\n1. A linked issue, not a fix now. Recommendation: issue\n"
                        "2. Fix now is not needed. Recommendation: issue\n")
        self.repo.log(INTAKE, PLANNED, row("2 Plan challenge", "Devil's Advocate", "VERDICT: NO OBJECTIONS", 9000),
                      row("3 Plan security", "Security", "VERDICT: APPROVED", 9000))
        self.assertNotIn("`fix now` notes", self.next())

    def test_an_approved_plan_gets_new_findings_as_a_revise_and_its_size_as_a_warning(self):
        self.implemented()
        self.repo.write("specs/issue-5/plan.md", plan_text() + "\nfiller " * 6000)
        out = self.next()
        self.assertNotIn("plan-check.py findings", out, "a merge's lower limit does not reopen an approved plan")
        self.repo.write("specs/issue-5/plan.md", plan_text().replace("src/a.py:1 | confirmed |", "src/a.py:1 |  |")
                        + "\nfiller " * 6000)
        out = self.next()
        self.assertIn("Next: step 2 — plan-check.py findings on the approved plan", out)
        self.assertIn("  Warning: plan.md has", out)
        self.assertIn("Launch: squad-lead, mode revise", out)
        self.assertIn("Hand over: the findings only, the approved scope unchanged (no challenge round)", out)
        self.repo.log(row("2 Plan revise (plan-check)", "Lead", "RESULT: DONE", 9000, continued=True),
                      row("2 Plan revise (plan-check)", "Lead", "RESULT: DONE", 9000, continued=True))
        self.assertIn('"2 Decide (plan-check)"', self.next(), "two revisions after the approval, then decide")

    def test_a_skipped_challenge_and_minor_objections_are_the_orchestrators(self):
        self.repo.write("specs/issue-5/plan.md", plan_text())
        self.repo.log(INTAKE, PLANNED)
        out = self.next()
        self.assertIn('"2 Challenge skipped" Orchestrator "challenge skipped — one option and no new decision record"',
                      out)
        self.repo.write("specs/issue-5/plan.md", plan_text("security", "authentication"))
        self.repo.log(row("2 Plan challenge", "Devil's Advocate", "VERDICT: OBJECTIONS 0 major, 2 minor", 9000),
                      row("3 Plan security", "Security", "VERDICT: APPROVED", 9000))
        printed = self.next()
        self.assertIn("append the minor objections verbatim to plan.md as *Challenge notes*", printed)
        self.assertIn("with `python3 .squad/tools/squad-notes.py issue-5 challenge|security --agent-id", printed,
                      "the notes are copied by the tool, never retyped")
        self.assertIn("apply each exact edit of plan.md a note states", printed)
        self.repo.log(row("2 Challenge notes", "Orchestrator", "minor objections appended verbatim to plan.md"))
        self.assertNotIn("append the minor objections", self.next(), "the logged append settles the notes")
        self.repo.log(row("2 Plan challenge", "Devil's Advocate", "objections in the report", 9000))
        out = self.next()
        self.assertIn('the row "2 Plan challenge · Devil\'s Advocate" carries no VERDICT line', out)

    def test_escalation_no_change_and_a_waiting_run(self):
        self.repo.log(INTAKE, row("2 Plan", "Lead", "RESULT: ESCALATE — which format?", 9000))
        self.assertIn("relay the Lead's question verbatim", self.next())
        self.repo.log(row("2 Answer", "Product Manager", "CSV"))
        out = self.next()
        self.assertIn("the Product Manager answered", out)
        self.assertIn('"2 Plan (answer)"', out)
        self.repo.log(row("2 Plan (answer)", "Lead", "RESULT: NO CHANGE — a duplicate of #4", 9000, continued=True))
        self.assertIn("Outcome \"no change\"", self.next())
        self.repo.log(row("2 No change", "Orchestrator", "comment posted"))
        self.assertIn("Next: step 12 — Wrap-up", self.next())
        self.repo.log(row("2 Waits", "Orchestrator", "spec waits for approval"))
        self.assertIn("the run waits", self.next())


class TestCodeSteps(NextTest):
    def test_a_bug_fix_runs_steps_4_to_6_then_the_code_check(self):
        self.repo.write("specs/issue-5/plan.md", plan_text())
        self.repo.log(INTAKE, PLANNED, SKIPPED)
        self.assertIn("Next: step 4 — Skeleton", self.next())
        self.repo.log(row("4 Skeleton", "Dev", "done", 30000, "sonnet/medium"))
        out = self.next()
        self.assertIn("Next: step 5 — Tests first", out)
        self.assertIn("Model: sonnet/medium (.claude/agents/squad-tester.md)", out, "no override below tier security")
        self.repo.log(row("5 Tests first", "Tester", "red", 30000, "sonnet/medium"))
        out = self.next()
        self.assertIn("Launch: squad-dev, mode implement", out)
        self.assertIn("Agent: fresh launch, a new agent (no SendMessage to an earlier one) — the first launch of mode "
                      "implement", out, "never the skeleton agent")
        self.repo.log(row("6 Implement", "Dev", "green", 30000, "sonnet/medium"))
        out = self.next()
        self.assertIn("run *Test with coverage* and the *Coverage gate* from .squad/stack.md yourself", out)
        self.assertIn('"6 Coverage skipped" Orchestrator', out)
        self.repo.log(row("6 Coverage skipped", "Orchestrator", "the gate passes"))
        self.assertIn("plan-check.py --matrix reports MISSING criteria", self.next())
        self.repo.write("tests/test_a.py", TEST_FILE)
        self.repo.write("src/a.py", "x = 2\n")
        out = self.next()
        self.assertIn("Commit first, these files outside specs/ are uncommitted: src/a.py, tests/", out)
        self.repo.commit("implement")
        out = self.next()
        self.assertIn("Next: step 7 — Code check: no gate stamp in the log", out)
        self.assertIn("Gates due (tier standard): Format check, Analyzer gate, Test with coverage, Coverage gate, "
                      "scope-check.py + figure-check.py (no gate)", out)
        self.assertIn("Start the stamp in the background (Bash run_in_background)", out)
        self.assertNotIn("The clone is shallow", out, "no record or area document changed")
        self.repo.write("docs/areas/storage.md", "# Storage\n")
        self.repo.commit("area document")
        self.tool.stamp_tool().shallow = lambda root: True
        self.assertIn("The clone is shallow: run 'git fetch --unshallow --tags origin' before the stamp", self.next())

    def test_step_6_names_the_fresh_lead_decide_launch(self):
        # Censio#180: the Lead's step-6 decisions continued the spec agent past the cap.
        self.repo.write("specs/issue-5/plan.md", plan_text())
        self.repo.log(INTAKE, PLANNED, SKIPPED, row("4 Skeleton", "Dev", "done", 30000, "sonnet/medium"),
                      row("5 Tests first", "Tester", "red", 30000, "sonnet/medium"))
        out = self.next()
        self.assertIn("step 6 — Implement", out)
        self.assertIn('"6 Decide" — `python3 .squad/tools/squad-next.py issue-5 --launch squad-lead decide`', out)
        out = self.next("--launch", "squad-lead", "decide")
        self.assertIn("Agent: fresh launch", out)

    def test_a_step_6_decide_that_orders_a_fix_goes_back_to_the_dev_before_step_7(self):
        # DockerUpdateGuard#520: step 7 was printed and the ordered fix had no launch.
        self.implemented()
        self.repo.log(row("6 Decide", "Lead", "RESULT: DECIDED — FIX: Dev — remove the unreachable guards", 9000))
        out = self.next()
        self.assertIn("step 6 — the work the Lead's decision orders", out)
        self.assertIn("Launch: squad-dev, mode implement", out)
        self.assertIn('"6 Implement (decide)"', out)
        self.repo.log(row("6 Implement (decide)", "Dev", "fixed", 9000, "sonnet/medium"))
        self.assertNotIn("the work the Lead's decision orders", self.next(), "one Dev row ends it")

    def test_a_step_6_decide_that_orders_a_test_fix_goes_to_the_tester(self):
        self.implemented()
        self.repo.log(row("6 Decide", "Lead", "RESULT: DECIDED — FIX: Tester — assert the branch", 9000))
        self.assertIn("Launch: squad-tester, mode coverage", self.next())

    def test_a_step_6_decide_before_the_implementation_waits_for_it(self):
        # Release review: the decision ended the planned implementation or the coverage pass.
        self.repo.write("specs/issue-5/plan.md", plan_text())
        self.repo.log(INTAKE, PLANNED, SKIPPED, row("4 Skeleton", "Dev", "done", 30000, "sonnet/medium"),
                      row("5 Tests first", "Tester", "red", 30000, "sonnet/medium"),
                      row("6 Decide", "Lead", "RESULT: DECIDED \u2014 FIX: Dev \u2014 keep the guard the test pins", 9000))
        out = self.next()
        self.assertIn("step 6 \u2014 Implement", out)
        self.assertNotIn('"6 Implement (decide)"', out)

    def test_an_item_that_names_no_owner_first_is_corrected_not_guessed(self):
        # The owner is the first word of an item; "the Tester's test stays" names none.
        self.implemented()
        self.repo.log(row("6 Decide", "Lead",
                          "RESULT: DECIDED \u2014 FIX: Dev \u2014 remove the guard; the Tester's test stays", 9000))
        self.assertIn("without naming who makes it", self.next())

    def test_an_old_format_row_and_note_are_not_skipped_after_the_refresh(self):
        # Release review: runs in progress at the refresh hold rows, notes and plans of the old free-form formats.
        self.implemented(test="manual: the Tester replays the private recording, never committed")
        self.repo.log(row("6 Private check", "Tester", "AC1 passed on the private recording", 20000, "sonnet/medium"))
        out = self.next()
        self.assertIn("states no PASS or FAIL", out)
        self.assertNotIn("python3 python3", out, "the correction runs as printed")
        self.assertIn("python3 .squad/tools/squad-log.py issue-5 --replace-last", out)

    def test_a_reviewer_note_in_a_decision_needs_no_owner(self):
        # Template #515 (Censio#45): the Dev's fix is launched, the Reviewer's note waits for the delta round.
        self.implemented()
        self.repo.log(row("6 Decide", "Lead", "RESULT: DECIDED \u2014 keep it; FIX: Dev \u2014 drop the guard; Reviewer "
                          "re-applies AC7 in the delta round", 9000))
        out = self.next()
        self.assertNotIn("without naming who makes it", out)
        self.assertIn("Launch: squad-dev, mode implement", out)

    def test_a_decision_without_an_owner_is_corrected_or_taken_as_done(self):
        self.implemented()
        self.repo.log(row("6 Decide", "Lead", "RESULT: DECIDED \u2014 FIX: the Tester corrects the expected value", 9000))
        out = self.next()
        self.assertIn("without naming who makes it", out)
        self.assertIn('--replace-last "Lead" --step "6 Decide"', out)
        self.repo.log(row("6 Coverage", "Tester", "corrected", 9000, "sonnet/medium"))
        self.assertNotIn("the work the Lead's decision orders", self.next(), "the Tester's row after it settles it")
        self.assertNotIn("without naming who makes it", self.next())

    def test_loose_fix_now_prose_of_an_old_note_still_reaches_the_lead(self):
        for note in ("1. Cap the upload at 10 MB \u2014 fix now.", "2. Recommended: fix now.",
                     "3. The token never expires. **Recommendation:** fix now", "4. Recommendation: **fix now**",
                     "5. Recommendation: `fix now`"):
            self.assertTrue(self.tool.fix_now_asked(note), note)
        for note in ("1. A wording. Recommendation: issue", "2. Recommendation: issue #5 rather than fix now"):
            self.assertFalse(self.tool.fix_now_asked(note), note)

    def test_a_plan_that_asks_for_an_early_draft_pr_in_prose_is_revised_once(self):
        self.implemented()
        self.repo.write("specs/issue-5/plan.md", plan_text(
        ) + "\nAC1 is tested on the CI-built image, so this change needs an early draft PR.\n")
        self.stamp()
        out = self.next()
        self.assertIn("names an early draft PR in prose", out)
        self.assertIn("Launch: squad-lead, mode revise", out)
        self.repo.log(row("7 Plan revise (early draft PR)", "Lead", "RESULT: DONE", 9000))
        out = self.next()
        self.assertNotIn("names an early draft PR in prose", out)
        # #464: a revision that added no line gets one more, the Lead continued; then the run goes on.
        self.assertIn("the Lead's revision left the plan without its own line", out)
        self.repo.log(row("7 Plan revise (early draft PR line)", "Lead", "RESULT: DONE", 9000, continued=True))
        self.assertNotIn("Early draft PR: yes|no", self.next(), "two revisions, no loop")

    def test_the_template_line_needs_no_revision_and_the_launch_asks_for_done(self):
        self.implemented()
        prose = "\nAC1 is tested on the CI-built image, so this change needs an early draft PR.\n"
        self.repo.write("specs/issue-5/plan.md", plan_text() + prose)
        self.stamp()
        self.assertIn("`RESULT: DONE`", self.next(), "a NO CHANGE answer would end the run")
        # #464: the template's bare line next to such prose may hide a request: it counts as unset.
        self.repo.write("specs/issue-5/plan.md", plan_text() + prose + "\nEarly draft PR: no\n")
        self.assertIn("names an early draft PR in prose", self.next(), "the template's line")
        self.repo.write("specs/issue-5/plan.md", plan_text() + prose + "\nEarly draft PR: no \u2014 a branch build is "
                        "enough\n")
        self.assertNotIn("names an early draft PR in prose", self.next(), "the Lead's own line")

    def test_a_step_6_decide_for_another_owner_launches_no_member(self):
        self.implemented()
        self.repo.log(row("6 Decide", "Lead", "RESULT: DECIDED \u2014 FIX: orchestrator \u2014 note in .squad/stack.md", 9000))
        self.assertNotIn("the work the Lead's decision orders", self.next())

    def test_a_step_6_decide_with_only_a_reviewer_note_launches_no_member(self):
        # Release review of v2026.12: `FIX: Reviewer — …` alone launched the Dev for work nobody ordered.
        self.implemented()
        self.repo.log(row("6 Decide", "Lead", "RESULT: DECIDED \u2014 keep the test; FIX: Reviewer \u2014 re-checks AC1 "
                          "in the delta round", 9000))
        out = self.next()
        self.assertNotIn("the work the Lead's decision orders", out)
        self.assertNotIn("Launch: squad-dev", out)

    def assert_fix_corrected(self, fix):
        self.implemented()
        self.repo.log(row("6 Decide", "Lead", f"RESULT: DECIDED \u2014 FIX: {fix}", 9000))
        out = self.next()
        self.assertIn("orders a change without naming who makes it", out)
        self.assertNotIn("Next: step 7", out)

    def test_a_step_6_decide_item_naming_a_security_finding_and_the_dev_is_corrected(self):
        # Release review of #527: an item that opens with the finding's source but orders the Dev's work was a note.
        self.assert_fix_corrected("Security finding 2 \u2014 the Dev escapes the path")

    def test_a_step_6_decide_item_opening_with_a_finding_source_and_no_owner_is_corrected(self):
        # Template#531: `Security finding 2 — escape the path` names no member who changes code, yet is no note.
        self.assert_fix_corrected("Security finding 2 \u2014 escape the path")
        self.assert_fix_corrected("Reviewer's R2 \u2014 add the missing test")

    def test_reviewer_items_are_notes_as_in_v2026_12_1(self):
        # Release review of #543: the conservative form keeps every item that opens with a reviewing member a note.
        for item in ("Reviewer \u2014 verify AC7 in the delta round", "Reviewer to re-check AC7 in the delta round",
                     "Security \u2014 delta round covers the escape", "Reviewer: AC7 in the delta round",
                     "Reviewer \u2014 the delta round re-checks AC7", "Reviewer (delta round) re-checks AC7",
                     "Reviewer \u2014 round 2 re-checks AC7", "Reviewer \u2014 looks at AC7 again",
                     "Reviewer \u2014 validates AC7", "Devil's Advocate re-checks challenge 2 in the delta round",
                     "Devil's Advocate re-reads the spec"):
            with self.subTest(item=item):
                self.assertTrue(self.tool.is_fix_note(item), item)
                self.assertIsNone(self.tool.verdict_problem("squad-lead", "RESULT: DECIDED \u2014 FIX: Dev \u2014 "
                                                            f"reword the message; {item}"), item)
        for item in ("Security finding 2 \u2014 escape the path", "Reviewer's R2 \u2014 add the missing test",
                     "Security findings 1 and 2 \u2014 escape the path", "Reviewer R3 \u2014 add the test",
                     "Devil's Advocate's challenge 1 \u2014 add the test"):
            with self.subTest(item=item):
                self.assertFalse(self.tool.is_fix_note(item), item)

    def test_an_item_that_opens_with_a_finding_source_is_never_a_note(self):
        # #549 and the release reviews of v2026.12.3: a reading that took some of them as notes dropped the work of
        # others ("Security finding 2 verified. Escape the path there too"); the Lead names the owner instead.
        for item in ("Reviewer R2 re-checks the fix", "Security findings re-verified next round",
                     "Reviewer finding 3 confirmed, rename the option to MaxRetries",
                     "Security finding 2 verified. Escape the path there too",
                     "Reviewer finding 3 verified\u2014rename the option", "Reviewer R1 reviewed (rename the flag)"):
            with self.subTest(item=item):
                self.assertFalse(self.tool.is_fix_note(item), item)

    def test_a_step_6_decide_item_with_a_verb_of_reviewing_is_a_note(self):
        self.implemented()
        self.repo.log(row("6 Decide", "Lead", "RESULT: DECIDED \u2014 FIX: Security confirms the path is escaped", 9000))
        out = self.next()
        self.assertNotIn("orders a change without naming who makes it", out)
        self.assertNotIn("Launch: squad-dev", out)

    def test_a_step_6_decide_item_naming_a_review_finding_and_the_dev_is_corrected(self):
        self.assert_fix_corrected("Reviewer's R2 \u2014 Dev adds the missing test")

    def test_a_step_6_decide_reviewer_note_naming_the_dev_is_corrected(self):
        # A note that names the Dev cannot be told from ordered work: the Lead is asked to name the owner.
        self.assert_fix_corrected("Reviewer \u2014 re-checks the Dev's guard")

    def test_a_step_6_decide_reviewer_note_naming_the_developer_docs_launches_no_member(self):
        self.implemented()
        self.repo.log(row("6 Decide", "Lead", "RESULT: DECIDED \u2014 FIX: Reviewer \u2014 re-checks the developer docs",
                          9000))
        out = self.next()
        self.assertNotIn("orders a change without naming who makes it", out)
        self.assertNotIn("Launch: squad-dev", out)

    def test_a_tester_fix_of_a_step_6_decide_is_launched_on_tier_tests(self):
        self.repo.write("specs/issue-5/plan.md", plan_text("tests"))
        self.repo.log(INTAKE, PLANNED, SKIPPED, row("6 Coverage", "Tester", "written", 30000, "sonnet/medium"),
                      row("6 Decide", "Lead", "RESULT: DECIDED \u2014 FIX: Tester \u2014 assert y", 9000))
        self.assertIn("Launch: squad-tester, mode coverage", self.next())

    def test_a_step_6_decide_that_orders_no_fix_launches_nobody(self):
        self.implemented()
        self.repo.log(row("6 Decide", "Lead", "RESULT: DECIDED — accept, no FIX needed", 9000))
        self.assertNotIn("the work the Lead's decision orders", self.next())

    def test_the_orchestrators_skip_row_ends_step_4(self):
        self.repo.write("specs/issue-5/plan.md", plan_text())
        self.repo.log(INTAKE, PLANNED, SKIPPED)
        out = self.next()
        self.assertIn("Next: step 4 — Skeleton", out)
        self.assertIn('"4 Skeleton skipped" Orchestrator "skipped — <where the plan says it adds no API>"', out)
        self.repo.log(row("4 Skeleton", "Orchestrator", "Skipped: the plan adds only a private method"))
        self.assertIn("Next: step 5 — Tests first", self.next(), "the skip record is step 4")

    def test_a_plan_whose_signatures_state_no_api_needs_no_skeleton(self):
        signatures = "No public API changes, so no skeleton (step 4): the private `Refresh()` changes."
        self.repo.write("specs/issue-5/plan.md", plan_text(signatures=signatures))
        self.repo.log(INTAKE, PLANNED, SKIPPED)
        out = self.next()
        self.assertNotIn("Next: step 4", out)
        self.assertIn("Next: step 5 — Tests first", out)

    def test_a_plan_that_says_step_4_is_due_for_a_dependency_alone_gets_the_skeleton(self):
        # PiMonitor#313: no API, but the module requirement the Tester's tests need is step 4's.
        signatures = "No public API changes. Step 4 is due nonetheless, for the module requirement alone."
        self.repo.write("specs/issue-5/plan.md", plan_text(signatures=signatures))
        self.repo.log(INTAKE, PLANNED, SKIPPED)
        self.assertIn("Next: step 4 — Skeleton", self.next())

    def test_a_plan_that_says_step_4_is_not_due_gets_no_skeleton(self):
        # Review of #542: a negated statement turned the skeleton on.
        for signatures in ("No public API changes; step 4 due: no.", "No public API changes. No step 4 due."):
            with self.subTest(signatures=signatures):
                self.setUp()
                self.repo.write("specs/issue-5/plan.md", plan_text(signatures=signatures))
                self.repo.log(INTAKE, PLANNED, SKIPPED)
                self.assertNotIn("Next: step 4", self.next())

    def test_documentation_updates_come_after_the_code(self):
        self.implemented(documentation="- README.md: the new flag")
        out = self.next()
        self.assertIn("Next: step 6 — Documentation updates", out)
        self.assertIn('continue the agent of "6 Implement"', out)

    def test_a_plan_without_code_skips_steps_4_and_5_and_the_tests_tier_has_no_dev(self):
        self.repo.write("specs/issue-5/plan.md", plan_text("trivial", code_free=True))
        self.repo.log(INTAKE, PLANNED, SKIPPED)
        out = self.next()
        self.assertIn("steps 4–5 — not applicable", out)
        self.repo.log(row("4-5 Skipped", "Orchestrator", "no production or test code"))
        self.assertIn("the Dev's edits (no Tester's share in the plan)", self.next())
        self.repo.log(row("6 Implement", "Dev", "done", 9000, "sonnet/medium"))
        self.assertNotIn("Tester's share", self.next())
        self.repo.write("specs/issue-5/plan.md", plan_text("tests"))
        out = self.next()
        self.assertIn("the Tester writes the plan's tests (tier tests: no Dev)", out)

    def test_a_plan_the_lead_already_carried_out_skips_step_6_without_a_member(self):
        # DockerUpdateGuard#621: the Lead made the record edit in step 2; a `6 Skipped` row still left a Dev launch due.
        plan = plan_text("trivial", code_free=True,
                         documentation="- docs/UNIT_TESTS.md: the Tester adds the limit") + \
            "\n**No Dev or Tester work remains**: the Lead edited record 0083 in step 2.\n"
        self.repo.write("specs/issue-5/plan.md", plan)
        self.repo.log(INTAKE, PLANNED, SKIPPED, row("4-5 Skipped", "Orchestrator", "no production or test code"))
        out = self.next()
        self.assertIn("step 6 — not due: plan.md says the Lead made the whole change", out)
        self.assertNotIn("Launch: squad-dev", out)
        self.assertIn('"6 Skipped" Orchestrator', out)
        self.repo.log(row("6 Skipped", "Orchestrator", "nothing to build: the Lead made the record edit"))
        out = self.next()
        self.assertNotIn("Launch: squad-dev", out)
        self.assertNotIn("Tester's share", out)
        self.assertNotIn("step 6", out)

    def test_the_lead_made_change_statement_needs_a_line_of_its_own_outside_comments(self):
        for plan, expected in (("x\n- No Dev or Tester work remains.\n", True),
                               ("x\n<!-- No Dev or Tester work remains -->\n", False),
                               ("x\nThe Dev says No Dev or Tester work remains.\n", False)):
            with self.subTest(plan=plan):
                run = types.SimpleNamespace(plan=plan)
                self.assertEqual(self.tool.lead_made_change(run), expected, plan)

    def test_a_plan_without_code_launches_the_tester_for_the_share_the_plan_names(self):
        # Vandox#410: the plan gave the test documentation and a dry-run test to the Tester.
        plan = plan_text("trivial", code_free=True, documentation="- docs/UNIT_TESTS.md: the Tester adds the limit")
        self.repo.write("specs/issue-5/plan.md", plan)
        self.repo.log(INTAKE, PLANNED, SKIPPED, row("4-5 Skipped", "Orchestrator", "no production or test code"))
        self.assertIn("the Dev's edits; then the Tester's share the plan names", self.next())
        self.repo.log(row("6 Implement", "Dev", "done", 9000, "sonnet/medium"))
        out = self.next()
        self.assertIn("the Tester's share of a plan without production or test code", out)
        self.assertIn("Launch: squad-tester, mode coverage", out)
        self.assertIn("git apply --check", out)
        self.repo.log(row("6 Tester share", "Tester", "done", 9000, "sonnet/medium"))
        self.assertNotIn("Tester's share", self.next())

    def test_deferred_tests_keep_the_coverage_pass_due_until_the_tester_ran(self):
        # Censio#137: the gate passed, the orchestrator went on to step 7 with four deferred tests open.
        self.repo.write("specs/issue-5/plan.md", plan_text())
        self.repo.log(INTAKE, PLANNED, SKIPPED, row("4 Skeleton", "Dev", "done", 30000, "sonnet/medium"),
                      row("5 Tests first", "Tester", "red; Deferred: `test_a`, `test_b`", 30000, "sonnet/medium"),
                      row("6 Implement", "Dev", "green", 30000, "sonnet/medium"),
                      row("6 Coverage skipped", "Orchestrator", "the gate passes"))
        out = self.next()
        self.assertIn("the Tester's pass is due for the deferred tests", out)
        self.assertIn("the deferred tests (`test_a`, `test_b`)", out)
        self.repo.log(row("6 Coverage", "Tester", "deferred tests written", 9000, "sonnet/medium"))
        self.assertNotIn("deferred tests", self.next())

    def test_the_implement_step_names_the_coverage_pass_the_deferred_tests_make_due(self):
        # Censio#244: the orchestrator logged a coverage skip right after the Dev's row.
        self.repo.write("specs/issue-5/plan.md", plan_text())
        self.repo.log(INTAKE, PLANNED, SKIPPED, row("4 Skeleton", "Dev", "done", 30000, "sonnet/medium"),
                      row("5 Tests first", "Tester", "red; Deferred: `test_a`", 30000, "sonnet/medium"))
        self.assertIn("After it: the Tester's coverage pass for the deferred tests (`test_a`)", self.next())

    def test_a_deferred_test_whose_branch_the_dev_removed_needs_no_coverage_pass(self):
        # Vandox#470: the Tester deferred a test for a branch the Dev had already removed.
        self.repo.write("specs/issue-5/plan.md", plan_text())
        self.repo.log(INTAKE, PLANNED, SKIPPED, row("4 Skeleton", "Dev", "done", 30000, "sonnet/medium"),
                      row("5 Tests first", "Tester", "red; Deferred: `test_a`", 30000, "sonnet/medium"),
                      row("6 Implement", "Dev", "green; test_a still deferred", 30000, "sonnet/medium"))
        self.assertIn("the deferred tests (`test_a`)", self.next(), "naming the test is no removal")
        self.repo.log(row("6 Implement fix", "Dev", "removed the fallback branch test_a covered", 9000,
                          "sonnet/medium", continued=True),
                      row("6 Coverage skipped", "Orchestrator", "the gate passes"))
        self.assertNotIn("deferred tests", self.next())

    def test_a_passing_stamp_after_the_implementation_ends_the_coverage_pass(self):
        # Vandox#470: the gate passed on a head holding the implementation, yet the coverage step was asked again.
        self.repo.write("specs/issue-5/plan.md", plan_text())
        self.repo.log(INTAKE, PLANNED, SKIPPED, row("4 Skeleton", "Dev", "done", 30000, "sonnet/medium"),
                      row("5 Tests first", "Tester", "red; Deferred: none", 30000, "sonnet/medium"),
                      row("6 Implement", "Dev", "green", 30000, "sonnet/medium"))
        self.repo.write("src/a.py", "x = 2\n")
        self.repo.write("tests/test_a.py", TEST_FILE)
        self.repo.commit("implement")
        self.assertIn("Next: step 6", self.next())
        self.stamp()
        self.assertNotIn("Next: step 6", self.next())

    def test_a_tests_first_fix_round_without_a_deferred_line_keeps_the_deferred_tests(self):
        self.repo.write("specs/issue-5/plan.md", plan_text())
        self.repo.log(INTAKE, PLANNED, SKIPPED, row("4 Skeleton", "Dev", "done", 30000, "sonnet/medium"),
                      row("5 Tests first", "Tester", "red; Deferred: `test_a`", 30000, "sonnet/medium"),
                      row("5 Tests first fix", "Tester", "test_b now fails", 9000, "sonnet/medium", continued=True),
                      row("6 Implement", "Dev", "green", 30000, "sonnet/medium"),
                      row("6 Coverage skipped", "Orchestrator", "the gate passes"))
        self.assertIn("the deferred tests (`test_a`)", self.next())

    def test_no_deferred_tests_leave_the_skip_row_in_force(self):
        self.repo.write("specs/issue-5/plan.md", plan_text())
        self.repo.log(INTAKE, PLANNED, SKIPPED, row("4 Skeleton", "Dev", "done", 30000, "sonnet/medium"),
                      row("5 Tests first", "Tester", "red; Deferred: none", 30000, "sonnet/medium"),
                      row("6 Implement", "Dev", "green", 30000, "sonnet/medium"),
                      row("6 Coverage skipped", "Orchestrator", "the gate passes"))
        self.assertNotIn("Next: step 6", self.next())

    def test_a_trivial_feature_whose_tasks_put_the_tester_first_starts_with_tests_first(self):
        # Vandox#440: squad-next named the Dev's implement while tasks.md put the Tester's rows first.
        self.repo.git("mv", "specs/issue-5", "specs/feature-7-export")
        self.folder = self.repo.folder = "feature-7-export"
        self.repo.write("specs/feature-7-export/spec.md", SPEC)
        self.repo.write("specs/feature-7-export/plan.md", feature_plan("trivial"))
        tasks = TASKS.split("| 1 |")[0] + ("| 1 | G1 | test of export | tests/test_e.py | AC1, AC2 | — | Tester | [ ] |\n"
                                           "| 2 | G1 | Skeleton of export and header | src/e.py | AC1 | 1 | Dev | [ ] |\n"
                                           "| 3 | G1 | export and header | src/e.py | AC1, AC2 | 2 | Dev | [ ] |\n")
        self.repo.write("specs/feature-7-export/tasks.md", tasks)
        self.repo.log(row("1 Intake", "Orchestrator", "feature: label enhancement"),
                      row("2a Spec", "Lead", "RESULT: DONE", 50000),
                      row("2a Spec challenge", "Devil's Advocate", "VERDICT: NO OBJECTIONS", 9000),
                      row("2b Plan", "Lead", "RESULT: DONE", 9000, continued=True),
                      row("2b Challenge skipped", "Orchestrator", "challenge skipped — one option"))
        out = self.next()
        self.assertIn("step 5 — Tests first (G1) (tier trivial: tasks.md puts the Tester first)", out)
        self.repo.log(row("5 Tests first (G1)", "Tester", "red; Deferred: none", 9000, "sonnet/medium"))
        self.assertIn("step 6 — Implement (G1)", self.next())

    def test_a_reason_for_the_spec_length_in_the_leads_result_settles_the_size_warning(self):
        # Vandox#440: the Lead kept the length and said why; squad-next asked for another launch to log it.
        self.repo.git("mv", "specs/issue-5", "specs/feature-7-export")
        self.folder = self.repo.folder = "feature-7-export"
        self.repo.write("specs/feature-7-export/spec.md", SPEC.replace("Users cannot export.", "word " * 900))
        self.repo.log(row("1 Intake", "Orchestrator", "feature: label enhancement"),
                      row("2a Spec", "Lead", "RESULT: DONE — spec of the upload size limit", 50000))
        self.assertIn("2a Spec revise (size)", self.next(), "the first spec row was written before the warning")
        self.assertIn("2a Spec revise (size)", self.next())
        self.repo.log(row("2a Spec", "Lead", "RESULT: DONE — kept the length: the procedure needs every step", 9000,
                          continued=True))
        out = self.next()
        self.assertNotIn("2a Spec revise (size)", out)
        self.assertIn("Spec challenge", out)

    def test_an_agent_continued_in_another_mode_is_never_continued_again(self):
        # Censio#140: the Tester's coverage agent was continued for tests first of the next group.
        self.repo.git("mv", "specs/issue-5", "specs/feature-7-export")
        self.folder = "feature-7-export"
        self.repo.folder = self.folder
        self.repo.write("specs/feature-7-export/spec.md", SPEC)
        self.repo.write("specs/feature-7-export/plan.md", feature_plan())
        self.repo.write("specs/feature-7-export/tasks.md", TASKS)
        self.repo.log(row("1 Intake", "Orchestrator", "feature: label enhancement"),
                      row("2a Spec", "Lead", "RESULT: DONE", 50000),
                      row("2a Spec challenge", "Devil's Advocate", "VERDICT: NO OBJECTIONS", 9000),
                      row("2b Plan", "Lead", "RESULT: DONE", 9000, continued=True),
                      row("2b Challenge skipped", "Orchestrator", "challenge skipped — one option"),
                      row("4 Skeleton (G1)", "Dev", "done", 30000, "sonnet/medium"),
                      row("5 Tests first (G1)", "Tester", "red", 30000, "sonnet/medium"),
                      row("6 Implement (G1)", "Dev", "green", 30000, "sonnet/medium"),
                      row("6 Coverage (G1)", "Tester", "covered", 30000, "sonnet/medium"),
                      row("4 Skeleton (G2)", "Dev", "done", 9000, "sonnet/medium", continued="4 Skeleton (G1)"),
                      row("5 Tests first (G2)", "Tester", "red", 9000, "sonnet/medium", continued=True),
                      row("6 Implement (G2)", "Dev", "green", 9000, "sonnet/medium", continued="6 Implement (G1)"))
        out = self.next()
        self.assertIn("Next: step 6 — Coverage (G2)", out)
        self.assertIn('the agent of "6 Coverage (G1)" was continued in another mode at "5 Tests first (G2)"', out)
        self.assertIn("short: the plan or task group", out)

    def test_task_groups_continue_the_agent_of_the_same_mode(self):
        self.repo.git("mv", "specs/issue-5", "specs/feature-7-export")
        self.folder = "feature-7-export"
        self.repo.folder = self.folder
        self.repo.write("specs/feature-7-export/spec.md", SPEC)
        self.repo.write("specs/feature-7-export/plan.md", feature_plan())
        self.repo.write("specs/feature-7-export/tasks.md", TASKS)
        self.repo.log(row("1 Intake", "Orchestrator", "feature: label enhancement"),
                      row("2a Spec", "Lead", "RESULT: DONE", 50000),
                      row("2a Spec challenge", "Devil's Advocate", "VERDICT: NO OBJECTIONS", 9000))
        out = self.next()
        self.assertIn("Next: step 2b — Plan", out)
        self.assertIn('continue the agent of "2a Spec"', out)
        self.repo.log(row("2b Plan", "Lead", "RESULT: DONE", 9000, continued=True),
                      row("2b Challenge skipped", "Orchestrator", "challenge skipped — one option"),
                      row("4 Skeleton (G1)", "Dev", "done", 30000, "sonnet/medium"),
                      row("5 Tests first (G1)", "Tester", "red", 30000, "sonnet/medium"),
                      row("6 Implement (G1)", "Dev", "green", 30000, "sonnet/medium"),
                      row("6 Coverage skipped (G1)", "Orchestrator", "passes"))
        out = self.next()
        self.assertIn("Next: step 4 — Skeleton (G2)", out)
        self.assertIn('--agent-id <id> --continued-from "4 Skeleton (G1)"', out)
        self.repo.log(row("4 Skeleton (G2)", "Dev", "done", 9000, "sonnet/medium", continued="4 Skeleton (G1)"))
        out = self.next()
        self.assertIn("Next: step 5 — Tests first (G2)", out)
        self.assertIn('"5 Tests first (G2)" "Tester" "<the result>" --agent-id <id> --continued --next\n', out)

    def test_a_planned_file_the_skeleton_left_unchanged_goes_back_to_the_dev(self):
        # Censio#193: the skeleton report named a function its file did not hold.
        self.feature(TASKS)
        self.repo.log(row("4 Skeleton (G1)", "Dev", "done", 9000))
        self.assertIn("First: the skeleton changed none of src/e.py, which its task rows name", self.next())
        self.repo.write("src/e.py", "def export():\n    raise NotImplementedError\n")
        self.repo.commit("skeleton")
        out = self.next()
        self.assertIn("Next: step 5 — Tests first (G1)", out)
        self.assertNotIn("First: the skeleton changed none", out)

    def test_task_rows_a_review_decision_adds_run_as_the_round_fixes_not_as_step_4(self):
        # Vandox#523: the Lead's review decision added group R1; `8 Skeleton fix` and `8 Fix` rows did its work, and
        # squad-next.py kept printing "Next: step 4 — Skeleton (R1)" from step 9 on.
        tasks = TASKS + "| 5 | R1 | Skeleton of the fix | src/e.py | AC1 | 4 | Dev | [ ] |\n" \
                        "| 6 | R1 | fix | src/e.py | AC1 | 5 | Dev | [ ] |\n"
        self.feature(tasks)
        for group in ("G1", "G2"):
            self.repo.log(row(f"4 Skeleton ({group})", "Dev", "done", 9000),
                          row(f"5 Tests first ({group})", "Tester", "red; Deferred: none", 9000),
                          row(f"6 Implement ({group})", "Dev", "green", 9000),
                          row(f"6 Coverage skipped ({group})", "Orchestrator", "the gate passes"))
        self.repo.log(row("8 Review", "Reviewer", "VERDICT: BLOCKING 1 | NON-BLOCKING 0 on abc1234", 9000),
                      row("8 Decide (review 1)", "Lead", "RESULT: DECIDED — FIX: Dev — tasks 5-6 added", 9000),
                      row("8 Skeleton fix", "Dev", "done", 9000), row("8 Fix", "Dev", "done", 9000),
                      row("8 Review delta", "Reviewer", "VERDICT: APPROVE on abc1234", 9000, continued=True))
        out = self.next()
        self.assertNotIn("Skeleton (R1)", out)
        self.assertNotIn("Next: step 4", out)
        self.assertNotIn("Next: step 5", out)

    def test_a_group_with_any_name_counts_its_tagged_rows(self):
        self.assertTrue(self.tool.in_group(self.tool.Row(0, "4 Skeleton (R1)", "4", "squad-dev", "done"), "R1"))
        self.assertFalse(self.tool.in_group(self.tool.Row(0, "4 Skeleton (R12)", "4", "squad-dev", "done"), "R1"))

    def test_a_committed_skeleton_with_a_parenthesized_extension_counts_as_changed(self):
        # DockerUpdateGuard#616: `X.razor(.cs)` was cut at the parenthesis, so a committed skeleton read as unchanged.
        self.feature(TASKS.replace("| 1 | G1 | Skeleton of export | src/e.py |",
                                   "| 1 | G1 | Skeleton of export | src/UI/X.razor(.cs), src/UI/Y.razor(.cs, .css) |"))
        self.repo.log(row("4 Skeleton (G1)", "Dev", "done", 9000))
        for name in ("X.razor", "X.razor.cs", "Y.razor", "Y.razor.cs", "Y.razor.css"):
            self.repo.write(f"src/UI/{name}", "// skeleton\n")
        self.repo.commit("skeleton")
        out = self.next()
        self.assertIn("Next: step 5 — Tests first (G1)", out)
        self.assertNotIn("First: the skeleton changed none", out)
        self.assertEqual(self.tool.cell_paths("src/UI/Y.razor(.cs, .css), docs/x.md"),
                         ["src/UI/Y.razor", "src/UI/Y.razor.cs", "src/UI/Y.razor.css", "docs/x.md"])

    def test_a_brace_group_in_a_files_cell_names_one_path_per_choice(self):
        # DockerUpdateGuard#595: the commas inside the braces split the path.
        self.feature(TASKS.replace("| 1 | G1 | Skeleton of export | src/e.py |",
                                   "| 1 | G1 | Skeleton of export | src/{e,f}.py |"))
        self.repo.log(row("4 Skeleton (G1)", "Dev", "done", 9000))
        self.repo.write("src/e.py", "def export():\n    raise NotImplementedError\n")
        self.repo.commit("skeleton e")
        self.assertIn("First: the skeleton changed none of src/f.py, which its task rows name", self.next())
        self.repo.write("src/f.py", "def header():\n    raise NotImplementedError\n")
        self.repo.commit("skeleton f")
        self.assertNotIn("First: the skeleton changed none", self.next())
        self.assertEqual(self.tool.cell_paths("`src/UI/Dash{A, B}Data.cs`, docs/x.md"),
                         ["src/UI/DashAData.cs", "src/UI/DashBData.cs", "docs/x.md"])

    def test_a_file_named_with_braces_counts_as_changed_when_that_file_changed(self):
        # F1-Telemetry#776: `RepositoryBase{TQueryable,TEntity}.cs` is one file, not a choice of two.
        self.feature(TASKS.replace("| 1 | G1 | Skeleton of export | src/e.py |",
                                   "| 1 | G1 | Skeleton of export | src/RepositoryBase{TQueryable,TEntity}.cs, src/g.py |"))
        self.repo.log(row("4 Skeleton (G1)", "Dev", "done", 9000))
        self.repo.write("src/RepositoryBase{TQueryable,TEntity}.cs", "// skeleton\n")
        self.repo.commit("skeleton braces")
        self.assertIn("First: the skeleton changed none of src/g.py, which its task rows name", self.next())
        self.repo.write("src/g.py", "def g():\n    raise NotImplementedError\n")
        self.repo.commit("skeleton")
        self.assertNotIn("First: the skeleton changed none", self.next())

    def test_a_generic_type_file_counts_for_its_planned_plain_name(self):
        # Censio#320: the plan named `Field.razor.cs`, RH4001 requires `Field{TKey}.razor.cs`.
        self.feature(TASKS.replace("| 1 | G1 | Skeleton of export | src/e.py |",
                                   "| 1 | G1 | Skeleton of export | src/Field.razor.cs |"))
        self.repo.log(row("4 Skeleton (G1)", "Dev", "done", 9000))
        self.repo.write("src/Field{TKey}.razor.cs", "// skeleton\n")
        self.repo.commit("skeleton")
        self.assertNotIn("First: the skeleton changed none", self.next())

    def test_every_brace_group_of_a_path_expands(self):
        # Template#494: a second group on the same path, and a group inside a group.
        self.assertEqual(self.tool.cell_paths("src/{a,b}/{c,d}.go"),
                         ["src/a/c.go", "src/a/d.go", "src/b/c.go", "src/b/d.go"])
        self.assertEqual(self.tool.cell_paths("a/{b,{c,d}}.py"), ["a/b.py", "a/c.py", "a/d.py"])
        self.assertEqual(self.tool.cell_paths("`src/{a,b}.cs`, tests/{c,d}_test.go"),
                         ["src/a.cs", "src/b.cs", "tests/c_test.go", "tests/d_test.go"])
        for cell, paths in (("src/A.cs, src/B.cs", ["src/A.cs", "src/B.cs"]),
                            ("templates/{{name}}.tmpl", ["templates/{{name}}.tmpl"]),
                            ("src/{A}.cs", ["src/{A}.cs"]), ("{{TODO: a, b}}", []),
                            ("src/x.cs (`{a, b}` options)", ["src/x.cs"]),
                            ("src/{A ,B}.cs", ["src/A.cs", "src/B.cs"]), ("src/{A,B }.cs", ["src/A.cs", "src/B.cs"]),
                            ("src/{ A, B }.cs", ["src/A.cs", "src/B.cs"])):
            with self.subTest(cell=cell):
                self.assertEqual(self.tool.cell_paths(cell), paths, cell)

    def test_a_glob_a_directory_or_a_bare_file_name_counts_as_changed_when_a_matching_file_changed(self):
        # DockerUpdateGuard#465, #477, Censio#202: the cell named a bare name, a glob or a directory.
        for cell, changed in (("e.py", "src/e.py"), ("src/**", "src/deep/e.py"), ("src/*", "src/e.py"),
                              ("src/", "src/e.py"), ("src/deep", "src/deep/e.py"),
                              ("src/Censio.Pipe", "src/Censio.Pipe/Reader.cs"), ("Dockerfile", "deploy/Dockerfile")):
            with self.subTest(cell=cell):
                self.assertTrue(self.tool.planned_path_changed(cell, {changed}), cell)
        for cell in ("f.py", "lib/**", "lib/", "src/f.py"):
            with self.subTest(cell=cell):
                self.assertFalse(self.tool.planned_path_changed(cell, {"src/e.py"}), cell)

    def test_a_path_short_of_the_repository_root_counts_as_changed_when_a_changed_file_ends_in_it(self):
        # Censio#280: tasks.md named `Components/Pages/DataPageBase.cs`, the branch changed it under src/Censio.Server.
        changed = {"src/Censio.Server/Components/Pages/DataPageBase.cs"}
        for cell in ("Components/Pages/DataPageBase.cs", "Pages/DataPageBase.cs", "DataPageBase.cs",
                     "Components/Pages", "Components/Pages/", "./Components/Pages/DataPageBase.cs"):
            with self.subTest(cell=cell):
                self.assertTrue(self.tool.planned_path_changed(cell, changed), cell)
        for cell in ("ages/DataPageBase.cs", "Components/Pages/Other.cs", "Server/Components/Page",
                     "Other/Pages/DataPageBase.cs"):
            with self.subTest(cell=cell):
                self.assertFalse(self.tool.planned_path_changed(cell, changed), cell)

    def test_a_continuation_names_how_far_the_agent_is_from_the_cap(self):
        # Vandox#514: the cap warning came only after the continuation that crossed it.
        tool = self.tool
        self.assertEqual(tool.cap_left({"continuations": 4, "tokens": 10000}),
                         "cap at 5 continuations or 250,000 tokens: the last continuation, its next launch is fresh")
        self.assertIn("past half the tokens", tool.cap_left({"continuations": 1, "tokens": 140000}))
        self.assertEqual(tool.cap_left({"continuations": 1, "tokens": 10000}),
                         "cap at 5 continuations or 250,000 tokens")

    def test_a_tests_first_agent_past_the_token_cap_is_not_continued_for_the_next_group(self):
        # DockerUpdateGuard#477: the tests-first agent of G1 had reached 397,492 tokens before the G3 tests-first.
        rows = [row("5 Tests first (G1)", "Tester", "red", 290089), row("6 Coverage (G1)", "Tester", "ok", 102341),
                row("5 Tests first (G2)", "Tester", "red", 107403, continued="5 Tests first (G1)"),
                row("6 Coverage (G2)", "Tester", "ok", 51427, continued=True)]
        log = self.tool.squad_log()
        run = types.SimpleNamespace(rows=self.tool.parse_rows(log.parse_rows("".join(rows))))
        run.of = lambda who, *_, **__: [r for r in run.rows if r.who == who]
        chain, why, _, _ = self.tool.pick_chain(run, "squad-tester", "tests-first", self.tool.SAME)
        self.assertIsNone(chain, "a chain past the cap is never continued")
        self.assertIn("397,492 tokens", why)

    def test_a_skip_row_ends_step_4_for_its_group_and_one_without_a_group_for_every_group(self):
        self.repo.git("mv", "specs/issue-5", "specs/feature-7-export")
        self.folder = self.repo.folder = "feature-7-export"
        self.repo.write("specs/feature-7-export/spec.md", SPEC)
        self.repo.write("specs/feature-7-export/plan.md", feature_plan())
        self.repo.write("specs/feature-7-export/tasks.md", TASKS)
        self.repo.log(row("1 Intake", "Orchestrator", "feature: label enhancement"),
                      row("2a Spec", "Lead", "RESULT: DONE", 50000),
                      row("2a Spec challenge", "Devil's Advocate", "VERDICT: NO OBJECTIONS", 9000),
                      row("2b Plan", "Lead", "RESULT: DONE", 9000, continued=True),
                      row("2b Challenge skipped", "Orchestrator", "challenge skipped — one option"))
        self.assertIn('"4 Skeleton skipped (G1)" Orchestrator', self.next())
        self.repo.log(row("4 Skeleton skipped (G2)", "Orchestrator", "the group adds no API"))
        self.assertIn("Next: step 4 — Skeleton (G1)", self.next(), "a skip of G2 leaves G1's skeleton due")
        self.repo.log(row("4 Skeleton skipped", "Orchestrator", "the plan adds no API"))
        self.assertIn("Next: step 5 — Tests first (G1)", self.next())


    def feature(self, tasks):
        """A feature through the plan (no challenge) with the given tasks.md."""
        self.repo.git("mv", "specs/issue-5", "specs/feature-7-export")
        self.folder = self.repo.folder = "feature-7-export"
        self.repo.write("specs/feature-7-export/spec.md", SPEC)
        self.repo.write("specs/feature-7-export/plan.md", feature_plan())
        self.repo.write("specs/feature-7-export/tasks.md", tasks)
        self.repo.log(row("1 Intake", "Orchestrator", "feature: label enhancement"),
                      row("2a Spec", "Lead", "RESULT: DONE", 50000),
                      row("2a Spec challenge", "Devil's Advocate", "VERDICT: NO OBJECTIONS", 9000),
                      row("2b Plan", "Lead", "RESULT: DONE", 9000, continued=True),
                      row("2b Challenge skipped", "Orchestrator", "challenge skipped — one option"))

    def group_one_done(self):
        self.repo.log(row("4 Skeleton (G1)", "Dev", "done", 30000, "sonnet/medium"),
                      row("5 Tests first (G1)", "Tester", "red", 30000, "sonnet/medium"),
                      row("6 Implement (G1)", "Dev", "green", 30000, "sonnet/medium"),
                      row("6 Coverage skipped (G1)", "Orchestrator", "passes"))

    def test_an_orchestrator_row_of_step_5_ends_tests_first_for_its_group(self):
        self.feature(TASKS)
        self.group_one_done()
        self.repo.log(row("4 Skeleton (G2)", "Dev", "done", 9000, "sonnet/medium", continued="4 Skeleton (G1)"))
        out = self.next()
        self.assertIn("Next: step 5 — Tests first (G2)", out)
        self.assertIn('"5 Tests first skipped (G2)" Orchestrator', out, "the skip row is offered")
        self.repo.log(row("5 Tests first (G2)", "Orchestrator", "Tester launch denied, relaunching"))
        self.assertIn("Next: step 5 — Tests first (G2)", self.next(), "a row that does not say it skipped ends nothing")
        self.repo.log(row("5 Tests first (G2)", "Orchestrator", "skipped — G2 adds no production behaviour"))
        self.assertIn("Next: step 6 — Implement (G2)", self.next(), "an orchestrator skip row of step 5 ends it")

    def test_an_orchestrator_skip_row_ends_the_implementation_of_the_group_it_names(self):
        # PlexToJellyfinSync#292: the skeleton was the whole change, nothing was left to implement.
        self.feature(TASKS)
        self.repo.log(row("4 Skeleton (G1)", "Dev", "the whole framework move", 30000, "sonnet/medium"),
                      row("5 Tests first (G1)", "Tester", "tests adapted", 30000, "sonnet/medium"))
        out = self.next()
        self.assertIn("Next: step 6 — Implement (G1)", out)
        self.assertIn('"6 Implement skipped (G1)" Orchestrator', out, "the skip row is offered")
        self.repo.log(row("6 Implement skipped", "Orchestrator", "skipped — nothing left"))
        self.assertIn("Next: step 6 — Implement (G1)", self.next(), "a feature's skip row names its group")
        self.repo.log(row("6 Implement skipped (G1)", "Orchestrator", "skipped — the skeleton was the whole change"))
        out = self.next()
        self.assertNotIn("Implement (G1)", out)
        self.assertIn("Coverage (G1)", out, "the coverage pass of the group still runs")

    def test_a_skip_row_of_step_5_without_a_group_ends_it_for_every_group(self):
        self.feature(TASKS)
        self.repo.log(row("4 Skeleton skipped", "Orchestrator", "the plan adds no API"),
                      row("5 Tests first skipped", "Orchestrator", "skipped — documentation only"))
        self.assertIn("Next: step 6 — Implement (G1)", self.next())

    def test_a_coverage_row_without_a_group_ends_the_coverage_pass_of_every_group(self):
        self.feature(TASKS)
        self.group_one_done()
        self.repo.log(row("4 Skeleton (G2)", "Dev", "done", 9000, "sonnet/medium", continued="4 Skeleton (G1)"),
                      row("5 Tests first (G2)", "Tester", "red", 9000, "sonnet/medium", continued=True),
                      row("6 Implement (G2)", "Dev", "green", 9000, "sonnet/medium", continued="6 Implement (G1)"))
        self.assertIn("Next: step 6 — Coverage (G2)", self.next())
        self.repo.log(row("6 Coverage gate (all groups)", "Orchestrator", "PASS"))
        self.assertNotIn("Coverage (G2)", self.next())

    def test_an_untagged_step_6_decide_of_a_feature_belongs_to_the_latest_group_of_steps_4_to_6(self):
        # Release review: the launch of `--launch squad-lead decide` prints no group, the ordered fix was lost.
        self.feature(TASKS)
        self.group_one_done()
        self.repo.log(row("4 Skeleton (G2)", "Dev", "done", 9000, "sonnet/medium", continued="4 Skeleton (G1)"),
                      row("5 Tests first (G2)", "Tester", "red", 9000, "sonnet/medium", continued=True),
                      row("6 Implement (G2)", "Dev", "green", 9000, "sonnet/medium", continued="6 Implement (G1)"),
                      row("6 Coverage skipped (G2)", "Orchestrator", "the gate passes; 2 lines not unit-testable"),
                      row("6 Decide", "Lead", "RESULT: DECIDED \u2014 FIX: Dev \u2014 remove the unreachable guard", 9000))
        out = self.next()
        self.assertIn("step 6 \u2014 the work the Lead's decision orders (G2)", out)
        self.assertIn('"6 Implement (decide) (G2)"', out)

    def test_a_coverage_row_without_a_group_before_a_groups_implementation_leaves_its_pass_due(self):
        self.feature(TASKS)
        self.group_one_done()
        self.repo.log(row("6 Coverage gate", "Orchestrator", "PASS"),
                      row("4 Skeleton (G2)", "Dev", "done", 9000, "sonnet/medium", continued="4 Skeleton (G1)"),
                      row("5 Tests first (G2)", "Tester", "red", 9000, "sonnet/medium", continued=True),
                      row("6 Implement (G2)", "Dev", "green", 9000, "sonnet/medium", continued="6 Implement (G1)"))
        self.assertIn("Next: step 6 — Coverage (G2)", self.next())

    def test_a_documentation_group_needs_no_skeleton_and_no_tests_first(self):
        self.feature(TASKS + "| 5 | G3 | Area document | `docs/areas/export.md` | AC1 | 4 | Dev | [ ] |\n"
                     "| 6 | G3 | Test doubles | `tests/fixtures/README.md` | AC2 | 4 | Tester | [ ] |\n")
        self.group_one_done()
        self.repo.log(row("4 Skeleton (G2)", "Dev", "done", 9000, "sonnet/medium", continued="4 Skeleton (G1)"),
                      row("5 Tests first (G2)", "Tester", "red", 9000, "sonnet/medium", continued=True),
                      row("6 Implement (G2)", "Dev", "green", 9000, "sonnet/medium", continued="6 Implement (G1)"),
                      row("6 Coverage skipped (G2)", "Orchestrator", "passes"))
        out = self.next()
        self.assertIn("Next: step 6 — Documentation (G3)", out)
        self.assertNotIn("Tests first (G3)", out)
        self.repo.log(row("6 Documentation (G3)", "Dev", "written", 9000, "sonnet/medium", continued=True))
        out = self.next()
        self.assertIn("Launch: squad-tester, mode coverage", out, "the Tester writes the group's test documentation")
        self.assertIn('"6 Test documentation (G3)"', out)
        self.repo.log(row("6 Test documentation (G3)", "Tester", "written", 9000, "sonnet/medium"))
        self.assertNotIn("Next: step 6 — Documentation (G3)", self.next(), "the group is done after both rows")

    def test_a_note_in_parentheses_naming_code_keeps_a_group_out_of_documentation(self):
        self.feature(TASKS + "| 5 | G3 | Setting | `README.md` (read in `src/Settings.py`) | AC1 | 4 | Dev | [ ] |\n")
        self.assertFalse(self.tool.documentation_cell("`README.md` (read in `src/Settings.py`)"))
        self.assertTrue(self.tool.documentation_cell("`docs/areas/a.md`, `tests/Fixtures/README.md`"))

    def test_the_pm_group_runs_no_member(self):
        self.feature(TASKS.replace("| 1 | G1 |", "| 0 | PM | Layout probe | `specs/x/log.md` | AC1 | — | "
                                   "Product Manager | [ ] |\n| 1 | G1 |"))
        out = self.next()
        self.assertIn("Next: step 4 — Skeleton (G1)", out)
        self.assertNotIn("(PM)", out)


class TestVerdictLines(NextTest):
    def test_objections_with_notes_in_parentheses_are_counted(self):
        tool = self.tool
        line = ("VERDICT: OBJECTIONS 1 major (N3/AC3 unsatisfiable: small integers, delta (sum) relations), 5 minor "
                "(E8 vs N4/AC7, time shift bounds)")
        self.assertEqual(tool.objections(tool.Row(0, "2a Spec challenge", "2a", tool.ADVOCATE, line)), (1, 5))
        self.assertIsNone(tool.verdict_problem(tool.ADVOCATE, line))

    def test_review_counts_with_notes_in_parentheses_are_counted(self):
        tool = self.tool
        line = "VERDICT: BLOCKING 2 (S1, S2) | NON-BLOCKING 1 (wording) on 0123456789abcdef"
        found = tool.REVIEW.search(line)
        self.assertEqual((found.group("blocking"), found.group("nonblocking"), found.group("sha")),
                         ("2", "1", "0123456789abcdef"))

    def test_an_approval_with_a_note_keeps_its_sha_and_a_cut_short_line_is_named(self):
        tool = self.tool
        self.assertEqual(tool.REVIEW.search("VERDICT: APPROVE (no findings) on 0123456789abcdef").group("sha"),
                         "0123456789abcdef")
        cut = "VERDICT: BLOCKING 0 (a (b (c))) | NON-BLOCKING 2 on 0123456789abcdef"
        self.assertIsNotNone(tool.verdict_problem(tool.REVIEWER, cut), "a line read only in part is named")
        self.assertIsNone(tool.verdict_problem(tool.REVIEWER, "VERDICT: BLOCKING 1 | NON-BLOCKING 0 on 0123456789ab"))

    def test_a_spec_challenge_with_notes_moves_on_to_the_lead_revision(self):
        self.repo.git("mv", "specs/issue-5", "specs/feature-7-export")
        self.folder = self.repo.folder = "feature-7-export"
        self.repo.write("specs/feature-7-export/spec.md", SPEC)
        self.repo.log(row("1 Intake", "Orchestrator", "feature: label enhancement"),
                      row("2a Spec", "Lead", "RESULT: DONE", 50000),
                      row("2a Spec challenge", "Devil's Advocate", "VERDICT: OBJECTIONS 1 major (N3 unsatisfiable), "
                          "5 minor (E8 vs N4, AC7 name match)", 9000))
        out = self.next()
        self.assertIn("Next: step 2a — a major spec objection", out)
        self.repo.log(row("2a Spec challenge (revise)", "Lead", "RESULT: DONE — all objections answered", 9000,
                          continued=True))
        self.assertNotIn("step 2a", self.next())


class TestReviewAndAfter(NextTest):
    def test_the_review_set_follows_the_tier_and_a_round_follows_a_stamp(self):
        self.implemented()
        self.stamp()
        out = self.next()
        self.assertIn("Next: step 8 — Review, round 1 (full): squad-reviewer (mode review)", out)
        self.assertIn("No Security diff review on tier standard", out)
        self.assertNotIn("squad-security", out)
        self.repo.log(self.reviewed("8 Review", "VERDICT: BLOCKING 1 \\| NON-BLOCKING 0", 60000))
        out = self.next()
        self.assertIn("Launch: squad-dev, mode fix — code and documentation", out)
        self.assertIn('"8 Fix" "Dev" "<the result>" --agent-id <id> --continued', out)
        for round_number in (1, 2):
            self.repo.log(row("8 Fix", "Dev", "fixed", 9000, "sonnet/medium", continued=True))
            self.repo.write("src/a.py", f"x = {round_number + 2}\n")
            self.repo.commit("fix")
            self.assertIn("the code changed since the gate stamp", self.next())
            self.stamp()
            out = self.next()
            self.assertIn("Review, delta round", out)
            self.assertIn('continue the agent of "8 Review"', out)
            self.repo.log(self.reviewed("8 Review delta", "VERDICT: BLOCKING 1 \\| NON-BLOCKING 0", 9000,
                              continued=True))
        out = self.next()
        self.assertIn("blocking findings after two delta rounds", out)
        self.assertIn('"8 Decide (loop limit)"', out)

    def test_a_security_tier_reviews_with_both_and_non_blocking_findings_go_to_the_lead_first(self):
        self.implemented("security", "authentication")
        self.stamp()
        out = self.next()
        self.assertIn("squad-reviewer (mode review), squad-security (mode diff)", out)
        self.assertIn('"8 Security diff" "Security"', out)
        self.repo.log(self.reviewed("8 Review", "VERDICT: BLOCKING 0 \\| NON-BLOCKING 2", 60000),
                      row("8 Security diff", "Security", "VERDICT: APPROVED", 60000))
        out = self.next()
        self.assertIn("non-blocking findings (*Non-blocking findings*)", out)
        self.repo.log(row("8 Decide", "Lead", "RESULT: DECIDED — linked issues", 9000))
        out = self.next()
        self.assertIn("Next: step 9 — PR approval", out)
        self.assertIn('"9 PR approval" Orchestrator "approved by checklist"', out)

    def test_a_delta_round_with_only_non_blocking_findings_is_read_without_a_blocking_count(self):
        self.implemented()
        self.stamp()
        self.repo.log(self.reviewed("8 Review", "VERDICT: BLOCKING 1 \\| NON-BLOCKING 0", 60000),
                      row("8 Fix", "Dev", "fixed", 9000, "sonnet/medium", continued=True))
        self.repo.write("src/a.py", "x = 3\n")
        self.repo.commit("fix")
        self.stamp()
        self.repo.log(self.reviewed("8 Review delta", "VERDICT: NON-BLOCKING 1", 9000, continued=True))
        out = self.next()
        self.assertNotIn("carries no VERDICT line", out)
        self.assertIn("non-blocking findings (*Non-blocking findings*)", out)

    def test_the_verdict_line_must_name_the_stamped_code(self):
        self.implemented()
        self.stamp()
        stamped = self.repo.git("rev-parse", "HEAD~1")
        self.repo.log(row("8 Review", "Reviewer", "VERDICT: APPROVE", 60000))
        out = self.next()
        self.assertIn("the Reviewer's verdict line names no code SHA: the round cannot be matched to the stamp on "
                      f"{stamped[:12]}", out)
        self.assertIn('continue the agent of "8 Review"', out)
        self.assertIn(f"the stamp's code SHA {stamped}: it reviews that SHA", out)
        self.assertIn('"8 Review (stamp SHA)" "Reviewer"', out)
        garbled = stamped[:9] + ("0" if stamped[9] != "0" else "1") + stamped[10:]
        self.repo.log(row("8 Review (stamp SHA)", "Reviewer", f"VERDICT: APPROVE on {garbled}", 9000, continued=True))
        self.assertIn(f"names {garbled[:12]}, not the stamped code {stamped[:12]}: a stale round", self.next())
        self.repo.log(row("8 Review (stamp SHA)", "Reviewer", f"VERDICT: APPROVE on {stamped[:7]}", 9000,
                          continued=True))
        self.assertIn("Next: step 9 — PR approval", self.next(), "a short SHA of the stamp")
        self.repo.write("src/a.py", "x = 5\n")
        self.repo.commit("fix")
        self.stamp()
        self.repo.log(row("8 Review delta", "Reviewer", f"VERDICT: APPROVE on {stamped}", 9000, continued=True))
        self.assertIn("a stale round", self.next(), "the code of the stamp before")
        self.repo.log(self.reviewed("8 Review delta", "VERDICT: APPROVE", 9000, continued=True))
        self.assertIn("Next: step 9 — PR approval", self.next(), "a commit that touched only specs/ after the stamp")
        stamped = self.repo.git("rev-parse", "HEAD~1")
        self.repo.write("docs/USER_GUIDE.md", "# Guide\n\nRun it.\n")
        self.repo.commit("documentation of the dry run")
        docs_head = self.repo.git("rev-parse", "HEAD")
        tool = self.tool
        run = tool.Run(self.repo.root, self.folder, [], False)
        self.assertTrue(tool.names_stamped_code(run, docs_head, stamped), "Censio#176: a later head adding docs only")
        self.assertFalse(tool.names_stamped_code(run, stamped, docs_head), "an earlier head did not read the docs edit")

    def test_a_manual_test_of_the_plan_runs_before_the_review(self):
        # Censio#176, Vandox#440: the dry run came after the review approved the head and cost a delta round.
        self.implemented(test="manual: the Product Manager runs the guide on the server")
        self.stamp()
        out = self.next()
        self.assertIn("Next: step 7 — the manual test of AC1 before the review", out)
        self.assertIn('"7 Manual test" "Product Manager"', out)
        self.repo.log(row("7 Answer", "Product Manager", "an answer to an escalation"))
        self.assertIn("the manual test of AC1", self.next(), "another Product Manager row ends nothing")
        self.repo.log(row("7 Manual test", "Product Manager", "AC1 pass"))
        self.assertIn("Next: step 8", self.next())

    def test_a_manual_criterion_over_a_private_input_is_the_testers_step_6_launch(self):
        # Censio#125: the stamp followed the coverage pass without naming the Tester's run over the private recording.
        self.implemented(test="manual: the Tester replays the private recording, never committed")
        out = self.next()
        self.assertIn("Next: step 6 — the Tester's check of AC1 over a private input", out)
        self.assertIn("Launch: squad-tester, mode coverage", out)
        self.assertIn('"6 Private check"', out)
        self.assertIn('"<PASS or FAIL per criterion, then the result>"', out, "the token the failure check reads")
        self.repo.log(row("6 Private check", "Tester", "AC1 passed on the private recording", 20000, "sonnet/medium"))
        self.assertNotIn("over a private input", self.next(), "one row ends the step")

    def test_a_third_failed_private_check_escalates_to_the_product_manager(self):
        self.implemented(test="manual: the Tester replays the private recording, never committed")
        for _ in range(2):
            self.repo.log(row("6 Private check", "Tester", "AC1 FAIL", 9000, "sonnet/medium"),
                          row("6 Decide (private check)", "Lead", "RESULT: DECIDED — FIX: a group", 9000),
                          row("6 Implement (private check)", "Dev", "fixed", 9000, "sonnet/medium"))
        self.repo.log(row("6 Private check", "Tester", "AC1 FAIL", 9000, "sonnet/medium"))
        out = self.next()
        self.assertIn("after 2 added task groups", out)
        self.assertIn("escalates relaxing the criterion", out)

    def test_security_notes_that_say_fix_now_are_named_in_a_major_objections_revision(self):
        self.repo.write("specs/issue-5/plan.md", plan_text("security", "authentication")
                        + "\n## Security notes\n\n1. A gap. Recommendation: fix now.\n")
        self.repo.log(INTAKE, PLANNED, row("2 Plan challenge", "Devil's Advocate", "VERDICT: OBJECTIONS 1 major, 0 minor", 9000),
                      row("3 Plan security", "Security", "VERDICT: APPROVED", 9000))
        self.assertIn("every *Security notes* entry that recommends `fix now`", self.next())

    def test_the_private_check_ends_the_step_7_manual_test_and_a_failure_goes_to_the_lead(self):
        self.implemented(test="manual: the Tester replays the private recording, never committed")
        self.repo.log(row("6 Private check", "Tester", "AC1 FAIL on the private recording", 20000, "sonnet/medium"))
        out = self.next()
        self.assertIn("step 6 — the Tester's private check failed", out)
        self.assertIn("Launch: squad-lead, mode decide", out)
        self.repo.log(row("6 Decide (private check)", "Lead", "RESULT: DECIDED — FIX: a group", 9000))
        out = self.next()
        self.assertIn("Launch: squad-dev, mode implement", out, "the Dev works on the Lead's decision")
        self.assertIn('"6 Implement (private check)"', out)
        self.repo.log(row("6 Implement (private check)", "Dev", "fixed", 9000, "sonnet/medium"))
        self.assertIn("the Tester's check of AC1 over a private input", self.next())
        self.repo.log(row("6 Private check", "Tester", "AC1 PASS on the private recording", 9000, "sonnet/medium"))
        self.stamp()
        self.assertNotIn("manual test of AC1", self.next(), "the Product Manager is not asked for the Tester's check")

    def test_a_private_check_decision_without_fix_asks_for_a_correction_before_the_check_runs_again(self):
        # #464: a decision that orders code without `FIX:` reran the check on unchanged code.
        self.implemented(test="manual: the Tester replays the private recording, never committed")
        self.repo.log(row("6 Private check", "Tester", "AC1 FAIL on the private recording", 20000, "sonnet/medium"),
                      row("6 Decide (private check)", "Lead", "RESULT: DECIDED — add a group for the header", 9000))
        out = self.next()
        self.assertIn("names no `FIX:`", out)
        self.assertIn('--replace-last "Lead" --step "6 Decide (private check)"', out)
        self.assertIn("Launch: squad-tester, mode coverage", out, "the rerun stays offered for a decision without code")
        self.repo.log(row("6 Decide (private check)", "Lead", "RESULT: ESCALATE — relax AC1?", 9000))
        self.assertNotIn("names no `FIX:`", self.next(), "an escalation is no missing FIX")

    def test_a_private_check_row_without_a_capital_verdict_is_corrected_not_guessed(self):
        self.implemented(test="manual: the Tester replays the private recording, never committed")
        self.repo.log(row("6 Private check", "Tester", "AC1 failed: the recording is rejected", 20000, "sonnet/medium"))
        out = self.next()
        self.assertIn("step 6 \u2014 the Tester's private-check row states no PASS or FAIL", out)
        self.assertIn('--replace-last "Tester" --step "6 Private check"', out)

    def test_squad_log_asks_for_the_fixed_formats_of_a_row(self):
        tool = self.tool
        self.assertIn("PASS", tool.verdict_problem("squad-tester", "AC1 failed: x", "6 Private check"))
        self.assertIsNone(tool.verdict_problem("squad-tester", "AC1 PASS", "6 Private check"))
        self.assertIsNone(tool.verdict_problem("squad-tester", "no verdict needed", "6 Coverage"))
        lead = "RESULT: DECIDED \u2014 FIX: {}; ISSUE: none"
        self.assertIn("<Dev|Tester|orchestrator|Code Officer>",
                      tool.verdict_problem("squad-lead", lead.format("remove the guard")))
        self.assertIn("<Dev|Tester|orchestrator|Code Officer>",
                      tool.verdict_problem("squad-lead", lead.format("Dev \u2014 x; the Tester's test stays")))
        self.assertIsNone(tool.verdict_problem("squad-lead", lead.format("Dev \u2014 x; Tester \u2014 y")))
        self.assertIn('"the Tester\'s test stays" names no owner',
                      tool.verdict_problem("squad-lead", lead.format("Dev \u2014 x; the Tester's test stays")),
                      "the warning names the item it cannot read")
        # Template #515 (Censio#45): an item for the Reviewer is a note for the delta round, and an option may stand
        # before the `FIX:` part.
        for line in ("RESULT: DECIDED \u2014 FIX: orchestrator \u2014 regenerate the image; Reviewer re-applies AC7",
                     "RESULT: DECIDED \u2014 option B; FIX: orchestrator \u2014 regenerate; Security \u2014 re-check"):
            self.assertIsNone(tool.verdict_problem("squad-lead", line), line)

    def test_a_decision_that_orders_no_code_runs_the_private_check_again_without_the_dev(self):
        self.implemented(test="manual: the Tester replays the private recording, never committed")
        self.repo.log(row("6 Private check", "Tester", "AC1 FAIL on the private recording", 20000, "sonnet/medium"),
                      row("6 Decide (private check)", "Lead", "RESULT: DECIDED — rerun, the input was stale", 9000))
        out = self.next()
        self.assertNotIn("squad-dev", out, "no change was ordered")
        self.assertIn("Only when it orders no change (another input, the same code) the check runs again", out)
        self.assertIn("Launch: squad-tester, mode coverage", out)

    def test_a_failed_manual_test_goes_to_the_lead_and_runs_again_after_the_added_group(self):
        # Vandox#469: a timing criterion failed on the reference host before the review.
        self.implemented(test="manual: the Product Manager times the query on the reference host")
        self.stamp()
        for attempt in (1, 2, 3):
            self.repo.log(row("7 Manual test", "Product Manager", "AC1 FAIL: 2,386 ms"))
            out = self.next()
            self.assertIn("Launch: squad-lead, mode decide", out)
            self.assertNotIn("Next: step 8", out)
            if attempt == 3:
                self.assertIn("after 2 added task groups", out)
                self.assertIn("escalates relaxing the criterion", out)
                break
            self.assertIn(f"task group {attempt} of 2", out)
            self.repo.log(row("7 Decide (manual test)", "Lead", "RESULT: DECIDED — group G2", 9000))
            self.repo.write("src/a.py", f"x = {attempt + 2}\n")
            self.repo.commit("faster")
            self.stamp()
            self.assertIn(f"the manual test again, on the stamp after the added task group (run {attempt + 1})",
                          self.next())
        self.repo.log(row("7 Decide (manual test)", "Lead", "RESULT: DECIDED — the criterion relaxed", 9000),
                      row("7 Manual test", "Product Manager", "AC1 PASS: 900 ms"))
        self.assertIn("Next: step 8", self.next())

    def test_a_bug_fix_after_the_leads_decision_on_a_failed_manual_test_holds_the_review(self):
        # Release review: a bug fix has no tasks.md, so the decided work went straight to step 8 on the old stamp.
        self.implemented(test="manual: the Product Manager times the query on the reference host")
        self.stamp()
        self.repo.log(row("7 Manual test", "Product Manager", "AC1 FAIL: 2,386 ms"),
                      row("7 Decide (manual test)", "Lead", "RESULT: DECIDED — cache the index", 9000))
        out = self.next()
        self.assertNotIn("Next: step 8", out)
        self.assertIn("Launch: squad-dev, mode implement", out)
        self.repo.log(row("6 Implement (manual test)", "Dev", "index cached", 9000, "sonnet/medium"))
        out = self.next()
        self.assertIn("Launch: squad-tester, mode coverage", out)
        self.assertNotIn("Next: step 8", out)

    def test_a_decision_on_a_failed_manual_test_that_orders_no_code_is_stamped_again(self):
        # Release review: a rerun on the right host changed no code, and the Dev and Tester were asked in a loop.
        self.implemented(test="manual: the Product Manager times the query on the reference host")
        self.stamp()
        self.repo.log(row("7 Manual test", "Product Manager", "AC1 FAIL: wrong host"),
                      row("7 Decide (manual test)", "Lead", "RESULT: DECIDED — rerun on the reference host", 9000),
                      row("6 Implement (manual test)", "Dev", "no change needed", 9000, "sonnet/medium"),
                      row("6 Coverage (manual test)", "Tester", "nothing to add", 9000, "sonnet/medium"))
        out = self.next()
        self.assertIn("stamp this head again; the manual test follows", out)
        self.repo.log(row("7 Decide (manual test)", "Lead", "RESULT: DECIDED — rerun, no code", 9000, continued=True))
        self.assertNotIn("Launch: squad-dev", self.next(), "a later Lead row starts no second Dev round")
        self.stamp()
        self.assertIn("the manual test again", self.next())

    def test_a_decision_that_keeps_the_measured_result_runs_no_manual_test_again(self):
        # Vandox#505: the Product Manager approved amending the criterion; only documentation changed.
        self.implemented(test="manual: the Product Manager times the query on the reference host")
        self.stamp()
        self.repo.log(row("7 Manual test", "Product Manager", "AC1 FAIL: 1,200 ms"),
                      row("7 Decide (manual test)", "Lead", "RESULT: DECIDED — AC1 amended; FIX: Dev — the guide's "
                          "figure; NO MANUAL RERUN: the measured figures stand", 9000),
                      row("6 Implement (manual test)", "Dev", "guide updated", 9000, "sonnet/medium"),
                      row("6 Coverage (manual test)", "Tester", "nothing to add", 9000, "sonnet/medium"))
        self.repo.write("README.md", "Readme, 1,200 ms\n")
        self.repo.commit("guide")
        self.stamp()
        out = self.next()
        self.assertNotIn("the manual test again", out)
        self.assertIn("Next: step 8", out)

    def test_a_manual_check_by_the_reviewer_is_part_of_its_round(self):
        # Vandox#451, Censio#188: step 7 held the run for a check the plan gave to the Reviewer.
        self.implemented(test="manual: the Reviewer reads the guide against AC1 in step 8")
        self.stamp()
        out = self.next()
        self.assertNotIn("step 7 — the manual test", out)
        self.assertIn("Next: step 8 — Review, round 1 (full)", out)
        self.assertIn("and the manual check of AC1 plan.md's matrix gives it", out)

    def test_an_orchestrator_row_records_the_manual_test_of_a_stand_in(self):
        self.implemented(test="manual: the Product Manager runs the guide on the server")
        self.stamp()
        self.repo.log(row("7 Manual test", "Orchestrator", "AC1 pass: the stand-in the plan names ran it"))
        self.assertIn("Next: step 8", self.next())

    def test_a_manual_check_in_the_plans_prose_holds_the_review(self):
        # Censio#191: the plan named the Product Manager's manual check outside the matrix.
        self.implemented(documentation="none\n\nThe Product Manager checks the palette manually before step 9.")
        self.stamp()
        out = self.next()
        self.assertIn("Next: step 7 — the manual test of the plan's manual check before the review", out)
        self.assertIn("  Plan: The Product Manager checks the palette manually before step 9.", out)
        self.repo.log(row("7 Manual test", "Product Manager", "palette approved"))
        self.assertIn("Next: step 8", self.next())

    def test_a_prose_manual_check_holds_the_review_beside_a_reviewers_manual_criterion(self):
        # The matrix's manual: row is the Reviewer's; the Product Manager's check is named only in the prose.
        self.implemented(test="manual: the Reviewer reads the guide in step 8",
                         documentation="none\n\nThe Product Manager checks the palette manually before step 9.")
        self.stamp()
        self.assertIn("Next: step 7 — the manual test of the plan's manual check before the review", self.next())

    def test_a_documentation_change_after_the_stamp_asks_for_the_verbatim_row_first(self):
        # Censio#194: a verbatim fix was stamped in full while the review row was still BLOCKING.
        self.implemented()
        self.stamp()
        self.repo.log(self.reviewed("8 Review", "VERDICT: BLOCKING 1 \\| NON-BLOCKING 0", 60000))
        self.repo.write("README.md", "Readme, fixed\n")
        self.repo.commit("verbatim fix")
        out = self.next()
        self.assertIn("a verbatim fix (*Verbatim documentation fixes*) is logged first", out)
        self.assertIn('"8 Verbatim" Orchestrator "verbatim: [BLOCKING, verbatim]', out)

    def test_a_devs_documentation_fix_of_a_finding_is_not_called_verbatim(self):
        # An ordinary fix by its owner takes its delta round (*Verbatim documentation fixes*).
        self.implemented()
        self.stamp()
        self.repo.log(self.reviewed("8 Review", "VERDICT: BLOCKING 1 \\| NON-BLOCKING 0", 60000))
        self.repo.log(row("8 Fix", "Dev", "README corrected"))
        self.repo.write("README.md", "Readme, fixed\n")
        self.repo.commit("fix")
        self.assertNotIn("is logged first", self.next())

    def test_the_manual_test_of_a_stand_in_orchestrator_is_logged_under_the_orchestrator(self):
        # DockerUpdateGuard#702: the plan named the orchestrator, the command the Product Manager.
        self.implemented(test="manual: the Product Manager's check, run by the orchestrator as stand-in")
        self.stamp()
        self.assertIn('"7 Manual test" "Orchestrator"', self.next())

    def test_an_ordered_fix_round_comes_before_a_stamp_of_a_verbatim_fix(self):
        # Censio#319: the printed step was a new stamp, although the Tester's fix round was still open.
        self.implemented()
        self.stamp()
        self.repo.log(self.reviewed("8 Review", "VERDICT: BLOCKING 1 \\| NON-BLOCKING 0", 60000),
                      row("8 Decide", "Lead", "RESULT: DECIDED — FIX: Tester — pin the guard", 9000, "opus/high"))
        self.repo.write("README.md", "Readme, fixed\n")
        self.repo.commit("verbatim fix")
        out = self.next()
        self.assertIn("blocking findings to their owner", out)
        self.assertNotIn("Code check:", out)

    def test_ordered_orchestrator_fixes_already_made_verbatim_need_no_fix_row(self):
        # DockerUpdateGuard#711: the verbatim rows covered the items, yet an `8 Fix` row and a delta round were asked.
        self.implemented()
        self.stamp()
        self.repo.log(self.reviewed("8 Review", "VERDICT: BLOCKING 0 \\| NON-BLOCKING 2", 60000),
                      row("8 Decide", "Lead", "RESULT: DECIDED — FIX: orchestrator — line 1; orchestrator — line 2",
                          9000, "opus/high"),
                      row("8 Verbatim fix", "Orchestrator", "verbatim: [NON-BLOCKING, verbatim] README.md:1; "
                          "[NON-BLOCKING, verbatim] README.md:2"))
        self.repo.write("README.md", "Readme, fixed\nand more\n")
        self.repo.commit("verbatim fixes")
        self.stamp("--verbatim")
        out = self.next()
        self.assertIn("Next: step 9 — PR approval", out)

    def test_a_verbatim_fix_of_another_finding_does_not_cover_an_ordered_one(self):
        self.implemented()
        self.stamp()
        self.repo.log(self.reviewed("8 Review", "VERDICT: BLOCKING 0 \\| NON-BLOCKING 2", 60000),
                      row("8 Decide", "Lead", "RESULT: DECIDED — FIX: orchestrator — add the missing row (finding 2)",
                          9000, "opus/high"),
                      row("8 Verbatim fix", "Orchestrator", "verbatim: [NON-BLOCKING, verbatim] README.md:1"))
        self.repo.write("README.md", "Readme, fixed\n")
        self.repo.commit("verbatim fix of finding 1")
        self.stamp("--verbatim")
        out = self.next()
        self.assertIn("make them yourself", out)
        self.assertNotIn("Next: step 9", out)

    def test_failed_gates_go_to_their_owner(self):
        self.implemented()
        head = self.repo.git("rev-parse", "HEAD")
        self.repo.log(row("7 Gate stamp", "Orchestrator", f"FAIL on {head} (tier standard): Format check FAIL; "
                          "Analyzer gate FAIL; Test with coverage FAIL; Coverage gate not run (Test with coverage "
                          "failed); scope-check.py pass"))
        out = self.next()
        self.assertIn("run *Format*, git restore -- every file it changed outside the change", out)
        self.assertIn("Launch: squad-code-officer, mode code-check", out)
        # Vandox#505: a finding only in the Tester's own test files goes to the Tester.
        self.assertIn("names only test files the Tester wrote, launch squad-tester in mode coverage", out)
        self.assertIn("Launch: squad-dev, mode fix", out)
        self.assertNotIn("Launch: squad-tester", out)
        self.repo.log(row("7 Gate stamp", "Orchestrator", f"FAIL on {head} (tier standard): Format check pass; "
                          "Coverage gate FAIL; scope-check.py FAIL"))
        out = self.next()
        self.assertIn("Launch: squad-tester, mode coverage", out)
        self.assertIn("a scope finding goes to the owner of the file", out)

    def test_approval_pull_request_after_the_pr_and_wrap_up(self):
        self.implemented()
        self.stamp()
        self.repo.log(self.reviewed("8 Review", "VERDICT: APPROVE", 60000))
        self.repo.commit("log")
        self.repo.git("checkout", "-q", "main")
        self.repo.write("NOTICE", "moved\n")
        self.repo.commit("main moved")
        self.repo.git("checkout", "-q", "work")
        self.assertIn("gate-stamp.py --verify fails", self.next())
        self.repo.git("merge", "-q", "--no-edit", "main")
        self.assertIn("the code changed since the gate stamp", self.next())
        self.stamp()
        self.assertIn("Next: step 9 — PR approval", self.next(), "a clean merge of main needs no new review round")
        self.repo.write("src/a.py", "x = 6\n")
        self.repo.commit("fix after the review")
        self.stamp()
        self.assertIn("Review, delta round", self.next(), "a commit of its own does")
        self.repo.log(self.reviewed("8 Review delta", "VERDICT: APPROVE", 9000, continued=True))
        self.assertIn("Next: step 9 — PR approval", self.next())
        self.repo.log(row("9 PR approval", "Orchestrator", "approved by checklist"))
        out = self.next()
        self.assertIn("Next: step 10 — Pull request", out)
        self.assertIn("Matrix: plan-check.py --matrix passes", out)
        self.repo.commit("log")
        log = self.repo.read("specs/issue-5/log.md")
        self.repo.git("rm", "-q", "-r", "specs/issue-5")
        self.repo.commit("Remove squad working record")
        out = self.next("--stdin", stdin=log)
        self.assertIn("after step 10 (log from --stdin)", out)
        self.assertIn("Next: step 11 — After the PR", out)
        self.repo.write("src/a.py", "x = 7\n")
        self.repo.commit("ci fix")
        out = self.next("--stdin", stdin=log)
        self.assertIn("Next: step 11 — Code check", out)
        self.assertIn("gate-stamp.py issue-5 --stdin < log.md > log-updated.md", out)
        code, log, _ = run_main(load("gate-stamp"), ["issue-5", "--stdin"], log)
        self.assertEqual(code, 0)
        out = self.next("--stdin", stdin=log)
        self.assertIn("Next: step 11 — Review, delta round", out)
        log += self.reviewed("11 Review delta", "VERDICT: APPROVE", 9000, continued=True)
        self.assertIn("Next: step 9 — PR approval", self.next("--stdin", stdin=log), "the re-approval")
        log += row("11 PR approval", "Orchestrator", "approved by checklist")
        out = self.next("--stdin", stdin=log)
        self.assertIn("Step 12 is still due: a merge or close notification ends the watching, never the run", out)
        self.assertIn("Next: step 12 — Wrap-up", self.next("--stdin", stdin=log + row("11 Merged", "Orchestrator",
                                                                                   "merged at 10:00")),
                      "Censio#127: a merge before the PR was marked ready still leaves step 12")
        log += row("11 Ready for review", "Orchestrator", "marked ready for review")
        self.assertIn("Next: step 12 — Wrap-up", self.next("--stdin", stdin=log))
        log += row("12 Wrap-up", "Orchestrator", "no lessons")
        self.assertIn("squad-log.py --summary --stdin until it exits 0", self.next("--stdin", stdin=log))

    def test_triage_of_follow_up_issues_before_the_pr_and_in_step_12(self):
        # Template#506: follow-up issues landed in the run's milestone or in none.
        self.implemented()
        self.stamp()
        self.repo.log(self.reviewed("8 Review", "VERDICT: APPROVE", 60000))
        self.repo.log(row("9 PR approval", "Orchestrator", "approved by checklist"))
        self.repo.commit("log")
        out = self.next()
        self.assertIn("Next: step 10 — Pull request", out)
        self.assertIn("milestone-list.py --issue <n>", out)
        self.assertIn("squad-next.py issue-5 --launch squad-triage follow-up prints it", out)
        self.assertIn('"10 Triage skipped" Orchestrator "no milestone ever (milestone-list.py)"', out)
        self.repo.log(row("10 Triage skipped", "Orchestrator", "no milestone ever (milestone-list.py)"))
        self.assertIn('"10 Triage skipped" Orchestrator "no follow-up issues"', out, "a run without follow-up issues")
        self.assertIn("Next: step 10 — Pull request", self.next(), "a Triage row is not the PR row")
        self.repo.log(row("10 Follow-ups", "Orchestrator", "created #7"))
        self.assertIn("Next: step 10 — Pull request", self.next(), "a follow-up row does not complete step 10")
        # Template#526: once a Triage or skip row exists, the launch is not offered again.
        self.assertNotIn("milestone-list.py --issue", self.next(), "a skip row ends the Triage offer")
        self.repo.log(row("10 Triage", "Triage", "RESULT: MILESTONES 0 same, 1 existing, 0 new", 9000, "sonnet/medium"))
        self.assertIn("Next: step 10 — Pull request", self.next())
        self.assertNotIn("milestone-list.py --issue", self.next(), "a Triage row ends the Triage offer")
        out = self.next("--launch", "squad-triage", "follow-up")
        self.assertIn("Launch: squad-triage, mode follow-up\n  Model: sonnet/medium", out)
        self.assertIn("fresh launch", out)
        self.assertIn("`RESULT: MILESTONES <n> same, <m> existing, <k> new`", out)
        self.assertIn('"10 Triage" "Triage" "<its RESULT line>, then the recommendations"', out)
        out = self.next("--launch", "squad-triage", "batch")
        self.assertIn('"1 Triage batch" "Triage"', out)
        self.assertIn("`RESULT: GROUPS <n>`", out)
        self.repo.commit("log")
        log = self.repo.read("specs/issue-5/log.md") + row("10 Pull request", "Orchestrator", "https://example/pr/1")
        self.repo.git("rm", "-q", "-r", "specs/issue-5")
        self.repo.commit("Remove squad working record")
        out = self.next("--stdin", "--launch", "squad-triage", "follow-up", stdin=log)
        self.assertIn('"12 Triage" "Triage"', out)
        log += row("11 Ready for review", "Orchestrator", "marked ready for review")
        out = self.next("--stdin", stdin=log)
        self.assertIn("Next: step 12 — Wrap-up", out)
        self.assertIn("Triage (only for follow-up issues created since step 10, lesson issues left out)", out)
        self.assertIn('"12 Triage skipped" Orchestrator', out)
        log += row("12 Triage skipped", "Orchestrator", "no milestone ever (milestone-list.py)")
        out = self.next("--stdin", stdin=log)
        self.assertIn("Next: step 12 — Wrap-up", out, "a Triage row is no lessons row")
        self.assertNotIn("Triage (only for follow-up issues", out, "a skip row ends the Triage offer in step 12")

    def test_a_pr_row_under_another_name_completes_step_10(self):
        # Review of #542: an in-flight run that logged `10 PR opened` was sent back to open the PR again.
        self.implemented()
        self.stamp()
        self.repo.log(self.reviewed("8 Review", "VERDICT: APPROVE", 60000),
                      row("9 PR approval", "Orchestrator", "approved by checklist"),
                      row("10 Follow-ups", "Orchestrator", "created #7"))
        self.assertIn("Next: step 10 — Pull request", self.next(), "a follow-up row does not complete step 10")
        self.repo.log(row("10 PR opened", "Orchestrator", "https://example/pr/9"))
        self.assertNotIn("Next: step 10", self.next())

    def test_a_pr_row_that_names_its_issue_completes_step_10(self):
        # #544: a PR row naming its issue was read as a follow-up row and sent the run back to step 10.
        self.implemented()
        self.stamp()
        self.repo.log(self.reviewed("8 Review", "VERDICT: APPROVE", 60000),
                      row("9 PR approval", "Orchestrator", "approved by checklist"))
        log = self.repo.read("specs/issue-5/log.md")
        for step in ("10 Pull request (closes issue #5)", "10 Draft PR for issue #5"):
            with self.subTest(step=step):
                self.repo.write("specs/issue-5/log.md", log + row(step, "Orchestrator", "https://example/pr/9"))
                out = self.next()
                self.assertNotIn("Next: step 10", out, "a PR row that names its issue completes step 10")
        # Release review of v2026.12.3: a row that names issues and no pull request leaves step 10 open.
        for step in ("10 Issues filed", "10 Issue for finding 3 opened"):
            with self.subTest(step=step):
                self.repo.write("specs/issue-5/log.md", log + row(step, "Orchestrator", "#7"))
                self.assertIn("Next: step 10", self.next(), "an issues row is no pull request row")

    def test_triage_result_lines_are_read_back(self):
        problem = self.tool.verdict_problem
        self.assertIsNone(problem("squad-triage", "RESULT: MILESTONES 1 same, 0 existing, 2 new — #12 same"))
        self.assertIsNone(problem("squad-triage", "RESULT: GROUPS 2"))
        self.assertIn("RESULT: GROUPS <n>", problem("squad-triage", "two groups"))
        self.assertIn("RESULT: MILESTONES", problem("squad-triage", "RESULT: DONE"))
        self.assertEqual(self.tool.mode_of("squad-triage", "1", "1 Triage batch"), "batch")
        self.assertEqual(self.tool.mode_of("squad-triage", "10", "10 Triage"), "follow-up")

    def test_a_fix_ordered_in_approve_pr_ends_with_the_checklist(self):
        # Censio#140: the checklist row named the Lead's earlier NOT APPROVED, and step 9 asked for a fix again.
        self.implemented()
        self.stamp()
        self.repo.log(self.reviewed("8 Review", "VERDICT: APPROVE", 60000))
        self.repo.commit("log")
        self.repo.log(row("9 PR approval", "Lead", "RESULT: NOT APPROVED — FIX: (1) Dev — the region icon", 9000))
        out = self.next()
        self.assertIn("Next: step 9 — NOT APPROVED with a fix", out)
        self.assertIn("Launch: squad-dev, mode fix", out)
        self.repo.log(row("9 Fix", "Dev", "fixed", 9000, "sonnet/medium", continued=True))
        self.repo.write("src/a.py", "x = 8\n")
        self.repo.commit("fix")
        self.stamp()
        self.repo.log(self.reviewed("8 Review delta", "VERDICT: APPROVE", 9000, continued=True))
        self.assertIn("Next: step 9 — PR approval", self.next())
        self.repo.log(row("9 PR approval", "Orchestrator", "approved by checklist; the Lead's NOT APPROVED fix done"))
        self.assertIn("Next: step 10 — Pull request", self.next())

    def test_not_approved_without_a_fix_goes_to_the_lead(self):
        self.implemented()
        self.stamp()
        self.repo.log(self.reviewed("8 Review", "VERDICT: APPROVE", 60000))
        self.repo.commit("log")
        self.repo.log(row("9 PR approval", "Lead", "RESULT: NOT APPROVED — the guarantee needs the PM", 9000))
        out = self.next()
        self.assertIn("NOT APPROVED without a fix", out)
        self.assertIn("Launch: squad-lead, mode decide", out)
        self.repo.log(row("9 Decide", "Lead", "RESULT: DECIDED — keep the guarantee, approve", 9000))
        out = self.next()
        self.assertNotIn("NOT APPROVED without a fix", out, "the decision settles it: no second decide launch")
        self.assertIn("Next: step 9 — PR approval", out)

    def test_a_verbatim_fix_needs_the_light_stamp_and_no_delta_round(self):
        self.implemented()
        self.stamp()
        self.repo.log(self.reviewed("8 Review", "VERDICT: BLOCKING 1 \\| NON-BLOCKING 0", 60000),
                      row("8 Verbatim fix", "Orchestrator", "verbatim: README.md line 1"))
        self.repo.write("README.md", "Readme, fixed\n")
        self.repo.commit("verbatim fix")
        self.assertIn("add --verbatim", self.next())
        self.stamp("--verbatim")
        self.assertIn("Next: step 9 — PR approval", self.next())

    def test_a_step_7_shortening_of_project_md_takes_the_light_stamp_and_counts_no_finding(self):
        # Template#473 review: an untagged `7 Verbatim fix` before the first review round gets --verbatim, and the
        # round's accounting starts after the review rows, so the row counts as no blocking finding.
        self.implemented()
        self.stamp()
        self.repo.log(row("7 Verbatim fix", "Orchestrator", "verbatim: shortened the new .squad/project.md entries"))
        self.repo.write("README.md", "Readme, shortened\n")
        self.repo.commit("shorten the new entries")
        self.assertIn("add --verbatim", self.next())
        self.stamp("--verbatim")
        out = self.next()
        self.assertIn("Next: step 8", out)
        self.assertNotIn("delta round", out, "the first round reviews the stamped head")
        self.repo.log(self.reviewed("8 Review", "VERDICT: APPROVE", 60000))
        self.assertIn("Next: step 9 — PR approval", self.next())

    def test_notes_already_in_the_plan_are_not_asked_for_again(self):
        # PiMonitor#228: the notes step came again after the notes were appended and folded into *Challenge*.
        settled = self.tool.notes_settled
        challenge = types.SimpleNamespace(index=1)

        def logged(*rows):
            return types.SimpleNamespace(rows=[types.SimpleNamespace(index=i, **r) for i, r in enumerate(rows, 2)])

        self.assertTrue(settled(logged(), "# Plan\n\n## Challenge\n\n- answered\n", {"2b"}, challenge))
        notes = {"who": self.tool.ORCHESTRATOR, "number": "2a", "step": "2a Challenge notes", "result": "appended"}
        self.assertTrue(settled(logged(notes), "# Plan\n", {"2b"}, challenge), "a notes row of another step number")
        self.assertFalse(settled(logged(), "# Plan\n", {"2b"}, challenge))
        template = self.tool.plan_check().template_lines()
        kept = next(line for line in template if line.startswith("Left out when the plan is written"))
        self.assertFalse(settled(logged(), f"# Plan\n\n## Challenge\n\n{kept}\n\n## Security review\n\n- x\n", {"2b"},
                                 challenge), "the template's own *Challenge* section settles nothing")

    def test_docs_and_patch_routes(self):
        self.repo.log(INTAKE, row("2 Plan", "Lead", "RESULT: DONE Tier: patch/security — a pin in CI", 9000))
        out = self.next()
        self.assertIn("tier patch/security · review set: squad-security (diff)", out)
        self.assertIn("apply the Lead's exact edits", out)
        self.assertIn("launch squad-tester once", out)
        self.repo.write("README.md", "Readme 2\n")
        self.repo.commit("edit")
        out = self.next()
        self.assertIn("Gates due (tier patch/security): Format check, scope-check.py --tier patch", out)
        self.assertNotIn("run_in_background", out, "only a stamp that runs the full suite")
        self.stamp()
        out = self.next()
        self.assertIn("Launch: squad-security, mode diff", out)
        self.assertIn("the first log.md row", out)
        self.repo.log(row("8 Security diff", "Security", "VERDICT: APPROVED", 9000))
        self.assertIn("Next: step 10 — Pull request", self.next(), "no step 9 on tiers docs and patch")

    def test_a_patch_test_comes_before_the_edits_and_security_findings_are_decided(self):
        # PiMonitor#235: the test reproduces the defect only on the unfixed code; Security's non-blocking findings
        # went to step 10 undecided.
        self.repo.log(INTAKE, row("2 Plan", "Lead", "RESULT: DONE Tier: patch/security — a pin in CI", 9000))
        out = self.next()
        self.assertIn("before the edits, on the unfixed head", out)
        self.assertIn("confirm it fails as the result expects (step 5)", out)
        self.repo.log(row("2 Patch test", "Tester", "test added", 9000, "sonnet/medium"))
        self.repo.write("tests/test_a.py", TEST_FILE + "# AC1 test_pin\n")
        self.repo.commit("the patch test")
        out = self.next()
        self.assertIn("apply the Lead's exact edits", out, "the test alone is not the edit")
        self.assertNotIn("Launch: squad-tester", out)
        self.repo.write("README.md", "Readme 2\n")
        self.repo.commit("edit")
        self.assertNotIn("apply the Lead's exact edits", self.next())
        self.stamp()
        self.repo.log(row("8 Security diff", "Security", "[NON-BLOCKING, verbatim] README.md:1 — x; "
                          "VERDICT: APPROVED \\| NON-BLOCKING 2", 9000))
        self.assertIn("non-blocking findings (*Non-blocking findings*)", self.next())
        self.repo.log(row("8 Decide", "Lead", "RESULT: DECIDED — linked issues", 9000))
        self.assertIn("Next: step 10 — Pull request", self.next())
        verdict = self.tool.review_verdict
        tagged = types.SimpleNamespace(who=self.tool.SECURITY, number="8", result="[NON-BLOCKING] a\n[NON-BLOCKING, "
                                       "verbatim] b\nVERDICT: APPROVED")
        self.assertEqual(verdict(tagged), (0, 2), "without a count, the tags count")
        plan = types.SimpleNamespace(who=self.tool.SECURITY, number="3", result="[NON-BLOCKING] a\nVERDICT: APPROVED")
        self.assertEqual(verdict(plan), (0, 0), "a plan review's notes go to *Security notes*, not to step 8")


RECORD = ("# 0001: Topic\n\n- **Status:** {status}\n- **Date:** 2026-01-01\n- **Supersedes:** —\n\n## Context\n\n"
          "Why.\n\n## Decision\n\nThis.\n")
RECORD_INDEX = ("# Decision records\n\n<!-- project:begin index -->\n| # | Title | Status | Date |\n| - | ----- | ------ "
                "| ---- |\n| 0001 | Topic | {status} | 2026-01-01 |\n<!-- project:end index -->\n")


class TestReviewFollowUps(NextTest):
    def test_verbatim_fixes_clear_the_non_blocking_findings_they_name(self):
        self.implemented()
        self.stamp()
        self.repo.log(self.reviewed("8 Review", "VERDICT: BLOCKING 1 \\| NON-BLOCKING 1", 60000),
                      row("8 Verbatim", "Orchestrator", "verbatim: [BLOCKING, verbatim] README.md line 1; "
                          "[NON-BLOCKING, verbatim] README.md line 2"))
        self.repo.write("README.md", "Readme, fixed\nand more\n")
        self.repo.commit("verbatim fixes")
        self.stamp("--verbatim")
        out = self.next()
        self.assertNotIn("mode decide", out, "a non-blocking finding applied verbatim needs no Lead decide launch")
        self.assertIn("Next: step 9 — PR approval", out)

    def test_a_non_blocking_finding_not_applied_verbatim_still_goes_to_the_lead(self):
        self.implemented()
        self.stamp()
        self.repo.log(self.reviewed("8 Review", "VERDICT: BLOCKING 1 \\| NON-BLOCKING 1", 60000),
                      row("8 Verbatim", "Orchestrator", "verbatim: [BLOCKING, verbatim] README.md line 1"))
        self.repo.write("README.md", "Readme, fixed\n")
        self.repo.commit("verbatim fix")
        self.stamp("--verbatim")
        out = self.next()
        self.assertIn("non-blocking findings (*Non-blocking findings*)", out)
        self.assertIn("Verdict line: quote it in the prompt, exactly as here; it ends the report", out)
        self.assertIn("`FIX:` in capitals whenever it orders a change", out)
        # Censio#244: the exact verbatim row, with its tags, is printed where the step offers the fix.
        self.assertIn('"8 Verbatim fix" Orchestrator "verbatim: [BLOCKING, verbatim] <file:line>;', out)

    def test_a_finding_the_plan_already_orders_goes_to_its_owner_without_a_lead_decision(self):
        # PlexToJellyfinSync#292: the finding only asked for the deletion the plan's Approach ordered.
        self.implemented()
        self.stamp()
        self.repo.log(self.reviewed("8 Review", "VERDICT: BLOCKING 0 \\| NON-BLOCKING 2 (1 plan)", 60000))
        out = self.next()
        self.assertIn("non-blocking findings (*Non-blocking findings*)", out, "the other one still goes to the Lead")
        self.repo.log(self.reviewed("8 Review", "VERDICT: BLOCKING 0 \\| NON-BLOCKING 1 (1 plan)", 60000))
        out = self.next()
        self.assertNotIn("mode decide", out)
        self.assertIn("Next: step 8 — blocking findings to their owner, then steps 6–7 and a mandatory delta round",
                      out)
        self.assertIn("the plan already orders", out)

    def test_a_plan_ordered_finding_applied_verbatim_needs_no_owner_and_no_delta_round(self):
        # DockerUpdateGuard#479: both findings were verbatim documentation fixes, one of them plan-ordered.
        for tags in ("[NON-BLOCKING, verbatim] README.md line 1; [NON-BLOCKING, verbatim] README.md line 2",
                     "[NON-BLOCKING, verbatim] README.md line 1; [NON-BLOCKING, plan, verbatim] README.md line 2"):
            with self.subTest(tags=tags):
                self.setUp()
                self.implemented()
                self.stamp()
                self.repo.log(self.reviewed("8 Review", "VERDICT: BLOCKING 0 \\| NON-BLOCKING 2 (1 plan)", 60000),
                              row("8 Verbatim", "Orchestrator", f"verbatim: {tags}"))
                self.repo.write("README.md", "Readme, fixed\nand more\n")
                self.repo.commit("verbatim fixes")
                self.stamp("--verbatim")
                out = self.next()
                self.assertNotIn("mandatory delta round", out)
                self.assertIn("Next: step 9 — PR approval", out)

    def test_a_plan_tag_without_a_plan_note_still_clears_its_finding(self):
        # Release review: the verdict line carried no `(1 plan)` note, the verbatim row a plan tag.
        self.implemented()
        self.stamp()
        self.repo.log(self.reviewed("8 Review", "VERDICT: BLOCKING 0 \\| NON-BLOCKING 1", 60000),
                      row("8 Verbatim", "Orchestrator", "verbatim: [NON-BLOCKING, plan, verbatim] README.md line 1"))
        self.repo.write("README.md", "Readme, fixed\n")
        self.repo.commit("verbatim fix")
        self.stamp("--verbatim")
        out = self.next()
        self.assertNotIn("mode decide", out)
        self.assertIn("Next: step 9 — PR approval", out)

    def test_a_fix_the_lead_orders_on_a_non_blocking_finding_comes_before_step_9(self):
        self.implemented()
        self.stamp()
        self.repo.log(self.reviewed("8 Review", "VERDICT: BLOCKING 0 \\| NON-BLOCKING 1", 60000),
                      row("8 Decide", "Lead", "RESULT: DECIDED — FIX: Dev src/a.py names the constant", 9000))
        out = self.next()
        self.assertIn("Next: step 8 — the Lead ordered fixes: their owner, then steps 6–7 and a mandatory delta round",
                      out)
        self.assertIn("Launch: squad-dev, mode fix — when the Lead names the Dev", out)
        self.assertNotIn("step 9", out)
        self.repo.log(row("8 Fix", "Dev", "fixed", 9000, "sonnet/medium", continued=True))
        self.repo.write("src/a.py", "x = 3\n")
        self.repo.commit("fix")
        self.assertIn("the code changed since the gate stamp", self.next())
        self.stamp()
        self.assertIn("Review, delta round", self.next())

    def test_a_fix_the_lead_orders_for_the_orchestrator_alone_launches_no_member(self):
        # Template#535: a PR-body wording or an issue comment is the orchestrator's; its row closes the step.
        self.implemented()
        self.stamp()
        self.repo.log(self.reviewed("8 Review", "VERDICT: BLOCKING 0 \\| NON-BLOCKING 1", 60000),
                      row("8 Decide", "Lead", "RESULT: DECIDED \u2014 FIX: orchestrator \u2014 reword the PR body", 9000))
        out = self.next()
        self.assertIn("the Lead ordered fixes for the orchestrator or the Code Officer alone", out)
        self.assertNotIn("Launch: squad-dev", out)
        self.repo.log(row("8 Fix", "Orchestrator", "PR body reworded"))
        self.assertNotIn("the Lead ordered fixes", self.next(), "an orchestrator fix row closes the step")

    def test_a_verbatim_row_does_not_close_the_other_blocking_findings(self):
        # Review of #542: `8 Verbatim fix` matched the fix row, and the second blocking finding was never fixed.
        self.implemented()
        self.stamp()
        self.repo.log(self.reviewed("8 Review", "VERDICT: BLOCKING 2 \\| NON-BLOCKING 0", 60000),
                      row("8 Verbatim fix", "Orchestrator", "verbatim: [BLOCKING, verbatim] README.md line 1"))
        out = self.next()
        self.assertIn("Launch: squad-dev, mode fix", out, "one blocking finding is still the Dev's")
        self.assertNotIn("Next: step 9", out)

    def test_a_decision_of_reviewer_notes_alone_asks_for_no_fix(self):
        # Review of #542: a notes-only `FIX:` was sent to the orchestrator as work to make.
        self.implemented()
        self.stamp()
        self.repo.log(self.reviewed("8 Review", "VERDICT: BLOCKING 0 \\| NON-BLOCKING 1", 60000),
                      row("8 Decide", "Lead", "RESULT: DECIDED \u2014 FIX: Reviewer re-checks AC7 in the delta round",
                          9000))
        out = self.next()
        self.assertNotIn("the Lead ordered fixes", out)
        self.assertIn("Next: step 9 — PR approval", out)

    def test_a_decision_without_a_fix_goes_on_to_step_9(self):
        self.implemented()
        self.stamp()
        self.repo.log(self.reviewed("8 Review", "VERDICT: BLOCKING 0 \\| NON-BLOCKING 1", 60000),
                      row("8 Decide", "Lead", "RESULT: DECIDED — ISSUE: rename the constant later", 9000))
        self.assertIn("Next: step 9 — PR approval", self.next())

    def test_the_record_status_of_step_9_needs_no_delta_round(self):
        self.repo.write("docs/decisions/0001-topic.md", RECORD.format(status="Proposed"))
        self.repo.write("docs/decisions/README.md", RECORD_INDEX.format(status="Proposed"))
        self.implemented()
        self.stamp()
        self.repo.log(self.reviewed("8 Review", "VERDICT: APPROVE", 60000))
        self.assertIn("--verbatim (the record status needs no delta round)", self.next())
        self.repo.write("docs/decisions/0001-topic.md", RECORD.format(status="Accepted"))
        self.repo.write("docs/decisions/README.md", RECORD_INDEX.format(status="Accepted"))
        self.repo.commit("accept the record")
        out = self.next()
        self.assertIn("Only decision-record status lines and index rows changed since the stamp", out)
        self.stamp("--verbatim")
        self.assertIn("Next: step 9 — PR approval", self.next())
        self.stamp()
        self.assertIn("Next: step 9 — PR approval", self.next(), "a full stamp of the status alone needs none either")
        self.repo.write("docs/decisions/0001-topic.md", RECORD.format(status="Accepted").replace("This.", "That."))
        self.repo.commit("change the decision")
        self.stamp()
        self.assertIn("Review, delta round", self.next(), "a change beyond the status does")

    def test_the_leads_approval_and_the_record_status_stamp_end_step_9(self):
        # Censio#241: after the Lead's approve-pr row, the record status commit and its --verbatim stamp, step 9 must
        # not be printed again: no further checklist row is needed.
        self.repo.write("docs/decisions/0001-topic.md", RECORD.format(status="Proposed"))
        self.repo.write("docs/decisions/README.md", RECORD_INDEX.format(status="Proposed"))
        self.implemented()
        self.stamp()
        self.repo.log(self.reviewed("8 Review", "VERDICT: APPROVE", 60000))
        self.repo.log(row("9 PR approval", "Lead", "RESULT: APPROVED — the open points accepted", 9000))
        self.repo.write("docs/decisions/0001-topic.md", RECORD.format(status="Accepted"))
        self.repo.write("docs/decisions/README.md", RECORD_INDEX.format(status="Accepted"))
        self.repo.commit("accept the record")
        self.stamp("--verbatim")
        self.assertIn("Next: step 10 — Pull request", self.next())

    def test_a_removed_comment_line_that_looks_like_a_diff_header_is_no_status_change(self):
        self.repo.write("docs/decisions/0001-topic.md", RECORD.format(status="Proposed"))
        self.repo.write("src/a.sql", "select 1;\n-- drop me\n")
        old = self.repo.commit("record and query")
        self.repo.write("docs/decisions/0001-topic.md", RECORD.format(status="Accepted"))
        self.repo.write("src/a.sql", "select 1;\n")
        self.repo.write("src/b.sql", "select 2;\n++ kept\n")
        new = self.repo.commit("status and two comment lines")
        run = self.tool.Run(self.repo.root, self.folder, [], False)
        self.assertFalse(self.tool.record_status_only(run, old, new), "`--- drop me` is content, not a file header")
        self.assertIn("it starts the report", "\n".join(self.tool.launch(run, "squad-reviewer", "review", "8 Review", "x")))

    def test_a_row_without_a_verdict_line_names_the_format_and_the_correction(self):
        self.implemented()
        self.stamp()
        self.repo.log(row("8 Review", "Reviewer", "one non-blocking finding", 60000))
        out = self.next()
        self.assertIn("carries no VERDICT line", out)
        self.assertIn('--replace-last "Reviewer" --step "8 Review" --new-result', out)
        self.assertIn("`VERDICT: BLOCKING <n> | NON-BLOCKING <m> on <sha>`", out)
        tool = self.tool
        self.assertIsNone(tool.verdict_problem("squad-reviewer", "VERDICT: APPROVE on abc1234"))
        sha = "0123456789abcdef0123456789abcdef01234567"
        # PiMonitor#215, Censio#185: the word in prose after the verdict is no lost count.
        for prose in (f"VERDICT: APPROVE on {sha} — no blocking or non-blocking findings",
                      f"VERDICT: APPROVE on {sha}, then the findings: none blocking, none non-blocking",
                      f"VERDICT: BLOCKING 1 on {sha} — the non-blocking remarks are in the report"):
            self.assertIsNone(tool.verdict_problem("squad-reviewer", prose), prose)
        self.assertIn("NON-BLOCKING <m>", tool.verdict_problem("squad-reviewer", f"VERDICT: APPROVE (NON-BLOCKING 1) on {sha}"),
                      "a count inside the clause is no clean approval")
        self.assertIn("NON-BLOCKING <m>", tool.verdict_problem("squad-reviewer", f"VERDICT: BLOCKING 1 (a (b (c))) "
                                                                                 f"\\| NON-BLOCKING 2 on {sha}"))
        self.assertIn("on <sha>", tool.verdict_problem("squad-reviewer", "approve"))
        self.assertIn("OBJECTIONS <n> major", tool.verdict_problem("squad-devils-advocate", "two objections"))
        self.assertIsNone(tool.verdict_problem("squad-dev", "fixed"))
        self.assertIn("RESULT:", tool.verdict_problem("squad-lead", "decided"))
        self.assertTrue(tool.fix_ordered("RESULT: DECIDED — FIX: Dev src/a.py; ISSUE: none"))
        for declined in ("RESULT: DECIDED — no FIX needed, ISSUE: #3", "RESULT: DECIDED — do not fix now; ISSUE: #4",
                         "RESULT: DECIDED — accept, the prefix stays; a fix is not needed"):
            self.assertFalse(tool.fix_ordered(declined), declined)
        run = types.SimpleNamespace()
        prose = [tool.Row(5, "8 Verbatim", "8", "orchestrator", "verbatim: [BLOCKING, verbatim] docs/a.md — the "
                          "blocking sentence corrected; [NON-BLOCKING, verbatim] README.md, non-blocking wording")]
        run.of = lambda who, after=-1: prose
        self.assertEqual(tool.verbatim_findings(run, 0), (1, 1, 0), "the word blocking in prose counts nothing")


class TestLaunches(NextTest):
    def test_the_cap_and_another_model_make_a_fresh_launch(self):
        self.implemented()
        self.repo.log(*[row("8 Fix", "Dev", "fixed", 9000, "sonnet/medium", continued=True) for _ in range(5)],
                      row("8 Review", "Reviewer", "VERDICT: APPROVE", 9000, launch="sonnet/medium"))
        out = self.next("--launch", "squad-dev", "fix")
        self.assertIn('the agent of "6 Implement" was continued 5 time(s) at 75,000 tokens', out)
        self.assertIn("short: the plan or task group", out)
        self.assertIn('"7 Fix" "Dev" "<the result>" --agent-id <id> --next\n', out, "logged without --continued")
        out = self.next("--launch", "squad-reviewer", "review")
        self.assertIn('ran on sonnet/medium, not opus/medium: never continued', out)
        self.assertEqual(run_main(self.tool, ["issue-5", "--launch", "squad-dev", "dance"])[0], 2)
        self.assertEqual(run_main(self.tool, ["issue-9"])[0], 1)

    def test_a_launch_is_fresh_from_250000_tokens_on_not_only_past_the_cap(self):
        # Censio#38: the Tester was continued at 330,000 tokens after squad-next.py had named a continuation at 260,000.
        self.implemented()
        self.repo.log(row("6 Documentation", "Dev", "docs", 230000, "sonnet/medium", continued=True))
        out = self.next("--launch", "squad-dev", "fix")
        self.assertIn("260,000 tokens: from 5 continuations or 250,000 tokens on, a fresh launch", out)
        self.assertIn("Agent: fresh launch", out)
        # Vandox#505: a ready hand-over makes the fresh launch cheaper than a continuation past the cap.
        self.assertIn('Hand-over text: You take over this run\'s squad-dev work from an earlier agent. Read '
                      'specs/issue-5/plan.md, and in specs/issue-5/log.md the results of "6 Implement", '
                      '"6 Documentation": what they settled stands.', out)
        self.assertNotIn("Hand-over text", self.next("--launch", "squad-tester", "coverage"), "only a spent agent")

    def test_a_continuation_past_the_cap_is_named_until_the_next_fresh_launch(self):
        # Censio#146: squad-next.py named fresh launches, the orchestrator continued the Dev at 365,086 tokens.
        self.implemented()
        self.repo.log(row("6 Documentation", "Dev", "docs", 280000, "sonnet/medium", continued=True),
                      row("8 Fix", "Dev", "fixed", 9000, "sonnet/medium", continued=True))
        out = self.next("--launch", "squad-dev", "fix")
        self.assertIn('WARNING: Dev\'s last launch, "8 Fix", continued an agent past the continuation cap', out)
        self.assertIn("Agent: fresh launch, a new agent (no SendMessage to an earlier one)", out)
        self.repo.log(row("8 Fix", "Dev", "fixed", 9000, "sonnet/medium"))
        self.assertNotIn("WARNING: Dev", self.next("--launch", "squad-dev", "fix"), "a fresh launch ends the warning")

    def test_verdicts_are_read_from_the_logged_lines(self):
        tool, row_of = self.tool, self.tool.Row
        review = tool.review_verdict
        self.assertEqual(review(row_of(0, "8", "8", "squad-reviewer", "VERDICT: BLOCKING 2 \\| NON-BLOCKING 1")), (2, 1))
        logged = "VERDICT: BLOCKING 2 \\| NON-BLOCKING 1 on 0123456789abcdef0123456789abcdef01234567 — two defects"
        self.assertEqual(review(row_of(0, "8", "8", "squad-reviewer", logged)), (2, 1))
        self.assertEqual(tool.REVIEW.search(logged).group("sha"), "0123456789abcdef0123456789abcdef01234567")
        self.assertIsNone(tool.REVIEW.search("VERDICT: APPROVE; found on 0123abc").group("sha"))
        self.assertEqual(review(row_of(0, "8", "8", "squad-reviewer", "VERDICT: APPROVE all good")), (0, 0))
        self.assertEqual(review(row_of(0, "8", "8", "squad-reviewer", "VERDICT: NON-BLOCKING 3")), (0, 3))
        self.assertIsNone(review(row_of(0, "8", "8", "squad-reviewer", "VERDICT: APPROVED")))
        self.assertEqual(review(row_of(0, "8", "8", "squad-security", "VERDICT: CHANGES_REQUIRED")), (1, 0))
        self.assertEqual(tool.objections(row_of(0, "2", "2", "x", "VERDICT: OBJECTIONS 2 major, 0 minor")), (2, 0))
        self.assertEqual(tool.objections(row_of(0, "2", "2", "x", "VERDICT: NO OBJECTIONS")), (0, 0))
        self.assertEqual(tool.lead_result(row_of(0, "9", "9", "squad-lead", "RESULT: NOT APPROVED — x")), "NOT APPROVED")
        self.assertEqual(tool.mode_of("squad-lead", "2a", "2a Spec"), "spec")
        self.assertEqual(tool.mode_of("squad-tester", "8", "8 Fix tests"), "coverage")
        self.assertEqual(tool.mode_of("squad-security", "3", "3 Plan security"), "plan")


class TestReleaseReviewRegressions(NextTest):
    def test_a_verbatim_order_that_names_a_record_or_a_log_level_needs_no_fix_row(self):
        for order in ("correct the sentence in the decision record", "add the missing word in docs/areas/a.md:3",
                      "verbatim fix of finding 1 (decision record 0012)", "correct the log level in docs/areas/a.md"):
            items = self.tool.fix_items(f"RESULT: DECIDED — FIX: orchestrator — {order}")
            self.assertIsNone(self.tool.NEW_WORK.search(items[0]), order)
        for order in ("add the follow-up row", "record a new entry", "add a row to the table"):
            self.assertIsNotNone(self.tool.NEW_WORK.search(f"FIX: orchestrator — {order}"), order)

    def test_a_dev_item_applied_verbatim_leaves_no_owner_open(self):
        self.implemented()
        self.stamp()
        self.repo.log(self.reviewed("8 Review", "VERDICT: BLOCKING 0 \\| NON-BLOCKING 2", 60000),
                      row("8 Decide", "Lead", "RESULT: DECIDED — FIX: Dev — the sentence in docs/areas/a.md "
                          "(verbatim); Tester — pin the bound", 9000, "opus/high"),
                      row("8 Verbatim fix", "Orchestrator", "verbatim: [NON-BLOCKING, verbatim] docs/areas/a.md:3"),
                      row("8 Fix tests", "Tester", "green", 9000, "sonnet/medium"))
        self.repo.write("tests/test_a.py", TEST_FILE + "# more\n")
        self.repo.commit("tests")
        self.assertNotIn("another fix that is still open", self.next())

    def test_an_answered_fix_now_note_is_not_reopened_by_a_delta_note(self):
        self.repo.write("specs/issue-5/plan.md", plan_text("security", "authentication")
                        + "\n## Security notes\n\n1. [NON-BLOCKING] gap. Recommendation: fix now\n"
                        "2. [NON-BLOCKING] other. Recommendation: issue\n")
        self.repo.log(INTAKE, PLANNED, row("2 Plan challenge", "Devil's Advocate", "VERDICT: NO OBJECTIONS", 9000),
                      row("3 Plan security", "Security", "VERDICT: APPROVED | NON-BLOCKING 1", 9000),
                      row("3 Security notes", "Orchestrator", "notes appended"),
                      row("2 Plan revise (security notes)", "Lead", "RESULT: DONE", 9000, continued=True),
                      row("3 Plan security delta", "Security", "VERDICT: APPROVED | NON-BLOCKING 1", 9000,
                          continued=True),
                      row("3 Security notes", "Orchestrator", "notes appended"))
        self.assertIn("Next: step 4 — Skeleton", self.next())


if __name__ == "__main__":
    unittest.main()


class TestEarlyPrAsked(NextTest):
    """The plan's line `Early draft PR: yes` decides whether step 7 asks for an early draft PR (DockerUpdateGuard#505)."""

    def test_only_the_yes_line_asks(self):
        for line in ("Early draft PR: yes", "- Early draft PR: Yes \u2014 AC4 needs CI", "  early draft pr: yes"):
            self.assertTrue(self.tool.early_pr_asked(line), line)

    def test_anything_else_does_not_ask(self):
        for line in ("Early draft PR: no", "Early draft PR: no, the change is small", "Early draft PR: not needed",
                     "An early draft PR is opened after step 6.", "No early draft PR.", "Early draft PR: skipped",
                     "AC4 is verified by an early draft PR, not by a branch build."):
            self.assertFalse(self.tool.early_pr_asked(line), line)


class TestOrchestratorModel(NextTest):
    """Intake warns when the orchestrating session runs on a model priced above Sonnet."""

    def transcript(self, *models):
        """The environment of a Claude Code session whose transcript has one response per model."""
        config = tempfile.mkdtemp(dir=self.directory.name)
        folder = os.path.join(config, "projects", "-repo")
        os.makedirs(folder)
        with open(os.path.join(folder, "abc-123.jsonl"), "w", encoding="utf-8") as handle:
            for number, model in enumerate(models):
                handle.write(json.dumps({"type": "assistant", "message": {
                    "id": f"m{number}", "model": model, "usage": {"input_tokens": 1}}}) + "\n")
        return {"CLAUDE_CONFIG_DIR": config, "CLAUDE_CODE_SESSION_ID": "abc-123"}

    def intake_out(self, environment):
        with mock.patch.dict(os.environ, environment):
            return self.next()

    def test_warns_on_opus_fable_and_mythos(self):
        for model in ("claude-opus-5-5", "claude-fable-5-2", "claude-mythos-1"):
            out = self.intake_out(self.transcript("claude-sonnet-5-5", model))
            self.assertIn(f"Warning: this session runs on {model}, priced above Sonnet", out, model)
            self.assertIn("Next: step 1 — Intake", out)

    def test_silent_on_sonnet_and_haiku(self):
        for model in ("claude-sonnet-5-5", "claude-haiku-5-5"):
            out = self.intake_out(self.transcript("claude-opus-5-5", model))
            self.assertNotIn("Warning: this session runs on", out, model)

    def test_silent_without_a_transcript(self):
        out = self.intake_out({"CLAUDE_CONFIG_DIR": os.path.join(self.directory.name, "none"),
                               "CLAUDE_CODE_SESSION_ID": "abc-123"})
        self.assertNotIn("Warning: this session runs on", out)
        self.assertIn("Next: step 1 — Intake", out)

    def test_no_warning_after_intake(self):
        environment = self.transcript("claude-opus-5-5")
        self.repo.log(INTAKE)
        self.assertNotIn("Warning: this session runs on", self.intake_out(environment))


FEATURE_TASKS = """# Tasks: Export

| # | Group | Task | Files | Criteria | Depends on | Owner | Done |
| - | ----- | ---- | ----- | -------- | ---------- | ----- | ---- |
| 1 | G1 | Skeleton of export and header | src/e.py | AC1, AC2 | — | Dev | [x] |
| 2 | G1 | export and header | src/e.py | AC1, AC2 | 1 | Dev | [x] |
| 3 | G2 | measure the export (no new API) | | AC1 | 2 | Tester | [ ] |
| 4 | G2 | document the export | docs/export.md | AC1 | 3 | Dev | [ ] |
| 5 | G2 | screenshot of the export | | AC1 | 4 | Orchestrator | [ ] |
"""


class TestSquadLessons(NextTest):
    def security_plan(self, notes):
        self.repo.write("specs/issue-5/plan.md", plan_text("security", "authentication")
                        + "\n## Security notes\n\n" + notes)

    def test_a_semicolon_inside_parentheses_splits_no_item(self):
        # Censio#371
        result = "RESULT: DECIDED — FIX: Tester — assert (two messages; no inputs change); ISSUE: none"
        self.assertEqual(self.tool.unowned_items(result), [])
        self.assertEqual(len([i for i in self.tool.fix_items(result) if i.strip()]), 1)

    def test_the_deferred_list_ends_at_the_first_full_stop(self):
        # DockerUpdateGuard#291
        for result, names in (("red. Deferred: test_a. The rest passes", "test_a"),
                              ("Deferred: none. Done", ""), ("Deferred: tests.test_a, test_b", "tests.test_a, test_b")):
            run = types.SimpleNamespace(of=lambda *a, text=result, **k: [
                self.tool.Row(0, "5 Tests first", "5", self.tool.TESTER, text)])
            self.assertEqual(self.tool.deferred_tests(run, ""), names, result)

    def test_a_minor_objection_that_changes_a_criterion_goes_to_the_lead(self):
        # DockerUpdateGuard#726, Censio#353
        self.repo.write("specs/issue-5/plan.md", plan_text("security", "authentication"))
        self.repo.log(INTAKE, PLANNED,
                      row("2 Plan challenge", "Devil's Advocate", "VERDICT: OBJECTIONS 0 major, 1 minor, changes AC1",
                          9000), row("3 Plan security", "Security", "VERDICT: APPROVED", 9000))
        out = self.next()
        self.assertIn("Next: step 2 — Lead revision", out)
        self.assertNotIn("minor objections only", out)

    def test_verbatim_fix_now_notes_need_no_lead_revision(self):
        # DockerUpdateGuard#752
        self.security_plan("1. [NON-BLOCKING, verbatim] plan.md: \"a\" should read \"b\". Recommendation: fix now\n")
        self.repo.log(INTAKE, PLANNED, row("2 Plan challenge", "Devil's Advocate", "VERDICT: NO OBJECTIONS", 9000),
                      row("3 Plan security", "Security", "VERDICT: APPROVED | NON-BLOCKING 1", 9000))
        out = self.next()
        self.assertIn("apply Security's verbatim `fix now` notes", out)
        self.assertNotIn("mode revise", out)
        self.repo.log(row("3 Security notes applied", "Orchestrator", "verbatim fix-now notes applied to plan.md"))
        self.assertIn("Next: step 4 — Skeleton", self.next())

    def test_a_delta_approval_with_notes_of_its_own_is_revised_once_more(self):
        # DockerUpdateGuard#760
        self.security_plan("1. A new gap. Recommendation: fix now.\n")
        self.repo.log(INTAKE, PLANNED, row("2 Plan challenge", "Devil's Advocate", "VERDICT: NO OBJECTIONS", 9000),
                      row("3 Plan security", "Security", "VERDICT: APPROVED", 9000),
                      row("2 Plan revise (security notes)", "Lead", "RESULT: DONE", 9000, continued=True),
                      row("3 Plan security delta", "Security", "VERDICT: APPROVED | NON-BLOCKING 1", 9000,
                          continued=True),
                      row("3 Security notes", "Orchestrator", "notes appended verbatim to plan.md"))
        self.assertIn("Lead revision for Security's `fix now` notes", self.next())

    def test_minor_objections_are_appended_beside_the_security_notes_revision(self):
        # DockerUpdateGuard#721
        self.security_plan("1. A gap. Recommendation: fix now.\n")
        self.repo.log(INTAKE, PLANNED,
                      row("2 Plan challenge", "Devil's Advocate", "VERDICT: OBJECTIONS 0 major, 1 minor", 9000),
                      row("3 Plan security", "Security", "VERDICT: APPROVED", 9000))
        out = self.next()
        self.assertIn("First: append the minor objections", out)

    def review_fixes(self, decide, step="8 Decide"):
        self.implemented()
        self.stamp()
        self.repo.log(self.reviewed("8 Review", "VERDICT: BLOCKING 1 \\| NON-BLOCKING 0", 60000),
                      row(step, "Lead", f"RESULT: DECIDED — {decide}", 9000, "opus/high"))

    def test_an_ordered_fix_stays_open_until_each_owner_has_a_row(self):
        # Vandox#519
        self.review_fixes("FIX: Tester — pin it; Dev — guard it")
        self.repo.log(row("8 Fix tests", "Tester", "red", 9000, "sonnet/medium"))
        self.repo.write("tests/test_a.py", TEST_FILE + "# more\n")
        self.repo.commit("tests")
        out = self.next()
        self.assertIn("another fix that is still open", out)
        self.assertIn("Launch: squad-dev, mode fix", out)
        self.assertNotIn("Code check:", out)

    def test_the_loop_limit_decision_launches_only_the_owners_it_names(self):
        # Censio#355
        self.review_fixes("FIX: Tester — pin it; Reviewer — re-checks AC1", step="8 Decide (loop limit)")
        out = self.next()
        self.assertIn("Launch: squad-tester, mode coverage", out)
        self.assertNotIn("Launch: squad-dev", out)
        self.assertIn("Made a fix yourself: log it first", out)

    def test_a_code_officer_fix_has_a_launch(self):
        # Censio#348
        self.review_fixes("FIX: Code Officer — sort the usings", step="8 Decide")
        self.repo.log(row("8 Review", "Orchestrator", "x"))
        self.assertIn("Launch: squad-code-officer, mode code-check", self.next())

    def test_an_order_of_new_work_is_not_covered_by_a_verbatim_row(self):
        # Release review of v2026.12.4
        run = types.SimpleNamespace(of=lambda *a, **k: [], rows=[])
        decision = self.tool.Row(1, "8 Decide", "8", self.tool.LEAD,
                                 "RESULT: DECIDED — FIX: orchestrator — add the follow-up row")
        self.assertFalse(self.tool.verbatim_covers(run, decision))

    def test_docs_and_patch_post_result_md_instead_of_the_matrix(self):
        # PlexToJellyfinSync#294, Censio#380
        run = types.SimpleNamespace(after_pr=False, of=lambda *a, **k: [], plan=None, base_tier="docs",
                                    name="issue-5", folder="")
        with mock.patch.object(self.tool, "triage_lines", return_value=[]):
            out = "\n".join(self.tool.pull_request(run))
        self.assertIn("result.md", out)
        self.assertIn("Test Plan table", out)
        self.assertNotIn("the matrix, plan.md", out)

    def test_the_testers_tasks_before_the_devs_run_first_and_the_orchestrators_are_named(self):
        # Censio#356, Censio#353
        self.repo.git("mv", "specs/issue-5", "specs/feature-7-export")
        self.folder = self.repo.folder = "feature-7-export"
        self.repo.write("specs/feature-7-export/spec.md", SPEC)
        self.repo.write("specs/feature-7-export/plan.md", feature_plan())
        self.repo.write("specs/feature-7-export/tasks.md", FEATURE_TASKS)
        self.repo.log(INTAKE, row("2a Spec", "Lead", "RESULT: DONE", 50000),
                      row("2a Spec challenge", "Devil's Advocate", "VERDICT: NO OBJECTIONS", 9000),
                      row("2b Plan", "Lead", "RESULT: DONE", 9000, continued=True),
                      row("2b Challenge skipped", "Orchestrator", "challenge skipped — one option"),
                      row("4 Skeleton (G1)", "Dev", "done", 9000, "sonnet/medium"),
                      row("5 Tests first (G1)", "Tester", "red", 9000, "sonnet/medium"),
                      row("6 Implement (G1)", "Dev", "green", 9000, "sonnet/medium"),
                      row("6 Coverage (G1)", "Tester", "done", 9000, "sonnet/medium"),
                      row("4 Skeleton skipped (G2)", "Orchestrator", "skipped"),
                      row("5 Tests first skipped (G2)", "Orchestrator", "skipped"))
        out = self.next()
        self.assertIn('"6 Tester tasks (G2)"', out)
        self.repo.log(row("6 Tester tasks (G2)", "Tester", "measured", 9000, "sonnet/medium"))
        out = self.next()
        self.assertIn("Next: step 6 — Implement (G2)", out)
        self.repo.log(row("6 Implement (G2)", "Dev", "green", 9000, "sonnet/medium"),
                      row("6 Coverage (G2)", "Tester", "done", 9000, "sonnet/medium"),
                      row("6 Documentation", "Orchestrator", "written"))
        self.assertIn("your open tasks.md rows", self.next())

    def test_the_tester_has_a_fix_launch(self):
        # Censio#356
        self.implemented()
        out = self.next("--launch", "squad-tester", "fix")
        self.assertIn("mode coverage", out)
        self.assertIn('Fix tests"', out)

    def test_the_image_build_check_is_due_for_a_changed_dockerfile(self):
        # DockerUpdateGuard#291
        self.repo.write(".squad/stack.md", "## Image build check\n\nbuild it\n")
        self.repo.write("Dockerfile", "FROM x\n")
        self.repo.commit("docker")
        self.implemented()
        self.assertIn("*Image build check*", self.next())


if __name__ == "__main__":
    unittest.main()
