---
name: tdd
description: Test-driven development. Use when the user wants to build features or fix bugs test-first, mentions "red-green-refactor", or wants integration tests.
---

# Test-Driven Development

TDD is the red → green loop. This skill is the reference that makes that loop produce tests worth keeping: what a good test is, where tests go, the anti-patterns, and the rules of the loop. Every section applies on every cycle: consult them before and during the loop, not after.

When exploring the codebase, read `GLOSSARY.md` (if it exists) so test names and interface vocabulary match the project's domain language, and respect ADRs in the area you're touching.

## What a good test is

Tests verify behavior through public interfaces, not implementation details. Code can change entirely; tests shouldn't. A good test reads like a specification: "user can checkout with valid cart" tells you exactly what capability exists, and it survives refactors because it doesn't care about internal structure.

See [tests.md](tests.md) for examples and [mocking.md](mocking.md) for mocking guidelines.

## Seams: where tests go

A **seam** is the public boundary you test at: the interface where you observe behavior without reaching inside. Tests live at seams, never against internals. You can't test everything, so the seams you settle up front decide where testing effort lands: on the critical paths and complex logic instead of every edge case.

When the shape of that interface is itself in question (how deep the module is, where the seam belongs, what the interface should expose), call the Skill tool with "codebase-design" for the vocabulary. It is the shared source of the module, interface, depth, seam, adapter, leverage and locality terms, and it is a reference to consult, not a session to run.

## Seam approval

This skill owns the seam decision. Pick the seams, approve each one yourself, and ask the user only on an **Approval escalation**.

- **Pick:** prefer existing seams; use the highest seam available; use as few as possible; the ideal number is one.
- **Approve:** approve each seam yourself. No test is written at an unapproved seam; "approved" means your own approval or the user's answer to an escalation.
- **Record:** give each approved seam a one-line note on what it catches and what it misses.
- **Tell:** send one short note listing the approved seams and their reasons, then start; the note waits on nothing.
- **Escalate** only on a trigger:
  - **Required:** the step is past the **Testing grant**'s fixed limits, as `prove` defines them (call the Skill tool with `prove` for its Testing grant section).
  - **Recommended:** a new seam where no existing seam fits; more than one seam, or a seam below the highest available; a seam that adds or changes a public interface; only a too-shallow seam is available; a conflict with the spec, an ADR, or the user's earlier words; or any other reason you can state in one sentence of why the user's knowledge would change the answer. An escalation without such a sentence is not allowed.

Attended (standalone use, or a **Run**'s alignment phase): an escalation is a question to the user. Unattended (**Build phase**): a recommended trigger is decided by the **Coordinator**, recorded with its argument, and leads the final report; a required trigger is a blocker question.

## Anti-patterns

- **Implementation-coupled**: mocks internal collaborators, tests private methods, or verifies through a side channel (querying the database instead of using the interface). The tell: the test breaks when you refactor but behavior hasn't changed.
- **Tautological**: the assertion recomputes the expected value the way the code does (`expect(add(a, b)).toBe(a + b)`, a snapshot derived by hand the same way, a constant asserted equal to itself), so it passes by construction and can never disagree with the code. Expected values must come from an independent source of truth: a known-good literal, a worked example, the spec.
- **Horizontal slicing**: writing all tests first, then all implementation. Bulk tests verify _imagined_ behavior: you test the _shape_ of things rather than user-facing behavior, the tests go insensitive to real changes, and you commit to test structure before understanding the implementation. Work in **vertical slices** instead: one test → one implementation → repeat, each test a **tracer bullet** that responds to what the last cycle taught you.

## Rules of the loop

- **Red before green.** Write the failing test first, then only enough code to pass it. Don't anticipate future tests or add speculative features.
- **One slice at a time.** One seam, one test, one minimal implementation per cycle.
- **Refactoring is not part of the loop.** It belongs to the review stage (see the `code-review` skill), not the red → green implementation cycle.
