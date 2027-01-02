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

| Type   | Size     |
|--------|----------|
| `s008` | 1 byte   |
| `s016` | 2 bytes  |
| `s032` | 4 bytes  |
| `s064` | 8 bytes  |
| `s128` | 16 bytes |

### Unsigned

| Type   | Size     |
|--------|----------|
| `u008` | 1 byte   |
| `u016` | 2 bytes  |
| `u032` | 4 bytes  |
| `u064` | 8 bytes  |
| `u128` | 16 bytes |

The 128-bit integers, `s128` and `u128`, support 128-bit literals up to
the signed 128-bit range, arithmetic, shifts, comparisons and data
conversions. There is no `b128`.

### The size of an address: uptr

`uptr` is an unsigned integer as big as a pointer: its size depends on the
platform. It holds an address as a plain number, to do arithmetic on it.
Nothing is tracked: once a pointer is a `uptr`, the compiler no longer
knows what it points at. Turning it back into a pointer needs
[`.trust`](cast.md#memory-the-compiler-knows-nothing-about-trust):

```hen
uptr a = cast(p);                     # -- the address as a number
a = asm.and(a + 15, asm.not(15));     # -- rounded up to 16
^[? u008] q = @(.trust) cast(a);      # -- and back: you vouch for it
```

A pointer that owns memory becomes a `%uptr`: an owned address, held as
a number. The compiler still tracks the ownership: it moves, and it must
end up released. It cannot be released as a number, since flag bits may
be set in it: cast it back to its pointer type first.

```hen
%uptr bits = cast(n.left);                                   # -- ownership moves into bits
bits = asm.or(bits, 1);                                      # -- a flag in the spare bit
%^Node left = @(.trust) cast(asm.and(bits, asm.not(1)));     # -- ownership moves back
mem.release(bits);                                              # -- compile error: cast it back first
```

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

Booleans are not signed. `true` converts to `1` and `false` to `0`.
`0` and `1` convert to `bool` by themselves; any other integer needs a
`cast`, and is `true` when it is not zero. Real numbers do not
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

Reals have no sub-byte widths. They are only `r032` and `r064`: there is
no `r080` or `r128`.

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

### Sub-byte data

Written `d00n`, where `n` is `1` to `7`. They work as values and as bit
fields in structs.

| Type   | Size    |
|--------|---------|
| `d007` | 7 bits  |
| `d002` | 2 bits  |

## void

`void` means **no type and no size**. It is used wherever there is
nothing to name.

| Written as | Means |
|------------|-------|
| `() {}` | a procedure that takes nothing and returns nothing |
| `^void` | a [pointer to something unknown](pointer.md#pointer-to-void) |
| `void {}` | no value: leave a variable [unset](variable.md#uninitialized-variables), or a [tagged union](union.md#a-value-that-may-be-missing) empty |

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
may not exist.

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
