Two passages, X and Y, say much the same thing. Write five multiple-choice questions about facts that BOTH passages state, so either passage alone is enough to answer them. Each question has four options, A to D, exactly one correct. Reply with JSON only: [{"q": "...", "options": {"A": "...", "B": "...", "C": "...", "D": "..."}, "answer": "A"}]

Passage X:
- **Front:** one clear question or cue. No ambiguous phrasing. The learner should know exactly what's being asked.
- **Back:** the minimum complete answer. No filler, no hedging. Exact terms when they matter; plain language when they don't.
- **Coherent:** the front should test something retrievable as a unit. If the answer has loosely related parts the learner can't recall together, flag it and suggest splitting.
- **Self-contained:** the card should make sense without external context.
- **Precision boundaries are the exception** to "understanding over rote labels": when conflating two terms causes real errors (latency vs throughput, concurrency vs parallelism), the exact distinction IS the card.

Passage Y:
- **Front:** one clear question or cue, so the learner knows exactly what is asked. Prefer "What does X do when Y?" or "What is the key difference between X and Z?" to "What is X?".
- **Back:** the minimum complete answer. Exact terms where they matter, plain words elsewhere, no filler.
- **One unit:** the whole back can be recalled from the front alone. If its parts are only loosely related, split it into separate cards.
- **Self-contained:** it makes sense without the source material.

=== REPLY ===
[{"q": "According to the guidelines, what should the front of a card contain?", "options": {"A": "Several related questions grouped together", "B": "One clear question or cue", "C": "A summary of the source material", "D": "The answer followed by a hint"}, "answer": "B"},
{"q": "What should the back of a card provide?", "options": {"A": "A detailed explanation with background context", "B": "Several alternative answers", "C": "The minimum complete answer", "D": "A reference to the source material"}, "answer": "C"},
{"q": "How should terminology be handled on the back of a card?", "options": {"A": "Always use exact technical terms", "B": "Always use plain language", "C": "Use exact terms where they matter and plain language elsewhere", "D": "Avoid terminology entirely"}, "answer": "C"},
{"q": "What should be done if the parts of an answer are only loosely related?", "options": {"A": "Split it into separate cards", "B": "Add more detail to connect them", "C": "Keep only the first part", "D": "Move them to the front of the card"}, "answer": "A"},
{"q": "What does it mean for a card to be self-contained?", "options": {"A": "It contains every fact about a topic", "B": "It makes sense without external context or source material", "C": "It has no back side", "D": "It links to related cards"}, "answer": "B"}]
