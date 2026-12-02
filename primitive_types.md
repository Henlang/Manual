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

Booleans are not signed. `true` converts to `1` and `false` to `0`, and
any integer that is not zero converts to `true`. Real numbers do not
convert to booleans. See
[Operators](operator.md#true-false-and-numbers).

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
[literals](literal.md#string-literals) have a data type.

| Type   | Size     |
|--------|----------|
| `d008` | 1 byte   |
| `d016` | 2 bytes  |
| `d032` | 4 bytes  |
| `d064` | 8 bytes  |
| `d128` | 16 bytes |

## void

`void` means **no type and no size**. It is used wherever there is
nothing to name.

| Written as | Means |
|------------|-------|
| `() {}` | a procedure that takes nothing and returns nothing |
| `^void` | a [pointer to something unknown](pointer.md#pointer-to-void) |
| `void{_}` | leave a variable [uninitialized](variable.md#uninitialized-variables) |

A procedure that takes no parameters, or returns nothing, does not need to
say `void`. These two are the same:

```hen
() {}               # -- void is inferred
(void) void {}      # -- written out
```

Unlike C before C23, `()` always means no parameters.

## Type defaults

Names such as `sint`, `uint`, `real`, `bool` and `data` are not built-in
types. They are **type defaults** that the compiler maps to one of the sized
types above, depending on the platform.

```hen
sint count = 10;    # -- s032 on a typical desktop
```

:::{seealso}
[Platforms and Features](platform.md#type-defaults) for how the defaults are
chosen and how to change them.
:::

## Platform support

Not every platform supports every type. On a 16-bit embedded system, `s064`
may not exist. Some types, such as the 80-bit real `r080`, are extras you
have to request.

:::{warning}
Using a type the target platform does not support is a compile error.
:::

A primitive type or a type default cannot be redefined in source code. A
type default can be changed [on the command line](platform.md#changing-a-type-default).

:::{seealso}
- [Platforms and Features](platform.md) for features and the `HAS_`
  feature enums.
- [Structs](struct.md), [Unions](union.md) and [Enums](enum.md).
- [Type names](variable.md#type-names) for naming your own types.
:::
