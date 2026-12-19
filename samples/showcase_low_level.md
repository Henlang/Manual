# Showcase: Low Level

Bits, bytes and hardware: what drivers, codecs and network stacks do.
Verdicts: [Showcase](showcase.md).

The Hen code assumes:

```hen
# import label "puts": proc puts as @(.callconv("C")) (@(.ro, .nullterm) Raw<^[? data]> text) sint;
```

## Open

None.

## Settled

| # | Finding | Verdict |
|---|---------|---------|
| F75 | a device register at a fixed address | **Holds** |
| F76 | reading a packed network header | **Holds** |
| F77 | bit tricks: `asm.shr` keeps the sign, `asm.lshr` fills with zeros | **Fluency** |
| F78 | flags in the spare bits of a pointer: `uptr`, or `%uptr` when it owns | **Holds** |
| F79 | Duff's device | **Holds** |
| F80 | a string literal passed as a pointer: `@(.direct) ptrof(...)`, kept | **Holds** |
| F85 | bit structs | **Holds** |

## F75: a device register

::::{tab-set}

:::{tab-item} C
```c
typedef struct {
    volatile uint32_t data;
    volatile uint32_t status;    // bit 1: tx_empty
} Uart;

#define UART ((Uart *)0x40001000)

void uart_send(uint8_t b) {
    while (!(UART->status & (1u << 1))) { }
    UART->data = b;
}
```
:::

:::{tab-item} Hen
```hen
type UartStatus as struct {
    b001 rx_ready;
    b001 tx_empty;
    u007 _;    # -- unnamed bit fields pad the register to 32 bits
    u007 _;
    u007 _;
    u007 _;
    u002 _;
};

type Uart as struct {
    @(.volatile) u032 data;
    @(.volatile) UartStatus status;
};

^Uart uart = # address 0x4000_1000;    # -- known not null

proc uart_send as (u008 b) {
    loop not uart^.status.tx_empty { }    # -- read every time: volatile
    uart^.data = b;
}
```
:::

::::

**Holds.** Bit fields are laid out from the lowest bit, so the struct
matches the register, and the masking is done for you.

## F76: a packed network header

::::{tab-set}

:::{tab-item} C
```c
struct __attribute__((packed)) ipv4 {
    uint8_t  version_ihl, tos;
    uint16_t total_len, id, frag;
    uint8_t  ttl, protocol;
    uint16_t checksum;
    uint32_t src, dst;
};

uint16_t packet_len(const uint8_t *p) {
    const struct ipv4 *h = (const struct ipv4 *)p;
    return ntohs(h->total_len);    // &h->total_len may be misaligned
}
```
:::

:::{tab-item} Hen
```hen
type Ipv4 as @(.pack) struct {
    u008 version_ihl;
    u008 tos;
    u016 total_len;     # -- big-endian on the wire
    u016 id;
    u016 frag;
    u008 ttl;
    u008 protocol;
    u016 checksum;
    u032 src;
    u032 dst;
};

proc packet_len as (@(.ro) ^[? u008] packet) u016 {
    @(.ro) ^Ipv4 h = @(.trust) cast(packet);    # -- your word: an IPv4 header
    u016 n = h^.total_len;                      # -- read safely: .align is filled in
    if IS_ENDIAN_LITTLE then n = asm.bswap(n);
    return n;
}
```
:::

::::

**Holds.** `.pack` gives the wire layout, and a pointer into it is read
safely on every CPU ([F20](stress_containers.md#f20-packed-members)).

## F77: bit tricks

Quake's fast inverse square root.

::::{tab-set}

:::{tab-item} C
```c
float rsqrt(float x) {
    int i = *(int *)&x;              // undefined behaviour in C
    i = 0x5f3759df - (i >> 1);
    float y = *(float *)&i;
    return y * (1.5f - 0.5f * x * y * y);
}
```
:::

:::{tab-item} Hen
```hen
proc rsqrt as (r032 x) r032 {
    s032 i = @(.bits) cast(x);          # -- defined: keep the bits
    i = 0x5f3759df - asm.shr(i, 1);     # -- keeps the sign, as C does
    r032 y = @(.bits) cast(i);
    return y * (1.5 - 0.5 * x * y * y);
}
```
:::

::::

The cast is better than C's: defined, and written for what it is. The
shifts and masks are longer, and code full of them, such as hashing,
compression or graphics, reads slowly.

**Fluency.** `asm.shr` on a signed number keeps the sign, the standard
behaviour; `asm.lshr` fills with zeros instead, and `asm.ashr` always
keeps the sign
([The asm module](../operator.md#bitwise-operations-the-asm-module)).
Hen gives bitwise operations no symbols: they stay in the `asm`
module.

## F78: a tagged pointer

An aligned pointer has spare low bits, and a flag lives there: LLVM's
`PointerIntPair`, the values in many JavaScript engines, the colour bit of
a red-black tree.

::::{tab-set}

:::{tab-item} C
```c
uintptr_t bits = (uintptr_t)p | 1;              // set the flag
Node *q = (Node *)(bits & ~(uintptr_t)1);       // and back
```
:::

:::{tab-item} Hen
```hen
uptr bits = cast(p);                                    # -- a plain pointer to a number
bits = asm.or(bits, 1);
^Node q = @(.trust) cast(asm.and(bits, asm.not(1)));

%uptr owned = cast(n.left);                             # -- an owning pointer: ownership kept
owned = asm.or(owned, 1);
n.left = @(.trust) cast(asm.and(owned, asm.not(1)));    # -- back, before it can be released
```
:::

::::

A `uptr` takes a plain address, and `.trust` brings it back. A pointer
that owns memory becomes a `%uptr`: the number keeps the ownership, so it
still moves, and must end up released. It cannot be released while it is
a number, since a flag may be set in it: it is cast back first.

**Holds.** `uptr` for a plain pointer, `%uptr` for one that owns memory
([The size of an address](../primitive_types.md#the-size-of-an-address-uptr)).

## F79: Duff's device

::::{tab-set}

:::{tab-item} C
```c
switch (count % 8) {
case 0: do { *to = *from++;
case 7:      *to = *from++;
/* ... */
case 1:      *to = *from++;
        } while (--n > 0);
}
```
:::

:::{tab-item} Hen
```hen
for 0..<count -> u064 i {
    to^ = from^[i];                  # -- the compiler unrolls
}
```
:::

::::

**Holds.** A `which` never falls through, so this cannot be written in
Hen, and does not need to be: a plain loop, which the compiler unrolls, or
`copy_bytes`.

## F80: string literals

::::{tab-set}

:::{tab-item} C
```c
puts("hello");
```
:::

:::{tab-item} Hen
```hen
puts(@(.direct) ptrof("hello\0"));  # -- written out, with C's terminating 0
puts("hello");                      # -- compile error: an array, not a pointer
```
:::

::::

Every call that prints, logs or opens a file by name pays this.

**Holds.** Kept as it is: a literal becomes a pointer only when you say
so, with `@(.direct) ptrof`.

## F85: bit structs

::::{tab-set}

:::{tab-item} C3
```text
bitstruct Status : char
{
    bool rx_ready : 0;
    bool tx_empty : 1;
    char mode     : 2..4;
}
```
:::

:::{tab-item} C
```c
struct status {
    unsigned rx_ready : 1;
    unsigned tx_empty : 1;
    unsigned mode     : 3;    // bit order is up to the compiler
};
```
:::

:::{tab-item} Hen
```hen
type Status as struct {
    b001 rx_ready;
    b001 tx_empty;
    u003 mode;
};
```
:::

::::

**Holds.** Hen packs small types from the lowest bit, so the positions
follow from the order, and are the same on every compiler
([Bit fields](../struct.md#bit-fields)).
