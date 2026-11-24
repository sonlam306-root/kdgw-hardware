import re, sys
def apply(path, classes, default_w=250, default_c=200):
    t = open(path).read()
    m = re.search(r'\(class kicad_default ""(.*?)\(circuit', t, re.S)
    nets = m.group(1).split()
    special = {n for c in classes for n in c[1]}
    keep = [n for n in nets if n.strip('"') not in special]
    new_default = '(class kicad_default "" ' + " ".join(keep) + "\n      (circuit"
    t = t[:m.start()] + new_default + t[m.end():]
    t = re.sub(r'(\(class kicad_default.*?\(rule\s*\(width )\d+(\)\s*\(clearance )[\d.]+', lambda mm: f"{mm.group(1)}{default_w}{mm.group(2)}{default_c}", t, count=1, flags=re.S)
    extra = ""
    for name, nl, w, c in classes:
        q = " ".join(f'"{n}"' if not re.match(r'^[A-Za-z0-9_+]+$', n) else n for n in nl)
        extra += f'    (class {name} {q}\n      (circuit\n        (use_via Via[0-1]_600:300_um)\n      )\n      (rule\n        (width {w})\n        (clearance {c})\n      )\n    )\n'
    i = t.rfind("  (wiring")
    j = t.rfind("  )", 0, i)
    t = t[:j] + extra + t[j:]
    # quy tắc chung
    t = re.sub(r'(\(structure.*?\(rule\s*\(width )\d+', lambda mm: f"{mm.group(1)}{default_w}", t, count=1, flags=re.S)
    open(path, "w").write(t)
if __name__ == "__main__":
    pass
