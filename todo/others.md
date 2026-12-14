# Other Ideas

:::{admonition} Under consideration
:class: todo

Ideas, not part of Hen. Any of them may be dropped or reworked.
:::

## InferType

A built-in type that tells the compiler to pick the type from the value
given.

```hen
___hen_builtin_command rsrc_acquire: ( InferType );

proc A as <T=InferType> (T b) T { return b; }

A(5);    # -- the compiler picks T from 5
```

Open: whether a template should infer `T` from its arguments anyway, with
`InferType` not needed.

## Asking about types and attributes

| Command | Gives |
|---------|-------|
| `has` | whether a type or value meets a requirement; used by templates |
| `memberof` | whether something is a member: of a struct, union, enum, or a list of attributes |
| `attrof` | the attributes of a variable or value |

```hen
proc pick as @(.pure) <T has.type(`%`)> (T a) cdstr {
    if a has.attr(`.borrow`) then return `a`;
    return `rsrc_borrow(a)`;
}

memberof(attrof(x), `.borrow`);    # -- whether x is marked .borrow
```

## Parameter and return context

`!( )` is now in the book as a [context](../attribute.md#context), with
`.from` and `.nullcheck`. Open: what else goes in it.

## Run-time templates

A template is made from its source, once for each set of types, while
compiling. A module's exported procedure cannot be a template for code
that has only its declaration, so today it takes a pointer:
`proc print as (@(.ro) ^[? data] text)`.

A run-time template would work without the source: the call passes some
internal state with each value, such as its type and length, and the
procedure tracks what it was given. One compiled procedure would then
take any array, as a template does.

Open: what the state holds, how it is passed, and what it costs.
