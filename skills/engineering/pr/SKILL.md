---
name: pr
description: "Write a PR body and file the PR on GitHub or GitLab, ending forge text with the AI note. Use when writing a PR body, when asked to file, open, or create a PR or merge request, or when another skill needs the AI note rules."
metadata:
  credits:
    skill: show-me
    author: Dex Horthy
    organisation: Humanlayer
    url: "https://github.com/humanlayer/skills/blob/main/plugins/show-me/skills/show-me/SKILL.md"
---

Three branches reach this skill:

| Asked for | Run |
| --- | --- |
| File, open, or create a PR | Every step, in order |
| A PR body only (to paste, or for a caller to file) | Steps 2 to 5 |
| The AI note rules (another skill posting forge text) | Step 4 |

A caller such as `implement-spec` passes the **Endpoint**, the spec's home, the proof evidence, whether the review gate passed, and any unproven claim the `verification.md` of the Proof covering the head lists. That file is chosen by `prove`'s re-prove rule (a clean rebase keeps the Proof and verdict per ADR 0008), not whichever `verification.md` is newest by time. An unproven claim applies when its `Unproven claims:` line names a claim: `Unproven claims: none` means no unproven claim, and any named claim means unproven. Standalone, the session is attended: the user reviews what you file. In a caller-supplied or delegated run, any uncertainty about private details or a filing decision goes to the caller (`chief-of-staff`), never directly to the user; direct user behavior is unchanged.

## 1. Find the existing PR

Look for an open PR whose source branch is the current branch: T3 Code's `pull_request_list` when present, else `gh pr view` or `glab mr view`. When one exists, update its title and body in place (step 6) rather than opening a second, and carry its state (ready or draft) into step 6.

## 2. Review the diff

Diff the branch against the PR's base, usually the remote's default branch (`git diff origin/main...HEAD`). Every change serves the goal: stray edits, debug leftovers, and working documents (scratch specs, issues, run notes) come out before filing. The diff is also the source for the Summary.

## 3. Write the title and body

### Title

The title often becomes the merge commit message, so follow the repo's title conventions: read recently merged PRs and `git log` on the base. Within them, say why the change matters, not which mechanism it uses:

- Mechanism: `fix(cache): compare content hashes before writing`
- Why: `fix(cache): stop rewriting unchanged files on every save`

### Body

Use this template:

```markdown
<the problem, from the user's perspective, in a sentence or two>
<the solution, in a sentence or two>

<the spec: link or inline summary, when the change implements one>

## Summary

<diagram, diff-sketch, or tree>

## Verification

- **Before:** <screenshot/output/failing test run>
  **After:** <screenshot/output/passing test run>
- **Proof:** <how the change was proved>
- **Tests kept:** <the permanent tests this PR adds, or `none`>

## Merge Danger

**Door:** <one-way or two-way>

<optional: description>

**Blast Radius:** <one-word description>

<optional: potential ramifications of merge>

<the AI note, step 4>
```

Keep prose brief and skip every preamble beyond the opening lines. Use the user's domain language from `GLOSSARY.md`.

### Opening

Open with the problem as the user met it, taken from their original request, then the solution in plain words. The reviewer learns why before what. An implementation inventory (functions renamed, files touched, flags added) belongs to the Summary visual and the diff, never the opening:

- Inventory: "Added a content-hash check to `writeFile`, moved cache invalidation into `CacheStore`, deleted `forceWrite`."
- Problem first: "Saving an unchanged file rewrote it and woke every file watcher. Now a save with nothing new is a no-op."

### Spec

When the change implements a spec, point the reviewer at it by its home:

| Spec home | In the body |
| --- | --- |
| Git (committed on the branch, such as `docs/specs/...`) | A link to the file |
| Issue tracker | A link to the spec issue |
| Scratch (outside the repo, never pushed) | A short inline summary of the spec, since the reviewer cannot open it |

### Summary

Pick the smallest view that makes the key point clear.

- Show logic or an algorithm as pseudocode:

```text
on(save)
  if content is unchanged
    return cached result
  write new content
  return fresh result
```

- Show runtime control flow as a call tree:

```text
submitForm
  createSession
    persistPrompt
    launchAgent
  navigateToSession
```

- Show UI structure as a component tree, including state and module boundaries that matter:

```text
<SessionPage> (apps/example/src/routes/session.tsx)
  useSessionEvents()
  <SessionToolbar>
    <RunSkillButton> (packages/ui)
```

- Show file responsibility or a broad refactor as a shallow file tree:

```text
src/
├── commands/       # parses user actions
├── sessions/       # owns session state
└── transport/      # sends API requests
```

- Show component interaction, control flow, or data flow with Mermaid:

```mermaid
sequenceDiagram
    participant User
    participant UI
    participant Daemon
    User->>UI: choose command
    UI->>Daemon: send expanded prompt
    Daemon-->>UI: stream result
```

- Use `diff` when the point is what changes and the surrounding shape already exists. Match the diff shape to the topic.

For a component change:

```diff
 <SessionPage>
   useSessionEvents()
   <SessionToolbar>
+    <RunSkillButton />
   <SessionTimeline>
+    <SkillResultCard />
```

For a file-layout change:

```diff
 src/
 ├── commands/
+│   └── show-me.ts       # expands the slash command
 ├── sessions/
-└── transport.ts
+└── transport/
+    ├── client.ts
+    └── stream.ts
```

For a call-tree or call-stack change:

```diff
 submitForm
   createSession
     persistPrompt
+    expandSkillMention
     launchAgent
-  navigateToSession
+  navigateToSession
+    subscribeToEvents
```

For a state or control-flow change:

```diff
 on(save)
-  write content
+  if content is unchanged
+    return cached result
+  write new content
+  invalidate cache
```

- Show the whole block when most of it is new, when omitted context would hide ownership or order, or when the user needs a copyable target shape:

```ts
function expandSkill(command: string): string {
  const skillName = command.slice(1);
  return `use the ${skillName} skill`;
}
```

Place each visual next to the short text it supports. Keep only the calls, files, props, states, and boundaries needed to answer the reviewer's question. You may use one of these, you may use several, it is unlikely you will use all of them. Use your judgement and don't overwhelm the reviewer.

### Verification

Concrete evidence, observed in a session, that the change works, shown as a before and after.

Screenshots are S-tier, when the environment is set up for it and the change is visual.

Execution-based evidence is A-tier: test results, console output, the command or app actually run. Show the exact test that now fails and passes, using pseudocode.

**Proof** names how the change was proved: a reproduction before and after, the checks the repo's CI runs, a scenario run, a temporary test run before cleanup. A caller's proof evidence is summarized here, not pasted. When the `verification.md` of the Proof covering the head names an unproven claim, copy that line here with what was tried and the limit or missing consent that stopped it; `Unproven claims: none` means there is none. When no permanent test cleared the repo's testing bar, write `Tests kept: none` and let the proof carry the section.

### Merge Danger

Describe whether it's a one-way or two-way door. You can walk back through two-way doors, but not one-way doors. A PR that is cheap to roll back is lower risk. Changes that involve destructive actions or hard-to-reverse decisions are one-way doors.

The blast radius is the potential impact or scope of the changes introduced by this PR. Consider all possibilities. Examples are layout shift, breakages for consumers, mobile responsiveness, etc.

### Open findings (draft only)

When the caller reports a failed review gate (budget exhausted, a dispute unresolved, a fix that cannot land), add `## Open findings` after Verification: one entry per open finding with its id and severity, the reviewer's claim with its evidence, and the reply against it, so both sides stand side by side for the user to decide.

## 4. End with the AI note

The AI note governs all forge text: this PR body and every comment or reply posted on a PR or issue. It is the text's own final line, in italics, after a blank line, appended exactly once: an update to existing text keeps a single note at the end, replacing any earlier one. Pick the variant by whether the user reviews the text before it counts, in the text's language:

| Who reviews it | English | German |
| --- | --- | --- |
| The user (an attended session, a body handed back to paste, the ready-PR **Endpoint**) | `_Note: AI-generated and organically reviewed._` | `_Hinweis: KI-generiert und organisch geprüft._` |
| Nobody (the merged **Endpoint**, a comment posted unattended) | `_Note: AI-generated._` | `_Hinweis: KI-generiert._` |

The AI note is the whole disclosure for forge text: titles, bodies, and comments name no model and no harness. The commits you make are the exception: they carry attribution trailers per the shared "AI attribution" rule in ~/.config/agents/AGENTS.md, passed through the git wrapper's `--ai-attribution` parameter where the wrapper is installed.

## 5. Check for secrets

Before submission, read the title, body, quotes, screenshots, and attachments for secrets (tokens, keys, passwords, connection strings) and private details (internal hostnames, personal names and emails, local paths such as the scratch root). Remove or redact each one; when unsure whether something is private, ask the user before filing (in a caller-supplied or delegated run, ask the caller, `chief-of-staff`, never the user).

## 6. File the PR

Open it ready for review by default, so review bots run on it, unless the caller reports a failed review gate or an unproven claim applies:

| State | When | Draft carries |
| --- | --- | --- |
| Ready | The gate passed and no unproven claim applies (including standalone, with no caller gate report). | |
| Draft | The caller reports a failed review gate. | The Open findings section. |
| Draft | An unproven claim applies. | The unproven claims in its Verification section. |

An unproven claim applies when the `verification.md` of the Proof covering the head, by `prove`'s re-prove rule (a clean rebase keeps the Proof and verdict per ADR 0008), names one on its `Unproven claims:` line, or the caller reports one. `Unproven claims: none` means no unproven claim; any named claim means unproven. A draft becomes ready only when the caller reports a passed gate and no unproven claim applies, and it is never marked ready or merged while an unproven claim applies.

An existing PR (step 1) gets its title and body updated instead, and carries its state into the update: mark it ready only when the caller reports a passed gate and no unproven claim applies, and convert it to a draft when the caller reports a failed gate or an unproven claim applies. State changes on an existing open PR use `pull_request_update`, because `pull_request_create` returns an existing open PR without changing its state.

Pick the filing route in this order:

1. T3 Code's `pull_request_*` tools (`pull_request_create`, `pull_request_update`) when the session has them. They cover GitHub and GitLab alike. Create with `pull_request_create` and `draft: false` for ready or `draft: true` for draft; change state with `pull_request_update`, `ready: true` to mark a draft ready or `ready: false` to convert a ready PR to draft.
2. Otherwise the forge's own CLI, chosen from the host in `git remote get-url origin`: `gh` for GitHub, `glab` for GitLab, self-hosted instances included (`gh auth status` and `glab auth status` list the hosts each one is logged in to).

Push the branch first. Write the body to a file in the scratch root and pass it from there (`gh pr create --body-file <file>`, `glab mr create --description "$(cat <file>)"`), so the shell never rewrites the Markdown. `gh pr create` and `glab mr create` open ready by default, with `--draft` only for a draft; change state with `gh pr ready` to mark ready and `gh pr ready --undo` to convert to draft, or `glab mr update --ready` to mark ready and `glab mr update --draft` to convert to draft. When `gh pr create` fails on an exhausted GraphQL rate limit, open the PR through REST with `draft` set explicitly: `gh api repos/<owner>/<repo>/pulls -f title=... -f head=... -f base=... -F body=@<file> -F draft=false`, or `-F draft=true` for a draft (`-F` sends a JSON boolean; lowercase `-f` would send a string).

Filing is done when the PR exists with this title and body: report its URL. To watch it through CI and review bots to the Endpoint, call the Skill tool with `babysit-pr`.
