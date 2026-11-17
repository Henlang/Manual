# Pointers

A pointer is an address to something else. It is an indirection: the pointer
does not hold the value, it holds where the value is.

A pointer type is written with `^` before the type it points to.

```hen
sint i = 5;
real r = 7;

^sint pi = ptrof(i);    # -- pointer to a sint
^real pr = ptrof(r);    # -- pointer to a real
```

`ptrof` gives the address of a variable.

:::{note}
A pointer is a [resource](other_types.md#rsrc-resources). The compiler tracks
it during compilation, and tracking for the running program can be built
around it with a [dynamic type](dynamic_types.md).
:::

## Typed pointers

The compiler tracks what a pointer points to, so it knows which conversions
are allowed. `pi` above is known to point to one integer.

Assigning one pointer to another passes the **address**. The types must
match:

```hen
pi = pr;    # -- compiler error: the address of a real given to a pointer
            # -- that expects an integer
```

## Dereferencing

A `:` after a pointer **dereferences** it: it means the value the pointer
points to, not the address.

```hen
pi: = pr:;    # -- allowed: a real value can be converted to an integer value
```

| Written   | Means |
|-----------|-------|
| `pi`      | the address held by `pi` |
| `pi:`     | the value that `pi` points to |

:::{admonition} Design note
:class: design

Whether plain assignment should pass the address or the value, and whether
dereference is spelled `pi:` or `pi.^`, is still being decided. The manual
shows the current design. See
[Design Notes](design_notes.md#pointer-assignment-passes-the-address).
:::

## Pointer to data

Pointing at a string creates the array and the pointer in one step.

```hen
^[data] x = "Hello World";
```

It is the same as creating a [static array](array.md), then taking its
address:

```hen
[data] y = "Hello World";
^[data] z = ptrof(y);
```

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

## The dynamic equivalent

A `^sint` is just an address. The compiler's knowledge about it exists only
during compilation. `Pointer` is the built-in dynamic equivalent, which keeps
that information in the running program.

```hen
Pointer<sint> x;
Pointer<Array<sint>> y;
```

:::{seealso}
- [Dynamic Types](dynamic_types.md) for `Pointer` and `Array`.
- [Static Arrays](array.md)
- [Special Types](other_types.md) for `void` and resources.
:::

:::{admonition} To be written
:class: todo

- What a pointer holds before it is given an address.
- Pointer arithmetic, if any.
- Pointers to struct members.
:::
