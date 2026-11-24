# Complex Types

Complex types are built from other types. Each kind has its own page.

| Kind | Holds | Page |
|------|-------|------|
| `struct` | several members at once, each with its own storage | [Structs](struct.md) |
| `union` | one of its members at a time; they share the storage | [Unions](union.md) |
| `enum` | one value from a set of allowed values | [Enums](enum.md) |

```hen
struct { s032 i; r032 j; } a;    # -- i and j both
union { s032 i; r064 j; } b;     # -- i or j
enum sint { RED, BLUE } c;       # -- RED or BLUE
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

The same works for unions and enums:

```hen
type Number as union { sint i; real r; };
type Color as enum sint { RED, BLUE, GREEN };
```

:::{seealso}
- [Structs](struct.md), [Unions](union.md) and [Enums](enum.md)
- [Primitive Types](primitive_types.md) for member types.
- [Attributes](attribute.md) for attaching attributes to declarations.
:::
