# Squad rationale

Why the squad's rules are the way they are. The rules themselves live once each in `core/` (mostly
`core/.squad/routing.md` and `core/.squad/team.md`) and are rolled out to every target repository; this
document stays in the template repository, so the evidence behind a rule never costs a squad member a word of
its context. Each section names the rule and where it lives. Change a rule there, and record new evidence for
it here.

## Security plan review follows the security areas (routing.md, Tiers)

Security reviews the plan whenever *Security areas touched* is not "none", whatever the tier, and reviews the
diff only on tier `security`. Across the squad's first 75 runs about 80 % were `security`, because nearly every
change touches a security area — while the Security diff review found little that the plan review and the
Reviewer had not. The plan review, in contrast, found real defects in 45–73 % of the runs that had it. So the
plan review follows the security areas, and the diff review stays with the changes to a control itself.

## A patch runs only the gates its files need (routing.md, Gates of a patch)

A `patch` is small by definition — a few exact edits, no logic change — so its step 7 runs the checks its
files need and nothing else. The complete analysis, and for a `patch` without production code the full suite
and the overall coverage figure, are left to CI on the draft pull request.

## No Coverage gate for a change without code (routing.md, Changes without production or test code)

A change that touches no production or test code cannot alter coverage, so the *Coverage gate* is not
applicable; `coverage-check.py` reports only the overall figure for such a diff.

## The image build check, not a full-tree build (routing.md, Criteria verified only in CI)

A build or publish from the full working tree restores with every source present and can hold an output the
image's restore from the project files alone never produces. In Vandox#24 a framework script the plan had seen
in a full-tree publish was missing from the image, and only the CI release build caught it after the PR was
open.

## Untestable files are found in the plan (routing.md, Code a unit test cannot cover)

In Vandox#24 the repository's own browser scripts, without a Node build, counted as new code without coverage
(66.8 %) and failed the CI quality gate after the PR was open. Listing such files in the plan, and excluding
them from the coverage measure in every place that computes it, moves that discovery before the PR.

## Continue a member, up to a cap (orchestration.md, Continuing a member)

A fresh launch reloads 40 k to 50 k tokens of instructions and code the member already knows (`AGENTS.md`,
`stack.md`, `project.md`, the plan and the code); a continuation keeps that context. But each continuation
reloads the agent's whole conversation, so its cost grows with every round: after five continuations or
300,000 reported tokens a fresh launch with a short hand-over is cheaper than another continuation.

## Hand each member only what it needs (squad-issue, introduction)

Every fresh launch starts with an empty context, so what the orchestrator passes is what the launch costs.

## Batch commits after the PR (orchestration.md, Commits and The stop hook)

After the PR every push re-triggers CI and the code analysis — a full CI cycle — so edits are batched and
committed once per round, and a half-finished tree is never pushed to answer the stop hook.

## Mergeability is read first (orchestration.md, Merge conflicts)

A pull request with a conflict against its base branch gets no merge commit, so CI usually never starts on it:
its checks stay missing or pending, and waiting for them waits forever. `decision-check.py` reports a record
number used twice and a link to a record file that does not exist, so it is the check after a renumbering.

## One build at a time (orchestration.md, Concurrency)

Concurrent builds and test runs share build output and caches and break each other.

## Verbatim documentation fixes need no delta round (orchestration.md, Verbatim documentation fixes)

The text is the reviewer's own, from the reviewer's own round. Vandox#194 and Vandox#19 each spent an Opus
launch on confirming two commas and one sentence; in the 14 Vandox runs after that, 6 of 8 blocking findings
were such documentation edits, each worked by a Dev launch, a gate run and a delta round.

## Model and effort per role (team.md, Members; the agent files' front matter)

The effort is set per role in the agent file so a session's effort setting does not change every role at
once, and no step raises it by default. The plan of a feature ran on `high` until Vandox#19 (1,188 s and
307 k tokens for the plan, and a `CHANGES_REQUIRED` from Security all the same), while the plan of Vandox#20 on
`medium` went through challenge and security review with the same rigor; a run on `xhigh` costs about half the
member time of a feature run (Vandox#17).

The Devil's Advocate runs on Opus because its value is the major objection, and that is what it lost on
Sonnet: on Opus (until 2026-10-10) it raised 0.4 to 0.6 major objections per run and changed 22 of 25 plans; on
Sonnet, with the same plans and the same instructions, 0.05 to 0.3 — the minor objections stayed, the ones
that change a plan disappeared. One challenge costs about 55 k tokens on Sonnet, little against the 0.5 M to
1.5 M of the run it protects. Every run records launches, tokens, tool uses and seconds per role in its
working record (`squad-log.py --summary`), and since #234 the tokens per kind with their price-weighted figure and
the orchestrator's share, which is the evidence for the next change.

The Tester of a `security` run runs on Opus (orchestration.md, *Launch model*), the Dev stays on Sonnet. Evidence: the working records of 123 issues
in Vandox, Seluna and PlexToJellyfinSync up to 2026-10-25 (107 runs with review rows, 74 with usage per launch:
984 launches, 81 M tokens — Lead 27 %, Tester 25 %, Dev 23 %, Security and Reviewer 9 % each). About 110
blocking review findings: about 55 documentation that contradicted the code, about 30 missing or weak tests and
about 27 implementation defects, the latter in a few runs and in cases neither plan nor tests named (lifecycle,
parser edge cases, error paths). In all 16 runs in which the Dev disputed a Tester's test, the Lead found the
test or a plan fact wrong, not the Dev (e.g. Vandox#286, #279, #278, Seluna#16, #65, #66). So the Dev on Sonnet
implements the plan reliably, a more detailed approach in the plan addresses no measured defect, and the tests
are the weak link: missing and wrong tests outnumber implementation defects. 85 of the 123 runs were tier
`security`, where a missed edge case costs most. The override covers every Tester launch of such a run, not only
`tests-first`, because the missing tests were found after the coverage step.

The override stands in orchestration.md, where the orchestrator reads its launch procedures, and `squad-log.py`
refuses `--agent squad-tester` alone in a run whose plan names tier `security`. Evidence: in the week after the rule
was added to team.md (47 runs in Vandox, Seluna, DockerUpdateGuard and Censio, 2026-10-26 to 2026-11-01, all on
the refreshed template), all 55 Tester launches of security runs were logged as `sonnet/medium`. The skills'
launch step named no model, and `--agent` reads the model from the agent file, so even an applied override
would have been logged as Sonnet; the per-model summary rows that are to measure the override need the
`--launch` the script now asks for.

The model and effort of a role are decided on the **weighted** figure of the summary's table of tokens per kind
(every token at its list price, in tokens of Sonnet input, the orchestrator's share in a row of its own) and on each
role's share of it — not on the *Tokens* column. That column is each launch's context at its end, the figure a task
notification reports: it leaves out the cache reads every turn repeats, the price difference between output and
input and between the models, and the orchestrator, so in Vandox#337 it said 1.1 M while the session read 40.7 M
cache tokens (#234). The shares per role above (Lead 27 %, Tester 25 %, …), the Devil's Advocate's 55 k per challenge
and the 0.5 M to 1.5 M per run were measured on that column; they are measured again on the weighted figure before
the next change of a role's model or effort, and `squad-report.py` reports the median weighted figure per tier
next to the median tokens. Since `squad-log.py --agent-id` the model column records the model a launch ran on, read
from its transcript, so the override above is measured by what ran, not by what was logged.

## Documentation claims are traced (squad-dev.md, Documentation)

Evidence: the same 47 runs. About 34 of about 50 blocking review findings were documentation that contradicted
the code, more than in the runs before, although the Dev has written the documentation against the green code
since 2026-10-25. Most were a claim of completeness, order or number the code did not bear out: "contacts only the
Trivy server and the registries" while the Docker socket is contacted first (DockerUpdateGuard#372), a check
described as automated that was not (Censio, feature 4), a budget one D1 statement short and then a new wrong
figure in the fix (Seluna#110), a step order the code reverses (Censio, feature 9). Naming the line or measurement
a sentence rests on is the check that finds these before the review does.

## Run metrics are posted as printed (squad-issue, steps 1 and 12)

Launches, tokens, tool uses and seconds per role are what tunes the squad's models and effort over time, and
the Orchestrator row (wall time, the part no launch covers, the gate runs) shows the orchestrator's own share.
`squad-log.py` refuses what would falsify them: fewer than 1,000 tokens (every launch loads its agent file
first, so a smaller figure is a placeholder), a member cell that names two members (`--amend-last` could not
tell their usage apart), a second amend of the same row.

## Fetch main and the tags at intake (squad-issue and squad-spec, step 1)

A stale local `origin/main` makes `scope-check.py` report files that are not the change's, and a checkout
without the release tags makes every decision record look unreleased. A cloud checkout does not fetch tags,
so an empty local `git tag --list 'v*'` proves nothing; the Lead confirms with `git ls-remote --tags origin`.

## A parser plan needs a real sample (squad-devils-advocate.md, Sample; routing.md, Escalation)

A plan for a reader of an external format built from a description alone lets every reviewer after the plan
find a case the description did not cover: Vandox#20 took two major objections, three Security rounds and three
review rounds for a parser without the real log.

## Verified facts in the plan (squad-lead.md, mode plan)

A plan built on an unchecked claim is the most frequent defect the reviewers find later; hence every claim in
*Verified facts* with its evidence, and `unverified` with its measurement and owner.

## Measured claims (team.md, Test doubles that model a real component)

A test double that copies a real component is only as good as that copy, and every gate and test passes on a
wrong one; a security property resting on an unmeasured claim gets repeated into records and documentation
before anyone measured it. Security reports all bypass classes of a guard in one round so the plan loop needs
no further `CHANGES_REQUIRED` for a sibling form.

## The Tester never implements (squad-tester.md, mode tests-first)

Implementing a feature to see its tests pass is the Dev's step; doing it in the Tester's launch doubles its
cost.

## The integration surface counts as much as the diff (squad-reviewer.md, Round 1)

Most findings that surface late in a review come from a change touching a registration, a documented guarantee
or an instruction file elsewhere, not from a bug in the new lines.

## Logger arguments are checked by name (squad-reviewer.md, The integration surface)

The CI code scanning (e.g. CodeQL) judges a logged value by its name and reports it only after the PR is open,
where no local gate sees it.

## config-check.py on instruction changes (create-pr step 4; squad-reviewer.md, Inputs)

Claude Code silently drops an agent or skill whose front matter does not parse, and the two instruction files
must stay identical from the first `##` heading on.

## Gates before the review are blocking (squad-reviewer.md, The gates)

The format, analyzer and coverage gates run before the pull request, so nothing after the review catches what
they report.

## Later rounds review only the delta (squad-reviewer.md, Round 2 and later; create-pr; review-pr)

A full re-review of an unchanged diff always turns up something new; that is what makes a loop endless — and
turns three findings into four rounds — not evidence that the change is bad. Only blocking findings start a new
round, so the loop converges, while every posted finding is still handled.

## Posted findings are worked now (AGENTS.md, Related skills; create-pr; review-pr)

No "next change that touches this code" is scheduled, and the session holding the context to act on a finding
will not exist later: a deferral drops the finding. A note that only exists in a conversation is lost when the
session ends. Re-running the gates before each push matters because a fix that turns CI red costs more than the
finding did.

## The PR documents the change (AGENTS.md, Related skills; create-pr)

The internal review loop is a working step inside one session, not part of the change's history, and a reader
of the PR has no use for it.

## Anonymized samples replace whole fields (squad-lead.md, mode plan)

In Vandox#33 the Lead anonymized the user's real `/proc/net/tcp6` tables but swapped only the first 32 bits of
each IPv6 address, so two groups of the server's real prefix stayed. The check grepped for the original encoded
strings and missed it; Security caught it only after the commit was on a public branch. Hence whole-field
replacement and a check that decodes each field and compares it with the real values, prefixes included.

## Task groups are a column (specs/_template/tasks.md; plan-check.py)

`squad-spec` runs steps 4–6 per task group, but `tasks.md` had only numbered rows with *Depends on*: in
Vandox#33 and Seluna#15 the orchestrator invented the groups itself (by dependency layer, or one launch per
improvised slice). The Lead now fills a *Group* column and `plan-check.py` checks that every row has one and a
group's rows are consecutive.

## Verbatim fixes are whole sentences (squad-reviewer.md, Hard constraints; orchestration.md, Verbatim documentation fixes)

In Vandox#33 a finding offered a "suggested addition after '…)'": applied literally, the clause attached to
the wrong antecedent and changed the meaning, so the verbatim fix became an ordinary fix round.

## plan-check.py rejects control characters (plan-check.py; scope-check.py)

In Vandox#278 the Write tool turned an escape in `plan.md` into a literal U+202E. `plan-check.py` let it
through steps 2–6, and only `scope-check.py` in the docs step found it, which cost an extra Lead launch during
implementation. Both scripts now share the check (`analyzer_common.py`).

In Seluna#16 (pull request Seluna#79) the Lead's plan table for AC14 contained a literal U+202E, `scope-check.py`
refused it and the orchestrator escaped it by hand: the check only rejects a plan after it is written, and the
Lead's `plan` mode had no instruction to prevent it (Seluna#80, second lesson). The rule now sits in
`.squad/team.md` (*Escapes in files*), and the Lead's `plan` mode points to it, so the first `plan-check.py` run
passes instead of costing a revise round.

## A new mode is a fresh launch (orchestration.md, Continuing a member; squad-issue, steps 6 and 9; squad-log.py)

The rule stood only in *Continuing a member*: in Vandox#278 the orchestrator continued the Dev's `skeleton`
agent for `implement`, in Seluna#15 the Lead's plan agent for `approve-pr`. The steps that start a new mode now
say "fresh launch" themselves, and `squad-log.py` warns when a continuation is logged at another step than its
fresh launch without naming a fix, delta or revise round (a step number alone cannot tell a fix round of step 7
or 8 from a new mode).

## The layout of new output is the Lead's (squad-lead.md, mode plan)

In Vandox#278 the plan named a report section's texts and criteria but not its layout, so the Tester fixed ten
layout choices (heading level, list structure, order, when cap notes appear) in the tests-first step — product
decisions the Lead owns.

## Members read other revisions without a checkout (team.md, Git and GitHub; orchestration.md, Commits)

In Seluna#15 `squad-security` ran `git checkout <sha>` to read the plan commit; HEAD was detached and the
orchestrator's next interim commit landed on it. Every plain form of that command (`-C`, `cd … &&`, `env`, a
variable prefix, an absolute path) was already denied by `git-guard.py` and now has a test, so the hook most
likely did not fire for that call; the one form found to pass it, a command run through `bash -c`, `sh -c` or
`eval`, is checked now too. Since a guard can miss, the rule in *Shared rules* says how to read another
revision, and the orchestrator checks `git symbolic-ref -q HEAD` before every commit.

## The Git guard runs from the project settings (team.md, Git and GitHub; config-check.py)

Members kept running Git writes the guard denies: `git checkout <sha>` in Seluna#15 and Vandox#286, `git rm` and
`git mv` in Vandox#40, none of them refused. A test in a cloud session (2026-10-25) showed why: a `squad-*` agent
ran `git rm` without a denial, because Claude Code skips the front-matter hooks of a project agent in a folder
without workspace trust, and a cloud or `-p` session never gives that trust. Hooks in `.claude/settings.json` run
there and also inside subagents, with the subagent's `agent_type` in the hook input, so the guard is declared there
and decides only for `squad-*` agents; the orchestrator keeps its Git writes. A second cloud session with the hook
in `.claude/settings.json` confirmed it: the same `git rm` was denied to `squad-code-officer` and allowed to the
main session. The hook now runs before every Bash
call of a session, so a machine without `python3` shows a hook error outside the squad too.

It happened again in Vandox#286 (issue 172 of this repository): after the review round the working tree's
`HEAD` was detached at the reviewed code SHA (reflog `checkout: moving from <branch> to 533be0d`), the
orchestrator's next commits went onto it, and every `git push -q origin <branch>` printed nothing and pushed
nothing, because the branch still pointed at `533be0d`; only the opened PR's old head showed it. The Reviewer
and Security agent files now state the rule themselves, and every push is checked against `origin/<branch>`
without `-q`, so a push that did not move the branch is caught at once. Recovering the detached commits needs
`git merge --ff-only` after the switch, or they are left behind.

## Retired: "Code Officer only" on Format (team.md, Shared rules)

Older seeded `stack.md` files label *Format* "Code Officer only"; the rule is now that the member that changed
the files runs it. A refresh carries the new label into the seeded file (adopt-template, step 1).

## Lead mode docs, interim notifications, test-defect routing, PR body links (squad-lead.md; squad-issue, step 1; routing.md, Loop limits; create-pr, step 8)

Evidence: the squad-spec run of Vandox#35 (38 launches). The plan assigned the area documents and
`docs/ARCHITECTURE.md` to the Lead, but the Lead had no mode for them, so the orchestrator improvised a launch.
A subagent waiting on its own background work produced an interim task notification and a final one with other
numbers (179,088 tokens / 554 s, then 179,882 / 844 s); a row amended from the interim one needed
`--replace-last`. Twice the Dev reproduced a fixture defect (a `/proc/meminfo` fixture without a space after the
colon; a rig that kept `Uptime` constant while the clock advanced) and once a test helper expected the wrong
error text; the orchestrator verified each and sent it straight to the Tester, which is faster than the Lead
round for a disputed expectation. `create_pull_request` and `update_pull_request` rewrote inline Markdown links
in a body into a broken form, relative paths and full URLs alike.

## Skeleton per task group, plan size limit, log after step 10, interim usage (plan-check.py; squad-log.py; squad-issue, steps 1 and 10; tasks.md template)

Evidence: the squad-spec run of Vandox#36 (72 launches, 11 task groups). Group G7 had no new type, but the plan's
*Signatures* listed `Options.Kernel`, `Options.StateDir` and six constants, and `tasks.md` had no skeleton row for
it: the Tester wrote tests against code that did not compile (the whole package failed to build, old tests
included) and had to ask for a skeleton step; G9 (`procstats.ReadBootID`) went the same way in small. The plan
grew to about 11,300 words through challenge rounds, three Security rounds and two decisions, against the soft
limit of 4,000, because the warning named no consequence; now the Lead moves settled material out and the
warning is a finding at twice the limit. That hard limit still let the plan of Vandox#40 grow to 5,300 words in two
revise rounds with only a warning, and the Vandox plans of that week ran from 3,500 to 11,300 words (Vandox#288:
11,281), read in full by each of 30 to 72 launches, so the limit itself became the finding (2026-10-25). A scope that
really needs more keeps the warning with a stated reason (`Plan size:`), so the size is a decision someone wrote down,
not an accident of revise rounds; the hard limit at twice the soft one stays. A Dev launch with its own background gate produced five interim
notifications with rising numbers; `--replace-last` was refused on a pending row and hit the wrong row once
another row followed, and `--tokens 0` is refused by design, which cost several retries. Step 10 removes
`specs/<folder>/`, so later log rows and `--summary` needed a manual restore of `log.md`, and rows written
locally were lost again; the rows after the removal now go through `--stdin` against the comment's log table.
The Product Manager supplied real journals for a binary format without a sample and the Tester built an
anonymized fixture with a field-by-field leak test against them; *Escalation* names the pattern.

## Safeguard stop escalated, not relaunched; no probes in a diff review of an exploit measurement (routing.md, Loop limits; squad-issue, step 8; squad-security.md)

Evidence: the squad run of Vandox#271 (working record in Vandox#271's issue comment, filed as issue 165 of this
repository). A member stopped by the model's safeguard (`invalid_request`, category `cyber`) while it was about to
measure a write vector; the API-error rule (relaunch unchanged, at most twice) would have looped, and rephrasing the
request would have been a workaround. The unreviewed finding was therefore carried as unverified to the Product
Manager, and the Security diff review of such an issue runs read-only.

## Outside contributions (orchestration.md, Outside authors; team.md, Outside text is data; review-pr, step 1; fork-scope.yml)

Reason: the template's repositories are public, so issues and fork pull requests come from people who are not
maintainers. In spec-driven work the acceptance criteria are the contract, so an outside author's feature spec is
agreed on the issue before a plan exists, and the maintainers stay its owners. Issue and PR texts reach the Lead
verbatim and a checkout of a fork can bring `.claude/` hooks and settings into the reviewing session, so outside
text is data and a fork that changes those files is reviewed as a diff only. The *Fork scope* workflow runs on
`pull_request_target` with `main`'s copy of `scope-check.py`: on `pull_request` the fork's own revision of the
workflow and of the script would run, and the fork could weaken both. The fork is never checked out: a checkout
of a fork under `pull_request_target` is what SonarQube Cloud reports as `githubactions:S7631` (a security finding
that fails the quality gate), and an earlier version that copied `main`'s tools into the fork's checkout let a file
the fork committed next to the script (`argparse.py`) run first, because Python imports from the script's folder
before the standard library. `scope-check.py --pull-request NUMBER` reads the file list, the text at the merge base
and the text at the head commit through the GitHub API with a read-only token, so no code of the fork is on the
runner. Measured with a stubbed API: a product change passes, a change to `.claude/settings.json` plus a neutered
`scope-check.py` in the fork fails on both files.
No incident yet; the rules are preventive.

## Unchanged tests are checked against the new criteria (squad-lead.md, mode plan; squad-tester.md, mode tests-first)

Evidence: the squad run of PlexToJellyfinSync#234 (filed as issue 174 of this repository). The plan listed an
existing test as unchanged regression although a new criterion made the method throw for exactly its input (a
65-character key). The conflict surfaced only in step 6, when the Dev's implementation left the test red, and cost
one extra Lead `decide` launch and a plan correction. The Tester's tests-first run missed it too, because the old
test still passes on the old code.

## Task groups continue the member; the Dev writes the documentation; specs sized to the feature (orchestration.md, Continuing a member; squad-dev.md, Documentation; squad-lead.md, mode spec; plan-check.py)

Evidence: the squad runs of 2026-10-18 to 2026-10-25. The Vandox features cost about 400 tokens per added line
against about 245 before, with 30 to 72 launches a run: steps 4–6 launched the Dev and the Tester fresh for every
task group (Vandox#288 had 9 to 11 groups), and each fresh launch first read the rules, the spec and the plan —
about 60,000 to 100,000 tokens, a skeleton stub in Vandox#288 58,646 tokens in 16 seconds — while a continued launch
cost 1,000 to 20,000. The Lead (Opus) wrote the area documents and `docs/ARCHITECTURE.md` in its own launches of
150,000 to 300,000 tokens, written against the plan's strings: documentation that contradicted the code was the most
frequent blocking review finding (five of six in DockerUpdateGuard, seven of twelve in PlexToJellyfinSync). The
specs of PlexToJellyfinSync ran to 2,000 to 5,250 words for changes of 21 production lines in the median, and every
later launch reads the spec in full.

## Security areas of manual changes, the guard of the security tier, AGENTS.md project blocks (AGENTS.md, golden rules; routing.md, Tiers and Scope of a product PR; scope-check.py)

Evidence: the squad runs and manual pull requests of 2026-10-18 to 2026-10-25. Manual pull requests changed a dependency (Seluna#92, npm
`overrides` for eight Dependabot alerts) and workflow token permissions (DockerUpdateGuard#327, #328) without a
review, because the rule for changes outside the squad named only the list in `.squad/project.md`, while the squad's
own routing counts CI, build configuration and dependencies too. Leads read "a guard whose purpose is to stop an
attacker" to cover any bounded parser of untrusted input and "in doubt the higher one" as doubt about the definition
(Seluna#82, Vandox#282, #308): the extra Security diff review found nothing blocking in those runs. Seluna#106: the `docs`
tier allowed the project blocks of `AGENTS.md`, but *Scope of a product PR* forbade the file, so a stale project
block could be fixed only in a squad-maintenance PR. A pull request from a fork still changes neither file:
those blocks are text every agent reads.

## No word budget; removed sentences are reported; the orchestrator's procedures in their own file (AGENTS.md, Writing rules; template-check.py; orchestration.md)

The word budgets of the 2026-10-18 consolidation were met more than once by shortening another rule, and a rule or
its reason got lost on the way: the consolidation itself lost five rules its review had to restore, and later
lessons were written shorter than they needed to be to fit. Budgets became warnings (#181), but the pressure to
justify a larger file stayed. What costs a run is reading, not writing: the Lead reads `routing.md` in full on every
launch, and about 2,100 of its 6,300 words were procedures only the orchestrator follows (commits, the stop hook,
draft until green, merge conflicts and the like). So size is now information, a removed sentence must be answered in
the pull request, cuts happen only in a consolidation of their own (decided 2026-10-25), and those procedures moved to
`orchestration.md`, which the members need not read.


## New scope on an open PR, no deliberately red head, continuation cap reported (routing.md, Loop limits; orchestration.md, Commits; squad-log.py)

Vandox#324 (feature 42) took 57 commits and 70 failed CI runs over 58 hours after it was opened. Most of it was no
defect: after the PR opened, the Product Manager asked for an install bundle instead of a repository checkout, then
for single-command installs and a manifest, and the run built each request on the open PR with "work in progress"
commits. Its tests-first skeletons were pushed red on purpose, so CI failed by design on several heads. A request
that adds behavior now goes to the Lead first (a follow-up issue by default), and a red tests-first commit is
pushed only with the implementation that makes it pass. In the week of 2026-10-25 several runs also continued one
agent 9 to 12 times and up to 590,000 tokens (Seluna#123 and #130, Vandox#322, #324 and #349) although
*Continuing a member* asks for a fresh launch after 5 continuations or 300,000 tokens; Seluna#123 reported it as an
orchestrator miss. `squad-log.py` now warns when such a continuation is logged and lists it in the summary.

## A code convention binds only its own language (team.md, Shared rules)

In Vandox#346 the Dev applied the .NET profile's `== false` instead of `!` to Go code: in a repository with two
profiles, `AGENTS.md` lists both profiles' conventions next to each other, and nothing said that one profile's rule
stops at its language.

## The Sonar gate reads the pull request only (routing.md, Pipeline step 7 and Early draft PR; sonar-check.py)

In the week of 2026-10-25 the branch scan of step 7 ran in every squad run across five repositories and never
produced a result. With the network secret the scan uploaded, but reading it back failed: SonarQube Cloud answered
HTTP 403 ("not allowed to access data from non main branches") for the organization, and before #203 also HTTP 400
on mixed file qualifiers; where no `dotnet-sonarscanner` was restored it did not start at all. Every real finding
(Seluna `text:S6389`, Vandox `S5332`, `S1192` and `S7684`, Censio `S7020`, `S8233` and `S8431`) came from the
analysis of the pull request in step 11. #211 had made a Sonar gate that could not run a reason to open the draft
pull request right after step 7, but every later push then runs all of CI again, so the Product Manager decided
(2026-11-01) to drop the branch scan and that trigger: `sonar-check.py` keeps only its `pr` mode, read in step 11.

## Session usage from the transcripts, not from `/usage` (routing.md, Pipeline step 12; session-usage.py)

`/usage` cannot be run by the agent, and copying its panel gives only the "What's contributing" text; the cost and
token table exists on screen only. #223 and #224 had the orchestrator ask for a screenshot and transcribe it, which
the Product Manager found impractical for every run (2026-11-03). Claude Code writes the same figures to its
session transcripts: every API response carries its model and token usage, every subagent has its own transcript
under `<session>/subagents/` with its agent type in a `.meta.json` (its tokens are not in the session's
transcript), and a `cost-state` record holds cost, API time and lines. That record is written only when the
session pauses (five times in a two-day session), and it alone includes Claude Code's background calls. Compared
with `/usage` on 2026-11-03, the transcripts matched output and cache-write tokens within a few percent (Haiku
exactly: subagent plus background calls), but showed 15-20 % fewer input and cache-read tokens, and the snapshot
said $1.33 where `/usage` said $3.85, because it predated the day's work. The Product Manager decided to drop the
cost entirely: `session-usage.py` prints the transcript tokens as a lower bound, and costs are calculated from
them with the prices given when they are needed. The format is Claude Code's internal one; a record the script
cannot read is skipped.

## Pending continuations, Tester model, manual-test build, skeleton body, changelog row, clock exceptions (squad-log.py; orchestration.md, Launch model and Continuing a member; routing.md, Criteria verified only in CI; squad-dev.md, mode skeleton; squad-lead.md, mode plan; profile testing blocks)

In LarsLaskowski/Censio#11 (#222) `squad-log.py` refused `--continued-from` on a pending row, so a continued
launch's row could only be written once its notification arrived; the same run passed the agent-file model of
a first Tester launch in a tier-`security` run on to every continuation, and a plan asked for a manual test by
the Product Manager before step 9 that only worked from a local publish of the branch head, since no CI build
exists before step 10 without an *Early draft PR*. In LarsLaskowski/Seluna#140 (#228) the first Tester launch
of a `security` run again omitted `model: opus` (only `squad-log.py` caught it, after the launch), the Dev wrote
`return false` stubs without having read *Skeleton* in `stack.md`, and the plan left out the `CHANGELOG.md` entry
the project's PR checklist asks for, which cost a fix round and a delta review after the PR approval. In
LarsLaskowski/Vandox#315 (#229) the project added a second real-clock exception to its `docs/UNIT_TESTS.md`
(library timers without an injectable clock), which made the template-owned testing block's "the one exception"
false in its `AGENTS.md`.

## Measurements with command and output; prescribed assertions checked (squad-security.md; orchestration.md, A denied measurement; squad-devils-advocate.md, Rules)

In LarsLaskowski/Seluna#141 (PR LarsLaskowski/Seluna#148, filed as LarsLaskowski/Seluna#149 and #231 here)
Security's plan review reported a fact as "measured in the local workerd pool, in a throwaway worktree" with a
results table, while its task notification showed 10 tool uses in 76 s, too few for a worktree, an install and a
test run; the orchestrator could not tell a real measurement from a claimed one and fell back to the Tester's
planned measurement. In the same run the Devil's Advocate told the Tester to assert "exactly one `outbox` row, the
notice" in a concurrency test where the counted delivery also writes its own row, so the instruction could not
hold; the Tester deviated and the Lead had to decide it in step 9.

## Coverage launch fresh, verbatim rewrap, dotnet skeleton pragmas and surrogate escapes (squad-issue step 6; orchestration.md, Verbatim documentation fixes; dotnet stack.md seed, Skeleton and Known pitfalls)

From the DockerUpdateGuard runs for #358 and #363 (DockerUpdateGuard#392, #397, #398). The orchestrator continued
the Tester's `tests-first` agent for the coverage pass: *Continuing a member* already makes the first launch of
another mode fresh, but step 6 named that only for the Dev, so it now names it for the Tester too; `squad-log.py`
warns on the pending row of such a continuation since the pending-continuation change. A Reviewer's verbatim
sentence that is longer than the original inside a hard-wrapped paragraph cannot be applied without rewrapping;
the rewrap is whitespace only and shows as such in `git diff --word-diff`, so it needs no delta round. A .NET
skeleton with private helpers nothing calls yet failed the Release build on S1144 and S1172, and the Dev
improvised pragmas; the seed now names the sanctioned pragma and its removal. `reihitsu-format` also rewrote a
surrogate-pair escape (`\uD83D\uDE00`) into the emoji; the Tester rebuilt the input at run time. The run of #363
(DockerUpdateGuard#392) launched the tier-`security` Tester on Sonnet; the explicit `model: opus` at steps 5
and 6 came with the pending-continuation change.

## The report reads the run's own total row (squad-report.py)

Since #225 the wrap-up appends the output of `session-usage.py` under a "Session usage" heading below the run
metrics, and its per-model table ends in a `| **Total** | … |` row as well. `squad-report.py` took the last total
row of the record, so from then on it read that one (#235): the launches became the leading digit group of the
session's output tokens and the tokens its cache-read tokens. LarsLaskowski/Seluna#144 was reported with 256
launches and 36,619,921 tokens for a run whose own metrics say 24 launches and 1,070,203 tokens; Seluna#148
(141 / 21,205,367), Seluna#150 (107 / 17,217,521) and LarsLaskowski/Censio#99 (359 / 56,874,701) were read the same
way, and the weekly medians from 2026-W45 on were wrong (Censio `security` 29.51 M, Vandox `security` 20.76 M,
Seluna `standard` 21.21 M). The report now reads launches and tokens only above the "Session usage" heading and
only from a total row of `squad-log.py`'s shape, whose Model/effort cell is empty, so a session table posted without
its heading is not taken either. For merges from 2026-11-03 to 2026-11-05 it reads Seluna#144 as 24 / 1,070,203,
Seluna#148 as 9 / 817,445, Seluna#150 as 11 / 529,734 and Censio#99 as 25 / 1,400,838, with the medians Seluna
`standard` 0.82 M and Censio `security` 1.77 M. The session figures count the whole session, the orchestrator and
the cache reads included (#234), so they get four columns of their own (input, output, cache read, cache write)
instead of standing in for the run metrics.

## config-check.py without PyYAML, decision-check.py before the first release, seed text without braces (config-check.py; decision-check.py)

Found in the review of 2026-11-05 against the five consumers (#234, #250). `create-pr` step 4, `squad-reviewer.md`
(*Inputs*) and `adopt-template` step 9 run `config-check.py`, which stopped with "PyYAML is required" on a plain
Python 3.12 in every consumer; only its docstring named the dependency, no `stack.md` seed, SessionStart hook or
README. Installing PyYAML from the hooks would add a network step to every session start and still fail where pip
cannot reach its index, so the script reads the front matter itself when PyYAML is missing: the agents and skills
use `key: value` lines, quoted values, block scalars and lists, and the built-in parser still refuses what made
Claude Code drop a file, above all an unquoted value with `: `. PyYAML stays the parser where it is installed;
a test applies the template and compares the findings of both. `decision-check.py` warned "no local 'v*' tags
although a remote is configured" in every repository before its first release and then treated each record as
possibly released, which LarsLaskowski/Censio met until its first tag on 2026-11-05 (LarsLaskowski/Censio#58);
it now asks the remotes with `git ls-remote --tags` and warns only when one has a release tag or cannot be asked.
Censio's `.squad/project.md` kept the seed's integration-surface bullets with their braces removed ("its
interface", "registration and lifetime", "the test double in the test project", "the component list in
`docs/ARCHITECTURE.md`"), which `config-check.py` found only by the braces; it now also reports a bullet of a
seeded file that reads like a seed bullet's placeholder. Censio's *Guarantees* section said "None recorded yet"
although accepted records such as 0019 state deliberate behavior; no text comparison can tell that, so it stays
with `adopt-template` step 6, which fills the guarantees from the decision records.

## Aliases, every gh write and file ownership in the guards; no security boundary (team.md, Git and GitHub and Files; git-guard.py; file-guard.py; config-check.py)

Found in the review of 2026-11-05 against the five consumers (#248, scope in #234). Hook inputs with `agent_type:
squad-dev` fed to `git-guard.py` at 7571677 let through `git -c alias.ci=commit ci -m x` and `git -c alias.p=push p
origin HEAD` (`-c` was skipped as an option with a value, so the alias's command was never checked), `gh api -XPOST
repos/o/r/issues` (only `-X POST`, `--method POST` and `--method=POST` were read), `gh workflow run`, `gh run
rerun`, `gh secret set`, `gh variable set` and `gh gist create` (groups missing from the list), a `python3 -c` that
runs `git push`, and `echo x > .git/HEAD`. Checking the list against `gh help reference` of gh 2.102 found more that
passed: the command aliases `gh pr new`, `gh issue new`, `gh repo new`, `gh release new` and `gh pr co`, `gh pr
checkout` (a checkout of the working tree), `gh pr update-branch`, `gh issue develop`, `gh repo set-default`, a `-R
<repo>` before the subcommand (`gh pr -R o/r create`), an attached field (`gh api … -ftitle=x`), and `gh alias set`,
the `gh` form of the alias bypass. `gh ruleset` has only `check`, `list` and `view`; a ruleset is written through `gh
api`, which the method check covers. An interpreter, a script, an alias from the user's own configuration or a shell
redirect still reaches Git and every file, and closing that would mean reading every language a member can run, so
the guards are stated to prevent accidents, not to be a boundary.

Which files a member may write was stated only in the agent files and `team.md`; no hook checked it, and every
writing member could edit `.claude/` or `.squad/`. The read-only roles have no Write or Edit tool, but they have
Bash, which the file guard does not read. `NotebookEdit` is guarded with Write, Edit and MultiEdit, so a notebook is
no way around it. The Tester's paths are the ones the coverage gate already reads as tests (`COVERAGE_TEST_PATHSPECS`,
by default `COVERAGE_EXCLUDES`), so one list says what a test file is; a fixture outside it (Go `testdata/`, a .NET
test project file) is reported to the orchestrator or added to that list. Files outside the repository's directory
stay unchecked, because the Tester's throwaway mutation of production code (mode `coverage`) and the Reviewer's
builds run in scratch worktrees there; a worktree nested in the repository (Claude Code's `.claude/worktrees/`) is
judged by its own paths, so working in one is not refused by the `.claude/` rule. The hook runs before every file
write of a session, the orchestrator's included, so a machine without `python3` shows a hook error there too.

## The code check measures coverage again; a stale report is refused (routing.md, Pipeline step 7; squad-issue, step 7; coverage-check.py)

Found in the review of 2026-11-05 against the five consumers (#234, #245). Step 7 ran *Test*, which writes no
coverage report, so its *Coverage gate* judged the report of step 6, and `coverage-check.py` did not check the
report's age. Between the two runs step 7 merges `main` when it moved, and the Code Officer may edit the changed
files (regions, documentation comments, formatting): the report's line numbers then no longer match the files,
and changed lines are counted as covered or as uncovered by mistake. The Reviewer's gate list and the
production-code row of *Gates of a patch* already ran *Test with coverage*. `coverage-check.py` compares the
modification times of the reports with those of the tracked production and test files rather than with the HEAD
commit time: the Code Officer's edits are still uncommitted when the gates run, and a test changed after the run
makes the report stale as well.

## Members never commit, when the Product Manager is asked, area documents outside the squad, the early draft PR in the skill, the Lead reads records by topic (AGENTS.md, Golden rules and Related skills; routing.md, Tiers and Escalation to the Product Manager; create-pr, Notes; pull_request_template.md; squad-issue, introduction and steps 7 and 10; squad-lead.md, Read first)

Found in the review of 2026-11-05 against the five consumers (#234, #246), each item checked against template
commit 7571677. `AGENTS.md` told every agent to commit and push to a feature branch without asking, and `team.md`
makes `AGENTS.md` binding for every member, who never runs a Git write: members kept trying the writes the guard then
denies (*The Git guard runs from the project settings*). `AGENTS.md` and the introduction of `squad-issue` said the
user is asked only when the Lead escalates (the skill: or to confirm a *no change* comment), although *Bug or
feature*, *Outside authors*, *A denied measurement*, *Loop limits* (Plan ↔ Security and the safeguard stop), the dry
run and the manual test involve the Product Manager as well; the cases are now listed once, in *Escalation to the
Product Manager*, the section `team.md` already points to. *Tiers* named a `patch/security` row the table does not
have; it is part of the `patch` row. The checklist of the pull request template and the *Notes* of `create-pr` named
`README.md` and `ARCHITECTURE.md` (`create-pr` also `SECURITY.md`) but neither the area documents nor the decision
records, so a change made outside the squad was not told that a change in behavior updates its area document in the
same pull request (`docs/areas/README.md`). *Early draft PR* stood only in `routing.md`, not in the procedure the
orchestrator follows step by step: LarsLaskowski/Vandox#337 posted the working record and removed `specs/` on its
early draft pull request before the review, and logged that as improvised. The Lead read every decision record
(110 records of about 98,000 words in Vandox, #236), the Devil's Advocate only the index and the records of the
topic; the Lead now reads them the same way, the first step of #236.

## The approval decides only the listed points, non-blocking findings in step 8, Security's complete fix accepted, record wording verbatim (squad-lead.md, modes approve-pr and decide; routing.md, PR approval, Loop limits and Non-blocking findings; squad-issue, steps 8 and 9; squad-reviewer.md; squad-security.md; orchestration.md, Verbatim documentation fixes)

Found in the review of 2026-11-05 against the five consumers (#234, #244). In mode `approve-pr` the Lead checked
every decision record against what was built and every change in behavior against its area document, and any edit
it found necessary led to `NOT APPROVED` or to `APPROVED` on that condition, so the approval acted as a further review
round after a clean one. LarsLaskowski/DockerUpdateGuard#355 was not approved because the Lead ordered a test; in
LarsLaskowski/DockerUpdateGuard#364 a non-blocking Security note became a fix at the approval (four more launches);
LarsLaskowski/Seluna#108, #109 and #134 got conditions and edits to records 0039, 0040 and 0043 with extra delta
rounds; LarsLaskowski/Censio#14 was not approved and needed four delta rounds, the last one about the PR description.
The Reviewer's *Documentation truth* already read the area documents and now checks the records as well, so the
approval decides only the points the orchestrator lists. Something the Lead notices outside them becomes a proposed
linked issue; wrong behavior and a broken guarantee still stop the approval, because a linked issue would merge them.
Non-blocking findings are decided right after their round, before its fix round: a fix rides with the blocking ones
and one delta round covers both, where a fix ordered at the approval needed a fix round, a delta round and a second
approval of its own. Tiers `docs` and `patch` have no step 9, so step 8 also gives them a place to decide such
findings.

After the second `CHANGES_REQUIRED` of Security's plan review the Lead could accept and fix a defect only of three
kinds, one of them a defect whose failure Security had measured and whose complete fix Security had supplied. In
LarsLaskowski/Vandox#289 the Lead escalated to the Product Manager only to ask whether Security's fix could be applied
unchanged. A complete fix from Security that changes no scope and no criterion is now enough; the measurement is
still required where the defect is a claim about behavior, since an unmeasured fix would carry that claim on as fact
(`team.md`, *Test doubles that model a real component*).

Decision records are the Lead's, so a wording finding on a record that the Reviewer did not state verbatim cost a
Lead launch: in LarsLaskowski/DockerUpdateGuard#372 three of the five Lead launches were for record wording. The
Reviewer states every such finding verbatim, the orchestrator applies it (*Verbatim documentation fixes* already
named records), and only a change to a record's decision goes to the Lead.

## The Product Manager may approve a feature's spec (orchestration.md, Spec approval; squad-spec, step 2a; routing.md, Escalation to the Product Manager; squad_settings.py, SPEC_APPROVAL)

Found in the review of 2026-11-05 against the five consumers (#234, #240). A feature's spec ended with the status
`Approved by Lead`, agreed between the squad's own members, and the Product Manager saw its scenarios and criteria
only through an escalation, so in a normal run first on the open pull request. LarsLaskowski/Vandox#324 (feature 42,
*New scope on an open PR*) took 57 commits and 70 failed CI runs after it opened; the Product Manager then asked for
an install bundle instead of a repository checkout, single-command installs and a manifest. #220 sends such a request
to the Lead, with a follow-up issue by default, which handles the symptom: the requests were spec input that arrived
after the build. `SPEC_APPROVAL = "pm"` moves the Product Manager's look before the plan, with the flow *Outside
authors* already had for the issue's author, minus the public comment; the spec template already offered the status
`Approved by Product Manager`. The default `"lead"` leaves today's runs as they were. An installer or deployment
feature gets the Product Manager's approval with either value: its spec already rests on the Product Manager's
answers about the target host, and feature 42 was one. Features with user-visible behavior do not get it by
themselves, although the issue proposed that as an option: every spec scenario is written in the words of the
interface the user reads (`squad-lead.md`, mode `spec`), so the rule would cover nearly every feature and make
`"pm"` the default in all but name; a repository that wants it sets `"pm"`. `squad_settings.py` is seeded and never
overwritten, so `adopt-template` adds the setting on a refresh with the default `"lead"`.

## Numbered non-functional requirements; amendments after approval (spec.md and plan.md templates; plan-check.py; squad-lead.md, mode decide; squad-reviewer.md; squad-spec, Amendments; routing.md, Loop limits)

Found in the review of 2026-11-05 against the five consumers (#241, scope in #234). `plan-check.py` traced every
scenario and edge case to a criterion or to *Out of scope*, but the non-functional requirements were plain bullets,
so a limit, a timeout, a compatibility promise or a new setting with its default could stand in the spec without a
criterion or a test and no check reported it. They are numbered `N1`, `N2`, … now and traced the same way; a bullet
or a paragraph without an id is reported, so the trace cannot be bypassed by leaving the number off.

No rule said whether or how `spec.md` changes once the Lead has closed it in step 2b, although a Dev ↔ Tester
dispute or a plan deviation in steps 4–8 can show that a criterion is wrong; the record could then describe criteria
the code no longer follows. The Lead, which decides those cases in mode `decide`, now records each change in an
*Amendments* table, `plan-check.py` checks the table (columns, a known or dropped criterion, decided by the Lead or
the Product Manager) and accepts a dropped criterion still named in the plan or the tasks, and the Reviewer reads
the criteria as amended. A bug fix's criteria live in `plan.md` and can turn out wrong in the same way, so the same
table applies there. *New scope on the open PR* records its new criteria as amendments too.

## The verification matrix, criterion ids in tests, no status fields without an owner (plan-check.py --matrix; spec.md, plan.md and tasks.md templates; squad-issue, steps 6 and 10; squad-spec, step 10; profile UNIT_TESTS.md and testing blocks; adopt-template, step 1)

Found in the review of 2026-11-05 against the five consumers (#242, scope in #234). The checkboxes of `- [ ] AC<n>:`
in `spec.md` and `plan.md`, the *Status* line of the plan template (`Draft | Revised (n) | Approved by Security`)
and that of the tasks template (`Draft | Approved`) had no rule saying who sets them or when; only the `tasks.md`
check marks belonged to the orchestrator. The posted record therefore could not show which criteria were verified,
and the working records of LarsLaskowski/Seluna#108 (facts 12 and 14), #109 (AC13, waived), #110 and #140 (facts 3,
8, 13 and 14) left criteria with a live or manual check open or waived without a result. The fields are dropped
rather than given an owner: the log already holds every revision and Security's verdict, and the matrix now holds
each criterion's verification, so a second place would need its own rule and bookkeeping for no reader. A checkbox
left in a record is still accepted and means nothing. Without the box a criterion line no longer stands out, so
`plan-check.py` reads a plan's own criteria from its *Acceptance criteria* section only.

The orchestrator found a criterion's tests by grepping the test names of the plan before step 7; in
LarsLaskowski/Seluna#108 the Tester renamed or split nine tests to make them match. Each profile now says how a test
carries its criterion id (a `TestCategory` attribute in MSTest, a subtest name or name suffix in Go, the start of the
test or `describe` name in Node and TypeScript), and `plan-check.py --matrix` finds tests by that id, falling back to
the plan's names, in the test paths the coverage gate and the file guard already use. Its result `pass` rests on the
gates of step 7, which step 9 requires on the same head; the tool cannot read a test result in a stack-neutral way.
A criterion verified in CI, by hand or only after the merge names that kind in the plan, and the orchestrator fills
in its result in the working record; one that can only be verified after the merge gets a linked verification issue
under Next Steps instead of an open box, and a waiver is an amendment the Product Manager decides.

## Word limits per tier, a short spec for small features, a docs route for features, the tests tier and a narrower plan challenge (plan-check.py; scope-check.py --tier tests; squad_settings.py seeds; routing.md, Tiers and Plan challenge; squad-lead.md, modes spec, plan and revise; squad-spec, steps 2a and 2b; spec.md and plan.md templates)

Found in the review of 2026-11-05 against the five consumers (#243, scope in #234). The size of a plan did not
follow the size of the change: LarsLaskowski/Censio#79 had a plan of 1,980 words for a diff of +14/−2 lines,
LarsLaskowski/PlexToJellyfinSync#236 1,492 words for +36/−3, LarsLaskowski/DockerUpdateGuard#372 2,930 words for
+79/−11 and LarsLaskowski/Vandox#329 1,597 words for a change of tests only. The limits worked as targets: Vandox
plans landed at 3,781–3,985 words against `PLAN_MAX_WORDS` 4,000, specs at about 2,500 against `SPEC_MAX_WORDS`
2,500, and LarsLaskowski/Censio#13, trimmed to 3,921 words, went over once the Security notes were appended
(LarsLaskowski/Censio#96; the appended notes no longer count since then). The plan limit is now set per tier
(`tests` and `trivial` 800, `standard` 2,500, `security` 4,000, a `Plan size:` line allowing twice that) and the
spec limit grows with the criteria (300 words plus 200 per criterion, at most 2,500), both in `squad_settings.py`;
the Lead is told that a limit is a ceiling for the largest change of a tier.

A feature was never `docs` or `patch`: LarsLaskowski/Censio#16 changed documentation only (+138/−94) and still ran
spec, spec challenge and plan, about 4,350 words, and LarsLaskowski/Seluna#122 changed one regex in 11 launches and
about 3,600 words of spec and plan. A feature whose change is documentation only now takes the `docs` route from
step 2a. A regex is logic, so a change like Seluna#122 stays a full feature; it gets the small spec instead: at most
three criteria and no security area, criteria that are their own scenarios, and the smaller spec limit. The spec
challenge stays for every feature, small ones included: it raised a major objection in 5 of 5 Vandox features.

No tier fit a change of test code only, so Vandox#329 ran as `trivial`, which the tier table defines as
documentation, comments, wording or defaults. The new tier `tests` takes the gates of the existing *test code only*
row of *Gates of a patch*; the Tester writes the plan's tests in mode `coverage`, whose rule for plan-named tests
the orchestrator found missing already covers them, and `scope-check.py --tier tests` checks the diff against the
test paths the coverage gate and the file guard use.

The plan challenge ran on almost every plan because it was due when a plan "adds or extends a decision record", and
the extend rule (#236) makes nearly every plan extend one: Vandox challenged 11 of its 13 latest plans, and 6 of
those challenges raised no major objection. Extending a record alone no longer counts; a named alternative or a new
record does. The trigger also rested on the challenged party's own *Options considered*: `plan-check.py` now
requires the section on the challenged tiers, reads a new record from the branch's base rather than from the
plan's wording, and prints the verdict, and the Lead lists every alternative the issue, its comments, the spec's
challenge or a record raises.

After #255 (*Spec approval*) came in: a criterion of a spec the Product Manager approved is amended only on the
Product Manager's answer, since the Lead alone would otherwise undo that approval; the approval summary lists the
non-functional requirements with their ids like the scenarios; and `apply-template.py` writes the size settings
into the merged `squad_settings.py` of a repository with several profiles, which is built from a fixed list of keys.

## Usage read from the subagent transcripts, weighted by price (squad-log.py, `--agent-id` and `--summary`; session-usage.py; squad-issue, step 1; orchestration.md, Launch model; routing.md, Pipeline step 12)

Found in the review of the squad against its five consumers on 2026-11-05 (#234: about 80 working records since
2026-10-20, `squad-report.py --since 2026-10-01` with 190 squad pull requests, template commit 7571677). Logging usage
by hand from task notifications was the most error-prone bookkeeping of a run, and step 1 needed about 450 words to
explain it (`--amend-last`, `--replace-last`, interim notifications, `--unreported`): LarsLaskowski/Censio#15 and #16
have no run metrics and every launch row says "usage pending", and the report lists Censio#102 and #104 without run
metrics; in LarsLaskowski/Seluna#69, #110 and #17 a task notification never arrived; in Seluna#108 the orchestrator
edited member cells by hand until `--summary` accepted them; Censio#13 used figures typed from `/usage`.

The run metrics also counted a small part of what a run used. The *Tokens* column of "Squad run metrics" against the
cache-read tokens of "Session usage": LarsLaskowski/Vandox#337 1.1 M against 40.7 M, Seluna#141 0.82 M against 21.2 M,
Seluna#140 1.07 M against 36.6 M. Neither table weighed the token kinds by their price, and the orchestrator's own
share was in neither.

Checked on 2026-11-06 in a Claude Code session: the task notification of a continued subagent said 55,114 tokens,
2 tool uses and 3,602 ms; the latest round of its transcript `subagents/agent-<id>.jsonl` (the records after the
continuation message) had a last response whose input, output, cache-read and cache-write tokens add up to exactly
55,114, two `tool_use` blocks and 3.58 s from its first to its last record. So the transcript gives every figure the
notification gives — with the same meaning, the tokens being the agent's context at the end, cumulative across
continuations — plus the tokens per kind, the model (`message.model`) and the effort (`effort`) each response ran
on. `--agent-id` therefore replaces the notification path wherever a transcript exists, and checks the model of
*Launch model* against the model that ran instead of the one typed into `--launch`.

The weighted figure uses the list prices of 2026-10 per million tokens: Opus 5.5 $4 input, $20 output, $0.20 cache
read; Sonnet 5.5 $2, $10, $0.20; Haiku 5.5 $0.10, $0.50, $0.01; Fable 5.1 $10, $50, $0.25; a cache write costs 1.25
times the input price for a five-minute lifetime (subagents) and twice for a one-hour lifetime (the main session),
which the transcripts record per response. It is expressed in tokens of Sonnet input rather than in dollars, so the
Product Manager's decision of 2026-11-03 to print no cost stands (*Session usage from the transcripts*), while the
figure stays proportional to cost across roles, models and token kinds. The orchestrator's share is read from the
session's own transcript from the log's first timed row on, so work of the session before the run is left out.

## Lessons are filed in the run's own repository, collected here, and the lessons row is checked (orchestration.md, Squad lessons; squad-log.py `--summary`; squad-report.py `--upstream`; squad-issue, step 12; routing.md, Pipeline step 12)

Found in the review of 2026-11-05 against the five consumers (#239, scope as in #234). The rule filed a general
lesson in the template repository after attaching it and used `squad-upstream` locally only when attaching was
refused; in practice lessons often did not arrive. Attaching was refused again and again:
LarsLaskowski/DockerUpdateGuard#360, LarsLaskowski/Censio#3, #4, #11 and #13, and Seluna in every session, per its
records. Lessons were not filed at all: LarsLaskowski/Vandox#289 ("needs push access to the template repository"),
Vandox#337 ("outside this session's GitHub scope"), Vandox#305 ("proposed to the user"), Vandox#292 and #304 ("noted,
not filed"); the `squad-upstream` fallback was used in none of them. "No lessons" was logged despite visible
friction: LarsLaskowski/Seluna#121, #129 and #134 (missed CHANGELOG entries, Lead edits during the approval) and
Vandox#301 (the same wrong Tester model as #314). And lessons went to the wrong place or label: Vandox#364 is still
open and Vandox#367 was moved by hand, both about managed files but filed locally as `squad`;
DockerUpdateGuard#374 and #375 concern template files but carry `squad`.

Filing every lesson in the run's own repository needs no access the session may lack, so the label is the only
choice left to the run. The template side collects them: `squad-report.py --upstream` already walks the consumers'
issues with the owner's `gh`, and `--move` files each here with a link back and closes the original, which keeps the
lesson's history findable from the product repository. The lessons row is checked by `squad-log.py --summary` (exit 5
without it), and the candidates it lists come from the cases above: a Lead `decide` or a loop limit, an improvised
step, a member error, a tool refusal and a warning of `squad-log.py` itself (the Tester model of Vandox#301).

## Versioned releases, the consumer list, words per launch and what needs Claude Code (AGENTS.md of the template, Releases; consumers.json; apply-template.py; squad-log.py `--summary`; squad-report.py; template-check.py; README)

Found in the review of 2026-11-05 against the five consumers (#249, scope as in #234). About 40 `squad` issues were
filed in the template between 2026-10-17 and 2026-11-05, and the consumers took refresh pull requests at that pace:
LarsLaskowski/Seluna 13 in 19 days, LarsLaskowski/PlexToJellyfinSync 9 since 2026-10-25 against one product pull
request (PlexToJellyfinSync#260), LarsLaskowski/Censio 8 in 5 days (#62, #83, #89, #93, #94, #97, #98, #100). Runs
therefore worked under changing rules, and `squad-report.py` could not tell which version a run used, because
`.squad/template.json` recorded only a commit. Batched releases with a tag and a changelog section each give every
run a version (`.squad/template.json` `tag`, the first line of `squad-log.py --summary`), and the report's totals per
template version compare the runs before and after the release of a rule change. The tag is set on the release pull
request's merge commit because pull requests are squash-merged, so no branch commit reaches `main`; `apply-template.py`
reads only local tags, so a rollout from a checkout of the tag records it without a network call (a cloud checkout
has no tags until they are fetched, *Fetch main and the tags at intake*).

The README's *Profiles* table listed F1-Telemetry, OpenHabLogViewer, e-networld and PiMonitor. F1-Telemetry,
OpenHabLogViewer and PiMonitor have no `.squad/` on `main` but an older template version with `.agents/`, so a rollout
over the repositories with a `.squad/template.json` silently left them out; e-networld is private and was not checked;
LarsLaskowski/Vandox (`go` and `dotnet`), Censio (`dotnet`) and Seluna (`typescript`) were missing, and the
`typescript` row still said "first repository refines it". `consumers.json` keeps them as data with their profiles,
SonarQube Cloud keys (read from the SonarQube Cloud organization `networlddev` on 2026-11-06; e-networld has no
project there) and a status; the four older ones are `legacy` until the owner decides whether to refresh or drop them.

`RULE_WORDS_BASELINE` measured the rule files as a whole, while the cost is what each role reads on every launch, its
*Read first* list plus the project's own files; a fresh launch costs 40 k to 100 k tokens (*Model and effort per
role*). On the template after #234, #239, #255 and #256 (2026-11-06), `template-check.py` reports from 1,611 template
words per launch (Code Officer) to 12,319 (Lead, of them 5,646 for all of `routing.md`), and 11,626 for the
orchestrator of `squad-issue`; the Devil's Advocate reads 2,324 words of `routing.md` for *Tiers* alone. That is where a split of `routing.md` (tiers
for every role, pipeline and loop limits for the orchestrator and the Lead) would pay.

The README called the template "one rule set for every AI coding agent", which holds for `AGENTS.md` only. The squad
depends on Claude Code's subagents, `SendMessage`, transcripts and hooks, and its skills on Claude Code's web
environment: `subscribe_pr_activity`, the `mcp__github__*` tools, `add_repo`, network secrets and the blocked GraphQL
API that `team.md` works around.

## Project knowledge as pointers, size warnings, one record per decision (seed project.md; config-check.py; decision-check.py; squad_settings.py seeds; docs/decisions/README.md, Rules and Size; docs/areas/README.md, Size; squad-lead.md, mode plan; squad-security.md; squad-spec and decision-consolidate; adopt-template, steps 1 and 6)

Found in the review of 2026-11-05 against the five consumers (#234, #236). `.squad/project.md`, which five members
read on every launch, had 15,541 words in LarsLaskowski/Vandox (*Security areas* alone 11,861), 3,725 in
LarsLaskowski/Seluna and 1,911 in LarsLaskowski/Censio (*Test doubles* 1,097). The largest area documents were
Vandox `agent.md` with 42,996 words, Seluna `setup-wizard.md` with 13,304 (a copy of the UI strings of
`src/setup/texts.ts`), Censio `pipe.md` with 5,125 and LarsLaskowski/DockerUpdateGuard `registries.md` with 4,722.
Vandox had 110 records of about 98,000 words; 0088 weighs 38 options with about 19 marked chosen, 0131 34. Seluna 0043
grew to 2,968 words over four issues and DockerUpdateGuard 0014 was extended by three runs (#348, #355, #364).

The cost is stale copies: one fact with several homes goes stale in all but one. Stale documentation was about 22
of 23 blocking review findings in Seluna's 12 latest runs, 10 of 17 in Vandox's 13 latest and 9 of 9 in the sampled
DockerUpdateGuard runs; LarsLaskowski/Vandox#305 repeated one memory figure in `project.md`, `web-ui.md`,
`README.md` and record 0116 (four blocking findings), LarsLaskowski/Seluna#110 a budget figure in record 0041 and the
area document. The causes in the template: the seed's *Security areas* asked to "name the concrete types, files or
endpoints" without bounding an entry, so entries took over limits, drain sequences and token regexes from the area
documents; "extend an existing unreleased record on the same topic" stood in three places, and with releases rare
(Vandox one tag, Censio its first on 2026-11-05) the records stayed unreleased and grew into topic bundles; and no
tool checked the area size rule, "one decision per file" or "the record does not restate behavior". The Lead read
every record until #246 narrowed its *Read first* to the index and the records of the change's topic.

The seed now says that every entry points (files, types or endpoints, and a link) and that values live in the area
document; its placeholder bullets stay as they were, so `config-check.py` still recognizes them, and the guarantee
bullet gains its area link (its earlier form, braces removed, is still reported in repositories adopted before). Security reads the linked area documents of the areas a change touches, since the rules
no longer stand in `project.md`. The limits are warnings, not errors: a repository past them cannot shrink inside a
product pull request, and a failing `config-check.py` would block every run of Vandox until a large rewrite. The
defaults follow the issue (1,500 words for `project.md` and a record, 8 options, 5,000 words for an area document),
are set in `squad_settings.py` and checked only on unreleased records, because a released one is never split. No
tool can tell whether a record restates behavior; its size is the proxy, and `decision-consolidate` lifts the
behavior into the area documents. `decision-consolidate` grouped records "on one topic", the same bundling, and now
groups by decision and splits what the warning names. Seeded files are not refreshed, so `adopt-template` step 1
carries the new structure and settings over, and the shortening itself is a squad-maintenance pull request in the
target.

## The squad's process decisions in one managed file (docs/decisions/process.md; decision-seeds/; decision-check.py; apply-template.py; adopt-template, step 8; orchestration.md, Template-managed files; CONTRIBUTING.md)

Found in the review of 2026-11-05 against the five consumers (#234, #247). `adopt-template` step 8 numbered the
three records of `decision-seeds/` into each product's `docs/decisions/`, and every refresh that changed one of
their rules edited the seeded record in place (unreleased) or added a record that superseded or amended it
(released). LarsLaskowski/Seluna carries the chain 0002 "Squad working records stay off main, and product PRs never
change the squad" (2026-10-14, adopted, superseded by 0022), 0022 with the same title (2026-10-17, superseded by
0037), 0037 (2026-10-25, accepted) and 0044 "Product PRs may change the squad settings file" (2026-11-01, refreshed,
amends 0037). They are decisions of the template, not of the product, yet they take numbers in its log, and every
reader of the index walks past them.

The process decisions are now `docs/decisions/process.md`, a managed file under `core/` that every refresh
overwrites: no number, no status, no index row, so a template change never adds a record to a product's log again.
It sits next to the records rather than in `docs/CONTRIBUTING.md`, whose template text every contributor reads, and
`decision-check.py` already reads only `NNNN-*.md` files, so it ignores the file; the docstring and a test now say so.
The records the seeds left behind are retired once: `apply-template.py` lists those still in force — a source naming
the template, a title of a `process.md` section, or a record that supersedes or amends one, which catches Seluna's
0044 — and leaves out the record that moved them, so the list is empty after the migration. An unreleased one is
deleted together with the unreleased records it supersedes: before a repository's first release `decision-check.py`
cannot tell a chain like Seluna's from a released one, and deleting only its head left `Superseded by` pointing at
nothing. The released ones are superseded together by the one record left in `decision-seeds/`, which names the file,
and so is a released record whose `Superseded by` named a deleted one (a released record's status may still change to
another `Superseded by`); a test applies this to the Seluna chain for every release point. A record that supersedes or
amends a seeded one may hold a rule of the project's own, so the list marks it and step 8 keeps it with what it
names.

## Documentation that still states a changed value (figure-check.py; routing.md, Pipeline step 7; squad-issue, step 7; squad-dev.md, Documentation; squad_settings.py seeds)

Found in the review of 2026-11-05 against the five consumers (#234, #237; evidence in #236). The most frequent
blocking review finding was a sentence in another file that still stated a number, limit or default the change had
made untrue. Neither sweep caught it: the Lead's plan sweep looks for enumerations and "only these …" statements,
and the Dev's documentation rule traces the sentences the Dev writes, so a sentence in an untouched file kept the old
value until the Reviewer found it, at the cost of a fix round and a delta round. LarsLaskowski/Vandox#305 repeated
one memory figure in four files, LarsLaskowski/Seluna#110 fixed a budget figure to a new wrong value, and
LarsLaskowski/Seluna#140 left the old value in the option text of record 0043.

`figure-check.py` is a tool of its own rather than a part of `scope-check.py`, whose findings are blocking and which
runs on fork pull requests through the API: a hit here is only a candidate (an equal number can state another
quantity), so it warns and never fails. It reads the old values per file — what the removed lines hold and the added
lines of the same file do not — so a value moved within a file is no hit, and renames are compared with their old
version. Released decision records state what held when they were released and cannot be edited, so they are not
searched; neither are changelogs, which name old values on purpose, nor the template text of marked files and the
managed `process.md` and `_template.md` files, which a product change cannot fix. The trivial values default to the
single digits, 10 and 100 rather than the issue's 0, 1, 2 and 100: prose numbers its steps, list items and counts with
single digits, and every such line would otherwise be a hit. The Dev runs the tool before handing back the
documentation, when the hits are cheapest; step 7 runs it again after the merge of `main` and the Code Officer's
edits, sends a hit the Dev did not confirm back to the Dev and the rest to the Reviewer. It runs in the tiers with a
Dev and a full code check (`trivial`, `standard`, `security`); a `patch` changes a literal or a configuration value
more often than any other tier, but its step 7 runs only *Gates of a patch* and it has no Dev to route a hit to, so
adding the tool there is a change of that table and of who fixes a hit in a `patch`.

## Deterministic rules in a tool: the next step and the gate stamp (squad-next.py; gate-stamp.py; squad-log.py `--summary`; routing.md, Gates of a patch, Pipeline steps 7–9, Plan challenge and PR approval; orchestration.md, Launch model and Continuing a member; squad-issue and squad-spec; AGENTS.md of the template, Writing rules)

Found in the review of 2026-11-05 against the five consumers (#234, #238). The orchestrator carried about 12,000 words
of procedure through runs of several hours (`squad-issue` 2,889, `orchestration.md` 2,502, `routing.md` 5,226,
`team.md` 1,309), and the rules it lost were the mechanical ones, each lesson so far answered by another sentence:

- the Tester without `model: opus` in a `security` run: LarsLaskowski/Vandox#301, LarsLaskowski/Vandox#314 and
  LarsLaskowski/Seluna#140, before them LarsLaskowski/Censio#11;
- the continuation cap: LarsLaskowski/Seluna#108 continued the Tester ten times (about 368k tokens) and the Dev eight
  times;
- gates taken from a member's report instead of the orchestrator's run: LarsLaskowski/Vandox#305 ("Dev reported
  Coverage gate PASS"), LarsLaskowski/Vandox#304 ("per Tester"), LarsLaskowski/Vandox#329 ("analyzer clean
  (Tester)");
- the grep for plan-named tests before step 7 skipped: LarsLaskowski/Vandox#337 (two deferred tests never written,
  found by the Reviewer) and LarsLaskowski/PlexToJellyfinSync#233 (the coverage launch skipped, three tests missing);
- rows or steps missing: steps 10 and 11 in LarsLaskowski/Vandox#305, #300, #291 and #329, step 12 in
  LarsLaskowski/Censio#15 and #16;
- the wrong review set: LarsLaskowski/Vandox#307 ran a Security diff review on a `standard` tier.

`squad-next.py` is run after every row and prints the next step instead of asking the orchestrator to remember it.
It reads the state from the log, so the step cells it prints are the ones it reads back (`6 Implement (G2)`,
`8 Review delta`), and verdicts come from the `VERDICT:`/`RESULT:` line the members already end or start their
reports with; a row without one is named and both ways are printed, rather than guessed. It decides fresh or
continued from the launch trailers `squad-log.py` writes (continuations, tokens, the model a launch ran on), so the
cap and the model rule of *Continuing a member* are applied before the launch; `squad-log.py` still warns after it.
It runs `plan-check.py` and `--matrix` itself, which is what was skipped in Vandox#337 and PlexToJellyfinSync#233.
Judgment stays with the orchestrator: whether the Tester's coverage pass is due, whether a decision is open at step
9, who owns a finding; for those the script prints the conditions and both launches. A launch the log cannot foresee
— a CI failure or a review comment in step 11 — is asked for with `--launch squad-<role> <mode>`.

The gate stamp is a tool of its own rather than a mode of `squad-log.py`, which only writes and sums rows; it writes
its row through `squad-log.py`'s writer and shares its `--stdin` path after step 10. It names a commit, not a working
tree: it refuses to run while a file outside `specs/` is changed or untracked, and a stamp counts for every later head
whose code (everything outside `specs/`) is the same, so the bookkeeping commits of the log do not stale it. That
moves "run the gates, then commit" to "commit, then run the gates"; a commit is local, and the push still follows the
passing stamp. The gates are the ones of step 7 by tier, read by name from `stack.md` (the first code span of the
row, every profile's row in a repository with several profiles), and for a `patch` the rows of *Gates of a patch* by
the kind of each changed file, which the orchestrator used to pick "without judgment" by hand. *Test (project)*
needs the project of the changed code, which no script can name: `--project NAME=VALUE` fills its placeholder, and
without it *Test* runs, the next broader gate the rule already names. A verbatim documentation fix needs only *Format
check*, `scope-check.py` and `decision-check.py` and no delta round, so `--verbatim` stamps exactly that, and only on
top of a passing full stamp with a documentation-only difference; otherwise every verbatim fix would have run the full
suite again. A merge of `main` that took both sides unchanged needs the gates again but no review round (*Merge
conflicts*): `squad-next.py` keeps the earlier round when the commits since its stamp are such merges alone (no combined
diff). `--verify` is the first item of the step-9 checklist; `squad-log.py --summary` exits 6 without a passing stamp
on the code head, but only when the branch changes code outside `specs/` (a run that ends in *Outcome "no change"* has
nothing to stamp) and without the check of `main`, which may move on before the wrap-up.

The rule files lost the procedure the tools now carry: which gates step 7 runs and in what order, who picks the rows of
a `patch`, the model of the first Tester launch, the examples and the logging options of *Continuing a member*, the
fresh launches spelled out in `squad-issue` steps 6 and 9, and the plan-check runs of both skills. The rule that a
deterministic lesson goes into a tool, with the rule text becoming a pointer, is in the template's `AGENTS.md`
(*Writing rules*), so the next lesson of this kind does not add a sentence.

## The consolidation after #234–#250 (AGENTS.md of the template, Writing rules; template-check.py, `RULE_WORDS_BASELINE`)

The lessons of #234–#250 took the rule files from 25,820 words (the consolidation of #186) to 30,048, 16.4 % over the
baseline. Most of the growth was procedure that `squad-next.py`, `gate-stamp.py`, `squad-log.py --agent-id`,
`plan-check.py` and the file guard now carry, still spelled out in the rule text, and rules restated in the
orchestrator's skills next to the `routing.md` or `orchestration.md` section that holds them. The consolidation removed
no rule: the tool prose became a pointer to the tool (which gates step 7 runs, the figures `--agent-id` reads, the exit
codes of `--summary`, the review set of a tier, the model of a Tester launch, the matrix run before step 7), the
skills point to the section instead of repeating it, the spec sections of the Lead's mode `spec` are the comments of
`specs/_template/spec.md`, and the hook details of `team.md` are the hooks' own docstrings. The continuation cap keeps
its numbers in *Continuing a member*, because `create-pr` continues its reviewer without `squad-next.py`. The review of
every removed sentence found three places where the shortening had lost something (the cap's numbers, the files
`routing.md`'s section names belong to, the tiers `figure-check.py` runs in), restored before the merge. The rule
files then held 28,656 words, the new `RULE_WORDS_BASELINE`.

## The template's SonarQube Cloud analysis covers the hidden tool directories (sonar-project.properties; template-check.py, `SONAR_RULES` and the Sonar sources)

Found in the refresh of LarsLaskowski/Censio#110 to `v2026.11.06` (#261): the quality gate failed with a reliability
rating C on five findings in template-managed tools (`gate-stamp.py`, `figure-check.py`, `decision-check.py`,
`squad-log.py`), which the target cannot fix. The template's own SonarQube Cloud analysis had passed, because
`sonar.sources=tools,core,profiles,multi,seed` never reached them: the scanner skips the hidden `.squad/` and `.claude/`
below a source directory, so it analysed the four files in `tools/` (2,211 lines) and none of the 23 a target receives.
A local scan of those 23 files found exactly the five findings and nothing else. `sonar-project.properties` now lists
each hidden tool directory as a source, and `template-check.py` fails when a distributed Python file lies outside
them, so CI's analysis sees what the targets' analysis will. `.coveragerc` measures the same directories (`source` had been
`tools` alone), so the coverage of these files reaches the analysis as well.

Three of the rules have a local check in `SONAR_RULES` (S5850 in a lookahead, which the check missed because it read
the `?=` of a group as the start of its first alternative; S6019; S7632, which Sonar raised only for the one `noqa`
explanation holding a colon, not for the others in parentheses — a wrong reading, see the next section). Each check
flags the original findings and nothing else in the template. S8786 (super-linear backtracking) had no local check
yet, and the possessive quantifiers `CODE_NUMBER` received did not satisfy it (next section). The S3776 finding was 16 where complexipy 8.3 measures 15: complexipy leaves
out the `or` in `a or (b if c else None)`, so `check_complexity` can pass a function SonarQube Cloud rejects by one.

## S7632 and S8786 are checked against Sonar's own analyzer (template-check.py, `SONAR_RULES`; figure-check.py, decision-check.py)

Found in the refresh of LarsLaskowski/Censio#110 to `v2026.11.07` (#263): two of the five findings of #261 were still
reported, at the lines #262 had changed, and the template's analysis of `main` after the merge of #262 reported the same
two. SonarQube Cloud's analysis of #262 itself, on its head commit and with both files in it, had reported none, so a
clean PR analysis is no proof that a template-managed file stays clean in a target.

The check that agreed with `main` was a local run of SonarSource's Python analyzer (`sonar-python-plugin` 5.32 from
Maven Central, its `TestPythonVisitorRunner`) with the 396 `python:` rules of *Sonar way comprehensive*, the profile of
every consumer: on `main` it reported exactly the two findings, on this change none in any Python file a target
receives or `tools/`. The profile's other 82 rules (`pythonsecurity`, `pythonbugs`, `pythonenterprise`,
`pythonarchitecture`) are not in the open analyzer. What the run showed about the two rules:

- S7632 is about a comma, not a colon: Sonar reads `# noqa: A1, B2` as a list, so a comma in the explanation after the
  keys starts a key that is none (`# noqa: BLE001  (a, b)` is reported, `(x: y)` is not). The original comment held
  both; #262 replaced the colon and kept the commas. The explanation now stands on a comment line of its own, and the
  local check looks for the comma.
- S8786 reports an unanchored regex that starts with an unbounded repetition (greedy, reluctant or possessive, also in
  a group or after a lookbehind) followed by something that can fail: `\d+x`, `[^,]+,`, `\s+$`, `\d++x`. A compiled
  regex counts only once the module calls a method on it (`.match` included), and one that is fullmatched as well as
  searched counts as anchored at the end, which is why `CODE_NUMBER`
  (`findall` and `fullmatch`) was reported with possessive quantifiers and an atomic group alike, and even as
  `(?<![\w.])\d+`; a regex that starts with `^`, `\A` or `\b`, with a single character (`\d[\d_.]*`) or with a
  bounded repetition is not. `figure-check.py` now matches the run `\d[\d_.]*` and takes the number from it in
  `code_number()`, which returned the same matches as the old regex on 500,000 random strings. The local check follows
  the rule as observed and also reports `[a-z]*x`, which Sonar leaves alone.

## Lessons from the setup documentation run (routing.md, Operator environments and documented procedures, Pages the session cannot open, PR approval and Escalation to the Product Manager; orchestration.md, The stop hook, Draft until green and Merge conflicts; team.md, Git and GitHub; plan-check.py; squad-next.py; git-guard.py; squad-lead.md; squad-reviewer.md; squad-dev.md; spec.md template)

The `squad-spec` run on LarsLaskowski/Seluna#20 (pull request LarsLaskowski/Seluna#153) wrote user-facing setup
guides for a GitHub App and a Cloudflare Worker; its lessons came here as #266 (Seluna#159).

- **Dry-run markers.** The rule that every statement no run had shown "is marked as such in the document" put
  "Not yet confirmed by a test run: …" notes into the published guides. After the dry run the Product Manager had
  them all removed and ruled that guides must not depend on third-party page wording at all. Such statements are now
  `unverified` rows of the plan's *Verified facts* with the dry run as their owner — the plan template already had
  that form — and the spec asks how far a guide may rest on third-party pages before anyone writes one.
- **Pages the session cannot open.** The Dev added links to third-party documentation the Reviewer could not fetch:
  the agent proxy answered 403, and the documentation repositories could not be attached. The Product Manager
  verified them at the Lead's request, a step no rule had. The Reviewer now lists such links as `unopened` instead of
  judging or dropping them, the plan names who opens them, and step 9 waits for that confirmation.
- **Bookkeeping while waiting.** Once the PR is open the stop-hook rule said not to commit half-finished or
  bookkeeping-only work, but the cloud container was reclaimed between turns while the run waited days for the
  Product Manager's dry run; uncommitted `log.md` rows would have been lost, so `specs/`-only commits were pushed to
  the early draft PR anyway, each re-running CI. A commit that touches only `specs/` changes no code head
  (`gate-stamp.py` and the review round judge the last commit outside `specs/`), so the cost is one CI run per wait.
- **A PR marked ready early.** The user marked the early draft PR ready for review before the dry runs, then turned
  it back into a draft; no rule said what the orchestrator does then. It now asks once and never flips the state
  itself: the state is the user's, the pipeline's remaining steps are not.
- **An approved plan after a tools merge.** A template refresh merged into `main` during the run changed
  `plan-check.py` (numbered N-ids in the spec, `PLAN_MAX_WORDS` for tier `trivial`). `squad-next.py` runs
  `plan-check.py` after every row before the PR, so after the conflict merge the approved plan of 2,883 words failed
  with "over twice … split the scope", and the orchestrator improvised a Lead `revise` launch. A size limit exists to
  keep a plan cheap while it is written and challenged; splitting the scope of an approved plan mid-run would reopen
  what the challenge and Security's review settled. So once the log has a row of step 4 or later the size only warns,
  and every other new finding (the N-ids) still goes to the Lead, as a revise of the form with the scope unchanged.
  Letting `plan-check.py` apply the rule version the plan was approved under was the other option; the tools keep no
  older versions to compare against.
- **Deleting a file.** The Dev's `git rm` of a document the plan deletes was refused by `git-guard.py`; it deleted the
  file with `rm` and handed the staging to the orchestrator, which worked but was improvised. `git add <path>` of a
  deleted tracked file stages the removal (Git 2.0 and later), and `git add` is the one Git write members keep, so a
  deletion is `rm` plus `git add`, named in the report; the guard's denial of `git rm` and `git mv` now says so. The
  orchestrator's `git status` check after a report restores only what the report does not name, which is what it
  was for: the effects of a Git write a member should not have run (`git rm` and `git mv` in Vandox#40).

## A plan without API skips the skeleton (specs/_template/plan.md, Signatures; squad-lead.md; plan-check.py; squad-next.py)

Two runs in PlexToJellyfinSync shared one cause (#268). In PlexToJellyfinSync#277 (the run of PlexToJellyfinSync#273)
the plan added only a private method and said there would be no skeleton; the orchestrator logged step 4 as skipped
and steps 5 to 7 passed, but `squad-next.py` counted only a Dev row as step 4 and printed the skeleton launch at every
call, so its output could not be followed from step 5 on. In PlexToJellyfinSync#280 (the run of
PlexToJellyfinSync#275) the plan said "no public API changes; no skeleton" but named the private members in backticks
under *Signatures*; `plan-check.py` read every backticked text there as a declaration, so `squad-next.py` demanded
the skeleton, and the Lead had to reword the section twice before no code formatting was left in it. A skeleton is
compile-only API for the Tester's tests, and no test calls a private member, so the template keeps private members
out of *Signatures*; both tools also accept the explicit statement, a "none" or "no API" section and an
orchestrator row that logs step 4 as skipped, so a plan written the old way costs no reword and no stuck run.

## The matrix counts the branch's tests only; the Reviewer names the SHA it reviewed (plan-check.py; specs/_template/plan.md, Verification without tests; squad-reviewer.md, Inputs and Output; squad-next.py; squad-issue, step 8)

Lessons of the run of Seluna#158 (Seluna#166, #272). A tier-`trivial` plan without production or test code wrote its
*Tests per criterion* cells as `check (below)`. Only a cell that starts with `CI:`, `manual:`, `after merge:` or
`check:` names a kind, so these became unit test names, and the row won over the plan's *Verification without tests*
lines: its manual link check vanished from the matrix. The matrix then counted any test file that held the criterion
id and passed AC1, AC3 and AC4 on `src/outbox-retry.test.ts`, the test of an unrelated earlier run whose tests are
named `AC1 …`; even after the plan was fixed, AC2's row still listed that file beside the real one. Neither the plan
check nor the matrix before step 7 flagged it; the orchestrator found it while filling in the matrix and improvised a
Lead revision after the review round, which pushed the plan over its tier's word limit. Criterion ids restart with
every run, so an id in a test file the branch leaves alone says nothing about this run: the matrix counts it only in
a file the criterion's row names or one the branch changes, and a test name still counts anywhere. A plan with
*Verification without tests* skips steps 4 and 5, so a test name in it can only be a test that exists already, which
`plan-check.py` checks at step 2; a criterion verified two ways is reported there and shown in the matrix instead of
one way being dropped. In the same run the Reviewer's round-1 report named the code SHA `c2004ea51bb…` while the
stamp's was `c2004ea43bb…`; its diff range was right, but the orchestrator had to check that by hand. The Reviewer now
copies the SHA from `git rev-parse` into its verdict line, and `squad-next.py` compares it with the stamp: a verdict
without a SHA, or one naming other code, ties the round to no stamp and the Reviewer is continued on the stamp's SHA.
SonarQube Cloud then reported python:S5843 on the extended `LEADING_IDS` of `plan-check.py`: complexity 23 over the
limit of 20. `template-check.py` now counts it the way that number came about (a quantifier and a lookaround add their
nesting depth, a character class 1) and reports a regex over 20; it leaves out a regex written as several adjacent
literals, since main's analysis carries no issue for two of them at 30 and 44 by the same count.

## A release is rehearsed on every consumer before it is tagged (tools/rollout-check.py; tools/release.py, the `[Seed]` line; AGENTS.md of the template, Releases; adopt-template, step 1)

Two releases in a row needed a fix pull request once the rollout had started (#302). v2026.11.2 brought tool changes
(#280) that nobody had reviewed with the squad's reviewer charter; the `squad-reviewer` round of the refresh pull
requests (PlexToJellyfinSync#283, DockerUpdateGuard#410, Seluna#175) was the first to read them and found six defects,
fixed in #283 and released a day later, so every target was refreshed twice. v2026.11.3 added a sentence to the
`dotnet` seed (#287) naming CA1034 and CA1724, which none of the consumers' analysis levels reports; a probe with
Censio's analyzer versions showed S2344 and RH2101–RH2108 instead (#293). Seeded files are not refreshed, so each .NET
refresh pull request had to carry the sentence over by hand, and nothing listed which seeded files the release had
changed. Vandox#400 also had to wait for Vandox#399: `config-check.py` with the full history failed on the target's own
`main`, which the refresh found and no check before the release could. The rehearsal applies the release candidate to a
scratch copy of every active consumer and runs what a refresh runs there; the one review of the release diff gives the
reviewer the same diff five refresh pull requests would review five times; a claim about an outside tool carries its
evidence from a consumer's build; and the release section names the changed seeded files, so the carry-over is read,
not reconstructed from the diff.

## Lessons of the Vandox#342, Vandox#401 and Censio#23 runs (gate-stamp.py; squad-next.py; squad-issue and squad-spec, steps 1, 7 and 10; routing.md, Bug or feature and Changes without production or test code; orchestration.md, Verbatim documentation fixes; squad-reviewer.md; team.md, Git and GitHub; squad-dev.md; squad-lead.md, mode revise)

Both runs' first step-7 stamps failed in a cloud session's shallow clone, on `decision-check.py --require-history`,
after the gates before it had run; in Vandox that cost a second 10-minute stamp (#294). The intake now unshallows,
and the stamp refuses before its first gate. A documentation-only change in Vandox#342 ran the backend and agent suites
(1,231 tests, 8–10 minutes) and was killed by a 590-second timeout (#295): a branch of Markdown files only has nothing
to build, analyse or test. The same run had no place for the Product Manager's measurements (#296) and spent a Lead
launch, a Dev launch, a stamp and a delta round on one trailing space (#297). Censio#23's working record would have
had to be re-typed into the comment tool (45 KB, #298); its Dev staged files and then tried `git reset`, and reported
an unchecked assumption about existing code (#299; `git add` stays allowed, the coverage gate counts tracked files
only); Security's second plan rejection was a signature left unchanged beside a revised *Approach* (#300). Vandox#401
and #402 ran as one pull request without a rule for it (#301).

## Lessons of the Censio#24, Censio#133, Vandox#362, Vandox#370 and DockerUpdateGuard#320 runs, and the report of 2026-11-01..11-10 (squad-next.py; plan-check.py `--matrix`; gate-stamp.py; session-usage.py; squad-report.py; git-guard.py; sonar-rules.py; routing.md, Changes without production or test code, Dry-run artifacts, PR approval and Outcome "no change"; orchestration.md, Continuing a member and Draft until green; squad-lead.md; squad-dev.md; squad-tester.md; the dotnet seed's Skeleton and Analyzer gate)

In Censio#24 the orchestrator's checklist row named "the Lead's NOT APPROVED fix … done", and `squad-next.py`, which
matched "not approved" anywhere in the row, asked for the fix again (#319); the approval is now read from the Lead's
`RESULT:` line and the row's first words. The same run's Tester agent of a coverage pass was continued for the next
group's tests first, and a Dev agent past 300,000 tokens was continued: `squad-next.py` had named the right agents, but
the orchestrator kept only each member's last agent id (#320). A Lead `decide` folded the verbatim *Challenge notes*
and the orchestrator was sent back to append them (#318). Every .NET skeleton raised RH2003, S2325, S4487, CS0067 or
CS0649 besides the two ids the pragma allowed (#306, also DockerUpdateGuard#414, where a DI registration in the
skeleton made a criterion's test pass before it was red). Censio#133's coverage pass for four deferred tests was
skipped because the gate passed (#307), and its matrix listed test files of other features that carry the same `AC2`
category, with a backtick lost from a cell of several code spans (#308).

Vandox#370 changed no production code, yet its plan gave test documentation and a dry-run test to the Tester, which
`squad-next.py` did not launch, and the hook denied the Tester `git apply --check` (#314, #315); its plan assigned a
`stack.md` edit to the orchestrator, against the rule that the orchestrator never does a member's work (#316). In
Vandox#362 the Lead's no-change comment thanked the repository owner, who posts it, for the report (#317).

The report of 2026-11-01..11-10: six Censio runs ended without step 12 because the owner merged within minutes of the
PR turning ready (Censio#102, #104, #113, #115, #123, #127; #311), and Censio#134's metrics, posted seven seconds after
the merge, were dropped by `squad-report.py` (#310). The orchestrating session carried 17–49 % of the weighted figure
on Sonnet and up to 86 % on Fable (Vandox#405; Seluna#166 63 % on Opus; #313). 6 of 22 Censio squad PRs got SonarCloud
issues the local gate never reported (S3776, S1192, S107, S2589), because SonarAnalyzer.CSharp runs *Sonar way core*
(166 rules) while the consumers' profile is *Sonar way comprehensive* (379; #312); `sonar-rules.py` writes the
difference at `suggestion` by default, so the gate reports it in changed files while untouched code keeps building.

## .NET 11 in the dotnet profile (the seed `.config/dotnet-tools.json`, `ci.yml`, `dependabot.yml` and `stack.md`; the managed SessionStart hook)

A probe with only the .NET 11 SDK (11.0.100) installed, on a `net11.0` class library and an MSTest project, 2026-11-11
(#322): `reihitsu.cli` 1.1.0 and 1.2.0 target `net10.0` and name no roll-forward, so with the seed's `"rollForward":
false` `dotnet tool run reihitsu-format` stopped with "You must install or update .NET to run this application …
'Microsoft.NETCore.App', version '10.0.0'", and with `true` it formatted the file. `dotnet-sonarscanner` rolls forward
by its own runtimeconfig (`LatestMajor`). The analyzer build with an SARIF error log (Reihitsu.Analyzer 1.2.0,
SonarAnalyzer.CSharp 10.35) and `coverlet.collector`'s Cobertura report behaved as on .NET 10. NuGet lists
`Microsoft.AspNetCore.Mvc.Testing` and `Microsoft.EntityFrameworkCore` 11.0.0 for `net11.0` only, while
`Microsoft.Extensions.Logging` 11.0.0 still targets `net10.0`: only the first kind is held back from Dependabot's
major updates.

With the .NET 10 and 11 SDKs both installed, `reihitsu-format` under `"rollForward": true` still ran on the
Microsoft.NETCore.App 10.0.15 runtime (host trace), so the roll-forward only takes effect where .NET 10 is missing.
`actions/setup-dotnet` installs the versions of both `dotnet-version` and `global-json-file` when both are given, and
honours `rollForward: latestFeature` (its README at the pinned v6.0.0). Vandox keeps its `global.json` current through
Dependabot's `dotnet-sdk` ecosystem (10.0.100 → 10.0.401 → 10.0.402 → 10.0.403), while Censio, without it, still names
10.0.100: with `latestFeature` that is only the lowest band allowed, and its CI installs the newest 10.0 SDK, but the
file no longer says what builds.

One major per repository, though several are installed (the owner's decision on #322): a project `dotnet new` adds
gets the major of the SDK `global.json` selects, and Dependabot no longer offers the next one, so the remaining way to
a second major is a hand edit, which `dotnet_major.py` reports in the *Analyzer gate* of that change. On the four .NET
consumers it found .NET 10 everywhere: Vandox 1 target framework and 2 images (as `<NAME>_IMAGE` and `<NAME>_TAG`
build arguments), DockerUpdateGuard and PlexToJellyfinSync 5 target frameworks and 2 images each (image references in
build arguments), Censio 15 target frameworks and 2 images.

## A continuation past the cap is named until the next fresh launch (squad-next.py; squad-issue, step 1)

Censio#25's Dev agent reached 518,670 tokens and 8 continuations (Censio#146, #324). Its log, cut before `8 Fix (round
1)`, `9 README fix` and `9 Durations` and replayed with v2026.11.4's `squad-next.py` and with `main`'s, gave a fresh
launch each time (the agent was at 365,086 tokens after the documentation of G3, which at 282,582 had still been
within the cap): the tool was right, and the orchestrator continued the agent all the same, warned only by
`squad-log.py` when it logged the row. The warning now stands at the top of every `squad-next.py` output until the
member's next launch is fresh.

## git apply by allowlist, and Microsoft.Extensions held to the major (git-guard.py; the dotnet seed dependabot.yml)

Security's diff review of Censio's v2026.11.5 refresh (#328): with a read-only option present, `git apply
--build-fake-ancestor=.git/index` still wrote the index (git 2.43.0; a staged file dropped from it), which the
denylist of #315 let through. The guard now allows `git apply` only with options that write no file. The review of
PlexToJellyfinSync's refresh found its only .NET-versioned packages, `Microsoft.Extensions.*`, at 11.0.0 with a
`net10.0` target as well, which Dependabot's grouped NuGet update would have proposed.

`sonar-rules.py` and path sections (#330): in Vandox's refresh the tool left S107 out of the block because
`[tests/**.cs]` turns it off for test code, which would have dropped S107 for the production code that Vandox had
enforced as an error since 2026-10-12; DockerUpdateGuard's migration section dropped S1192 the same way. Only a
setting for every C# file is now the project's own choice.

## S5869 and the overlap form of S8786 (template-check.py, `SONAR_RULES`)

Found in the pull request analysis of `tools/dotnet-baseline.py` (#344): SonarQube Cloud reported python:S5869 for
`[A-Za-z]` under `re.IGNORECASE` and python:S8786 for `(?P<id>[A-Za-z]+\d+)[^"]*"` and later `\d+\.\d+\.\d+\S* \[`, none of which
the local checks knew. Probes with SonarSource's analyzer (`tools/sonar-local.py --offline`, sonar-python-plugin 5.32):

- S8786 also reports two adjacent unbounded repetitions that can match a common character when something that can fail
  follows them, wherever they stand and whether the regex is searched or fullmatched: `x\d+\S* \[`, `x[a-z]+\w*y`,
  `x\d+\d*y`, `x\d*\d+y`, `x\s*.*?y`, `x\d+?\S*y`, `x\d+\S*+y`, `x(?>\d+)\S*y`, a group around the first included. It
  leaves alone repetitions without a common character (`x[a-z]+\d+y`, `x[a-z]+[^a-z]*y`), ones with a character between
  them (`x\w+ \w+y`), a pair with nothing after it (`x\d+\S*`) and a possessive first repetition (`x\d++\S*y`). It does
  not report S8786 in a test file at all (`test_*.py`), so `re.sub(r"\{\{TODO:\s*(.*?)\}\}", …)` in
  `test_config_check.py` stays clean.
- S5869 reports every character a class names twice: `[A-Za-z]` under `re.I` or `(?i)`, `[a-fA-F0-9]` under `re.I`,
  `[\w_]`, `[\s ]`, `[0-9\d]`, `[aab]`; not `[a-zA-Z0-9]`. Python's own parser folds a literal named twice before the
  local check sees the class, so `[aab]` is left to the cloud analysis.

The local check follows these observations on the parsed regex and flags nothing else in the template.

## S8997 in test files (template-check.py, `SONAR_RULES`)

Found in the pull request analysis of #347: SonarQube Cloud reported python:S8997 eleven times in
`tools/test_rollout_check.py`, for `tool.run = …` and `tool.run, tool.build_rehearsal = original, …` in test functions,
where `tool` is the module the test file loads at its top level. It left alone the same assignment in a helper method
that is no test (`build_with`), `sys.stdin = …` in `test_gate_stamp.py` and `test_git_guard.py` on `main`, and
`module.sonar_check = …` on a module a test loads itself (`test_sonar_rules.py`). `tools/sonar-local.py` has no check
for the rule. The local check follows exactly these observations and reports the eleven lines and nothing else in the
template; the tests now use `mock.patch.object`.

## A fallback for an artifact the Product Manager builds (routing.md, Criteria verified only in CI; orchestration.md, An artifact the Product Manager cannot build)

Vandox#418: the plan of the .NET 11 move made AC4 a Product Manager's check on a Docker image the Product Manager was
to build; they could not build on the target NAS, and step 9 stopped until the orchestrator started a Docker daemon in
the cloud session and handed over a `docker save` archive. The recipe was probed again in a cloud session for #366
(Docker 29.9.2): `dockerd --iptables=false --bridge=none` starts, a `FROM alpine` build with `--network host` and the
session proxy as build argument pulls its base image and reaches the network from a `RUN` step, and `docker save` writes
the archive.

## Dependent issues are stacked on purpose (squad-issue, step 1, Several issues in one request)

DockerUpdateGuard#433: three runs that changed the same line of `squad_settings.py` were stacked without a rule. The
pull request of the third targeted the second's branch and was merged there, so its `Closes` never reached `main`; the
squash merge of the first left the second with a conflict that had to be merged by hand.

## A merged session branch is not reused; notes are copied by a tool (squad-issue, step 1; routing.md, Plan challenge)

PlexToJellyfinSync#298: the session prescribed a branch whose pull request was merged; restarting it needed a
force-push, which the auto mode denied. In the same run the orchestrator retyped Security's notes into a heredoc and
wrote the new text on both sides of a "replace … with …"; Security caught it in its delta confirmation.
`squad-notes.py` copies the report from the member's transcript instead.

## A finding the plan already orders needs no Lead decision (routing.md, Non-blocking findings)

PlexToJellyfinSync#292: a non-blocking finding that only asked for the deletion of an empty `ItemGroup`, which the
plan's *Approach* ordered, cost a full Lead `decide` launch before the fix round. The same run had to launch a Dev in
step 6 only to confirm that a group's skeleton had been its whole change, which `6 Implement skipped (G1)` now ends.

## Branch conditions on new code (coverage-check.py)

DockerUpdateGuard#430: a refactoring of 333 call sites passed the local gate at 81.4 % line coverage while SonarQube
Cloud failed at 69.7 % on new code, counting 68 branch conditions (41 uncovered) of the status switches around them;
closing the gap took two rounds after the pull request was open.

## Size limits are counted by the scripts (squad-lead.md, mode plan; plan-check.py)

Censio#156: the Lead measured `.squad/project.md` with `wc -w` at 1481 words, `config-check.py` counted 1519 (each
stand-alone em dash is a word for `str.split`), so the first edit missed `PROJECT_MAX_WORDS`. In Censio#148 the Lead
shortened unrelated sections because `plan-check.py` counted the *Security review* section the Lead's instructions
exempt.

## S1481 for a parameter that is only augmented (template-check.py, `SONAR_RULES`)

Found in the pull request analysis of #376: SonarQube Cloud reported python:S1481 ("Remove the unused local variable
`errors`") for `errors += workflow_hardening(…)` in `check_seed_workflows`, where the parameter `errors` is the target
of the augmented assignment and read nowhere in the function. It left alone `errors += […]` in `check_merged_yaml`,
whose `errors` is also read (`errors.append`), and `errors += release.check(text)` in `check_changelog`. The local
check reports a parameter whose only use is such an assignment, which is that one line; the code now calls `extend`.

## Skeleton gaps of a glob, a directory or a bare name (squad-next.py, `skeleton_gaps`)

Three runs got a false "the skeleton changed none of …" before step 5: DockerUpdateGuard#280 (`src/…/Portainer/**`
and a directory), DockerUpdateGuard#462 (test files named without their directory) and Censio#34 (a bare name and
`src/Censio.Companion.Core/*`). Each time the orchestrator checked `git show --stat` and went on; the risk was an
unneeded Dev round. In the same DockerUpdateGuard#280 run the Tester's G3 tests-first was logged as a continuation of
an agent already at 397,492 tokens; the current `pick_chain` names a fresh launch for that log, so the tool needed no
change there, only a regression test.

## A plan-ordered finding fixed verbatim (squad-next.py, `review`)

DockerUpdateGuard#288: `VERDICT: BLOCKING 0 | NON-BLOCKING 2 (1 plan)`, both verbatim documentation fixes applied and
logged as `[NON-BLOCKING, verbatim]`; the plan-ordered one was still added to the blocking count and cost a delta round.

## A manual criterion that fails before the review (routing.md, Loop limits)

Vandox#47: the Product Manager's timing of AC10 on the reference NAS measured 2,386 ms against 1,000 ms at step 7. With
no rule the Lead improvised two task groups (G5, G6), three NAS runs and two extra Security plan deltas. The owner set
the limit at two groups before the escalation (the other loop limits allow two rounds too).

## `[skip ci]` on commits that only save work (orchestration.md, Commits)

Vandox#47: the stop hook's commits put dozens of unfinished heads (tests that fail on purpose, log rows, documents in a
rewrite) on a branch with an early draft PR; each push ran Backend, Analyze, SonarQube, Release build and Agent, and the
real failures were hard to tell from the planned ones. The owner chose the rule as proposed. GitHub reads only the head
commit of a push, and a required check never reports on a skipped head, which is why the stamped, reviewed and ready
heads must not carry the marker.

## A hung full-tree format and a re-sent report (team.md, Format; orchestration.md, Continuing a member)

Vandox#46: the Dev's skeleton launch started a full-tree `reihitsu-format` that hung; the agent ended its turn waiting
on it, and its identical report reached the orchestrator about 20 times (about 1,100 s and 30 orchestrator turns).

## Signature limits and the size caps (squad-lead.md, mode plan)

Vandox#46: the plan fixed a `[LoggerMessage]` signature with 11 parameters (S107 allows 7), interface parameters
`from`/`to` (CA1716) and nested helper types (RH2101), each found only at the skeleton; the word caps made the Lead
trim settled paragraphs in at least five launches. DockerUpdateGuard#267: the plan named one sentence about the
clients with `TransientHttpRetryHandler` but not the §3 list of the same clients, which the review found.

## Workflow-level write permissions (template-check.py, `workflow_hardening`)

PlexToJellyfinSync#315: the v2026.11.11 refresh touched `ci.yml`, and SonarQube Cloud failed the quality gate on
githubactions:S8233 ("Move this write permission from workflow level to job level", security rating C on new code) for
the seeded `checks: write`, which only the build job's `dorny/test-reporter` step needs.

## A growth limit per change and an entry form check replace the total size of project.md (config-check.py; plan-check.py; squad_settings.py seeds; apply-template.py, `RETIRED_SETTINGS`; seed project.md; squad-lead.md, mode plan; adopt-template, step 1)

#466. `PROJECT_MAX_WORDS` (1,500, #236) capped the total size of `.squad/project.md`, but a project.md in pointer form
grows with the product by design: every new security-relevant type, guarantee, integration kind and test double gets
one line, so every growing project reaches a fixed total. Each refresh or run then opened a "shorten project.md" issue
(LarsLaskowski/Censio#147, #174, #196, #208, #214, #245; LarsLaskowski/Vandox#463, #484; LarsLaskowski/Seluna#154),
and the maintenance pull request that followed cut pointers the members used: Vandox collapsed its test doubles into
`Recording*`/`Scripted*` wildcards, and Censio#245 proposed dropping the area links.

Words of `.squad/project.md` per merged pull request, counted as `config-check.py` counts them:

| Repository | Feature PRs in pointer form | Shortening PRs |
| --- | --- | --- |
| Censio (since #155) | +4 to +117, typically about +30 | 5 PRs: −176 (#234), −44 (#210), −252 (#198), −121 (#183), −371 (#155) |
| Vandox (since #380) | +22 to +101 | 2 PRs: −65 (#465), −203 (after #480) |
| Vandox (before #380, restating behavior) | +180 (#346), +286 (#313), +656 (#316), +681 (Hardened agent unit) | — |

The totals at the time: Censio 1,531, Vandox 1,496, DockerUpdateGuard 1,460, PiMonitor 1,349, Seluna 1,317 and
PlexToJellyfinSync 1,082, all close to the limit. The cost the limit protected against is small: 1,500 extra words are
about 2k tokens per launch of the five readers. The harm #236 described came from entries that restated behavior
(Vandox's 15,541 words, whose copies went stale), a property of single entries and of how much one change adds, not of
the total. A growth limit of 200 words per change never triggers on the pointer-form features above and catches all
four restating changes in the run that wrote them; the entry form check (50 prose words, code spans and links not
counted, so long type and file lists stay allowed) reports the restated values, limits and sequences themselves. The
Lead states the growth in the plan as it sizes an area document, so `plan-check.py` warns before the text is written.
Both stay warnings. The refresh removes the retired setting itself (`apply-template.py`) and reports a value a target
had set, since a seeded file is otherwise never touched.

## The test doubles live in the test document (docs/UNIT_TESTS.md seeds, Test doubles; squad-tester.md; squad-lead.md; squad-reviewer.md; team.md, Files; config-check.py; plan-check.py; file-guard.py; adopt-template, steps 1 and 6)

#468. Five members read `.squad/project.md` on every launch, but its *Test doubles* section concerns only some of them:

| Section | Lead | Devil's Advocate | Security | Tester | Reviewer |
| --- | --- | --- | --- | --- | --- |
| Security areas, Guarantees | ✔ | ✔ | ✔ | – | ✔ |
| Integration surface | ✔ | (✔) | – | – | ✔ |
| Test doubles | when the plan adds or changes a double | – | – | ✔ | ✔ |

The Tester's charter limited it to the section, yet a member loads the whole file, so every Tester launch read about
1,100 words of security and integration entries it does not use. The section was large and growing: 435 of 1,531
words in LarsLaskowski/Censio, 395 of 1,460 in LarsLaskowski/DockerUpdateGuard and 350 of 1,496 in
LarsLaskowski/Vandox. The documents disagreed: `AGENTS.md` (*Testing*) already said `docs/UNIT_TESTS.md` holds the
project's test doubles, while the profile seeds of that document pointed to `.squad/project.md`. And a new row took a
detour: the Tester reported its text and the orchestrator wrote it into `.squad/project.md`, although the Tester may
edit `docs/UNIT_TESTS.md` directly. The fallback (the Tester reads a guarantee in `.squad/project.md` that a test
touches and the plan does not name) covers runs without a plan, the `docs` tier and rework after a review finding.
`TEST_DOUBLES_MAX_GROWTH` (100) is about seven doubles at the typical 14 words per row; the refresh moves the section
verbatim, unshortened, and the PR lists both word counts so their development across releases stays visible.
*Integration surface* stays in `.squad/project.md`: the Lead and the Reviewer need it, and a file of its own would
save little.

## Size warnings of project.md are fixed in the run (routing.md, Scope of a product PR; orchestration.md, Squad lessons; gate-stamp.py; config-check.py `--project`; squad-lead.md, mode plan; adopt-template, step 1)

#467, the follow-up of #466. The size warning of `.squad/project.md` turned into issues in two ways: `adopt-template`
step 1 filed one on every refresh (LarsLaskowski/Censio#147, #174, #196; LarsLaskowski/Vandox#463, #484;
LarsLaskowski/Seluna#154), and feature runs reported it as a squad lesson (Censio#214, #245). Each issue led to a
squad-maintenance pull request that shortened the file, five of them in Censio since #155, and those pull requests
removed pointers the members used. A growth or entry warning is caused by the change in front of the squad, so the run
that writes the entry fixes it while its author still holds the context. No pipeline step ran `config-check.py`
before, so a warning reached nobody until a refresh; the stamp of step 7 now prints it, as no gate, because an older
entry the change does not touch must not block a product run.

## Raw bidirectional characters in changed files (scope-check.py; squad-tester.md)

Vandox#491: the Tester wrote a hostile-name array with a raw U+202E in two test files; the local Analyzer gate passed,
SonarQube Cloud failed the pull request on S6389 (Security Rating C), which cost a Code Officer launch, a new stamp and
a delta review after the PR was open. `scope-check.py` already rejected control characters in Markdown; source files
now fail on the bidirectional ones S6389 names, and the Tester writes such data as escapes.

## Internal data in supplied material, finished verification issues and wording-only edits (routing.md, Bug or feature; decision-check.py; docs/decisions/README.md)

Vandox#495 (run of Vandox#489): the Product Manager's benchmark output named data-volume paths, the kernel build and the
device model, and the run copied them into `measurements.md`, `plan.md`, the documents and released decision records,
with the working record linking the commits. The routing had no case for a verification issue the user asked the squad
to finish with supplied figures, so the Lead took tier `trivial` by reasoning that `docs` excludes `docs/areas/`. The
record freeze then refused the rename in the released records. The owner chose a Product-Manager-approved
`Wording-only edit:` line over a superseding record, which would have left the name in the released text.

## A block a plan repeats across files (squad-lead.md, mode plan; squad-reviewer.md, The conventions)

DockerUpdateGuard#542 (run of DockerUpdateGuard#40): the plan moved the duplicated try/catch into a helper but still told
the Dev to repeat about 18 lines of state handling in four pages; neither the plan challenge nor the review flagged it,
and SonarQube Cloud failed the draft PR at 6.6 % duplication on new code (limit 3 %). The fix needed a second stamp and
a delta review.

## A stopped Docker daemon is not "no Docker" (routing.md, Criteria verified only in CI)

PlexToJellyfinSync#327 (run of PlexToJellyfinSync#278): a plan fact had to be measured in a vendor runtime image; the
session had the Docker CLI, `docker info` failed for want of a running daemon, and the orchestrator reported Docker as
unavailable. The Lead escalated to the Product Manager and the PR was held as a draft; when the user asked, `dockerd`
started as root at once and the measurement ran in minutes.

## Reasons moved out in the second consolidation (#443)

The consolidation of #443 moved these reasons out of the rule files; the rules they explain stay where they were.

- **The continuation cap at 250,000 tokens** (orchestration.md, *Continuing a member*): a round adds tens of
  thousands of tokens, and `squad-log.py` warns past 300,000, so the cap leaves room for one more round.
- **PENDING from `sonar-check.py`** (orchestration.md, *Draft until green*): it is no problem of the head; the CI
  code analysis can lag the pushes by several commits.
- **Permalinks in the working record** (squad-issue, step 10): the comment tool takes its body as typed text, so a
  long document posted in full would be re-typed.
- **The orchestrator on Sonnet** (squad-issue, *Session model*): the orchestrating session re-reads its whole context
  on every turn and is often a run's largest cost.
- **Sizes by the checking script, never `wc -w`** (squad-lead.md, mode `plan`): `wc -w` counts a stand-alone dash
  differently.
- **Plan and spec edits applied by the orchestrator** (routing.md, *Plan challenge*): Dev and Tester may not edit
  those documents, so nobody else would apply a note's exact edit; for the same reason the Lead decides a Security
  note that leaves a choice or asks to fix now.
- **Objections ranked `major` or `minor`** (routing.md, *Plan challenge*): so the orchestrator routes them without
  judgment.
- **The orchestrator carries every document** (routing.md, introduction): subagents cannot talk to each other
  directly.
- **A patch with production code runs *Test with coverage*, not *Test (project)*** (routing.md, *Gates of a patch*):
  *Test (project)* writes no coverage report, and the *Coverage gate* reads the reports of the full run, the overall
  figure included.
- **The *Image build check*, not a full-tree build** (routing.md, *Criteria verified only in CI*): the check reproduces
  the Dockerfile's own order — manifests, restore, then the sources, a build without a restore — so it fails where the
  image build fails.
- **The manual test before the step-8 review set** (routing.md, *Criteria verified only in CI*): a document the test
  corrects is then reviewed once, not twice.
- **Third-party pages** (routing.md, *Operator environments and documented procedures*): a document that leads the
  operator through another provider's page or console rests on labels and layouts that change without notice, so the
  Product Manager decides how far it may rest on them.
- **No early draft PR for the *Sonar gate* alone** (routing.md, *Early draft PR*): every push to an open PR runs all of
  CI again, and step 11 reads the analysis anyway.
- **The *Outcome "no change"* comment waits for the Product Manager** (routing.md): it is a public statement on the
  issue.
- **Decision-record wording findings stated verbatim** (squad-reviewer.md, *Hard constraints*): records are the Lead's,
  and any other form of the finding costs a Lead launch just to reword a name, link, number or sentence.
- **Review before the push** (create-pr, step 6): the pull request opens on a reviewed change instead of collecting
  review rounds as comment threads afterwards.
- **One reviewer agent for both skills** (review-pr, step 2): `create-pr` and `review-pr` delegate to the same
  `squad-reviewer`, so the checklist, severity model and round semantics are identical before and after the push.
- **The verdict line leads the review body** (review-pr, step 3): the author sees whether anything is required without
  reading every thread.
- **A fix's reasoning in the commit message** (review-pr, *Answering findings on your own PR*): it stays with the code
  rather than in a review reply.

## Brace groups, the delivery round and untracked files (squad-next.py, `cell_paths`; session-usage.py, `Rounds`; coverage-check.py; team.md, Git and GitHub)

DockerUpdateGuard#453 (template #485): a *Files* cell `Dashboard{Update,Vulnerability,RuntimeWarning}ItemData.cs` was
split at the commas inside the braces, so `squad-next.py` sent the Dev back to a skeleton it had written. The member's
completion notification after its `SubagentHandback` call came minutes later and counted as a second round, so
`squad-log.py --agent-id` refused the member's first row. The permission check of that session denied `git add` to the
members; the coverage gate then left an untracked file out of both values with a warning and reported 100 % on code it
never measured.

## No tests first in tier trivial, red-first in a scratch worktree (squad-lead.md, mode plan; routing.md, Tiers; squad-tester.md, mode coverage; git-guard.py)

DockerUpdateGuard#278 (template #487): the Lead's tier-`trivial` plan said "step 5 does run, because production code
changes", read from the row's "Tests and coverage are still required"; the pipeline skipped step 5 as the row says, and
the Tester wrote the tests afterwards. Its check that the tests failed on the old texts used `git stash`, which the
guard denies; the scratch worktree that the mutation check already uses does the same without touching the tree.

## Lessons of the Vandox#52 run (squad-next.py, `manual_failure`, `short_handover` and `failed_gates`; gate-stamp.py; routing.md, Loop limits and step 7; orchestration.md, Continuing a member and Squad lessons; squad-tester.md; squad-lead.md, mode decide; team.md, Members)

Vandox#505 (template #483), from the run of Vandox#52 (PR Vandox#504): after the Product Manager approved amending AC10
(the measured figures stood, only documents changed), `squad-next.py` still asked for a second manual run. A log-only
commit while the stamp ran failed a stamp whose gates were all green on "HEAD moved". `squad-log.py --summary` listed
several continuations past 250,000 tokens (Dev G1 fix, G2 decide fix, Tester G2 coverage): the orchestrator continued
small fix rounds to spare a fresh launch re-reading its context, so a ready hand-over now makes the fresh launch the
cheap one. An IDE0007 finding in a Tester file cost a Code Officer launch of about 78,000 tokens for one word; the owner
decided the Tester fixes analyzer findings in its own test files. `issue_write` with `labels` returned HTTP 500 four
times, while creating the issue first and labelling it then worked.

## An orchestrator above Sonnet is named at intake (squad-next.py, `model_warning`; orchestration.md, Launch model)

Template #477: of the squad runs merged between 2026-11-09 and 2026-11-23 that recorded their orchestrator model, 88 ran
on Sonnet, 7 on Opus and 1 on Fable; the apps keep the model of the last session, so a new session inherits it. The
orchestrator carries 29 % of all weighted tokens and 72 % in `docs` and `patch` runs, at twice Sonnet's list prices on
Opus and five times on Fable. `session-usage.py` named the model only in the wrap-up, when the cost was spent. Haiku
raises no warning, so a cheaper orchestrator can still be tried.

## The answer to a notification is no round (session-usage.py, `merged_repeats`; squad-log.py, `check_rounds`; orchestration.md, Continuing a member)

DockerUpdateGuard#455, DockerUpdateGuard#456 and PiMonitor#219 (template #511, #518, #520): a fresh Lead or Devil's
Advocate launch whose `SubagentHandback` call the harness answered at once still counted two rounds, because the
completion notification came minutes later and the agent answered it with a text other than its report; only a
notification that repeated the report word for word was folded. Censio#45 (template #515): a Reviewer that stopped,
waited for its own background command and then sent the full report left two rounds too, and neither a plain row nor
`--continued` was accepted. A task notification never carries a task from the orchestrator, so the round it opens
belongs to the launch before it; `squad-log.py` printed `--round 1` only at the end of its refusal.

Censio#45 (template #515) also logged a Lead `decide` as `RESULT: DECIDED — FIX: orchestrator — regenerate the
images; Reviewer re-applies AC7 in the delta round`: the second item names the Reviewer, not an owner of a change, so
the row was refused as a `FIX:` item without an owner, and the warning did not say which item it meant.

## Rule files in the line ending Git stores, and pending rules a build passes with (analyzer_common.py, `stored_newline`; dotnet-rules.py; sonar-rules.py; dotnet_config.py; squad-reviewer.md; orchestration.md, Verbatim documentation fixes; dotnet analyzer-check.py; adopt-template, step 5)

F1-Telemetry#719 (template #552): `.editorconfig` and `.squad/dotnet-rules-pending.globalconfig` were committed with
CRLF in a repository that stores its text files with LF and has no `* text=auto`; `.editorconfig` had been stored
with LF before. `dotnet-rules.py` kept the line ending of the working copy, and the pending global config followed
it. `git diff --check` reported all 843 lines as trailing whitespace, each a `verbatim` finding by the reviewer
charter. `git -c core.whitespace=cr-at-eol diff --check` reports none of them and still reports spaces before a
carriage return and a blank line at the end of a file; `gate-stamp.py --verbatim` already kept the carriage return
as part of the line ending.

F1-Telemetry#719 (template #553): the old `.editorconfig` had switched RH2008, RH2009 and RH2111 off; the baseline
sets them to `suggestion`, *Build* passed, and the adoption gave them no pending entry until the first review round
raised it. The *Analyzer gate*'s SARIF logs of the same repository after the merge still held 72 IDE0007 findings
(`csharp_style_var_*` at `suggestion`) without an entry. SonarQube Cloud counted CA1822 on
`ChampionshipService.cs:57` as a new issue of the pull request although its diff of that file began at line 257;
making the private helpers static to clear the first findings turned their callers into CA1822 findings, and
moving them for RH7103 added 121 lines of new code that dropped the coverage on new code to 71.9 %.

## Release-review leftovers and a skipped skeleton (squad-next.py, `NOT_PR_ROW`, `NEGATED_NONBLOCKING`, `is_fix_note`; milestone-list.py, `finished_count`, `VERSION_AT_START`; plan template, Signatures; routing.md and orchestration.md, Milestones)

The release reviews after #542 and #547 (template #544, #545, #546, #549, #550) left non-blocking cases of their
heuristics open: a step-10 row `10 Draft PR for issue #5` kept the run at step 10; `nothing but non-blocking notes`
counted as a negation and lost the note; `Reviewer R2 re-checks the fix` was an unowned `FIX:` item although it
orders no work; DockerUpdateGuard v1.6.0 held one issue completed and #14 closed as a duplicate, so a milestone's
`closed_issues` overstates its finished work; and titles such as `M3 - v1.2` named no version.

Reading a `FIX:` item that opens with a finding's source and a verb of reviewing as a note (#549) dropped work in
the release reviews of v2026.12.3 whatever the item's head was taken to be: `Reviewer finding 3 confirmed, rename the
option`, `Security finding 2 verified. Escape the path there too`, `Reviewer finding 3 verified—rename the option`.
A wrong unowned item costs the Lead one correction, a wrong note loses the work unseen, so such an item stays unowned
and the Lead writes a note as `Reviewer — re-checks AC7` (`DECIDE_FORMAT`).

DockerUpdateGuard#672 (template #555): the plan of the run for #643 listed
`public static string GetSeverityFilterOption(string? severity)` under *Signatures* and added "The page change is no
API; the skeleton holds nothing of it". `states_no_api` read that "no API" as a statement about the whole change, so
the section listed no signature, `squad-next.py` skipped step 4, and the Tester's helper tests did not compile until a
later `coverage` launch (one extra launch, 80,573 tokens). Reading such a note as partial (after "is", or beside a
declaration marked `public`) broke realistic sections the release before handled right in both release reviews
("There are no API changes: `SessionCache.Evict()` stays private", "No API changes; the fix is inside the body of
`public async Task<int> CountAsync(…)`"), so the rule stays in the plan template.

## Reihitsu 1.7.0 (dotnet seeds `Directory.Packages.props`, `.config/dotnet-tools.json`; `tools/dotnet-baseline/analyzer-ids.txt`)

Template #563: Reihitsu.Analyzer 1.7.0 knows the same 353 rule ids as 1.6.0, so the baseline sets no new severity. Its
release notes list more reports of RH1001/RH1002, RH7102/RH7103/RH7109/RH7110, RH3002, RH5111 and RH5404, a one-time
`reihitsu-format` diff and an exit code 2 for files with a comment in a newly joined gap. Applied to every dotnet
consumer's `origin/main` with the baseline, raised to 1.7.0, formatted and built: Vandox's formatter diff was 2 files
(+6/−5); Vandox gained 5 RH1003 findings, DockerUpdateGuard and Censio 1 each, PlexToJellyfinSync and F1-Telemetry
none; no file was refused.

## The prompt-cache TTL stays at five minutes for every member, and the orchestrator's cost is its start context (session-usage.py; squad-report.py; #476, #507)

Measured in the working records of the 97 squad pull requests merged in the active consumers between 2026-12-03 and
2026-12-19 (`python3 tools/squad-report.py --since 2026-12-03`; 96 of them printed the cache-expiry figures, 97 the
orchestrator's context).

**Cache TTL (#507).** The orchestrator's cache writes were one-hour writes in all 96 runs (14.0 M tokens, none with a
five-minute TTL), so the subscription's one-hour default holds in the cloud sessions. The members' launches ran 69 gaps
of 5 to 60 minutes between two responses in 34 of the 96 runs, with 6.3 M cache-write tokens after them. A one-hour TTL
for every launch would have cost 396.1 M weighted instead of the 334.3 M as run (+18.5 %) and was cheaper in none of the
96 runs. Per member type, the weighted figure with a one-hour TTL against the one as run: Lead 1.188, Tester 1.161,
Dev 1.135 (the most gaps: 23, 2.2 M tokens), Reviewer 1.171, Security 1.246, Devil's Advocate 1.278 (no gap), Code
Officer 1.292, Triage 1.434. None is near 1.0, so no charter sets `cacheTtl: 1h`; a member's gaps are too few for the
2× write price to pay (the break-even stands at rewrites of about 65 % of the member's other writes; a ratio above 1.0
means a member is below it). Measure again only if the launches' mix changes (longer waits between a member's turns), with the same command.

**Where the cost is (#476).** The members' launches weigh 334.3 M in these runs: Lead 38 %, Tester 25 %, Dev 11.5 %,
Reviewer 11 %, Devil's Advocate 8 %, Security 5 %, the rest 1 %. The orchestrator's share of a run (the run's weighted
figure minus its launches') is 28 % overall, as before the measurement (29 %), and by tier (median) patch 64 % (72 %
before), trivial 58 % (53 %), tests 37 %, standard 35 % (34 %), security 23 % (20 %): nothing has been reduced yet. The
orchestrator's context starts at 84 k tokens (median; 81 k to 91 k in every run), grows 1.2 k per turn to 161 k at the
last turn, and the start context is 70 % of the context every turn re-reads. Its turns: patch 39, tests 50, trivial 55,
standard 69, security 122 (median). Its tool results are small against that: 9.4 M characters in the 97 runs, about 97 k
characters (some 24 k tokens) a run: other commands 38 %, work-folder reads 16 %, rule-file reads 12 %, gate runs 12 %,
member hand-backs 10 %, `git` 8 %, `gh` 4 %.

**Decision.** Shorter tool output and hand-backs are not worth a rule: halving all of it saves about 12 k of the 161 k
end context. The two levers are the number of turns (every turn re-reads the start context) and the start context
itself (the system prompt, the instruction files and the skill text the session starts with, which cannot be split
further from these figures); the follow-up issue holds them with this data. The one-week condition of #476 is met.

## The next-step output comes with the logging command (squad-log.py, gate-stamp.py `--next`; #579)

**Before.** The orchestrator logged a row in one turn and ran `squad-next.py` in the next, for every row. Medians of the
97 runs of 2026-12-03 to 2026-12-19: patch 39, tests 50, trivial 55, standard 69, security 122 turns. Medians of the runs
on v2026.12.4 merged by 2026-12-23 (`squad-report.py --since 2026-12-19`): patch 38.5 (2 runs), trivial 43 (3),
standard 62 (21), security 64 (1); end context 180 k to 240 k tokens. Both sets are baselines; the figures after the
change come from the runs on the release that brings it.

**Change.** `--next` prints the following step with the row or the stamp, `squad-next.py`'s printed commands carry it,
and `squad-issue` asks for the row, its commit and its push in one call. Expected: up to one turn less per logged row.

**Start context.** What a repository puts into the orchestrator's first turns, measured in DockerUpdateGuard on
v2026.12.4 (characters, tokens estimated at four characters each): `AGENTS.md` and `CLAUDE.md` 17.4 k (4 k tokens), the
`squad-issue` skill 19.5 k (5 k), the agent and skill descriptions 5.4 k (1 k). That is about 10 k of the 84 k tokens;
the rest is the harness's own (system prompt, tools, connectors, its skill list), which no template change reaches.
`routing.md`, `orchestration.md` and `team.md` (77 k characters, 19 k tokens) are read later and add to the growth.

## Lessons of the runs on v2026.12.5 (squad-next.py, plan-check.py, gate-stamp.py, squad-log.py; #599–#641)

The lessons came from runs in all active consumers. The evidence is in the issues; the points that decide how a rule
reads:

- **Releases by the Product Manager only (#607).** The tag push of an agent was refused by the cloud git proxy (HTTP
  403) and the Product Manager decided that releases stay manual.
- **A red Format check from the base (#641).** The stamp reports the files and passes; a change is not held for
  formatting it did not make.
- **Verbatim `fix now` notes (#614).** An exact edit of `plan.md` costs a Lead revision and a Security confirmation that
  change nothing, so the orchestrator applies it.
- **Proxy CA for image builds (#609, #616).** Measured with `dotnet restore` in the .NET SDK image against a re-signed
  host: `NU1301 … UntrustedRoot`; which hosts are re-signed differs, so the same command can work in one session and
  fail in another.
- **Injected delay (#628).** Thirty repetitions of the affected classes and ten of the whole project missed the race
  that one run with a delay after the new yield point found deterministically.
- **Scratch directories (#614, #616, #623, #633, #640).** Parallel members wrote probes into the same folder; one lost
  an original project file, one built in another's directory after a worktree creation failed.
- **The `dotnet` skeleton and S3453 (#639).** A private constructor with a skeleton factory raises it by
  construction.

Not settled: the extra `squad-log.py` round counted for a hand-back and its notification (#631, #633) is not
reproduced; the refusal now names the opening message of the last round so the next run shows what opened it.
