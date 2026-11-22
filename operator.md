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

Logic operators are words. `!` is also allowed for `not`.

| Operator | True when |
|----------|-----------|
| `and` | both are true |
| `or` | either is true |
| `xor` | exactly one is true |
| `not`, `!` | the value is false |

```hen
if ready and not busy {
}

if !busy then start();
```

## Choosing a value

`condition ? a : b` gives `a` when the condition is true, and `b`
otherwise, as in C.

```hen
sint x = ready ? 10 : 20;
```

:::{admonition} Design note
:class: design

`:` also means "the pointer itself" (`p:`). See
[Design Notes](design_notes.md#the-conditional-expression).
:::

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

Every `asm` procedure is [pure](procedure.md#pure-procedures), so they can
be [piped](procedure.md#piping):

```hen
5 | asm.shr 1 | asm.ror 2;    # -- asm.ror(asm.shr(5, 1), 2)
```

:::{admonition} Design note
:class: design

Whether bitwise operations also get symbols is worth deciding. See
[Design Notes](design_notes.md#operators).
:::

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
| signed and unsigned, `s032 + u032` | the unsigned is converted to signed |
| an integer and a real, `sint + real` | the integer is converted to a real |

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

:::{admonition} Design note
:class: design

Converting a large unsigned value to signed can change it. See
[Design Notes](design_notes.md#number-conversions).
:::

## Integer overflow

An integer overflows when a result does not fit in its type.

| Build | What happens |
|-------|--------------|
| debug | the compiler adds checks, and the program [panics](error_handling.md) when one fails |
| release | no checks, by default |

A variable can ask to **wrap** instead: on overflow it carries on from the
other end of its range, the way the hardware does.

```hen
@(.wrap) u008 counter;    # -- 255 + 1 is 0
```

A compiler flag makes every integer wrap.

:::{seealso}
- [Control Flow](control_flow.md) for conditions.
- [Attributes](attribute.md) for `.wrap`.
- [Modules](module.md)
:::
