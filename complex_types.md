# Complex Types

Complex types are built from other types.

## Struct

A struct (structure, or group) holds several members together. Each member
has its own storage.

```hen
struct {
    s032 i;
    r032 j;
};
```

### Several members at once

Members of the same type can share one declaration:

```hen
type Color as struct { real r, g, b, a; };
```

### Unnamed members

A member can be left without a name, written `_` or with the type alone.
It can only be reached through [destructuring](destructuring.md#unnamed-members).

```hen
struct {
    bool choice;
    real _;
    sint;      # -- the same, short form
} n;
```

### Packing and alignment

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

### Bit fields

Hen has [types smaller than a byte](primitive_types.md#sub-byte-integers).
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

## Union

A union holds **one** of its members at a time. All members share the same
storage.

```hen
union {
    s032 a;
    s064 b;
};
```

Members can be unnamed, like struct members:

```hen
union {
    real _;
    sint _;
} x;

union {    # -- short form
    real;
    sint;
} y;
```

### Tagged by default

A union is **tagged**: the compiler adds a hidden field, as small as
possible, that records which member was last assigned, if any. That lets
the compiler catch reading the wrong member.

`@(.untag)` leaves the tag out. Then the union is exactly as big as its
largest member, like a C union, and keeping track is up to you.

```hen
@(.untag) union {
    real _;
    sint _;
} x;
```

:::{warning}
In an untagged union, writing one member overwrites the others. Only read
the member you last wrote.
:::

:::{tip}
Use `@(.untag)` for unions shared with C code or laid over hardware
registers, where the layout must be exact.
:::

## Enum

An enum is a set of allowed values. Enums have [their own page](enum.md).

```hen
type Color as enum sint {
    RED = 0,
    BLUE,
    GREEN
};
```

## Naming a complex type

`type` gives a complex type a name, with the same
[`as` rule](macro.md#constants-and-type-aliases) as any other type name.

```hen
type Pos as struct { sint x; sint y; };
type Size as struct { sint w, h; };
```

The name is then used like any built-in type:

```hen
Pos p;
p.x = 10;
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

`Dim` holds `x`, `y`, `b`, `w`, `h` and `c`, in that order.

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
- [Destructuring](destructuring.md) for taking a struct apart.
- [Casting](cast.md) for casting between structs that are not related.
- [Automations](automation.md) for tying procedures to a struct.
- [Primitive Types](primitive_types.md) for member types.
- [Attributes](attribute.md) for attaching attributes to declarations.
:::
