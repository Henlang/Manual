#include <stdio.h>

/* Writes a short report. Returns 0 on success. */
static int save(const char *path, const char *header, const char *body) {
    FILE *f = fopen(path, "w");
    if (f == NULL) {
        return -1;
    }

    if (fputs(header, f) < 0) {
        return -1;                      /* BUG: f is never closed */
    }

    if (fputs(body, f) < 0) {
        fclose(f);
        return -1;
    }

    fclose(f);                          /* BUG: the result is ignored. The data
                                           is only written out here, so a full
                                           disk loses it without a word. */
    return 0;
}

int main(void) {
    if (save("report.txt", "Report\n", "all good\n") != 0) {
        puts("could not save the report");
        return 1;
    }
    return 0;
}
