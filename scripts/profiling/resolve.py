"""Resolve a .pcs file of the sampler: python3 resolve.py FILE [TOPN]: by library, and by function for the libraries named in WANT (env, comma list of substrings)."""
import sys, os, subprocess, collections, re
f = sys.argv[1]; top = int(sys.argv[2]) if len(sys.argv) > 2 else 25
want = [w for w in os.environ.get("WANT", "RSiena.so,saom_sim").split(",") if w]
maps = []; pcs = []
for l in open(f):
    if l.startswith("M "):
        p = l[2:].split(None, 5)
        a, b = [int(x, 16) for x in p[0].split("-")]; off = int(p[2], 16); path = p[5].strip() if len(p) > 5 else ""
        if "x" in p[1]: maps.append((a, b, off, path))
    elif l.startswith("P "): pcs.append(int(l[2:], 16))
tot = len(pcs); bylib = collections.Counter(); loc = collections.defaultdict(list)
for pc in pcs:
    for a, b, off, path in maps:
        if a <= pc < b:
            lib = os.path.basename(path) or "[anon]"; bylib[lib] += 1
            if any(w in lib for w in want): loc[path].append(pc - a + off)
            break
    else: bylib["[unmapped]"] += 1
print("%d samples" % tot)
for lib, c in bylib.most_common(8): print("  %5.1f%%  %s" % (100.0 * c / tot, lib))
for path, offs in loc.items():
    cnt = collections.Counter(offs); uniq = list(cnt)
    out = subprocess.run(["addr2line", "-f", "-C", "-e", path] + [hex(o) for o in uniq], capture_output=True, text=True).stdout.split("\n")
    fn = collections.Counter()
    for i, o in enumerate(uniq):
        name = out[2 * i] if 2 * i < len(out) else "?"; fn[name] += cnt[o]
    n = len(offs); print("\n%s: %d samples (%.1f%% of all)  top functions:" % (os.path.basename(path), n, 100.0 * n / tot))
    for name, c in fn.most_common(top): print("  %5.1f%% of lib  %5.1f%% of all  %s" % (100.0 * c / n, 100.0 * c / tot, name[:110]))
