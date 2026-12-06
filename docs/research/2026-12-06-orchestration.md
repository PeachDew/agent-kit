# Research notes: orchestration patterns, 2026-12-06

Supplied by the owner from a Perplexity research run, in answer to five questions about multi-step agent workflows. Kept as received, apart from punctuation. The sources it cites were not read for this repository, so each claim is as reliable as the note's own account of it. What the kit does with these findings is in `README.md` under step 5.

The five questions:

1. Does a separate reviewer in a fresh context raise task success over one agent checking itself, at equal token budget, and what defects does it catch?
2. Planning in one context and building in another, against building directly: effect on success and cost, and which plan properties matter.
3. A fresh context per task with state in files, against one long session: where does context length start to hurt?
4. Role-based agent teams against one agent given the same information: is there controlled evidence of benefit?
5. What do Claude Code, Codex CLI, and pi share for headless runs?

## Findings at a glance

| Question | Research verdict | Workflow implication |
|---|---|---|
| 1. Fresh reviewer vs self-review, equal tokens | Not established by a clean coding experiment in the sources found. Industry evidence supports experimenting, not claiming a universal gain. | Use selectively; measure confirmed defects and final patch success, including repair cost. |
| 2. Separate planning context vs direct implementation | Planning scaffolds have controlled evidence. The additional benefit of a context reset is unresolved. | Plan when coordination or uncertainty warrants it, not automatically for every edit. |
| 3. Fresh context per task vs long session | Context management helps, but no defensible universal reset threshold for current frontier models emerged. | Reset at useful work boundaries, not at an arbitrary token count. |
| 4. Role-based teams vs equally informed single agent | Controlled generic multi-agent evidence exists and is mixed. No controlled validation of gstack/BMAD specifically found. | Start with one agent; add bounded delegation where it demonstrably helps. |
| 5. Portable headless workflow | All three support non-interactive execution and machine-readable event streams. Native subagent interfaces are not shared. | Put orchestration in scripts; exchange versioned files and normalized results. |

Evidence and limitations follow. Recommendations are engineering judgments, not experimentally established optima.

## 1. Separate fresh-context reviewer

### What is established

I did not find a study isolating all of these simultaneously:

- Same coding model and repository tasks.
- Self-review versus reviewer without the implementation transcript.
- Equal total token budget.
- Final patch success after review and repair.
- Defect-category breakdown.

Cursor reports experimenting with reviewers receiving full transcripts, only outputs, or only the codebase, and with different reviewer models. It describes complementary findings across review “lenses.” However, its published comparison changes multiple harness components together; it does not isolate fresh-context review or match its budget against self-review. [cursor](https://cursor.com/blog/agent-swarm-model-economics)

There is narrower evidence that review instructions matter. OpenAI reports that repository-rule-guided review recovered 98% of required custom findings versus 58.3% for its baseline, using known violations and safe counterexamples. This tests explicit review guidance, not fresh context or general bug detection. [developers.openai](https://developers.openai.com/blog/custom-code-review-rules-for-codex)

### What defects might it catch?

The following are useful review targets, not a proven distribution of incremental catches:

| Defect class | Evidence the reviewer needs |
|---|---|
| Requirement omissions or wrong behavior | Original request, acceptance criteria, diff |
| Integration and compatibility regressions | Callers, interfaces, configuration, migration expectations |
| Boundary and failure-path bugs | Input constraints, error behavior, executable checks |
| Security or authorization violations | Trust boundaries, permission model, relevant project rules |
| Tests that endorse the implementation rather than the requirement | Requirements, test changes, production changes |

These align with the correctness, security, regression, and test-risk responsibilities in official review guidance. Public evidence does not establish that fresh reviewers outperform self-review in each category. [developers.openai](https://developers.openai.com/cookbook/examples/codex/build_code_review_with_codex_sdk)

### Recommended experiment

Compare three arms, holding the initial patch constant:

```text
A: implementer continues with self-review
B: fresh reviewer gets requirements + repository + diff + check results
C: fresh reviewer also gets implementation rationale
```

Allocate the same combined review-and-repair budget. Measure:

- Final held-out task success.
- Confirmed actionable defects found.
- False positives and unnecessary repairs.
- Defects introduced during repair.
- Total cost, including failed reviews and fixes.

Interpretation: fresh context removes the implementation transcript, not shared model blind spots. Whether losing rationale helps or harms is itself something to test.

## 2. Plan first, then build in another context

### Controlled evidence for planning, not the reset

A September 2026 preprint evaluates 176 matched harness settings across four models and two coding benchmarks. Its planning intervention is an updateable plan reinjected during execution, not a separate planner session. [arxiv](https://arxiv.org/html/2609.20804v1)

Selected SWE-bench Verified results:

| Model | Without planning: success / cost | With planning: success / cost |
|---|---:|---:|
| Nemotron-3 30B | 13.6% / $0.02 | 25.2% / $0.09 |
| Nemotron-3 550B | 67.8% / $3.31 | 65.8% / $2.33 |
| Mistral-Medium-3.5 | 69.0% / $4.65 | 68.6% / $3.14 |

Planning improved the weakest model’s success at higher cost. For the stronger models, it reduced cost by approximately 30–32%, with small success decreases. The authors attribute much of the savings to fewer redundant post-edit verification steps. These are not measurements on the latest Claude/GPT frontier models. [arxiv](https://arxiv.org/html/2609.20804v1)

Thus:

```text
persistent progress plan: conditional empirical support
separate planner context: plausible, not isolated here
mandatory plan for every task: not supported
```

### Which plan properties matter?

OpenAI’s ExecPlan guidance recommends self-contained plans with observable outcomes, validation steps, progress, decisions, and recovery instructions. This is operational guidance, not an ablation proving each property’s contribution. [developers.openai](https://developers.openai.com/cookbook/articles/codex_exec_plans)

My recommended minimal task record:

```yaml
id: stable-task-id
goal: observable behavior
dependencies: []
scope: relevant components and explicit exclusions
acceptance: observable success condition
check: executable command or concrete inspection procedure
status: pending
evidence: null
```

Important adjustments:

- “A check per task” should mean a falsifiable acceptance condition, not necessarily a new automated test.
- Size tasks around a coherent, independently verifiable outcome, not a fixed line count or session duration.
- Preserve dependencies and shared invariants; tiny disconnected tasks can lose the system-level objective.
- Allow plan revision when execution disproves an assumption.

No controlled task-size optimum or isolated benefit of “one check per task” emerged from the reviewed evidence.

## 3. Fresh context per task versus one long session

### No validated universal threshold

Chroma’s controlled experiments show performance sensitivity to input length across 18 models. They do not establish a current-frontier coding threshold such as “reset at 80k,” nor directly compare Ralph loops with a maintained long-running coding session. [trychroma](https://www.trychroma.com/research/context-rot)

The harness study sweeps 32k, 64k, 96k, and 128k context budgets. Its main finding is that management helps largely by preventing overflow. The average managed-versus-unmanaged success gap on SWE-bench shrinks from 35.7 percentage points at 32k to 2.7 points at 128k. That is evidence about capacity and overflow, not proof that quality begins deteriorating at a specific length. [arxiv](https://arxiv.org/html/2609.20804v1)

Keep these quantities separate:

```text
context capacity: maximum supported input
active context: input supplied on a particular call
cumulative input: sum across calls, including repeated history
trajectory length: total steps / elapsed work
```

A long session with compaction does not imply a continuously growing active context. Codex explicitly supports compaction for extended trajectories. [developers.openai](https://developers.openai.com/cookbook/examples/gpt-5/codex_prompting_guide)

### Recommended reset policy

Prefer a reset when:

- A coherent task is complete.
- The next task needs substantially different information.
- Exploration output overwhelms useful working state.
- Repeated actions show loss of progress or stale assumptions.
- A reliable handoff can be written more cheaply than continued accumulation.

Prefer continuation when:

- Debugging depends on subtle observations that are not yet captured.
- Work remains tightly coupled.
- Restarting would repeat substantial discovery.
- Existing compaction preserves the needed state adequately.

Those are proposed operational criteria, not measured breakpoints.

For Ralph-style loops, include in the handoff:

```text
objective; current revision; completed work; unresolved work;
checks and results; failed approaches; decisions and reasons;
next action; relevant file references
```

The open comparison is **fresh process plus handoff versus continued session plus compaction**, not fresh process versus an indefinitely unmaintained transcript.

## 4. Role-based teams: gstack/BMAD versus one equally informed agent

### Controlled generic evidence exists

A Nature Machine Intelligence study controls prompts, tools, and per-system compute ceilings across 260 configurations, five architectures, three model families, and six benchmarks. Results depend strongly on the task. [nature](https://www.nature.com/articles/s42256-026-01268-y)

Relevant coding results:

| Benchmark | Single-agent baseline | Multi-agent result |
|---|---:|---|
| SWE-bench Verified | 48.8% mean success | All four architectures lower: 42.5–48.1% |
| Terminal-Bench | 31.2% | Independent: 33.1%; centralized: 25.0% |

These coding evaluations use only 20 instances per model–architecture cell. Treat them as evidence against automatic team superiority, not a definitive ranking of coding workflows. Matched compute ceilings also do not mean identical realized token expenditure. [nature](https://www.nature.com/articles/s42256-026-01268-y)

### What remains unproven

I found no controlled gstack/BMAD comparison that gives a single agent:

- The same requirements and repository information.
- The same checklists and tools.
- The same overall budget.
- The same opportunities to inspect and repair work.

This distinction matters:

```text
role prompt ≠ separate context ≠ different model ≠ parallel execution
```

A “security reviewer” role can be a checklist applied by one agent. A benefit from that checklist would not prove the benefit of a separate agent.

Recommendation: establish a strong single-agent baseline first. Test focused review or independent exploration before adopting a permanent simulated organization.

## 5. Shared headless interface

### Verified capabilities

| Capability | Claude Code | Codex CLI | pi |
|---|---|---|---|
| Non-interactive invocation | `claude -p "…"` | `codex exec "…"` | `pi -p "…"` |
| Plain final text | Default print output | Default stdout | Print mode |
| Machine-readable events | `--output-format stream-json --verbose` | `--json` | `--mode json` |
| Native subagents | Yes | Yes, current releases | Not in core |
| External process orchestration | Script can invoke CLI | Script can invoke CLI | Script can invoke CLI |

Claude documents print mode, JSON/streaming output, and subagent stream handling. Codex documents non-interactive execution, JSONL, schema-constrained final output, and subagents. Pi documents print/JSON, RPC, SDK, and deliberately leaves subagents to extensions or external orchestration. [developers.openai](https://developers.openai.com/codex/multi-agent)

Minimal event-capture invocations:

```sh
claude -p "Read task.md and execute its instructions." \
  --output-format stream-json --verbose > events.jsonl

codex exec --json \
  "Read task.md and execute its instructions." > events.jsonl

pi -p --mode json \
  "Read task.md and execute its instructions." > events.jsonl
```

The event formats are not interchangeable. Use one adapter per harness. These examples do not configure authentication, permissions, isolation, or budgets. [code.claude](https://code.claude.com/docs/en/headless)

### Portable workflow contract

```text
controller script
  -> select task + repository revision
  -> launch isolated agent process
  -> capture native events, stderr, exit status, usage
  -> run independent acceptance checks
  -> validate normalized result
  -> checkpoint / retry / stop
```

Suggested normalized result:

```json
{
  "task_id": "T01",
  "base_revision": "...",
  "status": "completed|blocked|failed",
  "changed_files": [],
  "checks": [
    {"command": "...", "exit_code": 0, "log": "..."}
  ],
  "unverified": [],
  "next_action": null
}
```

Controller rules:

- Do not interpret process exit success as task success.
- Do not interpret invalid/missing output as “no findings.”
- Enforce time, retry, and resource limits outside model instructions.
- Separate permission configuration from prompt wording.
- Do not resume a prior session when the experiment requires fresh context.

OpenAI explicitly warns against treating failed runs or invalid output as empty findings; its subagent documentation also distinguishes behavioral instructions from enforced sandbox permissions. [developers.openai](https://developers.openai.com/codex/multi-agent)

## Corrections to my earlier advice

- “Fresh reviewer is structurally superior” was too strong. Equal-budget coding evidence is unresolved here.
- “40 lines is inside a reliable instruction-following zone” was not justified. No universal safe line count was established.
- The cited 15× multi-agent token figure compares against chat interactions, not against an equivalent single-agent workflow. [anthropic](https://www.anthropic.com/research/multi-agent-research-system)
- Failed runs consuming more tokens does not prove that earlier termination improves success-per-cost; difficult tasks can cause both failure and high expenditure.

Bottom line: build the portable scripts-and-files baseline, then separately ablate planning, review context, and reset policy. Do not bundle them into one framework comparison and attribute any gain to “more agents.”
