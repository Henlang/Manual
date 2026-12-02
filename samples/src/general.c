#include <stdio.h>

typedef enum { FRUIT, TOOL } Kind;

typedef struct {
    const char *name;
    Kind kind;
    int count;
} Item;

/* Adds up the counts. The array decays to a pointer, so the length is
   passed separately and nothing checks it. */
static int total(const Item *items, int n) {
    int sum = 0;
    for (int i = 0; i < n; i++) {
        sum += items[i].count;
    }
    return sum;
}

/* C has no error type: the result goes through a pointer, and the return
   value says whether it worked. Nothing forces the caller to check. */
static int divide(int a, int b, int *out) {
    if (b == 0) {
        return -1;
    }
    *out = a / b;
    return 0;
}

int main(void) {
    Item items[3] = {
        {"apple", FRUIT, 4},
        {"hammer", TOOL, 1},
        {"pear", FRUIT, 2},
    };

    int sum = total(items, 3);

    for (int i = 0; i < 3; i++) {
        switch (items[i].kind) {
        case FRUIT:
            printf("%s: fruit\n", items[i].name);
            break;              /* forget this and it falls through */
        case TOOL:
            printf("%s: tool\n", items[i].name);
            break;
        }
    }

    int average;
    if (divide(sum, 3, &average) != 0) {
        average = 0;
    }

    printf("total %d, average %d\n", sum, average);
    return 0;
}
