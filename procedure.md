# Procedures

A procedure is a small block of code that can be run. It takes parameters
and gives back a return value.

```hen
proc sum as (sint a, sint b) sint {
    return a + b;
}

sint x = sum(3, 4);    # -- x is 7
```

## The core procedure

At its core, a procedure is written `() {}`. The parentheses hold the
parameters, the return value comes after them, and the braces hold the
code.

```hen
() {}
```

This is a value, like `5` or `"text"`. It has no name until you give it one.

## Naming a procedure

A procedure is held by a name declared with `proc`. Binding it with `as`
makes the name a compile-time constant, the same
[`as` rule](macro.md#constants-and-type-aliases) used for every other
constant.

```hen
proc foo as () {
    # print "foo";
}
```

The semicolon after the closing brace is optional:

```hen
proc foo as () {
};
```

:::{admonition} Design note
:class: design

Whether `as` is kept, or shortened to `proc foo () { }`, is an open question.
The manual recommends keeping it. See
[Design Notes](design_notes.md#naming-a-procedure-with-as).
:::

### Declaring only the signature

Leave out the braces to declare what a procedure looks like without giving
its code.

```hen
proc foo as (sint, sint) sint;
```

## Parameters and return values

Parameters go inside the parentheses. The return value comes after them.
A procedure has at most **one** return value.

```hen
proc bar as (real a, data b) void {
    # print "bar procedure";
}
```

`void` can be left out. A procedure with no parameters and no return value
is written `()`.

| Written as | Parameters | Returns |
|------------|------------|---------|
| `()` | none | nothing |
| `(sint)` | one `sint` | nothing |
| `() sint` | none | one `sint` |
| `(sint, real) bool` | a `sint` and a `real` | one `bool` |
| `(real a, data b) void` | `a` and `b` | nothing |
| `() sint a` | none | one `sint`, named `a` |

### Unnamed parameters

A parameter can be given as a type only, without a name.

```hen
proc foo as (sint, real, data) {
    $1 = 10;
    $2 = 5.0;
    $3 = 5;
}
```

### Reaching values by number

`$` followed by a number reaches a parameter or the return value by its
position, whether it has a name or not.

| Written as | Means |
|------------|-------|
| `$-1` | the [error](error_handling.md), if the procedure can return one (proposed) |
| `$0` | the return value |
| `$1` | the first parameter |
| `$2` | the second parameter |
| `$3` | the third parameter, and so on |

```hen
proc foo as (sint, real, data) bool {
    $1 = 10;
    $2 = 5.0;
    $3 = 5;
    $0 = true;    # -- the return value
}
```

:::{note}
Parameters count from `1`. The return value is `0`.
:::

### Named return value

The return value can have a name. The code then uses it like a variable.

```hen
proc foo as () sint a {
    a = 20;
}
```

### When return is needed

`return` is only needed when nothing else gives the procedure its return
value. These three procedures all return `0`:

```hen
proc a as () sint then return 0;
proc b as () sint then $0 = 0;
proc c as () sint z then z = 0;
```

`return` is not needed when:

- the procedure returns nothing (`void`),
- the return value is set through `$0`, or
- the return value is set through its name.

### return and yield leave the nearest procedure

`return` and `yield` always leave the procedure **directly** around them,
never an outer one.

```hen
proc outer as () sint {
    () {
        return;      # -- leaves the inner procedure only
    }();
    return 1;        # -- leaves outer
}
```

## The single statement form

Like [`if`](control_flow.md#single-statement-form), a procedure whose code
is one statement can use `then` instead of braces.

```hen
proc zero as (sint, sint) sint then return 0;
```

## Running a procedure

Call a procedure by its name, with its arguments in parentheses:

```hen
sint x = sum(3, 4);
```

An unnamed procedure can be run straight away by putting `()` after it.

```hen
() {
    sint x = 12;
}();    # -- runs the procedure
```

### main

`main` is where the program starts. It is not a keyword, but as in C, the
label is treated specially. It has a shortcut:

```hen
main {
    sint x = 5;
}

proc main as () {    # -- the same, written out
    sint x = 5;
}
```

## defer

`defer` puts off a statement or a block until the procedure leaves. Every
deferred call runs just before the exit, however the procedure leaves.

```hen
() {
    if not OK {
        defer QuitResources();
    }
    return;    # -- QuitResources() runs here, if it was deferred
}
```

When several calls are deferred, they run in **reverse** order: the last
one deferred runs first. What is set up later usually depends on what was
set up earlier, so it is undone first.

```hen
() {
    ^data a: = open_device();
    defer close_device(a:);       # -- runs second
    ^data b: = start_transfer(a:);
    defer stop_transfer(b:);      # -- runs first
}
```

:::{admonition} Design note
:class: design

Whether `defer` belongs to the procedure or to the nearest block is under
discussion. See [Design Notes](design_notes.md#defer).
:::

## Kinds of procedure

A procedure is one of three kinds. The kind sets what the procedure is
allowed to touch and which procedures it is allowed to call.

| Kind | Written as | Global state | Can call |
|------|------------|--------------|----------|
| Regular | `() {}` | full access | every kind |
| Seal | `@(.seal) () {}` | only what is passed in as a parameter | seal and pure |
| Pure | `@(.pure) (sint) sint {}` | none at all | pure |

The kind is an [attribute](attribute.md), written in front of the
procedure:

```hen
proc tidy as @(.seal) () {
}
```

A procedure is either seal or pure, never both. Pure is far stricter than
seal.

### Seal procedures

A seal procedure cannot reach global variables unless they are passed to it
as parameters. Everything it touches comes in through the front door.

```hen
@(.seal) () {}
```

### Pure procedures

A pure procedure follows the rules of a mathematical function. Given the
same parameters, it always gives the same result, and it changes nothing
else.

- It takes at least one parameter.
- It returns exactly one value.
- It cannot read or change global state. That includes input and output,
  and memory allocation.
- It can only call other pure procedures.

```hen
proc double as @(.pure) (sint) sint { return $1 * 2; }
proc add25  as @(.pure) (sint) sint { return $1 + 25; }
proc sum    as @(.pure) (sint, sint) sint { return $1 + $2; }

sint x = sum(add25(double(4)), 7);    # -- 40
```

### Piping

Pure procedures can be joined with the pipe operator `|`, which reads left
to right. The value on the left becomes the first argument of the procedure
on the right.

```hen
sint x = 4 | double | add25 | sum 7;
# -- equivalent to: sum(add25(double(4)), 7)
```

Read it as: take `4`, double it, add 25, then sum it with `7`.

:::{admonition} Design note
:class: design

`|` is also the usual symbol for bitwise *or*, which drivers use all the
time. The manual recommends `|>` for piping. See
[Design Notes](design_notes.md#the-pipe-operator).
:::

## Coroutines

A coroutine is a procedure that keeps its place. Each `yield` hands back a
value and saves the procedure's state. The next call carries on from just
after that `yield`. A `return` hands back its value and resets the state,
so the call after it starts from the top again.

```hen
proc count as coroutine (sint a, sint b) sint {
    yield 1;
    yield 2;
    yield 3;
    return 4;
}
```

| Call | Gives | Then |
|------|-------|------|
| 1st | `1` | waits after the first `yield` |
| 2nd | `2` | waits after the second `yield` |
| 3rd | `3` | waits after the third `yield` |
| 4th | `4` | resets |
| 5th | `1` | starts again |

`coroutine` and `yield` are keywords. `coroutine` is written in front of
the parentheses:

```hen
coroutine () {};
```

:::{important}
A coroutine is a **high-level procedure**. Like the
[high-level types](high_level_types.md), what you see is not all you get:
the compiler adds code and memory behind the scenes to save the state
between calls.
:::

:::{admonition} Design note
:class: design

What happens when several threads call the same global coroutine is not
decided yet. See [Design Notes](design_notes.md#coroutine-state).
:::

### Where the state lives

The name of a coroutine holds the procedure's address, like any other
`proc`. The compiler keeps the state in hidden variables that go with that
name, so the state lives **where the name is declared**.

| `proc foo as coroutine () {};` declared | Its state is |
|------------------------------------------|--------------|
| at the top of a module | global: one state, shared by every caller |
| inside a procedure | local to that call of the procedure |

### Copying a coroutine

To get the same logic with a separate state, bind a new name to it. You do
not rewrite the code.

```hen
proc foo as coroutine () sint { yield 1; yield 2; return 3; };
proc bar as foo;    # -- bar gets a copy of the state, not foo's own

foo();    # -- 1
foo();    # -- 2
bar();    # -- 1: bar has its own state
```

## Writing the kind out

Some forms make the kind of a value explicit. They work like a
[cast](cast.md).

```hen
proc (() {});                    # -- this is a procedure
proc (coroutine () {});          # -- this is a procedure, and a coroutine
proc bar as coroutine (foo);     # -- foo is a coroutine: its state is copied too
```

The last line says outright what `proc bar as foo;` does under the hood.

:::{seealso}
- [Error Handling](error_handling.md) for `&Error` and `try`.
- [Destructuring](destructuring.md) for taking a returned struct apart.
- [Attributes](attribute.md) for `.pure` and `.seal`.
- [Control Flow](control_flow.md) for `then`.
- [Macro Programming](macro.md#running-logic-at-compile-time) for running a
  procedure at compile time.
:::

:::{admonition} To be written
:class: todo

- Procedure variables declared with `proc bar;`, and assigning one
  procedure to another.
- Whether parameters can be changed inside the procedure, and whether that
  changes the caller's value.
:::
