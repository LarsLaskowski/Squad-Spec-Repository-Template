# AGENTS.md — Squad-Spec-Repository-Template

Guidance for AI coding agents working in this repository: Codex, Kimi Code and GitHub Copilot's coding agent
read this file directly, Claude Code through the `@AGENTS.md` import in [`CLAUDE.md`](CLAUDE.md).

## What this repository is

Squad-Spec-Repository-Template: the shared squad, AI-agent rules and scaffolding that `adopt-template` applies
to the other repositories. It contains no product code. See [`README.md`](README.md) for the layout (`core/`,
`profiles/`, `multi/`, `seed/`, `decision-seeds/`, `tools/`).

## Golden rules

- **Never commit or push to `main`** — every change goes through a separate branch and a pull request.
  Commits and pushes to a feature branch are always allowed; force-pushing, deleting branches and creating
  tags need explicit user approval.
- **Pull requests are opened only when the user asks** (running `adopt-template` counts as asking for the
  PR in the target repository).
- **`core/` stays stack- and project-neutral.** Commands are referred to by their name in
  `.squad/stack.md` (*Format*, *Build*, *Analyzer gate*, …), project knowledge by `.squad/project.md` or a
  `<!-- project:… -->` block. Stack details belong in `profiles/<stack>/`.
- Run `python3 tools/template-check.py` before every pull request, with `complexipy` installed at the version CI
  pins (`pip install complexipy==9.0.0`, `.github/workflows/python-ci.yml`; another version counts differently) so
  it also checks the cognitive complexity of the tools a target receives; it must pass. It also
  checks those tools for the SonarQube Cloud rules a refresh has tripped before (`SONAR_RULES`); when a refresh
  brings a new Sonar finding in a template-managed file, fix it here and add its rule to that check.
  CI also runs SonarQube Cloud's own analysis of these tools (`sonarqube` job, `sonar-project.properties`); fix a
  finding there before merging and add its rule to `SONAR_RULES` where `template-check.py` can detect it.
- A lesson from a squad run in another repository that concerns a template-managed file is fixed here and
  rolled out with `adopt-template`, never patched in the target only.
- **Every squad rule lives in exactly one place** (mostly `core/.squad/routing.md`, `core/.squad/orchestration.md`
  for what only the orchestrator does, and `core/.squad/team.md`); other files point to it. The evidence behind a
  rule (incidents, measured numbers) goes into `docs/squad-rationale.md`, which no target receives. How the rule
  files are kept from growing without losing a rule: *Writing rules*.

## Releases

The targets receive the template by release, so every squad run can be traced to the template version it ran under:

- A pull request that changes what the targets receive (`core/`, `profiles/`, `multi/`, `seed/`, `decision-seeds/`,
  `tools/apply-template.py`) adds one line under `## Unreleased` in `CHANGELOG.md`: `- [Area] what changes for the
  targets (#issue)`. `template-check.py` fails without it.
- A rule text that states how an outside tool behaves (an analyzer rule id, a CLI option, a version) carries its
  evidence in the pull request: the output of that tool in a consumer's build or a probe with the consumers' versions.
- Releases are batched, normally once a week, sooner for an urgent defect. Before a release, `python3
  tools/sonar-local.py` runs SonarSource's open Python analyzer with the `python:` rules of the consumers' quality
  profile over every Python file a target receives and over `tools/` (Java 17+, network to Maven Central and
  sonarcloud.io); it must pass, and a finding is fixed in a pull request of its own first, its rule added to
  `SONAR_RULES` where `template-check.py` can detect it. SonarQube Cloud's pull request analysis can miss what the
  analysis of `main` reports after the merge. Then the release is rehearsed, so a refresh never stops on what the
  release brought: `python3 tools/rollout-check.py` applies `main` to a scratch copy of every `active` consumer and
  must pass; one `squad-reviewer` pass (the charter `core/.claude/agents/squad-reviewer.md`, the review every refresh
  runs) reviews `git diff <last tag>..origin/main` over what the targets receive. A failing `rollout-check.py` and a
  blocking review finding are fixed in a pull request of its own first, and the rehearsal then starts again. A
  finding blocks when the last release handled a realistic input right and `main` handles it wrong, shown by a run or
  a probe; every other finding (an open case of a heuristic, a gap the last release had too, a wording) becomes a
  `squad` issue for the next cycle and does not hold the release. A release pull request
  (`[Docs] Release vYYYY.MM.N`) made with `python3 tools/release.py prepare` turns *Unreleased* into the version's
  section. After its squash merge, the owner creates the release on GitHub (*Releases*, *Draft a new release*): a new tag `vYYYY.MM.N` on
  `main` at that merge commit, the version's `CHANGELOG.md` section as its notes; no local tool is needed, and the
  rollout reads this lightweight tag like an annotated one. With Python, `python3 tools/release.py tag` checks the
  checkout of `main` and prints the commands for an annotated tag instead. A fix that goes into a release whose pull
  request is merged but not yet tagged adds its line to that version's section (`template-check.py` accepts it there
  until the tag exists), and the release is created at the fix's merge commit instead. A tag is created only by the
  owner or with the owner's explicit approval (*Golden rules*).
- The rollout refreshes every `active` repository of `consumers.json` from a checkout of the release tag, so
  `.squad/template.json` records it (`README.md`, *Rolling out a change*). A new consumer, or one that turns legacy
  or is dropped, is a change of `consumers.json`.

## Writing rules

Every member reads the rule files it is pointed to on every launch, so a rule text says what to do or not do, and when,
and nothing else. A reason in a half sentence stays when it keeps the rule from being misread or worked
around; so does an example of the case the rule exists for. Leave out: a rule repeated from another file (point
to it), the history of how it came about, incident reports and measured numbers (they go to
`docs/squad-rationale.md`), and sentences that change nothing a member does. What only the orchestrator does goes
into `core/.squad/orchestration.md`, which the members need not read.

A lesson about a deterministic step — one a script can decide from the log, the work folder, the diff or `stack.md`
(a model, a continuation, a gate run, a skipped step, a review set) — is fixed in a tool where a tool can check it
(`squad-next.py`, `gate-stamp.py`, `squad-log.py`, `plan-check.py`, …), and the rule text it replaces becomes a
pointer to that tool. Prose is for what needs judgment.

There is no word budget: a rule is never cut to make room for another. `template-check.py` reports instead:

- how many words each changed rule file gained or lost against its merge base with `origin/main`, and the total against
  `RULE_WORDS_BASELINE`, the size after the last consolidation — information for the PR description;
- every sentence that left the rule files (found in none of them any more) — the PR description says for each
  where it moved or why it goes;
- a run of 20 words two rule files share — the copy becomes a pointer, or the PR says why both stay.

Rule text is shortened only in a consolidation PR of its own, which `template-check.py` asks for once the total is
more than 15 % over the baseline: a reviewer checks every removed sentence for a rule or a reason that would be
lost, and the PR sets `RULE_WORDS_BASELINE` to the new total.

## Commit messages and pull requests

- Subject line: one summary of **no more than 80 characters**, no trailing period, not in the first
  person; a body only where the subject does not explain the change.
- PR title `[area] Description` (areas: `Core`, `Profile`, `Tools`, `Skill`, `Docs`), description of 3–5
  sentences, both in **English**. Pull requests are merged with *Squash and merge*, so the PR title and
  description are what reaches `main`.

## Skills

- `adopt-template` — apply or refresh the template in a target repository and open a PR there.
- `squad-upstream-cycle` — collect the squad lessons of every active consumer, move them here, fix them in one PR,
  prepare the release PR and, once the owner has created the release, roll it out to every active consumer.
