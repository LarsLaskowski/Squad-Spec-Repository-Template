"""Unit tests for the rule-file checks and Sonar rules of tools/template-check.py: run `python3 -m unittest discover tools`."""
import importlib.util
import os
import subprocess
import sys
import tempfile
import unittest
import unittest.mock

sys.dont_write_bytecode = True
SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "template-check.py")


def load_script():
    spec = importlib.util.spec_from_file_location("template_check", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class TestRuleFiles(unittest.TestCase):
    def setUp(self):
        self.script = load_script()
        self.dir = tempfile.TemporaryDirectory()
        os.makedirs(os.path.join(self.dir.name, ".squad"))
        with open(os.path.join(self.dir.name, ".squad", "routing.md"), "w", encoding="utf-8") as handle:
            handle.write("# Routing\n\nOne rule — in  two\tlines,\nwith  `code`.\n")

    def tearDown(self):
        self.dir.cleanup()

    def test_words_are_counted_like_wc(self):
        self.assertEqual(self.script.word_count(os.path.join(self.dir.name, ".squad", "routing.md")), 10)

    def test_a_listed_file_that_is_missing_fails(self):
        errors = []
        self.script.check_rule_files(errors, base=self.dir.name, files=[".squad/routing.md", ".squad/team.md"])
        self.assertEqual(len(errors), 1)
        self.assertIn("core/.squad/team.md", errors[0])

    def test_the_listed_core_files_exist(self):
        errors = []
        self.script.check_rule_files(errors)
        self.assertEqual(errors, [])

    def test_growth_is_information_until_the_consolidation_threshold(self):
        old = {"a.md": "one two three four", "b.md": "x"}
        new = {"a.md": "one two three four five six", "b.md": "x"}
        info, warnings = self.script.rule_growth(old, new, baseline=7)
        self.assertIn("INFO core/a.md: 4 -> 6 words (+2)", info)
        self.assertFalse(any("b.md" in line for line in info), "an unchanged file is not listed")
        self.assertEqual(warnings, [], "7 words against a baseline of 7 is no growth")
        _, warnings = self.script.rule_growth(old, new, baseline=6)
        self.assertEqual(len(warnings), 1, "7 words are 16.7% over a baseline of 6")
        _, warnings = self.script.rule_growth(old, {"a.md": "w " * 20}, baseline=10)
        self.assertTrue(warnings and "consolidation" in warnings[0], warnings)

    def test_a_removed_sentence_is_named_and_a_moved_one_is_not(self):
        old = {"a.md": "# A\n\nThe Dev writes the documentation after the code. The Lead keeps the records and the plans.\n",
               "b.md": "Short line.\n"}
        new = {"a.md": "# A\n\nThe Lead keeps the records and the plans.\n",
               "b.md": "Short line.\nThe  Dev writes the\ndocumentation after the code.\n"}
        self.assertEqual(self.script.removed_sentences(old, new), [])
        new["b.md"] = "Short line.\n"
        removed = self.script.removed_sentences(old, new)
        self.assertEqual(removed, [("a.md", "The Dev writes the documentation after the code.", None)])

    def test_a_reworded_sentence_is_information_naming_the_dropped_words(self):
        old = {"a.md": "The Dev writes the documentation after the code is green and the gate passes.\n"}
        new = {"a.md": "The Dev writes the documentation after the code is green and the coverage gate passes.\n"}
        (rel, sentence, rewording), = self.script.removed_sentences(old, new)
        self.assertIsNotNone(rewording, "one word changed is a rewording")
        self.assertEqual(self.script.dropped_words(sentence, rewording), [], "a word was only added")
        new = {"a.md": "The Dev writes the documentation after the code is green and the review passes.\n"}
        (_, sentence, rewording), = self.script.removed_sentences(old, new)
        self.assertEqual(self.script.dropped_words(sentence, rewording), ["gate"])
        warnings, info = [], []
        self.script.check_rule_changes(warnings, info, old=old, new=new)
        self.assertFalse(any("sentence removed" in w for w in warnings), warnings)
        self.assertTrue(any("reworded" in line and "gate" in line for line in info), info)

    def test_blocks_split_headings_list_items_and_table_rows(self):
        text = ("---\nname: x\ndescription: front matter is left out entirely here\n---\n# A heading\n"
                "First sentence of a wrapped\nparagraph goes on here. Second one of the same paragraph here.\n"
                "- a list item that is long enough to count\n1. a numbered item that is long enough to count\n"
                "| a | table | row | with | enough | cells |\n| - | - | - | - | - | - |\n")
        found = self.script.sentences(text)
        self.assertIn("First sentence of a wrapped paragraph goes on here.", found)
        self.assertIn("- a list item that is long enough to count", found)
        self.assertFalse(any("front matter" in s for s in found))
        self.assertFalse(any(set(s) <= set("|- ") for s in found), "a separator row is no sentence")

    def test_base_texts_come_from_the_merge_base_and_name_new_files(self):
        root = self.dir.name
        def git(*args):
            subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", *args],
                           cwd=root, check=True, capture_output=True)
        os.makedirs(os.path.join(root, "core", ".squad"))
        with open(os.path.join(root, "core", ".squad", "routing.md"), "w", encoding="utf-8") as handle:
            handle.write("old rule text\n")
        git("init", "-q", "-b", "main")
        git("add", ".")
        git("commit", "-q", "-m", "base")
        git("update-ref", "refs/remotes/origin/main", "HEAD")
        texts = self.script.base_rule_texts(files=[".squad/routing.md", ".squad/new.md"], root=root)
        self.assertEqual(texts[".squad/routing.md"], "old rule text\n")
        self.assertIsNone(texts[".squad/new.md"], "a file new since the base has no base text")
        git("update-ref", "-d", "refs/remotes/origin/main")
        self.assertIsNone(self.script.base_rule_texts(files=[".squad/routing.md"], root=root), "no origin/main")

    def test_without_a_base_nothing_is_compared(self):
        warnings, info = [], []
        with unittest.mock.patch.object(self.script, "base_rule_texts", return_value=None):
            self.script.check_rule_changes(warnings, info)
        self.assertEqual(warnings, [])
        self.assertIn("no merge base", info[0])


class TestWorkflowHardening(unittest.TestCase):
    def setUp(self):
        self.script = load_script()

    CHECKOUT = "actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1"

    def test_a_checkout_that_keeps_its_credentials_is_reported(self):
        parsed = {"jobs": {"build": {"steps": [{"uses": self.CHECKOUT, "with": {"fetch-depth": 0}}]}}}
        problems = self.script.workflow_hardening("ci.yml", parsed)
        self.assertEqual(problems, ["ci.yml: the checkout of job build lacks `persist-credentials: false`"])

    def test_a_codeql_workflow_without_empty_workflow_permissions_is_reported(self):
        steps = [{"uses": self.CHECKOUT, "with": {"persist-credentials": False}}]
        problems = self.script.workflow_hardening("codeql.yml", {"jobs": {"analyze": {"steps": steps}}})
        self.assertEqual(problems, ["codeql.yml: no workflow-level `permissions: {}`"])

    def test_a_write_permission_at_workflow_level_is_reported(self):
        # #414: githubactions:S8233 failed the quality gate of a refresh that touched ci.yml.
        for granted in ({"contents": "read", "checks": "write"}, "write-all"):
            with self.subTest(granted=granted):
                problems = self.script.workflow_hardening("ci.yml", {"permissions": granted, "jobs": {}})
                self.assertEqual(len(problems), 1, problems)
                self.assertIn("githubactions:S8233", problems[0])
        job = {"permissions": {"checks": "write"}, "steps": []}
        self.assertEqual(self.script.workflow_hardening("ci.yml", {"permissions": {"contents": "read"},
                                                                   "jobs": {"build": job}}), [])

    def test_a_hardened_workflow_passes(self):
        steps = [{"uses": self.CHECKOUT, "with": {"persist-credentials": False}}, {"run": "make"}]
        self.assertEqual(self.script.workflow_hardening("codeql.yml", {"permissions": {},
                                                                       "jobs": {"analyze": {"steps": steps}}}), [])

    def test_the_seeded_workflows_are_hardened(self):
        errors = []
        self.script.check_seed_workflows(errors)
        self.assertEqual(errors, [])


class TestRepeatedRules(unittest.TestCase):
    RULE = " ".join(f"word{i}" for i in range(25))

    def setUp(self):
        self.script = load_script()
        self.dir = tempfile.TemporaryDirectory()
        self.files = ["a.md", "b.md"]

    def tearDown(self):
        self.dir.cleanup()

    def write(self, name, text):
        with open(os.path.join(self.dir.name, name), "w", encoding="utf-8") as handle:
            handle.write(text)

    def check(self):
        warnings = []
        self.script.check_repeated_rules(warnings, base=self.dir.name, files=self.files)
        return warnings

    def test_a_long_shared_run_is_a_warning_naming_both_files_and_its_length(self):
        self.write("a.md", "# A\n\nFirst. " + self.RULE + "\n")
        self.write("b.md", "# B\n\n" + self.RULE.upper() + " Other.\n")
        warnings = self.check()
        self.assertEqual(len(warnings), 1)
        self.assertTrue(warnings[0].startswith("WARNING"))
        self.assertIn("core/a.md and core/b.md share 25 words", warnings[0])

    def test_a_short_shared_run_passes(self):
        self.write("a.md", "one two three four five six seven eight nine ten\n")
        self.write("b.md", "one two three four five six seven eight nine ten\n")
        self.assertEqual(self.check(), [])

    def test_front_matter_is_ignored(self):
        self.write("a.md", "---\ndescription: " + self.RULE + "\n---\nText a.\n")
        self.write("b.md", "---\ndescription: " + self.RULE + "\n---\nText b.\n")
        self.assertEqual(self.check(), [])

    def test_a_rule_repeated_inside_one_file_is_not_reported(self):
        self.write("a.md", self.RULE + "\n\n" + self.RULE + "\n")
        self.write("b.md", "Nothing shared.\n")
        self.assertEqual(self.check(), [])

    def test_the_core_files_state_each_rule_once(self):
        warnings = []
        self.script.check_repeated_rules(warnings)
        self.assertEqual(warnings, [])


class TestSonarRules(unittest.TestCase):
    def setUp(self):
        self.script = load_script()

    def rules(self, source, path="tool.py"):
        return [rule for _, rule, _ in self.script.sonar_findings(path, source)]

    def test_a_parameter_that_is_only_augmented_is_reported(self):
        source = ("def collect(errors, paths):\n    for path in paths:\n        errors += [path]\n\n\n"
                  "def kept(errors, more):\n    errors.append(1)\n    errors += more\n\n\n"
                  "def local():\n    total = 0\n    total += 1\n    return total\n")
        found = [(line, rule) for line, rule, _ in self.script.sonar_findings("x.py", source) if rule == "python:S1481"]
        self.assertEqual(found, [(3, "python:S1481")], "only a parameter that is never read")

    def test_a_nested_conditional_expression_is_reported(self):
        self.assertEqual(self.rules("x = a if b else (c if d else e)\n"), ["python:S3358"])

    def test_a_nested_conditional_in_a_comprehension_passes(self):
        self.assertEqual(self.rules("x = [a if b else (c if d else e) for a in f]\n"), [])

    def test_a_literal_three_times_is_reported(self):
        self.assertEqual(self.rules("a = 'spec.md'\nb = 'spec.md'\nc = 'spec.md'\n"), ["python:S1192"])

    def test_literals_sonar_leaves_out_pass(self):
        source = ('"""spec.md"""\n' * 3 + "a = b = c = None\n" + "".join(f"x{i} = 'plain_word'\n" for i in range(3))
                  + "".join(f"y{i} = f'{{z}} spec.md'\n" for i in range(3)) + "w = 'spec.md', 'spec.md'\n")
        self.assertEqual(self.rules(source), [])

    def test_duplicated_literals_in_a_test_file_pass(self):
        self.assertEqual(self.rules("a = 'spec.md'\nb = 'spec.md'\nc = 'spec.md'\n", "test_tool.py"), [])

    def test_anchored_alternatives_without_a_group_are_reported(self):
        self.assertEqual(self.rules("import re\nX = re.compile(r'^[`*_]+|[`*_]+$')\n"), ["python:S5850"])

    def test_grouped_or_fully_anchored_alternatives_pass(self):
        for pattern in (r"(?:^a)|(?:b$)", r"^(?:a|b)$", r"^a$|^b$", r"[|^]a|b", r"\\^a|b"):
            self.assertNotIn("python:S5850", self.rules(f"import re\nX = re.compile(r'{pattern}')\n"), pattern)

    def test_anchored_alternatives_in_a_lookahead_are_reported(self):
        self.assertEqual(self.rules("import re\nX = re.compile(r'a(?=^b|\\Z)')\n"), ["python:S5850"])

    def test_a_reluctant_quantifier_followed_by_zero_width_assertions_is_reported(self):
        for pattern in (r"a(?P<b>.*?)(?=c)", r"a.*?", r"a(.+?)\Z", r"a{2,5}?(?!b)"):
            self.assertEqual(self.rules(f"import re\nX = re.compile(r'{pattern}')\n"), ["python:S6019"], pattern)

    def test_reluctant_quantifiers_that_have_to_match_on_pass(self):
        for pattern in (r"a.*?b", r"(.*?)b", r"[*?]", r"\*?a", r"(?:a)?b", r"(?P<a>x)(?=y)"):
            self.assertEqual(self.rules(f"import re\nX = re.compile(r'{pattern}')\n"), [], pattern)

    def test_a_regex_more_complex_than_20_is_reported(self):
        complex_ids = r"^[\s*-]*(?:\**AC\d+(?:[-\u2013]\d+(?!\d))?\**[\s,.\u2013\u2014-]*)+:?\s*"
        findings = self.script.sonar_findings("tool.py", f"import re\nX = re.compile(r'{complex_ids}')\n")
        self.assertEqual(findings, [(2, "python:S5843", "regex complexity 23, over 20")], "Sonar counted 23")
        nested = r"(?:a(?:b(?:c+)+)+|d|e)\1(?=f*)"
        self.assertEqual(self.script.regex_complexity(self.script.regex_tree(nested)[0]), 15,
                         "| 1+1, quantifiers 2+3+4, the backreference 1, the lookaround 1 and its quantifier 2")

    def test_simpler_or_split_regexes_pass_the_complexity_limit(self):
        for pattern in (r"^[\s*-]*(?:\**AC\d+\**[\s,.\u2013\u2014\d-]*)+:?\s*", r"[(*+?|]{3}(?i:x)\(\d\)"):
            self.assertNotIn("python:S5843", self.rules(f"import re\nX = re.compile(r'{pattern}')\n"), pattern)
        split = "import re\nX = re.compile(r'^[\\s*-]*(?:\\**AC\\d+(?:[-\\u2013]\\d+(?!\\d))?'\n" \
            "                r'\\**[\\s,.\\u2013\\u2014-]*)+:?\\s*')\n"
        self.assertEqual(self.rules(split), [], "Sonar reports no regex spread over adjacent literals")

    def test_a_comma_in_the_explanation_of_a_noqa_comment_is_reported(self):
        for comment in ("# noqa: BLE001  (missing, or broken; the default)", "# noqa: BLE001 - a, b",
                        "# noqa: E402, E731  (a, b)"):
            source = f"try:\n    pass\nexcept Exception:  {comment}\n    pass\n"
            self.assertEqual(self.rules(source), ["python:S7632"], comment)

    def test_noqa_comments_without_a_comma_in_the_explanation_pass(self):
        for comment in ("# noqa: BLE001  (missing or broken: the default)", "# noqa: S310  # nosec B310",
                        "# noqa: E402, E731", "# noqa: BLE001  # a, b", "# see, the docs"):
            self.assertEqual(self.rules(f"x = 1  {comment}\n"), [], comment)

    def test_an_unanchored_leading_repetition_followed_by_more_is_reported(self):
        for call in (r"re.search(r'\d+$', t)", r"re.findall(r'\d+x', t)", r"re.search(r'(?<!\w)\d+\.', t)",
                     r"re.sub(r'\s+$', '', t)", r"re.findall(r'(\d+)x', t)", r"re.findall(r'(?:ab)+x', t)",
                     r"re.findall(r'\d{2,}x', t)", r"re.findall(r'\d*+x', t)", r"re.search(r'[^,]+,', t)",
                     r"re.sub(rb'[ \t]+(\r?)$', rb'\1', t)"):
            self.assertEqual(self.rules(f"import re\nX = {call}\n"), ["python:S8786"], call)

    def test_a_compiled_regex_searched_and_fullmatched_is_anchored_at_its_end(self):
        for pattern in (r"(?<![\w.])\d++(?:_\d++)*+(?:\.\d++)*+", r"(?<!\w)\d+", r"\d+"):
            source = f"import re\nX = re.compile(r'{pattern}')\nX.findall(t)\nX.fullmatch(t)\n"
            self.assertEqual(self.rules(source), ["python:S8786"], pattern)

    def test_anchored_bounded_or_single_character_starts_pass(self):
        for call in (r"re.match(r'\d+x', t)", r"re.fullmatch(r'\d+x', t)", r"re.search(r'^\d+x', t)",
                     r"re.search(r'\b\d+x', t)", r"re.findall(r'\d{2,5}x', t)", r"re.findall(r'x\d+y', t)",
                     r"re.sub(r'\s+', ' ', t)", r"re.split(r',\s*', t)", r"re.findall(r'\d+(?:_\d+)*', t)",
                     r"re.findall(r'(?<![\w.])(?:\d{1,3}(?:,\d{3})+(?!\d)|\d+(?:\.\d+)*)', t)",
                     r"re.findall(r'(', t)"):
            self.assertEqual(self.rules(f"import re\nX = {call}\n"), [], call)
        for uses in ("X.fullmatch(t)\n", "X.findall(t)\n", ""):
            source = f"import re\nX = re.compile(r'(?<![\\w.])\\d+')\n{uses}"
            self.assertEqual(self.rules(source), [], uses)
        both = "import re\nX = re.compile(r'(?<![\\w.])\\d[\\d_.]*')\nX.findall(t)\nX.fullmatch(t)\n"
        self.assertEqual(self.rules(both), [])

    def test_adjacent_repetitions_that_share_a_character_are_reported(self):
        # Measured with SonarSource's analyzer (tools/sonar-local.py): each of these is python:S8786.
        for pattern in (r"x\d+\S* \[", r"x[a-z]+\w*y", r"x\d+\d*y", r"x\d*\d+y", r"x([a-z]+)\w+y",
                        r"x(?P<id>[A-Za-z]+\d+)[^\"]*\"", r"x\s*.*?y", r"x\d*?\d+y", r"x\d+?\S*y", r"x\d+\S*+y",
                        r"x\d+.*y", r"x(?>\d+)\S*y", r"x[ \t]*\\?\|?[ \t]*N", r"\{([^{}]*,[^{}]*)\}"):
            self.assertEqual(self.rules(f"import re\nX = re.compile(r'{pattern}')\nX.search(t)\n"), ["python:S8786"],
                             pattern)

    def test_adjacent_repetitions_without_a_common_character_or_a_possessive_first_pass(self):
        for pattern in (r"x\d+[a-z]*y", r"x[a-z]+[^a-z]*y", r"x\d+(?::[^\"]*)?\"", r"x[a-z]+\d+y", r"x\d+\.\d+",
                        r"x\d+\S*", r"x\w+ \w+y", r"x\d++\S*y", r"x(.+):(\d+)y", r"^\s*\[(.*)\]\s*$", r"x\s*\"[^\"]*\"\s*,\s*\"",
                        r"x[ \t]*(?:\\?\|[ \t]*)?N"):
            self.assertEqual(self.rules(f"import re\nX = re.compile(r'{pattern}')\nX.search(t)\n"), [], pattern)
        self.assertEqual(self.rules("import re\nX = re.sub(r'x\\d+\\S* y', '', t)\n", path="test_tool.py"), [],
                         "Sonar does not report it in a test file")

    def test_a_character_class_that_names_a_character_twice_is_reported(self):
        # `[aab]` is reported by Sonar too, but Python's parser folds a repeated literal before the check sees it.
        for call in (r"re.compile(r'[A-Za-z]+', re.IGNORECASE)", r"re.compile(r'[0-9\d]')",
                     r"re.compile(r'(?i)[A-Za-z]')", r"re.compile(r'[\w_]')", r"re.compile(r'[a-fA-F0-9]', re.I)",
                     r"re.compile(r'[\s ]')", r"re.search(r'x[A-Za-z]', t, flags=re.M | re.I)"):
            self.assertEqual(self.rules(f"import re\nX = {call}\n"), ["python:S5869"], call)

    def test_a_character_class_without_a_duplicate_passes(self):
        for call in (r"re.compile(r'[a-zA-Z0-9]+')", r"re.compile(r'[A-Z]+', re.IGNORECASE)", r"re.compile(r'[^\]\\]')",
                     r"re.compile(r'[-\w.]')", r"re.compile(r'[^a]', re.I)"):
            self.assertEqual(self.rules(f"import re\nX = {call}\n"), [], call)

    def test_a_module_attribute_patched_by_hand_in_a_test_is_reported(self):
        # Measured on #347: Sonar reports these assignments in a test function, not in a helper.
        source = ("import sys\nimport importlib.util\ntool = importlib.util.module_from_spec(spec)\n\n\n"
                  "def test_run():\n    original = tool.run\n    tool.run = fake\n    try:\n        pass\n"
                  "    finally:\n        tool.run, tool.build = original, original\n")
        self.assertEqual(self.rules(source, path="test_tool.py"), ["python:S8997"] * 3)
        for body in ("def helper():\n    tool.run = fake\n", "def test_stdin():\n    sys.stdin = fake\n",
                     "def test_local():\n    module = load()\n    module.run = fake\n",
                     "def test_self(self):\n    self.run = fake\n"):
            source = f"import sys\ntool = load()\n\n\n{body}"
            self.assertEqual(self.rules(source, path="test_tool.py"), [], body)
        self.assertEqual(self.rules("tool = load()\n\n\ndef test_run():\n    tool.run = fake\n", path="tool.py"), [],
                         "only test files")

    def test_several_spaces_in_a_regex_are_reported(self):
        self.assertEqual(self.rules("import re\nX = re.compile(r'^  ([a-z]+):')\n"), ["python:S6326"])

    def test_a_needless_non_capturing_group_is_reported(self):
        for pattern in (r"\bFIX\b|(?i:\bfix now\b)", r"a(?:bc)d", r"(?:x)"):
            self.assertEqual(self.rules(f"import re\nX = re.compile(r'{pattern}')\n"), ["python:S6395"], pattern)
        for pattern in (r"a(?:b|c)d", r"(?:ab)+", r"(?:ab){2}", r"[(?:x)]", r"\(?:x\)", r"(ab)", r"(?P<n>ab)",
                        r"(?=ab)", r"(?:a(?:b|c))?"):
            self.assertEqual(self.rules(f"import re\nX = re.compile(r'{pattern}')\n"), [], pattern)

    def test_single_spaces_quantifiers_and_classes_pass(self):
        for pattern in (r"^ {2}([a-z]+):", r"a b", r"[ ]{2}", r"[  ]x"):
            self.assertEqual(self.rules(f"import re\nX = re.compile(r'{pattern}')\n"), [], pattern)

    def test_a_not_of_a_comparison_is_reported(self):
        for expression in ("not a <= b", "not a == b", "not a is b", "not (a > b)"):
            self.assertEqual(self.rules(f"x = {expression}\n"), ["python:S1940"], expression)
        for expression in ("not a", "not a < b < c", "not f(a <= b)", "a - b"):
            self.assertEqual(self.rules(f"x = {expression}\n"), [], expression)

    def test_an_assert_raises_block_with_several_calls_is_reported(self):
        # Squad-Spec-Repository-Template#523: `tool.main([...], fetch=FakeGitHub())` inside assertRaises.
        flagged = "with self.assertRaises(SystemExit), redirect(x):\n    main(['a'], fetch=Fake())\n"
        self.assertEqual(self.rules(flagged, "test_tool.py"), ["python:S5778"])
        for source in ("fake = Fake()\nwith self.assertRaises(SystemExit):\n    main(['a'], fetch=fake)\n",
                       "with self.assertRaisesRegex(ValueError, 'x'):\n    parse(text)\n",
                       "with open(a) as f, g(b):\n    f.read()\n    g(c)\n"):
            self.assertEqual(self.rules(source, "test_tool.py"), [], source)

    def test_an_assertion_with_a_more_specific_one_is_reported(self):
        for call in ("self.assertTrue(a == b)", "self.assertFalse(a in b)", "self.assertTrue(a < b)",
                     "self.assertTrue(isinstance(a, int))", "self.assertEqual(a, None)", "self.assertIsNot(None, a)",
                     "self.assertEqual(a, round(b, 2))", 'self.assertEqual(a.new, None, "message")',
                     "self.assertEqual(a[3], False)", "self.assertIs(True, a)"):
            self.assertEqual(self.rules(f"{call}\n", "test_tool.py"), ["python:S5906"], call)

    def test_specific_assertions_pass(self):
        for call in ("self.assertTrue(a)", "self.assertFalse(a < b)", "self.assertTrue(a == b == c)",
                     "self.assertEqual(a, b)", "self.assertIsNone(a)", "self.assertIn(a, b)", "self.assertEqual(a, 0)",
                     "self.assertTrue(f(a == b))", "assertTrue(a == b)"):
            self.assertEqual(self.rules(f"{call}\n", "test_tool.py"), [], call)

    def test_a_function_that_always_returns_the_same_value_is_reported(self):
        self.assertEqual(self.rules("def f(a):\n    if a:\n        return 0\n    return 0\n"), ["python:S3516"])

    def test_varying_returns_nested_functions_and_none_pass(self):
        sources = ("def f(a):\n    if a:\n        return 0\n    return 1\n",
                   "def f(a):\n    if a:\n        return 0\n    return a\n",
                   "def f(a):\n    if a:\n        return None\n    return None\n",
                   "def f(a):\n    if a:\n        return 'x'\n    return None\n",
                   "def f():\n    def g():\n        return 0\n    return 0\n")
        for source in sources:
            self.assertEqual(self.rules(source), [], source)

    def test_a_mock_lambda_that_ignores_its_arguments_is_reported(self):
        source = ("import unittest.mock as mock\nmock.patch.object(m, 'f', lambda path, stop=None: [1])\n"
                  "mock.patch('m.f', lambda: 1)\nmock.patch.object(m, 'g', lambda path: d[path])\n"
                  "mock.patch.object(m, 'h', return_value=[1])\n")
        self.assertEqual(self.rules(source, "test_tool.py"), ["python:S9081", "python:S9081"])

    def test_the_checked_files_hold_the_distributed_tools_and_the_templates_own(self):
        names = {os.path.relpath(path, self.script.ROOT) for path in self.script.checked_python_files()}
        self.assertIn(os.path.join("tools", "template-check.py"), names)
        self.assertIn(os.path.join("core", ".squad", "tools", "scope-check.py"), names)

    def test_the_checked_tools_pass(self):
        errors = []
        self.script.check_sonar_rules(errors)
        self.assertEqual(errors, [])


class TestSonarSources(unittest.TestCase):
    def setUp(self):
        self.script = load_script()

    def test_a_file_below_a_hidden_directory_of_a_source_is_not_analysed(self):
        self.assertFalse(self.script.sonar_analyses("core/.squad/tools/gate-stamp.py", ["tools", "core"]))

    def test_a_file_in_a_listed_directory_is_analysed(self):
        for relpath in ("core/.squad/tools/gate-stamp.py", "tools/release.py", "tools/sub/x.py"):
            self.assertTrue(self.script.sonar_analyses(relpath, ["tools", "core/.squad/tools"]), relpath)

    def test_a_prefix_of_a_directory_name_is_no_source_of_it(self):
        self.assertFalse(self.script.sonar_analyses("toolsets/x.py", ["tools"]))

    def test_the_sources_are_read_across_continuation_lines(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "sonar-project.properties")
            with open(path, "w", encoding="utf-8") as handle:
                handle.write("sonar.projectKey=x\nsonar.sources=tools,\\\n  core/.squad/tools/ ,\\\n  multi\nsonar.tests=tools\n")
            self.assertEqual(self.script.sonar_sources(path), ["tools", "core/.squad/tools", "multi"])

    def test_a_missing_properties_file_lists_no_source(self):
        self.assertEqual(self.script.sonar_sources(os.path.join("no", "such", "file")), [])

    def test_the_repository_analyses_every_checked_tool(self):
        errors = []
        self.script.check_sonar_sources(errors)
        self.assertEqual(errors, [])



class TestWordsPerLaunch(unittest.TestCase):
    def setUp(self):
        self.script = load_script()

    def test_read_first_names_files_and_their_sections(self):
        charter = ("---\nname: x\n---\n\nRead first: `.squad/team.md` (*Shared rules*), the *Code style* and *Architecture*\n"
                   "sections of `AGENTS.md`, `.squad/stack.md` (commands, *Writing\ntests*) and the plan.\n\nMore.\n")
        self.assertEqual(self.script.read_first(charter), [(".squad/team.md", ["Shared rules"]),
                                                           ("AGENTS.md", ["Code style", "Architecture"]),
                                                           (".squad/stack.md", ["Writing tests"])])

    def test_a_section_runs_to_the_next_heading_of_its_level(self):
        text = "# T\n\n## A one\n\nx y\n\n### Sub\n\nz\n\n## B\n\nw\n"
        self.assertEqual(self.script.section_text(text, "A"), "## A one\n\nx y\n\n### Sub\n\nz\n")
        self.assertEqual(self.script.read_words(text, ["B"]), 3)
        self.assertEqual(self.script.read_words(text, ["Missing"]), len(text.split()), "unknown names count it all")

    def test_every_role_and_both_orchestrators_are_reported(self):
        lines = self.script.words_per_launch()
        for name in ("squad-lead", "squad-tester", "orchestrator (squad-issue)", "orchestrator (squad-spec)"):
            self.assertTrue(any(line.startswith(f"INFO   {name}: ") for line in lines), name)
        tester = next(line for line in lines if line.startswith("INFO   squad-tester: "))
        self.assertIn(".squad/team.md (Shared rules)", tester)
        self.assertIn("seeded", tester, "stack.md and UNIT_TESTS.md come from the seeds")


class TestConsumersAndChangelog(unittest.TestCase):
    def setUp(self):
        self.script = load_script()
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)

    def write(self, rel, text):
        path = os.path.join(self.dir.name, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(text)
        return path

    def test_the_repository_consumers_pass_and_bad_entries_fail(self):
        errors = []
        self.script.check_consumers(errors, ["dotnet", "go", "node", "typescript"])
        self.assertEqual(errors, [])
        path = self.write("consumers.json", '{"consumers": [{"repository": "o/a", "profiles": ["cobol"], "sonar": null, '
                                            '"status": "active"}, {"repository": "o/a", "profiles": ["go"], "sonar": "a b", '
                                            '"status": "gone"}, {"repository": "noslash"}]}')
        self.script.check_consumers(errors, ["go"], path)
        for finding in ("o/a needs 'profiles'", "o/a is listed twice", "invalid 'sonar'", "needs 'status'",
                        "without a valid 'repository'"):
            self.assertTrue(any(finding in error for error in errors), finding)

    def git(self, *args):
        subprocess.run(["git", "-C", self.dir.name, "-c", "user.name=t", "-c", "user.email=t@t", "-c",
                        "commit.gpgsign=false", *args], check=True, capture_output=True)

    def test_a_change_that_reaches_the_targets_needs_a_changelog_line(self):
        self.git("init", "-q")
        self.write("CHANGELOG.md", "# Changelog\n\n## Unreleased\n\n- [Core] Earlier (#1)\n")
        self.write("core/a.md", "a\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "base")
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")
        errors, info = [], []
        self.write("docs/x.md", "x\n")
        self.script.check_changelog(errors, info, root=self.dir.name)
        self.assertEqual(errors, [], "a change that no target receives needs no line")
        self.write("core/a.md", "b\n")
        self.script.check_changelog(errors, info, root=self.dir.name)
        self.assertEqual(len(errors), 1)
        self.assertIn("core/a.md", errors[0])
        errors.clear()
        self.write("CHANGELOG.md", "# Changelog\n\n## Unreleased\n\n- [Core] Earlier (#1)\n- [Core] This one (#2)\n")
        self.script.check_changelog(errors, info, root=self.dir.name)
        self.assertEqual(errors, [])

    def test_a_line_may_go_into_the_newest_release_while_it_has_no_tag(self):
        # v2026.11.16: the release pull request was merged, the release not created yet, and fixes went into it.
        self.git("init", "-q")
        release = "# Changelog\n\n## Unreleased\n\n## v2026.11.16 — 2026-11-29\n\n- [Core] Earlier (#1)\n"
        self.write("CHANGELOG.md", release)
        self.write("core/a.md", "a\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "base")
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")
        self.write("core/a.md", "b\n")
        self.write("CHANGELOG.md", release + "- [Core] This one (#2)\n")
        errors, info = [], []
        self.script.check_changelog(errors, info, root=self.dir.name)
        self.assertEqual(errors, [], "the untagged release still takes lines")
        self.git("tag", "v2026.11.16")
        self.script.check_changelog(errors, info, root=self.dir.name)
        self.assertEqual(len(errors), 1, "a tagged release takes no more lines")
        self.assertIn("adds no line", errors[0])

    def test_without_a_merge_base_the_entry_is_not_checked(self):
        self.write("CHANGELOG.md", "# Changelog\n\n## Unreleased\n")
        errors, info = [], []
        self.script.check_changelog(errors, info, root=self.dir.name)
        self.assertEqual(errors, [])
        self.assertIn("not checked", info[0])


if __name__ == "__main__":
    unittest.main()
