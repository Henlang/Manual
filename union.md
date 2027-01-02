# Unions

A union holds **one** of its members at a time. All members share the same
storage. Because every member has a different type, a union value converts
implicitly to any of its member types; writing the member's name is
optional. For a tagged union the tag is checked like member access and a
wrong member aborts while running; for an `@(.untag)` union the rules are
those of reading a member (see [Leaving the tag out](#leaving-the-tag-out)).

No two members of a union may have the same type, tagged or not: a
compile error, unless one is [`@(.distinct)`](#two-members-of-one-type). No member may be `void` either: `void` is how a tagged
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

A struct or union [written in place](struct.md#unnamed-members) with no
name gives its members to the union it is in.

## Two members of one type

Write `@(.distinct)` on a member to give it a type of its own. It is stored
the same way, but no longer counts as the same type:

```hen
type Bool32 as u032;

type Value as Raw<union> {
    u032 number;
    @(.distinct) Bool32 flag;    # -- a u032 too, but its own type
};

main {
    Value v;
    v.flag = 1;                      # -- fine: a literal
    u032 n = u032(v.flag);           # -- to a u032, on purpose
    v.flag = cast(n);                # -- and back
}
```

It mixes with other types only through a conversion, as any
[distinct type](variable.md#distinct-types) does. In a tagged union, the
member is asked for by the name written there: `typeof(v) is Value.Bool32`.
It is for a number, a bool or data.

## Tagged by default

A union is **tagged**: the compiler adds a hidden `u016` tag that records
which member was last assigned, if any. That lets the compiler catch
reading the wrong member.

The tag is `0` when nothing is set (`void`). A member's id is `1` plus how
many of the union's member types sort before its own by type name, so
reordering the members keeps every id the same.

### Which member it holds

`typeof(v)` is always the union's own type. Which member it holds is
asked through the union's name: `Value.sint` is "a `Value` holding its
`sint`". Inside the branch, that member is read with no further check.
The value can auto-cast to the member's type, with or without the member
name (`v` or `v.r` where a `real` is expected). A tagged union checks its
tag like member access, and aborts while the program runs on a wrong
member:

```hen
type Value as union { sint i; real r; bool b; };

main {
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
}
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
    if has(k) then return lookup(k);    # -- holds a sint
    return void {};                     # -- holds nothing: Optional<sint>.void
}

main {
    Optional<sint> found = find(k);
    which typeof(found)
    when is Optional<sint>.sint then use(found.value);
    when is Optional<sint>.void then missing();
    ;
}
```

`void {}` says that no value is given, so the union holds no member: that
is how a procedure returns "nothing" while still returning a value. The
member is named by the type filled in, `Optional<sint>.sint`, as
`typeof(found)` is `Optional<sint>`. The compiler makes sure the empty
case is handled, and the value cannot be read without asking first.

Declared alone or with `void {}`, an optional holds nothing. Its tag is
always set, so this is never a read of unset memory:

```hen
Optional<sint> x;              # -- holds nothing; the value part is 0
Optional<sint> y = void {};    # -- holds nothing; the value part is not set
```

### Giving it a value

A value goes into a tagged union by itself. Its type picks the member, as no
two members share one:

```hen
type Color as struct { u008 r, g, b, a; };
type Pos as struct { sint x, y; };
type Shape as union { Color color; Pos pos; };

proc paint as (Color c) Shape {
    return c;                   # -- holds a Color, as {.color = c} does
}

main {
    Shape s = Pos{1, 2};        # -- holds a Pos
    s = paint({255, 0, 0, 255});
    s = void {};                # -- holds nothing
    assert(typeof(s) is Shape.void);
}
```

A number without a type must fit one member only. When it fits several, give
its type, as `s064(5)`, or name the member, as `{.count = 5}`.

Empty braces give a union with **one** member that member, empty, when it is
a struct, an array or a union:

```hen
proc blank as () Optional<Color> {
    return {};                  # -- holds a Color, all 0; void {} holds nothing
}
```

With several members, say which: `Color {}` or `{.color = {}}`. Braces with
something in them, such as `{.color = c}`, always list the union's own
members.

A member is always named by its type, which is never shared. A member
whose type is long, such as a struct written in place, is easier to test
once its type has a name:

```hen
type Add as struct { %^Expr left; %^Expr right; };
type Expr as union { sint num; Add add; };

main {
    typeof(e) is Expr.Add;    # -- e holds its Add
}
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

main {
    Expr e = {.add = {make_num(1), make_num(2)}};
    e.num = 3;                       # -- compile error: e.add still holds resources
    free_expr(e.add.left);
    free_expr(e.add.right);
    e.num = 3;                       # -- fine: e.add is empty
}
```

Through a pointer, only the tag tells what the union holds. Moving the
resource out clears the tag, so the union then holds nothing.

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

`@(.untag)` is the C layout, and an array in one has no count.
`Raw<union> { ... }` is the same, and refuses
[high-level](high_level_types.md#raw-structs-and-unions) members. A member is
written as usual. An `@(.untag)` union follows the same rules as reading a
member: it needs `@(.trust) cast`, so an implicit auto-cast without trust
is a compile error:

```hen
@(.untag) union { u032 word; [4 u008] bytes; } bits;
bits.word = 0x04030201;
[4 u008] parts = @(.trust) cast(bits);    # -- bytes of the member, on your word
```

Casting to a tagged union gives a union holding nothing (`void`) until a
member is set. An expected type that names no member is a compile error.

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
