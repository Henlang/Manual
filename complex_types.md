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

An enum is a set of named values.

### Integer enums

With an integer type, an enum behaves just like C. Values count up from
`0`, and can be set explicitly.

```hen
enum s064 {
    A,
    B,
    C
};

type ErrorType as enum s032 {
    FAILURE = -1,
    SUCCESS =  0
};
```

### Enums of other types

An enum can hold values of any type, such as a struct. The compiler then
needs to know how to tell two values apart, so the enum must give a
**match procedure** with `# .match`.

```hen
# import module "string" as string;

type Book as struct {
    [20 data] name;
    sint id;
};

type BookType as enum Book {
    # .match (Book, Book) bool {
        return string.compare($1.name, $2.name);
    }

    ALFRED = {"alfred", 1},
    FRANK  = {"frank", 2}
};
```

The match procedure:

- takes two values of the enum's type, or pointers to them,
- returns a `bool`,
- must be [pure](procedure.md#pure-procedures), and cannot allocate
  resources.

:::{warning}
The compiler does not check that the values are unique. It only calls your
match procedure. If two values match each other, that is your mistake to
avoid.
:::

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

- Sub-byte members (bit fields) inside a struct.
- What happens when two inherited structs have a member with the same name.
:::

:::{seealso}
- [Destructuring](destructuring.md) for taking a struct apart.
- [Casting](cast.md) for casting between structs that are not related.
- [Automations](automation.md) for tying procedures to a struct.
- [Primitive Types](primitive_types.md) for member types.
- [Attributes](attribute.md) for attaching attributes to declarations.
:::
