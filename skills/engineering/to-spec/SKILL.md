---
name: to-spec
description: "Synthesize the current conversation into a spec (problem, user stories, implementation and testing decisions) without a new interview, and write it to its spec home: scratch, a Git path, or the issue tracker. Use when the user wants a settled design or conversation turned into a spec or PRD, or when a ship-feature run reaches its spec step."
---

This skill takes the current conversation context and codebase understanding and produces a spec. Synthesize what you already know; the deciding is done, so ask the user nothing as a routine step.

## Spec home

Choose the **spec home** before starting, taking the first that applies: the home the caller or user named (a bare output path means scratch at that path), the `Spec home` in `docs/agents/run-defaults.md`, then **scratch**. In a caller-supplied run, the caller-named spec home and location are used directly, and no user question is asked: any missing scratch root or tracker configuration goes back to the caller as a blocker or alignment question.

| Home | Where the spec goes |
| --- | --- |
| **scratch** | The explicit path supplied, resolved to an absolute path; in a `ship-feature` run, `<run directory>/spec.md`. Standalone with no path: `<scratch root>/specs/<repo>-<YYYY-MM-DD>-<slug>.md`, under the scratch root named in the user's agent instructions. If none is named, ask once and suggest `/var/tmp/agents/<harness>`; in a caller-supplied run, return the missing scratch root to the caller as a blocker or alignment question instead. |
| **git** | The spec path pattern in the `Specs` section of `docs/agents/domain.md`, filled in with today's date and a short kebab-case slug; with no such section, `docs/specs/<YYYY-MM-DD>-<slug>.md`. Relative to the root of the current checkout. |
| **tracker** | One issue on the tracker in `docs/agents/issue-tracker.md`, holding the spec only, labelled `ready-for-agent` (or that role's label in `docs/agents/triage-labels.md`, when the file exists). If the tracker config is missing, call the Skill tool with `setup-skills` to configure the repo, then continue; in a caller-supplied run, return the missing tracker configuration to the caller as a blocker or alignment question instead. |

## Process

1. Explore the repo to understand the current state of the codebase, if you haven't already. Use the project's domain glossary vocabulary throughout the spec, and respect any ADRs in the area you're touching.

2. Sketch out the seams at which you're going to test the feature. Call the Skill tool with `tdd` for its Seam approval section and follow it: it owns the picking rule (prefer existing seams, the highest seam available, as few as possible) and the one-line reason each approved seam gets. Record each approved seam and its reason in the spec's **Testing Decisions** section. A non-obvious seam call, as `tdd` lists them, is decided here and recorded with its one-sentence argument beside the seams; nothing is put to the user.

3. Write the spec using the template below, to its home:
   - **Scratch:** Write only to the resolved path. Confirm before replacing an existing file (in a caller-supplied run, return that to the caller instead of asking the user).
   - **Git:** Write the file and leave it uncommitted and unstaged: `implement-spec` commits it as the first commit on the integration branch. Confirm before replacing an existing file (in a caller-supplied run, return that to the caller instead of asking the user).
   - **Tracker:** Publish the spec as one issue and apply the `ready-for-agent` label. No additional triage is needed. Publish the spec and nothing else: in a `ship-feature` run the build plans its issues in the run directory and never publishes them.

   In a `ship-feature` run whose home is git or tracker, also write the same content to `<run directory>/spec.md`, the working copy workers and review read.

4. Report the home and the spec's location (absolute path or issue URL), plus the working copy's path when there is one. Done when the full spec exists at its home, and in the working copy when the run needs one.

<spec-template>

## Problem Statement

The problem that the user is facing, from the user's perspective.

## Solution

The solution to the problem, from the user's perspective.

## User Stories

A LONG, numbered list of user stories. Each user story should be in the format of:

1. As an <actor>, I want a <feature>, so that <benefit>

<user-story-example>
1. As a mobile bank customer, I want to see balance on my accounts, so that I can make better informed decisions about my spending
</user-story-example>

This list of user stories should be extremely extensive and cover all aspects of the feature.

## Implementation Decisions

A list of implementation decisions that were made. This can include:

- The modules that will be built/modified
- The interfaces of those modules that will be modified
- Technical clarifications from the developer
- Architectural decisions
- Schema changes
- API contracts
- Specific interactions

Do NOT include specific file paths or code snippets. They may end up being outdated very quickly.

Exception: if a prototype produced a snippet that encodes a decision more precisely than prose can (state machine, reducer, schema, type shape), inline it within the relevant decision and note briefly that it came from a prototype. Trim to the decision-rich parts, not a working demo, just the important bits.

## Testing Decisions

A list of testing decisions that were made. Include:

- The approved test seams: one line per seam, what it catches and what it misses; for a non-obvious seam call, the one-sentence argument recorded with it
- A description of what makes a good test (only test external behavior, not implementation details)
- Which modules will be tested
- Prior art for the tests (i.e. similar types of tests in the codebase)

## Out of Scope

A description of the things that are out of scope for this spec.

## Further Notes

Any further notes about the feature.

</spec-template>
