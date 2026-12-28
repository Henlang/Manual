# Attributes

Attributes attach extra information to a declaration or an expression.
They are written as `@( ... )` in front of it, and each name starts with a
dot.

```hen
@(.volatile, .register) s032 x;
```

Names are **case sensitive**: `.LEnd` and `.lend` are different names.

In an expression, an attribute is on what stands right next to it. `( )`
groups more:

```hen
if @(.wrpv)(now - before) >= 500 { ... }    # -- on now - before, not on the test
```

Some attributes take a value:

```hen
for @(.step=2) 1..10 {
}
```

`.step` and `.iter` are for ranges, and cover the whole range.

Most are booleans. Writing the name alone sets it to `true`, so these are
the same:

```hen
^[data] py = @(.direct=true) ptrof("Hello World!");
^[data] py = @(.direct) ptrof("Hello World!");
```

The same shortcut works anywhere a struct member is a boolean.

## Known attributes

Each attribute is explained on the page for its topic. Each belongs to a
specific thing: one that Hen does not know, or on something it is not for, is
a compile error. Only inside [`.C(...)`](#c-markers) may a name be unknown.

### Variables and memory

| Attribute | Value | Meaning |
|-----------|-------|---------|
| `.volatile` | boolean | The value can change outside the program's control; every read and write really happens. On a type it counts wherever the type is used, through a pointer too: `^@(.volatile) u032`, `type Reg as @(.volatile) u032`. A pointer to volatile data becomes an ordinary one only by a [cast](cast.md). |
| `.register` | boolean | Ask for the variable to be kept in a CPU register. |
| `.ro` | boolean | On a pointer: the data it points to is [read-only](pointer.md#constant-pointers-and-read-only-data). |
| `.bin`, `.stack`, `.heap` | boolean | On a pointer: [where it points](pointer.md#where-a-pointer-points); several together mean any of them. |
| `.direct` | boolean | On `ptrof` of a literal: point [straight into the binary](pointer.md#pointing-into-the-binary). |
| `.nullterm` | boolean | On data, or a pointer to it: it [ends in a `0`](foreign.md#marking-a-terminated-string-nullterm), as C strings do. Filled in for `"text\0"` and `"text" 0`. |
| `.wrpv` | boolean | Wrap a value: on an integer expression, `@(.wrpv)(m + n)`, or a change, `@(.wrpv) n++`, [wrap on overflow](operator.md#integer-overflow), in every build. |
| `.ud0` | boolean | On an expression, `@(.ud0)(m / n)`: anything [undefined](operator.md#division), such as dividing by zero, is `0`, in every build. |
| `.wrpi` | boolean | Wrap an index: on an [array index](array.md#reading-elements) or [`ptr_offset`](pointer.md#pointer-arithmetic), count round the length instead of aborting. |

### Resources

| Attribute | Value | Meaning |
|-----------|-------|---------|
| `.rel_proc` | procedure | The procedure that [releases](resources.md#every-resource-must-be-released) the resource: on the resource type, or on the variable beside `.auto_rel`. |
| `.auto_rel` | boolean | Release the resource at the end of its scope, with its `.rel_proc`. |
| `.rsrc` | `.share_rw` or `.share_ro` | The long form of the [shares](resources.md#sharing) below: `@(.rsrc(.share_rw)) %T x`. |
| `.share_rw` | boolean | A [share](resources.md#sharing) that can read, write and replace the resource. Required on a parameter; optional on a local. Short for `.rsrc(.share_rw)`. |
| `.share_ro` | boolean | A [share](resources.md#sharing) that can only read. Required on a parameter; optional on a local. Short for `.rsrc(.share_ro)`. |
| `.share_rw_thread`, `.share_ro_thread` | boolean | A share handed to a [thread](procedure.md#threads). |
| `.snap` | boolean | On a copy made through a share: the old value is [wanted on purpose](resources.md#shares-are-aliases), even if an alias changes it. |

### Interrupts

| Attribute | Value | Meaning |
|-----------|-------|---------|
| `.interrupt` | boolean | On a procedure: it [handles an interrupt](memory_safety.md#interrupts). It has no parameters, gives nothing back, and is not called. |
| `.atomic` | boolean | On an integer, bool, enum or data type: read, written and changed (`x++`, `x += 2`) [in one step](memory_safety.md#atomic-types). |

### Casting

| Attribute | Value | Meaning |
|-----------|-------|---------|
| `.reduce` | boolean | Information is [lost on purpose](memory_safety.md#losing-information). |
| `.map` | boolean | [Map members](cast.md#between-structs-that-are-not-related-map) between unrelated structs. |
| `.bits` | boolean | [Keep the bits](cast.md#keeping-the-bits-bits), change the type. |
| `.trust` | boolean | [State what unknown memory is](cast.md#memory-the-compiler-knows-nothing-about-trust). |
| `.interm` | type | The type to pass through on the way. |

### Procedures

| Attribute | Value | Meaning |
|-----------|-------|---------|
| `.seal` | boolean | No global variables unless passed in. See [Seal procedures](procedure.md#seal-procedures). |
| `.pure` | boolean | A mathematically pure function. See [Pure procedures](procedure.md#pure-procedures). |
| `.thread` | boolean | Marks the procedure run inside a thread (the thread's entry point, like Java's `Runnable`); is its own seal and can reach only its parameters and `@(.atomic)` globals. See [Threads](procedure.md#threads). |
| `.noreturn` | boolean | It [never returns](procedure.md#procedures-that-never-return), and the compiler checks. |
| `.abort` | boolean | The program's own [abort handler](error_handling.md#aborts): what runs when a check fails. |
| `.callconv` | proc | Calling convention of a procedure or procedure type, called with the convention: `.callconv("hen")` (default) or `.callconv("C")`. See [Calling conventions](procedure.md#calling-conventions). |

### Types and layout

| Attribute | Value | Meaning |
|-----------|-------|---------|
| `.pack` | boolean | On a struct: [no padding](struct.md#packing-and-alignment) between members. |
| `.align` | number | On a struct: the boundary it starts on, in bytes. On a pointer: the alignment of what it points at, filled in for a [packed member](pointer.md#past-the-end-and-misaligned); never removed. |
| `.untag` | boolean | On a union: [no hidden tag](union.md#tagged-by-default). |
| `.distinct` | boolean | On `type`: a [new type](variable.md#distinct-types), not only a new name. |
| `.LEnd` | boolean | On `0c`: [little-endian](literal.md#text-as-numbers-0c) order. |
| `.BEnd` | boolean | On `0c`: big-endian order, the default. |

### Ranges and loops

| Attribute | Value | Meaning |
|-----------|-------|---------|
| `.step` | number | The fixed [step](loop.md#changing-the-step) of a range. |
| `.iter` | code string | A procedure that gives a range's next value. |
| `.atleast_once` | boolean | On a `loop`: [run once](loop.md#running-at-least-once) before the first test. |
| `.limit` | integer | On a `# run` `loop`: the most times it may [go round](compile_time.md#generating-code-code) while compiling. |

### Strings

| Attribute | Value | Meaning |
|-----------|-------|---------|
| `.strof` | boolean | The string came from [`strof`](compile_time.md#strof). Given only by `strof`; writing it is a compile error. |

### Template placeholders

| Attribute | Value | Meaning |
|-----------|-------|---------|
| `.base` | boolean | The placeholder accepts [base types](template.md#kinds-of-types) only: no pointers, arrays or resources. |
| `.array` | boolean | Arrays only. |
| `.arrptr` | boolean | Pointers to arrays only. |
| `.res` | boolean | Resources only. |
| `.resptr` | boolean | Resource pointers only. |
| `.ptr` | boolean | Pointers only. |
| `.sint` | boolean | Signed integers only. |
| `.uint` | boolean | Unsigned integers only. |
| `.real` | boolean | Reals only. |
| `.num` | boolean | Any number: `.sint`, `.uint` and `.real`. |
| `.bool` | boolean | Booleans only. |
| `.data` | boolean | Data types only. |
| `.not(...)` | kinds | Takes the kinds inside away: `.not(.res)` is any type that is not a resource; `.num, .not(.sint)` a number that is not signed. Only on a template placeholder and in `is @(...) type`; anywhere else it is a compile error. |
| `.container` | boolean | Structs, unions and arrays. |
| `.struct` | boolean | Structs only. |
| `.union` | boolean | Unions only. |
| `.enum` | boolean | Enums only. |
| `.macro_obj` | boolean | Objects only: `# macro object` types. |
| `.proc` | boolean, code string | Procedure values or non-pointer procedure types; with a code string, procedures of that signature. |
| `.procptr` | boolean, code string | Procedure pointers only; with a code string, procedure pointers of that signature. |
| `.cdstr` | boolean | [Code strings](literal.md#code-strings): the placeholder takes code. |
| `.raw` | boolean | Only types explicitly written `Raw<T>`. |

### C markers

`.C(...)` holds what C says of a declaration that has no meaning in Hen:
markers, kept so a binding reads as its C header does, and shown by
editors. [heni](heni.md#c-attributes) writes them from C's attributes.
The known markers' shapes are checked. Any other name is kept as it is
written; text that is not a name goes in `.custom`.

```hen
@(.C(.inline, .nodiscard)) proc area as (sint w, sint h) sint { return w * h; }
# import label "SDL_malloc": proc SDL_malloc as @(.callconv("C"), .C(.malloc)) (u064 size) Raw<^void>;
```

| Marker | C |
|--------|---|
| `.inline` | `inline`, `__inline__`, `__forceinline`, `always_inline` |
| `.nodiscard` | `[[nodiscard]]`, `warn_unused_result` |
| `.deprecated`, `.deprecated("why")` | `[[deprecated]]`, `deprecated` |
| `.malloc` | `malloc` |
| `.alloc_size(n)`, `.alloc_size(n, m)` | `alloc_size` |
| `.format("printf", i, j)` | `format(printf, i, j)`: parameter `i` is the format, its values start at `j` (0 for a `va_list`) |
| `.dllimport`, `.dllexport` | `__declspec(dllimport)`, `__declspec(dllexport)` |
| `.custom("text")` | anything else, as C writes it |

`noreturn` is Hen's own [`.noreturn`](#procedures), and a calling
convention [`.callconv`](#procedures). A known marker with values of the
wrong kind is a compile error.

## Context

A **context**, written `!( ... )` after a parameter or a return type (or after the module of an import), says
something about the value that is not part of its type: where it comes
from, or what to check as it arrives.

```hen
proc first as (^[? sint] items) ^sint !(.from=items) { ... }
# import label "malloc": proc c_alloc as @(.callconv("C")) (u064 n) Raw<^void> !(.nullcheck);
```

| Context | Value | Meaning |
|---------|-------|---------|
| `.from` | parameter names, or `_` | The result [depends on](resources.md#what-a-result-depends-on) these parameters; `_` for none. Filled in from the body when the compiler can tell; written when it cannot, and for a foreign procedure. |
| `.nullcheck` | boolean | The result is [checked for null](pointer.md#null) as it comes back. |
| `.mem_alias` | parameter name | On an `rw` share: it may be the same memory as the share in this parameter. See [Shares are aliases](resources.md#shares-are-aliases). |
| `.require` | code string | A condition checked at each call: on a parameter, what the caller must give; on the result, what the procedure gives back. See [Requirements](#requirements-require). |
| `.unprefix` | string, list of strings, or `.level(N, string or list)` | On `# import module`: the labels are reached without these prefixes, `sdl.Init` for `SDL_Init`. The prefixes go down the chain to submodules; `.level(N, ...)` limits them to depths 1..N. See [Unprefixing names](module.md#unprefixing-names). |
| `.make` | `.opaque` | On a type in `# export`: the module's users know it [only through a pointer](module.md#modules-inside-modules). |
| `.dissolve` | boolean, depth N, or `.level(N)` | On `# import module`: flatten submodules into the imported module; bare dissolves every level, `N` the first N submodule layers. Runs after `.unprefix`. See [Dissolving submodules](module.md#dissolving-submodules). |

An attribute is about **what the value is**, so it is the same on a local
and on a parameter: `.ro`, `.share_rw`, `.rel_proc`. A context is about **how
a call relates its values**, so it exists only in a signature: `.from`,
`.nullcheck`, `.mem_alias`, `.require`. The exceptions are `.unprefix`
and `.dissolve`, contexts of an import: they say how this file names the
module's labels and whether submodules are flattened.

### Requirements: .require

`.require` states a condition, as a [code string](literal.md#code-strings).
On a parameter, it is what the caller must give. On the result, it is
what the procedure promises back, and `$0` is the result:

```hen
proc average as (^[? sint] values, u064 len !(.require=`len > 0`)) sint { ... }
proc root as (sint n !(.require=`n >= 0`)) sint !(.require=`$0 >= 0`) { ... }

average(ptrof(list), 0);    # -- compile error: len > 0 does not hold
average(ptrof(list), n);    # -- checked while running: aborts if n is 0
```

It is checked like an [`assert`](testing.md#assert): on a parameter at
each call, on the result at each `return`. A compile error when the
compiler can prove it fails, a check while running when it cannot tell,
and nothing at all when it can prove it holds. Both are in the
signature, so the caller sees what is required on each side.

## What the compiler fills in

Hen lets code be short. What the compiler can work out, it fills in: the
kind of memory a pointer points into, `.ro` on a pointer into read-only
memory, `.align` on a pointer to a packed member, `.share_rw` or `.share_ro` on a local. `typeof` shows the full type,
with everything filled in:

```hen
^[data] py = @(.direct) ptrof("Hello");
typeof(py);       # -- @(.ro) ^[5 data]: read-only and the length, filled in
```

The same goes for a procedure's signature. What a result depends on,
[`!(.from)`](resources.md#what-a-result-depends-on), is filled in from the
body:

```hen
proc first as (^[4 sint] a) ^sint { return ptrof(a^[0]); }

typeof(first);    # -- proc (^[4 sint] a) ^sint !(.from=a)
```

Anything filled in may also be written. Then the compiler checks it
against what it found, and a mismatch is a compile error. Where the
compiler cannot tell, as when a result may or may not come from a
parameter, it is a compile error until it is written.

`.share_rw` and `.share_ro` on a parameter are never filled in: the
caller must see what it shares.
