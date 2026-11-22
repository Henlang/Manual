# Attributes

Attributes attach extra information to a declaration or an expression. They
are written as `@( ... )` before it. Each attribute name starts with a dot.

```hen
@(.volatile, .register)
s032 x;
```

The attributes do not need a line of their own. This is the same declaration:

```hen
@(.volatile, .register) s032 x;
```

Some attributes take a value:

```hen
@(.free="sfree")
sint x = 0x0005;
```

## Switching an attribute on

Many attributes are booleans: they are either on or off. Writing the name
alone is the shortcut for setting it to `true`. These three lines are the
same:

```hen
^[data] py: = @(.direct=true) ptrof("Hello World!");
^[data] py: = @(.direct=1) ptrof("Hello World!");
^[data] py: = @(.direct) ptrof("Hello World!");
```

:::{note}
This is not special to attributes. Anywhere a struct member is a boolean,
naming the member alone sets it to `true`.
:::

## Known attributes

| Attribute    | Value   | Meaning |
|--------------|---------|---------|
| `.volatile`  | boolean | The value can change outside the program's control. Every read and write must really happen. |
| `.register`  | boolean | Ask the compiler to keep the variable in a CPU register. |
| `.track`     | string  | Track the value as a [resource](#tracking-resources). |
| `.free`      | string  | Shortcut for `.track` when the value must be freed. |
| `.direct`    | boolean | On `ptrof` of a literal: point straight into the binary, with no copy. See [Pointers](pointer.md#pointing-into-the-binary). |
| `.seal`      | boolean | On a procedure: no global variables unless passed in. See [Procedures](procedure.md#seal-procedures). |
| `.pure`      | boolean | On a procedure: a mathematically pure function. See [Procedures](procedure.md#pure-procedures). |
| `.pack`      | boolean | On a struct: no padding between members. See [Complex Types](complex_types.md#packing-and-alignment). |
| `.align`     | number  | On a struct: the boundary it starts on, in bytes. |
| `.untag`     | boolean | On a union: no hidden tag; you track the member in use. See [Complex Types](complex_types.md#tagged-by-default). |
| `.step`      | number  | On a range: the fixed step. See [Ranges](range.md#changing-the-step). |
| `.iterate`   | procedure | On a range: gives the next value from the current one. |
| `.once`      | boolean | On a `loop`: run the body once before the first test. See [Loops](loop.md#running-at-least-once). |
| `.wrap`      | boolean | On an integer: wrap on overflow instead of panicking. See [Operators](operator.md#integer-overflow). |
| `.ro`        | boolean | Read-only while the program runs. Applies to what follows: `@(.ro) ^data` the pointer, `^@(.ro) data` the data. See [Procedures](procedure.md#read-only-parameters). |
| `.inline`    | boolean | On a procedure: a request to inline it. See [Procedures](procedure.md#asking-for-inlining). |
| `.noreturn`  | boolean | On a procedure: it never returns, and the compiler checks. See [Procedures](procedure.md#procedures-that-never-return). |
| `.override`  | boolean | In an automation: replaces the part it inherited. See [Automations](automation.md#building-on-a-built-in-allocator). |
| `.from`      | string  | On `cast`: the type to pass through. See [Casting](cast.md#changing-how-a-cast-is-done). |
| `.type`      | string  | On `cast`: the kind of cast, such as `"bitcasting"`. See [Casting](cast.md#changing-how-a-cast-is-done). |

## Tracking resources

A **resource** is something the compiler tracks for you during compilation,
such as a handle that must be released. [Pointers](pointer.md) and
[static arrays](array.md#what-the-compiler-tracks) are tracked this way
automatically. `.track` asks the compiler to track a value of your own.

```hen
@(.track="req_free=1;proc_free=sfree;")
sint x = 0x0005;

sfree(x);
```

The value of `.track` is a list of settings, each ending with `;`.

| Setting | Meaning |
|---------|---------|
| `req_free=1` | the value must be freed |
| `proc_free=sfree` | the procedure that frees it is `sfree` |

### The free shortcut

Freeing is the most common case, so it has a shortcut. This is the same as
the example above:

```hen
@(.free="sfree")
sint x = 0x0005;

sfree(x);
```

:::{admonition} To be written
:class: todo

- The full list of `.track` settings.
- What the compiler reports when a resource is not freed.
:::

:::{note}
`.track` replaces the earlier `.rsrcprof` attribute and the `rsrc` type.
:::

:::{admonition} To be written
:class: todo

- The full list of attributes.
- What attributes can be attached to (variables, struct members,
  procedures, expressions).
:::

:::{seealso}
- [Pointers](pointer.md) for `.direct`.
- [Procedures](procedure.md#kinds-of-procedure) for `.seal` and `.pure`.
- [High-Level Types](high_level_types.md) for tracking that continues at
  runtime.
:::
