# Templates

A template leaves a placeholder, usually a type, to be filled in where the
template is used. Procedures, structs and unions can be templates.

## Procedure templates

The placeholders go in angle brackets, before the parameters.

```hen
proc foo as <type T> () {}
proc foo as <T> () {}         # -- short form: type is assumed
```

`<type T>` is the full form. It is written out so that placeholders other
than types can be added later. `<T>` is the shortcut.

## Type templates

```hen
type Box as <type T> struct { T a; };

Box<sint> x;
Box<real> y;
```

A template can also be used once, without a name, though this is rarely
useful:

```hen
<type T> struct { T a; } <sint> x;
```

A template can have several placeholders:

```hen
type Either as <T, G> union { T; G; sint; };

<type T, type K, type G> () {}
```

:::{note}
Enums cannot be templates.
:::

## Default values

A placeholder can have a default. It is used when the placeholder is not
filled in.

```hen
proc foo as <type T = sint> () {}

foo();          # -- T is sint
foo<real>();    # -- T is real
```

When only some placeholders are given, they fill the ones **without** a
default first:

```hen
proc foo as <type T = sint, type K> () {}

foo<real>();          # -- K is real, T is sint
foo<real, real>();    # -- both are real
```

### Naming the placeholder

To say exactly which placeholder is being set, name it:

```hen
proc foo as <T = sint, K = sint> () {}

foo<.T=real>();
foo<.K=real>();
```

## Limiting a placeholder

`is` limits the types a placeholder accepts. A call with any other type is
a compile error, at the call.

| Written | Accepts |
|---------|---------|
| `<T>` | any type |
| `<T is sint>` | only `sint` |
| `<T is {sint, real}>` | only `sint` or `real` |
| `<T is not sint>` | any type except `sint` |
| `<T is not {sint, real}>` | any type except `sint` and `real` |

```hen
proc half as <T is {sint, real}> (T x) T { return x / 2; }

half(4);       # -- fine
half(true);    # -- compile error: bool is not sint or real
```

`<T is sint>` accepts one type only. It is allowed, since generated code
often fills in a template whose type is already known.

A default must be one of the types the placeholder accepts:

```hen
proc foo as <T is {sint, real} = sint> () {}    # -- fine
proc bar as <T is not sint = sint> () {}         # -- compile error
```

### Groups of types

A group stands for many types at once, and is written where a type is:

| Group | Holds |
|-------|-------|
| `Integer` | every integer type: `s008` to `u064`, `sint`, `uint` |

Every [high-level type](high_level_types.md), named without `< >`, is a
group too: it holds itself and the low-level types it stands for.

| Group | Holds |
|-------|-------|
| `Resource` | every [resource](resources.md): `%` types, implicit ones, and `Resource<T>` |
| `Pointer` | every pointer: `^T`, and `Pointer<T>` |
| `Array` | every array: `[n T]`, and `Array<T>` |
| `Number` | every number: the integers, the reals, and `Number<T>` |

```hen
proc twice as <T is not Resource> (T x) Pair<T> { return {x, x}; }
proc scale as <T is {Integer, real}> (T x) T { return x * 2; }
proc first as <T is Array> (T a) { ... }    # -- [4 sint], [n real], Array<sint>, ...
```

A group of your own is declared once with
`___hen_builtin_type_type_grouping`, and used like the
built-in ones:

```hen
type Numeric as ___hen_builtin_type_type_grouping { Integer, real };

proc add as <T is Numeric> (T a, T b) T { return a + b; }
```

## Templates elsewhere

Some keywords take a template argument too. [`ptr_offset`](pointer.md#pointer-arithmetic)
uses one to count in elements of another type:

```hen
^[sint] p2 = ptr_offset<sint>(pi, 1);
```

:::{seealso}
- [Procedures](procedure.md)
- [Structs](struct.md)
:::
