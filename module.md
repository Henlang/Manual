# Modules

A module is a unit of code that other code can use. Bring one in with
`# import module`.

## With a local name

Give the module a local name with `as`. Everything the module exports is
reached through that name, with a dot.

```hen
# import module "C" as C;
# import module "io" as io;

main {
    sint x = C.lib.rand();

    io.print_sint(x);
}
```

## Without a name

`as` is optional. Without it, the module's labels are imported into the same
space as your own code, and are used without a prefix.

```hen
# import module "io";

main {
    print(ptrof("done"));
}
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
# import module "io" { print; print_sint; print_real as show; };

main {
    print(ptrof("half: "));
    show(0.5);    # -- print_real, under the name given with as
}
```

Inside the list, `as` renames a label, as `# export` does. Naming a
label the module does not export is a compile error.

Items are separated by `;` or `,`, and one may follow the last item. A
label renamed with `as` must end with `;`, so the rename stands out; the
same holds in a `# export` list:

```hen
# import module "io" { print, print_sint, print_real as show; };
# export { area, perimeter as edge; };
```

The chosen labels can still be put under a local name, with `as` after the
list:

```hen
# import module "io" { read; } as io;

main {
    io.read(buffer);
    io.print(ptrof("done"));    # -- compile error: print was not imported
}
```

Without a local name, the chosen labels join your own code's names, and
the [clash rule](#without-a-name) applies to them. Choosing only what you
use keeps clashes few.

One module can be imported more than once, each import with its own
local name and its own list. Every import reaches the same labels:

```hen
# import module "io" { print; eprint; } as text;
# import module "io" { print_sint; } as num;
```

## Unprefixing names

C libraries put a tag in front of every name, and [heni](heni.md) keeps
the names as they are: `SDL_Init`, `SDL_INIT_VIDEO`. Behind a local name the
tag is said twice. The context `!(.unprefix)` on an import takes it away:

```hen
# import module "SDL_init" !(.unprefix="SDL_") as sdl;

main {
    sdl.Init(sdl.INIT_VIDEO);    # -- SDL_Init(SDL_INIT_VIDEO)
}
```

Its value is one prefix or a list of them. The prefixes go down the whole
chain of modules the import reaches, submodules included:

```hen
# import module "SDL" !(.unprefix="SDL_") as sdl;

main {
    sdl.init.Init();             # -- SDL_init / SDL_Init, both stripped
    sdl.render.RenderClear();    # -- SDL_render / SDL_RenderClear
}
```

To strip the prefixes only up to a depth, use `.level(N, ...)`: depth 1
is the imported module itself, depth 2 its direct submodules, and so on.
The level counts the original module chain, before `.dissolve` runs.

```hen
# import module "SDL" !(.unprefix = .level(1, "SDL_")) as sdl;

main {
    sdl.init.SDL_Init();     # -- top level stripped, submodules keep their names
}
```

A list strips several prefixes:

```hen
# import module "SDL" !(.unprefix = .level(2, {"SDL_", "IMG_"})) as sdl;
```

| Written | Effect |
|---------|--------|
| `.unprefix = "P_"` or `{"P_", "Q_"}` | strips the prefixes at every depth |
| `.unprefix = .level(N, "P_")` or `.level(N, {"P_", "Q_"})` | strips the prefixes at depths 1..N |

The importing context governs the chain: a module reached through another
module uses the list of the outermost import, not its own import-line
context. Its own context applies when it is imported directly. A full name
that has a prefix cannot be reached through the unprefixing import
(`sdl.init.SDL_Init` is an error when the chain still strips `SDL_`).

- **Front only, case-sensitive.** A name that starts with a prefix loses it.
  With a list, the first prefix in the list that the name starts with is
  taken away, once. A name that starts with none of them, or is only a
  prefix, keeps its name.
- **Only in the source.** The labels do not change: their symbols, the
  module, and every other import of it stay as they are. The import only
  gives them other names in this file.
- **The full name is not reachable through that import.** `sdl.SDL_Init` is
  a compile error that names `sdl.Init`. To have both, import the module
  again without `.unprefix`:

  ```hen
  # import module "SDL_init" !(.unprefix="SDL_") as sdl;
  # import module "SDL_init" as SDL;          # -- sdl.Init and SDL.SDL_Init are one label
  ```

- **A list names labels in full.** Each one is then known by its stripped
  name, unless `as` in the list renames it:

  ```hen
  # import module "SDL_init" !(.unprefix="SDL_") { SDL_Init; SDL_Quit as stop; } as sdl;

  sdl.Init(0);
  sdl.stop();
  ```

- **Clashes.** Behind a local name, the names cannot clash with yours.
  Without one, the stripped names join your code's names and the
  [clash rule](#without-a-name) applies. Two labels of the module that
  strip to the same name (`SDL_Rect` and `Rect`) cannot be told apart
  through the import: using that name is a compile error, and another
  import without `.unprefix` reaches both.
- **Enum items lose the prefixes too.** An enum's labels are named
  through the imports of the file that reach its module, as the module's
  own labels are, with the type or alone where the type is known:

  ```hen
  # import module "SDL" !(.unprefix="SDL_", .dissolve=1) as sdl;

  sdl.LogPriority p = LOG_PRIORITY_INFO;             # -- SDL_LOG_PRIORITY_INFO
  sdl.SetLogPriorities(sdl.LogPriority.LOG_PRIORITY_WARN);
  ```

  The full name is an error when every such import strips it; an import
  without `.unprefix` makes it reachable. Literal items stay as written.

## Dissolving submodules

An umbrella module such as SDL's only re-exports its submodules. The
context `!(.dissolve)` flattens them into the imported module: their
exported labels become labels of the imported module and the submodule
aliases go away.

```hen
# import module "SDL" !(.unprefix="SDL_", .dissolve=1) as sdl;

main {
    if not sdl.Init(sdl.INIT_VIDEO) {
        ...
    }
}
```

- `.dissolve` (bare) dissolves every level in the chain.
- `.dissolve = N` or `.dissolve = .level(N)` dissolves N submodule layers.
  With 1 the direct submodules are dissolved and their labels become labels
  of the imported module; module namespaces those submodules export are
  hoisted one level and are not dissolved further. With 2 those are
  dissolved too. Only exported labels are hoisted; private imports stay
  private.
- Dissolve runs last, after `.unprefix` at its level on the original
  chain. So `.unprefix = .level(1, "P_")` with `.dissolve = 1` does not
  strip labels that were at depth 2; `.unprefix = "P_"` (every depth) does.
  A label hoisted from a submodule keeps the prefix context of its original
  depth.
- A dissolved module alias is gone (`sdl.init` is not a label). Deeper
  module namespaces stay reachable until dissolved.
- Names left ambiguous after unprefixing and dissolving (two hoisted labels
  with the same final name, or one clashing with the imported module's own
  label) are compile errors naming both sources.
- An import list selects labels of the flattened exports by their full
  names; an item renamed with `as` keeps the given name.

## One module, one file

A module is one file. Its name is its path from the project's root, with
dots for the folders and no extension: `drivers/uart.hen` is the module
`drivers.uart`.

## Finding a module

The text after `# import module` says where the module is:

| Written | Looked for |
|---------|------------|
| a path: `"./shapes"`, `"drivers/uart"`, `"shapes.hen"` | relative to the folder of the file that imports it |
| an absolute path | there |
| a bare name: `"io"` | in the search paths only, in order |

With no extension, a compiled module interface, `shapes.henc`, is taken
first, then the source, `shapes.hen`. Writing `.hen` or `.henc` takes that
file. A `.henc` comes with a [library](libraries.md), which is linked
without being named.

The search paths are the folders given with `--module-path`, in the order
given, then the library folder that comes with the compiler, the
CommonLibrary. `--std-module-path=<dir>` puts another folder in its
place, your own library; `--std-module-path` with no folder leaves it
out, so only `--module-path` folders are searched. A file next
to the importing one is **not** found by its bare name: write
`"./shapes.hen"`. So a local file never hides a library module of the same
name by accident.

```text
--module-path libs
```

A module is named by its path from the folder it was found in:
`libs/util.hen`, found through `--module-path libs`, is `util`. The same
file imported twice is one module, loaded once. A module that is not found
is a compile error at the import.

`# import module` is one of the [`# import`](compiler_instructions.md#import)
instructions. The others bring in a source file, and a label from another
binary.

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
`_`, and its project is the file's name: `henc main.hen` gives
`strof(Apple)` as `"_.main.main.Apple"`. Code named this way cannot be
linked into a named project until it is given an owner and a project.

A plugin loaded while the program runs is built apart, so the compiler
cannot check its full names against the program's: load only plugins you
trust.

## Exporting labels

A module chooses what others can use with
[`# export`](compiler_instructions.md#export):

```hen
type Color as enum s032 { RED, GREEN };
proc random_sint as () sint {};

# export random_sint;
# export { Color; random_sint as random; };
```

Everything in a module is **private** unless it is exported: procedures,
variables, constants, types. A type is exported by its name, and a type in
an exported procedure's signature is exported with it. `as` gives the label
another name; [`as "name"`](foreign.md#the-name-c-sees) gives the exact name
C sees.

## Modules inside modules

A module can export a module it imports **with a name**, and a label of
one. An exported module is a namespace inside the one that exports it:
everything it exports is reached through it, at any depth: procedures,
variables, constants, types, enum items, and the modules it exports in
turn.

```hen
# -- A.hen
# import module "B" as B;
# import module "F" { g, h };
# import module "D" { i } as q;
# import module "E";
# export { B, g, h, q.i, };
# export { q, B.malloc, B.free };
```

```hen
# import module "A" as A;

main {
    A.B.malloc();  A.g();  A.h = 5;  A.i = 7;
    A.q.i = 7;     A.malloc();  A.free();
}
```

`q.i` exports the label `i` of the module named `q`, under its own name; a
variable exported so is that variable, not a copy. **No name, no export:**
a module imported without a name (`E` above) cannot be exported, nor a
label that came in through it; import it with a name and export
`Name.label`. A name that is not declared in the module cannot be
exported either.

A type can be exported as [opaque](struct.md#opaque-types):

```hen
type Color as struct { u008 r, g, b, a; };
# export { Color !(.make(.opaque)); };
```

Inside its module `Color` is whole; outside, it is known only through a
pointer.

:::{seealso}
- [Libraries](libraries.md): a module built once, and used by Hen or C.
- [High-Level Types](high_level_types.md) for what to export.
- [Platforms and Features](platform.md#changing-a-type-default) for type
  defaults.
:::
