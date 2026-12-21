# Comments

Every comment starts with `# --`.

:::{note}
A lone `#` starts a [compiler instruction](compiler_instructions.md), such as
`# import`. The `--` is what makes it a comment.
:::

## Line comment

Runs to the end of the line.

```hen
# -- Line comment
s032 x;    # -- also fine after code
```

## Multiline comment

Opens with `# -- [[` and closes with `# -- ]]`.

```hen
# -- [[
    Multiline comment
# -- ]]
```

## Documentation comments

Documentation comments describe your code. Tools can extract them to build
reference documentation.

| Marker    | Documents                         |
|-----------|-----------------------------------|
| `# -- !`  | the item that comes **after** it  |
| `# -- !<` | the item that comes **before** it (trailing) |
| `# -- !^` | the module the file is (at the top level only) |

### Line documentation

```hen
# -- ! Line documentation
s032 width;
```

### Trailing line documentation

```hen
s032 height;    # -- !< Trailing line documentation
```

### Multiline documentation

```hen
# -- ! [[
    Multiline documentation
# -- ! ]]
```

### Trailing multiline documentation

```hen
# -- !< [[
    Trailing multiline documentation
# -- !< ]]
```

### Module documentation

`# -- !^` documents the module itself. It is a line or a block, and may
stand anywhere at the top level of the file. A module may have several:
they combine, in order, into one module documentation.

```hen
# -- !^ [[
    Shapes: areas and edges.
# -- ]]
```

Editors show it on the module's name: hovering an imported module, and the
module in completion. It is not the doc of the item after it. `# -- !^`
anywhere else (in a body, a struct, an enum) is an error.

:::{tip}
On the **closing** line, the `!`, `!<` or `!^` marker is optional. Both of
these are valid:

```hen
# -- ! [[
    Closed with the marker.
# -- ! ]]

# -- ! [[
    Closed without it.
# -- ]]
```
:::

## Summary

| Syntax                      | Kind                               |
|-----------------------------|------------------------------------|
| `# -- text`                 | line comment                       |
| `# -- [[` … `# -- ]]`       | multiline comment                  |
| `# -- ! text`               | line documentation                 |
| `# -- !< text`              | trailing line documentation        |
| `# -- !^ text`              | module line documentation          |
| `# -- ! [[` … `# -- ]]`     | multiline documentation            |
| `# -- !< [[` … `# -- ]]`    | trailing multiline documentation   |
| `# -- !^ [[` … `# -- ]]`    | module multiline documentation     |

:::{seealso}
[Compiler Instructions](compiler_instructions.md) for the other uses of `#`.
:::
