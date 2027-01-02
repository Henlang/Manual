# Casting

A cast turns a value of one type into another type. Hen has two ways to
write one.

| Written as | Kind | Does |
|------------|------|------|
| `Pos(d)`  | conversion | makes a `Pos` from `d`: the plain conversion, only where the types are related |
| `cast(d)` | `cast` | the same conversion, plus mapping by name, attributes, and unknown memory |

The target of `cast` is the type it is assigned to:

```hen
Pos p = cast(d);    # -- cast d to Pos
```

Where there is nothing to take the type from, give it as a
[template](template.md) argument:

```hen
var x = cast<sint>(y);
```

## Brackets

Each kind of bracket has one job:

| Brackets | Means | Examples |
|----------|-------|----------|
| `( )` | **runs something**: a call, an object's `.init`, a conversion, grouping | `foo(1)`, `Book(5)`, `sint(7)`, `(a + b) * c`, `@(.wrpv)(m + n)` |
| `{ }` | **lists the parts** of a value: struct members, array elements, a union member; no code runs | `Pos{1, 2}`, `{.lam = ...}`, `{1, 2, 3}` |
| `< >` | **a type made from types** | `Box<sint>`, `Raw<^sint>`, `proc<(sint) bool>` |

## Converting with a type

A type's name with a value in parentheses **converts** the value to that
type: `sint(5)` is `5` as a `sint`. It is the plain conversion, so it can
be thought of as a cast.

```hen
var MIN as s016(20);    # -- 20 as an s016
```

It works only where the types are related: for example two number
types, a [distinct type](variable.md#distinct-types) and its base, or a
struct and a struct it [inherits](struct.md#inheriting-a-struct) from.

```hen
Dim d;
Pos p = Pos(d);         # -- the Pos members of d
Dim e = Dim(p);         # -- the other way: the members Pos lacks are 0
```

Two structs are related when one [inherits](struct.md#inheriting-a-struct)
the other, directly or through others. Members with the same names do not
make two structs related. Converting to the base takes its members by
name. Converting to a struct that inherits the source leaves the members
the source lacks at `0`. Neither way happens by itself: write `Pos(d)` or
`cast(d)`.

Braces are different: they list a value's parts, and convert nothing:

```hen
Pos q = Pos{1, 2};      # -- a Pos, with its members given
Pos r = Pos{.x = v};    # -- only x given; y is 0
Pos s = Pos {};         # -- nothing given: all 0
Pos t = Pos({});        # -- the same
```

`Pos {}` is not read as a value right after `if`, `loop`, `for` or `which`:
there, a name and empty braces are a condition and its block, as in
`if ready {}`. Write `Pos({})` there.

### Narrowing is checked

A cast to a smaller type is checked. If the value does not fit, the
program [aborts](error_handling.md#aborts), in every build
(`--no-narrow-check` leaves the check out). With a constant, it is a
compile error. `@(.reduce)` says the loss is meant: the value is cut down
with no check.

```hen
s032 big = 300;
s008 a = s008(big);              # -- aborts: 300 does not fit
s008 b = @(.reduce) s008(big);   # -- keeps the low 8 bits: 44
```

A real goes into an integer without its fraction. Too big for the integer,
or not a number, it aborts. With `@(.reduce)` it becomes the nearest value
the integer has, and `0` when it is not a number.

```hen
s008 c = s008(2.9);                 # -- 2
r064 far = 300.7;
s008 d = s008(far);                 # -- an error, or aborts: 300 does not fit
s008 e = @(.reduce) s008(far);      # -- 127, the largest s008
```

A real put in a smaller real is rounded to the nearest one. It aborts only
when it is too big for it.

### Between primitive types

Some conversions between [primitive types](primitive_types.md) happen by
themselves. They are the ones that cannot lose a value. Every other one
needs `T( )` or `cast`.

| From | To | By itself? |
|------|----|------------|
| an integer | a larger integer of the same sign | yes |
| an unsigned integer | a larger signed integer | yes |
| an integer | a real | yes |
| a real | a larger real | yes |
| a number written without a type, such as `5` | any number type its value fits | yes |
| `0` or `1` | a bool | yes |
| a bool | an integer | yes: `true` is `1`, `false` is `0` |
| an integer | a smaller integer, or one of the other sign | no: [checked](#narrowing-is-checked) |
| a real | an integer, or a smaller real | no: checked |
| any other integer | a bool | no: `true` when it is not `0` |
| a real | a bool | never: compare it, `r != 0.0` |
| data | a number, or a number to data | no |
| data | a real, or a real to data | only with [`.bits`](#keeping-the-bits-bits) |

[Mixing number types](operator.md#mixing-number-types) in an operation
follows the same rules.

**Data and numbers.** [Raw data](primitive_types.md#raw-data) has no
meaning of its own, so it never mixes with numbers by itself. A cast reads
data as the unsigned number of its width: a `d008` becomes a number from
`0` to `255`. A number cast to data is converted, checked, to the data's
width first, keeping its sign, and then its bits are kept.

```hen
d008 c = 0c"A";
u008 n = cast(c);      # -- 65
d008 m = cast(-1);     # -- the bits of an s008 -1: 0xFF
s032 bad = c;          # -- compile error: data is not a number
```

## cast

`cast` does everything a `T( )` conversion does, and more. Each of the extra
kinds is asked for **by name**, with an attribute, so every risky cast can
be found by searching for it.

| Written as | Does | Like C++ |
|------------|------|----------|
| `cast(x)` | the plain conversion | `static_cast` |
| `@(.map) cast(x)` | maps members between unrelated structs | |
| `@(.bits) cast(x)` | keeps the bits, changes the type | `std::bit_cast` |
| `@(.trust) cast(x)` | states what unknown memory is | `reinterpret_cast` |

### Between structs that are not related: .map

When one struct does not inherit from the other, `T( )` cannot
convert it.
`@(.map) cast` **maps** the members across. Without `.map`, it is a compile
error.

```hen
type Dim2 as struct {
    sint x;
    sint y;
    real b;
    sint h;    # -- does not need to be in the same order
    bool c;
    sint w;
};

main {
    Dim2 d2;
    Pos a = Pos(d2);              # -- compile error: the types are not related
    Pos b = cast(d2);             # -- compile error: say .map
    Pos c = @(.map) cast(d2);     # -- works: x and y are mapped by name and type
}
```

`.map` looks for each member of the target in this order:

1. **Name and type match.** This is always used when it is found.
2. **Type only.** Used when exactly one member has the right type. If more
   than one does, it is a compile error.
3. **Name only, with a different type.** Ignored if there are other
   options. A compile error if it is the only one.
4. **No match.** The cast fails with a compile error.

:::{warning}
A type-only match pairs members that do not share a name. Renaming a
member can quietly change what it is paired with. When the names should
match, check that they do.
:::

### Keeping the bits: .bits

`@(.bits) cast` keeps the bits exactly as they are; only their type
changes. Both types must be the same size, or it is a compile error. It
works for records, arrays and pointers of the same size, not only
scalars. A scalar `.bits` cast folds while compiling, including in a
typed constant at the top of a module.

```hen
s032 x = 25;
r032 r = @(.bits) cast(x);    # -- the same 32 bits, read as a real
```

`.interm` passes through another type on the way, an intermediate:

```hen
real r2 = @(.interm=d032, .bits) cast(x);
```

### Memory the compiler knows nothing about: .trust

`@(.trust) cast` tells the compiler what unknown memory is. After that,
[you are the source of truth](pointer.md#pointer-to-void).
Without `.trust`, casting unknown memory is a compile error.

```hen
^void px = allocate_memory();
^[10 sint] py = @(.trust) cast(px);
```

An integer turned into a pointer is unknown memory too:

```hen
uptr n = cast(p);                 # -- the address as a number: safe
^sint q = @(.trust) cast(n);      # -- and back: you vouch for it
```

A number or an `Anything` is an address with no length, so casting it to
`^[n T]` or `^[? T]` is a compile error. Only `Raw<^[? T]>`, wrapped in
`Raw`, may be made from a number or an `Anything` for unknown-length
memory, with the programmer owning the risk.

It also vouches that text ends in a `0`, which a plain cast cannot
([`.nullterm`](foreign.md#marking-a-terminated-string-nullterm)):

```hen
@(.ro, .nullterm) Raw<^[data]> name = @(.trust) cast(text);
```

### Back from `Anything`

A `^Anything` is cast back to the pointer it holds. The type is
[checked while running](high_level_types.md#anything): a wrong one
aborts.

```hen
^File f = cast(self);    # -- self is a ^Anything
```

## To the C layout: Raw

`Raw(x)` converts a high-level value to its
[C layout](high_level_types.md#raw-the-c-layout), with no hidden cell. It
is not a way out of tracking: a resource stays a resource, and the
compiler goes on checking it while compiling.

```hen
Raw<%^void> r = Raw(mem.alloc(64));    # -- a plain pointer, still to be released
```

A value whose state is still [uncertain](resources.md#moves-on-only-some-paths)
cannot become `Raw`, since only the cell knew its state: that is a compile
error until the state is settled.

A struct is converted member by member, and `cast` turns it back
([Raw structs and unions](high_level_types.md#raw-structs-and-unions)):

```hen
Raw<Hold> r = Raw(h);
Hold back = cast(r);
```

## Room for a type: .sizeof

A cast from untyped memory to a typed pointer takes your word for the
size. A parameter marked `!(.sizeof=.target)` lets the compiler check it:
the number given must be the size of what the pointer is cast to. Marked
`!(.sizeof)`, it must be written with a `sizeof`.

```hen
proc alloc as (u064 size !(.sizeof=.target)) %^void { ... }

%^Log p = @(.trust) cast(alloc(sizeof(Log)));     # -- fine
%^Log q = @(.trust) cast(alloc(sizeof(sint)));    # -- compile error: not the size of a Log
%^[n Log] r = @(.trust) cast(alloc(n * sizeof(Log)));    # -- fine: n is a u064
```

## An integer as bytes

A cast turns an integer into an array of bytes, and back, in this
platform's byte order. For a fixed order, convert with
[`asm.LEnd` or `asm.BEnd`](operator.md#bitwise-operations-the-asm-module)
first:

```hen
[4 u008] b = cast(asm.LEnd(s032(50)));          # -- {50, 0, 0, 0} on any platform
s032 n = asm.LEnd(cast([4 u008]{50, 0, 0, 0}));  # -- 50: bytes read from a file
```

The sizes must match: `[4 u008]` for an `s032`, or it is a compile error.

## What cast does not do

- **Read-only never becomes writable.** C++ has `const_cast`; Hen has no
  way to do it. See [Memory Safety](memory_safety.md#losses-that-are-never-allowed).
- **A resource is never copied.** A cast of a resource moves it, and a
  cast that would drop a member holding a resource is a compile error. A
  plain number comes out of a resource only through a share passed to a
  foreign procedure, `rsrc_release` or `rsrc_leak`.

:::{seealso}
- [Structs](struct.md#inheriting-a-struct) for `# inherit`.
- [Pointers](pointer.md#pointer-to-void)
- [Procedures](procedure.md#writing-the-kind-out) for `proc ( )` and
  `coroutine ( )`.
:::

