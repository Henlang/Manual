1. Going to a smaller type, like s016 x = some_s032; or sint i = 2.7;. Is it automatic, or does it need cast? The rules so far only cover going up.
2. How arrays and structs are passed to procedures. By copy or by address, and can the procedure change the caller's array?
3. Integer division. Does -7 / 2 give -3 or -4, and what does dividing by zero do?
4. == on structs.
5. main's arguments and exit code.
6. Module variables set by a call, like sint x = foo(); at the top of a module.

Please check

- Unsigned to signed can change the value. A large u032 doesn't fit in an s032. Either u032 + s032 gives s064, or the debug overflow check catches it. Which do you want?
- Same width, different signs. I read u032 + s016 as "larger first, then signed", giving s032. Is that right?
- Pointer to integer: I wrote it as u064 n = cast(p:); and ^sint q: = cast(n);.
- Pointer difference: does p: - q: count in bytes, like offset, or in elements, like C?

These are new open questions 87–96, along with the six detail items above and reaching an element as y[2][5].

---

When passing pointer address it requires wrap in bracket if it is an option in ternary operator. optional everywhere else.
```
sint s;
^sint p := ptrof(s);
^sint q := (p:); # -- optional wrap
proc foo as (^sint p) {

};

foo((p:)); # -- optional wrap
^sint x = true ? (p:) : (q:); # -- required wrap
``` 