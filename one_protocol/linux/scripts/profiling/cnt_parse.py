"""Sum call counts of named functions over all callgrind output files of one run.  Usage: cnt_parse.py PREFIX FUNC_REGEX [FUNC_REGEX...]"""
import sys, re, glob, collections
def parse(path):
    calls = collections.Counter(); names = {}; cfn = None
    def nm(tok):
        m = re.match(r"\((\d+)\)(?: (.*))?", tok)
        if m.group(2): names[m.group(1)] = m.group(2)
        return names.get(m.group(1), m.group(1))
    for line in open(path, errors="replace"):
        if line.startswith("fn="): nm(line[3:].strip())
        elif line.startswith("cfn="): cfn = nm(line[4:].strip())
        elif line.startswith("calls="): calls[cfn] += int(line.split()[0][6:])
    return calls
def count(prefix, patterns):
    tot = collections.Counter()
    for f in glob.glob(prefix + ".*.out"):
        c = parse(f)
        for fn, n in c.items():
            for p in patterns:
                if re.search(p, fn): tot[p] += n
    return tot
if __name__ == "__main__":
    r = count(sys.argv[1], sys.argv[2:])
    for p in sys.argv[2:]: print(p, r[p])
