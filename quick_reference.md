# Quick Reference

Hen at a glance: one short example per feature. Follow the links for the
details.

:::{note}
This page is a snapshot of the design. Hen is still changing, so the full
pages are the ones to trust when the two differ.
:::

## Comments

```hen
# -- a line comment
# -- [[
    a multiline comment
# -- ]]
# -- ! documents the item that follows
```

[Comments](comment.md)

## Variables and constants

```hen
s032 x;              # -- zero by default
s032 y = 10;
s032 z = void {};    # -- left unset: it must be written before it is read
var a = y;           # -- type inferred: s032
sint MAX as 100;     # -- as: a constant, known while compiling
sint N as # run size();             # -- a procedure, run while compiling
type byte as u008;   # -- a type name
@(.distinct) type Meters as r064;   # -- a new type: no mixing with r064
```

`=` binds a value that can change. `as` binds one for good.
[Variables and Constants](variable.md)

## Types

| Type | Meaning |
|------|---------|
| `s032`, `u008`, `s128`, `u128` | signed and unsigned integers, by bit width |
| `b001` | boolean |
| `r064` | real number (only `r032` and `r064`) |
| `d128` | raw data |
| `sint`, `uint`, `real`, `bool`, `data` | platform defaults, such as `sint` = `s032` |
| `void` | no type and no size |
| `Error` | an error |
| `uptr`, `%uptr` | an integer as big as a pointer; `%uptr` still owns the memory |
| `Varg` | any number of arguments, with their count and types |
| `Raw<Varg>` | C's `...` in a C declaration; the values without a count |

Widths are 1 to 7 bits (sub-byte), or 8, 16, 32, 64 and 128 for integers
(and `d128` for data); widths such as `u030` are not types, there is no
`b128`, and reals have no sub-byte or 128-bit forms.

```hen
type Pos as struct { sint x, y; };
Pos p = {5};                  # -- too few values: y is 0
type Mode as enum { READ, WRITE };    # -- enum sint by default

type Value as union { sint i; real r; };    # -- tagged by default (a hidden u016 tag)
typeof(v) is Value.sint;      # -- which member it holds, read from the tag
typeof(v) is Value.void;      # -- nothing set yet
v = 1.5;                      # -- its type picks the member: a real
v = void {};                  # -- holds nothing
@(.untag) union { s032 a; s064 b; };        # -- untagged: no resources

@(.untag) union { u032 word; [4 u008] bytes; } bits;
[4 u008] parts = @(.trust) cast(bits);      # -- untagged: read a member on your word

type Bits as struct { u032 { u003 b; u005 c; }; };    # -- bit-field block: 32-bit unit
type Wide as struct { u032 { type(u016 u008) i; u008 m; }; };    # -- 24 bits and 8
Bits bits;
bits.b = 1;                          # -- fields are reached directly
```

No two members of a union share a type; `@(.distinct)` on one makes it its own. A union auto-casts to any member's
type (member name optional); a tagged union checks the tag and aborts on a
wrong member, while `@(.untag)` still needs `@(.trust) cast`. A tagged
union may hold a resource. `@(.untag)`, or `Raw<union> { ... }`, is the C
layout.

[Primitive Types](primitive_types.md) ·
[Structs](struct.md) ·
[Platforms](platform.md)

## Literals

```hen
1_000_000    0xff    0b1010    0o17    0u00A9    # -- integers
5.0    5.    5e10                               # -- reals
true    false                                   # -- booleans (keywords)
0c"A"                                           # -- text as numbers
"\c[65]\c[0x42]\c[0u43]"                         # -- characters by number
"line\nnext\t\"quoted\"\\"                      # -- escapes: \", \\, \n, \r, \t, \0
"text"    \r"raw: no escapes"    \f"x is {x}"   # -- strings
"""block
string"""
```

[Literals](literal.md)

## Control flow

```hen
if x == 5 {
    y = 1;
} else if x == 6 {
    y = 2;
} else {
    y = 3;
}

if c == 3 then b *= 4;    # -- single statement form

label z::if ready {
    sint w;
    if ready { sint w = z.w; }    # -- a name is declared again only under a labelled scope
}

which x
when 0 then foo();
when 1, 2 then bar();
else then;

which typeof(v)                        # -- over a tagged union: every member,
when is Value.sint then foo();         # -- Value.void included, or an else
when is Value.real then bar();
when is Value.void then;
;
```

A name cannot be declared again where it is already visible, as in Zig.
[Control Flow](control_flow.md)

## Loops and ranges

```hen
for 1..10 -> sint i { }                  # -- 1 to 10, inclusive
for 0..<countof(a) -> sint i { }         # -- the indexes of a
for @(.step=2) 0..20 { }                 # -- 0, 2, 4 ... 20

loop x < 20 { x++; }
@(.atleast_once) loop x < 20 { x++; }    # -- C's do-while
loop .init `sint i;` .cond `i < 20` .next `i++;` { }
loop { }                                 # -- forever
```

A variable declared after `->` is gone when the loop ends. Its type must
be the element's; cast inside to read it as another.

[Loops and Ranges](loop.md)

## Procedures

```hen
proc sum as (sint a, sint b) sint {
    return a + b;
}

proc zero as () sint then return 0;           # -- single statement
proc twice as (sint) sint { $0 = $1 * 2; }    # -- $1 first parameter, $0 return

sint x = # run sum(3, 4);    # -- at the top of a module: run while compiling
```

| Kind | Written as | Rule |
|------|------------|------|
| regular | `() {}` | no limits |
| seal | `@(.seal) () {}` | no globals, not even constants, unless passed in |
| pure | `@(.pure) (sint) sint {}` | no global state; same input, same output |
| coroutine | `coroutine () {}` | keeps its place between calls with `yield`; parameters come in fresh on every call |
| thread | `@(.thread) () {}` | run on a thread; everything it touches keeps to [the one rule](threads.md#the-one-rule) |

```hen
proc<(sint) bool> check = is_even;      # -- a procedure pointer
proc sum_pair as @(.callconv("C")) (Pair p) s032;    # -- C calling convention
type AddFn as @(.callconv("C")) proc<(s032, s032) s032>;
proc show as (Varg v) { v.count; }      # -- any number of arguments, inspected in Hen
# import label "printf": proc printf as @(.callconv("C")) (Raw<Varg>) s032;    # -- C's ... in a declaration

proc root as (sint n !(.require=`n >= 0`)) sint !(.require=`$0 >= 0`) { ... }

main {
    sint y = 4 | double | add25 | sum 7;    # -- piping pure procedures
    sint z = x | clamp lo, hi | scale 0.5, $;    # -- commas; $ moves the value

    sint q = divide(5, 0) try 0;            # -- a value instead of the error
    save(path) try;                         # -- ignore it: only when nothing is returned
}
```

A `proc` variable must be given a procedure before it is called: a
compile error otherwise.

[Procedures](procedure.md) · [Error Handling](error_handling.md)

## Attributes

```hen
proc first as (^[4 sint] a) ^sint { ... }    # -- typeof: ... ^sint !(.from=a)

main {
    @(.volatile) u008 status;
    @(.auto_rel) %sint port = sopen();    # -- released at the end of the scope
}
```

Attributes, `@( )`, go in front of a declaration or expression and say
what a value is. A boolean attribute alone, like `.volatile`, means
`.volatile=true`. A context, `!( )`, goes after a parameter or return type
and says how a call relates its values: `.from`, `.nullcheck`,
`.kept_by`, `.mem_alias`, `.require`, `.sizeof`. The compiler fills in what it can; `typeof` shows it all.
`!(.from)` is filled in from the body; where the compiler cannot tell, it
is written: `!(.from=a)`, `!(.from={a, b})`, or `!(.from=_)` for none.
[Attributes](attribute.md)

## Static arrays

```hen
[10 sint] a;                 # -- ten sint, all 0
[10 sint] b = {1, 2, 3};     # -- the rest are 0
[sint] c = {1, 2, 3};        # -- size counted: 3
[10 sint] d = {.[4]=5};      # -- set one element
sint e = @(.wrpi) a[-1];     # -- wraps: the last element
a = 44;                      # -- every element is 44
[10 [20 data]] y;  y[2][5] = 0c"A";      # -- arrays of arrays
[4 sint] f = @(.trust) cast(some);       # -- from a [? sint]: your word for the length
```

In memory, the count and then the elements: `sizeof(a)` is 48 on a 64-bit
target. `Raw<[10 sint]>` is only the elements, as in C. An index outside the array is a
compile error, or an abort when known only while running.

```hen
[n sint] a;                       # -- n known only while running: on the stack, at most 64 KB
[n !(.max=1024) sint] b;          # -- at most 1024 elements; more aborts
```

[Static Arrays](array.md)

## Pointers

```hen
sint x = 1;
^sint px = ptrof(x);    # -- px is the pointer
px^ = 5;                # -- px^ is the value: x is now 5

^sint py^ = ptrof(x);   # -- dereferences automatically
py = 6;                 # -- x is now 6
```

`^[? sint]` is an unknown length, `^void` is unknown memory, and
`@(.trust) cast` tells the compiler what memory is. `^Anything` holds
any pointer with its type; the cast back is checked, and aborts if wrong.
`ptr_offset(p, 1)` moves a pointer by one element; past the end, or
misaligned, is an error. Nothing removes `.ro`. A pointer to a member of a
`.pack` struct gets `.align` filled in, and is read safely.

```hen
^sint n;
n^ = 1;                          # -- compile error: 0 is null
^void m = c_alloc(64);           # -- from C: may be null
if m == 0 { ptr_isnull(m); return; }
ptr_notnull(m);                  # -- your word: now it can be dereferenced
```

A procedure declared with `!(.nullcheck)` checks its result instead. One
mark per path; assigning the pointer again drops it, a copy carries it,
a member can be marked, and a mark against what the compiler knows is a
compile error.
[Pointers](pointer.md)

## Resources and ownership

```hen
proc sopen as () @(.rel_proc=sclose) %sint {    # -- gives a resource
    return rsrc_acquire(os_open());
}

proc sclose as (%sint h) {                      # -- takes it: moved in
    os_close(rsrc_release(h));                  # -- the OS gets the plain number
}

proc show as (@(.share_ro) %sint h) {}          # -- reads it
proc fill as (@(.share_rw) %sint h) {}          # -- may change it

main {
    %sint a = sopen();
    %sint b = a;                       # -- moved: a is dead
    show(rsrc_share_ro(b));            # -- shared to read
    fill(rsrc_share_rw(b));            # -- shared to change
    sclose(b);                         # -- released, exactly once

    @(.auto_rel) %sint c = sopen();    # -- sclose runs at the end of the scope
    %^void block = alloc(64);          # -- heap memory is a resource too
    %uptr bits = cast(block);          # -- still owned: cast back before release
    n = @(.snap) s1^.len;              # -- a copy kept on purpose, even if an alias changes it
}
```

`%` marks a resource. Assigning and passing move it; every resource must
be released, passed on or `rsrc_leak`ed. Others use it through shares:
`rw` to read and write, `ro` to read. A share is never a copy: it is
passed as a pointer that leads to the owner, so changes land in the
owner, a struct or a `%sint` alike. In one thread any number of shares
can exist at once; they are aliases, and a copy that an alias may have
made stale is a compile error unless it is `@(.snap)`. A share can share
again: `rw` makes `rw` or `ro`, `ro` makes `ro`. While shared, the owner
is one more alias; moving or releasing it ends every share. A share never reaches above its owner, in
scope or in ownership: it goes down the scopes, into data below the
owner, and back up through `!(.from)` only as far as the owner's scope.
A child can hold a share of the parent that owns it; things side by side
hold shares made from their common owner. A share to a place filled
again reaches the new item: the program's logic, never a memory error.
To let go of a stored share, set it to `0`. `ptrof` and `ptr_offset` give a
share of the same kind. Changing the shape of what a `for` walks over is
a compile error.
What the compiler cannot prove, such as a move on one path, or an index
known only while running, is kept in a hidden cell and checked while
running; a broken rule aborts. `.auto_rel` takes only a release that
cannot fail; on a container, it releases each member with its own
`.rel_proc`. A container with a resource member is an implicit resource,
`(%)Conn`, followed member by member. Two resources swap with
`{a, b} = {b, a};`.

A foreign signature is
in C's layout: a share given to a plain parameter passes the plain
number. For a foreign procedure that may or may not release, share with
`rsrc_share_rw_releasable(x)`, then call `rsrc_release(x)` or
`rsrc_acquire(x)` on every path.
[Resources and Ownership](resources.md)

## High-level types and Raw

| Written | C layout |
|---------|----------|
| `^sint` | `Raw<^sint>` |
| `%sint` | `Raw<%sint>` |
| `[10 sint]` | `Raw<[10 sint]>` |
| `Hold`, a struct | `Raw<Hold>`, or declared `Raw<struct> { ... }` |

```hen
proc bar as () Raw<%^void> { return Raw(foo()); }    # -- exported: C layout, still tracked
```

Pointers, resources and arrays are high-level by default: a hidden cell
just before the value keeps its state, its kind of memory or its count.
`sizeof` counts it; the compiler leaves it out of locals. A hidden return context lets the caller
hold what a procedure returns. `Raw<T>` has no cell: still tracked, but
what cannot be proved is a compile error. Exported signatures and fixed
layouts are written with `Raw`, and so are foreign signatures.

```hen
# interrupt off begin;                 # -- a handler cannot run in between
presses = 0;
# interrupt off end;
@(.atomic) u032 ticks;                 # -- integer, bool, enum or data
ticks++;                               # -- one step
u032 old = asm.swap(ticks, 0);         # -- one step: what was there
bool did = asm.swap_if(ticks, 0, 1);   # -- one step: 1 only if it was 0
```

A module variable shared with an `@(.interrupt)` procedure is touched only
with interrupts off, or is `@(.atomic)`. Data two threads can reach is
read-only, `@(.atomic)`, guarded (`@(.guard=m)`) or lent until the join: [Threads and Locks](threads.md).
[High-Level Types](high_level_types.md) · [Memory Safety](memory_safety.md)

## Templates

```hen
proc twice as <@(.not(.res)) type T> (T x) Pair<T> { return {x, x}; }
proc scale as <@(.num) type T = sint> (T x) T { return x * 2; }
proc keep as <@(.base, .array, .res) type T> (T a) { ... }
```

Only an attribute limits a placeholder, to kinds of types, such as
`.not(.res)`, `.num`, `.array`, `.arrptr`, `.res`, `.resptr`, `.container`
(objects included), `.macro_obj`, `.proc` or `.procptr` (each optionally
with a signature); several together accept any of them. Inside,
`T is @(.res) type` tests the kind.
[Templates](template.md)

## Casting

```hen
Pos p = Pos(d);                    # -- ( ): converts related types
Pos q = Pos{1, 2};                 # -- { }: a value from its parts
Pos z = Pos {};                    # -- all 0; also Pos({})
Pos m = @(.map) cast(d2);          # -- map unrelated structs by name and type
r032 r = @(.bits) cast(x);         # -- keep the bits
^[10 sint] n = @(.trust) cast(p);  # -- state what unknown memory is
[4 u008] b = cast(asm.LEnd(i));    # -- an integer as bytes, little endian
s032 s = asm.shr(i, 1);            # -- asm.lshr fills with zeros, asm.ashr keeps the sign
bool t = cast(42);                 # -- true: only 0 and 1 convert by themselves
u008 c = @(.wrpv)(c + 1);          # -- wraps, in every build
sint d = @(.ud0)(7 / y);           # -- 0 when y is 0
```

`( )` runs something: a call, an `.init`, a conversion, grouping. `{ }`
lists a value's parts, with no code run. `< >` makes a type from types.
Signed and unsigned mix only where one type holds every value of both.
Overflow, division by zero and narrowing casts are checked in every build,
unless the optimizer proves it is not needed. A flag leaves each check out.

[Casting](cast.md)

## Compile-time code

```hen
sizeof(x)    typeof(x)    countof(a)    offsetof(Pos.y)

typeof(x) is sint;            # -- its type
typeof(x) is @(.num) type;    # -- its kind of type
declareof(x);                 # -- whether x is visible here
defineof(x);                  # -- and defined in this module, or by --define
consistof(attrof(x), ".const");    # -- whether x is a constant
strof(sint)        # -- built-in types: "hen.sint"
strof(x)           # -- the full name: owner.project.module.x

# run setup();                     # -- run while compiling

# run if HAS_R064_TYPE {           # -- choose the code to compile
    # code `r064 x = 40.5;`;
} else {
    # code `r032 x = 40.5;`;
}

cdstr s = `sint y = 2;`;           # -- a code string, known while compiling
cdstr op = `+`;
sint x = # code \f`5 {op} 4`;      # -- format code string: { } filled with cdstrs
# code s;                          # -- insert it here
```

`# code` inserts any code string, whole: a statement, declaration,
expression or block. A format code string, `\f` before a code string, fills
`{ }` holes with compile-time `cdstr`s (`\{` for a literal `{`); `cdstr(v)`
makes one from a compile-time value. `# run` runs any logic while
compiling, then disappears, leaving only the `# code` of the path taken:
what it declares is visible afterwards.
[Compile-Time Code](compile_time.md) · [Literals](literal.md#code-strings)

## Tests and asserts

```hen
# test "add" {                     # -- built apart, as op.test from op.hen
    assert(add(2, 3) == 5);
}

# test "add" in "calc" {            # -- grouped into the suite "calc"
    assert(add(2, 3) == 5);
}

assert(n > 0, "n must be positive");    # -- anywhere, release builds too
```

An `assert` proved to fail is a compile error; otherwise it is checked
while running, and aborts. `--no-assert` leaves them out of a build. [Tests and Asserts](testing.md)

## Compiler instructions

An instruction starts with `#` and ends with `;`, unless it ends with a
block. It talks to the compiler.

```hen
# import module "io" as io;      # -- use a module
# import file "logic.henx";      # -- insert source code
# import label "foo": proc foo as @(.callconv("C")) (sint);    # -- from an external binary
# feature NAME;                  # -- request a feature
# print "hello";                 # -- print while compiling
[_ data] logo = # embed "logo.png";    # -- a file's bytes, as data
# error "unsupported";           # -- stop compiling
```

```text
# -- project.hencompile, given as: henc project.hencompile main.hen
--owner=com.example
--project=graphics
--define LOG
--redefine sint=s064
```

One module per file, named by its path.
[Compiler Instructions](compiler_instructions.md) · [Modules](module.md) ·
[Platforms](platform.md)

## Struct inheritance and automations

```hen
type Dim as struct {
    # inherit Pos;    # -- Pos's members, placed directly in Dim
    sint w, h;
};

# macro procedure bar { bar1, bar2, bar3 };     # -- one name, several procedures

# macro object Page {
    %^[? data] text;                 # -- private
    # .procedure show { show_text, Page.show_hex };    # -- one member name, several procedures

    # .state {
        .init (sint n) { text = @(.trust) cast(mem.alloc(cast(n * sizeof(data)))); }
        .quit () { mem.release(text); }  # -- runs on its own, never by hand
    }

    # .public proc clear as () { text^[0] = 0; }
    # .public @(.ro) sint size;      # -- read outside, written inside
}

# macro object <type T> Box { T n; }    # -- a template object

main {
    Page p = Page(64);                       # -- the .init that takes a sint
    p.clear();                           # -- an rw share of p, made for you
    use(Page(32));                     # -- made inside an expression
    Box b = Box<sint>();                     # -- its placeholders taken from the value
}
```

An object is a resource: its `.quit` runs at the end of the scope, or on
`rsrc_release(p)`. A macro object is closed: internal resources are
acquired and released inside it and never move out. No inheritance, no
polymorphism. Procedures behind one name are all of one kind.
[Procedure Automations](automation.md) · [Object Automations](object.md)

:::{seealso}
[Keywords and Symbols](keywords.md) for every reserved word, and
[Design Notes](design_notes.md) for what is still to do.
:::
