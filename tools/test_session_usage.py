"""Unit tests for core/.squad/tools/session-usage.py: run `python3 -m unittest discover tools`."""
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "core", ".squad", "tools", "session-usage.py")
SESSION = "0d1e2f30-aaaa-4bbb-8ccc-123456789abc"


def response(message_id, model, inputs, output, read, write):
    usage = {"input_tokens": inputs, "output_tokens": output, "cache_read_input_tokens": read,
             "cache_creation_input_tokens": write}
    return {"type": "assistant", "message": {"id": message_id, "model": model, "usage": usage,
                                             "content": [{"type": "text", "text": "secret text"}]}}


def write_jsonl(path, items):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        for item in items:
            handle.write((item if isinstance(item, str) else json.dumps(item)) + "\n")


class TestSessionUsage(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.project = os.path.join(self.dir.name, "projects", "-home-someone-repo")

    def run_script(self, session=SESSION, *args):
        env = dict(os.environ, CLAUDE_CONFIG_DIR=self.dir.name)
        env.pop("CLAUDE_CODE_SESSION_ID", None)
        if session:
            env["CLAUDE_CODE_SESSION_ID"] = session
        return subprocess.run([sys.executable, SCRIPT, *args], env=env, capture_output=True, text=True)

    def write_session(self):
        main = os.path.join(self.project, SESSION + ".jsonl")
        write_jsonl(main, [
            {"type": "user", "message": {"content": "hello"}},
            response("msg_1", "claude-sonnet-5-5", 10, 200, 3000, 400),
            response("msg_1", "claude-sonnet-5-5", 10, 200, 3000, 400),  # one record per content block
            "not json",
            {"type": "cost-state", "totalCostUSD": 0.5, "totalAPIDuration": 1000, "totalLinesAdded": 1,
             "totalLinesRemoved": 0},
            response("msg_2", "claude-sonnet-5-5", 5, 100, 1000, 0),
            {"type": "cost-state", "totalCostUSD": 26.8, "totalAPIDuration": 4_800_000, "totalLinesAdded": 424,
             "totalLinesRemoved": 12},
        ])
        agents = os.path.join(self.project, SESSION, "subagents")
        write_jsonl(os.path.join(agents, "agent-a1.jsonl"), [response("msg_3", "claude-opus-5-5", 1, 50, 7000, 900)])
        write_jsonl(os.path.join(agents, "agent-a2.jsonl"), [response("msg_4", "claude-opus-5-5", 2, 60, 8000, 100)])
        write_jsonl(os.path.join(agents, "agent-a3.jsonl"), [response("msg_5", "claude-haiku-5-5", 3, 7, 0, 0)])
        for name, kind in (("a1", "squad-dev"), ("a2", "squad-dev"), ("a3", "Explore | <b>")):
            with open(os.path.join(agents, f"agent-{name}.meta.json"), "w", encoding="utf-8") as handle:
                json.dump({"agentType": kind}, handle)

    def test_sums_the_session_and_its_subagents_per_model(self):
        self.write_session()
        result = self.run_script()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("| claude-sonnet-5-5 | 15 | 300 | 4,000 | 400 |", result.stdout)
        self.assertIn("| claude-opus-5-5 | 3 | 110 | 15,000 | 1,000 |", result.stdout)
        self.assertIn("| **Total** | 21 | 417 | 19,000 | 1,400 |", result.stdout)

    def test_groups_subagents_by_their_type(self):
        self.write_session()
        out = self.run_script().stdout
        self.assertIn("| squad-dev | 2 | claude-opus-5-5 | 3 | 110 | 15,000 | 1,000 |", out)
        self.assertIn("| unknown | 1 | claude-haiku-5-5 | 3 | 7 | 0 | 0 |", out, "an odd agent type is not printed")
        self.assertIn("| **Total** | 3 | | 6 | 117 | 15,000 | 1,000 |", out)

    def test_weighs_every_kind_at_its_list_price(self):
        self.write_session()
        out = self.run_script().stdout
        # Opus: 3 x 4 + 110 x 20 + 15,000 x 0.2 + 1,000 x 5 dollars per million, in Sonnet input at 2.
        self.assertIn("| claude-opus-5-5 | 3 | 110 | 15,000 | 1,000 | 5,106 |", out)
        self.assertIn("| claude-sonnet-5-5 | 15 | 300 | 4,000 | 400 | 2,415 |", out)
        self.assertIn("| **Total** | 21 | 417 | 19,000 | 1,400 | 7,523 |", out)
        self.assertIn("| squad-dev | 2 | claude-opus-5-5 | 3 | 110 | 15,000 | 1,000 | 5,106 |", out)
        self.assertIn("Weighted: every token at its list price", out)

    def test_prints_no_cost(self):
        self.write_session()
        out = self.run_script().stdout
        for cost in ("$", "26.8", "Cost", "API time", "lines +"):
            self.assertNotIn(cost, out)

    def test_prints_no_transcript_text_and_no_path(self):
        self.write_session()
        out = self.run_script().stdout
        for private in ("secret text", "hello", "someone", self.dir.name, SESSION):
            self.assertNotIn(private, out)

    def test_without_subagents(self):
        write_jsonl(os.path.join(self.project, SESSION + ".jsonl"), [response("m", "claude-opus-5-5", 1, 2, 3, 4)])
        out = self.run_script().stdout
        self.assertIn("No subagent was launched in this session.", out)
        self.assertIn("| claude-opus-5-5 | 1 | 2 | 3 | 4 |", out)
        self.assertIn("100 % of the total, on claude-opus-5-5.", out)
        self.assertIn("Note: the orchestrating session carries more than 50 %", out)

    def test_names_the_orchestrators_share_and_no_note_below_half(self):
        self.write_session()
        out = self.run_script().stdout
        self.assertIn("Orchestrator (this session without its subagents): 2,415 weighted, 32 % of the total, on "
                      "claude-sonnet-5-5.", out)
        self.assertNotIn("Note: the orchestrating session", out)

    def test_profiles_the_orchestrators_turns_context_and_tool_results(self):
        def call(tool_id, name, data):
            return {"type": "assistant", "message": {"content": [
                {"type": "tool_use", "id": tool_id, "name": name, "input": data}]}}

        def result(tool_id, text):
            return {"type": "user", "message": {"content": [
                {"type": "tool_result", "tool_use_id": tool_id, "content": [{"type": "text", "text": text}]}]}}

        calls = [("t1", "Read", {"file_path": "/repo/.squad/routing.md"}, "r" * 40),
                 ("t2", "Bash", {"command": "cat specs/issue-7/plan.md"}, "w" * 30),
                 ("t3", "Bash", {"command": "python3 .squad/tools/gate-stamp.py"}, "g" * 20),
                 ("t4", "Bash", {"command": "gh api repos/x/y"}, "h" * 10),
                 ("t5", "mcp__github__issue_read", {"issue_number": 7}, "h" * 5),
                 ("t6", "Bash", {"command": "git status -sb"}, "s" * 7),
                 ("t7", "Agent", {"prompt": "plan specs/issue-7"}, "secret hand-back"),
                 ("t8", "Grep", {"pattern": "x"}, "o" * 3)]
        items = [{"type": "user", "message": {"content": "hello"}}, response("m1", "claude-sonnet-5-5", 1, 2, 30, 7)]
        for tool_id, name, data, text in calls:
            items += [call(tool_id, name, data), result(tool_id, text)]
        items.append(response("m2", "claude-sonnet-5-5", 1, 2, 900, 100))
        write_jsonl(os.path.join(self.project, SESSION + ".jsonl"), items)
        out = self.run_script().stdout
        self.assertIn("Orchestrator context: 2 turns, 40 tokens at the first, 1,003 at the last.", out,
                      "turns count the API responses; the context is the four kinds of the first and the last")
        for row in ("| Rule-file reads | 1 | 40 |", "| Work-folder reads | 1 | 30 |", "| Gate runs | 1 | 20 |",
                    "| gh | 2 | 15 |", "| git | 1 | 7 |", "| Member hand-backs | 1 | 16 |", "| Other | 1 | 3 |",
                    "| **Total** | 8 | 131 |"):
            self.assertIn(row, out, f"tool results by category: {row}")
        for private in ("secret hand-back", "routing.md", "gh api"):
            self.assertNotIn(private, out, "only counts are printed, never text")

    def test_measures_the_cache_expiry_gaps_per_subagent_type(self):
        def at(item, stamp, one_hour=0, five_minutes=0):
            item["timestamp"] = stamp
            item["message"]["usage"]["cache_creation"] = {"ephemeral_1h_input_tokens": one_hour,
                                                          "ephemeral_5m_input_tokens": five_minutes}
            return item

        write_jsonl(os.path.join(self.project, SESSION + ".jsonl"), [
            at(response("o1", "claude-sonnet-5-5", 1, 2, 0, 300), "2026-12-01T10:00:00Z", one_hour=300),
            at(response("o2", "claude-sonnet-5-5", 1, 2, 0, 50), "2026-12-01T10:20:00Z", five_minutes=50)])
        agents = os.path.join(self.project, SESSION, "subagents")
        write_jsonl(os.path.join(agents, "agent-a1.jsonl"), [
            at(response("m1", "claude-opus-5-5", 0, 0, 0, 1000), "2026-12-01T10:00:00Z"),
            at(response("m1", "claude-opus-5-5", 0, 0, 0, 1000), "2026-12-01T10:01:00Z"),  # a further content block
            at(response("m2", "claude-opus-5-5", 0, 0, 1000, 200), "2026-12-01T10:05:00Z"),  # 4 minutes: no gap
            at(response("m3", "claude-opus-5-5", 0, 0, 0, 1200), "2026-12-01T10:10:00Z"),  # 5 minutes: a gap
            at(response("m4", "claude-opus-5-5", 0, 0, 0, 1200), "2026-12-01T11:10:01Z")])  # over an hour: none
        write_jsonl(os.path.join(agents, "agent-a2.jsonl"), [
            at(response("m5", "claude-opus-5-5", 0, 0, 0, 100), "2026-12-01T12:00:00Z"),
            at(response("m6", "claude-opus-5-5", 0, 0, 0, 400), "2026-12-01T13:00:00Z")])  # 60 minutes: a gap
        with open(os.path.join(agents, "agent-a1.meta.json"), "w", encoding="utf-8") as handle:
            json.dump({"agentType": "squad-dev"}, handle)
        out = self.run_script().stdout
        # squad-dev as run: 3,600 written at 5 and 1,000 read at 0.2 dollars per million, in Sonnet input at 2; with a
        # one-hour TTL the 1,200 written after the gap are read: 2,400 written at 8, 2,200 read at 0.2.
        self.assertIn("| squad-dev | 1 | 1,200 | 9,100 | 9,820 |", out)
        # unknown: 500 written at 5; with a one-hour TTL 100 written at 8 and 400 read at 0.2.
        self.assertIn("| unknown | 1 | 400 | 1,250 | 440 |", out)
        self.assertIn("Cache expiry: 2 gaps, 1,600 cache-write tokens after them, 10,350 weighted as run, 10,260 with "
                      "a one-hour TTL.", out)
        self.assertIn("Orchestrator cache writes: 300 tokens with a one-hour TTL, 50 with a five-minute TTL.", out)

    def test_an_older_attachment_does_not_stretch_a_round(self):
        # DockerUpdateGuard#702: a launch of 30 s was logged with 1415 s.
        spec = importlib.util.spec_from_file_location("session_usage", SCRIPT)
        usage = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(usage)
        answered = response("m1", "claude-opus-5-5", 1, 2, 0, 300)
        answered["timestamp"] = "2026-12-01T11:00:30Z"
        path = os.path.join(self.dir.name, "agent.jsonl")
        write_jsonl(path, [{"type": "attachment", "timestamp": "2026-12-01T10:00:00Z"},
                           {"type": "user", "timestamp": "2026-12-01T11:00:00Z", "message": {"content": "task"}},
                           answered, {"type": "attachment", "timestamp": "2026-12-01T11:20:00Z"}])
        entry = usage.agent_rounds(path)[0]
        self.assertEqual((entry["end"] - entry["start"]).total_seconds(), 30)

    def test_no_transcript_is_not_provided(self):
        self.write_session()
        for session in (None, "other-session", "../" + SESSION):
            result = self.run_script(session)
            self.assertEqual(result.returncode, 2, session)
            self.assertEqual(result.stdout.strip(), "not provided (no Claude Code session transcript found)")

    def test_session_option_overrides_the_environment(self):
        self.write_session()
        self.assertEqual(self.run_script("other-session", "--session", SESSION).returncode, 0)


if __name__ == "__main__":
    unittest.main()
