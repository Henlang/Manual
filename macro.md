# Macro Programming

Macro programming is **programming the source code**.

Macros are resolved during compilation, before the source is turned into
binary. Nothing on this page costs anything while the program runs.

## Macro keywords

| Keyword  | Purpose |
|----------|---------|
| `type`   | declare a type name |
| `def`    | test whether a name is defined |
| `sizeof` | the size of a type or value |
| `typeof` | the type of a value |
| `is`     | test a type |
| `as`     | bind a name permanently (a constant) |
| `macro`  | make the following construct run at compile time |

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
var MAX as 100;
var MIN as s016(20);
```

:::{tip}
Prefer `as` unless you really need to rebind the name. A constant can never
surprise the reader further down the file.
:::

## macro if

`macro if` chooses which **source code** gets compiled. The block opens with
`begin` and closes with `end`.

```hen
macro if x == 40 begin
sint a = 20;
sint b = 40;
else
sint a = 5;
sint b = 10;
end
```

Only the chosen branch is inserted into the program. The other branch is
discarded as if it had never been written.

:::{important}
**A `macro if` block has no scope.** The chosen code is inserted directly into
the surrounding code, so anything it declares is still visible after `end`.
In the example above, `a` and `b` can be used by the code that follows.
:::

### Testing whether a name exists

`def` is true when a name is defined. Combine tests with `and` and `not`.

```hen
macro if def x begin
x = 40;         # -- x exists: this line is inserted
else
sint x;         # -- x does not exist: this line is inserted
end
```

### Working with regular code

A regular [`if`](control_flow.md#if) produces program logic. A `macro if`
produces source code. They can be mixed freely:

```hen
sint a = 1;
sint b = 2;
sint c = 3;

if c == 3 then b *= 4;

macro if def y begin
a = b * y + c;
else
sint y = 0;
end

y += a;

macro if def b and not def z begin
# line aa:
sint z = a * b * c * y;
else
# error \f"unable to define z see line {aa}"
end
```

Reading it from the top:

1. `y` is not defined, so the first `macro if` inserts `sint y = 0;`.
2. Because the block has no scope, `y += a;` can use that `y`.
3. `b` is defined and `z` is not, so the second `macro if` inserts the
   declaration of `z`.

:::{tip}
Do not indent the body of a `macro if`. Keeping it at the same level as the
code around it shows that it becomes part of that code.
:::

:::{admonition} Design note
:class: design

The `begin ... end` form replaces two earlier ideas: the scopeless block
`#{ ... #}` and double braces `{{ ... }}`. The reasoning is in
[Design Notes](design_notes.md#macro-if-blocks).
:::

:::{seealso}
- [Compiler Instructions](compiler_instructions.md) for `# line`, `# error`,
  `# include` and `# embed`.
- [Control Flow](control_flow.md) for the regular `if`.
- [Primitive Types](primitive_types.md#platform-restrictions) for the `HAVE_`
  defines you can test with `def`.
:::
