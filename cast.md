# Casting

A cast turns a value of one type into another type. Hen has two ways to
write one.

| Written as | Kind | Does |
|------------|------|------|
| `Pos{d}`  | initializer | makes a `Pos` from `d`: the plain conversion, only where the types are related |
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

## Initializing with a type

A type's name followed by braces is an **initializer**: it makes a value
of that type from what is in the braces. `sint{5}` initializes a `sint`
with `5`.

```hen
var MIN as s016{20};    # -- an s016, initialized with 20
Pos q = Pos{1, 2};      # -- a Pos, with its members given
```

When the braces hold one value of another, related type, the initializer
converts it, so it can be thought of as a cast. Related types are, for
example, two integer types, or a struct and a struct it
[inherits](struct.md#inheriting-a-struct) from.

```hen
Dim d;
Pos p = Pos{d};         # -- the Pos members of d
```

If a single value could either be converted or fill the first member, the
compiler asks you to name the member: `Pos{.x = v}`.

### Narrowing is checked

A cast to a smaller type is checked. If the value does not fit, the
program [aborts](error_handling.md#aborts) in a debug build, as for
[overflow](operator.md#integer-overflow); with a constant, it is a compile
error. `@(.reduce)` says the loss is meant: the value is cut down
with no check.

```hen
s032 big = 300;
s008 a = s008{big};              # -- aborts: 300 does not fit
s008 b = @(.reduce) s008{big};   # -- keeps the low 8 bits: 44
```

## cast

`cast` does everything an initializer converts, and more. Each of the extra
kinds is asked for **by name**, with an attribute, so every risky cast can
be found by searching for it.

| Written as | Does | Like C++ |
|------------|------|----------|
| `cast(x)` | the plain conversion | `static_cast` |
| `@(.map) cast(x)` | maps members between unrelated structs | |
| `@(.bits) cast(x)` | keeps the bits, changes the type | `std::bit_cast` |
| `@(.trust) cast(x)` | states what unknown memory is | `reinterpret_cast` |

### Between structs that are not related: .map

When one struct does not inherit from the other, an initializer cannot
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

Dim2 d2;
Pos a = Pos{d2};              # -- compile error: the types are not related
Pos b = cast(d2);             # -- compile error: say .map
Pos c = @(.map) cast(d2);     # -- works: x and y are mapped by name and type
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
changes. Both types must be the same size, or it is a compile error.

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
u064 n = cast(p);                 # -- the address as a number: safe
^sint q = @(.trust) cast(n);      # -- and back: you vouch for it
```

## Uncertain blocks

Where the compiler cannot work out the state of a variable, because it
depends on a path the program takes, it casts the variable up to its
[high-level type](high_level_types.md) by itself: a resource to a
`Resource`, a pointer to a `Pointer`. The state is then kept while the
program runs, until it is certain again. By default that is the end of
the scope where the uncertainty is. If needed, the cast lasts on through
the scopes that follow, as far as the end of the procedure. It is cast
back down there, and at every way out before it. A state still uncertain
at the end of the procedure is a compile error: write the high-level type. `break`, `continue`,
`goto`, `return` and returning an error. The cost is paid only in
between.

```hen
%sint x = sopen();

() {
    if ready then sclose(x);                   # -- a Resource<sint> from here
    if not rsrc_active(x) then x = sopen();
}                                              # -- held on every path: back to %sint
```

```hen
%sint y = sopen();

() { if ready then sclose(y); }                # -- uncertain at the end: stays a Resource
() { if rsrc_active(y) then sclose(y); }       # -- certain here: back to %sint
```

The state must be certain when it is cast back. Where it is not, or where
a low-level type is needed while it is still uncertain, such as passing it
to a procedure that takes a `%sint`, it is a compile error. Cast it into a
variable of its own, which keeps its state wherever it goes:
`Resource<sint> kept = x;`. See
[Moves on only some paths](resources.md#moves-on-only-some-paths).

Nothing is written for this: Hen has no way to cast a variable up in
place by hand.

A struct member is cast up the same way, in the struct's body, when a
procedure needs it: `typeof` shows `(Resource)<sint>`, and every variable
of that type has it. A high-level type is written where the compiler
cannot choose it: [a fixed layout, parameters, return values and module
variables](high_level_types.md#when-to-write-a-high-level-type).

## What cast does not do

- **Read-only never becomes writable.** C++ has `const_cast`; Hen has no
  way to do it. See [Memory Safety](memory_safety.md#losses-that-are-never-allowed).
- **A resource is never copied.** A cast of a resource moves it, and a
  cast that would drop a member holding a resource is a compile error. A
  plain number comes out of a resource only through `rsrc_borrow`,
  `rsrc_share`, `rsrc_release` or `rsrc_leak`.

:::{seealso}
- [Structs](struct.md#inheriting-a-struct) for `# inherit`.
- [Pointers](pointer.md#pointer-to-void)
- [Procedures](procedure.md#writing-the-kind-out) for `proc ( )` and
  `coroutine ( )`.
:::

:::{admonition} To be written
:class: todo

- Casts between primitive types, and which are automatic.
:::
