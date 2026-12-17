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
It can only be reached through [destructuring](destructuring.md#unnamed-members).

```hen
struct {
    bool choice;
    real _;
    sint;      # -- the same, short form
} n;
```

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

sizeof(Flags);    # -- 1 byte

Flags f;
f.ready = true;    # -- masking and shifting done under the hood
```

The **first member goes in the lowest bits**. In `Flags`, `ready` is bit 0,
`mode` bits 1 to 3, and `level` bits 4 to 7. That makes a struct like this
safe to lay over a hardware register.

A bit field has no address of its own, so `ptrof(f.mode)` is a compile
error.

## Naming a struct

`type` gives a struct a name. See [Type names](variable.md#type-names).

```hen
type Pos as struct { sint x; sint y; };

Pos p;
p.x = 10;

Pos q = {5};    # -- too few values: y is 0
```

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

:::{admonition} To be written
:class: todo

- What happens when two inherited structs have a member with the same name.
:::

:::{seealso}
- [Unions](union.md)
- [Destructuring](destructuring.md) for taking a struct apart.
- [Casting](cast.md) for casting between structs that are not related.
- [Procedure Automations](automation.md#no-objects) for procedures that act on a struct.
- [Attributes](attribute.md) for `.pack` and `.align`.
:::
