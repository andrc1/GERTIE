# Creating GitHub Issues for P0 Fixes

**Issue templates are ready in `.github/ISSUE_TEMPLATE/`**

## Option 1: Use GitHub Web Interface (Easiest)

1. Go to https://github.com/andrc1/GERTIE/issues
2. Click "New Issue"
3. GitHub will show you the templates automatically
4. Select the appropriate template
5. Fill in any additional details
6. Click "Submit new issue"

## Option 2: Copy-Paste from Templates

If templates don't auto-populate:

### Create WYSIWYG Issue
```bash
cat .github/ISSUE_TEMPLATE/p0-wysiwyg.md
```
Copy everything after the `---` frontmatter and paste into new GitHub issue.

### Create Time Sync Issue
```bash
cat .github/ISSUE_TEMPLATE/p0-time-sync.md
```

### Create Telemetry Issue
```bash
cat .github/ISSUE_TEMPLATE/p0-telemetry.md
```

### Create Lag Reduction Issue
```bash
cat .github/ISSUE_TEMPLATE/p0-lag-reduction.md
```

### Create Capture Reliability Issue
```bash
cat .github/ISSUE_TEMPLATE/p0-capture-reliability.md
```

## Issue Labels to Use

When creating issues, add these labels:

- `P0-blocker` - Production blocking issues
- `P1-high` - High priority
- `P2-medium` - Medium priority
- `P3-future` - Future enhancements
- `bug` - Something broken
- `enhancement` - New feature
- `documentation` - Documentation updates
- `WYSIWYG` - Preview/capture synchronization
- `performance` - Speed/lag issues
- `reliability` - Stability issues

## After Testing (Updating Issues)

When you return with updatelog.txt, update the relevant issue:

1. Open the issue on GitHub
2. Add comment with findings:
   ```markdown
   ## Test Results - [DATE]
   
   **Status**: [PASS/FAIL/PARTIAL]
   
   **Observations**:
   - [What worked]
   - [What didn't work]
   - [Unexpected behavior]
   
   **Log**: 
   [Paste relevant excerpts from updatelog.txt]
   
   **Next Steps**:
   - [What to try next]
   ```

3. If fixed, close the issue with "Fixed in commit [hash]"

## Tracking Progress

Use GitHub's project board:
1. Go to https://github.com/andrc1/GERTIE/projects
2. Create new project "GERTIE P0 Fixes"
3. Add columns: To Do, In Progress, Testing, Done
4. Add issues to appropriate columns
5. Move as progress is made
