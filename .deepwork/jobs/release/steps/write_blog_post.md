# Write Blog Post

## Objective

Transform the detailed changelog into an engaging developer-facing blog post that highlights what matters most, surfaces undocumented changes, and organizes the official changelog by category.

## Task

Read the changelog file from the previous step and write a blog post at `releases/<version>_blog.md`.

### Process

1. **Read the changelog file**
   - Load `releases/<version>_changes.md`
   - Identify the biggest changes (both official and unannounced)
   - Decide what to lead with in the overview

2. **Write the frontmatter**
   - `title`: A short, catchy title (~60 chars max). Not just "Claude Code \<version\>" — something that hooks a developer.
   - `version_number`: The exact version string
   - `social_summary`: 1-2 sentences for X/LinkedIn, under 280 characters. Highlight the most interesting change(s) to make someone want to click through.

3. **Draft the overview**
   - What is the single most important thing in this release?
   - Is it a feature-heavy release, a bug-fix release, or a mix?
   - Write for a developer scanning their feed — first sentence determines whether they keep reading

4. **Write the secret changes section**
   - Pull from the "Unannounced Changes" section of the changelog
   - Every item here must genuinely NOT appear in the official changelog
   - Give solid detail: what changed, practical impact, diff evidence
   - This goes before the public details because it's the unique value of the blog

5. **Select and write up details on public changes**
   - Pick 3-8 of the most interesting officially-announced changes
   - For each, explain why a developer would care, not just what changed
   - Include usage examples for new functionality

6. **Categorize the public changelog**
   - Take every item from the official changelog
   - Place each under one of the 12 standard categories
   - Omit empty categories
   - Reproduce the official text as bullet points within each category, sorted by how interesting they are to engineers — most interesting first (new features before improvements, improvements before fixes, impactful fixes before minor ones)

## Output Format

### releases/\<version\>_blog.md

**Structure**:
```markdown
---
title: "<short catchy title, ~60 chars>"
version_number: "<version>"
social_summary: "<1-2 sentences for social media, under 280 chars>"
---

# Claude Code <version>: [Punchy subtitle summarizing the release]

## Overview

[2-4 paragraphs. Lead with the biggest change. Be honest about the
nature of the release — don't oversell a bug-fix release as revolutionary.
Write to hook a developer in the first sentence.]

## Secret Changes

These changes shipped in v<version> but were not mentioned in the
official changelog.

### [Secret change 1]

**Category**: [one of the 12 standard categories]

[What changed, practical impact, diff evidence.]

### [Secret change 2]

...

## Details on Public Changes

### [Interesting public change 1]

[Why a developer would care. Usage examples if applicable.
Diff evidence where it adds value.]

### [Interesting public change 2]

...

## Public Changelog

The official changelog, reorganized by category.

### Permissions & Security

- [official item]
- [official item]

### Loop, Scheduling & Autonomous Operation

- [official item]

[...continue for each category that has items, omit empty categories...]
```

## Quality Criteria

- All four sections present: Overview, Secret Changes, Details on Public Changes, Public Changelog
- Overview leads with what matters most and is compelling to developers
- Secret Changes items are genuinely undocumented — cross-check against official changelog
- Details on Public Changes entries explain *why* a developer would care, not just what changed
- Public Changelog includes every official item, correctly categorized under the 12 standard categories
- No items missing or miscategorized in the Public Changelog
- Usage examples included where new functionality is introduced
- Tone is informative and engaging, not dry or robotic

## Context

This blog post is the public-facing output of the project. The changelog file is the detailed reference; the blog post is what people actually read. Be selective in the Details section — covering everything dilutes impact. The Secret Changes section is the unique draw — it's what you can't find anywhere else.
