# Memory Safety

Hen lets you write low-level code and reach for high-level features when
you need them. It aims at the core kinds of memory safety that Google's
research on the subject defines (below). Hen also accepts that some errors
cannot be ruled out in a low-level language. So it provides built-in checkers that run during compile-time, if possible, or runtime, and
[aborts](error_handling.md#aborts) when a check fails, instead of carrying
on with memory it can no longer trust.

## The five kinds of safety

The categories follow a
[Google research paper on memory safety](https://docs.google.com/viewerng/viewer?url=https://storage.googleapis.com/gweb-research2023-media/pubtools/7665.pdf).

| Kind | Protects against | How Hen does it |
|------|------------------|-----------------|
| Spatial | reading or writing past the end | checked at compile time when the size and index are known; otherwise a runtime check is done; an index outside the array [aborts](error_handling.md#aborts) |
| Type | treating memory as the wrong type | strongly typed; an invalid cast aborts; an explicit [`cast`](cast.md) is allowed and marked |
| Initialization | reading memory that was never set | every variable starts at [zero](variable.md#zero-by-default); leaving one unset is explicit, with `void(_)` |
| Temporal | using memory after it is freed | every [resource](#resources) has one owner; moves and borrows are checked while compiling, and through the resource layer or `Pointer` while running |
| Data race | two threads touching the same memory | not a priority yet; left to the program's design |

## Resources

A **resource** is something the program acquires and must release: heap
memory, an open file, a port. In embedded code, a resource is often just a
number that stands for one.

Stack and binary memory are not resources. They are looked after already,
and the ownership rules below do not apply to them.

| Memory | Example | A resource |
|--------|---------|------------|
| stack | `ptrof(x)` for a local `x` | no |
| binary, read-only | `@(.direct) ptrof("text")` | no |
| binary, read-write | a storage variable | no |
| heap | memory from an allocator | yes |

Resource tracking is **not optional**. The language knows that a resource
is acquired and must be released, and it checks both, to rule out the bugs
C programs have with them: using memory after it is freed, freeing it
twice, and never freeing it.

### Declaring a resource

Pointers to heap memory are resources by themselves. Anything else, such
as a number from the operating system, is marked with `.rsrc`. Its
settings go inside it:

```hen
@(.rsrc(.rel_proc=sclose)) sint x = sopen();
```

| Setting | Means |
|---------|-------|
| `.rel_proc=proc` | the procedure that releases it |
| `.auto_rel` | release it automatically at the end of its scope |
| `.leak` | it is not released, on purpose |

A resource that is still held at the end of its scope, with neither
`.auto_rel` nor `.leak`, is a compile error.

### Moving and borrowing

A resource has exactly one **owner**. Assigning it **moves** it: the old
name can no longer be used. `rsrc_borrow` lends it without giving it away.

```hen
@(.rsrc(.rel_proc=sclose)) sint x = sopen();
sint y = x;                 # -- moved: y owns it now
sint z = rsrc_borrow(y);    # -- y still owns, z borrows
```

A borrow cannot release the resource, and cannot outlive its owner.
[Pointers](pointer.md#ownership-and-borrowing) follow the same rules.

### Resources as parameters

A parameter says what the procedure does with a resource:

| Written as | The procedure |
|------------|---------------|
| `@(.rsrc)`, or `@(.rsrc(.borrow))` | borrows it: uses it, never releases it. The default. |
| `@(.rsrc(.take))` | takes ownership: the argument is moved |
| `@(.rsrc(.maybe_rel))` | may release it; the caller must say afterwards |

```hen
proc keep as (@(.rsrc(.take)) sint r) {}
proc add as (@(.rsrc) sint r, sint n) {}

@(.rsrc(.rel_proc=sclose)) sint x = sopen();

add(x, 0x2);               # -- lent for the call
keep(rsrc_borrow(x));      # -- compile error: keep takes ownership
keep(x);                   # -- moved
add(x, 0x2);               # -- compile error: x was moved
```

### The resource layer

A Hen procedure never receives a resource bare. Every resource parameter
comes wrapped in a small **resource layer**, always, whatever the
optimizer does, so code built with and without optimization agrees. The
layer records whether the resource has been released:

```hen
struct {
    b001 freed;
    b001 indirection;    # -- whether addr points at another layer
    ^void addr;          # -- the resource itself, or the layer it came from
};
```

The layer lives on the caller's stack. It is only passed **down**, to
procedures that finish before the caller does, so it is always there when
they read it. A borrow that must be stored needs a
[`Pointer`](pointer.md#when-the-compiler-cannot-prove-it).

When the compiler can prove everything itself, the layer is never checked.
When it cannot, the layer is checked while the program runs, and a released
resource [aborts](error_handling.md#aborts) instead of being used.

Hen's C interface exports the layer as a struct, so C code can call these
procedures too.

:::{admonition} Design note
:class: design

The exact fields of the layer, and the type of `addr` when the resource is
a number, are open. See [Design Notes](design_notes.md#resources).
:::

### Foreign procedures

A procedure from another compiler, brought in with
[`# import label`](compiler_instructions.md#import-label), is **unsafe for
resources** unless its declaration says what it does with them. Passing a
resource to a parameter with no role is a compile error: Hen will not build
a program where a resource may have been released without anyone knowing.

When a foreign procedure *may* release a resource, mark the parameter
`.maybe_rel`. Afterwards, state what happened with
[`# resource`](compiler_instructions.md#resource). It generates code that
runs with the program, so the state can depend on a value only known
then, such as what the procedure returned:

```hen
# import label "ff": proc ff as (@(.rsrc(.maybe_rel)) sint) sint;

sint result = ff(x);
# resource x result == 1 ? released : active;

add(x, 0x55);    # -- aborts if x was released
```

The state is stored in the resource layer. Using `x` afterwards is checked
while the program runs, and [aborts](error_handling.md#aborts) if it was
released. Using it before any `# resource` is a compile error.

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
