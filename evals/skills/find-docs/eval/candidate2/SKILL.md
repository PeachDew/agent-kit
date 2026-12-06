---
name: find-docs
description: How to fetch current documentation for a library, framework, SDK, API, CLI tool, or cloud service with the Context7 command-line tool. Load this when an answer or a fix depends on a specific version or on behaviour that may have changed recently (upgrades, migrations, deprecations, new releases), when debugging an error or surprising behaviour that comes from a library or tool, or when you are not sure of an API, option, or signature. Not needed for a familiar, stable API, or for refactoring, code review, business logic, and general programming concepts.
---

# Documentation lookup

Look a library up in its current documentation when memory is not good enough. The tool is the Context7 CLI, run through `npx` so nothing needs installing. It needs a shell and network access. Prefer it to a web search for library documentation.

## When to look up

- The answer or fix depends on a specific version, or on behaviour that may have changed recently: an upgrade, a migration, a deprecation, a new release.
- An error or surprising behaviour comes from a library or tool, and the cause is not plain from the code in front of you.
- You are not sure of an API, an option, or a signature.

For a familiar, stable API, answer from memory and say that the answer was not checked against the current documentation.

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
