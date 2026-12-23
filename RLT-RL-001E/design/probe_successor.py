import itertools
def models(t,n,f3):
    """Structures of size n with numerals 0..t (numeral k = S^k(0)), all FIN-SAT axioms except where noted."""
    out=[]
    D=range(n)
    for z in D:
        for S in itertools.product(D,repeat=n):
            num=[z]
            for _ in range(t): num.append(S[num[-1]])
            T=num[t]
            if set(num)!=set(D): continue                      # F1: every element is a numeral 0..t
            if len(set(num))!=t+1: continue                     # D: distinct numerals
            if S[T]!=T: continue                                # F2
            if z in S: continue                                 # Q2
            if not all(f3(S,x,y,T) for x in D for y in D): continue
            out.append((z,S))
    return out
orig=lambda S,x,y,T: S[x]!=S[y] or x==y or (x==T and y==T)
corr=lambda S,x,y,T: S[x]!=S[y] or x==y or S[x]==T
for t in range(0,5):
    print(t,'original F3:',sum(len(models(t,n,orig)) for n in range(1,t+3)),' corrected F3:',sum(len(models(t,n,corr)) for n in range(1,t+3)))
def gen(t,n,need):
    out=0
    for z in range(n):
        for S in itertools.product(range(n),repeat=n):
            num=[z]
            for _ in range(t): num.append(S[num[-1]])
            T=num[t]; D=range(n)
            ax={'F1':set(num)==set(D),'N':len(set(num))==t+1,'F2':S[T]==T,'Q2':z not in S,
                'F3':all(S[x]!=S[y] or x==y or S[x]==T for x in D for y in D)}
            if all(ax[a] for a in need): out+=1
    return out
print('drop F3 and Q2 (F1,N,F2 only):',[sum(gen(t,n,['F1','N','F2']) for n in range(1,t+3)) for t in range(1,5)])
print('drop N (F1,F2,F3,Q2):',[[gen(t,n,['F1','F2','F3','Q2']) for n in range(1,t+2)] for t in range(1,5)])
print('drop F1 (N,F2,F3,Q2), sizes t+1..t+3:',[[gen(t,n,['N','F2','F3','Q2']) for n in range(t+1,t+4)] for t in range(1,4)])
