# Libraries

A module can be built once into a **library**, and used from there by other
Hen programs, and by C. The library holds the compiled code; a **compiled
module interface**, a `.henc` file, tells Hen what is in it.

```sh
henc --emit-lib --emit-henc shapes.hen -o build/libshapes.a    # -- build/libshapes.a and build/shapes.henc
henc --module-path build main.hen -o app.exe                   # -- # import module "shapes" finds shapes.henc
```

## Building a library

| Command | Builds |
|---------|--------|
| `henc --emit-lib shapes.hen` | `libshapes.a`, a static library (`--emit-lib=static` is the same) |
| `henc --emit-lib=shared shapes.hen` | on Windows `shapes.dll`, and its import library `libshapes.dll.a`; on Linux `libshapes.so` |
| `henc --emit-obj shapes.hen` | `shapes.o`, an object file, not linked |

`-o` names the file. The library holds what the module
[exports](module.md#exporting-labels); everything else is private to it.
Two libraries can each use the same template: each keeps its own
instances, and they do not clash.

## The compiled module interface: .henc

`--emit-henc` writes `<module>.henc` beside the library (`--emit-henc=<file>`
names it). It is Hen source, made from the module's own text:

- `# meta` lines that describe the build;
- the module's imports;
- each exported procedure and variable, as an
  [`# import label`](compiler_instructions.md#import-label) of its name in
  the library;
- the exported types, constants and templates as written, with the private
  types and procedures they use;
- each exported label's doc comment (`# -- !`), so editors show it;
- the module's own doc comment (`# -- !^`), so editors show it on the
  module's name;
- the `# export` list.

It is made from the module as it is once `# run` and `# code` are done. A
label made by `# code`, or inserted with `# import file`, is like one typed in
the file:

```hen
# run if IS_OS_WINDOWS {
    # code `proc beep as () sint { return 4; }`;
}
# export beep;    # -- the .henc declares beep
```

A `.henc` belongs in the build folder, not beside the source. Never edit
one: change the `.hen` and build again. An exported variable needs its type
written (`var x = 3;` is a compile error with `--emit-henc`); a template
that uses a private variable is a compile error: export the variable.

### # meta

`# meta <keyword> <details>` describes the build. henc writes these lines
at the top of a `.henc`; the details run to the end of the line, with no
`;`. Written in a `.hen` file, `# meta` is a compile error.

| Keyword | Details |
|---------|---------|
| `format_version` | the `.henc` format, now 3: a library in an older one is built again |
| `henc_version` | the henc that wrote it |
| `module_name` | the module's name |
| `hash_number` | a hash of the `.hen` it was made from |
| `target` | the platform it was built for |
| `abi` | owner, project and `--redefine` options |
| `link` | the library file and its kind (static, shared, object) |
| `deps` | what it was built with: other libraries |

## Using a library from Hen

Import the module as usual: with no extension, `shapes.henc` is taken before
`shapes.hen` ([Finding a module](module.md#finding-a-module)).

```hen
# import module "shapes" as s;    # -- through --module-path build

proc main as () sint {
    return s.area(s.Size{6, 7}) - 42;
}
```

The library the `.henc` names (`# meta link`), and the ones it needs
(`# meta deps`), are linked without being named on the command line.

- A `.hen` beside the `.henc` that has changed since: a warning, "build it
  again"; the `.henc` is used.
- A `.henc` of another format, built for another platform, or with other
  `--redefine` options than this build: a compile error.

## Using a library from C

`--emit-c` writes a C header beside the library. The exports must be ones
C can call: see [Exporting to C](foreign.md#exporting-to-c).

```sh
henc --emit-lib --emit-c shapes.hen    # -- libshapes.a and shapes.h
gcc main.c libshapes.a -o app.exe
```

## Linking

henc links with its own built-in linker; nothing else is needed.

| Written | Means |
|---------|-------|
| `henc main.hen util.o libSDL3.a -o game.exe` | files ending in `.o .obj .a .lib .so .dll` are linked with the program |
| `henc a.o b.o -o game.exe` | with no `.hen` file, henc only links |
| `--lib=SDL3,m` | libraries by name (`libSDL3.a`, `SDL3.lib`, ...) |
| `--linker="-L libs"` | options for the linker: here, a folder to search |

In CMake, [`hen_library`](building.md#cmake) does all of this.

:::{seealso}
- [Modules](module.md)
- [Working with C](foreign.md)
- [henc](henc.md) for every option.
:::
