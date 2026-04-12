# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Purpose

This repo publicly tracks changes in Claude Code releases with more detail than the official changelog. It does this by:

1. **Comparing official sources between releases** — the [Claude Code changelog](https://code.claude.com/docs/en/changelog), [GitHub CHANGELOG.md](https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md), and [GitHub Releases](https://github.com/anthropics/claude-code/releases).
2. **Analyzing diffs from extracted system prompt strings** — the [Piebald-AI/claude-code-system-prompts](https://github.com/Piebald-AI/claude-code-system-prompts) repo contains all strings extracted from Claude Code across versions.

## Workflow

All work in this repo uses **DeepWork** workflows. Use `/deepwork` to start workflows and follow the DeepWork MCP tool lifecycle (`start_workflow` -> `finished_step` -> repeat).

## Key External Sources

| Source | What it provides |
|---|---|
| [Piebald-AI/claude-code-system-prompts](https://github.com/Piebald-AI/claude-code-system-prompts) | Extracted strings/prompts from each Claude Code version, tagged by version |
| [code.claude.com/docs/en/changelog](https://code.claude.com/docs/en/changelog) | Official changelog on the docs site |
| [github.com/anthropics/claude-code/blob/main/CHANGELOG.md](https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md) | Official changelog in the open-source repo |
| [github.com/anthropics/claude-code/releases](https://github.com/anthropics/claude-code/releases) | GitHub release notes |

## Permissions

WebSearch is pre-approved in `.claude/settings.local.json` — use it freely when researching releases.
