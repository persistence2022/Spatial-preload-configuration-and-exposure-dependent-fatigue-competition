from pathlib import Path
import csv
import math
from decimal import Decimal, localcontext
from functools import lru_cache

ROOT = Path(__file__).resolve().parent
C = math.log(2 * math.pi) / 2
GROUPS = 'MSW'

@lru_cache(None)
def gauss(n):
    points = []
    for k in range(1, n + 1):
        x = math.cos(math.pi * (k - 0.25) / (n + 0.5))
        for _ in range(12):
            a, b = 1.0, x
            for j in range(2, n+1):
                a, b = b, ((2*j-1)*x*b - (j-1)*a)/j
            deriv = n * (a - x*b)/(1-x*x)
            step = b / deriv
            if abs(step) <= 2e-16:
                break
            x -= step
        points.append((x, math.log(2/((1-x*x)*deriv*deriv))))
    return points

def log_tail(x):
    if x < 24:
        return math.log(math.erfc(x / math.sqrt(2))/2)
    term = total = 1.0
    for j in range(1, 13):
        term *= -(2*j-1)/(x*x)
        total += term
    return -x*x/2 - C - math.log(x) + math.log(total)

def integrate(logf, cuts, n):
    terms = []
    for a,b in zip(cuts,cuts[1:]):
        if b <= a:
            continue
        radius = (b-a)/2
        center = (b+a)/2
        terms.extend(logf(center+radius*x) + w + math.log(radius) for x,w in gauss(n))
    m = max(terms)
    return m + math.log(math.fsum(math.exp(y-m) for y in terms))

def probability(A, B, i, j, n):
    if i == j:
        a,b = sorted(max(A[k]-A[i],B[k]-B[i]) for k in range(3) if k!=i)
        mode = -max(0, b/2, (a+b)/3)
        cuts = [mode + t for t in [-16,-9,-4,0,4,9,16]]
        return integrate(lambda z: -z*z/2-C+log_tail(z+a)+log_tail(z+b),cuts,n)
    lo,hi = A[j]-A[i], B[j]-B[i]
    if hi <= lo:
        return -math.inf
    k = 3-i-j
    a,b = A[k]-A[i], B[k]-B[j]
    cuts = [lo,min(hi,max(lo,a-b)),hi]
    return integrate(lambda x: -x*x/4 - 0.5*math.log(4*math.pi) +
        log_tail(max(a-x/2,b+x/2)/math.sqrt(1.5)),cuts,n)

def decimal_probability(logp):
    if logp == -math.inf:
        return Decimal(0)
    with localcontext() as c:
        c.prec = 14
        return Decimal(logp).exp()

def evaluate(row, cv, n):
    d = [[float(row[g+k]) for g in GROUPS] for k in '12']
    if cv == 0:
        m,l = [r.index(max(r)) for r in d]
        p = [[Decimal(i==m and j==l) for j in range(3)] for i in range(3)]
    elif d[0][0] == d[1][0] == 0:
        a,b = [math.log(r[1] / r[2]) / math.sqrt(2*math.log1p(cv*cv)) for r in d]
        p = [[Decimal(0) for j in range(3)] for i in range(3)]
        p[1][1] = decimal_probability(log_tail(-min(a,b)))
        p[2][2] = decimal_probability(log_tail(max(a,b)))
        if a != b:
            i,j = (1,2) if a > b else (2,1)
            p[i][j] = decimal_probability(integrate(lambda z: -z*z/2-C,sorted([a,b]),n))
    else:
        assert all(v>0 for r in d for v in r)
        s = math.sqrt(math.log1p(cv*cv))
        a,b = [[math.log(x/r[0])/s for x in r] for r in d]
        p = [[decimal_probability(probability(a,b,i,j,n)) for j in range(3)] for i in range(3)]
    assert abs(sum(sum(r) for r in p) - 1) < 1e-12
    flat = {'p_'+g+h:p[i][j] for i,g in enumerate(GROUPS) for j,h in enumerate(GROUPS)}
    for k,matrix in enumerate([p,list(zip(*p))],1):
        flat.update({f'p{k}_{label}':sum(r) for r,label in zip(matrix,['main','side','weld'])})
    flat['switch_probability'] = sum(p[i][j] for i in range(3) for j in range(3) if i != j)
    return dict(bolt=row.get('bolt','EC3'),pair=row.get('pair','low_cycle1_to_cycle2'),
                weld_view=row['weld'],cv=cv,rho=0,**flat)


def grid(tag,n):
    with (ROOT/(tag+'_damage.csv')).open(encoding='utf-8',newline='') as f:
        return [evaluate(r,k/40,n) for r in csv.DictReader(f) for k in range(21)]

def export(tag):
    values,refined = grid(tag,36),grid(tag,64)
    assert len(values)==len(refined)=={'DN63':252,'CH83':336}[tag]
    for row,check in zip(values,refined):
        for k,x in row.items():
            if isinstance(x,Decimal):
                y=check[k]
                assert (x==0)==(y==0)
                assert abs(x-y)<=Decimal('1e-10')*abs(y)
    with (ROOT/(tag+'_joint.csv')).open('w',encoding='utf-8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(values[0]))
        writer.writeheader()
        for row in values:
            writer.writerow({k:format(x,'.11E') if isinstance(x,Decimal) and x else x
                             for k,x in row.items()})

if __name__=='__main__':
    for tag in ['DN63','CH83']:
        export(tag)
