# Structs

A struct (structure, or group) holds several members together. Each member
has its own storage.

```hen
struct {
    s032 i;
    r032 j;
};
```

A struct is laid out in memory in the order its members are declared.

| Kind | Holds | Page |
|------|-------|------|
| `struct` | several members at once, each with its own storage | this page |
| `union` | one of its members at a time; they share the storage | [Unions](union.md) |
| `enum` | one value from a set of allowed values | [Enums](enum.md) |

## Several members at once

Members of the same type can share one declaration:

```hen
type Color as struct { real r, g, b, a; };
```

## Unnamed members

A member can be left without a name, written `_` or with the type alone.
It is reached through [destructuring](destructuring.md#unnamed-members).

```hen
struct {
    bool choice;
    real _;
    sint;      # -- the same, short form
} n;
```

A struct or union written in place is different: when it has no name, its
members are reached as if they were the outer struct's.

```hen
type Event as struct {
    s032 id;
    struct { s032 x; s032 y; };
    union { s032 key; r032 wheel; };
};

main {
    Event e;
    e.x = 3;       # -- in the struct with no name
    e.key = 27;    # -- in the union with no name
}
```

No two members may have the same name, those counted too.

## Packing and alignment

By default the compiler lays out a struct the way the platform prefers,
with padding between members where needed. Attributes change that.

```hen
@(.pack) struct {        # -- no padding between members
    s032;
    s064;
} x;

@(.align=16) struct {    # -- the struct starts on a 16-byte boundary
    s032;
    s064;
} y;
```

## Bit fields

Hen has [types smaller than a byte](primitive_types.md#sub-byte-integers):
integers, booleans and data.
When several of them sit next to each other in a struct, the compiler
squeezes them into as few bytes as it can, and does the bit work for you.

```hen
type Flags as struct {
    b001 ready;
    s003 mode;
    s004 level;
};

main {
    sizeof(Flags);    # -- 1 byte

    Flags f;
    f.ready = true;    # -- masking and shifting done under the hood
}
```

The **first member goes in the lowest bits**. In `Flags`, `ready` is bit 0,
`mode` bits 1 to 3, and `level` bits 4 to 7. That makes a struct like this
safe to lay over a hardware register.

A bit field has no address of its own, so `ptrof(f.mode)` is a compile
error.

### Bit-field blocks

A **bit-field block** gives its allocation unit explicitly:

```hen
type Bits as struct {
    u008 a;
    u032 {
        u003 b;
        u005 c;
    };
};

type Reg as struct {
    u032 {
        u003 b;
        u005 c;
    } x;
};
```

- The outer type is the storage unit: an integer or data type of 8, 16, 32
  or 64 bits. It sets the unit's width and alignment.
- Each entry is a name and a type: a sub-byte type (1 to 7 bits), an integer
  such as `u008`, or a [wider bit field](#wider-bit-fields). The sum of widths
  may be less than the outer width (the rest is padding); more is a compile
  error. Entries are laid out from the low bits up, in declaration order.
- The `;` after the closing `}` and after each entry is required.
- The block name `x` is optional. When written, `x` is the whole storage
  value (for example `r.x = 0x12345678`); without a name there is no storage
  name.
- Fields are accessed directly, never through the block name: `bits.b`,
  `bits.c` (not `bits.x.b`). `bits.x` is the whole unit.
- `@(.pack)` on the enclosing struct lowers the unit's alignment to 1, as C
  packed bit fields do; the unit still occupies the outer type's width.
- Initialize either the storage or the fields (some or all), never both.
  The rest start at `0`. In a struct, bit-field members are ordinary
  struct members and take the dot like any other member:
  `Reg r = { .b = 2, .c = 3 }`, `Reg r = { .x = 0x2a }`. In a standalone
  block's own initializer the fields are written without dots:
  `x = { b = 2, c = 2 }`.

A standalone block declares its storage and field names as variables in the
same scope, inside a procedure:

```hen
u032 {
    u003 b;
    u005 c;
} x = { b = 2, c = 2 };
# -- or: ... x = 0x2a;
x = 0x12345678;   # -- the whole storage
b = 1;            # -- a field; the other bits are kept
```

A standalone block requires the storage name `x`; an unnamed standalone
block is an error. A standalone block at the top of a module is not made
yet.

### Wider bit fields

`type(...)` makes an integer of a size that has no name of its own. Its size
is that of its parts **added** together:

```hen
type Instance as Raw<struct> {
    u032 {
        type(u016 u008) index;    # -- 16 + 8 = 24 bits
        u008 mask;                # -- the other 8
    };
};

type Color as Raw<struct> {
    u032 {
        type(u008 u003) r, g;     # -- 11 bits each
        type(u008 u002) b;        # -- 10 bits
    };
};
```

- The parts are integers only, all signed or all unsigned.
- The larger part comes first.
- It is at most 64 bits, and must fit in the block.
- A size that has a name is written with it: `u016`, not `type(u008 u008)`.
- It is written only in a bit-field block.

A value that does not fit is an error while compiling, or aborts while the
program runs, as with any other integer.

## Naming a struct

`type` gives a struct a name. See [Type names](variable.md#type-names).

```hen
type Pos as struct { sint x; sint y; };

main {
    Pos p;
    p.x = 10;

    Pos q = {5};    # -- too few values: y is 0
}
```

## Opaque types

`{?}` in place of the members declares a struct (or union) whose members
are not known here: an **opaque** type, as a C struct that is declared
and never defined. It is used only through a pointer.

```hen
type Window as struct {?};
proc open_window as () Raw<^Window>;          # -- fine: a pointer to one
Raw<^Window> w = open_window();
```

Outside the module that knows its members, an opaque type cannot be:

| Use | Example |
|-----|---------|
| a variable | `Window w;` |
| a member | `type T as struct { Window w; };` |
| a parameter or a result | `proc f as (Window w)`, `proc g as () Window` |
| followed through a pointer | `w^`, `w^.width` |
| measured | `sizeof(Window)`, `alignof(Window)` |

A type whose members a module knows can still be opaque to everyone
else: export it with
[`!(.make(.opaque))`](module.md#modules-inside-modules). In a
[.henc](libraries.md) it is written `struct {?}`.
[heni](heni.md) writes `{?}` for a C struct declared and never defined.

## Structs inside structs

A struct can hold another struct as a member. Its members are reached
through the member's name.

```hen
struct {
    Pos p;
    sint w;
    sint h;
} size;

size.p.x = 0;
```

## Inheriting a struct

`# inherit` places the members of another struct **directly** inside this
one. There is no member name in between.

```hen
struct {
    # inherit Pos;
    sint w;
    sint h;
} size;

size.x = 0;    # -- x comes from Pos
```

A struct can inherit several others, anywhere among its own members:

```hen
type Dim as struct {
    # inherit Pos;
    real b;
    # inherit Size;
    bool c;
};
```

`Dim` holds `x`, `y`, `b`, `w`, `h` and `c`, in that order. Two
inherited structs with a member of the same name are a compile error.

### Naming a base type

The first struct to inherit can be written after `as`, in place of
`struct`. These two are the same:

```hen
type MyError as Error {
    sint id;
};

type MyError as struct {
    # inherit Error;
    sint id;
};
```

The base type goes in as if `# inherit` were the first member. Only one type
can be written this way. Any others use `# inherit`.

The base can be a union or a template too:

```hen
type U as SomeUnion { sint extra; };
type B as Box<sint> { sint extra; };
```

### Casting to an inherited type

A struct can be [cast](cast.md) to any type it inherits from. The compiler
knows where the inherited members sit, and picks them out.

```hen
Dim d;
Pos p = cast(d);     # -- or Pos(d)
Size s = cast(d);    # -- or Size(d)
```

:::{note}
`# inherit` is not inheritance as in object-oriented languages. Nothing is
looked up at runtime. It copies the members in, and the compiler remembers
where they came from.
:::


:::{seealso}
- [Unions](union.md)
- [Destructuring](destructuring.md) for taking a struct apart.
- [Casting](cast.md) for casting between structs that are not related.
- [Procedure Automations](automation.md#no-objects) for procedures that act on a struct.
- [Attributes](attribute.md) for `.pack` and `.align`.
:::
