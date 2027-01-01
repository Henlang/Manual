# Completeness Check

One program that tries to use as much of Hen as it can: a small
key-value store that runs a list of commands. The question is not whether
it is clever, but whether anything it needs is missing, or can only be
written awkwardly. Findings carry on the
[Stress Test](stress.md) numbers.

```{literalinclude} src/kvstore.hen
:language: hen
```

## Open

None.

## Settled

| # | Finding | Verdict |
|---|---------|---------|
| F90 | a `which` over a tagged union that holds no member yet: `when is Value.void` | **Holds** |
| F91 | a build flag of your own: `--define` | **Holds** |
| F92 | `break` at the end of a `when` leaves the `which`: kept | **Holds** |
| F93 | a standard library: not for now | **Deferred** |
| F94 | ignoring the error of a call that returns nothing: `try;` | **Holds** |

## What it uses

| Area | Used | Holds |
|------|------|-------|
| modules, `# import module` | `mem`, `io` of [CommonLibrary](../common_library.md) | yes |
| distinct types | `@(.distinct) type Key as u064;`, `Key(1)`, `u064(k)` | yes |
| enums, exhaustive `which` | `Op`, every value named | yes |
| tagged union with a resource | `Value`, the `text` member released before it is written over | yes |
| structs, constants | `Slot`, `Cmd`, `var SLOTS as 16;` | yes |
| resources, `.rel_proc`, `.auto_rel` | `text_of`, `hello` | yes |
| shares | `@(.share_rw) Slot s` in a `for` | yes |
| pointers, automatic dereference | `^Slot s^`, `ptrof`, `.wrpi` on an index | yes |
| templates with kinds | `bigger` with `<@(.num) type T>` | yes |
| objects | `Store`: private `drop` and `find`, public `put`, `show` and `get_num`, a `# .state` | yes |
| errors | `&Error`, `try(Error e) { }`, `try;` | yes |
| coroutines | `next_cmd`, run on its state `cmds` | yes |
| loops, labels | `label run::loop`, `break run` | yes, see F92 |
| compile-time code | `# run`, `# code`, `strof` | yes, see F91 |
| tests | `# test`, `assert` | yes |

## F90: a tagged union that holds nothing

`show` on a key never put finds an empty slot. Its `value` was never
assigned, so the tagged union holds no member:

```hen
which typeof(s.value)
when is Value.sint then io.print_sint(s.value.num);
when is Value.Text then io.print(s.value.text);
when is Value.void then io.print(ptrof("none"));    # -- required: it may hold nothing
;
```

**Holds.** `when is Value.void` is the case for "no member yet". A `which`
that must name every member must name it too, unless the compiler can
prove a member was assigned
([Every value](../control_flow.md#every-value-enums-and-tagged-unions)).

## F91: a build flag of your own

```hen
# run if declareof(LOG) { ... }
```

Nothing can define `LOG` from outside. The
[command file](../platform.md#a-command-file) takes `--owner`,
`--project` and `--redefine` for types, and
[features](../platform.md#features) are the compiler's own.

**Holds.** `--define LOG` or `--define LEVEL=2` in the command file,
seen by the code as a constant
([A command file](../platform.md#a-command-file)).

## F92: break at the end of a when

```hen
loop {
    which c.op
    when QUIT then break;           # -- leaves the which: the loop runs forever
    else then step();
    ;
}
```

A `break` [inside a `which` leaves the `which`](../loop.md#loops-and-which).
As the last statement of a `when`, it changes nothing at all.

**Kept as it is.** The rule is written down, and a named loop says
which one to leave: `break run;`.

## F93: a standard library

Hen has none. The program uses `io.print`, `io.print_sint`, `mem.alloc`,
`mem.alloc_zero` and `mem.release`, from the small modules of
[CommonLibrary](../common_library.md).

**Deferred.** A standard library is not being worked on. Hen programs use
CommonLibrary, which includes C's standard library as
[`C`](../common_library.md#c), and other C libraries through
[heni](../heni.md).

## F94: ignoring an error

```hen
store.put(k, v) try;    # -- if it fails, carry on
```

`try 0` gives a value instead of the error, but `put` returns nothing,
so there is no value to give.

**Holds.** `try;` ignores the error, only on a call that returns nothing
([Handling an error](../error_handling.md#handling-an-error-try)).

:::{seealso}
- [Stress Test](stress.md)
- [Showcase](showcase.md)
:::
