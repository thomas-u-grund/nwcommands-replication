"""Parse callgrind output (--dump-instr=no): self Ir and call counts per function; diff of two runs (long minus short) divided by the difference in phase-3 length
= instructions per phase-3 simulation per function.  Usage: python3 cgparse.py SHORT.out LONG.out DELTA_SIMS [topN] [filter-substring]"""
import sys, re, collections
def parse(path):
    selfc = collections.Counter(); calls = collections.Counter(); names = {}; cur = None; skip = False
    def nm(tok):
        m = re.match(r"\((\d+)\)(?: (.*))?", tok)
        if m.group(2): names[m.group(1)] = m.group(2)
        return names.get(m.group(1), m.group(1))
    for line in open(path, errors="replace"):
        if line.startswith("fn="): cur = nm(line[3:].strip()); skip = False
        elif line.startswith("cfn="): nm(line[4:].strip()); cfn = names.get(re.match(r"\((\d+)", line[4:]).group(1))
        elif line.startswith("calls="):
            calls[cfn] += int(line.split()[0][6:]); skip = True
        elif line and (line[0].isdigit() or line[0] in "+-*"):
            if skip: skip = False; continue
            parts = line.split()
            if cur and len(parts) >= 2:
                try: selfc[cur] += int(parts[1])
                except ValueError: pass
    return selfc, calls
a_s, a_c = parse(sys.argv[1]); b_s, b_c = parse(sys.argv[2]); d = float(sys.argv[3]); top = int(sys.argv[4]) if len(sys.argv) > 4 else 25
tot = sum(b_s.values()) - sum(a_s.values())
print("total Ir per simulation: %.0f  (long %d short %d)" % (tot / d, sum(b_s.values()), sum(a_s.values())))
rows = [(b_s[f] - a_s.get(f, 0), b_c[f] - a_c.get(f, 0), f) for f in b_s]
rows.sort(reverse=True)
print("  Ir/sim      share   calls/sim  Ir/call  function")
for ir, cl, f in rows[:top]:
    print("%9.0f  %6.1f%%  %9.1f  %7.1f  %s" % (ir / d, 100 * ir / tot, cl / d, (ir / cl if cl > 0 else 0), f[:90]))
