---
name: codebase-design
description: >-
  Shared vocabulary and checks for designing deep modules: a lot of behaviour
  behind a small interface, at a clean seam, testable through that interface.
  Use when designing or restructuring a module's interface, finding deepening
  opportunities, deciding where a seam goes, making code more testable,
  reviewing whether a module earns its keep, or when the agents file or another
  skill references deep-module vocabulary. Applies to functions, classes,
  packages, and tier-spanning slices.
---

# Codebase Design

Design deep modules: a lot of behaviour behind a small interface, at a clean seam, testable through that interface. The aim is leverage for callers, locality for maintainers, and testability for everyone.

## Glossary

Use these terms when depth or seams are the topic. They are a precision contract, not a ban on domain words: "component" is correct in React, "service" often is in backend code. Reach for them when the design conversation needs them.

**Module**: anything with an interface and an implementation. Scale-agnostic: a function, class, package, or tier-spanning slice. Avoid "unit", "component", "service" when the topic is depth or seams (too loaded).

**Interface**: everything a caller must know to use the module correctly. Types, but also invariants, ordering, error modes, required config, and performance characteristics. Avoid "API" and "signature" (too narrow; type-level only).

**Implementation**: the body of code inside a module.

**Depth**: leverage at the interface, behaviour per unit of interface a caller must learn. **Deep** means much behaviour behind a small interface. **Shallow** means the interface is nearly as complex as the implementation.

**Seam**: a place where behaviour can be altered without editing in that place; the location where an interface lives. Where the seam goes is a design decision separate from what sits behind it. Avoid "boundary" (overloaded with DDD's bounded context).

**Adapter**: a concrete thing that satisfies an interface at a seam. Describes role (which slot it fills), not substance (what is inside).

**Leverage**: what callers get from depth. More capability per unit of interface learned. One implementation pays back across N call sites and M tests.

**Locality**: what maintainers get from depth. Change, bugs, and verification concentrate in one place rather than spreading across callers.

## Principles

- **Depth is a property of the interface, not the implementation.** A deep module can be internally composed of small, swappable parts; they just are not part of the interface. Internal seams (private, used by the module's own tests) are fine.
- **Deletion test.** Imagine deleting the module. If complexity vanishes, it was a pass-through. If complexity reappears across N callers, it earned its keep.
- **Interface is the test surface.** Callers and tests cross the same seam. If a test has to reach past the interface, the module is probably the wrong shape.
- **One adapter is a hypothetical seam; two is a real one.** Do not introduce a seam unless something actually varies across it.

## Designing for testability

Good interfaces make testing natural.

1. **Accept dependencies, don't create them.**

   ```ts
   // Good
   function processOrder(order: Order, gateway: PaymentGateway) {}

   // Hard to test
   function processOrder(order: Order) {
     const gateway = new StripeGateway();
   }
   ```

2. **Return results, don't mutate inputs.** Prefer pure where cheap. When side effects are necessary, isolate them at a seam so the pure core stays testable.

   ```ts
   // Good
   function calculateDiscount(cart: Cart): Discount {}

   // Hard to test
   function applyDiscount(cart: Cart): void {
     cart.total -= discount;
   }
   ```

3. **Small surface area.** Fewer methods means fewer tests. Fewer params means simpler setup.

## Red flags

Each flag names something visible in code, what to do about it, and where the advice stops. Source: Ousterhout, *A Philosophy of Software Design* (2nd ed.).

**Structure**

- **Pass-through.** A method that only forwards its arguments to another with nearly the same signature, or a class whose interface mirrors another's. Remove the layer, or give it a different abstraction from the one below. Fine: a dispatcher that chooses an implementation, several implementations of one interface, a wrapper that adapts an external class you cannot change.
- **Split for size.** A helper called from one place that cannot be understood without reading its caller, or helpers that pass many values back and forth. Join them. A long function with a simple signature that reads in order is fine; extract only a subtask that stands alone.
- **Leaked knowledge.** The same fact (a file format, key names, a column order, a constant) written in two modules. Give it one owner and make the others ask.
- **Split by step order.** Modules cut along the order things run (load, then parse, then write) when each step needs the same knowledge. Cut by knowledge: fitting and applying a statistic, or encoding and decoding a format, belong together.
- **Special case inside a general mechanism.** A branch on a task or caller name inside shared code. Move the special part up to the caller or behind a hook the caller supplies.

**Interface**

- **A parameter the module could decide.** A required argument or configuration field that the module can compute, or that almost no caller changes. Compute it or default it, so the common call needs no options. Still expose what callers really vary.
- **Anonymous bundle.** A function returning a tuple or string-keyed dict whose parts the reader must guess. Return named fields. A pair with an obvious meaning is fine.
- **Hidden effect.** A constructor that does I/O, a function that changes its argument in place, or reliance on global state, undocumented. Remove the effect or state it in the interface comment.
- **Hard to describe.** If the interface comment cannot be both short and complete, or no precise name comes to mind, the module is doing several jobs or leaking its internals. Redesign before writing the body.

**Errors and special cases**

- **An error that could be a defined result.** Raising for input that has a natural answer: deleting something already absent, creating a directory that exists, an empty batch. Define the operation so the case is normal ("ensure it is absent"). Stop when the caller needs the information: do not hide a lost message or a shape mismatch.
- **Swallowed or scattered handling.** A broad `except` that continues past an error, or the same handler repeated at each call site. Let an error with no recovery stop the run with a clear message; handle a recoverable family once, near the top of the request or batch loop.
- **A flag plus repeated checks.** A state flag or a `None` checked in many places. Choose a representation in which the empty case flows through the normal path (an empty range, an all-ones mask).

**Comments**

- An interface comment says what a caller needs: behaviour, each argument with its units, shape or bounds, the result, side effects, errors. Nothing about internals.
- A comment inside the body says why. Delete a comment that a stranger could have written from the line below it.

## When designing or changing

- **Design it twice.** Before building a module with a non-trivial interface, sketch two different interfaces as signatures with one-line contracts, compare them from the caller's side, and choose. Minutes, not hours.
- **A change that needs a flag.** When a requested change can only be made by adding a flag, a special-case branch, or a copied block, say so and propose the small restructuring that would make the change natural, before doing either.

## Rejected framings

- **Depth as a ratio of implementation lines to interface lines (Ousterhout).** Rewards padding the implementation. Use depth-as-leverage instead.
- **Interface as the TypeScript `interface` keyword or a class's public methods.** Too narrow; interface here means every fact a caller must know.
- **"Boundary".** Overloaded with DDD's bounded context. Say seam or interface.
