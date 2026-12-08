---
name: correctness
applies: always
gating: true
max-words: 400
---

# Correctness

Does the change work as intended: no bugs, no broken callers, no mismatch with its intent?

## Inputs

The intent and out-of-scope statement the coordinator passes. Read the code around each hunk, and the callers of every changed function, type, or contract.

## Brief

Find bugs, broken callers, and mismatch with intent. Skip style unless it hides a bug. Hold the change to the smallest one that meets its intent: flag code, guards, options, or tests the intent does not need, and name the fix (delete, trim, or fold into existing code). Ask for a test only when you can name the realistic future regression it would catch and why the existing checks miss it; never ask for permanent tests on rare cases or polish.

## Severity

- **blocker**: the intended case is wrong: the change fails at what it set out to do.
- **should**: a real bug that callers will hit within the intent, including a caller the change breaks.
- **nit**: everything else: other paths, rare cases, small performance costs, extra compatibility, code the intent does not need, and a bare "add a test" that the repo's testing bar does not call for.
