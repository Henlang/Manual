# Attributes

Attributes attach extra information to a declaration. They are written as
`@( ... )` before it. Each attribute name starts with a dot.

```hen
@(.volatile, .register)
s032 x;
```

The attributes do not need a line of their own. This is the same declaration:

```hen
@(.volatile, .register) s032 x;
```

Some attributes take a value:

```hen
@(.rsrcprof="mustfree=sfree")
rsrc sint x = 0x0005;
```

## Known attributes

| Attribute    | Value  | Meaning |
|--------------|--------|---------|
| `.volatile`  | none   | The value can change outside the program's control. Every read and write must really happen. |
| `.register`  | none   | Ask the compiler to keep the variable in a CPU register. |
| `.rsrcprof`  | string | Resource profile for an `rsrc` variable. See [Resources](other_types.md#rsrc-resources). |

:::{admonition} To be written
:class: todo

- The full list of attributes.
- What attributes can be attached to (variables, struct members, functions).
:::

:::{seealso}
[Special Types](other_types.md) for the `rsrc` type used with `.rsrcprof`.
:::
