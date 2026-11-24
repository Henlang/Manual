# Modules

A module is a unit of code that other code can use. Bring one in with
`# import module`.

## With a local name

Give the module a local name with `as`. Everything the module exports is
reached through that name, with a dot.

```hen
# import module "math" as math;
# import module "io" as io;

sint x = math.random_sint();

io.print("done");
```

## Without a name

`as` is optional. Without it, the module's labels are imported into the same
space as your own code, and are used without a prefix.

```hen
# import module "io";

print("done");
```

:::{warning}
Without `as`, names can clash. If the module exports a label with the same
name as one of yours, or as one from another module imported the same way,
that is a compile error. Use `as` unless the module is small and well
known.
:::

## Finding a module

A module is named by its path, **relative to the file that imports it**. A
module the compiler already knows, such as one from the standard library,
can be named on its own.

```hen
# import module "math" as math;              # -- by name
# import module "drivers/uart" as uart;      # -- by path
```

A module that cannot be found is a compile error.

## Exporting labels

A module chooses what others can use with
[`# export label`](compiler_instructions.md#export):

```hen
proc random_sint as () sint {};

# export label random_sint;
```

Everything in a module is **private** unless it is exported. The one
exception: when an exported label depends on something, such as a type in
its signature, that is exported with it.

:::{note}
`# import module` is one of the `# import` family of
[compiler instructions](compiler_instructions.md#import). The others bring in
a source file, data, or conditionally chosen code.
:::

:::{admonition} To be written
:class: todo

- How a module is written.
- Where the compiler looks for a module named by name only.
:::

:::{seealso}
- [High-Level Types](high_level_types.md) for what to export.
- [Platforms and Features](platform.md#changing-a-type-default) for type
  defaults.
:::
