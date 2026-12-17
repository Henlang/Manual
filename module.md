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

io.print(ptrof("done"));
```

## Without a name

`as` is optional. Without it, the module's labels are imported into the same
space as your own code, and are used without a prefix.

```hen
# import module "io";

print(ptrof("done"));
```

:::{warning}
Without `as`, names can clash. If the module exports a label with the same
name as one of yours, or as one from another module imported the same way,
that is a compile error. Use `as` unless the module is small and well
known.
:::

## Choosing what to import

A module does not have to be imported whole. A list in braces picks the
labels to bring in: procedures, types, variables, anything the module
exports. Only those are imported.

```hen
# import module "math" { sin; tan; cos as cosine; };

real a = sin(x);
real b = cosine(x);    # -- cos, under the name given with as
```

Inside the list, `as` renames a label, as `# export label` does. Naming a
label the module does not export is a compile error.

The chosen labels can still be put under a local name, with `as` after the
list:

```hen
# import module "io" { read; } as io;

io.read(buffer);
io.print(ptrof("done"));    # -- compile error: print was not imported
```

Without a local name, the chosen labels join your own code's names, and
the [clash rule](#without-a-name) applies to them. Choosing only what you
use keeps clashes few.

## Finding a module

A module is named by its path, **relative to the file that imports it**. A
module the compiler already knows, such as one from the standard library,
can be named on its own.

```hen
# import module "math" as math;              # -- by name
# import module "drivers/uart" as uart;      # -- by path
```

A module that cannot be found is a compile error.

## One module, one file

A module is one file. Its name is its path from the project's root, with
dots for the folders and no extension: `drivers/uart.hen` is the module
`drivers.uart`.

## Naming a project

Every name you declare has a **full name**: who owns the code, the
project, the module, then the name. [`strof`](compile_time.md#strof)
gives it, and an [`Anything`](high_level_types.md#anything) relies on
it to tell types apart:

```text
com.example.graphics.drivers.uart.Port
└── owner ─┘ └─ project┘ └─ module ─┘ └name┘
```

Built-in types live under the owner `hen`: `strof(sint)` gives
`"hen.sint"`.

The owner and the project are given in the
[command file](platform.md#a-command-file):

```text
--owner=com.example
--project=graphics
```

The owner is written the way Java and Go write theirs: a domain you
control, turned around. That keeps it unique without anyone handing names
out. Within one program, uniqueness is checked anyway: the compiler sees
every module, and two declarations with the same full name are a compile
error.

A single file compiled on its own needs no command file. Its owner is
`_`, and its project is the file's name: `hen main.hen` gives
`strof(Apple)` as `"_.main.main.Apple"`. Code named this way cannot be
linked into a named project until it is given an owner and a project.

:::{admonition} Design note
:class: design

A plugin loaded while the program runs is built apart, so the compiler
cannot check its full names against the program's. Hen leaves that to
you: load only verified plugins.
:::

## Exporting labels

A module chooses what others can use with
[`# export label`](compiler_instructions.md#export):

```hen
proc random_sint as () sint {};

# export label random_sint;
```

A label can be exported under another name with `as`:
`# export label random_sint as random;`.

Everything in a module is **private** unless it is exported. The one
exception: when an exported label depends on something, such as a type in
its signature, that is exported with it.

## Finding a module

The text after `# import module` says where the module is:

| Written | Looked for |
|---------|------------|
| a path: `"./math"`, `"drivers/uart"`, `"math.hen"` | relative to the folder of the file that imports it |
| a bare name: `"math"` | in the search paths only, in order |

The search paths are the folders given with `--module-path`, in the order
given, then the library folder that comes with the compiler. A file next
to the importing one is **not** found by its bare name: write
`"./math.hen"`. So a local file never hides a library module of the same
name by accident.

```text
--module-path libs
```

A module is named by its path from the folder it was found in:
`libs/util.hen`, found through `--module-path libs`, is `util`. The same
file imported twice is one module, loaded once. A module that is not found
is a compile error at the import.

:::{note}
`# import module` is one of the `# import` family of
[compiler instructions](compiler_instructions.md#import). The others bring in
a source file, data, a file's contents, or a label from another binary.
:::

:::{admonition} To be written
:class: todo

- How a module is written.
:::

:::{seealso}
- [High-Level Types](high_level_types.md) for what to export.
- [Platforms and Features](platform.md#changing-a-type-default) for type
  defaults.
:::
