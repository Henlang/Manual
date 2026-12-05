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

## Keeping resources out

`as not Resource` says that a placeholder cannot be a
[resource](resources.md), implicit ones and `Resource<T>` included. The
error then shows at the call, not inside the template:

```hen
proc twice as <type T as not Resource> (T x) Pair<T> { return {x, x}; }

twice(5);     # -- fine
twice(fd);    # -- compile error here: fd is a resource
```

Without it, a template that copies its placeholder fails inside, on the
line that copies.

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
