# Variables and Constants

A variable is declared with its type first, then its name.

```hen
s032 x;
s064 y = 10;
```

## Several at once

Variables of the same type can share one declaration. Each can have its
own value.

```hen
real x, y, z;
sint p = 4, q = 7, r;    # -- r is 0
^sint a, b, c;           # -- all three are pointers
```

:::{note}
Unlike C, the type covers every name. In C, `int *a, b, c;` makes only `a`
a pointer. In Hen, `^sint a, b, c;` makes all three pointers.
:::

## Zero by default

Variables are **zero-initialized** by default. In the example above, `x`
starts at `0`.

## Variables at the top of a module

A variable at the top of a module is set before the program starts, so its
value must be known while compiling. To use a procedure, run it while
compiling with [`# run`](compile_time.md#running-code-run):

```hen
sint x = # run foo();
```

## Uninitialized variables

To leave a variable unset, assign it `void {}` when you declare it. Use it
when the variable is written before it is read, for example a large buffer
that is filled straight away.

```hen
s032 x = void {};
x = 5;               # -- written first: fine
```

What was in memory before is never read:

- A single value read before it is written, on any path, is a compile
  error.
- An array or a struct starts at zero after all, with a warning, unless the
  compiler sees that every read comes after the writes.

```hen
s032 y = void {};
if ready then y = 1;
show(y);             # -- compile error: y may be read before it is set
```

`void {}` means that no value is given. A [tagged union](union.md#a-value-that-may-be-missing)
can hold nothing, so it may also be assigned, returned or passed `void {}`.
Any other type needs a value there: it is a compile error.

## Type inference

Use `var` in place of a type and the compiler works the type out from the
value. Inference happens at compile time; there is no runtime cost.

```hen
s032 y = 5;
var x = y;      # -- x is s032
```

Pointers and resources are [high-level](high_level_types.md#var) by
default, so `var` gives them their hidden cell too.

## Constants

One rule covers values and types alike:

- **`as`** binds a name to a specific value permanently. Use it to make a
  constant.
- **`=`** assigns a value to a variable name. The value can be changed
  later.

```hen
sint x as 10;
real y as 7.9;

var MAX as 100;
var MIN as s016(20);    # -- the value carries its own type
```

The value of a constant must be known while compiling. To use a
procedure, run it while compiling:

```hen
sint n as # run table_size();
sint m as read_sensor();          # -- compile error: known only while running
```

An array bound with `as` cannot be changed at all, neither as a whole nor
one element at a time:

```hen
[data] a as "Hello";
a[0] = 0c"J";    # -- compile error: a is constant
```

A pointer bound with `as` always points at the same place. See
[Constant pointers](pointer.md#constant-pointers-and-read-only-data).

:::{tip}
Prefer `as` unless the name really has to change. A constant can never
surprise the reader further down the file.
:::

## Type names

`type` names a type. The same `as` rule applies:

```hen
type byte as u008;    # -- a constant name for u008
type float = r032;    # -- a type name that can change later

main {
    float = r064;
}
```

Structs, unions and enums are named the same way, and the name is then
used like any built-in type:

```hen
type Pos as struct { sint x; sint y; };
type Number as union { sint i; real r; };
type Color as enum sint { RED, BLUE, GREEN };

main {
    Pos p;
    p.x = 10;
}
```

`sint`, `real` and the other [type defaults](platform.md#type-defaults)
belong to the compiler, and cannot be named again.

### Distinct types

A type name is only another name: a `byte` is a `u008`, and the two mix
freely. `@(.distinct)` makes a **new type** instead, which mixes with
another only through a [conversion](cast.md#converting-with-a-type)
or a cast:

```hen
@(.distinct) type Meters as r064;
@(.distinct) type Feet as r064;

Meters m = 3.0;          # -- fine: a literal
Feet f = m;              # -- compile error: Meters is not Feet
Feet g = Feet(m);        # -- fine: converted on purpose
Meters d = m + m;        # -- fine: Meters with Meters
```

:::{seealso}
- [Attributes](attribute.md) to mark a variable `volatile`, `register`, and
  so on.
- [Compile-Time Code](compile_time.md) for what else happens while
  compiling.
:::

## Declaration order

Inside a procedure, code is read from top to bottom: a variable must be
declared before it is used.

At the top of a module, order does not matter. Variables, types and
procedures can be used before the line that declares them.

```hen
proc start as () {
    count = count + 1;    # -- fine: count is declared further down
}

sint count;
```
