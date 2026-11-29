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
A pointer is a [resource](attribute.md#tracking-resources): the compiler tracks
it during compilation. To keep that tracking in the running program, use the
[high-level equivalent](#the-high-level-equivalent).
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
^sint f as alloc();             # -- f always points at this memory
@(.ro) ^[data] g as alloc();    # -- and here, the data cannot be changed either
```

## Typed pointers

The compiler tracks what a pointer points to, so it knows which conversions
are allowed.

```hen
sint i = 5;
real r = 7;

^sint pi = ptrof(i);
^real pr = ptrof(r);

pi^ = pr^;    # -- allowed: a real value can be converted to an integer value
pi = pr;      # -- compiler error: the address of a real given to a pointer
              # -- that expects an integer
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

:::{admonition} Design note
:class: design

`.direct` is a working name. See
[Design Notes](design_notes.md#naming-the-direct-attribute).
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

## Telling the compiler what it cannot know

Memory from outside, such as an allocator, comes with no information. Use
[`@(.trust) cast`](cast.md#memory-the-compiler-knows-nothing-about-trust)
to tell the compiler what it is.

```hen
^void px = allocate_memory();    # -- memory may be allocated, the info is unknown
^[10 sint] py = @(.trust) cast(px);    # -- you state it is ten sint
```

:::{warning}
After a `cast`, **you are the source of truth**. The compiler believes you.
If the memory is not really ten `sint`, nothing will catch it.
:::

## Pointer to void

`^void` is a pointer to something unknown.

```hen
^void p;
```

:::{warning}
`^void` is high risk. The compiler does not know what it points to, so it
cannot check conversions or catch mistakes. Use a typed pointer whenever you
can.
:::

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

:::{seealso}
[Compiler Instructions](compiler_instructions.md#address)
:::

## Pointer arithmetic

`ptr_offset` always gives a **pointer**. On a pointer, it moves it. It counts
in elements of the type pointed at, as C does. A template argument counts
in elements of another type instead; `d008` counts in bytes. On a `^void`,
which has no element size, give one.

```hen
^[sint] pi  = # address 0xff;
^[sint] pi2 = ptr_offset(pi, 1);           # -- one sint further
^[sint] pi3 = ptr_offset<d008>(pi, 4);     # -- four bytes further
```

On an array or a struct, `ptr_offset` gives a pointer **into** it. Cast that
pointer to read the data from a different start:

```hen
[data] s = "Hello World";
^[data] w = ptr_offset(s, 6);    # -- points at "World"
```

To read one element, index the array: `s[1]`.

:::{note}
`ptr_offset` gives an address. The byte distance to a member is
[`offsetof`](macro.md#byte-offsets-offsetof).
:::

:::{seealso}
[Templates](template.md) for the `<d008>` in `ptr_offset<d008>`.
:::

### Comparing pointers

Two pointers can be subtracted and compared. The difference is counted in
**bytes**.

| Written as | Gives |
|------------|-------|
| `p - q` | how far apart they are, always an `s064` |
| `p < q` | whether `p` comes first, always a `bool` |

```hen
s064 distance = end - start;
if start < end then copy();
```

### Pointers and integers

A pointer converts to an integer, and back:

```hen
u064 n = cast(p);                # -- the address as a number
^sint q = @(.trust) cast(n);     # -- and back to a pointer: you vouch for it
```

## Ownership and borrowing

Some pointers carry a **state**: who owns the memory, and whether it has
been freed. Only pointers that need it have one. A pointer to the stack or
the binary does not own anything, and can be copied freely:

```hen
sint x;
^sint p = ptrof(x);    # -- no state needed
^sint p2 = p;          # -- a plain copy
```

Memory that must be freed, such as memory from an
[allocator](allocator.md), has exactly one **owner**.

### Moving

Assigning an owning pointer **moves** it. The new pointer owns the memory,
and the old one can no longer be used. Passing it to a parameter lends it
for the call, unless the parameter
[takes ownership](memory_safety.md#resources-as-parameters).

```hen
^sint p = heap_alloc();    # -- memory that must be freed
^sint q = p;               # -- moved: q owns it now
p^ = 5;                    # -- compile error: p was moved
```

### Borrowing

`rsrc_borrow` lends the memory without giving it away, as it does for
any [resource](memory_safety.md#moving-and-borrowing). The owner keeps it,
and the borrower may read and write through it.

```hen
^sint r = rsrc_borrow(q);    # -- q still owns, r borrows
r^ = 5;
```

A borrow follows two rules:

- **It cannot free.** Freeing through `r` is a compile error.
- **It cannot outlive its owner.** It cannot be stored where it would last
  longer than the owner: not in a module variable, not in a struct that is
  returned, not exported.

With those rules the compiler can prove that every borrow ends before the
owner frees the memory. There is nothing to annotate.

### When the compiler cannot prove it

The compiler checks what it can. When it cannot prove that a borrow ends in
time, it reports an error and asks for a [`Pointer`](#the-high-level-equivalent)
at that point. From there the check happens while the program runs.

```hen
^sint saved;              # -- module variable
Pointer<sint> kept;       # -- module variable

proc keep as () {
    ^sint q = heap_alloc();
    saved = rsrc_borrow(q);    # -- compile error: saved outlives q
    kept = rsrc_borrow(q);     # -- allowed: checked while running
    mem.free(q);
}
```

A `Pointer` borrow learns when the owner frees the memory. Using `kept`
afterwards [aborts](error_handling.md#aborts) instead of reading freed
memory. So does using a pointer after it was moved, when the compiler could
not see the move.

:::{admonition} Design note
:class: design

Where the runtime record that tells a `Pointer` borrow the memory is freed
lives is still open. See
[Design Notes](design_notes.md#pointer-state-ownership-and-borrowing).
:::

### In C

A low-level `^` pointer has no state while the program runs. It is a plain
C pointer, and keeping track is up to you. A `Pointer` reaches C as a
struct, with its hidden data and the procedures that work on it.

## Losing information

The compiler tracks what kind of memory a pointer points at: the stack, the
heap, or the binary (read-only or read-write). If passing a pointer to a
parameter would lose that information, the compiler stops with an error.
Change the parameter's type, or use `@(.reduce) cast` to say the loss is
intended. Some losses are never allowed, such as read-only data becoming
writable. See [Memory Safety](memory_safety.md#losing-information).

## The high-level equivalent

A `^sint` is just an address. Everything the compiler knows about it exists
only during compilation. `Pointer` is the built-in
[high-level equivalent](high_level_types.md), which keeps that information in
the running program.

```hen
Pointer<sint> x;
Pointer<Array<sint>> y;
```

Converting a low-level pointer to a `Pointer` adds a runtime guard. Writing
through the read-only `py` from above is then caught while the program runs:

```hen
Pointer<Array<data>> pz = py;
Var pz2 = py;    # -- shortcut: Var always gives the high-level type
```

:::{seealso}
- [High-Level Types](high_level_types.md) for `Pointer`, `Array` and `Var`.
- [Static Arrays](array.md)
- [Attributes](attribute.md) for `.direct`.
:::

:::{admonition} To be written
:class: todo

- What a pointer holds before it is given an address.
- Indexing through a pointer to an array: `px^[2]`, or `px[2]` as in C.
- Struct members through a pointer: `pb^.name`, or `pb.name`.
- Pointers to struct members.
:::
