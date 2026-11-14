# Comments

Every comment starts with `# --`.

:::{note}
A lone `#` starts a [compiler instruction](compiler_instructions.md), such as
`# include`. The `--` is what makes it a comment.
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

:::{tip}
On the **closing** line, the `!` or `!<` marker is optional. Both of these are
valid:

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
| `# -- ! [[` … `# -- ]]`     | multiline documentation            |
| `# -- !< [[` … `# -- ]]`    | trailing multiline documentation   |

:::{seealso}
[Compiler Instructions](compiler_instructions.md) for the other uses of `#`.
:::
