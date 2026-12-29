/* RLT-RL-004B oracles O-10 to O-14 (Amendment 002, B-1): exact GMP computations of the five non-heat transfer
   domains, written from the defining equations stated in the archive's docstrings, sharing no code with the published
   readings, with O-3 or with any 004B method.
     VISC  (O-10) phi(k) by stepping the integer numerators phi <- S phi + S^-1 phi k times; sigma_i = phi_{i+1}/phi_{i-1}.
     ADV   (O-11) each position stepped k times by C/Q from 2i+1, then reduced into [0, 2M); count V_i / Q.
     WAVE  (O-12) the leapfrog u(s+1)_i = u(s)_{i-1} + u(s)_{i+1} - u(s-1)_i from u(0) = V, u(1) = V1; reading u(k) / Q.
     LAP, POIS (O-13, O-14) the N x N system 2u_i - u_{i-1} - u_{i+1} = G_i, u_0 = A, u_{N+1} = B, by dense Gauss-Jordan
     elimination over Q; interior values / Q.
   stdin: one case per line: "VISC M k phi...", "ADV M k C Q V...", "WAVE M k Q V... V1...", "LAP N Q A B",
   "POIS N Q A B G...". stdout: one canonical line per case (values p/q in lowest terms, space separated; advection
   as address:count). Exit status 2 on malformed input. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <gmp.h>

static void pq(mpq_t x, int first) { gmp_printf(first ? "%Qd" : " %Qd", x); }
static void pq1(mpq_t x) { if (mpz_cmp_ui(mpq_denref(x), 1) == 0) gmp_printf("%Zd/1", mpq_numref(x)); else gmp_printf("%Qd", x); }
static void pqs(mpq_t x, int first) { if (!first) printf(" "); pq1(x); }

static long rd(void) { long v; if (scanf("%ld", &v) != 1) exit(2); return v; }

static void visc(void) {
    long M = rd(), k = rd();
    mpz_t *n = malloc(sizeof(mpz_t) * M), *t = malloc(sizeof(mpz_t) * M);
    for (long i = 0; i < M; i++) { mpz_init_set_si(n[i], rd()); mpz_init(t[i]); }
    for (long s = 0; s < k; s++) {
        for (long i = 0; i < M; i++) mpz_add(t[i], n[(i + M - 1) % M], n[(i + 1) % M]);
        for (long i = 0; i < M; i++) mpz_swap(n[i], t[i]);
    }
    mpq_t q; mpq_init(q);
    for (long i = 0; i < M; i++) {
        mpz_set(mpq_numref(q), n[(i + 1) % M]); mpz_set(mpq_denref(q), n[(i + M - 1) % M]);
        if (mpz_sgn(mpq_denref(q)) == 0) exit(3);
        mpq_canonicalize(q); pqs(q, i == 0);
    }
    printf("\n");
}

static void adv(void) {
    long M = rd(), k = rd(), C = rd(), Q = rd();
    mpq_t d, pos, two, cnt; mpz_t fl, per;
    mpq_init(d); mpq_init(pos); mpq_init(two); mpq_init(cnt); mpz_init(fl); mpz_init(per);
    mpq_set_si(d, C, (unsigned long)Q); mpq_canonicalize(d);
    for (long i = 0; i < M; i++) {
        long v = rd();
        mpq_set_si(pos, 2 * i + 1, 1);
        for (long s = 0; s < k; s++) mpq_add(pos, pos, d);
        /* reduce: pos - 2M * floor(pos / 2M) */
        mpz_mul_ui(per, mpq_denref(pos), (unsigned long)(2 * M));
        mpz_fdiv_q(fl, mpq_numref(pos), per);
        mpz_mul(fl, fl, per);
        mpz_sub(mpq_numref(pos), mpq_numref(pos), fl);
        mpq_canonicalize(pos);
        mpq_set_si(cnt, v, (unsigned long)Q); mpq_canonicalize(cnt);
        if (i) printf(" ");
        pq1(pos); printf(":"); pq1(cnt);
    }
    printf("\n");
}

static void wave(void) {
    long M = rd(), k = rd(), Q = rd();
    mpz_t *u0 = malloc(sizeof(mpz_t) * M), *u1 = malloc(sizeof(mpz_t) * M), *u2 = malloc(sizeof(mpz_t) * M);
    for (long i = 0; i < M; i++) { mpz_init_set_si(u0[i], rd()); mpz_init(u2[i]); }
    for (long i = 0; i < M; i++) mpz_init_set_si(u1[i], rd());
    mpz_t *u = (k == 0) ? u0 : u1;
    for (long s = 1; s < k; s++) {
        for (long i = 0; i < M; i++) { mpz_add(u2[i], u1[(i + M - 1) % M], u1[(i + 1) % M]); mpz_sub(u2[i], u2[i], u0[i]); }
        mpz_t *tmp = u0; u0 = u1; u1 = u2; u2 = tmp; u = u1;
    }
    mpq_t q; mpq_init(q);
    for (long i = 0; i < M; i++) {
        mpz_set(mpq_numref(q), u[i]); mpz_set_si(mpq_denref(q), Q); mpq_canonicalize(q); pqs(q, i == 0);
    }
    printf("\n");
}

static void held(int pois) {
    long N = rd(), Q = rd(), A = rd(), B = rd();
    long W = N + 1;
    mpq_t *a = malloc(sizeof(mpq_t) * N * W), f, t;
    mpq_init(f); mpq_init(t);
    for (long i = 0; i < N * W; i++) mpq_init(a[i]);
    for (long i = 0; i < N; i++) {
        mpq_set_si(a[i * W + i], 2, 1);
        if (i > 0) mpq_set_si(a[i * W + i - 1], -1, 1);
        if (i < N - 1) mpq_set_si(a[i * W + i + 1], -1, 1);
        long g = pois ? rd() : 0;
        long r = g + (i == 0 ? A : 0) + (i == N - 1 ? B : 0);
        mpq_set_si(a[i * W + N], r, 1);
    }
    for (long c = 0; c < N; c++) {                       /* Gauss-Jordan, first nonzero pivot */
        long p = c;
        while (p < N && mpq_sgn(a[p * W + c]) == 0) p++;
        if (p == N) exit(4);
        if (p != c) for (long j = 0; j < W; j++) mpq_swap(a[p * W + j], a[c * W + j]);
        for (long r = 0; r < N; r++) {
            if (r == c || mpq_sgn(a[r * W + c]) == 0) continue;
            mpq_div(f, a[r * W + c], a[c * W + c]);
            for (long j = c; j < W; j++) { mpq_mul(t, f, a[c * W + j]); mpq_sub(a[r * W + j], a[r * W + j], t); }
        }
    }
    mpq_t q, qq; mpq_init(q); mpq_init(qq); mpq_set_si(qq, Q, 1);
    for (long i = 0; i < N; i++) {
        mpq_div(q, a[i * W + N], a[i * W + i]); mpq_div(q, q, qq); pqs(q, i == 0);
    }
    printf("\n");
}

int main(void) {
    char kind[8];
    while (scanf("%7s", kind) == 1) {
        if (!strcmp(kind, "VISC")) visc();
        else if (!strcmp(kind, "ADV")) adv();
        else if (!strcmp(kind, "WAVE")) wave();
        else if (!strcmp(kind, "LAP")) held(0);
        else if (!strcmp(kind, "POIS")) held(1);
        else return 2;
    }
    (void)pq;
    return 0;
}
