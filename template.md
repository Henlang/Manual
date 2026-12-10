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

### Kinds of types

An attribute in front of the placeholder limits it to a **kind** of type,
instead of naming each type:

| Written | Accepts |
|---------|---------|
| `<@(.base) type T>` | base types only: no pointers, no arrays, no resource markers |
| `<@(.array) type T>` | arrays only: `[n T]`, and `Array<T>` |
| `<@(.res) type T>` | [resources](resources.md) only: `%` types, objects, `Resource<T>` and `Raw<%T>` |
| `<@(.ptr) type T>` | pointers only: `^T`, `Pointer<T>` and `Raw<^T>` |
| `<@(.sint) type T>` | signed integers only: `s008` to `s064`, and `sint` |
| `<@(.uint) type T>` | unsigned integers only: `u008` to `u064`, and `uint` |
| `<@(.real) type T>` | reals only: `r032`, `r064`, and `real` |
| `<@(.num) type T>` | any number: short for `.sint, .uint, .real` |
| `<@(.bool) type T>` | booleans only: `bool`, and the `b` types |
| `<@(.data) type T>` | data only: `data`, and the `d` types |
| `<@(.plain) type T>` | any type that is not a resource, implicit ones included |
| `<@(.container) type T>` | structs, unions and arrays: anything with members or elements |
| `<@(.struct) type T>` | structs only |
| `<@(.union) type T>` | unions only |
| `<@(.enum) type T>` | enums only |
| `<@(.macro_obj) type T>` | [objects](object.md) only: types declared with `# macro object` |
| `<@(.proc) type T>` | procedure types and procedure pointers |
| `<@(.raw) type T>` | `Raw<T>` only |

`.container` does not take in objects: an object's fields are private,
so a template cannot reach them as it reaches a struct's members. Write
`@(.container, .macro_obj)` to accept both.

Several kinds combine, and a type of **any** of them is accepted:

```hen
proc twice as <@(.plain) type T> (T x) Pair<T> { return {x, x}; }
proc scale as <@(.num) type T> (T x) T { return x * 2; }
proc first as <@(.array) type T> (T a) { ... }           # -- [4 sint], [n real], Array<sint>, ...
proc keep as <@(.base, .array, .res) type T> (T a) { ... }
```

A kind and `is not` work together: the kind picks the types, and
`is not` takes some away.

```hen
proc wide as <@(.sint) type T is not s008> (T x) T { return x; }
```

:::{admonition} Design note
:class: design

New: these replace the groups `Integer`, `Resource`, `Pointer`, `Array`,
`Number`, and groups of your own. Open: whether the list is complete, and
whether `.container` should take in objects. See
[Design Notes](design_notes.md#template-limits).
:::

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
