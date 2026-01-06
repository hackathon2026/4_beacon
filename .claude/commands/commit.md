---
allowed-tools: Bash(git status:*), Bash(git diff:*), Bash(git add:*), Bash(git commit:*), Bash(git push:*), Bash(git log:*)
description: Git commit and push to origin + lab remotes
---

# Git Commit & Push Workflow

## Step 1: Check Status

```bash
git status
```

```bash
git diff --stat
```

```bash
git log --oneline -3
```

## Step 2: Create Commit

Based on the changes above:

1. **Analyze changes** - What was added/modified/deleted
2. **Generate commit message** following conventional commits:
   - `feat:` new feature
   - `fix:` bug fix
   - `docs:` documentation
   - `refactor:` code refactoring
   - `test:` tests
   - `chore:` maintenance

3. **Stage and commit**:
```bash
git add -A
git commit -m "MESSAGE"
```

4. **Push to both remotes**:
```bash
git push origin main && git push lab main
```

## Commit Message Format

```
type(scope): short description

- Detail 1
- Detail 2

🤖 Generated with [Claude Code](https://claude.com/claude-code)

Co-Authored-By: Claude Opus 4.5 <noreply@anthropic.com>
```
