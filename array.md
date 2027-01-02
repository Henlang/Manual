# Static Arrays

A static array is a fixed run of elements of one type. Its size is decided
when it is declared and cannot change afterwards.

The type is written in square brackets: the number of elements, then the
element type.

```hen
[10 sint] y;    # -- ten sint, all 0
```

## Declaring and initializing

| Written as | Result |
|------------|--------|
| `[10 sint] y;` | all ten elements are `0` |
| `= {1, 2, 3, 4, 5, 6, 7, 8, 9, 10}` | every element is given |
| `= {1, 2, 3}` | the first three are given, the rest are `0` |
| `= {.[4]=5}` | the fifth element is given, the rest are `0` |
| `= 1..10` | filled from a [range](loop.md#ranges) |
| `= void {}` | every element is left [unset](variable.md#uninitialized-variables) |
| `= {1, 2, 3, ...void {}}` | the first three are given, the rest are unset |
| `= {1, 2, 3, .[3..9]=void {}}` | the same, written out explicitly |

```hen
[10 sint] y;                                     # -- default to 0s
[10 sint] z = {1, 2, 3, 4, 5, 6, 7, 8, 9, 10};   # -- each element
[10 sint] a = {1, 2, 3};                         # -- first 3, remaining 0
[10 sint] b = {.[4]=5};                          # -- the 5th element, remaining 0
[10 sint] c = void {};                           # -- all unset
[10 sint] d = 1..10;                             # -- from a range
[10 sint] e = {1, 2, 3, ...void {}};             # -- first 3, remaining unset
[10 sint] f = {1, 2, 3, .[3..9]=void {}};        # -- the same, explicit
```

### Picking out elements

Inside the braces, a dot and an index in brackets names the element to set.

- `.[4]=5` sets one element. Indexes start at `0`, so this is the fifth.
- `.[3..9]=void {}` sets a [range](loop.md#ranges) of elements. Its ends
  may be known only while running, as `{ .[lo..hi] = v }`; bounds are
  checked while running.
- `...` stands for **all the remaining elements**. It takes a value, here
  `void {}`.

An array can be filled from a range whose ends are known only while the
program runs, as `[n sint] a = lo..hi`; its bounds are checked at run
time.

:::{note}
Elements you do not mention are zero-initialized, the same as any
[variable](variable.md#zero-by-default).
:::

:::{note}
An unset element is never read. When the compiler cannot see that each one
is written before it is read, the array starts at `0` and it
[warns](variable.md#uninitialized-variables).
:::

### Letting the compiler count

Leave the size out and the compiler sets it from the number of values.

```hen
[_ sint] g = {1, 2, 3, 4, 5, 6, 7, 8, 9, 10};    # -- size is 10
[sint]   h = {1, 2, 3, 4, 5, 6, 7, 8, 9, 10};    # -- shortcut for the same
```

## Reading elements

An element is reached by its index in square brackets. Indexes start at
`0`.

```hen
[5 sint] x = {10, 20, 30, 40, 50};

sint a = x[0];    # -- 10
x[4] = 55;        # -- the last element
```

An index outside the array is an error. When the compiler knows the index,
it reports it while compiling. Otherwise the program
[aborts](error_handling.md#aborts).

```hen
sint b = x[5];    # -- compile error: x has 5 elements, 0 to 4
sint c = x[i];    # -- aborts if i is outside 0 to 4
```

`@(.wrpi)` wraps the index round the length instead, as Python does for
negative indexes, and as a ring buffer does past the end:

```hen
sint d = @(.wrpi) x[-1];    # -- 50: the last element
sint e = @(.wrpi) x[7];     # -- 30: 7 wraps to 2
sint f = @(.wrpi) x[-6];    # -- 50: -6 wraps to 4
sint g = @(.wrpi) x[i];     # -- i known only while running: wrapped while running
```

An array of length zero has nothing to wrap to: a compile error when the
length is known, an abort while running otherwise.

## Copying an array

Assigning one array to another copies the elements, starting at index `0`.
There is no need for C's `memcpy`.

```hen
[20 data] a;
[_ data] b = "hello";

a = b;    # -- the 5 elements of b are copied into a, from index 0
```

An array can be copied into one of the **same or greater** length. Only the
matching indexes are overwritten: in `a` above, elements 5 to 19 keep the
values they had. Copying into a shorter array is a compile error, or an
abort when the lengths are known only while the program runs.

Through pointers it is the same, whether the length is written, `^[n T]`,
or not, `^[? T]`: `q^ = p^` copies every element, and aborts when `q^` is
shorter.

An array of unknown length, `[? sint]`, goes into one of a fixed length
only with a trusted cast: the compiler takes your word for the length.

```hen
[4 sint] fixed = @(.trust) cast(some);    # -- some is a [? sint]
```

## Arrays of arrays

An array can hold arrays. The outer size comes first, and so does the
outer index.

```hen
[10 [20 data]] y;    # -- 10 arrays of 20 data each
[[data]] x;          # -- sizes taken from the values

y[2][5] = 0c"A";     # -- the 6th data of the 3rd array
```

Each index reaches one level down: `y[2]` is the third array, a
`[20 data]`, and `[5]` is an element of it. Each index is checked against
its own array's length.

## Strings in arrays

A string copied into an array does **not** bring a null terminator with it,
and the array does not make room for one.

| Written as | Array holds |
|------------|-------------|
| `[data] s = "Hello World";` | 11 bytes: the text only |
| `[data] s = "Hello World\0";` | 12 bytes: the `\0` is part of the string |
| `[data] s = "Hello World" 0;` | 12 bytes: the text, then a terminating `0` |

The last form is Hen's way of asking for a terminator without writing it
into the string. Only `0` can follow a string.

The last two are marked
[`@(.nullterm)`](foreign.md#marking-a-terminated-string-nullterm): the
data ends in a `0`. A C procedure that takes a string asks for it.
`"text" 0` works wherever a string does, `ptrof("text" 0)` too. A `\0`
counts only as the last byte: `"hey\0you"` is not terminated.

:::{tip}
Add the terminator when the text goes to C code, or anywhere the length may
get lost along the way. Within Hen, an array keeps its length in its
[hidden cell](high_level_types.md#the-hidden-cell) instead.
:::

## Storage and stack

Where you declare a static array decides where it lives. The syntax is the
same in both places.

| Declared in | Kind | Lives in |
|-------------|------|----------|
| the top scope of a module | storage array | the program's storage (`.bss` or `.data`) |
| the scope of a procedure | stack array | the stack |

```hen
[sint] x = {5, 6};        # -- storage

proc foo as () {
    [sint] y = {7, 8};    # -- stack
}
```

## What the compiler tracks

Whenever it has the information, the compiler keeps track of what an array
is: its length, its element type, what its elements hold and so on. It uses
that to report an error when code does something unsafe with the array.
What it cannot know while compiling is checked while the program runs, with
the count that is [kept with the elements](#size-in-memory).

## One unit, one-element array

The compiler treats a single unit and a one-element array as equivalent.

```hen
[sint] x = {5};
sint y = x;     # -- equivalent

x = 44;         # -- assign like a unit
x[0] = 50;      # -- assign like an element
x = {60};       # -- assign like an array

y = {12};       # -- allowed, since there is only one element
```

A unit assigned to a longer array sets **every** element. Use `{ }` to
set them one by one:

```hen
[10 sint] z;
z = 44;               # -- all ten are 44
z = {1, 2, 3};        # -- the first three; the rest are 0
```

## A length known only while running

The length of a local array may be known only while the program runs. The
array is on the stack, starts at zero, and ends with its scope:

```hen
proc sum as (sint n) sint {
    [n sint] squares;
    for 0..<n -> sint i { squares[i] = i * i; }
    ...
}
```

The stack is small, so the length has a limit. Give it with `!(.max)`, in
elements; without it, the array may take 64 KB, or what
[`--stack-array-max`](henc.md) says. A longer or a negative length
[aborts](error_handling.md#aborts):

```hen
[n !(.max=1024) sint] a;    # -- aborts if n is more than 1024
```

In a [coroutine](procedure.md#coroutines) the array is kept in the coroutine's state,
so `!(.max)` must be given.

Such an array can hold resources, except in a coroutine. It is made empty,
then filled; its elements move one by one, not the whole array. What it
still holds where it ends is [released or an abort](resources.md#arrays-and-structs):

```hen
type Port as @(.rel_proc=sclose) %sint;

main {
    @(.auto_rel) [n Port] ports;
    for 0..<n -> sint i { ports[i] = sopen(); }
}
```

For more room, use the [heap](allocator.md).

## Size in memory

An array is its count, then its elements, and `sizeof` gives the size of
both. See [Under the hood](high_level_types.md#under-the-hood). The size of
the elements alone is `countof(a) * sizeof(sint)`.

`Raw<[10 sint]>` is only the elements, as in C.

## Exporting an array

An array that C reads, a variable or a member of a struct, is written
`Raw<[10 sint]>`. Its length does not travel with it: C must keep to it.

To give C an array whose length is known only while running, export a
[`Raw`](high_level_types.md#raw-the-c-layout) pointer and the length, the
pair C knows how to use:

```hen
[sint] x = {5};

proc get as (Raw<^u064> n) Raw<^[? sint]> {
    n^ = countof(x);
    return Raw(ptrof(x));
}
```

:::{seealso}
- [High-Level Types](high_level_types.md) for `Raw`.
- [Pointers](pointer.md) for pointing at an array.
- [Ranges](loop.md#ranges)
- [Variables](variable.md#uninitialized-variables) for `void {}`.
:::
