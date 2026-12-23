# Squad-Spec-Repository-Template

The shared squad, AI-agent rules and repository scaffolding for all repositories: one stack-neutral
**core** plus one **profile** per tech stack. It is not used through GitHub's "Use this template" button;
the `adopt-template` skill applies it to an existing (or new) repository and refreshes it there later.

## What a repository gets

- **The squad** (`.squad/`, `.claude/agents/squad-*.md`) — Lead, Devil's Advocate, Security, Tester,
  Dev, Code Officer, Reviewer and Triage (milestones of follow-up issues, grouping of several issues), run by the
  `squad-issue` (bug fixes) and `squad-spec` (features, also from issues)
  skills: for a feature first a spec (scenarios, edge cases, the acceptance criteria) and its challenge, then plan → challenge → security review → tests first → implementation until the coverage gate passes
  → format and analyzer gate → review loop → PR approval by checklist → pull request. Details in
  [`core/.squad/routing.md`](core/.squad/routing.md), the orchestrator's own procedures in
  [`core/.squad/orchestration.md`](core/.squad/orchestration.md). Two `PreToolUse` hooks in `.claude/settings.json`
  keep the members (every `squad-*` agent) to their part: `.claude/hooks/git-guard.py` denies them Git and GitHub
  writes, so only the orchestrating session commits, pushes and posts, and `.claude/hooks/file-guard.py` denies a
  Write or Edit outside the files a member owns (the Lead `specs/` and `docs/decisions/`, the Tester the test paths,
  the Markdown files under their directories and `docs/UNIT_TESTS.md`, no member `.git/`, `.claude/` or `.squad/`). Both prevent accidents; they are no
  security boundary.
- **One rule set for every AI coding agent** — `AGENTS.md` holds the rules, which Codex, Kimi Code and GitHub
  Copilot's coding agent read directly; the squad itself needs Claude Code (*What depends on Claude Code* below).
  `CLAUDE.md` only imports it (`@AGENTS.md`): Claude Code reads `AGENTS.md` by itself only where no `CLAUDE.md`
  exists, and the import also works where that fallback is off.
  `.github/copilot-instructions.md` is generated from `AGENTS.md` (its own title and introduction, then the same
  body) for Copilot's code review and chat; `config-check.py` fails when the two drift apart or `CLAUDE.md` stops
  importing `AGENTS.md`. So one file is edited by hand. The skills `create-pr`, `review-pr`, `squad-issue`,
  `squad-spec` and `decision-consolidate` live under `.claude/skills/`, and the squad runs on Claude Code
  subagents; a refresh removes the skill copies under `.agents/skills/` and `.github/skills/` that older template
  versions wrote, and lists every line of the repository that still refers to a removed file.
- **Decision records with a release boundary** — records are edited in place until a `v*` tag contains them,
  then they are append-only (superseded by a new record); a record is added only for a decision with lasting
  weight, one record per decision, and state only the *why*: what holds today is written once in an area document
  (`docs/areas/<area>.md`, indexed in `docs/areas/README.md`) that the same PR keeps current. `decision-check.py` (run by `config-check.py`, and by `gate-stamp.py` with the history required when a branch changes a record or an area document) enforces consistency and the
  freeze (a wording-only edit of a released record passes with a `Wording-only edit:` line the Product Manager
  approved) and warns about a record or area document past its size limit; the `decision-consolidate` skill folds
  unreleased chains into one record.
- **Quality gates before the PR** — *Format*, *Analyzer gate* (no diagnostic of any severity in a changed
  file), *Sonar gate* (`sonar-check.py pr`: the CI code analysis of the draft pull request's head, read in step 11 with a
  SonarQube credential — a network secret of the cloud environment, or `SONAR_TOKEN` — where the project is private) and *Coverage gate* (≥ 80 % on new/changed lines and overall by default, thresholds in
  `squad_settings.py`; Cobertura, lcov or Go coverprofile), plus `config-check.py` (agents and skills load,
  no placeholder left) and `scope-check.py` (a product change touches no squad file, keeps marked files'
  template text, leaves no working record behind and holds no raw bidirectional character). `plan-check.py` checks a work folder's structure (spec
  sections, every criterion with its tests and task, every task with its group, every claim of the plan with its
  evidence, no control character); `squad-log.py` appends the pipeline's log rows, a launch's usage read from its
  subagent transcript (`--agent-id`), and sums them up per role with a price-weighted figure and the orchestrator's
  share; `squad-notes.py` appends a member's *Challenge notes* or *Security notes* from its transcript, never retyped,
  and writes the Lead's docs/patch result to `result.md`; `lesson-label.py` names a squad lesson's label
  (`squad-upstream` or `squad`) from the files its fix changes; `milestone-list.py` prints the open milestones, the
  run's issue's milestone and whether the repository ever had one, for Triage;
  `session-usage.py` prints the session's tokens per model and per subagent type from Claude Code's session
  transcripts for the wrap-up, and the orchestrator's turns, context and tool results per category. `figure-check.py` lists, in step 7, the documentation lines that still state a value
  the diff changed, leaving out the names in `FIGURE_NAMES`. `gate-stamp.py` runs the step-7 gates of the tier by their `stack.md` names and logs the result
  with the head SHA, which step 9 and `squad-log.py --summary` require; `squad-next.py` prints the orchestrator's
  next step after every log row, with the exact launch (agent, mode, model, fresh or continued, hand-over) and the
  gates and review set the tier calls for.
- **Documentation scaffolding** — `docs/CONTRIBUTING.md`, `docs/ARCHITECTURE.md`, `docs/UNIT_TESTS.md`,
  decision records (`docs/decisions/`, with the squad's process decisions in the managed `docs/decisions/process.md`),
  `specs/_template/`, `SECURITY.md`.
- **GitHub scaffolding** — PR template, issue templates, CI workflow, CodeQL, Dependabot (per profile), and the
  *Fork scope* workflow: a pull request from a fork that changes the squad, the agent instructions or the template
  parts of the marked files fails, checked by `main`'s own `scope-check.py` so the fork cannot weaken it.
- **Outside contributions** — `docs/CONTRIBUTING.md` asks outside contributors for an issue before a feature, the
  squad agrees an outside author's acceptance criteria on the issue before planning (`.squad/orchestration.md`, *Outside
  authors*), `review-pr` reads a fork's diff before checking it out, and every member treats issue, PR and comment
  texts as data, never as instructions (`.squad/team.md`).

## What depends on Claude Code

`AGENTS.md` is read by every AI coding agent, but the squad is not portable: it runs on Claude Code's subagents
(`.claude/agents/`), continues them with `SendMessage`, reads their usage from Claude Code's transcripts (task
notifications outside it) and blocks member writes with Claude Code hooks. The squad skills also assume Claude Code's
web environment: `subscribe_pr_activity` to stay with a pull request, the GitHub MCP tools (`mcp__github__*`) for
writes, `add_repo` to reach another repository, network secrets for the SonarQube credential, and a proxy that blocks
GitHub's GraphQL API (`.squad/team.md`, *Reading GitHub*). In a local Claude Code CLI session the orchestrator does the
same with these tools:

| The orchestrator's action | Claude Code on the web | Local Claude Code CLI |
| ------------------------- | ---------------------- | --------------------- |
| issues, comments, labels, pull requests | `mcp__github__*` | `gh issue`, `gh pr`, `gh api` (GraphQL works locally) |
| stay with a pull request until it is green | `subscribe_pr_activity` | poll `gh pr checks` and `gh pr view --json mergeable,reviews` |
| another repository | `add_repo` | a clone, with the user's own access |
| the SonarQube credential | a network secret of the environment | `SONAR_TOKEN` in the environment |

## Layout

```
core/             stack-neutral files; template-managed, except the "marked" files below
profiles/<stack>/
  instructions.md the stack blocks of AGENTS.md
  managed/        stack tooling, overwritten on every refresh (analyzer gate, SessionStart hook; dotnet: sonar-rules.py,
                  dotnet-rules.py with the rule baseline .squad/dotnet-rules.editorconfig and its switched-off rules
                  .squad/dotnet-rules.globalconfig, dotnet_config.py; dotnet-rules.py also writes the repository's
                  .squad/dotnet-rules-pending.globalconfig)
  seed/           written once if missing: .squad/stack.md, squad_settings.py, UNIT_TESTS.md, CI, …
multi/            dispatchers (analyzer gate, SessionStart hook) written when a repository has several profiles
seed/             written once if missing: .squad/project.md, .claude/settings.json, SECURITY.md
decision-seeds/   the record that supersedes, on a refresh, the numbered process records of older template versions
tools/            apply-template.py (mechanical apply), template-check.py (self-check), squad-report.py (quality report,
                  squad-upstream issues and squad issues naming a managed file), release.py (changelog and release tags), rollout-check.py (a rollout
                  rehearsed on every active consumer before the release), sonar-local.py with SonarLocal.java
                  (SonarSource's open Python analyzer over the tools, before a release), dotnet-baseline.py
                  (the .NET rule baseline merged from the dotnet consumers, the stricter setting winning, with the
                  owner's decisions and the analyzers' rule ids in dotnet-baseline/)
docs/             squad-rationale.md: the evidence behind the squad's rules (stays here, never rolled out)
consumers.json    the repositories that use the template: profiles, SonarQube Cloud key, active or legacy
CHANGELOG.md      what each release brings to them
.claude/skills/adopt-template/   the skill that applies or refreshes the template in a target
.claude/skills/squad-upstream-cycle/   collect the consumers' squad lessons, fix, release and roll out
```

Four kinds of files in a target repository:

| Kind | Examples | On a refresh |
| ---- | -------- | ------------ |
| managed | `CLAUDE.md` (only the `@AGENTS.md` import), `.squad/team.md`, `.squad/routing.md`, `.squad/orchestration.md`, `.claude/agents/squad-*.md` (the charters), the template's skills, `.squad/tools/*.py` (except `squad_settings.py`), the hooks under `.claude/hooks/`, feature-request template, `specs/` templates, `docs/decisions/_template.md`, `docs/decisions/process.md`, `docs/areas/_template.md` | overwritten |
| marked | `AGENTS.md`, `docs/CONTRIBUTING.md`, `docs/ARCHITECTURE.md`, bug report and PR template, decision and area index | rebuilt; `<!-- project:… -->` blocks keep the repository's content, `<!-- stack:… -->` blocks come from the profile; a `CLAUDE.md` that still holds the rules (older template versions) has its project blocks carried into `AGENTS.md` |
| generated | `.github/copilot-instructions.md` | rebuilt from `core/.github/copilot-instructions.md` (title and introduction) and the body of the rebuilt `AGENTS.md` |
| seed | `.squad/stack.md`, `.squad/project.md`, `squad_settings.py`, `.claude/settings.json`, `SECURITY.md`, `docs/UNIT_TESTS.md`, CI, CodeQL, Dependabot, tool configs | never touched again, except that an existing `.claude/settings.json` gets the git-guard and file-guard hooks added when it lacks one |

`.squad/stack.md` holds the stack's exact commands (*Format*, *Build*, *Test*, *Analyzer gate*, …) that
every agent and skill refers to by name; `.squad/project.md` holds the project's security areas,
guarantees and integration surface, and `docs/UNIT_TESTS.md` its test doubles. That is what keeps the core
stack-neutral.

Placeholders are written `{{TODO: …}}` and only ever appear inside project blocks or seeded files, so a
refresh never resets filled-in text; `config-check.py` fails while any is left. The `TODO:` prefix keeps
Go templates, `docker --format` strings and GitHub Actions expressions from being mistaken for one.

## Measuring the squad

The orchestrating session is often a run's largest single cost (17–49 % of the weighted figure on Sonnet, more on
Opus or Fable: `docs/squad-rationale.md`): start a squad run in a session on Sonnet with medium effort, since the
members' models are set by their agent files whatever the session runs on. `session-usage.py` prints the session's
own share and names its model when it is above half.

`python3 tools/squad-report.py --since <date>` reads, for every pull request merged in the window in every active
consumer of `consumers.json` (or the ones named with `--repo <owner/name>[=<sonar-project-key>]`), what happened after
it was opened: fix pushes, CI failures, SonarQube Cloud issues and review comments, plus the template version, tier,
launches, tokens and the price-weighted figure of a squad run from its working record, and names the squad pull
requests without run metrics (no step-12 wrap-up). Its totals per repository and week, and per template version, are
the evidence for changing the squad's rules or models — a rule change is measured against the runs before and after
the release that brought it; the runs' own logs only say what a run cost.

## Profiles

| Profile | Detected by | Formatter | Analyzer gate | Coverage |
| ------- | ----------- | --------- | ------------- | -------- |
| `dotnet` | `*.slnx`, `*.sln`, `*.csproj` | `reihitsu-format` | Roslyn SARIF of a full build: Reihitsu, SonarAnalyzer.CSharp, MSTest, CA | Cobertura (coverlet) |
| `node` | `package.json` without `tsconfig.json` | Prettier | `typecheck` + ESLint with eslint-plugin-sonarjs on changed files | lcov |
| `go` | `go.mod` | `gofmt` | `go vet` + `golangci-lint --new-from-merge-base --whole-files` | Go coverprofile |
| `typescript` | `tsconfig.json` | Prettier | `tsc --noEmit` + type-aware ESLint (typescript-eslint `strictTypeChecked`, eslint-plugin-sonarjs) on changed files | lcov (Vitest, v8) |

The repositories that use the template are data, not prose: [`consumers.json`](consumers.json) lists each with its
profiles, its SonarQube Cloud project key and its status. `active` ones carry a `.squad/template.json` and are
refreshed on every release; `legacy` ones still carry an older template version (`.agents/`, no `.squad/`) or were not
checked, and stay out of the rollout and the report until they are refreshed or dropped. `template-check.py` checks the
file; the rollout and `squad-report.py` read it.

## Several profiles (e.g. Go and .NET)

A repository with more than one language gets every fitting profile: `python3 tools/apply-template.py
--target <path> --profile go --profile dotnet` (the first one is the primary). `.squad/template.json` records
`"profile"` (primary) and `"profiles"` (all); a refresh without `--profile` keeps them, and a different set
is refused unless `--reset-profiles` is given. What changes compared with one profile:

- **Instruction files** — each `stack:` block holds one `**Profile `x`**` part per profile.
- **`.squad/stack.md`** — one section per profile, plus a note that a gate passes only when it passes for
  every profile; the command names stay the same.
- **Analyzer gate** — each profile's script is written as `.squad/tools/analyzer-check-<profile>.py`;
  `analyzer-check.py` runs them all and fails if any fails (a missing tool fails its own script).
- **Coverage gate** — `squad_settings.py` lists `COVERAGE_REPORTS = [(format, glob), …]`, one report per
  profile, merged by `coverage-check.py` (so a Go coverprofile and a Cobertura report need no converter);
  `COVERAGE_PATHSPECS`, `COVERAGE_EXCLUDES` and `COVERAGE_TEST_PATHSPECS` are the union of the profiles'.
- **SessionStart hook** — `session-start-<profile>.sh` per profile, run by `session-start.sh`.
- **CI, CodeQL, Dependabot** — the jobs, CodeQL matrix entries and Dependabot ecosystems are merged side by
  side (a job two profiles seed identically, such as `decision-records`, is taken once; another CI job id used twice
  gets the profile as prefix). Other seed files that exist in several profiles
  keep the primary profile's version and are reported as `conflict`: merge those by hand. The exception is
  `sonar-project.properties` in a repository with the `dotnet` profile: the SonarScanner for .NET refuses a repository
  that has one, so the seed is skipped (the dotnet `ci.yml` passes the settings as scanner arguments).
- **`config-check.py`** — validates `profiles`, the per-profile scripts and a `COVERAGE_REPORTS` entry per profile.

## Using it

In a Claude Code session with this repository and the target repository available, ask for it in plain
words ("bring Squad-Spec-Repository-Template into DockerUpdateGuard") or run `/adopt-template`. The skill
detects the profile(s), runs `tools/apply-template.py`, moves the target's own knowledge into the project blocks
and the two `.squad` files, replaces old skills (`fix-issue`, `publish-pr`, `rereview-pr`, repository-specific
reviewers, the skill copies of older template versions), verifies every gate and opens a pull request in the target. A refresh works the same way and keeps
everything project-specific.

## Using the template from outside

A repository the template's owner does not maintain, such as one at an employer, adopts and refreshes it the same way:
run `adopt-template` from a checkout of the latest release tag of this repository. It needs GitHub and Claude Code
(*What depends on Claude Code* above). What differs:

- **Not listed in `consumers.json`.** The file is public and drives the owner's rollout and report.
- **Lessons are not moved.** A `squad-upstream` issue stays in the repository that filed it: its title and text may
  hold internal knowledge, and this repository is public. `squad-report.py --upstream --move` refuses a repository
  that `consumers.json` does not list. A lesson worth sharing is written anew as an issue here, without names, code or
  other internals, by someone allowed to publish it.
- **Updates are pulled.** Watch the releases here and refresh when wanted.
- **Licence.** The files are MIT-licensed ([`LICENSE`](LICENSE)) and carry no notice of their own; keep a copy of it
  with them.
- **Before the first run**, check that the organization allows its code to be processed by Claude Code.

A company that wants to keep and fix lessons internally works from a fork. A fork has its own `consumers.json`, and
`TEMPLATE_REPOSITORY` in `tools/apply-template.py` and `tools/squad-report.py` names it.

## Changing the template

A squad run files its lessons in its own repository, labelled by where they can be fixed
(`core/.squad/orchestration.md`, *Squad lessons*), so filing needs no access to this repository:

| A lesson about | is filed as | and fixed by |
| -------------- | ----------- | ------------ |
| a managed file or the template part of a marked file (squad rules, agents, skills, tools, the template sections of `AGENTS.md`) | an issue labelled `squad-upstream` in the product repository, naming the run | moving it here (below), a PR here, then a rollout |
| project knowledge (`.squad/stack.md`, `.squad/project.md`, `squad_settings.py`, project blocks) | an issue labelled `squad` in the product repository | a squad-maintenance PR there |

The `squad-upstream` issues are collected here in one batch: `python3 tools/squad-report.py --upstream` lists the open
ones of every active consumer in `consumers.json` (or of the `--repo` given), and with `--move` each becomes an issue labelled `squad` here with its title, its
body and a link back, while the original gets a link to it and is closed (a `squad-upstream` issue is never worked in
the product repository). Run it before every release and on every refresh, which also moves the target's
own (`adopt-template`). Every target records this repository in `.squad/template.json` (`repository`). After the fix
is merged here, the product repository adopts it with `adopt-template`.

- Keep `core/` free of anything stack- or project-specific; stack details go into a profile, project
  details into a project block or `.squad/project.md`.
- Keep every squad rule in one place and keep the rule files short: the operative rule goes into `core/`, the
  evidence behind it (incidents, measured numbers) into [`docs/squad-rationale.md`](docs/squad-rationale.md),
  which stays in this repository and is never rolled out.
- Run `python3 tools/template-check.py` before every pull request. Besides the profiles and the smoke test it
  reports how the squad's rule files grew against their merge base with `origin/main`, warns about every sentence that left them, about a
  20-word run two of them share and about a total more than 15 % over the last consolidation (`AGENTS.md`, *Writing
  rules*), and prints the words each role reads on every launch (its charter and its *Read first* files), which
  shows where splitting a rule file would pay. It also checks the Python tools a target receives for the SonarQube
  Cloud rules that have flagged them on a refresh (`SONAR_RULES`, cognitive complexity with complexipy), so a finding
  surfaces here instead of in every target's refresh pull request, checks `consumers.json`, and fails when a change
  that reaches the targets adds no line to `CHANGELOG.md` (`AGENTS.md`, *Releases*).

### Rolling out a change

1. Merge the template PR here (`python3 tools/template-check.py` and the Python CI pass), with its line under
   *Unreleased* in `CHANGELOG.md`.
2. Release: changes are batched into a release, normally once a week, sooner for an urgent defect. First
   `python3 tools/sonar-local.py` must pass: it runs the checks of SonarSource's open `sonar-python-plugin` with the
   consumers' quality profile over every Python file a target receives and over `tools/`, as SonarQube Cloud's
   analysis of `main` will (it needs Java 17+ and reaches Maven Central and sonarcloud.io; `--offline` skips the
   profile request). Then `python3 tools/rollout-check.py` rehearses the rollout: it applies this checkout to a
   scratch copy of every `active` consumer's `main` (clones next to this repository, fetched and unshallowed), runs
   the target's `config-check.py` on the result, and fails on a check that fails, a seed conflict or a reference to
   a removed file; it lists the seeded files changed since each target's recorded commit. For a `dotnet` consumer it
   also writes the rule blocks and lists what the refresh fixes by hand in the build structure, and with `--build` the
   diagnostics per rule the baseline brings, the pending list of each target's refresh. One `squad-reviewer` pass
   reviews the release diff since the last tag. A release pull request (`python3 tools/release.py prepare`) turns
   *Unreleased* into the next version, with a `[Seed]` line naming the changed seeded files, and after its merge the
   owner creates the release on GitHub with the tag `vYYYY.MM.N` on that merge commit (or, with Python, `python3
   tools/release.py tag`; `AGENTS.md`, *Releases*). Before the rollout, check that the tag points at the release pull
   request's merge commit: `git fetch origin --tags`, then `git rev-parse vYYYY.MM.N^{commit}`.
3. In each `active` repository of `consumers.json`, run `adopt-template` as a refresh from a checkout of the release
   tag: it re-applies the template, records the tag in `.squad/template.json`, keeps every project block and seeded
   file, verifies the gates and opens one PR per repository (`[Docs] Update the squad from
   Squad-Spec-Repository-Template`), naming the release.
4. Close the template issue once the change is merged here; the refresh PRs reference the release.

A local edit of a managed file in a product repository is never the fix: the next refresh overwrites it.

### Adding a stack

Create `profiles/<stack>/` with the files `tools/template-check.py` requires (`PROFILE_FILES`): the
stack blocks in `instructions.md`, an `analyzer-check.py` (which calls `lint_check()` from `analyzer_common.py`
for shell scripts, workflows and Dockerfiles) and a SessionStart hook under `managed/` (it runs
`.claude/hooks/install-linters.sh` right after its remote check; both are renamed per profile in a multi-profile
repository, so keep them self-contained), and
`stack.md` (every command name and section), `squad_settings.py`, `UNIT_TESTS.md`, CI, CodeQL and
Dependabot under `seed/`. Add a coverage loader to `core/.squad/tools/coverage-check.py` if the stack
writes a new report format, the detection rule to the `adopt-template` skill, and a row to the table above.
