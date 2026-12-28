# Memory Safety

Hen is a low-level language that aims at the core kinds of memory safety
defined by Google's research on the subject (below). Most checks happen
while compiling. Where the compiler cannot prove something, the
[hidden cell](high_level_types.md#the-hidden-cell) of a high-level value
lets it be checked while the program runs. A failed check
[aborts](error_handling.md#aborts) the program instead of letting it carry
on with memory it can no longer trust.

## The five kinds of safety

The categories follow a
[Google research paper on memory safety](https://docs.google.com/viewerng/viewer?url=https://storage.googleapis.com/gweb-research2023-media/pubtools/7665.pdf).

| Kind | Protects against | How Hen does it |
|------|------------------|-----------------|
| Spatial | reading or writing past the end | checked at compile time when the size and index are known; otherwise a runtime check is done; an index outside the array [aborts](error_handling.md#aborts) |
| Type | treating memory as the wrong type | strongly typed; an invalid cast aborts; an explicit [`cast`](cast.md) is allowed and marked |
| Initialization | reading memory that was never set | every variable starts at [zero](variable.md#zero-by-default); leaving one unset is explicit, with `void{_}` |
| Temporal | using memory after it is freed | every [resource](resources.md) has one owner, and shares never reach above it; proved while compiling, or checked through the hidden cell while running |
| Data race | two threads touching the same memory | Hen does not start threads; `@(.atomic)` globals are read and written atomically, a thread procedure reaches only its parameters and `@(.atomic)` globals, and other sharing is left to the program's design ([Threads](procedure.md#threads)); [interrupts](#interrupts) are covered |

## What the compiler tracks

For every pointer, the compiler knows what kind of memory it points at, how
it may be used, and whether it owns that memory.

| Memory | Example | Must be released |
|--------|---------|------------------|
| stack | `ptrof(x)` for a local `x` | no |
| binary, read-only | `@(.direct) ptrof("text")` | no |
| binary, read-write | a storage variable | no |
| heap | `mem.alloc`, or a heap allocator | yes: a [resource](resources.md) |

What the compiler proves costs nothing in the finished program. What it
cannot prove is kept in the [hidden cell](high_level_types.md#the-hidden-cell)
of a high-level value, and checked while running. A
[`Raw`](high_level_types.md#raw-the-c-layout) value has no cell: what
cannot be proved about it is a compile error.

## Losing information

When a value is passed to a parameter that cannot hold everything the
compiler knows about it, that information would be lost. The compiler stops
with an error instead of losing it quietly.

There are two ways out:

1. **Change the parameter's type** so that nothing is lost.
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

## Interrupts

On a microcontroller, a hardware interrupt can stop the code between any
two instructions and run a handler. A write that takes several
instructions, such as a 32-bit value on a 16-bit CPU, `count++`, or a
struct update, can then be seen half done, or lost.

A procedure that handles an interrupt is marked `@(.interrupt)`. It can
only use resources given to it as shares. Code that touches one of those
outside the handler must do it with interrupts off, between two
instructions:

```hen
proc on_tick as @(.interrupt) (@(.share_rw) %Counter c) { c^.n++; }

# interrupt off begin;
total = counter^.n;            # -- the handler cannot run in between
counter^.n = 0;
# interrupt off end;

counter^.n = 0;                # -- compile error: shared with on_tick, outside a block
```

- Every `begin` has its `end` on every path out: a `return`, an error, a
  `break`. A path that leaves without it is a compile error.
- `end` puts back the state from before `begin`, so a block inside
  another, or in a procedure called from one, does not turn interrupts
  on too early.
- The platform says how interrupts are turned off; Hen only marks where.

:::{note}
`# interrupt off` is not implemented yet: `henc` reads it and warns, and
interrupts stay on.
:::

### Atomic types

A value that the hardware can read or write in one step can be
`@(.atomic)` instead, and needs no block:

```hen
@(.atomic) u032 ticks;    # -- each read and each write is one step
ticks = 0;
```

`@(.atomic)` globals of integer or data widths 8, 16, 32 or 64 bits emit
real atomic loads and stores (sequentially consistent). Any other width is
a compile error on this platform.

:::{note}
`@(.atomic)` is not fully implemented yet: `ticks++` and `ticks += 1` are a
read, then a write, and `henc` warns. When two handlers or threads both
change the same variable, one change can be lost; with one writer it cannot.
:::

## What is not covered

Hen does not start threads: a library does. A procedure marked `@(.thread)`
is the entry point run inside a thread (like Java's `Runnable`); it may
reach only its parameters and `@(.atomic)` globals, and resources reach it
only through thread shares. Data races on other shared memory are left to
the program's design.

:::{seealso}
- [Resources and Ownership](resources.md)
- [Pointers](pointer.md)
- [High-Level Types](high_level_types.md)
- [Casting](cast.md)
:::
