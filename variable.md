# Variables

A variable is declared with its type first, then its name.

```hen
s032 x;
s064 y = 10;
```

## Zero by default

Variables are **zero-initialized** by default. In the example above, `x`
starts at `0`.

## Uninitialized variables

To leave a variable uninitialized, assign it `none` when you declare it.

```hen
s032 x = none;
```

:::{warning}
An uninitialized variable holds whatever was already in memory. Use `none`
only when you are going to write the variable before you read it, for example
a large buffer that is filled straight away.
:::

## Type inference

Use `var` in place of a type and the compiler works the type out from the
value. Inference happens at compile time; there is no runtime cost.

```hen
s032 y = 5;
var x = y;      # -- x is s032
```

## Constants

Binding a name with `as` instead of `=` makes it a compile-time constant.

```hen
var MAX as 100;
var MIN as s016(20);    # -- constant with an explicit type
```

:::{seealso}
- [Macro Programming](macro.md#constants-and-type-aliases) for the full `as`
  versus `=` rule.
- [Attributes](attribute.md) to mark a variable `volatile`, `register`, and
  so on.
:::

:::{admonition} Design note
:class: design

Two examples from the drafts are not settled yet:
`void y = none;` (a variable of type `void`) and using a variable in
`var x = y;` *before* `y` is declared. See
[Design Notes](design_notes.md#open-questions).
:::
