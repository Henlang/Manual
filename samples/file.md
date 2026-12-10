# Closing a File

The same small job in three languages: open a file, write two pieces of
text, close it. Closing is where the data is finally written out, so
closing can fail, and a failure means lost data.

C gets two things wrong here. Rust fixes one of them, and quietly keeps the
other.

::::{tab-set}

:::{tab-item} Hen
```{literalinclude} src/file.hen
:language: hen
```
:::

:::{tab-item} C
```{literalinclude} src/file.c
:language: c
```
:::

:::{tab-item} Rust
```{literalinclude} src/file.rs
:language: rust
```
:::

::::

## What each language catches

| Bug | C | Rust | Hen |
|-----|---|------|-----|
| The file is not closed on an early return | not caught | fixed: closed automatically | compile error: `f` is still held |
| The file is never closed | not caught | fixed: closed automatically | compile error |
| A failed close is ignored | not caught | **ignored by design**: the automatic close throws the error away | the error must be handled; ignoring it is written out |
| Writing after the close | not caught | compile error | compile error: `f` was moved into `fclose` |
| Closing twice | not caught | compile error | compile error |

## Where Rust struggles

Rust closes a file when its owner goes out of scope, by calling `drop`. A
`drop` cannot return anything, so an error from the last write, or from
closing, has nowhere to go and is thrown away. The program carries on as if
the report was saved.

To catch it, a Rust programmer must remember to call `f.flush()?` before
the end, and the standard library has no way to report an error from
closing a file at all. The compiler does not remind you of either.

In Hen, releasing is an ordinary procedure, `fclose`, so it can return an
`Error` like any other. And since every resource must be released by
name, the error is always in front of you:

```hen
fclose(f);                             # -- a failure stops the program
fclose(f) try(Error ignored) { }       # -- ignored, and it says so
return fclose(f);                      # -- passed to the caller
```

## The C bugs, written in Hen

### Early return

```hen
fwrite(rsrc_share_rw(f), header) try(Error e) {
    return e;                  # -- compile error: f is still held here
};
```

Every way out of `save` must release `f`, pass it on, or leak it with
`rsrc_leak`.

### Ignoring the close

```hen
fclose(f);                     # -- a failed close stops the program
```

An error that is not handled is not ignored: the program
[stops](../error_handling.md#aborts). To ignore it, write so with `try`.

### Letting the compiler close it

```hen
@(.auto_rel) %s032 f = fopen(path) try(Error e) { return e; };    # -- compile error: fclose can fail
```

This is Rust's automatic close, and Hen refuses it here. `.auto_rel`
takes only a release that cannot fail, since an automatic release would
have nowhere to send its error. `fclose` can fail, so it is called by
hand, where its error is in front of you. A release that cannot fail,
such as freeing memory, can be `.auto_rel`.
