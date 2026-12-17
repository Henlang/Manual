# Literals

A literal is a value written directly in the source code.

## Overview

| Literal            | Example           | Type(s)                      |
|--------------------|-------------------|------------------------------|
| Boolean            | `true`, `false`   | booleans                     |
| Negative integer   | `-42`             | signed integers              |
| Integer            | `50`              | signed and unsigned integers |
| Hexadecimal        | `0xFF`            | integers                     |
| Binary             | `0b1010`          | integers                     |
| Octal              | `0o077`           | integers                     |
| Unicode code point | `0u00A9`          | integers                     |
| Real               | `40.5`, `5e10`    | real numbers                 |
| Text as numbers    | `0c"A"`           | `d008`, or the type given    |
| String             | `"Hello"`         | data                         |
| Block string       | `"""Hello"""`     | data                         |
| Raw string         | `\r"C:\path"`     | data                         |
| Format string      | `\f"x is {x}"`    | data                         |
| Code string        | `` `sint x;` ``   | `cdstr`                      |
| Format code string | `` \f`{op} 4` ``  | `cdstr`                      |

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
Two dots make a [range](loop.md#ranges), not a real. `1..20` is the range from 1
to 20, never `1.` followed by `.20`.
:::

## Text as numbers: 0c

Hen has no character literal like C's `'A'`. Instead, `0c` in front of a
string turns its text into **numbers**, so it can be compared with numbers
or stored in an integer.

```hen
0c"A" == 65;                           # -- one d008: the default
0c(s008)"ABCD" == {65, 66, 67, 68};    # -- one s008 for each byte
```

`data` is compared with numbers only through `0c`: `d008 c == 65` is a
compile error, `c == 0c"A"` is fine.

The type in parentheses sets the size of each number. Without one, it is
`d008`, one byte each. Text longer than one number gives an array of
numbers.

The text is read into each number **the way a number is written**: the
first character goes in the highest byte. This is the same on every
platform, whatever byte order the machine uses.

```hen
0c(d016)"AB" == 0x4142;    # -- "A" is 0x41, in the high byte
```

This is **big-endian** order. `@(.LEnd)` asks for **little-endian** order
instead, with the first character in the lowest byte. That is the order a
little-endian machine reads text from memory, for example a tag at the
start of a file. `@(.BEnd)` writes the default out.

```hen
@(.LEnd) 0c(d032)"RIFF" == 0x46464952;    # -- little endian: "R" in the low byte
@(.BEnd) 0c(d032)"RIFF" == 0x52494646;    # -- big endian: the default
```

:::{note}
Attribute names are case sensitive. `.LEnd` is not `.lend`.
:::

When the text does not fill the last number, the rest of it is filled with
`0`:

```hen
0c(d016)"ABC" == {0x4142, 0x4300};    # -- "C", then a 0 byte
```

Text is UTF-8, so one symbol can take up to 4 bytes:

```hen
0c"😀" == {0xF0, 0x9F, 0x98, 0x80};    # -- four d008
0c(d032)"😀" == 0xF09F9880;             # -- one d032 holding all four bytes
```

:::{note}
A grapheme (what a reader sees as one symbol) can take more than 4 bytes.
What counts as one grapheme may depend on the libraries installed on your
system. See the Unicode documentation for the details.
:::

## String literals

A string is text between double quotes. Strings are
[raw data](primitive_types.md#raw-data). A string is **not** terminated by a
`0`: its length is kept in its
[hidden cell](high_level_types.md#the-hidden-cell). Write the `0` yourself
only for [C](foreign.md#strings-need-a-terminating-zero).

```hen
"Hello"
```

### Character from escape sequence

Inside a string, `\c[ ]` inserts a character by its number. Decimal,
hexadecimal (`0x`) and unicode (`0u`) numbers are accepted.

```hen
"\c[65]lrick is my name";              # -- 65 is "A": Alrick is my name
"Hello, I am \c[0xffeedd] years old";
"I am \c[0u1f600] today";              # -- 😀
```

For a grapheme, list its numbers with commas. The kinds can be mixed:

```hen
"\c[0uff,0ufe]";
"\c[0x55,0u55,55]";    # -- hexadecimal, unicode and decimal together
```

:::{tip}
The closing `]` marks where the number ends, so ordinary text can follow
straight after it, as in `\c[65]lrick`.
:::

### Escape sequences

In a plain or format string, normal or block, these escapes are recognized:

| Escape | Means |
|--------|-------|
| `\"` | a double quote |
| `\\` | a backslash |
| `\n` | a line break (also in block strings) |
| `\r` | a carriage return |
| `\t` | a tab |
| `\0` | a NUL byte; at the end of a string it makes it terminated (`.nullterm`) |
| `\c[...]` | a [character by its number](#character-from-escape-sequence) |
| `\{` | a literal `{` |
| `\}` | a literal `}` |

A `\` at the end of a line in a block string removes that line break. `\{`
and `\}` give literal braces in every non-raw string: plain, format and
format code, normal or block. In a format code string, `\{` is not a hole
start. Raw strings ignore every escape. Any other `\x` is a compile error
naming these escapes.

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

A string prefixed with `\f` is a format string. Each `{ }` holds an
expression, and is replaced by its value written as text.

```hen
var x as 40;
# print \f"x is {x}";    # -- prints: x is 40
```

A format string is made **while compiling**. Every value in `{ }` must be
known then: a constant, a literal, or something worked out at
[compile time](compile_time.md). The whole format string becomes one plain
string, and can be used anywhere a string can.

```hen
var WIDTH as 640;
var HEIGHT as 480;
var HEADER as \f"P3\n{WIDTH} {HEIGHT}\n255\n";    # -- one string: "P3\n640 480\n255\n"
```

A value known only while the program runs cannot go in `{ }`: that is a
compile error. Hen has no format string while running. To print such a
value, pass it to a procedure that writes it out.

```hen
proc show as (sint n) {
    io.print(ptrof(\f"{n}"));    # -- compile error: n is known only while running
    io.print_sint(n);     # -- fine
}
```

How each kind of value is written:

| Value | Written as |
|-------|------------|
| integer | in decimal, with a `-` when a signed value is negative |
| real | the shortest text that reads back as the same number |
| bool | `true` or `false` |
| string | its text |

Any other value in `{ }` is a compile error.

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
| `\f`   | format string | yes     | replaced by a value known while compiling |
| `\r`   | raw string    | no      | plain text |

A code string takes the `\f` prefix too: `\f` before `` `...` `` or a block
code string makes a [format code string](#format-code-strings).

## Code strings

Text between backticks is a **code string**. It holds Hen code: a single
token such as an operator, a piece of syntax, or a full procedure. Its
type is `cdstr`, so a variable or a procedure can hold or give one:

```hen
cdstr s = `sint x = 40;`;
```

A code string exists only while compiling. It is not a value the running
program can work with, like a normal string: it tells the compiler about
code. A `cdstr` must be known while compiling, and a procedure that gives
one can only be [run while compiling](compile_time.md#running-code-run).

A code string over several lines goes between three backticks, the way a
[block string](#block-strings) goes between three quotes:

````hen
```
    sint level = 2;
    log_start(level);
```
````

### Format code strings

Put `\f` before a code string to make a **format code string**, whose
`{expr}` holes are filled with compile-time `cdstr`s:

```hen
proc pick_op as (bool plus) cdstr {
    if plus then return `+`;
    return `-`;
}

var PLUS as true;
cdstr op = # run pick_op(PLUS);
sint x = # code \f`5 {op} 4`;    # -- 5 + 4
```

Every `{` in a format code string starts a hole; write `\{` and `\}` for
literal braces. Text outside holes is kept as written. The block form is
`\f` followed by three backticks.

### Converting a value to code: cdstr

`cdstr(v)` makes a code string from a value known while compiling: an
integer as decimal text, a real as its shortest round-trip text, a bool as
`true` or `false`, and a `cdstr` unchanged. A string, any other value, or a
value known only while running, is a compile error. See
[Converting a value to code](compile_time.md#converting-a-value-to-code-cdstr).

| Used for | Example |
|----------|---------|
| the procedure of [`.iter`](loop.md#changing-the-step) | `` @(.iter=`(sint) sint { return $1 + 2; }`) 0..20; `` |
| the code [`# code`](compile_time.md#generating-code-code) inserts | `` # code `yield 5;`; `` |

```hen
@(.iter=`(sint) sint { return $1 + 2; }`) 0..20;
```

:::{seealso}
- [Ranges](loop.md#ranges) for `1..20`.
- [Static Arrays](array.md) for `{1, 2, 3}`.
- [Primitive Types](primitive_types.md) for the integer, real and data types.
- [Variables](variable.md#uninitialized-variables) for leaving a variable
  uninitialized.
:::
