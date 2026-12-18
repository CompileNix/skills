# Clean rebase keeps proof and verdict

Superseded in part by [ADR 0019](./0019-remove-the-prove-skill-without-replacement.md): **Proof** is gone with the proof discipline, so the rule covers the review verdict alone. The rest stands.

A clean rebase keeps both **Proof** and the review verdict valid on the rebased head, though CI must pass again on the new head; any non-trivial conflict resolution, or new base commits touching the PR's files, invalidates both. Re-reviewing on every base drift would spend the review budget on unchanged work.

## Considered Options

- **Any tip change invalidates the verdict**: a PR that only fell behind its base would need a fresh review for code nobody changed.
