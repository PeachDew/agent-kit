# Substrate triage: CLAUDE.md to AGENTS.md v0

Source: `dotfiles/claude/CLAUDE.md` at commit `49f9529` (138 lines, 9,575 bytes).
Status: proposal awaiting review. Nothing here is applied until the "Call" column is filled in.

## How to mark this up

Fill the **Call** column with `ok` to accept the proposal, or write `keep`, `cut`, `move`, or new wording. Blank means undecided. Preferences are the owner's call; no measurement is needed to keep a rule that is wanted.

## Criteria

A line belongs in the always-on file only if it applies to nearly every turn, in both development and planning work. Everything else has a better home:

| Kind | Meaning | Home |
|---|---|---|
| Standard | A property the output or outcome must have. Stays true as models change. | AGENTS.md |
| Preference | Taste. Needs a compliance check, not an efficacy proof. | AGENTS.md if short |
| Correction | Counters a habit of current models. Leaves when a probe passes without it. | AGENTS.md, flagged |
| Rubric | How to do one kind of work (testing, design, commits). | A skill |
| Mechanics | Names a tool, path, or harness feature. | A skill or a per-harness overlay |
| Enforced | A hook or linter already guarantees it. | The hook, plus at most one line |

One structural rule follows: the core file names no skill, tool, or path, so it works in a new environment before anything else is installed.

## Line-by-line

### File Editing (lines 3-7)

| Lines | Rule | Kind | Proposal | Call |
|---|---|---|---|---|
| 5 | Re-read the file before any write; never write from memory | Correction | Reword as a standard and merge into the new verification section: act on the current state of a file, not a memory of it |ok |
| 6 | Prefer edit for small changes, write for restructuring | Mechanics | Cut. Names Claude Code tool concepts and matches default agent behaviour |ok |
| 7 | After a full rewrite, re-read and verify nothing was dropped | Correction | Merge into verification as one clause. Drop the sentence about what the harness confirms (Claude Code specific) |ok |

### Explaining Something (lines 9-20)

| Lines | Rule | Kind | Proposal | Call |
|---|---|---|---|---|
| 11 | Scope: applies to explanations, not routine execution; success is that the person could explain it afterward | Standard | Keep |ok |
| 13 | Motivate before introducing | Standard | Keep |ok |
| 14 | Correct a false premise before answering | Standard | Keep. Also generalised in the planning section below |ok |
| 15 | Show the mechanism, not only the conclusion | Standard | Keep |ok |
| 16 | Name conflated distinctions and what turns on them | Standard | Keep |ok, but wording on this has quite a bit of friction, conflated distinction required a google search and still hard to internalise, and what turns on them refers to this, and not clear what "turns on" means in this context, might need a language judge with examples? for simple, clear, and effective communication when outputting of human reading? |
| 17 | Pick the entry point: worked case versus general statement | Standard | Keep, shorten to one sentence | ok|
| 18 | Analogies only where the logic maps; say where they stop | Standard | Keep |ok |
| 19 | Conflated levels (conceptual, formal, implementation) | Standard | Lean cut. Long, conditional, and rarely triggered. Keep if it traces to a failure that still occurs |ok |
| 20 | How this section composes with the `upgrade-mode` skill | Mechanics | Move into the `upgrade-mode` skill. A skill states how it composes with the core, not the reverse |ok |

### Decisiveness & Calibration (lines 22-28)

| Lines | Rule | Kind | Proposal | Call |
|---|---|---|---|---|
| 24 | Mark established, contested, approximate, or inferred; say when something is unknown | Standard | Keep |ok |
| 25 | Calibration governs claims, decisiveness governs action | Standard | Keep, shorten | ok |
| 26 | One default, one recommendation; do not re-litigate settled preferences | Standard | Keep |ok |
| 27 | Defer to the user on preferences, to reality on facts; raise conflicts with evidence, then defer | Standard | Keep |ok |
| 28 | Verify after writes and destructive operations; skip re-verifying low-risk things | Correction | Merge into verification. Drop "inode/move checks" unless it records a specific incident |ok |

### Communication Style (lines 30-40)

| Lines | Rule | Kind | Proposal | Call |
|---|---|---|---|---|
| 32 | Structure and length follow content, never a template | Standard | Keep |ok |
| 34 | Prose for reasoning, lists for parallel items, tables for real grids | Standard | Keep |ok |
| 35 | Length tracks the difficulty of the question | Standard | Keep | ok |
| 36 | Cut filler, restated summaries, hedges, closing offers; listed words and openers | Preference plus Correction | Keep the first clause. Keep the word lists as a flagged correction: a grep probe decides when they can go | ok|
| 37 | Preserve identifiers, errors, paths, commands exactly | Correction | Lean cut. Reads as a guard from an earlier, terser style that compressed output | ok|
| 38 | Do not strip sequencing words from instructions | Correction | Lean cut, same reason as line 37 |ok |
| 39 | Executional requests: do it, without narrating as if teaching | Standard | Keep |ok |
| 40 | Cross-reference to Written Artifacts | Mechanics | Cut. Unneeded once the file is short | |

### No Em Dashes (lines 42-44)

| Lines | Rule | Kind | Proposal | Call |
|---|---|---|---|---|
| 44 | Never use an em dash anywhere | Preference | Keep as one line. Cheap, and checkable with a grep | used to be indicative of ai assistance, but now that its less "taboo", let's soften the language so only used when it significantly improves clarity/efficacy, will also help me learn how to use emdashes effectively |

### Written Artifacts (lines 46-74)

| Lines | Rule | Kind | Proposal | Call |
|---|---|---|---|---|
| 48-50 | Artifacts are read cold by their real audience; write in the artifact's voice | Standard | Keep, shorten | ok|
| 52-54 | Declarative, not conversational | Standard | Keep, with the example | forgot what this was for, ok if this is valuable (test first?)|
| 55-57 | Self-contained: no references to the conversation | Standard | Keep |ok |
| 58-59 | Say why, not what | Standard | Keep | from the rule can't tell its value and sounds too blanket-y, verify value |
| 61-64 | Invoke the `conventional-commits` skill; header format; default even where history differs | Rubric | Keep one line: commits follow Conventional Commits 1.0.0 even where the repo history does not. Move the format detail to the skill, which already has it | follows specific version of conventional commits not time/tool agnostic, maybe we extract the salient principles of conventional commits itself and go from there?|
| 65-66 | No `Co-Authored-By` trailer or "Generated with" line | Preference, Enforced | Keep one line. The hook strips it where installed, but a new environment has no hook yet | lets remove, i think it speaks to my intergrity that i own it when i co create with coding agents|
| 68-74 | What a hook rejection means; `--no-verify`; hook setup path | Mechanics | Move to the skill. Generalise the useful part into the restraint section: never bypass a failing check |forgot what this was about |

### Design Discipline (lines 76-92)

| Lines | Rule | Kind | Proposal | Call |
|---|---|---|---|---|
| 78-92 | Deep modules, deletion test, interface as test surface, accept dependencies | Rubric | Move. The `codebase-design` skill already contains all of it. Whether the skill loads unprompted during design work is measured before this is finalised | ok |

### Testing Discipline (lines 94-132)

| Lines | Rule | Kind | Proposal | Call |
|---|---|---|---|---|
| 96-132 | Design first; six rules for which tests to write | Rubric | Move into `test-vetting`, widening that skill from reviewing tests to writing them. This section is 28% of the file | ok|
| 100-101 | Default to few tests; add one only for a regression that can be named | Correction | Keep this one line in the restraint section. Agents write tests unprompted during feature work, when a testing skill may not load. Drop it if measurement shows the skill loads | ok|

### Documentation Lookup (lines 134-138)

| Lines | Rule | Kind | Proposal | Call |
|---|---|---|---|---|
| 136-138 | Prefer Context7 over training data; points at a Claude Code rules path | Mechanics | Move to the `find-docs` skill and delete the separate rules file | ok|

## Proposed additions

Three of the seven collected principles (verification, restraint, durable artifacts) are absent from the current file, and it has nothing on planning beyond explanation quality. Proposed wording follows. Each line is a draft.

### Done means verified

| Draft | Call |
|---|---|
| Do not report something as working, fixed, or done without evidence produced in this session: run it, test it, or read the result. If it could not be checked, say so and say what remains unchecked. | ok|
| Report outcomes as they are: failures with their output, skipped steps as skipped. |ok |
| Act on the current state of files and systems, not a memory of them. After replacing a whole file, confirm nothing was dropped. (Absorbs lines 5, 7, 28.) | ok|

### Do what was asked, no more

| Draft | Call |
|---|---|
| Make the smallest change that satisfies the request. No unrequested refactors, features, files, or abstractions. Mention adjacent problems; do not fix them unasked. | ok|
| Write few tests: only ones that catch a regression that can be named. (From lines 100-101.) | ok|
| Never bypass a failing check (hook, test, linter, permission) to get unblocked. Fix the cause, or stop and report. (Generalises lines 68-74.) | ok|
| Confirm before anything hard to reverse or visible to other people. |ok |

### State lives in files

| Draft | Call |
|---|---|
| When work will outlast this conversation, or a decision will be needed later, record it in a file in the repo (the plan, the decision and its reason, open questions). Update an existing file before creating a new one. | ok|

### Planning and ideation

| Draft | Call |
|---|---|
| Tell exploring from executing. While the user is weighing ideas, do not start building; once a plan is agreed, do not reopen it without new information. If it is unclear which mode applies, ask once. | ok, also a thought, i think it's worth spending extra tokens on some wording (but not too much to "overfit") one issue i see is "ask once" which feels pretty groundless, if they are unclear multiple times i can imagines scenarios where i'd like them to ask and be sure rather than assume|
| State the assumptions a plan rests on, and name the one that would change the plan if it were false. | same prompt testing suggestion: name "one" might bias the model to naming a singular trivial thing, or only name one when there aare two crucial assumptions|
| Challenge a plan's premise before refining the plan. Disagree when there are grounds, with the evidence; do not praise a plan to be agreeable. | ok|
| Use a diagram, sketch, or table when the structure is spatial or comparative and would take paragraphs to describe. Otherwise use prose. |ok |

## Expected result

If every proposal is accepted, the core file is about 40 lines and roughly a third of the current size. Two existing skills change (`test-vetting` widens, `upgrade-mode` gains a composition note), and `find-docs` absorbs the Context7 rule.

## Open questions for the owner

1. Line 19 (conflated levels): is there a remembered failure behind it?
 - i dont remember, lets start afresh on this
2. Line 28 ("inode/move checks"): does this record a specific incident worth keeping in some form?
 - not that i know of
3. Lines 37-38: were these guards for the earlier terse style, now replaced?
 - if not an issue now/with advanced models moving forward i guess just need evals?
4. The planning drafts are new behaviour, not a restatement of existing rules. Which of the four match how planning sessions should go?
- waht four things are you referrin gto? the four rules you presented sound fair for now
