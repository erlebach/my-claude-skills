---
name: process-pr
description: Process one open GitHub pull request end to end — review the submission (or recheck the submitter's fixes after an earlier review), assess every unresolved review comment, draft a reply to each, post only the replies the user approves, then hand the PR to the user to merge. Use when the user types /process-pr, or asks to "process", "handle", "go through" or "deal with" an open PR and its comments. Not for opening a PR (/ship) or for unattended CI babysitting (/steward).
---

# Process an open PR

Goal: the user gets one short report — the review verdict, each comment with its draft reply — approves the replies, and merges. You never change code and never merge on your own.

## Hard rules

- **Post nothing to GitHub until the user approves it.** Replies, review comments and reactions are all drafts first.
- **Change no code.** When a fix is warranted, describe it in the reply and in the report; the user decides whether to apply it.
- **Never merge, close, approve or request changes** unless the user asks. If they ask to merge, follow the merge rule below.
- Keep every message to the user short and focused, with no narration. A report starts with the plain-language summary (step 2a), then the verdict.

## 1. Identify the PR

- Argument given (number or URL) → use it.
- No argument → list every open PR in the repo (all base branches), suggest an order, and ask which one to process. Do not guess from the current branch.

```bash
gh pr list --state open --json number,title,headRefName,baseRefName,author,isDraft,createdAt
```

Show a **status board**: one line per PR, newest first, in a code block: `#<n>  <status>  <head> → <base>  <title> (@author)`. Mark `[draft]`. Mark `(stacked)` when the base is not the default branch, and `(base of the #x/#y stack)` on the PR the stack starts from.

Status, from the PR's comments, commits and review requests (`gh pr view <n> --json comments,commits,reviewRequests`), for the current user (`gh api user --jq .login`). Fetch this fresh every time; never report a PR's status from memory.

- **Your last review comment** is your last comment that reviews the PR (a review, a recheck, or "ready to merge"). Your automatic notices ("I merged `main` into this branch…", "`main` moved…") and rebase or merge requests are **not** review comments.
- **The submitter's activity** is their commits, except merge commits from *Update branch* (headline `Merge branch '<base>' into …`), and their comments.

- `ready for you: not reviewed`: no review comment from the current user yet.
- `ready for you: new commits`: the submitter pushed commits after your last review comment.
- `ready for you: submitter replied`: the submitter commented after your last review comment (for example "all fixed").
- `ready for you: review re-requested`: the current user is in `reviewRequests` again after their last review comment.
- `waiting for <submitter>: <what was asked, from your last review comment, in 3–6 words> (<date>)`: otherwise.

The same rule chooses the mode in step 1b: "commits after your review comment" means the submitter's own commits, not merge commits from *Update branch*.

Also list PRs merged in the last 7 days below the board, one line each (`gh pr list --state merged --search "merged:>=<date>"`). Put the "ready for you" PRs first in the suggested order.

Then suggest a processing order in 2–4 lines, with the reason for each grouping:
- Stacked PRs go in dependency order: the base PR first, then each PR that targets it.
- Group PRs by kind **only from what their titles or bodies state** (for example "security finding 9"). Do not infer a kind the PR does not state.
- Within a group, oldest first, unless one PR depends on or conflicts with another.

If at least one PR is "ready for you", ask: "Process which PR?" If none is, say so in one line, say whose move each PR waits on, and stop. Do not ask the question.

## 1a. Base gate (before any review)

The branch is brought up to date by **merging the base into it**, not by rebasing (user's decision, 2026-12-09: a rebase replays each commit, and old commits can conflict even when the final code merges cleanly).

Run `git fetch origin <baseRefName> <headRefName>`.

1. **Up to date:** `git merge-base --is-ancestor origin/<base> origin/<head>` succeeds. Go on to step 1b.
2. **Behind, merges cleanly:** `git merge-tree --write-tree --name-only origin/<base> origin/<head>` exits 0. Update the branch without asking (standing approval, 2026-12-09): `gh pr update-branch <n>` (no `--rebase`: it merges the base into the branch). Post: "I merged `<base>` into this branch (no rebase needed). Run `git pull` before you add commits." Fetch again, then go on to step 1b.
3. **Behind, with conflicts:** do **no review, no recheck and no test run**. List the conflicting files (from `merge-tree`). Draft one short comment for the submitter: if the PR has no comment from the user yet, start with "I will review this PR after `<base>` is merged into this branch." Then the merge request (form in "Merge instruction" below) and the re-request line. Report in 2–3 lines (PR, conflicting files), show the draft, ask to post it. Make sure the user is a requested reviewer. Stop.

Exception: the user passes `review` explicitly. Then review anyway, and say in the report that the tests on the merged code cannot run until the conflicts are resolved.

## 1b. Choose the mode

Arguments after the PR number: `review` (force a full review), `recheck` (force a recheck), `full` (run the full test suite).

- **First review** (steps 2–6): the PR has no review comment from the current user (`gh api user --jq .login`). This is always a full review, whatever the arguments. If the user passed `recheck`, say in one line that there is nothing to recheck, and do the full review.
- **Recheck** (step R below, instead of step 3): the PR has a review comment from the current user, and the submitter pushed commits after it. The user does not need to pass `recheck`.
- **Already reviewed, nothing new:** the PR has your review comment and no commits after it. Report that the PR waits for the submitter, and stop. With `review` or `recheck`, run that mode anyway.
- `review` on a reviewed PR: run a full review again, ignoring the earlier one.
- `full`: use `CHECKS=full ./build_site.sh` for the test run, in either mode. Default: the test run that the changed paths need (below).

### The test run from the changed paths (user's rule, 2026-12-10)

The aim is to process PRs quickly. Run only the tests that the PR's changes can affect, and leave the detailed check of the whole site to the basket check (see "The later basket").

1. List the files the PR changes, without the base's own changes: `git diff --name-only origin/<base>...origin/<head>`. In a recheck, list the files of the new commits only.
2. Choose the test run from that list:

| Changed paths (under `research-hub/`) | Test run |
|---|---|
| only Markdown or text outside `site/` (`README*`, `worker/README.md`, notes) | none; say "no code changed" in the report |
| only `worker/**` | the copied pages, with no page build (the Worker tests serve `site/_site` through `wrangler dev`, so they need built pages, but a Worker change does not change them), then `npm ci` and `npm test` in `worker/` |
| anything else (`site/**`, `hub/**`, `build_site.sh`, `tests/**`, `config/**`) | the copied pages, then `CHECKS=quick ./build_site.sh` (it rebuilds only what changed), then `npm test` in `hub/` with `hub/sample-accounts.env` loaded |

    - A PR that matches two rows gets both test runs.
    - `hub/**` needs the quick build too: the hub tests need the built site and the sample accounts.
    - Run the build with the Python environment that has the build's packages (the project memory names it).
3. In the report, name the test run and the reason in one line, for example "Tests: Worker tests only (changes only in `worker/`)".
4. `full` overrides this table. The user can also ask for the quick build on any PR.

### Reuse the built pages (user's rule, 2026-12-22)

A review never builds the pages from nothing. Before any test run that needs `site/_site`, copy the full build from the project's own checkout into the scratch worktree:

```bash
command cp -c -R <project>/research-hub/site/_site <worktree>/research-hub/site/_site
```

1. `<project>` is the user's main checkout; the project memory names it. Its `site/_site` is the deployed build, with `analysis/`, `docs/` and both `.render-cache-*.json` files. Check that both cache files exist before copying.
2. Do not copy from the clone where the user makes fixes as a submitter (the project memory names it). It may hold only part of the build. A review never changes it or switches its branch.
3. `cp -c` makes an APFS clone, which takes seconds and no extra disk space. Without APFS, use `cp -R`. `command` skips the user's `cp -i` alias. The target must not exist yet.
4. Why this works: `site/render.py` and `site/records.py` choose what to rebuild from a fingerprint of each source, kept in `_site/.render-cache-*.json`, not from file times. So the copied build stays valid in the worktree, and `build_site.sh` redoes only the pages the PR changed (and those that changed on the base since the project's last build).
5. Never set `CLEAN=1` in a review: it throws the copied build away.
6. If the project checkout has no full build (no `analysis/` or a missing cache file), say so in the report, and build as before.
7. In the report, give the build's time in seconds, for example "Build: incremental from the copied pages, 48 s".

## Help

If the argument is `help` (or `-h`, `--help`), print the text below exactly, and do nothing else:

```
/process-pr — review an open pull request, draft replies, and hand it to you to merge.
Nothing is posted to GitHub until you approve it. No code is changed. You merge.

Usage
  /process-pr                 status board: each open PR, ready for you or waiting
                              for the submitter; suggest an order, ask which one
  /process-pr <n>             process PR #<n>; the mode is chosen for you (below)
  /process-pr <n> full        same, but run the full test suite (CHECKS=full, ~11 min)
  /process-pr <n> review      force a full review, even if the PR was reviewed before
                              or has conflicts with the current main
  /process-pr <n> recheck     force a recheck (only if the PR was reviewed before)
  /process-pr help            show this text

How the mode is chosen
  Branch behind main, merges cleanly
      -> main is merged into the branch (Update branch), then the PR is processed.
  Branch behind main, with conflicts
      -> no review: a request to merge main and resolve them is drafted, then stop.
  First time (no review comment from you on the PR)
      -> full review, whatever the arguments.
  Reviewed before, and the submitter pushed commits since
      -> recheck: each earlier finding marked fixed / partly fixed / not fixed,
         review of the new commits only, test run.
  Reviewed before, nothing new
      -> "waiting for the submitter", stop.

Every finding is verified before you see it
  reproduced                    shown with a command on the PR's code
  verified by reading + Sonnet  read by Claude, checked by a separate Sonnet agent
  corrected / dropped           with the reason

Tests run on the PR merged with the current base (main).
  Default: copied pages + CHECKS=quick (incremental) + npm test.  With full: CHECKS=full (~11 min).
  Time limits: 5 min setup, 3 min per check, 15 min for build_site.sh.

Branches are updated by merging main into them, never by rebasing.
After you merge a PR, the other PRs are checked, not updated (an update costs
a CI run): clean ones are left alone, conflicting ones get a request to merge
main. A PR is updated only when it is processed or just before its merge.
```

## R. Recheck after the submitter's fixes

1. **Find what is new**, then give the plain-language summary (step 2a). Take the time of your last review comment. List the commits after it (`gh pr view <n> --json commits`). Read the submitter's replies after it. Read your earlier review comment: its numbered findings are the checklist.
2. **Check the base.** Apply step 1a: up to date, or merge the base in when it merges cleanly. With conflicts, the recheck ends here: draft the merge request (form in step 3) and report.
3. **Check each earlier finding.** For each one, decide: **fixed**, **partly fixed** (say what is missing) or **not fixed**. A finding that was reproduced before is reproduced again on the new code, with the same command. The other findings: read the new code, then use one Sonnet agent for all of them together, as in step 3. A finding the submitter disputes is answered under step 4, not marked "not fixed".
4. **Review only the new commits.** Invoke `code-review` with `medium` on the diff of the new commits (`git diff <last reviewed head>..origin/<head>`, or name the commit range). Verify its findings as in step 3.
5. **Run the tests on the branch.** After step 2, the branch contains the base, so it is the merged result. Use the test run chosen in step 1b (time limits as in step 3, with the 15-minute build exception). Compare the counts with the submitter's claims and report any difference.
6. **Report and draft the reply.** Use the step 5 report shape (with the plain-language summary first), with one line per earlier finding (fixed / partly fixed / not fixed, with evidence) and the new-commit findings below them. Draft one reply to the submitter, written with `plain-technical-english`. If all is fixed and the tests pass, the reply says so in 1–3 sentences, and the verdict is "ready to merge". Then continue with step 6 (post after approval) and the merge rule.

## 2. Gather (batch these calls)

```bash
gh pr view <n> --json number,title,body,author,baseRefName,headRefName,url,isDraft,mergeable,mergeStateStatus,reviewDecision,statusCheckRollup,files,additions,deletions,commits
gh pr diff <n>
gh pr view <n> --comments            # top-level conversation
gh api graphql -F owner=<o> -F repo=<r> -F n=<n> -f query='
query($owner:String!,$repo:String!,$n:Int!){repository(owner:$owner,name:$repo){pullRequest(number:$n){
  reviews(first:50){nodes{author{login} state body}}
  reviewThreads(first:100){nodes{id isResolved isOutdated path line
    comments(first:50){nodes{databaseId author{login} body createdAt}}}}}}}'
```

Get `<o>/<r>` from `gh repo view --json owner,name`. Skip resolved threads. Note outdated threads (the code moved) but still answer them if unanswered. A thread whose last comment is from the PR author or the current user (`gh api user --jq .login`) is already answered — skip it unless a newer reviewer comment follows.

## 2a. Summarize the issue in plain language first (user's rule, 2026-12-28)

Always do this, in a first review and in a recheck, before you start the review. Tell the user what the PR is about, in 3–5 short bullets or sentences:

- **What the affected part does**, for a reader who does not know this code.
- **The problem**: what goes wrong, as a person using it would see it.
- **Why it matters**: what can happen if it is not fixed.
- **What the submitter changed.** In a recheck: what you asked for, and what the submitter did about it.

Use everyday words. Explain a technical term the first time, or leave it out. Name a file or a function only when the user needs it. Take the facts from the diff and the code, not only from the PR's description. Do not wait for an answer: go on with the review. Repeat the summary, in 1–3 sentences, at the top of the report (step 5).

## 3. Review the submission

Run the built-in review on the PR: invoke the `code-review` skill with args `medium <n>`. Do not pass `--comment` or `--fix`.

**Check that the review covered this PR.** If the review says it could not read the PR (for example, `gh pr diff` refused terminal escape sequences in vendored or minified files) or that it reviewed the local working tree, discard all its findings. Run it again with the branch as the target: `medium origin/<headRefName>`, and name the diff to review, `git diff origin/<base>...origin/<head> -- . ':!<vendored folder>'`. Tell the user in one line. If it is unavailable, review the diff yourself for correctness bugs, missing tests and broken project rules (CLAUDE.md).

**Verify every finding before you report it.** Never pass a finding on unverified. Give each finding one label in the report: **reproduced**, **verified by reading + Sonnet**, **corrected** (say what changed) or **dropped** (say why, in one line).

1. **Read.** Run `git fetch origin <headRefName>` and read the cited code with `git show FETCH_HEAD:<path>`. Confirm, correct or drop each finding. Cite the real `path:line`.
2. **Reproduce when cheap.** A finding is cheap when one request, one command or one small test shows it, for example `curl` on an endpoint as a user without access.
    - Work in a scratch worktree of the PR branch (`git worktree add <scratchpad>/pr<n> FETCH_HEAD`). Never commit or push from it. Remove it when you finish.
    - Time limits: at most 5 minutes for setup, once per PR (worktree, install, start server). At most 3 minutes for each finding. Use the Bash `timeout` parameter.
    - Exception: a run of `build_site.sh` has its own limit of 15 minutes. That time does not count against the 5-minute setup limit. Run it in the background (`run_in_background`) with `timeout 900`. All other steps keep their limits.
    - If a limit runs out, stop. Treat that finding as not cheap and go to step 3. Do not retry with a longer limit.
    - Report the evidence in one line: the command and the part of the output that shows the defect.
3. **Sonnet check for the rest.** For every finding that was not reproduced, start one fresh agent with `model: "sonnet"`, for all those findings together. Give it the branch, each finding's claims as a numbered list, and the cited `path:line` values. Do not give it your verdict. Ask it to answer, for each claim: confirmed, wrong (with the code that shows it) or cannot tell. If Sonnet and you disagree, read the code again. Report the disagreement to the user; do not settle it silently.

**Check the PR against the current base.** Other PRs may have merged since this PR branched. Run `git fetch origin <baseRefName> <headRefName>`, then:

1. Simulate the merge: `git merge-tree --write-tree --name-only origin/<baseRefName> origin/<headRefName>`. List any files with conflicts.
2. If there is no conflict, run the project's tests (the test run chosen in step 1b) on the merged result. If the base has not moved, the merged result is the PR branch itself. Check out the tree that `merge-tree` printed into the scratch worktree (`git -C <worktree> checkout --detach <tree-or-commit>`, or `git merge --no-commit` there), then run the tests. Use the same time limits as above: 5 minutes for setup, 3 minutes for the test run. If a limit runs out, say so in the report.
3. If there are conflicts, do not resolve them. Report the files, and tell the user that the submitter must merge the current base into the branch and resolve them before merge.

**Merge instruction in every comment to the submitter.** If the branch conflicts with the current `origin/<baseRefName>`, every comment you draft for the submitter MUST end with this request:

> Please merge the current `<base>` into this branch (`git fetch origin && git merge origin/<base>`), resolve the conflicts in `<files>`, run `<project test command>`, and push. No rebase and no force-push are needed. I will review it again after that.

If the branch is only behind (no conflicts), do not ask the submitter: update it yourself as in step 1a. If the base has not moved, write no request.

**Test section in every comment that asks for fixes (user's rule, 2026-12-10).** Every review or recheck comment that asks the submitter to fix code MUST contain this section, after the "Fix before merge" findings and before the minor points. Adapt only the last-but-one item (the cases) to the PR's findings:

> ### A new test for each fix
>
> Each fix needs its own new test. This applies to the minor points too, when you fix them.
>
> - Write the test so that it fails on the current code and passes after the fix. A test that passes on both proves nothing.
> - Run the test on the current code first, before you write the fix, and confirm that it fails for the reason the finding gives.
> - Check the result that the user sees or the database holds (the rows, their marks, the file that was written), not only the exit code or that a message appears.
> - Use the case from the finding as the test's input: `<for each "fix before merge" finding, its case in a few words>`.
> - In your reply, name each new test and say that it failed before the fix.

In a recheck (step R.3), check this for each fix: a new test exists, the submitter's reply names it and says that it failed before the fix, and the test checks the result, not only an exit code or a message. When it is cheap, run the new test on the code before the fix (`git stash`-free: check out the earlier commit of the changed source file in the scratch worktree) and confirm that it fails. A fix without such a test is "partly fixed".

**Re-request line.** Every comment that asks the submitter to push (fixes or a merge) MUST end with: "When you have pushed, please click **Re-request review** on this PR, so that I get a notification." GitHub then notifies the user by email. Before you post the first comment on a PR, make sure the user is a requested reviewer: `gh pr edit <n> --add-reviewer <login>` (skip if they are the PR's author).

Also check: failing or pending CI checks (`statusCheckRollup`), merge conflicts (`mergeable`), draft status, and whether the PR description matches the diff.

## 4. Assess each comment, then draft a reply

Read the code the comment points at before judging it. For each unresolved thread or unanswered top-level comment, decide one verdict:

- **Agree** — the point is correct. Reply states what the fix is (proposed, not applied).
- **Disagree** — the point is wrong or does not apply. Reply gives the technical reason, citing code (`path:line`) or behavior. Polite, no hedging.
- **Question** — the comment is unclear. Reply asks the one question that resolves it.
- **No reply needed** — thanks, emoji, already addressed. Say so in the report.

**Write every reply with the `plain-technical-english` skill.** Invoke it (Skill tool) before drafting the first reply, and apply its rules to each draft: short active sentences, one point per sentence, MUST/SHOULD/MAY only for real requirements. This also applies to any edit the user asks for in step 5.

No performative agreement ("Great catch!"). Replies are short: 1–4 sentences, code in backticks. Write as the PR author's side would, since the user posts them under their account.

## 5. Report to the user (then stop)

One message, this shape:

```
PR #<n> — <title>  (<url>)
In plain language: <the problem, why it matters and what the PR changes, in 1–3 sentences>
Verdict: <ready to merge | merge after fixes | not ready> — <one-line reason>
CI: <passing | failing: names | pending>   Conflicts with current <base>: <none | files>   Tests on merged result: <pass | fail: … | not run: reason>

Review findings (mine)
1. <file:line> — <problem> → proposed fix: <fix>   [reproduced | verified by reading + Sonnet | corrected: … | Sonnet disagrees: …]

Comments and draft replies
[A] @reviewer on <file:line> — "<comment, trimmed>"
    Verdict: <Agree|Disagree|Question|No reply>
    Draft: "<reply>"
[B] ...

<closing question: see "Offer the merge" below>
```

Omit empty sections. Do not post anything yet.

### Offer the merge (user's rule, 2026-12-10)

A "ready to merge" verdict alone is not an offer: the closing question must name the merge. Check these six conditions before you write it:

1. The verdict is "ready to merge": no finding is marked "fix before merge".
2. The branch is up to date with its base, or merges cleanly.
3. The tests ran on the merged result and passed. "Not run" fails this condition.
4. The base is `main` (the default branch), not another PR's branch.
5. No review comment is open: each one is answered, or marked "no reply needed".
6. The reply that says "ready to merge" is posted before the merge, so that the submitter sees the reason.

- **All six hold:** end with one question that names both actions, for example "Post the reply on PR #<n>, then merge PR #<n> into `main`?" (with replies to choose: "Approve which replies, then merge PR #<n> into `main`?").
- **Any condition fails:** end with the reply question only ("Approve which replies?" or "Post this reply on PR #<n>?"), and name the failing condition in one line, for example "Not offering the merge: finding 1 must be fixed first."

Never claim that you offered a merge without checking the text you wrote.

## 6. Post the approved replies

- Inline review-thread comment → reply in its thread:
  `gh api repos/<o>/<r>/pulls/<n>/comments/<databaseId of the thread's first comment>/replies -f body='<reply>'`
- Top-level comment → `gh pr comment <n> --body '<reply>'` (quote the line being answered).
- Use the exact approved text; apply any edits the user gave.
- Do not resolve threads; reviewers or the user do that.

Then report in one or two lines: which replies were posted (with links from the API response), which were skipped. If the user approved the merge with the replies, merge now (merge rule below). Otherwise, if all six conditions in "Offer the merge" hold, ask "Merge PR #<n> into `main`?"; if not, say which condition fails.

## Merge rule (only when the user asks)

Never accept GitHub's default merge message. Write a descriptive one from the PR's substance — what changed and why, what review caught, verification run, what is carried forward:

```bash
gh pr merge <n> --merge --subject "<summary>" --body "<paragraphs, one per line>"
```

(`-m` is the merge *strategy*, not a message.) Confirm with `git log -1 --format=%B <merge-sha>` after fetching.

### Before the merge: test what is merged

If the base moved after the test run (another PR was merged since), the tested code is not what will be merged. Before `gh pr merge`, run `git fetch origin` and step 1a again:

- **Up to date:** merge.
- **Behind, merges cleanly:** update the branch (`gh pr update-branch <n>`). Then, if the CI workflow runs on pull requests, wait for its checks to pass (`gh pr checks <n> --watch`). If CI is off, tell the user that the base moved since the tests, and ask: merge now, or run the test run from step 1b again first.
- **Behind, with conflicts:** do not merge. Draft the merge request (step 1a).

### After every merge: check the other PRs, update none (user's rule, 2026-12-10)

The merge moves the base, so the other open PRs are now behind. Do **not** update them. An update is a push: with CI on, each one costs a run, and each one notifies the author. With 50 open PRs, one merge would cost 49 runs. A PR is updated only when it is processed (step 1a) or merged (above).

1. `git fetch origin`. For each open PR whose base is the branch just merged into, check the merge: `git merge-tree --write-tree --name-only origin/<base> origin/<head>`. This check runs locally: nothing is pushed, and no CI runs.
2. **Merges cleanly:** leave the PR as it is. No update, no comment.
3. **Conflicts:** draft the merge request (form above, with the conflicting files and the re-request line) for each such PR. Show all drafts together, named by PR number, and post them after one approval. Do not post a request again if the PR already has one for the same files and its author has not pushed since.
4. Stacked PRs (base is another PR's branch) are not touched here; they are updated when their base PR's branch moves.
5. Report one line per PR: clean (not updated), or merge requested (files).

### The later basket (user's rule, 2026-12-10)

Minor points that a merged PR leaves for "a later PR" are collected in one file, so that they are fixed together after one detailed check of the whole site.

- **File:** `pr-history/LATER_BASKET.md` at the project root. It is a running list, not a generated report, so its name has no timestamp.
- **When:** right after each merge, add the points that the merge message lists as carried forward. Use one section per PR: `## #<n> — <title> (merged <date>, <merge sha>)`, one numbered item per point with its `path:line`, and a link to the comment that asked for it. Do not add points from a PR that is not merged; they can still be fixed in that PR.
- **Basket check:** when the user asks for it (for example "check the basket"), on the current `main`:
    1. Run `CHECKS=full ./build_site.sh` and the Worker tests.
    2. For each item, check whether it still applies, with the same verification labels as in step 3: still open, fixed since, or no longer applies.
    3. Report the result, grouped by file, and draft one issue or one comment for the submitter that lists the open items. Post nothing until the user approves.
