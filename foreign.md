# Working with C

Hen is built to sit beside C. A Hen program calls C libraries and the
operating system directly, and C code can call Hen. Nothing stands between
them: a Hen procedure with plain types is a C function, and a Hen struct is
a C struct.

This page shows both directions: [importing](#importing-a-c-procedure) C
procedures into Hen, and [exporting](#exporting-to-c) Hen procedures to C.
Both start with the calling convention.

## Calling convention

A **calling convention** is how a call passes its arguments and gets its
result back: in which registers, in what order, and who makes the copies.
Hen procedures use Hen's own convention, `"hen"`. C functions use the
platform's C convention. A call between them works only when both sides
agree, so every procedure that crosses to or from C is marked
`@(.callconv("C"))`:

```hen
# import label "abs": proc abs as @(.callconv("C")) (s032 n) s032;

proc add as @(.callconv("C")) (s032 a, s032 b) s032 { return a + b; }
# export add;
```

- `"C"` is the target platform's C convention: on Windows x86-64, the
  Microsoft x64 convention; on Linux x86-64 (and the other systems that
  use it), System V's. See
  [Calling conventions](procedure.md#calling-conventions) for how each
  passes a record by value.
- A procedure pointer has a convention too, `@(.callconv("C")) proc<(sint) sint>`.
  A procedure and a pointer meet only when both have the same one: a
  [callback](#callbacks) C calls is `"C"`.
- [heni](heni.md) marks everything it generates `"C"`.
- A C header made with [`--emit-c`](#a-c-header) accepts only `"C"`
  procedures: a `"hen"` one is a compile error.

See [Calling conventions](procedure.md#calling-conventions) for the
conventions themselves.

## Types that match

These types are the same in memory on both sides, so they cross with no
conversion:

| Hen | C |
|-----|---|
| `s008`, `s016`, `s032`, `s064` | `int8_t`, `int16_t`, `int32_t`, `int64_t` |
| `u008`, `u016`, `u032`, `u064` | `uint8_t`, `uint16_t`, `uint32_t`, `uint64_t` |
| `r032`, `r064` | `float`, `double` |
| `Raw<^T>` | `T *` |
| `@(.ro) Raw<^T>` | `const T *` |
| `Raw<^[data]>` | `char *` |
| `Raw<^void>` | `void *` |
| `Raw<[n T]>`, a member or a variable | `T name[n]` |
| `Raw<struct>`, or a `struct` of plain members | `struct` |
| `Raw<union>`, `@(.untag) union` | `union` |
| `enum s032` | an `enum`, or an `int` of named values |
| `proc<(sint) sint>` | `int (*)(int)` |
| `Raw<Varg>` | `...` |

`sint`, `uint`, `real` and `data` are [type defaults](platform.md#type-defaults):
they follow the platform, as `int` does. For a C library, use the sized
type that matches the C declaration.

### High-level types in C terms

No high-level type goes to C: write a [wrapper](#limits-and-the-way-around-them)
with `Raw` types. This is what each one is in memory, for reading it in a
debugger ([Under the hood](high_level_types.md#under-the-hood)), and what
to write instead:

| Hen | In C terms, on a 64-bit target | For C, write | C sees |
|-----|--------------------------------|--------------|--------|
| `%s032` | `struct { uint8_t state; int32_t value; }` | `Raw<%s032>` | `int32_t` |
| `^T` | `struct { uint8_t kind; T *value; }` | `Raw<^T>` | `T *` |
| `%^T` | `struct { uint8_t state; T *value; }` | `Raw<%^T>` | `T *` |
| `[4 s032]` | `struct { uint64_t count; int32_t value[4]; }` | `Raw<[4 s032]>` | `int32_t name[4]` |
| `[2 [4 s032]]` | `struct { uint64_t count[2]; int32_t value[2][4]; }` | `Raw<[2 [4 s032]]>` | `int32_t name[2][4]` |
| `^[n T]`, `^[? T]` | `struct { uint64_t count; T *value; }` | `Raw<^[? T]>` and a length | `T *`, and a number |
| a tagged union | `struct { uint16_t tag; union { ... } value; }` | `Raw<union>` and an enum | `union`, and a number |
| `Error` | a struct of its own | a return code | `int32_t` |

### Pointers need the C layout

A Hen pointer is [high-level](high_level_types.md). A pointer to an array
whose length the type does not give, such as `^[? data]`, carries that
length beside the address: it is two words, a pointer and a length, not
C's one. Write a pointer that crosses to C with
[`Raw`](high_level_types.md#raw-the-c-layout), which is exactly C's
address. Its length is not kept, so nothing is checked through it while
running.

### Strings need a terminating zero

Hen strings are not terminated by a `0`. A string keeps its length in its
[hidden cell](high_level_types.md#the-hidden-cell), so it needs no
terminator, and the compiler never adds one
([Strings in arrays](array.md#strings-in-arrays)). C finds the end of a
string by its `0`, so a string passed to C must end in one. There are two
ways to write it, and both are fine:

| Written | Holds |
|---------|-------|
| `"hey" 0` | the text, then a terminating `0`: Hen's shortcut |
| `"hey\0"` | the text, with `\0` written as its last byte |
| `"hey\0you"` | **not** terminated: the `0` is in the middle, and `you` follows it |

The compiler sees both of the first two, and marks the string
[`@(.nullterm)`](#marking-a-terminated-string-nullterm) wherever it is
written. Only a `0` at the very end counts.

A C procedure takes a **pointer**, so the string is passed through
`ptrof`, or `@(.direct) ptrof` to point straight into the binary:

```hen
puts(ptrof("hello" 0));               # -- fine: a pointer to a copy on the stack
puts(@(.direct) ptrof("hello" 0));    # -- fine: a pointer into the binary
puts(@(.direct) ptrof("hello\0"));    # -- fine: the same, with \0 written in

[data] greeting = "hello" 0;          # -- the text, then a terminating 0
puts(ptrof(greeting));                # -- fine

puts("hello");                        # -- compile error: an array, not a pointer
puts(ptrof("hello"));                 # -- compile error: no terminating 0
puts(ptrof("hello\0you"));            # -- compile error: the 0 is not at the end
```

`puts("hello")` gives `puts` an array, the text and its length, where C
wants a pointer. A string never becomes a pointer by itself: write
`ptrof`.

The `0` is only for C. Add it where a string crosses to a C procedure
that expects one, and nowhere else.

### Marking a terminated string: .nullterm

`@(.nullterm)` says that the data ends in a `0`, and that the `0` is part
of it. The compiler fills it in for `"text" 0` and for a string whose
last byte is `\0`, wherever they are written, and `ptrof` keeps it. A
`\0` anywhere else in a string does not make it terminated.

On a C import, write it on each parameter that takes a C string, beside
`Raw`. The compiler then checks every call: a pointer to data that is not
`.nullterm` is a compile error, so C never reads on past the end. For text
you know ends in a `0`, say so with
[`@(.trust) cast`](cast.md#memory-the-compiler-knows-nothing-about-trust).

```hen
# import label "puts": proc puts as @(.callconv("C")) (@(.ro, .nullterm) Raw<^[data]> text) s032;
```

## Importing a C procedure

[`# import label`](compiler_instructions.md#import-label) brings in a
procedure from a C library. The string is its name in the binary, and the
declaration after the colon is how Hen sees it. To generate Hen declarations
from C headers automatically, use [`heni`](heni.md).

### One to one

The simplest import is the C declaration, written in Hen:

```hen
# import label "abs": proc abs as @(.callconv("C")) (s032 n) s032;
# import label "puts": proc puts as @(.callconv("C")) (@(.ro, .nullterm) Raw<^[data]> text) s032;

main {
    s032 a = abs(-5);                      # -- 5
    puts(@(.direct) ptrof("hello\0"));
}
```

The name in Hen does not have to be the C name:

```hen
# import label "strlen": proc c_length as @(.callconv("C")) (@(.ro, .nullterm) Raw<^[data]> text) u064;
```

The library can be named with `from`:

```hen
# import label "cos" from "libm": proc cos as @(.callconv("C")) (r064 x) r064;
```

`printf` and the other procedures with `...` take
[`Raw<Varg>`](procedure.md#variable-arguments) in a C declaration:

```hen
# import label "printf": proc printf as @(.callconv("C")) (@(.ro, .nullterm) Raw<^[data]> format, Raw<Varg>) s032;

main {
    printf(@(.direct) ptrof("%d items\n\0"), s032(3));
}
```

Write `Raw<Varg>` for C's `...` in a C import declaration or a C procedure
pointer type; a bare `Varg` there is a compile error. The values after
the named ones are passed as C passes them to `...`: a real smaller than
`r064` becomes an `r064`, and an integer, bool or data smaller than 32
bits becomes an `s032` or a `u032`. A [resource](resources.md) cannot be
passed in a `Varg` or as C varargs.

:::{warning}
The compiler cannot see into C. The declaration is what it believes, so it
must match the real C function.
:::

### C structs

A C struct is declared as a Hen struct with the same members in the same
order. One of plain members is laid out the way C lays it out. For one
with pointers or arrays, write
[`Raw<struct> { ... }`](high_level_types.md#raw-structs-and-unions):

```hen
# -- C: struct timespec { int64_t tv_sec; int64_t tv_nsec; };
type TimeSpec as struct {
    s064 seconds;
    s064 nanoseconds;
};

# -- C: struct user { char name[32]; struct user *next; };
type User as Raw<struct> {
    Raw<[32 data]> name;
    Raw<^User> next;
};

# import label "clock_gettime": proc clock_gettime as @(.callconv("C")) (s032 clock, Raw<^TimeSpec> t) s032;

main {
    TimeSpec now;
    clock_gettime(0, ptrof(now));
}
```

A struct that C keeps private, used only through a pointer, is an empty
struct in Hen:

```hen
type Queue as struct {};    # -- C: typedef struct queue Queue;

# import label "queue_new": proc queue_new as @(.callconv("C")) () Raw<^Queue>;
```

For a packed C struct, use [`@(.pack)`](struct.md#packing-and-alignment).
For a C union, use
[`Raw<union> { ... }`](high_level_types.md#raw-structs-and-unions): a plain
Hen union has a hidden tag.

### Callbacks

A Hen procedure can be handed to C as a function pointer, as long as it
uses the C convention and C types. `qsort` calls it to compare two elements:

```hen
# import label "qsort": proc qsort as @(.callconv("C")) (Raw<^void> base, u064 count, u064 size,
                                       @(.callconv("C")) proc<(@(.ro) Raw<^void>, @(.ro) Raw<^void>) s032> compare);

proc by_value as @(.callconv("C")) (@(.ro) Raw<^void> a, @(.ro) Raw<^void> b) s032 {
    @(.ro) ^s032 x = @(.trust) cast(a);
    @(.ro) ^s032 y = @(.trust) cast(b);
    return x^ - y^;
}

main {
    [5 s032] values = {4, 1, 5, 2, 3};
    qsort(@(.reduce) cast(ptrof(values)), countof(values), sizeof(s032), by_value);
}
```

`@(.reduce)` gives up the array's length on purpose, since `qsort` takes a
plain `void *`. The two `@(.trust)` casts take C's word that the pointers
are `s032`s.

## Resources and C

C has no [resources](resources.md), and no hidden cells: every pointer and
resource in a foreign signature is written with
[`Raw`](high_level_types.md#raw-the-c-layout), the layout C uses. A
high-level type there is a compile error. A C function that opens, allocates or closes something
can be declared in two ways: as C sees it, with plain types, or with
resource types that say what it does with the resource.

### Two ways to declare the same function

C's `close` always releases the file it is given. Here it is both ways:

::::{tab-set}

:::{tab-item} Plain types
```hen
# import label "close": proc os_close as @(.callconv("C")) (s032 fd) s032;

proc sclose as (%s032 h) {
    os_close(rsrc_release(h));    # -- h is marked released; C gets the number
}

main {
    sclose(file);
}
```
:::

:::{tab-item} Resource types
```hen
# import label "close": proc os_close as @(.callconv("C")) (Raw<%s032> fd) s032;    # -- releases fd

main {
    os_close(file);    # -- file moves in, and is released
}
```
:::

::::

| | Plain types | Resource types |
|-|-------------|-----------|
| The declaration | exactly C's | says what C does with the resource |
| Each call | names what happens, with a command | is checked like any Hen call |
| If C does not do what is written | the call site is wrong | the declaration is wrong, and every call with it |
| Best for | a function used in one or two places | a function used everywhere |

Both are taken on trust: the compiler cannot see into C. A declaration
with resource types puts that trust in one place, where it can be checked against
the C documentation once.

### Plain types: a command at each crossing

With plain types, each call says what happens to the resource:

| C | Written as |
|---|------------|
| gives a resource | `%s032 h = rsrc_acquire(c_open(path));` |
| only reads it | `c_read(rsrc_share_ro(h));` |
| changes it | `c_write(rsrc_share_rw(h));` |
| releases it | `c_close(rsrc_release(h));` |
| may or may not release it | `c_maybe(rsrc_share_rw_releasable(h));` |
| keeps it | `c_keep(rsrc_leak(h));` |

A share given to a plain parameter passes the plain number, and the owner
keeps the resource. Sharing it that way is your promise: with an `ro`
share, that C does not change it; with an `rw` share, that C does not
release it.

### Resource types: upgrading a signature

A declaration with resource types can say:

| Written | Says |
|---------|------|
| `Raw<%s032> fd` | C takes the resource: it releases it, or keeps it for good |
| `@(.share_ro) Raw<%s032> fd` | C only reads it |
| `@(.share_rw) Raw<%s032> fd` | C may change it, but does not release it |
| `@(.rel_proc=c_free) Raw<%^void>` returned | C gives a resource, released with `c_free` |
| `@(.ro) Raw<^T>` | C does not write through the pointer |

```hen
# import label "free": proc c_free as @(.callconv("C")) (Raw<%^void> p);
# import label "fsync": proc c_sync as @(.callconv("C")) (@(.share_ro) Raw<%s032> fd) s032;
# import label "write": proc c_write as @(.callconv("C")) (@(.share_ro) Raw<%s032> fd,
                                        @(.ro) Raw<^void> bytes, u064 n) s064;
```

Writing to a file changes what is in it, not the number that stands for
it, so `write` only takes an `ro` share of the descriptor.

### Upgrade only what C always does

A declaration with resource types must hold on every call. `close` always releases,
so it can say so. `open` gives a resource only when it succeeds, and `-1`
otherwise, so a declaration that returns `%s032` would make a resource out
of `-1`.

Keep such a function plain, and wrap it in a small Hen procedure that
checks the result:

```hen
# import label "open": proc os_open as @(.callconv("C")) (@(.ro, .nullterm) Raw<^[data]> path, s032 flags) s032;

proc fopen as (@(.ro, .nullterm) ^[data] path) @(.rel_proc=sclose) %s032 &Error {
    s032 fd = os_open(path, 0);
    if fd < 0 then return Error{fd};
    return rsrc_acquire(fd);    # -- a resource only once it is real
}
```

The same goes for `malloc`, which returns null when memory runs out: check it, or declare it with [`!(.nullcheck)`](pointer.md#null).

### When null comes back as a resource

C uses one return value for the result and the failure. Hen keeps them
apart: a procedure returns a value `&Error`. So when a C procedure declared
to return a resource gives null, Hen sees a resource like any other. It does
not take `0` to mean "none": on an embedded system, address `0` can be a
real place. On the path where it failed, say that nothing will be released,
with `rsrc_leak`:

```hen
# import module "C" as C;

proc work as () {
    Raw<%^void> m = C.lib.malloc(64);
    if m == 0 {
        rsrc_leak(m);    # -- malloc failed: there is nothing to free
        return;
    }
    C.lib.free(m);
}
```

### When C may or may not release it

Some C functions take ownership only when they succeed. This queue keeps
the item when it returns `0`, and leaves it with the caller otherwise:

```hen
# import label "queue_push": proc queue_push as @(.callconv("C")) (Raw<^Queue> q, Raw<^void> item) s032;

main {
    %^void item = mem.alloc(64);

    if queue_push(q, rsrc_share_rw_releasable(item)) == 0 {
        rsrc_release(item);    # -- the queue has it now
    } else {
        rsrc_acquire(item);    # -- still ours
        mem.release(item);
    }
}
```

After [`rsrc_share_rw_releasable`](resources.md#when-c-may-or-may-not-release-it),
`item` cannot be used until every path says what happened. Leaving either
out is a compile error.

:::{warning}
C can keep a pointer it was given, and use it after the owner releases it.
Hen cannot see into C, so this one risk stays with the C code.
:::

## Exporting to C

[`# export`](module.md#exporting-labels) makes a label available outside
its module: to Hen code, through the module's name, and to C, through the
name in the binary. A procedure C calls must be one C can call: marked
[`@(.callconv("C"))`](#calling-convention), and written with the
[types that match](#types-that-match).

```hen
proc add as @(.callconv("C")) (s032 a, s032 b) s032 { return a + b; }

# export add;                # -- C sees __game_shapes_add
# export add as "mylib_add"; # -- C sees mylib_add
```

### The name C sees

| Written | C sees |
|---------|--------|
| `# export add;` | the full name: owner, project, module and label, joined with `_` |
| `# export add as sum;` | the full name, ending in `sum` |
| `# export add as "mylib_add";` | exactly `mylib_add` |

The **full name** keeps labels from different projects apart. With the
owner `com.example` (`--owner`), the project `game` and the module
`shapes`, `add` is `com_example_game_shapes_add`: any character C does not
allow becomes `_`. With no owner given, the owner is `_`, so the name is
`__game_shapes_add`. Give an owner to avoid names starting with `__`, which
C reserves.

A string gives the name exactly. It must be a valid name: letters, digits
and `_`, not starting with a digit. Use it for a library's C API: `mylib_add`,
`mylib_log_open`.

Inside Hen, nothing of this shows: a module's exports are used through its
name, `shapes.add`.

### A C header

`henc --emit-c` writes a C header of the module's exports, beside the
[library](libraries.md):

```sh
henc --emit-lib --emit-c shapes.hen    # -- libshapes.a and shapes.h
```

```c
#include "shapes.h"
int32_t r = mylib_add(1, 2);
```

The header holds the exported procedures and variables by the names C
sees, number and `bool` constants as `#define`, and the structs,
`@(.untag)` unions and enums they use. `@(.ro) Raw<^T>` is `const T *`.

With `--emit-c`, every exported procedure of the module must be one C can
call. Anything else is a compile error that names the export and what is
wrong: write a [wrapper](#limits-and-the-way-around-them) in Hen. A module
used only from Hen, through its [`.henc`](libraries.md), has no such limit.

### What C can take

| Hen | C sees |
|-----|--------|
| the [types that match](#types-that-match), enums | the same |
| `Raw<Hold>`, `Raw<^Hold>` of a Hen struct | a `struct` of its own name, in the C layout |
| `Raw<%s032>` | the plain number |
| `Raw<^T>`, `Raw<%^T>` | the plain address |
| a share parameter of a `Raw` type | the plain number or address |
| a tagged union, `&Error`, a high-level type (`^T`, `%T`, `Error`) | nothing: a compile error; wrap it |
| a template, a coroutine, a procedure automation | nothing: a compile error |

### Limits, and the way around them

What Hen proves inside a module ends at its edge: C cannot be checked. The
way around each limit is the same: a small procedure at the edge, written
for C.

**Resources.** C gets a plain number, and nothing checks that it releases
it, or releases it once. An exported procedure that takes a resource takes
C's word that the number is one, as `rsrc_acquire` does. Export a pair, one
to open and one to close, so that C has a clear rule to follow:

```hen
proc log_open as @(.callconv("C")) () @(.rel_proc=log_close) Raw<%s032> { ... }
proc log_close as @(.callconv("C")) (Raw<%s032> log) { ... }

# export { log_open as "mylib_log_open"; log_close as "mylib_log_close"; };
```

**Errors.** C has no `&Error`. Return a code instead:

```hen
proc save as (@(.ro) ^[data] path) &Error { ... }

proc save_c as @(.callconv("C")) (@(.ro, .nullterm) Raw<^[data]> path) s032 {
    save(path) try(Error e) { return e.code; };
    return 0;
}

# export save_c as "mylib_save";    # -- C sees mylib_save, returning a code
```

**High-level types.** Wrap a procedure written with them in one written
with `Raw` types: a pointer and a length, which C knows how to use.

```hen
proc foo as () %^void { ... }

proc bar as @(.callconv("C")) () Raw<%^void> {
    return Raw(foo());    # -- still tracked here; C gets a plain pointer
}

# export bar as "mylib_bar";
```

**Templates, coroutines, automations.** C has none of them. Export a
procedure for each use, each under its own name.

:::{seealso}
- [Compiler Instructions](compiler_instructions.md#import-label) for
  `# import label` and `# export`.
- [Resources and Ownership](resources.md#foreign-procedures) for the rules.
- [Memory Safety](memory_safety.md) for `@(.reduce)` and `@(.trust)`.
:::
