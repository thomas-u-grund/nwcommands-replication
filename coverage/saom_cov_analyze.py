import csv,collections,statistics as st,re
R=collections.defaultdict(list)
for r in csv.DictReader(open('coverage/saom_cov_R.csv')):
    R[(int(r['idx']),r['short'])].append(r)
N=collections.defaultdict(list)
for l in open('logs/saom_cov.log'):
    m=re.match(r'COV (\d+) (\S+) (\d+) rc (\d+) secs\s+([\d.]+) tconv\s+(\S+) b\s+(\S+) se\s+(\S*)',l)
    if m: N[(int(m.group(1)),m.group(2))].append(dict(seed=int(m.group(3)),rc=int(m.group(4)),tc=m.group(6),b=m.group(7),se=m.group(8)))
def num(x):
    try: return float(x)
    except: return None
rows=[]
for k in sorted(N):
    rs=R.get(k,[]); ns=N[k]
    nw_ok=[num(x['b']) for x in ns if x['rc']==0 and num(x['b']) is not None]
    nw_rc=[x['rc'] for x in ns]
    r_ok=[num(x['b']) for x in rs if x['rc']=='0' and num(x['b']) is not None]
    r_se=[num(x['se']) for x in rs if x['rc']=='0' and num(x['se']) is not None]
    rows.append((k,len(nw_ok),len(r_ok),nw_rc,st.median(nw_ok) if nw_ok else None,st.median(r_ok) if r_ok else None,st.median(r_se) if r_se else None))
tot=len(rows)
ran=sum(1 for r in rows if r[1]>0); both=[r for r in rows if r[1]>0 and r[2]>0]
print('effects probed',tot,'nwsaom ran on >=1 seed',ran,'both programs produced estimates',len(both))
ok=[];bad=[]
for k,a,b,rc,mn,mr,se in both:
    d=abs(mn-mr)/se if se else None
    (ok if d is not None and d<=0.5 else bad).append((k,round(mn,3),round(mr,3),round(d,2) if d is not None else None))
print('within 0.5 RSiena SE (median over seeds):',len(ok),'; larger:',len(bad))
print('larger:',bad)
print('nwsaom did not run:',[(r[0][1],r[3]) for r in rows if r[1]==0])
print('RSiena failed:',[r[0][1] for r in rows if r[2]==0])
