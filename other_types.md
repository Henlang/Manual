# Special Types

These types do not fit the letter-and-width pattern of the
[primitive types](primitive_types.md).

| Type   | Description                                   |
|--------|-----------------------------------------------|
| `void` | no type and no size                           |
| `rsrc` | resource: a special type tracked by the compiler |
| `errn` | error: a special type for error branching     |

## void

`void` has no type and no size.

`void(_)` is also how you leave a variable
[uninitialized](variable.md#uninitialized-variables).

:::{note}
`data` used to be listed here. It is now a
[type default](platform.md#type-defaults), normally `d008`: no meaning
attached, 1 byte in size.
:::

## rsrc: resources

A resource is something the **compiler tracks** for you during compilation,
such as a handle that must be released. [Pointers](pointer.md) are resources,
and the tracking the compiler does for [static arrays](array.md#what-the-compiler-tracks)
is where the feature comes from.

For a deployed program, where the compiler can no longer help, tracking is
built around a resource with [dynamic types](dynamic_types.md).

The `rsrc` type marks a value as a resource yourself. The `.rsrcprof` [attribute](attribute.md) gives the
resource its profile: the rules the compiler enforces.

```hen
type sint as s032;

@(.rsrcprof="mustfree=sfree")
rsrc sint x = 0x0005;

sfree(x);
```

Here the profile `mustfree=sfree` says `x` must be released by calling
`sfree`.

:::{admonition} To be written
:class: todo

The full list of resource profile options, and what the compiler reports when
a resource is not released.
:::

## errn: errors

`errn` is a special type for error branching.

:::{admonition} To be written
:class: todo

How a function returns an `errn` and how the caller branches on it.
:::

:::{seealso}
- [Static Arrays](array.md) and [Pointers](pointer.md)
- [Dynamic Types](dynamic_types.md)
- [Attributes](attribute.md)
- [Control Flow](control_flow.md)
:::
