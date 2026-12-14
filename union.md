# Unions

A union holds **one** of its members at a time. All members share the same
storage.

No two members of a union may have the same type, tagged or not: a
compile error. No member may be `void` either: `void` is how a tagged
union says it holds nothing, so it is never a member. A tagged union can
hold a
[resource](resources.md#arrays-and-structs); an untagged one cannot.

```hen
union {
    s032 a;
    s064 b;
};
```

Members can be unnamed, like struct members:

```hen
union {
    real _;
    sint _;
} x;

union {    # -- short form
    real;
    sint;
} y;
```

## Tagged by default

A union is **tagged**: the compiler adds a hidden field, as small as
possible, that records which member was last assigned, if any. That lets
the compiler catch reading the wrong member.

### Which member it holds

`typeof(v)` is always the union's own type. Which member it holds is
asked through the union's name: `Value.sint` is "a `Value` holding its
`sint`". Inside the branch, that member is read with no further check:

```hen
type Value as union { sint i; real r; bool b; };

typeof(v) is Value;         # -- true
typeof(v) is Value.sint;    # -- true, if sint was the last member set
typeof(v) is Value.void;    # -- true, if nothing has been set yet
typeof(v) is sint;          # -- false: v is a Value

if typeof(v) is Value.real then print_real(v.r);

which typeof(v)
when is Value.sint then print_int(v.i);
when is Value.real then print_real(v.r);
when is Value.bool then print_int(if v.b then set 1 else set 0);
when is Value.void then;                 # -- no member yet
;
```

A tagged union starts with **no member**, as every variable starts at
zero: `Value.void` until a member is assigned.

### A value that may be missing

A tagged union with one member is an **optional**: it holds the value,
or nothing. Hen needs no separate optional type; a
[template](template.md#type-templates) makes one for any type:

```hen
type Optional as <type T> union { T value; };

proc find as (Key k) Optional<sint> {
    if has(k) then return {.value = lookup(k)};    # -- holds a sint
    return {};                                     # -- holds nothing: Optional<sint>.void
}

Optional<sint> found = find(k);
which typeof(found)
when is Optional<sint>.sint then use(found.value);
when is Optional<sint>.void then missing();
;
```

`{}` lists no parts, so the union holds no member: that is how a
procedure returns "nothing" while still returning a value. The member is
named by the type filled in, `Optional<sint>.sint`, as
`typeof(found)` is `Optional<sint>`. The compiler makes sure the empty
case is handled, and the value cannot be read without asking first.

A member is always named by its type, which is never shared. A member
whose type is long, such as a struct written in place, is easier to test
once its type has a name:

```hen
type Add as struct { %^Expr left; %^Expr right; };
type Expr as union { sint num; Add add; };

typeof(e) is Expr.Add;    # -- e holds its Add
```

`typeof(v) is Value` is known while compiling. Which member it holds is
read from the tag while the program runs.

### Resources in a tagged union

A tagged union knows which member it holds, so it can hold a resource.
The union is then a resource too: it moves, is shared, and must be
released like one. Writing another member over a full resource member
would lose it, so it is a compile error, or an abort when the member is
known only while running. Move it out first:

```hen
type Add as struct { %^Expr left; %^Expr right; };
type Expr as union { sint num; Add add; };

Expr e = {.add = {make_num(1), make_num(2)}};
e.num = 3;                       # -- compile error: e.add still holds resources
free_expr(e.add.left);
free_expr(e.add.right);
e.num = 3;                       # -- fine: e.add is empty
```

An `@(.untag)` union cannot hold a resource at any level: it does not
know which member it holds.

### Leaving the tag out

`@(.untag)` leaves the tag out. Then the union is exactly as big as its
largest member, like a C union, and keeping track is up to you.

```hen
@(.untag) union {
    real _;
    sint _;
} x;
```

:::{warning}
In an untagged union, writing one member overwrites the others. Only read
the member you last wrote.
:::

:::{tip}
Use `@(.untag)` for unions shared with C code or laid over hardware
registers, where the layout must be exact.
:::

:::{seealso}
- [Structs](struct.md)
- [Resources](resources.md)
- [Attributes](attribute.md) for `.untag`.
:::
