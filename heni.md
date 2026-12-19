# Importing C libraries with heni

`heni` is Hen's C import generator. It reads C headers and sources with the
Clang front end and writes a normal Hen source library: one or more `.hen`
modules plus `report.txt`. It does **not** compile C and never writes C
shims. You still compile the C library with your C compiler, then link its
object or library when building the Hen program.

## Quick start

Given `lib.h` (and optional `lib.hencontext`):

```sh
heni --output hen_interface --context lib.hencontext lib.h
```

`heni` writes `hen_interface/lib.hen` and `hen_interface/report.txt`.
Compile the C source separately, then import the generated module from Hen:

```hen
# import module "lib.hen" as lib;

proc main as () s032 {
    return lib.add(40, 2) - 42;
}
```

```sh
gcc -c lib.c -o lib.o
henc -o app.exe main.hen --link lib.o
```

With several entries, each entry gets its own module; a header that
contributes to the public API gets its own dependency module and is imported
by the entry modules. Modules with the same base name merge.

## Command line

```text
usage: heni [options] [file.henimport] <entry.h|entry.c>...
```

| Option | Meaning |
|--------|---------|
| `-h`, `--help` | show help and exit |
| `--version` | show the version and exit |
| `-o`, `--output=<dir>` | folder for generated Hen modules (default `hen_interface`) |
| `-I`, `--include-dir=<dir>` | C header search folder (repeatable) |
| `-D`, `--define=<name[=value]>` | C preprocessor define (repeatable) |
| `-U`, `--undef=<name>` | C preprocessor undefine (repeatable) |
| `--clang-arg=<arg>` | extra argument passed to Clang (repeatable) |
| `--target=<triple>` | target triple for C types and layouts |
| `--library=<name>` | C library to link with the generated modules (repeatable) |
| `--context=<file>` | `.hencontext` annotation file |
| `--check` | report whether generated files are up to date; write nothing |
| `--diff` | print a diff of stale generated files; write nothing |

`--check` exits 0 when every generated file, including `report.txt`, matches
what would be generated, and 1 with `out of date` messages otherwise.
`--diff` prints a unified diff and exits 1 on drift. Neither writes files and
neither modifies the entry headers, `.henimport`, or `.hencontext`.

## `.henimport` files

A `.henimport` file is an option file, used in place of command-line
options. `#` starts a comment; lists may be comma-separated or repeated:

```text
entry       = include/lib.h, include/extra.h
include-dir = include, third_party/include
define      = LIB_FEATURE=1, LIB_DEBUG
undef       = OLD_MACRO
clang-arg   = -std=gnu17
target      = x86_64-pc-windows-gnu
library     = math
context     = lib.hencontext
output      = hen_interface
```

- `entry` gives the C entry headers/sources.
- Paths inside a `.henimport` are resolved relative to that file.
- `import = other.henimport` includes another option file; repeated imports
  are ignored and cycles are an error.
- Command-line options apply after the option file: single values override,
  list values append.

## What is generated

Generated modules contain normal Hen declarations using `# import label` and
`@(.callconv("C"))`:

- functions and procedures, including variadic ones (`Raw<Varg>`);
- globals (`# import label "name": T name;`);
- structs, `@(.untag)` unions and enums;
- typedef aliases (a typedef with the same name as its record/enum collapses
  to one type);
- callbacks as `@(.callconv("C")) proc<...>`;
- object-like macro constants (`var NAME as 7;`, strings as
  `[data] NAME as "...";`);
- `# export label { ... };` listing the module's declarations.

C types map to Hen as follows:

| C | Hen |
|---|-----|
| `int8_t`/`int16_t`/`int32_t`/`int64_t` | `s008`, `s016`, `s032`, `s064` |
| `uint*_t` | `u008`, `u016`, `u032`, `u064` |
| `bool` | `bool` |
| `float`/`double` | `r032`/`r064` |
| `T *` / `const T *` | `Raw<^T>` / `@(.ro) Raw<^T>` |
| `char *` / `const char *` | `Raw<^[data]>` / `@(.ro) Raw<^[data]>` |
| `void *` | `Raw<^void>` |
| fixed arrays | `[n T]` |
| function pointer | `@(.callconv("C")) proc<(...) R>` |
| `...` | `Raw<Varg>` |

Declarations using unsupported C types are skipped and listed in
`report.txt` (for example `long double`, `_Complex`, vector/VLA types,
bit-field records). Function-like macros and `static inline` functions are
also reported as not directly callable; call the underlying exported function
or write the expression in Hen instead. C code is always compiled separately
by the C compiler.

## `.hencontext` files

`.hencontext` adds information Clang cannot know: how a C declaration should
be seen by Hen. Labels are C names in C's single namespace; names inside a
signature are arbitrary and matched by position.

```text
open_file (path, flags) fd
{
    path  : {readonly, nullterm},
    flags : constant,
    fd    : {resource, release {close_fd}},
}

close_fd (fd) r
{
    fd : {resource, release {close_fd}},
}

greeting () text
{
    text : {readonly, nullterm},
}

global_name : {readonly, nullterm}
```

- Functions list parameter names followed by the return name:
  `foo (a, b, c) d { ... }`.
- A procedure returning `void` has no return name:
  `bar (msg, len) { ... }`.
- A global variable is named directly: `Blue : { resource }`.
- An annotation is `name : attr` or `name : {attr, attr}`; commas and
  trailing commas are allowed.
- Attribute arguments use braces: `from {a, b}`, `from {_}`, `alias {b}`,
  `release {free}`, `share {ro}`, `require {x > 0}`.
- An optional first line `hencontext` and `#` comments are allowed.

Context attributes:

| Context attribute | Effect in the generated Hen |
|---|---|
| `readonly`, `constant` | `.ro` on the type: `@(.ro) Raw<^T>` |
| `nullterm` | `.nullterm` on a pointer/data type |
| `resource` | resource layout: `Raw<%T>` / `Raw<%^T>` |
| `release {p}` | resource plus `.rel_proc=p` on returns/variables |
| `share {ro}`, `share {rw}` | `@(.share_ro)` / `@(.share_rw)` (implies resource) |
| `nullcheck` | `!(.nullcheck)` on a return value |
| `from {a, b}` or `from {_}` | `!(.from=...)` on a return value |
| `alias {b}` | `!(.mem_alias=b)` on a parameter |
| `require {code}` | `!(.require=`code`)` on a parameter or return |
| `restrict` | accepted hint; no Hen annotation |

Validation is strict: the label must exist as the right kind (function vs
variable), the parameter count must match, return/value kind must match
(`foo (...) d` for a value-returning function, `bar (...)` for `void`),
annotation targets must be parameters or the return name, `nullcheck` and
`from` belong to returns, `from`/`alias` names must be parameters, and
`release` must name an extracted C function. Errors report the context file
with line and column. A resource parameter is already marked by `Raw<%T>`;
`.rel_proc` is emitted on results and variables.
