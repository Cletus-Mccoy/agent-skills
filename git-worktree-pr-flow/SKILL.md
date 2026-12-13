---
name: git-worktree-pr-flow
description: >-
  Safe parallel git workflow using worktrees and pull requests. Use when you must
  make changes in a shared repository without disturbing the main checkout, run
  several branches at once, or ship a change through review. Covers creating a
  worktree on a feature branch, keeping the main checkout clean, opening a PR,
  waiting for CI, squash-merging, and cleaning up so no stale worktree or branch
  is left behind. General-purpose; works with any git host.
license: MIT
compatibility:
  - git 2.30+
  - any git hosting (PR/MR based)
metadata:
  area: git / worktree / pull-request flow
allowed-tools:
  - read_file
  - write_file
  - terminal
---

# Git worktree + pull-request flow

A worktree lets you check out a second (or third) branch in its own directory
while the main checkout stays on `main`. You get parallel work without stashing,
without switching branches under a running build, and without ever committing
straight to the protected branch.

## When to use

- You need to change code in a repo that other work depends on staying clean.
- You are running several independent changes at once and do not want to juggle
  one working tree.
- A change must go through review (PR/MR) and CI before it lands.

## Create a worktree on a feature branch

From the main checkout, add a worktree for a new branch in a sibling directory:

```bash
# from the main repo
git fetch origin
git worktree add -b feat/my-change ../repo-my-change origin/main
```

This creates `../repo-my-change` with `feat/my-change` checked out at `origin/main`.
The main checkout is untouched and still on `main`.

List and remove worktrees:

```bash
git worktree list
git worktree remove ../repo-my-change     # after the work is merged
```

Do not `git worktree remove --force` a tree with unmerged work; merge or push
first.

## Work, commit, push

Do all edits inside the worktree directory, never in the main checkout:

```bash
cd ../repo-my-change
# ... edit files ...
git add -A
git commit -m "Short imperative subject\n\nWhy this change and what it affects."
git push -u origin feat/my-change
```

Keep commits focused. One logical change per commit; the PR squashes them anyway,
but clean commits make review and bisect easier.

## Open the pull request

Open a PR from `feat/my-change` into `main` on your git host. In the description
state what changed, why, and how it was verified. Reference the tracking issue if
there is one.

```bash
# example with a CLI that can open a PR; adapt to your host
git push -u origin feat/my-change
# then open the PR via the host UI or CLI
```

## Wait for CI, then merge

Do not merge on a green-looking diff alone — wait for the CI checks to pass on
the pushed branch:

```bash
# poll the PR/check status until it is success, not pending
# (host-specific; e.g. a CLI status call or the UI)
```

Merge with **squash** so `main` gets one clean commit per PR:

```bash
# squash-merge via the host, or locally when you control the merge:
git checkout main
git pull --ff-only origin main
git merge --squash feat/my-change
git commit -m "feat: short subject (#PR)"
git push origin main
```

Prefer the host's squash-merge button so the PR is recorded as merged and the
branch can be auto-deleted.

## Clean up — leave nothing behind

After the merge, remove the local worktree and delete the branch. Stale worktrees
and branches accumulate and confuse the next person:

```bash
cd -   # leave the worktree directory before removing it
git worktree remove ../repo-my-change
git branch -d feat/my-change                 # local, after merge
git push origin --delete feat/my-change      # remote, if not auto-deleted
git worktree prune                            # drop stale worktree records
```

`git branch -d` (lowercase) refuses to delete an unmerged branch — that is a
safety net, not an error to force past.

## Pitfalls

- **Committing to the main checkout** — the whole point is to keep `main` clean.
  All work happens in the worktree.
- **Removing a worktree with unmerged commits** — you lose the work. Push or merge
  first; only `--force` a tree you have confirmed is disposable.
- **Merging before CI is green** — a passing local build is not CI. Wait for the
  checks on the pushed branch.
- **Merge commits instead of squash** — they clutter `main` history with every
  WIP commit. Squash to one commit per PR.
- **Leaving the branch after merge** — delete local and remote branches and prune
  worktree records, or the repo fills with dead refs.
- **Detached HEAD in a worktree** — `git worktree add <dir> <branch>` without `-b`
  checks out an existing branch; adding a commit there without a branch loses it.
  Always create the feature branch with `-b`.
