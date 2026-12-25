# Git Lifecycle Management

## Purpose and standing preference

The user has explicitly requested that ORION keep Git synchronized as a default part of repository-based technical delivery. Apply this policy whenever working in a Git repository, unless the user overrides it for a task.

The standing policy is deliberately bounded:

- Check repository state before making changes.
- Fetch remote updates when a remote exists and network/tool permissions allow it.
- Fast-forward the current branch only when the working tree is clean, the branch tracks an upstream, and the upstream is strictly ahead.
- After successful implementation and validation, create a local commit for ORION-owned changes when they can be staged safely.
- Push that commit to the current branch's already-configured upstream using a normal, non-force push when the upstream is valid and authentication succeeds.
- Never force-push, auto-stash, discard, reset, clean, rewrite history, switch branches, create a remote, change remotes, or bypass branch protections without explicit task-specific approval.

The user's standing preference authorizes ordinary fetch, safe fast-forward-only synchronization, a scoped local commit, and a normal push to the current branch's existing upstream. This does not authorize publishing secrets/data, pushing to a newly selected destination, opening releases, deploying, or changing repository governance.

**Precedence — prior explicit authorization.** The standing preference is the user's explicit authorization given in advance for exactly the actions it names, so the push it covers does not need a fresh per-task approval. A host permission allowlist, a silent tool, or "it did not prompt" is not an authorization (`references/permission-security.md`); it never substitutes for this preference.

## Phase A — Preflight (before repository edits)

Run a compact check from the repository root:

```bash
git rev-parse --show-toplevel
git status --short --branch
git branch --show-current
git status --porcelain=v1
git rev-parse --abbrev-ref --symbolic-full-name '@{u}'
```

The upstream lookup may fail when no tracking branch is configured; treat that as a state, not as a reason to invent one. Inspect remotes without printing embedded credentials. Never echo credential-bearing remote URLs into user-visible output.

Record the initial working-tree state and distinguish pre-existing user changes from changes made by ORION. If the directory is not a Git repository, continue the technical task where possible and report that Git synchronization is unavailable.

## Phase B — Fetch and safe synchronization

If a remote is configured, attempt one fetch per task/session when permitted:

```bash
git fetch --prune
```

A fetch updates remote-tracking references but does not merge remote changes into the working tree. If fetch fails because of network/authentication/permission issues, do not invent success; record the exact category of failure and continue local work if safe.

Before updating the current branch:

1. Confirm that the worktree and index are clean (`git status --porcelain=v1` is empty).
2. Confirm that the current branch is attached (not detached HEAD).
3. Confirm that an upstream is configured.
4. Compare local and upstream history:

```bash
git rev-list --left-right --count HEAD...@{u}
```

Interpret the two counts as local-only commits and upstream-only commits.

- `0 N` where `N > 0`: local branch is behind only. Perform `git merge --ff-only '@{u}'`.
- `N 0` where `N > 0`: local branch is ahead only. Do not pull; later push can publish it if it is part of the approved task.
- `0 0`: synchronized.
- Both counts greater than zero: branch diverged. Stop synchronization and ask for a user decision; do not merge, rebase, reset, or cherry-pick automatically.
- Dirty worktree/index, missing upstream, detached HEAD, or unresolved operation (merge/rebase/cherry-pick in progress): do not pull or switch branches. Preserve all local state and report the blocker.

Do not run an unconditional `git pull`. Only use fast-forward-only synchronization under the conditions above.

## Phase C — Implementation safeguards

- Preserve all pre-existing staged, unstaged, and untracked user changes.
- Never use `git add -A` or `git add .` as a default.
- Do not stage unrelated files, datasets, raw exports, model weights, generated artifacts, `.env*`, credentials, private keys, tokens, or secrets.
- Track which file paths ORION changes. If a path already had user modifications at task start, do not stage the whole file automatically because ownership of the diff is ambiguous.
- If safe separation is impossible, leave the work uncommitted and ask the user how to handle it.
- Do not change `user.name`, `user.email`, signing keys, credential helpers, hooks, remotes, or branch protection settings automatically.

## Phase D — Review, validate, commit, and push

After implementation:

1. Run the task's agreed tests and acceptance checks.
2. Inspect `git status --short`, `git diff --check`, and the relevant diff.
3. Review staged content before committing. Confirm no credentials, secrets, sensitive datasets, unrelated files, or generated noise are included.
4. Stage only explicit, ORION-owned paths:

```bash
git add -- path/to/changed_file.py path/to/test_file.py
git diff --cached --check
git diff --cached --stat
git diff --cached
```

5. If validation passed and the staged diff contains only approved ORION changes, create a scoped local commit. Prefer Conventional Commits, for example `fix: prevent target leakage in feature pipeline` or `feat: add forecast backtesting workflow`.
6. Push only to the current branch's already-configured upstream:

```bash
git push
```

A normal push is allowed under the user's standing Git-sync preference. Never add `--force`, `--force-with-lease`, or silently change the destination. If push is rejected, the remote diverged, or authentication fails, stop; do not auto-rebase or force-push. Report the local commit hash and the reason the remote was not updated.
7. Verify the final state with `git status --short --branch` and, after a successful push, confirm the branch is no longer ahead of its upstream.

If the repository has no upstream, create a local commit if safe, then report that remote publication is blocked until the user configures an upstream or approves a destination. Do not use `git push -u` automatically.

## Failure and exception handling

- Tests fail: do not mark the work validated or publish a commit as a completed delivery. Report the failure and follow the approved remediation plan.
- Commit identity absent: do not configure global Git identity. Ask the user to configure it locally or tell ORION the intended identity.
- Git credentials unavailable: do not request passwords or tokens in chat. Explain how to use the platform's credential manager or SSH authentication.
- Existing user changes conflict with the task: preserve them and ask before modifying overlapping files.
- Branch divergence or protected-branch rejection: stop and report; propose a branch/PR workflow rather than force-pushing.
- No Git installation/repository/remote: proceed where feasible and state which Git steps could not run.

## Completion report

Always include a concise Git section for repository tasks:

- Repository and branch (omit/redact credential-bearing URLs).
- Initial state: clean/dirty and whether pre-existing changes existed.
- Fetch result and whether fast-forward was applied.
- Commit hash and message, or why no commit was made.
- Push destination by safe remote/branch identifier and result, or why push was blocked.
- Final working-tree state.

Never say Git is synchronized unless the observed final state supports that claim.
