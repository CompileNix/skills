# pr

## What it does

`pr` writes a pull request and, when asked, files it on GitHub or GitLab. The body has a fixed shape: an opening that states the **problem** before the solution, a **Summary** that shows the change, **Verification** that proves it works, and a **Merge Danger** call on how risky it is to land. Filing adds the checks around it: an existing PR on the branch is updated rather than duplicated, the diff is reviewed against the base, and the whole text is checked for secrets and private details before it goes out.

The PR leads with why, never with an inventory of what changed. A default PR body lists renamed functions and touched files; this one opens with the problem as the user met it and keeps the what in a Summary visual (pseudocode, a call tree, a file tree, a Mermaid diagram, or a shaped diff) chosen as the **smallest view** that makes the point. The reviewer already has the diff open, so the body tells them why it exists and shows its shape before they read it.

## When to reach for it

Type `/pr`, or the [agent](../ai-coding-terms.md#agent) reaches for it automatically when a task fits.

| Your situation | Reach for |
| --- | --- |
| A branch is ready and should become a PR | `pr` (it files the PR) |
| You want only a body to paste into a PR yourself | `pr` (it stops before filing) |
| The code is written but nobody has reviewed it yet | [code-review](code-review.md) first, then `pr` |
| The PR is open and CI or review bots are reporting back | [babysit-pr](babysit-pr.md) |

## The body

- **Opening**: the problem from the user's side in a sentence or two, then the solution in plain words. When the change implements a [spec](../ai-coding-terms.md#spec), the body links it if it is committed or on the issue tracker, and summarizes it inline if it lives in scratch, because a reviewer cannot open a file that was never pushed.
- **Summary**: one or more small visuals, each next to the short text it supports. Keep only the calls, files, props, and boundaries the reviewer needs.
- **Verification**: a before and after, plus how the change was proved. A screenshot is the strongest evidence when the change is visual and the [environment](../ai-coding-terms.md#environment) can take one; otherwise the exact test that failed and now passes, or the command output that changed. When no permanent test cleared the repo's bar, it says `Tests kept: none` and lets the proof stand on its own.
- **Merge Danger**: whether the change is a **one-way door** or a **two-way door**, and its **blast radius**. A two-way door is cheap to reverse; a one-way door (a destructive migration, a public API removal) is not. The door call turns "is this safe to merge?" into a stated claim the reviewer can disagree with, and tells them where to spend their [human review](../ai-coding-terms.md#human-review).

## Filing and the AI note

`pr` files through T3 Code's PR tools when the session has them, and otherwise through `gh` or `glab`, picked from the remote's host, so a self-hosted GitLab works the same as GitHub. Filing sets the ready or draft state explicitly on every route, and ready is the default:

- T3 Code: `pull_request_create` with `draft: false` for ready or `draft: true` for draft, and `pull_request_update` with `ready: true` to mark a draft ready or `ready: false` to convert a ready PR to draft. An existing open PR is updated in place, because `pull_request_create` returns it without changing its state.
- `gh`: `gh pr create` opens ready, with `--draft` only for a draft; `gh pr ready` marks ready and `gh pr ready --undo` converts to draft. The GitHub REST fallback creation call sets the `draft` field explicitly, for example `-F draft=false`.
- `glab`: `glab mr create` opens ready, with `--draft` only for a draft; `glab mr update --ready` marks ready and `glab mr update --draft` converts to draft.

The PR opens ready for review so review bots run on it, except in two cases:

| Case | The draft carries |
| --- | --- |
| The review gate failed (a `ship-feature` run reports this) | Each open finding with both sides |
| The verification of the proof covering the head lists an unproven claim | The unproven claims in Verification |

An existing ready PR in either case is converted to a draft. A draft becomes ready when the caller reports a passed gate and no unproven claim applies, and it is never marked ready or merged while a claim is unproven. The unproven-claim check reads the `verification.md` of the proof covering the head, by `prove`'s re-prove rule; `Unproven claims: none` means none, and any named claim means unproven.

Every piece of forge text ends with the **AI note** as its own final italic line, once, in the text's language (English or German). The wording depends on whether you review the text before it counts:

| Who reviews it | Note |
| --- | --- |
| You (an attended session, a body you paste, a run that stops at a ready PR) | `Note: AI-generated and organically reviewed.` |
| Nobody (a run that merges, a comment posted unattended) | `Note: AI-generated.` |

The note is the whole disclosure for the PR itself: no model name, harness name, or co-author line appears in its title, body, or comments. The commits on the branch are the exception: they carry attribution trailers per the shared "AI attribution" rule in ~/.config/agents/AGENTS.md. Other skills that post on a PR, such as `babysit-pr`, take the note rules from `pr`.

## Common questions

**Does it keep the body up to date as the PR changes?**

`pr` rewrites it only when it runs again; [babysit-pr](babysit-pr.md) still refreshes the Verification section when a re-prove changes the proof. Ask the agent to rewrite the body after a large change; it finds the existing PR, updates its title and body in place, and keeps a single AI note at the end.

**My change has no UI. What goes in Verification?**

Everything except the screenshot. For a migration, a background job, or a refactor, the evidence is the test that failed before and passes now, or the console output that changed. "Tests are green" on its own is a claim, not a before and after.

## It's working if

- The first lines of the PR tell you what was wrong for the user, before any file or function name appears.
- You can tell what the PR changes from the Summary visual alone, before opening the diff.
- Verification shows a before and an after, or says `Tests kept: none` next to the proof.
- Every PR states a door and a blast radius, and the one-way doors are the ones you slow down on.
- Every PR body ends with exactly one AI note, and nothing in the PR names a model.

## Where it fits

`pr` is the publishing step: in a [ship-feature](ship-feature.md) run it files the PR once proof and the review gate pass, and on its own it fires whenever the agent writes or files a PR.

- [code-review](code-review.md) runs before it, because a PR should describe a diff that has already been reviewed.
- [babysit-pr](babysit-pr.md) takes over after it, watching CI and review bots until the PR reaches its endpoint.

[which-skill](which-skill.md) routes across the whole set when you are unsure which skill the situation wants.
