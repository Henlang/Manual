```
%sint current = sopen();

loop more() {
    sclose(current);       # -- moved out
    current = sopen();     # -- and filled again before the next pass
}

sclose(current);
```

casting to `Resource` would be needed to avoid compile error

what u think of adding this new feature. change a variable type (casting in the background) to its highlevel type just for a scope. (casting to the same name)

```
%sint current = sopen();

loop more() {
    Resource: current;     # -- cast to highlevel type
    sclose(current);     
    current = sopen();   
    # -- cast back at the end of scope, any error is caught
}

sclose(current);
```

```
%sint current = sopen();

loop more() {
    Var: current;     # -- can use Var too
    sclose(current);     
    current = sopen();   
}

sclose(current);
```



---


1. define Allocator
2. define HeapAllocator
3.  define StackAllocator
4.  define ArenaAllocator
5.  testing
6.  parameter automations
7.  infertype
8.  codestring
9.  `# code`
10. Clean up attributes
11. Clean up keywords
12. Clean up compiler instructions
13. resource management

