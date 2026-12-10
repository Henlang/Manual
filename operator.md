# Operators

Hen's operators work the way they do in C, with the **same precedence**.

## Arithmetic

| Operator | Does |
|----------|------|
| `+` | add |
| `-` | subtract |
| `*` | multiply |
| `/` | divide |

```hen
sint x = 4 + 3 * 2;    # -- 10: * before +, as in C
```

`-` in front of a value negates it: `-x`. It follows the
[overflow](#integer-overflow) rules: the smallest `s032` has no positive
partner, so negating it overflows.

### Adding or subtracting one

| Written as | Does |
|------------|------|
| `x++` | add 1; an expression gets the value from **before** |
| `++x` | add 1; an expression gets the value from **after** |
| `x--` | subtract 1; value from before |
| `--x` | subtract 1; value from after |

```hen
sint x = 5;

foo(x++);    # -- foo gets 5, then x is 6
foo(++x);    # -- x is 7, then foo gets 7
```

### Doing it to the same variable

```hen
sint x = 100;

x /= 2;     # -- x = x / 2
x *= 2;
x += 50;
x -= 25;
```

## Comparison

Structs cannot be compared with `==`, as in C. Compare their members.

| Operator | True when |
|----------|-----------|
| `==` | equal |
| `!=` | not equal |
| `<` `>` | less, greater |
| `<=` `>=` | less or equal, greater or equal |

### One comparison at a time

Comparisons cannot be chained. To test two, join them with `and`:

```hen
a < b and b > (c);    # -- not a < b > (c)
```

That keeps `foo<real>()` free to mean a [template](template.md) call. It
also avoids a C trap: in C, `a < b < c` compiles, and means
`(a < b) < c`.

### True, false and numbers

`true` converts to `1` and `false` to `0`, and back. Any integer that is
not zero converts to `true`.

```hen
sint n = true;     # -- 1
bool b = 42;       # -- true
bool z = 0;        # -- false
bool r = 0.5;      # -- compile error: a real does not convert to bool
```

Only integers convert. To test a real, compare it: `r != 0.0`.

## Logic

Logic operators are words.

| Operator | True when |
|----------|-----------|
| `and` | both are true |
| `or` | either is true |
| `xor` | exactly one is true |
| `not` | the value is false |

```hen
if ready and not busy {
}

if not busy then start();
```

## Choosing a value

The ternary operator `condition ? a : b` gives `a` when the condition is true, and `b`
otherwise, as in C.

```hen
sint x = ready ? 10 : 20;
```

With pointers, choose between their addresses:

```hen
^sint x = ready ? p : q;
```

## Bitwise operations: the asm module

Bitwise operations are not symbols. They come from the built-in **`asm`
module**. Each procedure in it is built in, and turns into the matching
machine instruction when compiled. Nothing is called at runtime.

Each one **returns** the result. The value passed in is not changed.

```hen
sint x = 20;

x = asm.shl(x, 8);       # -- shift left
x = asm.shr(x, 1);       # -- shift right
x = asm.not(x);          # -- flip every bit
x = asm.and(x, 0xff);    # -- keep the low byte
x = asm.ror(x, 2);       # -- rotate right
```

The module also has the other common instructions.

On a signed number, `asm.shr` keeps the sign, as the arithmetic shift of
almost every CPU and C compiler does. `.zerofill` asks for the other kind,
which fills with zeros:

```hen
s032 i = -8;
asm.shr(i, 1);                # -- -4: the sign is kept
@(.zerofill) asm.shr(i, 1);    # -- 2147483644: zeros come in from the left
```

Every `asm` procedure is [pure](procedure.md#pure-procedures), so they can
be [piped](procedure.md#piping):

```hen
5 | asm.shr 1 | asm.ror 2;    # -- asm.ror(asm.shr(5, 1), 2)
```

### Byte order: asm.BEnd and asm.LEnd

`asm.BEnd` and `asm.LEnd` convert between this platform's byte order and
big or little endian, as C's `htobe32` does. On a platform that already
uses that order, they do nothing.

```hen
u032 size = asm.LEnd(raw_size);    # -- raw_size came from a file stored little endian
u016 len = asm.BEnd(length);       # -- ready to send: network order is big endian
```

## Modulus and other math: the math module

The `math` module gives built-in maths, such as the modulus (the remainder
after division).

```hen
# import module "math" as m;

sint x = 5;

m.modulus(x, 5);    # -- 0
```

## Mixing number types

When an operation mixes number types, the compiler converts one of them
first:

| Mixing | Becomes |
|--------|---------|
| a smaller and a larger type, `s016 + s032` | the larger: the result is `s032` |
| signed and unsigned, `s032 + u032` | signed, the same size: `s032` |
| an integer and a real, `sint + real` | the integer is converted to a real |

When the two rules meet, size comes first, then sign: `u032 + s016` gives
`s032`.

A number written without a type, such as `5`, is a signed integer.

```hen
s016 a = 5;
s032 b = 7;
var c = a + b;    # -- s032

u032 d = 3;
var e = b + d;    # -- s032

real f = 1.5;
var g = b + f;    # -- real
```

### Signed and unsigned of the same size

The result keeps the size and becomes signed: `u032 + s032` gives `s032`,
on every platform. A large `u032` does not fit in an `s032`, so the debug
build checks for it, as it does for [overflow](#integer-overflow).

### Going to a smaller type

Going down never happens by itself. A larger integer into a smaller one,
or a real into an integer, needs a [`cast`](cast.md):

```hen
s032 big = 300;
s016 small = big;          # -- compile error
s016 fits = cast(big);     # -- ok

sint i = cast(2.7);        # -- a real into an integer
```

In a debug build, the compiler adds a check that aborts if the cast loses
data. `@(.reduce) cast(big)` says the loss is meant: the value is cut down
with no check. See [Casting](cast.md#narrowing-is-checked).

## Division

Integer division works as in C: the result is rounded **toward zero**.

```hen
sint a = 7 / 2;     # -- 3
sint b = -7 / 2;    # -- -3
```

Dividing by zero is a compile error when the compiler can see it. When the
divisor only turns out to be zero while the program runs, the debug build
catches it and the program [aborts](error_handling.md).

```hen
sint c = 7 / 0;    # -- compile error
sint d = 7 / y;    # -- aborts in a debug build if y is 0
```

A release build does not check, as with overflow. Dividing by zero there
does whatever the hardware does, which is usually a crash. A
[`Number`](#integer-overflow) checks in every build, release included.

## Integer overflow

An integer overflows when a result does not fit in its type.

| Build | What happens |
|-------|--------------|
| debug | the compiler adds checks, and the program [aborts](error_handling.md) when one fails |
| release | no checks, by default |

To have overflow checked in every build, release too, use the high-level
[`Number`](high_level_types.md):

```hen
Number<s032> total;    # -- overflow aborts, in every build
Number<real> speed;    # -- infinity or NaN aborts, in every build
```

For a real, `Number` aborts when a result becomes infinite or is not a
number (NaN), so a bad value stops the program where it is made, instead
of spreading through later calculations.

To **wrap** on purpose, carrying on from the other end of the range the
way the hardware does, ask a `Number` for it. Hashes, checksums and
counters that go round need this:

```hen
@(.wrpv) Number<u008> counter;    # -- 255 + 1 is 0, in every build
```

A plain integer cannot wrap on purpose: in a debug build, its overflow
always aborts.

:::{seealso}
- [Control Flow](control_flow.md) for conditions.
- [Modules](module.md)
:::
