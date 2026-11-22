# Pointers

A pointer is an address to something else. It is an indirection: the pointer
does not hold the value, it holds where the value is.

A pointer type is written with `^` before the type it points to. `ptrof`
gives the address of something.

```hen
sint x;
^sint px: = ptrof(x);    # -- px now points to x

px = 5;                  # -- x == 5
```

:::{note}
A pointer is a [resource](attribute.md#tracking-resources): the compiler tracks
it during compilation. To keep that tracking in the running program, use the
[high-level equivalent](#the-high-level-equivalent).
:::

## The pointer and its value

Pointers **dereference automatically**. Used on its own, a pointer's name
means the value it points to. A `:` after the name means the pointer itself:
the address.

| Written | Means |
|---------|-------|
| `px`    | the value that `px` points to |
| `px:`   | the address held by `px` |

This holds everywhere, **including when the pointer is declared**. Giving a
pointer its address is always written with `:`.

```hen
sint x;
sint y;

^sint px: = ptrof(x);
^sint py: = ptrof(y);

py = 7;         # -- y == 7
px = py;        # -- copies the value: x == 7

py: = px:;      # -- copies the address: py now points to x too
```

The space is optional, so `px: =` can be written `px :=`:

```hen
px := ptrof(y);    # -- px now points to y
```

:::{warning}
Forgetting the `:` is not a syntax error. `px = ptrof(y);` stores the address
of `y` *into whatever `px` points to*, which is almost never what you want.
The compiler rejects it when the types do not match.
:::

:::{admonition} Design note
:class: design

Automatic dereference replaces the earlier design, where `px` meant the
address and `px:` the value. See
[Design Notes](design_notes.md#pointers-dereference-automatically).
:::

## Typed pointers

The compiler tracks what a pointer points to, so it knows which conversions
are allowed.

```hen
sint i = 5;
real r = 7;

^sint pi: = ptrof(i);
^real pr: = ptrof(r);

pi = pr;      # -- allowed: a real value can be converted to an integer value
pi: = pr:;    # -- compiler error: the address of a real given to a pointer
              # -- that expects an integer
```

## Pointing at a value

`ptrof` also works on a value that is not in a variable. The compiler stores
the value in a temporary first.

```hen
^sint p: = ptrof(10);
```

is the same as

```hen
sint temp = 10;
^sint p: = ptrof(temp);
```

## Pointing at a string

Writing a string into an array copies it onto the stack. A pointer to the
array points at that copy.

```hen
[data] x = "Hello world";     # -- allocates space on the stack
^[data] p: = ptrof(x);        # -- points to that allocated space
```

`ptrof` on a string literal does the same thing in one step, by the rule
above: the string is copied into a temporary on the stack.

### Pointing into the binary

The string is also stored in the program's binary. To point straight at that
stored copy, with no copy on the stack, add the `.direct`
[attribute](attribute.md):

```hen
^[data] py: = @(.direct) ptrof("Hello World!");
```

The compiler tracks the difference:

```hen
^[data] px: = ptrof("Hello World!");
^[data] py: = @(.direct) ptrof("Hello World!");
```

| | `px` | `py` |
|-|------|------|
| Points to | a buffer on the stack | a section of the binary |
| Read | yes | yes |
| Write | yes | **no**: compile error |
| Size known | yes | yes |

:::{tip}
Use `.direct` for text you only read, such as messages and names. It saves
the copy and the stack space.
:::

:::{admonition} Design note
:class: design

`.direct` is a working name. See
[Design Notes](design_notes.md#naming-the-direct-attribute).
:::

## Arrays of unknown length

A pointer to an array carries the array's length when the length is known.
The brackets say how much you know.

| Written | Length |
|---------|--------|
| `^[5 sint]` | 5, stated by you |
| `^[_ sint]` | counted by the compiler from the values given |
| `^[? sint]` | unknown, stated by you |
| `^[sint]`   | whatever the compiler can track, which may be unknown |

```hen
^[? sint] x;    # -- explicitly saying the length is unknown
^[sint] y;      # -- no need to say: the compiler tracks what it can
```

When the length is unknown, the compiler rejects anything that depends on
it:

```hen
^[? sint] px: = allocate_memory();
px[2] = 10;     # -- compiler error: size unknown
```

## Telling the compiler what it cannot know

Memory from outside, such as an allocator, comes with no information. Use
`cast` to tell the compiler what it is.

```hen
^void px: = allocate_memory();    # -- memory may be allocated, the info is unknown
^[10 sint] py: = cast(px:);       # -- you state it is ten sint
```

:::{warning}
After a `cast`, **you are the source of truth**. The compiler believes you.
If the memory is not really ten `sint`, nothing will catch it.
:::

## Pointer to void

`^void` is a pointer to something unknown.

```hen
^void p;
```

:::{warning}
`^void` is high risk. The compiler does not know what it points to, so it
cannot check conversions or catch mistakes. Use a typed pointer whenever you
can.
:::

## Pointing at a fixed address

`# address` marks a number as a literal memory address. This is most useful
in embedded programming, where hardware lives at fixed addresses.

```hen
^void p: = # address 0x5588ff55;
```

:::{seealso}
[Compiler Instructions](compiler_instructions.md#address)
:::

## Pointer arithmetic

`offset` moves a pointer. Without a template argument it counts in bytes,
and you must give the exact number. With one, it counts in elements of that
type.

```hen
^[sint] pi  := # address 0xff;
^[sint] pi2 := offset(pi:, sizeof(sint));    # -- one sint further, in bytes
^[sint] pi3 := offset<sint>(pi:, 1);         # -- the same, in elements
```

`offset` works on arrays and structs as well:

```hen
[data] s = "Hello World";
# print offset(s, 1);    # -- e
```

:::{seealso}
[Templates](template.md) for the `<sint>` in `offset<sint>`.
:::

### Comparing pointers

Two pointers can be subtracted and compared.

| Written as | Gives |
|------------|-------|
| `p: - q:` | how far apart they are, always an `s064` |
| `p: < q:` | whether `p` comes first, always a `bool` |

```hen
s064 distance = end: - start:;
if start: < end: then copy();
```

### Pointers and integers

A pointer converts to an integer, and back:

```hen
u064 n = cast(p:);       # -- the address as a number
^sint q: = cast(n);      # -- and back to a pointer
```

## Losing information

The compiler tracks what kind of memory a pointer points at: the stack, the
heap, or the binary (read-only or read-write). If passing a pointer to a
parameter would lose that information, the compiler stops with an error.
Change the parameter's type, or use `cast` to say the loss is intended. See
[Memory Safety](memory_safety.md#losing-information).

## The high-level equivalent

A `^sint` is just an address. Everything the compiler knows about it exists
only during compilation. `Pointer` is the built-in
[high-level equivalent](high_level_types.md), which keeps that information in
the running program.

```hen
Pointer<sint> x;
Pointer<Array<sint>> y;
```

Converting a low-level pointer to a `Pointer` adds a runtime guard. Writing
through the read-only `py` from above is then caught while the program runs:

```hen
Pointer<Array<data>> pz: = py:;
Var pz2: = py:;                    # -- shortcut: Var always gives the high-level type
```

:::{seealso}
- [High-Level Types](high_level_types.md) for `Pointer`, `Array` and `Var`.
- [Static Arrays](array.md)
- [Attributes](attribute.md) for `.direct`.
:::

:::{admonition} To be written
:class: todo

- What a pointer holds before it is given an address.
- Pointers to struct members.
:::
