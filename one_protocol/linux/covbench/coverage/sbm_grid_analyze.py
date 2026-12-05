import re,collections,csv,statistics as st
idx={r['file']:r for r in csv.DictReader(open('data/sbmgrid/index.csv'))}
d=collections.defaultdict(dict)
for l in open('logs/sbm_grid.log'):
    m=re.match(r'G (\S+) opt\[(.*?)\] rc (\d+) secs\s+([\d.]+) Q (\S+) ICL\s+(\S+)',l)
    if m: d[m.group(1)][m.group(2)]=(int(m.group(3)),float(m.group(4)),m.group(5),float(m.group(6)) if m.group(6) not in('.','') else None)
opts=['','fast','restarts(2)','restarts(20)']
full=[f for f,v in d.items() if all(o in v for o in opts)]
print(len(full),'networks with all four settings')
base='restarts(20)'
for o in ['','fast','restarts(2)']:
    sameQ=0; worse=0; loss=[]; tr=[]
    for f in full:
        a=d[f][o]; b=d[f][base]
        if a[0]!=0 or b[0]!=0: continue
        if a[2]==b[2]: sameQ+=1
        if a[3] is not None and b[3] is not None and a[3]<b[3]-0.5: worse+=1; loss.append(b[3]-a[3])
        tr.append(b[1]/a[1])
    n=len(full)
    print('%-12s same Q as restarts(20): %d/%d (%.1f%%); ICL lower by >0.5: %d (max loss %.1f); median speed-up vs restarts(20) %.2fx'%(o or 'default',sameQ,n,100*sameQ/n,worse,max(loss) if loss else 0,st.median(tr)))
# by size
for o in ['fast','restarts(2)']:
    for n in (50,100,200,300):
        fs=[f for f in full if int(idx[f]['n'])==n]
        sameQ=sum(1 for f in fs if d[f][o][2]==d[f]['restarts(20)'][2])
        tr=st.median(d[f]['restarts(20)'][1]/d[f][o][1] for f in fs)
        print(o,'n=%d same Q %d/%d speed-up %.2f'%(n,sameQ,len(fs),tr))
