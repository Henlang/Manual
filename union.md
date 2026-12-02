# Unions

A union holds **one** of its members at a time. All members share the same
storage.

A union cannot hold a [resource](resources.md#arrays-and-structs): writing
another member would lose it.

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

## Tagged by default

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

:::{seealso}
- [Structs](struct.md)
- [Structs](struct.md)
- [Attributes](attribute.md) for `.untag`.
:::
