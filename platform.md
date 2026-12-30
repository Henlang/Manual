# Platforms and Features

Hen does not only target desktops. It also targets mobiles and all sorts of
embedded devices. Not every platform can do everything, so the language is
split into **features**.

## Features

Core features
: Everything the language provides by default.

Requested features
: Extras that you ask the compiler for, with `# feature NAME;`. Hen has no
  requested features at present.

:::{warning}
A platform may not support every feature, **core or requested**. On a 16-bit
embedded system, for example, `s064` may not exist. If you use a feature the
target platform does not support, you get a compile error.
:::

## Feature enums

To handle a feature that may be missing, test for it in the code. Before
compiling, the compiler defines an enum for every possible feature, set
for the platform it is compiling for.

```hen
# run if HAS_R064_TYPE {
    # code `r064 x = 40.5;`;
} else {
    # code `r032 x = 40.5;`;
}
```

:::{note}
The example uses [`# run`](compile_time.md#generating-code-code) so that
`x` is still visible afterwards. A regular `if` can test a feature enum as
well, but anything declared inside its braces stays inside them.
:::

## Predefined values

The compiler also defines some values about the platform it compiles for.
They can be tested the same way.

| Name | Is `true` when |
|------|----------------|
| `IS_ENDIAN_LITTLE` | the platform stores the lowest byte of a number first |
| `IS_ENDIAN_BIG` | the platform stores the highest byte of a number first |
| `IS_OS_WINDOWS`, `IS_OS_LINUX`, `IS_OS_MACOS` | the program is for that operating system |
| `IS_OS_EMSCRIPTEN` | the program is for a web page, through Emscripten (`wasm32-unknown-emscripten`) |
| `IS_OS_NONE` | the program runs with no operating system (`thumbv7em-none-eabi`, `wasm32-unknown-unknown`) |
| `IS_ARCH_X86_64`, `IS_ARCH_X86` | x86-64; 32-bit x86 |
| `IS_ARCH_AARCH64`, `IS_ARCH_ARM` | 64-bit ARM; 32-bit ARM and Thumb |
| `IS_ARCH_RISCV`, `IS_ARCH_WASM` | RISC-V (32 or 64 bits); WebAssembly |

They follow [`--target`](henc.md#targets).

```hen
# run if IS_ENDIAN_LITTLE {
    # code `u032 tag as @(.LEnd) 0c(d032)"RIFF";`;
} else {
    # code `u032 tag as 0c(d032)"RIFF";`;
}
```

## Type defaults

The built-in types are the sized ones: `s032`, `r032`, `b008` and so on.

`sint`, `uint`, `real`, `bool` and `data` are **not** built-in types. They are
**type defaults**: names the compiler defines for you at compile time, and
which can be different on different platforms.

Compiling for a desktop x64 system, the compiler might use:

```text
sint=s032
uint=u032
real=r032
bool=b008
data=d008
```

:::{tip}
Use a type default when you want "a sensible integer for this platform". Use
a sized type such as `s032` when the exact width matters, for example in a
file format or a hardware register.
:::

### Changing a type default

A type default can only be changed **on the compiler command line**, never
in the code. That way one module cannot quietly mean something different by
`sint` from the next.

```console
henc --redefine sint=s064 main.hen
```

:::{important}
`type sint as s032;` is a compile error. A type default is defined by the
compiler, and code cannot define it again.
:::

### A command file

Instead of writing every option on the command line, list them in a
**command file**, one per line, and give the file to the compiler:

```text
--owner=com.example
--project=graphics
--redefine sint=s064
--redefine real=r032
```

`--owner` and `--project` [name the project](module.md#naming-a-project).
`--module-path` adds a folder to [search for modules](module.md#finding-a-module).

`--define` gives the code a constant of your own, for choosing code while
compiling. With no value it is `true`:

```text
--define LOG
--define LEVEL=2
```

```hen
# run if LOG {
    # code `io.print(ptrof("starting"));`;
}
```

A name that is not defined does not exist: test for it with
[`declareof(LOG)`](compile_time.md#whether-a-name-exists-declareof-and-defineof).

```console
henc project.hencompile main.hen
```

A command file ends in `.hencompile`. A `# --` comment in it runs to the
end of the line.

### Optimization and checks

The compiler command is `henc`. `-O0` is the default optimization level;
`-O1`, `-O2` and `-O3` choose one, and a bare `-O` means `-O2`.

`--release` selects the release check defaults: overflow stays checked
(unless the optimizer proves it unnecessary), while division-by-zero and
narrowing checks are off. Debug builds check all three. The flags
`--overflow-check` / `--no-overflow-check`, `--div0-check` /
`--no-div0-check` and `--narrow-check` / `--no-narrow-check` override the
defaults. See [Checks in each build](operator.md#checks-in-each-build).

:::{seealso}
- [Primitive Types](primitive_types.md) for the sized types.
- [Compiler Instructions](compiler_instructions.md) for `# feature`,
  `# run` and `# code`.
- [Type names](variable.md#type-names) for creating your
  own type names.
:::
