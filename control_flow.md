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
# import module "C" as C;
# import module "io" as io;

main {
    sint x = C.lib.rand();

    if x == 5 {
        io.print(ptrof("x is 5"));
    }
    else if x == 12 {
        io.print(ptrof("x is 12"));
    }
    else {
        io.print(ptrof("x is unknown"));
    }
}
```

### Single statement form

`then` is followed by exactly one statement. No braces are needed.

```hen
# import module "C" as C;
# import module "io" as io;

main {
    sint x = C.lib.rand();

    if x == 5 then
        io.print(ptrof("x is 5"));
    else if x == 12 then
        io.print(ptrof("x is 12"));
    else then
        io.print(ptrof("x is unknown"));
}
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
closing brace.

As in Zig, a name cannot be declared again inside a scope where it is
already visible, nested blocks and nested procedures included. Two `x`
that cannot be told apart are a compile error:

```hen
proc foo as () {
    sint x;
    () {
        sint x;      # -- compile error
    }
}

main {
    if ready {
        sint x;
        if ready {
            sint x;      # -- compile error: the same name as the x above
        }
    }
}
```

A scope named with a [label](loop.md#labels) can be told apart from the
one inside it, so there the inner name may be used again, as in C. The
outer one is reached through the label:

```hen
label z::if ready {
    sint x;
    if ready {
        sint x = z.x;    # -- fine: z.x is the outer x
    }
}
```

A [nested procedure](procedure.md#nested-procedures) cannot reach the
variables of the procedure around it at all, so its names never clash with
them.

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

A `when` can also take a [range](loop.md#ranges):

```hen
which x
when 0 then foo();
when 3..9 then bar();
else then;
```

### Every value: enums and tagged unions

A `which` over an [enum](enum.md), or over a
[tagged union](union.md#which-member-it-holds), with no `else` must name
every value or member. A missing one is a compile error, so adding a
value later shows every `which` that has to handle it:

```hen
type State as enum u008 { IDLE, CONNECTING, OPEN, CLOSED };

main {
    which s
    when IDLE then go();
    when CONNECTING, OPEN then wait();
    ;                                  # -- compile error: CLOSED is not handled
}
```

A tagged union may also hold no member yet, so `Value.void` counts as
one of its cases. It must be named too, unless the compiler can prove a
member was assigned:

```hen
which typeof(v)
when is Value.sint then print_int(v.num);
when is Value.Text then print(v.text);
;                                  # -- compile error: v may hold nothing; add Value.void
```

With an `else`, the missing values go to it.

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


## Loops

See [Loops](loop.md) for `for`, `loop`, `break`, `continue` and labels.

## Related constructs

`if` decides **while the program runs**. A look-alike decides **while the
program compiles**:

| Construct      | What it does | See |
|----------------|--------------|-----|
| `# run`       | resolved while compiling, then **disappears**: only the `# code` of the path taken is left | [Compile-Time Code](compile_time.md#generating-code-code) |

:::{seealso}
[Error Handling](error_handling.md) for `try`.
:::

:::{seealso}
[Modules](module.md) for the `# import module` lines in the examples.
:::
