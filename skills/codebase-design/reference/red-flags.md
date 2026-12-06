# More red flags

For a design review. Each names something visible in code, what to do about it, and where the advice stops. Source: Ousterhout, *A Philosophy of Software Design* (2nd ed.). The five in `SKILL.md` are the ones that changed what an agent wrote in this kit's evals; agents already found the ones below in review without being told.

- **Pass-through.** A method that only forwards its arguments to another with nearly the same signature, or a class whose interface mirrors another's. Remove the layer, or give it a different abstraction from the one below. Fine: a dispatcher that chooses an implementation, several implementations of one interface, a wrapper that adapts an external class that cannot be changed.
- **Leaked knowledge.** The same fact (a file format, key names, a column order, a constant) written in two modules. Give it one owner and make the others ask.
- **Split by step order.** Modules cut along the order things run (load, then parse, then write) when each step needs the same knowledge. Cut by knowledge: fitting and applying a statistic, or encoding and decoding a format, belong together.
- **A parameter the module could decide.** A required argument or configuration field that the module can compute, or that almost no caller changes. Compute it or default it, so the common call needs no options. Still expose what callers really vary.
- **Hidden effect.** A constructor that does I/O, a function that changes its argument in place, or reliance on global state, undocumented. Remove the effect or state it in the interface comment.
- **Hard to describe.** If the interface comment cannot be both short and complete, or no precise name comes to mind, the module is doing several jobs or leaking its internals. Redesign before writing the body.
- **A flag plus repeated checks.** A state flag or a `None` checked in many places. Choose a representation in which the empty case flows through the normal path (an empty range, an all-ones mask).
- **Comment repeats code.** An interface comment says what a caller needs: behaviour, each argument with its units, shape or bounds, the result, side effects, errors, and nothing about internals. A comment inside the body says why. Delete one a stranger could have written from the line below it.
