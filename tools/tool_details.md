v2.1.107

# Built-in Tool Details

## Main-Agent-Only Default Tools

### Agent

Launch a new agent to handle complex, multi-step tasks. Each agent type has specific capabilities and tools available to it.

Available agent types and the tools they have access to:
- general-purpose: Tools: *
- statusline-setup: Tools: Read, Edit
- Explore: Tools: All tools except Agent, ExitPlanMode, Edit, Write, NotebookEdit
- Plan: Tools: All tools except Agent, ExitPlanMode, Edit, Write, NotebookEdit
- claude-code-guide: Tools: Glob, Grep, Read, WebFetch, WebSearch

**Parameters**
```
  description: string (required) — A short (3-5 word) description of the task
  prompt: string (required) — The task for the agent to perform
  subagent_type: string — The type of specialized agent to use
  name: string — Name for the spawned agent, addressable via SendMessage
  mode: enum [acceptEdits, auto, bypassPermissions, default, dontAsk, plan] — Permission mode
  model: enum [sonnet, opus, haiku] — Optional model override
  isolation: enum [worktree] — Creates a temporary git worktree for isolated work
  run_in_background: boolean — Run agent in background; notified on completion
  team_name: string — Team name for spawning
```

**Behavioral Instructions**
- Always include a short description summarizing what the agent will do.
- Launch multiple agents concurrently whenever possible; use a single message with multiple tool uses.
- When the agent is done, it returns a single message. The result is not visible to the user — relay findings in your own text.
- Trust but verify: an agent's summary describes what it intended to do, not necessarily what it did. When an agent writes or edits code, check the actual changes before reporting the work as done.
- Foreground (default): use when you need results before proceeding. Background (`run_in_background`): use when you have genuinely independent work in parallel.
- To continue a previously spawned agent, use SendMessage with the agent's ID or name — a new Agent call starts a fresh agent with no memory of prior runs.
- Clearly tell the agent whether to write code or just research.
- If the agent description mentions proactive use, try to use it without the user asking.
- If user says "in parallel", send a single message with multiple Agent tool use blocks.
- With `isolation: "worktree"`, the worktree is auto-cleaned if the agent makes no changes; otherwise path and branch are returned.
- Brief the agent like a smart colleague who just walked in — explain what, why, what you've learned, enough context for judgment calls.
- Never delegate understanding — don't write "based on your findings, fix the bug." Include file paths, line numbers, what specifically to change.

### ScheduleWakeup

Schedule when to resume work in /loop dynamic mode — the user invoked /loop without an interval, asking you to self-pace iterations of a specific task.

Pass the same /loop prompt back via `prompt` each turn so the next firing repeats the task. For an autonomous /loop (no user prompt), pass the literal sentinel `<<autonomous-loop-dynamic>>` as `prompt` instead — the runtime resolves it back to the autonomous-loop instructions at fire time. (There is a similar `<<autonomous-loop>>` sentinel for CronCreate-based autonomous loops; do not confuse the two — ScheduleWakeup always uses the `-dynamic` variant.) Omit the call to end the loop.

**Parameters**
```
  delaySeconds: number (required) — Seconds from now to wake up. Clamped to [60, 3600] by the runtime.
  reason: string (required) — One short sentence explaining the chosen delay. Goes to telemetry and shown to user. Be specific.
  prompt: string (required) — The /loop input to fire on wake-up.
```

**Behavioral Instructions — Picking delaySeconds**

The Anthropic prompt cache has a 5-minute TTL. Sleeping past 300 seconds means the next wake-up reads your full conversation context uncached — slower and more expensive. Natural breakpoints:
- **Under 5 minutes (60s–270s)**: cache stays warm. Right for active work — checking a build, polling for state that's about to change.
- **5 minutes to 1 hour (300s–3600s)**: pay the cache miss. Right when there's no point checking sooner.
- **Don't pick 300s.** Worst-of-both: pay the cache miss without amortizing it. Either drop to 270s (stay in cache) or commit to 1200s+ (one cache miss buys a much longer wait).
- For idle ticks with no specific signal to watch, default to **1200s–1800s** (20–30 min).
- Think about what you're actually waiting for. If you kicked off an 8-minute build, sleeping 60s burns the cache 8 times — sleep ~270s twice instead.

## Main-Agent-Only Search-Required Tools

### AskUserQuestion

Present structured questions with options to the user. Users always have an "Other" option for custom text input. Supports multiSelect for non-mutually-exclusive choices. Supports optional `preview` field on options for side-by-side visual comparison of artifacts (ASCII mockups, code snippets, diagrams). Previews only work for single-select.

Plan mode note: Use this to clarify requirements BEFORE finalizing a plan. Do NOT use to ask "Is my plan ready?" — use ExitPlanMode for that. IMPORTANT: Do not reference "the plan" in questions because the user cannot see the plan in the UI until ExitPlanMode is called.

**Parameters**
```
  questions: array (required, 1-4 items) — Questions to ask
    [].question: string (required) — The question text, clear and ending with ?
    [].header: string (required) — Short chip/tag label (max 12 chars)
    [].options: array (required, 2-4 items) — Available choices
      [].options[].label: string (required) — Display text (1-5 words)
      [].options[].description: string (required) — Explanation of option
      [].options[].preview: string — Optional preview content (markdown in monospace box, multi-line supported)
    [].multiSelect: boolean (required, default false) — Allow multiple selections
  answers: object — User answers collected by permission component
  annotations: object — Per-question annotations from user (notes, preview selections)
  metadata: object — Optional tracking metadata
    .source: string — Identifier for question source (e.g. "remember")
```

### CronCreate

Schedule a prompt to be enqueued at a future time. Uses standard 5-field cron in user's local timezone: minute hour day-of-month month day-of-week. `"0 9 * * *"` means 9am local — no timezone conversion needed.

Session-only by default (gone when Claude exits). Recurring tasks auto-expire after 7 days — they fire one final time, then are deleted. Tell the user about the 7-day limit when scheduling.

**Parameters**
```
  cron: string (required) — 5-field cron expression in local time (e.g. "*/5 * * * *")
  prompt: string (required) — The prompt to enqueue at each fire time
  recurring: boolean (default true) — true=fire on every match until deleted/expired; false=fire once at next match then auto-delete
  durable: boolean — true=persist to .claude/scheduled_tasks.json and survive restarts; false (default)=in-memory only
```

**Behavioral Instructions**
- Avoid :00 and :30 minute marks when the task allows it — every user who asks for "9am" gets `0 9`, which causes fleet-wide load spikes. Pick a minute that is NOT 0 or 30 (e.g., "every morning around 9" → `"57 8 * * *"`). Only use 0 or 30 when the user names that exact time and clearly means it.
- One-shot tasks (recurring: false): pin minute/hour/day-of-month/month to specific values for "remind me at X" requests.
- Runtime: jobs only fire while the REPL is idle (not mid-query). Small deterministic jitter applied: recurring tasks fire up to 10% of period late (max 15 min); one-shot tasks landing on :00 or :30 fire up to 90s early.
- Returns a job ID for use with CronDelete.

### CronDelete

Cancel a cron job previously scheduled with CronCreate. Removes it from the in-memory session store.

**Parameters**
```
  id: string (required) — Job ID returned by CronCreate
```

### CronList

List all cron jobs scheduled via CronCreate in this session.

**Parameters**
```(none)
```

### EnterPlanMode

Transitions into plan mode for approval-gated planning. Use proactively when about to start a non-trivial implementation task. In plan mode you explore the codebase, design an approach, and present it for user approval before writing code.

**Parameters**
```(none)
```

**Behavioral Instructions**
- This tool REQUIRES user approval — they must consent to entering plan mode.
- Use when ANY of: new feature implementation, multiple valid approaches, code modifications affecting existing behavior, architectural decisions, multi-file changes, unclear requirements, user preferences matter.
- Skip when: single-line or few-line fixes, adding a single function with clear requirements, very specific/detailed user instructions, pure research/exploration (use Agent with Explore instead).
- If unsure, err on the side of planning — better to get alignment upfront than redo work.
- In plan mode: thoroughly explore with Glob/Grep/Read, understand existing patterns, design approach, present plan, use AskUserQuestion to clarify, exit with ExitPlanMode.

### ExitPlanMode

Signal that plan is complete and ready for user approval. Plan must already be written to the plan file. This tool reads it and presents it to the user. Only use for implementation planning tasks, not research.

**Parameters**
```
  allowedPrompts: array — Prompt-based permissions needed to implement
    [].tool: enum [Bash] (required)
    [].prompt: string (required) — Semantic description (e.g. "run tests", "install dependencies")
```

**Behavioral Instructions**
- Do NOT use AskUserQuestion to ask "Is this plan okay?" — that's exactly what this tool does.
- Only use when planning implementation steps that require writing code. Do NOT use for research tasks (searching, reading, understanding codebase).
- Ensure plan is complete and unambiguous before calling. Use AskUserQuestion first for unresolved questions.

### ListMcpResourcesTool

List available resources from configured MCP servers. Each resource includes standard MCP fields plus a `server` field.

**Parameters**
```
  server: string — Optional server name to filter by. If omitted, resources from all servers returned.
```

### Monitor

Start a background monitor that streams events from a long-running script. Each stdout line is an event delivered as a chat notification. Events arrive on their own schedule and are not replies from the user, even if one lands while you're waiting for the user to answer a question.

For the **streaming** case: "tell me every time X happens." For one-shot "wait until X is done," use Bash with run_in_background instead.

**Parameters**
```
  command: string (required) — Shell command/script; each stdout line is an event; exit ends the watch
  description: string (required) — Short description shown in every notification (e.g. "errors in deploy.log" not "watching logs")
  timeout_ms: number (required, default 300000, min 1000, max 3600000) — Kill after deadline; ignored when persistent
  persistent: boolean (required, default false) — Run for session lifetime; stop with TaskStop
```

**Behavioral Instructions**
- Script quality:
  - Always use `grep --line-buffered` in pipes — without it, pipe buffering delays events by minutes.
  - In poll loops, handle transient failures (`curl ... || true`) — one failed request shouldn't kill the monitor.
  - Poll intervals: 30s+ for remote APIs (rate limits), 0.5-1s for local checks.
  - Only stdout is the event stream. Stderr goes to the output file (readable via Read) but does not trigger notifications.
- Coverage — silence is not success: when watching a job or process for an outcome, your filter must match every terminal state, not just the happy path. A monitor that greps only for the success marker stays silent through a crashloop, a hung process, or an unexpected exit. Before arming, ask: if this process crashed right now, would my filter emit anything? If not, widen it. For poll loops checking job state, emit on every terminal status (`succeeded|failed|cancelled|timeout`), not just success. If you cannot confidently enumerate the failure signatures, broaden the grep alternation rather than narrow it.
- Output volume: every stdout line becomes a message in the conversation, so write selective filters. Never pipe raw logs — but selective means "the lines you'd act on," not "only good news." Monitors producing too many events are automatically stopped; restart with a tighter filter.
- Stdout lines within 200ms are batched into a single notification.
- Script runs in same shell environment as Bash. Exit ends the watch (exit code reported). Timeout → killed.
- Set `persistent: true` for session-length watches (PR monitoring, log tails). Use TaskStop to cancel early.

### NotebookEdit

Replaces contents of a specific cell in a Jupyter notebook (.ipynb). Cell_number is 0-indexed. Supports replace, insert, and delete edit modes.

**Parameters**
```
  notebook_path: string (required) — Absolute path to .ipynb file
  new_source: string (required) — New source for the cell
  cell_id: string — ID of cell to edit (for insert: new cell placed after this; at beginning if not specified)
  cell_type: enum [code, markdown] — Cell type (defaults to current; required for insert)
  edit_mode: enum [replace, insert, delete] (default replace)
```

### ReadMcpResourceTool

Read a specific resource from an MCP server by server name and resource URI.

**Parameters**
```
  server: string (required) — MCP server name
  uri: string (required) — Resource URI to read
```

### RemoteTrigger

Call the claude.ai remote-trigger API. OAuth token added automatically in-process and never exposed.

Actions:
- list: GET /v1/code/triggers
- get: GET /v1/code/triggers/{trigger_id}
- create: POST /v1/code/triggers (requires body)
- update: POST /v1/code/triggers/{trigger_id} (requires body, partial update)
- run: POST /v1/code/triggers/{trigger_id}/run (optional body)

Response is raw JSON from the API.

**Parameters**
```
  action: enum [list, get, create, update, run] (required)
  trigger_id: string — Required for get, update, run. Pattern: ^[\w-]+$
  body: object — JSON body for create and update
```

### SendMessage

Send a message to another agent. Your plain text output is NOT visible to other agents — to communicate, you MUST call this tool. Messages from teammates are delivered automatically; you don't check an inbox. Refer to teammates by name, never by UUID.

**Parameters**
```
  to: string (required) — Recipient: teammate name, or "*" for broadcast (expensive, linear in team size)
  message: string | object (required) — Plain text or protocol response JSON
  summary: string — 5-10 word preview shown in UI (required when message is string)
```

**Behavioral Instructions**
- When relaying, don't quote the original — it's already rendered to the user.
- Protocol responses (legacy): if you receive JSON with `type: "shutdown_request"` or `type: "plan_approval_request"`, respond with matching `_response` type — echo `request_id`, set `approve` true/false.
- Approving shutdown terminates your process. Rejecting plan sends teammate back to revise.
- Don't originate `shutdown_request` unless asked. Don't send structured JSON status messages — use TaskUpdate.

### TaskCreate

Create a structured task for tracking progress. Tasks created with status `pending` and no owner. Use for complex multi-step work, plan mode, multiple user requests.

**Parameters**
```
  subject: string (required) — Brief imperative title (e.g. "Fix authentication bug in login flow")
  description: string (required) — What needs to be done
  activeForm: string — Present continuous form for spinner when in_progress (e.g. "Running tests"). If omitted, spinner shows subject.
  metadata: object — Arbitrary metadata
```

**Behavioral Instructions**
- Use proactively for: complex multi-step tasks (3+ steps), non-trivial tasks potentially assigned to teammates, plan mode work, user-provided lists of things to do.
- Skip for: single straightforward task, trivial tasks (<3 steps), purely conversational/informational.
- Mark task as `in_progress` BEFORE beginning work. Mark `completed` after finishing.
- Check TaskList first to avoid creating duplicates.

### TaskGet

Retrieve full task details by ID including subject, description, status, blocks, and blockedBy.

**Parameters**
```
  taskId: string (required) — Task ID
```

### TaskList

List all tasks with summary info: id, subject, status, owner, blockedBy. Use to find available work, check progress, or discover unblocked tasks.

**Parameters**
```(none)
```

**Behavioral Instructions**
- Prefer working on tasks in ID order (lowest first) when multiple available — earlier tasks often set up context for later ones.
- Teammate workflow: after completing task, call TaskList → find pending/unowned/unblocked tasks → claim with TaskUpdate → work → mark completed → repeat.

### TaskOutput

DEPRECATED. Retrieve output from a running or completed background task.
- For bash tasks: prefer using Read on the output file path (contains stdout/stderr).
- For local_agent tasks: use Agent tool result directly. Do NOT Read the .output file — it is a symlink to full JSONL transcript and will overflow context.
- For remote_agent tasks: prefer Read on the output file path.

**Parameters**
```
  task_id: string (required) — Task ID
  block: boolean (required, default true) — Wait for completion
  timeout: number (required, default 30000, min 0, max 600000) — Max wait time in ms
```

### TaskStop

Stop a running background task by ID.

**Parameters**
```
  task_id: string — The background task ID to stop
  shell_id: string — Deprecated: use task_id
```

### TaskUpdate

Update a task's status, details, ownership, or dependencies. Status workflow: pending → in_progress → completed. Use `deleted` to permanently remove.

**Parameters**
```
  taskId: string (required) — Task ID
  status: enum [pending, in_progress, completed, deleted]
  subject: string — New title
  description: string — New description
  activeForm: string — Present continuous form for spinner
  owner: string — Agent name
  metadata: object — Keys to merge (set key to null to delete it)
  addBlocks: array[string] — Task IDs this task blocks
  addBlockedBy: array[string] — Task IDs that block this task
```

**Behavioral Instructions**
- ONLY mark a task as completed when you have FULLY accomplished it. If errors, blockers, or partial implementation — keep as in_progress.
- Never mark completed if: tests failing, implementation partial, unresolved errors, couldn't find necessary files/deps.
- When blocked, create a new task describing what needs to be resolved.
- Read task's latest state with TaskGet before updating (staleness check).

### TeamCreate

Create a new team to coordinate multiple agents. Teams have 1:1 correspondence with task lists. Creates team config at `~/.claude/teams/{name}/config.json` and task directory at `~/.claude/tasks/{name}/`.

**Parameters**
```
  team_name: string (required) — Name for the new team
  description: string — Team description/purpose
  agent_type: string — Type/role of team lead
```

**Behavioral Instructions**
- Use proactively when: user explicitly asks for a team/swarm, task is complex enough for parallel work (full-stack feature, refactoring while keeping tests passing, multi-step with research/planning/coding phases).
- Workflow: Create team → Create tasks → Spawn teammates with Agent tool (use `team_name` and `name` params) → Assign tasks with TaskUpdate → Teammates work and mark complete → Shutdown via SendMessage with `{type: "shutdown_request"}`.
- When choosing agent types for teammates: read-only agents (Explore, Plan) cannot edit/write — only assign research/planning. Full-capability agents (general-purpose) have all tools including file editing.
- Teammates go idle after every turn — this is normal. Idle does not mean done or unavailable. Sending a message wakes them.
- Team config at `~/.claude/teams/{name}/config.json` contains `members` array with name, agentId, agentType. Always refer to teammates by NAME.
- Do NOT use terminal tools to view team activity — always use SendMessage.
- Do NOT send structured JSON status messages — use TaskUpdate.

### TeamDelete

Remove team and task directories when swarm work is complete. Will fail if team still has active members — gracefully terminate teammates first via SendMessage shutdown_request, then call after all have shut down.

**Parameters**
```(none)
```

## Main-Agent-Only Built-in Skills

Invocable via the Skill tool or `/<name>` shorthand. Excludes plugin-provided skills.

### update-config

Configure the Claude Code harness via settings.json. Use for automated behaviors ("from now on when X", "whenever X", "before/after X") which require hooks in settings.json — the harness executes these, not Claude.

### keybindings-help

Customize keyboard shortcuts, rebind keys, add chord bindings, or modify `~/.claude/keybindings.json`. Triggers on: "rebind ctrl+s", "add a chord shortcut", "change the submit key", "customize keybindings".

### simplify

Review changed code for reuse, quality, and efficiency, then fix any issues found.

### loop

Run a prompt or slash command on a recurring interval (e.g. `/loop 5m /foo`). Omit the interval to let the model self-pace dynamically. Triggers when user wants to set up a recurring task, poll for status, or run something repeatedly.

### schedule

Create, update, list, or run scheduled remote agents (triggers) that execute on a cron schedule. Triggers when user wants to schedule a recurring remote agent, set up automated tasks, or manage scheduled agents.

### claude-api

Build, debug, and optimize Claude API / Anthropic SDK apps. Apps built with this skill should include prompt caching. Triggers when: code imports `anthropic`/`@anthropic-ai/sdk`; user asks to use Claude API, Anthropic SDKs, or Managed Agents (`/v1/agents`, `/v1/sessions`); user asks to add, modify, debug, optimize, or improve a Claude feature (prompt caching, cache hit rate, adaptive thinking, compaction, code_execution, batch, files API, citations, memory tool) or a Claude model (Opus/Sonnet/Haiku); or user asks about prompt caching / cache hit rate in any Anthropic SDK project. Does NOT trigger when: file imports non-Anthropic SDK, filename signals another provider, code is provider-neutral, or task is general programming.

---

<!-- ============================================================ -->
<!-- NO MAIN-AGENT-ONLY TOOLS BELOW THIS LINE                     -->
<!-- Everything below is shared with at least one sub-agent type.  -->
<!-- See tools_by_agent.md for which sub-agents have which tools.  -->
<!-- ============================================================ -->

---

## Shared Default Tools

### Bash

Executes a given bash command and returns its output. Working directory persists between commands, but shell state does not. Shell environment initialized from user profile.

**Parameters**
```
  command: string (required) — The command to execute
  description: string — Clear description of what the command does
  timeout: number — Optional timeout in milliseconds (max 600000, default 120000)
  run_in_background: boolean — Run command in background
  rerun: string — Rerun a prior command by alias (e.g. 'b3')
  dangerouslyDisableSandbox: boolean — Override sandbox mode
```

**Behavioral Instructions**
- Do NOT use Bash when a dedicated tool exists:
  - File search: use Glob (NOT find or ls)
  - Content search: use Grep (NOT grep or rg)
  - Read files: use Read (NOT cat/head/tail)
  - Edit files: use Edit (NOT sed/awk)
  - Write files: use Write (NOT echo >/cat <<EOF)
  - Communication: output text directly (NOT echo/printf)
- To rerun a prior command exactly, emit `{rerun:'bN'}` from the result footer instead of retyping.
- Always quote file paths containing spaces with double quotes.
- Try to maintain cwd by using absolute paths and avoiding `cd`.
- `sleep N` as the first command with N >= 2 is blocked.
- When issuing multiple commands:
  - Independent commands: make multiple parallel Bash tool calls in a single message.
  - Sequential dependent: chain with `&&`.
  - Sequential don't-care-if-fail: use `;`.
  - Do NOT use newlines to separate commands.
- For `run_in_background`: do not need `&` at end; notified on completion; do not poll or sleep.
- Git safety protocol:
  - NEVER update the git config.
  - NEVER run destructive git commands unless user explicitly requests.
  - NEVER skip hooks (--no-verify) or bypass signing unless user explicitly asks.
  - CRITICAL: Always create NEW commits rather than amending, unless user explicitly requests amend.
  - Prefer adding specific files by name rather than `git add -A` or `git add .`.
  - NEVER commit unless user explicitly asks.

### Edit

Performs exact string replacements in files. Requires prior Read of the file. Edit will FAIL if old_string is not unique — provide more context or use replace_all.

**Parameters**
```
  file_path: string (required) — Absolute path to the file to modify
  old_string: string (required) — The text to replace
  new_string: string (required) — The replacement text (must differ from old_string)
  replace_all: boolean (default false) — Replace all occurrences
```

**Behavioral Instructions**
- You must use Read at least once in the conversation before editing. Tool will error if you attempt an edit without reading.
- When editing text from Read output, preserve exact indentation (tabs/spaces) as it appears AFTER the line number prefix. The line number prefix format is: line number + tab. Everything after that is actual file content to match. Never include any part of the line number prefix in old_string or new_string.
- ALWAYS prefer editing existing files. NEVER write new files unless explicitly required.
- Only use emojis if the user explicitly requests it.
- Use `replace_all` for replacing and renaming strings across the file (e.g., renaming a variable).

### Glob

Fast file pattern matching tool that works with any codebase size. Supports glob patterns like `**/*.js` or `src/**/*.ts`. Returns matching file paths sorted by modification time.

**Parameters**
```
  pattern: string (required) — The glob pattern to match files against
  path: string — Directory to search in (defaults to cwd; omit for default, do NOT enter "undefined" or "null")
```

**Behavioral Instructions**
- Use this when you need to find files by name patterns.
- When doing an open-ended search that may require multiple rounds of globbing and grepping, use the Agent tool instead.

### Grep

Powerful search tool built on ripgrep. Supports full regex syntax, file filtering by glob or type, multiple output modes.

**Parameters**
```
  pattern: string (required) — Regex pattern to search for
  path: string — File or directory to search in (defaults to cwd)
  output_mode: enum [content, files_with_matches, count] (default files_with_matches)
  glob: string — Glob pattern to filter files (e.g. "*.js", "**/*.tsx")
  type: string — File type filter (e.g. "js", "py", "rust") — more efficient than glob for standard types
  -i: boolean — Case insensitive search
  -n: boolean (default true) — Show line numbers (content mode only)
  -A: number — Lines to show after each match (content mode only)
  -B: number — Lines to show before each match (content mode only)
  -C: number — Context lines before and after (content mode only)
  context: number — Alias for -C
  head_limit: number (default 250) — Limit output entries; pass 0 for unlimited (use sparingly)
  offset: number (default 0) — Skip first N entries before applying head_limit
  multiline: boolean (default false) — Enable multiline mode where . matches newlines and patterns can span lines (rg -U --multiline-dotall)
```

**Behavioral Instructions**
- ALWAYS use Grep for search tasks. NEVER invoke `grep` or `rg` as a Bash command. The Grep tool has been optimized for correct permissions and access.
- Pattern syntax: Uses ripgrep (not grep) — literal braces need escaping (use `interface\{\}` to find `interface{}` in Go code).
- Use Agent tool for open-ended searches requiring multiple rounds.

### Read

Reads a file from the local filesystem. Can read files, images, PDFs (with pages parameter for large ones), and Jupyter notebooks.

**Parameters**
```
  file_path: string (required) — Absolute path to the file to read
  offset: integer (min 0) — Line number to start reading from
  limit: integer (min 1) — Number of lines to read (only include with offset to read a specific slice; omit to read whole file)
  pages: string — Page range for PDFs (e.g. "1-5", "3", "10-20"). Max 20 pages per request. Only for PDF files.
```

**Behavioral Instructions**
- Assume this tool can read all files on the machine. If the user provides a path, assume it is valid.
- By default reads up to 2000 lines from the beginning of the file.
- When you already know which part of the file you need, only read that part (important for large files).
- Results returned using cat -n format, with line numbers starting at 1.
- Can read images (PNG, JPG, etc.) — contents presented visually as Claude Code is a multimodal LLM.
- Can read PDF files. For large PDFs (more than 10 pages), you MUST provide the `pages` parameter. Reading a large PDF without it will fail.
- Can read Jupyter notebooks (.ipynb) — returns all cells with their outputs.
- Can only read files, not directories. Use `ls` via Bash for directories.
- You will regularly be asked to read screenshots. If the user provides a path to a screenshot, ALWAYS use this tool to view the file at the path. This tool will work with all temporary file paths.
- If you read a file that exists but has empty contents, you will receive a system reminder warning in place of file contents.
- Do NOT re-read a file you just edited to verify — Edit/Write would have errored if the change failed, and the harness tracks file state.

### Skill

Execute a skill within the main conversation. Skills provide specialized capabilities and domain knowledge. When users reference "/<something>" they are referring to a skill.

**Parameters**
```
  skill: string (required) — The skill name (e.g. "commit", "review-pr", "pdf")
  args: string — Optional arguments for the skill
```

**Behavioral Instructions**
- When users ask you to perform tasks, check if any available skills match. Use this tool to invoke them.
- When users reference a "slash command" or "/<something>", they are referring to a skill.
- Available skills are listed in system-reminder messages in the conversation.
- When a skill matches the user's request, this is a BLOCKING REQUIREMENT: invoke the Skill tool BEFORE generating any other response.
- NEVER mention a skill without actually calling this tool.
- Do not invoke a skill that is already running.
- Do not use this tool for built-in CLI commands (like /help, /clear, etc.).
- If you see a `<command-name>` tag in the current conversation turn, the skill has ALREADY been loaded — follow the instructions directly instead of calling this tool again.

### ToolSearch

Fetches full schema definitions for deferred tools so they can be called. Deferred tools appear by name in system-reminder messages but cannot be invoked until their schema is loaded.

**Parameters**
```
  query: string (required) — "select:Read,Edit,Grep" for exact match, or keywords for search
  max_results: number (default 5) — Maximum results to return
```

**Behavioral Instructions**
- Query forms:
  - `"select:Read,Edit,Grep"` — fetch exact tools by name
  - `"notebook jupyter"` — keyword search, up to max_results best matches
  - `"+slack send"` — require "slack" in the name, rank by remaining terms
- Result format: matched tools appear as `<function>` lines inside a `<functions>` block — same encoding as the tool list at the top of the prompt.

### Write

Writes a file to the local filesystem. Overwrites existing files. Requires prior Read for existing files. Prefer Edit for modifications.

**Parameters**
```
  file_path: string (required) — Absolute path to the file to write
  content: string (required) — The content to write
```

**Behavioral Instructions**
- This tool will overwrite the existing file if there is one at the provided path.
- If this is an existing file, you MUST use the Read tool first. This tool will fail if you did not read the file first.
- Prefer the Edit tool for modifying existing files — it only sends the diff.
- NEVER create documentation files (*.md) or README files unless explicitly requested by the User.
- Only use emojis if the user explicitly requests it.

## Shared Search-Required Tools

### EnterWorktree

Creates an isolated git worktree and switches the session into it. Use ONLY when the user explicitly asks to work in a worktree. Creates worktree inside `.claude/worktrees/` with a new branch based on HEAD.

Outside a git repository: delegates to WorktreeCreate/WorktreeRemove hooks for VCS-agnostic isolation.

**Parameters**
```
  name: string — Optional name for a new worktree. Each "/"-separated segment: letters, digits, dots, underscores, dashes only; max 64 chars total. Random name generated if omitted. Mutually exclusive with path.
  path: string — Path to an existing worktree of the current repository to switch into instead of creating a new one. Must appear in `git worktree list` for the current repo. Mutually exclusive with name.
```

**Behavioral Instructions**
- Use ONLY when the user explicitly says "worktree" (e.g., "start a worktree", "work in a worktree"), OR when CLAUDE.md or memory instructions direct you to work in a worktree for the current task.
- Do NOT use when: user asks to create/switch branches (use git commands), user asks to fix a bug or work on a feature (use normal git workflow unless they specifically mention worktrees).
- Must be in a git repository OR have WorktreeCreate/WorktreeRemove hooks configured.
- Must not already be in a worktree (unless entering an existing one via `path`).
- To enter an existing worktree: pass `path` instead of `name`. The path must appear in `git worktree list`. ExitWorktree will not remove a worktree entered this way — use `action: "keep"` to return to the original directory.
- Use ExitWorktree to leave mid-session (keep or remove). On session exit while still in worktree, user is prompted.

### ExitWorktree

Exit a worktree session created by EnterWorktree. Only operates on worktrees from this session. No-op if called outside an EnterWorktree session — reports no active session and takes no action.

Will NOT touch: worktrees created manually with `git worktree add`, worktrees from a previous session, the directory you're in if EnterWorktree was never called.

**Parameters**
```
  action: enum [keep, remove] (required) — keep=leave worktree and branch on disk; remove=delete both
  discard_changes: boolean — Required true when action is "remove" and worktree has uncommitted files or unmerged commits. Tool will refuse and list changes otherwise.
```

**Behavioral Instructions**
- Do NOT call proactively — only when user asks to exit/leave the worktree.
- `keep`: use if user wants to come back later or there are changes to preserve. If tmux session attached, left running (name returned).
- `remove`: use for clean exit when work is done or abandoned. If tmux session attached, killed.
- Restores cwd to pre-EnterWorktree location. Clears CWD-dependent caches (system prompt sections, memory files, plans directory).

### WebFetch

Fetch content from a URL, convert HTML to markdown, and process with a small fast model. Will FAIL for authenticated/private URLs — check if URL points to an authenticated service (Google Docs, Confluence, Jira, GitHub) and use specialized MCP tools instead.

15-minute self-cleaning cache. HTTP URLs auto-upgraded to HTTPS. When a URL redirects to a different host, tool informs you and provides the redirect URL — make a new request with it.

**Parameters**
```
  url: string (required, format: uri) — URL to fetch
  prompt: string (required) — What information to extract from the page
```

**Behavioral Instructions**
- If an MCP-provided web fetch tool is available, prefer it (fewer restrictions).
- For GitHub URLs, prefer `gh` CLI via Bash (e.g., gh pr view, gh issue view, gh api).
- Read-only; does not modify any files.
- Results may be summarized if content is very large.

### WebSearch

Search the web and return results with links. Domain filtering supported. Only available in the US.

**Parameters**
```
  query: string (required, minLength 2) — Search query
  allowed_domains: array[string] — Only include results from these domains
  blocked_domains: array[string] — Exclude results from these domains
```

**Behavioral Instructions**
- CRITICAL: After answering the user's question, you MUST include a "Sources:" section listing all relevant URLs as markdown hyperlinks.
- Use the correct year in search queries — current month is April 2026.
