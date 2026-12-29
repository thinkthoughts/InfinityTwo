"""RLT-RL-004B oracle O-6: exact ranks over Q by fraction-free (Bareiss) elimination on integer matrices.
Written separately from R-KER and from every method. usage: python3 -I -B ranks4b.py OUT.json [--quick]
A = S + S^-1 is the ring's adjacency, so T = A / 2: rank T = rank A, rank T^2 = rank A^2,
I - T/2 = (4I - A)/4, T - I = (A - 2I)/2. Covers H-5 (M = 3..128), H-19' (C-U1, C-U2, C-M1, C-M2, C-N1 for the
registered M), P-11 and N-9."""
import json, sys, time
sys.dont_write_bytecode = True

REG_M = [3, 4, 5, 6, 7, 8, 12, 16, 32, 64, 128]


def rank(rows):
    a = [list(r) for r in rows]; n = len(a); m = len(a[0]) if a else 0
    r = 0; prev = 1
    for c in range(m):
        p = next((i for i in range(r, n) if a[i][c] != 0), None)
        if p is None: continue
        a[r], a[p] = a[p], a[r]
        piv = a[r][c]
        for i in range(r + 1, n):
            aic = a[i][c]
            row_i = a[i]; row_r = a[r]
            for j in range(c + 1, m):
                qq, rm = divmod(row_i[j] * piv - aic * row_r[j], prev)
                if rm: raise ArithmeticError('inexact Bareiss step')
                row_i[j] = qq
            row_i[c] = 0
        prev = piv; r += 1
        if r == n: break
    return r


def adj(M):
    return [[(1 if (j - i) % M in (1, M - 1) else 0) * (2 if M == 2 else 1) for j in range(M)] for i in range(M)]


def mul(A, B):
    n = len(A); return [[sum(A[i][t] * B[t][j] for t in range(n)) for j in range(n)] for i in range(n)]


def shift(A, s):
    return [[A[i][j] + (s if i == j else 0) for j in range(len(A))] for i in range(len(A))]


def main():
    out = sys.argv[1]; quick = '--quick' in sys.argv
    t0 = time.time(); res = {'H-5': {}, 'H-19p': {}, 'P-11': {}, 'N-9': {}}
    Ms = range(3, 33 if quick else 129)
    for M in Ms:
        A = adj(M); rA = rank(A); rA2 = rank(mul(A, A))
        pred = M - 2 if M % 4 == 0 else M
        ent = {'rank_T': rA, 'rank_T2': rA2, 'predicted_rank_T': pred, 'holds': rA == pred and rA2 == rA}
        if M % 4 == 0:
            p = [[1, 0, -1, 0][i % 4] for i in range(M)]; q = [[0, 1, 0, -1][i % 4] for i in range(M)]
            ent['p_in_kernel'] = all(sum(A[i][j] * p[j] for j in range(M)) == 0 for i in range(M))
            ent['q_in_kernel'] = all(sum(A[i][j] * q[j] for j in range(M)) == 0 for i in range(M))
            ent['holds'] = ent['holds'] and ent['p_in_kernel'] and ent['q_in_kernel']
        res['H-5'][str(M)] = ent
    for M in [m for m in REG_M if (m <= 32 or not quick)]:
        A = adj(M)
        u2 = rank(shift([[-x for x in r] for r in A], 4))           # 4I - A
        m2 = rank(shift(A, -2))                                      # A - 2I
        aug = [r + [2] for r in shift(A, -2)]                        # (A - 2I) u = 2c 1 with c = 1
        n1 = rank(aug)
        res['H-19p'][str(M)] = {'C-U2_rank': u2, 'C-U2_unique': u2 == M, 'C-M2_rank': m2, 'C-M2_line': m2 == M - 1,
                                'C-N1_rank_aug': n1, 'C-N1_empty': n1 > m2}
    res['H-19p']['C-U1'] = {'rank': rank([[1, -1], [1, 1]]), 'unique': rank([[1, -1], [1, 1]]) == 2}
    res['H-19p']['C-M1'] = {'rank': rank([[1, -1], [-1, 1]]), 'line': rank([[1, -1], [-1, 1]]) == 1}
    A4 = adj(4)
    res['P-11'] = {'hand': {'I-T/2': 4, 'T-I': 3}, 'O-6': {'I-T/2': rank(shift([[-x for x in r] for r in A4], 4)), 'T-I': rank(shift(A4, -2))}}
    res['P-11']['pass'] = res['P-11']['hand'] == res['P-11']['O-6']
    r5 = rank(adj(5))
    res['N-9'] = {'M': 5, 'kernel_dimension': 5 - r5, 'stored_coordinates': 5 - (5 - r5), 'caught': 5 - r5 == 0}
    res['seconds'] = round(time.time() - t0, 1)
    json.dump(res, open(out, 'w'), sort_keys=True, indent=0)


if __name__ == '__main__':
    main()
