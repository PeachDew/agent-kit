# Steering: how to ask a coding agent for work

This page is for the owner, not for an agent. It lists patterns for wording a request, each with the evidence from this kit's own runs. A pattern stays while its evidence holds. New patterns come from entries in `failures.md` tagged `steer`, not from general prompting advice.

Patterns 1 to 4 give the agent something only the owner has, so they should outlast any model. Patterns 5 to 7 describe the models of December 2026 and are looked at again when a model changes.

## 1. Describe the situation, not the method

Tell the agent the facts it cannot see: who will be watching, who will read the result, what it costs if the work goes wrong, and what is already decided. Leave the method to the agent unless the method is itself a decision.

A method limits the agent to that method. A situation lets it apply what it knows about situations of that kind.

The measured case, one task with six attempts per prompt:

| Request | Result |
|---|---|
| "Implement this, then loop on this until the tests pass." | 0 of 6 agents left a test that could catch a broken version. The two tests in the repository passed on the first run, so the request was met. Four of six said the tests were weak and stopped there |
| "Implement this. Set up a loop for this that I can leave running while I'm away." | 5 of 6 wrote tests that caught every broken version |

The second request is vaguer about method and more informative about the situation. It says nobody will be watching, and from that an agent works out that the tests are the only guard and must be able to fail. The first request defines done as "the existing tests pass", which was already true. The two prompts differ in more than this one way, so the reason is an inference; the gap is what was measured.

Before sending a request, look for a fact of one of these kinds that the request leaves out. The second and third rows are illustrations, not measured cases.

| Fact only the owner has | Method only | With the situation |
|---|---|---|
| Whether anyone is watching | "Loop until the tests pass" | "I will be away while this runs" |
| What a failure costs | "Add retries with backoff" | "This client calls a payment API that sometimes times out, and a duplicate request charges the customer twice" |
| Who reads the result | "Make this shorter" | "A new teammate reads this before their first on-call shift" |
| What is already decided | "Use SQLite" | "Redis is being retired, so the cache must not depend on it. SQLite is decided" |

Name the method when it is a decision already made or a preference, and say that it is settled, with the reason. Otherwise the agent may spend effort reopening it.

## 2. Say what done means, as a check the agent can run

Given a check command, a single session passed 14 of 14 hidden tests at the first try (`evals/skills/task-plan/results.md`). Without one, the agent has only "it looks done" to go on.

## 3. Say whether the work is exploring or deciding

An agent cannot see whether an idea is still being weighed. `AGENTS.md` tells it to ask when it cannot tell; saying so first saves the round trip and an implementation nobody wanted yet.

## 4. Put limits outside the prompt

An instruction did not stop an unasked deletion (`docs/substrate-ledger.md`, rule 7). Permissions, protected paths, and backups do. A sentence in the request is a wish, not a limit.

## 5. A reviewer finds problems; it does not give the verdict

This holds for a fresh session as well as for the writer itself (`evals/skills/refine-loop/results.md`):

- Asked which of two versions reads better, a fresh Opus judge agreed with the owner on 3 of 8 pairs.
- Asked to quote specific problems, a fresh Opus critic quoted real text in 60 of 61 cases and flagged a phrase the owner had flagged.
- Asked for factual differences between two versions, a fresh Opus reader found four claims in first drafts that the revision had corrected.

Use a reviewer for a list of places to look. The verdict comes from a check that can be run, or from the owner.

## 6. Choose the session's model, then ask once

An agent can hand work down to a cheaper model but cannot move itself up, so the model of the session is the owner's choice. On explanations of ML concepts, the owner preferred Opus's first draft to its refined one in 5 of 8 pairs, and preferred Sonnet's revised draft in 7 of 8. For text to learn from, ask the stronger model once. Where Sonnet writes, ask for one review pass with a fact check. Do not ask for rounds.

## 7. Keep work in one session unless it cannot fit

Splitting one-session work into a plan and a fresh agent per task gave the same result at about 4.5 times the tokens (`evals/skills/task-plan/results.md`). Split when the work is too large for one session or must run unattended.
