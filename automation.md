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

    # .public real r;     # -- reachable from outside

    # .init () {
        c = {.a = 1};
    }

    # .method proc white as () { c.r = 1; c.g = 1; c.b = 1; }
}

Coloring paint;
paint.white();    # -- the automation reaches c for you
paint.r = 0.5;    # -- allowed: r is public
```

### Data is private

Data declared inside an object automation is **private** to it. Only its
own methods can reach it. To let code outside reach a member directly, mark
it `# .public`.

| Written as | Reachable from |
|------------|----------------|
| `Color c;` | the automation's own methods only |
| `# .public real r;` | anywhere |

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
different. The arguments given when it is created pick which one runs.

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

## Building on a built-in: Allocator

`Allocator` is a built-in [high-level type](high_level_types.md). The
language only says what an allocator looks like and how the compiler uses
one. The standard library does the actual allocating.

To write your own allocator, `# inherit Allocator` and override what it
needs. `@(.override)` marks each part that replaces the built-in one.

```hen
# macro object MyAllocator
    # inherit Allocator
{
    @(.override)
    # .init () {}

    @(.override)
    # .method proc alloc as (s032 size) ^void {
    }
}
```

:::{important}
An automation is not a class, and Hen is not object-oriented. An object
automation is a struct and some procedures, with the compiler writing the
glue code. The struct is laid out exactly as you declare it.
:::

:::{admonition} Design note
:class: design

`# macro` replaces the earlier `# automation`. See
[Design Notes](design_notes.md#naming-the-automation).
:::

:::{seealso}
- [Complex Types](complex_types.md) for structs and `# inherit`.
- [Procedures](procedure.md)
- [Compiler Instructions](compiler_instructions.md#macro)
:::

:::{admonition} To be written
:class: todo

- The order in which `.quit` runs when several automations leave scope.
- Whether `# inherit` of an automation brings in its methods as well as its
  data.
- How an automation is created with arguments for `# .init`.
- Whether methods can be private too.
:::
