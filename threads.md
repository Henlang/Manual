# Threads and Locks

Hen has no thread type of its own: the platform or a C library starts
threads. What Hen does is check, while compiling, that the program shares
memory between them safely. A few [attributes](attribute.md#threads-and-locks)
say which procedures start and join threads, and which take and give back
a lock.

## The one rule

**Data that two threads can reach must be one of these four. Anything else
is a compile error.**

| The data is | Meaning | Written as |
|-------------|---------|------------|
| only read | everyone reads it, nobody writes it | `@(.ro)` on the pointer the thread takes |
| atomic | each read, write or change is [one step](memory_safety.md#atomic-types) | `@(.atomic)` |
| guarded | used only while its lock is held | `@(.guard=m)` |
| lent | one thread has it, and nobody else touches it until that thread is joined | nothing: it is what passing a pointer to a thread means |

[Interrupts](memory_safety.md#interrupts) follow the same rule, with
`# interrupt off` in place of the lock.

## Starting and joining

This is a whole program, over the C library's own names:

```hen
type thrd_t as uptr;
type Work as struct { u032 from; u032 to; u064 sum; };
type WorkFn as @(.callconv("C"), .thread) proc<(Raw<^void>) s032>;

# import label "thrd_create": proc thrd_create as @(.callconv("C")) (@(.start) Raw<^thrd_t> t, WorkFn run, Raw<^void> work) s032;
# import label "thrd_join": proc thrd_join as @(.callconv("C")) (@(.join) thrd_t t, Raw<^s032> result) s032;

proc add as @(.callconv("C"), .thread) (Raw<^void> arg) s032 {
    ^Work w = @(.trust) cast(arg);
    for w^.from..w^.to -> u032 i { w^.sum += i; }
    return 0;
}

proc main as () s032 {
    Work work = { 1, 100, 0 };
    thrd_t t;
    thrd_create(ptrof(t), add, ptrof(work));    # -- work is lent from here
    thrd_join(t, 0);                            # -- to here
    if work.sum != 5050 then return 1;
    return 0;
}
```

Reading `work.sum` before `thrd_join` is a compile error, and so is ending
`main` without joining: `work` would end while the thread still uses it.

| Attribute | On | Says |
|-----------|----|------|
| `.thread` | a procedure, or a procedure type | it runs on a thread |
| `.start` | the parameter that receives the thread's id, or the result when the id is returned | this procedure starts a thread |
| `.join` | the parameter that takes the id | it waits until that thread has ended |
| `.detach` | the parameter that takes the id | it lets that thread run by itself |

A procedure that starts threads takes a procedure type marked `.thread`. An
ordinary procedure given to it is a compile error.

The compiler takes a start as done: if the library may fail to start a
thread, use a procedure that returns an [error](error_handling.md) then, as
CommonLibrary's [`threads.start`](#commonlibrarys-threads) does.

### What is lent

Lending a pointer lends everything that can be reached through it: the
struct, and what the pointers inside it lead to. Where the compiler cannot
tell where a pointer leads, it is a compile error; `@(.trust)` in front of
the start says that nobody else uses it:

```hen
@(.trust) thrd_create(ptrof(t), add, from_c());
```

A parameter marked `@(.ro)` on the thread's procedure is only read, so
others may go on reading it too.

A [resource](resources.md) moved into a thread belongs to that thread. A
resource shared with a thread uses a **thread share**,
`rsrc_share_rw_thread(x)` or `rsrc_share_ro_thread(x)`, marked
`.share_rw_thread` or `.share_ro_thread` on the parameter.

### Several threads

Each thread may have its own element of an array. A loop that joins them
all gives the whole array back:

```hen
[4 Work] work;
[4 thrd_t] ids;
for 0..<4 -> u032 i { thrd_create(ptrof(ids[i]), add, ptrof(work[i])); }

u064 sum = 0;
for 0..<4 -> u032 i {
    thrd_join(ids[i], 0);
    sum += work[i].sum;         # -- this one is back
}
```

The compiler follows loops that count up from one number to another. A
thread started in one `if` and joined in another is not followed: join it
on every way out of the procedure.

### A thread that never ends

A thread that nobody joins may borrow nothing: its creator may end first.
It may use atomic and guarded module variables, and what it owns.

```hen
@(.atomic) u032 beats;

proc beat as @(.callconv("C"), .thread) (Raw<^void>) s032 { loop { beats++; } }

main {
    thrd_create(ptrof(t), beat, 0);
    thrd_detach(t);
}
```

### What a thread may call

Any procedure, as long as everything it touches, and everything the
procedures it calls touch, keeps to the one rule. A module variable that a
thread uses and anyone writes must be atomic or guarded. C code is trusted:
the compiler cannot look inside it.

## Locks

A lock is a type marked `@(.mutex)`. `@(.guard=m)` in front of a module
variable or a struct's member names the lock beside it:

```hen
type Mutex as @(.mutex) struct { [8 u064] space; };

type Account as struct {
    Mutex m;
    @(.guard=m) s064 balance;
};

# import label "mtx_lock": proc _mtx_lock as @(.callconv("C")) (@(.lock) Raw<^Mutex> m) s032;
# import label "mtx_unlock": proc _mtx_unlock as @(.callconv("C")) (@(.unlock) Raw<^Mutex> m) s032;

proc pay as (^Account a, s064 sum) {
    _mtx_lock(ptrof(a^.m));
    a^.balance += sum;
    _mtx_unlock(ptrof(a^.m));
}
```

| Attribute | On | Says |
|-----------|----|------|
| `.mutex` | a type | it is a lock: it is never copied or moved |
| `.guard=m` | a module variable, or a struct's member | it is used only while `m` is held |
| `.lock` | the parameter that points at the lock | the lock is held when this procedure is done |
| `.unlock` | the parameter that points at the lock | the lock is held before, and free after |

These are compile errors:

- using guarded data without its lock, or keeping a pointer to it after;
- leaving a procedure with the lock still held, on any way out;
  [`defer`](control_flow.md) is one way to unlock on all of them;
- unlocking what is not locked;
- a procedure that says `.lock` and does not lock, or locks and does not
  say it.

A local that no thread has been given yet, or that has come back, needs no
lock.

### A lock written in Hen

When a procedure of a C library locks, its `.lock` is enough. When the lock
is written in Hen, the compiler has to be told where it happens:
`mtx_lock(x)` marks the point from which `x` is held, and `mtx_unlock(x)`
the point where it is free. They make no code.

```hen
type Spin as @(.mutex) struct { @(.atomic) bool taken; };

proc spin_lock as (@(.lock) ^Spin x) {
    loop not asm.swap_if(x^.taken, false, true) { }
    mtx_lock(x);
}
proc spin_unlock as (@(.unlock) ^Spin x) {
    x^.taken = false;
    mtx_unlock(x);
}
```

### Deadlocks

Threads that wait for each other for ever are a **deadlock**. The compiler
refuses the simple ones:

- locking the same lock twice;
- one procedure locking `a` then `b`, another `b` then `a`;
- joining a thread while holding a lock that thread needs.

Where two locks of one kind are held together, such as those of two
accounts, the compiler cannot tell which comes first, and warns: take them
in the same order everywhere. `@(.trust)` in front of the second lock's
call says you do.

## CommonLibrary's threads

[CommonLibrary](common_library.md#threads) has a `threads` module over
TinyCThread, a small C library for Windows, Linux and macOS, with all of
these attributes in place:

```hen
# import module "threads" as threads;

main {
    threads.Thread t = threads.start<Work>(add, ptrof(work)) try(Error e) { return; };
    threads.join(t);
}
```

`threads.Thread` is a [resource](resources.md), so a thread that is neither
joined nor detached is a compile error even when it borrows nothing. That is
recommended for your own bindings too, `type Thread as %thrd_t`, and not
required.

## What is not covered

- **C code.** What a C procedure does with a pointer is not seen. Its
  attributes are taken at their word.
- **Locks picked while running**, such as one out of a list: at most a
  warning about their order.
- **Threads that wait for messages from each other.** Such a program can
  hang. It cannot damage memory.

:::{seealso}
- [Attributes](attribute.md#threads-and-locks)
- [Memory Safety](memory_safety.md)
- [Resources and Ownership](resources.md)
:::
