# Model Map

Which model does which kind of delegated work in this repo. This repo map overrides the user's personal map at `~/.config/agents/model-map.md`, and a run's own override at alignment beats both. A role this file and the personal map leave unnamed runs on the `model-map` skill's role defaults (a cheap, middle-ground, or strongest model per role, picked from every model the session can reach), and only when none of the right kind is reachable on the coordinator's own model.

One line per role, `- <role>: <model> [effort: <level>]`, the effort part optional. Roles: `explore`, `plan`, `implement`, `merge`, `prove`, `review`, `retro`, and `review.<axis>` for one review axis, and `review.<axis>.<worker>` for one worker a review axis declares. Name the model as the harness or T3 Code's model catalog reports it, optionally prefixed by its provider (`codex/gpt-5`).

- review.visual: <a vision-capable model>
