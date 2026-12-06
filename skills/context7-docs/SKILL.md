---
name: context7-docs
description: How to fetch documentation for a library, framework, SDK, API, CLI tool, or cloud service with the Context7 command-line tool, including the documentation of one specific version. Load when the user asks to check or look up documentation, or names Context7. Not needed to answer from memory or to check code by running it.
---

# Documentation lookup

Fetch a library's documentation with the Context7 CLI, run through `npx` so nothing needs installing. It needs a shell and network access.

Use it when the user asks for the documentation to be checked. Running the code against the installed library is the stronger check of whether something works; the documentation is for what cannot be run, and for a version other than the one installed.

## Steps

1. Resolve the library to an ID:

   ```bash
   npx ctx7@latest library "<name>" "<the user's question>"
   ```

   Skip this step only when the user gives an ID in the form `/org/project` or `/org/project/version`.

2. Pick one result: exact name match first, then the description that fits the question, then more code snippets, High or Medium source reputation, and a higher benchmark score. Prefer the official package to a fork. When the user names a version, use the matching `/org/project/version` ID from the output.

3. Fetch the documentation:

   ```bash
   npx ctx7@latest docs <libraryId> "<the user's question>"
   ```

4. Answer from what was fetched. Say which library and version the answer is for.

Run at most three of these commands for one question. After three, answer from the best result so far.

## Getting good results

- Use the official name with its punctuation: "Next.js", not "nextjs". If the results look wrong, try another spelling before changing the question.
- Pass the full question as the query, not a keyword: "How to set up JWT authentication in Express.js", not "auth".
- One topic per query. For a question that spans several topics, run one `docs` command per topic, unless the question is how the topics interact.
- Never put keys, passwords, personal data, or proprietary code in a query. Queries go to an outside service.

## When the lookup fails

- Quota error ("Monthly quota reached", "quota exceeded"): tell the user, and suggest `npx ctx7@latest login` or setting `CONTEXT7_API_KEY`.
- No shell, no network, or no matching library: say that the documentation could not be fetched, and why.

In both cases, label an answer from memory as possibly out of date. Never fall back silently.
