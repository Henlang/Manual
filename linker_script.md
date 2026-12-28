# Linker Scripts for Small Chips

A program on a PC is loaded by the operating system. A small chip has
none: the processor reads a table at the start of its flash memory, and
finds there where the program begins and which procedure handles each
interrupt. This is the **vector table**. A **linker script** writes it,
and says where in the chip everything goes.

You write one linker script for a chip, by hand. This page makes one for
an Arm Cortex-M chip.

## 1. The program

Export the procedures the chip calls: the one it starts with, and each
interrupt handler.

```hen
@(.atomic) u032 ticks;

proc on_tick as @(.callconv("C"), .interrupt) () {
    @(.wrpv) ticks++;
}

proc start as @(.callconv("C"), .noreturn) () {
    ticks = 0;                # -- nothing clears the memory before this
    loop { }
}

proc on_abort as @(.abort, .noreturn) (Abort a) {
    # unused a;
    loop { }                  # -- a check failed: stop here
}

# export { start; on_tick; };
```

## 2. The names

The linker knows an exported procedure by its full name, joined with `_`:

```text
hen_app_main_on_tick
└┬┘ └┬┘ └┬─┘ └──┬──┘
owner │ module  procedure
    project
```

The owner and the project are the ones given to `henc`
([Naming a project](module.md#naming-a-project)). `llvm-nm main.o` lists
the names in a file.

## 3. The linker script

Save this as `chip.ld`. The two addresses and sizes are in the chip's
manual, under "memory map".

```text
MEMORY {
    FLASH (rx) : ORIGIN = 0x08000000, LENGTH = 32K
    RAM   (rw) : ORIGIN = 0x20000000, LENGTH = 12K
}

ENTRY(hen_app_main_start)

SECTIONS {
    .vectors : {
        LONG(ORIGIN(RAM) + LENGTH(RAM))     /* place 0: the top of the stack */
        LONG(hen_app_main_start | 1)        /* place 1: where the program begins */
        . = ADDR(.vectors) + 15 * 4;        /* go to place 15 */
        LONG(hen_app_main_on_tick | 1)      /* place 15: the SysTick timer */
    } > FLASH
    .text : { *(.text .text.* .rodata .rodata.*) } > FLASH
    .data : { *(.data .data.*) } > RAM AT > FLASH
    .bss  : { *(.bss .bss.* COMMON) } > RAM
    /DISCARD/ : { *(.ARM.exidx*) *(.comment) *(.note*) }
}

ASSERT(SIZEOF(.data) == 0, "a global has a first value: give it in start()")
```

| Line | What it says |
|------|--------------|
| `MEMORY` | which memory the chip has, where, and how much |
| `LONG(x)` | write the number `x` here, in 4 bytes |
| `. = ADDR(.vectors) + 15 * 4;` | go on at place 15: each place is 4 bytes |
| `name \| 1` | the address of a procedure. The `1` tells an Arm Cortex-M that the code is Thumb code: always write it |
| `> FLASH` | put this part in the flash memory |
| `ASSERT` | stop with this message if it is not true |

Nothing copies the first values of globals into RAM or clears them, so
`start` gives each one its value.

## 4. Build

```sh
henc --target=thumbv6m-none-eabi --emit-obj -O2 --owner=hen --project=app -o main.o main.hen
ld.lld -m armelf -T chip.ld main.o -o app.elf
ld.lld -m armelf -T chip.ld main.o --oformat binary -o app.bin
```

`app.elf` is for a debugger, and `app.bin` is what goes into the chip.
`thumbv6m` is for a Cortex-M0 or M0+; a Cortex-M4 is `thumbv7em`.

## Add another interrupt

1. Find its place in the chip's manual, in the "vector table". Tables
   often count from the first interrupt of the chip itself, "IRQ 0": that
   is place 16, so IRQ 5 is place 21.
2. Write the handler, and export it.
3. Add two lines to `.vectors`, in the order of the places:

```text
        . = ADDR(.vectors) + 21 * 4;
        LONG(hen_app_main_on_button | 1)
```

A place in between that no line fills holds 0. Turn on only the
interrupts that have a handler.

## When something is wrong

| What you see | Why |
|--------------|-----|
| `symbol not found: hen_app_main_on_tick` | the name is written differently, or the procedure is not in `# export` |
| `unable to move location counter ... backward` | the places are not in order |
| the chip stops at the first interrupt | the `\| 1` is missing, or the handler is at the wrong place |

:::{seealso}
- [Interrupts](memory_safety.md#interrupts) for what a handler may do.
- Complete programs for a real board, with their linker scripts, are in
  the [Samples](https://github.com/Henlang/Samples) repository under
  `embedded`.
:::
