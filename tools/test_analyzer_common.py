"""Unit tests for core/.squad/tools/analyzer_common.py (lint pass and Sonar shell rules): run
`python3 -m unittest discover tools`."""
import importlib.util
import os
import stat
import subprocess
import sys
import tempfile
import types
import unittest

sys.dont_write_bytecode = True
TOOLS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "core", ".squad", "tools")


def load_script():
    sys.modules["squad_settings"] = types.SimpleNamespace(BASE_REF="main")
    sys.path.insert(0, TOOLS)
    spec = importlib.util.spec_from_file_location("analyzer_common", os.path.join(TOOLS, "analyzer_common.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


SCRIPT = """#!/bin/bash
set -euo pipefail

fail() {
  echo "::error::$1" >&2
  exit 1
}

arg_default() {
  sed -nE "s/^ARG ${1}=(.*)$/\\1/p" "$f"
}

absolute() {
  local path=$1
  printf '%s' "$path"
}

run_tool() {
  local input=$1 target=$2
  cat "$input" > "$target"
}

compose() { (cd "$dir" && docker compose "$@"); }

inspect() {
  docker inspect --format "$1" "$(container_id)"   # direct use: S7679
}

check() {
  if [[ -z "$2" ]]; then  # direct use: S7679
    return 1
  fi
  echo $3
}

if [ -n "$1" ]; then  # top level: S7688 but not S7679
  echo "$1"
fi
[[ -d "$dir" ]] || fail "missing"
test -f "$1" && grep -q "[ " "$1"
# a comment mentioning [ -f x ] and $1 inside f() { }
"""


class TestSonarShellRules(unittest.TestCase):
    def setUp(self):
        self.script = load_script()

    def test_findings_match_the_sonar_rules(self):
        findings = self.script.sonar_shell_findings("x.sh", SCRIPT)
        lines = SCRIPT.splitlines()
        want = {
            (lines.index('  docker inspect --format "$1" "$(container_id)"   # direct use: S7679') + 1, "S7679"),
            (lines.index('  if [[ -z "$2" ]]; then  # direct use: S7679') + 1, "S7679"),
            (lines.index("  echo $3") + 1, "S7679"),
            (lines.index('if [ -n "$1" ]; then  # top level: S7688 but not S7679') + 1, "S7688"),
        }
        got = {(int(f.split("(")[1].split(")")[0]), "S7679" if "S7679" in f else "S7688") for f in findings}
        self.assertEqual(got, want, "\n".join(findings))

    def test_positional_word_boundaries(self):
        cases = {'  docker inspect --format "$1" "$(cid)"': 1, "  docker inspect --format $1": 1,
                 '  local a="$1" b=$2': 0, '  echo "::error::$1" >&2': 0, '  sed "s/${1}=//"': 0, "  x=${1}": 0,
                 '  run "${1}"': 1, '  run "$@" "$*"': 0, '  [[ -z "$2" ]] || return': 1, '  echo "$10"': 0,
                 "  echo ${10}": 1, "  echo $1;": 1, "  echo $1": 1, '  if [ -f "$x" ]; then': 0, "  f $1 $2": 2}
        for line, want in cases.items():
            self.assertEqual(len(list(self.script.positional_words(line))), want, repr(line))

    def test_function_heads(self):
        for head in ("f() {", "function f {", "function f() {", "  my-func () {", "f(){"):
            self.assertIsNotNone(self.script.FUNCTION_HEAD.match(head), head)
        for line in ("echo f() {", "if [[ -n x ]]; then", "arr=( a b )", "x={a,b}"):
            self.assertIsNone(self.script.FUNCTION_HEAD.match(line), line)

    def test_single_bracket_detection(self):
        cases = {"if [ -f x ]; then": True, "[[ -f x ]]": False, '! [ -z "$x" ]': True, 'grep "[ " f': False,
                 "  [ -n x ] || exit": True, "a && [ -n x ]": True, "echo x[ ]": False}
        for line, want in cases.items():
            self.assertEqual(self.script.SINGLE_BRACKET.search(line) is not None, want, repr(line))

    def test_clean_script_has_no_finding(self):
        text = 'f() {\n  local a="$1" b=$2\n  echo "${a}:$b" "$@"\n}\nif [[ -f "$1" ]]; then echo ok; fi\n'
        self.assertEqual(self.script.sonar_shell_findings("x.sh", text), [])


class TestLinters(unittest.TestCase):
    def setUp(self):
        self.script = load_script()
        self.dir = tempfile.TemporaryDirectory()
        self.previous_path = os.environ["PATH"]
        os.environ["PATH"] = self.dir.name  # no real linter is visible to the tests

    def tearDown(self):
        os.environ["PATH"] = self.previous_path
        self.dir.cleanup()

    def fake_tool(self, name, exit_code):
        path = os.path.join(self.dir.name, name)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(f"#!/bin/sh\necho ran {name} \"$@\"\nexit {exit_code}\n")
        os.chmod(path, os.stat(path).st_mode | stat.S_IXUSR)

    def test_file_classes(self):
        self.assertTrue(self.script.is_shell("deploy/run.sh"))
        self.assertTrue(self.script.is_workflow(".github/workflows/ci.yml"))
        self.assertFalse(self.script.is_workflow(".github/dependabot.yml"))
        for path in ("Dockerfile", "deploy/backend/Dockerfile", "build/agent.Dockerfile", "Dockerfile.debug"):
            self.assertTrue(self.script.is_dockerfile(path), path)
        self.assertFalse(self.script.is_dockerfile("docs/Dockerfile.md"))

    def test_missing_linter_is_reported_not_failed(self):
        self.assertTrue(self.script.run_linter("shellcheck", "changed shell scripts", ["shellcheck", "--"], ["a.sh"]))
        self.assertTrue(self.script.run_linter("shellcheck", "changed shell scripts", ["shellcheck", "--"], []))

    def test_linter_result_decides(self):
        self.fake_tool("actionlint", 0)
        self.assertTrue(self.script.run_linter("actionlint", "changed workflows", ["actionlint"], ["ci.yml"]))
        self.fake_tool("hadolint", 1)
        self.assertFalse(self.script.run_linter("hadolint", "changed Dockerfiles", ["hadolint"], ["Dockerfile"]))

    def test_lint_only_is_the_one_flag_the_gates_accept(self):
        self.assertFalse(self.script.lint_only_requested([]))
        self.assertTrue(self.script.lint_only_requested(["--lint-only"]))
        for bad in (["--lint-only", "x"], ["x"], ["--lint-only=1"], ["--lint-only", "--lint-only"]):
            with self.assertRaises(SystemExit, msg=bad):
                self.script.lint_only_requested(bad)


class TestStoredNewline(unittest.TestCase):
    """`stored_newline`: a tool writes a file with the line ending Git stores the repository's text files with
    (Squad-Spec-Repository-Template#552)."""

    def setUp(self):
        self.script = load_script()
        self.dir = tempfile.TemporaryDirectory()
        self.cwd = os.getcwd()
        os.chdir(self.dir.name)

    def tearDown(self):
        os.chdir(self.cwd)
        self.dir.cleanup()

    def repository(self, newline, attributes=None):
        """A repository whose index holds two text files stored with `newline`."""
        subprocess.run(["git", "init", "-q"], check=True)
        subprocess.run(["git", "config", "core.autocrlf", "false"], check=True)
        for name in ("a.txt", "b.txt"):
            with open(name, "w", encoding="utf-8", newline="") as handle:
                handle.write(f"one{newline}two{newline}")
        if attributes is not None:
            with open(".gitattributes", "w", encoding="utf-8") as handle:
                handle.write(attributes)
        subprocess.run(["git", "add", "-A"], check=True)

    def test_a_file_git_stores_as_written_gets_the_ending_of_the_index(self):
        self.repository("\n", "*.cs text eol=crlf\n")
        self.assertEqual(self.script.stored_newline(".editorconfig", "root = true\r\n"), "\n",
                         "a CRLF working copy in a repository of LF files is written with LF")
        self.assertEqual(self.script.stored_newline(".editorconfig", ""), "\n", "a new file too")

    def test_a_repository_of_crlf_files_gets_crlf(self):
        self.repository("\r\n")
        self.assertEqual(self.script.stored_newline(".editorconfig", "root = true\n"), "\r\n",
                         "Git stores CRLF files byte for byte: a new one follows them")

    def test_a_file_git_normalizes_keeps_its_working_copy(self):
        self.repository("\n", "* text=auto eol=crlf\n")
        self.assertEqual(self.script.stored_newline(".editorconfig", "root = true\r\n"), "\r\n",
                         "text=auto stores LF whatever the working copy has")
        self.assertEqual(self.script.stored_newline(".editorconfig", "root = true\n"), "\n")

    def test_every_true_spelling_of_autocrlf_normalizes(self):
        # Release review of v2026.12.3: Git reads `yes`, `on` and `1` as true too.
        for value in ("true", "yes", "on", "1", "input"):
            with self.subTest(autocrlf=value):
                self.repository("\n")
                subprocess.run(["git", "config", "core.autocrlf", value], check=True)
                self.assertEqual(self.script.stored_newline(".editorconfig", "root = true\r\n"), "\r\n",
                                 "Git normalizes the file, so the working copy keeps its ending")

    def test_a_binary_attribute_stores_it_as_written(self):
        self.repository("\n", ".editorconfig -text\n")
        self.assertEqual(self.script.stored_newline(".editorconfig", "root = true\r\n"), "\n")

    def test_outside_a_repository_the_working_copy_decides(self):
        self.assertEqual(self.script.stored_newline(".editorconfig", "root = true\r\n"), "\r\n")
        self.assertEqual(self.script.stored_newline(".editorconfig", ""), "\n", "LF for an empty file")


if __name__ == "__main__":
    unittest.main()
