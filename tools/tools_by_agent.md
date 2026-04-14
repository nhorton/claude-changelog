v2.1.107

# Tool Access by Agent

All tool definitions are identical across agent types — see `tool_details.md` for full descriptions, parameters, and behavioral instructions. No sub-agent has any tools that the main agent lacks. This file documents which tools each agent type can access.

## Main Agent Only

These tools are exclusive to the main agent and not available to any sub-agent.

**Default tools:**
- **Agent** — spawn and manage sub-agents
- **ScheduleWakeup** — schedule next iteration in /loop dynamic mode

**Search-required tools:**
- **AskUserQuestion** — present structured multi-choice questions to the user
- **CronCreate**, **CronDelete**, **CronList** — schedule and manage recurring cron jobs
- **EnterPlanMode**, **ExitPlanMode** — approval-gated implementation planning
- **ListMcpResourcesTool**, **ReadMcpResourceTool** — access MCP server resources
- **Monitor** — stream events from background scripts as notifications
- **NotebookEdit** — edit Jupyter notebook cells
- **RemoteTrigger** — call the claude.ai remote-trigger API
- **SendMessage** — send messages to other agents
- **TaskCreate**, **TaskGet**, **TaskList**, **TaskOutput**, **TaskStop**, **TaskUpdate** — task tracking and management
- **TeamCreate**, **TeamDelete** — create and manage agent teams/swarms

**Built-in skills (all main-agent-only):**
- **update-config** — configure settings.json and hooks
- **keybindings-help** — customize keyboard shortcuts
- **simplify** — review changed code for quality
- **loop** — run prompts on recurring intervals or self-paced
- **schedule** — manage scheduled remote agents
- **claude-api** — build/debug/optimize Claude API apps
- **frontend-design** — create production-grade frontend interfaces

Sub-agents have the Skill tool itself but no skills are advertised in their system-reminder messages, so they cannot invoke any.

## Sub-Agent Tool Access

| Tool | general-purpose | Explore | Plan | claude-code-guide | statusline-setup |
|------|:-:|:-:|:-:|:-:|:-:|
| Bash | Y | Y | Y | - | - |
| Edit | Y | - | - | - | Y |
| Glob | Y | Y | Y | Y | - |
| Grep | Y | Y | Y | Y | - |
| Read | Y | Y | Y | Y | Y |
| Skill | Y | Y | Y | - | - |
| ToolSearch | Y | Y | Y | - | - |
| Write | Y | - | - | - | - |
| EnterWorktree | - | Y | Y | - | - |
| ExitWorktree | - | Y | Y | - | - |
| WebFetch | - | Y | Y | Y | - |
| WebSearch | - | Y | Y | Y | - |

## Sub-Agent Profiles

- **general-purpose** — broadest sub-agent toolset: file read/write/edit, search, shell execution. No orchestration, scheduling, or web tools.
- **Explore** and **Plan** — identical access. Read-only file tools + Bash + search + web + worktrees. No Edit, Write, or NotebookEdit.
- **claude-code-guide** — read-only + web: Glob, Grep, Read, WebFetch, WebSearch. No shell, no file mutation, no ToolSearch.
- **statusline-setup** — most restricted: Read and Edit only.

## Notes

- MCP/plugin tools (mcp__*) are inherited from the session's MCP server configuration and not documented here. Sub-agents with ToolSearch can load MCP tool schemas the same way the main agent does.
