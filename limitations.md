# Current Limitations

Hen is young, and made by few people. Some limits below are by design for
now; others are simply not a priority yet. They exist because of limited
manpower.

| Limitation | What to do today |
|------------|------------------|
| **AVR.** Its code lives in a separate address space, which Hen does not model yet: a program that takes a procedure's address does not build for AVR. | Call procedures directly. |
| **Programs for Windows x64 and Linux x64 only.** The compiler runs on Windows and Linux. It builds object files for [any target LLVM knows](henc.md#targets), but links programs only for the x86-64 machine it runs on. macOS comes later. | Build with `--emit-obj` and link with the target's own tools, or use Windows or Linux. |
| **No firm thread-safety guarantee.** Hen does not yet promise anything about data races between threads. A [thread share](procedure.md#threads) marks where a resource crosses into a thread, and `@(.atomic)` globals are updated in one step, but the rules that would make other sharing safe are future work. | Keep data a thread uses to that thread, or guard it yourself. |
| **No build application.** There is no Hen build program. | Build with [CMake](building.md#cmake), using the Hen CMake package, or call [`henc`](henc.md) directly. |
| **No standard library.** | Use C libraries through [heni](heni.md), and the small optional modules of [CommonLibrary](common_library.md). |

## Contributing

If you want to contribute to Hen, these are where help is most welcome:

- **A standard library** of Hen's own.
- **A build program.** We want something general-purpose: one that can
  build other languages too, and even serve applications that are not
  programming.

:::{seealso}
- [Introduction](introduction.md)
- [Design Notes](design_notes.md) for what is not settled.
:::
