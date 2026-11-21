a. Loops. There is no while, for, break or continue. This is the biggest gap.
b. Operators. They are used in examples but never defined, including the bitwise ones and precedence.
c. Integer overflow. Does it wrap, trap, or something else?
d. Procedure pointers, for callbacks and driver tables.
e. Atomics and memory fences, which drivers need even without data-race safety.
f. Exporting and calling conventions. # import label brings labels in, but nothing yet sends them out to C.
g. Variadic procedures, to call printf-style C functions.
h. Interrupt handlers and section placement.
i. Bit fields.
j. alignof and byte order.
k. Runtime read-only values, like a const char * parameter.