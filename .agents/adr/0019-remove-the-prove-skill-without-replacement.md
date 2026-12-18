# Remove the prove skill without replacement

The `prove` skill and the proof discipline it hosts are deleted with no replacement: the **Testing grant** with its four hard noes and safe path, the unproven-claims-stay-draft gate, the re-prove rule, and the Proof evidence format. Pull requests go ready and merge on the review gate alone. The **Model map** drops the `prove` role, leaving six base **Roles**: explore, plan, implement, merge, review, retro. The maintainer decided the discipline should not exist: every run paid its ceremonies (grant derivation, consent questions, draft-on-unproven recovery) and the merge path waited on evidence the team no longer wants to produce. Keeping the skill means keeping machinery nobody uses, and moving its rules somewhere else would be a replacement the decision explicitly rules out.

## Considered Options

- **Keep the prove skill and the discipline.** Dropped: every run pays the ceremonies the skill exists for, and merges wait on evidence nobody wants to produce.
- **Remove the skill but keep the rules in another skill or document.** Dropped: that is a replacement mechanism, and the decision is against one; rules kept somewhere else would let the discipline return in another shape.
- **Keep the `prove` role in the model map after the skill's deletion.** Dropped: the role's only work was the deleted skill, and the map's own error rule rejects a line whose role no longer exists, so the personal map's prove line goes with it.

## Consequences

- PRs go ready and merge on the review gate alone: no draft-on-unproven state and no Proof field in reports.
- Six base **Roles**: explore, plan, implement, merge, review, retro; a personal map's `- prove:` line is removed with the role.
- The glossary drops the dead terms (**Proof**, **Testing grant**) and rewords the live ones to the machinery that remains.
- ADRs 0005, 0006, 0008, 0011, 0012, and 0017 carry supersession notes pointing here; their bodies stay as written.
- Historical records stay untouched: past specs and the wiki keep what they recorded. The `Proved-By` attribution trailer stays, named after a role the map no longer lists, as accepted debt; the attribution policy is independent of map roles.
