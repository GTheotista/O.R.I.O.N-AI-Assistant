---
name: git-workflow
description: Use for repository Git operations: preflight, fast-forward-only sync, scoped commits, safe upstream pushes, optional worktree isolation, and finishing a branch cleanly.
---

# Git Workflow

Consolidates `git-lifecycle`, `using-git-worktrees`, and `finishing-development-branch`. Canonical policy owner: `orion/references/git-lifecycle.md`.

## 1. Preflight (Before Editing)

1. Run read-only checks: `git status -sb`, `git branch -vv`, `git log -n 5 --oneline`.
2. Inspect remotes **without printing embedded credentials**.
3. Preserve all pre-existing staged, unstaged, and untracked changes.
4. Under the user's standing Git-sync preference, ordinary `git fetch` and **fast-forward-only** pull (`--ff-only`) on a clean branch behind upstream are pre-authorized.
5. Stop and report if: tree is dirty in overlapping paths, branch diverged, `HEAD` is detached, upstream is missing, or auth fails.

## 2. Worktree Isolation (Optional — Approval Required)

Use a separate worktree only when isolating risky or concurrent changes genuinely prevents interference:
- **Creating or deleting a worktree requires explicit user approval.**
- Confirm `.gitignore` excludes any local scratch/worktree folder if placed inside the repo.
- Enforce **one writer per worktree**. Never run parallel commits inside the same worktree.

## 3. Closeout (After Validation)

1. Verify `git diff --stat` and confirm only validated, ORION-owned files are in scope.
2. Stage **explicit paths only** — never `git add .`, `git add -A`, or `git add --all`.
3. Never commit secrets, `.env*`, tokens, private keys, raw sensitive datasets, or `__pycache__`.
4. Commit with a clear conventional message; push normally (never `--force` / `-f`) to existing upstream only when authorized.
5. Never auto-stash, `reset --hard`, `clean -f`, rebase, rewrite history, switch branches, merge, delete branches, create remotes, or publish releases without task-specific approval.

## 4. Finishing a Branch

After validation passes, present the clean integration options with current state (base branch, ahead/behind, test status):
- **Keep & push feature branch** (ready for PR/review)
- **Fast-forward / merge into target branch** (requires explicit approval)
- **Leave worktree/branch intact** for follow-up
- **Discard/delete branch or worktree** (destructive — explicit approval required)

Report exact final branch, commit hash, push outcome, and working-tree state from observed command output.

## Compact Preflight / Closeout Block

```text
Repo / Branch : <path> / <branch> (ahead/behind: <n/m>)
Initial Tree  : clean | modified: [...] | untracked: [...]
Commit        : <hash> — "<message>" (explicit paths staged: [...])
Push          : <outcome> (basis: standing preference | explicit approval)
Final Tree    : clean | remaining user files: [...]
```

## Safety & Output Artifact

- Never echo credential-bearing remote URLs; on host denial or auth block, stop immediately and report `BLOCKED` (never wrap/retry).
- **Output Artifact:** observed preflight + closeout block (never claim sync without command output).
