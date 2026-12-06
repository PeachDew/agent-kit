---
name: codebase-design
description: >-
  Checks for the shape of code about to be written or changed: what a module
  exposes, what it returns, how it reports errors, and where a special case
  goes. Load this before writing a new module, class, or public function,
  however small, and before adding behaviour or an option to shared code: it
  changes what the code returns and how it handles errors. Also use when
  proposing, reviewing, or restructuring an interface. Not needed for a fix
  that leaves the interface unchanged.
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

## Red flags when writing or changing code

Each names something visible in code, what to do instead, and where the advice stops.

- **Anonymous bundle.** A function returning a tuple or string-keyed dict whose parts the reader must guess. Return a small named type. A pair with an obvious meaning is fine.
- **An error that could be a defined result.** Raising for input that has a natural answer: loading when nothing was saved yet, deleting something already absent, an empty batch. Define the operation so the case is normal and say so in the interface comment. Stop when the caller needs the information: do not hide a lost message or a shape mismatch.
- **Scattered or swallowed handling.** The same handler at each call site, or a broad `except` that continues past an error. Let an error with no recovery stop the run with a clear message; handle a recoverable family once, near the top.
- **Split for size.** A helper called from one place that cannot be understood without reading its caller. Keep it inline. A long function with a simple signature that reads in order is fine; extract only a subtask that stands alone.
- **Special case inside shared code.** A branch on a task or caller name inside a general mechanism. Keep the special part with the caller and pass it in, as a parameter or a hook, and say why in the reply.

When asked to propose or design an interface, sketch two different interfaces as signatures with one-line contracts, compare them from the caller's side, and recommend one.

More flags, for a design review: [reference/red-flags.md](reference/red-flags.md).

## Rejected framings

- **Depth as a ratio of implementation lines to interface lines (Ousterhout).** Rewards padding the implementation. Use depth-as-leverage instead.
- **Interface as the TypeScript `interface` keyword or a class's public methods.** Too narrow; interface here means every fact a caller must know.
- **"Boundary".** Overloaded with DDD's bounded context. Say seam or interface.
