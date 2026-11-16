# Macro Programming

Macro programming is work the compiler does **during compilation**, before
the source is turned into binary. Nothing on this page costs anything while
the program runs.

It covers three things:

| Task | Tool |
|------|------|
| Name constants and types | `as`, `type` |
| Run logic at compile time | `macro` |
| Generate source code | [`# import if`](compiler_instructions.md#import-if-code-generation) |

## Macro keywords

| Keyword  | Purpose |
|----------|---------|
| `type`   | declare a type name |
| `isdef`  | test whether a name is defined |
| `sizeof` | the size of a type or value |
| `typeof` | the type of a value |
| `as`     | bind a name permanently (a constant) |
| `macro`  | run the following construct at compile time |

## Constants and type aliases

One rule covers both values and types:

- **`as`** binds a name **permanently**. It is a constant.
- **`=`** binds a name that **can change later**. It is a variable.

### Types

```hen
type sint as s032;    # -- constant, not a variable
type float = r032;    # -- variable type: can change later
float = r064;
```

### Values

```hen
sint x as 10;
real y as 7.9;

var MAX as 100;
var MIN as s016(20);
```

:::{tip}
Prefer `as` unless you really need to rebind the name. A constant can never
surprise the reader further down the file.
:::

## Running logic at compile time

Put `macro` in front of a construct and it runs during compilation instead of
in the finished program.

### macro if

```hen
macro if foo() then # print "hello";
```

:::{important}
`foo` must be a procedure the compiler can resolve **completely** at compile
time.
:::

### macro call

```hen
macro bar();
```

`bar` runs once, while compiling.

:::{note}
`macro` is a demand. Without it, the compiler *may* still resolve a procedure
at compile time by itself when the procedure is simple enough.
:::

## Generating code

`macro` runs logic. To choose which **source code** ends up in the program,
use `# import if` with `isdef`:

```hen
# import if isdef x {
    x = 5;      # -- this code is being inserted, not run
} else {
    sint x;     # -- same
};
```

:::{seealso}
[Compiler Instructions](compiler_instructions.md#import-if-code-generation)
for the full description and a longer example.
:::

:::{admonition} Design note
:class: design

`# import if` replaces the earlier `macro if ... begin ... end` code
generation form, `def` became `isdef`, and `is` was removed. See
[Design Notes](design_notes.md#decisions).
:::

:::{seealso}
- [Control Flow](control_flow.md) for the regular `if`.
- [Platforms and Features](platform.md#feature-enums) for testing platform
  features.
:::
