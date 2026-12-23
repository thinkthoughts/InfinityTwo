/* RLT-RL-002 C-E1: the relevant-variable descent, written from the specification of Amendment 002 §4, sharing no code
   with explore.py. Reads instances from stdin, one per line: "n k  v1 s1 v2 s2 v3 s3  ..." (variables 1-based, s = +1/-1,
   three literals per clause). Writes one line per instance: the number of regions, then each region as a string over
   the variables (1 true, 0 false, * free), sorted.                                                                    */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define MAXV 64
#define MAXC 512
static int n, k, var[MAXC][3], sg[MAXC][3];
static signed char val[MAXV + 1];            /* -1 free, 0 false, 1 true */
static char **out; static long cnt, cap;
static int lit_true(int c, int i) { return val[var[c][i]] == (sg[c][i] > 0); }
static int lit_false(int c, int i) { return val[var[c][i]] == (sg[c][i] < 0); }
static void emit(void) {
  if (cnt == cap) { cap = cap ? 2 * cap : 1024; out = realloc(out, cap * sizeof *out); }
  char *s = malloc(n + 1); for (int v = 1; v <= n; v++) s[v - 1] = val[v] < 0 ? '*' : '0' + val[v]; s[n] = 0; out[cnt++] = s;
}
static void descend(void) {
  for (int c = 0; c < k; c++) if (lit_false(c, 0) && lit_false(c, 1) && lit_false(c, 2)) return;     /* falsified: drop */
  int open = -1;
  for (int c = 0; c < k && open < 0; c++) if (!(lit_true(c, 0) || lit_true(c, 1) || lit_true(c, 2))) open = c;
  if (open < 0) { emit(); return; }                                                                  /* all satisfied */
  int x = -1;
  for (int i = 0; i < 3 && x < 0; i++) if (val[var[open][i]] < 0) x = var[open][i];
  if (x < 0) return;
  val[x] = 1; descend(); val[x] = 0; descend(); val[x] = -1;
}
static int cmp(const void *a, const void *b) { return strcmp(*(char *const *)a, *(char *const *)b); }
int main(void) {
  while (scanf("%d %d", &n, &k) == 2) {
    for (int c = 0; c < k; c++) for (int i = 0; i < 3; i++) if (scanf("%d %d", &var[c][i], &sg[c][i]) != 2) return 2;
    memset(val, -1, sizeof val); cnt = 0; descend(); qsort(out, cnt, sizeof *out, cmp);
    printf("%ld", cnt); for (long i = 0; i < cnt; i++) { printf(" %s", out[i]); free(out[i]); } printf("\n");
  }
  return 0;
}
