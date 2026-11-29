import os,re,glob,collections
res={}
for pkg in ('nwdynam','nwlsm','nwsbm','nwsaom','nwergm'):
    rows=[]
    for d in sorted(glob.glob('suites/%s/*/'%pkg)):
        t=os.path.basename(d.rstrip('/')); rt=os.path.join(d,'res.txt'); lg=os.path.join(d,'run.log')
        if not os.path.exists(rt): rows.append((t,'running',0)); continue
        rc=int(re.search(r'rc=(\d+)',open(rt).read()).group(1)); txt=open(lg,errors='replace').read() if os.path.exists(lg) else ''
        errs=len(re.findall(r'^r\(\d+\);?\s*$',txt,re.M)); af=len(re.findall(r'assertion is false',txt))
        endok='end of do-file' in txt[-400:]
        passn=len(re.findall(r'^(PASS|ALL OK|ALL TESTS PASSED)|: ALL OK|ALL TESTS PASSED',txt,re.M))
        ok=(rc==0 and errs==0 and af==0 and endok)
        rows.append((t,'ok' if ok else 'FAIL rc=%d r()=%d assert=%d end=%s'%(rc,errs,af,endok),passn))
    res[pkg]=rows
    n=len(rows); k=sum(1 for r in rows if r[1]=='ok'); run=sum(1 for r in rows if r[1]=='running')
    print('%-8s tests %3d  ok %3d  failed %3d  running %3d'%(pkg,n,k,n-k-run,run))
    for r in rows:
        if r[1] not in('ok','running'): print('    ',r[0],r[1])
