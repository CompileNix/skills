---
name: api-sinks
runs-when: the diff touches a REST, GraphQL, RPC or webhook handler with its guards and schemas, or how a service's data reaches a query, command, parser, file, outbound call or response, or its limits and debug settings
---

# API sinks

Where does data an outsider controls go, and what stops it from steering the call?

## Runs when

The diff adds, changes or removes one of these:

- **An entry point:** route registration, controller, view, resolver or schema, RPC service method, server action, WebSocket or webhook handler, a queue consumer fed from outside, and their auth middleware, guards, request schemas and serializers.
- **Data access:** raw SQL or an ORM escape hatch, filters built from request objects, search or directory queries.
- **An interpreter:** shell or process launch, `eval`, templates built from strings, deserializers, XML parsers, recursive object merges.
- **Files and the network:** paths, uploads or downloads named at run time, outbound HTTP with a computed URL, handling of another service's responses or callbacks.
- **Output and limits:** response serialization, error handlers, debug and introspection switches, body, page, batch, depth, timeout and rate limits.

A removed or loosened allowlist, validator, safe wrapper or limit counts, and covers each of its callers. A call whose every argument is a literal is no signal. Cover the matching paths. Leave out tests, fixtures, generated, vendored and docs files that no deployed build loads.

## Sources

- [getsentry/warden-skills, `wrdn-data-exfil`](https://github.com/getsentry/warden-skills/blob/daf01f970a28450627a8d2d61d9915a742a735e2/skills/wrdn-data-exfil/SKILL.md) and [`wrdn-code-execution`](https://github.com/getsentry/warden-skills/blob/daf01f970a28450627a8d2d61d9915a742a735e2/skills/wrdn-code-execution/SKILL.md) (MIT): sink shapes and safe forms. "The sink tells you what could happen. The source tells you whether it will."
- [vercel-labs/deepsec, framework highlights](https://github.com/vercel-labs/deepsec/blob/631c499e3a5ee0c520d4f68a7f9fe40f66d9b75d/packages/processor/src/prompt/highlights.ts) and [route matchers](https://github.com/vercel-labs/deepsec/tree/631c499e3a5ee0c520d4f68a7f9fe40f66d9b75d/packages/scanner/src/matchers) (Apache-2.0): where entry points and raw query calls appear per framework.
- [alpha-omega-security/scrutineer, `audit-web` threat model](https://github.com/alpha-omega-security/scrutineer/blob/cd2fabfcbdbf4ab11b95d71f851cb24b7e168544/skills/audit-web/references/threat-model.md), [`audit-exfil`](https://github.com/alpha-omega-security/scrutineer/blob/cd2fabfcbdbf4ab11b95d71f851cb24b7e168544/skills/audit-exfil/SKILL.md) and [`audit-injection`](https://github.com/alpha-omega-security/scrutineer/blob/cd2fabfcbdbf4ab11b95d71f851cb24b7e168544/skills/audit-injection/SKILL.md) (MIT): request forgery and disclosure, upload handling, checking the installed version before relying on a default.
- [openai/skills, `security-best-practices`](https://github.com/openai/skills/tree/49f948faa9258a0c61caceaf225e179651397431/skills/.curated/security-best-practices) (Apache-2.0): body limits, timeouts, debug exposure and proxy trust per stack.
- [ghostsecurity/skills, `scan-code` criteria](https://github.com/ghostsecurity/skills/blob/25fdf068760723b85b40e0224a3b8533e4aab31f/plugins/ghost/skills/scan-code/criteria/backend.yaml) (Apache-2.0): conditions for rate limit, over-exposure and request forgery findings.
- [briiirussell/cybersecurity-skills, verification](https://github.com/briiirussell/cybersecurity-skills/blob/b19875422c1388db8c14d91ba7c1f8343e98c48b/skills/api-audit/references/verification.md) (MIT): unsafe shipped defaults, no class excluded outright.
- [anthropics/defending-code-reference-harness, triage exclusions](https://github.com/anthropics/defending-code-reference-harness/blob/d3bea6b5793b5f3d59a75ebe69a58efa88383145/.claude/skills/triage/SKILL.md) (Apache-2.0): path-only request forgery, client-side code, auto-escaping templates.
- [cloudflare/security-audit-skill, web auth](https://github.com/cloudflare/security-audit-skill/blob/c1c8a8c1471069fb0e188eeaff69b8e8db6564a8/skills/security-audit/WEB-PROTOCOL-AND-AUTH.md) (MIT): what makes a missing limit more than advice.

## Brief

Start at each sink the diff touches or newly feeds, and trace its arguments back to a request, message, stored value another user wrote, or third-party response. Read the validator, wrapper and caller in between.

Look for:

- **Injection.** Outside data in raw SQL or an ORM escape hatch (`.raw`, `.extra`, `literal`, `text()`, `$queryRawUnsafe`, `FromSqlRaw`, `find_by_sql`), a NoSQL filter taken as an object from the request, a shell command, code evaluation, template source, LDAP or XPath. Column names and sort order bound with no allowlist.
- **Server-side request forgery.** An outside URL, host or scheme in an outbound call, including registered callbacks, image and link previews and import-from-URL. Substring or suffix host checks, redirects followed without rechecking each hop, no block on private, loopback, link-local and metadata addresses after DNS resolution.
- **Deserialization and XML.** A native or polymorphic deserializer on bodies, headers, cookies or messages. An XML parser that resolves entities. A recursive merge of a request object into a plain object.
- **Files.** Outside names in a read, write, include, static root or storage key. A join that an absolute path escapes, a prefix check without the separator. Uploads stored or served under the caller's name and content type.
- **Over-exposure and debug.** Whole rows or entities returned with no response model or field selection, carrying what no consumer of that response should get. Stack traces, query errors or internal messages in responses. Debug mode, profilers, management endpoints, introspection or API docs switched on in what ships.
- **Resource limits.** Unbounded body, upload, page, batch or upstream read; GraphQL depth, aliases or batching on costly resolvers; missing timeouts; costly or paid calls, and guessable secrets (password, one-time code, reset token), with no limit per caller. Rate limiting is in scope here, judged by its cost like any other flaw.
- **Third-party APIs.** A response, callback or redirect from another service trusted as if it were your own data: fed to any sink above, believed for a security decision, or fetched over unverified transport.

Byte-level decoding, protocol framing, archive extraction and decompression belong to the `input` worker. One root cause, one finding: an injection or other sink reached through a resolver or RPC field is yours, and `api-authz` files only a separate authorization or trust break on that path. Who may reach an object or see a field is `api-authz`'s question. In each claim name the source, the sink and what the attacker gets.

## Verify

1. **Quote the entry and the source.** The first line quoted is the handler or consumer line where the outside value enters, then each hop to the sink. A sink whose values all come from a trusted source is a false positive, naming the line that fixes them; a source you cannot trace gives cannot verify.
2. **What counts as a source.** Constants, settings, environment variables, command-line flags and operator-written configuration are trusted. Values other users stored, third-party responses and webhook payloads are not.
3. **A safe form at this very call.** Reject on the parameterized or inert form as written here: bound parameters or ORM filter methods, a tagged-template `$queryRaw`, `FromSqlInterpolated`, an argument list with no shell, a literal template name, a safe loader (`yaml.safe_load`, `ast.literal_eval`). "The ORM escapes it" with no line rejects nothing. Identifiers need an allowlist map, and an argument list still lets a leading `-` become an option.
4. **Request forgery** needs control of host, scheme, port or a redirect target; path alone is not enough. The control is an exact-host allowlist, or for open destinations a private-address block applied after resolution to the address actually connected to, in both cases with redirects off or rechecked per hop. Substring, prefix and suffix checks are none. A documented "fetch any URL" feature does not excuse a bypass of its own filter.
5. **Defaults come from the installed version.** Where the verdict rests on a library default (entity resolution, redirect following, a loader's safety), read the version from the lockfile. With none, cannot verify, naming the version.
6. **Internal data.** Deserializing what only the application writes (its cache, its worker queue) is safe unless a request can write that store.
7. **Over-exposure** needs a sensitive or unintended field reaching a caller of lower trust. An admin operation returning full objects by design is none. Verbose errors and debug switches count when shipped configuration turns them on, and a debug-on or secret fallback default in code ships.
8. **Resource limits** need a cost one caller can amplify (size, page, nesting, fan-out, paid calls) or a secret they can guess by repetition, with no limit in the code or in repository configuration. A bare "add rate limiting" on ordinary single-record work is hardening. Where the repository points to a gateway that may hold the limit and its rules live elsewhere, the verdict is cannot verify.
9. **Browser output.** Client-side code is no server sink. Cross-site scripting counts here only where server code sends outside text as HTML: an unescaped HTML response, or a bypass of template auto-escaping.
