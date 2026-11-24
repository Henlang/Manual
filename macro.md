# Macro Programming

Macro programming is work the compiler does **during compilation**, before
the source is turned into binary. Nothing on this page costs anything while
the program runs.

It covers four things:

| Task | Tool |
|------|------|
| Name constants and types | `as`, `type` |
| Run logic at compile time | [`# run`](compiler_instructions.md#run) |
| Generate source code | [`# import if`](compiler_instructions.md#import-if-code-generation) |
| Have the compiler write glue code | [`# macro`](automation.md) |

## Macro keywords

| Keyword  | Purpose |
|----------|---------|
| `type`   | declare a type name |
| `isdef`  | test whether a name is defined |
| `sizeof` | the size of a type or value |
| `typeof` | the type of a value |
| `alignof` | the alignment of a type, in bytes |
| `countof` | the number of elements in an array; `countof<d032>(x)` counts in elements of `d032` instead |
| `as`     | bind a name permanently (a constant) |

## Constants and type aliases

One rule covers both values and types:

- **`as`** binds a name **permanently**. It is a constant.
- **`=`** binds a name that **can change later**. It is a variable.

### Types

```hen
type byte as u008;    # -- constant, not a variable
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

`# run` runs code during compilation instead of in the finished program.

### Running a procedure with run

```hen
# run bar();
```

`bar` runs once, while compiling.

`# run` can also give a value. This is the only way to set a module
variable with a procedure: at the top of a module, values must be known
while compiling.

```hen
sint x = # run foo();    # -- foo runs while compiling
sint y = foo();          # -- compile error at the top of a module
```

### run if

```hen
# run if foo() then # print "hello";
```

The condition is worked out while compiling. Here, if `foo()` is true, the
compiler prints `hello`.

:::{important}
`foo` must be a procedure the compiler can resolve **completely** at compile
time.
:::

:::{note}
`# run` is a demand. Without it, the compiler *may* still resolve a
procedure at compile time by itself when the procedure is simple enough.
:::

:::{note}
The `macro` keyword has been removed. `macro bar();` is now `# run bar();`,
and `macro if` is now `# run if`. The word lives on in
[`# macro`](automation.md), which declares an automation.
:::

## Generating code

`# run` runs logic. To choose which **source code** ends up in the program,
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

:::{seealso}
- [Control Flow](control_flow.md) for the regular `if`.
- [Automations](automation.md) for `# macro object` and `# macro proc`.
- [Platforms and Features](platform.md#feature-enums) for testing platform
  features.
:::
