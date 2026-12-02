# High-Level Types

Hen has **equivalent types**: two types for the same thing, one low-level
and one high-level.

| Low-level type | High-level type | Is |
|----------------|-----------------|----|
| `[sint]`       | `Array<sint>`   | an [array](array.md) |
| `^sint`        | `Pointer<sint>` | a [pointer](pointer.md) |
| `%sint`        | `Resource<sint>` | a [resource](resources.md) |
| `sint`, `real` | `Number<sint>`, `Number<real>` | a number, checked for [overflow](operator.md#integer-overflow) in every build; an integer can wrap with `.wrap` |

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
[structs](struct.md).

Not every high-level type has a low-level equivalent:

| Type | Is |
|------|----|
| `ArrayView` | a view into an array: `pos` and `len` |
| `Allocator` | a memory allocator; see [Allocators](allocator.md) |
| `Error` | an error, with a hidden "was returned" flag; see [Error Handling](error_handling.md) |
| `Anything` | a pointer to a value of any type, that knows the type; see [below](#anything-a-pointer-to-any-type) |

```hen
[data] s = "Hello World";
ArrayView v = s;    # -- auto conversion: a view of the whole array
```

A [coroutine](procedure.md#coroutines) is a high-level procedure.

## Pointer

`Pointer<T>` is a pointer that keeps its **pointer information** in the
running program: the kind of memory it points at, the size, and the unit
size. Reading past the end, or writing read-only memory, is then caught
while the program runs, even in code the compiler never saw.

```hen
^[data] py = @(.direct) ptrof("Hello World!");

Pointer<Array<data>> pz = py;
Var pz2 = py;    # -- the same: Var always gives the high-level type
```

`Pointer` does not record ownership. That is the job of
[`Resource`](resources.md#runtime-state-resource), and the two combine:
`Resource<Pointer<sint>>` is a pointer with both.

### Giving an array its length

When the length is only known while the program runs, give it to `Array`
in brackets, after the type:

```hen
u064 n = count_items();
Pointer<Array<sint>(n)> list = @(.trust) cast(mem.alloc(n * sizeof(sint)));
```

`Array` takes the value of `n` when `list` is made. Changing `n` afterwards
does not change the length; [growing it](resources.md#growing-a-resource)
does. When the compiler can count the length itself, as from a static
array, the brackets are left out: `Pointer<Array<data>> pz = py;`.

## Anything: a pointer to any type

`Anything` points at a value of **any** type, and remembers which type it
is. It is like `any` in other languages: a union with no list of members,
that can be checked while the program runs.

```hen
Ferrari f = ();
Car c = ();

Anything o = ptrof(f);
```

An `Anything` only ever holds a pointer.

### Getting the value back

`is` tests the type, **while the program runs**:

```hen
if o is Ferrari {
    ^Ferrari f^ = o;
}
```

Taking the pointer back out is checked as well. If `o` does not point at a
`Ferrari`, `^Ferrari f^ = o;` [aborts](error_handling.md#aborts).

`which` tests several types at once:

```hen
which o
when is Ferrari {
    ^Ferrari f^ = o;
}
when is Car {
    ^Car c^ = o;
};
```

Without an `else`, a `which` on an `Anything` that matches no `when`
aborts, as a [`which` that gives a value](control_flow.md#choosing-a-value-set)
does. Give an `else`, or test with `if`, to handle it yourself.

### How a type is recognised

Every type has a **type id**: a 256-bit hash of its full path, made of
the project name, the module and the type. Template arguments are part of
the path, so `Box<sint>` and `Box<real>` have different ids.

The hash is not stored in the `Anything`. The compiler writes one read-only
record per type, holding its hash and full name, and an `Anything` holds a
pointer to that record beside the pointer to the value: two pointers in
all. Records from every module and library are merged into one, so each
type has exactly one record in the program. Checks compare hashes, so they
also work across binaries.

### The project name

The project name is set in the [command file](platform.md#a-command-file).
Write it like a JavaScript package name:

```text
--project authorname.projectname
--project companyname.projectname
--project com.website.projectname
```

:::{warning}
The project name **must be unique**: two libraries with the same project,
module and type names would have the same type ids. Changing the project
name changes every type id, and can break binaries built before.
:::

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

:::{warning}
You are allowed to export a low-level type such as `[10 sint] x;` directly.
Then you are on your own: keeping its use correct is your responsibility,
like C.
:::

:::{tip}
A simple rule: low-level types inside a module, high-level types at its
edge.
:::

For one block only, a [re-declaration cast](cast.md#re-declaration-cast)
turns a variable into its high-level type until the end of the scope:
`Var: list;` gives `list` runtime checks there, and the plain type
everywhere else.

## var and Var

Both infer the type from the value. They differ in which kind of type they
give.

| Keyword | Gives |
|---------|-------|
| `var`   | the exact type of the value, low-level or high-level |
| `Var`   | always the high-level type |

```hen
var x = 100;          # -- the exact type of 100

^[data] py = @(.direct) ptrof("Hello World!");
Var pz = py;        # -- Pointer<Array<data>>, with runtime guards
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
- How exporting a label is written.
:::
