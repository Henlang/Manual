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

Attribute names are **case sensitive**: `.LEnd` and `.lend` are
different names.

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
^[data] py = @(.direct=true) ptrof("Hello World!");
^[data] py = @(.direct=1) ptrof("Hello World!");
^[data] py = @(.direct) ptrof("Hello World!");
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
| `.pack`      | boolean | On a struct: no padding between members. See [Complex Types](struct.md#packing-and-alignment). |
| `.align`     | number  | On a struct: the boundary it starts on, in bytes. |
| `.untag`     | boolean | On a union: no hidden tag; you track the member in use. See [Complex Types](union.md#tagged-by-default). |
| `.step`      | number  | On a range: the fixed step. See [Ranges](range.md#changing-the-step). |
| `.iterate`   | code string | On a range: a procedure that gives the next value from the current one. See [Ranges](range.md#the-explicit-form). |
| `.once`      | boolean | On a `loop`: run the body once before the first test. See [Loops](loop.md#running-at-least-once). |
| `.wrap`      | boolean | On an integer: wrap on overflow instead of aborting. See [Operators](operator.md#integer-overflow). |
| `.ro`        | boolean | On a pointer: the data it points to is read-only. See [Pointers](pointer.md#constant-pointers-and-read-only-data). |
| `.reduce`    | boolean | On `cast`: information is lost on purpose. See [Memory Safety](memory_safety.md#losing-information). |
| `.inline`    | boolean | On a procedure: a request to inline it. See [Procedures](procedure.md#asking-for-inlining). |
| `.noreturn`  | boolean | On a procedure: it never returns, and the compiler checks. See [Procedures](procedure.md#procedures-that-never-return). |
| `.LEnd`      | boolean | On `0c`: little-endian order, the first character in the lowest byte. See [Literals](literal.md#text-as-numbers-0c). |
| `.BEnd`      | boolean | On `0c`: big-endian order, the default. |
| `.leak`      | boolean | On a resource: it is not freed, on purpose. See [Tracking resources](#a-resource-that-is-not-freed). |
| `.override`  | boolean | In an automation: replaces the part it inherited. See [Automations](automation.md#building-on-another-automation). |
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

### A resource that is not freed

Not every resource has to be freed. A pointer into the binary, for
example, never is. A resource that **must** be freed and never is makes the
program [abort](error_handling.md#aborts).

To say on purpose that a resource is not freed, mark it `@(.leak)`:

```hen
@(.leak) ^void table = mem.alloc(4096);    # -- lives until the program ends
```

:::{admonition} Design note
:class: design

When exactly the abort happens, and whether the compiler can report it
earlier, is still open. See [Design Notes](design_notes.md#open-questions).
:::

### The free shortcut

Freeing is the most common case, so it has a shortcut. This is the same as
the example above:

```hen
@(.track, .free="sfree")
sint x = 0x0005;

sfree(x);
```

:::{admonition} To be written
:class: todo

- The full list of `.track` settings.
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
