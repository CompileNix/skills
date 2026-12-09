---
name: visual
applies: the repo advertises a visual-capture hook
gating: false
max-words: 400
---

# Visual

Does the rendered UI still look right?

## Applies when

The repo documents a capture command: a `docs/agents/visual-review.md`, or an equivalent doc its `AGENTS.md` points to. A surface map, a core set, and judging guidance are optional in that doc. A capture script with no doc does not count.

## Inputs

The repo's visual-review doc, and a model with vision.

## Brief

Select the surfaces the diff touches, using the visual-review doc's surface map and core set where it has them and the diff itself where it doesn't. If the change carries no visual risk, capture nothing and report "no visual risk, nothing captured". Otherwise run the doc's capture command and judge the resulting images **reference-free**: each image on its own, with your own vision, against no golden image. Per finding, name the surface, what looks off (alignment, spacing, overlap, clipping, palette, contrast, legibility, general brokenness), and the image you reasoned from. If you have no vision or the capture fails, report "unavailable" and stop.

## Severity

- **blocker**: the surface is broken for its user: content hidden by overlap, text clipped past reading, a layout that no longer works.
- **should**: a visible defect a user will notice: misalignment, wrong spacing, off-palette colour, poor contrast.
- **nit**: polish a careful eye might catch.

This axis is advisory: its findings never hold the gate, and "unavailable" and "no visual risk" are never a red result. A repo that wants Visual to gate overrides this file with its own `visual` axis set to `gating: true`.
