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

## Known attributes

| Attribute    | Value  | Meaning |
|--------------|--------|---------|
| `.volatile`  | none   | The value can change outside the program's control. Every read and write must really happen. |
| `.register`  | none   | Ask the compiler to keep the variable in a CPU register. |
| `.track`     | string | Track the value as a [resource](#tracking-resources). |
| `.free`      | string | Shortcut for `.track` when the value must be freed. |
| `.direct`    | none   | On `ptrof` of a literal: point straight into the binary, with no copy. See [Pointers](pointer.md#pointing-into-the-binary). |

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
- What attributes can be attached to (variables, struct members, functions,
  expressions).
:::

:::{seealso}
- [Pointers](pointer.md) for `.direct`.
- [High-Level Types](high_level_types.md) for tracking that continues at
  runtime.
:::
