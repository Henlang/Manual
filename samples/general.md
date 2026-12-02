# Hen and C

The same small program in both languages: a list of items, a total, a
`switch`, and a division that can fail.

::::{tab-set}

:::{tab-item} Hen
```{literalinclude} src/general.hen
:language: hen
```
:::

:::{tab-item} C
```{literalinclude} src/general.c
:language: c
```
:::

::::

## What is different

| | C | Hen |
|-|---|-----|
| Variables | uninitialized unless set | [zero by default](../variable.md#zero-by-default) |
| Arrays passed to a procedure | decay to a pointer; the length is passed by hand | the pointer [carries the length](../pointer.md#arrays-of-unknown-length): `^[3 Item]` |
| Read-only data | `const char *` | `@(.ro) ^[data]`, and `@(.direct)` points straight into the binary |
| Choosing by value | `switch`, with `break` to remember | [`which`](../control_flow.md#which-and-when): no fall-through |
| Errors | a return code, and the result through a pointer; checking is optional | [`&Error`](../error_handling.md#returning-an-error) in the type; an unhandled error stops the program, `try` handles it |
| Loops | an index and a bound, kept in step by hand | [`for items -> Item it`](../loop.md#over-an-array) goes over the elements |
| Type sizes | `int` depends on the platform | `sint` is the platform default; `s032` is always 32 bits |
| Declarations | read inside out | [read left to right](../declarations.md) |

:::{seealso}
[Memory management](memory.md) for heap memory in both languages.
:::
