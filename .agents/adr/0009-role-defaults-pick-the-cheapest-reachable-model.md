# Role defaults pick the cheapest reachable model of a judged kind

A **Role** that no run override, repo map, or personal map names resolves through the **Role defaults** before the **Coordinator**'s own model: each base role asks for a kind of model (cheap, middle ground, or strongest) and an effort, so exploration, merges, and proof run cheap while planning and review run on the strongest model at high effort. The candidates are every model the session can reach, across the harness's native subagent tool and every enabled T3 Code provider that can run a child task, self-hosted models included. The coordinator judges each model's kind from family hints and its own knowledge, and within a kind the lowest cost wins (the catalog's cost, else the published list price), then the model judged stronger, then catalog order. When no reachable model is of the kind, the role falls to the coordinator's model at the default's effort. A user with no map files thereby gets sensible, cost-aware delegation without writing one, and the pick is shown for approval before anything runs.

## Considered Options

- **No defaults (every unnamed role on the coordinator's model)**: mechanical work cost as much as the coordinator, review got no more effort than exploration, and models on other providers were never used.
- **A curated model-to-kind table in the skill**: deterministic, but it ages within months of a model release and ignores whatever a user can actually reach.
- **Kind by catalog cost alone**: price is not strength, and only some catalogs report cost.
- **Coordinator's provider first**: predictable and on the native route, but it ignores cheaper or stronger models a T3 Code session can delegate to, which is the reason to look beyond the harness.
- **Hosted models first, self-hosted only as a last resort**: protects against weak or busy local models, but overrides a user's own cheaper hardware; a self-hosted pick that fails is a blocker anyway, never a silent switch.
