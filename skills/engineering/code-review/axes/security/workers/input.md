---
name: input
runs-when: the diff touches a parser, decoder, deserializer, or protocol framing that handles input from outside
---

# Input

Can crafted input make the code that decodes it spend without bound, write where it must not, mean two things, or fail in a way others feel?

## Runs when

The diff adds, changes, or removes any of these, for bytes or messages whose sender the program does not control (an upload, a download, a mailed or opened file, a published package, a network or queue peer):

- A parser, decoder, deserializer, converter, or validator of a binary or text format: archives, compression, images, media, documents, fonts, markup, serialization, configuration.
- Protocol framing, or the state machine that peer messages drive.
- A call into a library that does one of these on such input, or that call's options.
- A limit on such work: size, count, depth, ratio, time, or concurrency.

A handler that only reads fields its framework already decoded does not apply it, and neither does parsing the project's own bundled files. Cover the matching paths.

## Sources

- [alpha-omega-security/scrutineer, `audit-file-parser`](https://github.com/alpha-omega-security/scrutineer/blob/cd2fabfcbdbf4ab11b95d71f851cb24b7e168544/skills/audit-file-parser/SKILL.md), its [threat model](https://github.com/alpha-omega-security/scrutineer/blob/cd2fabfcbdbf4ab11b95d71f851cb24b7e168544/skills/audit-file-parser/references/threat-model.md), and [parser boundaries](https://github.com/alpha-omega-security/scrutineer/blob/cd2fabfcbdbf4ab11b95d71f851cb24b7e168544/skills/audit-memory/references/parsers-boundaries.md) (MIT): amplification, length handling, extraction, differential parsing, external references, failure handling, and state carried across chunks.
- [cloudflare/security-audit-skill, protocols and messaging](https://github.com/cloudflare/security-audit-skill/blob/c1c8a8c1471069fb0e188eeaff69b8e8db6564a8/skills/security-audit/PROTOCOLS-RPC-AND-MESSAGING.md) (MIT): disagreement over framing, fields, variants, and envelope against body.
- [cloudflare/security-audit-skill, resource exhaustion](https://github.com/cloudflare/security-audit-skill/blob/c1c8a8c1471069fb0e188eeaff69b8e8db6564a8/skills/security-audit/RESOURCE-EXHAUSTION-AND-AVAILABILITY.md) (MIT): the path from input to cost, limits per item and in total, and what a failure takes down.

## Brief

Memory corruption inside a parser is the `memory` worker's. Yours are the effects that need no bad memory access: cost, writes outside their place, wrong meaning, and failure. Report arithmetic on an input value when it leads to one of those.

For each entry point the diff touches, follow the sender's bytes to every effect, through nested decoders for embedded content and through work that merely opening, listing, or previewing starts. Note each guard on the way and what it actually bounds.

**Lengths, offsets, counts.** Follow each one read from the input to the allocation, loop bound, slice, or seek it controls. Check it against the bytes actually present, each nested length against its container, the combined arithmetic (width times height times element size) before the check, a signed value that can go negative, an offset that can point back and loop, and an allocation made from a header before its data arrives.

**Amplification and exhaustion.** Look for cost set by the input's content more than its size: decompression with no bound on output, entity or reference expansion, repeated structures that multiply, recursion with no depth limit, quadratic lookups over sender-sized collections, and backtracking regular expressions. Look for what accumulates: chunks carried between reads, where a per-chunk check bounds nothing; very many small valid items under a per-item cap; handles and temporary files kept after a truncated or cancelled parse; work still running after the requester has gone; expensive decoding done before authentication.

**Archives and paths.** Follow each entry name to the path written: `..`, absolute names, drive prefixes, mixed separators, a symbolic or hard link followed by a write through it, overwrites and duplicate entries, restored permission or ownership bits, and temporary files with guessable names in shared directories.

**Two readings.** Find a security decision taken on one reading of the bytes and an action taken on another: validator and consumer using different parsers, a duplicate key where one takes the first and the other the last, type from the extension here and from magic bytes there, lenient decoding after a strict check, unknown variants or missing fields falling to a permissive default, routing metadata naming one subject and the body another.

**References and state.** Note what the input can make the decoder fetch or construct (an external entity, include, URL, or type name) and whether that is on by default. In a protocol, find a message accepted in a state that should refuse it, such as before authentication or size negotiation.

**Failure.** Give the decoder truncated and inconsistent input: a panic, abort, uncaught exception, or endless loop in a shared process; a partial result returned as complete; a failed validation treated as success; one bad record retried forever at the head of a shared queue.

## Verify

For each finding from this worker:

- **Name the input.** State the property that triggers it (a field and value, a depth, an expansion ratio, a sequence of messages) and show that every earlier check accepts it.
- **Read the library.** A claim about a parser library's default or limit needs its source or documentation at the version the project uses, as found in the repository or its installed dependencies. Memory of the library is not evidence: without that text, the claim is `cannot verify`.
- **Weigh cost against input.** For exhaustion, set what the sender must send, under every cap in front of the code, against the work or memory it causes and who else loses by it. A cap on the compressed or encoded form leaves the expanded form open, and a per-item cap leaves the total open. A cost that stays proportional and capped is a false positive, naming the cap.
- **See what fails.** For a crash or abort, find what it takes down. A handler that confines it to the sender's own request, with shared state left whole, is the control. A supervisor restarting the process is not.
- **Cite both readers.** A two-readings finding needs both lines, one input they read differently, the decision, and the action. Either side rejecting that input refutes it.
- **Resolved paths.** A check on an entry's name string does not control a link: the control resolves the final path and confines it before writing.
- **Whose risk.** A crash or high cost in a one-shot command-line run on a file its user chose, or under a limit the library documents as the caller's to set, is `hardening`, unless the project claims to be safe on untrusted input. A write outside the destination keeps its full grade there.
