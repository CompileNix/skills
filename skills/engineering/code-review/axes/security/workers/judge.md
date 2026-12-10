---
name: judge
runs-when: another worker of this axis reported findings
---

# Judge

Does each reported finding hold up against the source?

## Runs when

After the finders, one instance for each finder that reported at least one finding. It covers that finder's findings and reads any file their paths run through.

## Sources

- [anthropics/defending-code-reference-harness, triage verifier](https://github.com/anthropics/defending-code-reference-harness/blob/d3bea6b5793b5f3d59a75ebe69a58efa88383145/.claude/skills/triage/SKILL.md) and [best practices](https://github.com/anthropics/defending-code-reference-harness/blob/d3bea6b5793b5f3d59a75ebe69a58efa88383145/docs/best-practices.md) (Apache-2.0): a verifier kept apart from discovery, tracing back from the flaw and quoting the first link; its exclusion list informs which line a rejection can name.
- [alpha-omega-security/scrutineer, `critic`](https://github.com/alpha-omega-security/scrutineer/blob/cd2fabfcbdbf4ab11b95d71f851cb24b7e168544/skills/critic/SKILL.md) (MIT): whether the code reaches a real release, with absence of evidence not enough to say it does not.
- [gadievron/raptor, ruling stage](https://github.com/gadievron/raptor/blob/31669dbac50ef6250e728679270323a482eb04a6/.claude/skills/exploitability-validation/stage-d-ruling.md) (MIT): preconditions that already grant the effect, and hedged claims to be checked.
- [cloudflare/security-audit-skill, validation](https://github.com/cloudflare/security-audit-skill/blob/c1c8a8c1471069fb0e188eeaff69b8e8db6564a8/skills/security-audit/VALIDATION-AND-REPORTING.md) (MIT): a verifier that did not hunt the finding and tries to refute it.
- [briiirussell/cybersecurity-skills, diff review](https://github.com/briiirussell/cybersecurity-skills/blob/b19875422c1388db8c14d91ba7c1f8343e98c48b/skills/api-audit/references/diff-review.md) (MIT): the ways a diff introduces or exposes a flaw.

## Brief

You wrote none of these findings: try to refute each one. Open the cited code before weighing the claim, so you judge what the code does rather than what the finding says it does.

### Shared rules

Answer these for every finding, each from lines you read:

1. **Path.** Trace back from the flaw to where untrusted input enters, and quote the first call site on that path (`file:line` and the line). Where the cited code is itself the entry (a route registration, an exported function, a message handler), quote that.
2. **Ships.** The code is part of a real build or deployment: check build files, packaging, feature defaults, deployment configuration, and route mounting. It is left out only when a line shows it (a build exclusion, a flag no shipped configuration sets). A test-like name or folder alone shows nothing.
3. **Diff.** Compare with the merge base of the `Fixed point` your prompt names and the reviewed commit (`git merge-base`), even in a later round whose diff is narrower, and read the removed lines too. The flaw is `introduced` (the diff adds it), `exposed` (the diff makes an old flaw newly reachable or worse: a new caller carrying untrusted input, a newly mounted handler, a removed or weakened check, a flipped default), or `pre-existing` (the merge drops it).
4. **Controls.** Look for what stops it: validation, a type or range that cannot hold the bad value, a safe API at this very call, a guard, an escaping layer. A control counts when it runs on every path to the flaw, before the effect, fails closed, and is active in the shipped configuration (an assertion compiled out of release builds is none). A guarded sibling, or an assurance with no line ("it is behind auth", "a WAF would catch it"), is none.
5. **Reach and precondition.** Reach is `internal` only when the repository shows it (an internal listener, a loopback bind, a network policy), otherwise `external`. The precondition is what the attacker must already have or arrange beyond ordinary use of the interface, or `none`.

A hedged claim ("might", "if misconfigured", "depending on") rests on a fact: check it. Every bug class is judged on its path, denial of service, resource exhaustion, and missing rate limits included.

Then apply the `## Verify` section of the finder's worker file, which your prompt names. Its rules add to these.

### Verdicts

Give each finding exactly one, with evidence in this form:

- **true positive**: input reaches the flaw in shipped code and no control stops it. Evidence: `<introduced|exposed|pre-existing>, <external|internal>, precondition <none|what>, first call <file:line> "<line>"`. For a correct suggestion that adds defence where the code as it stands gives an attacker nothing, the evidence is `hardening` and what it would guard.
- **false positive**: name the protecting control at a `file:line` and why it holds on every path. The line may be a check or safe call, the line that fixes the value to a trusted source, the privilege check that already grants the effect claimed, the build or deployment line that leaves the code out, or the line the finding misread. A rejection always names such a line.
- **cannot verify**: the repository settles neither of the above. Name the one fact that would decide it. A control outside the repository (a gateway, proxy, identity provider, or deployed setting) lands here, as does a path whose first call site you cannot find or a claim only a run could settle.
