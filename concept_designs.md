type Value as union { sint i; real r; bool b; };    # -- tagged by default

proc show as (Value v) {
    which v
    when .i then print_int(v.i);
    when .r then print_real(v.r);
    when .b then print_int(if v.b then 1 else 0);
    ;
}

if v is .r then print_real(v.r);

i meant

```
type Value as union { sint i; real r; bool b; };    # -- tagged by default

proc show as (Value v) {
    which v
    when is sint then print_int(v.i);
    when is real then print_real(v.r);
    when is bool then print_int(if v.b then 1 else 0);
    ;
}

if v is real then print_real(v.r);
```

```
proc show as (Value v) {
    which v
    when is Value.i then print_int(v.i);
    when is Value.r then print_real(v.r);
    when is Value.b then print_int(if v.b then 1 else 0);
    ;
}
```

by name too

maybe i should do `when union is sint` to not confuse with typeof and checking types