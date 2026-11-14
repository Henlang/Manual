# Special Types

These types do not fit the letter-and-width pattern of the
[primitive types](primitive_types.md).

| Type   | Description                                   |
|--------|-----------------------------------------------|
| `void` | no type and no size                           |
| `data` | no type, but a size of 1 byte                 |
| `rsrc` | resource: a special type tracked by the compiler |
| `errn` | error: a special type for error branching     |

## void

`void` has no type and no size.

## data

`data` has no type but is 1 byte in size. It is the base of the
[raw data types](primitive_types.md#raw-data), and the type of string and
character [literals](literal.md#data-literals).

## rsrc: resources

A resource is a value the **compiler tracks** for you, such as a handle that
must be released. The `.rsrcprof` [attribute](attribute.md) gives the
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

## Pointers and arrays

```hen
^[u008] x = "Hello World";
```

:::{admonition} Design note
:class: design

Pointer (`^`) and array (`[ ]`) syntax appears in the drafts but has not been
written up yet. See [Design Notes](design_notes.md#open-questions).
:::

:::{seealso}
- [Attributes](attribute.md)
- [Control Flow](control_flow.md)
:::
