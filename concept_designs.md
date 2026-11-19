We can add, besides

`@(.direct) ptrof("Hello World");`

we can have

`"Hello World":;`

---

while technically this is allowed `Forgetting the : is not a syntax error. px = ptrof(y); stores the address of y into whatever px points to, which is almost never what you want. The compiler rejects it when the types do not match.` the compiler will give a type error "trying to assign an address to an integer" in this specific case.

---

0c"..." is one character what the ... mean here? it is 3 characters, this would give eror unless it is the unicode elipses

---

.direct value is actually boolean. `.direct=true` or `.direct=1`. However, in Hen there is a shortcut where if the struct member is a boolean then just writing the member is considered a shortcut to assigning true `.direct`

---

Procedure are small executable blocks.
```
proc foo as () : void {

}

proc bar;

proc foo as () {

}

() {}

() then;

```

A core procedure is `() {}`. The variable that holds a procedure is defined with `proc`. in the Core `()` holds the param, the return value comes after.

```
proc foo as (sint, sint) sint then return 0;
proc bar as (real a, data b) void {
    # print "bar procedure";
}
```
procedure param and return value can be void without explicitly writing `void`.
Parameters can be unnamed with only the type specified. 

```
proc foo as (sint, real, data)
{
    $1 = 10;
    $2 = 5.0;
    $3 = 5;
}
```

You can access named parameters with `$` indices.  

The first parameter starts with 1. The first return value starts with 0.

```
proc foo as (sint, real, data) bool
{
    $1 = 10;
    $2 = 5.0;
    $3 = 5;
    $0 = true;
}
```

You can label return values and refer to it in code.

```
proc foo as () sint a {
    a = 20;
}
```

`return` is not required if procedure return value is void or return value is assigned via `$` index or named variable.

```
proc a as () sint then return 0;
proc b as () sint then $0 = 0;
proc c as () sint z then z = 0;
```

Defining signature only:

`proc foo as ();` no `{}`.

Question: is the `as` too much should i do `proc foo ();`?

unnamed proc 
```
() {
    sint x = 12;
}(); # -- runs the procedure
```

Functional Programming / Pure Procedure

```
@(.pure) (sint) sint then return 0;
```

Pure procedure enforce mathematically pure function rules on the procedure.
It requires atleast one parameter and must return a single value. It can not
access or change global state including io or memory allocation.

```hen
proc double as @(.pure) (sint) sint { return $1 * 2 }
proc add25 as @(.pure) (sint) sint { return $1 + 25 }
proc sum as @(.pure) (sint, sint) sint { return $1 + $2 }

sint x = sum(add25(double(4)), 7)
```

### Piping

Pure procedures support the pipe operator `|` for left-to-right composition:

```hen
sint x = 4 | double | add25 | sum 7
# -- equivalent to: sum(add25(double(4)), 7)
``` 

Pure procedures can only call other pure procedures.

The semicolon at the end of the procedure brace during definition is optional.

## Sealing

```
@(.seal) () {}
```

A seal procedure doesn't allow the access of global variables unless they are passed as parameters.

Seal procedures can only call other seal procedures and pure procedures.

## Regular procedures

Regular procedures can call all procedure types.

##

A procedure can not be both seal and pure. it is one or the either. pure is far more strict that seal.

## Coroutine

```
coroutine () {};
```

A coroutine is a procedure that saves it state. It is a high level procedure.
That means what you see is not not necessarily what you get, there are things that operate behind the scene. `coroutine` is a keyword and it is paired with the keyword `yield`.

```
proc foo as coroutine (sint a, sint b) sint {
    yield 1;
    yield 2;
    yield 3;
    return 4;
}
```
each call to `yield` saves the state. a call to `return` resets the state.

undefined: i need to update the design to answer the following questions:
- what happens if the coroutine is global and being call by multiple threads
- should the coroutine state be global and shared or local

