# Automations

An automation has the compiler write glue code for you. You still write
plain structs and plain procedures; the automation ties them together.

There are two kinds.

| Kind | Written as | Does |
|------|------------|------|
| [Object automation](#object-automations) | `# macro object Name { }` | ties data to the procedures that act on it, with how to start and stop it |
| [Procedure automation](#procedure-automations) | `# macro proc name # .call { };` | gives several procedures one name |
| [Interface](#interfaces) | `# macro interface Name { }` | calls the same procedures on different object automations |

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

### The internal struct

An object automation gathers all its data, private and public, into one
**internal struct**, laid out in the order it is declared. Everything done
to the automation is done to that struct, and its methods act on it.

So an object automation is data like any other:

- `sizeof(Coloring)` is the size of its internal struct;
- it can go in arrays and structs;
- it can be passed to C as a plain struct;
- a pointer to it needs nothing new.

```hen
Coloring paint = ();

^Coloring p = ptrof(paint);
p^.white();

^Coloring q^ = ptrof(paint);
q.white();    # -- automatic dereference
```

Private members stay private through a pointer: privacy is checked while
compiling.

### SELF

Inside an automation, **`SELF`** is its internal struct, used like a
variable. It is the data of the automation the method was called on, not a
copy, so changing it changes the caller's data. `ptrof(SELF)` gives a
pointer to it.

```hen
proc save as (^Coloring c) { }

# macro object Coloring
{
    Color c;

    # .method save(ptrof(SELF));    # -- pass the whole automation on
}
```

Members are still reached by name: `c`, not `SELF.c`.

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

### Copying

Copying an automation copies its internal struct, like any other variable.
`Coloring b = a;` gives a new automation with `a`'s contents, and each one's
`# .quit` runs when it leaves scope.

**Resources are the exception.** A member that owns something, such as
memory from an [allocator](allocator.md), cannot simply be copied: both
`# .quit`s would free it.

| Written as | Copying |
|------------|---------|
| `# .copy ( ) { }` | runs to copy the resources |
| no `# .copy` | **moves** the resources to the new automation; the compiler warns |
| `# .move;` | moves them, and says so on purpose: no warning |

After a move, the old automation no longer owns the resources, and its
`# .quit` leaves them alone. Using it again:

| Used | Result |
|------|--------|
| directly, where the compiler sees the move | compile error |
| through a pointer, an [interface](#interfaces) or an [`Object`](high_level_types.md#object-a-pointer-to-any-type) | [abort](error_handling.md#aborts) |

The move clears the old automation's resource members, and using a
cleared resource aborts; no hidden field is added. Moving the resources
back (`a = b;`) makes it usable again.

### Owning resources

When `# .quit` frees resources, each one goes in its own
**`# .own <resource> { }`** block. The block either frees the resource or
marks it `# .leak`.

```hen
# import module "memory" as mem;

# macro object Buffer
{
    ^void buf;
    ^void log;

    # .init (uint size) {
        buf = mem.alloc(size);
        log = mem.alloc(64);
    }

    # .move;

    # .quit () {
        # .own buf { mem.free(buf); }
        # .own log { # .leak; }
    }
}

Buffer a = (1024);
Buffer b = a;    # -- moves buf and log to b; a's # .quit skips them
```

The `# .own` blocks tell the compiler which part of `# .quit` belongs to
which resource, so it knows what to skip after a move.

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

Inheriting is reuse **while compiling**. The inherited parts are copied in;
nothing is decided while the program runs.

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

### No dynamic dispatch

An override replaces the method for calls on the **known** type. A
`Brush` is not a `Coloring` by itself: a `^Brush` becomes a `^Coloring`
only through a [`cast`](cast.md), and a call through a `^Coloring` runs
`Coloring`'s method.

```hen
Brush b = ();
b.white();                            # -- Brush's white

^Coloring p = cast<^Coloring>(ptrof(b));
p^.white();                           # -- Coloring's white
```

To call the same procedure on different automations, use an
[interface](#interfaces). To find out which type a pointer holds, use
[`Object`](high_level_types.md#object-a-pointer-to-any-type).

## Interfaces

An interface lists procedures. Any object automation that has them, as
`# .method`s with **exactly** the same signatures, can be used through it.
A method with extra parameters does not fit, even if they have defaults. The
automation does not say that it fits; the compiler checks when it is
assigned.

```hen
# macro interface Runner { proc run as (); }

Ferrari f = ();
Bike b = ();

Runner r = ptrof(f);    # -- the compiler checks that Ferrari has a run()
r.run();                # -- runs Ferrari.run
r = ptrof(b);
r.run();                # -- runs Bike.run
```

An interface is an internal struct holding a pointer to the data and one
procedure pointer for each listed procedure. Assigning an automation fills
them in; there is no hidden table, and nothing is added to the automation.
A call runs the stored procedure on the stored data.

| | |
|-|-|
| Size | one pointer, plus one per listed procedure |
| Holds | procedures only, no data |
| Accepts | object automations, through a pointer |
| Missing procedure, or a different signature | compile error |

The interface holds a [pointer](pointer.md), so the compiler tracks it like
any other: it cannot outlive the automation it points at.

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
An object automation is close to a class, but Hen keeps two rules
classes usually break: the internal struct is laid out exactly as you
declare it, with nothing hidden in it, and which procedure a call runs is
always decided while compiling, except through an
[interface](#interfaces), where you asked for it.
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
