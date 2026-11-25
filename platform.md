# Platforms and Features

Hen does not only target desktops. It also targets mobiles and all sorts of
embedded devices. Not every platform can do everything, so the language is
split into **features**.

## Features

Core features
: Everything the language provides by default.

Requested features
: Extras that you ask the compiler for, with `# feature`.

```hen
# feature USE_R080_TYPE;

r080 x = 40.5;    # -- the 80-bit real is now available
```

| Type   | Size     | Notes                                           |
|--------|----------|-------------------------------------------------|
| `r080` | 10 bytes | requested feature: `# feature USE_R080_TYPE;`   |

:::{warning}
A platform may not support every feature, **core or requested**. On a 16-bit
embedded system, for example, `s064` may not exist. If you use a feature the
target platform does not support, you get a compile error.
:::

There are two ways to handle an unsupported feature.

## Redefine from the command line

Pass `--redefine` to the compiler to swap one type for another.

```console
hen --redefine r064=r032 main.hen
```

Everywhere your code uses `r064`, the compiler compiles it as `r032`. Your
source code is not changed.

:::{tip}
This is the recommended method. The code stays the same for every platform,
and the difference lives in the build command.
:::

## Feature enums

For more precision, test for a feature in the code. Just before compilation,
the compiler defines an enum for every possible feature, set for the platform
it is compiling for.

```hen
# code if HAS_R064_TYPE {
    r064 x = 40.5;
} else {
    r032 x = 40.5;
};
```

:::{note}
The example uses [`# code if`](compiler_instructions.md#code)
so that `x` is still visible afterwards. A regular `if` can test a feature
enum as well, but anything declared inside its braces stays inside them.
:::

## Predefined values

The compiler also defines some values about the platform it compiles for.
They can be tested the same way.

| Name | Is `true` when |
|------|----------------|
| `IS_ENDIAN_LITTLE` | the platform stores the lowest byte of a number first |
| `IS_ENDIAN_BIG` | the platform stores the highest byte of a number first |

```hen
# code if IS_ENDIAN_LITTLE {
    u032 tag as @(.LEnd) 0c(d032)"RIFF";
} else {
    u032 tag as 0c(d032)"RIFF";
};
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
hen --redefine sint=s064 main.hen
```

:::{important}
`type sint as s032;` is a compile error. A type default is defined by the
compiler, and code cannot define it again.
:::

### A command file

Instead of writing every option on the command line, list them in a
**command file**, one per line, and give the file to the compiler:

```text
--project com.website.projectname
--redefine sint=s064
--redefine r064=r032
```

`--project` names the project. It is part of every
[type id](high_level_types.md#how-a-type-is-recognised), so it must be
unique.

```console
hen @build.txt main.hen
```

:::{seealso}
- [Primitive Types](primitive_types.md) for the sized types.
- [Compiler Instructions](compiler_instructions.md) for `# feature` and
  `# code`.
- [Macro Programming](macro.md#constants-and-type-aliases) for creating your
  own type names.
:::
