# Templates

A template leaves a placeholder, usually a type, to be filled in where the
template is used. Procedures, structs, unions and objects can be templates.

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

A type template can also be used once, without a name, anywhere a type can
stand (at the top of a module, in a procedure, as a field, in a union),
though this is rarely useful:

```hen
<type T> struct { T a; } <sint> x;
```

A template can have several placeholders:

```hen
type Either as <T, G> union { T; G; sint; };
type Triple as <type T, type K, type G> struct { T a; K b; G c; };
```

Rules about the type are checked once it is filled in. No two members of
a union may share a type, so `Either<real, data>` is fine, but
`Either<sint, real>` is a compile error: `T` and the last member would
both be `sint`.

A struct template is written the same way as a union template:
`type Box as <type T> struct { T a; };`.

:::{note}
Enums cannot be templates.
:::

## Object templates

A [macro object](object.md#template-objects) takes its placeholders before
its name:

```hen
# macro object <type T> Box { T n; }

Box<sint> b = Box<sint>();
Box c = Box<real>();          # -- the placeholders come from the value
```

A template's name alone, with no `<>`, takes its placeholders from the
value it is set from. This works for any template type, but not from a
list (`{...}`).

## Restrictions and limits

An unnamed template **procedure** literal, `<type T> () {}` in a body, is
a compile error: procedure templates need a name. An unnamed template
type is fine, as above.

A template procedure cannot be placed in a
[`# macro procedure`](automation.md) automation.

The implementation limits are 16 template placeholders, 64 places in a
destructuring, and 256 `when` arms in a `which`; going past one is a
compile error.

## Default values

A placeholder can have a default. It is used when the placeholder is not
filled in.

```hen
proc foo as <type T = sint> () {}

main {
    foo();          # -- T is sint
    foo<real>();    # -- T is real
}
```

Placeholders are filled **in order**. When a placeholder with a default
comes before one without, giving one type would fill the defaulted one
and leave the other empty: a compile error. Name the one meant:

```hen
proc foo as <type T = sint, type K> () {}

main {
    foo<real>();          # -- compile error: K has no type
    foo<.K=real>();       # -- K is real, T is sint
    foo<real, real>();    # -- both are real
}
```

### Naming the placeholder

To say exactly which placeholder is being set, name it:

```hen
proc foo as <T = sint, K = sint> () {}

main {
    foo<.T=real>();
    foo<.K=real>();
}
```

## Limiting a placeholder

An attribute in front of the placeholder limits it to a **kind** of type.
A call with any other type is a compile error, at the call. `<T>` alone
accepts any type.

### Kinds of types

| Written | Accepts |
|---------|---------|
| `<@(.base) type T>` | base types only: no pointers, no arrays, no resource markers |
| `<@(.array) type T>` | arrays only: `[n T]`, `[? T]` |
| `<@(.arrptr) type T>` | pointers to arrays only: `^[n T]`, `^[? T]` and their `Raw` forms |
| `<@(.res) type T>` | [resources](resources.md) only: `%` types, implicit ones, objects, and `Raw<%T>` |
| `<@(.resptr) type T>` | resource pointers only: `%^T` and `Raw<%^T>` |
| `<@(.ptr) type T>` | pointers only: `^T` and `Raw<^T>` |
| `<@(.sint) type T>` | signed integers only: `s008` to `s064`, and `sint` |
| `<@(.uint) type T>` | unsigned integers only: `u008` to `u064`, and `uint` |
| `<@(.real) type T>` | reals only: `r032`, `r064`, and `real` |
| `<@(.num) type T>` | any number: short for `.sint, .uint, .real` |
| `<@(.bool) type T>` | booleans only: `bool`, and the `b` types |
| `<@(.data) type T>` | data only: `data`, and the `d` types |
| `<@(.not(.res)) type T>` | any type that is not a resource, implicit ones included |
| `<@(.num, .not(.sint)) type T>` | `.not(...)` takes kinds away: a number that is not signed. With only `.not(...)`, any type but those. |
| `<@(.container) type T>` | structs, unions, arrays and objects: anything with members or elements |
| `<@(.struct) type T>` | structs only |
| `<@(.union) type T>` | unions only |
| `<@(.enum) type T>` | enums only |
| `<@(.macro_obj) type T>` | [objects](object.md) only: types declared with `# macro object` |
| `<@(.proc) type T>` | procedure values or non-pointer procedure types (not `proc<...>`) |
| `<@(.procptr) type T>` | procedure pointers only: `proc<...>` |
| ``<@(.proc=`(sint) sint`) type T>`` | a procedure of that signature, as a code string |
| ``<@(.procptr=`(sint) sint`) type T>`` | a procedure pointer of that signature, as a code string |
| `<@(.raw) type T>` | only types explicitly written `Raw<T>` |

`.container` takes in objects too. Their private fields stay private:
a template reaches only what is `# .public`.

Several kinds combine, and a type of **any** of them is accepted:

```hen
proc twice as <@(.not(.res)) type T> (T x) Pair<T> { return {x, x}; }
proc scale as <@(.num) type T> (T x) T { return x * 2; }
proc first as <@(.array) type T> (T a) { ... }           # -- [4 sint], [20 data], ...: a length known while compiling
proc keep as <@(.base, .array, .res) type T> (T a) { ... }
```

Inside the body, `T is @(.res) type` asks which kind `T` was given
([Testing names](compile_time.md#testing-types-is)), so one template can
do different things for different kinds.

## Templates inside a procedure

A template can be declared inside a procedure, as a
[nested procedure](procedure.md#nested-procedures) or a type can. Its name
is seen below it, in its scope only.

```hen
proc demo as () {
    proc twice as <@(.num) type T> (T x) T { return x * 2; }
    type Pair as <type T> struct { T a; T b; };

    Pair<sint> p = {twice(2), twice(3)};
}
```

A template made inside a procedure reaches nothing of the procedure
around it. Unlike other nested procedures, that includes its constants:
it is made apart from the procedure, once for each set of types it is
given. Pass what it needs.

[Procedure automations](automation.md) and
[objects](object.md) can be declared inside a procedure too, and are seen
below them in their scope.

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
