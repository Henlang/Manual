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

## Union

A union holds **one** of its members at a time. All members share the same
storage.

```hen
union {
    s032 a;
    s064 b;
};
```

:::{warning}
Writing one member of a union overwrites the others. Only read the member you
last wrote.
:::

## Enum

An enum is a set of named values. The type after `enum` is the integer type
used to store them.

```hen
enum s032 {
    a,
    b,
    c,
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

- How enum values are numbered and how to set a value explicitly.
- Sub-byte members (bit fields) inside a struct.
- What happens when two inherited structs have a member with the same name.
:::

:::{seealso}
- [Casting](cast.md) for casting between structs that are not related.
- [Automations](automation.md) for tying procedures to a struct.
- [Primitive Types](primitive_types.md) for member types.
- [Attributes](attribute.md) for attaching attributes to declarations.
:::
