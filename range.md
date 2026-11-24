# Ranges

A range creates a sequence of values without listing them one by one. Write
`..` between two numeric values.

```hen
1..20;    # -- 1 to 20 inclusive
```

A range value is a series of items. It can be used to initialize an array,
and it can be used in a [`for` loop](loop.md#for).

## Where a range stops

Ranges are **inclusive** by default. A symbol after the `..` changes where
the range stops.

| Written  | Stops                               | Example gives |
|----------|-------------------------------------|---------------|
| `1..20`  | at 20 (same as `..=`)               | 1 to 20       |
| `1..=20` | at 20                               | 1 to 20       |
| `1..<20` | before 20                           | 1 to 19       |
| `1..>20` | at the first value greater than 20  | 1 to 21       |

```hen
1..20 == 1..=20;    # -- the same range
1..<20;             # -- stops less than 20
1..>20;             # -- stops at the first value greater than 20
```

## Changing the step

Attributes in front of a range change how it moves from one value to the
next.

### The step shortcut

For a fixed step, set `.step`:

```hen
@(.step=2) 0..20;    # -- every second number
```

### The explicit form

`.step` is a shortcut for `.iterate`: a procedure that takes the current
value and gives back the next one. The procedure is written as a
[code string](literal.md#code-strings), between backticks. The line below
does the same as the shortcut:

```hen
@(.iterate=`(sint) sint { return $1 + 2; }`) 0..20;
```

:::{tip}
Use `.step` whenever the step is fixed. Keep `.iterate` for sequences a
single step cannot describe.
:::

:::{note}
With a custom step, a range may never land exactly on its end value. The
stop symbol decides what happens then: `..<` stops below the end, `..>` stops
at the first value past it.
:::

:::{admonition} To be written
:class: todo

- Initializing an array from a range.
- Ranges of non-integer values.
:::

:::{seealso}
- [Literals](literal.md) for numeric values.
- [Loops](loop.md)
:::

:::{note}
`of` is gone. `0..20 of (.step=2)` is now `@(.step=2) 0..20`.
:::
