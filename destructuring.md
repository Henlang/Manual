# Destructuring

Destructuring takes a struct apart into separate variables in one line.

## Without destructuring

```hen
type Pos as struct { real x; real y; };

proc foo as () Pos {
    return {7.5, 2.2};
}

Pos p = foo();
real sum = p.x + p.y;
```

## With destructuring

```hen
var { real x; real y } = foo();
real sum = x + y;
```

`var` and `Var` work the same here.

The variables are matched to the members **by order**, not by name. These
names do not need to match the struct's:

```hen
var { real a; real b } = foo();    # -- a is x, b is y
```

### No need to name the struct

Because destructuring goes by order, a procedure can return a struct type
that has no name:

```hen
proc foo as () struct { real x; real y; } {
    return {7.5, 2.2};
}

var { real x; real y } = foo();
```

## Unnamed members

A struct member does not need a name. `_` stands in for one, and the
compiler ignores it. The short form drops the `_` as well.

```hen
struct {
    bool choice;
    real _;    # -- unnamed
    sint;      # -- unnamed, short form
} n;
```

An unnamed member cannot be reached by name, only through destructuring.
It is still useful, for example as reserved space.

```hen
proc foo as () struct { real; real; } {
    return {7.5, 2.2};
}

var { real r; real s } = foo();
real sum = r + s;
```

## Skipping members

Put `_` in place of a member you do not want.

```hen
proc foo as () struct { real; sint; sint; real; } {
    return {7.5, 1, 2, 2.2};
}

var { real r; sint _; sint _; real s } = foo();    # -- skip both sint
var { real r; _; _; real s } = foo();              # -- short form
```

You can stop early: members after the last one you list are left out.

:::{note}
Skipping goes in order from the first member. To reach a member far down a
large struct, every member before it has to be skipped. Use targeted
destructuring instead.
:::

## Targeted destructuring

`var ${ }` picks members **by name**. Each variable names the member it
takes, with `$`:

```hen
type Pos as struct { bool a; bool b; real x; real y; sint z; };

var ${ real r $x; real s $y } = foo();    # -- r from x, s from y
real sum = r + s;
```

The order does not matter:

```hen
var ${ real r $y; real s $x } = foo();    # -- r from y, s from x
```

The form is `<your name> $<member name>`.

| | Basic `var { }` | Targeted `var ${ }` |
|-|-----------------|---------------------|
| Matches by | order | name |
| Skips with | `_` | not needed |
| Works with unnamed members | yes | no |

:::{important}
In targeted destructuring every variable must have a `$` target, and `_`
cannot be used. The members must be named in the struct's definition.
:::

:::{seealso}
- [Complex Types](complex_types.md#struct)
- [Procedures](procedure.md#parameters-and-return-values)
:::
