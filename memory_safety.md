# Memory Safety

Hen is a low-level language that aims at the core kinds of memory safety
defined by Google's research on the subject (below). Most checks happen
while compiling. Where a check must happen while the program runs, a
failed check [aborts](error_handling.md#aborts) the program instead of
letting it carry on with memory it can no longer trust.

## The five kinds of safety

The categories follow a
[Google research paper on memory safety](https://docs.google.com/viewerng/viewer?url=https://storage.googleapis.com/gweb-research2023-media/pubtools/7665.pdf).

| Kind | Protects against | How Hen does it |
|------|------------------|-----------------|
| Spatial | reading or writing past the end | checked at compile time when the size and index are known; otherwise a runtime check is done; an index outside the array [aborts](error_handling.md#aborts) |
| Type | treating memory as the wrong type | strongly typed; an invalid cast aborts; an explicit [`cast`](cast.md) is allowed and marked |
| Initialization | reading memory that was never set | every variable starts at [zero](variable.md#zero-by-default); leaving one unset is explicit, with `void{_}` |
| Temporal | using memory after it is freed | every [resource](resources.md) has one owner; moves, borrows and shares are proved while compiling |
| Data race | two threads touching the same memory | not a priority yet; left to the program's design |

## What the compiler tracks

For every pointer, the compiler knows what kind of memory it points at, how
it may be used, and whether it owns that memory.

| Memory | Example | Must be released |
|--------|---------|------------------|
| stack | `ptrof(x)` for a local `x` | no |
| binary, read-only | `@(.direct) ptrof("text")` | no |
| binary, read-write | a storage variable | no |
| heap | `mem.alloc`, or a heap allocator | yes: a [resource](resources.md) |

This tracking costs nothing in the finished program. To keep it in the
running program, use a [high-level type](high_level_types.md).

## Losing information

When a value is passed to a parameter that cannot hold everything the
compiler knows about it, that information would be lost. The compiler stops
with an error instead of losing it quietly.

There are two ways out:

1. **Change the parameter's type** so that nothing is lost, for example to
   a high-level type.
2. **Say that the loss is intended**, with `@(.reduce) cast`. This is the
   usual choice for an external procedure you cannot change.

```hen
external_write(@(.reduce) cast(px));    # -- the loss is on purpose
```

`.reduce` says in the code that information is dropped on purpose, so the
place is easy to find.

### Losses that are never allowed

Some information cannot be dropped, even with `@(.reduce) cast`. Making
constant or [read-only](pointer.md#constant-pointers-and-read-only-data)
data writable, or passing it where it is not known whether it is
read-only, is a compile error:

```hen
proc write_all as (^[data] p) {}

@(.ro) ^[data] text = ptrof(message);
write_all(@(.reduce) cast(text));    # -- compile error: read-only to writable
```

Nor can a [resource](resources.md) be turned into a plain value with
`@(.reduce)`. Give it up first, with `rsrc_leak` or `rsrc_release`:

```hen
%^void q = mem.alloc(64);
external_write(@(.reduce) cast(q));    # -- compile error: q is a resource
external_write(rsrc_leak(q));          # -- q is given up on purpose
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
- [Resources and Ownership](resources.md)
- [Pointers](pointer.md)
- [High-Level Types](high_level_types.md)
- [Casting](cast.md)
:::
