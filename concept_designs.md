Numbers
1. Overflow in a release build for plain integers: the manual says "unchecked", with no further rule. Number and @(.wrpv) are defined.
2. Plain division by zero in a release build: "whatever the hardware does".
3. Mixing signed and unsigned: the manual's current rule stands (u032 + s032 gives s032, checked in debug). The stricter Zig rule was never adopted.
4. An integer assigned to a bool: whether bool b = 2; is allowed.

Pointers and memory
5. Pointer origins @(.bin), @(.stack), @(.heap): the marks exist, but not what each one allows or forbids.
6. An auto-dereferenced struct member (^sint count^;): when it gets its address.
7. When an owner is free again: after its shares' last use, or at the end of their scope.
8. Handles: whether they're still needed, now that shares do the linking.

Types and templates
9. Template defaults: what foo<real>() sets when a defaulted placeholder comes before one without a default. "Follow the order" is the rule; what that means for this case isn't written.
10. Enum duplicates: whether the compiler rejects an enum of structs with two equal values, by running the match procedure on them.
11. is with struct, union, enum, proc and label as kinds: the book uses them, but you never confirmed them.
12. Casts: a full list of which invalid casts are compile errors and which abort.

Compile-time code
13. The dropped branch of a # run if: whether it's type-checked or only parsed.
14. Which compiler pass resolves # run if.
15. # run on loops, inserting code once per pass.
16. Partial code in a cdstr: whether a code string may open a block or string it doesn't close.

Tooling
17. Tests: how they're run and how results are reported.
18. Error.code: the book keeps it; you never confirmed it.

Left on purpose
19. Thread safety: threads can be written, but nothing is promised.
20. The standard library: comes with the compiler.
21. A formal grammar.
22. Inline assembly and inline C: not planned.
23. Exporting templates to C through generated C macros: maybe later. For now it's a compile error.

Items 1–4 and 7 are the ones a compiler can't do without. Pin those down before writing it.