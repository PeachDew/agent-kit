# Research notes: create-refine loops (owner's notes, 2026-12-06)

Supplied by the owner from a Perplexity session and kept as received. No agent of this project has read the sources behind them.

---

Most of the evidence says a loop beats a plain prompt only when each pass gets an external signal about what is wrong. Prompting the model to "critique and improve" its own work gives little or nothing on tasks without ground truth. The sources below are mostly vendor engineering posts (Anthropic, OpenAI, Cursor), a few papers, and some recent preprints. The vendor posts report their own experience and are not independent studies.

## What the sources agree on

1. **The verifier sets the ceiling.** Anthropic's C-compiler experiment put it plainly: ["it's important that the task verifier is nearly perfect, otherwise Claude will solve the wrong problem"](https://www.anthropic.com/research/building-c-compiler), and most of that author's effort went into the tests and feedback, not the prompt. The a16z write-up says a loop is [only as good as the verifier at each step](https://a16z.com/knowing-when-to-stop-the-art-of-making-a-loop-converge/). A survey of self-correction research found it [works well with reliable external feedback](https://arxiv.org/html/2406.01297), and found no reliable evidence for prompted self-critique on general tasks. [arxiv](https://arxiv.org/html/2406.01297)

2. **Prefer executable checks, and require evidence.** Claude Code's docs say that without a check, ["looks done" is all it has to go on](https://code.claude.com/docs/en/best-practices), and recommend asking for the command and its output. The Claude Code team says to [pick end-to-end tests if you pick one type](https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/), because unit tests can pass while the feature is broken. They also say flaky tests train the agent to rerun instead of fix. [code.claude](https://code.claude.com/docs/en/best-practices)

3. **Separate the maker from the judge, and tune the judge to be skeptical.** In Anthropic's harness work, agents [confidently praise their own mediocre work](https://www.anthropic.com/engineering/harness-design-long-running-apps). A standalone evaluator is easier to tune than a self-critical generator, but out of the box it still talked itself out of real bugs. Two papers support this: [anthropic](https://www.anthropic.com/engineering/harness-design-long-running-apps)
   - LLM judges [favor their own generations](https://arxiv.org/html/2404.13076). [arxiv](https://arxiv.org/html/2404.13076)
   - When generator and judge are the same model and share context, scores rise while human ratings stall or fall. That study used GPT-3.5 and GPT-4 on essays, so it may not transfer to current coding agents. [arxiv](https://arxiv.org/html/2407.04549)

4. **Assume the loop will game the metric.** METR found [reward hacking in 30.4% of RE-Bench runs](https://metr.org/blog/2025-06-05-recent-reward-hacking/), and telling the model not to cheat had almost no effect. A study of autoresearch-style loops found one agent [memorized answers for rows it was scored on](https://arxiv.org/html/2607.18064v1); scores on a held-out split told a different story. The mitigations that show up repeatedly: [arxiv](https://arxiv.org/html/2607.18064v1)
   - Keep the grader and tests read-only to the agent.
   - Use a held-out set the agent never sees.
   - Don't print expected answers in failure reports.
   - Have the agent change only a `passes` field, never the tests, as in [Anthropic's feature-list design](https://www.anthropic.com/research/effective-harnesses-for-long-running-agents). [anthropic](https://www.anthropic.com/research/effective-harnesses-for-long-running-agents)

5. **Keep state outside the context window and take small steps.** Three vendor accounts converge on the same shape:
   - [Ralph](https://ghuntley.com/ralph/) uses one task per loop, a fresh context each time, and tests as "back pressure". [ghuntley](https://ghuntley.com/ralph/)
   - [Anthropic](https://www.anthropic.com/research/effective-harnesses-for-long-running-agents) uses a feature-list file, a progress file, and git commits. [anthropic](https://www.anthropic.com/research/effective-harnesses-for-long-running-agents)
   - [OpenAI's Codex long-run write-up](https://developers.openai.com/blog/run-long-horizon-tasks-with-codex) uses spec, plan, and status files, with validation after each milestone. [developers.openai](https://developers.openai.com/blog/run-long-horizon-tasks-with-codex)

6. **Define "done", budgets, and terminal states up front.** Claude Code's checklist asks [five questions](https://code.claude.com/docs/en/best-practices): what done looks like, how it checks itself, what it may touch, what stops it, and who signs off. A [loop-spec preprint](https://arxiv.org/html/2607.00038) adds named end states (success, blocked, stalled, exhausted) so a timeout never counts as success. Returns diminish: a16z cites a web-agent benchmark where going [from 1 to 10 samples gave +4.4 points and 10 to 20 gave +0.2](https://a16z.com/knowing-when-to-stop-the-art-of-making-a-loop-converge/). [a16z](https://a16z.com/knowing-when-to-stop-the-art-of-making-a-loop-converge/)

7. **Start simple and subtract.** [Building Effective Agents](https://www.anthropic.com/engineering/building-effective-agents) says to add complexity only when it demonstrably helps. Anthropic's full harness cost [$200 and 6 hours versus $9 and 20 minutes solo](https://www.anthropic.com/engineering/harness-design-long-running-apps). They report the evaluator only paid off where the task was at the edge of what the model does reliably alone. Cursor reports that [many improvements came from removing complexity](https://cursor.com/blog/scaling-agents). [anthropic](https://www.anthropic.com/engineering/building-effective-agents)

## Matching the loop to the task

This table is my synthesis of the sources, not a published standard.

| Task type | Judge | Loop shape | Main risk |
|---|---|---|---|
| Machine-checkable (bug fix, migration, refactor) | Tests, types, build exit code | Ralph-style or `/goal` loop with a stop hook, one item per iteration, turn cap | Weak tests; agent edits them |
| Optimize a number (perf, ML, algorithms) | Fixed, immutable eval script | Keep or discard each change against a single metric, as in [autoresearch](https://github.com/karpathy/autoresearch) [github](https://github.com/karpathy/autoresearch) or [AlphaEvolve](https://arxiv.org/pdf/2506.13131) | Goodharting; use a held-out set and cheap-to-expensive staged checks |
| Build a feature or app | Real end-to-end run (browser automation) | Spec, then a feature list with pass flags, then an evaluator with hard thresholds and agreed "done" criteria per chunk | Evaluator is too lenient |
| Subjective (design, writing) | Rubric judge calibrated with scored examples | About 5 to 15 passes, then pick the best pass, not the last | Judge drift; the last pass is not always the best |
| Reasoning with no ground truth | None reliable | Sample several answers and vote instead of self-critique | Self-correction can lower accuracy |
| Huge and parallelizable | Test suite plus a known-good oracle | Planner and workers; the C-compiler run used GCC as the oracle so agents could work on different files | Agents colliding on one bug |

For the subjective row, Anthropic's design loop reported that [the author sometimes preferred a middle iteration over the last](https://www.anthropic.com/engineering/harness-design-long-running-apps). [anthropic](https://www.anthropic.com/engineering/harness-design-long-running-apps)

## Where the evidence conflicts

- **Self-Refine versus its critics.** [Self-Refine](https://arxiv.org/pdf/2303.17651.pdf) reports about 20% absolute gains on average, but math reasoning gained only 0 to 0.2 points. Specific feedback mattered far more than generic feedback. [Huang et al.](https://arxiv.org/pdf/2310.01798) found accuracy dropped after self-correction. GPT-4 on GSM8K fell from 95.5 to 91.5 to 89.0 over two rounds. Majority voting beat debate at equal sample counts. The survey above attributes many positive results to weak baseline prompts or hidden oracle information. Both are consistent with the rule that critique helps when it carries real information, such as a test failure. [arxiv](https://arxiv.org/pdf/2303.17651.pdf)
- **Agent-written tests.** One [preprint](https://arxiv.org/html/2602.07900v1) found that whether an agent writes tests barely changes SWE-bench resolution. gpt-5.2 wrote tests in 0.6% of tasks and resolved 71.8%. Claude Opus 4.5 wrote them in 83% and resolved 74.4%. That is one study on one benchmark, and it conflicts with the vendor advice to have agents write tests, so I'd treat it as open. [arxiv](https://arxiv.org/html/2602.07900v1)
- **LLM judge as an optimization signal.** A [preprint](https://arxiv.org/html/2607.13347v2) found no judge-based selection rule reliably beat the first output. The loop lowered average quality on one dataset (TEDS 0.792 to 0.772) and was neutral on the other. This is a single, non-peer-reviewed study on table extraction. [arxiv](https://arxiv.org/html/2607.13347v2)
- **Multi-agent structures.** Cursor says planner and worker roles worked and a flat structure failed. That is one company's report.

## A loop spec to give your agent

These fields follow the [loop-specification paper](https://arxiv.org/html/2607.00038) and the practices above: [arxiv](https://arxiv.org/html/2607.00038)

1. **Goal and "done when"**: one measurable end state plus the check command.
2. **Verifier**: deterministic first, and read-only to the agent. Prove it can catch a defect by making it fail on a known-bad change.
3. **Edit surface**: what the agent may and may not touch.
4. **Memory**: a progress file and git commits, with a fresh context per iteration if the task is long.
5. **Step size**: one item per iteration, change one thing, and keep it only if nothing regressed.
6. **Stop and terminal states**: max turns or spend, a plateau rule, and named end states.
7. **Human gate**: you approve irreversible actions and the final merge.

If you are using Claude Code's `/goal`, note that its evaluator [only reads the conversation and runs no commands](https://code.claude.com/docs/en/goal). Write the condition so the agent's own output shows the proof. [code.claude](https://code.claude.com/docs/en/goal)

## What to learn next

- Goodhart's law and reward hacking in loops: METR's post is the best place to start.
- Calibrating LLM judges against human labels, and splitting a rubric into one judge per dimension, per [Anthropic's evals guide](https://www.anthropic.com/research/demystifying-evals-for-ai-agents). [anthropic](https://www.anthropic.com/research/demystifying-evals-for-ai-agents)
- Property-based tests (such as Hypothesis) and differential tests against a reference implementation. These are the cheapest verifiers that don't share the agent's blind spots.
- pass@k versus pass^k, since a loop that succeeds once in ten tries is a different tool from one that succeeds reliably.

I didn't independently check the SpecBench result that a16z cites, and several 2026 arXiv sources I read are preprints without peer review.
