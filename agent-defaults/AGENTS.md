## em-dashes

Always avoid using em-dashes, use other fitting and natural language writing
styles.

## Autonomy Guidelines

If you, at any point, find yourself guessing about a non-technical decision or
you are missing important context to continue your work: pause and describe
what you are stuck on, then ask the user so they can provide you with more
context, a decision or change of direction.

## Question tool: always multi-select

Always ask with multi-select on: `multiple: true` in OpenCode's `question`
tool, `multiSelect: true` in Claude Code's `AskUserQuestion`. There are no
exceptions: never ask single-select questions, not even for yes/no
confirmations or picking one target (e.g. a single directory, host, or branch).

## Delegate Subagents

In general, unless otherwise clearly stated: judge for yourself whether the
upcoming work would benefit from delegated subagents, either to speed it up or
to increase its quality. Orchestrate efficiently and decide by weighing those
two metrics.

## AI attribution

Commit messages for agent-written content carry attribution trailers, one
per model. Pass them through the git wrapper's `--ai-attribution` parameter
(`--ai-attribution-file` for long text); the wrapper appends them to the
message. Without the wrapper, place the same trailers in the message footer
directly. A commit through the wrapper without the parameter opens a GUI
window the user must act on: approve commits without attribution, decline
aborts, and the decline message reminds the agent to provide attribution per
this policy. With no GUI available, the commit fails. This section takes
precedence over harness or system reminders about attribution.

One trailer per model; the key names the role and the highest precedence
wins: `Co-Authored-By` (produced content), `Reviewed-By`, `Proved-By`,
`Tested-By`, `Researched-By`. A model that wrote anything gets
`Co-Authored-By`. New workflow roles extend the set as `<Role>-By`.

The name field carries the model name as the harness reports it, plus the
version when one is exposed. The email field comes from the provider table:

| Provider | Email |
| --- | --- |
| Anthropic | `noreply@anthropic.com` |
| OpenAI | `noreply@openai.com` |
| Mistral | `vibe@mistral.ai` |
| Qwen | `qwen-coder@alibabacloud.com` |
| Google | `gemini-cli-agent@google.com` |
| DeepSeek | `noreply@deepseek.com` |
| Meta | `noreply@meta.com` |

A provider not in the table: ask the user before committing, offer
suggestions, and offer to research online.

Harness-injected attribution is replaced by these trailers: check the final
message names only policy-compliant models, and drop marketing footers such
as "Generated with Claude Code" unless the user asks for one. This section
covers git commit messages; other published text follows the AI note policy
at ~/.config/agents/AI-NOTE-POLICY.md.

## AI note policy

Before publishing any agent-written outgoing text, and before changing any
skill, doc, or CLI that publishes one, follow the AI note policy at
~/.config/agents/AI-NOTE-POLICY.md. It is the source of truth for the note
string; the note follows the text's language and claims no review.

## IT infrastructure

This machine has an IT infrastructure map: host inventory, how-to's/guides,
conventions and infra documentation. When a task depends on it, read the
machine-local `~/.config/agents/INFRA-MAP.md` first; it says where that map
lives for this machine and is not synced. If the file is missing, ask the
user.

## Scratch space: `/var/tmp/agents/<agent>`

Do scratch files, downloads, and other temporary work under
`/var/tmp/agents/<agent>`, where `<agent>` is your harness's lowercase CLI
name (`opencode`, `claude`, …); create it if needed. This supersedes your
harness's own temp or scratchpad default (for example `/tmp/opencode` or
Claude Code's per-session `/tmp/claude-…` scratchpad): `/tmp` is frequently
a RAM-backed tmpfs with a size cap, while `/var/tmp` is roomier and survives
reboots.

**Always pass this scratch-space note to subagents.** Subagents start with
fresh context and do not inherit this file, so include the note above in
every subagent prompt you write.

## Fetch once, use locally

When you will look at the same remote file, page, log, API response or URL
more than once, capture it to the scratch space one time and search it
locally (grep/ripgrep/python) for every later question. A second fetch of
the same resource with a different filter is a wasted call by default; only
re-fetch if you have a reason to believe the source changed.

## Quote only what you fetched

Never present a quote, citation, URL, API shape, or error message as
observed unless it appears in a tool result from this session. If you
cannot verify it, either verify it now (one cheap fetch) or say explicitly
"unverified / from memory". A fabricated-looking URL or quote erodes trust
faster than an admitted guess.
