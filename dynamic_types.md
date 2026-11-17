# Dynamic Types

Hen has **equivalent types**: two types for the same thing, one low-level
and one dynamic.

| Low-level type | Dynamic type | Is |
|----------------|--------------|----|
| `[sint]`       | `Array<sint>`   | an [array](array.md) |
| `^sint`        | `Pointer<sint>` | a [pointer](pointer.md) |

## Why two types

### Low-level types: what you see is what you get

A low-level type is exactly what it says. `[10 sint]` is
`10 * sizeof(sint)` bytes and nothing else, the same as in C.

While compiling, the compiler tracks extra information about it wherever it
can: the length, the element type and so on. It uses that information to
report an error when you do something unsafe. This is memory safety checked
at compile time.

But that information lives **inside the compiler**. It is not stored in the
program. Once the program is compiled, the compiler is no longer there to
help.

### Dynamic types: the information travels with the value

A dynamic type keeps that same information **in the compiled program**, next
to the value. Nothing is lost when the value leaves the code the compiler
could see, so safety continues at runtime.

Dynamic types are built in. They behave like
[structs](complex_types.md#struct).

## Using them together

Use the low-level type inside your code, where the compiler guarantees
safety during compilation. Use the dynamic type where the value is exported.

The two are **automatically interchangeable**. The compiler builds the code
that fills in the dynamic type for you.

```hen
[sint] x = {5};

proc Array<sint> {
    return x;    # -- auto conversion by the compiler
}
```

Dynamic types can be combined:

```hen
Pointer<sint> x;
Pointer<Array<sint>> y;
```

:::{warning}
You are allowed to export a low-level type such as `[10 sint] x;` directly.
Then you are on your own: keeping its use correct is your responsibility,
like C.
:::

:::{tip}
A simple rule: low-level types inside a module, dynamic types at its edge.
:::

## Choosing

| | Low-level type | Dynamic type |
|-|----------------|--------------|
| Size | exactly the data | the data plus tracking information |
| Safety checked | at compile time | at compile time and at runtime |
| Safe to export | no, you maintain it | yes |
| Best for | code inside a module | labels a module exports |

:::{note}
In this manual, "dynamic" always means a dynamic type. What happens while
the program is running is always called "runtime". See the
[Glossary](glossary.md).
:::

:::{seealso}
- [Static Arrays](array.md#exporting-an-array)
- [Pointers](pointer.md#the-dynamic-equivalent)
- [Modules](module.md)
:::

:::{admonition} To be written
:class: todo

- What each dynamic type stores.
- The full list of dynamic types.
- How exporting a label is written.
:::
