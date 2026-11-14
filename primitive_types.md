# Primitive Types

## How type names work

Every primitive type name is **one letter** followed by **three digits**.

- The letter is the kind of value.
- The digits are the width **in bits**.

| Letter | Kind             | Example |
|--------|------------------|---------|
| `s`    | signed integer   | `s032`  |
| `u`    | unsigned integer | `u008`  |
| `b`    | boolean          | `b008`  |
| `r`    | real number      | `r064`  |
| `d`    | raw data         | `d016`  |

So `s032` is a signed 32-bit integer and `u007` is an unsigned 7-bit integer.

:::{tip}
Because the size is in the name, you never have to guess how big a type is on
a given platform.
:::

## Integers

### Signed

| Type   | Size    |
|--------|---------|
| `s008` | 1 byte  |
| `s016` | 2 bytes |
| `s032` | 4 bytes |
| `s064` | 8 bytes |

### Unsigned

| Type   | Size    |
|--------|---------|
| `u008` | 1 byte  |
| `u016` | 2 bytes |
| `u032` | 4 bytes |
| `u064` | 8 bytes |

### Sub-byte integers

Integers smaller than one byte are written `s00n` or `u00n`, where `n` is
`1` to `7`.

| Type   | Size   |
|--------|--------|
| `u007` | 7 bits |
| `s002` | 2 bits |

## Booleans

A boolean is a specialized integer for switching between true and false.

- **true** means the boolean holds a value.
- **false** means it holds no value (zero).

Booleans are not signed. Signed integers are automatically converted to
boolean.

| Type   | Size    |
|--------|---------|
| `b008` | 1 byte  |
| `b016` | 2 bytes |
| `b032` | 4 bytes |
| `b064` | 8 bytes |

### Sub-byte booleans

Written `b00n`, where `n` is `1` to `7`.

| Type   | Size   |
|--------|--------|
| `b007` | 7 bits |
| `b002` | 2 bits |

## Real numbers

Also known as decimal or floating point numbers.

| Type   | Size    |
|--------|---------|
| `r032` | 4 bytes |
| `r064` | 8 bytes |

## Raw data

Data types hold bytes with no meaning attached. String and character
[literals](literal.md#data-literals) have a data type.

| Type   | Size     |
|--------|----------|
| `data` | 1 byte   |
| `d008` | 1 byte   |
| `d016` | 2 bytes  |
| `d032` | 4 bytes  |
| `d064` | 8 bytes  |
| `d128` | 16 bytes |

:::{seealso}
[Special Types](other_types.md) for more on `data`.
:::

## Platform restrictions

Hen tries to be platform agnostic, but not every platform supports every
type. Two examples:

- The language can support an 80-bit real, `r080`, but some systems cannot.
- On a 16-bit embedded system, `s064` may not be available.

Every type has a `HAVE_` define, so you can choose which types to use at build
time.

| Type   | Size     | Notes                                  |
|--------|----------|----------------------------------------|
| `r080` | 10 bytes | optional: check `HAVE_R080` before use |

:::{warning}
Do not assume an optional type exists. Check its `HAVE_` define first, or your
code will fail to build on platforms without it.
:::

### Substituting a type

You cannot redefine a primitive type in source code. This avoids confusion.

You can, however, tell the compiler in the **build instructions** that one
type should become another, for example that `r080` should become `r064`:

- The compiler does not change your source code.
- Everywhere it sees `r080`, it treats it as `r064`.
- The generated module contains `r064` in place of `r080`.

:::{note}
You are always free to create your own types. See
[type aliases](macro.md#constants-and-type-aliases).
:::

:::{seealso}
- [Complex Types](complex_types.md) for `struct`, `union` and `enum`.
- [Macro Programming](macro.md#macro-if) for testing a define with `macro if def`.
:::
