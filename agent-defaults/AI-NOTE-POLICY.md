# AI note policy

The binding company disclosure standard for agent-written outgoing text:
mail, Teams posts and chats, calendar invitations, Jira descriptions and
comments, Confluence page version comments, task descriptions, and any
other text an agent publishes on a person's behalf.

## The note

Verbatim, 1:1, no variants and no extra headers:

- German: `Hinweis: Mit Hilfe von KI erstellt.`
- English: `Note: This content was created with the help of AI.`

## Rules

1. Every agent-written outgoing text ends with the note in the language of
   the text.
2. The note keeps the surface's existing rendering form (final paragraph or
   line, italic wiki line, own sentence); the policy fixes the string, not
   the markup.
3. The note discloses AI use and claims no review; unreviewed (unattended)
   texts carry the same note.
4. Internal labeling stays consistent with the standard even where no
   external duty applies.
5. Resubmitted or rewritten bodies replace the retired note instead of
   stacking notes. Retired: `Hinweis: KI-generiert und organisch geprüft.`
   and `Note: AI-generated and organically reviewed.`
6. This file is the source of truth: skills, docs, and CLIs reference it
   instead of restating the string.

## Provenance

- § 3.4 Organisationsrichtlinie KI (15.10.2024): AI-generated content must be
  labeled on external publication; § 2.1: company-wide, all employees.
- Firmen-Policy (18.11.2026): the verbatim standard above.
- Til-Lukas Hohmann, Teams 2026-12-10: answers to Kevin's three questions:
  binding per § 3.4; the same note for unreviewed texts; the English note
  follows English texts in full.
- Origin: Til's essay of 2026-12-10 07:37 UTC on the former formula
  "KI-generiert und organisch geprüft."

## Where it is implemented

- skills-personal-work repo: the microsoft-graph, jira, confluence-pages, and
  new-task skills (publishing CLIs, docs, glossaries, tests); the repo's root
  AGENTS.md links this file.
- Global agent instructions: the shared section "AI note policy" in
  ~/.config/agents/AGENTS.md, installed from the Git-managed Canonical
  copy `agent-defaults/AI-NOTE-POLICY.md` in the skills repo; the former
  Nextcloud canonical copy retires with the migration, leaving a
  retirement pointer at its old location. The sync-agent-notes skill
  reconciles the local file against the Canonical copy.
- The engineering repo's `pr` and `babysit-pr` skills: forge text carries
  the note (updating their wording to the current standard is the pending
  separate change); their git commits follow the shared "AI attribution"
  section in ~/.config/agents/AGENTS.md (changed 2026-12-14).
