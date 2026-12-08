# Clean rebase keeps proof and verdict

A clean rebase keeps both **Proof** and the review verdict valid on the rebased head, though CI must pass again on the new head; any non-trivial conflict resolution, or new base commits touching the PR's files, invalidates both. Re-reviewing on every base drift would spend the review budget on unchanged work.

## Considered Options

- **Any tip change invalidates the verdict**: a PR that only fell behind its base would need a fresh review for code nobody changed.
