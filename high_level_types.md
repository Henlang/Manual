# High-Level Types

Hen has **equivalent types**: two types for the same thing, one low-level
and one high-level.

| Low-level type | High-level type | Is |
|----------------|-----------------|----|
| `[sint]`       | `Array<sint>`   | an [array](array.md) |
| `^sint`        | `Pointer<sint>` | a [pointer](pointer.md) |

## Why two types

### Low-level types: what you see is what you get

A low-level type is exactly what it says. `[10 sint]` is
`10 * sizeof(sint)` bytes and nothing else, the same as in C.

While compiling, the compiler tracks extra information about it wherever it
can: the length, the element type, whether it can be written, and so on. It
uses that information to report an error when you do something unsafe. This
is memory safety checked at compile time.

But that information lives **inside the compiler**. It is not stored in the
program. Once the program is compiled, the compiler is no longer there to
help.

### High-level types: the information travels with the value

A high-level type keeps that same information **in the compiled program**,
next to the value. Nothing is lost when the value leaves the code the
compiler could see, and safety is checked dynamically, at runtime, as well.

High-level types are built in. They behave like
[structs](complex_types.md#struct).

Not every high-level type has a low-level equivalent:

| Type | Is |
|------|----|
| `ArrayView` | a view into an array: an offset and a length |
| `Allocator` | a memory allocator; see [Automations](automation.md#building-on-a-built-in-allocator) |
| `Error` | an error, with a hidden "was returned" flag; see [Error Handling](error_handling.md) |

```hen
[data] s = "Hello World";
ArrayView v = s;    # -- auto conversion: a view of the whole array
```
 A
[coroutine](procedure.md#coroutines) is a high-level procedure.

## Using them together

Use the low-level type inside your code, where the compiler guarantees
safety during compilation. Use the high-level type where the value is
exported.

The two are **automatically interchangeable**. The compiler builds the code
that fills in the high-level type for you.

```hen
[sint] x = {5};

proc get as () Array<sint> {
    return x;    # -- auto conversion by the compiler
}
```

High-level types can be combined:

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
A simple rule: low-level types inside a module, high-level types at its
edge.
:::

## var and Var

Both infer the type from the value. They differ in which kind of type they
give.

| Keyword | Gives |
|---------|-------|
| `var`   | the exact type of the value, low-level or high-level |
| `Var`   | always the high-level type |

```hen
var x = 100;          # -- the exact type of 100

^[data] py: = @(.direct) ptrof("Hello World!");
Var pz: = py:;        # -- Pointer<Array<data>>, with runtime guards
```

## The cost

High-level types cost extra CPU time and memory: the tracking information
has to be stored and checked.

:::{note}
Using a high-level type does not always mean paying that cost. Under the
hood the compiler may keep using the low-level type and convert only when it
decides it is necessary, for example when the value is exported.
:::

## Choosing

| | Low-level type | High-level type |
|-|----------------|-----------------|
| Size | exactly the data | the data plus tracking information |
| Safety checked | at compile time | at compile time and at runtime |
| Speed | as fast as the data | extra checks |
| Safe to export | no, you maintain it | yes |
| Best for | code inside a module | labels a module exports |

:::{seealso}
- [Static Arrays](array.md#exporting-an-array)
- [Pointers](pointer.md#the-high-level-equivalent)
- [Variables](variable.md#type-inference)
- [Modules](module.md)
:::

:::{admonition} To be written
:class: todo

- What each high-level type stores.
- The full list of high-level types.
- What `Allocator` requires of an allocator.
- How exporting a label is written.
:::
