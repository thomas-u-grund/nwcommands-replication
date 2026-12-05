"""Lists of the supplement on effect coverage, built from the inventories of the released packages (../coverage/inventories)."""
import csv, os, collections
H = os.path.dirname(os.path.abspath(__file__)); INV = os.path.join(os.path.dirname(H), "coverage", "inventories"); OUT = os.path.join(H, "tables")
def esc(s): return s.replace("\\", "\\textbackslash{}").replace("_", "\\_").replace("#", "\\#").replace("&", "\\&").replace("%", "\\%").replace("|", "\\textbar{}")
def code(s): return "\\texttt{%s}" % esc(s)
# ERGM
E = [r for r in csv.DictReader(open(os.path.join(INV, "ERGM_TERMS_INVENTORY.csv"))) if r["package"] == "ergm"]
c = collections.Counter(r["nwergm_status"] for r in E)
assert (len(E), c["IMPLEMENTED"], c["PARTIAL"], c["NOT PLANNED"]) == (139, 123, 2, 14), c
with open(os.path.join(OUT, "supp_ergm.tex"), "w") as f:
    for status, title in (("PARTIAL", "Implemented in part (2 terms)"), ("NOT PLANNED", "Not implemented (14 terms)")):
        f.write("\\paragraph{%s.} %s.\n" % (title, ", ".join(code(r["term"]) + (" (valued networks only)" if False else "") for r in E if r["nwergm_status"] == status)))
    f.write("\\paragraph{Implemented (123 terms), by category of the inventory.}\n\\begin{description}\n")
    cat = collections.defaultdict(list)
    for r in E:
        if r["nwergm_status"] == "IMPLEMENTED": cat[r["category"]].append(r["term"])
    for k in sorted(cat): f.write("\\item[%s (%d)] %s\n" % (esc(k), len(cat[k]), ", ".join(map(code, sorted(cat[k], key=str.lower)))))
    f.write("\\end{description}\n")
# SAOM
R = list(csv.DictReader(open(os.path.join(INV, "SAOM_EFFECTS_INVENTORY.csv"))))
g = collections.defaultdict(list)
for r in R: g[r["RSiena_shortName"]].append(r)
imp = lambda r: r["nwsaom_status"].startswith("IMPLEMENTED")
full = [k for k, v in g.items() if all(map(imp, v))]; some = [k for k, v in g.items() if any(map(imp, v)) and not all(map(imp, v))]; none = [k for k, v in g.items() if not any(map(imp, v))]
assert (len(g), len(full) + len(some), len(full)) == (456, 418, 339)
srt = lambda l: sorted(l, key=str.lower)
with open(os.path.join(OUT, "supp_saom.tex"), "w") as f:
    f.write("\\paragraph{Every variant implemented (%d names).} {\\footnotesize %s.\\par}\n" % (len(full), ", ".join(map(code, srt(full)))))
    f.write("\\paragraph{No variant implemented (%d names).} {\\footnotesize %s.\\par}\n" % (len(none), ", ".join(map(code, srt(none)))))
    f.write("\\paragraph{Some variants implemented (%d names).} The table gives the variable types of the variants that are not implemented, or only in part.\n" % len(some))
    f.write("{\\footnotesize\\begin{longtable}{L{4.4cm}L{9.0cm}}\n\\toprule\nEffect & Variants not implemented (variable type)\\\\\n\\midrule\n\\endhead\n\\bottomrule\n\\endfoot\n")
    for k in srt(some): f.write("%s & %s\\\\\n" % (code(k), esc("; ".join(sorted({r["variable_type"] for r in g[k] if not imp(r)})))))
    f.write("\\end{longtable}}\n")
print("supplement lists:", len(E), "ergm terms;", len(g), "RSiena names:", len(full), len(some), len(none))
