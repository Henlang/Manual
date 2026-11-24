# Automations

An automation has the compiler write glue code for you. You still write
plain structs and plain procedures; the automation ties them together.

There are two kinds.

| Kind | Written as | Does |
|------|------------|------|
| [Object automation](#object-automations) | `# macro object Name { }` | ties data to the procedures that act on it, with how to start and stop it |
| [Procedure automation](#procedure-automations) | `# macro proc name # .call { };` | gives several procedures one name |

:::{tip}
If you need to tie data and procedures together, use an object automation.
:::

## Object automations

### Without an automation

Here is a struct and a procedure that works on it:

```hen
type Color as struct { real r, g, b, a; };

proc white as (^Color c) { c.r = 1; c.g = 1; c.b = 1; }

Color c = {.a = 1};
white(ptrof(c));
```

Every call has to pass `c` along.

### With an automation

```hen
type Color as struct { real r, g, b, a; };

# macro object Coloring
{
    Color c;              # -- private to the automation

    # .field real r;      # -- reachable from outside

    # .init () {
        c = {.a = 1};
    }

    # .method proc white as () { c.r = 1; c.g = 1; c.b = 1; }
}

Coloring paint = ();
paint.white();    # -- the automation reaches c for you
paint.r = 0.5;    # -- allowed: r is public
```

### Data is private

Everything inside an object automation is **private** to it, except its
`# .method`s and the members marked `# .field`.

| Written as | Reachable from |
|------------|----------------|
| `Color c;` | the automation's own methods only |
| `# .field real r;` | anywhere |
| `proc helper as () {}` | the automation's own methods only |
| `# .method proc white as () {}` | anywhere |

:::{note}
A member cannot be given a value where it is declared. `Color c = {...};`
is not allowed inside an automation. Set it in `# .init`.
:::

### Starting and stopping

| Written as | Runs |
|------------|------|
| `# .init ( ... ) { }` | when the automation is created |
| `# .quit () { }` | automatically, when it leaves its scope or is destroyed in any other way |

Both are optional. Without `# .init`, the members are
[zero-initialized](variable.md#zero-by-default) like any other variable.

An automation can have several `# .init`, as long as their parameters are
different. An automation is always created by assignment, and the values in
the parentheses pick which `# .init` runs, as with C++ constructors:

```hen
# macro object Coloring
{
    Color c;

    # .init () { c = {.a = 1}; }
    # .init (real alpha) { c = {.a = alpha}; }
}

Coloring paint = ();        # -- runs # .init ()
Coloring glass = (0.5);    # -- runs # .init (real alpha)
```

:::{note}
`Coloring glass(0.5);` is not Hen. The assignment is always written.
:::

`# .quit` runs in the **reverse** order of creation, like a C++
destructor: the automation created last is stopped first.

```hen
() {
    Coloring a = ();
    Coloring b = ();
}    # -- b's # .quit runs, then a's
```

### Methods

`# .method` gives the automation something to call. There are two ways.

| Written as | Means |
|------------|-------|
| `# .method proc white as () { }` | a new procedure that exists only as a method |
| `# .method add(c);` | an alias: call an existing procedure, and say how to pass it the data |

A method written inside the automation reaches its members directly, as
`white` does with `c`.

An alias is an instruction, not a call. `# .method add(c);` tells the
automation: when `value.add()` is called, call `add` and pass it `c`.

### Procedures inside an automation

A procedure declared inside an automation, without `# .method`, can only be
used by the automation's methods.

```hen
# macro object Sum
{
    proc foo as () {}

    # .method foo();                       # -- used directly
    # .method proc bar as () { foo(); }    # -- used from inside a method
}
```

## Procedure automations

A procedure automation gives several procedures **one name**. The call
picks the procedure whose parameters match.

```hen
proc bar1 as () {};
proc bar2 as (sint) {};
proc bar3 as (sint, sint) {};

# macro proc bar # .call {bar1, bar2, bar3};

bar();        # -- calls bar1
bar(5);       # -- calls bar2
bar(5, 6);    # -- calls bar3
```

:::{important}
Every procedure in the list must have a different signature. Otherwise the
compiler could not tell which one a call means, and it reports an error.
:::

This is how Hen gives one name to several procedures. Without a procedure
automation, every procedure name means exactly one procedure.

## Building on another automation

`# inherit` on an automation brings in the other automation's **public**
parts: its `# .method`s and its `# .field` members. Its private data and
procedures stay its own.

`@(.override)` marks a part that replaces the inherited one.

```hen
# macro object Brush
    # inherit Coloring
{
    @(.override)
    # .method proc white as () {}
}
```

The inherited automation's `# .init` runs **first**, and its `# .quit`
**last**, as in C++: the inherited parts are ready before the automation's
own code uses them. Which inherited `# .init` runs depends on the values
given.

[Allocators](allocator.md) are built this way: an automation inherits one
of the built-in allocator types.

## Operators

An object automation can define what an operator does with its values,
with `# .operator`. The operator is written between backticks, as a
[code string](literal.md#code-strings).

```hen
# macro object Vec2
{
    # .field real x, y;

    # .operator `+` (Vec2 a, Vec2 b) Vec2 {
        return {a.x + b.x, a.y + b.y};
    }

    # .operator `==` (Vec2 a, Vec2 b) bool {
        return a.x == b.x and a.y == b.y;
    }
}

Vec2 p = q + r;
```

Three rules keep `a + b` honest:

| Rule | Why |
|------|-----|
| An operator procedure is always [pure](procedure.md#pure-procedures). | A pure procedure cannot allocate or touch global state, so `a + b` only ever computes a value. Nothing is hidden. |
| Only operators that compute a value: arithmetic (`+ - * /`, `-x`) and comparison (`== != < > <= >=`). | Assignment, `and`, `or`, `:` and `? :` mean the same thing everywhere. |
| Only object automations can define them. | A plain struct means exactly what it says. |

`+=` and the other compound forms come from `+` automatically. And while
`==` is not allowed on plain structs, an automation can opt in by defining
it.

:::{important}
An automation is not a class, and Hen is not object-oriented. An object
automation is a struct and some procedures, with the compiler writing the
glue code. The struct is laid out exactly as you declare it.
:::

:::{seealso}
- [Complex Types](complex_types.md) for structs and `# inherit`.
- [Procedures](procedure.md)
- [Compiler Instructions](compiler_instructions.md#macro)
:::

:::{admonition} To be written
:class: todo

- How the values for the inherited automation's `# .init` are given.
:::
