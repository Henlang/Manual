# Special Types

These types do not fit the letter-and-width pattern of the
[primitive types](primitive_types.md).

| Type   | Description                               |
|--------|-------------------------------------------|
| `void` | no type and no size                       |
| `errn` | error: a special type for error branching |

## void

`void` has no type and no size.

`void(_)` is also how you leave a variable
[uninitialized](variable.md#uninitialized-variables), and `^void` is a
[pointer to something unknown](pointer.md#pointer-to-void).

:::{note}
`data` used to be listed here. It is now a
[type default](platform.md#type-defaults), normally `d008`: no meaning
attached, 1 byte in size.
:::

## errn: errors

`errn` is a special type for error branching.

:::{admonition} To be written
:class: todo

How a function returns an `errn` and how the caller branches on it.
:::

:::{note}
The `rsrc` type has been removed. To have the compiler track a value, such as
a handle that must be freed, use the
[`.track` attribute](attribute.md#tracking-resources).
:::

:::{seealso}
- [Static Arrays](array.md) and [Pointers](pointer.md)
- [High-Level Types](high_level_types.md)
- [Attributes](attribute.md)
- [Control Flow](control_flow.md)
:::
