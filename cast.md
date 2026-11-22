# Casting

A cast turns a value of one type into another type. Hen has two ways to
write one.

| Written as | Kind | Does |
|------------|------|------|
| `Pos(d)`  | type cast | the plain conversion, only where the types are related |
| `cast(d)` | `cast` | the type cast, plus mapping by name, attributes, and unknown memory |

The target of `cast` is the type it is assigned to:

```hen
Pos p = cast(d);    # -- cast d to Pos
```

Where there is nothing to take the type from, give it as a
[template](template.md) argument:

```hen
var x = cast<sint>(y);
```

## Type casts

A type cast is written with the type's name, like a procedure call. It
works between related types, such as a struct and a struct it
[inherits](complex_types.md#inheriting-a-struct) from.

```hen
var MIN as s016(20);

Dim d;
Pos p = Pos(d);
```

## cast

`cast` does everything a type cast does, and more.

### Between structs that are not related

When one struct does not inherit from the other, a type cast fails, but
`cast` **maps** the members across.

```hen
type Dim2 as struct {
    sint x;
    sint y;
    real b;
    sint h;    # -- does not need to be in the same order
    bool c;
    sint w;
};

Dim2 d2;
Pos a = Pos(d2);     # -- compile error: the types are not related
Pos b = cast(d2);    # -- works: x and y are mapped by name and type
```

`cast` looks for each member of the target in this order:

1. **Name and type match.** This is always used when it is found.
2. **Type only.** Used when exactly one member has the right type. If more
   than one does, it is a compile error.
3. **Name only, with a different type.** Ignored if there are other
   options. A compile error if it is the only one.
4. **No match.** The cast fails with a compile error.

:::{warning}
A type-only match pairs members that do not share a name. Renaming a
member can quietly change what it is paired with. When the names should
match, check that they do.
:::

### Changing how a cast is done

Attributes on `cast` change how it works. A type cast does not take them.

```hen
sint x = 25;
real r = @(.from="data", .type="bitcasting") cast(x);
```

This casts `x` to `data` first, then from `data` to `real`. The bits are
kept as they are; only their type changes.

| Attribute | Means |
|-----------|-------|
| `.from` | the type to pass through on the way |
| `.type` | the kind of cast, such as `"bitcasting"` |

### Memory the compiler knows nothing about

`cast` also tells the compiler what unknown memory is. After that,
[you are the source of truth](pointer.md#telling-the-compiler-what-it-cannot-know).

```hen
^void px: = allocate_memory();
^[10 sint] py: = cast(px:);
```

:::{admonition} Design note
:class: design

Type-only matching, and the string values of `.from` and `.type`, are
under discussion. See [Design Notes](design_notes.md#casting-between-structs).
:::

:::{seealso}
- [Complex Types](complex_types.md#inheriting-a-struct) for `# inherit`.
- [Pointers](pointer.md#telling-the-compiler-what-it-cannot-know)
- [Procedures](procedure.md#writing-the-kind-out) for `proc ( )` and
  `coroutine ( )`.
:::

:::{admonition} To be written
:class: todo

- The full list of `.type` values.
- Casts between primitive types, and which are automatic.
:::
