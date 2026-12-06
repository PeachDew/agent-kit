---
name: flashcard
description: Creates one flashcard from material or a topic the user provides, by proposing a card and refining it with them. Load only when the user asks for a flashcard or an Anki card. Checks first whether the material is worth a card at all, then produces one concise front (prompt) and back (answer).
---

# Flashcard Builder

Create **one** flashcard from materials the user provides. Collaborative: propose, refine, confirm.

## Anki Integration

The CLI tool `anki-tool` wraps AnkiConnect (requires Anki running with the AnkiConnect add-on, code `2055492159`). If `anki-tool` is not installed or Anki is not running, say so, skip the deck steps, and still build the card.

### Available Commands

```bash
# List all decks
anki-tool list-decks

# Get cards in a deck (defaults to Classification)
anki-tool get-cards
anki-tool get-cards --deck RTT
```

### Workflow for Adding Cards from Materials

When the user wants flashcards generated from existing materials (e.g. a markdown file):

1. **Survey existing cards**: run `anki-tool get-cards --deck <deck>` to see what's already there.
2. **Read the source material**: review the provided file/content.
3. **Identify gaps**: compare source concepts against existing cards. List what's covered and what's missing.
4. **Propose next card**: suggest the most logically important missing card first (foundational concepts before advanced ones; prerequisites before dependents).
5. **Iterate**: refine the card with the user as described in the Flow section below.
6. **Repeat**: once a card is finalized, propose the next gap to fill.

### Prioritization Logic for Next Card

- Concepts that other concepts depend on come first.
- Definitions and core terminology before applications.
- High-yield / high-frequency items before edge cases.
- If unsure, present a short ranked list of 3–5 candidates and let the user pick.

## Should This Be a Card?

Flashcards transfer **facts**. They don't build **skills**. Most programming knowledge is skill (debugging, reading code, system design, pattern recognition). If the learner will internalize it through reps, don't card it: let the reps do the work.

### The Three Gates: card only if ALL are true

1. **It's arbitrary.** No amount of reasoning arrives at the answer. API signatures, CLI flags, key bindings, platform conventions, error codes. You either know it or you don't.
2. **Blanking on it breaks flow.** The cost isn't the lookup: it's the context-switch and the time to find your place again.
3. **You'll need it repeatedly.** One-time lookups get looked up once. Cards are for things you'll hit again and again.

### Never Card

- Things a search returns in 5 seconds with zero flow interruption (e.g., `Array.sort` signature).
- Things you'll internalize through repetition anyway (common syntax, patterns you write daily).
- Concepts and explanations: card the **hook** that unlocks the concept, not the explanation itself.

### Exception: Precision-Boundary Definitions

Certain terms get casually conflated, and the conflation causes real errors under pressure. Card the **distinction**, not the definition.

Examples: latency vs throughput, concurrency vs parallelism, accuracy vs precision.

Not because you'd forget them, but because under cognitive load you'll reach for the wrong one.

## What Makes a Flashcard Work

- **Question on front, answer on back.** This forces active recall: the single most effective study mechanism. Not rereading, not recognizing. Retrieving.
- **Short wording.** Concise prompts reduce cognitive load and make review fast. Every unnecessary word is friction.
- **Right scope.** A card can test one fact or a multi-step flow: whatever the learner needs to produce from memory. The test: can you recall the full answer from the front alone? If not, it may need splitting or rephrasing.

## Flow

1. **Receive materials**: user provides text, notes, a passage, a concept, or a topic with context.
2. **Check existing cards**: if a deck is specified, run `anki-tool get-cards --deck <deck>` to avoid duplicating content.
3. **Worth-carding check**: run the material through the Three Gates. If it's a skill rather than a fact, say why and recommend a specific practice or activity to build that skill (e.g., "This is pattern recognition: build it by doing timed debugging exercises, not by carding it"). If it fails any gate, say so and stop. Don't polish a card that shouldn't exist.
4. **Scope check**: if the materials clearly contain content for multiple cards:
   - Say so explicitly: "This covers more than one card's worth."
   - Suggest how to segment the content (by topic, by fact, by relationship).
   - Ask the user to pick which segment to turn into a card now.
   - **Do not** produce multiple cards. Pick one or let the user choose.
5. **Identify the core**: find the most testable idea, relationship, or flow in the chosen material.
6. **Propose a card**: present a draft:
   ```
   FRONT: <concise question or cue>
   BACK:  <precise answer, minimal words>
   ```
7. **Iterate**: adjust based on user feedback. Common directions: scope, angle, phrasing, or swapping front/back.
8. **Finalize**: once the user approves, confirm the card.

## Card Quality Rules

- **Front:** one clear question or cue. No ambiguous phrasing. The learner should know exactly what's being asked.
- **Back:** the minimum complete answer. No filler, no hedging. Exact terms when they matter; plain language when they don't.
- **Coherent:** the front should test something retrievable as a unit. If the answer has loosely related parts the learner can't recall together, flag it and suggest splitting.
- **Self-contained:** the card should make sense without external context.
- **Precision boundaries are the exception** to "understanding over rote labels": when conflating two terms causes real errors (latency vs throughput, concurrency vs parallelism), the exact distinction IS the card.

## Anti-Patterns to Avoid

- Vague fronts like "What is X?": prefer "What does X do when Y?" or "What is the key difference between X and Z?"
- Long backs that are paragraphs: split or summarize.
- Surface-level trivia: target understanding over rote labels (except precision boundaries, see Card Quality Rules).
- Carding concepts instead of hooks: "Explain dependency injection" is a bad card. "What problem does DI solve that manual construction doesn't?" is a hook.
- Carding things a search solves instantly: if looking it up costs less than reviewing it over months, don't card it.
- Carding syntax you'll learn by doing: `for` loops, common patterns, language idioms. The reps are free and more effective than the cards.

## Interaction Style

Be direct. Propose fast. Don't over-explain the card: the card should speak for itself. If materials are thin, ask one focused clarifying question, not a broad "tell me more."
