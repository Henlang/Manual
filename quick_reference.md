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
s032 z = void{_};    # -- left uninitialized
var a = y;           # -- type inferred: s032
sint MAX as 100;     # -- as: a constant
type byte as u008;   # -- a type name
```

`=` binds a value that can change. `as` binds one for good.
[Variables and Constants](variable.md)

## Types

| Type | Meaning |
|------|---------|
| `s032`, `u008` | signed and unsigned integers, by bit width |
| `b001` | boolean |
| `r064` | real number |
| `d128` | raw data |
| `sint`, `uint`, `real`, `bool`, `data` | platform defaults, such as `sint` = `s032` |
| `void` | no type and no size |
| `Error` | an error |

```hen
type Pos as struct { sint x, y; };
union { s032 a; s064 b; };    # -- cannot hold a resource
enum s032 { A, B, C };
```

[Primitive Types](primitive_types.md) ·
[Structs](struct.md) ·
[Platforms](platform.md)

## Literals

```hen
1_000_000    0xff    0b1010    0o17    0u00A9    # -- integers
5.0    5.    5e10                               # -- reals
0c"A"                                           # -- a character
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

which x
when 0 then foo();
when 1, 2 then bar();
else then;
```

[Control Flow](control_flow.md)

## Loops and ranges

```hen
for 1..10 -> sint i { }                  # -- 1 to 10, inclusive
for 0..<countof(a) -> sint i { }         # -- the indexes of a
for @(.step=2) 0..20 { }                 # -- 0, 2, 4 ... 20

loop x < 20 { x++; }
loop .init `sint i;` .cond `i < 20` .next `i++;` { }
loop { }                                 # -- forever
```

[Loops and Ranges](loop.md)

## Procedures

```hen
proc sum as (sint a, sint b) sint {
    return a + b;
}

proc zero as () sint then return 0;           # -- single statement
proc twice as (sint) sint { $0 = $1 * 2; }    # -- $1 first parameter, $0 return

sint x = sum(3, 4);
```

| Kind | Written as | Rule |
|------|------------|------|
| regular | `() {}` | no limits |
| seal | `@(.seal) () {}` | no globals unless passed in |
| pure | `@(.pure) (sint) sint {}` | no global state; same input, same output |
| coroutine | `coroutine () {}` | keeps its place between calls with `yield` |

```hen
sint y = 4 | double | add25 | sum 7;    # -- piping pure procedures
```

[Procedures](procedure.md) · [Error Handling](error_handling.md)

## Attributes

```hen
@(.volatile) u008 status;
@(.auto_rel) %sint port = sopen();    # -- released at the end of the scope
```

Attributes go in front of a declaration or expression. A boolean attribute
alone, like `.volatile`, means `.volatile=true`.
[Attributes](attribute.md)

## Static arrays

```hen
[10 sint] a;                 # -- ten sint, all 0
[10 sint] b = {1, 2, 3};     # -- the rest are 0
[sint] c = {1, 2, 3};        # -- size counted: 3
[10 sint] d = {.[4]=5};      # -- set one element
```

Exactly `10 * sizeof(sint)` bytes. The compiler tracks the length while
compiling, with nothing stored at runtime.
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
`@(.trust) cast` tells the compiler what memory is.
`ptr_offset(p, 1)` moves a pointer by one element.
[Pointers](pointer.md)

## Resources and ownership

```hen
proc sopen as () @(.rel_proc=sclose) %sint {    # -- gives a resource
    return rsrc_acquire(os_open());
}

proc sclose as (%sint h) {                      # -- takes it: moved in
    os_close(rsrc_release(h));                  # -- the OS gets the plain number
}

proc show as (@(.borrow) %sint h) {}            # -- reads it
proc fill as (@(.share) %sint h) {}             # -- may change it

%sint a = sopen();
%sint b = a;                       # -- moved: a is dead
show(rsrc_borrow(b));              # -- lent to read: any number at once
fill(rsrc_share(b));               # -- lent to change: one at a time
sclose(b);                         # -- released, exactly once

@(.auto_rel) %sint c = sopen();    # -- sclose runs at the end of the scope
%^void block = alloc(64);          # -- heap memory is a resource too
```

`%` marks a resource, checked while compiling. Assigning and passing move
it; every resource must be released, passed on or `rsrc_leak`ed. Many
borrows, or one share.
Where the compiler cannot work something out, `Resource: x;` makes `x` a
`Resource<T>` until the end of the scope: it keeps the state while the
program runs, a broken rule aborts, and it is cast back at the end.
A foreign procedure is declared with plain types, where a borrow or share
passes the plain number, or with Hen types, taken on trust. For one that
may or may not release, lend with `rsrc_share_releasable(x)`, then call
`rsrc_release(x)` or `rsrc_acquire(x)` on every path.
[Resources and Ownership](resources.md)

## High-level types

| Low-level | High-level |
|-----------|------------|
| `[sint]` | `Array<sint>` |
| `^sint` | `Pointer<sint>` |
| `%sint` | `Resource<sint>` |

Low-level types are exactly their data and are checked while compiling.
High-level types carry that information into the program and are checked
while it runs too. Use them where code is exported. `Var` always infers the
high-level type. `Anything` points at a value of any type.
[High-Level Types](high_level_types.md)

## Casting

```hen
Pos p = Pos{d};                    # -- initializer: converts related types
Pos q = @(.map) cast(d2);          # -- map unrelated structs by name and type
r032 r = @(.bits) cast(x);         # -- keep the bits
^[10 sint] n = @(.trust) cast(p);  # -- state what unknown memory is
```

[Casting](cast.md)

## Compile-time code

```hen
sizeof(x)    typeof(x)    countof(a)    offsetof(Pos.y)

x is var;          # -- what kind of thing x is
x is _;            # -- whether x exists

# run setup();                     # -- run while compiling

# code                             # -- choose the code to compile
if HAS_R064_TYPE
`    r064 x = 40.5;`
else
`    r032 x = 40.5;`
;
```

[Compile-Time Code](compile_time.md)

## Compiler instructions

An instruction starts with `#` and ends with `;`. It talks to the compiler.

```hen
# import module "io" as io;      # -- use a module
# import file "logic.henx";      # -- insert source code
# import binary "logo.png";      # -- embed a file as data
# import label "foo": proc foo as (sint);    # -- from an external binary
# feature USE_R080_TYPE;         # -- turn on a feature
# print "hello";                 # -- print while compiling
# error "unsupported";           # -- stop compiling
```

[Compiler Instructions](compiler_instructions.md) · [Modules](module.md)

## Struct inheritance and automations

```hen
type Dim as struct {
    # inherit Pos;    # -- Pos's members, placed directly in Dim
    sint w, h;
};

# macro object Coloring {
    Color c;                     # -- private
    # .field real r;             # -- public
    # .init () { c = {.a = 1}; }
    # .method proc white as () { c.r = 1; c.g = 1; c.b = 1; }
}

# macro procedure bar { bar1, bar2, bar3 };     # -- one name, several procedures
# macro interface Runner { proc run as (); }    # -- procedures it must have
```

An object automation ties data to its procedures; it does not inherit. A procedure automation
gives several procedures one name. An interface automation calls the same
procedures on different object automations.
[Macro Automations](automation.md)

:::{seealso}
[Keywords and Symbols](keywords.md) for every reserved word, and
[Design Notes](design_notes.md) for what is still undecided.
:::
