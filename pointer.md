# Pointers

A pointer is an address to something else. It is an indirection: the pointer
does not hold the value, it holds where the value is.

A pointer type is written with `^` before the type it points to. `ptrof`
gives the address of something.

```hen
sint x;
^sint px = ptrof(x);    # -- px now points to x

px^ = 5;                # -- x == 5
```

:::{note}
A pointer that owns heap memory is a [resource](resources.md), written `%^`.
The compiler tracks every pointer while compiling. A pointer is
[high-level](#the-high-level-and-the-c-layout): what the compiler cannot
prove is checked while running.
:::

## The pointer and its value

A pointer's name means **the pointer itself**, like any other variable.
A `^` after the name **follows** it, to the value it points to.

| Written | Means |
|---------|-------|
| `px` | the pointer: the address it holds |
| `px = a;` | give `px` the address `a`: it now points somewhere else |
| `px^` | the value that `px` points to |
| `px^ = 5;` | change the value that `px` points to |

```hen
sint x;
sint y;

^sint px = ptrof(x);
^sint py = ptrof(y);

py^ = 7;     # -- y == 7
px^ = py^;   # -- copies the value: x == 7

py = px;     # -- copies the address: py now points to x too
```

`=` always changes the variable you name, pointer or not. Forgetting the `^`
is caught: `px = 5;` tries to put a number into a pointer, which is a type
error.

`ptrof` is **always** the address of the variable named, even when that
variable is a pointer. `ptrof(px)` is the address of `px` itself, not of
`x`.

:::{note}
Hen's `^` works like Pascal's: `^sint` is the type, `px^` follows the
pointer. In C, both are written `*`.
:::

## Setting the value at the same time

`^( )` after the address gives the pointer its address, **then** stores a
value through it. It works when the pointer is declared, and after:

```hen
sint x;
sint y;

^sint px = ptrof(x) ^(10);    # -- px points to x, and x == 10
px = ptrof(y) ^(5);           # -- px points to y, and y == 5
```

The number of `^` says how many levels down the value goes:

```hen
^sint p = ptrof(x);
^^sint pp = ptrof(p) ^^(10);    # -- two levels: x == 10
^^sint pq = ptrof(p) ^(10);     # -- compile error: one level is p, a pointer
```

## Automatic dereference

When a pointer will **not** be pointed anywhere else, a `^` after its name
where it is declared makes it **dereference automatically**. From then on,
the name means the value, as if `^` were written every time.

```hen
sint x;

^sint px^ = ptrof(x);
px = 10;              # -- x == 10: the same as px^ = 10 on a plain pointer
```

It is most useful for parameters. A procedure can change the caller's
value, or read a large struct without copying it:

```hen
proc reset as (^sint count^) {
    count = 0;                         # -- the caller's variable
}

proc show as (@(.ro) ^Book b^) {
    # print b.name;                    # -- no copy of the book is made
}

proc clear as (^sint _^) {
    $1 = 0;                            # -- unnamed works the same way
}
```

The rules:

| Rule | Why |
|------|-----|
| The pointer cannot be pointed anywhere else. | `px = ...` always reaches the value. Use a plain pointer when the address will change. |
| `ptrof(px)` is a compile error. | Automatic dereference is for when the pointer itself is not needed. |
| The number of `^` is the number of levels. | `^^sint pp^` follows one level, `^^sint pp^^` two. |
| Exported, it is a plain pointer. | An exported `^sint px^` is seen outside as `^sint px`. |
| Not as a return type. | `() ^sint a^` is not allowed. |
| Not as a member. | `struct { ^sint count^; }` is a compile error: a container's members never dereference automatically. |

```hen
^sint p = ptrof(x);

^^sint pp^ = ptrof(p);     # -- pp means p
^^sint pq^^ = ptrof(p);    # -- pq means x
pq = 7;                    # -- x == 7
```

When a label is [imported](compiler_instructions.md#import), a `^` can be
added to its name to make it dereference automatically in this module.

## Constant pointers and read-only data

`as` makes a name [constant](variable.md#constants), and a pointer is no
different. It fixes **the pointer**: it always points at the same place.

`@(.ro)` in front makes **the data** read-only: it cannot be changed
through this pointer.

| Written as | The pointer | The data | C |
|------------|-------------|----------|---|
| `^sint p = a;` | can change | can change | `int * p` |
| `^sint p as a;` | constant | can change | `int * const p` |
| `@(.ro) ^sint p = a;` | can change | read-only | `const int * p` |
| `@(.ro) ^sint p as a;` | constant | read-only | `const int * const p` |

```hen
^sint f as ptrof(x);            # -- f always points at x
@(.ro) ^sint g as ptrof(x);     # -- and here, x cannot be changed through g
```

A parameter and a result are never filled in: a procedure that returns a
pointer to read-only data says so, `@(.ro) ^T`, so the caller sees it.

Nothing removes `.ro`: not an assignment, not a cast, not `.reduce`. A
pointer into read-only memory is read-only whether or not `.ro` is
written; the compiler fills it in:

```hen
@(.ro) ^void p = @(.direct) ptrof("Hello");    # -- read-only, written out
^void q = @(.direct) ptrof("Hello");           # -- read-only all the same
^sint w = @(.reduce) cast(q);                  # -- still read-only
```

`.ro` is part of the type. A definition is filled in; a member, an
element and a variable at the top of a module that is given its value
later say it themselves, as a parameter does:

```hen
type Entry as struct { @(.ro) ^[? data] name; sint value; };
Entry e = { @(.direct) ptrof("one"), 1 };    # -- without @(.ro): a compile error

[2 @(.ro) ^[? data]] names = { @(.direct) ptrof("a"), @(.direct) ptrof("b") };
```

The address of a read-only pointer is `^@(.ro) ^T`: it does not go into a
`^^T`, through which the data could be written.

Writing through a read-only pointer is a compile error. When it is known
only while running whether the pointer is read-only, as when one path
points it into the binary and another at a variable, its hidden cell
keeps that, and the write aborts.

## Typed pointers

The compiler tracks what a pointer points to, so it knows which conversions
are allowed.

```hen
sint i = 5;
real r = 7;

^sint pi = ptrof(i);
^real pr = ptrof(r);

pi^ = pr^;          # -- compile error: a real into an integer needs a cast
pi^ = cast(pr^);    # -- fine: the value is converted, checked
pi = pr;            # -- compiler error: the address of a real given to a pointer
                    # -- that expects an integer
```

Following a pointer gives a plain value, so the usual
[conversion rules](cast.md#between-primitive-types) apply to it.

## Elements and members through a pointer

A `^` follows the pointer first. An index or a member name then works on
the value it reaches:

```hen
type Book as struct { sint pages; };

main {
    [5 sint] a;
    ^[5 sint] px = ptrof(a);
    px^[2] = 10;          # -- the third element of a
    px[2] = 10;           # -- compile error: px is a pointer, not an array
    Book b;
    ^Book pb = ptrof(b);
    pb^.pages = 300;      # -- the member of b
    pb.pages = 300;       # -- compile error: pb is a pointer, not a struct
}
```

To leave the `^` out, use [automatic dereference](#automatic-dereference):
`^Book pb^` is read as `pb.pages`.

`ptrof` takes the address of a member or an element as it does of a
variable:

```hen
^sint pp = ptrof(b.pages);       # -- points at the member of b
^sint pq = ptrof(pb^.pages);     # -- the same member, through pb
^sint pe = ptrof(a[2]);          # -- points at one element
```

## Pointing at a value

`ptrof` also works on a value that is not in a variable. The compiler stores
the value in a temporary first.

```hen
^sint p = ptrof(10);
```

is the same as

```hen
sint temp = 10;
^sint p = ptrof(temp);
```

## Pointing at a string

Writing a string into an array copies it onto the stack. A pointer to the
array points at that copy.

```hen
[data] x = "Hello world";     # -- allocates space on the stack
^[data] p = ptrof(x);        # -- points to that allocated space
```

`ptrof` on a string literal does the same thing in one step, by the rule
above: the string is copied into a temporary on the stack.

### One byte or many

`data` is a [type default](platform.md#type-defaults), usually `d008`: one
byte. `^data` points at **one** byte; a string needs a pointer to an
**array** of `data`. (C's `char *` can be either, and the type does not say
which.)

| Written | Points at |
|---------|-----------|
| `^data` | one byte |
| `^[? data]` | bytes, how many is not known |
| `^[data]` | the short form: as many as the compiler can track |

```hen
^[data] s = @(.direct) ptrof("Hello");    # -- an array of bytes
^data c = ptrof(65);                      # -- one byte
^data a = @(.direct) ptrof("A");          # -- one byte: a single character
```

### Pointing into the binary

This holds at the top of a module too: the string is copied into the
program's storage, unless `.direct` is given.

The string is also stored in the program's binary. To point straight at that
stored copy, with no copy on the stack, add the `.direct`
[attribute](attribute.md):

```hen
^[data] py = @(.direct) ptrof("Hello World!");
```

The compiler tracks the difference:

```hen
^[data] px = ptrof("Hello World!");
^[data] py = @(.direct) ptrof("Hello World!");
```

| | `px` | `py` |
|-|------|------|
| Points to | a buffer on the stack | a section of the binary |
| Read | yes | yes |
| Write | yes | **no**: compile error |
| Size known | yes | yes |

:::{tip}
Use `.direct` for text you only read, such as messages and names. It saves
the copy and the stack space.
:::

## Arrays of unknown length

A pointer to an array carries the array's length when the length is known.
The brackets say how much you know.

| Written | Length |
|---------|--------|
| `^[5 sint]` | 5, stated by you |
| `^[_ sint]` | counted by the compiler from the values given |
| `^[? sint]` | unknown, stated by you |
| `^[sint]`   | whatever the compiler can track, which may be unknown |

```hen
^[? sint] x;    # -- explicitly saying the length is unknown
^[sint] y;      # -- no need to say: the compiler tracks what it can
```

When the length is unknown, the compiler rejects anything that depends on
it:

```hen
^[? sint] px = allocate_memory();
px^[2] = 10;    # -- compiler error: size unknown
```

When the length is only known while the program runs, state it with
[`@(.trust) cast`](cast.md#memory-the-compiler-knows-nothing-about-trust).
The length can be a variable. The pointer keeps it in its
[hidden cell](high_level_types.md#the-hidden-cell), and every index is
checked while running:

```hen
u064 n = count_items();
%^[n sint] list = @(.trust) cast(mem.alloc(n * sizeof(sint)));

list^[2] = 10;    # -- checked: a bad index aborts
```

A [`Raw`](high_level_types.md#raw-the-c-layout) pointer has no cell. Its
length is taken on your word, and nothing is checked while running:

```hen
Raw<%^[n sint]> fast = @(.trust) cast(mem.alloc(n * sizeof(sint)));
fast^[2] = 10;    # -- trusted: not checked
```

### A shorter length

A plain `cast` (or `@(.reduce) cast`) can give a pointer a **shorter**
length than it has, to point at part of an array. The new length is checked
against the old one: longer is a compile error when both are known, and
aborts while running when one is not. Only `@(.trust)` takes a longer one,
on your word.

```hen
# -- the part of text from start up to end
proc part as (@(.ro) ^[? data] text, u064 start, u064 end) @(.ro) ^[? data] !(.from=text) {
    u064 n = end - start;
    @(.ro) ^[n data] p = @(.reduce) cast(ptr_offset(text, start));    # -- checked: n fits
    return p;
}

[8 sint] a;
^[4 sint] half = cast(ptrof(a));    # -- fine: four of the eight
^[9 sint] more = cast(ptrof(a));    # -- compile error: longer than a
```

## Pointer to void

`^void` points at memory whose type the compiler does not know, such as
memory fresh from an allocator. Before it can be used,
[`@(.trust) cast`](cast.md#memory-the-compiler-knows-nothing-about-trust)
tells the compiler what it is.

```hen
%^void p = mem.alloc(40);
%^[10 sint] numbers = @(.trust) cast(p);    # -- you state it is ten sint
```

:::{warning}
After `@(.trust)`, **you are the source of truth**. The compiler believes
you: if the memory is not really ten `sint`, nothing will catch it. Use a
typed pointer whenever you can.
:::

## Pointers to local variables

A local variable is gone when its procedure returns, so a pointer to it
must not outlive it. Returning one is a compile error, and so is yielding
one from a [coroutine](procedure.md#coroutines), or storing one anywhere
that lasts longer than the variable, such as a module variable. This
holds for a pointer inside a struct too, and for every
copy of it:

```hen
^sint saved;              # -- module variable

proc bad as () ^sint {
    sint x;
    saved = ptrof(x);     # -- compile error: saved outlives x
    return ptrof(x);      # -- compile error: x is gone after the return
}
```

A variable of an inner scope is gone where that scope ends, so a pointer to
it cannot be saved outside it:

```hen
^sint p = ptrof(a);
if ready {
    sint y = 9;
    p = ptrof(y);         # -- compile error: p outlives y
}
```

A pointer that a procedure returns, made from a pointer it was given,
lives no longer than what that pointer points at. The compiler finds this
in the body, and fills in [`!(.from)`](resources.md#what-a-result-depends-on):

```hen
proc first as (^[4 sint] a) ^sint !(.from=a) { return ptrof(a^[0]); }

proc bad as () ^sint {
    [4 sint] nums;
    return first(ptrof(nums));    # -- compile error: the result points into nums
}
```


A struct cannot hold a pointer into itself. A copy of the struct would
still point at the original:

```hen
type Parser as struct { [64 data] text; ^data cur; };

main {
    Parser p;
    p.cur = ptrof(p.text[0]);    # -- compile error: points into p
}
```

Keep an index instead, `u064 cur;`.

## Null

`0` is null. Every variable starts at zero, so a pointer that was never
set is null too. Dereferencing a pointer the compiler knows is null is a
compile error. Only dereferencing is checked: passing, comparing or
storing a null pointer is fine.

```hen
^sint p;
p^ = 5;                      # -- compile error: p is null

^sint q = ptrof(x);
q^ = 5;                      # -- fine: q is set
```

A pointer the compiler knows is not null needs nothing: one from
`ptrof`, or from a [`# address`](#pointing-at-a-fixed-address) other than
`0`.

Where it cannot know, for a parameter, a member, a module variable or what
a Hen procedure returned, the pointer is compared with `0` when it is
dereferenced, and the program [aborts](error_handling.md#aborts) if it is
null, in every build. `ptr_notnull` says that it is not, and leaves the
check out.

```hen
proc next as (^Node n) ^Node { return n^.next; }    # -- aborts if n is null
```

What a C procedure returns **may** be null: it is **unknown**. Dereferencing it is a compile error. There are two ways to use
it, and a mark is needed only without the first:

- **`!(.nullcheck)`** on the return value of a procedure: the
  compiler checks the result as it comes back, and the program
  [aborts](error_handling.md#aborts) if it is null.
- **A mark.** `ptr_notnull(p)` marks `p` as not null, and `ptr_isnull(p)`
  as null. A mark is your word, as `rsrc_acquire` is: the compiler does
  not look for the test that led to it. You write the test, the compiler
  keeps track of the answer.

```hen
# import label "getenv": proc getenv as @(.callconv("C")) (@(.ro, .nullterm) Raw<^[data]> name) @(.ro) Raw<^[data]>;
# import label "malloc": proc c_alloc as @(.callconv("C")) (u064 n) Raw<^void> !(.nullcheck);

main {
    ^void m = c_alloc(64);       # -- checked: aborts if null

    @(.ro) ^[data] home = getenv(@(.direct) ptrof("HOME" 0));
    home^[0];                    # -- compile error: home is unknown

    if home == 0 {
        ptr_isnull(home);
        home^[0];                # -- compile error: marked null
    } else {
        ptr_notnull(home);
        home^[0];                # -- fine
    }
}
```

Each path marks the pointer once. A second mark on the same path is a
compile error, and so is dereferencing the pointer anywhere after
`ptr_isnull`; using it in any other way is fine. After the paths meet,
the marks decide:

| The paths say | Dereferencing the pointer after them |
|---------------|----------------------------------|
| all `ptr_notnull` | fine |
| all `ptr_isnull` | compile error |
| some of each, or a path with no mark | compile error: still unknown |

```hen
if home == 0 {
    ptr_isnull(home);
    return;                  # -- this path ends here
}
ptr_notnull(home);
home^[0];                    # -- fine: the only path left says not null
```

How long a mark lasts:

- **Assigning the pointer again drops its mark.** The new value is known,
  as from `ptrof`, or unknown again and needs a mark of its own.
- **A copy carries the mark,** until either is assigned again.
- **Any pointer place can be marked,** not only a variable: a struct or
  object member (`ptr_notnull(n^.next)`, `ptr_notnull(n.p)`) or an array
  element (`ptr_isnull(a[2])`). The mark lasts until that place, or
  anything holding it, is written. Writing the holder drops the marks it
  holds. The rules are the same as for a pointer variable.
- **Containers get no marker of their own:** each member or element is
  marked exactly, on its own.
- **A mark is for what the compiler cannot know.** One that contradicts
  what it does know is a compile error.

```hen
ptr_notnull(m);
^void q = m;              # -- q is marked too
m = c_find();             # -- m is unknown again; q keeps its mark

^sint p;
ptr_notnull(p);           # -- compile error: p is null, and the compiler knows it
```

## Pointer to a pointer

`^` can be stacked. `^^sint` is a pointer to a pointer to a `sint`, C's
`int **`. It reads left to right, like every Hen type.

```hen
sint x;
^sint p = ptrof(x);
^^sint pp = ptrof(p);    # -- pp points at p, which points at x

pp^^ = 5;                # -- x == 5: one ^ for each level
pp^ = ptrof(y);          # -- p now points at y
```

`ptrof(p)` is the address of `p` itself, so it is a `^^sint`.

`^^[? data]` is the common case: a list of strings, as in C's
`char **argv`.

## Pointing at a fixed address

`# address` marks a number as a literal memory address. This is most useful
in embedded programming, where hardware lives at fixed addresses.

```hen
^void p = # address 0x5588ff55;
```

It becomes the pointer it is given to, with no cast, also at the top of a
module. Only address `0` is null:

```hen
type Reg as @(.volatile) u032;
^Reg LED as # address 0x50000018;
```

`@(.trust) cast(0x50000018)` gives the same address.

:::{seealso}
[Compiler Instructions](compiler_instructions.md#address)
:::

## Pointer arithmetic

`ptr_offset` takes a **pointer** and gives a pointer: it moves it. It counts
in elements of the type pointed at, as C does. A template argument counts
in elements of another type instead; `d008` counts in bytes. On a `^void`,
which has no element size, give one.

```hen
^[sint] pi  = # address 0xff;
^[sint] pi2 = ptr_offset(pi, 1);           # -- one sint further
^[sint] pi3 = ptr_offset<d008>(pi, 4);     # -- four bytes further
```

To point **into** an array or a struct, take its pointer with `ptrof`
first. Giving the array or struct itself is a compile error. Cast the
result to read the data from a different start:

```hen
[data] s = "Hello World";
^[data] w = ptr_offset(ptrof(s), 6);    # -- points at "World"
^[data] v = ptr_offset(s, 6);           # -- compile error: s is not a pointer
```

To read one element, index the array: `s[1]`.

### Past the end, and misaligned

When the length is known, `ptr_offset` past the end is an error: a compile
error when the offset is known, an abort when it is known only while the
program runs. The result
keeps the length that is left:

```hen
[5 sint] a;
^[2 sint] r = ptr_offset(ptrof(a), 3);    # -- two elements left
^sint q = ptr_offset(ptrof(a), 7);        # -- compile error: past the end
^sint w = @(.wrpi) ptr_offset(ptrof(a), 7);     # -- wraps to element 2
^sint z = @(.wrpi) ptr_offset(ptrof(a), -1);    # -- the last element
```

The wrap is worked out while compiling when the offset is known, and
while running otherwise: the compiler inserts it.
`.wrpi` needs the length, so it is a compile error on a pointer whose
length is not known. A length of zero has nothing to wrap to: a compile
error when it is known, an abort while running otherwise.

Every type has an **alignment**: its address must be a multiple of it. A
`sint` of 8 bytes sits at an address divisible by 8. An offset counted in
the element type always keeps that. One counted in a smaller unit, such as
`<d008>`, may not, and reading a `sint` from a misaligned address is slow
on some CPUs and crashes others. A misaligned result is an error in the
same way, unless the result is a `^[d008]`,
since bytes can sit anywhere:

```hen
^[sint] m = ptr_offset<d008>(ptrof(a), 3);     # -- compile error: 3 bytes in, misaligned
^[d008] b = ptr_offset<d008>(ptrof(a), 3);     # -- fine: bytes
^[sint] n = ptr_offset<d008>(ptrof(a), 8);     # -- fine: one sint further
```

A pointer to a member of a [packed](struct.md#packing-and-alignment)
struct may be misaligned too. Here the compiler fills in `.align` on the
pointer, and reads and writes through it in a way that is safe on every
CPU:

```hen
@(.pack) struct { u008 tag; s064 value; } m;
^s064 v = ptrof(m.value);    # -- typeof(v): @(.align=1) ^s064
v^ = 1;                      # -- fine: written safely
```

On x86-64 and ARM64 this is the same instruction as for any `s064`. On a
CPU that needs alignment, it becomes byte reads and writes.

Like `.ro`, nothing removes `.align`. Passing `v` where a plain `^s064` is
expected is a compile error, since that code would read it as aligned. An
atomic operation through it is a compile error too. To pass the value on,
copy it out: `s064 x = m.value;`.

:::{note}
`ptr_offset` gives an address. The byte distance to a member is
[`offsetof`](compile_time.md#offsetof).
:::

:::{seealso}
[Templates](template.md) for the `<d008>` in `ptr_offset<d008>`.
:::

### Comparing pointers

Two pointers can be subtracted and compared. The difference is counted in
**bytes**, and is signed.

| Written as | Gives |
|------------|-------|
| `p - q` | the signed byte distance, always an `s064`; negative when `q > p` |
| `p == q`, `p != q` | whether they are the same pointer, a `bool` |
| `p < q`, `p <= q`, `p > q`, `p >= q` | which comes first, a `bool` |

```hen
s064 distance = end - start;
if start < end then copy();
```

### Pointers and integers

A pointer converts to a [`uptr`](primitive_types.md#the-size-of-an-address-uptr),
an unsigned integer as big as an address, and back. The number forgets
what kind of memory the pointer was into, and nothing about it is
tracked. Into any other integer, the cast
[loses information](memory_safety.md#losing-information), and needs
`@(.reduce)`:

```hen
uptr n = cast(p);                # -- the address as a number
^sint q = @(.trust) cast(n);     # -- and back to a pointer: you vouch for it
u032 m = cast(p);                # -- compile error: needs .reduce
u032 k = @(.reduce) cast(p);     # -- fine: you asked for it
```

A number has no length, so it cannot become a `^[n T]` or a `^[? T]` by a
cast: that is a compile error. The same holds for an `Anything`. Only a
`Raw<^[? T]>`, wrapped in `Raw`, may be made from a number or an `Anything`
for unknown-length memory, and you own the risk.

For read-only memory it is always a compile error: the way back would
give a writable pointer. A pointer that owns memory becomes a
[`%uptr`](primitive_types.md#the-size-of-an-address-uptr), which keeps
the ownership; it moves, so there is never a second owner.

## Where a pointer points

A pointer can say what kind of memory it points into:

| Written | Points into |
|---------|-------------|
| `^sint` | any memory: unknown, or filled in by the compiler |
| `@(.bin) ^sint` | the binary: `.rodata`, `.data` or `.bss` |
| `@(.stack) ^sint` | the stack: a local variable |
| `@(.heap) ^sint` | memory from a heap allocation |
| `@(.bin, .stack) ^sint` | the binary or the stack |

Each mark allows only pointers into its own kind of memory and forbids
every other. A `.bin` pointer into read-only data, `.rodata`, must also
be `.ro`. Several together mean any of them. Where the compiler can tell, it fills
the mark in, as it does for [`.align`](#past-the-end-and-misaligned).
A pointer that may point somewhere its mark does not allow is a compile
error:

```hen
proc keep as (@(.heap) ^[? data] p) { ... }

main {
    [8 data] buf;
    keep(ptrof(buf));    # -- compile error: buf is on the stack
}
```

A `^T` also carries the kind of memory it points into while the program
runs, in its [hidden cell](high_level_types.md#under-the-hood). So a
pointer to a local that would be kept for longer is caught in both cases:
a compile error where the compiler can tell, and an abort where it cannot.

```hen
^sint kept;

proc keep as (^sint p) { kept = p; }

type Box as struct { ^sint p; };

proc foo as (Box b) {
    sint x = 5;
    kept = ptrof(x);    # -- compile error: x ends before kept
    keep(ptrof(x));     # -- compile error: keep keeps it
    keep(b.p);          # -- checked while running: aborts if it points into the stack
}
```

A `Raw` pointer and a pointer to an array, `^[n T]` or `^[? T]`, do not
carry the kind: they are checked only while compiling.

## Owning memory

A pointer that owns heap memory is a [resource](resources.md): `%^sint`
instead of `^sint`. Assigning it moves it, sharing it lets others use it,
and it must be released. See [Resources and Ownership](resources.md).

A pointer that would lose what the compiler knows about it, such as
read-only data becoming writable, is stopped. See
[Losing information](memory_safety.md#losing-information).

## The high-level and the C layout

A `^sint` is [high-level](high_level_types.md): its hidden cell keeps the
kind of memory it points into, and that of a `^[? sint]` the length.
`Raw<^sint>` is a plain C address, with no cell, still tracked while
compiling.

```hen
^sint x;               # -- high-level: a hidden cell, then the address
Raw<^sint> y;          # -- exactly a C pointer
```

:::{seealso}
- [High-Level Types](high_level_types.md) for the hidden cell and `Raw`.
- [Resources and Ownership](resources.md) for pointers that own memory.
- [Static Arrays](array.md)
- [Attributes](attribute.md) for `.direct`.
:::
