# Showcase: Patterns and Architecture

How programs are put together: interfaces, callbacks, tagged unions, state
machines, errors, cleanup, contracts. Hen has no classes or methods, so
some of these are done differently. Verdicts: [Showcase](showcase.md).

The Hen code assumes:

```hen
# import label "print": proc print as @(.callconv("C")) (@(.ro) Raw<^[? data]> text);
# import label "print_int": proc print_int as @(.callconv("C")) (sint n);
# import label "print_real": proc print_real as @(.callconv("C")) (real n);
```

## Open

None.

## Settled

| # | Finding | Verdict |
|---|---------|---------|
| F65 | type erasure: `^Anything` keeps the type's name, and the cast back is checked | **Holds** |
| F66 | a procedure pointer type writes `.share_rw`, `.share_ro` and `!(.from)`; a definition has them filled in | **Holds** |
| F69 | a tagged union that holds a resource | **Holds** |
| F70 | a `which` that forgets an enum value or union member: a compile error | **Holds** |
| F72 | undoing a step only when leaving with an error: a resource token and `rsrc_leak`, kept as it is | **Fluency** |
| F81 | contracts: `!(.require=...)` | **Holds** |
| F82 | a distinct type: `@(.distinct)` | **Holds** |
| F67 | a sort with a comparison callback | **Holds** |
| F68 | branching on the member a tagged union holds | **Holds** |
| F71 | C's `goto` cleanup chain | **Holds** |
| F73 | a lock guard | **Holds** |
| F74 | a tokenizer as a generator | **Holds** |
| F86 | errors with a default value | **Holds** |
| F87 | a swap | **Holds** |

## F65: type erasure

A table of procedures, and a pointer to whatever implements them.

::::{tab-set}

:::{tab-item} Zig
```zig
const Writer = struct {
    ptr: *anyopaque,
    writeFn: *const fn (ptr: *anyopaque, bytes: []const u8) anyerror!usize,

    pub fn write(self: Writer, bytes: []const u8) !usize {
        return self.writeFn(self.ptr, bytes);
    }
};
```
:::

:::{tab-item} C
```c
struct file_operations {
    ssize_t (*read)(struct file *, char __user *, size_t, loff_t *);
    ssize_t (*write)(struct file *, const char __user *, size_t, loff_t *);
};
```
:::

:::{tab-item} Hen
```hen
type Writer as struct {
    ^Anything self;
    proc<(^Anything, @(.ro) ^[? data]) sint> write;
};

proc file_write as (^Anything self, @(.ro) ^[? data] text) sint {
    ^File f = cast(self);              # -- checked while running: self must hold a File
    ...
}

Anything i = {ptrof(log_file)};       # -- records File's type id, filled in by the compiler
Writer w = {ptrof(i), file_write};
```
:::

::::

**Holds.** An [`Anything`](../high_level_types.md#anything) erases the
type for the code in between, but keeps a type id: a hash of its
[`strof`](../compile_time.md#strof) name. The cast back is written by
hand, and checked while running by comparing ids. The id is filled in by
the compiler, never by hand. When `self` is a resource, such as an open file, the pointer
is a share, and stays below the file's owner
([Where a share can go](../resources.md#where-a-share-can-go)). Where the
implementation is known while compiling, a [template](../template.md) or
a [procedure automation](../automation.md) erases nothing at all.

## F66: procedure pointers with shares

::::{tab-set}

:::{tab-item} C
```c
typedef int *(*Pick)(int *items);    // nothing says the result points into items
```
:::

:::{tab-item} Rust
```rust
type Pick = fn(&[i32]) -> &i32;      // the result is tied to the argument
```
:::

:::{tab-item} Hen
```hen
type Visit as proc<(@(.share_ro) %sint h) bool>;
type Pick  as proc<(^[? sint] a) ^sint !(.from=a)>;    # -- a declaration: written out

proc first as (^[? sint] a) ^sint { return ptr_offset(a, 0); }    # -- a definition: filled in

main {
    Pick p = first;
    ^sint r = p(ptrof(list));    # -- tied to list, from the type
}
```
:::

::::

A call through a pointer has no body for the compiler to read, so `.from`
cannot be filled in there.

**Holds.** A declaration, such as a procedure pointer type, writes its
`.share_rw`, `.share_ro` and `!(.from)`, as a
[foreign procedure](../foreign.md) does. A definition has them filled in
by the compiler. Assigning a procedure whose own differ is a compile
error ([Procedure pointers](../procedure.md#shares-and-from-in-a-procedure-pointer-type)).

## F67: a sort with a callback

::::{tab-set}

:::{tab-item} C
```c
int by_age(const void *a, const void *b) {
    return ((const Person *)a)->age - ((const Person *)b)->age;
}
qsort(people, n, sizeof(Person), by_age);    // void *: any type goes
```
:::

:::{tab-item} Rust
```rust
people.sort_by_key(|p| p.age);
```
:::

:::{tab-item} Hen
```hen
proc sort as <T> (^[? T] items, u064 n, proc<(@(.ro) ^T, @(.ro) ^T) sint> cmp) { ... }

proc by_age as (@(.ro) ^Person a, @(.ro) ^Person b) sint { return a^.age - b^.age; }

main {
    sort<Person>(ptrof(people), n, by_age);
}
```
:::

::::

**Holds.** A template keeps the type, so nothing is cast and the size is
known.

## F68: a tagged union

::::{tab-set}

:::{tab-item} Rust
```rust
enum Value { I(i64), R(f64), B(bool) }

fn show(v: &Value) {
    match v {
        Value::I(i) => println!("{i}"),
        Value::R(r) => println!("{r}"),
        Value::B(b) => println!("{b}"),
    }
}
```
:::

:::{tab-item} C++
```cpp
std::variant<int64_t, double, bool> v = 1.5;
std::visit([](auto x) { std::cout << x; }, v);
```
:::

:::{tab-item} Hen
```hen
type Value as union { sint i; real r; bool b; };    # -- tagged by default

proc show as (Value v) {
    which typeof(v)
    when is Value.sint then print_int(v.i);
    when is Value.real then print_real(v.r);
    when is Value.bool then print_int(if v.b then set 1 else set 0);
    when is Value.void then;
    ;
}

main {
    if typeof(v) is Value.real then print_real(v.r);
}
```
:::

::::

**Holds.** A union is tagged by default, and `is`, `if` and `which` branch
on the member it holds ([Unions](../union.md#which-member-it-holds)).

## F69: an expression tree

::::{tab-set}

:::{tab-item} Rust
```rust
enum Expr {
    Num(i64),
    Add(Box<Expr>, Box<Expr>),
}
```
:::

:::{tab-item} Hen
```hen
type Add as struct { %^Expr left; %^Expr right; };
type Expr as union { sint num; Add add; };         # -- tagged: may hold resources

proc free_expr as (%^Expr e) {
    if typeof(e^) is Expr.Add {
        free_expr(e^.add.left);
        free_expr(e^.add.right);
    }
    mem.release(e);
}
```
:::

::::

**Holds.** A tagged union knows which member it holds, so the compiler
follows it, as it follows a struct member. Writing another member while
one holding a resource is full is a compile error, or an abort when the
tag is known only while running: move it out first. An `@(.untag)` union
cannot hold a resource
([Resources in a tagged union](../union.md#resources-in-a-tagged-union)).

## F70: a state machine

Adding a state later is the common way this goes wrong.

::::{tab-set}

:::{tab-item} Rust
```rust
fn step(s: State, ok: bool) -> State {
    match s {                    // error: `Closed` not covered
        State::Idle => State::Connecting,
        State::Connecting | State::Open => if ok { State::Open } else { State::Closed },
    }
}
```
:::

:::{tab-item} C
```c
switch (s) {                     // a warning at most, with -Wswitch
case IDLE: return CONNECTING;
case CONNECTING:
case OPEN: return ok ? OPEN : CLOSED;
}
```
:::

:::{tab-item} Hen
```hen
type State as enum u008 { IDLE, CONNECTING, OPEN, CLOSED };

proc step as (State s, bool ok) State {
    which s
    when IDLE then return CONNECTING;
    when CONNECTING, OPEN then return if ok then set OPEN else set CLOSED;
    ;                                    # -- compile error: CLOSED is not handled
}
```
:::

::::

**Holds.** A `which` over an enum, or a tagged union, with no `else` must
name every value or member; a missing one is a compile error
([Every value](../control_flow.md#every-value-enums-and-tagged-unions)).

## F71: the goto cleanup chain

::::{tab-set}

:::{tab-item} C
```c
int setup(struct device *dev) {
    a = alloc_a(); if (!a) goto fail;
    b = alloc_b(); if (!b) goto free_a;
    c = alloc_c(); if (!c) goto free_b;
    return dev_init(dev, a, b, c);
free_b: release_b(b);
free_a: release_a(a);
fail:   return -ENOMEM;
}
```
:::

:::{tab-item} Hen
```hen
proc setup as () Device &Error {
    @(.auto_rel) %^A a = alloc_a() try(Error e) { return e; };
    @(.auto_rel) %^B b = alloc_b() try(Error e) { return e; };    # -- a released for you
    @(.auto_rel) %^C c = alloc_c() try(Error e) { return e; };    # -- b, then a
    return Device{a, b, c};                                       # -- moved: nothing runs
}
```
:::

::::

**Holds.** `.auto_rel` releases in reverse order on each way out, and a
resource that has moved is left alone. A forgotten label, or the wrong
order, cannot happen.

## F72: undoing on error only

::::{tab-set}

:::{tab-item} Zig
```zig
try registry.add(dev);
errdefer registry.remove(dev);
try dev.start();
```
:::

:::{tab-item} C3
```text
registry::add(dev);
defer catch registry::remove(dev);    // only when leaving with a fault
dev.start()!;
```
:::

:::{tab-item} Hen
```hen
@(.auto_rel) %Registration r = registry_add(dev);    # -- .rel_proc removes it
dev_start(dev) try(Error e) { return e; };           # -- removed for you
rsrc_leak(r);                                        # -- kept: it stays registered
```
:::

::::

`defer` always runs. Today, either undo in every `try`, or turn the step
into a resource, as here, and keep it on success.

**Fluency.** It works, and the token says what is undone. A shorter form,
a `defer` that runs only on an error, is worth deciding.

## F73: a lock guard

::::{tab-set}

:::{tab-item} C++
```cpp
std::lock_guard<std::mutex> g(m);
count++;                          // nothing stops reaching count without the lock
```
:::

:::{tab-item} Rust
```rust
let mut g = m.lock().unwrap();
*g += 1;                          // the data is reached only through the guard
```
:::

:::{tab-item} Hen
```hen
proc lock as (@(.share_rw) %Mutex m) @(.rel_proc=unlock) %Lock { ... }    # -- !(.from=m), filled in

main {
    @(.auto_rel) %Lock g = lock(rsrc_share_rw(m));
    count_up(rsrc_share_rw(g));          # -- the data is reached through the lock
}
```
:::

::::

**Holds.** `m` is passed on while `g` is used, so nothing reaches it
without the lock, and the lock is released first at the end of the scope.

## F74: a tokenizer as a generator

::::{tab-set}

:::{tab-item} Python
```python
def tokens(src):
    i = 0
    while i < len(src):
        ...
        yield tok
```
:::

:::{tab-item} Hen
```hen
proc lex as () {
    [data] src = "x = 42;";

    proc next_token as coroutine (@(.ro) ^[? data] s, u064 len) Token {
        u064 i;
        loop i < len {
            ...
            yield tok;
        }
        return Token{.kind = END};
    }

    next_token tokens;                                 # -- the coroutine's state
    Token t = tokens(ptrof(src), countof(src));
    loop t.kind != END {
        t = tokens(ptrof(src), countof(src));
    }
}
```
:::

::::

**Holds.** The pointer is passed in fresh on every call, so the
coroutine never keeps it across a `yield`; only `i` is kept, in the state
`tokens`, which lives in `lex`, as `src` does
([F36](stress_edge_cases.md#f36-a-share-across-a-yield)).

## F81: contracts

::::{tab-set}

:::{tab-item} C3
```text
<*
 @require len > 0
 @ensure return >= 0
*>
fn int average(int* values, int len) { ... }
```
:::

:::{tab-item} Hen
```hen
proc average as (^[? sint] values, u064 len !(.require=`len > 0`)) sint { ... }

main {
    average(ptrof(list), 0);    # -- compile error: len > 0 does not hold
}
```
:::

::::

C3 checks `@require` at each call: while compiling when it can, while
running otherwise.

**Holds.** `.require` is a [context](../attribute.md#requirements-require): the
caller sees it in the signature, and it is checked at each call, as an
`assert` is.

## F82: distinct types

::::{tab-set}

:::{tab-item} C3
```text
distinct Meters = double;
distinct Feet = double;
Meters m = 3.0;
Feet f = m;          // compile error
```
:::

:::{tab-item} Odin
```text
Meters :: distinct f64
Feet   :: distinct f64
f: Feet = m          // compile error
```
:::

:::{tab-item} Hen
```hen
type Meters as r064;              # -- a new name only
type Feet as r064;
Feet f = m;                       # -- fine today

@(.distinct) type Meters as r064;    # -- a new type
@(.distinct) type Feet as r064;
Feet g = m;                          # -- compile error: Meters is not Feet
```
:::

::::

**Holds.** `@(.distinct)` makes a new type, mixed with another only
through a conversion, `Feet(m)`, or a cast
([Distinct types](../variable.md#distinct-types)).

## F86: errors with a default

::::{tab-set}

:::{tab-item} C3
```text
int! n = read_num(path);
if (catch err = n) { ... }
int m = read_num(path) ?? 0;
```
:::

:::{tab-item} Zig
```zig
const m = read_num(path) catch 0;
```
:::

:::{tab-item} Hen
```hen
sint n = read_num(path) try(Error e) { ... };
sint m = read_num(path) try 0;
```
:::

::::

**Holds.** `try 0` is C3's `?? 0` and Zig's `catch 0`.

## F87: a swap

::::{tab-set}

:::{tab-item} C
```c
#define SWAP(a, b) do { int t = (a); (a) = (b); (b) = t; } while (0)
```
:::

:::{tab-item} C3
```text
macro @swap(#a, #b) { var temp = #a; #a = #b; #b = temp; }
```
:::

:::{tab-item} Hen
```hen
{a, b} = {b, a};
```
:::

::::

**Holds.** The [destructure swap](../destructuring.md#destructure-swap)
needs no macro and no temporary, and swaps resources too.
