# henc: the compiler

`henc` compiles a Hen program: the file given, and every module it imports.
It builds a program, an object file or a library, and links with its own
built-in linker.

```sh
henc main.hen                             # -- main.exe
henc main.hen -o app.exe                  # -- choose the name
henc main.hen util.o libSDL3.a -o app.exe # -- link objects and libraries with it
henc -O2 --release main.hen -o app.exe    # -- optimized, release checks
henc --test main.hen                      # -- build and run the file's # test blocks
henc --check main.hen                     # -- report problems only
```

A program has a `proc main as () s032`, or
`proc main as (s032 argc, Raw<^[? Raw<^[data]>]> argv) s032`.

## Options

| Option | Meaning |
|--------|---------|
| `-o <file>` | the file to build |
| `--module-path=<dir>` | a folder to look in for [modules](module.md#finding-a-module) named without a path |
| `--define=<name[=value]>` | a constant for the code |
| `--redefine=<T=U>` | make a [type default](platform.md#type-defaults) mean another type (`sint=s064`) |
| `--owner=<name>`, `--project=<name>` | the project's [full name](module.md#naming-a-project) (default owner `_`, project: the file's name) |
| `-O <level>` | optimization, 0 to 3 (`-O` is `-O2`; default `-O0`) |
| `-g`, `--debug-info` | debug information: lines, procedures, parameters and locals |
| `--release` | release checks: no division-by-zero or narrowing checks |
| `--overflow-check`, `--no-overflow-check` | integer overflow check (on in every build) |
| `--div0-check`, `--no-div0-check` | division-by-zero check (on in a debug build) |
| `--narrow-check`, `--no-narrow-check` | narrowing-cast check (on in a debug build) |
| `--no-assert` | leave every `assert` out |
| `--test`, `--filter=<text>` | build the file's [tests](testing.md) and run them; only those whose names contain the text |
| `--check` | check the file; print only problems |
| `--emit-obj` | an object file, not linked |
| `--emit-lib[=static\|shared]` | a [library](libraries.md#building-a-library) |
| `--emit-henc[=<file>]` | the [compiled module interface](libraries.md#the-compiled-module-interface-henc) |
| `--emit-c[=<file>]` | a [C header](foreign.md#a-c-header) of the exports |
| `--lib=<names>` | link libraries by name, comma-separated |
| `--linker=<options>` | options for the linker |
| `--time-report` | the time each phase took |
| `-h`, `--help`, `--version` | help and version |

Files ending in `.o .obj .a .lib .so .dll` are linked with the program;
with no `.hen` file, henc only links.

For work on the compiler: `--dump-ast`, `--dump-modules`, `--dump-hir`,
`--dump-tir` (with `--sema-all`, every declaration) and `--emit-llvm` print
what each phase made.

## Option files: .hencompile

A `.hencompile` file lists options, one per line, in place of the command
line. `# --` starts a comment.

```text
# -- demo.hencompile
--owner=com.example
--project=demo
--module-path=libs
-O2
```

```sh
henc demo.hencompile main.hen
```

:::{seealso}
- [Building](building.md): the `hen` command and CMake.
- [Libraries](libraries.md)
- [Platforms and Features](platform.md)
:::
