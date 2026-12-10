macro interface:

1. Make it a resource. yes by default
2. Pair each init with its quit by signature.
3. rename to # macro object
4. call shape. Is it a.alloc(4). auto share rw self

replace `# .field` and `# .method` with `# .public`
```
# macro object Booking 
{
    sint x; # -- auto initialization is not done here
    # -- without init define the compiler defines a default one for you.
    # -- auto-initialization is only done in initializer

    # -- without this marker this
    # .public proc foo as () {
        x = 5; # -- auto self
    } 

    # .public proc bar as (Booking b) {
        b.x = x; # -- b.x is another booking. x is from self
    }
}

# macro object Page
{
    # .state {
        .init (sint) {
        }

        .quit (sint) {
        }
    }
}

Booking b = ();
Page p = (5);

```

a macro object is a resource even without resource members. but u dont need to call rsrc_acquire explicitly. it does this automatically with the initializers. u can manually call rsrc_release to end before end of scope.

---

- compiler build tests as a separate unit named op.test, not write an op.test.hen file into your source tree.
- For assert, report a compile error only when the compiler proves the assert is reached and fails. 
- assert stay in release builds by default.

scrap <T is Array>, <T is Resource> and <T is Integer> etc
- <@(.base,.array,.res) type T> mean "any of these"
- use .sint and .uint instead of .int and .pos_int

Should I fold cdstr, code generation, test and templates into the book with these recommendations, and park the interface automation in "Under Consideration" until you've settled the points above?