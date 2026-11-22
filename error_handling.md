# Error Handling

Hen has no exceptions and no runtime error machinery. What Hen gives you is
a **shorter way to write the error checks you would write anyway**: the
compiler passes the error back and writes the `if` for you.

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

`Error` is a built-in [high-level](high_level_types.md) struct with one
32-bit integer, `code`.

```hen
type Error as struct {
    s032 code;
};
```

It also has one hidden member: a boolean the compiler sets whenever the
error is returned. That is how the compiler knows which way to go, error or
no error. It is the same check C code makes on a return code.

:::{admonition} Design note
:class: design

Whether `Error` keeps `code` or becomes an empty struct is still open. The
manual recommends keeping it. See
[Design Notes](design_notes.md#error-handling).
:::

### Custom errors

A custom error inherits from `Error`, with `Error` first. It can inherit
from another custom error as well.

```hen
type BookError as struct {
    # inherit Error;
    [20 d008] name;
};

type LibraryError as struct {
    # inherit BookError;
    u032 id;
};
```

The [base type shortcut](complex_types.md#naming-a-base-type) is shorter:

```hen
type BookError as Error {
    [20 d008] name;
};

type LibraryError as BookError {
    u032 id;
};
```

## Returning an error

`&` and an error type after the return type means "may return this error
instead".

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

### Passing an error up

An error returned from a call can be returned again. If the error types
differ, it is cast to the type the outer procedure returns.

```hen
proc foo as () &LibraryError {
    return {.id = 0, .code = -1};
}

proc bar as () &BookError {
    return foo();    # -- a LibraryError is cast to BookError
}
```

`return foo();` is allowed even though `foo` returns nothing, because `bar`
returns nothing too.

## Handling an error: try

The caller decides what happens when an error comes back.

| Written as | When there is an error | Rule |
|------------|------------------------|------|
| `divide(5, 0);` | not handled here: the program stops (a panic) | |
| `divide(5, 0) try 0;` | use `0` instead | the value's type must match the call's return type |
| `bar() try foo();` | call `foo()` instead, and carry on | `foo`'s return type must match, unless the call returns nothing |
| `divide(5, 0) try(Error e) { }` | run the block, with the error as `e` | any value `set` in it must match the return type |

```hen
sint q1 = divide(5, 10);           # -- ok: 0
sint q2 = divide(5, 0);            # -- panic!
sint q3 = divide(5, 0) try 0;      # -- q3 is 0
sint q4 = divide(5, 0) try(Error e) {
    which e.code
    when FAILURE then set 0;
}
```

Inside a `try` block, [`set`](control_flow.md#which-and-when) gives the
expression its value. `return` and `$0` would mean the procedure, so they
cannot be used for that.

### Passing the error on from a try block

To pass the error on (to *throw* it), return it:

```hen
sint q5 = divide(5, 0) try(Error e) {
    if e.code != FAILURE then return Error({e.code});
    set 0;
}
```

:::{important}
An error you do not handle is not ignored. The compiler builds in the check,
and the program stops or reports it when the error happens.
:::

:::{note}
`Error` replaces the earlier `errn` type.
:::

:::{seealso}
- [Procedures](procedure.md#parameters-and-return-values)
- [Complex Types](complex_types.md#inheriting-a-struct) for `# inherit`.
- [Enums](enum.md)
- [Control Flow](control_flow.md#which-and-when) for `which`, `when` and `set`.
:::
