#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* A new block of 64 bytes, all set to b. The caller must free it,
   but only this comment says so. */
static unsigned char *filled(unsigned char b) {
    unsigned char *p = malloc(64);
    if (p == NULL) {
        return NULL;
    }
    memset(p, b, 64);
    return p;
}

/* Adds up the block. Nothing says whether it may free p. */
static unsigned total(const unsigned char *p) {
    unsigned sum = 0;
    for (int i = 0; i < 64; i++) {
        sum += p[i];
    }
    return sum;
}

int main(void) {
    unsigned char *a = filled(7);
    if (a == NULL) {
        return 1;
    }

    unsigned char *b = a;               /* a second name: who frees it? */
    printf("total: %u\n", total(b));

    if (total(a) == 0) {
        return 1;                       /* BUG: leak, a is never freed */
    }

    free(a);
    printf("%u\n", total(b));           /* BUG: use after free, through b */
    free(b);                            /* BUG: double free */

    unsigned char last = a[64];         /* BUG: one past the end */
    (void)last;
    return 0;
}
