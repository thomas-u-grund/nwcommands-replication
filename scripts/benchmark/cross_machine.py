import csv,sys,collections,statistics as st
def load(p):
    g=collections.defaultdict(lambda: collections.defaultdict(list)); bad=collections.Counter()
    for r in csv.DictReader(open(p)):
        if r['cell'] in ('X8',): continue
        if r['status']!='ok': bad[(r['impl'],r['status'])]+=1; continue
        if r['secs'] in('','NA'): continue
        g[r['cell']][r['impl']].append(float(r['secs']))
    return g,bad
def ratios(g,a,b):
    return {c:st.median(d[a])/st.median(d[b]) for c,d in g.items() if len(d.get(a,[]))>=3 and len(d.get(b,[]))>=3}
PAIRS={'dynam':[('gf_default','nwdynam'),('gf_default_c','nwdynam')],'saom_main':[('RSiena','nwsaom')],'saom_extra':[('RSiena','nwsaom')],'ergm':[('ergm','nwergm')],'lsm':[('latentnet','nwlsm')],'sbm':[('sbm','nwsbm'),('blockmodels','nwsbm')]}
roots=sys.argv[1:]
for study,prs in PAIRS.items():
    for a,b in prs:
        out=[]
        for root in roots:
            try: g,bad=load(f'{root}/{study}.csv')
            except FileNotFoundError: out.append('n/a'); continue
            if study.startswith('saom'): pass
            v=sorted(ratios(g,a,b).values())
            out.append(f"{len(v):3d} cells median {st.median(v):6.2f} range {v[0]:.2f}-{v[-1]:.2f}" if v else 'none')
        print(f"{study:10s} {a:13s}/{b:8s} | "+" | ".join(out))
