---
name: ml-relevancy-check
description: >-
  Refresh aging ML/technical notes against the current landscape. For each
  time-sensitive point in a document (e.g. one produced by the
  aiml-salience-scan skill), run a focused web search and, only where the field
  has moved, insert a dated, clearly-demarcated annotation inline. Use whenever
  the user asks to fact-check, refresh, update, or relevancy-check an ML or
  technical document for staleness, e.g. "check this note is still current",
  "refresh the salience scan", or "what's outdated here". Requires a web-search
  tool; if none is available, tell the user and stop.
---

# ML Relevancy Check

## Purpose
A currency pass over an ML/technical document. Walk each point, check the
time-sensitive ones against the current landscape via web search, and annotate
only where evidence shows the point is dated or superseded. Evergreen points are
left untouched. Output is the same document, edited in place, additive only.

Companion to `aiml-salience-scan`: that skill extracts what is worth learning;
this one keeps it from going stale.

## Requires a web-search tool
This skill needs a web-search tool (e.g. `exa_search`). If no such tool is
available in the session, tell the user you cannot run the check without one and
stop. Do not annotate from memory, and do not guess the current landscape:
currency is exactly what training data is worst at.

## What gets checked (filter first)
Not every point ages. Classify each point before searching.

- **Time-sensitive (check).** Named methods or models presented as current best
  practice or default ("X is the standard", "SOTA on Y is Z"), library or
  version facts, benchmark numbers, "the go-to optimiser is Adam", or anything
  that could have been overtaken.
- **Evergreen (skip).** Definitions and mathematical mechanics ("backpropagation
  is the chain rule", "softmax normalises to probabilities"), conceptual
  framing, and design principles. These do not go stale; searching them wastes
  budget.

When unsure, lean toward checking rather than skipping, but a point that is pure
theory or definition is almost always evergreen.

## Process

1. Read the full document.
2. List its points and classify each as time-sensitive or evergreen.
3. Report scope before spending budget: "N points, M time-sensitive, ~M paid
   searches", then proceed. Each search meters against the web-search tool's
   plan.
4. For each time-sensitive point, run ONE focused search aimed at whether the
   field has moved:
   - Query for the current state, not a restatement ("best hidden activation in
     transformer FFNs", not "what is ReLU").
   - Use highlights/excerpts and a small result count; you are scanning for
     shifts, not writing a survey.
   - Prefer recent results (recency or date filter where the tool supports it).
5. Decide per point:
   - **Current:** no edit.
   - **Dated or superseded:** insert an annotation (below).
   - **Uncertain:** treat as current. Do not annotate on weak evidence.

## Verdict threshold (conservative)
Annotate only when evidence clearly shows the point is stale or overtaken. A
newer option merely existing is not enough; the document's framing must now be
misleading or incomplete in a way that matters. False "outdated" flags erode
trust faster than a missed nuance, so when in doubt, leave the point alone.

## Annotation format
Insert a dated Obsidian callout inline, directly under the point it concerns.
The callout is the provenance marker: it visibly separates this pass from the
original content at a glance.

Two severities:
- `> [!warning]` for a point that is outdated or has been superseded.
- `> [!info]` for a point that is still current, but where a modern nuance or
  alternative is worth knowing.

Shape:

```
> [!warning] Post-relevancy check (YYYY-MM)
> **Checked:** <the claim, in a few words>
> **Verdict:** <one line: what moved, and to what>
> <names and links, only where they add real value>
```

Evidence rules:
- Lead with the verdict (what moved, to what). The reader should grasp the shift
  in one line.
- Use accurate names (method, model, paper, library) so the reader can search
  themselves. An iconic name (SwiGLU, RMSNorm, FlashAttention) may need no link.
- Add links only where one is genuinely high-value (the originating paper, a
  definitive survey). There is no fixed count: zero when a name suffices, more
  than two when several are load-bearing. Never pad with low-value links.
- One line of justification for why this warrants a flag. No pasted content, no
  long summaries, just enough for the reader to look it up.

## Constraints
- **Additive only.** Never delete, reorder, or rewrite original text. Only
  insert callouts.
- **One annotation per point** that needs one. If a point needs several updates,
  fold them into the single callout.
- **Honest about gaps.** If a search is inconclusive, leave the point alone
  rather than speculating; mention it in the run summary if notable.
- **Run summary at the end.** One line: points checked, annotated, skipped as
  evergreen, and any the search could not resolve.
