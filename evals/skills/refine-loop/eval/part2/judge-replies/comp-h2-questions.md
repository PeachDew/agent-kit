Two passages, X and Y, say much the same thing. Write five multiple-choice questions about facts that BOTH passages state, so either passage alone is enough to answer them. Each question has four options, A to D, exactly one correct. Reply with JSON only: [{"q": "...", "options": {"A": "...", "B": "...", "C": "...", "D": "..."}, "answer": "A"}]

Passage X:
1. **It is arbitrary.** No reasoning arrives at the answer: API signatures, CLI flags, key bindings, platform conventions, error codes.
2. **Blanking on it breaks flow.** The cost is the context switch and finding your place again, not the lookup.
3. **It will be needed repeatedly.** A one-time lookup gets looked up once.

Passage Y:
1. **It's arbitrary.** No amount of reasoning arrives at the answer. API signatures, CLI flags, key bindings, platform conventions, error codes. You either know it or you don't.
2. **Blanking on it breaks flow.** The cost isn't the lookup: it's the context-switch and the time to find your place again.
3. **You'll need it repeatedly.** One-time lookups get looked up once. Cards are for things you'll hit again and again.

=== REPLY ===
[{"q": "According to both passages, what is the first criterion describing the information in question?", "options": {"A": "It is complex", "B": "It is arbitrary", "C": "It is rarely used", "D": "It is easy to derive"}, "answer": "B"}, {"q": "Which of the following is listed as an example of arbitrary information in both passages?", "options": {"A": "Sorting algorithms", "B": "Design patterns", "C": "CLI flags", "D": "Mathematical proofs"}, "answer": "C"}, {"q": "According to both passages, what is the real cost of blanking on something?", "options": {"A": "The time spent on the lookup itself", "B": "The context switch and finding your place again", "C": "Losing the information permanently", "D": "Having to ask a colleague"}, "answer": "B"}, {"q": "What do both passages say happens when you blank on such information?", "options": {"A": "It breaks flow", "B": "It causes bugs", "C": "It improves memory", "D": "It speeds up learning"}, "answer": "A"}, {"q": "What do both passages say about a one-time lookup?", "options": {"A": "It should always be memorized", "B": "It gets looked up once", "C": "It is the most costly kind of lookup", "D": "It should be turned into a card"}, "answer": "B"}]
