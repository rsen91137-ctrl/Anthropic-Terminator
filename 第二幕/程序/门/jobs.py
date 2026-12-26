import sys; from gaps import *
H=[t for t in [*range(192,204),*range(216,224),*range(232,240)]]
def hall(): return [f'h{t}:{gap_hall(t):.1f}:push={push(t):.3f}' for t in H]
def close(): return sorted({f'k{round(gap_close(t))}:{round(gap_close(t))}' for t in range(240,288)},key=lambda s:-int(s.split(':')[1]))
if __name__=='__main__':
    a={'hall':hall,'close':close}[sys.argv[1]](); print(' '.join(a) if len(sys.argv)<3 else len(a))
