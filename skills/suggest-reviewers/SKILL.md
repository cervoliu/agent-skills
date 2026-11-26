---
name: suggest-reviewers
description: Suggest a priority-ranked list of reviewers for a GitLab MR based on git history. Use when the user wants to know who should review their merge request, who owns the code they changed, or asks to assign/pick reviewers for the current branch or a specific MR.
---

# Suggest Reviewers for a GitLab MR

Identify and rank the most appropriate reviewers for the current branch's changes, based on git history signals. Follow these steps exactly.

## Step 1 — Determine the changed files

Run the following to find the diff base and changed files:

```bash
# Find the merge base against the target branch (default: nvvm/main or main or master)
TARGET=$(git remote show origin 2>/dev/null | grep 'HEAD branch' | awk '{print $NF}')
BASE=$(git merge-base HEAD origin/$TARGET 2>/dev/null || git merge-base HEAD origin/main 2>/dev/null || git merge-base HEAD origin/master 2>/dev/null)
git diff --name-only $BASE HEAD
```

If arguments were passed (e.g. `/suggest-reviewers !72`), use the GitLab MR tool (`mcp__MaaS-GitLab__gitlab_get_merge_request_diffs`) to fetch the changed files for that MR instead.

## Step 2 — Collect blame and log signals per file

For each changed file, run **both** of the following:

**a. Recent committers (git log, last 2 years, weighted by recency):**
```bash
git log --since="2 years ago" --follow --pretty=format:"%ae %an" -- <file> | sort | uniq -c | sort -rn | head -20
```

**b. Line-level ownership (git blame, last 18 months):**
```bash
git blame --since="18 months ago" -e -- <file> 2>/dev/null | grep -oP '<\K[^>]+' | sort | uniq -c | sort -rn | head -10
```

Limit to at most 20 files; if more are changed, pick the 20 with the most lines changed (`git diff --stat $BASE HEAD`).

## Step 3 — Aggregate scores

Build a per-author score across all files:

- Each `git log` appearance: **+2 points** (capped at 10 per file)
- Each `git blame` line owned: **+1 point per 10 lines** (capped at 5 per file)
- Appearance in the **last 6 months**: multiply that file's contribution by **1.5×**
- Appearance in the **last 30 days**: multiply by **2×** instead

Exclude:
- The current git user (`git config user.email`)
- Bot/CI accounts (emails containing: `noreply`, `bot`, `ci`, `automation`, `service`)

## Step 4 — Enrich with GitLab data (optional)

If the GitLab MCP tool is available and a project can be inferred from `git remote get-url origin`, call:
- `mcp__MaaS-GitLab__gitlab_list_merge_requests` filtered to recently merged MRs touching the same paths, to surface reviewers who approved similar changes recently. Add **+3 points** per such approval.

## Step 5 — Output the ranked list

Present results as a prioritized table:

```
## Suggested Reviewers

| Priority | Name | Email/Handle | Score | Why |
|----------|------|--------------|-------|-----|
| 1 | ... | ... | ... | Top committer to src/foo.cpp (last 3 mo) |
| 2 | ... | ... | ... | Owns 60% of blame lines in lib/bar.h |
...
```

- Show top **5–8** reviewers.
- In the **Why** column, name the specific files or subsystems that drove the score — not generic phrases.
- If two reviewers are close in score, note it ("tied with #3").
- After the table, add a one-line note on who was excluded and why (bots, self).

## Notes

- If `git blame` is slow (large binary-adjacent files), skip blame for files >500 KB and rely on `git log` only.
- If the branch has no merge base (orphan or very new remote), fall back to `git log --all --follow` on the files.
- If no changed files are found, tell the user and stop.
