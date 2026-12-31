# Changelog

What each release of the template brings to the repositories that use it (`consumers.json`). Every pull request that
changes what a target receives adds a line under *Unreleased*; a release turns those lines into a version section and
is tagged (`AGENTS.md`, *Releases*). Changes before the first release are in the history of `main`.

## Unreleased

## v2026.12.6 — 2026-12-31

- [Core] `squad-next.py` counts a verbatim fix that names a record or a log level, keeps no Dev item open that was applied verbatim, and reopens no answered `fix now` note on a delta approval (#644)
- [Core] `plan-check.py --matrix` merges every row of a criterion, reads no quoted or non-identifier value as a test name, and prints the size of each area document the plan names (#617, #620, #599, #626, #637)
- [Core] `gate-stamp.py` refuses a `--project` value whose test project does not exist and passes a *Format check* that was red before the change, naming the files (#627, #641)
- [Core] `squad-log.py` refuses only the manual-test step itself for another member, and names the opening message of an extra round (#615, #631, #633)
- [Core] `squad-next.py` keeps an ordered fix open until each owner has its row, launches the Code Officer for an ordered fix, reads a `;` inside parentheses and a `Deferred:` sentence right, and counts no order of new work as covered by a verbatim row (#601, #602, #610, #621, #629, #631, #636)
- [Core] A minor objection marked `changes AC<n>` goes to the Lead; verbatim `fix now` notes of the plan review are applied without a Lead revision, and a delta approval with notes of its own is revised once more (#600, #614, #618, #619, #622, #632)
- [Core] `squad-next.py` names the Tester's tasks that precede the Dev's, the open Orchestrator rows of `tasks.md`, the *Image build check* when the diff changes a build input, `--launch squad-tester fix`, and `result.md` on tiers docs and patch (#621, #624, #625, #630, #632)
- [Core] Only the Product Manager creates releases: no agent creates or pushes a `v*` tag or a GitHub release (#607)
- [Core] A failed job in code the diff does not touch is re-run once; a build behind the session proxy gets its CA as a build secret; the orchestrator owns only the measurements the plan names and logs them (#609, #611, #616, #619)
- [Core] Members work in a scratch directory of their own per launch; of two verbatim fixes of one sentence the one restating the plan applies; a note about the plan's own text or its verification script has an owner; a test-side defect with an unchanged expectation goes to the Tester (#613, #614, #616, #622, #623, #634, #640)
- [Core] The Lead, Tester, Reviewer, Devil's Advocate and Security charters take the lessons on accepted points and log text, asynchronous paths, conditional approvals, expected literals, load runs, unopened links and verdict counts (#612, #628, #631, #635, #636, #637, #638)
- [Profile] The dotnet seed lists S3453 for a skeleton and names how the image build gets the proxy CA; its settings list the image build inputs (#609, #621, #639)
- [Seed] Seeded files changed; existing targets keep their own copy, so the refresh carries these changes over by hand: `profiles/dotnet/seed/.squad/stack.md`, `profiles/dotnet/seed/.squad/tools/squad_settings.py`

## v2026.12.5 — 2026-12-23

- [Core] `squad-next.py` asks for an orchestrator fix the Lead ordered when a verbatim row fixed another finding of
  the round (#583)
- [Core] `squad-log.py` and `gate-stamp.py` take `--next` and print the following step with the row, and the commands
  `squad-next.py` prints carry it, so the orchestrator spends one call per row instead of two (#579)
- [Core] A launch is timed from its task, not from an older record of its transcript, and `squad-log.py --one-launch`
  logs the rounds of an agent that was sent no further task as one launch (#573, #586, #589, #594)
- [Core] `gate-stamp.py` restores only for the messages of a missing restore, no longer for the word "restore" (#580)
- [Core] `plan-check.py --matrix` counts a criterion id only in lines the branch adds when the tests the plan names are
  missing (#591)
- [Core] `squad-next.py` puts an ordered fix round before a new stamp, asks no fix row for items the orchestrator
  already applied verbatim, logs a stand-in's manual test under the orchestrator, accepts `Name{T}.ext` for a planned
  file, names the Lead for a record correction, and `squad-log.py` no longer warns about a step-11 review (#583,
  #586, #587, #588, #589, #590)
- [Core] A maintainer's issue that asks for a vendor-binary measurement is the leave for it; a minor objection that
  changes a criterion goes to the Lead; a record sentence a note shows wrong is corrected by exact edit; a follow-up
  that is no finding goes to the Lead (#584, #585, #594)
- [Core] The Lead checks line numbers, gives each planned guard an input only it rejects and runs `plan-check.py`
  after editing the plan in `approve-pr`; the Tester checks guards and duplicated test blocks and builds mutated trees
  without `git apply`; the Dev's check scripts build what they test (#585, #588, #589, #592, #595)
- [Core] `squad-issue` names the `gh api` route where the GitHub tools are missing, and a member refused a read works
  from the handed-over issue text (#583, #590, #593)
- [Profile] The dotnet session hook says when `dotnet` is missing instead of failing further down (#594)
- [Seed] Dependabot and the dotnet *Stack* hold `Reihitsu.Analyzer` and `reihitsu.cli` below 1.8.0, which needs
  Roslyn 5.13 and fails the build (#596); seeded, so existing targets get the hold in a pull request of their own
- [Seed] Seeded files changed; existing targets keep their own copy, so the refresh carries these changes over by hand: `profiles/dotnet/seed/.github/dependabot.yml`, `profiles/dotnet/seed/.squad/stack.md`

## v2026.12.4 — 2026-12-19

- [Core] `figure-check.py` reads a hunk with very many values once instead of once per value and skips a source file
  whose diff is longer than a million characters with a note, so a generated recording no longer stalls the stamp
  (#570)
- [Core] `plan-check.py` reads a Tester's `manual:` check as a private-input check only when it says `private`, so a
  scratch copy that is "not committed" no longer launches a private check; `squad-next.py` counts a file named with
  braces (`RepositoryBase{TQueryable,TEntity}.cs`) as the skeleton's change when that file changed (#569, #575)
- [Core] `gate-stamp.py` runs the *Restore* row of `stack.md` once and runs a gate again when the gate failed with the
  mark of a missing restore (`NETSDK1004`, `project.assets.json`, `node_modules`), so a fresh container's first stamp
  records no FAIL for it; the dotnet seed's *Restore* row also runs `dotnet tool restore` (#567)
- [Core] `milestone-list.py --issue N` prints an `Intake:` line when the issue's milestone lies above an open one with
  open issues; `squad-issue` and `squad-spec` run it at intake and ask the Product Manager once
  (`.squad/routing.md`, step 1), and step 10 of `squad-issue` commits `log.md` before the working record is built
  (#568, #569)
- [Core] The Lead's plan names the diagnostics an edited file already carries, the `--check` for a non-code file of a
  patch and a deleted file as "delete the file"; the Code Officer rewrites no line the change does not touch before
  the Lead has decided; the Tester reports a failure it cannot reproduce with its name and message (#566, #569, #572,
  #573, #576, #577)

## v2026.12.3 — 2026-12-09

- [Profile] The seeded `Directory.Packages.props` and tool manifest pin `Reihitsu.Analyzer` and `reihitsu.cli` 1.7.0;
  seeded, so a refresh raises the target's own copies, commits the one-time `reihitsu-format` diff on its own and fixes
  the RH1003 findings 1.7.0 adds (#563)
- [Profile] `dotnet-rules.py` and `sonar-rules.py` write `.editorconfig` and the pending global config with the line
  ending Git stores the repository's text files with, and `dotnet_config.py` reports a rule file written with another
  one, so a CRLF working copy no longer lands as a carriage return on every line in a repository of LF files; the
  reviewer's whitespace check is `git -c core.whitespace=cr-at-eol diff --check` (#552, #557)
- [Profile] The dotnet *Analyzer gate* names every rule the code breaks without a `DOTNET_RULES_PENDING` entry, also
  one the baseline sets to `suggestion`, and `adopt-template` gives such a rule an issue and an entry and says that a
  pending rule's findings in a touched file are new SonarQube issues (#553)
- [Core] `squad-next.py` takes a step-10 row that names its issue (`10 Draft PR for issue #5`) as the pull request
  row again; only Triage and follow-up rows and a row that names issues and no pull request leave step 10 open (#544,
  #557)
- [Core] `squad-next.py` counts a Security approval that says `nothing but non-blocking notes` (or `none except …`)
  as a note again instead of reading it as a negation (#545)
- [Core] `milestone-list.py` counts only issues closed as completed and merged pull requests as a milestone's finished
  work, so an issue closed as a duplicate or as not planned no longer marks the milestones below it as passed (#546)
- [Core] `milestone-list.py` reads the version of a milestone titled `M3 - v1.2`, `M3: 1.2.0` or `Sprint 4 – 1.3` as its
  release (#550)
- [Core] The plan template says that "none" or "no API" in *Signatures* stands only for the whole change and is left
  out beside a listed member, since `plan-check.py` then lists nothing for the skeleton and step 4 is skipped (#555,
  #557, #559)
- [Seed] Seeded files changed; existing targets keep their own copy, so the refresh carries these changes over by hand: `profiles/dotnet/seed/.config/dotnet-tools.json`, `profiles/dotnet/seed/Directory.Packages.props`

## v2026.12.2 — 2026-12-07

- [Core] `squad-next.py` no longer reads the apostrophe of `Devil's Advocate` as the possessive of a finding source,
  so a `Devil's Advocate re-checks …` item is a note again, as in v2026.12.1 (#548)
- [Core] `squad-next.py` again reads every `FIX:` item that opens with a reviewing member's name as a note, as in
  v2026.12.1, except one that opens with the source of a finding (`Security finding 2 — escape the path`); `milestone-list.py`
  takes a dotted version into the order of finished work only at the start of a title, in parentheses or after
  `Release`/`Version`, so `M9 – Later`, `After 1.0` or `Go 1.24 upgrade` no longer mark the next release as passed;
  `routing.md` names closed milestones in that rule (#542, #543, #547)
- [Skill] `adopt-template` asks for the Actions policy that lets `fork-scope.yml` run in a public target, where GitHub
  blocks `pull_request_target` by default and every run ends in `startup_failure`
- [Core] `session-usage.py` makes a task sent right after a task notification a round of its own (#524)
- [Core] `plan-check.py` assigns a count that a `;` or a sentence end closes to its own path and warns of none on a line
  that says the name is unchanged (#525)
- [Core] `squad-next.py` stops offering Triage once its row or skip row exists and offers a `no follow-up issues` skip
  (#526); counts neither a negated `no non-blocking` nor an item that opens with a finding's source as a note
  (#529, #531); closes step 8 for orchestrator-only fixes with an orchestrator row; names step 4 when *Signatures* says
  it is due; counts only the working-record and PR rows as step 10 (#535, #540); says on tiers `docs` and `patch` that
  the orchestrator makes every ordered fix (#539)
- [Core] `squad-log.py` refuses a `7 Manual test` row of another member than the Product Manager (#535)
- [Core] `milestone-list.py` marks an open milestone that finished work of a higher one has passed, and Triage, the
  routing and the orchestration rules never recommend or propose one; its last line says a new milestone goes only above
  the highest one with closed issues (#538)
- [Core] The Lead's plan states a method's line count against the analyzer limit for a patch edit and a repetition count
  one Tester launch finishes (#537, #541); the Tester checks wrapper assertions and names each new test's smallest
  passing change, hands back its full report once, and writes a dry-run artifact as a checked patch file (#536, #535,
  #540); the Reviewer states a stale comment verbatim on tiers `docs` and `patch` (#539)
- [Core] Read-only members read GitHub with `gh api`: `orchestration.md` and the Devil's Advocate no longer say they
  cannot (#533)

## v2026.12.1 — 2026-12-03

- [Core] `squad-next.py` takes a Lead's `FIX:` item that opens with a reviewing member but names the Dev or the Tester
  (`Security finding 2 — the Dev escapes the path`) for ordered work, not a note, and asks for its owner (#528)
- [Core] `squad-next.py` no longer sends a run already past the plan back to append Security's notes, counts a loose
  `fix now` as a note only beside `non-blocking`, and launches nobody for a Lead decision whose `FIX:` holds only a note
  for a reviewing member (#522, #509, #515)
- [Core] New read-only member `squad-triage`: it recommends a milestone for each follow-up issue a run creates (a new
  milestone only once the Product Manager agrees) and groups the issues one request names into shared, stacked or
  separate runs; `milestone-list.py` lists the milestones it judges (#506)
- [Core] The rule for internal data in supplied material also covers what the Product Manager supplies during the run
  (an answer, a dry run) and the rows of `log.md` (#508)
- [Core] `docs/CONTRIBUTING.md` points to `.github/release.yml` for the release-note labels instead of naming them (#516)
- [Skill] `create-pr` sets the label of another `.github/release.yml` category when the change is all of that kind,
  such as `documentation` for a documentation-only change (#517)
- [Core] A launch "with the issue text" carries the issue's title, body and scope-changing comments pasted into the
  prompt, and the Devil's Advocate knows it cannot read GitHub (#512)
- [Core] The Tester shows each new matcher form can pass on a fixture input, scopes an "absent" assertion to what it
  protects and checks existing tests before adding one (#518)
- [Core] Staging is the orchestrator's: members list the files they created, deleted or moved instead of running
  `git add`, `coverage-check.py` measures an untracked production file as new code instead of refusing it, and a file
  whose `rm` the session denies goes to the report's *To delete* for the orchestrator's `git rm` (#511, #513, #521)
- [Core] `file-guard.py` denies `docs/UNIT_TESTS.md` to every member but the Tester, which owns it (#510)
- [Core] `session-usage.py` measures the prompt cache's expiry per subagent type (gaps of 5 to 60 minutes, the cache
  writes after them, the weighted figure as run and with a one-hour TTL) and the lifetime of the orchestrator's cache
  writes; `squad-report.py` takes both into its rows (#507)
- [Core] A launch that stopped twice is one round for `squad-log.py --agent-id`; a Lead `decide` may name a reviewing
  member in an item of its `FIX:` line (`Reviewer — re-checks AC7`) without an owner, and `squad-log.py`'s warning
  quotes the item that names no owner (#515)
- [Core] `session-usage.py` counts the work an agent does after a task notification (its answer to the completion
  notification after a hand-back, or the rest of a launch that stopped twice) as part of the round before it, so
  `squad-log.py --agent-id` logs a fresh launch without `--round 1`; its refusal of an agent with several rounds
  prints the exact `--round 1` command first (#511, #518, #520)
- [Core] `plan-check.py --matrix` takes the Product Manager's manual result from the last `7 Manual test` row of
  `log.md` that names the criterion with `PASS` or `FAIL`, and names that row where the result is still to record (#508)
- [Core] `plan-check.py` warns about a growth count on a line naming `.squad/project.md` or the *Test doubles* that
  stands after another path without belonging to it, and asks for the shape `path (+N words)` (#502)
- [Core] `plan-check.py` reads a count after *Test doubles* as their growth before one between `docs/UNIT_TESTS.md`
  and the name, and none on a line that says the *Test doubles* stay unchanged (#504)
- [Core] `plan-check.py` no longer reads a `.mdx` or `.mdc` name as a path before `.squad/project.md` or the *Test
  doubles*, so a growth count before their name counts again, as in v2026.11.15 (#505)

- [Core] `squad-next.py` leaves a task group that a review decision added to `tasks.md` to the review round's fix
  rows once step 8 has begun, instead of asking for its skeleton from step 9 on, and counts a row tagged with a group
  of any name (`(R1)`) as that group's (#508)
- [Core] `squad-next.py` has the notes of Security's last plan approval appended (and a `fix now` note revised) before
  step 4, and names how far an agent it continues is from the continuation cap (#509)
- [Core] A plan without production or test code whose whole change the Lead made in its plan step says `No Dev or
  Tester work remains` on a line of its own; `squad-next.py` then prints the `6 Skipped` row instead of a Dev launch
  (#519)
- [Core] `squad-next.py` reads a task row's file with its extension in parentheses (`X.razor(.cs)`,
  `X.razor(.cs, .css)`) as each file it names, so a committed skeleton of them no longer reads as unchanged (#510)
- [Core] `squad-next.py` reads a task row's path short of the repository root (`Components/Pages/X.cs`) as the
  changed file it ends, so a skeleton that changed it is no longer sent back to the Dev (#514)

## v2026.11.16 — 2026-11-29

- [Core] `plan-check.py` no longer stops on a growth line whose file name ends in no `.md` it reads as a path
  (`docs/UNIT_TESTS.MD`, `_.squad/project.md_`)
- [Core] `plan-check.py` reads a count between `docs/UNIT_TESTS.md` and *Test doubles* as the test doubles' own, as
  v2026.11.15 did
- [Core] `plan-check.py` reads a growth count before `.squad/project.md` or the *Test doubles* when no other path
  stands before the name, also on a line that links an area document after it; `squad-next.py` expands a brace group
  with spaces around its commas or inside its braces (`src/{A ,B}.cs`)
- [Profile] The `dotnet` rule baseline rates RH4128 (the casing of local constants, new in Reihitsu.Analyzer 1.6.0) as
  an error like every other casing rule, and records the rule ids of Reihitsu.Analyzer 1.6.0
- [Profile] The seeded `dotnet` *Skeleton* leaves out the markup attribute that names a left-out UI handler too, since
  a XAML `Click="…"` without its handler fails the build with CS1061 (#495)
- [Profile] The `dotnet` rule baseline rates IDE0001, IDE0090, IDE0300, IDE0301, IDE0305 and IDE0350 as errors, so a
  refresh makes them build errors in every `dotnet` repository (#481)
- [Profile] The seeded tool manifest pins `reihitsu.cli` 1.6.0 and the seeded `Directory.Packages.props`
  `Reihitsu.Analyzer` 1.6.0, one version as the formatter needs; seeded, so a repository raises its own copies (#480)
- [Core] `plan-check.py` also reads a growth count written before `.squad/project.md` or the *Test doubles* on a line
  that names only that file (`| +250 words | .squad/project.md |`), as v2026.11.15 did (#497)
- [Core] `decision-check.py` reads a `Wording-only edit:` line written as a list item (`- `, `* `, `+ `) of the pull
  request description, which becomes the squash commit on `main` (#496)
- [Core] `squad-next.py` expands every brace group of a path in a *Files* cell (`src/{a,b}/{c,d}.go` names four
  paths) and a group inside a group; braces that are no group of path choices stay as they are (#494)
- [Core] `plan-check.py` reads the growth of `.squad/project.md` or the *Test doubles* from the first count after the
  name when no count stands before the next path on the line (a pointer that links an area document), as v2026.11.15
  did (#474)
- [Core] `session-usage.py` prints what built the orchestrator's context: its API turns, its context at the first and
  the last turn, and its tool results per category (rule-file reads, work-folder reads, gate runs, `gh`, `git`, member
  hand-backs, other) in calls and characters, counts only (#476)
- [Core] `figure-check.py` takes the names in `FIGURE_NAMES` (`squad_settings.py`, such as `Anno 117`) out of a
  documentation line before it searches it; `plan-check.py` adds the `+N words` of an area document to its size on the
  merge base, so words the Dev has written are not counted twice (#490)
- [Core] `plan-check.py --matrix` reads a test name as a whole identifier and lists no file for a name that more than
  three test files hold, leaving the result `to record`, so a criterion lists only the files of its own tests (#486)
- [Core] `plan-check.py` reads a file's growth from the count next to its own name and, with `squad-next.py`, no
  longer reads *Challenge notes* or *Security notes* as the Lead's prose about an early draft PR; `config-check.py`
  skips `#` lines in fenced snippets of *Test doubles*; a refresh replaces the old size-warnings comment in
  `squad_settings.py` (#474)
- [Core] `scope-check.py` fails on a raw bidirectional character (U+200E/F, U+202A–U+202E, U+2066–U+2069) in a
  changed text file, which SonarQube reports as S6389; the Tester writes such test data as escapes (#482)
- [Core] Intake lists the internal data (host names, device models, paths, kernel builds) supplied material names and
  asks the Product Manager once how to write it down; a verification issue finished with supplied figures takes tier
  `docs` or `trivial`; `decision-check.py` accepts a Product-Manager-approved wording-only edit of a released record
  whose commits and pull request description carry a `Wording-only edit: <reason>` line, the description being the
  squash commit on `main` (#484)
- [Core] The Lead names a shared home in *Approach* for a new block the plan puts into three or more files, and the
  Reviewer blocks the same block of five or more lines added in several files (#488)
- [Core] A session with the Docker CLI and `dockerd` but no running daemon starts it as root and retries before it
  reports that no Docker is available or escalates (#489)
- [Profile] The seeded `dotnet` *Skeleton* adds CA1822 and S3264 to the diagnostics a skeleton raises by construction
  and leaves code-behind UI event handlers out of the skeleton; `.squad/stack.md` is seeded, so a repository takes the
  change into its own copy by hand (#491)
- [Core] `squad-next.py` warns at intake when the orchestrating session runs on Opus, Fable or Mythos: switch to
  Sonnet before the first launch or state in `log.md` why the run continues on it (#477)
- [Core] `squad-next.py` expands a brace group in a *Files* cell into one path per choice; a completion notification
  that answers a member's `SubagentHandback` starts no round in `session-usage.py`; `coverage-check.py` refuses an untracked production file
  instead of warning, and where `git add` is denied the members list their unstaged files and the orchestrator stages
  them with `git add -A` before the *Coverage gate* (#485)
- [Core] A tier-`trivial` plan states no tests-first step (the Tester writes the tests in step 6, mode `coverage`);
  in a run without tests first the Tester checks a new test against the base in a scratch worktree, and the guard's
  denial of `git stash` names that way (#487)
- [Core] A Lead decision on a failed manual test whose result stands carries `NO MANUAL RERUN:` and `squad-next.py`
  asks for no second run; a commit of `specs/` alone while `gate-stamp.py` runs keeps the stamp; a fresh launch past the
  continuation cap gets a ready `Hand-over text:`; the Tester fixes analyzer findings in the test files it wrote in
  mode `coverage`; an issue whose creation with labels fails is labelled in a second call (#483)
- [Seed] Seeded files changed; existing targets keep their own copy, so the refresh carries these changes over by hand: `profiles/dotnet/seed/.squad/stack.md`, `profiles/dotnet/seed/.squad/tools/squad_settings.py`, `profiles/go/seed/.squad/tools/squad_settings.py`, `profiles/node/seed/.squad/tools/squad_settings.py`, `profiles/typescript/seed/.squad/tools/squad_settings.py`

## v2026.11.15 — 2026-11-23

- [Core] A plan that names an early draft PR in prose and keeps the template's bare `Early draft PR: no` gets the Lead's
  revision (a declining plan writes `Early draft PR: no — <why>`), one more when the revision adds no line; a Lead
  decision on a failed private check without `FIX:` is corrected before the check runs again on the same code (#464)
- [Core] `squad-notes.py` moves a report's headings down to level 3, so appended notes no longer end their section and
  count against the plan's size; a member reports with none of its build, test or format jobs running and calls a
  test green only from a run that named it, a deferred test never; step 9 says the Lead's `RESULT: APPROVED` ends it
  (#471)
- [Core] `squad-log.py` refuses a verbatim row that names no finding by its tag and a step-6 coverage skip while the
  group's deferred tests are open; `squad-next.py` prints the tagged verbatim row and, with the Dev's launch, the
  coverage pass the deferred tests make due (#470)
- [Core] A squad PR carries its release-notes label like a `create-pr` one, `breaking-change` when the plan, a
  decision record or the body says it breaks existing users; the Reviewer blocks an unnamed breaking change or a
  missing label, and the PR template checks the label (#469)
- [Profile] The .NET instructions name `{TypeUnderTest}{Concern}Tests` for a test class split by concern, as the
  seeded `docs/UNIT_TESTS.md` does (#472)
- [Core] `.squad/project.md` has no total size limit any more: `config-check.py` warns when a change adds more than
  `PROJECT_MAX_GROWTH` (200) words against the merge base and about an entry of more than `PROJECT_ENTRY_MAX_PROSE`
  (50) prose words, `plan-check.py` when the plan states a larger growth; a refresh replaces `PROJECT_MAX_WORDS` in
  `squad_settings.py` with the new settings and reports a value the repository had set (#466)
- [Core] The test doubles move from `.squad/project.md` to a *Test doubles* section of `docs/UNIT_TESTS.md`, which the
  Tester writes itself; the Tester no longer reads `.squad/project.md` except for a guarantee the plan does not name,
  the Lead reads the section only when its plan adds or changes a double; `config-check.py` applies the entry check
  and `TEST_DOUBLES_MAX_GROWTH` (100) to the section and names one left in `.squad/project.md`, `plan-check.py` the
  stated growth, and a refresh moves the section verbatim, into an existing *Test doubles* section where the test
  document has one; the entry check reads only the double rows, and the growth counts both files' sections at the
  merge base (#468)
- [Core] A size or form warning of `.squad/project.md` or of *Test doubles* is fixed in the run whose change causes it,
  never in a follow-up issue: the orchestrator runs `config-check.py --project` (only the entries the branch writes,
  with the current words and growth) right after writing the text, `gate-stamp.py` prints it in step 7 when the branch
  changes either file (no gate), a shortening after the stamp is a `--verbatim` stamp, and such a warning is no lesson;
  a refresh lists an entry-form warning in its PR description instead of filing a `squad` issue (#467)
- [Seed] Seeded files changed; existing targets keep their own copy, so the refresh carries these changes over by hand: `profiles/dotnet/seed/.squad/tools/squad_settings.py`, `profiles/dotnet/seed/docs/UNIT_TESTS.md`, `profiles/go/seed/.squad/tools/squad_settings.py`, `profiles/go/seed/docs/UNIT_TESTS.md`, `profiles/node/seed/.squad/tools/squad_settings.py`, `profiles/node/seed/docs/UNIT_TESTS.md`, `profiles/typescript/seed/.squad/tools/squad_settings.py`, `profiles/typescript/seed/docs/UNIT_TESTS.md`, `seed/.squad/project.md`

## v2026.11.14 — 2026-11-22

- [Core] A Security note that writes `Recommendation: fix now` in Markdown emphasis (`**Recommendation:** fix now`)
  still reaches the Lead, and the Lead's early-draft-PR revision of an old plan is answered `RESULT: DONE`, not asked
  for a plan that already carries the line (#462)
- [Core] `squad-next.py` reads fixed formats instead of guessing from free text: a capital `PASS` or `FAIL` in the
  Tester's private-check row, `FIX: <owner> — <change>` per item in a Lead decision, `Recommendation: fix now` in
  Security's notes and the plan line `Early draft PR: yes`; `squad-log.py`, `squad-notes.py` and `plan-check.py` warn
  about a row, note or plan that lacks them, and the plan template carries the line. A run in progress keeps working:
  a loose `fix now` still reaches the Lead, a plan that asks for an early draft PR in prose gets one Lead revision, and
  a row or decision without its format gets a correction step (#458, #460)
- [Core] A step-6 Lead `decide` that orders a `FIX:` is launched by `squad-next.py`: the Dev, then the Tester when `FIX:`
  names it, also when the Coverage gate passed and for a decision without a group in a feature; it waits for the
  group's implementation, and `routing.md` sends branch conditions reported as not unit-testable to the Lead also when
  the gate passes (#448, #453, #455)
- [Core] `squad-next.py` hands the Lead the `fix now` notes of a later delta approval and launches no Dev when the
  Lead's decision on a failed private check orders no code; `plan.md` asks for the words each area gains or loses
  (#441)
- [Core] `plan-check.py` reads `-N words` in the *Areas* line, so a plan that splits an area document and makes it
  shrink is checked against the resulting size (#449)
- [Profile] The .NET rule baseline sets Reihitsu RH2008, RH2009 and RH2111 (Reihitsu.Analyzer 1.5.0) to `suggestion`,
  so the update does not break a repository's build (#447)
- [Core] The Tester checks the numbers and unit conversions of its tests and writes bidirectional characters as
  escapes only, and the plan names the pieces the skeleton already holds for real (#446)
- [Core] The squad's rule files are consolidated (about 9 % fewer words): restated rules become pointers to their one
  place or to the tool that decides them, reasons move out of the rule files, and long sentences are tightened; no
  rule changes what it says (#443)

## v2026.11.13 — 2026-11-20

- [Core] `squad-next.py` asks for `PASS` or `FAIL` in the Tester's private-check row, reads "Early draft PR: not needed"
  and "no need for an early draft PR" as declined, and `plan-check.py` accepts a private check whose input the Product
  Manager supplies (#440)
- [Core] After the Lead decides on a failed private check `squad-next.py` names the Dev's work and escalates after 2
  groups; the revision for a major objection hands over Security's `fix now` notes too; a negation next to "early draft
  PR" that does not predicate it no longer hides the request (#439)
- [Core] The release review's fixes: Security's `fix now` notes of a delta review reach the Lead, the Tester's private
  check is not asked of the Product Manager again and a failed one goes to the Lead, a negation after "early draft PR"
  counts, and the verification-issue rule names no consumer's domain (#438)
- [Core] `squad-next.py` ignores a negated "no early draft PR" in the plan and goes fresh from 250,000 tokens on, not
  only past the 300,000 cap; Security's `fix now` plan notes go to the Lead in mode `revise` before the skeleton (#430,
  #434)
- [Core] `scope-check.py` rejects a carriage return without a line feed in changed Markdown, and `squad-notes.py` never
  writes one (#431)
- [Core] A `manual:` check the Tester runs over a private input is allowed, and `squad-next.py` names its launch after
  step 6's coverage pass (#433)
- [Core] `plan-check.py` warns when a planned area document passes `AREA_MAX_WORDS` and no longer counts a spec's
  appended *Challenge notes*; a verification issue stops at intake (#432, #434)
- [Core] The Lead plans a vendor-binary measurement for the orchestrator, checks a third-party rendering claim before a
  criterion, and plans identical logic of two types as one helper; the Dev lists files it cannot stage (#429, #434,
  #435, #436)
- [Profile] The dotnet seed's *Skeleton* gives a member that must not throw (CA1065) an empty body (#434)

## v2026.11.12 — 2026-11-15

- [Core] `squad-log.py --help` says `--continued-from` takes the step of a logged continuation too (#426)
- [Core] A Lead decision on a failed manual test that orders no code is stamped again instead of looping through the
  Dev and the Tester; `gate-stamp.py` reads a `specs/` file name with a space or a non-ASCII character as bookkeeping;
  the dotnet seed's S107 item names constructors too (#425)
- [Core] After the Lead's decision on a failed manual test, `squad-next.py` holds the review until the work it ordered
  is done and stamped, a bug fix's Dev and Tester rounds included; a *Files* cell `src/A.B` or `Dockerfile` matches; a
  plan tag on a verbatim row clears its finding without a `(n plan)` note; `gate-stamp.py` stamps a `specs/`-only
  `[skip ci]` head and names the way out for a save-only code commit (#424)
- [Core] `squad-next.py` counts a skeleton row's *Files* glob, directory or bare file name as changed when a matching
  file changed, and the `tasks.md` template asks for repository-relative paths (#419, #421, #422)
- [Core] A plan-ordered review finding applied verbatim (`[NON-BLOCKING, plan, verbatim]`, or an untagged verbatim row
  beyond the other non-blocking findings) needs no owner and no delta round (#418)
- [Core] A manual test that fails at step 7 goes to the Lead, who adds a task group; after the group's stamp
  `squad-next.py` asks for the manual test again, and after 2 groups the Lead escalates relaxing the criterion (#417)
- [Core] A task group a Lead decision adds in steps 7–8 is logged under its own steps 4–6, never `8 Fix`; `squad-log.py
  --continued-from` accepts the step of a logged continuation and names the agent's fresh launch in the trailer
  (#411, #416)
- [Core] A group's coverage pass ends with a passing full stamp after its implementation, and a deferred test whose
  branch a later Dev row says it removed no longer holds it (#416)
- [Core] Commits that only save work end with `[skip ci]`; the stamped, reviewed and ready heads never do, and
  `gate-stamp.py` refuses a head that skips CI (#415)
- [Core] Members run *Format* in the foreground under a time limit, on the changed files where the formatter takes
  paths; a report re-sent word for word gets no reply and no row, and a launch that keeps re-sending is stopped (#412)
- [Core] The Lead checks every planned signature against the analyzer's limits, sweeps every list of a set the change
  alters, and moves a built group's settled paragraphs into the area document (#413, #420)
- [Seed] dotnet `ci.yml` grants `checks: write` to the build job only (githubactions:S8233); `.squad/stack.md` lists
  S107 and CA1716 among the signature limits and says how to run the *Image build check* block from a CRLF checkout
  (#413, #414)
- [Seed] Seeded files changed; existing targets keep their own copy, so the refresh carries these changes over by hand: `profiles/dotnet/seed/.github/workflows/ci.yml`, `profiles/dotnet/seed/.squad/stack.md`

## v2026.11.11 — 2026-11-14

- [Core] A `manual:` check that names the Reviewer or Security runs in its step-8 round, not as a step-7 test, and
  `plan-check.py` refuses one that names a member outside the tier's review round; a Product Manager's manual check
  named only in the plan's prose holds the review, and an Orchestrator `7 Manual test` row records a stand-in's (#396)
- [Core] A member's report re-sent word for word after a task notification is part of its round, not a continued
  launch; members send their report once, with no background command left running (#397)
- [Core] `squad-log.py` names `--round 1` when a round is logged late; `squad-next.py` asks for the verbatim row before
  stamping a documentation-only fix of an open review round that no Dev or Tester fix followed (#398)
- [Core] `plan-check.py` skips appended challenge and security notes in its placeholder check; notes the Lead answered
  in *Challenge* are not asked for again (the template's own *Challenge* text answers none) (#401)
- [Core] Security's diff verdict counts its non-blocking findings (`VERDICT: APPROVED | NON-BLOCKING n`, else its
  tags), so tiers `docs` and `patch` decide them before the PR; the `patch` test is written on the unfixed head before
  the edits (#402)
- [Core] `squad-notes.py` writes a report's control characters as text escapes, so appended notes never fail
  `plan-check.py` (#400)
- [Core] The Dev's skeleton report lists the changed files from `git status` and only members read back from disk, and
  `squad-next.py` sends a file a skeleton task row names but the branch has not changed back to the Dev before tests
  first; a plan names the test seam of a resource bound over an external system (#399)
- [Core] `lesson-label.py` counts only the tools the template ships to `.squad/tools/` as managed, so a repository's
  own tool there is labelled `squad`; *Template-managed files* names the template blocks of `.editorconfig` as marked
  (#395)
- [Core] `result.md` is listed in the work folder (`specs/README.md`, *Work folder*) and posted in the working record
  of tiers `docs` and `patch` (#394)
- [Profile] The seeded CI of every profile runs `decision-check.py --require-history --tags-fetched` in a job
  `decision-records`, so a changed released record cannot merge, and a refresh adds the job to an existing CI; a CI
  merged from several profiles runs it once and renames a prefixed job in `needs:` too (#403)
- [Profile] dotnet: the shared global analyzer config sets MSTEST0001, a rule reported without a location that no
  `.editorconfig` section reaches, to `error`; `dotnet-rules.py` writes a pending entry for such a rule into
  `.squad/dotnet-rules-pending.globalconfig` at a higher `global_level`, and `dotnet_config.py` checks that
  `Directory.Build.props`, Dockerfiles and `.dockerignore` carry both global configs (#393)
- [Profile] dotnet: `.squad/dotnet-rules-pending.globalconfig` keeps the line ending of its checkout, so a CRLF
  repository's fresh clone passes the *Analyzer gate*; `scope-check.py` lets a product PR change it with
  `squad_settings.py`, from which it is generated (#406)
- [Core] `plan-check.py` refuses a `manual:` check that names a member who reviews no diff (Lead, Dev, Tester, …), so
  it is no longer taken for the Product Manager's test; *Work folder* names the feature's `docs` route (#408)
- [Seed] The seeded CI workflows gain the `decision-records` job; dotnet `Directory.Build.props` names
  `.squad/dotnet-rules-pending.globalconfig`, and dotnet `stack.md` says the *Analyzer gate* also reports a diagnostic
  without a location of a project with a changed file (#393, #403)
- [Seed] Seeded files changed; existing targets keep their own copy, so the refresh carries these changes over by hand: `profiles/dotnet/seed/.github/workflows/ci.yml`, `profiles/dotnet/seed/.squad/stack.md`, `profiles/dotnet/seed/Directory.Build.props`, `profiles/go/seed/.github/workflows/ci.yml`, `profiles/node/seed/.github/workflows/ci.yml`, `profiles/typescript/seed/.github/workflows/ci.yml`

## v2026.11.10 — 2026-11-13

- [Skill] `adopt-template` asks for the *Fork scope* repository settings only in the pull request that adds
  `fork-scope.yml`, not on every refresh
- [Core] New `lesson-label.py` names a squad lesson's label from the files its fix changes (`squad-upstream` for a
  managed file, `squad` for the repository's own), split into two issues when both; `squad-upstream` is the default
  for a lesson about the squad's rules, agents, skills or tools; `squad-report.py --upstream` also lists the open
  `squad` issues that name a managed file (#388)
- [Core] `squad-next.py` reads a non-blocking count in the verdict clause only, so "no blocking or non-blocking
  findings" after `APPROVE` is prose (#385)
- [Core] `session-usage.py` counts the harness's reply to a `SubagentHandback` call as part of the same round, so one
  launch is no longer logged as continued; `squad-log.py --round N` logs a round written late (#386, #390)
- [Core] One Lead revision logged as the plan-check revise answers a challenge and a CHANGES_REQUIRED that came back
  with it; its hand-over names them (#387)
- [Core] `squad-next.py` names the fresh Lead `decide` launch of step 6; a member's report is one final reply (#383)
- [Core] A Reviewer verdict on a later head that adds only documentation to the stamped code counts; a criterion
  verified `manual:` runs as `7 Manual test` before the review set (#382)
- [Core] Tier `trivial` keeps a task group's order when `tasks.md` puts the Tester first; a reason for the spec's
  length in the Lead's result settles the size warning; `squad-log.py --stdin` keeps a new row off the last line of
  a table pasted without its line break (#390)
- [Core] The Lead's result of tiers `docs` and `patch` is written verbatim to `result.md` with `squad-notes.py
  <folder> result`, and the Reviewer and Security read the diff against it (#389)
- [Core] The Tester keeps test code, table tests included, under the analyzer's cognitive-complexity limit (#384)
- [Profile] dotnet: the *Analyzer gate* reports a diagnostic without a location (MSTEST0001) for its project when a
  file of it changed; the shared baseline sets MSTEST0001 to `error` (a test project without `[assembly: Parallelize]`
  or `DoNotParallelize` goes to `DOTNET_RULES_PENDING` until it states one) (#379)
- [Seed] dotnet `UNIT_TESTS.md` names the branch conditions the *Coverage gate* prints; go `stack.md` says `gocognit`
  covers `_test.go` files too (#380, #384)
- [Seed] Seeded files changed; existing targets keep their own copy, so the refresh carries these changes over by hand: `profiles/dotnet/seed/docs/UNIT_TESTS.md`, `profiles/go/seed/.squad/stack.md`

## v2026.11.9 — 2026-11-12

- [Profile] The seeded `codeql.yml` grants nothing at the workflow level (`permissions: {}`) and, like the seeded
  `ci.yml`, checks out with `persist-credentials: false` (#360, #372)
- [Core] The generated release notes leave out Dependabot's GitHub Actions updates (label `github_actions`) (#363)
- [Core] `scope-check.py` escapes control characters in what it prints, so a fork's file name cannot start a GitHub
  Actions workflow command in the *Fork scope* log (#361)
- [Core] The *Coverage gate* counts branch conditions on new and changed lines together with the lines, as SonarQube
  Cloud does, where the report records them (Cobertura, lcov; not a Go coverprofile; `COVERAGE_CONDITIONS = False`:
  lines only); overall coverage stays line coverage (#368)
- [Core] `plan-check.py --matrix` reads a file name in a *Tests or check* cell as that file and a call (`Read(...)`)
  by its name, instead of matching every test file (#373)
- [Core] `plan-check.py` leaves the *Challenge* and *Security review* sections out of the plan's size, as the Lead's
  instructions say; the Lead measures a size with the checking script, never `wc -w` (#375)
- [Core] `squad-log.py` checks the verdict line of the row as written and quotes the result it read in its warning
  (#369)
- [Core] New `squad-notes.py` appends *Challenge notes* and *Security notes* from the member's transcript (the
  report a cloud session's subagent hands back included; a text without a `VERDICT:` line is refused), never retyped,
  and `squad-next.py` names it; a session branch whose pull request is merged is not reused (#370)
- [Core] `squad-next.py` accepts `6 Implement skipped (<group>)`, and a non-blocking finding the plan already orders
  (`NON-BLOCKING 2 (1 plan)`) goes to its owner without a Lead decision (#371)
- [Core] `squad-issue` says how dependent issues are stacked (one shared run, or each pull request on the previous
  branch with every `Closes` on the last) (#367)
- [Core] A manual check on an artifact the Product Manager builds names the fallback; `orchestration.md` holds the
  recipe for a Docker image built in a cloud session (#366)
- [Profile] `dotnet_major.py` also checks the `net<N>.0` monikers of shell and PowerShell scripts and workflows, their
  comments left out (#374)
- [Profile] `dotnet_config.py` reports a Dockerfile building .NET code that does not bring
  `.squad/dotnet-rules.globalconfig` into its build, and a `.dockerignore` that leaves it out; `adopt-template` and
  the seeded `stack.md` say so (#357)
- [Skill] `adopt-template` splits a seeded process record the project extended in place: a new record keeps the
  project's own rules, the seeded one is retired; `apply-template.py` marks such a record "also names …" (#356)
- [Core] `plan-check.py --matrix` takes a test's name only from the listed code spans of its cell, not from the
  description after it; `squad-issue` checks a pull request that waits while another run works in the same clone
  from a worktree of its branch (#351)
- [Core] A Security note or a minor objection of the plan challenge whose fix is an exact edit of `plan.md` or
  `spec.md` is applied by the orchestrator when it appends the note, like a verbatim documentation fix (#350)
- [Seed] Seeded files changed; existing targets keep their own copy, so the refresh carries these changes over by hand: `profiles/dotnet/seed/.github/workflows/ci.yml`, `profiles/dotnet/seed/.github/workflows/codeql.yml`, `profiles/dotnet/seed/.squad/stack.md`, `profiles/dotnet/seed/.squad/tools/squad_settings.py`, `profiles/dotnet/seed/docs/UNIT_TESTS.md`, `profiles/go/seed/.github/workflows/ci.yml`, `profiles/go/seed/.github/workflows/codeql.yml`, `profiles/node/seed/.github/workflows/ci.yml`, `profiles/node/seed/.github/workflows/codeql.yml`, `profiles/node/seed/.squad/tools/squad_settings.py`, `profiles/node/seed/docs/UNIT_TESTS.md`, `profiles/typescript/seed/.github/workflows/ci.yml`, `profiles/typescript/seed/.github/workflows/codeql.yml`, `profiles/typescript/seed/.squad/tools/squad_settings.py`, `profiles/typescript/seed/docs/UNIT_TESTS.md`, `seed/.github/release.yml`

## v2026.11.8 — 2026-11-12

- [Profile] `dotnet-rules.py` lowers a pending rule the baseline does not set as well (one on only through
  `AnalysisLevel`, CA1848, or one it sets only for test code, BL0016), so `TreatWarningsAsErrors` no longer fails on it (#337)
- [Profile] The managed global analyzer config `.squad/dotnet-rules.globalconfig` switches the baseline's switched-off
  rules off in generated code too (S1125 in `.razor` markup, which `.editorconfig` does not reach); the seeded
  `Directory.Build.props` names it in `GlobalAnalyzerConfigFiles` and `dotnet_config.py` asks for it (#337)
- [Profile] The baseline turns IDE0061 (expression-bodied local functions) and IDE0045 (conditional assignment)
  silent: `reihitsu-format` writes local functions with block bodies, and IDE0045 nests ternaries S3358 rejects (#337)
- [Skill] `adopt-template` turns C# files to CRLF by a fresh checkout (`git add --renormalize .` alone changes no file
  Git stores with LF) and carries over build-file items the seeds gained (#337)
- [Tools] `apply-template.py` lists a decision record as an old process record only when its source is the seeds'
  "Squad adopted/refreshed from" line, not when it merely cites the template (#337)
- [Seed] Seeded files changed; existing targets keep their own copy, so the refresh carries these changes over by hand: `profiles/dotnet/seed/.squad/stack.md`, `profiles/dotnet/seed/Directory.Build.props`

## v2026.11.7 — 2026-11-12

- [Profile] `sonar-rules.py` puts a new block right after the dotnet-rules block, never into the paths block, and names
  a leftover `SONAR_RULES_SEVERITY`; `dotnet-rules.py` refuses a pending entry for a rule the baseline switches off or
  a lower-case rule id; `dotnet_config.py` reads every form of an assembly-wide suppression and the build files below
  the root, and no longer reports a `[*]` value the dotnet-rules block overrides for C# files; the baseline has no
  trailing whitespace (#337)
- [Profile] The rule baseline keeps CA2007 (`ConfigureAwait`) at `warning` for production code and turns it off for
  test code, where MSTest runs without a synchronization context (#337)
- [Skill] `adopt-template` brings a `dotnet` target onto the shared baseline on its first refresh to it: the target
  framework and the required switches into `Directory.Build.props`, versions into `Directory.Packages.props`, the
  rules out of `.editorconfig`, rule sets, `NoWarn` and assembly-wide suppressions, the tool manifest under `.config/`,
  CRLF for C# files; values stay the target's (#343)
- [Skill] `adopt-template` opens the target's pull request labelled `ignore-for-release`, creating the label where it
  is missing, so a squad update no longer reaches the target's release notes; `rollout-check.py` fails when a
  target's `.github/release.yml` does not exclude the label (#336)
- [Core] `create-pr` labels a change of the squad alone (`.squad/`, `.claude/`, the instruction files)
  `ignore-for-release` (#336)
- [Skill] `adopt-template` keeps the seed's Dependabot `docker` entry only for a Dockerfile whose `FROM` lines name
  the image itself, which is all Dependabot reads; the seeded `stack.md` says how images named through a build
  argument stay current instead (#335)
- [Profile] The `dotnet` profile seeds `Directory.Build.props` (the target framework and the required switches once,
  the analyzers for every project, MSTest and coverage for every `*.Tests` project) and `Directory.Packages.props`
  (central versions), the structure `dotnet_config.py` checks; the seeded tool manifest names `reihitsu.cli` 1.2.0,
  the version of Reihitsu.Analyzer (#340)
- [Profile] The `dotnet` *Analyzer gate* runs the new managed `dotnet_config.py`: the target framework and the
  required build switches only in `Directory.Build.props`, central package versions, the tool manifest under
  `.config/` at the analyzer's Reihitsu version, CRLF for C# files, no rule set, no rule in `NoWarn`, no assembly-wide
  `SuppressMessage`, the dotnet-rules blocks current and no rule set outside them; a refresh fixes what it reports (#342)
- [Profile] The `dotnet` profile's new managed `dotnet-rules.py` writes the template's rule baseline
  (`.squad/dotnet-rules.editorconfig`, the stricter setting of the .NET repositories winning) into the
  `squad:dotnet-rules` blocks of `.editorconfig`, so every .NET repository builds with the same analyzer rules; it
  refuses a block under a section of a path, and `adopt-template` runs it on every refresh (#341)
- [Profile] A rule the code does not meet yet goes into `DOTNET_RULES_PENDING` of `squad_settings.py` with its issue;
  `dotnet-rules.py` and `sonar-rules.py` write it as `suggestion`, which the *Analyzer gate* still reports (#341)
- [Profile] `sonar-rules.py` writes the rules of the project's SonarQube Cloud profile at `error`;
  `SONAR_RULES_SEVERITY` is gone (#341)
- [Seed] Seeded files changed; existing targets keep their own copy, so the refresh carries these changes over by hand: `profiles/dotnet/seed/.config/dotnet-tools.json`, `profiles/dotnet/seed/.editorconfig`, `profiles/dotnet/seed/.github/dependabot.yml`, `profiles/dotnet/seed/.squad/stack.md`, `profiles/dotnet/seed/.squad/tools/squad_settings.py`, `profiles/dotnet/seed/Directory.Build.props`, `profiles/dotnet/seed/Directory.Packages.props`

## v2026.11.6 — 2026-11-11

- [Core] `git-guard.py` allows a member `git apply` only with `--check`, `--stat`, `--numstat` or `--summary` and
  otherwise options that write no file, so `--build-fake-ancestor=.git/index` can no longer replace the index (#328)
- [Core] `git-guard.py` denies a member `git apply --3way` also beside `--check`, which stores the merged blob in
  `.git/objects` (#328)
- [Profile] `sonar-rules.py` leaves a rule out of its block only when `.editorconfig` sets it for every C# file; one
  set in a section of a path (`[tests/**.cs]`, `[**/Migrations/*.cs]`) keeps its line in the block (#330)
- [Profile] `sonar-rules.py` reads a section's glob to decide whether it applies to every C# file: `[*]` sets the
  project's own choice, `[*.g.cs]` or `[*Tests.cs]` only that of some files; it warns when such a section comes before
  the block, whose line then wins there too (#333)
- [Profile] The `dotnet` seed Dependabot holds back the next major of `Microsoft.Extensions.*` too, whose 11.0.0 also
  restores into a `net10.0` project (#328)
- [Seed] Seeded files changed; existing targets keep their own copy, so the refresh carries these changes over by hand: `profiles/dotnet/seed/.github/dependabot.yml`, `profiles/dotnet/seed/.squad/stack.md`

## v2026.11.5 — 2026-11-11

- [Profile] The `dotnet` profile's new managed `sonar-rules.py` writes the rules of the project's SonarQube Cloud C#
  profile beyond *Sonar way core* into a marked `.editorconfig` block (severity `SONAR_RULES_SEVERITY`), so the
  *Analyzer gate* reports S3776, S1192, S107 and the rest locally; `adopt-template` runs it on every refresh (#312)
- [Profile] The `dotnet` *Skeleton* names the diagnostics a skeleton raises by construction (S1144, S1172, S4487,
  S2325, CS0067, CS0649, RH2003) for its removable pragma, and the Dev leaves a DI registration a criterion's test
  asserts to the implementation (#306)
- [Tools] `squad-next.py` holds the Tester's coverage pass open for the tests a step-5 row names after `Deferred:`
  (#307), launches the Tester for its share of a plan without production or test code (#314), reads the step-9
  approval from the Lead's `RESULT:` line and the checklist row's first words, so a fix ordered in `approve-pr` ends
  with the checklist (#319), takes a logged or folded *Challenge notes* append as done (#318), never continues an
  agent already continued in another mode (#320), and keeps step 12 due after a merge or close (#311)
- [Tools] `plan-check.py --matrix` names only the files of the tests a criterion's row names, falling back to its id
  in the row's files, and keeps the cell's code spans (#308)
- [Tools] `gate-stamp.py` writes each gate's whole output to a file outside the repository and prints a summary with
  the tail of a failure; `session-usage.py` prints the orchestrator's share and names its model above half (#313)
- [Tools] `git-guard.py` allows a member `git apply --check` (and `--stat`, `--numstat`, `--summary`) for a dry-run
  patch the orchestrator commits and reverts (*Dry-run artifacts*) (#315)
- [Core] A merge or close of the PR ends the watching, never the run: step 12 runs at once (#311); the orchestrator
  keeps every fresh launch's agent id and continues exactly the agent `squad-next.py` names (#320)
- [Core] Every documentation update of a plan has a member as owner, an edit of `stack.md` or `project.md` too, whose
  exact text the orchestrator writes in (#316); the Lead's proposed no-change comment thanks no one when the issue's
  author posts it (#317); the Lead leaves the verbatim *Challenge notes* and *Security notes* alone outside a challenge
  revision (#318)
- [Profile] The `dotnet` profile keeps a repository on one .NET major while 10 and 11 are installed side by side: the
  new managed `dotnet_major.py`, run by the *Analyzer gate*, fails a target framework, `global.json` or .NET image of
  another major; a seeded `global.json` fixes the SDK (newest feature band of its major, `10.0.404`), which the seed CI
  installs and a refresh creates in a target without one, whose environments then need that SDK or a later one of its
  band; the seed tool manifest lets `reihitsu-format` roll forward only where .NET 10 is missing; the seed Dependabot
  keeps the SDK (`dotnet-sdk`), the packages and the images current within the major; and the SessionStart hook warns
  about a missing SDK or target runtime (#322)
- [Tools] `squad-next.py` warns in every output while a member's last launch continued an agent past the continuation
  cap, and its fresh launch says it is a new agent, not a `SendMessage`; `squad-issue` says a launch it names fresh is
  fresh, a fix round too (#324)
- [Profile] The `dotnet` SessionStart hook warns when no installed SDK of the `global.json` version's major and minor
  is at least that version (an older 10.0 band beside a pin of 10.0.404), not only when the major is missing (#322)
- [Seed] Seeded files changed; existing targets keep their own copy, so the refresh carries these changes over by hand: `profiles/dotnet/seed/.config/dotnet-tools.json`, `profiles/dotnet/seed/.editorconfig`, `profiles/dotnet/seed/.github/dependabot.yml`, `profiles/dotnet/seed/.github/workflows/ci.yml`, `profiles/dotnet/seed/.squad/stack.md`, `profiles/dotnet/seed/.squad/tools/squad_settings.py`, `profiles/dotnet/seed/global.json`

## v2026.11.4 — 2026-11-10

- [Profile] The `dotnet` profile's *Writing code* names the analyzer rules that refuse a planned name, S2344 and
  Reihitsu's RH2101 and RH2104–RH2108 for nested types of any visibility, instead of CA1034 and CA1724, which no target's
  analysis level reports (#287)
- [Tools] `gate-stamp.py` refuses in a shallow clone before its first gate when it would run `decision-check.py
  --require-history`, and names `git fetch --unshallow --tags origin`; `squad-issue` and `squad-spec` unshallow at
  intake (#294)
- [Tools] A branch of Markdown files only is stamped with *Format check* alone in every tier, and `squad-next.py` says
  to start a stamp that runs *Test with coverage* in the background (#295)
- [Core] An issue that needs the Product Manager's values (measurements on a real system) waits for them before step
  1, and the Lead records them in `measurements.md`, posted with the working record (#296)
- [Core] Trailing whitespace and a final blank line reported by `git diff --check` are verbatim fixes in any file, and
  `gate-stamp.py --verbatim` accepts a file that differs only there (#297)
- [Core] Step 10 may link any document of the working record but the verification matrix by permalink with a summary,
  instead of re-typing it into the comment, and a feature run posts its `measurements.md` too (#298, #296)
- [Core] A member reports a file it staged by mistake instead of unstaging it, and the Dev checks a claim about code it
  did not change, or marks it unverified (#299)
- [Core] The Lead's revision reads *Signatures* against every changed *Approach*, security and resource statement
  (#300)
- [Core] `squad-issue` says how a request for several issues runs: one run per issue by default, one shared run only
  for one `docs` or `patch` change or on the user's request (#301)

## v2026.11.3 — 2026-11-09

- [Tools] `squad-next.py` counts a verbatim row's findings only by the Reviewer's bracketed tags (`[BLOCKING,
  verbatim]`, `[NON-BLOCKING, verbatim]`), so the word "blocking" in its prose clears nothing, and takes a Lead
  decision as ordering a fix only on `FIX:` in capitals with its colon, so "no FIX needed" or "do not fix now" starts
  no fix round (#282)
- [Tools] `squad-next.py` reads `--- ` and `+++ ` lines as file headers only before a file's first hunk, so a removed
  `-- comment` beside a record status no longer passes as a status-only change, and the verdict line it hands over
  says where the member's report puts it (the Reviewer's starts the report, the others' end it) (#282)
- [Tools] `plan-check.py` leaves out only a *Signatures* line that states its member is deleted ("Deleted:", "is
  removed"), so a new member whose description says it "removes" something is still a planned signature; the usage
  examples of `squad-log.py` log a Reviewer verdict line it can read (#282)
- [Tools] `squad-next.py` moves on after an Orchestrator row that skips step 5 for a task group (`5 Tests first skipped
  (G4)`, or one without a group), takes an Orchestrator coverage row without a group as the coverage pass of every
  group implemented before it, and sends a group of documentation rows alone to the Dev's and the Tester's
  documentation launches, without skeleton, tests first and coverage pass (#284)
- [Tools] `squad-log.py` turns its warning for a continuation of another task group's agent of the same mode into a
  note that names the `--continued-from` step to log instead (#284)
- [Tools] Group `PM` in `tasks.md` holds the tasks of the Product Manager and the Lead alone: `plan-check.py` lets its
  rows stand anywhere in the table and needs no skeleton row for it, and `squad-next.py` runs no member for it (#285)
- [Tools] A working-record comment too long for the whole log links `log.md` and starts its log table at step 10:
  `squad-log.py` and `squad-next.py` with `--stdin` read the earlier rows from the commit before the folder's
  removal, and warn when they find none (#286)
- [Core] The Lead checks every new name in *Signatures* against the analyzer's naming rules before step 4; the
  `dotnet` profile's *Writing code* lists the rules a skeleton has hit (S2344, CA1034, CA1724) (#287)
- [Core] The Tester writes Markdown files under the directories of the test paths (a fixture README); an edit under
  `.squad/` the plan lists (*Test doubles* in `.squad/project.md`) is the orchestrator's, written verbatim from the
  member's text (#288)
- [Tools] `squad-next.py` reads a verdict line whose counts carry notes in parentheses (`OBJECTIONS 1 major (…), 5
  minor (…)`, `BLOCKING 2 (…) | NON-BLOCKING 1 (…)`, `APPROVE (…) on <sha>`) instead of stalling on it, and
  `squad-log.py` names a Reviewer line it can read only in part (#289)
- [Tools] `gate-stamp.py` runs `decision-check.py --require-history` whenever the branch changes a decision record or
  an area document: a released record a shallow clone cannot check fails the gate instead of passing with a warning
  (#290)

## v2026.11.2 — 2026-11-08

- [Tools] A non-blocking finding the orchestrator applied verbatim no longer demands a Lead `decide` launch: the
  verbatim row names each finding by the Reviewer's tag (`[BLOCKING, verbatim]`, `[NON-BLOCKING, verbatim]`) and
  `squad-next.py` subtracts both kinds (#276, #278)
- [Tools] A Lead `decide` row that orders a fix (`FIX` in its `RESULT` line, or "fix now") makes `squad-next.py`
  print the fix launches, the gates and a delta round before step 9, and the step-9 record status is stamped with
  `gate-stamp.py --verbatim` and needs no delta round, also after a full stamp (#279)
- [Tools] Every launch `squad-next.py` prints quotes the exact verdict line of the Reviewer (with `on <sha>`), the
  Devil's Advocate, Security and the Lead in mode `decide`; `squad-log.py` warns when such a row carries none, and
  `--replace-last MEMBER --new-result TEXT` corrects the row's result and keeps its trailer, so the launch is not
  logged twice (#277, #278)
- [Tools] `plan-check.py` lists no skeleton signature for a *Signatures* line that says its member is deleted or
  removed (#278)
- [Tools] `decision-check.py` names the fix of a shallow clone (`git fetch --unshallow --tags`) and, while the release
  of the records cannot be told, reports the records past the size limits as one line that says they may all be
  released and exempt, instead of one split warning per record (#275)

## v2026.11.1 — 2026-11-07

- [Tools] `plan-check.py --matrix` counts a criterion id only in a test file the criterion's row names or the branch
  changes, so the test of an earlier change no longer passes a criterion; `plan-check.py` reports a criterion that
  *Tests per criterion* and *Verification without tests* verify as different kinds, which the matrix also shows as a
  `CONFLICT` row, and, in a plan without production or test code, a *Tests per criterion* cell that names no kind
  and no test the test files hold, such as `check (below)` (#272)
- [Core] The Reviewer's verdict line names the code SHA it reviewed, copied from `git rev-parse`, and `squad-next.py`
  continues a Reviewer whose verdict names no SHA or another code than the gate stamp's (#272)
- [Tools] A plan without API no longer demands the skeleton step: `plan-check.py` lists no signatures for a
  *Signatures* section that starts with "none" or states "no new API", "no public API changes" or "no skeleton", and
  `squad-next.py` takes an orchestrator row that logs step 4 as skipped as step 4 done; the plan template keeps
  private members out of *Signatures* (#268)
- [Core] The Reviewer starts its report with one of three exact verdict lines, `BLOCKING 0 | NON-BLOCKING <m>`
  when only non-blocking findings remain, and `squad-next.py` also reads `VERDICT: NON-BLOCKING <m>` as no blocking
  finding instead of a row without a verdict (#267)
- [Core] A dry run's unconfirmed statements are `unverified` facts in `plan.md`, never markers in the published
  document, and a feature spec asks how far a guide may rest on third-party pages; a link or statement on a page the
  session cannot open is reported `unopened` by the Reviewer and confirmed before step 9 by the person the plan names
  (#266)
- [Core] With an early draft PR open, the `specs/` bookkeeping is committed while the run waits on the Product
  Manager, and a PR the user marks ready early is not turned back into a draft: the Product Manager is asked once
  (#266)
- [Tools] After a merge of `main` that changes `.squad/tools/`, `squad-next.py` sends a new `plan-check.py` finding on
  the approved plan to the Lead in mode `revise` with the scope unchanged; an approved plan's size only warns (#266)
- [Core] Members delete or move a file with `rm` or `mv` and `git add`, which `git-guard.py` names when it denies
  `git rm` or `git mv` (#266)
- [Tools] `decision-check.py` and `figure-check.py` pass SonarQube Cloud's python:S7632 and S8786, which #261 left
  in both files: the `noqa` explanation holds no comma, and `figure-check.py` reads numbers without nested
  quantifiers (#263)
- [Tools] `gate-stamp.py`, `figure-check.py`, `decision-check.py` and `squad-log.py` pass SonarQube Cloud's Python
  rules again (python:S6019, S5850, S8786, S7632, S3776), so a refresh no longer fails a target's quality gate (#261)
- [Tools] `squad-log.py --agent-id` reads a launch's model, effort, tokens per kind, tool uses and seconds from the
  subagent's transcript; `--summary` adds a price-weighted table per role with the orchestrator's share, and
  `session-usage.py` a weighted column (#234)
- [Core] Squad lessons are filed in the run's own repository (`squad-upstream` for a template-managed file, `squad`
  for project knowledge); `squad-log.py --summary` requires the step-12 lessons row and lists the lesson candidates
  (#239)
- [Tools] `.squad/template.json` records the template's release tag, and `squad-log.py --summary` prints it (#249)
- [Core] `.squad/project.md` is a pointer file: entries name files and link their area document or record, and
  `config-check.py` warns above `PROJECT_MAX_WORDS`; `decision-check.py` warns about an unreleased record past
  `RECORD_MAX_WORDS` or `RECORD_MAX_OPTIONS` and an area document past `AREA_MAX_WORDS` (new settings in
  `squad_settings.py`), and an unreleased record is extended only for the same decision (#236)
- [Core] The squad's process decisions are the managed `docs/decisions/process.md` instead of numbered records; a
  refresh retires the process records older versions added once (`adopt-template` step 8) (#247)
- [Tools] `figure-check.py` lists the documentation lines that still state a value the diff changed; the Dev runs it
  with the documentation and step 7 runs it again (`FIGURE_TRIVIAL`, `FIGURE_EXCLUDES` in `squad_settings.py`) (#237)
- [Tools] `squad-next.py` prints the orchestrator's next step with its exact launch, and `gate-stamp.py` runs the
  step-7 gates of the tier and logs them with the head SHA; step 9 (`--verify`) and `squad-log.py --summary` (exit 6)
  refuse a head without a passing stamp (#238)
- [Core] The squad's rule files are consolidated without changing a rule: repetitions point to the one place a rule
  lives, and procedure the tools enforce (`squad-next.py`, `gate-stamp.py`, `squad-log.py`, `plan-check.py`, the
  Git and file guards) is a pointer to the tool (#234–#250)
