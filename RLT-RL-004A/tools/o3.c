/* RLT-RL-004A oracle O-3: integer stepping of the exchange's numerators n <- S n + S^-1 n, with GMP.
   The reading at stage k is n_i / (2^k Q), put in lowest terms by mpq_canonicalize. Shares no code with any method.
   stdin: "M Q nvec", nvec lines of M integers, "nreq", nreq lines "vid k".
   stdout: one line per distinct requested (vid, k): "vid k p/q p/q ...". */
#include <stdio.h>
#include <stdlib.h>
#include <gmp.h>

int main(void) {
    long M, Q, nv, nr;
    if (scanf("%ld %ld %ld", &M, &Q, &nv) != 3 || M < 3 || Q < 1) return 2;
    mpz_t *V = malloc(sizeof(mpz_t) * M * nv);
    for (long i = 0; i < M * nv; i++) { mpz_init(V[i]); if (gmp_scanf("%Zd", V[i]) != 1) return 3; }
    if (scanf("%ld", &nr) != 1) return 4;
    long *rv = malloc(sizeof(long) * nr), *rk = malloc(sizeof(long) * nr);
    for (long r = 0; r < nr; r++) if (scanf("%ld %ld", &rv[r], &rk[r]) != 2 || rk[r] < 0 || rv[r] < 0 || rv[r] >= nv) return 5;
    mpz_t *n = malloc(sizeof(mpz_t) * M), *t = malloc(sizeof(mpz_t) * M), den;
    mpq_t q; mpq_init(q); mpz_init(den);
    for (long i = 0; i < M; i++) { mpz_init(n[i]); mpz_init(t[i]); }
    char *done = calloc(nr, 1);
    for (long v = 0; v < nv; v++) {
        long kmax = -1;
        for (long r = 0; r < nr; r++) if (rv[r] == v && rk[r] > kmax) kmax = rk[r];
        if (kmax < 0) continue;
        for (long i = 0; i < M; i++) mpz_set(n[i], V[v * M + i]);
        for (long s = 0; s <= kmax; s++) {
            for (long r = 0; r < nr; r++) {
                if (rv[r] != v || rk[r] != s || done[r]) continue;
                for (long r2 = r; r2 < nr; r2++) if (rv[r2] == v && rk[r2] == s) done[r2] = 1;
                printf("%ld %ld", v, s);
                mpz_ui_pow_ui(den, 2, (unsigned long)s); mpz_mul_ui(den, den, (unsigned long)Q);
                for (long i = 0; i < M; i++) {
                    mpq_set_num(q, n[i]); mpq_set_den(q, den); mpq_canonicalize(q);
                    gmp_printf(" %Zd/%Zd", mpq_numref(q), mpq_denref(q));
                }
                printf("\n");
            }
            if (s == kmax) break;
            for (long i = 0; i < M; i++) mpz_add(t[i], n[(i + M - 1) % M], n[(i + 1) % M]);
            for (long i = 0; i < M; i++) mpz_swap(n[i], t[i]);
        }
    }
    return 0;
}
