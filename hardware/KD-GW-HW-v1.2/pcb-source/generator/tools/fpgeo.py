"""Đọc hình học footprint (courtyard + pad) trực tiếp từ file .kicad_mod."""
import re, functools
L = "/usr/share/kicad/footprints/"

@functools.lru_cache(None)
def geo(fpid):
    lib, name = fpid.split(":")
    t = open(f"{L}{lib}.pretty/{name}.kicad_mod").read()
    xs, ys = [], []
    for blk in re.findall(r'\((?:fp_line|fp_rect|fp_poly|fp_circle|fp_arc)((?:(?!\(fp_).)*?)\(layer\s+"?F\.CrtYd"?\)', t, re.S):
        for x, y in re.findall(r'\((?:start|end|xy|center|mid)\s+([-\d.]+)\s+([-\d.]+)\)', blk):
            xs.append(float(x)); ys.append(float(y))
        m = re.search(r'\(center ([-\d.]+) ([-\d.]+)\).*?\(end ([-\d.]+) ([-\d.]+)\)', blk, re.S)
        if m and 'fp_circle' in t[:0] + 'fp_circle':
            pass
    for cx, cy, ex, ey in re.findall(r'\(fp_circle\s+\(center\s+([-\d.]+)\s+([-\d.]+)\)\s+\(end\s+([-\d.]+)\s+([-\d.]+)\)(?:(?!\(fp_).)*?\(layer\s+"?F\.CrtYd"?\)', t, re.S):
        cx, cy, ex, ey = map(float, (cx, cy, ex, ey))
        r = ((ex - cx) ** 2 + (ey - cy) ** 2) ** 0.5
        xs += [cx - r, cx + r]; ys += [cy - r, cy + r]
    pads = [(n, float(x), float(y)) for n, x, y in
            re.findall(r'\(pad\s+"?([^"\s)]*)"?\s+\w+\s+\w+\s+\(at\s+([-\d.]+)\s+([-\d.]+)', t)]
    if not xs:
        xs = [p[1] for p in pads]; ys = [p[2] for p in pads]
    return (min(xs), min(ys), max(xs), max(ys)), pads
