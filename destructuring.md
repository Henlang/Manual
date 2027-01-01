# Destructuring

Destructuring takes a struct apart into separate variables in one line.

## Without destructuring

```hen
type Pos as struct { real x; real y; };

proc foo as () Pos {
    return {7.5, 2.2};
}

main {
    Pos p = foo();
    real sum = p.x + p.y;
}
```

## With destructuring

```hen
var { real x; real y } = foo();
real sum = x + y;
```

The types can be left out, and are
taken from the struct:

```hen
var { x; y } = foo();    # -- x and y are real
```

**Separators.**

- With explicit types, `,` after a name continues the same type and `;`
  ends the group: `var { sint x, y, z; } = f();` declares three `sint`
  variables, and `var { real r, s; } = f();` two `real`s. Mixing `,` and
  `;` is allowed only when every item has an explicit type.
- With types omitted, items use `,` or `;` as separators; use one style in
  a list.
- A trailing `,` or `;` before `}` is always allowed.
- Either every item has a type, or none does; mixing typed and untyped
  items is a compile error.

```hen
var { real x; real y } = foo();    # -- two real items
var { real x, y } = foo();         # -- the same: , continues real
var { x, y } = foo();              # -- no types: , style
var { x; y } = foo();              # -- no types: ; style
```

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

main {
    var { real x; real y } = foo();
}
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
The members of an unnamed [struct or union written in place](struct.md#unnamed-members)
can.
It is still useful, for example as reserved space.

```hen
proc foo as () struct { real; real; } {
    return {7.5, 2.2};
}

main {
    var { real r; real s } = foo();
    real sum = r + s;
}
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

## Destructure swap

Destructuring also assigns to variables that already exist. Every value on
the right is read before anything on the left is written, so values can
change places with no temporary variable:

```hen
{a, b} = {b, a};          # -- swap
{a, b, c} = {b, c, a};    # -- rotate
```

- The left and the right have the same count.
- Each place on the left has the same type as the value on the right.

With [resources](resources.md), each resource moves into its new place.
When the right is the same places as the left in another order, every
place is full before and after, so it is allowed even with an index known
only while the program runs:

```hen
{ports[i], ports[j]} = {ports[j], ports[i]};    # -- fine
```

- **A place named twice on the left** is a compile error. With indexes
  known only while running, the program aborts if they match.
- **A right side that is not the left in another order** is a warning for
  plain values. For resources, a place on the left would be overwritten
  while full: a compile error, or an abort when the indexes are known
  only while running.

```hen
{a, a} = {b, c};                                # -- compile error: a twice
{x, y} = {z, w};                                # -- warning: not a reordering
{ports[i], ports[j]} = {ports[k], ports[l]};    # -- aborts unless it is a reordering
```

## Targeted destructuring

`var ${ }` picks members **by name**. Each variable names the member it
takes, with `:`:

```hen
type Pos as struct { bool a; bool b; real x; real y; sint z; };

main {
    var ${ real r:x; real s:y } = foo();    # -- r from x, s from y
    real sum = r + s;
}
```

The order does not matter:

```hen
var ${ real r:y; real s:x } = foo();    # -- r from y, s from x
```

The same separator and explicit-type rules apply; either all items have a
type or none do, and untyped items may use `,` or `;`:

```hen
var ${ r:x, s:y } = foo();
```

The form is `<your name>:<member name>`.

| | Basic `var { }` | Targeted `var ${ }` |
|-|-----------------|---------------------|
| Matches by | order | name |
| Skips with | `_` | not needed |
| Works with unnamed members | yes | no |

:::{important}
In targeted destructuring every variable must have a `:` target, and `_`
cannot be used. The members must be named in the struct's definition.
:::

:::{seealso}
- [Structs](struct.md)
- [Procedures](procedure.md#parameters-and-return-values)
:::
