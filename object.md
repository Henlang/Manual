# Object Automations

An object automation ties data to the procedures that act on it, and ties
setting it up to taking it down. It is declared with `# macro object`.

```hen
# macro object Booking
{
    sint x;                        # -- private: only Booking's procedures see it

    # .public proc foo as () {
        x = 5;                     # -- x of the object foo was called on
    }
}

main {
    Booking b = Booking();                # -- set up
    b.foo();
}                                  # -- end of the scope: taken down
```

It looks like a class, but it is not one. There is no inheritance and no
polymorphism: which procedure a call runs is always decided while
compiling. Under the hood the fields are a [struct](struct.md), and each
procedure takes a share of it.

## States: init and quit

An object is set up by an **initializer**, `.init`, and taken down by its
**quitter**, `.quit`. Each pair goes in a `# .state` block:

```hen
# macro object Page
{
    %^[? data] text;

    # .state {
        .init (sint n) {
            text = @(.trust) cast(mem.alloc(cast(n * sizeof(data))));
        }

        .quit () {
            mem.release(text);
        }
    }
}

Page p = Page(5);    # -- the .init that takes a sint
```

| Rule | Why |
|------|-----|
| every `.init` has a `.quit`, in the same `# .state` block | what is set up is always taken down |
| a `.quit` takes no parameters | it runs on its own, with nothing to pass |
| the `.init`s of an object differ in their parameters | the values given pick one, as in a [procedure automation](automation.md#matching-a-call) |
| only the `.quit` of the `.init` that ran is run | an object set up one way is taken down the same way |
| a `.quit` cannot be called by hand | it runs at the end of the scope, or on `rsrc_release` |
| a `.quit` must release every resource the fields hold | the compiler checks it, as for any [resource](resources.md#every-resource-must-be-released); a macro object cannot leak a resource |

Several states are written as several `# .state` blocks.

### Making an object inside an expression

An object is always made by its type's name with the `.init`'s values in
parentheses, `Page(5)`, like a call. The same form works in a
declaration and inside an expression:

```hen
Page p = Page(5);    # -- the .init that takes a sint
var q = Page(5);     # -- var saves writing the type twice
use(Page(5));        # -- made where the value is needed
```

The object lives as long as any other value
passed this way: it moves into `use`, or is shared if `use` takes a share.

### Fields start in the initializer

A field is not set where it is declared. The `.init` sets it. An object
with no `# .state` gets one from the compiler: an `.init ()` that sets
every field to zero, as a plain variable is, and a `.quit ()` that does
nothing. With resource fields, a `.quit` must be written.

```hen
Booking b = Booking();    # -- the .init () the compiler wrote: b.x is 0
```

## Public and private

Fields and procedures are private: only the object's own procedures use
them. `# .public` in front of one lets code outside use it too.

```hen
# macro object Booking
{
    sint x;                          # -- private
    # .public sint seats;            # -- public

    proc check as () bool { return x > 0; }    # -- private

    # .public proc foo as () {
        if check() then x = 5;
    }
}

main {
    Booking b = Booking();
    b.foo();          # -- fine
    b.seats = 2;      # -- fine
    b.x = 1;          # -- compile error: x is private
    b.check();        # -- compile error: check is private
}
```

A public field marked `@(.ro)` can be read outside, but written only by
the object's own procedures:

```hen
# .public @(.ro) sint count;
```

## Calling a procedure

`b.foo()` calls `foo` with an [`rw` share](resources.md#sharing) of `b`,
made for you. Inside, the object's own fields and procedures are named
without a prefix. Another object of the same kind is named through its
own name, and its private fields can be used there too:

```hen
# .public proc bar as (@(.share_rw) Booking other) {
    other.x = x;     # -- other's x, set from this object's x
}

Booking a = Booking();
Booking c = Booking();
a.bar(rsrc_share_rw(c));
```

Passing an object moves it, as for any resource. Without
`@(.share_rw)`, `bar` would take `c` over, and quit it at its end.

## Macro procedures in an object

A [macro procedure](automation.md) can be defined within a macro object
with `# .procedure`, giving one member name to several procedures:

```hen
# macro object A {
    # .procedure baz { baz1, baz2, A.baz1 }
}
```

The listed names are the procedures a call picks from, by its parameters.
A procedure of the object itself is written with the object's name first,
as `A.baz1`. The macro procedure is a member like any other, private
unless marked [`# .public`](#public-and-private).

## Template objects

An object can be a [template](template.md): its placeholders go before its
name, written as for any template, kinds and defaults included.

```hen
# macro object <type T> Box
{
    T n;

    # .state {
        .init (T v) { n = v; }
        .quit () { }
    }

    # .public proc get as () T { return n; }
}

Box<sint> a = Box<sint>(3);
var b = Box<u008>(2);
Box c = Box<sint>(10);    # -- Box alone: the placeholders come from the value
```

| Rule | Why |
|------|-----|
| each set of types makes its own object: `Box<sint>` and `Box<u008>` are two types | as for a [struct template](template.md#type-templates) |
| `Box c = ...;` must be set from a `Box<...>` | the placeholders are taken from it; from anything else, or with no value, it is a compile error |
| a template object is declared at the top of a module | not inside a procedure |
| every rule for objects holds for each one | states, public and private, and the closed-state checks are checked once its types are filled in |

## Returning an object

An object can be returned, as any resource is: it moves to the caller. It
owns what is inside it and hands none of it out.

## A closed object

A macro object is a **closed state**:

- A resource held in an object's fields is internal: it is acquired in the
  object (`.init` or one of its procedures) and released inside it.
- No procedure of the object may return an owned resource or a container
  holding one, nor a pointer/share into internal state; no `ptr_offset`
  into internal fields and no `!(.from)` result tied to an internal
  resource.
- `rsrc_leak` is not allowed on an internal resource.
- `.quit` must leave every resource field released or empty; it may not
  leave a resource held or leak it.
- External resources passed in by the caller are not internal, and may be
  returned or handled as usual.

An object that holds only what it owns, with no shares, is tied to
nothing, and can be returned anywhere.

## An object is a resource

An object is a [resource](resources.md) even when none of its fields is.
It needs no `%` and no `rsrc_acquire`: the `.init` acquires it. Every rule
for resources holds: it moves when passed, it can be shared, and its
`.quit` runs exactly once.

```hen
Page p = Page(64);
rsrc_release(p);    # -- .quit runs now, before the end of the scope
p.foo();            # -- compile error: p was released
```

:::{seealso}
- [Procedure Automations](automation.md)
- [Resources](resources.md)
- [Compiler Instructions](compiler_instructions.md#macro)
:::
