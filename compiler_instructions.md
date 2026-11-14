# Compiler Instructions

A compiler instruction starts with `#` and talks to the compiler directly.
Compiler instructions are part of [macro programming](macro.md): they are
carried out during compilation.

| Instruction  | Purpose |
|--------------|---------|
| `# --`       | [comment](comment.md) |
| `# include`  | copy and paste another file here |
| `# embed`    | embed data here |
| `# line`     | give this line a label |
| `# error`    | stop compilation with a message |

## include

Copies another file into this one, exactly as if you had pasted its contents.

## embed

Embeds data into the program.

## line

Gives the current line a label that other instructions can refer to.

```hen
# line aa:
sint z = a * b * c * y;
```

## error

Stops compilation and reports a message. The message can be a
[format string](literal.md#format-strings).

```hen
# error \f"unable to define z see line {aa}"
```

:::{tip}
Pair `# error` with [`macro if`](macro.md#macro-if) to reject a configuration
you do not support, with a clear message, at build time.
:::

:::{admonition} To be written
:class: todo

The exact syntax of `# include` and `# embed` (how the file is named, and
what type embedded data has).
:::

:::{admonition} Design note
:class: design

The scopeless block instructions `#{` and `#}` have been removed. See
[Design Notes](design_notes.md#macro-if-blocks).
:::

:::{seealso}
- [Comments](comment.md)
- [Macro Programming](macro.md)
:::
