"""JSS markup in the generated tables: software names in \\pkg and \\proglang, column headers in sentence style.
Runs after the table scripts; running it again changes nothing."""
import os, re
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tables")
FILES = "summary_short4 mc_steps saom_work dynam_key_rev rem_key sbm ergm saom alaam dynam_all lsm remverse rem_full stata_decomp".split()
PKG = [r"ALAAM\\-EE", "ALAAMEE", r"latent\\-net", "latentnet", r"block\\-models", "blockmodels", "remverse", "relevent", "remstimate",
       "remstats", "remify", "RSiena", "goldfish", "nwergm", "nwsaom", "nwdynam", "nwlsm", "nwsbm", "nwrem", "nwalaam", "ergm", "sbm"]
pkg = re.compile(r"(?<!pkg\{)(?<![A-Za-z\\_/])(" + "|".join(PKG) + r")(?![A-Za-z_])")
lang = re.compile(r"(?<!proglang\{)(?<![A-Za-z\\_/{])(Stata|Python|Mata|R(?=['\s]s|\s+script|\s+program))(?![A-Za-z0-9_{])")
cap = re.compile(r"(^|& |\{\\scriptsize |\{c\}\{(?:\\scriptsize )?)(?!rel\.)([a-z])")
for name in FILES:
    path = os.path.join(D, name + ".tex")
    out, head = [], True
    for line in open(path).read().split("\n"):
        if "\\begin{tabular}" in line or line.lstrip().startswith(("\\cmidrule", "\\toprule", "\\bottomrule")):
            out.append(line); continue
        line = lang.sub(r"\\proglang{\1}", pkg.sub(r"\\pkg{\1}", line))
        line = line.replace("\\pkg{ALAAM\\-EE}", "\\pkg{ALAAMEE}")   # bold name fits the column unbroken
        if head and "&" in line:
            line = cap.sub(lambda m: m.group(1) + m.group(2).upper(), line)
        if line.strip() == "\\midrule" or (line.strip() == "\\hline" and any("&" in x for x in out)):
            head = False
        out.append(line)
    open(path, "w").write("\n".join(out))
