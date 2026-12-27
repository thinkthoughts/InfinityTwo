/* mc004.c -- RLT-RL-ACCEPT-003A Correction 004: mc.c of candidate 8a02d03 with rules R-04 and R-05.
 *   R-04(a) native comparators (O-BDD, O-CE1, O-CNT): every element initialized before use whose initial value is
 *           relied on, and every element moved by dynamic-array growth, is charged (CHINIT) in the phase that uses it.
 *   R-04(b) transcriptions (A-COMP, O-DPLL): each container the modeled Python program creates (set, frozenset,
 *           dict, list) is charged one unit (CHC); C-only buffer management stays uncharged.
 *   R-05    O-CE1 cube storage, needed only by ENUM, and its growth moves are charged to ENUM.
 * Every other line is the sealed mc.c. Non-charge outputs must equal the sealed ones (control P4-1).
 *
 * mc.c -- RLT-RL-003A meter M-C and the C comparators.
 *
 * Modes (instance file: line 1 "n m", then one clause per line as signed 1-based
 * literals ending in 0, then a line "order v1 ... vn", 1-based):
 *
 *   compose  INST   transcription of 3SAT composition.compose, plus readings
 *   dpll     INST   transcription of 3SAT production.produce (= O-DPLL), plus readings
 *   ce1      INST   C-E1 of RLT-RL-002 (split a free variable of the first unsatisfied clause)
 *   bdd      INST   reduced ordered decision diagram, clause-by-clause conjunction
 *   cnt      INST   DPLL model counter (adds 2^free at satisfied leaves)
 *   ex       INST [PROJMASK_VARS...]   exhaustive oracle, n <= 24
 *   selftest        K-2, K-4, K-5 charge controls
 *
 * Every figure written is one of the abstract MODEL tiers of Amendment 001 Sec. 3:
 *   unit  one per source-level operation of a registered kind (bitwise op, comparison,
 *         arithmetic, container element inserted/copied/examined, call)
 *   log   Cook-Reckhow: an operation on x, y charged l(x)+l(y), l = max(1, bit length)
 *   word  ceil(b/64) per operation on b-bit operands; masks here are ceil(n/64) words
 * They are charges of a model, not hardware events. MEASURED figures come from runner.
 *
 * Output: one JSON object on stdout. Exit 3 on allocation failure (reported OOM).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

typedef unsigned long long u64;
#define MAXW 4
typedef struct { u64 w[MAXW]; } M;
static int n, m, W, LW;
static int *clen, **lit;           /* literals, signed 1-based, as given (normalized) */
static int *ord, *pos;             /* order[d] = var (0-based), pos[var] = depth */
static M *bmask, *bval;            /* boundary per clause: support and excluded-sector value */

/* ------------------------------------------------------------ charges */
typedef struct { u64 unit, logc, word; } Ch;
static Ch ch;
static u64 cur_bytes, peak_bytes, cum_bytes;
static void *xalloc(size_t s) { void *p = calloc(1, s ? s : 1); if (!p) { printf("{\"error\":\"OOM\"}\n"); exit(3); }
  cur_bytes += s; cum_bytes += s; if (cur_bytes > peak_bytes) peak_bytes = cur_bytes; return p; }
static void xfree(void *p, size_t s) { free(p); cur_bytes -= s; }
static int blen64(u64 x) { return x ? 64 - __builtin_clzll(x) : 0; }
static int mlen(M a) { for (int i = W - 1; i >= 0; i--) if (a.w[i]) return 64 * i + blen64(a.w[i]); return 0; }
static int lmax1(int b) { return b < 1 ? 1 : b; }
/* charge one binary operation on masks a, b */
static inline void CH2(M a, M b) { ch.unit++; ch.logc += lmax1(mlen(a)) + lmax1(mlen(b)); ch.word += W; }
/* charge k element operations (container insert/copy/examine) or calls */
static inline void CHE(u64 k) { ch.unit += k; ch.logc += k; ch.word += k; }
static inline void CHC(u64 k) { ch.unit += k; ch.logc += k; ch.word += k; }                          /* R-04(b) */
static inline void CHINIT(u64 el, u64 bytes) { ch.unit += el; ch.logc += el; ch.word += (bytes + 7) / 8; }  /* R-04(a) */
static inline void CHI(u64 a, u64 b) { ch.unit++; ch.logc += lmax1(blen64(a)) + lmax1(blen64(b)); ch.word++; }

static M mand(M a, M b) { M r; CH2(a, b); for (int i = 0; i < W; i++) r.w[i] = a.w[i] & b.w[i]; for (int i = W; i < MAXW; i++) r.w[i] = 0; return r; }
static M mor(M a, M b) { M r; CH2(a, b); for (int i = 0; i < W; i++) r.w[i] = a.w[i] | b.w[i]; for (int i = W; i < MAXW; i++) r.w[i] = 0; return r; }
static M mnot(M a) { M r; ch.unit++; ch.logc += lmax1(mlen(a)); ch.word += W; for (int i = 0; i < W; i++) r.w[i] = ~a.w[i]; for (int i = W; i < MAXW; i++) r.w[i] = 0; return r; }
static int meq(M a, M b) { CH2(a, b); for (int i = 0; i < W; i++) if (a.w[i] != b.w[i]) return 0; return 1; }
static int mzero(M a) { ch.unit++; ch.logc += lmax1(mlen(a)); ch.word += W; for (int i = 0; i < W; i++) if (a.w[i]) return 0; return 1; }
static M mbit(int v) { M r; memset(&r, 0, sizeof r); r.w[v >> 6] = 1ULL << (v & 63); return r; }
static int mtest(M a, int v) { return (a.w[v >> 6] >> (v & 63)) & 1; }
static M mfull(void) { M r; memset(&r, 0, sizeof r); for (int v = 0; v < n; v++) r.w[v >> 6] |= 1ULL << (v & 63); return r; }
static int mpop(M a) { int c = 0; for (int i = 0; i < W; i++) c += __builtin_popcountll(a.w[i]); return c; }

/* ------------------------------------------------------------ 256-bit counts */
typedef struct { u64 l[4]; } B;
static B bz(void) { B r = {{0, 0, 0, 0}}; return r; }
static B bpow2(int e) { B r = bz(); if (e < 256) r.l[e >> 6] = 1ULL << (e & 63); return r; }
static int bbits(B a) { for (int i = 3; i >= 0; i--) if (a.l[i]) return 64 * i + blen64(a.l[i]); return 0; }
static B badd(B a, B b) { B r; u64 c = 0; ch.unit++; ch.logc += lmax1(bbits(a)) + lmax1(bbits(b));
  int wa = (lmax1(bbits(a) > bbits(b) ? bbits(a) : bbits(b)) + 63) / 64; ch.word += wa;
  for (int i = 0; i < 4; i++) { u64 s = a.l[i] + c; u64 c1 = s < c; u64 t = s + b.l[i]; c = c1 | (t < s); r.l[i] = t; } return r; }
static int bnum_cmp(B a, B b) { ch.unit++; ch.logc += lmax1(bbits(a)) + lmax1(bbits(b)); ch.word += (lmax1(bbits(a)) + 63) / 64;
  for (int i = 3; i >= 0; i--) { if (a.l[i] < b.l[i]) return -1; if (a.l[i] > b.l[i]) return 1; } return 0; }
static B bsub(B a, B b) { B r; u64 br = 0; ch.unit++; ch.logc += lmax1(bbits(a)) + lmax1(bbits(b)); ch.word += (lmax1(bbits(a)) + 63) / 64;
  for (int i = 0; i < 4; i++) { u64 t = a.l[i] - b.l[i] - br; br = (a.l[i] < b.l[i] + br) || (b.l[i] + br < b.l[i]); r.l[i] = t; } return r; }
static void bprint(FILE *f, B a) { /* decimal */
  char buf[100]; int k = 0; B x = a; int zero = 1; for (int i = 0; i < 4; i++) if (x.l[i]) zero = 0;
  if (zero) { fputc('0', f); return; }
  while (1) { int nz = 0; for (int i = 0; i < 4; i++) if (x.l[i]) nz = 1; if (!nz) break;
    unsigned __int128 rem = 0; for (int i = 3; i >= 0; i--) { unsigned __int128 cur = (rem << 64) | x.l[i]; x.l[i] = (u64)(cur / 10); rem = cur % 10; } buf[k++] = '0' + (int)rem; }
  while (k) fputc(buf[--k], f); }
static B bfromu(u64 x) { B r = bz(); r.l[0] = x; return r; }

/* ------------------------------------------------------------ model-set hash (order independent) */
static u64 mix(u64 z) { z += 0x9e3779b97f4a7c15ULL; z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL; z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL; return z ^ (z >> 31); }
static u64 hsum, hxor, hcount; static int hash_ok = 1;
static void hadd(M a) { u64 k = 0; for (int i = 0; i < W; i++) k = mix(k ^ a.w[i]); hsum += k; hxor ^= k; hcount++; }
static u64 enum_symbols;
static void word_of(M a, char *s) { for (int v = 0; v < n; v++) s[v] = mtest(a, v) ? 'T' : 'F'; s[n] = 0; }

/* ------------------------------------------------------------ input */
static void load(const char *path) {
  FILE *f = fopen(path, "r"); if (!f) { fprintf(stderr, "cannot open %s\n", path); exit(2); }
  if (fscanf(f, "%d %d", &n, &m) != 2) exit(2);
  W = (n + 63) / 64; if (W > MAXW) { printf("{\"error\":\"n>256\"}\n"); exit(2); } if (W < 1) W = 1;
  LW = (m + 63) / 64; if (LW < 1) LW = 1;
  clen = calloc(m, sizeof(int)); lit = calloc(m, sizeof(int *)); bmask = calloc(m, sizeof(M)); bval = calloc(m, sizeof(M));
  for (int i = 0; i < m; i++) { int buf[64], k = 0, x; while (fscanf(f, "%d", &x) == 1 && x) buf[k++] = x;
    clen[i] = k; lit[i] = malloc(k * sizeof(int)); memcpy(lit[i], buf, k * sizeof(int));
    for (int j = 0; j < k; j++) { int v = abs(buf[j]) - 1; bmask[i].w[v >> 6] |= 1ULL << (v & 63); if (buf[j] < 0) bval[i].w[v >> 6] |= 1ULL << (v & 63); } }
  ord = calloc(n, sizeof(int)); pos = calloc(n, sizeof(int)); char tag[16];
  if (fscanf(f, "%15s", tag) == 1 && !strcmp(tag, "order")) { for (int d = 0; d < n; d++) { int v; if (fscanf(f, "%d", &v) != 1) exit(2); ord[d] = v - 1; } }
  else for (int d = 0; d < n; d++) ord[d] = d;
  for (int d = 0; d < n; d++) pos[ord[d]] = d;
  fclose(f); }
static int natural_order(void) { for (int d = 0; d < n; d++) if (ord[d] != d) return 0; return 1; }

static void ch_print(const char *name, Ch c) { printf("\"%s\":{\"unit\":%llu,\"log\":%llu,\"word\":%llu}", name, c.unit, c.logc, c.word); }
static Ch ch_take(void) { Ch c = ch; memset(&ch, 0, sizeof ch); return c; }

/* ============================================================ compose */
typedef struct { M f, v; } Cube;
static Cube *cubes; static u64 ncubes, capcubes;
static int **band; static int *bandn;
static u64 c_calls, c_barred, c_atres, c_setops, c_held, c_depthsum;
static int barred(M rf, M rv, int t) { c_barred++; ch.unit++; /* call */ M both = mand(rf, bmask[t]); return !meq(mand(rv, both), mand(bval[t], both)); }
static int at_residual(M rf, M rv, int t) { c_atres++; ch.unit++; M miss = mand(bmask[t], mnot(rf)); if (!mzero(miss)) return 0; return meq(mand(rv, bmask[t]), bval[t]); }
static u64 go(int d, M f, M v, u64 path) {
  c_calls++; ch.unit++; CHI(c_held, path); if (path > c_held) c_held = path;
  int all = 1; for (int t = 0; t < m; t++) { if (!barred(f, v, t)) { all = 0; break; } }
  if (all) { if (ncubes == capcubes) { u64 nc = capcubes ? 2 * capcubes : 1024; Cube *p = realloc(cubes, nc * sizeof(Cube)); if (!p) { printf("{\"error\":\"OOM\"}\n"); exit(3); }
      cur_bytes += (nc - capcubes) * sizeof(Cube); cum_bytes += nc * sizeof(Cube); if (cur_bytes > peak_bytes) peak_bytes = cur_bytes; cubes = p; capcubes = nc; }
    cubes[ncubes].f = f; cubes[ncubes].v = v; ncubes++; c_setops += 1; CHE(1); CHC(2); /* R-04(b): [region], frozenset */ c_depthsum += d; return 1; }
  if (d == n) { printf("{\"error\":\"full-depth stratum not all-barred\"}\n"); exit(4); }
  M bit = mbit(ord[d]); u64 fam = 0; CHC(2); /* R-04(b): fam = set(), frozenset(fam) */
  for (int o = 0; o < 2; o++) {
    M sf = mor(f, bit), sv = o == 0 ? mor(v, bit) : v; if (o == 1) ch.unit++;
    int skip = 0; for (int j = 0; j < bandn[d]; j++) if (at_residual(sf, sv, band[d][j])) { skip = 1; break; }
    if (skip) continue;
    u64 sub = go(d + 1, sf, sv, path + 1); c_setops += sub; CHE(sub); fam += sub; }
  c_setops += fam; CHE(fam); return fam; }

static int cube_free(Cube c) { return n - mpop(c.f); }
static void read_region(Cube c, int emit) { /* every address of a cube */
  int fr[256], k = 0; for (int v = 0; v < n; v++) if (!mtest(c.f, v)) fr[k++] = v;
  u64 lim = k >= 64 ? 0 : (1ULL << k); if (k >= 40) { hash_ok = 0; return; }
  for (u64 x = 0; x < lim; x++) { M a = c.v; CHE(1); for (int i = 0; i < k; i++) { ch.unit++; ch.word++; ch.logc += 2; if ((x >> i) & 1) a.w[fr[i] >> 6] |= 1ULL << (fr[i] & 63); }
    if (emit) { hadd(a); enum_symbols += n; CHE(n); } } }

static int run_compose(void) {
  band = calloc(n, sizeof(int *)); bandn = calloc(n, sizeof(int));
  for (int t = 0; t < m; t++) { int b = -1; for (int j = 0; j < clen[t]; j++) { int p = pos[abs(lit[t][j]) - 1]; CHI(p, b < 0 ? 0 : b); if (p > b) b = p; } band[b] = realloc(band[b], (bandn[b] + 1) * sizeof(int)); band[b][bandn[b]++] = t; CHE(1); }
  CHC((u64)n + 2);   /* R-04(b): bands' genesis list and n band lists; held = [0] */
  Ch cb = ch_take();
  M z; memset(&z, 0, sizeof z);
  go(0, z, z, 1);
  Ch cc = ch_take();
  u64 rep_bytes = ncubes * 2ULL * W * 8;
  /* reading: DECIDE */
  CHI(ncubes, 0); char *wit = malloc(n + 1); int sat = ncubes > 0; if (sat) { M a = cubes[0].v; word_of(a, wit); CHE(n); }
  Ch cd = ch_take();
  /* reading: COUNT = sum 2^radius */
  B cnt = bz(); for (u64 i = 0; i < ncubes; i++) cnt = badd(cnt, bpow2(cube_free(cubes[i])));
  Ch ck = ch_take();
  /* reading: NTH-CANON, natural order only: cubes are order prefixes, visited T before F,
     so the family in reverse is ascending lexicographic (F before T) */
  int nat = natural_order(); char nth[3][260]; B N = cnt; B ranks[3]; ranks[0] = bz();
  { /* floor(N/2) and N-1 */ B h = bz(); u64 carry = 0; for (int i = 3; i >= 0; i--) { u64 x = N.l[i]; h.l[i] = (x >> 1) | (carry << 63); carry = x & 1; } ranks[1] = h; ranks[2] = bsub(N, bfromu(1)); }
  Ch cn = {0, 0, 0}; int nth_ok = 0;
  if (nat && sat && n <= 256) {
    B *pre = xalloc((ncubes + 1) * sizeof(B)); pre[0] = bz();
    for (u64 i = 0; i < ncubes; i++) { pre[i + 1] = badd(pre[i], bpow2(cube_free(cubes[ncubes - 1 - i]))); CHE(1); }
    for (int r = 0; r < 3; r++) { u64 lo = 0, hi = ncubes; /* find j with pre[j] <= rank < pre[j+1] */
      while (hi - lo > 1) { u64 mid = (lo + hi) / 2; CHI(mid, lo); if (bnum_cmp(pre[mid], ranks[r]) <= 0) lo = mid; else hi = mid; }
      Cube c = cubes[ncubes - 1 - lo]; B off = bsub(ranks[r], pre[lo]);
      /* free variables of a prefix cube are a suffix of x1..xn; offset bits fill them, last variable least significant */
      M a = c.v; int fr[256], k = 0; for (int v = 0; v < n; v++) if (!mtest(c.f, v)) fr[k++] = v;
      for (int i = 0; i < k; i++) { int bitpos = k - 1 - i; int b = (off.l[bitpos >> 6] >> (bitpos & 63)) & 1; ch.unit++; ch.word++; ch.logc += 2; if (b) a.w[fr[i] >> 6] |= 1ULL << (fr[i] & 63); }
      word_of(a, nth[r]); CHE(n); }
    xfree(pre, (ncubes + 1) * sizeof(B)); cn = ch_take(); nth_ok = 1; }
  /* reading: ENUM */
  hsum = hxor = hcount = 0; enum_symbols = 0;
  Ch ce = {0, 0, 0}; int enum_ok = 0;
  if (getenv("MC_ENUM")) { for (u64 i = 0; i < ncubes; i++) read_region(cubes[i], 1); ce = ch_take(); enum_ok = hash_ok; }
  printf("{\"mode\":\"compose\",\"n\":%d,\"m\":%d,\"W\":%d,\"natural\":%d,\"calls_go\":%llu,\"calls_barred\":%llu,\"calls_at_residual\":%llu,\"set_element_ops\":%llu,\"depth_sum\":%llu,\"held\":%llu,\"cubes\":%llu,",
         n, m, W, nat, c_calls, c_barred, c_atres, c_setops, c_depthsum, c_held, ncubes);
  printf("\"rep_bits\":%llu,\"peak_live_bytes\":%llu,\"cum_bytes\":%llu,", rep_bytes * 8, peak_bytes, cum_bytes);
  ch_print("charge_bands", cb); printf(","); ch_print("charge_construct", cc); printf(","); ch_print("charge_decide", cd); printf(","); ch_print("charge_count", ck); printf(",");
  printf("\"sat\":%d,\"witness\":\"%s\",\"count\":\"", sat, sat ? wit : ""); bprint(stdout, cnt); printf("\"");
  if (nth_ok) { printf(",\"nth\":[\"%s\",\"%s\",\"%s\"],", nth[0], nth[1], nth[2]); ch_print("charge_nth", cn); } else printf(",\"nth\":\"NOT_APPLICABLE\"");
  if (getenv("MC_ENUM")) { if (enum_ok) { printf(",\"enum_count\":%llu,\"enum_hsum\":\"%llx\",\"enum_hxor\":\"%llx\",\"enum_symbols\":%llu,", hcount, hsum, hxor, enum_symbols); ch_print("charge_enum", ce); } else printf(",\"enum\":\"BOUNDED\""); }
  if (getenv("MC_CUBES")) { FILE *cf = fopen(getenv("MC_CUBES"), "w"); for (u64 i = 0; i < ncubes; i++) { for (int v = 0; v < n; v++) fputc(mtest(cubes[i].f, v) ? (mtest(cubes[i].v, v) ? 'T' : 'F') : '*', cf); fputc('\n', cf); } fclose(cf); }
  printf("}\n"); return 0; }

/* ============================================================ produce transcription (O-DPLL) */
/* Ledger fields, as in conventions.Ledger */
static u64 L_consult, L_chosen, L_forced, L_branches, L_closures, L_emitted, L_discarded, L_maxdepth;
static int **sidx; static int *sidxn;
typedef struct { M fixed, value; u64 *live; signed char *want; int nwant; } Frame;
static size_t frame_bytes(void) { return LW * 8 + n; }
static u64 peak_elems, cur_elems;   /* summed container elements held in all frames, H-7: exact recount over the stack and the current frame at each step (cur_elems unused since correction C-1) */
static int livecount(u64 *l) { int c = 0; for (int i = 0; i < LW; i++) c += __builtin_popcountll(l[i]); return c; }
enum { DISCH, MATCHED, FORCING, OPEN };
static int classify(int i, M fixed, M value) {
  ch.unit++; M dec = mand(bmask[i], fixed);
  if (!meq(mand(value, dec), mand(bval[i], dec))) return DISCH;
  M fr = mand(bmask[i], mnot(fixed)); if (mzero(fr)) return MATCHED;
  CH2(fr, fr); if (mpop(fr) == 1) return FORCING; return OPEN; }
static int freevar(int i, M fixed) { for (int v = 0; v < n; v++) if (mtest(bmask[i], v) && !mtest(fixed, v)) return v; return -1; }
/* want: -1 unset, 0 orient false, 1 orient true */
static int reclassify(int p, u64 *live, signed char *want, int *nwant, M fixed, M value) {
  for (int k = 0; k < sidxn[p]; k++) { int i = sidx[p][k]; CHE(1);
    if (!((live[i >> 6] >> (i & 63)) & 1)) continue;
    L_consult++;
    int c = classify(i, fixed, value);
    if (c == DISCH) { live[i >> 6] &= ~(1ULL << (i & 63)); CHE(1); continue; }
    if (c == MATCHED) return 0;
    if (c == FORCING) { int q = freevar(i, fixed); int w = mtest(bval[i], q) ? 0 : 1; CH2(bval[i], bval[i]);
      CHE(1); if (want[q] >= 0 && want[q] != w) return 0; if (want[q] < 0) (*nwant)++; want[q] = w; CHE(1); } }
  return 1; }

static u64 nth_native_target[3]; static int nth_native_k; static char nth_native[3][260]; static int nth_native_found[3];
static int run_dpll(void) {
  sidx = calloc(n, sizeof(int *)); sidxn = calloc(n, sizeof(int));
  for (int i = 0; i < m; i++) for (int v = 0; v < n; v++) if (mtest(bmask[i], v)) { sidx[v] = realloc(sidx[v], (sidxn[v] + 1) * sizeof(int)); sidx[v][sidxn[v]++] = i; CHE(1); }
  Ch cidx = ch_take();
  const char *stop = getenv("MC_STOP"); /* "first" -> stop at first model (DECIDE); else all */
  int stop_first = stop && !strcmp(stop, "first");
  const char *nt = getenv("MC_NTH"); nth_native_k = 0;
  if (nt) { nth_native_k = sscanf(nt, "%llu,%llu,%llu", &nth_native_target[0], &nth_native_target[1], &nth_native_target[2]); }
  M full = mfull(); M z; memset(&z, 0, sizeof z);
  Frame *stack = xalloc((size_t)(2 * n + 4) * sizeof(Frame)); int sp = 0;
  u64 *live0 = xalloc(LW * 8); signed char *want0 = xalloc(n); memset(want0, -1, n); int nw0 = 0; int opened = 1;
  u64 frames_popped = 0; CHC(2); /* R-04(b): live0 = set(), forcing0 = {} */
  for (int i = 0; i < m; i++) { L_consult++; int c = classify(i, z, z); if (c == DISCH) continue; if (c == MATCHED) { opened = 0; break; }
    live0[i >> 6] |= 1ULL << (i & 63); CHE(1);
    if (c == FORCING) { int q = freevar(i, z); int w = mtest(bval[i], q) ? 0 : 1; if (want0[q] >= 0 && want0[q] != w) { opened = 0; break; } if (want0[q] < 0) nw0++; want0[q] = w; CHE(1); } }
  hsum = hxor = hcount = 0; enum_symbols = 0; char wit[260]; int sat = 0;
  if (!opened) { L_closures++; goto done; }
  CHC(1); /* R-04(b): stack = [...] */
  stack[sp].fixed = z; stack[sp].value = z; stack[sp].live = live0; stack[sp].want = want0; stack[sp].nwant = nw0; sp++;
  cur_elems = livecount(live0) + nw0; peak_elems = cur_elems; /* initial frame */
  while (sp) {
    if ((u64)sp > L_maxdepth) L_maxdepth = sp;
    { u64 tot = 0; for (int k = 0; k < sp; k++) tot += livecount(stack[k].live) + stack[k].nwant; if (tot > peak_elems) peak_elems = tot; }
    Frame fr = stack[--sp]; frames_popped++; CHC(2); /* R-04(b): set(live), dict(forcing) */
    cur_elems -= livecount(fr.live) + fr.nwant;
    /* live = set(live); forcing = dict(forcing): copies */
    u64 *live = xalloc(LW * 8); memcpy(live, fr.live, LW * 8); CHE(livecount(fr.live));
    signed char *want = xalloc(n); memcpy(want, fr.want, n); int nwant = fr.nwant; CHE(nwant);
    xfree(fr.live, LW * 8); xfree(fr.want, n);
    cur_elems += livecount(live) + nwant;
    M fixed = fr.fixed, value = fr.value; int closed = 0;
    while (nwant) {
      int q = -1; for (int v = 0; v < n; v++) { CHE(1); if (want[v] >= 0) { q = v; break; } } /* min over keys */
      int w = want[q]; want[q] = -1; nwant--; CHE(1);
      if (mtest(fixed, q)) continue;
      fixed = mor(fixed, mbit(q)); if (w) value = mor(value, mbit(q));
      L_forced++;
      if (!reclassify(q, live, want, &nwant, fixed, value)) { closed = 1; break; } }
    cur_elems -= 0;
    { u64 tot = livecount(live) + nwant; for (int k = 0; k < sp; k++) tot += livecount(stack[k].live) + stack[k].nwant; if (tot > peak_elems) peak_elems = tot; }
    if (closed) { L_closures++; if (meq(fixed, full)) L_discarded++; cur_elems -= livecount(live) + nwant; xfree(live, LW * 8); xfree(want, n); continue; }
    if (meq(fixed, full)) {
      L_emitted++; hadd(value); enum_symbols += n; CHE(n);
      for (int r = 0; r < nth_native_k; r++) if (L_emitted - 1 == nth_native_target[r]) { word_of(value, nth_native[r]); nth_native_found[r] = 1; }
      if (!sat) { sat = 1; word_of(value, wit); }
      cur_elems -= livecount(live) + nwant; xfree(live, LW * 8); xfree(want, n);
      if (stop_first) goto done;
      continue; }
    int q = -1; for (int v = 0; v < n; v++) { CHE(1); if (!mtest(fixed, v)) { q = v; break; } }
    L_branches++; L_chosen++;
    { u64 tot = livecount(live) + nwant; for (int k = 0; k < sp; k++) tot += livecount(stack[k].live) + stack[k].nwant; if (tot > peak_elems) peak_elems = tot; }
    for (int o = 0; o < 2; o++) {
      M cf = mor(fixed, mbit(q)); M cv = o == 0 ? mor(value, mbit(q)) : value; CHC(2); /* R-04(b): set(live), {} */
      u64 *cl = xalloc(LW * 8); memcpy(cl, live, LW * 8); CHE(livecount(live));
      signed char *cw = xalloc(n); memset(cw, -1, n); int cn = 0;
      if (reclassify(q, cl, cw, &cn, cf, cv)) { stack[sp].fixed = cf; stack[sp].value = cv; stack[sp].live = cl; stack[sp].want = cw; stack[sp].nwant = cn; sp++;
        cur_elems += livecount(cl) + cn; }
      else { L_closures++; if (meq(cf, full)) L_discarded++; xfree(cl, LW * 8); xfree(cw, n); } }
    cur_elems -= livecount(live) + nwant; xfree(live, LW * 8); xfree(want, n); }
done:;
  Ch cs = ch_take();
  printf("{\"mode\":\"dpll\",\"n\":%d,\"m\":%d,\"stop\":\"%s\",\"ledger\":{\"consultations\":%llu,\"chosen\":%llu,\"forced\":%llu,\"branches\":%llu,\"closures\":%llu,\"emitted\":%llu,\"discarded\":%llu,\"max_depth\":%llu},",
         n, m, stop_first ? "first" : "all", L_consult, L_chosen, L_forced, L_branches, L_closures, L_emitted, L_discarded, L_maxdepth);
  printf("\"peak_frame_elements\":%llu,\"peak_live_bytes\":%llu,\"cum_bytes\":%llu,\"frames_popped\":%llu,", peak_elems, peak_bytes, cum_bytes, frames_popped);
  ch_print("charge_index", cidx); printf(","); ch_print("charge_search", cs);
  printf(",\"sat\":%d,\"witness\":\"%s\",\"enum_count\":%llu,\"enum_hsum\":\"%llx\",\"enum_hxor\":\"%llx\",\"enum_symbols\":%llu", sat, sat ? wit : "", hcount, hsum, hxor, enum_symbols);
  if (nth_native_k) { printf(",\"nth_native\":["); for (int r = 0; r < nth_native_k; r++) printf("%s\"%s\"", r ? "," : "", nth_native_found[r] ? nth_native[r] : ""); printf("]"); }
  printf("}\n"); return 0; }

/* ============================================================ C-E1 */
static u64 e_nodes; static u64 e_cubes; static B e_cnt; static Ch e_cnt_charge; static Cube e_first; static int e_have_first; static u64 e_moves; /* R-05 */
static int lit_true(int l, M f, M v) { int x = abs(l) - 1; return mtest(f, x) && (mtest(v, x) == (l > 0)); }
static int lit_false(int l, M f, M v) { int x = abs(l) - 1; return mtest(f, x) && (mtest(v, x) != (l > 0)); }
static int do_enum_ce1;
static void ce1go(M f, M v) {
  e_nodes++; ch.unit++;
  for (int i = 0; i < m; i++) { int all = 1; for (int j = 0; j < clen[i]; j++) { CHE(1); if (!lit_false(lit[i][j], f, v)) { all = 0; break; } } if (all) return; }
  int first = -1; for (int i = 0; i < m; i++) { int s = 0; for (int j = 0; j < clen[i]; j++) { CHE(1); if (lit_true(lit[i][j], f, v)) { s = 1; break; } } if (!s) { first = i; break; } }
  if (first < 0) { e_cubes++; if (!e_have_first) { e_first.f = f; e_first.v = v; e_have_first = 1; } if (do_enum_ce1) { /* correction C-2: store the cube; count and enumeration are separate phases */
      if (ncubes == capcubes) { u64 nc = capcubes ? 2 * capcubes : 1024; Cube *p = realloc(cubes, nc * sizeof(Cube)); if (!p) { printf("{\"error\":\"OOM\"}\n"); exit(3); } cur_bytes += (nc - capcubes) * sizeof(Cube); cum_bytes += nc * sizeof(Cube); if (cur_bytes > peak_bytes) peak_bytes = cur_bytes; e_moves += ncubes; cubes = p; capcubes = nc; }
      cubes[ncubes].f = f; cubes[ncubes].v = v; ncubes++; /* R-05: storage charged to ENUM */ }
    else { Cube c = {f, v}; Ch save = ch; e_cnt = badd(e_cnt, bpow2(cube_free(c))); e_cnt_charge.unit += ch.unit - save.unit; e_cnt_charge.logc += ch.logc - save.logc; e_cnt_charge.word += ch.word - save.word; ch = save; }
    return; }
  int x = -1; for (int j = 0; j < clen[first]; j++) { CHE(1); int y = abs(lit[first][j]) - 1; if (!mtest(f, y)) { x = y; break; } }
  M b = mbit(x); ce1go(mor(f, b), mor(v, b)); ce1go(mor(f, b), v); }
static int run_ce1(void) { M z; memset(&z, 0, sizeof z); e_cnt = bz(); do_enum_ce1 = getenv("MC_ENUM") != 0; hsum = hxor = hcount = 0; enum_symbols = 0;
  ce1go(z, z); Ch c = ch_take(); Ch ck = e_cnt_charge, ce = {0, 0, 0};
  if (do_enum_ce1) { for (u64 i = 0; i < ncubes; i++) e_cnt = badd(e_cnt, bpow2(cube_free(cubes[i]))); ck = ch_take();
    CHE(ncubes); CHINIT(e_moves, e_moves * sizeof(Cube)); /* R-05: cube storage and growth moves */
    for (u64 i = 0; i < ncubes; i++) read_region(cubes[i], 1); ce = ch_take(); }
  char wit[260] = ""; if (e_have_first) word_of(e_first.v, wit);
  printf("{\"mode\":\"ce1\",\"n\":%d,\"m\":%d,\"nodes\":%llu,\"cubes\":%llu,\"rep_bits\":%llu,\"count\":\"", n, m, e_nodes, e_cubes, e_cubes * 2ULL * W * 64); bprint(stdout, e_cnt);
  printf("\",\"sat\":%d,", e_cubes > 0); if (e_cubes) printf("\"witness\":\"%s\",", wit); ch_print("charge_construct", c); printf(","); ch_print("charge_count", ck);
  if (do_enum_ce1) { printf(",\"enum_count\":%llu,\"enum_hsum\":\"%llx\",\"enum_hxor\":\"%llx\",\"enum_symbols\":%llu,", hcount, hsum, hxor, enum_symbols); ch_print("charge_enum", ce); }
  printf("}\n"); return 0; }

/* ============================================================ BDD */
typedef struct { int var, lo, hi; } Node; /* var = level (depth in order); terminals 0,1 with var = n */
static Node *nd; static int nn, capn; static int *ut; static int utsz;
static u64 b_apply_calls, b_cache_hits;
static unsigned hnode(int l, int lo, int hi) { return (unsigned)((l * 12582917u) ^ (lo * 4256249u) ^ (hi * 741457u)) & (utsz - 1); }
static int mk(int l, int lo, int hi) {
  CHI(lo, hi); if (lo == hi) return lo;
  unsigned h = hnode(l, lo, hi); CHE(1);
  for (int e = ut[h]; e >= 0; e = ut[utsz + e]) { CHE(1); if (nd[e].var == l && nd[e].lo == lo && nd[e].hi == hi) return e; }
  if (nn == capn) { int nc = capn * 2; CHINIT((u64)capn + utsz + capn, (u64)capn * sizeof(Node) + ((u64)utsz + capn) * sizeof(int)); /* R-04(a): growth moves */ Node *p = realloc(nd, nc * sizeof(Node)); int *u = realloc(ut, (utsz + nc) * sizeof(int)); if (!p || !u) { printf("{\"error\":\"OOM\"}\n"); exit(3); }
    cur_bytes += (nc - capn) * (sizeof(Node) + sizeof(int)); cum_bytes += nc * (sizeof(Node) + sizeof(int)); if (cur_bytes > peak_bytes) peak_bytes = cur_bytes; nd = p; ut = u; capn = nc; }
  nd[nn].var = l; nd[nn].lo = lo; nd[nn].hi = hi; ut[utsz + nn] = ut[h]; ut[h] = nn; CHE(1); return nn++; }
/* computed table for AND, direct-mapped, cleared per clause */
typedef struct { int a, b, r; } CE; static CE *ctab; static int csz;
static int band_(int a, int b) {
  b_apply_calls++; ch.unit++;
  if (a == 0 || b == 0) return 0; if (a == 1) return b; if (b == 1) return a; if (a == b) return a;
  if (a > b) { int t = a; a = b; b = t; }
  unsigned h = (unsigned)(a * 2654435761u ^ b * 40503u) & (csz - 1); CHE(1);
  if (ctab[h].a == a && ctab[h].b == b) { b_cache_hits++; return ctab[h].r; }
  int la = nd[a].var, lb = nd[b].var, l = la < lb ? la : lb; CHI(la, lb);
  int a0 = la == l ? nd[a].lo : a, a1 = la == l ? nd[a].hi : a, b0 = lb == l ? nd[b].lo : b, b1 = lb == l ? nd[b].hi : b;
  int r = mk(l, band_(a0, b0), band_(a1, b1));
  ctab[h].a = a; ctab[h].b = b; ctab[h].r = r; CHE(1); return r; }
static int clause_bdd(int i) { /* OR of literals, built bottom-up by level */
  int lv[64], sg[64], k = clen[i];
  for (int j = 0; j < k; j++) { lv[j] = pos[abs(lit[i][j]) - 1]; sg[j] = lit[i][j] > 0; }
  for (int a = 0; a < k; a++) for (int b = a + 1; b < k; b++) if (lv[b] > lv[a]) { int t = lv[a]; lv[a] = lv[b]; lv[b] = t; t = sg[a]; sg[a] = sg[b]; sg[b] = t; }
  int r = 0; for (int j = 0; j < k; j++) r = sg[j] ? mk(lv[j], r, 1) : mk(lv[j], 1, r); return r; }
static int *mark; static B *pc; static int reach_cnt;
static void reach(int u) { if (u < 2 || mark[u]) return; mark[u] = 1; reach_cnt++; reach(nd[u].lo); reach(nd[u].hi); }
static B pcount(int u) { /* models of the sub-function over levels nd[u].var..n-1 */
  if (u == 0) return bz(); if (u == 1) return bfromu(1); if (mark[u] == 2) return pc[u];
  int l = nd[u].var; B a = pcount(nd[u].lo), b = pcount(nd[u].hi);
  int gl = nd[nd[u].lo].var - l - 1, gh = nd[nd[u].hi].var - l - 1;
  B x = bz(), y = bz(); for (int s = 0; s < 256; s++) { if ((a.l[s >> 6] >> (s & 63)) & 1 && s + gl < 256) x.l[(s + gl) >> 6] |= 1ULL << ((s + gl) & 63); if ((b.l[s >> 6] >> (s & 63)) & 1 && s + gh < 256) y.l[(s + gh) >> 6] |= 1ULL << ((s + gh) & 63); }
  ch.unit += 2; ch.logc += lmax1(bbits(a)) + lmax1(bbits(b)) + 16; ch.word += 2 * ((lmax1(bbits(a)) + 63) / 64);
  pc[u] = badd(x, y); mark[u] = 2; return pc[u]; }
static int bdd_lo(int u) { return u < 2 ? u : nd[u].lo; } static int bdd_hi(int u) { return u < 2 ? u : nd[u].hi; }
static void benum(int u, int l, M a) { /* level l, assignment so far a */
  if (u == 0) return;
  if (l == n) { hadd(a); enum_symbols += n; CHE(n); return; }
  int x = ord[l]; ch.unit++;
  if (u >= 2 && nd[u].var == l) { benum(nd[u].lo, l + 1, a); benum(nd[u].hi, l + 1, mor(a, mbit(x))); }
  else { benum(u, l + 1, a); benum(u, l + 1, mor(a, mbit(x))); } }
static int run_bdd(void) {
  capn = 1024; nd = xalloc(capn * sizeof(Node)); utsz = 1 << 20; ut = malloc((utsz + capn) * sizeof(int)); memset(ut, -1, utsz * sizeof(int));
  cur_bytes += (utsz + capn) * sizeof(int); cum_bytes += (utsz + capn) * sizeof(int); peak_bytes = cur_bytes;
  nd[0].var = n; nd[1].var = n; nn = 2; csz = 1 << 18; ctab = xalloc(csz * sizeof(CE));
  CHINIT((u64)utsz, (u64)utsz * sizeof(int)); CHINIT((u64)csz, (u64)csz * sizeof(CE)); /* R-04(a): unique table, computed table */
  int root = 1; u64 peak_nodes = 2;
  for (int i = 0; i < m; i++) { int c = clause_bdd(i); for (int h = 0; h < csz; h++) ctab[h].a = -1; CHINIT((u64)csz, (u64)csz * sizeof(CE)); /* R-04(a): cache cleared per clause */ root = band_(root, c); if ((u64)nn > peak_nodes) peak_nodes = nn; }
  Ch cb = ch_take();
  mark = xalloc(nn * sizeof(int)); reach_cnt = 0; reach(root); int final = reach_cnt + (root >= 2 ? 2 : 1);
  memset(mark, 0, nn * sizeof(int)); pc = xalloc(nn * sizeof(B));
  int sat = root != 0; ch.unit++; char wit[260] = "";
  if (sat) { M a; memset(&a, 0, sizeof a); int u = root; for (int l = 0; l < n; l++) { ch.unit++; if (u >= 2 && nd[u].var == l) { if (nd[u].lo != 0) u = nd[u].lo; else { u = nd[u].hi; a = mor(a, mbit(ord[l])); } } } word_of(a, wit); }
  Ch cd = ch_take();
  CHINIT((u64)nn, (u64)nn * sizeof(int)); /* R-04(a): memo marks cleared before counting (memset above) */
  B top = pcount(root); int g = root >= 2 ? nd[root].var : n; B cnt = bz(); for (int s = 0; s < 256; s++) if ((top.l[s >> 6] >> (s & 63)) & 1 && s + g < 256) cnt.l[(s + g) >> 6] |= 1ULL << ((s + g) & 63);
  Ch ck = ch_take();
  int nat = natural_order(); char nth[3][260]; Ch cn = {0, 0, 0}; int nth_ok = 0;
  if (nat && sat) { B N = cnt, ranks[3]; ranks[0] = bz(); B h = bz(); u64 carry = 0; for (int i = 3; i >= 0; i--) { u64 x = N.l[i]; h.l[i] = (x >> 1) | (carry << 63); carry = x & 1; } ranks[1] = h; ranks[2] = bsub(N, bfromu(1));
    for (int r = 0; r < 3; r++) { B rk = ranks[r]; M a; memset(&a, 0, sizeof a); int u = root;
      for (int l = 0; l < n; l++) { /* count of models in the F branch at level l */
        int lo, hi; if (u >= 2 && nd[u].var == l) { lo = nd[u].lo; hi = nd[u].hi; } else { lo = u; hi = u; }
        B cl = lo == 0 ? bz() : (lo == 1 ? bfromu(1) : pcount(lo)); int gap = (lo >= 2 ? nd[lo].var : n) - l - 1;
        B cf = bz(); for (int s = 0; s < 256; s++) if ((cl.l[s >> 6] >> (s & 63)) & 1 && s + gap < 256) cf.l[(s + gap) >> 6] |= 1ULL << ((s + gap) & 63);
        if (bnum_cmp(rk, cf) < 0) u = lo; else { rk = bsub(rk, cf); u = hi; a = mor(a, mbit(l)); } }
      word_of(a, nth[r]); }
    cn = ch_take(); nth_ok = 1; }
  hsum = hxor = hcount = 0; enum_symbols = 0; Ch ce = {0, 0, 0};
  if (getenv("MC_ENUM")) { M a; memset(&a, 0, sizeof a); benum(root, 0, a); ce = ch_take(); }
  printf("{\"mode\":\"bdd\",\"n\":%d,\"m\":%d,\"natural\":%d,\"final_nodes\":%d,\"peak_nodes\":%llu,\"apply_calls\":%llu,\"cache_hits\":%llu,\"rep_bits\":%llu,\"peak_live_bytes\":%llu,\"cum_bytes\":%llu,",
         n, m, nat, final, peak_nodes, b_apply_calls, b_cache_hits, (u64)final * 96, peak_bytes, cum_bytes);
  ch_print("charge_construct", cb); printf(","); ch_print("charge_decide", cd); printf(","); ch_print("charge_count", ck);
  printf(",\"sat\":%d,\"witness\":\"%s\",\"count\":\"", sat, wit); bprint(stdout, cnt); printf("\"");
  if (nth_ok) { printf(",\"nth\":[\"%s\",\"%s\",\"%s\"],", nth[0], nth[1], nth[2]); ch_print("charge_nth", cn); } else printf(",\"nth\":\"NOT_APPLICABLE\"");
  if (getenv("MC_ENUM")) { printf(",\"enum_count\":%llu,\"enum_hsum\":\"%llx\",\"enum_hxor\":\"%llx\",\"enum_symbols\":%llu,", hcount, hsum, hxor, enum_symbols); ch_print("charge_enum", ce); }
  printf("}\n"); return 0; }

/* ============================================================ O-CNT */
static signed char *asg; static u64 k_nodes;
static B cntgo(int nfree) {
  k_nodes++; ch.unit++;
  /* unit propagation to fixpoint; record trail to undo */
  int trail[512], tn = 0;
  while (1) { int unit = 0, unsat = 0, conflict = 0, uv = 0, us = 0;
    for (int i = 0; i < m; i++) { int s = 0, fcount = 0, fl = 0; for (int j = 0; j < clen[i]; j++) { CHE(1); int x = abs(lit[i][j]) - 1; if (asg[x] < 0) { fcount++; fl = lit[i][j]; } else if ((asg[x] == 1) == (lit[i][j] > 0)) { s = 1; break; } }
      if (s) continue; unsat++; if (fcount == 0) { conflict = 1; break; } if (fcount == 1 && !unit) { unit = 1; uv = abs(fl) - 1; us = fl > 0; } }
    if (conflict) { for (int t = 0; t < tn; t++) asg[trail[t]] = -1; return bz(); }
    if (!unsat) { B r = bpow2(nfree - tn); for (int t = 0; t < tn; t++) asg[trail[t]] = -1; return r; }
    if (unit) { asg[uv] = us; trail[tn++] = uv; CHE(1); continue; }
    break; }
  int x = -1; for (int i = 0; i < m && x < 0; i++) { int s = 0; for (int j = 0; j < clen[i]; j++) { int y = abs(lit[i][j]) - 1; if (asg[y] >= 0 && (asg[y] == 1) == (lit[i][j] > 0)) { s = 1; break; } } if (s) continue; for (int j = 0; j < clen[i]; j++) { int y = abs(lit[i][j]) - 1; if (asg[y] < 0) { x = y; break; } } }
  int nf = nfree - tn - 1; asg[x] = 1; B a = cntgo(nf); asg[x] = 0; B b = cntgo(nf); asg[x] = -1;
  for (int t = 0; t < tn; t++) asg[trail[t]] = -1; return badd(a, b); }
static int run_cnt(void) { asg = xalloc(n); memset(asg, -1, n); CHINIT((u64)n, (u64)n); /* R-04(a) */ B c = cntgo(n); Ch k = ch_take();
  printf("{\"mode\":\"cnt\",\"n\":%d,\"m\":%d,\"nodes\":%llu,\"count\":\"", n, m, k_nodes); bprint(stdout, c); printf("\","); ch_print("charge_count", k); printf("}\n"); return 0; }

/* ============================================================ O-EX */
static int run_ex(int argc, char **argv) {
  if (n > 24) { printf("{\"mode\":\"ex\",\"error\":\"n>24\"}\n"); return 0; }
  u64 *pm = calloc(m, 8), *nm = calloc(m, 8);
  for (int i = 0; i < m; i++) for (int j = 0; j < clen[i]; j++) { int x = abs(lit[i][j]) - 1; if (lit[i][j] > 0) pm[i] |= 1ULL << x; else nm[i] |= 1ULL << x; }
  u64 proj = 0; for (int a = 0; a < argc; a++) proj |= 1ULL << (atoi(argv[a]) - 1);
  u64 N = 1ULL << n, cnt = 0; char first[64] = ""; hsum = hxor = hcount = 0;
  unsigned char *projseen = proj ? calloc(1ULL << n, 1) : 0; u64 pcnt = 0;
  u64 *canon = 0; u64 ccap = 0;
  for (u64 k = 0; k < N; k++) { /* k enumerates words x1..xn in lexicographic order, x1 most significant */
    u64 a = 0; for (int v = 0; v < n; v++) if ((k >> (n - 1 - v)) & 1) a |= 1ULL << v;
    int ok = 1; for (int i = 0; i < m; i++) if (!((a & pm[i]) | (~a & nm[i]))) { ok = 0; break; }
    if (!ok) continue;
    if (!cnt) { M t; memset(&t, 0, sizeof t); t.w[0] = a; word_of(t, first); }
    M t; memset(&t, 0, sizeof t); t.w[0] = a; hadd(t);
    if (ccap == cnt) { ccap = ccap ? 2 * ccap : 1024; canon = realloc(canon, ccap * 8); } canon[cnt] = a; cnt++;
    if (proj && !projseen[a & proj]) { projseen[a & proj] = 1; pcnt++; } }
  printf("{\"mode\":\"ex\",\"n\":%d,\"m\":%d,\"sat\":%d,\"count\":\"%llu\",\"first_lex\":\"%s\",\"enum_count\":%llu,\"enum_hsum\":\"%llx\",\"enum_hxor\":\"%llx\"", n, m, cnt > 0, cnt, first, hcount, hsum, hxor);
  if (proj) printf(",\"count_proj\":\"%llu\"", pcnt);
  if (cnt) { char w[3][64]; u64 r[3] = {0, cnt / 2, cnt - 1}; for (int j = 0; j < 3; j++) { M t; memset(&t, 0, sizeof t); t.w[0] = canon[r[j]]; word_of(t, w[j]); } printf(",\"nth\":[\"%s\",\"%s\",\"%s\"]", w[0], w[1], w[2]); }
  printf("}\n"); return 0; }

/* ============================================================ controls */
static int run_selftest(void) {
  /* K-2: a function with a known charge: 10 mask ANDs on n = 64 -> unit 10, word 10 */
  n = 64; W = 1; M a, b; memset(&a, 0, sizeof a); memset(&b, 0, sizeof b); a.w[0] = ~0ULL; b.w[0] = 1;
  memset(&ch, 0, sizeof ch); for (int i = 0; i < 10; i++) mand(a, b); Ch k2 = ch_take();
  /* K-4: word charge at 64, 6400, 640000 bits: ceil(b/64) */
  u64 k4[3]; int bits[3] = {64, 6400, 640000}; for (int i = 0; i < 3; i++) k4[i] = (bits[i] + 63) / 64;
  /* K-5: a container copy of 37 elements charged 37 */
  memset(&ch, 0, sizeof ch); CHE(37); Ch k5 = ch_take();
  /* K-4b: log charge on 64-bit operands: l(x)+l(y) = 64 + 1 */
  memset(&ch, 0, sizeof ch); mand(a, b); Ch k4b = ch_take();
  printf("{\"mode\":\"selftest\",\"K2\":{\"unit\":%llu,\"word\":%llu,\"expected\":10},\"K4_word\":[%llu,%llu,%llu],\"K4_expected\":[1,100,10000],\"K4_log_64x1\":%llu,\"K4_log_expected\":65,\"K5\":%llu,\"K5_expected\":37}\n",
         k2.unit, k2.word, k4[0], k4[1], k4[2], k4b.logc, k5.unit);
  return 0; }

int main(int argc, char **argv) {
  if (argc < 2) return 2;
  if (!strcmp(argv[1], "selftest")) return run_selftest();
  if (argc < 3) return 2;
  load(argv[2]);
  if (!strcmp(argv[1], "compose")) return run_compose();
  if (!strcmp(argv[1], "dpll")) return run_dpll();
  if (!strcmp(argv[1], "ce1")) return run_ce1();
  if (!strcmp(argv[1], "bdd")) return run_bdd();
  if (!strcmp(argv[1], "cnt")) return run_cnt();
  if (!strcmp(argv[1], "ex")) return run_ex(argc - 3, argv + 3);
  return 2; }
