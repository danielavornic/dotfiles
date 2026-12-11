---
name: pr-description
description: Generate a concise PR description from the current branch's changes, following the repo's pull request template. Use when the user asks for a PR description, PR summary, or wants to open/prepare a pull request.
---

Write a pull request description summarizing the changes on the current branch.

## Steps

1. Determine the diff against the base branch (usually `main`):
   - `git merge-base HEAD main` then `git diff <base>...HEAD --stat` for scope.
   - `git log <base>..HEAD --oneline` for the commit narrative.
   - Read the actual diff for details worth surfacing; don't guess.
2. If the repo has a PR template (`.github/pull_request_template.md` or `.github/PULL_REQUEST_TEMPLATE.md`), follow its exact section structure. Otherwise use: Summary, Changes Made, Related Issues.
3. Fill each section from the real changes. Leave optional sections (e.g. Screenshots) as an empty placeholder rather than inventing content.
4. Infer related issue numbers only from branch name or commit messages; never fabricate them. If none, leave the placeholder.

## Style

- Concise. Every line earns its place; no filler.
- Summary: 1-2 plain sentences on what the PR does and why.
- Changes Made: bullet points, one change each, ordered by importance.
- No bold anywhere in bullet points. Plain label prefixes are fine (`- Auth: added login flow`), but never bold them (`- **Auth:** ...`).
- No emojis.
- Match the repo's tone; describe what changed, not how the work felt.

## Title

Also provide a conventional-commit-style PR title: `type(scope): summary`.

- Types: feat, fix, refactor, chore, docs, style, test, perf, ci, build.
- Infer type and scope from the branch's commits and diff. Match the scope convention already used in the repo's git history.
- Lowercase summary, imperative mood, no trailing period, roughly 72 chars or fewer.
- One title only; if the branch spans several concerns, pick the dominant one.

## Output

Present two clearly separated parts, each in its own fenced block:

1. The title (single line).
2. The finished description, ready to paste into the PR body.
