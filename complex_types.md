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

:::{admonition} To be written
:class: todo

- How to give a struct, union or enum a name.
- How enum values are numbered and how to set a value explicitly.
- Sub-byte members (bit fields) inside a struct.
:::

:::{seealso}
- [Primitive Types](primitive_types.md) for member types.
- [Attributes](attribute.md) for attaching attributes to declarations.
:::
