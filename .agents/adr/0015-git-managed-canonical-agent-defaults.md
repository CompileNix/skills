# Git-managed canonical agent defaults

The dedicated `agent-defaults/` area of this repo owns the **Canonical copy** of **Agent defaults**: the shared instructions, the setup guide, the AI-note policy, the attribution wrapper, and the reusable hooks, kept distinct from this repo's development instructions and its repo-local hooks. The AI-disclosure guidance is reusable public defaults, not company policy: the exact English and German note strings remain, and an applicable project or organization requirement may differ. Hook activation is explicit per-repo installation only: hooks go into the repositories a maintainer selects, chaining any existing executable hooks with recursion protection and failure propagation, and no user-global hook or Git configuration change is ever made. Installed defaults are copies from accepted revisions rather than links into a live checkout.

The migration and retirement subcommand and its machinery are obsolete and removed. Ordinary installation, explicit per-repository hook adoption, and general existing-machine setup guidance remain. Publication follows the same explicit-approval direction: preparation never publishes, and each destination and exact revision set leaves the machine only through its own approval gate, as recorded in docs/specs/2026-12-17-public-agent-defaults-and-publication-gate.md.

## Considered Options

- **A separate sync tree stays canonical.** Dropped: its copies diverge without history or review, and updates cannot be traced.
- **User-global hook installation.** Dropped: the user explicitly prohibited user-global hook or Git configuration changes, so only explicitly selected repositories get hooks.
- **Symlink the installed defaults to the live checkout.** Dropped: switching the canonical checkout's branch would silently alter the installed hooks and the wrapper.

## Consequences

This supersedes in part [ADR 0003](./0003-personal-repo-with-no-install-path.md): the no-supported-install-path stance ends for the newly supported agent-defaults setup described here. The rest of ADR 0003 stands: the repo remains a personal fork, readable in public, taking no outside contributions, shipping no plugin, with no release or versioning flow, and this ADR implies none of those.
