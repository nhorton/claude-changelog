# Gather Sources

## Objective

Fetch the official changelog entry and Piebald-AI string diffs for a specific Claude Code release version, saving raw data for downstream analysis.

## Task

Run the Python script to scrape official sources and fetch the extracted-strings diff from the Piebald-AI repo. If the script doesn't exist yet, create it first.

### Process

1. **Resolve the version**
   - If a version was provided as input, use it
   - If no version was provided, the script should auto-detect the latest release by checking the Piebald-AI repo tags or the official changelog

2. **Ensure the script exists**
   - Check if `scripts/gather_release_data.py` exists
   - If not, create it (see Script Requirements below)
   - Ensure nix flake dependencies are available

3. **Run the script**
   ```bash
   python scripts/gather_release_data.py [version]
   ```
   Or without arguments for latest:
   ```bash
   python scripts/gather_release_data.py
   ```

4. **Verify outputs**
   - Confirm the dataroom directory was created
   - Confirm both output files are non-empty
   - Report the resolved version and previous version

### Script Requirements

If the script needs to be created, it must:

- **Accept an optional version argument** (positional). If omitted, detect the latest version by listing tags from the Piebald-AI repo.
- **Determine the previous version** by finding the tag immediately before the target version in the Piebald-AI repo's tag list.
- **Scrape the official changelog** from at least one of:
  - `https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md` (raw content)
  - `https://github.com/anthropics/claude-code/releases`
  - Extract only the section relevant to the target version
  - If no entry exists for the version, save a "no entry found" file (this is valid)
- **Fetch the Piebald diff** by cloning or fetching from `https://github.com/Piebald-AI/claude-code-system-prompts` and running `git diff` between the two version tags with at least `-U20` context (20 lines).
- **Filter the diff**: Split into signal (files under `system-prompts/`) and noise (repo metadata like `CHANGELOG.md`, `README.md`, `.gitignore`). Save them separately.
- **Save outputs** to `releases/<version>_changes_dataroom/`:
  - `official_changelog.md` — the extracted changelog section
  - `piebald_diff.patch` — filtered diff (prompt changes only)
  - `piebald_metadata_noise.patch` — filtered-out repo metadata (for reference)
- **Print to stdout**: the resolved version and previous version so the agent can capture them as string outputs.

## Output Format

### releases/\<version\>_changes_dataroom/official_changelog.md

The official changelog entry for this version, extracted from the Anthropic source.

**Structure**:
```markdown
# Claude Code <version> — Official Changelog

<The official changelog text for this version, preserved as-is>
```

### releases/\<version\>_changes_dataroom/piebald_diff.patch

A unified diff file showing all changes between the previous version tag and the target version tag in the Piebald-AI repo, with at least 20 lines of context around each change.

## Quality Criteria

- Script runs without errors
- Official changelog file contains actual release content (version numbers, change descriptions), not an error page or empty file
- Piebald diff file contains unified diff content with generous context lines
- Both the resolved version and previous version are reported
- The dataroom directory follows the naming convention `releases/<version>_changes_dataroom/`

## Context

This step gathers all raw source material needed for the detailed changelog. The generous diff context (20+ lines) is critical — the write_changelog step needs enough surrounding code/text to understand each change without having to re-fetch from the Piebald repo.
