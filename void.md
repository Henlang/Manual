# void

`void` means **no type and no size**. It is used wherever there is nothing
to name.

| Written as | Means | See |
|------------|-------|-----|
| `() {}` | a procedure that takes nothing and returns nothing | [below](#void-in-a-procedure) |
| `^void` | a pointer to something unknown | [Pointers](pointer.md#pointer-to-void) |
| `void(_)` | leave a variable uninitialized | [Variables](variable.md#uninitialized-variables) |

## void in a procedure

A procedure that takes no parameters, or returns nothing, does not need to
say `void`. It is filled in for you. These two are the same:

```hen
() {}               # -- void is inferred
(void) void {}      # -- written out
```

:::{note}
In C, `int f()` and `int f(void)` were different until C23: the first took
any arguments, the second none. In Hen there is no difference. `()` always
means no parameters.
:::

## A pointer to void

`^void` points at memory whose type the compiler does not know, such as
memory fresh from an allocator. Before it can be used, `cast` tells the
compiler what it is, with `@(.trust)`.

```hen
^void p = mem.alloc(40);
^[10 sint] numbers = @(.trust) cast(p);
```

:::{warning}
`^void` is high risk. The compiler does not know what it points to, so it
cannot check conversions or catch mistakes. Use a typed pointer whenever
you can.
:::

## Leaving a variable unset

`void(_)` as a value leaves the variable uninitialized: it holds whatever
was already in memory.

```hen
sint x = void(_);
[10 sint] y = void(_);
```

:::{seealso}
- [Procedures](procedure.md#parameters-and-return-values)
- [Pointers](pointer.md#pointer-to-void)
- [Variables](variable.md#uninitialized-variables)
:::
