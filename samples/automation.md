# Procedure Automations

The same program in Hen and C: a buffer that owns memory, a counter, and
one name for several procedures. It uses
[procedure automations](../automation.md): `show` is one name for
`show_text` and `show_count`, and `size` for `buffer_size` and
`counter_size`.

Hen has no objects: a [struct](../struct.md), and the procedures that act
on it, as in C. The C version compiles without a warning. It has two bugs,
a copy freed twice and the wrong procedure in a hand-built table, and its
comments mark two more that are one forgotten line away.

::::{tab-set}

:::{tab-item} Hen
```{literalinclude} src/automation.hen
:language: hen
```
:::

:::{tab-item} C
```{literalinclude} src/automation.c
:language: c
```
:::

::::

## What each language catches

| Bug | C | Hen |
|-----|---|-----|
| Forgetting to set the buffer up | not caught: a garbage pointer | compile error: `buf.bytes` holds no resource until one is assigned |
| Forgetting to free the memory | not caught: a leak | compile error at the end of the scope, unless `.auto_rel` frees it |
| Copying the buffer, then freeing both | not caught: freed twice | `Buffer copy = buf;` moves: `buf` is dead |
| Calling the wrong size procedure | not caught: `buffer_size` reads a `Counter` | `size(clicks)` can only be `counter_size`: picked by type |

## What is different

| | C | Hen |
|-|---|-----|
| Start and stop | `buffer_init` and `buffer_quit`, called by hand | `buffer_make`, and `.auto_rel` runs `buffer_free` at the end of the scope |
| Private data | everything in the struct is public | what the module does not export |
| One name, several procedures | not possible: `show_text`, `show_count` | `# macro procedure show { show_text, show_count };` |
| The same call on different data | a struct of `void *` and function pointers, filled in by hand | one name, picked by type while compiling; a [table of procedures](../procedure.md#tables-of-procedures) when it must be picked while running |
| What it costs | structs and function pointers | structs and procedures: nothing added |

:::{seealso}
- [Procedure Automations](../automation.md)
- [Memory management](memory.md) for resources.
:::
