# Design Notes

Hen is still being designed. This page holds what is **not** settled yet:
recommendations waiting for a yes or no, proposals, and open questions.
Settled decisions live in the pages themselves.

:::{note}
This page was cleaned up on 24 November 2026. Everything settled was taken
out, and the open questions were numbered again from 1.

**Recommended** means the manual already documents it, but it is not final
until confirmed. **Proposed** means it is an idea, not yet in the manual.
**Open** means there is no recommendation yet.
:::

## This round

### Pointers: explicit `^`, automatic dereference on request

**Status:** Done. The manual now uses it everywhere.

Automatic dereference by default is scrapped. It made `^^` unclear (does
`pp` stop at `p` or go on to `x`?), hid every load, and needed `p:`, then
`ptrval` and `:=`, to reach the pointer itself.

| Written | Means | C |
|---------|-------|---|
| `px` | the pointer itself | `px` |
| `px = ptrof(y);` | point it somewhere else | `px = &y;` |
| `px^` | the value it points to | `*px` |
| `pp^^` | two levels down | `**pp` |
| `^sint px = ptrof(x) ^(10);` | point it, then set the value | `int *px = &x; *px = 10;` |
| `^sint px^ = ptrof(x);` | `px` dereferences automatically from now on | `int &px = x;` (C++) |
| `^^sint pp^ = ptrof(p);` | automatic, one level: `pp` means `p` | |

**Rules for automatic dereference** (all settled):

- Use it only when the pointer will not be pointed elsewhere: `px = ...`
  always reaches the value.
- `ptrof(px)` is a compile error: it is for when the pointer is not needed.
- The number of `^` after the name is the number of levels.
- Exported, `^sint px^` is a plain `^sint px`; an importer can add the `^`.
  It cannot be a return type.

**`^( )`** (settled): the address is given first, then the value is set.
It works in a declaration and after one. The number of `^` is the number
of levels; one level short of a value is a type error.

**Why this is better:**

- **`=` always changes the variable you name.** The old trap,
  `px = ptrof(y)` with a forgotten `:` storing into `x`, is gone: `px = 5`
  is now a type error.
- **Every load is visible**, and so is every place a bad pointer can
  abort.
- **The opt-in covers the useful part** of automatic dereference:
  parameters that change the caller's value, and `@(.ro) ^Book b^` to read
  a struct without copying it. That is what C++ references and C#'s `ref`
  are for.
- **Pascal reads the same way**: `^Integer` for the type, `p^` to follow
  it.

### Constants and read-only data

**Status:** Done. The manual now documents it.

`as` fixes a name, `@(.ro)` fixes the data a pointer points at. Each word
has one job, and the C table becomes easy to read.

| Hen | C |
|-----|---|
| `^[data] p as buf;` | `char * const p = buf;` |
| `@(.ro) ^[data] p = buf;` | `const char * p = buf;` |
| `@(.ro) ^[data] p as buf;` | `const char * const p = buf;` |

**One change in meaning:** `as` used to mean "compile-time constant".
`^sint f as alloc();` takes its value while the program runs, so `as` now
means "constant: never changes", and it is a compile-time constant when the
value is known while compiling. See question 3.

### A better name than `.reduce`

**Status:** Recommended: **`.lossy`**

| Name | Says |
|------|------|
| `.reduce` | something gets smaller, but not what |
| `.lossy` | information is lost; the word readers know from "lossy compression" |
| `.narrow` | C++'s word, but it is about numbers only, not pointers |
| `.drop` | short, but drop what? |
| `.trunc` | numbers only, and only one way of losing |

`.lossy` says exactly what the cast does, and is as short as `.reduce`.
The manual uses `.reduce` until this is confirmed.

### Are `cast` and `offset` the best names?

**Status:** Recommended: keep `cast`; keep `offset` only if it keeps its
array and struct uses.

**`cast`:** keep it. Every C and C++ reader knows the word. Zig spells it
`@as`, `@intCast` and `@ptrCast`, and Rust `as`, which Hen already uses
for binding. `conv` or `to` are shorter, but say less.

**`offset`:** the one risk is C's `offsetof(type, member)`, which gives the
byte offset of a member in a struct. A C reader may expect that. Hen's
`offset` moves a pointer, and on an array reads an element.

- If `offset` is only for pointers, **`ptradd`** would join the `ptr`
  family (`ptrof`) and say what it does.
- If it keeps its array and struct uses, `offset` is the better word. Then
  settle what it gives on each (question 11).

### Number rules: how Zig and Rust compare

**Status:** Recommended (the manual is not changed yet)

| Decision | Hen now | Zig | Rust |
|----------|---------|-----|------|
| `u032 + s032` | `s032`, checked in debug | compile error: no type holds both | compile error: no mixing at all |
| `u016 + s032` | `s032` | `i32`: it holds every `u16` | compile error |
| `u032 + s016` | `s032`, size before sign | compile error | compile error |
| smaller to larger | automatic | automatic, when no value is lost | `From`, or `as` |
| larger to smaller | `cast`, checked in debug | `@intCast` checked; `@truncate` drops bits on purpose | `as` drops bits silently; `try_from` checks |
| overflow, debug | abort | abort | abort |
| overflow, release | unchecked (open) | undefined in ReleaseFast; abort in ReleaseSafe | wraps: defined |
| wrapping on purpose | `@(.wrap)` | `+%` | `wrapping_add` |
| saturating | none | `+\|` | `saturating_add` |
| division | toward zero | signed needs `@divTrunc` or `@divFloor` | toward zero |
| divide by zero, compiler can see | compile error | compile error | compile error |
| divide by zero, release | unchecked | undefined in ReleaseFast | always aborts |
| integer to `bool` | non-zero is `true` | `@intFromBool` one way only | none: compare instead |
| literal `5` | signed integer | `comptime_int`: fits any type | inferred, `i32` if nothing says |

**Recommendations for Hen:**

1. **Mix signed and unsigned only when nothing can be lost** (Zig's rule).
   `u016 + s032` is `s032`, because every `u016` fits. `u032 + s032` and
   `u032 + s016` are compile errors, and need a `cast`. That removes the
   one debug check that catches a rule rather than a bug, and a surprise
   that only shows on large values.
2. **Say that release builds wrap** on overflow, as Rust does. C leaves
   signed overflow undefined, and compilers optimise on that, which turns
   small mistakes into baffling ones. Wrapping is what the hardware does,
   and the debug check still catches the mistake.
3. **Check division by zero in release too**, as Rust does. The check is
   one compare next to a division, which is far slower. Every other result
   of dividing by zero is worse.
4. **Keep `cast` checked, and let `@(.reduce) cast` drop bits on
   purpose.** That is Zig's `@intCast` and `@truncate`, with words Hen
   already has.
5. **Integers to `bool`:** allow them in a condition (`if count`), which C
   programmers will write, but not in an assignment (`bool b = 2;`). Both
   Zig and Rust refuse both; Hen can be friendlier where it is clear.
6. **Consider saturating arithmetic**, such as `@(.saturate)` next to
   `@(.wrap)`. Sensor and audio code uses it a lot.

The literal rule and rounding toward zero already match common practice.

### The command file

**Status:** Recommended: `hen @build.txt`

A file of options given with `@` is what GCC, Clang and MSVC call a
response file, so C programmers already know it. The manual shows one
option per line. Question 5 asks about comments in it.

### Text as numbers: `0c`

**Status:** Done, with questions

`0c"A"` gives `65`, a `d008` by default, and `0c(s008)"ABCD"` gives
`{65, 66, 67, 68}`. A last number the text does not fill is padded with
`0`. Question 7 asks about comparisons.

#### Byte order in 0c

**Status:** Decided: the first character goes in the **highest** byte, on
every platform. `0c(d016)"AB" == 0x4142`.

How others do it:

| Language | Text packed into a number | Byte order |
|----------|---------------------------|------------|
| C | `'AB'`, a multi-character constant | up to the compiler; GCC and Clang put the first character in the high byte |
| Zig | no literal; `std.mem.readInt(u16, "AB", .big)` | always written out: `.big`, `.little` or native |
| Rust | no literal; `u16::from_be_bytes(*b"AB")` | always written out: `from_be_bytes`, `from_le_bytes` or `from_ne_bytes` |

**Why this order:**

- **The same on every platform.** A literal that changes value with the
  machine is a portability bug waiting to happen. Zig and Rust refuse to
  guess, and C leaves it to the compiler, which is exactly the trap.
- **It reads the way it is written.** `"AB"` becomes `0x4142`: the hex
  digits are in the same order as the letters. That is also what GCC and
  Clang do for `'AB'`, so C programmers have seen it.
- **The other choice, memory order,** matches what a little-endian
  machine reads from a file. But then `0c(d032)"RIFF"` would be a
  different number on a big-endian chip.

**Decided:** `@(.LEnd) 0c(d032)"RIFF"` asks for little-endian order, and
`@(.BEnd)` writes the default out. The compiler predefines
`IS_ENDIAN_LITTLE` and `IS_ENDIAN_BIG`.

#### Byte order is for ordering bytes

**Decided:** `@(.LEnd)` and `@(.BEnd)` belong where bytes are being
**put in order**: on literals. Not on variables or struct members: a value
assigned to a variable has no known order, so an attribute there would
promise something the compiler cannot check. (This drops the earlier
recommendation for struct members.)

#### An integer as an array of bytes

**Status:** Recommended: **yes**. The manual does not show it yet.

**The question:** `@(.LEnd) [s008]({s032(50)});` treats an integer as an
array, in the order given.

```hen
@(.LEnd) [s008]({s032(50)});    # -- {50, 0, 0, 0}
@(.BEnd) [s008]({s032(50)});    # -- {0, 0, 0, 50}
```

**Why it is good:**

- **It is the number version of `0c`.** `0c` puts text into numbers in an
  order; this puts a number into bytes in an order. Same attribute, same
  meaning.
- **It is what the others have, as procedures.** Rust:
  `50i32.to_le_bytes()`. Zig: `std.mem.writeInt(i32, &buf, 50, .little)`.
  C has nothing built in; it is done with shifts or `memcpy`, and the
  `memcpy` version gives the platform's order without saying so.
- **The order is stated where it matters:** at the point where a number
  becomes bytes, for a file header or a packet.

**To settle:**

- **The other way round:** `@(.LEnd) [s032]({s008(50), 0, 0, 0})` packing
  bytes into an `s032`, so that bytes read from a file become a number.
  That is the case `asm.LEnd()` below covers for values that already sit
  in an integer.
- **Without an attribute:** is the default big endian, as for `0c`? It
  should be, so that the same code gives the same bytes everywhere.
- **Only literals, or any value?** Splitting a variable into bytes is just
  as well defined, since the order is stated by the attribute, not by the
  value. Allowing it costs nothing and saves the shifts.

#### asm.BEnd() and asm.LEnd()

**Status:** Proposed (your suggestion, for now)

The usual meaning, from C's `htobe32` / `le32toh` and Linux's
`cpu_to_le32`: **convert between this platform's order and the named
one**. On a machine that already uses that order it does nothing; on the
other kind it swaps the bytes. The same call works both ways.

```hen
u032 size = asm.LEnd(raw_size);    # -- raw_size came from a file stored little endian
u016 len = asm.BEnd(length);       # -- ready to send: network order is big endian
```

Being in `asm`, each one is a single instruction, or nothing at all.

### The enum match procedure is pure

**Status:** Recommended: check duplicates with it

Literals cannot appear twice in an enum. Now that the match procedure is
`@(.pure)`, the compiler can run it while compiling, on every pair of
values, and reject an enum with two equal values. Struct enums then get
the same "no value twice" rule as integer ones.

## Still to confirm

Recommendations from earlier rounds that the manual already follows.

### Compiler instructions end with a semicolon

**Status:** Recommended. Every instruction ends with `;`, except comments.
`# import if` spans lines, so the end of the line cannot be the rule.

### import label

**Status:** Open. Is `from` kept in
`# import label "foo" from "math.lib": ...`?

### Naming a procedure with as

**Status:** Recommended: keep `as`. `proc foo as () {}` follows the same
`as` rule as every other constant, leaves `proc handler = foo;` for a
procedure variable, and cannot be misread as a call the way `proc foo ();`
can.

### The pipe operator

**Status:** Open. Pipe with `|`, as now, or `|>` with parentheses on the
last call: `4 |> double |> add25 |> sum(7)`? Bitwise operations moved to
the `asm` module, so `|` is free, but C readers see it as *or*, and
`sum 7` is a call without parentheses.

### Coroutine state

**Status:** Open. What happens when two threads call the same global
coroutine? The simplest answer is the rule for any global variable, once
there is one.

### Error handling

**Status:** Recommended: keep `code` in `Error`. Errors passed up are cast
down to `Error`, and an empty one would say nothing at the top. C and
hardware speak in codes too.

### Casting between structs

**Status:** Recommended: drop the type-only matching step in `cast`, or put
it behind an attribute such as `@(.match="type")`. Matching `{sint count;}`
to `{sint x;}` by type alone is a surprise. Also: `.from` and `.type`
take strings; a type name and a word would let the compiler check them.

### which and when

**Status:** Recommended: `set` is a keyword, not `# set`. It works while the
program runs, like `return` and `yield`. Also: a value-giving `which` with
no `else` that cannot cover every value should be a compile error, not an
abort.

### Operators

**Status:** Recommended: symbols for the everyday bit operations (`&`,
`|`, `<<`, `>>`), with the `asm` module for the rest, and `%` for modulus.
Drivers set and test bits on almost every line.

### Naming the direct attribute

**Status:** Recommended: `.nocopy` in place of `.direct`. What changes is
that the string is not copied to the stack.

### Smaller recommendations

- **Templates:** placeholders with a default come last, so arguments
  always fill from the left.
- **`varg` and `Varg`:** `varg` exactly C's `va_list`; a high-level `Varg`
  with the count and the types.
- **Pointers that pass a reference:** only `Pointer<T>` shares one cell
  between copies; `^T` stays a plain address.
- **Invalid casts:** say which ones are compile errors and which abort
  while the program runs.
- **Not planned yet:** inline assembly and inline C.

**Before writing the compiler:** write the grammar down (EBNF or similar).
It shows the ambiguities that prose hides, such as `<` in templates and
where a `which` ends.

### What an abort does

**Status:** Partly settled. An abort does not run deferred calls and does
not clean up. What the default does, and who can replace it, is open.

| Approach | Used by | What happens |
|----------|---------|--------------|
| undefined behaviour | C, C++ | nothing is checked; anything can happen |
| abort | C's `assert`, Zig, Rust with `panic = "abort"` | stop at once, usually after a message |
| trap | Swift | one CPU instruction that faults; no message |
| unwind | Rust (default), C++ exceptions | walk back up the calls, running cleanup |
| halt or reboot | OS kernels | print, then halt, or restart |

**Recommendation:**

1. **The default prints and stops:** the cause, the message, and where
   (module, line).
2. **Only the program sets a handler,** in the module with `main`. A
   handler in a library is a compile error, as in Rust and Zig: a handler
   never returns, so two of them make no sense.
3. **The handler is marked and cannot return:**

   ```hen
   proc on_abort as @(.abort, .noreturn) (Abort a) {
       uart_write(a.message);
       reset_device();
   }
   ```

4. **`Abort` tells it what happened:** the cause (overflow, division by
   zero, index, resource, unhandled error), the message, and where.

## Proposals

### Allocators: the base allocator

**Status:** Proposed. What is settled is on the
[Allocators](allocator.md) page.

**The plan:** build out the base `Allocator` first, then design
`HeapAllocator` on top of it. Here is a proposal for the base.

#### 1. Handlers: the jobs

| Job | Required | Called when | Signature |
|-----|----------|-------------|-----------|
| `alloc` | yes | memory is asked for | `(u064 size, u064 align) ^void &Error` |
| `free` | yes | memory is given back | `(^void)` |
| `resize` | no | memory grows or shrinks | `(^void, u064 size) ^void &Error` |
| `get` | no | an element is read | `(^void, u064 index)`, returning the element |
| `set` | no | an element is written | `(^void, u064 index, value)` |

`Allocator` fixes the signatures, so the compiler can check that a handler
fits its job. Running out of memory is an `Error`, so `try` handles it.

**Make `get` and `set` optional, and cheap when absent.** If every read and
write goes through a procedure, every `a[i]` becomes a call, which is a
hidden cost on the hottest path in a program. Instead: without `get` and
`set`, an access is a plain memory access, and the compiler inserts only
the checks the events need (a bounds check for `overflow`). `get` and
`set` are for allocators that really must see every access: memory on
another device, a cache, a debugging allocator.

#### 2. Events: what can happen

| Event | Happens when | Sensible default |
|-------|--------------|------------------|
| `overflow` | an index past the end | abort |
| `underflow` | an index before the start | abort |
| `out_of_memory` | `alloc` fails | return the `Error` |
| `double_free` | memory is freed twice | abort |
| `use_after_free` | freed memory is used | abort |
| `leak` | the holder leaves scope without freeing | abort |
| `scope_exit` | the holder leaves scope | nothing |

`scope_exit` with `free` gives automatic freeing: a `StackAllocator` or an
arena can free on its own when the variable goes away.

#### 3. Actions: what can follow the event

| Action | Does |
|--------|------|
| a procedure call, `extend()` | runs it; the procedure can fix the problem |
| `abort` | aborts the program |
| `ignore` | carries on (an arena ignores `leak`: it frees everything at once) |
| `free` | frees the memory (useful on `scope_exit`) |

**A rule for fixing procedures:** after `extend()` returns, the access is
tried again, once. If it still does not fit, the program aborts. That way
an event cannot loop forever.

Each event gives its procedure a fixed set of values, so it knows what
happened: `overflow` passes the resource and the index, so `extend` knows
how far to grow.

**`# .event overflow # error;`** from the concept design: `# error` stops
*compilation*. If the intent is "a compile error when the compiler can see
the overflow", that is a good rule, and it could apply to every event
(as with dividing by a literal `0`). If the intent is a runtime error,
`abort` is the word.

#### 4. Using an allocator

Two ways, both proposed:

```hen
HeapAllocator heap = ();

^[? sint] a = heap.alloc<sint>(100);      # -- explicit: ask for memory

@(.allocator=heap) [? sint] list;         # -- attached: the variable belongs to heap
list[200] = 5;                            # -- overflow event: heap grows it
```

The attached form is the "automatic allocator support": the events apply
to every use of `list`. The explicit form is for passing memory around.

Either way, the resource remembers its allocator, so freeing it with a
different one is a compile error.

#### 5. Event checks in release builds

Overflow and division checks are debug only. Allocator events are
different: they are behaviour the programmer asked for (`extend()` must
run in release too). The recommendation: events the allocator defines
always run; defaults that only abort follow the debug rule.

#### 6. The three ready-made allocators, in outline

| Allocator | Handlers | Events |
|-----------|----------|--------|
| `HeapAllocator` | `alloc`, `free`, `resize` from the `memory` module | `overflow` abort, `out_of_memory` returns the `Error`, `leak` abort |
| `StackAllocator` | from a fixed block on the stack; freed in reverse order | `scope_exit` free, `out_of_memory` returns the `Error` |
| `HeapArenaAllocator` | `alloc` from big heap blocks; `free` does nothing | `leak` ignore; everything freed in `# .quit` |

The earlier ideas still apply: typed helpers (`heap.new<Book>()`), and
passing an allocator to library procedures rather than using a hidden
global one.

## Open questions

### Pointers and constants

1. **Answered.** `foo(p)`: with no automatic dereference, `p` is the pointer itself. Was: **Passing a pointer to a `^` parameter.** The manual writes
   `foo(ptrval(p))`, since `p` on its own means the value. Could `foo(p)`
   be allowed when the parameter is a pointer? That is shorter, but makes
   `p` mean different things in different places.
2. **Answered.** `ptrof(<var>)` is always the address of the variable, so `ptrof(p)` is a `^^sint`. Was: **`ptrof` on a pointer.** Is `ptrof(p)` the address of the pointer
   variable itself, a `^^sint`? That keeps `ptrof` meaning "the address of
   this variable" everywhere. Recommended: yes.
3. **`as` while the program runs.** `^sint f as alloc();` takes its value
   at runtime. Is `sint n as read_sensor();` allowed the same way?
4. **`.reduce` or `.lossy`?** See [A better name](#a-better-name-than-reduce).

### Compiler and literals

5. **The command file.** `hen @build.txt`, one option per line, as
   proposed? Can it hold comments (`# --`)?
6. **Answered.** The first character goes in the highest byte, the way the number is written, on every platform: `0c(d016)"AB" == 0x4142`. See [Text as numbers](#text-as-numbers-0c). Was: **Byte order in `0c`.** In `0c(d016)"AB"`, is `"A"` the low byte (as
   the text sits in memory on most machines) or the high byte?
7. **Comparing with `0c`.** `0c"A" == 65` compares a `d008` with a number.
   Can `data` be compared with numbers anywhere, or only through `0c`?
8. **Feature names.** A feature is requested as `USE_R080_TYPE` and tested
   as `HAS_R064_TYPE`. Is the `USE_` / `HAS_` pairing the rule for every
   feature?
9. **`bool` default.** The example configuration lists `sint`, `uint`,
   `real` and `data`. What does `bool` map to by default?
10. **Numbers in `\c[ ]`.** Is each number in `\c[0xffeedd]` a code point,
    or raw UTF-8 bytes?
11. **What `offset` gives.** On a pointer, a moved pointer. On an array,
    `offset(s, 1)` gives the element. Is it the element, or its address?
    And on a struct, is it a member's byte offset, like C's `offsetof`?
12. **`# import code`.** An earlier design listed `code` among the import
    features. What does it do?
13. **`# import data "Hello World";`** How is the embedded string reached
    afterwards? The example gives it no name.

### Arrays

14. **Answered.** Yes: only the matching indexes are overwritten; the rest keep their values. The runtime part is now question 53. Was: **Copying into a longer array.** After `a = b;` with `a` longer, do
    the elements past the copy keep their values? And when a length is
    only known while the program runs, is a short copy an abort?
15. **Answered.** `[_ data]`. In the concept designs, "data" means an array of `data` (usually `d008`). Was: **The copy example.** The concept design wrote
    `[_ sint] b = "hello";`. The manual writes `[_ data] b`, since a
    string is `data`. Confirm.
16. **A unit into a longer array.** `x = 44;` is shown for a one-element
    array. Is it an error for `[10 sint]`, or does it set every element?
17. **`Array` back to `[sint]`.** A static array converts to `Array`
    automatically. Does an `Array` convert back automatically, and what is
    checked?
18. **An element of an array of arrays.** `y[2][5]`?
19. **`ptrof` on a string at module level.** Inside a procedure the
    temporary is on the stack. At the top of a module, is it in storage?

### Control flow and loops

20. **Scope of an `if` block.** A block has its own scope and can shadow
    outer variables. Should shadowing be allowed at all? Many safe
    languages warn on it.
21. **`else then`.** Is `then` required after `else` in the single
    statement form, or optional?
22. **`..=` with a custom step.** When the step skips over the end, does
    the range stop below it, or at the first value past it? The simplest
    rule: `..` and `..=` never go past the end.
23. **The variable's type in a `for`.** `for s -> b008 i` goes over a
    `[data]` with a `b008`. Must the sizes match? Is `i` a copy, or does
    writing to it change the array?
24. **A `for` variable afterwards.** After `for n..m -> c`, does `c` hold
    the last value, or one past it?
25. **`# run if` with a block.** Does `# run if ... { ... }` exist, with
    `else`?
26. **A missing `;` before `}`.** Can the last statement in braces leave it
    out?

### Procedures

27. **Constants in seal and pure procedures.** Can they read a module-level
    constant such as `var MAX as 100;`? The natural answer is yes.
28. **Coroutine parameters.** Are they read on the first call only, or on
    every call?
29. **Seal coroutines.** Can a coroutine be `@(.seal)`?
30. **Global coroutines and threads.** See
    [Coroutine state](#coroutine-state).
31. **`try other()` on a value.** For a call that returns a `sint`, must
    the procedure after `try` return a `sint` too?
32. **An empty procedure pointer.** What happens when `proc x;` is called
    before it is given a procedure: a compile error where the compiler can
    tell, an abort otherwise?
33. **Reading a `varg`.** `cast<sint>(offset(v, 0))`: `offset` gives a
    pointer, so does the cast read the value, or convert the address?
34. **Overflow in release builds.** Wrap, as recommended in
    [Number rules](#number-rules-how-zig-and-rust-compare)?
35. **The abort handler.** Only in the module with `main`, as recommended
    in [What an abort does](#what-an-abort-does)?

### Types

36. **Clashing inherited members.** When two inherited structs have a
    member with the same name, is that an error?
37. **The base type shortcut with unions and templates.**
    `type U as SomeUnion { }` or `type B as Box<sint> { }`?
38. **Too few values for a struct.** Do the members not given become
    zero, as with arrays?
39. **Types in destructuring.** Can the type be left out:
    `var { x; y } = foo();`?
40. **What the enum match procedure is for.** Is it used to compare a
    value against the enum's values in `which` and `when`? And does
    `string.compare` give `true` for equal?

### Resources and safety

41. **A resource never freed.** A compile error when the compiler can see
    it, and an abort otherwise? And when: as the holder leaves its scope?
42. **The `.track` settings.** What else can be tracked, besides
    `req_free` and `proc_free`?
43. **Writing through a guarded `Pointer`.** When a `Pointer` wraps a
    read-only pointer and the program writes through it, is that an
    `Error`, or an abort?

### Automations and allocators

44. **Public and private members with the same name.** Is a public `r` its
    own value, or a way to reach a private `c.r`?
45. **Procedure automations and kinds.** Can the procedures behind one
    name be of different kinds, one `@(.pure)` and one regular?
46. **An automation without a variable.** Can one be made and passed
    straight to a procedure, `paint_with((0.5));`? If so, when does its
    `# .quit` run?
47. **Values for the inherited `# .init`.** How are they given? C++ writes
    `Brush() : Coloring(0.5) {}`.
48. **`Foo foo;` without assignment.** A compile error, or the same as
    `Foo foo = ();`?
49. **`# .event overflow # error;`** A compile error when the compiler can
    see the overflow, or an abort while the program runs?
50. **`get` and `set`.** Optional, with plain access when absent, as
    proposed?
51. **Attaching a variable to an allocator.** `@(.allocator=heap)`, or
    another spelling?
52. **Allocator events in release builds.** Always run, as proposed?

### Added after the cleanup

53. **A short copy found while the program runs.** When an array's length
    is only known at runtime, is copying it into a shorter array an abort?
54. **Answered.** Automatic dereference is opt-in, and the number of `^`
    after the name sets the levels: `^^sint pp^` means `p`, `pp^^` means
    `x`. Was: **How far `^^` dereferences.**
55. **Answered.** Yes, by the answer to question 2. Was: **`ptrof(p)` for `^^`.** The new pointer-to-pointer example writes
    `^^sint pp = ptrof(p);`, which needs question 2 answered yes.
56. **Answered.** No: an attribute on a variable or member cannot know the order of the value assigned. Byte order attributes go on literals. Was: **Byte order on struct members.** `@(.LEnd) u032 size;` and
    `@(.BEnd) u016 length;` in a struct, with the compiler swapping on read
    and write, as recommended in
    [Byte order on integer literals](#text-as-numbers-0c)?
57. **Struct members through a pointer.** `pb^.name`, or may `pb.name`
    follow one level by itself, as in Go and Zig? Declaring
    `^Book pb^` already gives `pb.name`.
58. **Indexing through a pointer to an array.** `pa^[2]`, or `pa[2]` as
    in C?
59. **Automatic dereference on a struct member.** A member declared
    `^sint count^;` cannot be pointed elsewhere, so when is it given its
    address: only when the struct is created?
