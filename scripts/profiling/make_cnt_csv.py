"""Parse the callgrind call counts of every counting run in results/cnt into results/cnt_counts.csv (program, model, seed, function counts)."""
import os, re, glob, csv, sys
B = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(B, "scripts", "profiling")); import cnt_parse as C
PAT = {"rsiena": {"ministeps": r"^siena::NetworkVariable::calculateTieFlipProbabilities", "simulated_periods": r"^siena::EpochSimulation::runEpoch"},
       "nwsaom": {"ministeps": r"^eval_network_alternatives_l", "simulated_periods": r"^simulate_period"},
       "sbm": {"vem_iterations": r"^SBM::m_step\(\)$", "vem_runs": r"^Rcpp::Vector<19, Rcpp::PreserveStorage> estim<"},
       "blockmodels": {"vem_iterations": r"^SBM::m_step\(\)$", "vem_runs": r"^Rcpp::Vector<19, Rcpp::PreserveStorage> estim<"},
       "nwsbm": {"vem_iterations": r"^m_step_sbm$", "vem_runs": r"^vem_tol$"}}
w = csv.writer(open(os.path.join(B, "results", "cnt_counts.csv"), "w", newline="")); w.writerow(["program", "model", "seed", "quantity", "count"])
for d in sorted(glob.glob(os.path.join(B, "results", "cnt", "*.done"))):
    base = os.path.basename(d)[:-5]; m = re.match(r"([a-z]+)_(.+)_(\d+)$", base)
    if not m or m.group(1) not in PAT: continue
    prog, model, seed = m.groups(); pats = PAT[prog]
    c = C.count(os.path.join(B, "results", "cnt", base), list(pats.values()))
    for q, p in pats.items(): w.writerow([prog, model, seed, q, c[p]])
print("written results/cnt_counts.csv")
