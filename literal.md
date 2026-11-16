# Literals

A literal is a value written directly in the source code.

## Overview

| Literal            | Example           | Type(s)                      |
|--------------------|-------------------|------------------------------|
| Negative integer   | `-42`             | signed integers              |
| Integer            | `50`              | signed and unsigned integers |
| Hexadecimal        | `0xFF`            | integers                     |
| Binary             | `0b1010`          | integers                     |
| Octal              | `0o077`           | integers                     |
| Unicode code point | `0u00A9`          | integers                     |
| Character          | `0c"A"`           | integers                     |
| Real               | `40.5`            | real numbers                 |
| String             | `"Hello"`         | data                         |
| Block string       | `"""Hello"""`     | data                         |
| Raw string         | `\r"C:\path"`     | data                         |
| Format string      | `\f"x is {x}"`    | data                         |

## Integer literals

```hen
s032 a = -42;       # -- negative: signed integers only
u032 b = 50;        # -- fits signed and unsigned
u008 c = 0xFF;      # -- hexadecimal
u008 d = 0b1010;    # -- binary
u008 e = 0o077;     # -- octal
u032 f = 0u00A9;    # -- unicode code point (the copyright sign)
```

Signed integers hold positive and negative values. Unsigned integers have no
negatives: they run from `0` to their maximum.

:::{warning}
A negative literal such as `-42` can only be given to a **signed** integer
type.
:::

### Underscores

Numbers can contain underscores to make them easier to read. An underscore
can go anywhere between two digits. It does not change the value.

```hen
u008 flags = 0b1_000_000;
u032 big   = 4_000_000_000;
```

## Real literals

A number with a decimal point is a real number.

```hen
r032 a = 40.5;
real b as 7.9;
```

## Character literals

`0c"..."` is the numeric value of one character.

```hen
s032 a = 0c"😀";
```

Characters are UTF-8. One character takes up to 4 bytes, and a grapheme (what
a reader sees as one symbol) can take more.

:::{warning}
A character does not always fit in a single integer. When it does not, it
acts as an **array of integers**, and an array must be used to store it and
to compare it.
:::

## String literals

A string is text between double quotes. Strings are
[raw data](primitive_types.md#raw-data).

```hen
"Hello"
```

### Numeric escapes

Inside a normal or format string, `\c` inserts a character by its number and
`\e` ends the number. Decimal, hexadecimal (`0x`) and unicode (`0u`) numbers
are accepted.

```hen
"\c65\elrick is my name";              # -- 65 is "A": Alrick is my name
"Hello, I am \c0xffeedd\e years old";
"I am \c0uddee1100\e years old";
```

:::{tip}
The closing `\e` is what lets ordinary text follow straight after the number,
as in `\c65\elrick`.
:::

### Block strings

Three double quotes make a block string. The text is stored **as is**,
including its line breaks.

```hen
"""3-double quotes create a block string.
That reads text newlines
to allow strings to break
like this."""
```

A line break straight after the opening quotes, or straight before the
closing quotes, is part of the text too:

```hen
"""
This string starts with a line break
and ends with one.
"""
```

A backslash at the end of a line removes that line break. This string has
its quotes on their own lines, but starts and ends without a line break:

```hen
"""\
3-double quotes create a block string.
That reads text newlines
to allow strings to break
like this.\
"""
```

:::{note}
A block string can sit on one line, `"""On the same line"""`, but then it is
no different from a normal string.
:::

### Raw strings

A string prefixed with `\r` is a raw string. Escape sequences are ignored:
every symbol stands for itself.

```hen
\r"This is a raw string. Backslash \ means nothing here, likewise curly brace {}";
\r"C:\\paths\"    # -- useful for representing paths
```

:::{warning}
Because backslash means nothing, `\"` does **not** put a quote inside a raw
string. The quote ends it.
:::

### Format strings

A string prefixed with `\f` is a format string. Names inside `{ }` are
replaced by their values.

```hen
# print \f"x is {x}";
```

## Summary of string prefixes

| Prefix | Kind          | Escapes | `{ }` |
|--------|---------------|---------|-------|
| none   | normal string | yes     | plain text |
| `\f`   | format string | yes     | replaced by a value |
| `\r`   | raw string    | no      | plain text |

:::{admonition} To be written
:class: todo

- Exponents in real literals.
- The full list of escape sequences.
- Where format strings can be used outside compiler instructions.
:::

:::{seealso}
- [Ranges](range.md) for `1..20`.
- [Primitive Types](primitive_types.md) for the integer, real and data types.
- [Variables](variable.md#uninitialized-variables) for leaving a variable
  uninitialized.
:::
