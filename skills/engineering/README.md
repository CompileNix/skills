# Engineering

Skills for daily code work.

## User-invoked

Reachable only when you type them (Claude Code: `disable-model-invocation: true`; Codex: `policy.allow_implicit_invocation: false` in `agents/openai.yaml`).

- **[triage](./triage/SKILL.md)**: Move issues through a state machine of triage roles.
- **[improve-codebase-architecture](./improve-codebase-architecture/SKILL.md)**: Scan a codebase for deepening opportunities, present them as a visual HTML report, then grill through whichever one you pick.
- **[to-issue](./to-issue/SKILL.md)**: Break any plan, spec, or conversation into a set of tracer-bullet issues, each declaring its blocking edges, whether as text in a local file or as native blocking links on a real tracker.
- **[wayfinder](./wayfinder/SKILL.md)**: Plan a huge chunk of work (more than one agent session can hold) as a shared map of decision issues on the issue tracker, resolved one at a time until the way to the destination is clear.
- **[retro](./retro/SKILL.md)**: Suggest improvements to the coding agent's environment (navigation, automated checks, coding standards, steering files, tooling) after a session, most severe first.
- **[retro-many](./retro-many/SKILL.md)**: Run a retrospective over several sessions at once: an explore subagent resolves and filters the sessions, one retro subagent per session runs within a confirmed batch size, and a compile subagent merges their reports into one summary with the recurring patterns first, already-fixed candidates separated, and impact labels throughout. Proposes environment changes; applies none.
- **[chief-of-staff](./chief-of-staff/SKILL.md)**: Pursue a long-running goal as milestones: plan each outcome, run ready features concurrently through fresh feature subagents on caller-supplied ship-feature runs, and return to the user at milestone boundaries with a dated brief and a continue-or-grill fork.

## Model-invoked

Model- or user-reachable (rich trigger phrasing so the model can reach for them).

- **[which-skill](./which-skill/SKILL.md)**: Ask which skill or flow fits your situation. A router over every skill in this repo and the flows through them.
- **[setup-skills](./setup-skills/SKILL.md)**: Configure this repo for the engineering skills (issue tracker, triage labels, domain doc layout and spec path, optional run defaults and model map). Run once per repo.
- **[grill-with-docs](./grill-with-docs/SKILL.md)**: Grilling session that also builds your project's domain model, sharpening terminology and updating `GLOSSARY.md` and ADRs inline.
- **[to-spec](./to-spec/SKILL.md)**: Turn the conversation into a spec in its spec home: scratch, a Git path from the domain doc layout, or the configured issue tracker.
- **[prototype](./prototype/SKILL.md)**: Build a throwaway prototype to answer a design question: a single shareable HTML file for state/logic, or several toggleable UI variations.
- **[diagnosing-bugs](./diagnosing-bugs/SKILL.md)**: Disciplined diagnosis loop for hard bugs and performance regressions: build a feedback loop that goes red on this bug → minimise → hypothesise → instrument → fix → regression-test.
- **[research](./research/SKILL.md)**: Investigate a question against high-trust primary sources and capture the findings as a cited Markdown note (in scratch unless told where), run as a background agent.
- **[tdd](./tdd/SKILL.md)**: Test-driven development with a red-green-refactor loop. Builds features or fixes bugs one vertical slice at a time.
- **[domain-modeling](./domain-modeling/SKILL.md)**: Actively build and sharpen a project's domain model by challenging terms, stress-testing with scenarios, and updating `GLOSSARY.md` and ADRs inline.
- **[codebase-design](./codebase-design/SKILL.md)**: Shared discipline and vocabulary for designing deep modules: small interfaces, clean seams, testable through the interface.
- **[model-map](./model-map/SKILL.md)**: Which model and effort run each role of delegated work (explore, plan, implement, merge, review, retro, each review axis and axis worker), resolved from a run's override, the repo's map, your personal map, and role defaults that pick a cheap, middle-ground, or strongest model per role from every model your session can reach, and how subagents get dispatched on it.
- **[run-settings](./run-settings/SKILL.md)**: Settles a run's endpoint, spec home, Axis pick, model map, and map persistence in one numbered confirmation block, corrected and re-shown until you approve it; the one settings round shared by a direct ship-feature run and a standalone implement-spec run.
- **[code-review](./code-review/SKILL.md)**: One read-only review pass over the diff since a fixed point along pluggable axes: **Standards** (the repo's coding standards plus a Fowler smell baseline), **Spec** (the originating issue or spec), **Correctness** (bugs, broken callers, mismatch with intent), an optional **Security** picked per run (memory, parser, authorization, and injection flaws, each verified by a judge), and an advisory **Visual** axis when the repo advertises a visual-capture hook, plus any axes the repo adds, each in a parallel subagent grading its findings blocker, should, or nit.
- **[ship-feature](./ship-feature/SKILL.md)**: Ship one feature end to end in a two-phase run: an attended alignment phase (run settings, a survey of the code, design, spec, seams) then an unattended build to the chosen endpoint (reviewed branch, ready PR, merged PR), or a caller-supplied alignment phase driven by an alignment packet for a feature subagent that reports to its caller. Use only on an explicit request to ship a feature end to end ("ship this feature", "ship it"), when the user says "full stop" (even as a closing "Full stop.") or "full send", or hands back a ship-feature run directory to resume, or when chief-of-staff calls it through a fresh feature subagent with a caller-supplied alignment packet.
- **[implement](./implement/SKILL.md)**: Build already-decided work (an issue, a spec, or the plan just agreed) on the current branch, driving `tdd` at the seams it approves and closing out with `review-loop`.
- **[implement-spec](./implement-spec/SKILL.md)**: Build a whole spec to its endpoint on one integration branch: implement its issues (supplied, or a task graph derived from the spec) solo or in parallel worktrees, run the review loop, then publish and babysit the PR. The build phase of a `ship-feature` run.
- **[review-loop](./review-loop/SKILL.md)**: Review, fix, and re-review in bounded rounds (3, or 5 for security-class findings) until the `code-review` gate passes, keeping a ledger of every finding, declining nits and out-of-scope asks as follow-ups, and ending in a pass or failed verdict on one commit.
- **[pr](./pr/SKILL.md)**: Write and file a pull request on GitHub or GitLab: a problem-first opening, a summary as the smallest visual that makes the change clear, verification that it works, and a merge-danger call (one-way or two-way door, plus blast radius), ending with the AI note.
- **[babysit-pr](./babysit-pr/SKILL.md)**: Babysit an open PR on GitHub or GitLab through CI, review bots, and base-branch drift until it is ready to merge, fixing real findings with evidence, answering the rest in writing, and merging only when asked.
- **[wizard](./wizard/SKILL.md)**: Generate an interactive bash wizard that walks a human through steps only they can perform: provisioning infrastructure, setting up credentials or CI secrets, walking an unfamiliar third-party dashboard, or running a one-off migration or cutover.
