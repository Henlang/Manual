# Procedures

A procedure is a small block of code that can be run. It takes parameters
and gives back a return value.

```hen
proc sum as (sint a, sint b) sint {
    return a + b;
}

sint x = sum(3, 4);    # -- x is 7
```

## The core procedure

At its core, a procedure is written `() {}`. The parentheses hold the
parameters, the return value comes after them, and the braces hold the
code.

```hen
() {}
```

This is a value, like `5` or `"text"`. It has no name until you give it one.

## Naming a procedure

A procedure is held by a name declared with `proc`. Binding it with `as`
makes the name a compile-time constant, the same
[`as` rule](variable.md#constants) used for every other
constant.

```hen
proc foo as () {
    # print "foo";
}
```

The semicolon after the closing brace is optional, and so is the one
after the last statement before a `}`:

```hen
proc foo as () {
    bar()
};
```

### Declaring only the signature

Leave out the braces to declare what a procedure looks like without giving
its code.

```hen
proc foo as (sint, sint) sint;
```

## Parameters and return values

Parameters go inside the parentheses. The return value comes after them.
A procedure has at most **one** return value.

```hen
proc bar as (real a, data b) void {
    # print "bar procedure";
}
```

`void` can be left out. A procedure with no parameters and no return value
is written `()`.

| Written as | Parameters | Returns |
|------------|------------|---------|
| `()` | none | nothing |
| `(sint)` | one `sint` | nothing |
| `() sint` | none | one `sint` |
| `(sint, real) bool` | a `sint` and a `real` | one `bool` |
| `(real a, data b) void` | `a` and `b` | nothing |
| `() sint a` | none | one `sint`, named `a` |

### Default values

A parameter can have a default. It is used when the call leaves the
parameter out.

```hen
proc foo as (sint x = 1, sint y) {}

foo(2);    # -- x is 1, y is 2
```

As with [templates](template.md#default-values), the values in a call fill
the parameters **without** a default first.

To set particular parameters, name them with a dot:

```hen
proc bar as (sint x, sint y = 2, sint z) {}

bar(.x=4, .z=0);    # -- y is 2
```

### Constant and read-only parameters

A parameter is a variable of the procedure: it can be changed, and the
caller's value is not touched. `as` between the type and the name makes it
[constant](variable.md#constants) instead:

```hen
proc foo as (sint as f) {
    f = 2;    # -- compile error: f is constant
}

proc bar as (sint as) {}    # -- unnamed, and constant
```

For a pointer, `as` fixes the pointer and `@(.ro)` makes the data
read-only, as everywhere [else](pointer.md#constant-pointers-and-read-only-data):

| Written as | The pointer | The data | C |
|------------|-------------|----------|---|
| `^[data] p` | can change | can change | `char * p` |
| `^[data] as p` | constant | can change | `char * const p` |
| `@(.ro) ^[data] p` | can change | read-only | `const char * p` |
| `@(.ro) ^[data] as p` | constant | read-only | `const char * const p` |

```hen
proc show as (@(.ro) ^[data] text) {
    text^[0] = 0c"A";    # -- compile error: the data is read-only
}
```

:::{tip}
`@(.ro) ^[data]` is the one to use for a parameter that only reads what it
is given. It promises the caller that their data will not change. With
[automatic dereference](pointer.md#automatic-dereference),
`@(.ro) ^Book b^` reads a struct without copying it and without writing
`^`.
:::

### Passing structs and arrays

Structs and arrays are passed the same way. Without `^`, the procedure
gets a **copy**. With `^`, it gets the address.

```hen
proc read_copy as (Book b) {}            # -- b is a copy
proc read_book as (^Book b) {}           # -- b points at the caller's book

proc sum_copy as ([10 sint] a) {}        # -- a is a copy of all ten
proc fill as (^[10 sint] a) {}           # -- a points at the caller's array
```

:::{note}
This is different from C, where an array parameter is always passed as a
pointer. In Hen, a pointer is always written as one.
:::

Through a pointer, as in C, the procedure can change what the caller
passed. Use [`.ro`](#constant-and-read-only-parameters) to stop it:

```hen
proc show_book as (@(.ro) ^Book b) {}
```

A struct or array that holds a [resource](resources.md) is never copied:
without an attribute it moves, and with `.share_rw` or `.share_ro` it is
[shared](resources.md#how-a-share-is-passed), which passes a pointer
under the hood.

### Unnamed parameters

A parameter can be given as a type only, without a name.

```hen
proc foo as (sint, real, data) {
    $1 = 10;
    $2 = 5.0;
    $3 = 5;
}
```

### Reaching values by number

`$` followed by a number reaches a parameter or the return value by its
position, whether it has a name or not.

| Written as | Means |
|------------|-------|
| `$-1` | the [error](error_handling.md), if the procedure can return one (proposed) |
| `$0` | the return value |
| `$1` | the first parameter |
| `$2` | the second parameter |
| `$3` | the third parameter, and so on |

```hen
proc foo as (sint, real, data) bool {
    $1 = 10;
    $2 = 5.0;
    $3 = 5;
    $0 = true;    # -- the return value
}
```

:::{note}
Parameters count from `1`. The return value is `0`.
:::

### Naming a value inside a call

`!:` names a value inside the arguments of a call, so the other arguments
can use it: a **parameter context variable**. It lives for the call only.

```hen
move_bytes(!: s = rsrc_share_rw(buf), rsrc_share_ro(s), n);
```

- **It must be used** by another argument. One that is never used is a
  compile error.
- **Only in a call with two or more parameters.** With one, there is
  nothing to use it, and it is a compile error.
- **In any order.** An argument may use a variable named further along:
  the compiler works out first the arguments the others depend on. Two
  that depend on each other, directly or through others, are a compile
  error.

```hen
move_bytes(rsrc_share_ro(s), !: s = rsrc_share_rw(buf), n);    # -- fine: s is worked out first
pair(!: a = make(b), !: b = make(a));                     # -- compile error: a and b depend on each other
```

### Named return value

The return value can have a name. The code then uses it like a variable.

```hen
proc foo as () sint a {
    a = 20;
}
```

### When return is needed

`return` is only needed when nothing else gives the procedure its return
value. These three procedures all return `0`:

```hen
proc a as () sint then return 0;
proc b as () sint then $0 = 0;
proc c as () sint z then z = 0;
```

`return` is not needed when:

- the procedure returns nothing (`void`),
- the return value is set through `$0`, or
- the return value is set through its name.

### Procedures that never return

`@(.noreturn)` marks a procedure that never comes back to its caller, such
as one that stops the program. The compiler checks that it cannot return.

```hen
proc halt as @(.noreturn) () {
    loop {}
}
```

### Asking for inlining

`@(.inline)` asks the compiler to put the procedure's code where it is
called, instead of calling it. It is a request: the compiler already
inlines on its own, and may not honour it when another choice is better.

```hen
proc square as @(.inline) (sint) sint then return $1 * $1;
```

### Variables that keep their value

Hen has no local variable that keeps its value between calls, like C's
`static` inside a function. Declare the variable at the top of the module
instead. Unless it is [exported](module.md#exporting-labels), it stays
private to the module.

### return and yield leave the nearest procedure

`return` and `yield` always leave the procedure **directly** around them,
never an outer one.

```hen
proc outer as () sint {
    () {
        return;      # -- leaves the inner procedure only
    }();
    return 1;        # -- leaves outer
}
```

### Calls that never end

The compiler looks at every call in the program, not only calls between
nested procedures, and warns about a chain of calls that looks meant to
stop but cannot: a procedure that calls itself, or calls another that
calls it back, behind a condition that never changes.

```hen
proc a as () {
    b();
}

proc b as () {
    a();    # -- a calls b calls a: reported
}
```

The same check covers [`loop` and `goto`](loop.md#loops-that-never-end).

A possible endless call chain is a **warning**, since the compiler
cannot always be sure. A chain with no condition at all, and a procedure
marked [`@(.noreturn)`](#procedures-that-never-return), are not reported.
## Nested procedures

A procedure can be declared inside another procedure. Its name belongs to
the procedure around it and cannot be used outside.

```hen
proc foo as () {
    proc nested1 as () {
        proc nested2 as () {
        }();             # -- declared and run straight away
    }

    nested1();

    proc nested3 as () {
    }
}
```

As with an [unnamed procedure](#running-a-procedure), `()` after the
closing brace runs a named procedure as soon as it is declared.

A nested procedure can be called **below** its declaration, in the same
scope or one inside it, but never above it. `foo` above can call `nested1`
after declaring it, but cannot call `nested3`, which comes after the call.

A nested procedure **cannot** reach the variables of the procedure around
it: Hen is procedural, and a procedure has no hidden state. Pass them as
parameters. Constants declared with `as` can be used, as at module level.

## The single statement form

Like [`if`](control_flow.md#single-statement-form), a procedure whose code
is one statement can use `then` instead of braces.

```hen
proc zero as (sint, sint) sint then return 0;
```

## Running a procedure

Call a procedure by its name, with its arguments in parentheses:

```hen
sint x = sum(3, 4);
```

An unnamed procedure can be run straight away by putting `()` after it.

```hen
() {
    sint x = 12;
}();    # -- runs the procedure
```

### main

`main` is where the program starts. It is not a keyword, but as in C, the
label is treated specially. It has a shortcut:

```hen
main {
    sint x = 5;
}

proc main as () {    # -- the same, written out
    sint x = 5;
}
```

As in C, `main` can take the program's arguments, and return an exit
code to the system.

```hen
proc main as (s032 argc, ^[? [? d008]] argv) s032 {
    return 0;    # -- success
}
```

| Part | Is |
|------|----|
| `argc` | how many arguments there are |
| `argv` | the arguments: an array of strings whose number and lengths are [not known while compiling](pointer.md#arrays-of-unknown-length) |
| `s032` | the exit code; `0` means success |

## defer

`defer` puts off a statement or a block until the procedure leaves. Every
deferred call runs just before the exit, however the procedure leaves.
`if` blocks and loops do not change that: a `defer` inside them still
belongs to the procedure.

```hen
() {
    if not OK {
        defer QuitResources();
    }
    return;    # -- QuitResources() runs here, if it was deferred
}
```

A deferred statement is checked as if it were written at each exit. A
deferred release of a [resource](resources.md) that has moved by then is
a compile error, since the resource is dead there:

```hen
%sint f = sopen();
defer sclose(f);
consume(f);        # -- compile error: the deferred sclose(f) would use a dead f
```

When several calls are deferred, they run in **reverse** order: the last
one deferred runs first. What is set up later usually depends on what was
set up earlier, so it is undone first.

```hen
() {
    ^void a = open_device();
    defer close_device(a);       # -- runs second
    ^void b = start_transfer(a);
    defer stop_transfer(b);      # -- runs first
}
```

### Deferring to a block

To run a deferred call at the end of a particular block instead, give the
block a [label](loop.md#labels) and name it after `defer`.

```hen
proc foo as () {
    label outer::loop {
        label check::if ready {
            if a then defer close_a();          # -- when foo leaves
            if b then defer check close_b();    # -- at the end of this if
            if c then defer outer close_c();    # -- when the loop ends
        }
        if done then break outer;
    }
}
```

On a loop, the deferred call runs **once**, when the loop ends, never at the
end of each pass.

A deferred call runs however the block is left: by reaching its `}`, by
`break`, or by a `goto` to a label outside it.

```hen
label check::if ready {
    open_port();
    defer check close_port();

    if failed then break check;    # -- close_port() runs
    if retry then goto start;      # -- close_port() runs
}                                  # -- close_port() runs
```

## Procedure pointers

`proc` is a kind of pointer: a `proc` variable holds a procedure's address,
just like a function pointer in C. `^proc` is never needed.

| Written as | Holds |
|------------|-------|
| `proc x;` | a procedure with an unknown signature |
| `proc<()> x;` | a procedure that takes and returns nothing |
| `proc<(sint, data) bool> x;` | a procedure with that signature |

The signature goes between `<` and `>`, as a type given to a
[template](template.md) does: `proc<(sint) bool>` is a procedure of that
signature, and a signature such as `()` is written `proc<()>`.

```hen
proc<()> handler = tidy;    # -- = : the variable can change later
handler();
```

Calling a `proc` variable that may hold no procedure is a compile error.
The compiler must see it given a procedure on every path before the
call: it never reaches the running program.

A signature can be named with `type`. This is C's
`void (*proc_ptr)(int, char);`:

```hen
type ProcPtr as proc<(sint, data)>;
```

### Shares and .from in a procedure pointer type

A call through a procedure pointer has no body for the compiler to read.
So a **declaration**, such as a procedure pointer type or a signature
without braces, writes out its `.share_rw`, `.share_ro` and
[`!(.from)`](resources.md#what-a-result-depends-on). A **definition** can
leave them to the compiler, which fills them in from the body:

```hen
type Pick as proc<(^[? sint] a) ^sint !(.from=a)>;    # -- a declaration: written out

proc first as (^[? sint] a) ^sint { return ptr_offset(a, 0); }    # -- a definition: filled in

Pick p = first;                # -- fine: first's filled-in .from matches
^sint r = p(ptrof(list));      # -- tied to list, from the type
```

Assigning a procedure whose own differ from the type's is a compile
error.

### Callbacks

A procedure can take another procedure as a parameter:

```hen
proc run_twice as (proc<()> p) {
    p();
    p();
}
```

:::{note}
`proc p` with no signature can be stored and passed on, but not called: the
compiler does not know what to pass. Give the signature to call it.
:::

### Tables of procedures

A struct of procedure pointers is how a driver tells the rest of the system
what it can do. Each driver fills in the same struct with its own
procedures, and the caller uses the table without knowing which driver is
behind it.

```hen
type FileOps as struct {
    proc<(^[data], sint) sint> read;
    proc<(^[data], sint) sint> write;
};

FileOps uart = {.read = uart_read, .write = uart_write};

uart.read(buffer, 16);
```

## Variable arguments

`Varg` takes any number of arguments of any type, like C's `...`. It
carries how many were given and the type of each:

```hen
proc foo as (Varg) {};
proc bar as (sint, Varg) {};

proc show as (Varg v) {
    for 0..<v.count -> uint i {
        which v.types[i]
        when sint then print_int(v.get<sint>(i));
        when real then print_real(v.get<real>(i));
        else then;
    }
}
```

Passed to a C procedure such as `printf`, it becomes a plain `...`: C
gets only the values.

## Kinds of procedure

A procedure is one of three kinds. The kind sets what the procedure is
allowed to touch and which procedures it is allowed to call.

| Kind | Written as | Global state | Can call |
|------|------------|--------------|----------|
| Regular | `() {}` | full access | every kind |
| Seal | `@(.seal) () {}` | only what is passed in as a parameter | seal and pure |
| Pure | `@(.pure) (sint) sint {}` | none at all | pure |

The kind is an [attribute](attribute.md), written in front of the
procedure:

```hen
proc tidy as @(.seal) () {
}
```

A procedure is either seal or pure, never both. Pure is far stricter than
seal.

### Seal procedures

A seal procedure cannot reach global variables, not even constants,
unless they are passed to it as parameters. Everything it touches comes
in through the front door.

```hen
@(.seal) () {}
```

### Pure procedures

A pure procedure follows the rules of a mathematical function. Given the
same parameters, it always gives the same result, and it changes nothing
else.

- It takes at least one parameter.
- It returns exactly one value.
- It cannot read or change global state, constants included. That
  includes input and output, and memory allocation.
- It can only call other pure procedures.

```hen
proc double as @(.pure) (sint) sint { return $1 * 2; }
proc add25  as @(.pure) (sint) sint { return $1 + 25; }
proc sum    as @(.pure) (sint, sint) sint { return $1 + $2; }

sint x = sum(add25(double(4)), 7);    # -- 40
```

### Piping

Pure procedures can be joined with the pipe operator `|`, which reads left
to right. The value on the left becomes the first argument of the procedure
on the right.

```hen
sint x = 4 | double | add25 | sum 7;
# -- equivalent to: sum(add25(double(4)), 7)
```

Read it as: take `4`, double it, add 25, then sum it with `7`.

The value on the left goes in as the **first** parameter. To put it in
another place, mark that place with `$`:

```hen
proc scale as @(.pure) (real t, Vec3 a) Vec3 { ... }

Vec3 v = w | add u | scale 0.5, $;    # -- scale(0.5, add(w, u))
```

`$` is only for a procedure with two or more parameters, and only to
change the order: `$` in the first place says what is meant anyway, so
it is a compile error.

The other values follow the name, separated by commas, as in a call.
Each runs to the next comma or `|`, so a value can be any expression:

```hen
sint y = x | clamp lo, hi;          # -- clamp(x, lo, hi)
sint z = x | sub a - m;             # -- sub(x, a - m)
sint w = x | clamp a - 1, b + 1;    # -- clamp(x, a - 1, b + 1)
```

Inside the arguments of a call, its commas would run into the call's
own: put the pipe in parentheses, `f((x | clamp lo, hi), z)`.

Bitwise operations live in the [`asm` module](operator.md#bitwise-operations-the-asm-module),
so `|` is free for piping.
## Coroutines

A coroutine is a procedure that keeps its place. Each `yield` hands back a
value and saves the procedure's state. The next call carries on from just
after that `yield`. A `return` hands back its value and resets the state,
so the call after it starts from the top again.

```hen
proc count as coroutine (sint a, sint b) sint {
    yield 1;
    yield 2;
    yield 3;
    return 4;
}
```

| Call | Gives | Then |
|------|-------|------|
| 1st | `1` | waits after the first `yield` |
| 2nd | `2` | waits after the second `yield` |
| 3rd | `3` | waits after the third `yield` |
| 4th | `4` | resets |
| 5th | `1` | starts again |

Only the state inside is kept. The parameters are passed in fresh on
every call: `count(5, 6)` then `count(7, 8)` resumes with `a` as 7.

A coroutine cannot be `@(.seal)`.

`coroutine` and `yield` are keywords. `coroutine` is written in front of
the parentheses:

```hen
coroutine () {};
```

:::{important}
A coroutine is a **high-level procedure**. Like the
[high-level types](high_level_types.md), what you see is not all you get:
the compiler adds code and memory behind the scenes to save the state
between calls.
:::

:::{note}
A resource held across a `yield` keeps its state in its
[hidden cell](resources.md#coroutines), unless the compiler can see that
this is not needed.
:::

:::{note}
Threads are not covered by Hen yet, so neither is a global coroutine
called from several threads. See [Threads](#threads).
:::

### Where the state lives

The name of a coroutine holds the procedure's address, like any other
`proc`. The compiler keeps the state in hidden variables that go with that
name, so the state lives **where the name is declared**.

| `proc foo as coroutine () {};` declared | Its state is |
|------------------------------------------|--------------|
| at the top of a module | global: one state, shared by every caller |
| inside a procedure | local to that call of the procedure |

### Copying a coroutine

To get the same logic with a separate state, bind a new name to it. You do
not rewrite the code.

```hen
proc foo as coroutine () sint { yield 1; yield 2; return 3; };
proc bar as foo;    # -- bar gets a copy of the state, not foo's own

foo();    # -- 1
foo();    # -- 2
bar();    # -- 1: bar has its own state
```

## Threads

Hen does not start threads: the platform does. A procedure meant to run
on a thread is marked `@(.thread)`, and handed to the platform's own way
of starting one. A thread procedure must also be `@(.seal)`, so
everything it touches comes in through its parameters.

```hen
# import module "os" as os;          # -- the platform's module

proc worker as @(.thread, .seal) (@(.share_rw_thread) %Log log, sint id) {
    log_line(rsrc_share_rw(log), id);
}

@(.auto_rel) %Log log = log_open();
os.spawn(worker, rsrc_share_rw_thread(log), 1);
```

A resource reaches a thread only through a **thread share**:
`rsrc_share_rw_thread(x)` or `rsrc_share_ro_thread(x)`, marked
`.share_rw_thread` or `.share_ro_thread` on the parameter.

:::{warning}
Hen does not yet promise anything about data races between threads. A
thread share marks where a resource crosses into a thread, but the rules
that would make that safe are future work.
:::

## Writing the kind out

Some forms make the kind of a value explicit. They work like a
[cast](cast.md).

```hen
proc (() {});                    # -- this is a procedure
proc (coroutine () {});          # -- this is a procedure, and a coroutine
proc bar as coroutine (foo);     # -- foo is a coroutine: its state is copied too
```

The last line says outright what `proc bar as foo;` does under the hood.

:::{seealso}
- [Error Handling](error_handling.md) for `&Error` and `try`.
- [Destructuring](destructuring.md) for taking a returned struct apart.
- [Attributes](attribute.md) for `.pure` and `.seal`.
- [Control Flow](control_flow.md) for `then`.
- [Loops](loop.md#labels) for labels.
- [Compile-Time Code](compile_time.md#running-a-procedure-run) for running a
  procedure at compile time.
:::

:::{admonition} To be written
:class: todo

- Calling a procedure pointer that was never given a procedure.
- Whether parameters can be changed inside the procedure, and whether that
  changes the caller's value.
:::
