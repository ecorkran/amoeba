import glob,collections
for p in sorted(glob.glob('/tmp/lock-*.txt')):
    L=[l.split(None,4) for l in open(p) if l[0]=='H']; r=[(float(a),float(b),float(c),n.strip()) for _,a,b,c,n in L]
    if len(r)<800: continue
    t=[x[0] for x in r if x[3]=='session_tick'][0]; b=collections.Counter(); c=collections.Counter(); g=collections.defaultdict(list)
    for a,d,u,n in r:
        if a>=t: b[int(a-t)]+=d; c[int(a-t)]+=u; g[n].append((d,u))
    print('TRACE',p,len(r)); print('TRACE wall/s',[round(b[k],2) for k in range(20)]); print('TRACE cpu/s ',[round(c[k],2) for k in range(20)])
    for n,v in sorted(g.items(),key=lambda x:-sum(d for d,_ in x[1])): w=sorted(d for d,_ in v); print('TRACE',n,len(v),f'total {sum(w):.2f} cpu {sum(u for _,u in v):.2f} median {w[len(w)//2]*1000:.0f} max {w[-1]*1000:.0f}')
    for a,d,u,n in sorted(r,key=lambda x:-x[1])[:6]: print('TRACE long',f'at {a-t:.2f} {d:.2f}s cpu {u:.2f}',n)
    for l in [l for l in open(p) if l[0]=='S'][:12]: print('TRACE',l.strip()[:420])
