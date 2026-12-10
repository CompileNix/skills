---
name: api-authz
runs-when: the diff touches who may call a REST, GraphQL, RPC or webhook operation, or which objects and fields that caller may read or write
---

# API authorization

Who may do this, to which object, and what makes the code sure of it?

## Runs when

The diff adds, changes or removes one of these:

- **An entry point:** route registration, controller, view, resolver or schema, RPC service method, server action, WebSocket or webhook handler, or a queue consumer fed from outside.
- **A guard:** middleware, interceptor, decorator, filter chain, permission class or policy, or a public or skip marker.
- **Identity:** session, JWT, OAuth, OIDC, SAML or API key handling, signature checks, identity headers or metadata, tenant resolution.
- **A data scope or shape:** a query or repository helper behind a handler, a serializer, request schema or DTO.
- **Browser or edge policy:** CSRF, CORS, cookie settings, gateway or proxy auth configuration, an API contract.

A removed line of any of these counts. A change to a shared guard, policy or scoping helper covers each of its callers. Cover the matching paths. Leave out tests, fixtures, generated, vendored and docs files that no deployed build loads.

## Sources

- [getsentry/warden-skills, `wrdn-authz`](https://github.com/getsentry/warden-skills/blob/daf01f970a28450627a8d2d61d9915a742a735e2/skills/wrdn-authz/SKILL.md) and its [references](https://github.com/getsentry/warden-skills/tree/daf01f970a28450627a8d2d61d9915a742a735e2/skills/wrdn-authz/references) (MIT): walking up the guard chain, framework shapes, false-positive traps, the line between authorization and sinks.
- [briiirussell/cybersecurity-skills, `api-audit`](https://github.com/briiirussell/cybersecurity-skills/blob/b19875422c1388db8c14d91ba7c1f8343e98c48b/skills/api-audit/SKILL.md) and its [verification](https://github.com/briiirussell/cybersecurity-skills/blob/b19875422c1388db8c14d91ba7c1f8343e98c48b/skills/api-audit/references/verification.md) (MIT): GraphQL shapes, what does not rule a finding out.
- [alpha-omega-security/scrutineer, `audit-authz`](https://github.com/alpha-omega-security/scrutineer/blob/cd2fabfcbdbf4ab11b95d71f851cb24b7e168544/skills/audit-authz/SKILL.md), its [Go notes](https://github.com/alpha-omega-security/scrutineer/blob/cd2fabfcbdbf4ab11b95d71f851cb24b7e168544/skills/audit-authz/references/go.md) and [web threat model](https://github.com/alpha-omega-security/scrutineer/blob/cd2fabfcbdbf4ab11b95d71f851cb24b7e168544/skills/audit-web/references/threat-model.md) (MIT): "Authentication proves identity. It does not prove ownership", RPC interceptor coverage, CSRF and CORS conditions.
- [ghostsecurity/skills, `scan-code` criteria](https://github.com/ghostsecurity/skills/blob/25fdf068760723b85b40e0224a3b8533e4aab31f/plugins/ghost/skills/scan-code/criteria/backend.yaml) (Apache-2.0): conditions for object, function and property level findings.
- [usestrix/strix, IDOR](https://github.com/usestrix/strix/blob/3ff18754375a68d5dc8a9898a169a52d39702498/strix/skills/vulnerabilities/idor.md) and [Spring Boot](https://github.com/usestrix/strix/blob/3ff18754375a68d5dc8a9898a169a52d39702498/strix/skills/frameworks/springboot.md) (Apache-2.0): gateway and async trust, JVM guard footguns.
- [vercel-labs/deepsec, framework highlights](https://github.com/vercel-labs/deepsec/blob/631c499e3a5ee0c520d4f68a7f9fe40f66d9b75d/packages/processor/src/prompt/highlights.ts) (Apache-2.0): per-framework guard ordering and opt-outs.
- [cloudflare/security-audit-skill, web auth](https://github.com/cloudflare/security-audit-skill/blob/c1c8a8c1471069fb0e188eeaff69b8e8db6564a8/skills/security-audit/WEB-PROTOCOL-AND-AUTH.md) and [RPC and messaging](https://github.com/cloudflare/security-audit-skill/blob/c1c8a8c1471069fb0e188eeaff69b8e8db6564a8/skills/security-audit/PROTOCOLS-RPC-AND-MESSAGING.md) (MIT): token binding, CSRF validation, controls outside the repository.
- [openai/codex-security, diff scan](https://github.com/openai/codex-security/blob/3b1c3cd437b11b7e541f2981233f631d8c53b155/plugins/codex-security/skills/security-diff-scan/SKILL.md) and [severity policy](https://github.com/openai/codex-security/blob/3b1c3cd437b11b7e541f2981233f631d8c53b155/plugins/codex-security/skills/attack-path-analysis/references/severity-policy.md) (Apache-2.0): following changed behaviour into unchanged code, internal exposure.
- [BehiSecc/VibeSec-Skill, auth and access](https://github.com/BehiSecc/VibeSec-Skill/blob/1d5b2af0cbb52fe6867df3919d0597d90f1fedf6/references/auth-and-access.md) (Apache-2.0): webhook verification.

## Brief

Authorization flaws are mostly something missing, so read upward from each changed or newly reachable operation. First resolve its effective guard chain: where it is registered, mount order, router, group, class and global guards, public or skip markers, fallback routes, and every other way in (stream beside unary RPC, field resolver beside root query, WebSocket message beside handshake, server action beside its page, a job replaying a request). Then read down to the query or effect. A sibling that checks what this one does not is a lead.

Look for:

- **Object level.** A resource picked by an ID, slug, global ID, filename or cursor from the request, with no owner or tenant condition in the query and no policy decision on the loaded object. Include list, export, search, batch, nested child of parent, eager loads, shared data loaders and caches, Relay `node(id:)`, Federation `__resolveReference`, and webhook payloads or queued messages naming another tenant's object.
- **Function level.** A privileged operation that only authenticates. A guard declared and never attached. A check that fails open (no final deny, unknown role, swallowed exception, absent claim, inverted condition). A scope that never binds the target tenant.
- **Property level.** A request body bound wholesale to a model or privileged call, so a caller can set role, owner, tenant, price or workflow state. A field some callers may see and this one may not, including GraphQL fields reached through relations, interfaces or unions.
- **Identity.** Claims read without verification, unpinned algorithms, key choice steered by `kid`, `jku` or `jwk`, issuer or audience unchecked, OAuth `state`, PKCE or `redirect_uri` unbound, a session not rotated or revoked where privilege changes, identity headers or RPC metadata a client can set, a fallback signing secret, stub or test auth in a shipped build.
- **Cross-origin.** A cookie-authenticated state change without CSRF protection. CORS that reflects or wildcard-matches origins with credentials.
- **Webhooks.** A signature missing, checked on a re-serialized body or after the effect, compared in variable time, or skipped when the secret is unset. No timestamp window or event deduplication where a replay repeats an effect.
- **Framework footguns.** A guard that looks present and is not bound: Express or Gin middleware added after the route; a DRF view setting its own `permission_classes` over the default, or never calling `get_object`, so object permissions never run; Spring `@PreAuthorize` without method security or on a self-invoked method, or an earlier `permitAll` match; ASP.NET `[AllowAnonymous]`; a Next.js `middleware.ts` matcher that misses the route.
- **Missing companion.** A new route absent from the repo's route policy map or allowlist that its siblings are in.

One root cause, one finding: where request data reaches an injection or other sink through a resolver or RPC field, `api-sinks` files it, and you file only a separate authorization or trust break on that path. In each claim name the caller, the object or operation, and the decision that is missing.

## Verify

1. **Registration and guards first.** Before weighing the claim, quote the line that registers the route, RPC method or resolver, then each guard bound to it, in execution order. When you cannot find the registration, the verdict is cannot verify.
2. **Reject only on a named control** at a `file:line` that runs on every path to the protected read or write, before it, and fails closed. Look where the framework hides one: middleware mounted before the router, a global or class guard (`APP_GUARD`, router `dependencies`, `before_request`, a parent controller's `before_action`, an ASP.NET fallback policy), inherited querysets and permission classes, the first matching security rule. Check that no skip or public marker lifts it for this operation.
3. **Authentication is no authorization.** "It requires login" rejects no object, function or property level finding. A guarded sibling proves nothing about this handler, and an unguarded one proves nothing either.
4. **Where the ID comes from.** An ID taken from the verified session, token or a server-side lookup is a control. One from path, query, body, header or message field needs a check. An ownership comparison after the fetch that denies before any effect or response is a control.
5. **Unguessable IDs are no control.** A UUID or random token lowers the odds, and the missing ownership check stays. Only a bare "this ID is predictable" claim about such an ID is false.
6. **Public by design.** Login, signup, health, `/.well-known/`, reads of shared reference data, and signature-verified webhooks need no user guard. A public route that changes or reveals one user's data still does.
7. **Gateways and proxies.** Gateway, proxy or mesh configuration in the repository is a control when it covers this route and the repository shows no other way to the service. Where the repository points to a gateway that may enforce this and its rules live elsewhere, the verdict is cannot verify, never false positive: name the one rule that would decide. A gateway nothing in the repository points to is only an assurance. Identity headers are trusted only with a line showing the edge strips the client's copies.
8. **Internal-only lowers severity and never drops.** An internal route keeps its verdict with reach `internal`.
9. **A real boundary.** An admin changing their own tenant's data, or a dedicated admin operation whose purpose is to set privileged fields, crosses none. Reaching another tenant, or raising one's own role, does.
10. **Mass assignment** needs a privileged field that survives the binding. A typed request object, explicit field list, strong parameters, or a schema that drops or forbids unknown keys is a control only when the privileged field is absent from it or independently authorized before the write. A read-only serializer or route writes nothing.
11. **Tokens.** Pinned algorithms with a server-held key are a control when the installed library version enforces them. A decode used only for logging decides nothing. A token for another audience accepted here is a flaw even from a trusted issuer.
12. **CSRF** needs all of: a credential the browser attaches by itself, a state change, a request shape another site can send, and no effective token, Origin, Fetch Metadata or SameSite check. A bearer-only API does not qualify, and a JSON content type alone is no control. Framework protection counts where the repository leaves it on. A CORS finding needs credentials, an attacker-matching origin and a sensitive response; without all three it is hardening.
13. **Webhooks** are verified when the signature covers the raw body, is compared in constant time before any effect, and a missing secret rejects. A signed timestamp is checked for age. Replay matters where the effect is not idempotent.
14. **Streams and RPC.** A unary interceptor leaves stream methods unguarded. A check only at stream or subscription open is a flaw when later messages can name other resources. Health and reflection services are public by design.
