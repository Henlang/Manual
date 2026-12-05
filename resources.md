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

A resource whose state is [uncertain](#moves-on-only-some-paths) is no
exception: the automatic cast does not reach past a way out. Settle it
before returning the error:

```hen
step() try(Error e) { return e; };            # -- compile error: x is uncertain here

step() try(Error e) {
    if rsrc_active(x) then sclose(x);         # -- settled first
    return e;
};
```

Only an owner is released. A borrow never is, and a share only to
[replace](#growing-a-resource) the resource in place.

:::{tip}
Give a resource type, or the procedure that makes it, a `.rel_proc`
whenever you know how it is released. `.auto_rel` then works on it, and on
every container that holds it.
:::

### `.auto_rel` on a container

`.auto_rel` works on a container too: a struct or an array holding
resources, at any level. At the end of the scope, the compiler releases
what it holds:

- If the container's type has a `.rel_proc`, that runs, and releases the
  whole.
- Otherwise each member, or element, is released with its own
  `.rel_proc`: the last first, and an inner container in the same way.
- A resource with no `.rel_proc` must be released, passed on or leaked by
  hand before the scope ends. Otherwise it is a compile error.
- A container with no resource at any level: `.auto_rel` does nothing.

```hen
type Conn as struct { %sint fd; u032 sent; };
type Pair as @(.rel_proc=pair_close) struct { %sint log; %sint data; };

@(.auto_rel) Conn c = {sopen(), 0};    # -- sclose(c.fd): sopen gives fd its .rel_proc
@(.auto_rel) Pair p = make_pair();     # -- pair_close(p): the type's own
@(.auto_rel) View v = {items, 4};      # -- no resource: nothing runs
```

Each `.rel_proc` it calls must be one that cannot fail, as for any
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

The compiler does not stop there. Where the state is uncertain, it
[casts `x` up](cast.md#uncertain-blocks) to a
[`Resource`](#runtime-state-resource) by itself, keeping its state while
the program runs, and back down to `%sint` once the state is certain
again:

```hen
%sint x = sopen();

if ready then sclose(x);                   # -- uncertain from here: a Resource
if not rsrc_active(x) then x = sopen();    # -- held on every path: %sint again
sclose(x);
```

Choosing one of two resources works the same way:

```hen
%sint h = if fast then set a else set b;    # -- one of a and b moved: both tracked while running
if rsrc_active(a) then sclose(a);
if rsrc_active(b) then sclose(b);           # -- both certain again
sclose(h);
```

Lending a resource while it is uncertain follows the same rule: it is a
`Resource` there, so the lend is checked while running, and aborts if the
resource was released. To avoid the check, settle the state by hand
first, with `rsrc_active`.

The cast lasts as long as needed, through later scopes, up to the end of
the procedure. If the state is still uncertain there, it is a compile
error, and the compiler recommends writing the high-level type. A vector,
released with an index known only while running, is one:

```hen
[16 %sint] slots;
u008 used;
...
for 0..<used -> sint i { sclose(slots[i]); }
}    # -- compile error: slots is uncertain; write [16 Resource<sint>] slots

[16 Resource<sint>] slots;    # -- fine: the state is part of the type
```

Where the state is still uncertain and a plain `%` is needed, such as
when it is returned, or passed to a procedure that
takes a `%sint`, it is a compile error. Move it into a `Resource` of its
own, which keeps its state wherever it goes:

```hen
Resource<sint> kept = x;
```

When the condition is worked out while compiling, with
[`# run`](compile_time.md#running-a-procedure-run), there is only one path,
and nothing is needed.

`break`, `continue` and `goto` are paths too: jumping past a release is the
same as leaving it out. And a loop body is a path that runs again. A
resource declared outside the loop can be moved in the body, as long as it
is filled again before it is used next:

```hen
%sint x = sopen();
loop ready {
    sclose(x);
    x = sopen();   # -- fine: filled again before the next pass uses it
}
sclose(x);

loop ready {
    sclose(x);     # -- compile error: the next pass uses x after it is gone
}
```

`yield` moves a resource out, as `return` does.

### Coroutines

A [coroutine](procedure.md#coroutines) that still holds a resource at a
`yield` may never be called again, so the compiler cannot tell whether the
release after it will run. The coroutine's state is internal, so the
compiler casts such a resource up to a `Resource` there by itself, unless
it can see that this is not needed.

The state is a container, and follows the rules of
[containers](#arrays-and-structs). It ends where the coroutine's name
does, at the end of the scope that declares it. Every resource it may
still hold there must be `.auto_rel`, which releases it if it is held.
Otherwise it is a compile error, unless the compiler can see that the
coroutine has finished.

```hen
proc reader as coroutine () sint {
    %sint f = sopen();              # -- held across the yield: kept as a Resource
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

The same holds for a member of each element:

```hen
[4 Conn] conns;
for 0..<4 -> sint i { conns[i] = {sopen(), 0}; }
for 0..<4 -> sint i { sclose(conns[i].fd); }    # -- each fd released once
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
**partly moved**: as a whole, it cannot be used, moved, lent or released
until the member is filled again. Its other members can still be used.
Through a share, it must be filled again before the procedure returns, so
the owner never finds a hole.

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

The compiler follows each member on its own when it is lent, too. Each
member has its own lends, under the usual rules, and the container is
**partly lent**: as a whole, it cannot be moved, lent or released until
every lend of a member has ended:

```hen
type Pair as struct { %sint log; %sint data; };

copy(rsrc_share(p.log), rsrc_borrow(p.data));     # -- fine: two members, no overlap
copy(rsrc_share(p.log), rsrc_borrow(p.log));      # -- compile error: p.log shared and borrowed

%sint s = rsrc_share(p.log);     # -- p partly lent while s is used
send(p);                         # -- compile error: p is partly lent
sclose(p.data);                  # -- fine: p.data is not lent
use(s);
```

A [destructure swap](destructuring.md#destructure-swap) swaps resources.
Every place is full before and after, so it is allowed where a move is
not, such as two elements picked by an index known only while running:

```hen
{ports[i], ports[j]} = {ports[j], ports[i]};    # -- fine: both stay full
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
typeof(f);    # -- (%)Foo: implicit
```

`typeof` shows an implicit resource with its `%` in brackets, `(%)Foo`,
and one the compiler keeps while running as `(Resource)<Foo>`. A pointer
into a resource is implicitly a tracked one, `(%)^u032`. An implicit type
behaves exactly as if it were written out.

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

### Lending from a share

An owner can share only when nothing borrows from it. A share, though, can
lend in turn, with borrows only, never with another share. Its borrows end
before it is used to write again.

**Passing a share** to a `.share` parameter is not lending: it is the same
share, passed on, as an owner is moved. The difference is how long it is
gone. A moved owner is dead for good. A passed share is dead only until
the call it was passed to returns, and until any result
[made from it](#what-a-result-depends-on) is no longer used. Then the
caller has it again:

```hen
%^[? data] s = rsrc_share(buf);         # -- a share, from the owner
fill(s);                                # -- passed: s cannot be used until fill returns
s^[0] = 0c"x";                          # -- fine: fill has returned
show(rsrc_borrow(s));                   # -- fine: a borrow from the share
s^[0] = 0c"x";                          # -- fine: the borrow has ended
%^[? data] t = rsrc_share(s);           # -- compile error: a share cannot share
```

Write access goes **one level** down from the owner, and no further:
only the owner can make a share, and everything made from a share reads
only. Code that needs to write deeper moves the owner there instead, or
passes the share itself on.

Giving a procedure a share **and** a borrow from it, in the same call, is
a compile error by default: inside, writing through one would change what
the other is reading, the overlap bug of C's `memcpy`. A procedure that is
written for that says so with `!(.mem_alias)` on the share, as `memmove` is
written for it:

```hen
proc copy_bytes as (@(.share) %^[? data] dst, @(.borrow) %^[? data] src, u064 n) { ... }
proc move_bytes as (@(.share) %^[? data] dst !(.mem_alias=src), @(.borrow) %^[? data] src, u064 n) { ... }

%^[? data] s = rsrc_share(buf);
move_bytes(s, rsrc_borrow(s), n);     # -- fine: move_bytes handles overlap
copy_bytes(s, rsrc_borrow(s), n);     # -- compile error: copy_bytes does not
```

The share can also be named inside the call, with a
[parameter context variable](procedure.md#naming-a-value-inside-a-call):

```hen
move_bytes(!: s = rsrc_share(buf), rsrc_borrow(s), n);
```

Without `.mem_alias`, the compiler may assume a share never overlaps
anything else in the call, as C's `restrict` does.

Borrows and shares have the same limits:

- **They cannot release.** Releasing through a borrow is a compile error.
  A share can release only to [replace](#growing-a-resource) the
  resource, putting another in its place.
- **They cannot outlive the owner.** Neither can be stored where it would
  last longer: not in a module variable, not in a struct that is
  returned, not exported.
- **They can be returned only from where they came.** A procedure can
  return a borrow or a share made from a parameter that lends it, tied to
  it with [`!(.from)`](#what-a-result-depends-on), and yield it the same
  way.

The compiler proves all of this inside each procedure and its signature.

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
proc lock as (@(.share) %Mutex m) @(.rel_proc=unlock) %Lock !(.from=m) { ... }

@(.auto_rel) %Mutex m = mutex_make();
@(.auto_rel) %Lock  g = lock(rsrc_share(m));    # -- g depends on m

mutex_free(m);    # -- m released: g can no longer be used
                  # -- compile error at the end of the scope: .auto_rel would unlock g
```

Without the `mutex_free`, the end of the scope releases `g` first, then
`m`.

`!(.from=m)`, a [context](attribute.md#context) on the return type, names
the parameters the result depends on. The compiler reads the body:

| The body shows | The compiler |
|----------------|--------------|
| the result comes from a parameter | [fills in](attribute.md#what-the-compiler-fills-in) `!(.from=m)` |
| the result comes from no parameter | leaves it out: the result is tied to nothing |
| it cannot tell | reports a compile error: write `!(.from=m)` or `!(.from=_)` |

`!(.from=_)` says outright that the result is tied to no parameter. If
`.from` is written, the compiler checks it against what it found. A
result that may come from one of several parameters is tied to all of
them: `!(.from={a, b})`.

```hen
proc pick as (^[? sint] list, bool c) ^sint {
    if c then return ptr_offset(list, 0);
    return c_global_item();          # -- a foreign procedure: tied to what?
}                                    # -- compile error: write !(.from=list) or !(.from=_)
```

The same rule holds for [pointers](pointer.md#pointers-to-local-variables).

A result tied with `.from` cannot reach a scope above the owner, the
share or the borrow it was built from. This is also how a procedure
returns a borrow or a share:

```hen
proc first_item as (@(.borrow) %^[? sint] list) @(.borrow) %^sint {
    return ptr_offset(list, 0);                 # -- !(.from=list), filled in
}

%^[? sint] l = make_list(4);
%^sint f = first_item(rsrc_borrow(l));          # -- a borrow of l: fine
mem.free(l);                                    # -- l released: f ends
f^;                                             # -- compile error: f is used after l was released

proc bad as () @(.borrow) %^sint {
    %^[? sint] l = make_list(4);
    return first_item(rsrc_borrow(l));          # -- compile error: reaches above l, which ends here
}

proc pass as (@(.borrow) %^[? sint] list) @(.borrow) %^sint {
    return first_item(list);                    # -- fine: tied to pass's own parameter
}
```

`yield` hands one back the same way. A coroutine that keeps a borrow or
a share in its state across a `yield` is held to the same rule: its
state lives [where its name is declared](procedure.md#where-the-state-lives),
and that must be no higher than the owner. Until that state ends, the
owner stays lent:

```hen
proc demo as () {
    %^[? sint] l = make_list(4);

    proc walk as coroutine (@(.borrow) %^[? sint] list) sint {
        for list^ -> sint x { yield x; }    # -- list held across each yield
        return 0;
    }

    walk(rsrc_borrow(l));    # -- fine: walk's state lives here, as l does
    mem.free(l);             # -- l released: walk's borrow ends
    walk(rsrc_borrow(l));    # -- compile error: l is used after it was released
}
```

A coroutine declared at the top of a module has global state, which
outlives any local owner: holding a borrow or a share across its `yield`
is a compile error.

A [foreign procedure](#foreign-procedures) has no body to read. Its
`!(.from)` is written, and taken on trust:

```hen
# import label "mtx_lock": proc lock as (@(.share) %Mutex m) @(.rel_proc=unlock) %Lock !(.from=m);
# import label "first_item": proc first as (^[4 sint] a) ^sint !(.from=a);
```

Without it, the result of a foreign procedure depends on nothing.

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

A pointer worked out with `ptr_offset` or `ptrof` follows the same steps
as lending:

| Worked out from | Gives |
|-----------------|-------|
| the owner | a share: the owner is frozen while it is used |
| a share | a borrow |
| a borrow | a borrow |

```hen
^sint third = ptr_offset(list, 3);                  # -- a share: list is frozen
^sint peek = ptr_offset(rsrc_borrow(list), 3);      # -- a borrow: read only

%^[? sint] s = rsrc_share(list);
^sint t = ptr_offset(s, 3);                         # -- a borrow: s is a share
```

To write at an offset through a share, index the share itself:
`s^[3] = 1;`.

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

`ptrof` steps down one level of lending each time:

| `ptrof` of | Gives |
|------------|-------|
| an owner | a share |
| a share | a borrow |
| a borrow | a borrow |

A share lends only with borrows, so `ptrof` on a share is one more way it
lends: the share cannot write while the borrow is used. All the rules of
borrows and shares apply.

A pointer from `ptrof` on a resource **cannot be re-assigned**. It always
points at the same owner, so the compiler always knows what it lends.
Through another pointer, a re-assignment is a write, which a borrow
cannot do:

```hen
^%sint p = ptrof(x);      # -- a share of x
^^%sint pp = ptrof(p);    # -- a borrow
show(pp^^);               # -- fine: reads x
pp^ = ptrof(y);           # -- compile error: pp is a borrow, it cannot write
p = ptrof(y);             # -- compile error: p cannot be re-assigned
```

To lend `y`, take a new pointer.

`ptrof` on a variable that holds no resource is a compile error. A
procedure that makes a resource returns it, `%sint h = open_thing();`,
rather than filling in a variable.

The pointer follows the rules of a share: it cannot release the resource
unless it puts another in its place, cannot outlive the owner, cannot be
stored where it would last longer, and is returned only as a share is.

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

## Handles

A borrow or a share is lent inside a procedure, and only one share is
alive at a time. A data structure that links its parts, such as a child
to its parent, needs many links at once, stored in types. A **handle**
does that. It is a high-level type, `ResourceHandle<T>`, with no
low-level form.

A handle says **which** resource. It is made with `rsrc_handle` from an
owner, a share or a borrow, of a low-level or a high-level type, and
copied, stored and passed freely. On its own it has no access:

```hen
ResourceHandle<^TreeNode> h = rsrc_handle(node);

if h == rsrc_handle(other) then show("same node");    # -- fine: compared
h^;                                                   # -- compile error: a handle has no access
```

A handle refers to the owner's **place**, not to the number in it. Once
the owner moves or releases, the handle cannot be used, even to compare:
a compile error when the compiler can see it, an abort while running
otherwise.

Nothing is read or changed through a handle. `rsrc_borrow(h)`,
`rsrc_share(h)`, and any cast from a handle, are compile errors. Only the
owner, or a borrow or share of it, reaches the resource.

### Building with handles

The rules shape the API. A procedure deep down cannot add a child to its
parent: it makes the child, with a handle to the parent, and returns it.
Back where the owner is, the owner finds the parent by comparing handles,
and adds the child:

```hen
type TreeNode as struct {
    sint value;
    [8 Resource<^TreeNode>] children;
    u008 count;
    ResourceHandle<^TreeNode> parent;
};

proc sibling_for as (^TreeNode c, sint v) Resource<^TreeNode> {
    Resource<^TreeNode> n = make_node(v);
    n^.parent = c^.parent;          # -- the same parent as c: a copy of the handle
    return n;                       # -- cannot add itself to the parent from here
}

# -- back in the scope that owns the nodes
Resource<^TreeNode> n = sibling_for(rsrc_borrow(nodes[2]), 5);
for 0..<count -> u064 i {
    if rsrc_handle(nodes[i]) == n^.parent {
        add_child(rsrc_share(nodes[i]), n);    # -- the owner makes the change
        break;
    }
}
if rsrc_active(n) then free_node(n);           # -- no parent found
```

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

### Leaving the rules

The rules above shape how an API is written: write access goes one level
down, a share is never re-pointed, an owner is moved where it is needed.
Some C APIs do not fit, such as one that takes a `T **` and may replace
the pointer. Call those through a small Hen procedure that keeps the
Hen-facing signature clean, and step out of tracking only inside it.

`rsrc_release` and `rsrc_leak` give back the plain number or pointer, and
`rsrc_acquire` takes it back in. In between, it is a plain value, checked
like C:

```hen
# import label "buf_resize": proc c_resize as (^^void p, u064 n) s032;    # -- may replace *p

proc resize as (@(.share) %^void buf, u064 n) &Error {
    ^void raw = rsrc_release(buf);      # -- out of tracking
    s032 r = c_resize(ptrof(raw), n);   # -- C may replace raw
    buf = rsrc_acquire(raw);            # -- back in: the share holds a resource again
    if r != 0 then return Error{r};
}
```

:::{important}
Step out of tracking only to call a foreign procedure, and only inside the
procedure that wraps it. Anywhere else, write the code within the rules:
that is what keeps the program, and its APIs, safe.
:::

Code that holds no resources is not affected by any of this: plain
pointers can be passed, offset and stacked as in C.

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
