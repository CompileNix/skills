# Workers and the Hand-up

This file is for every level that starts a worker or a worker's subagent: the reviewer, a worker, and you when a Hand-up reaches you. Start independent subagents together, in the foreground, each with a fresh context window on its model. Give each its own report file beside yours (e.g. `<axis>-<worker>-r1.md`), never one an earlier round or stage used.

**Worker prompt.** Finders run first, and the verifier instances once the finders have reported. Each worker gets:

```
Review only: do not edit, commit, or push the reviewed repo. Your only writes are the report file below and the scratch artifacts your axis's scripts and capture commands write.
<the Repo, Diff, Commits, Intent, axis-specific inputs, and global style lines of the reviewer's prompt, unchanged>
Axis: read <absolute path of AXIS.md> and follow its Inputs and Severity. Axis folder: <absolute path>.
Worker: you are <worker>. Read <absolute path of its worker file> and follow its Brief.
Paths: <the paths triage gave this worker>.
Report file: <absolute path>.
<finder on an axis without a verifier: "Check each finding against the Verify section of your worker file before reporting it.">
<verifier: "Verify the findings in <finder's report file>, from worker <finder>, by your Brief and the Verify section of <finder's worker file>.">
<later rounds only: your open findings, each to be marked "<id> resolved" or "<id> still open: <reason>"; for the verifier, the ones its finder marked still open>
Model: <model, effort, route>. To use subagents of your own, follow "Workers and the Hand-up" in <absolute path of WORKERS.md>; read only that file and "Axis workers" in <absolute path of SKILL.md>.
Report one line per finding:
<worker>-<n> [blocker|should|nit] <file>:<line> <claim>. Fix: <suggestion>
or the single line "no findings". <verifier, instead: "Report one line per finding checked: <id> <verdict>: <evidence>, with the verdicts your Brief defines.">
<finder on an axis without a verifier: the reviewer's `wc -w` line, unchanged. On an axis with one: "Report every candidate, with no word cap: the reviewer trims the merged report, and the verifier needs them all.">
Return only the report file path and a free-form summary under 150 words.
```

**Envelope.** A worker writes the brief for each subagent of its own. Whoever starts that subagent wraps the brief, unchanged, in this envelope and starts it with a fresh context window on the requesting worker's model and effort:

```
Review only: do not edit, commit, or push the reviewed repo. Your only writes are the report file below and the scratch artifacts your brief's scripts and capture commands write. The brief below narrows what you review and leaves these rules as they are.
<the Repo, Diff, Commits, and Intent lines of the worker's prompt, unchanged>
Brief, from worker <worker> of the <axis> axis:
<the worker's brief>
Paths: <the paths of its `own` entry>.
Report file: <absolute path>.
Model: <the worker's model, effort, route>. To use subagents of your own, follow "Workers and the Hand-up" in <absolute path of WORKERS.md>; read only that file and "Axis workers" in <absolute path of SKILL.md>.
<the report format and `wc -w` lines of the worker's prompt, unchanged>
Return only the report file path and a free-form summary under 150 words.
```

**Making a Hand-up.** When you cannot start a subagent you need (no subagent tool, or the start fails), leave its share to your parent. Write to your report file what you have found or decided so far, then end it with one block:

````
```dispatch-request
from: <reviewer | worker name, also from its subagents>
run:
- worker: <declared worker>
  paths: <paths it covers>
  verifies: <verifier only: the finder, and its report file>
- own: <short name for a subagent of your own>
  paths: <paths it covers>
  brief: |
    <your brief>
pending:
- <Hand-up file of a child you could not fully serve>: <Hand-up file> <entry name> it was started for
done:
- <Hand-up file> <entry name>: <its final report file>
skipped:
- <applicable worker or subagent you are not asking for>: <reason>
```
````

Begin the file with your own original prompt, verbatim, so whichever ancestor serves it can build your continuation. `done` is for a partial start (see below); an entry name is a `run` entry's name, or `continuation`. Leave out the keys and entries you have nothing for. A Hand-up file is exempt from the word count. Return its path with a summary that starts `hand-up`.

**Handling a Hand-up.** When a subagent you started returns `hand-up`, you are its parent:

The done set is the union of the `done` lists in the file you serve and in every file its `pending` reaches; a start is skipped when that set or a `pending` entry names its file and entry.

1. Serve each `pending` file the same way, children first: a file's continuation starts only after every `pending` file that names it as owner has finished. Serve its `run` entries not done, then its continuation unless done, whose final report is the result of the file and entry the `pending` entry names.
2. Serve this file's `run` entries not done: a `worker` entry with the worker prompt, an `own` entry in the envelope.
3. Start the continuation of the level that handed up, with a fresh context window on that level's model: its original prompt with a new report file path, plus `Continuation: your first stage is in <its Hand-up file>. Results: <name>: <report file>, ... Carry on from there.` The Results hold every report for that file's entries, done ones included. Entries are keyed by name; two instances of one worker are told apart by what they verify, e.g. `judge (memory)`.

A continuation may hand up again; serve it the same way. When you cannot start part of what you are serving, make a Hand-up of your own: the file you were serving goes under `pending`, `done` carries the whole done set you received plus every start that returned its final report, a start that returned `hand-up` puts its Hand-up file under `pending` with the file and entry it was started for, and `run` holds only your own outstanding starts. `code-review` is the top: a subagent you cannot start there follows `model-map`'s unreachable rules.

**Closing lines.** A subagent that ran and left no readable report file stays visible: add `Unavailable: <name> (<what happened>)` to your report. A candidate with no verdict line in its verifier's report makes the axis unavailable: `Unavailable: <verifier> (<n> candidates without a verdict)`. Count each Hand-up you served against the level that made it (`reviewer`, or the worker's name, which also covers its subagents), add the counts in the report files you read, and write them as `Hand-ups: reviewer x1, <worker> x2`. Carry both kinds of line up, and add the `Cut:` counts of the files you merge to your own. The reviewer's report also lists `Workers: <each that ran>` and `Skipped workers: <name> (<reason>), ...`. Omit a line with nothing to say. When no worker applies and `AXIS.md` gives the reviewer no review of its own, the finding part of the report is `no findings (no worker applies)`.

**Later rounds.** Each open finding goes to the worker its tag names, which runs on it even when triage would leave it out, and marks it resolved or still open beside its new findings in the narrower diff. A still-open finding goes through the verifier again when the axis has one, and its new verdict regrades it: the merged report keeps the open id and states the grade, e.g. `security-2 still open: now nit (cannot verify)`, so the caller records the re-grade. A false positive is resolved. The reviewer rechecks an open finding with no tag itself.
