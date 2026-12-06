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

## Rejected framings

- **Depth as a ratio of implementation lines to interface lines (Ousterhout).** Rewards padding the implementation. Use depth-as-leverage instead.
- **Interface as the TypeScript `interface` keyword or a class's public methods.** Too narrow; interface here means every fact a caller must know.
- **"Boundary".** Overloaded with DDD's bounded context. Say seam or interface.
