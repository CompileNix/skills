---
name: memory
runs-when: the diff touches C, C++, Objective-C, unsafe Rust, FFI, or cgo
---

# Memory

Can the change make a program read, write, free, or reinterpret memory it must not?

## Runs when

The diff adds, changes, or removes any of these:

- C, C++, or Objective-C code.
- Rust that holds `unsafe` or `extern`, or safe code that upholds an invariant some `unsafe` code relies on (a field, constructor, length, or capacity beside it). For a changed `.rs` file, read the file to tell.
- Go that imports `C` or `unsafe`.
- A foreign-function binding on either side (JNI, a Python or Node native extension, any declaration of or call into native code).
- A build define, feature, or flag that decides which of this code, or which of its checks, is compiled.

Cover those paths.

## Sources

- [cloudflare/security-audit-skill, memory safety and binary](https://github.com/cloudflare/security-audit-skill/blob/c1c8a8c1471069fb0e188eeaff69b8e8db6564a8/skills/security-audit/MEMORY-SAFETY-AND-BINARY.md) (MIT): the bounds, lifetime, concurrency, and foreign-interface classes, and the table of what each side of a boundary assumes.
- [alpha-omega-security/scrutineer, `audit-memory`](https://github.com/alpha-omega-security/scrutineer/blob/cd2fabfcbdbf4ab11b95d71f851cb24b7e168544/skills/audit-memory/SKILL.md) and its [references](https://github.com/alpha-omega-security/scrutineer/tree/cd2fabfcbdbf4ab11b95d71f851cb24b7e168544/skills/audit-memory/references) (MIT): wrappers read before primitives, and size and lifetime traced end to end.
- [google/rust-skills, `unsafe_rust_review`](https://github.com/google/rust-skills/blob/f42c0bc2d68fb3daecb16cbff8a658ffcf1001f4/unsafe_rust_review/SKILL.md) (Apache-2.0): each `unsafe` operation as an obligation to prove, and caller-supplied safe code as hostile.
- [gadievron/raptor, audit reviewer](https://github.com/gadievron/raptor/blob/31669dbac50ef6250e728679270323a482eb04a6/.claude/agents/audit-reviewer.md) and [ruling stage](https://github.com/gadievron/raptor/blob/31669dbac50ef6250e728679270323a482eb04a6/.claude/skills/exploitability-validation/stage-d-ruling.md) (MIT), method only: a suspicion stated as a testable claim, and a flaw told apart from the mitigations around it.

## Brief

Review each changed function with its callers. A changed helper, type, macro, or constant reaches every place that uses it, so follow it there, and compare sibling paths (error, cleanup, other architecture, compatibility): a guard on one protects only that one.

**Wrappers first.** Before judging a call, read the project's own allocator, resize, buffer, string, refcount, and cleanup wrappers it goes through. For each, learn what it does on failure, whether it checks overflow, whether it counts bytes or elements, whether it zeroes or terminates, and which pointers it leaves stale. A familiar name promises nothing.

**State each suspicion as a claim:** this input reaches this operation, and this check is missing. Then settle it by tracing one of two chains.

- **Size:** input value, every cast and calculation, the extent allocated, the extent accessed. Resolve width, signedness, and unit at each step, and try the worst value the code accepts: zero, the type's maximum, negative, exactly full. Look for wrap or truncation before the check, a negative or sentinel value turned into a huge size, bytes mixed with elements or code units, and no room left for the terminator, header, or alignment.
- **Lifetime:** allocation or borrow, every alias (callbacks, queues, timers, threads, iterators, foreign handles), the point that frees, resizes, moves, or tears down, then the later use or second free. Walk every early return, error, cancel, and close path.

Also in scope:

- Uninitialized or partly initialized bytes (padding and spare capacity included) that get returned, compared, serialized, or used in a decision.
- A tag, union discriminator, or downcast checked one way and read another.
- A format string, overlapping copy, unterminated string, or misread `snprintf` return that corrupts or discloses.
- Races on reference counts and shared state: non-atomic retain and release, a check made under a lock the use no longer holds, teardown against live work, and lock order that input can drive into deadlock.

**Foreign boundaries** (FFI, cgo): read both sides and note where they disagree on who allocates and frees and with which allocator, how long a pointer stays valid and who keeps it, length units, null and zero length, mutability, struct layout, packing, integer width and enum values per target, runtime objects that move or need pinning, and panics or exceptions unwinding across the boundary.

**Unsafe Rust:** for each `unsafe` block, `unsafe fn`, and `unsafe impl`, list what the operation's contract demands (validity, alignment, initialization, aliasing, one allocation, lifetime, exactly one owner), then find the code that guarantees each at that point. A `// SAFETY:` comment is a claim to check against the code. The abstraction is sound only if no safe caller can cause undefined behaviour through it, so try each safe surface (public fields, constructors, methods, trait impls) with hostile values, and assume a caller's closure or trait impl may lie, panic, or re-enter midway.

## Verify

For each finding from this worker:

- **Close the chain.** For a size flaw, write the accepted value, each operation on it in source types, the object's extent, and the offset and width accessed. For a lifetime flaw, write the line that invalidates, the alias that survives, the later use, and the call order that gets there. A link the repository cannot supply makes it `cannot verify`.
- **Read definitions.** Open every wrapper, macro, allocator, and container method on the chain, whatever its name or the finding says about it. Where the effect rests on a foreign function with neither source nor a documented contract to read, that makes it `cannot verify`, the contract being the deciding fact.
- **Match units and order.** A bounds check controls the flaw only in the same unit and type as the access, applied before the arithmetic can wrap, with room for terminator and header.
- **Source proof suffices.** The invalid access, free, or disclosure is the flaw: a complete chain is a true positive with no crash, sanitizer run, or exploit. Canaries, address randomization, and hardened allocators change what exploiting it takes, so they are not controls. Claim no stronger effect than the chain shows (a read is not a write, a clean abort is not corruption).
- **Race.** Name both accesses, what each holds, and the interleaving. An interleaving the source allows is a true positive with winning the race as its precondition; `cannot verify` only when the source cannot settle whether it is feasible.
- **Unsound safe Rust.** A safe surface that lets safe code cause undefined behaviour is a flaw, and that surface is the first call. Where no caller in the repository feeds it untrusted data, the precondition is a caller passing the breaking value. A missing safety argument over an operation every possible caller satisfies is `hardening`.
