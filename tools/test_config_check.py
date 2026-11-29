"""Unit tests for core/.squad/tools/config-check.py (front matter without PyYAML, seed text left without its braces,
the members' guards declared in .claude/settings.json, the entries and growth of .squad/project.md): run
`python3 -m unittest discover tools`."""
import contextlib
import glob
import importlib.util
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

sys.dont_write_bytecode = True
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "core", ".squad", "tools", "config-check.py")
# Runs a script with `import yaml` failing, as on a machine without PyYAML.
WITHOUT_YAML = ("import runpy, sys; sys.modules['yaml'] = None; sys.argv = sys.argv[1:]; "
                "runpy.run_path(sys.argv[0], run_name='__main__')")

try:
    import yaml
except ImportError:
    yaml = None


def load_script(without_yaml=False):
    with mock.patch.dict(sys.modules, {"yaml": None} if without_yaml else {}):
        spec = importlib.util.spec_from_file_location("config_check", SCRIPT)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    return module


def write(path, text):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)


def read(path):
    with open(path, encoding="utf-8") as handle:
        return handle.read()


# Front matter both parsers read, with the values expected for these keys.
VALID = [
    ('name: x\ndescription: "Use when: quoted, \\"escaped\\""', {"description": 'Use when: quoted, "escaped"'}),
    ("name: x\ndescription: it's a:b test # a comment", {"description": "it's a:b test"}),
    ("name: x\ndescription: first\n  second line", {"description": "first second line"}),
    ('name: x\ndescription: "a: b\n  c"', {"description": "a: b c"}),
    ("name: x\ndescription: 'it''s: fine'", {"description": "it's: fine"}),
    ("name: x\ndescription: >-\n  one\n  two\nmodel: opus", {"description": "one two", "model": "opus"}),
    ("name: x\ndescription: |\n  one\n  two", {"description": "one\ntwo"}),
    ("# a comment\nname: x\n\ndescription: y\ntools:\n  - Read\n  - Grep\neffort: medium",
     {"name": "x", "description": "y", "effort": "medium"}),
    ("name: x\ndescription:", {"name": "x", "description": None}),
]
# Front matter PyYAML refuses, and Claude Code drops the file for.
INVALID = [
    "name: x\ndescription: Use when: something",
    "name: x\ndescription: ends with a colon:",
    "name: x\ndescription: first\n  second: line",
    "name: x\n  description: y",
    'name: x\ndescription: "unterminated',
    'name: x\ndescription: "quoted" and more',
    "name: x\ndescription: @mention",
    "name: x\ndescription: `code`",
    "name: x\ndescription: - item",
    "name: x\njust a sentence",
    "name: x\ndescription:\tafter a tab",
    "name: x\ndescription: > text on the header line",
]


class TestFrontMatterWithoutYaml(unittest.TestCase):
    def setUp(self):
        self.script = load_script(without_yaml=True)

    def test_the_script_runs_without_pyyaml(self):
        self.assertIsNone(self.script.yaml)
        self.assertEqual(self.script.PARSE_ERRORS, (ValueError,))

    def test_valid_front_matter_reads_like_pyyaml(self):
        for text, expected in VALID:
            with self.subTest(text=text):
                data = self.script.parse_front_matter(text)
                self.assertEqual({key: data.get(key) for key in expected}, expected)
                if yaml:
                    parsed = yaml.safe_load(text)
                    self.assertEqual({key: parsed.get(key) for key in expected}, expected, "PyYAML reads it so")

    def test_front_matter_pyyaml_refuses_is_refused(self):
        for text in INVALID:
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    self.script.parse_front_matter(text)
                if yaml:
                    with self.assertRaises(yaml.YAMLError, msg="PyYAML refuses it too"):
                        yaml.safe_load(text)

    def test_an_error_names_its_line_and_key(self):
        with self.assertRaisesRegex(ValueError, r"line 2: mapping values .*\('description'\)"):
            self.script.parse_front_matter("name: x\ndescription: Use when: something")

    def test_empty_front_matter_is_no_mapping(self):
        self.assertIsNone(self.script.parse_front_matter("# only a comment\n"))

    def test_the_templates_agents_and_skills_read_like_pyyaml(self):
        paths = glob.glob(os.path.join(ROOT, "core", ".claude", "agents", "*.md")) + \
            glob.glob(os.path.join(ROOT, "core", ".claude", "skills", "*", "SKILL.md")) + \
            glob.glob(os.path.join(ROOT, ".claude", "skills", "*", "SKILL.md"))
        self.assertGreater(len(paths), 10)
        with_yaml = load_script() if yaml else None
        for path in paths:
            with self.subTest(path=os.path.relpath(path, ROOT)):
                data = self.script.front_matter(path)
                self.assertTrue(data["description"])
                if with_yaml:
                    expected = with_yaml.front_matter(path)
                    self.assertEqual({k: data.get(k) for k in ("name", "description", "model", "effort", "tools")},
                                     {k: expected.get(k) for k in ("name", "description", "model", "effort", "tools")})

    def test_check_reports_a_broken_agent_and_passes_a_valid_one(self):
        with tempfile.TemporaryDirectory() as folder:
            broken = os.path.join(folder, "squad-dev.md")
            write(broken, "---\nname: squad-dev\ndescription: Squad Dev: implements\nmodel: sonnet\neffort: medium\n"
                          "---\n\nBody.\n")
            valid = os.path.join(folder, "squad-tester.md")
            write(valid, "---\nname: squad-tester\ndescription: \"Squad Tester: writes tests\"\nmodel: sonnet\n"
                         "effort: medium\n---\n\nBody.\n")
            errors = []
            self.script.check(broken, "squad-dev", errors, agent=True)
            self.script.check(valid, "squad-tester", errors, agent=True)
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("squad-dev.md: line 2: mapping values are not allowed here", errors[0])


class TestSeededBullets(unittest.TestCase):
    def setUp(self):
        self.script = load_script()

    def test_the_list_holds_every_seed_bullet_that_starts_with_a_placeholder(self):
        starts = re.compile(r"^[ \t]*[-*+][ \t]+[`*]*\{\{TODO:")
        found = {}
        seeds = [os.path.join(ROOT, "seed")] + glob.glob(os.path.join(ROOT, "profiles", "*", "seed"))
        for seed in seeds:
            for path in glob.glob(os.path.join(seed, "**", "*.md"), recursive=True, include_hidden=True):
                for line in read(path).splitlines():
                    if starts.match(line):
                        text = re.sub(r"\{\{TODO:\s*(.*?)\}\}", r"\1", re.sub(r"^\s*[-*+]\s+", "", line)).strip()
                        found.setdefault(os.path.normpath(os.path.relpath(path, seed)), set()).add(text)
        listed = {os.path.normpath(path): set(bullets) for path, bullets in self.script.SEEDED_BULLETS.items()}
        self.assertEqual(listed, found)

    def test_a_bullet_left_as_the_seed_text_is_reported(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "project.md")
            write(path, "## Integration surface\n\n- its interface\n- TODO: Registration and lifetime.\n"
                        "- the component list in docs/ARCHITECTURE.md\n- `FakeX` \u2013 what it stands in for\n"
                        "- `IClock` in `src/Time.cs`, registered as a singleton\n- {{TODO: the test double}}\n"
                        "Its interface, prose and no bullet.\n")
            errors = []
            project = os.path.join(".squad", "project.md")
            bullets = self.script.SEEDED_BULLETS[project] + self.script.EARLIER_SEED_BULLETS[project]
            self.script.check_seeded_bullets(path, {self.script.bullet_key(b) for b in bullets}, errors)
        self.assertEqual([error.split(": ", 1)[0].rsplit(":", 1)[1] for error in errors], ["3", "4", "5", "6"])
        self.assertIn("'its interface' is the seed's placeholder text without its braces", errors[0])

    def test_an_earlier_seed_bullet_is_still_reported(self):
        with tempfile.TemporaryDirectory() as repo:
            cwd = os.getcwd()
            os.chdir(repo)
            try:
                write(self.script.PROJECT_FILE, "## Guarantees\n\n"
                                                "- guarantee — [decision NNNN](../docs/decisions/NNNN-title.md)\n"
                                                "- guarantee — [decision NNNN](../docs/decisions/NNNN-title.md), "
                                                "[area](../docs/areas/area.md)\n")
                errors = []
                self.script.check_project_files(errors)
            finally:
                os.chdir(cwd)
        self.assertEqual(sorted(e.split(": '")[0] for e in errors if "placeholder text" in e),
                         [os.path.join(".squad", "project.md") + ":3", os.path.join(".squad", "project.md") + ":4"])


class TestSettingsFile(unittest.TestCase):
    """A squad_settings.py that does not load is an error of config-check.py; decision-check.py keeps its defaults."""

    def test_a_broken_settings_file_is_reported_once(self):
        script = load_script()
        with tempfile.TemporaryDirectory() as repo:
            cwd = os.getcwd()
            os.chdir(repo)
            try:
                errors = []
                script.check_settings_file(errors)
                self.assertEqual(errors, [], "no file: reported as a missing required file instead")
                write(script.SETTINGS_FILE, "COVERAGE_THRESHOLD = (\n")
                script.check_settings_file(errors)
                script.check_profiles({"profiles": ["go", "dotnet"], "profile": "go"}, errors)
            finally:
                os.chdir(cwd)
        self.assertEqual(len([e for e in errors if "squad_settings.py: does not load (SyntaxError" in e]), 1, errors)

    def test_decision_check_runs_with_a_broken_settings_file(self):
        with tempfile.TemporaryDirectory() as repo:
            subprocess.run(["git", "init", "-q", repo], check=True)
            tools = os.path.join(repo, ".squad", "tools")
            write(os.path.join(tools, "squad_settings.py"), "AREA_MAX_WORDS = (\n")
            with open(os.path.join(ROOT, "core", ".squad", "tools", "decision-check.py"), encoding="utf-8") as handle:
                write(os.path.join(tools, "decision-check.py"), handle.read())
            result = subprocess.run([sys.executable, os.path.join(tools, "decision-check.py")], cwd=repo,
                                    capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Checked 0 decision records: PASS", result.stdout)


@unittest.skipUnless(yaml, "PyYAML is needed to compare the two parsers")
class TestTargetWithoutYaml(unittest.TestCase):
    """A freshly applied target: config-check.py reports the same without PyYAML as with it."""

    def run_check(self, without_yaml):
        script = os.path.join(self.target, ".squad", "tools", "config-check.py")
        command = [sys.executable, "-c", WITHOUT_YAML, script] if without_yaml else [sys.executable, script]
        result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual("without PyYAML" in result.stdout.splitlines()[-1], without_yaml)
        return result.returncode, [line for line in result.stdout.splitlines() if line and not line.startswith("Checked")]

    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.target = self.dir.name
        subprocess.run(["git", "init", "-q", self.target], check=True)
        applied = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "apply-template.py"), "--target",
                                  self.target, "--profile", "go"], capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(applied.returncode, 0, applied.stderr)

    def tearDown(self):
        self.dir.cleanup()

    def test_both_parsers_report_the_same(self):
        project = os.path.join(self.target, ".squad", "project.md")
        write(project, read(project).replace("{{TODO: its interface}}", "its interface"))
        agent = os.path.join(self.target, ".claude", "agents", "squad-dev.md")
        write(agent, re.sub(r"^description: .*$", "description: Squad Dev: implements", read(agent), count=1, flags=re.M))
        with_yaml, without_yaml = self.run_check(False), self.run_check(True)
        self.assertEqual((without_yaml[0], [line.split(": ", 1)[0] for line in without_yaml[1]]),
                         (with_yaml[0], [line.split(": ", 1)[0] for line in with_yaml[1]]),
                         "the same findings at the same places; only the parser's wording differs")
        self.assertEqual(with_yaml[0], 1)
        self.assertTrue(any("squad-dev.md: " in line for line in with_yaml[1]))
        self.assertTrue(any("'its interface' is the seed's placeholder text" in line for line in with_yaml[1]))
        self.assertFalse([line for line in with_yaml[1] if "placeholder" not in line and "squad-dev.md" not in line])


class TestSquadGuards(unittest.TestCase):
    """.claude/settings.json runs each of the members' guards for the tools it checks."""

    def setUp(self):
        self.script = load_script()
        self.seed = json.loads(read(os.path.join(ROOT, "seed", ".claude", "settings.json")))

    def test_each_guard_is_required_for_its_tools(self):
        for script, tools in self.script.SQUAD_GUARDS:
            self.assertTrue(self.script.declares_hook(self.seed, script, tools), script)
        file_guard = self.script.FILE_GUARD
        only_write = {"hooks": {"PreToolUse": [{"matcher": "Write|MultiEdit", "hooks": [
            {"type": "command", "command": "python3 .claude/hooks/file-guard.py"}]}]}}
        self.assertFalse(self.script.declares_hook(only_write, file_guard, ("Write", "Edit")), "Edit is not in the matcher")
        no_command = {"hooks": {"PreToolUse": [{"matcher": "Write|Edit|MultiEdit|NotebookEdit", "hooks": [
            {"type": "command", "command": "python3 .claude/hooks/git-guard.py"}]}]}}
        self.assertFalse(self.script.declares_hook(no_command, file_guard, ("Write", "Edit")))
        for odd in ({"hooks": {"PreToolUse": [5, {"matcher": 7}, {"matcher": "Write", "hooks": 5}]}},
                    {"hooks": {"PreToolUse": 5}}, {"hooks": []}, {}):
            self.assertFalse(self.script.declares_hook(odd, file_guard, ("Write",)), odd)

    def test_settings_without_the_file_guard_are_reported(self):
        old = {"hooks": {"PreToolUse": [self.seed["hooks"]["PreToolUse"][0]]}}
        with tempfile.TemporaryDirectory() as repo:
            for script, _ in self.script.SQUAD_GUARDS:
                write(os.path.join(repo, script), "")
            write(os.path.join(repo, self.script.CLAUDE_SETTINGS), json.dumps(old))
            errors = []
            cwd = os.getcwd()
            os.chdir(repo)
            try:
                self.script.check_guards(errors)
            finally:
                os.chdir(cwd)
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("file-guard.py", errors[0])


class TestProjectSize(unittest.TestCase):
    """.squad/project.md: an entry past PROJECT_ENTRY_MAX_PROSE prose words, and a branch that adds more than
    PROJECT_MAX_GROWTH words against its merge base, are warnings; its total size is none (Template#466)."""

    def setUp(self):
        self.script = load_script()
        self.dir = tempfile.TemporaryDirectory()
        self.cwd = os.getcwd()
        os.chdir(self.dir.name)
        write(self.script.PROJECT_FILE, "# Project\n\n## Guarantees\n\n" + "- `A` - pointer\n" * 600)

    def tearDown(self):
        os.chdir(self.cwd)
        self.dir.cleanup()

    def warnings(self):
        found = []
        self.script.check_project_size(found)
        return found

    def git(self, *args):
        subprocess.run(["git", *args], check=True, capture_output=True)

    def commit_main(self):
        """A repository whose origin/main holds the current files, with a branch off it."""
        self.git("init", "-q", "-b", "main")
        self.git("add", "-A")
        self.git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "base")
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")
        self.git("checkout", "-qb", "work")

    def test_a_large_file_of_pointers_is_no_warning(self):
        self.assertEqual(self.warnings(), [], "2400 words of pointers: no total limit")

    def test_an_entry_with_too_much_prose_is_named(self):
        long = "The token expires after a while and is renewed when the client asks for it. " * 4
        write(self.script.PROJECT_FILE, "# Project\n\n## Security areas\n\n- Session tokens: " + long + "\n"
                                        "- `src/A.cs`, `src/B.cs`, [area](../docs/areas/a.md) " + "`X` " * 80 + "\n"
                                        "| Type | What |\n| --- | --- |\n| `A` | " + "word " * 51 + "|\n"
                                        "1. first\n   " + "more " * 60 + "\n")
        warnings = self.warnings()
        self.assertEqual(len(warnings), 3, warnings)
        self.assertIn('(Security areas, "Session tokens: The token expires after a while …"): 62 prose words in '
                      "one entry (PROJECT_ENTRY_MAX_PROSE 50)", warnings[0])
        self.assertIn('(Security areas, "`A` | word word word word word word …"): 51 prose words', warnings[1])
        self.assertIn("(Security areas, \"first more more", warnings[2], "a continuation line belongs to its item")

    def test_the_entry_limit_from_the_settings(self):
        write(self.script.PROJECT_FILE, "## Guarantees\n\n- " + "word " * 40 + "\n")
        self.assertEqual(self.warnings(), [])
        write(self.script.SETTINGS_FILE, "PROJECT_ENTRY_MAX_PROSE = 30\n")
        self.assertIn("(PROJECT_ENTRY_MAX_PROSE 30)", self.warnings()[0])
        write(self.script.SETTINGS_FILE, "PROJECT_ENTRY_MAX_PROSE = (\n")
        self.assertEqual(self.warnings(), [], "a broken settings file leaves the default")

    def test_code_blocks_and_comments_hold_no_entry(self):
        write(self.script.PROJECT_FILE, "```\n- " + "word " * 60 + "\n```\n- short\n<!-- " + "word " * 60
              + " -->\n")
        self.assertEqual(self.warnings(), [])

    def test_growth_against_the_merge_base_past_the_limit(self):
        self.commit_main()
        self.assertEqual(self.warnings(), [], "no change")
        with open(self.script.PROJECT_FILE, "a", encoding="utf-8") as handle:
            handle.write("- `B` - pointer\n" * 50)
        self.assertEqual(self.warnings(), [], "200 words: at the limit, not past it")
        with open(self.script.PROJECT_FILE, "a", encoding="utf-8") as handle:
            handle.write("- `C`\n")
        warnings = self.warnings()
        self.assertEqual(len(warnings), 1, warnings)
        self.assertIn("project.md: gained 202 words against the merge base (PROJECT_MAX_GROWTH 200)", warnings[0])
        write(self.script.SETTINGS_FILE, "PROJECT_MAX_GROWTH = 300\n")
        self.assertEqual(self.warnings(), [], "the limit from the settings")

    def test_no_merge_base_or_a_new_file_skips_the_growth(self):
        self.assertEqual(self.warnings(), [], "no repository")
        os.remove(self.script.PROJECT_FILE)
        write("README.md", "x\n")
        self.commit_main()
        write(self.script.PROJECT_FILE, "- `A` - pointer\n" * 600)
        self.assertEqual(self.warnings(), [], "a file the merge base lacks (a first adoption)")

    def test_no_project_file_no_warning(self):
        os.remove(self.script.PROJECT_FILE)
        self.assertEqual(self.warnings(), [])

    def test_decision_check_warnings_are_collected(self):
        script = os.path.join(".squad", "tools", "decision-check.py")
        write(script, "print('WARNING: docs/areas/a.md: 6000 words')\nprint('Checked 0 decision records: PASS')\n")
        errors, warnings = [], []
        self.script.check_decisions(errors, warnings)
        self.assertEqual((errors, warnings), ([], ["docs/areas/a.md: 6000 words"]))


class TestTestDoubles(unittest.TestCase):
    """The *Test doubles* section of docs/UNIT_TESTS.md: the entry check, TEST_DOUBLES_MAX_GROWTH against the merge
    base, and a section left in .squad/project.md (Template#468)."""

    def setUp(self):
        self.script = load_script()
        self.dir = tempfile.TemporaryDirectory()
        self.cwd = os.getcwd()
        os.chdir(self.dir.name)
        write(self.script.PROJECT_FILE, "# Project\n\n## Guarantees\n\n- `A` - pointer\n")
        write(self.script.UNIT_TESTS_FILE, "# Unit Tests\n\n## Test stack\n\n- " + "word " * 80 + "\n\n"
                                           "## Test doubles\n\nOne line each.\n\n- `FakeClock` - the clock\n\n"
                                           "## Naming\n\n- " + "word " * 80 + "\n")

    def tearDown(self):
        os.chdir(self.cwd)
        self.dir.cleanup()

    def warnings(self):
        found = []
        self.script.check_test_doubles(found)
        return found

    def git(self, *args):
        subprocess.run(["git", *args], check=True, capture_output=True)

    def commit_main(self):
        self.git("init", "-q", "-b", "main")
        self.git("add", "-A")
        self.git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "base")
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")
        self.git("checkout", "-qb", "work")

    def add_rows(self, rows):
        text = read(self.script.UNIT_TESTS_FILE).replace("## Naming", rows + "\n## Naming")
        write(self.script.UNIT_TESTS_FILE, text)

    def test_only_the_rows_of_the_section_are_checked(self):
        self.assertEqual(self.warnings(), [], "long convention bullets outside the section are no entries")
        self.add_rows("- `FakeStore` - " + "word " * 55 + "\n")
        warnings = self.warnings()
        self.assertEqual(len(warnings), 1, warnings)
        self.assertIn('UNIT_TESTS.md (Test doubles, "`FakeStore` - word word word word word word …"): 55 prose '
                      "words in one entry (PROJECT_ENTRY_MAX_PROSE 50)", warnings[0])

    def test_growth_of_the_section_past_its_limit(self):
        self.commit_main()
        self.add_rows("- `FakeB` - b\n" * 25)
        self.assertEqual(self.warnings(), [], "100 words: at the limit, not past it")
        self.add_rows("- `FakeC`\n")
        warnings = self.warnings()
        self.assertEqual(len(warnings), 1, warnings)
        self.assertIn("(*Test doubles*): gained 102 words against the merge base (TEST_DOUBLES_MAX_GROWTH 100)",
                      warnings[0])
        write(self.script.SETTINGS_FILE, "TEST_DOUBLES_MAX_GROWTH = 150\n")
        self.assertEqual(self.warnings(), [], "the limit from the settings")

    def test_the_section_moved_from_project_md_is_no_growth(self):
        rows = "".join(f"- `Fake{n}` - stands in for the thing number {n}\n" for n in range(30))
        write(self.script.PROJECT_FILE, "# Project\n\n## Test doubles\n\n" + rows)
        write(self.script.UNIT_TESTS_FILE, "# Unit Tests\n\n## Naming\n\n- short\n")
        self.commit_main()
        warnings = self.warnings()
        self.assertEqual(len(warnings), 1, warnings)
        self.assertIn("project.md: has a *Test doubles* section - move it verbatim to", warnings[0])
        write(self.script.PROJECT_FILE, "# Project\n")
        write(self.script.UNIT_TESTS_FILE, "# Unit Tests\n\n## Test doubles\n\n" + rows + "\n## Naming\n\n- short\n")
        self.assertEqual(self.warnings(), [], "the moved section is measured against its old place")

    def test_a_test_document_without_the_section_is_no_finding(self):
        write(self.script.UNIT_TESTS_FILE, "# Unit Tests\n\n## Naming\n\n- short\n")
        self.assertEqual(self.warnings(), [])
        os.remove(self.script.UNIT_TESTS_FILE)
        self.assertEqual(self.warnings(), [])

    def test_the_project_option_prints_only_these_warnings_and_passes(self):
        self.add_rows("- `FakeStore` - " + "word " * 55 + "\n")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = self.script.project_only()
        self.assertEqual(code, 0, "warnings only: gate-stamp.py prints them, they are no gate")
        self.assertIn("WARNING: docs/UNIT_TESTS.md (Test doubles", out.getvalue())
        self.assertIn(": 1 warning(s)", out.getvalue())

    def test_every_profile_section_of_a_merged_document_counts(self):
        write(self.script.UNIT_TESTS_FILE, "# Unit Tests (go)\n\n## Test doubles\n\n- `A` - a\n\n---\n\n"
                                           "# Unit Tests (dotnet)\n\n## Test doubles\n\n- `B` - " + "b " * 60 + "\n")
        self.assertEqual(len(self.warnings()), 1)
        self.assertIn("`B` - b", self.script.doubles_text(read(self.script.UNIT_TESTS_FILE)))

    def test_a_comment_line_in_a_fenced_snippet_does_not_end_the_section(self):
        # Template#474: a `# comment` in a fenced snippet of *Test doubles* is no heading.
        text = "## Test doubles\n\n```sh\n# build the fake\n```\n\n- `After` - a\n\n## Next\n\nrest\n"
        section = self.script.doubles_text(text)
        self.assertIn("`After` - a", section, "the section runs past the snippet")
        self.assertNotIn("rest", section, "and ends at the next real heading")
        tilde = text.replace("```sh", "~~~").replace("```", "~~~")
        self.assertIn("`After` - a", self.script.doubles_text(tilde), "a ~~~ fence too")

    def test_rule_bullets_of_an_existing_section_are_no_double_rows(self):
        # Template#473 review: Vandox's section keeps two rule bullets of 63 prose words each.
        self.add_rows("- Prefer a real object over a fake; " + "word " * 60 + "\n| `FakeRow` | " + "w " * 55 + "|\n"
                      "- **GitHub API double** - `test/github.ts`, " + "w " * 52 + "\n")
        warnings = self.warnings()
        self.assertEqual(len(warnings), 2, warnings)
        self.assertIn("`FakeRow`", warnings[0], "a table row is a double row, a prose bullet is none")
        self.assertIn("GitHub API double", warnings[1], "a bold label names a double too (Seluna)")

    def test_doubles_in_both_files_at_the_merge_base_add_up(self):
        # Template#473 review: Vandox has a section in both files; the move counted as +350 words.
        rows = "".join(f"- `Fake{n}` - stands in for the thing number {n}\n" for n in range(30))
        write(self.script.PROJECT_FILE, "# Project\n\n## Test doubles\n\n" + rows)
        self.commit_main()
        write(self.script.PROJECT_FILE, "# Project\n")
        self.add_rows(rows)
        self.assertEqual(self.warnings(), [], "the rows moved into the existing section are no growth")

    def test_the_project_option_reports_only_entries_the_branch_writes_and_prints_the_counts(self):
        # Template#473 review: an old entry's warning was printed in every run that changed the file.
        self.add_rows("- `FakeOld` - " + "word " * 55 + "\n")
        self.commit_main()
        self.add_rows("- `FakeNew` - " + "word " * 56 + "\n")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.script.project_only()
        text = out.getvalue()
        self.assertIn("`FakeNew`", text)
        self.assertNotIn("`FakeOld`", text, "an entry the merge base has verbatim is left to the full run")
        self.assertIn(".squad/project.md: 8 words (+0 against the merge base)", text)
        self.assertRegex(text, r"docs/UNIT_TESTS.md \(\*Test doubles\*\): \d+ words \(\+59 against the merge base\)")
        self.assertEqual(len([w for w in self.warnings() if "Fake" in w]), 2, "the full run reports both")


if __name__ == "__main__":
    unittest.main()
