"""Optional E4363 discovery check. No SAT conclusion is used as an asymptotic proof."""
from itertools import product
import z3

def main():
    small=range(2)
    carrier=range(4)
    f=z3.Function('product',z3.IntSort(),z3.IntSort(),z3.IntSort())
    s=z3.Solver()
    for x,y in product(carrier,repeat=2):
        s.add(f(x,y)>=0,f(x,y)<4)
    for a,b,c,d in product(small,repeat=4):
        s.add(f(a,f(b,c))==f(b,f(a,d)),f(a,f(b,c))>=2)
    # The two inputs 0,1 denote large blocks, and 2,3 singleton outputs.
    s.add(f(0,0)==1,f(0,1)!=f(1,1))
    assert s.check()==z3.sat
    # Select the displayed representative. Singleton rows are unconstrained.
    witness=[[1,2,2,3],[3,3,3,2],[2]*4,[2]*4]
    for x,y in product(carrier,repeat=2):
        s.add(f(x,y)==witness[x][y])
    assert s.check()==z3.sat
    for a,b,c,d in product(small,repeat=4):
        assert witness[a][witness[b][c]]==witness[b][witness[a][d]]
    print('E4363 template with two large blocks and two singletons')
    print('PASS',witness)

if __name__=='__main__':
    assert __debug__
    main()
