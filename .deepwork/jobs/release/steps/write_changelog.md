# Write Changelog

## Objective

Analyze the raw official changelog and Piebald string diffs to produce a detailed changelog file that documents official changes, implementation details, and unannounced changes.

## Task

Read the raw data from the gather_sources step and create the final detailed changelog at `releases/<version>_changes.md`.

### Process

1. **Read the official changelog**
   - Load the official changelog from the dataroom
   - Understand what Anthropic announced for this release

2. **Read the Piebald diff**
   - Load the full diff from the dataroom
   - Build an inventory of every distinct change in the diff (file-by-file, hunk-by-hunk)

3. **Map official changes to diff evidence**
   - For each item in the official changelog, find the corresponding changes in the Piebald diff
   - Note which diff hunks are "claimed" by official changelog items

4. **Identify unannounced changes**
   - Review all remaining diff hunks that weren't matched to any official changelog item
   - Filter out trivial changes (whitespace, version bumps, formatting)
   - Categorize each meaningful unannounced change

5. **Write the changelog file**
   - Follow the file structure below exactly
   - Be rigorous: a change is only "unannounced" if it has no corresponding mention in the official changelog

## Output Format

### releases/\<version\>_changes.md

**Structure**:
```markdown
# Claude Code <version> --- Detailed Changelog

**Release date**: [date from official changelog, or "Unknown"]
**Previous version**: [previous_version]

## Official Changelog Entry

[The official changelog text reproduced faithfully. Do not editorialize.
Present it as-is, formatted cleanly in markdown.]

## Details of Official Changes

### [Official change title/summary 1]

[Analysis of what this change means at the implementation level.
Reference specific files and diff hunks from the Piebald data.]

**Evidence from extracted strings:**
> [Quoted diff context showing the actual change]

[Repeat for each official change item]

### [Official change title/summary 2]

...

## Unannounced Changes

### [Descriptive title for unannounced change 1]

**Category**: [Use one of the 12 standard categories from the common job info]

[Description of what changed and its likely impact.]

**How to use it**: [For new prompts/skills that introduce usable functionality,
show what a user would type or do to trigger the behavior. For example:
`/loop check the deploy` — Claude self-paces, checking more frequently when
things are active and backing off when idle. Omit this section for changes
that don't introduce user-facing functionality.]

**Evidence from extracted strings:**
> [Quoted diff context showing the change]

[Repeat for each unannounced change]
```

## Noise to Ignore

- **`ccVersion:` frontmatter bumps**: Every changed file has a `ccVersion:` line updated to the current version. These are metadata, not substantive changes. Skip them.
- The diff is pre-filtered to exclude Piebald repo metadata (CHANGELOG.md, README.md, etc.)

## Handling Missing Official Entries

Some versions have no official changelog entry (common for minor/patch releases). When this happens:
- Note the absence in the Official section
- Write "No official changes to detail" in the Details section
- Put all substantive diff changes in the Unannounced section

## Quality Criteria

- All three sections are present: "Official Changelog Entry", "Details of Official Changes", "Unannounced Changes"
- The Official section faithfully reproduces the official text without editorializing
- The Details section references specific diffs, not just repeating official text
- The Unannounced section contains only changes genuinely absent from the official changelog — false positives (listing announced changes as unannounced) are a serious error
- Claims reference specific file changes or string diffs as evidence
- Each unannounced change has a category from the 12 standard categories
- New user-facing functionality includes a "How to use it" example
- Trivial changes (whitespace, ccVersion bumps) are excluded from the Unannounced section

## Context

This is the core analytical step. The value of this project is in surfacing what changed beyond what Anthropic publicly documents. Be thorough in scanning the diff but rigorous in classification — the credibility of the "Unannounced Changes" section depends on not including false positives.
