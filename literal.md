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
| Real               | `40.5`, `5e10`    | real numbers                 |
| Character          | `0c"A"`           | data                         |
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

The digits after the point can be left out, so `5.` is the real number five.

### Exponents

A real can carry an exponent, written `XeY`: the value `X` times ten to the
power `Y`.

```hen
5e10
5e-10
5.
5.e+10
5.0e-10
7e+2
9E5       # -- capital E is the same
```

| Part | Can be |
|------|--------|
| `X`  | an integer (`5`), an integer with a trailing point (`5.`), or a real (`5.0`) |
| `e`  | `e` or `E` |
| `Y`  | an integer, with an optional `+` or `-` sign |

:::{warning}
`Y` must be an integer. `5e1.5` is not a real literal.
:::

:::{note}
Two dots make a [range](range.md), not a real. `1..20` is the range from 1
to 20, never `1.` followed by `.20`.
:::

## Character literals

A character literal, such as `0c"A"`, holds one character. Officially a
character is [data](primitive_types.md#raw-data), but it can be cast to an
integer.

```hen
s032 a = 0c"😀";
```

Characters are UTF-8. One character can take up to 4 bytes, and many take
fewer. A grapheme (what a reader sees as one symbol) can take more.

A character literal is really a string with one extra rule enforced: it must
hold a single character.

:::{note}
What counts as a single grapheme may depend on the libraries installed on
your system. See the Unicode documentation for the details.
:::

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

### Character from escape sequence

Inside a string, `\c[ ]` inserts a character by its number. Decimal,
hexadecimal (`0x`) and unicode (`0u`) numbers are accepted.

```hen
"\c[65]lrick is my name";              # -- 65 is "A": Alrick is my name
"Hello, I am \c[0xffeedd] years old";
"I am \c[0uddee1100] years old";
```

For a grapheme, list its numbers with commas:

```hen
"\c[0uff,0ufe]";
```

:::{tip}
The closing `]` marks where the number ends, so ordinary text can follow
straight after it, as in `\c[65]lrick`.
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
string. The quote ends it. Use a raw block string when the text contains
double quotes.
:::

### Format strings

A string prefixed with `\f` is a format string. Names inside `{ }` are
replaced by their values.

```hen
# print \f"x is {x}";
```

### Prefixes on block strings

Block strings take the same `\r` and `\f` prefixes.

```hen
\r"""
A raw block string.
Backslash \ and "double quotes" mean nothing here.
"""

\f"""
A format block string.
x is {x}
"""
```

## Summary of string prefixes

Each prefix works on a normal string and on a block string.

| Prefix | Kind          | Escapes | `{ }` |
|--------|---------------|---------|-------|
| none   | plain string  | yes     | plain text |
| `\f`   | format string | yes     | replaced by a value |
| `\r`   | raw string    | no      | plain text |

:::{admonition} To be written
:class: todo

- The full list of escape sequences.
- Where format strings can be used outside compiler instructions.
:::

:::{seealso}
- [Ranges](range.md) for `1..20`.
- [Static Arrays](array.md) for `{1, 2, 3}`.
- [Primitive Types](primitive_types.md) for the integer, real and data types.
- [Variables](variable.md#uninitialized-variables) for leaving a variable
  uninitialized.
:::
