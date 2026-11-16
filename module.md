# Modules

A module is a unit of code that other code can use. Bring one in with
`# import module`, and give it a local name with `as`.

```hen
# import module "math" as math;
# import module "io" as io;

sint x = math.random_sint();

io.print("done");
```

Everything the module exports is reached through that name, with a dot.

:::{note}
`# import module` is one of the `# import` family of
[compiler instructions](compiler_instructions.md#import). The others bring in
a source file, raw data, or conditionally chosen code.
:::

:::{admonition} Design note
:class: design

The original design was the statement `import module "std::math" as math;`.
Importing is now a compiler instruction. See
[Design Notes](design_notes.md#import-brings-in-everything-from-outside).
:::

:::{admonition} To be written
:class: todo

- How a module is written and how it exports labels.
- How module names are resolved (`"math"` versus `"std::math"`).
:::

:::{seealso}
[Platforms and Features](platform.md#redefining-a-type-default) for the rule
about exported labels and `# redefine`.
:::
