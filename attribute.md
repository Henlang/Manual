# Attributes

Attributes attach extra information to a declaration or an expression.
They are written as `@( ... )` in front of it, and each name starts with a
dot.

```hen
@(.volatile, .register) s032 x;
```

Names are **case sensitive**: `.LEnd` and `.lend` are different names.

Some attributes take a value:

```hen
for @(.step=2) 1..10 {
}
```

Most are booleans. Writing the name alone sets it to `true`, so these are
the same:

```hen
^[data] py = @(.direct=true) ptrof("Hello World!");
^[data] py = @(.direct) ptrof("Hello World!");
```

The same shortcut works anywhere a struct member is a boolean.

## Known attributes

Each attribute is explained on the page for its topic.

### Variables and memory

| Attribute | Value | Meaning |
|-----------|-------|---------|
| `.volatile` | boolean | The value can change outside the program's control; every read and write really happens. |
| `.register` | boolean | Ask for the variable to be kept in a CPU register. |
| `.ro` | boolean | On a pointer: the data it points to is [read-only](pointer.md#constant-pointers-and-read-only-data). |
| `.direct` | boolean | On `ptrof` of a literal: point [straight into the binary](pointer.md#pointing-into-the-binary). |
| `.wrap` | boolean | On a `Number` of an integer type: [wrap on overflow](operator.md#integer-overflow) instead of aborting. |

### Resources

| Attribute | Value | Meaning |
|-----------|-------|---------|
| `.rel_proc` | procedure | The procedure that [releases](resources.md#every-resource-must-be-released) the resource: on the resource type, or on the variable beside `.auto_rel`. |
| `.from` | parameter names | On a return type: the result [depends on](resources.md#what-a-result-depends-on) these parameters. Needed only where the compiler cannot read the body: a foreign procedure or a compiled module. |
| `.auto_rel` | boolean | Release the resource at the end of its scope, with its `.rel_proc`. |
| `.borrow` | boolean | The resource is [borrowed](resources.md#borrowing-and-sharing): read only, any number at once. Required on a parameter; optional on a local. Short for `.rsrc(.borrow)`. |
| `.share` | boolean | The resource is [shared](resources.md#borrowing-and-sharing): one at a time, can write and replace. Required on a parameter; optional on a local. Short for `.rsrc(.share)`. |

### Casting

| Attribute | Value | Meaning |
|-----------|-------|---------|
| `.reduce` | boolean | Information is [lost on purpose](memory_safety.md#losing-information). |
| `.map` | boolean | [Map members](cast.md#between-structs-that-are-not-related-map) between unrelated structs. |
| `.bits` | boolean | [Keep the bits](cast.md#keeping-the-bits-bits), change the type. |
| `.trust` | boolean | [State what unknown memory is](cast.md#memory-the-compiler-knows-nothing-about-trust). |
| `.from` | type | The type to pass through on the way. |

### Procedures

| Attribute | Value | Meaning |
|-----------|-------|---------|
| `.seal` | boolean | No global variables unless passed in. See [Seal procedures](procedure.md#seal-procedures). |
| `.pure` | boolean | A mathematically pure function. See [Pure procedures](procedure.md#pure-procedures). |
| `.inline` | boolean | A request to [inline](procedure.md#asking-for-inlining) it. |
| `.noreturn` | boolean | It [never returns](procedure.md#procedures-that-never-return), and the compiler checks. |

### Types and layout

| Attribute | Value | Meaning |
|-----------|-------|---------|
| `.pack` | boolean | On a struct: [no padding](struct.md#packing-and-alignment) between members. |
| `.align` | number | On a struct: the boundary it starts on, in bytes. |
| `.untag` | boolean | On a union: [no hidden tag](union.md#tagged-by-default). |
| `.LEnd` | boolean | On `0c`: [little-endian](literal.md#text-as-numbers-0c) order. |
| `.BEnd` | boolean | On `0c`: big-endian order, the default. |

### Ranges and loops

| Attribute | Value | Meaning |
|-----------|-------|---------|
| `.step` | number | The fixed [step](loop.md#changing-the-step) of a range. |
| `.iterate` | code string | A procedure that gives a range's next value. |
| `.once` | boolean | On a `loop`: [run once](loop.md#running-at-least-once) before the first test. |

:::{admonition} To be written
:class: todo

- What attributes can be attached to: variables, struct members,
  procedures, expressions.
:::
