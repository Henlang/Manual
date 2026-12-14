# Introduction

## What is Hen?

Hen is a simple, modern, safe, low-level programming language for the work
C has always done: drivers, libraries, native applications and games.

Simple
: Syntax that reads left to right and says what it means.

Safe
: The compiler tracks memory and [resources](resources.md) while it
  compiles, and stops on what it cannot prove.

Low-level
: What you declare is what is stored. Nothing is added behind your back.

Modern
: Templates, error handling, coroutines and compile-time code are built in.

## A first look

```hen
# import module "io" as io;

# -- Types say exactly how big they are: s032 is a signed 32-bit integer.
proc sum as (s032 a, s032 b) s032 {
    return a + b;
}

proc main as () {
    s032 total;                    # -- starts at zero

    for 1..10 -> s032 i {
        total = sum(total, i);
    }

    if total > 50 then io.print(ptrof("big"));
}
```

:::{seealso}
- [Variables and Constants](variable.md) for declarations and zero
  initialization.
- [Primitive Types](primitive_types.md) for how names like `s032` are built.
- [Procedures](procedure.md) for `proc` and `main`.
:::

## How to read this manual

Each page covers one part of the language. Colored boxes carry the same
meaning everywhere:

:::{note}
Extra detail that is useful but not essential.
:::

:::{tip}
A recommended way of doing something.
:::

:::{warning}
Something that can cause bugs or surprise you.
:::

:::{admonition} Design note
:class: design

A part of the language that is still being decided. The details are in
[Design Notes](design_notes.md).
:::
