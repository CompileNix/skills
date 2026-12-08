---
name: spec
applies: a spec is available
gating: true
max-words: 400
---

# Spec

Does the code faithfully implement the originating issue or spec?

## Applies when

The review found a spec source: a readable spec file, or a fetched issue. With none, the axis is skipped as "no spec available"; it never reviews against requirements inferred from the code.

## Inputs

The spec the coordinator passes: its absolute path, or its fetched contents.

## Brief

Report (a) requirements the spec asks for that are missing or only partly built; (b) behaviour in the diff the spec did not ask for (scope creep); (c) requirements that look implemented but where the implementation looks wrong. Quote the spec line for each finding.

## Severity

- **blocker**: a requirement that is missing, partial, or implemented wrongly.
- **should**: scope creep, behaviour the spec did not ask for.
- **nit**: none on this axis.
