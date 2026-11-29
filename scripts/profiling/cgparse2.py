"""Callgrind output with cache/branch simulation: per-event totals and top functions per step.  Usage: cgparse2.py SHORT LONG DELTA_STEPS [event] [topN]"""
import sys, re, collections
def parse(path):
    ev = None; tot = collections.defaultdict(collections.Counter); names = {}; cur = None; skip = False
    for line in open(path, errors="replace"):
        if line.startswith("events:"): ev = line.split()[1:]; continue
        if line.startswith("fn="):
            m = re.match(r"fn=\((\d+)\)(?: (.*))?", line)
            if m.group(2): names[m.group(1)] = m.group(2)
            cur = names.get(m.group(1), m.group(1)); skip = False
        elif line.startswith("cfn="):
            m = re.match(r"cfn=\((\d+)\)(?: (.*))?", line)
            if m.group(2): names[m.group(1)] = m.group(2)
        elif line.startswith("calls="): skip = True
        elif line and (line[0].isdigit() or line[0] in "+-*"):
            if skip: skip = False; continue
            p = line.split()
            if cur and ev and len(p) >= 2:
                for e, v in zip(ev, p[1:1 + len(ev)]): tot[cur][e] += int(v)
    return ev, tot
ev, a = parse(sys.argv[1]); _, b = parse(sys.argv[2]); d = float(sys.argv[3]); key = sys.argv[4] if len(sys.argv) > 4 else "Ir"; top = int(sys.argv[5]) if len(sys.argv) > 5 else 8
tot = {e: sum(b[f][e] for f in b) - sum(a[f][e] for f in a) for e in ev}
print("per step: " + "  ".join("%s %.2f" % (e, tot[e] / d) for e in ev))
rows = sorted(((b[f][key] - a[f][key] if f in a else b[f][key], f) for f in b), reverse=True)[:top]
for v, f in rows: print("  %9.3f  %5.1f%%  %s" % (v / d, 100 * v / tot[key] if tot[key] else 0, f[:80]))
