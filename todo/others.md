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

## A code string type

Code that is generated but not run is a code string, written in
backticks. Giving it a type lets procedures take and return it.

```hen
proc pick as @(.pure) () codestring {
    return `rsrc_borrow(a)`;
}
```

Open: the name: `codestring`, `codestr`, `cdstr` or `srcstr`.

## Asking about types and attributes

| Command | Gives |
|---------|-------|
| `has` | whether a type or value meets a requirement; used by templates |
| `memberof` | whether something is a member: of a struct, union, enum, or a list of attributes |
| `attrof` | the attributes of a variable or value |

```hen
proc pick as @(.pure) <T has.type(`%` or `Resource`)> (T a) codestring {
    if a has.attr(`.borrow`) then return `a`;
    return `rsrc_borrow(a)`;
}

memberof(attrof(x), `.borrow`);    # -- whether x is marked .borrow
```

## Built-in tests

Tests written next to the code, as Zig's `test`, run by the compiler on
request and left out of the program.

```hen
proc add as (sint a, sint b) sint { return a + b; }

test "add" {
    assert(add(2, 3) == 5);
}
```

Open: the keyword, how a test is run and reported, and whether a failed
test is an error or an abort.

## Parameter and return context

Extra information on a parameter or the return value, apart from its
attributes:

```text
proc foo as (sint a !(.in)) sint !(.out) {}
```

Open: what goes in it, how it differs from `@( )`, and the spelling. `!`
is free since negation is `not` only; `!(.out)` once meant an
out-parameter for a resource.

## Redesigning `# code`

[`# code`](../compiler_instructions.md#code) is waiting for a redesign;
what is settled and what is open is in
[Design Notes](../design_notes.md#the-code-instruction).
