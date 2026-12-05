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

label z::if ready {
    sint w;
    if ready { sint w = z.w; }    # -- a name is declared again only under a labelled scope
}

which x
when 0 then foo();
when 1, 2 then bar();
else then;
```

A name cannot be declared again where it is already visible, as in Zig.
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

proc first as (^[4 sint] a) ^sint { ... }    # -- typeof: ... ^sint !(.from=a)
move_bytes(!: s = rsrc_share(buf), rsrc_borrow(s), n);    # -- a name inside a call
```

Attributes, `@( )`, go in front of a declaration or expression and say
what a value is. A boolean attribute alone, like `.volatile`, means
`.volatile=true`. A context, `!( )`, goes after a parameter or return type
and says how a call relates its values: `.from`, `.nullcheck`,
`.mem_alias`. The compiler fills in what it can; `typeof` shows it all.
`!(.from)` is filled in from the body; where the compiler cannot tell, it
is written: `!(.from=a)`, `!(.from={a, b})`, or `!(.from=_)` for none.
`!:` names a value inside a call's arguments, for the others to use, in
any order; it must be used, needs two or more parameters, and cannot form
a cycle.
[Attributes](attribute.md)

## Static arrays

```hen
[10 sint] a;                 # -- ten sint, all 0
[10 sint] b = {1, 2, 3};     # -- the rest are 0
[sint] c = {1, 2, 3};        # -- size counted: 3
[10 sint] d = {.[4]=5};      # -- set one element
sint e = @(.wrpi) a[-1];     # -- wraps: the last element
```

Exactly `10 * sizeof(sint)` bytes. The compiler tracks the length while
compiling, with nothing stored at runtime. An index outside the array is a
compile error, or an abort when known only while running.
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
borrows, or one share. A share can lend borrows, and passing it on lends
it until the call returns. `ptrof` and `ptr_offset` of an owner give a
share, of a share a borrow: write access goes one level down. A borrow or
share made from a parameter can be returned or yielded, tied to it with
`!(.from)`; it never reaches a scope above its owner. Releasing or moving
the owner ends its borrows: using one after is a compile error.
`.auto_rel` takes only a release that cannot fail; on a container, it
releases each member with its own `.rel_proc`.
A container with a resource member is an implicit resource, `(%)Conn`.
Each member is moved and lent on its own; the container is then partly
moved or partly lent, and cannot be moved, lent or released as a whole.
Where a resource's state depends on the path taken, the compiler keeps it
as a `Resource<T>` while running, as long as the procedure needs; by its
end, and before any way out, the state must be certain, or the type is
written as `Resource`. Two resources swap with `{a, b} = {b, a};`.
A coroutine's state is a container, and follows the same rules.

```hen
ResourceHandle<^Node> h = rsrc_handle(node);    # -- names node: only compared
```

A handle names a resource, to compare; nothing is read or changed through
it, and it ends when the owner moves or releases.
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
while it runs too. Write them where a type is a contract: parameters,
return values, module variables, a struct with a fixed layout, and a
state still uncertain at the end of a procedure. Elsewhere the compiler
casts up by itself where it must, struct members included; `typeof` shows
`(Resource)<sint>`. `Var` always
infers the high-level type.
[High-Level Types](high_level_types.md)

## Templates

```hen
proc twice as <T is not Resource> (T x) Pair<T> { return {x, x}; }
proc scale as <T is {Integer, real} = sint> (T x) T { return x * 2; }

type Numeric as ___hen_builtin_type_type_grouping { Integer, real };
```

`is` and `is not` limit a placeholder to types or groups. `Integer` is a
group, and so is each high-level type: `Resource`, `Pointer`, `Array`,
`Number`.
[Templates](template.md)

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

## Struct inheritance and procedure automations

```hen
type Dim as struct {
    # inherit Pos;    # -- Pos's members, placed directly in Dim
    sint w, h;
};

# macro procedure bar { bar1, bar2, bar3 };     # -- one name, several procedures
```

Hen has no classes, methods or interfaces: structs, and procedures that act
on them. [Procedure Automations](automation.md)

:::{seealso}
[Keywords and Symbols](keywords.md) for every reserved word, and
[Design Notes](design_notes.md) for what is still undecided.
:::
