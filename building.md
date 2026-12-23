# Building

[`henc`](henc.md) builds one program or library at a time. For a project,
use CMake with the Hen CMake package; the `hen` command ties the tools
together.

## CMake

The Hen CMake package (`share/cmake/Hen`) comes with the release. Put the
package's folder on `CMAKE_PREFIX_PATH`, or give `-DHENC=<path to henc>`.

```cmake
cmake_minimum_required(VERSION 3.20)
project(game C)
find_package(Hen CONFIG REQUIRED)
enable_testing()

hen_library(shapes SOURCES src/shapes.hen C_HEADER)    # -- add SHARED for a DLL
hen_executable(game SOURCES src/main.hen LINK shapes)   # -- # import module "shapes"
hen_test(game_tests SOURCES tests/main_test.hen)

add_executable(tool tools/main.c)                       # -- C, using the Hen library
target_link_libraries(tool PRIVATE shapes_c)
```

| Function | Builds |
|----------|--------|
| `hen_executable(name ...)` | a program |
| `hen_test(name ... [TEST_NAME n] [ARGS ...])` | a program, run as a test by CTest |
| `hen_library(name ... [SHARED] [C_HEADER])` | a [library](libraries.md) and its `.henc`, and with `C_HEADER` its `.h`, in `<build>/<name>/`; with `C_HEADER`, a target `<name>_c` for C programs |
| `hen_object(name ...)` | an object file, `<name>.o`, not linked: for another [target](henc.md#targets) |

Options of all four:

| Option | Meaning |
|--------|---------|
| `SOURCES` | the root `.hen` file first; the others only make the target build again when they change |
| `LINK` | a `hen_library` (imported by name, linked by its `.henc`), another CMake target, or an object or library file |
| `MODULE_PATH`, `DEFINES`, `OPTIONS` | `--module-path`, `--define`, and any other henc options |
| `TARGET` | the [target](henc.md#targets) triple, for this target only |
| `DEPENDS` | more files or targets the build waits for |
| `OUTPUT`, `WORKING_DIRECTORY`, `EXCLUDE_FROM_ALL` | as in CMake |

`HEN_MODULE_PATH`, `HEN_DEFINES`, `HEN_OPTIONS` and `HEN_TARGET` apply to
every target. `HEN_TARGET` builds the whole project for another target:

```sh
cmake -S . -B build-arm -DHEN_TARGET=aarch64-unknown-linux-gnu
```

```cmake
hen_object(firmware SOURCES src/main.hen TARGET thumbv7em-none-eabi)
```

## The hen command

| Command | Does |
|---------|------|
| `hen build [--starter] [cmake options]` | configure and build with CMake; `--starter` first writes a `CMakeLists.txt` and `src/main.hen` if they are missing |
| `hen test [options]` | run the tests (`ctest` in `build/`) |
| `hen run <program> [arguments]` | run a program |
| `hen compile [options]` | run `henc` |
| `hen import [options]` | run [`heni`](heni.md) |
| `hen ls [options]` | run `hls`, the language server |
| `hen doctor` | check that `henc`, `heni`, `hls`, `cmake`, `ninja` and a C compiler are on `PATH` |
| `hen --version`, `hen --help` | version and help |

A new project:

```sh
mkdir demo && cd demo
hen build --starter
```

## Editors

- **hls**, the Hen language server, speaks LSP: problems as you type,
  hover, go to definition and completion. Typing `x.` after an import
  lists the module's labels, each with an icon for its kind, its signature
  and its doc comment, by the names the import gives (`.unprefix`, renames,
  lists); a `.dissolve` import shows the flattened submodule labels too and
  hover and go to definition reach the declaring submodule's file. Hover and
  go to definition follow `x.Name` into the module's file.
  Hovering a variable shows its type in declaration form (`s032 x`), with
  its doc comment; `var x = ...` shows the inferred type, a template's type
  parameter shows the instantiated type when known, and `$1`, `$2`, ... `$0`
  and `$-1` take the types from the procedure signature. Go to definition on
  a variable goes to its declaration, and hovering a type name shows the
  whole type declaration. Hovering a member (`a.b`, `.b = v`) shows its type,
  the type it belongs to and its doc comment; a procedure or a macro shows its
  signature. Nothing is shown where there is nothing to say
  (keywords, literals, comments, strings).
  Completion also knows where the cursor is: after `#` it suggests the
  compiler instructions (and their words, such as `module`, `file`, `label`
  after `# import `); inside `# import module "` it lists the modules the
  compiler can see (next to the file as `./name`, and the
  `hen.modulePaths` and bundled library modules) and inside `# import file "`
  or `# embed "` the files under the folder; inside `# import module "x" {`
  it lists the module's labels and inside `# export {` this file's top-level
  declarations; and after `@(.` or `!(.` it offers the attributes for the
  thing the list is on (or nothing when it cannot tell). Elsewhere it lists
  the names in scope (locals, parameters, top-level declarations) with their
  types, plus the keywords and built-in types. No list appears inside
  comments or ordinary strings.
  It runs `henc`, which must be on `PATH` or beside it.
- **Syntax highlighting**: the SyntaxHighlighters repository has a folder
  for each editor, VS Code first.

:::{seealso}
- [henc](henc.md)
- [Libraries](libraries.md)
:::
