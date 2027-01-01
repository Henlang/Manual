# Procedure Automations

A procedure automation gives several procedures **one name**. The call
picks the procedure whose parameters match. The procedures must already be
declared.

```hen
proc bar1 as () {};
proc bar2 as (sint) {};
proc bar3 as (sint, sint) {};

# macro procedure bar { bar1, bar2, bar3 };

main {
    bar();        # -- calls bar1
    bar(5);       # -- calls bar2
    bar(5, 6);    # -- calls bar3
}
```

It is a name only: the compiler picks the procedure while compiling, and
nothing is added to the program.

Every procedure behind one name must be of the same kind: all regular,
all `@(.seal)`, or all `@(.pure)`. Mixing them is a compile error. A
[template](template.md) procedure cannot be in the list: templates need a
name.

## Matching a call

A call must match one procedure exactly. Values are not widened to make a
match: when the types differ, say which type is meant.

```hen
proc baz1 as (s032) {};
proc baz2 as (s064) {};
# macro procedure baz { baz1, baz2 };

main {
    baz(5);           # -- compile error: 5 could be either
    baz(s032(5));     # -- calls baz1
}
```

:::{important}
Every procedure in the list must have a different signature. Otherwise the
compiler could not tell which one a call means, and it reports an error.
:::

`.share_rw` and `.share_ro` do not make a signature different: both take
a `%sint`.

```hen
proc look as (@(.share_ro) %sint h) {}
proc take as (%sint h) {}
# macro procedure use { look, take };    # -- compile error: the same signature
```

This is how Hen gives one name to several procedures. Without a procedure
automation, every procedure name means exactly one procedure.

## No objects

Hen has no classes, no inheritance and no interfaces. Data is a
[struct](struct.md), and procedures act on it:

| To | Use |
|----|-----|
| tie data to the procedures that act on it | a struct, and procedures that take a pointer to it; or an [object automation](object.md) |
| keep data private | a [module](module.md#exporting-labels): what is not exported is private |
| release what the data holds | [`.auto_rel`](resources.md#every-resource-must-be-released) or [`defer`](procedure.md#defer) |
| call the same procedures on different data | a [table of procedures](procedure.md#tables-of-procedures) |
| tell apart values of several types | a [tagged union](union.md#tagged-by-default) |

```hen
type Color as struct { real r, g, b, a; };

proc white as (^Color c^) { c.r = 1; c.g = 1; c.b = 1; }

main {
    Color c = {.a = 1};
    white(ptrof(c));
}
```

Nothing runs that is not written, and which procedure a call runs is
always decided while compiling, except through a procedure pointer, where
you asked for it.

:::{seealso}
- [Procedures](procedure.md)
- [Compiler Instructions](compiler_instructions.md#macro)
- [Object Automations](object.md) for `# macro object`.
- [Allocators](allocator.md): objects that hand out memory.
:::
