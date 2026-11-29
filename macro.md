# Macro Programming

Macro programming is work the compiler does **during compilation**, before
the source is turned into binary. Nothing on this page costs anything while
the program runs.

It covers four things:

| Task | Tool |
|------|------|
| Name constants and types | `as`, `type` |
| Run logic at compile time | [`# run`](compiler_instructions.md#run) |
| Generate source code | [`# code`](compiler_instructions.md#code) |
| Have the compiler write glue code | [`# macro`](automation.md) |

## Macro keywords

| Keyword  | Purpose |
|----------|---------|
| `type`   | declare a type name |
| `is`     | test what kind of thing a name is, or what type |
| `sizeof` | the size of a type or value |
| `typeof` | the type of a value |
| `alignof` | the alignment of a type, in bytes |
| `offsetof` | the byte offset of a member or element |
| `countof` | the number of elements in an array; `countof<d032>(x)` counts in elements of `d032` instead |
| `as`     | bind a name permanently (a constant) |

## Testing names: is

`is` asks **what kind of thing** a name is, or **what type** it has. The
answer is known while compiling. `is` is only for kinds and types; values
are compared with `==`.

After `is` comes a kind (`var`, `type`, `proc`, `label`, `struct`,
`union`, `enum`) or a type. Adding **`as`** asks for a constant too: a
name bound with [`as`](#constants-and-type-aliases).

```hen
sint x;
sint y as 5;
type z as sint;

x is var;              # -- true
x is as var;           # -- false: x can change
y is var;              # -- true
y is as var;           # -- true
x is type;             # -- false
z is type;             # -- true
z is as type;          # -- true
z is sint;             # -- true
z is as sint;          # -- true
typeof(x) is sint;     # -- true
typeof(x) is as sint;  # -- false: x is not a constant
```

The other kinds work the same way:

```hen
type a as struct { sint; };
proc b as () {};
type c as union { sint; };
type d as enum s032 { X };

a is struct;           # -- true
b is proc;             # -- true
b is as proc;          # -- true
c is union;            # -- true
d is enum;             # -- true
```

`x is _` asks whether `x` exists at all, whatever it is:

```hen
x is _;                # -- true
w is _;                # -- false: there is no w
```

`is not` turns any test round:

```hen
w is not _;            # -- true: there is no w
x is not type;         # -- true
```

`not` binds to the name next to it, so `not z is _` means
`(not z) is _`. Write `z is not _`, or `not (z is _)`.

`which` can test kinds and types with `when is`:

```hen
which typeof(x)
when is sint {}
when is real {};
```

:::{important}
`is` is answered while compiling, with one exception: on an
[`Object`](high_level_types.md#object-a-pointer-to-any-type), it is checked
while the program runs.
:::

:::{admonition} Design note
:class: design

`isdef x` is now `x is _`. The tests on `struct`, `union`, `enum`, `proc`
and `label`, and `when is`, follow the pattern of the others. Whether
`typeof` on a [tagged union](union.md#tagged-by-default) gives the union or
the member it holds is open. See
[Design Notes](design_notes.md#testing-names-is).
:::

## Byte offsets: offsetof

`offsetof` gives the **byte offset** of a member or element from the start
of its type or variable, as C's `offsetof` does. It is worked out while
compiling.

```hen
type Foo as struct {
    sint a;
    real b;
    sint c;
};

offsetof(Foo.a);       # -- 0

[10 sint] a;

offsetof(a.[3]);       # -- 3 * sizeof(sint)
```

Members (`.name`), elements (`.[3]`) and inherited types (`.Pos`) can be
chained as far as needed:

```hen
type Bar as struct {
    sint id;
    Foo foo;
    [8 sint] list;
};

offsetof(Bar.foo.c);       # -- c inside the member foo
offsetof(Bar.list.[5]);    # -- element 5 of the member list
offsetof(Dim.Pos.x);       # -- x, through the inherited Pos
```

:::{note}
Do not confuse it with [`ptr_offset`](pointer.md#pointer-arithmetic), which
moves a pointer.
:::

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

:::{note}
`# run` is a demand. Without it, the compiler *may* still resolve a
procedure at compile time by itself when the procedure is simple enough.
:::

:::{note}
The `macro` keyword has been removed. `macro bar();` is now `# run bar();`,
and `macro if` became `# run if`, which is now
[`# code`](compiler_instructions.md#code). The word lives on in
[`# macro`](automation.md), which declares an automation.
:::

## Generating code

`# run` runs logic. To choose which **source code** ends up in the program,
use `# code`:

```hen
# code foo() then # print "hello";

# code if x is _ {
    x = 5;      # -- this code is being generated, not run
} else {
    sint x;     # -- same
};
```

:::{seealso}
[Compiler Instructions](compiler_instructions.md#code) for the full
description and a longer example.
:::

:::{seealso}
- [Control Flow](control_flow.md) for the regular `if`.
- [Automations](automation.md) for `# macro object` and `# macro proc`.
- [Platforms and Features](platform.md#feature-enums) for testing platform
  features.
:::
