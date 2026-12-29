/* RLT-RL-004B class counter O-5b (shares no code with the Python counter O-5a).
   stdin: lines "key<TAB>canonical output". stdout: one line per key, "key<TAB>distinct outputs<TAB>lines", keys sorted
   bytewise. Lines are sorted with qsort/strcmp and adjacent equal lines collapse. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int cmp(const void *a, const void *b) { return strcmp(*(char *const *)a, *(char *const *)b); }

int main(void) {
    size_t cap = 1 << 16, n = 0, len = 0; char **v = malloc(cap * sizeof(char *)); char *ln = NULL;
    ssize_t r;
    while ((r = getline(&ln, &len, stdin)) > 0) {
        if (ln[r - 1] == '\n') ln[r - 1] = 0;
        if (n == cap) { cap *= 2; v = realloc(v, cap * sizeof(char *)); }
        v[n++] = strdup(ln);
    }
    qsort(v, n, sizeof(char *), cmp);
    size_t i = 0;
    while (i < n) {
        char *tab = strchr(v[i], '\t'); if (!tab) return 2;
        size_t kl = tab - v[i]; size_t distinct = 0, lines = 0; size_t j = i;
        while (j < n && strncmp(v[j], v[i], kl) == 0 && v[j][kl] == '\t') {
            if (j == i || strcmp(v[j], v[j - 1]) != 0) distinct++;
            lines++; j++;
        }
        printf("%.*s\t%zu\t%zu\n", (int)kl, v[i], distinct, lines);
        i = j;
    }
    return 0;
}
