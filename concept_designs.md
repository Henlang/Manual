redesign macro object implementation

no more

`Book b = (5)`

It is now

`Book b = Book(5);`

can use var to reduce redundancy

`var b = Book(5);`

cast is now `Book(5)`

---

We can discard of `Var`. just have `var`

---

Will this clean up syntax design?

should type cast be `()` and not `{}` any more

`sint(7)` and not `sint{5}`

---

i guess we no longer use `{}` for grouping? use `()`?

`@(.wrpv)(m + n)` or `@(.wrpv){m + n}`