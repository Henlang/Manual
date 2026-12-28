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

A [template](template.md) procedure must be named: an unnamed template
procedure literal, `<type T> () {}` in a body, is a compile error.

### Declaring a signature

A bodyless procedure declaration, `proc y as (...);`, is allowed only in a
[`# import label`](foreign.md#importing-a-c-procedure) declaration, for a
procedure that comes from outside Hen; anywhere else it is a compile
error. Inside Hen, declare the procedure with its body. A procedure type is
named with `type` and `proc<...>` (see
[Procedure pointers](#procedure-pointers)).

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

A parameter can be left unnamed and still have a default:

```hen
proc foo as (sint = 5) {}
proc bar as (sint _ = 5) {}    # -- the same: _ is unnamed
```

To set particular parameters, name them with a dot, or by number: `$1` is
the first parameter, `$2` the second, and so on. `$0` is the return value,
so `.$0` is a compile error.

```hen
proc bar as (sint x, sint y = 2, sint z) {}

bar(.x=4, .z=0);       # -- y is 2
bar(.$1=4, .$3=0);     # -- the same call, by number
```

Defaults and parameter names work the same in a `proc<...>` type, and
whatever the procedure behind it: written in Hen, imported from a foreign
procedure, or reached through a procedure pointer. A default expression is
evaluated at the call site, so it can use globals and call procedures that
are known only while the program runs.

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

A copy needs a length known while compiling, so an array of **unknown**
length, `[? T]`, is always a compile error by value: take a pointer,
`@(.ro) ^[? T]`. Either make the procedure a
[template](template.md), so that each call gets its own procedure for
the length it is given, or pass a pointer:

```hen
proc show as ([? data] text) {}                   # -- compile error: the length is unknown
proc show as <@(.array) type T> (@(.ro) T text) {}    # -- fine: one show for each length
proc show as (@(.ro) ^[? data] text) {}           # -- fine: a pointer, with its length in its cell

show("hello");          # -- the template: made for a [5 data]
show(ptrof(buf));       # -- the pointer
```

A template is made while compiling, once for each length it meets.
Where the length is known only while the program runs, as through
`p^` of a `^[? data]`, no instance can be made: that is a compile error,
and the pointer form is the way.

A template is made from its source, so it suits code in the same
program. A procedure a module exports for others to call, such as
`io.print`, takes the pointer:

```hen
proc print as (@(.ro) ^[? data] text) { ... }

io.print(ptrof("done"));
```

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

A named parameter that is never used gets a warning. Leave its name out,
or say it is meant with [`# unused`](compiler_instructions.md#unused):

```hen
proc on_event as (sint id, ^Event e) {
    # unused e;
    log(id);
}
```

### Reaching values by number

`$` followed by a number reaches a parameter or the return value by its
position, whether it has a name or not.

| Written as | Means |
|------------|-------|
| `$-1` | the [error](error_handling.md), if the procedure can return one |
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

`$0` and `$-1` are variables of the procedure, and start at zero.
Writing `$-1`, whole or one of its members, makes the procedure fail on
that path: the end of the body, or a bare `return;`, then returns the
error. `return v;` and `return Error{...};` say which themselves.

```hen
proc parse as (@(.ro) ^[? data] text) sint &Error {
    if countof(text^) == 0 then $-1.code = 4;    # -- fails on this path
    else then $0 = 1;
}
```

`$-1` in a procedure that returns no error is a compile error.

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
cannot always be sure. A chain with no condition at all, as above, is
reported too: each call is made on every way through its procedure, so
nothing can stop it. A procedure that calls itself with an argument that
changes, as ordinary recursion does, is not reported, and neither is a
procedure marked [`@(.noreturn)`](#procedures-that-never-return).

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
code to the system. Hen writes the program's start-up code itself, so it
hands `main` the arguments as high-level arrays: each knows its own
length, in its [hidden cell](high_level_types.md#the-hidden-cell), and
there is no separate count.

```hen
proc main as (@(.ro) ^[? ^[? data]] args) s032 {
    u064 n = countof(args^);             # -- how many arguments, known while running
    u064 len = countof(args^[0]^);       # -- the length of the first one
    return 0;                            # -- success
}
```

| Part | Is |
|------|----|
| `args` | the arguments: an array of strings, each with its length |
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

A resource that may or may not be held at the exit is a compile error
too. Say what to do in the deferred statement itself:

```hen
defer if rsrc_active(x) then sclose(x);
```

At each exit, the deferred statements run first. Then the resources of the
scopes being left are settled: an [`.auto_rel`](resources.md) resource is
released after the deferred statements, and one still held is a compile
error. A deferred release therefore counts as releasing the resource.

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

The label is a name followed by a **space**. A name followed straight by
`(` is a call:

```hen
defer sclose(f);       # -- defers the call sclose(f)
defer check close();   # -- check is a label: close() runs at its end
defer sclose (f);      # -- sclose is read as a label, and (f) as the statement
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
| `proc<coroutine ()> x;` | a coroutine with that signature |

The signature goes between `<` and `>`, as a type given to a
[template](template.md) does: `proc<(sint) bool>` is a procedure of that
signature, and a signature such as `()` is written `proc<()>`.

A signature may give parameters defaults and names, as a procedure's own
parameters do: `proc<(sint = 5, sint data)>`. A call through the pointer
uses them, whatever procedure it holds: one written in Hen, a foreign
procedure, or another procedure pointer.

```hen
proc<()> handler = tidy;    # -- = : the variable can change later
handler();
```

A `proc` variable that was never given a procedure is null, as every
variable starts at zero. Calling a `proc` variable that may hold no
procedure is a compile error.
The compiler must see it given a procedure on every path before the
call: it never reaches the running program.

A signature can be named with `type`. This is C's
`void (*proc_ptr)(int, char);`:

```hen
type ProcPtr as proc<(sint, data)>;
type Same as typeof(sum);        # -- the type of an existing procedure
```

### Shares and .from in a procedure pointer type

A call through a procedure pointer has no body for the compiler to read.
So a **declaration**, such as a procedure pointer type or a foreign
import, writes out its `.share_rw`, `.share_ro` and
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

## Calling conventions

A procedure and a procedure type have a calling convention:

- **`"hen"`** — the default (it may be written explicitly). Hen's own
  calling convention.
- **`"C"`** — the target platform's C ABI (Microsoft x64 on Windows
  x86-64, System V on Linux x86-64).

Write it after `as` on a procedure declaration, or on a procedure type:

```hen
proc sum_pair as @(.callconv("C")) (Pair p) s032;
type AddFn as @(.callconv("C")) proc<(s032, s032) s032>;
```

`# import label` and `# export` procedures are `"hen"` unless marked
`@(.callconv("C"))` too.

A procedure and a procedure pointer may meet only when both have the same
calling convention: assigning, passing or casting between `"hen"` and `"C"`
is a compile error. Mark both sides `@(.callconv("C"))` (or neither). Only
`"C"` and `"hen"` are accepted; any other string is a compile error.

The parenthesized form is only for `.callconv(...)`; other attributes use
their existing `.name = value` form.

Under `"C"` the platform C ABI applies to records by value. On Windows x64
a record of 1, 2, 4 or 8 bytes is passed and returned in an integer
register; any other record is passed as a pointer to a caller-made copy,
and returned through a hidden pointer. On System V x86-64 (Linux) a record
of up to 16 bytes travels in one or two registers, each 8 bytes of it in an
integer register or, when it holds only reals, a vector one; a larger
record, a packed one, or one for which too few registers are left, is
copied onto the stack, and returned through a hidden pointer. Scalar and
pointer arguments already match C. Mark every C procedure you import
`@(.callconv("C"))`: for numbers and pointers the two conventions agree
today, but they part for records, and may for more later.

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

`v.get<T>(i)` aborts when value `i` is not a `T`. One widening is allowed:
`v.get<^[? T]>(i)` takes any pointer to an array of `T`, whatever its
length, and keeps that length, so a string can be passed as it is:

```hen
proc say as (Varg v) {
    for 0..<v.count -> uint i then io.print(v.get<@(.ro) ^[? data]>(i));
}

say(@(.direct) ptrof("hello"), @(.direct) ptrof(" hen"));    # -- ^[5 data] and ^[4 data]
```

`Raw<Varg>` is C's `...`: write it in a C import declaration or a C
procedure pointer type:

```hen
# import label "printf": proc printf as @(.callconv("C")) (@(.ro, .nullterm) Raw<^[data]> format, Raw<Varg>) s032;
```

A C import written with a bare `Varg` is a compile error. `Raw<Varg>` is
also a value type: a raw pointer to the values given, without their count.
Cast a `Varg` to `Raw<Varg>` to drop the count; casting the other way is a
compile error, since the count is lost.

Both `Varg` and `Raw<Varg>` must be the **last** parameter of a procedure
definition, a procedure pointer type or a C import declaration. In any
earlier place it is a compile error. A Hen procedure may take `Raw<Varg>`
(and any other `Raw`), but it is less safe and not recommended unless
importing the C ABI.

Values given at a C call site are passed as C's `...`: a real smaller
than `r064` becomes an `r064`, and an integer, bool or data smaller than
32 bits becomes an `s032` or a `u032`. A `Varg` parameter is not forwarded
as C varargs.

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

The state is kept in a **variable**. The coroutine's name is its type: a
variable of that type holds one state, and calling the variable runs the
coroutine on it.

```hen
proc count as coroutine (sint a, sint b) sint {
    yield 1;
    yield 2;
    yield 3;
    return 4;
}

count c;          # -- a state, empty: the next call starts at the top
c(5, 6);          # -- 1
c(5, 6);          # -- 2
```

| Call | Gives | Then |
|------|-------|------|
| 1st | `1` | waits after the first `yield` |
| 2nd | `2` | waits after the second `yield` |
| 3rd | `3` | waits after the third `yield` |
| 4th | `4` | resets |
| 5th | `1` | starts again |

Only the state inside is kept. The parameters are passed in fresh on
every call: `c(5, 6)` then `c(7, 8)` resumes with `a` as 7.

A coroutine may return `T &Error`: `yield` hands back `T` as a success
result, and an error can only be returned, never yielded. Any return, a
value or an error, resets the state, so the next call starts from the top
again.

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
A global coroutine called from several threads is not covered: see
[Current Limitations](limitations.md).
:::

### Where the state lives

The state lives **where its variable is**, like any other variable. It
holds only what the coroutine needs after a `yield`: where it waits, and
the values it reads after waking up.

| `foo f;` declared | The state is |
|-------------------|--------------|
| at the top of a module | global: one state, shared by every caller |
| inside a procedure | local to that call of the procedure |
| in memory a pointer leads to | wherever that memory is |

The coroutine itself is never called by its name: `foo();` is a compile
error, since it names no state.

A state is never given a value. `foo g = f;` and `f = g;` are compile
errors: a state is not copied.

### More than one state

To run the same logic on a separate state, declare another variable. You
do not rewrite the code.

```hen
proc foo as coroutine () sint { yield 1; yield 2; return 3; };

foo f;
foo g;

f();    # -- 1
f();    # -- 2
g();    # -- 1: g has its own state
```

A coroutine's name is its type; declare another state with the same
coroutine name (`foo h;`) to run the same logic on a separate state.

## Threads

Hen does not start threads: the platform or a library does. `@(.thread)`
marks the procedure that is run inside a thread — the thread's entry
point, like a `Runnable` in Java — and it is handed to the platform's or
library's own way of starting one. `@(.thread)` is its own seal: no
separate `@(.seal)` is needed. A thread procedure may reach only its
parameters and `@(.atomic)` globals; any other global is a compile error,
and resources reach it only through thread shares.

```hen
# import module "os" as os;          # -- the platform's module

proc log_line as @(.seal) (@(.share_rw) %Log log, sint id) { ... }

proc worker as @(.thread) (@(.share_rw_thread) %Log log, sint id) {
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
thread share marks where a resource crosses into a thread, and
`@(.atomic)` globals are read and written in one step each, but the rules that would
make other sharing safe are future work: see
[Current Limitations](limitations.md).
:::

## Writing the kind out

Procedure types name signatures only: an optional `coroutine` kind goes
before the parameters, with no body:

```hen
type a as proc<()>;              # -- this is a procedure
type b as proc<coroutine ()>;    # -- this is a procedure, and a coroutine
```

:::{seealso}
- [Error Handling](error_handling.md) for `&Error` and `try`.
- [Destructuring](destructuring.md) for taking a returned struct apart.
- [Attributes](attribute.md) for `.pure` and `.seal`.
- [Control Flow](control_flow.md) for `then`.
- [Loops](loop.md#labels) for labels.
- [Compile-Time Code](compile_time.md#running-code-run) for running a
  procedure at compile time.
:::
