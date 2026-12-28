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

`true` converts to `1` and `false` to `0`. The other way, only the
numbers `1` and `0` convert by themselves; any other integer needs a
`cast`, and then everything that is not zero, positive or negative, is
`true`.

```hen
sint n = true;           # -- 1
bool z = 0;              # -- false
bool o = 1;              # -- true
bool b = 42;             # -- compile error: use cast
bool c = cast(42);       # -- true
bool d = cast(-3);       # -- true
bool r = cast(0.5);      # -- compile error: a real does not convert to bool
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

The module also has the other common instructions. `asm.swap` and
`asm.swap_if` change an `@(.atomic)` variable in one step: see
[Atomic types](memory_safety.md#atomic-types).

On a signed number, `asm.shr` keeps the sign, as the arithmetic shift of
almost every CPU and C compiler does. `asm.ashr` always keeps the sign and
`asm.lshr` always fills with zeros, whatever the type:

```hen
s032 i = -8;
asm.shr(i, 1);      # -- -4: the sign is kept
asm.lshr(i, 1);     # -- 2147483644: zeros come in from the left
asm.ashr(i, 1);     # -- -4, even on an unsigned type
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
to a type that holds **every value of both**. When there is none, it is
a compile error: say which with a [`cast`](cast.md).

| Mixing | Becomes |
|--------|---------|
| a smaller and a larger type of the same sign, `s016 + s032` | the larger: `s032` |
| unsigned into a larger signed type, `u016 + s032` | the signed one: `s032` holds every `u016` |
| signed and unsigned of the same size, `u032 + s032` | compile error: no type here holds both |
| unsigned and a smaller signed type, `u032 + s016` | compile error |
| an integer and a real, `sint + real` | the integer is converted to a real |

A number written without a type, such as `5`, fits whatever it is used
with, as long as its value does.

```hen
s016 a = 5;
s032 b = 7;
var c = a + b;    # -- s032

u016 d = 3;
var e = b + d;    # -- s032: every u016 fits

u032 big = 3;
var f = b + big;              # -- compile error: s032 cannot hold every u032
var g = b + s032(big);        # -- fine: checked, as any narrowing is

real h = 1.5;
var k = b + h;    # -- real
```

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
data. A release build leaves the check off by default. `@(.reduce) cast(big)`
says the loss is meant: the value is cut down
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

A release build does not check division by zero by default; there,
dividing by zero does whatever the hardware does, which is usually a
crash. The [build flags](#checks-in-each-build) turn the check on or off.

To give a defined answer instead, `@(.ud0)` resolves anything undefined
to `0`, dividing by zero included, in every build:

```hen
sint d = @(.ud0)(7 / y);    # -- 0 when y is 0
```

## Integer overflow

An integer overflows when a result does not fit in its type. Every build
checks, and the program [aborts](error_handling.md) when a check fails. A
release build keeps the check too, unless the optimizer proves it is not
needed.

To **wrap** on purpose, carrying on from the other end of the range the
way the hardware does, mark the expression with `@(.wrpv)`. It wraps in
every build, with no check. Hashes, checksums and counters that go round
need this:

```hen
u008 counter = 255;
counter = @(.wrpv)(counter + 1);    # -- 0, in every build
@(.wrpv) counter++;                 # -- the same way: 1
```

### Checks in each build

| Check | Debug build | Release build |
|-------|-------------|---------------|
| overflow | on; `--no-overflow-check` turns it off | on, unless the optimizer proves it is not needed; `--no-overflow-check` turns it off |
| division by zero | on; `--no-div0-check` turns it off | off; `--div0-check` turns it on |
| narrowing cast | on; `--no-narrow-check` turns it off | off; `--narrow-check` turns it on |

`--release` selects the release defaults. It is independent of `-O`:
`-O0` is the default, `-O1` to `-O3` choose an optimization level, and a
bare `-O` means `-O2`. The check flags override the defaults, and the last
flag given wins.

`MIN / -1` on a signed integer overflows, so it belongs to overflow, not
to division by zero.

Every other check stays on in release builds too: unhandled errors, `which`
matches, indexes, `ptr_offset`, union members, null checks, shift widths,
range steps, `Varg` types, `Anything` casts, short array copies,
destructuring, and the resource rules. `@(.wrpv)`, `@(.ud0)`, `@(.reduce)`
and `--no-assert` are unchanged.

`@(.wrpv)` and `@(.ud0)` are not checks: they say what the answer is, so
they are the same in every build, whatever the flags.

:::{seealso}
- [Control Flow](control_flow.md) for conditions.
- [Modules](module.md)
:::
