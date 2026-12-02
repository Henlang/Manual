# Compile-Time Code

Some work happens while the program **compiles**, not while it runs. It
costs nothing in the finished program.

| Task | Tool |
|------|------|
| Name constants and types | [`as`](variable.md#constants), [`type`](variable.md#type-names) |
| Ask about a type or a value | [`sizeof`, `typeof`, `alignof`, `countof`, `offsetof`](#asking-about-types) |
| Test what a name is | [`is`](#testing-names-is) |
| Run a procedure | [`# run`](#running-a-procedure-run) |
| Choose which code is compiled | [`# code`](#generating-code-code) |
| Have the compiler write glue code | [Macro Automations](automation.md) |

## Asking about types

| Keyword | Gives |
|---------|-------|
| `sizeof(x)` | the size of a type or value, in bytes |
| `typeof(x)` | the type of a value |
| `alignof(T)` | the alignment of a type, in bytes |
| `countof(x)` | the number of elements in an array |
| `countof<d032>(x)` | the same, counted in elements of `d032` |
| `offsetof(T.m)` | the byte offset of a member or element |

### offsetof

`offsetof` gives the **byte offset** of a member or element from the start
of its type or variable, as C's `offsetof` does.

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

Members (`.name`), elements (`.[3]`) and inherited types (`.Pos`) chain as
far as needed:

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

`offsetof` gives a number. [`ptr_offset`](pointer.md#pointer-arithmetic)
gives a pointer.

## Testing names: is

`is` asks **what kind of thing** a name is, or **what type** it has. Values
are compared with `==`; `is` is only for kinds and types.

After `is` comes a kind (`var`, `type`, `proc`, `label`, `struct`,
`union`, `enum`) or a type. `is as` also asks for a
[constant](variable.md#constants).

```hen
sint x;
sint y as 5;
type z as sint;

x is var;              # -- true
x is as var;           # -- false: x can change
y is as var;           # -- true
z is type;             # -- true
z is sint;             # -- true
typeof(x) is sint;     # -- true
typeof(x) is as sint;  # -- false: x is not a constant
```

The other kinds work the same way:

```hen
type a as struct { sint; };
proc b as () {};

a is struct;           # -- true
b is proc;             # -- true
b is as proc;          # -- true
```

`x is _` asks whether `x` exists at all. `is not` turns any test round:

```hen
x is _;                # -- true
w is not _;            # -- true: there is no w
```

`not` binds to the name next to it: `not z is _` means `(not z) is _`.
Write `z is not _`, or `not (z is _)`.

`which` tests kinds and types with `when is`:

```hen
which typeof(x)
when is sint {}
when is real {};
```

`is` is answered while compiling, with one exception: on an
[`Anything`](high_level_types.md#anything-a-pointer-to-any-type), it is checked
while the program runs.

:::{admonition} Design note
:class: design

The kinds `struct`, `union`, `enum`, `proc` and `label` follow the pattern
of the others and are not yet confirmed. Whether `typeof` on a
[tagged union](union.md#tagged-by-default) gives the union or the member it
holds is open. See [Design Notes](design_notes.md#testing-names-is).
:::

## Running a procedure: run

`# run` runs code while compiling.

```hen
# run bar();
```

`# run` can also give a value. At the top of a module, values must be
known while compiling, so this is the only way to set a module variable
with a procedure:

```hen
sint x = # run foo();    # -- foo runs while compiling
sint y = foo();          # -- compile error at the top of a module
```

The procedure must be one the compiler can resolve completely.

`# run` is a demand. Without it, the compiler may still run a simple
procedure while compiling, on its own.

## Generating code: code

`# code` **optionally generates code**. When its condition is true while
compiling, the code becomes part of the program. When it is false, the code
is dropped, as if it had never been written.

The code to generate is always a [code string](literal.md#code-strings),
between backticks. That makes it plain which code is generated rather than
run. Code over several lines goes between three backticks, as a block
string goes between three quotes.

```text
# code <condition> `<code>`;
```

```hen
# code true `return 20;`;
# code true `yield 5;`;
# code foo() `# print "hello";`;
```

The condition must be something the compiler can resolve completely: a
constant, a [feature enum](platform.md#feature-enums), an
[`is` test](#testing-names-is), or a procedure it can run.

`# code` can go **anywhere**: among statements, at the top of a module, or
in the middle of an expression.

### Choosing between two codes: if

With `if`, an `else` gives the code for when the condition is false:

```hen
# code if x is _ `x = 5;` else `sint x;`;
```

`# code if` does not branch while the program runs. It selects source code.
So **a code string has no scope**: anything the chosen code declares is
still visible afterwards, unlike in a regular
[`if` block](control_flow.md#scope).

Tests combine with `and` and `not`, and generated code mixes freely with
regular code:

```hen
sint a = 1;
sint b = 2;
sint c = 3;

# code
if y is _
`    a = b * y + c;`
else
`    sint y = 0;`
;

y += a;    # -- the y declared above

# code
if b is _ and z is not _
`    sint z = a * b * c * y;`
else
`    # error "unable to define z";`
;
```

Several lines of code go in a block code string:

````hen
# code if HAS_LOG ```
    sint level = 2;
    log_start(level);
```;
````

### Choosing by value: which

`which` works too, with the same `when` and `else` as a regular
[`which`](control_flow.md#which-and-when). Each choice is the code string to
generate:

```hen
sint x = # code which VAL
    when true `0`
    else `1`;
```

If `VAL` is `true` while compiling, only `0` is generated, and `x` is `0`.
Nothing is left to decide while the program runs.

### Part of an expression

A code string can generate **part** of a statement, such as an operator:

```hen
sint x = 5
    # code if PLUS `+` else `-`
    4;    # -- 5 + 4 when PLUS is true, 5 - 4 otherwise
```

### Safer than the C preprocessor

`# code` works on Hen code, not on text. Generated code is checked like any
other code: its syntax, its types and its names.

| C preprocessor trap | `# code` |
|---------------------|----------|
| A misspelt name in `#if` is quietly `0` | an unknown name is a compile error; test for it with `x is _` |
| The condition knows no types: `#if sizeof(int) == 4` does not work | the condition is a Hen expression, with types, `sizeof` and procedures |
| Code is pasted as text, so `2 * X` with `#define X 1 + 1` gives `3` | code is parsed before it is placed, so it keeps its meaning |
| A macro with two statements breaks an `if` without braces | a code string is parsed where it is placed, as one piece |
| Macro names ignore scopes and collide with ordinary names | `# code` has no names of its own |
| Errors point at the expanded text, with the wrong line | errors point at the code that was written |
| Half-written code is only noticed after expansion, if at all | every branch is parsed, even the one that is dropped |

:::{admonition} Design note
:class: design

Open: whether the dropped branch is **type** checked as well as parsed,
where the code ends, and in which pass `# code` is resolved. See
[Design Notes](design_notes.md#the-code-instruction).
:::

:::{seealso}
- [Compiler Instructions](compiler_instructions.md) for every instruction.
- [Platforms and Features](platform.md#feature-enums) for testing what the
  platform has.
:::
