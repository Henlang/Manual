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
s032 z = void(_);    # -- left uninitialized
var a = y;           # -- type inferred: s032
sint MAX as 100;     # -- as: a compile-time constant
```

`=` binds a value that can change. `as` binds one for good.
[Variables](variable.md)

## Types

| Type | Meaning |
|------|---------|
| `s032`, `u008` | signed and unsigned integers, by bit width |
| `b001` | boolean |
| `r064` | real number |
| `d128` | raw data |
| `sint`, `uint`, `real`, `bool`, `data` | platform defaults, such as `sint` = `s032` |
| `void`, `errn` | nothing, and an error number |

```hen
type Pos as struct { sint x, y; };
union { s032 a; s064 b; };
enum s032 { a, b, c };
```

[Primitive Types](primitive_types.md) ·
[Complex Types](complex_types.md) ·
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

## Ranges

```hen
1..10                  # -- 1 to 10, inclusive
1..<10                 # -- 1 to 9
0..20 of (.step=2)     # -- 0, 2, 4 ... 20
```

[Ranges](range.md)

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
```

[Control Flow](control_flow.md)

## Procedures

```hen
proc sum as (sint a, sint b) sint {
    return a + b;
}

proc zero as () sint then return 0;    # -- single statement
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

[Procedures](procedure.md)

## Attributes

```hen
@(.volatile) u008 status;
@(.free="sfree") sint handle = open_thing();    # -- must be freed with sfree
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
^sint px: = ptrof(x);    # -- px: is the pointer itself
px = 5;                  # -- px is the value: x is now 5
```

Pointers dereference automatically; `:` means the address.
`^[? sint]` is an unknown length, `^void` is unknown memory, and
`cast` tells the compiler what memory is.
[Pointers](pointer.md)

## High-level types

| Low-level | High-level |
|-----------|------------|
| `[sint]` | `Array<sint>` |
| `^sint` | `Pointer<sint>` |

Low-level types are exactly their data and are checked at compile time.
High-level types carry that information into the program and are checked at
runtime too. The two convert automatically. Use high-level types where code
is exported. `Var` always infers the high-level type.
[High-Level Types](high_level_types.md)

## Casting

```hen
Pos p = Pos(d);     # -- type cast: related types only
Pos q = cast(d);    # -- also maps unrelated structs by name and type
```

[Casting](cast.md)

## Compiler instructions

An instruction starts with `#` and ends with `;`. It talks to the compiler.

```hen
# import module "io" as io;      # -- use a module
# import file "logic.henx";      # -- insert source code
# import binary "logo.png";      # -- embed a file as data
# import label "foo": proc foo as (sint);    # -- from an external binary
# feature USE_R080_TYPE;         # -- turn on a feature
# redefine sint=s032;            # -- change a type default
# run setup();                   # -- run at compile time
# print "hello";                 # -- print while compiling
# error "unsupported";           # -- stop compiling

# import if isdef x {            # -- choose code to bring in
    x = 5;
} else {
    sint x;
};
```

[Compiler Instructions](compiler_instructions.md) ·
[Macro Programming](macro.md) · [Modules](module.md)

## Inheriting and automations

```hen
type Dim as struct {
    # inherit Pos;    # -- Pos's members, placed directly in Dim
    sint w, h;
};

# macro object Coloring {
    Color c;                     # -- private
    # .public real r;
    # .init () { c = {.a = 1}; }
    # .method proc white as () { c.r = 1; c.g = 1; c.b = 1; }
}

# macro proc bar # .call {bar1, bar2, bar3};    # -- one name, several procedures
```

An object automation ties data to its procedures. A procedure automation
gives several procedures one name.
[Automations](automation.md)

:::{seealso}
[Keywords and Symbols](keywords.md) for every reserved word, and
[Design Notes](design_notes.md) for what is still undecided.
:::
