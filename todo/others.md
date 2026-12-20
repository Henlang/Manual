# Other Ideas

:::{admonition} Under consideration
:class: todo

Ideas, not part of Hen. Any of them may be dropped or reworked.
:::

## Asking about types and attributes

| Command | Gives |
|---------|-------|
| `memberof` | whether something is a member: of a struct, union, enum, or a list of attributes |
| `attrof` | the attributes of a variable or value |

```hen
memberof(attrof(x), `.borrow`);    # -- whether x is marked .borrow
```
