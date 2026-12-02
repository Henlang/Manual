# Macro Automations

The same program in Hen and C: a buffer that owns memory, a counter, one
name for two print procedures, and a report that works on anything with a
size. It uses all three [macro automations](../automation.md):

| Automation | In the sample |
|------------|---------------|
| [object](../automation.md#object-automations) | `Buffer` and `Counter`: data, with how to start and stop it |
| [procedure](../automation.md#procedure-automations) | `show`: one name for `show_text` and `show_count` |
| [interface](../automation.md#interface-automations) | `Sized`: calls `size()` on a `Buffer` or a `Counter` |

C does all of this by hand. The C version compiles without a warning. It
has two bugs, a copy freed twice and the wrong procedure in an interface,
and its comments mark two more that are one forgotten line away.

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
| Forgetting to set the buffer up | not caught: a garbage pointer | compile error: `Buffer buf;` with nothing assigned, when there is a `# .init` |
| Forgetting to free the memory | not caught: a leak | `# .quit` runs at the end of the scope, and must release `bytes` |
| Copying the buffer, then freeing both | not caught: freed twice | `Buffer copy = buf;` moves: `buf` is dead, and only one `# .quit` runs |
| Calling the wrong procedure through the interface | not caught: `buffer_size` reads a `Counter` | the compiler fills the interface in, from the automation's own `size()` |

## What is different

| | C | Hen |
|-|---|-----|
| Start and stop | `buffer_init` and `buffer_quit`, called by hand | `# .init` when created, `# .quit` at the end of the scope |
| Private data | everything in the struct is public | members are private unless marked `# .field` |
| One name, several procedures | not possible: `show_text`, `show_count` | `# macro procedure show { show_text, show_count };` |
| An interface | a struct of `void *` and function pointers, filled in by hand | `# macro interface Sized { ... }`, filled in and checked by the compiler |
| What it costs | a struct and function pointers | the same: no hidden table, nothing added to the automation |

:::{seealso}
- [Macro Automations](../automation.md)
- [Memory management](memory.md) for resources without automations.
:::
