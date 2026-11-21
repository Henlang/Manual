# Error Handling

Hen has no exceptions and no runtime error machinery. Nothing happens under
the hood. What Hen gives you is a **shorter way to write the error checks
you would write anyway**: the compiler passes the error back and writes the
`if` for you.

## How C does it

In C, an error comes back either as the return value or through a pointer
parameter, and the caller checks it by hand.

```hen
# -- the error code is returned
proc foo as (^data) sint {};

sint e1 = foo(0);
if e1 {
    # -- check the error
}

# -- the error code is written through a pointer
proc bar as (^sint) ^data {};

sint e2;
bar(ptrof(e2));
if e2 {
    # -- check the error
}
```

Both work, and both are easy to forget.

## The Error type

`Error` is a built-in struct holding one 32-bit integer.

```hen
type Error as struct {
    s032 code;
};
```

A custom error inherits from `Error`, with `Error` first, so it can always
be treated as an `Error`:

```hen
type FileError as struct {
    # inherit Error;
    sint line;
};
```

A custom error can be converted to a type it inherits from, down to plain
`Error`.

## Returning an error

`&Error` after the return type means "may return an error instead".

| Written as | Means |
|------------|-------|
| `proc foo as () Error;` | returns an `Error` value, always |
| `proc bar as () &Error;` | returns nothing, and may return an error |
| `proc div as (sint, sint) sint &Error;` | returns a `sint`, and may return an error |

```hen
proc bar as () &Error {
    if OK {
        return;
    }
    else {
        return {-1};    # -- the error
    }
}
```

Sometimes the error has to be written out, for example when the normal
return type is itself a struct:

```hen
type ErrorType as enum s032 {
    FAILURE = -1,
    SUCCESS =  0
};

proc divide as (sint dividend, sint divisor) sint &Error {
    if divisor == 0 {
        return Error({FAILURE});
    }

    return dividend / divisor;
}
```

## Handling an error: try

The caller decides what happens when an error comes back.

| Written as | When there is an error |
|------------|------------------------|
| `divide(5, 0);` | not handled here: the program stops (a panic) |
| `divide(5, 0) try 0;` | use `0` instead |
| `bar() try foo();` | call `foo()` instead, and carry on |
| `divide(5, 0) try(Error e) { }` | run the block, with the error as `e` |

```hen
sint q1 = divide(5, 10);           # -- ok: 0
sint q2 = divide(5, 0);            # -- panic!
sint q3 = divide(5, 0) try 0;      # -- q3 is 0
sint q4 = divide(5, 0) try(Error e) {
    which e.code
    when FAILURE { # set 0; }
    ;
}
```

Inside a `try` block, `# set` gives the value the expression should have.
`return` and `$0` do not work there.

:::{important}
An error you do not handle is not ignored. The compiler builds in the check,
and the program stops or reports it when the error happens.
:::

:::{admonition} Design note
:class: design

`which` and `when`, `# set`, and `$-1` for the error value are new and only
sketched so far. See [Design Notes](design_notes.md#error-handling).
:::

:::{note}
`Error` replaces the earlier `errn` type.
:::

:::{seealso}
- [Procedures](procedure.md#parameters-and-return-values)
- [Complex Types](complex_types.md#inheriting-a-struct) for `# inherit`.
- [Enums](complex_types.md#enum)
:::
