# Memory Safety

Hen lets you write low-level code and reach for high-level features when
you need them. It does not pretend that unsafe things never happen. Losing
information and casting from the unknown cannot always be avoided.
Instead, Hen **marks where they happen**, so that when there is a bug, you
know where to look.

## The five kinds of safety

The categories follow a
[Google research paper on memory safety](https://docs.google.com/viewerng/viewer?url=https://storage.googleapis.com/gweb-research2023-media/pubtools/7665.pdf).

| Kind | Protects against | How Hen does it |
|------|------------------|-----------------|
| Spatial | reading or writing past the end | checked at compile time when the size and index are known; guarded at runtime by converting to [`Array`](high_level_types.md) |
| Type | treating memory as the wrong type | strongly typed; an invalid cast panics; an explicit [`cast`](cast.md) is allowed and marked |
| Initialization | reading memory that was never set | every variable starts at [zero](variable.md#zero-by-default); leaving one unset is explicit, with `void(_)` |
| Temporal | using memory after it is freed | the compiler tracks use and use after free; rules on pointers prevent the common mistakes |
| Data race | two threads touching the same memory | not a priority yet; left to the program's design |

## Resources and pointers

Hen has a resource management system, and [pointers](pointer.md) are built
on top of it. For every pointer, the compiler tracks **what kind of memory**
it points at, how it may be used, and whether it can be freed.

| Memory | Example |
|--------|---------|
| stack | `ptrof(x)` for a local `x` |
| heap | memory from an allocator |
| binary, read-only | `@(.direct) ptrof("text")` |
| binary, read-write | a storage variable |

## Losing information

When a value is passed to a parameter that cannot hold everything the
compiler knows about it, that information would be lost. The compiler stops
with an error instead of losing it quietly.

There are two ways out:

1. **Change the parameter's type** so that nothing is lost, for example to
   a high-level type.
2. **Say that the loss is intended**, with `cast`. This is the usual choice
   for an external procedure you cannot change.

```hen
external_write(cast(px:));    # -- the loss is on purpose
```

:::{warning}
After an explicit loss, you are responsible for what was lost. These are
the points to look at first when hunting a bug.
:::

## What is not covered

Data-race safety is not a goal for now. Synchronising threads is left to
coding conventions and the program's architecture. The discussion stays
open, in case Hen finds good ways to help.

Hen has no atomics yet either. For now they come from libraries. When Hen
supports them, it will probably be through attributes or compiler
instructions.

:::{seealso}
- [Pointers](pointer.md)
- [High-Level Types](high_level_types.md)
- [Casting](cast.md)
- [Attributes](attribute.md#tracking-resources)
:::
