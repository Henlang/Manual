# Compile-Time Code

Some work happens while the program **compiles**, not while it runs. It
costs nothing in the finished program.

| Task | Tool |
|------|------|
| Name constants and types | [`as`](variable.md#constants), [`type`](variable.md#type-names) |
| Ask about a type or a value | [`sizeof`, `typeof`, `alignof`, `countof`, `offsetof`](#asking-about-types) |
| Test a type | [`is`](#testing-types-is) |
| Run a procedure | [`# run`](#running-a-procedure-run) |
| Choose which code is compiled | [`# run if` and `# code`](#generating-code-code) |
| Give several procedures one name | [Procedure Automations](automation.md) |
| Test code, and check it with `assert` | [Tests and Asserts](testing.md) |

## Asking about types

| Keyword | Gives |
|---------|-------|
| `sizeof(x)` | the size of a type or value, in bytes |
| `typeof(x)` | the type of a value |
| `alignof(T)` | the alignment of a type, in bytes |
| `countof(x)` | the number of elements in an array |
| `countof<d032>(x)` | the same, counted in elements of `d032` |
| `offsetof(T.m)` | the byte offset of a member or element |
| `strof(x)` | the name of a type or variable, as a string |

### offsetof

`offsetof` gives the **byte offset** of a member or element from the start
of its type or variable, as C's `offsetof` does.

```hen
type Foo as struct {
    sint a;
    real b;
    sint c;
};

offsetof(Foo.a);       # -- 0

[10 sint] a;
offsetof(a.[3]);       # -- 3 * sizeof(sint)
```

Members (`.name`), elements (`.[3]`) and inherited types (`.Pos`) chain as
far as needed:

```hen
type Bar as struct {
    sint id;
    Foo foo;
    [8 sint] list;
};

offsetof(Bar.foo.c);       # -- c inside the member foo
offsetof(Bar.list.[5]);    # -- element 5 of the member list
offsetof(Dim.Pos.x);       # -- x, through the inherited Pos
```

`offsetof` is worked out while compiling and gives a `u064`, in bytes.
An element's index must be known while compiling, and inside the array.
A bit field that does not start on a byte has no byte offset: asking for
one is a compile error.

`offsetof` gives a number. [`ptr_offset`](pointer.md#pointer-arithmetic)
gives a pointer.

### strof

`strof` gives the name of a type or a variable as a string, worked out
while compiling. A built-in type gives its own name. Anything you declare
gives its [full name](module.md#naming-a-project): its owner, the
project, the module, then the name, so that two things named alike in
different places never match:

```hen
type Apple as struct {};
sint x;
Apple a;

strof(sint);     # -- "sint"
strof(Apple);    # -- "com.example.graphics.shapes.Apple"
strof(x);        # -- "com.example.graphics.shapes.x"
strof(a);        # -- "com.example.graphics.shapes.a"
```

A string from `strof` carries the `.strof` attribute. Only `strof` can
give it: writing `.strof` by hand is a compile error. An
[`Interface`](high_level_types.md#interface) records a hash of this name
as its type id.

## Testing types: is

`is` asks **what type** something is. It always tests a type: a type's
name, a template placeholder, or `typeof(x)` for a value. Values are
compared with `==`; `is` is only for types.

```hen
sint x;
sint y as 5;

typeof(x) is sint;        # -- true
typeof(y) is sint;        # -- true: whether y is a constant is an attribute
```

Whether a value is a constant is not part of its type: ask
[`attrof`](#attributes-attrof-and-consistof).

A type name that is not [distinct](variable.md#distinct-types) is only
another name, so it matches what it names, both ways. A distinct type
matches only itself:

```hen
type Point3 as Vec3;
@(.distinct) type Meters as r064;

Point3 p;
Meters m;

typeof(p) is Vec3;        # -- true: Point3 is Vec3
typeof(m) is Meters;      # -- true
typeof(m) is r064;        # -- false: Meters is distinct
```

[Type defaults](platform.md#type-defaults) are names too: where `sint` is
`s032`, `typeof(x) is s032` is true for a `sint`. Test the default,
`typeof(x) is sint`, for an answer that is the same on every platform.

### Kinds of types

A type is tested against a [kind of type](template.md#kinds-of-types)
as in a template: an attribute in front of `type`. Plain `type` matches
every type; with an attribute, only that kind:

```hen
typeof(x) is type;               # -- true: every type
typeof(x) is @(.sint) type;      # -- true
typeof(x) is @(.res) type;       # -- false
typeof(b) is @(.proc) type;      # -- true for a procedure b
sint is @(.num) type;            # -- true: a type's own name
```

Inside a template, that lets one body do different things for different
kinds:

```hen
proc vec_clear as <type T> (@(.share_rw) Vec<T> v) {
    # run if T is @(.res) type {
        # code `for v.items^ -> T x { release(x); }`;
    }
    v.len = 0;
}
```

### Whether a name exists: declareof and defineof

Both ask about a name **where they are written**: only names visible in
that scope count.

| Asks | True for |
|------|----------|
| `declareof(x)` | anything named `x` that is visible here: declared in this module, [imported](module.md), or a [`--define`](platform.md#a-command-file) from the build |
| `defineof(x)` | only an `x` defined in this module, not imported; a `--define` counts too, since it is defined for the whole project |

```hen
# import module "io" as io;
sint x;

declareof(x);             # -- true
defineof(x);              # -- true: x is defined here
declareof(io.print);      # -- true: imported
defineof(io.print);       # -- false: defined in another module
defineof(LOG);            # -- true when the build has --define LOG
not declareof(w);         # -- true: there is no w

proc foo as () {
    sint y;
    declareof(y);         # -- true
}
declareof(y);             # -- false: y is not visible here
```

### Attributes: attrof and consistof

`attrof(x)` gives the attributes of `x`, filled in ones included, and
`consistof` asks whether a list holds something. Together they ask about
anything an attribute says. A constant, bound with `as`, carries
`.const`:

```hen
sint x;
sint y as 5;

consistof(attrof(x), ".const");    # -- false: x can change
consistof(attrof(y), ".const");    # -- true
```

`which` tests types and kinds with `when is`:

```hen
which typeof(x)
when is sint {}
when is real {};
```

`is` is answered while compiling, with one exception: which member a
[tagged union](union.md#which-member-it-holds) holds,
`typeof(v) is Value.sint`, is read from its tag while the program runs.
`typeof(v)` itself is always the union's type.

## Running a procedure: run

`# run` runs code while compiling.

```hen
# run bar();
```

`# run` can also give a value. At the top of a module, values must be
known while compiling, so this is the only way to set a module variable
with a procedure:

```hen
sint x = # run foo();    # -- foo runs while compiling
sint y = foo();          # -- compile error at the top of a module
```

The procedure must be one the compiler can resolve completely.

`# run` is a demand. Without it, the compiler may still run a simple
procedure while compiling, on its own.

In front of an `if` or a `which`, `# run` runs it while compiling, to
choose which code goes into the program: see
[Generating code](#generating-code-code).

## Generating code: code

`# code` **inserts code** into the program, where it is written. The code
is a [code string](literal.md#code-strings), a `cdstr`: written between
backticks, or held in a `cdstr` known while compiling.

```hen
# code `sint x = 40;`;

cdstr s = `x += 2;`;
# code s;
```

On its own, `# code` always inserts. To choose which code goes in, run an
`if` or a `which` while compiling, and put `# code` inside it.

### Choosing code: run if

`# run` in front of an `if` runs the `if` while compiling. Only the branch
taken is part of the program; the other is dropped, as if it had never
been written:

```hen
# run if declareof(x) {
    # code `x = 5;`;
} else {
    # code `sint x;`;
}
```

The condition must be something the compiler can resolve completely: a
constant, a [feature enum](platform.md#feature-enums), an
[`is` test](#testing-types-is), or a procedure it can run.

The dropped branch is read, so a typo in it is still an error, but it is
not checked any further: it may name things that do not exist on this
platform. As in Zig, the compiler works out compile-time code whenever
it is needed, in whatever order that takes.

`# run if` does not branch while the program runs. The compiler resolves
it, and the `if` **disappears**, braces and all. What is left is the
`# code` of the branch taken, and its code is inserted where the
`# run if` stood. So anything the chosen code declares is still visible
afterwards, unlike in a regular [`if` block](control_flow.md#scope). The
example above, with `x` not yet declared, leaves only:

```hen
sint x;
```

Tests combine with `and` and `not`, and generated code mixes freely with
regular code. Other compiler instructions work inside a branch too:

```hen
sint a = 1;
sint b = 2;
sint c = 3;

# run if declareof(y) {
    # code `a = b * y + c;`;
} else {
    # code `sint y = 0;`;
}

y += a;    # -- the y declared above

# run if declareof(b) and not declareof(z) {
    # code `sint z = a * b * c * y;`;
} else {
    # error "unable to define z";
}
```

Several lines of code go in a block code string:

````hen
# run if HAS_LOG {
    # code ```
        sint level = 2;
        log_start(level);
    ```;
}
````

### Repeating code: run loop

`# run` in front of a `loop` repeats it while compiling, inserting its
`# code` once each time round. It must say how many times it may go
round at most, with `.limit`; going past it is a compile error, so a
mistake cannot keep the compiler running forever:

```hen
# run .limit 25 loop x < 20 {
    # code `sum += x;`;
    x++;
}
```

### Choosing by value: run which

`which` works the same way, with the same `when` and `else` as a regular
[`which`](control_flow.md#which-and-when):

```hen
# run which MODE
    when FAST { # code `sint level = 0;`; }
    else      { # code `sint level = 2;`; }
```

### Part of an expression

`# code` can insert **part** of a statement, such as an operator. To
choose it, let a procedure give the `cdstr`, and run it while compiling:

A code string does not have to be whole: it may open a block or a string
that a later `# code` closes. What matters is that the code is whole
once everything is inserted.

```hen
proc pick_op as (bool plus) cdstr {
    if plus then return `+`;
    return `-`;
}

cdstr op = # run pick_op(PLUS);
sint x = 5 # code op 4;    # -- 5 + 4 when PLUS is true, 5 - 4 otherwise
```

### Safer than the C preprocessor

`# code` works on Hen code, not on text. Generated code is checked like any
other code: its syntax, its types and its names.

| C preprocessor trap | `# code` |
|---------------------|----------|
| A misspelt name in `#if` is quietly `0` | an unknown name is a compile error; test for it with `declareof(x)` |
| The condition knows no types: `#if sizeof(int) == 4` does not work | the condition is a Hen expression, with types, `sizeof` and procedures |
| Code is pasted as text, so `2 * X` with `#define X 1 + 1` gives `3` | code is parsed before it is placed, so it keeps its meaning |
| A macro with two statements breaks an `if` without braces | a code string is parsed where it is placed, as one piece |
| Macro names ignore scopes and collide with ordinary names | a `cdstr` is a variable, with a scope like any other |
| Errors point at the expanded text, with the wrong line | errors point at the code that was written |
| Half-written code is only noticed after expansion, if at all | every branch is parsed, even the one that is dropped |

:::{seealso}
- [Compiler Instructions](compiler_instructions.md) for every instruction.
- [Platforms and Features](platform.md#feature-enums) for testing what the
  platform has.
:::
