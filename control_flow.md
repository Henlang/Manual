# Control Flow

## if

`if` runs code only when a condition is true. The block starts at `then` and
finishes at `end`.

```hen
sint x = 10;
sint y = 20;
sint z = 0;

if x < 20 then
    z = 25;
end
```

A short form puts one statement on the same line:

```hen
if c == 3 then b *= 4;
```

:::{admonition} Design note
:class: design

Having both the `then ... end` form and the one-statement `then ...;` form
makes it unclear where an `if` finishes. The recommendation is to always
require `end`. See [Design Notes](design_notes.md#open-questions).
:::

### Scope

A regular `if` block has its own scope. A variable declared inside it is gone
after `end`, and it can shadow an outer variable of the same name:

```hen
sint z = 0;

if x < 20 then
    sint z = 25;    # -- a new z, visible only inside this block
end

# -- here z is still 0
```

:::{warning}
`if` and [`macro if`](macro.md#macro-if) look alike but do different jobs.

- `if` makes a decision **while the program runs**. Its block has scope.
- `macro if` makes a decision **while the program compiles**. It inserts
  source code and has no scope.
:::

:::{admonition} To be written
:class: todo

`else` for regular `if`, loops, and error branching with
[`errn`](other_types.md).
:::
