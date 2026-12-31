# henc: the compiler

`henc` compiles a Hen program: the file given, and every module it imports.
It builds a program, an object file or a library, and links with its own
built-in linker.

```sh
henc main.hen -o app                      # -- the program app (on Windows, -o app.exe)
henc main.hen util.o libSDL3.a -o app     # -- link objects and libraries with it
henc -O2 --release main.hen -o app        # -- optimized, for release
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
| `--std-module-path[=<dir>]` | a folder in place of the CommonLibrary that comes with henc; with no folder, none |
| `--define=<name[=value]>` | a constant for the code |
| `--redefine=<T=U>` | make a [type default](platform.md#type-defaults) mean another type (`sint=s064`) |
| `--owner=<name>`, `--project=<name>` | the project's [full name](module.md#naming-a-project) (default owner `_`, project: the file's name) |
| `-O <level>` | optimization, 0 to 3 (`-O` is `-O2`; default `-O0`) |
| `-g`, `--debug-info` | debug information: lines, procedures, parameters and locals |
| `--release` | a release build; it keeps [every check](operator.md#checks-in-each-build) |
| `--overflow-check`, `--no-overflow-check` | integer overflow check (on in every build) |
| `--div0-check`, `--no-div0-check` | division-by-zero check (on in every build) |
| `--narrow-check`, `--no-narrow-check` | narrowing-cast check (on in every build) |
| `--no-assert` | leave every `assert` and `.require` check out |
| `--stack-array-max=<bytes>` | the most room for an array whose [length is known only while running](array.md#a-length-known-only-while-running) and has no `!(.max)` (default 65536) |
| `--test`, `--filter=<text>` | build the file's [tests](testing.md) and run them; only those whose names contain the text |
| `--check` | check the file and what it imports; print only problems |
| `--check-syntax` | only parse the file; print only problems |
| `--target=<triple>` | build for that [target](#targets) (default: the machine henc runs on) |
| `--list-targets` | show the targets this henc can build for |
| `--emit-obj` | an object file, not linked |
| `--emit-lib[=static\|shared]` | a [library](libraries.md#building-a-library) |
| `--emit-henc[=<file>]` | the [compiled module interface](libraries.md#the-compiled-module-interface-henc) |
| `--emit-c[=<file>]` | a [C header](foreign.md#a-c-header) of the exports |
| `--list-exports` | what the module exports, one label a line: kind, name, signature and doc comment, separated by tabs (for editors); a module's line has the import's doc and then the module's own (`# -- !^`) |
| `--type-at=<line>:<col>` | the resolved type(s) of the variable declared at that 1-based position, one per line; on a member's name (`a.b`, `.b = v`) its type, declaration, record and doc, separated by tabs (for editors) |
| `--list-modules` | the modules an import may write, one per line: the text, its kind (`local`, `path` or `std`) and where it came from, separated by tabs (for editors); uses the same `--module-path` and library folders as a build and does not parse the file |
| `--list-files` | relative paths of the files under the given file's folder, one per line (for editors) |
| `--lib=<names>` | link libraries by name, comma-separated |
| `--linker=<options>` | options for the linker |
| `--time-report` | the time each phase took |
| `-h`, `--help`, `--version` | help and version |

Files ending in `.o .obj .a .lib .so .dll` are linked with the program;
with no `.hen` file, henc only links.

For work on the compiler: `--dump-ast`, `--dump-modules`, `--dump-hir`,
`--dump-tir` (with `--sema-all`, every declaration) and `--emit-llvm` print
what each phase made.

## Targets

henc builds for any target its LLVM knows: x86 and x86-64, ARM and
AArch64, RISC-V, WebAssembly, PowerPC, AVR, MSP430 and more.
`henc --list-targets` lists them; GPU targets are not supported. With no
`--target`, henc builds for the machine it runs on. A target is named by a *triple*,
`<arch>-<vendor>-<os>[-<environment>]`:

```sh
henc --target=x86_64-pc-linux-gnu --emit-obj main.hen      # -- Linux on x86-64: main.o (ELF)
henc --target=aarch64-apple-darwin --emit-obj main.hen     # -- macOS on Apple silicon (Mach-O)
henc --target=thumbv7em-none-eabi --emit-obj main.hen      # -- a Cortex-M4, no operating system
henc --target=wasm32-unknown-unknown --emit-obj main.hen   # -- WebAssembly
```

The target decides the size of a pointer and of [`uptr`](primitive_types.md),
the byte order, and the [predefined values](platform.md#predefined-values)
`IS_OS_...` and `IS_ARCH_...`. Code that cannot work on a target says so
with [`# error`](compiler_instructions.md#error); the CommonLibrary does:

```hen
# run if IS_OS_NONE {
    # error "heap needs a C library (malloc), and this target has no operating system";
}
```

If LLVM itself cannot build something for the target, henc reports that
as an error too.

| Target | henc builds |
|--------|-------------|
| `x86_64-w64-windows-gnu` (the default on Windows) | programs, object files, static libraries, DLLs |
| `x86_64-pc-linux-gnu` (the default on Linux), on Linux | programs, object files, static libraries, shared libraries (`.so`) |
| any other | object files (`--emit-obj`) and static libraries (`--emit-lib`), to link with that target's own tools |

On Linux, henc links with the machine's own C library (glibc): its
development files must be installed (`libc6-dev` on Debian and Ubuntu, with
GCC). A program is position-independent and finds a shared library that
sits beside it, as a Windows program finds a DLL.

A struct or union is passed to or returned from a
[C procedure](foreign.md) by value on x86-64 and WebAssembly. For any other
machine it is a compile error, for now: pass a pointer.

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
