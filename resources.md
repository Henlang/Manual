# Resources and Ownership

A **resource** is something created outside your code, such as heap
memory, an open file or a port, and represented in it by a number. The
number is usually what a system call gives back: an address, a file
handle. In the machine it is a number like any other. What makes it a
resource is what stands behind it: one day it must be released, exactly
once, and not used afterwards.

Hen tracks resources while compiling, to rule out the bugs C programs have
with them: using memory after it is freed, freeing it twice, and never
freeing it. Nothing is stored or checked while the program runs unless you
ask for it, with [`Resource`](#runtime-state-resource).

## How Hen treats ownership

Hen gives each resource **one owner**, and proves while compiling that the
rules below are kept. It does not make exceptions to them. Wherever the
compiler cannot work something out while compiling, it reports an error
asking for the resource to be cast to
[`Resource`](#runtime-state-resource) for that block. There are two ways
forward:

- **check it while the program runs**: cast to `Resource`, which keeps the
  resource's state. A `Resource` that breaks a rule while the program runs
  [aborts](error_handling.md#aborts);
- **rewrite the code** so the compiler can prove it.

There is no switch to turn a rule off. Allowing one would mean the compiler
trusting code it cannot check, which is the bug these rules exist to stop.

## Marking a resource: %

`%` in front of a type marks a resource, the way `^` marks a pointer.

```hen
%sint port = sopen();
%^void block = mem.alloc(64);    # -- heap memory is a resource too
```

A `%sint` is stored as a plain `sint`. The `%` only tells the compiler what
to track.

`^` is an address. `%^` is an address that must be released. Stack and
binary memory are never resources: they are looked after already.

## Acquiring and releasing

Three built-in commands mark the start and the end of a resource. They are
the building blocks that procedures such as `sopen`, `sclose` and the
[allocators](allocator.md) are written with.

| Command | Does |
|---------|------|
| `rsrc_acquire(n)` | marks the number `n` as a new resource, with one owner |
| `rsrc_release(x)` | marks `x` as released: `x` is consumed, and its plain value is given back |
| `rsrc_leak(x)` | marks `x` as never to be released, on purpose: `x` is consumed, and its plain value is given back |
| `rsrc_active(x)` | whether `x` holds a resource: false after a release, a leak or a move, and before one is assigned |

The commands only mark. The real work, such as closing the file, is done by
the procedure around them:

```hen
proc sopen as () %sint {
    sint fd = os_open("port");
    return rsrc_acquire(fd);
}

proc sclose as (%sint h) {
    os_close(rsrc_release(h));    # -- h is marked released; the OS gets the number
}

%sint x = sopen();
sclose(x);              # -- moved in: x is dead
```

A procedure that releases a resource is one that takes it and does not give
it back.

`rsrc_active` works on both levels. On a `%` resource the answer is known
while compiling, so the test costs nothing; on a
[`Resource`](#runtime-state-resource) it is checked while the program
runs:

```hen
if rsrc_active(buf) then mem.free(buf);
```

### Every resource must be released

A resource must be released, passed on, or leaked on purpose. One still
held at the end of its scope is a compile error:

```hen
proc foo as (%sint a) {
}    # -- compile error: a was not released or passed on
```

`.auto_rel` releases it at the end of its scope instead. It is paired with
`.rel_proc`, the procedure that releases the resource. `.rel_proc` is given
on the resource type, where the resource comes from, or beside `.auto_rel`
on the variable:

```hen
proc sopen as () @(.rel_proc=sclose) %sint;

@(.auto_rel) %sint port = sopen();    # -- sclose runs at the end of the scope

%sint fd = rsrc_acquire(n);
@(.auto_rel, .rel_proc=sclose) %sint log = fd;    # -- given here instead
```

`.auto_rel` with no `.rel_proc` on either is a compile error.

The release runs at the end of the scope where the resource was acquired,
as if it were written there. If the variable no longer holds the resource
by then, because it was moved, released or leaked, nothing runs.

`.auto_rel` only takes a `.rel_proc` that cannot return an
[error](error_handling.md). A release that can fail would have nowhere to
send its error, above all while the procedure is already leaving with
another one. Call it yourself, and handle the error there:

```hen
proc fclose as (%File f) &Error;

@(.auto_rel) %File f = fopen("log");    # -- compile error: fclose can fail
%File g = fopen("log");
fclose(g) try(Error e) { ... };         # -- fine: handled where it is called
```

The same holds when a procedure leaves early, for example with an error:
each resource it holds must be released, passed on or leaked first, or be
`.auto_rel`.

### Acquiring the same number twice

The compiler follows **variables**, so it cannot always tell that two
resources are the same thing in the world:

```hen
sint fd = os_open("log");
%sint a = rsrc_acquire(fd);
%sint b = rsrc_acquire(fd);    # -- compile error: fd is already a resource
```

Here it can see it, so it stops. Where it cannot see it, for example when
the same number comes back from two different procedures, keeping each
number unique is up to you. Numbers from system calls already are.
`rsrc_acquire` is one of the two places where the compiler takes your
word; the other is what a [foreign procedure](#foreign-procedures) says it
does.

To have it checked, name the resources the new one must differ from, with
`.unique_from`. It is a plain equality check, made while the program runs,
and a match [aborts](error_handling.md#aborts):

```hen
%sint x = rsrc_acquire(5);
%sint y = rsrc_acquire(6, .unique_from = {x});    # -- aborts if 6 == x
```

Borrows do not need to be unique: many borrows of one owner is what a borrow
is for.

## Owners and moves

Assigning a resource **moves** it: the new name owns it, and the old one
is **dead**.

```hen
%sint x = sopen();
%sint y = x;       # -- x passes ownership to y
%sint z = y;       # -- y passes ownership to z
sclose(x);         # -- compile error: x is dead
```

Passing a resource to a procedure moves it too, and so does returning it,
and so does casting it: `cast(x)` moves `x`. A cast never gives a
plain number out of a resource; that would
[lose information](memory_safety.md#losses-that-are-never-allowed).

A dead variable cannot be used until another resource is assigned to it.
Assigning to a variable that still owns a resource is a compile error,
because the first resource would be lost:

```hen
%sint x = sopen();
x = sopen();       # -- compile error: the first resource is lost
```

A constant resource, bound with `as`, is dead for the rest of its scope
once it has moved, since nothing can be assigned to it again.

Where it matters, the compiler clears a variable after its resource moves
out, so the old number is not left behind.

### Moves on only some paths

Every path through the code must leave a resource in the same state:

```hen
%sint x = sopen();

if ready {
    sclose(x);     # -- moved on this path only
}                  # -- compile error: x may or may not be held here
```

Either release it on every path, or keep its state while the program
runs, as a [`Resource`](#runtime-state-resource). The simplest way is a
[re-declaration cast](cast.md#re-declaration-cast), `Resource: x;`, which
makes `x` a `Resource` until the end of the scope, and casts it back
there:

```hen
%sint x = sopen();

() {
    Resource: x;
    if ready then sclose(x);    # -- fine: x keeps its state
    if not rsrc_active(x) then x = sopen();
}                               # -- back to %sint
```
 When the condition is worked out while compiling, with
[`# run`](compile_time.md#running-a-procedure-run), there is only one path,
and nothing is needed.

`break`, `continue` and `goto` are paths too: jumping past a release is the
same as leaving it out. And a loop body is a path that runs again, so
moving a resource declared outside the loop is a compile error: the second
time round, it is already gone.

```hen
%sint x = sopen();
loop ready {
    sclose(x);     # -- compile error: x is moved on every pass
}
```

This holds even when the loop fills the resource again before the next
pass. Keep its state while running with `Resource: x;` at the top of the
loop body.

`yield` moves a resource out, as `return` does.

### Coroutines

A [coroutine](procedure.md#coroutines) that still holds a resource at a
`yield` may never be called again, so the compiler cannot tell whether the
release after it will run. A resource held across a `yield` must be a
`Resource`. If it is never released, the program aborts when it ends.

```hen
proc reader as coroutine () sint {
    Resource<sint> f = sopen();     # -- held across the yield
    loop ready {
        yield read(rsrc_borrow(f));
    }
    sclose(f);
}
```

### Arrays and structs

An array of resources starts with every element empty, since every
variable starts at zero. The compiler follows each element when it can
tell which one is meant:

- **A literal index**, `a[2]`, names one element.
- **A `for` over every index of the array**, filling or releasing each
  element once, covers them all:

```hen
[10 %sint] ports;              # -- all empty

for 0..<10 -> sint i {
    ports[i] = sopen();        # -- each one filled once
}

for 0..<10 -> sint i {
    sclose(ports[i]);          # -- each one released once
}
```

Any other index known only while running is a compile error when it moves
a resource in or out, since it may be an element that is already full, or
already empty. Use an array of `Resource` for that.

A container with a resource member is itself a resource, even when it is
not declared as one: an **implicit resource**. This holds for every
container: a struct, a struct inside a struct, an array.

Releasing a container's memory does not release what it holds. Freeing
memory whose members, or elements, still hold resources is a compile
error, since they would be lost: release them first.

A resource member can be moved out on its own. The container is then
**partly moved**: it cannot be used, moved, lent or released until the
member is filled again. Through a share, it must be filled again before
the procedure returns, so the owner never finds a hole.

```hen
type Conn as struct { %sint fd; u032 sent; };

%sint fd = c.fd;      # -- fine: c is partly moved
send(c);              # -- compile error: c.fd is empty
u032 n = c.sent;      # -- fine: a plain member can still be read
c.fd = sopen();       # -- filled again
send(c);              # -- fine
```

This works at every level: `t.conn.fd` leaves both `t` and `t.conn`
partly moved.

`rsrc_swap(a, b)` swaps two resources. Both are full before and after, so
it is allowed where a move is not, such as two elements picked by an index
known only while running:

```hen
rsrc_swap(ports[i], ports[j]);    # -- fine: both stay full
```

A union cannot hold a resource, implicit ones included, at any level:
writing another member over it would lose the resource. A resource member
in a union is a compile error.

The tracking exists only while compiling, so nothing is added to the
container.

```hen
type Foo as struct {
    %sint a;
    sint b;
};

Foo f;        # -- f is a resource
typeof(f);    # -- %Foo, not Foo
```

```hen
type Buffer as struct {
    %^[64 u008] bytes;
    u064 used;
};

Buffer a = {filled(0), 0};
Buffer b = a;              # -- moved: a is dead
mem.free(b.bytes);         # -- the member must still be released
```

## Borrowing and sharing

A resource can be lent without giving it away, in two ways:

| Written | How many at once | Can | The owner meanwhile |
|---------|------------------|-----|---------------------|
| `rsrc_borrow(x)` | any number | read | can read too |
| `rsrc_share(x)` | exactly one, and no borrows | read, write, and replace the resource | frozen: cannot be used at all |

**Many readers, or one writer.** While anything reads a resource, nothing
changes it; while something changes it, nothing else sees it.

For a resource that is only a number, such as `%sint`, the number is all
there is to write: writing it means replacing the resource, under the
rules for [replacing](#growing-a-resource).

```hen
%sint x = sopen();

%sint a = rsrc_borrow(x);    # -- x still owns; a reads
%sint b = rsrc_borrow(x);    # -- any number of borrows
show(rsrc_borrow(x));

%sint c = rsrc_share(x);     # -- compile error: x is borrowed
```

Once the borrows are no longer used, `x` can be shared:

```hen
fill(rsrc_share(x));         # -- shared with one user, who can write
sclose(x);                   # -- x was only lent, so it can be released
```

The arguments of a call are worked out before the call begins, so a
borrow used only to work one out has ended by then:

```hen
push(rsrc_share(v), len(rsrc_borrow(v)));    # -- fine: the borrow ends first
```

A local can leave the attribute out: the compiler sees `rsrc_borrow` or
`rsrc_share`. A parameter must say it, since the procedure cannot see
where the value came from:

```hen
proc show as (@(.borrow) %sint port) {}    # -- reads it
proc fill as (@(.share) %sint port) {}     # -- may write to it

show(rsrc_borrow(x));
show(x);                     # -- compile error: show expects a borrow
```

`.borrow` and `.share` are short for `.rsrc(.borrow)` and `.rsrc(.share)`.

Borrows and shares have the same limits:

- **They cannot release.** Releasing through a borrow is a compile error.
  A share can release only to [replace](#growing-a-resource) the
  resource, putting another in its place.
- **They cannot outlive the owner.** Neither can be stored where it would
  last longer: not in a module variable, not in a struct that is
  returned, not exported.
- **They cannot be returned** from a procedure. A procedure that hands
  something back returns the owner.

The compiler proves all of this inside each procedure, with nothing to
annotate.

### When they end

Moving or releasing the owner ends every borrow and share of it. Using one
after that is a compile error.

```hen
%^[n sint] list = make_list(n);
%^[n sint] view = rsrc_borrow(list);

mem.free(list);
u008 first = view^[0];    # -- compile error: list was released
```

A borrow or share refers to its owner, so one of a
[`Resource`](#runtime-state-resource) sees a release as soon as it
happens.

### What a result depends on

A result made from something a procedure was lent depends on its owner. It
cannot outlive the owner, the owner is frozen while it lives, and it is
released first. This ties a lock to its mutex:

```hen
proc lock as (@(.share) %Mutex m) @(.rel_proc=unlock) %Lock { ... }

@(.auto_rel) %Mutex m = mutex_make();
@(.auto_rel) %Lock  g = lock(rsrc_share(m));    # -- g depends on m

mutex_free(m);    # -- compile error: g still depends on m
                  # -- at the end of the scope: unlock(g) first, then mutex_free(m)
```

The compiler finds this by reading the body of `lock`. The same rule holds
for [pointers](pointer.md#pointers-to-local-variables).

A [foreign procedure](#foreign-procedures), or one from a compiled module,
has no body to read. `.from` on its return type names the parameters the
result depends on:

```hen
# import label "mtx_lock": proc lock as (@(.share) %Mutex m) @(.from=m, .rel_proc=unlock) %Lock;
# import label "first_item": proc first as (^[4 sint] a) @(.from=a) ^sint;
```

Without `.from`, the result depends on nothing. Like the rest of a foreign
declaration, it is taken on trust. A compiled module writes `.from` into
the signatures it exports, worked out from the bodies.

### Growing a resource

A share can **replace** the resource the owner holds: release it, and
put a new one in its place. That is how a resource grows in place:

```hen
proc grow as (@(.share) %^[? sint] list, u064 n) {
    %^[? sint] bigger = copy_into_new_block(list, n);
    mem.free(list);           # -- allowed: a share may replace
    list = bigger;            # -- the owner now holds the new block
}

grow(rsrc_share(list), 2 * n);    # -- list still owns, now the bigger block
```

A share that releases must put a resource back on every path, so the owner
never finds itself empty. No borrow can exist during a share, so nothing
can be left looking at the old block.

The length of `%^[n sint]` is part of its type, so it cannot change. To
grow an array, keep its length while the program runs, with
[`Pointer`](high_level_types.md#pointer):

```hen
Resource<Pointer<Array<sint>(n)>> list = make_list(n);

grow(rsrc_share(list), 2 * n);
list^[n] = 1;     # -- fine: the length is now 2 * n
```

### Pointers worked out from a resource

A pointer worked out from a borrow or a share, such as
`ptr_offset(view, 3)`, is a borrow or a share of the same owner, under the
same rules.

Worked out from the owner itself, it is a **share**, since the owner can
write: the owner is frozen while the pointer is used. To have a read-only
pointer instead, borrow the owner first:

```hen
^sint third = ptr_offset(list, 3);                  # -- a share: list is frozen
^sint peek = ptr_offset(rsrc_borrow(list), 3);      # -- a borrow: read only
```

A `for` over a resource reads it through the owner, so the owner is frozen
for the whole loop. Nothing in the body can replace it under the loop:

```hen
for list^ -> sint x {
    if x == 0 then grow(rsrc_share(list), 2 * n);    # -- compile error: list is frozen
}
```

### A pointer to a resource: ptrof

`ptrof` on a resource is a [share](#borrowing-and-sharing) in the form of
a pointer. While the pointer is used, it is the only way to reach the
resource: the owner is frozen. When the pointer is no longer used, the
owner has the resource again.

```hen
%sint x = sopen();
^%sint p = ptrof(x);     # -- typeof(p) is %^%sint: a tracked pointer

use(p);                  # -- fine: p can read and write
show(rsrc_borrow(x));    # -- compile error: x is frozen while p is used
use(p);
show(rsrc_borrow(x));    # -- fine: p is done, and x has it again
```

`ptrof` on a borrow or a share is a compile error: pass the borrow or
share itself. Otherwise a write through the pointer could make it lend
another resource.

`ptrof` on a variable that holds no resource is a compile error. A
procedure that makes a resource returns it, `%sint h = open_thing();`,
rather than filling in a variable.

The pointer follows the rules of a share: it cannot release the resource
unless it puts another in its place, cannot outlive the owner, cannot be
stored where it would last longer, and cannot be returned.

## Runtime state: Resource

`%` is checked while compiling only. `Resource<T>` also keeps the state in
the running program: whether the resource is acquired or released, and
whether it releases itself. A borrow or share of a `Resource` refers to
its owner's state, so it sees a release as soon as it happens, and using a released
`Resource` [aborts](error_handling.md#aborts).

```hen
Resource<sint> port = sopen();
Resource<^void> buf = mem.alloc(64);
```

`Resource<T>` is always a resource, so the `%` is implied:
`Resource<%sint>` gets a warning for the extra layer.

`Resource` is what to use when the compiler cannot prove a rule: when a
resource is moved on only some paths, moved out of an array by an index
known only while running.

`Resource` and [`Pointer`](high_level_types.md#pointer) do different jobs,
and combine:

| Written | Is |
|---------|----|
| `Resource<^sint>` | an owned pointer, with its state |
| `Pointer<sint>` | a pointer, with its pointer information: memory kind, size, unit size |
| `Resource<Pointer<sint>>` | both |
| `Pointer<Resource<sint>>` | a pointer to memory that holds a resource, such as a slot holding a file handle |

What `Resource` and `Pointer` hold inside is not part of the language.
Only what they do, and the rules above, are.

## Resources at module level

A resource declared at the top of a module lives until the program ends.
In a program, the end of `main` is the end of its scope, and the usual
rules apply there. A library has no `main`, so the compiler cannot check
it: it warns instead.

## When memory runs out

If `mem.alloc` cannot give the memory asked for, the program
[aborts](error_handling.md#aborts). An [allocator](allocator.md) can
choose to do something else through its events.

## Foreign procedures

A procedure from another compiler, brought in with
[`# import label`](compiler_instructions.md#import-label), can be declared
in two ways.

**With plain types**, as C sees it. Each crossing is then a command on the
Hen side:

| At the boundary | Written as |
|-----------------|------------|
| a resource comes from C | `%sint h = rsrc_acquire(c_open());` |
| C only reads it | `c_read(rsrc_borrow(h));` |
| C changes it | `c_write(rsrc_share(h));` |
| C releases it | `c_close(rsrc_release(h));` |
| C may or may not release it | `c_maybe(rsrc_share_releasable(h));` |
| C keeps it | `c_keep(rsrc_leak(h));` |

A borrow or a share given to a plain parameter of a foreign procedure
passes the plain number, and the owner keeps the resource. This is for
foreign procedures only: given to a plain parameter of a Hen procedure, it
is a compile error, since the procedure could keep the number
([losing information](memory_safety.md#losses-that-are-never-allowed)). Lending it that way is your promise
about what C does: with a borrow, that C does not change it; with a
share, that C does not release it. `rsrc_release` and `rsrc_leak` give back
the plain number they consume. Their mark exists only while compiling, so
the number is still good when C gets it.

**With Hen types**, saying what the procedure does with the resource. The
calls are then checked like calls to any Hen procedure:

```hen
# import label "close": proc os_close as (%sint fd) sint;    # -- releases fd

%sint h = sopen();
os_close(h);    # -- h moves in, and is released
```

The compiler cannot see into C, so the declaration is taken on trust: it
must say what the C code really does.

### When C may or may not release it

`rsrc_share_releasable(x)` lends `x` to a procedure that may release it.
It passes the plain number, like a share. After the call, `x` is
**unknown**: it cannot be used until every path says what happened, with
`rsrc_release(x)` if it was released, or `rsrc_acquire(x)` if it is still
open. Leaving either out is a compile error.

```hen
# import label "ff": proc ff as (sint) sint;

%sint x = sopen();
sint r = ff(rsrc_share_releasable(x));    # -- x is unknown from here

if r == 1 {
    rsrc_release(x);    # -- ff released it
} else {
    rsrc_acquire(x);    # -- still open: x holds it again
    sclose(x);
}
```

Which answer from `ff` means what is part of `ff`'s contract, which only
its documentation can tell.

:::{warning}
C can keep a pointer it was lent, and use it after the owner releases it.
Hen cannot see into C, so this one risk stays with the C code.
:::

## In C

`%sint` and `%^sint` reach C as the plain number and the plain address.
`Resource` and `Pointer` reach C as structs, with their hidden data and the
procedures that work on them.

A borrow or share passed to C gives C the owner's **current** address, the
plain pointer C expects. One that C receives as a struct reaches it through
the owner, which always holds the current address:

```c
use(b.owner.raw_ptr);
```

:::{seealso}
- [Memory Safety](memory_safety.md) for the overview.
- [Allocators](allocator.md) for heap memory.
- [Working with C](foreign.md#resources-and-c) for examples of both ways
  to declare a C function.
:::
