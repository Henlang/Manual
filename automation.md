# Macro Automations

A macro automation, or **automation** for short, has the compiler write
glue code for you. You still write plain structs and plain procedures; the
automation ties them together.

There are three kinds.

| Kind | Written as | Does |
|------|------------|------|
| [Object automation](#object-automations) | `# macro object Name { }` | ties data to the procedures that act on it, with how to start and stop it |
| [Procedure automation](#procedure-automations) | `# macro procedure name { };` | gives several procedures one name |
| [Interface automation](#interface-automations) | `# macro interface Name { }` | calls the same procedures on different object automations |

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

### self

Inside an automation, the keyword **`self`** is its internal struct, used
like a variable. It is the data of the automation the method was called
on, not a copy, so changing it changes the caller's data. `ptrof(self)`
gives a pointer to it.

```hen
proc save as (^Coloring c) { }

# macro object Coloring
{
    Color c;

    # .method proc save as () {
        save(ptrof(self));        # -- the save outside: pass the whole automation on
    }
}
```

Members are still reached by name: `c`, not `self.c`.

### Data is private

Everything inside an object automation is **private** to it, except its
`# .method`s and the members marked `# .field`.

| Written as | Reachable from |
|------------|----------------|
| `Color c;` | the automation's own methods only |
| `# .field real r;` | anywhere; a resource member can be read or lent from outside, but not moved out |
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
| `# .quit () { }` | automatically, at the end of its scope, unless it was moved |

Both are optional. Without `# .init`, the members are
[zero-initialized](variable.md#zero-by-default) like any other variable.
When an automation has a `# .init`, it must be created with one:
`Coloring paint;` with nothing assigned is a compile error.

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

The brackets call `# .init`, which is a procedure, so they are round, not
the braces of an [initializer](cast.md#initializing-with-a-type).

To make an automation where no type is written, such as straight in a
call, name it with an initializer around the brackets. Its `# .quit` runs
at the end of the procedure it was made in:

```hen
paint_with(Coloring{(0.5)});    # -- # .quit runs at the end of this procedure
```

`# .quit` runs in the **reverse** order of creation, like a C++
destructor: the automation created last is stopped first.

```hen
() {
    Coloring a = ();
    Coloring b = ();
}    # -- b's # .quit runs, then a's
```

### Copying and moving

An automation with no resource members is plain data. Assigning it copies
its internal struct, like any other variable: `Coloring b = a;` gives a new
automation with `a`'s contents, and each one's `# .quit` runs at the end of
its scope.

An automation with a [resource](resources.md) member, such as heap memory
or an open file, is a resource itself. Assigning it **moves** it, as for
any resource: ownership passes to the new name, and nothing is released.
`# .quit` does not run for a move. It runs once, for whoever holds the
automation at the end of its scope.

Stack and binary memory are not resources, so a member pointing at them
does not make the automation one.

After a move, the old automation is **dead**, as any
[resource](resources.md#owners-and-moves) is after a move: using it again
is a compile error. A pointer to it, or
an [interface automation](#interface-automations) holding one, is a
[share](resources.md#a-pointer-to-a-resource-ptrof), so the compiler sees
every use, and the automation cannot be moved while one is in use.
Assigning another automation to it (`a = b;`) makes it usable again.

### Resources in # .quit

`# .quit` must release every resource member, or leak it on purpose with
`rsrc_leak`, under the same [rules](resources.md#every-resource-must-be-released)
as any resource.

```hen
# import module "memory" as mem;

# macro object Buffer
{
    %^void buf;
    %^void log;

    # .init (uint size) {
        buf = mem.alloc(size);
        log = mem.alloc(64);
    }

    # .quit () {
        mem.free(buf);
        rsrc_leak(log);
    }
}

Buffer a = (1024);
Buffer b = a;    # -- moves buf and log to b; a is dead, and its # .quit does not run
```

If a method can move a resource member out, `# .quit` cannot know while
compiling whether the member is still held. Such a member must be a
[`Resource`](resources.md#runtime-state-resource), which keeps its state,
and `# .quit` asks with `rsrc_active`:

```hen
# .quit () {
    if rsrc_active(buf) then mem.free(buf);
}
```

### Methods

`# .method` gives the automation a procedure to call:
`# .method proc white as () { }`. A method reaches the automation's members
directly, as `white` does with `c`, and the whole internal struct as
[`self`](#self).

Calling a method is the owner acting, so nothing is lent: `log.write(t)`
on an automation that holds a resource is `log` itself at work.

Through a [borrow](resources.md#borrowing-and-sharing), which is read
only, only methods that change nothing can be called. A method that
changes the automation is a compile error there, or an abort where the
compiler cannot see, such as through an `Anything`.

### Procedures inside an automation

A procedure declared inside an automation, without `# .method`, can only be
used by the automation's methods.

Inside an automation, a plain name always means a procedure **outside**
the automation. The automation's own methods and procedures are always
called with its name in front, even when nothing outside has the same
name. A procedure added outside later can then never change what the
automation's code calls.

Data members are different: they are reached by plain name, `c`, and a
member always wins over a name outside the automation.

```hen
proc save as (^Coloring c) { }

# macro object Coloring
{
    Color c;

    # .method proc save as () {
        save(ptrof(self));     # -- the save outside
    }

    proc foo as () {
        save(ptrof(self));     # -- the save outside
        Coloring.save();       # -- the automation's own method
    }
}
```

## Procedure automations

A procedure automation gives several procedures **one name**. The call
picks the procedure whose parameters match. The procedures must already be
declared.

```hen
proc bar1 as () {};
proc bar2 as (sint) {};
proc bar3 as (sint, sint) {};

# macro procedure bar { bar1, bar2, bar3 };

bar();        # -- calls bar1
bar(5);       # -- calls bar2
bar(5, 6);    # -- calls bar3
```

A call must match one procedure exactly. Values are not widened to make a
match: when the types differ, say which type is meant.

```hen
proc baz1 as (s032) {};
proc baz2 as (s064) {};
# macro procedure baz { baz1, baz2 };

baz(5);           # -- compile error: 5 could be either
baz(s032{5});     # -- calls baz1
```

:::{important}
Every procedure in the list must have a different signature. Otherwise the
compiler could not tell which one a call means, and it reports an error.
:::

This is how Hen gives one name to several procedures. Without a procedure
automation, every procedure name means exactly one procedure.

## No inheritance

Object automations do not inherit from each other. To reuse one, hold it as
a member and call it from your own methods. To call the same procedure on
different automations, use an [interface automation](#interface-automations).

Which procedure a call runs is always decided while compiling. To find out
which type a pointer holds, use
[`Anything`](high_level_types.md#anything-a-pointer-to-any-type).

```hen
# macro object Brush
{
    Coloring paint;    # -- reused as a member

    # .init () { paint = (); }

    # .method proc white as () {
        paint.white();
    }
}
```

## Interface automations

An interface automation lists procedures. Any object automation that has them, as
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

An interface automation is an internal struct holding a pointer to the data and one
procedure pointer for each listed procedure. Assigning an automation fills
them in; there is no hidden table, and nothing is added to the automation.
A call runs the stored procedure on the stored data.

| | |
|-|-|
| Size | one pointer, plus one per listed procedure |
| Holds | procedures only, no data |
| Accepts | object automations, through a pointer |
| Missing procedure, or a different signature | compile error |

The interface automation holds a [pointer](pointer.md), so the compiler tracks it like
any other: it cannot outlive the automation it points at. To keep one for
the whole program, as a driver table does, point it at an automation in
module storage, which lives as long as the program. Otherwise, hold the
automation through a [`Pointer`](high_level_types.md#pointer), checked
while running.

An interface automation pointing at an automation that holds a resource
is affected by it: it is a [share](resources.md#a-pointer-to-a-resource-ptrof).

:::{important}
An object automation is close to a class, but Hen keeps two rules
classes usually break: the internal struct is laid out exactly as you
declare it, with nothing hidden in it, and which procedure a call runs is
always decided while compiling, except through an
[interface automation](#interface-automations), where you asked for it.
:::

:::{seealso}
- [Structs](struct.md) for structs and `# inherit`, which is for structs only.
- [Procedures](procedure.md)
- [Compiler Instructions](compiler_instructions.md#macro)
:::

