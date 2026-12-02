#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

/* A text buffer that owns its memory. */
typedef struct {
    char *bytes;
    uint64_t used;
    uint64_t limit;
} Buffer;

void buffer_init(Buffer *b) {
    b->bytes = malloc(256);                  /* not checked */
    b->used = 0;
    b->limit = 256;
}

void buffer_quit(Buffer *b) { free(b->bytes); }

void buffer_add(Buffer *b, char c) {
    if (b->used < b->limit) {
        b->bytes[b->used] = c;
        b->used += 1;
    }
}

uint64_t buffer_size(void *self) { return ((Buffer *)self)->used; }

/* A counter. */
typedef struct {
    uint64_t count;
} Counter;

void counter_tick(Counter *c) { c->count += 1; }
uint64_t counter_size(void *self) { return ((Counter *)self)->count; }

/* No overloading: one name for each type. */
void show_text(const char *text) { puts(text); }
void show_count(uint64_t n) { printf("%llu\n", (unsigned long long)n); }

/* An interface, built by hand: a data pointer and a function pointer. */
typedef struct {
    void *self;
    uint64_t (*size)(void *self);
} Sized;

void report(const char *name, Sized s) {
    show_text(name);
    show_count(s.size(s.self));
}

int main(void) {
    Buffer buf;
    buffer_init(&buf);                       /* forget this: garbage pointer */
    Counter clicks = {0};

    buffer_add(&buf, 'h');
    buffer_add(&buf, 'i');
    counter_tick(&clicks);

    Buffer copy = buf;                       /* compiles: two owners of bytes */

    report("buffer", (Sized){&buf, buffer_size});
    report("clicks", (Sized){&clicks, buffer_size});    /* wrong function: compiles */

    buffer_quit(&buf);                       /* forget this: a leak */
    buffer_quit(&copy);                      /* freed twice */
    return 0;
}
