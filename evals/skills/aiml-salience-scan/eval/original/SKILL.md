---
name: aiml-salience-scan
description: >-
  Extract salient AI/ML discussion points from a notebook or markdown document
  for later mentor-style deep-dive sessions. Use whenever the user asks to
  review, scan, or extract key points, concepts, or discussion topics from
  ML/AI learning material, e.g. "what's worth discussing in this notebook",
  "pull out the interesting ML concepts", "prep discussion points from this".
  Convert .ipynb notebooks to markdown via nbconvert before reading; read
  markdown and other plain formats directly.
---

# AIML Salience Scan

## Purpose
Produce a map of the points in ML/AI learning material that are worth a future
deep-dive discussion. Not a summary of what the source does.

The reader is a human mentor who will lead that discussion, reading the scan
cold, typically weeks later. It must stand alone (no reliance on the scanner's
memory of the source) and be effortless to ingest.

## Ingest
- Plain formats (`.md`, `.txt`, `.rst`): read directly.
- Notebooks (`.ipynb`): never read the raw JSON; execution metadata and base64
  image blobs bloat tokens without carrying salience. Convert first, then read
  the markdown:

  ```bash
  jupyter nbconvert --to markdown notebook.ipynb --output stripped.md
  ```

- If a figure looks load-bearing (a decision boundary, confusion matrix, or
  loss curve whose shape is the point) and the surrounding text does not
  explain it, view the extracted image before judging salience.

## Salience
Consider only points where knowing them improves the reader's ability to
design, understand, or build real AIML solutions. Interesting-but-inert facts
(trivia, canonical-but-toothless definitions) fail this gate, even if novel.

A point passing the gate is salient if it meets at least one test:

1. Depth: survives 3 rounds of why/what-if, each answer opening a distinct
   sub-topic.
2. Generativity: recurs across models or domains, not local to this source.
3. Misconception: the naive reading is wrong or incomplete in a way that
   matters downstream.

Age and basicness are irrelevant: a basic concept (loss, regularization) can be
salient; a novel library feature is not salient just for being unfamiliar.

Exclude library/API syntax, hyperparameter values with no stated rationale,
local data wrangling, tooling facts, and output restated without an
interpretive layer.

## Writing
Shape each entry by what earned it its place, not a fixed template: a
misconception-led point leads with the misconception, a depth-led point with
its branches, a generativity-led point with where else it applies.

- The heading alone carries the takeaway; a headings-only skim yields the
  session skeleton. Concrete beats abstract.
- Lead with the load-bearing crux; cut setup and restatement.
- One idea per sentence. Simple language, full technical rigor.
- Anchor every abstraction with a concrete instance nearby.
- Every line must help the reader teach the concept.
- References to the source or to earlier parts carry a short refresher so the
  scan stays self-contained.

## Output
- List every passing point in narrative order (order of appearance), never
  ranked, never capped to a top N.
- List every rejected item too, each with a short reason, so nothing is
  silently dropped.
- Multi-part sources (a notebook series): scan part by part on request, append
  to one accumulating document with a `# Part N: <title>` heading per part,
  and name the file for the whole source. When a later part connects to an
  earlier entry, say so explicitly; cross-part threads are ready-made session
  arcs.
