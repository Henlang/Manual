# Control Flow

## if

`if` runs code only when a condition is true. It comes in two forms.

| Form             | Written as              | Runs |
|------------------|-------------------------|------|
| Block            | `if condition { ... }`  | every statement inside the braces |
| Single statement | `if condition then ...;`| exactly one statement |

### Block form

Braces hold any number of statements.

```hen
# import module "math" as math;
# import module "io" as io;

sint x = math.random_sint();

if x == 5 {
    io.print("x is 5");
}
else if x == 12 {
    io.print("x is 12");
}
else {
    io.print("x is unknown");
}
```

### Single statement form

`then` is followed by exactly one statement. No braces are needed.

```hen
# import module "math" as math;
# import module "io" as io;

sint x = math.random_sint();

if x == 5 then
    io.print("x is 5");
else if x == 12 then
    io.print("x is 12");
else then
    io.print("x is unknown");
```

It also fits on one line:

```hen
if c == 3 then b *= 4;
```

:::{warning}
`then` covers **one** statement only. If you need a second statement, switch
to braces. Indenting a second line under `then` does not make it part of the
`if`.
:::

### Scope

A block has its own scope. A variable declared inside it is gone after the
closing brace, and it can shadow an outer variable of the same name:

```hen
sint z = 0;

if x < 20 {
    sint z = 25;    # -- a new z, visible only inside this block
}

# -- here z is still 0
```

:::{admonition} Design note
:class: design

Scope and shadowing for `if` blocks are assumed from an early draft and have
not been confirmed. See [Design Notes](design_notes.md#open-questions).
:::

## which and when

`which` and `when` are Hen's `switch` and `case`. They branch on one value,
and are as bare as branching gets: in most cases faster than a chain of
`if` and `else`.

```hen
which x
when 0 then return 5;
when 1 then return 7;
else then return 9;
```

Each `when` is followed by a value, then the code to run, in the
[single statement](#single-statement-form) form or as a block. `else`
catches every other value.

### No fall-through

Unlike C's `switch`, a `when` never runs on into the next one. Each `when`
and the `else` ends by itself; there is no `break` to forget.

Where C would let several cases fall through to the same code, a `when`
lists several values instead:

```hen
which x
when 0, 1, 3 {
}
when 4, 8, 9 then;    # -- nothing to do
else {
}
```

A `when` can also take a [range](range.md):

```hen
which x
when 0 then foo();
when 3..9 then bar();
else then;
```

### Where which ends

A `which` ends after its `else`, or after its last `when` when there is no
`else`. To make the end explicit, add an extra `;`. It is optional.

```hen
which x
when 0 then foo();
when 1 then bar();
;
```

`break` inside a `when` leaves the `which` early. Inside a loop, see
[Loops and which](loop.md#loops-and-which).

### Choosing a value: set

`which` can also give a value. `set` says what the value is.

```hen
sint y = which x
    when 0 then set 5;
    when 1 then set 7;
    else then set 9;
```

Without an `else`, a `which` that gives a value may find no `when` that
matches. Then there is no value to give, and the program
[aborts](error_handling.md).

```hen
sint y = which x
    when 0 then set 5;
    when 1 then set 7;
;    # -- x is 2: abort
```

:::{tip}
Give an `else` whenever `which` gives a value, unless every possible value
has its own `when`.
:::

`set` is also how a [`try` block](error_handling.md#handling-an-error-try)
gives its value.

:::{admonition} Design note
:class: design

Whether `set` is a keyword or a compiler instruction (`# set`) is still
open. The manual recommends a keyword. See
[Design Notes](design_notes.md#which-and-when).
:::

## Loops

See [Loops](loop.md) for `for`, `loop`, `break`, `continue` and labels.

## Related constructs

`if` decides **while the program runs**. Two look-alikes decide **while the
program compiles**:

| Construct      | What it does | See |
|----------------|--------------|-----|
| `# run if`     | runs logic at compile time | [Macro Programming](macro.md#run-if) |
| `# import if` | chooses which source code is inserted; its braces have **no scope** | [Compiler Instructions](compiler_instructions.md#import-if-code-generation) |

:::{seealso}
[Error Handling](error_handling.md) for `try`.
:::

:::{seealso}
[Modules](module.md) for the `# import module` lines in the examples.
:::
