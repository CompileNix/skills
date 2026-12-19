---
name: implement
description: "Implement already-decided work (an issue, a spec, or a plan settled in this conversation) on the current branch, test-first at the seams tdd approves, then close out with the review loop. Use when the user asks to implement or build an issue, a small spec, or the plan just agreed, within this session."
---

Implement the work described by the user in the spec or issues, or in the plan settled in this conversation.

If the user passes an issue reference, fetch it (and its spec, if any) from the issue tracker and state its title before starting. If the reference is ambiguous, ask.

Note the current commit before you start: it is the fixed point for the review loop.

Call the Skill tool with "tdd" where possible, at the seams it approves.

Run typechecking regularly, single test files regularly, and the full test suite once at the end.

Once done, commit your work to the current branch.

Then call the Skill tool with "review-loop", passing the fixed point, the issue or spec as the spec source (or none, when the plan lives only in the conversation), and the work's intent; it asks the Axis pick in its one confirmation (or reuses an existing ledger's), and you neither ask nor change it. It fixes and re-reviews until the gate passes or the loop fails, committing each fix on the current branch. Report its verdict, and for a failed loop the findings left open with both sides.
