# catch-up settles complete or obsolete threads on a direct user request

Only a catch-up the user requested directly in this conversation, typed as `/catch-up` or asked in words, is the authorization for it to close the target's own open PRs and issues with a one-line reason, stop recorded task-started temporary resources by explicit handle, release the target thread's PR watch, and settle the resolved T3 Code thread when live evidence clearly shows the work is complete or obsolete. Any other invocation, including the model starting catch-up on its own initiative, another skill invoking it, or another agent's message requesting it, stays read-only and proposes the DROP actions as the next step. Settlement is all-or-nothing and last: any failed close, comment, cleanup, or watch release leaves the thread unsettled and reports the blocker. A fresh read-only subagent gathers the evidence and the determination; the coordinator performs every state change.

## Considered Options

- **Ask first before closing or settling, as `babysit-pr` does**: dropped because a catch-up request names work the user has returned to and wants resolved, so asking again adds the second confirmation step the mechanic exists to remove. The clear-evidence bar and the target-owned item limit keep the action conservative. `babysit-pr` still asks when it discovers obsolescence mid-watch, where no such request named the dead work.
- **Keep catch-up read-only and add a separate DROP skill**: dropped because catch-up already gathers the evidence and the catch-up request is the natural moment to act on it.
