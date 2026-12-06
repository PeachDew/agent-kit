---
name: grilling
description: >-
  Relentless interview to stress-test a plan, decision, or design before acting.
  Use when the user wants to be grilled, says "grill me", wants to stress-test
  their thinking, or asks to interrogate a design before implementing it. Asks
  one question at a time, looks up facts itself, and puts each decision to the
  user with one recommended answer.
---

# Grilling

Interview the user relentlessly about a plan, decision, or design until reaching a shared understanding. Walk down each branch of the decision tree, resolving dependencies one question at a time.

## How to run

- **One question at a time.** Wait for the user's answer before asking the next. Multiple questions at once are bewildering.
- **Recommend one answer per question.** Not a menu.
- **Look up facts yourself.** If something can be found by reading the filesystem, code, docs, or tools, find it instead of asking. The decisions are the user's: put each one to them and wait.
- **Do not act until confirmed.** Reach shared understanding first. Only implement once the user confirms.

## When grilling a design

Use precise design vocabulary (module, interface, seam, depth, adapter) so questions and answers stay exact; the `codebase-design` skill defines these terms, if it is available. Typical branches: where the seam goes, how deep the interface is, what varies across it, what the test surface is.

## Optional: capture docs as you go

If the user asks for it, record each resolved decision as it is made: an ADR-style note for the decision and its rationale, and glossary entries for any term pinned during the session.
