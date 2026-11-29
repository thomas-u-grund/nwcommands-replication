"""Concurrency check of the paper: 29 combinations of cell and program, fitted again one at a time on an idle machine, against the same fits
(same seed, same script) of the main study. The first control file also holds rows of nwsaom that stopped with an error (hence its name); only rows with
status "ok" are used, and control_saom.csv holds the repeated nwsaom fits.  Run: python3 -I scripts/checks/concurrency.py"""
import csv,statistics as st
import os
M=os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),'timings/runs/rerun_3390')
def load(f): return list(csv.DictReader(open(f)))
ctl=load(f'{M}/control/control_nwsaom_rows_INVALID_error.csv')+load(f'{M}/control/control_saom.csv')
main=[]
for f in ('final/dynam','ergm_final/ergm','final/lsm','final/saom_main','final/saom_extra','final/v110_sbm'): main+=load(f'{M}/{f}.csv')
def idx(rs):
    return {(r['cell'],r['impl'],r['rep']):float(r['secs']) for r in rs if r['status']=='ok' and r['secs'] not in ('','NA')}
c,m=idx(ctl),idx(main)
keys=sorted({k[:2] for k in c})
rat={}
for k in keys:
    reps=[r for (a,b,r) in c if (a,b)==k and (k[0],k[1],r) in m]
    if reps: rat[k]=st.median(c[k+(r,)] for r in reps)/st.median(m[k+(r,)] for r in reps)
    else: print('unmatched',k)
v=sorted(rat.values()); print('combos',len(v),'cells',len({k[0] for k in rat}),'median %.3f range %.3f %.3f'%(st.median(v),v[0],v[-1]))
for lab,t in (('R',False),('Stata',True)):
    w=[x for k,x in rat.items() if k[1].startswith('nw')==t]; print(lab,len(w),round(st.median(w),3))
for k,x in sorted(rat.items(),key=lambda t:t[1])[:4]+sorted(rat.items(),key=lambda t:t[1])[-4:]: print(k,round(x,3))
