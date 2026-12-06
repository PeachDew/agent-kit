---
name: flashcard
description: Creates one flashcard from material or a topic the user provides, by proposing a card and refining it with them, and keeps the cards as plain-text files in the user's Obsidian vault for import into Anki. Load only when the user asks for a flashcard or an Anki card, or asks to add or change one. Checks first whether the material is worth a card at all.
---

# Flashcard builder

Build one flashcard at a time with the user: propose, refine, confirm, then save. Be direct and propose fast. If the material is thin, ask one focused question.

## Should this be a card?

Flashcards transfer facts. They do not build skills. Most programming knowledge is skill (debugging, reading code, system design, pattern recognition), and practice builds it better than cards do.

Card it only if all three are true:

1. **It is arbitrary.** No reasoning arrives at the answer: API signatures, CLI flags, key bindings, platform conventions, error codes.
2. **Blanking on it breaks flow.** The cost is the context switch and finding your place again, not the lookup.
3. **It will be needed repeatedly.** A one-time lookup gets looked up once.

Do not card:

- what a search returns in five seconds without breaking flow;
- what repetition will teach anyway: common syntax, patterns written daily;
- a concept or an explanation. Card the hook that unlocks the concept: "What problem does dependency injection solve that manual construction doesn't?", not "Explain dependency injection".

One exception: terms that get conflated under load, where the mix-up causes real errors (latency and throughput, concurrency and parallelism, accuracy and precision). Card the distinction, not the definition.

If the material fails a gate, say which one and why, and stop. For a skill, recommend a specific practice that would build it. Do not polish a card that should not exist.

## Where cards live

Card text lives in the user's Obsidian vault, one file per Anki deck: `Flashcards/<Deck>.tsv` under the vault root. Anki keeps the review history and imports these files. Nothing here talks to Anki directly.

Find the vault root in Obsidian's registry: `~/Library/Application Support/obsidian/obsidian.json` on macOS, `~/.config/obsidian/obsidian.json` on Linux. Take the `path` of the vault entry with `"open": true`, or of the only entry. If there is no registry, ask the user for the path.

A deck file starts with these header lines, then holds one card per line:

```text
#separator:tab
#html:false
#notetype:Basic
#deck:<Deck>
#columns:Front	Back
<front>	<back>
```

Front and back are separated by one tab character. A field holds no tab and no line break. Create the file with its header lines when the deck has none yet.

A tab is easy to lose in an edit, and a line without it is a broken card. After every change to a deck file, read the file again and confirm that each card line has exactly one tab between front and back and that no other line changed.

## Flow

1. Read the material. If the user named a deck, read that deck's file, so the new card does not repeat one already there.
2. Run the three gates.
3. If the material holds more than one card's worth, say so. List the candidate cards, mark the ones already in the deck, and recommend which to make first: what other cards depend on, definitions before applications, frequent before rare. Make one card, never several.
4. Propose it:

   ```text
   FRONT: <one clear question or cue>
   BACK:  <the minimum complete answer>
   ```

5. Refine with the user: scope, angle, wording, or swapping front and back.
6. When the user approves the card, or hands over a finished one, append it as one line to the deck's file. Leave every existing line as it is. Then tell the user to import the file in Anki to pick it up.

## Changing an existing card

Anki matches an imported line to an existing card by its front. That decides what an edit does:

- **Changing the back** updates the card in place at the next import and keeps its review history.
- **Changing the front** makes Anki add the line as a new card. The old card stays in Anki, with its history, until the user deletes it there. When the user asks for a new front, make the change and say this plainly. Never change a front as a side effect of other work without asking first.

## A good card

- **Front:** one clear question or cue, so the learner knows exactly what is asked. Prefer "What does X do when Y?" or "What is the key difference between X and Z?" to "What is X?".
- **Back:** the minimum complete answer. Exact terms where they matter, plain words elsewhere, no filler.
- **One unit:** the whole back can be recalled from the front alone. If its parts are only loosely related, split it into separate cards.
- **Self-contained:** it makes sense without the source material.
