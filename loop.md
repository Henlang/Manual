# Loops and Ranges

Hen has two loops:

| Loop | Use it when |
|------|-------------|
| [`for`](#for) | the range is known: a range of numbers, or the elements of an array |
| [`loop`](#loop) | the end is not known: run until a condition is false, or forever |

## Ranges

A range is a sequence of values written as its two ends, with `..`
between them. Loops are its main use, but a range also fills an
[array](array.md) and matches a [`when`](control_flow.md#which-and-when).

```hen
1..20;    # -- 1 to 20 inclusive
```

### Where a range stops

Ranges are **inclusive** by default. A symbol after the `..` changes where
the range stops.

| Written  | Stops | Gives |
|----------|-------|-------|
| `1..20`  | at 20 (the same as `..=`) | 1 to 20 |
| `1..=20` | at 20 | 1 to 20 |
| `1..<20` | before 20 | 1 to 19 |
| `1..>20` | at the first value greater than 20 | 1 to 21 |

### Changing the step

`.step` sets a fixed step:

```hen
@(.step=2) 0..20;    # -- 0, 2, 4 ... 20
```

`.iter` gives a procedure that takes the current value and gives the
next one, as a [code string](literal.md#code-strings). Use it for sequences
a single step cannot describe:

```hen
@(.iter=`(sint) sint { return $1 * 2; }`) 1..64;    # -- 1, 2, 4 ... 64
```

With a custom step, a range may never land exactly on its end. The stop
symbol decides what happens: `..`, `..=` and `..<` stop below the end,
`..>` stops at the first value past it.

```hen
@(.step=3) 0..10;     # -- 0, 3, 6, 9
@(.step=3) 0..>10;    # -- 0, 3, 6, 9, 12
```

## for

`for` runs once for every value in a [range](#ranges). `->` names the
variable that takes each value in turn.

```hen
for 1..10 -> sint i {
    # -- i is 1, 2 ... 10
}
```

Leave the variable out when the code does not need it:

```hen
for 0..<10 {
    # -- runs 10 times
}
```

The ends of the range can be variables:

```hen
sint n = 0;
sint m = 10;

for n..m -> sint i {
}
```

### Using an existing variable

Without a type after `->`, the loop assigns to a variable that already
exists, instead of declaring a new one. This works over an array too:

```hen
sint c;

for n..m -> c {
}

[data] text = "hello";
data ch;

for text -> ch {
    # -- ch is each character in turn
}
```

### Over an array

Give an array instead of a range, and the loop goes through its elements.

```hen
[data] x = "hello";

for x -> data c {
    # -- c is each character in turn
}

[data] s = "Hello";

for s -> b008 i { }                  # -- compile error: the elements are data
for s -> data c { b008 i = cast(c); }    # -- fine: cast inside
```

A variable declared after `->` belongs to the loop. It is gone after
the loop ends; to keep the last value, [use an existing
variable](#using-an-existing-variable).

### Over an array of resources

Over an array of [resources](resources.md), each element is **moved**
into the variable by default. The body must release it or move it on,
and the array is empty afterwards. To leave the elements in place, mark
the variable as a share:

```hen
[8 %sint] conns;

for conns -> @(.share_ro) %sint c { show(c); }    # -- shared to read
for conns -> @(.share_rw) %sint c { fill(c); }    # -- shared to change
for conns -> %sint c { sclose(c); }               # -- moved: each released once
```

The shape of the array cannot change while a `for` walks over it
([Changing what a loop walks over](resources.md#changing-what-a-loop-walks-over)).

### Over the indexes of an array

To work with the position as well, loop over a range of indexes.
[`countof`](compile_time.md#asking-about-types) gives the number of elements. It
knows the element type from the array.

```hen
[data] x = "hello";

for 0..<countof(x) -> sint i {
    x[i] = x[i];
}
```

A type in angle brackets counts in elements of that type instead, which
gives a different number:

```hen
for 0..<countof<d032>(x) -> sint i {    # -- counts in 4-byte elements
}
```

:::{note}
Array indexes start at `0`, so the range stops **before** the count:
`0..<countof(x)`.
:::

### Changing the step

The [range attributes](#changing-the-step) work here too:

```hen
for @(.step=2) 1..10 {
    # -- 1, 3, 5, 7, 9
}

for @(.iter=`(sint) sint { return $1 + 3; }`) 1..20 {
    # -- 1, 4, 7 ... 19
}
```

## loop

`loop` runs until its condition is false. With no condition, it runs
forever.

```hen
loop {
    # -- forever
}

sint x = 10;

loop x < 20 {
    x = x + 1;
}
```

### Running at least once

`@(.atleast_once)` runs the loop once without looking at `.cond` or
updating `.next`: the first pass is just the body. After that, it goes on
like any other loop.

```hen
@(.atleast_once) loop x < 20 {
    x = x + 1;    # -- runs at least once, whatever x is
}
```

### Setup, condition and step: named parts

A `loop` has up to three parts. Each can be given by name, as actual code:

| Name | Part | Runs |
|------|------|------|
| `.init` | setup | once, before the loop starts |
| `.cond` | condition | before each pass; the loop stops when it is false |
| `.next` | step | at the end of each pass |

```hen
loop
    .init
        sint x;
        sint y = 100;
    .cond
        x < 20 and
        y > 10
    .next
        x++;
        y--;
{
}
```

A part can also be given as a [code string](literal.md#code-strings):

```hen
loop .init `sint x;` .cond `x < 20` .next `x++;` {
}
```

The `=` after the name can be left out: ``.cond = `x < 20` `` and
``.cond `x < 20` `` are the same. With actual code, `.init` and `.next`
take statements and `.cond` takes exactly one expression, written without
backticks. When actual code is used, the condition must be written
explicitly as `.cond`; the unnamed-condition shortcut is only allowed with
the code-string/code-expression form.

A part without a name is the **condition**, so only the other parts need
naming. These all loop while `x < 20`:

```hen
loop x < 20 {
}

loop .cond `x < 20` {
}

loop .init `sint x = 15` x < 21 {
}
```

Variables declared in `.init` belong to the loop. They are gone once the
loop ends. A part can hold several statements:

```hen
loop .init `sint x; sint y;` .cond `x < 20` .next `x++; y++;` {
}
```

## The single statement form

Like [`if`](control_flow.md#single-statement-form), a `loop` or `for` whose
body is one statement can use `then` instead of braces.

```hen
for 1..10 -> sint i then total += i;

loop x < 20 then x++;

loop .cond `x < 20` .next `x++;` then foo(x);
```

`then` covers **one** statement only, as with `if`.

## Loops that never end

The compiler warns about a `loop` or `goto` that looks meant to end but
cannot: one with a condition that nothing in the body can change. With no
condition at all, it is forever on purpose and is not reported.

```hen
sint x = 0;

loop x < 20 {
    foo();         # -- x never changes: reported
}

label again;
goto again;        # -- no condition: forever on purpose, not reported
```

The same check covers [calls that never end](procedure.md#calls-that-never-end).

:::{admonition} Design note
:class: design

These are **warnings**, not errors: the compiler can only be sure in
simple cases.
:::

## break and continue

`break` leaves the loop. `continue` skips the rest of the body and goes on
with the next pass. Both work on the nearest `loop` or `for`, as in C. An
`if` block does not count.

```hen
loop {
    if done {
        break;       # -- leaves the loop, not just the if
    }
}

for 1..10 -> sint i {
    if i == 5 then continue;
}
```

## Labels

`label` names a place in the code.

```hen
sint x = 0;
label again;
x = x + 1;
if x < 10 then goto again;
```

`goto` jumps to a label. It follows C's rules, with two limits that keep
every variable [zeroed](variable.md#zero-by-default):

- it cannot jump **into** a block from outside it;
- it cannot jump **forward past a declaration** whose variable is still in
  scope where it lands.

```hen
goto later;    # -- compile error: skips the declaration of y
sint y = 5;
label later;
y = y + 1;
```

Jumping backwards, or out of a block, is allowed. Leaving a block with
`goto` runs the calls [deferred to it](procedure.md#deferring-to-a-block),
just as `break` does.

### Naming a loop

`::` attaches a label to a loop. `break` and `continue` can then name the
loop they mean, however deep inside other loops they are.

```hen
label outer::loop {
    label middle::loop {
        label inner::loop {
            continue middle;    # -- leaves inner, carries on with middle
        }
        break outer;            # -- leaves middle and outer
    }
}
```

:::{important}
A label attached to a loop or a block is not a `goto` target. Only `break`
can reach it, and `continue` as well for loops.
:::

### Naming a block

`break` normally ignores `if` blocks. A label makes one visible to it.
`break` then jumps to the end of the block.

```hen
loop {
    label check::if ready {
        if failed then break check;    # -- to the end of this if
        send();
    }
}
```

`continue` cannot name an `if`, because an `if` does not repeat.

### Labels and defer

`defer` also ignores `if` blocks and loops: it runs when the procedure
leaves. Name a labelled block to tie a `defer` to it instead. See
[Procedures](procedure.md#defer).

## Loops and which

A `when` in [`which`](control_flow.md#which-and-when) can also use `break`,
to leave the `which` early. Inside a loop, that `break` leaves the `which`,
not the loop. Name the loop to leave it:

```hen
label scan::loop {
    which next()
    when 0 then break scan;    # -- leaves the loop
    else then;
}
```

:::{seealso}
- [Control Flow](control_flow.md)
- [Procedures](procedure.md#defer) for `defer` with labels.
:::
