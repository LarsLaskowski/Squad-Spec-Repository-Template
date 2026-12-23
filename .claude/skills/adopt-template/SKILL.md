---
name: adopt-template
description: Use when the user wants to bring the Squad-Spec-Repository-Template squad and Claude Code rules into another repository, or to refresh a repository that already uses them. Detects the stack profile, applies the template with tools/apply-template.py, moves the repository's own knowledge into the project sections, .squad/stack.md and .squad/project.md, replaces old skills, verifies everything and opens a pull request in the target repository.
---

# Adopt Template

Bring Squad-Spec-Repository-Template into a **target repository**, or refresh it there. You run in a session
that has both this repository and the target cloned. Invoking this skill is the user's approval for opening
the pull request in the target repository at the end (step 10) — nothing else.

Rules that hold throughout:

- **Never commit to `main`** of the target. Work on a new branch off its latest `main`
  (`adopt-project-template`, or `update-project-template` for a refresh — or the branch the session
  prescribes). Commit and push to that branch after every completed step.
- **Never lose the target's knowledge.** Everything project-specific in the files the template replaces —
  overview, architecture, commands, conventions, guarantees, security notes, review checklists in old
  skills or agents — ends up in a project block, `.squad/stack.md`, `.squad/project.md`, `docs/` or a kept
  file. Deleting is only allowed for content the template now covers word for word in meaning.
- **Template-managed files are not edited in the target** (`.squad/orchestration.md`, *Template-managed files*).
  If one does not fit the target, stop and fix it here in Squad-Spec-Repository-Template first, then re-apply.
- Everything written into the target is in **English**.

## Steps

1. **Target and branch.** Clone the target if needed, `git fetch origin main`, and create the work branch
   off `origin/main`. Read its `AGENTS.md`, `CLAUDE.md`, `.github/copilot-instructions.md`, `README.md`, `docs/`, `SECURITY.md`, `.claude/`, `.agents/`, `.github/` and its build
   files before changing anything.
   If `.squad/template.json` exists, this is a **refresh**: note its `tag`, `commit` and `profile`/`profiles` (older
   records without `repository` or `tag` get them on this run), for a target listed in `consumers.json`, move its open `squad-upstream` issues here
   (*Updating the template itself*) and continue with step 3. Seeded files are not
   refreshed, so on a refresh compare the target's `.squad/stack.md`, `.squad/project.md` and `squad_settings.py`
   with the seeds (`git -C <template> diff <old commit>..<tag> -- seed profiles/<profile>/seed`; the `[Seed]` line of
   each release section since the recorded tag names the files) and carry over
   changed commands, settings and rule sentences by hand (a *Format* row still labelled "Code Officer only"
   becomes "in the squad: by the member that changed the files, `.squad/team.md`"). A setting the target's
   `squad_settings.py` lacks is added with the seed's comment and default: `SPEC_APPROVAL = "lead"` (who approves a
   feature's spec) unless the user asks for `"pm"`, the size limits `PLAN_MAX_WORDS` per tier, `SPEC_*` and
   `SMALL_FEATURE_CRITERIA`, and `FIGURE_TRIVIAL` and `FIGURE_EXCLUDES` of `figure-check.py`; a value the target
   already sets stays. The size warnings' settings are the apply step's (step 3): it adds the ones the file lacks and
   removes the retired `PROJECT_MAX_WORDS`; each `dropped` line of its output (a value the target had set) goes into
   the PR description. The same holds
   for `docs/UNIT_TESTS.md`: a section the seed gained (e.g. *Criterion ids*) is added to the target's test document,
   adapted to its test framework; and for the structure of `project.md`, a pointer file: its introduction and the
   section texts that say what an entry holds. A *Test doubles* section still in the target's `.squad/project.md`
   moves once, verbatim and unshortened, into `docs/UNIT_TESTS.md`: as the seed's *Test doubles* section (its
   introduction from the seed) where the test document has none, else its rows merged into the existing section,
   which keeps its own rules and loses only a sentence that points to `.squad/project.md`; every other pointer to
   `.squad/project.md` (*Test doubles*) in the target follows it. The PR description lists the words of
   `.squad/project.md` and of the *Test doubles* section after the refresh as `python3 .squad/tools/config-check.py
   --project` prints them (never `wc -w`, which counts differently), so their growth stays visible from release to
   release. The size warnings of `config-check.py` are not
   worked in the refresh; list them in the PR description. An entry-form or growth warning of `.squad/project.md` or
   *Test doubles* gets no issue: the next product PR that touches the entry fixes it (`.squad/routing.md` there,
   *Scope of a product PR*); splitting the records and area documents the warnings name is a documentation change of
   the product (file an issue for it). The same diff
   covers
   `seed/.claude/settings.json`: the apply step adds each squad `PreToolUse` hook the target's
   `.claude/settings.json` lacks (`git-guard.py`, and `file-guard.py` for targets adopted before it; step 8), and any
   other change to the seed's hooks is carried over by hand.
   A `docker` entry of the seed's `.github/dependabot.yml`, seeded or carried over, is kept only for a Dockerfile whose
   `FROM` lines name the image itself: Dependabot does not read an image named through a build argument (`FROM
   ${BASE_SDK}` with the image in an `ARG` default), so for such a Dockerfile the entry goes and the target's
   `.squad/stack.md` (*Toolchain*) says how those images stay current: a floating tag (`10.0-…`) or digests refreshed
   by hand.
2. **Profile.** Detect the stack: `*.slnx`/`*.sln`/`*.csproj` → `dotnet`, `go.mod` → `go`,
   `tsconfig.json` → `typescript`, `package.json` without `tsconfig.json` → `node` (a repository already on
   `node` keeps it on a refresh). If several match and each is product code (e.g. a Go agent and a .NET
   backend), use all of them — pass `--profile` once per profile, the main product code first; a profile
   that only builds tooling or a client the main profile already covers stays out. Say which you chose and
   why. On a refresh keep the recorded `profiles`: run without `--profile`. If none matches, stop: a new
   profile has to be added to Squad-Spec-Repository-Template first (see `README.md`, *Adding a stack*).
3. **Apply.** First, on a first adoption, move documents the template expects under `docs/` but the target
   keeps elsewhere (e.g. a root-level `ARCHITECTURE.md` or `CONTRIBUTING.md`) there with `git mv` and fix
   every link to them: the apply step then backs them up like any other marked file, and their content
   lands in the template's file instead of living twice. Then, from the template repository's root, on a checkout
   of its latest release tag (`git fetch origin --tags`, `git checkout <tag>`: the tag and its commit are recorded in
   `.squad/template.json`, and a change not yet released waits for its release, `AGENTS.md` there, *Releases*;
   before the template's first release, an up-to-date `main`, recorded with `"tag": null`), run
   `python3 tools/apply-template.py --target <path> [--profile <profile> …] --dry-run`, read the list, then run
   it without `--dry-run`. Keep the output: it names the backed-up files, the skipped seeds (name them in
   the PR description — e.g. a `.gitattributes` an existing repository should get in a change of its own)
   and the files in template-owned folders the template does not know, the retired files it removed (the
   skill copies an older template version wrote) and the *Process records* step 8 retires. The rules live in `AGENTS.md`; `CLAUDE.md` is managed and only
   imports it. A `CLAUDE.md` that still holds the rules (it has project blocks: an older template version) has
   its project blocks carried into `AGENTS.md`; a hand-written `CLAUDE.md` or `AGENTS.md` without project markers
   is backed up like a marked file (step 4). With several profiles it also lists `conflict` seeds (a file two profiles both seed that the merge cannot combine, e.g. `sonar-project.properties`): merge those by hand.
   `.github/copilot-instructions.md` is generated from the rebuilt `AGENTS.md` (its own title and introduction,
   then the body of `AGENTS.md` without Claude Code `@` import lines); a target whose file was removed by an
   earlier refresh gets it back, and a hand-written one without project markers is backed up like a marked file
   (step 4). After step 4 changed a project block of `AGENTS.md`, run the apply step once more (or make the same
   change in `.github/copilot-instructions.md`) so the two bodies stay identical.
   The output ends with **References to removed files**: every line of the target (project blocks, `README.md`,
   `docs/`, `*.sln`/`*.slnx`/`*.csproj`, workflows, …) that still names a retired file. The apply step never
   rewrites those files (decision records under `docs/decisions/` are not listed: they state history, and a
   released one is append-only), so fix every listed line by hand — link the replacement (`AGENTS.md`,
   `.claude/agents/squad-*.md`, `docs/decisions/`) or drop it — and rerun the apply step until the list is
   empty; step 9 is not reached before.
4. **Move the knowledge into the project blocks** (first adoption; on a refresh only check that nothing
   new needs a block). For every file backed up under `.git/adopt-template/backup/` in the target, move its
   project-specific content into the matching `<!-- project:begin … -->` block of the new file:
   - instruction files (a backed-up `CLAUDE.md`, `AGENTS.md` or `.github/copilot-instructions.md`), all into
     `AGENTS.md`: *overview*, *architecture*, *configuration*, *code-style* (only what goes beyond the stack
     block); a Claude Code `@path` import line moves along — Claude Code follows it through `CLAUDE.md`'s import,
     and the Copilot mirror leaves it out;
   - `docs/CONTRIBUTING.md`: *getting-started*, *areas* (the PR title areas), *releases*, *stability*,
     *license*;
   - `docs/ARCHITECTURE.md`: *architecture* (normally the whole former document, minus a former
     "development process" section the template now provides);
   - `.github/ISSUE_TEMPLATE/bug_report.md`: *environment*, *logs*;
   - `.github/pull_request_template.md`: *checklist* (project-specific checklist items, e.g. a UI section);
   - `docs/decisions/README.md`: *index* (the existing table rows);
   - `docs/areas/README.md`: *area-index* (the areas of the project, one row each; empty on a first adoption —
     the areas are defined with the project, see `docs/areas/README.md`).
   `SECURITY.md` is seeded, not rebuilt: an existing one stays as it is; a new one gets its placeholders
   filled; on a refresh, remove `<!-- project:… -->` markers left in it from older template versions. A pull
   request or issue template under another name or case (e.g. `.github/PULL_REQUEST_TEMPLATE.md`) is merged
   into the template's file and removed — GitHub would otherwise pick one at random, and the two names
   collide on case-insensitive file systems.
   Links in `AGENTS.md` are repository-rooted (`/docs/ARCHITECTURE.md`, `/.squad/stack.md`); write the project
   blocks the same way.
   Replace every `{{TODO: …}}` placeholder — they only occur inside project blocks and seeded files, so a
   refresh never brings them back. Rules that the stack or core sections already state are dropped from
   the project blocks rather than kept twice.
5. **Fill `.squad/stack.md` and `.squad/tools/squad_settings.py`** from the target's real build: versions,
   solution or module name, layout, every command, coverage paths, and the generated files whose values
   `figure-check.py` should not read (`FIGURE_EXCLUDES`). Run each command once to prove it
   works. Where the profile expects a tool the target does not have yet (e.g. ESLint with
   eslint-plugin-sonarjs, Prettier and the npm scripts `format`, `format:check`, `lint`, `typecheck`,
   `coverage:lcov` for `node`; the same scripts with typescript-eslint's type-aware configs, Vitest and
   `@vitest/coverage-v8` for `typescript`; Reihitsu or SonarAnalyzer.CSharp for `dotnet`), add it — a new dev
   dependency is part of this PR and is named in its description. If adding it would change a lot of
   unrelated code (a formatter's first run), keep the gate limited to changed files and say so in the PR.
   With the `dotnet` profile, every .NET repository builds with the template's rules and one build structure. On
   adoption and on every refresh:
   - `python3 .squad/tools/dotnet-rules.py` writes the rule baseline into the `squad:dotnet-rules` blocks of
     `.editorconfig`; then `python3 .squad/tools/sonar-rules.py` writes the `squad:sonar-rules` block from the
     project's SonarQube Cloud C# profile (a target without the markers gets them; a sentence of its `stack.md` that
     calls a rule one "no local analyzer reports" is corrected). NOT CHECKED (no access to sonarcloud.io) is named in
     the PR description.
   - The image build sees both global configs, `.squad/dotnet-rules.globalconfig` and the
     `.squad/dotnet-rules-pending.globalconfig` that `dotnet-rules.py` writes: a Dockerfile that copies files by name
     copies them into the build stage, a `.dockerignore` that leaves out `.squad/` lets both in
     (`!.squad/dotnet-rules.globalconfig`, `!.squad/dotnet-rules-pending.globalconfig`), and the target's *Image build
     check* reproduction copies them too; `dotnet_config.py` reports a Dockerfile or `.dockerignore` that keeps one out.
   - A build-file item the seeds gained since the recorded tag is carried over the same way as the other seeds (step 1):
     the two `GlobalAnalyzerConfigFiles` items of `Directory.Build.props`, which `dotnet_config.py` asks for, are such
     items.
   - *Format*, *Build* and the *Analyzer gate* run over the whole code: findings the refresh can fix mechanically are
     fixed in its PR, every other rule gets an issue in the target and a `DOTNET_RULES_PENDING` entry, both named in
     the PR description (`tools/rollout-check.py --build` lists them per rule before the release). That includes a
     rule *Build* passes with: one the baseline sets to `suggestion` (the Reihitsu size limits RH2008, RH2009 and
     RH2111, `var` for IDE0007) still fails the *Analyzer gate* of every later change that touches a file breaking it.
     The gate's run lists every rule the code breaks without an entry.
   - A pending rule's findings in a file the PR touches are new issues to SonarQube Cloud, also on lines the PR does
     not change, and keep the PR in draft (step 10) until they are fixed. A mechanical fix, a formatter fix included,
     in a file with pending findings therefore brings all of them in, and fixing one can make more (a method made
     static turns its callers into CA1822 findings): fix such a file completely, or leave it to the pending rule's
     issue when the fix is not needed.

   The first refresh to the shared baseline (no `squad:dotnet-rules` block yet) first brings the target onto the
   structure `dotnet_config.py` checks in the gate, before that gate runs; it changes no value of the target framework,
   the SDK or a package:
   1. `Directory.Build.props` and `Directory.Packages.props` take the form of the seeds (`profiles/dotnet/seed/`): the
      target framework the projects use and the required switches move into `Directory.Build.props` and out of every
      project file (a platform such as `net11.0-windows` stays in its project), a `Version` on a `PackageReference`
      moves into `Directory.Packages.props`; the project's own properties and packages stay, with their comments.
   2. `.editorconfig` loses every rule and code-style option it set for every C# file outside the blocks (the baseline
      holds the stricter of them); its sections of paths (generated code, migrations) move after the paths block. Rule
      sets and their `CodeAnalysisRuleSet`, rules in `NoWarn` and assembly-wide `SuppressMessage` go; a rule they kept
      off is fixed or becomes pending, an S1125 entry simply goes.
   3. The tool manifest moves to `.config/dotnet-tools.json` with `reihitsu.cli` at the version of Reihitsu.Analyzer,
      and `.gitattributes` checks C# files out with CRLF. Git stores them with LF either way, so the files already
      checked out get CRLF by a fresh checkout (`git rm -rq --cached . && git reset -q --hard`, with nothing
      uncommitted); only files committed with CRLF change in the index, in a commit of its own (`git add --renormalize .`).
   4. The project blocks of `AGENTS.md` (*configuration*, *code-style*) and the target's `stack.md` describe the new
      setup; a decision record that states a rule the baseline changes is superseded (or edited, if unreleased).
   Test docs under another name (e.g. `docs/TESTS.md`) are renamed to `docs/UNIT_TESTS.md` with `git mv`
   and every link updated; the profile's seed is only used when the target has no test document, and an
   existing one gets the *Code coverage*, *Test doubles* and checklist sections of the seed merged in.
6. **Fill `.squad/project.md`** from `ARCHITECTURE.md`, `SECURITY.md`, the README configuration table, the
   decision records and old review skills or agents: concrete security areas, guarantees with their
   decision records and the integration surface (what must change together), and the test doubles into
   `docs/UNIT_TESTS.md` (*Test doubles*) — as pointers, the way its introduction says: values, limits and sequences
   stay in the document they came from (an area document, `ARCHITECTURE.md`, `README.md`), which the entry links. On a
   first adoption, also read `git diff HEAD` of the **managed** files the apply step overwrote — a
   repository that already had a squad keeps its project knowledge there (e.g. the integration-surface
   sweep in an old `squad-reviewer.md`, project names in old charters or the PR template) — and carry that
   knowledge into `project.md` or `stack.md` before it is lost.
7. **Old skills and agents** (the "not part of the template" list): fold their project-specific content
   into `project.md`, `stack.md` or `docs/`, then delete the ones the template replaces — `fix-issue` →
   `squad-issue`, `publish-pr`/`create-pr` → `create-pr`, `rereview-pr`/`review-pr` → `review-pr`, a
   repository-specific reviewer agent → `squad-reviewer`. A genuinely project-specific skill stays under
   `.claude/skills/`; a copy of it under `.agents/skills/` or `.github/skills/` is deleted. Copilot custom agents
   (`.github/agents/`) and path instructions (`.github/instructions/`) stay; align their rules with `stack.md`
   where they contradict it.
8. **Decision records, settings, CI.**
   - The squad's process decisions are the managed `docs/decisions/process.md`, which the apply step writes and
     every refresh overwrites: no number, no index row, and no record in the target for a change to them. The
     records that carried them before are retired once, here: the ones the apply step lists under *Process
     records* (numbered from `decision-seeds/` by older template versions, and the records that supersede or
     amend one, all still in force) and, on a first adoption, a record of the target's own that only states what
     `process.md` now decides (what a product PR may touch, where squad lessons go, how pull requests merge). A
     listed record marked "supersedes or amends" that states a rule of the project's own stays, and so does every
     record its *Supersedes* names. A listed record marked "also names …" (the project extended a seeded record in
     place, its source names an issue next to the template) is split first: a new record (next free number) carries
     the project's own rules with that issue as its source, links to that part point at it, and the seeded record is
     then retired with the others; a released seeded record is also listed under the new record's *Supersedes* and
     takes the status `Superseded by` the new record (one number only, though the record that moved the process
     decisions lists it too), while an unreleased one is deleted and the new record supersedes nothing. Of the
     others, an unreleased one (no release tag contains it) is deleted with its index row, together with every unreleased record it supersedes (a chain from before the first release),
     and every link to them points at `process.md`. When a released one is among them, or a released
     record's `Superseded by` names a deleted one, one record from `decision-seeds/process-decisions-moved.md`
     (next free number, date today) lists all those under *Supersedes*, and each of them gets the status
     `Superseded by NNNN`; a released record superseded by another released one stays as it is. Run
     `decision-check.py`; afterwards the apply step lists only the records kept as the project's own.
   - `.claude/settings.json`: make sure the SessionStart hook entry for `.claude/hooks/session-start.sh`, the
     PreToolUse `Bash` hook running `.claude/hooks/git-guard.py` and the PreToolUse
     `Write|Edit|MultiEdit|NotebookEdit` hook running `.claude/hooks/file-guard.py` exist, as in the template's
     `seed/.claude/settings.json` (the apply step adds a missing PreToolUse hook; a `conflict` for
     `.claude/settings.json` means adding them by hand); keep every other hook. `config-check.py` fails while one
     is missing.
   - The file guard lets the Tester write only the test paths (`COVERAGE_TEST_PATHSPECS` in `squad_settings.py`, by
     default its `COVERAGE_EXCLUDES`) and `docs/UNIT_TESTS.md`: when the target keeps test files elsewhere (fixtures,
     test data, a test project file) or tests a second stack (a web app's `*.spec.ts` beside a .NET backend: find
     them with `git ls-files`), set `COVERAGE_TEST_PATHSPECS` to every test location, the default's patterns
     included, and name the guard and that setting in the PR description.
   - CI: an existing workflow is kept. Add only what the template's decisions need — e.g. excluding
     `.squad/**` and `.claude/**` from the coverage measure of the code analysis — and the seed's `decision-records`
     job when the workflow lacks it, with the job added to the `needs:` of an aggregate job (`ci-success`) the target
     has; a CI change, so name it in the PR description for Security's review. When this PR adds the job and no
     aggregate job that needs it is a required check of `main`, also ask the user to make *Decision records* a
     required check of `main` (repository settings; a pull request cannot set it).
   - `.github/workflows/fork-scope.yml` (seeded when missing, also on a refresh): name it in the PR description.
     When this PR adds the file (a first adoption, or a refresh of a target without it), also ask the user to make
     *Scope of a fork pull request* a required check of `main` and to require approval for workflow runs of outside
     contributors (repository settings, *Actions*); neither can be set from a PR. A refresh that leaves the file in
     place does not ask again: the settings are made once.
     In a public target the workflow runs only with an Actions policy that allows `pull_request_target` for it (GitHub
     blocks that event in public repositories by default since 2026-12-02, and every run then ends in
     `startup_failure`, a failure mail for each pull request): ask the user for a policy in *Settings*, *Actions*,
     *Policies*, enforcement *Active*, targeting only the workflow path `.github/workflows/fork-scope.yml`, with
     *Restrict events* allowing `pull_request_target` alone and *Restrict actors* off. When the target already has
     the file, ask once as well if its `fork-scope.yml` runs end in `startup_failure`.
   - `.squad/decisions.md`, `.squad/agents/*/history.md` and `.squad/agents/*/charter.md` from older template
     versions are removed by the apply step (the charters now live in `.claude/agents/`; nothing read or wrote
     the other two, process decisions are in `docs/decisions/process.md`). An entry in `decisions.md` that is
     still worth keeping becomes a decision record.
9. **Verify** in the target, once the apply step lists no reference to a removed file (step 3):
   `python3 .squad/tools/config-check.py` passes (no placeholder left, `AGENTS.md` and
   `.github/copilot-instructions.md` identical from the first `##` heading on, `CLAUDE.md` importing `AGENTS.md`), then
   *Restore*, *Format check*, *Build*, *Analyzer gate*, *Test with coverage* and *Coverage gate* from the
   new `stack.md`. A gate that fails on code this PR did not change is reported in the PR description and to
   the user. One exception: when overall coverage is below the threshold before this PR, set
   `COVERAGE_OVERALL_THRESHOLD` in `squad_settings.py` to the current overall value (rounded down) so the
   *Coverage gate* holds the line from here on, and say so in the PR; it is raised towards 80 as coverage
   improves and never lowered again. Then run the
   target's `squad-reviewer` agent (round 1, full) on the diff and fix its blocking findings; later rounds
   review only the delta.
10. **Pull request** in the target, opened as a draft (`draft: true`), from its
    `.github/pull_request_template.md`: title `[Docs] Adopt the Squad-Spec-Repository-Template squad and agent rules` (refresh:
    `[Docs] Update the squad from Squad-Spec-Repository-Template`), a description naming the release (its
    `CHANGELOG.md` section) and what was added, replaced,
    moved and deleted, the profile, new dev dependencies, and any gate that fails for reasons outside this PR.
    Label it `ignore-for-release` (`issue_write`, `labels`): it changes the squad and the agent rules, not the product,
    so the target's generated release notes leave it out (its seeded `.github/release.yml` excludes the label). A target
    without the label gets it first, under that name. The same label goes on every other pull request this skill opens
    or asks for in the target.
    Subscribe to the PR's activity and stay with it until it merges cleanly, CI is green and the code
    analysis lists no new issue, then mark it ready for review (the target's `.squad/orchestration.md`, *Draft
    until green*). Read its mergeability on every look at the PR: a conflict with the target's base branch
    keeps CI from starting and is merged and resolved first (*Merge conflicts* there).
11. **Report** to the user: target, profile, PR URL, deleted and kept skills/agents, open issues (e.g.
    coverage below the threshold), and any template change you had to make here first.

## Updating the template itself

A lesson about a template-managed file arrives as a `squad-upstream` issue in a target (squad runs file their
lessons in their own repository) and is moved here as a `squad` issue: `python3 tools/squad-report.py --upstream`
lists the open ones of every active consumer in `consumers.json` (or of the `--repo` given), `--move` moves them in one batch (a new issue here with the title, the
body and a link back; the original gets a comment linking it and is closed). It also lists the open `squad` issues that
name a managed file: show them to the user, who decides for each whether it moves here (the same way, by hand) or stays
local; `--move` never moves them. An issue of a repository `consumers.json` does not list is never moved, by hand
either (README, *Using the template from outside*). Without `gh` write access, move each the
same way with the GitHub tools. A lesson is fixed here: change `core/` or the profile, run
`python3 tools/template-check.py`, open a PR here with its `CHANGELOG.md` line, and once a release contains it refresh
every active target of `consumers.json` with this skill (README, *Rolling out a change*).
