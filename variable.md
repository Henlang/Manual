# Variables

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
compiling with [`# run`](macro.md#running-a-procedure-with-run):

```hen
sint x = # run foo();
```

## Uninitialized variables

To leave a variable uninitialized, assign it `void(_)` when you declare it.

```hen
s032 x = void(_);
```

:::{warning}
An uninitialized variable holds whatever was already in memory. Use
`void(_)` only when you are going to write the variable before you read it,
for example a large buffer that is filled straight away.
:::

## Type inference

Use `var` in place of a type and the compiler works the type out from the
value. Inference happens at compile time; there is no runtime cost.

```hen
s032 y = 5;
var x = y;      # -- x is s032
```

`Var`, with a capital V, also infers the type, but always gives the
[high-level type](high_level_types.md#var-and-var).

| Keyword | Gives |
|---------|-------|
| `var`   | the exact type of the value, low-level or high-level |
| `Var`   | always the high-level type |

## Constants

Binding a name with `as` instead of `=` makes it a **constant**: its value
never changes. When the value is known while compiling, as here, it is a
compile-time constant.

```hen
sint x as 10;
real y as 7.9;
```

An array bound with `as` cannot be changed at all, neither as a whole nor
one element at a time:

```hen
[data] a as "Hello";
a[0] = 0c"J";    # -- compile error: a is constant
```

A pointer is made constant the same way. See
[Constant pointers](pointer.md#constant-pointers-and-read-only-data).

With `var`, the type is inferred from the value:

```hen
var MAX as 100;
var MIN as s016(20);    # -- the value carries its own type
```

:::{seealso}
- [Macro Programming](macro.md#constants-and-type-aliases) for the full `as`
  versus `=` rule.
- [Attributes](attribute.md) to mark a variable `volatile`, `register`, and
  so on.
- [Platforms and Features](platform.md#type-defaults) for `sint` and `real`.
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
