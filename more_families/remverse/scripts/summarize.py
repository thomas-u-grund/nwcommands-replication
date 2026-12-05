import csv, re, statistics as st, collections, os
H=os.path.expanduser("~/nwtest/remverse"); O=os.path.expanduser("~/nwtest/one/timings/runs/one")
hdr="pkg,cell,group,rank,impl,rep,status,load1,n_other,wall,secs,converged,iters,ll,names,ests,ses,info,start".split(",")
rv=list(csv.DictReader(open(H+"/raw/rv_fixed.csv")))+list(csv.DictReader(open(H+"/raw/rv2.csv")))
def kv(info,k): return float(re.search(k+r"=([0-9.]+)",info).group(1))
nm=collections.defaultdict(list); rl=collections.defaultdict(list)
for s in "S1 S2 S3 S4 S5".split():
    for r in csv.DictReader(open(f"{O}/rem__{s}_.csv")):
        (nm if r["impl"]=="nwrem" else rl)[(r["cell"],r["impl"])].append(r)
def vec(r):
    n=[re.sub(r"(_cov.*|\.1)$","",x).lower() for x in r["names"].split("\t")]
    return dict(zip(n,[float(x) for x in r["ests"].split("\t")])), dict(zip(n,[float(x) if x not in("NA","") else float('nan') for x in r["ses"].split("\t")]))
med=lambda x: st.median(x)
size={"e200":"e200","e5000":"e5000","e20000":"e20000"}
order=["e200","e1000","e5000_n20","e5000","e5000_n100","e20000"]
cells=sorted({r["cell"] for r in rv}, key=lambda c:(c.split("_")[0],order.index(c.split("_",2)[-1] if c.split("_")[0]!="S3" and c.split("_")[0]!="S1" else c.split("_",2)[-1]) if False else order.index(re.search(r"_(e\d+(?:_n\d+)?)$",c).group(1))))
out=[["cell","n_ok","prep_s(remify+remstats)","est_s(remstimate)","total_s","nwrem_s","relevent_hessT_s","total/nwrem","maxrss_MB","ll_remverse","ll_nwrem","dll","converged_5","iters","max|d|/SE_nwrem","max|d|/SE_remstimate","SE ratio remstimate/nwrem (min-max)"]]
for c in cells:
    R=[r for r in rv if r["cell"]==c and r["status"]=="ok"]
    prep=med([kv(r["info"],"t_prep") for r in R]); est=med([kv(r["info"],"t_est") for r in R]); tot=med([float(r["secs"]) for r in R])
    N=nm[(c,"nwrem")]; Nok=[float(r["secs"]) for r in N if r["status"]=="ok"]
    T=[float(r["secs"]) for r in rl[(c,"relevent_hessT")] if r["status"]=="ok"]; nT=len(rl[(c,"relevent_hessT")])
    r1=R[0]; e,s=vec(r1); ne,ns=vec([r for r in N if r["status"]=="ok"][0])
    dE=max(abs(e[k]-ne[k]) for k in ne); dS=max(abs(e[k]-ne[k])/ns[k] for k in ne); dR=max(abs(e[k]-ne[k])/s[k] for k in ne)
    ratio=[s[k]/ns[k] for k in ne]
    nll=float([r for r in N if r["status"]=="ok"][0]["ll"])
    out.append([c,len(R),f"{prep:.3f}",f"{est:.3f}",f"{tot:.3f}",f"{med(Nok):.4f}",(f"{med(T):.2f}" if T else "NA")+(f" ({len(T)}/{nT} ok)" if len(T)<nT else ""),f"{tot/med(Nok):.0f}",f"{max(kv(r['info'],'maxrss_MB') for r in R):.0f}",f"{float(r1['ll']):.6f}",f"{nll:.6f}",f"{float(r1['ll'])-nll:.1e}",f"{sum(int(r['converged']) for r in R)}/{len(R)}",r1["iters"],f"{dS:.4f}",f"{dR:.4f}",f"{min(ratio):.2f}-{max(ratio):.2f}"])
w=csv.writer(open(H+"/raw/summary30.csv","w",newline="")); w.writerows(out)
for o in out: print(" | ".join(map(str,o)))
