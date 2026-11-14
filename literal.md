# Literals

A literal is a value written directly in the source code.

## Overview

| Literal      | Example   | Type(s)                       |
|--------------|-----------|-------------------------------|
| Negative integer | `-42` | signed integers               |
| Integer      | `50`      | signed and unsigned integers  |
| Hexadecimal  | `0xFF`    | integers                      |
| Binary       | `0b1010`  | integers                      |
| Octal        | `0o077`   | integers                      |
| Unicode code point | `0u00A9` | integers                 |
| Character    | `0c"A"`   | data                          |
| String       | `"Hello"` | data                          |

## Integer literals

```hen
s032 a = -42;       # -- negative: signed integers only
u032 b = 50;        # -- fits signed and unsigned
u008 c = 0xFF;      # -- hexadecimal
u008 d = 0b1010;    # -- binary
u008 e = 0o077;     # -- octal
u032 f = 0u00A9;    # -- unicode code point (the copyright sign)
```

:::{warning}
A negative literal such as `-42` can only be given to a **signed** integer
type.
:::

## Data literals

Strings and characters are [raw data](primitive_types.md#raw-data).

```hen
0c"A"        # -- one character
"Hello"      # -- a string
```

## Format strings

A string prefixed with `\f` is a format string. Names inside `{ }` are
replaced by their values.

```hen
# error \f"unable to define z see line {aa}"
```

:::{admonition} To be written
:class: todo

- Real number literals (`3.14`, exponents).
- Escape sequences inside strings.
- Where format strings can be used outside compiler instructions.
:::

:::{seealso}
- [Primitive Types](primitive_types.md) for the integer, real and data types.
- [Variables](variable.md#uninitialized-variables) for the `none` value.
:::
