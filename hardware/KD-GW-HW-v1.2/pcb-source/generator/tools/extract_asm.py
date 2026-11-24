import pcbnew, json, sys
out = {}
for B in ("main", "relay"):
    b = pcbnew.LoadBoard(f"{B}/kdgw_{B}_routed.kicad_pcb")
    e = b.GetBoardEdgesBoundingBox()
    parts = []
    for fp in b.GetFootprints():
        bb = fp.GetBoundingBox(False, False)
        p1 = fp.FindPadByNumber("2" if (B == "main" and fp.GetReference() == "J6") else "1")
        pads = [[pcbnew.ToMM(p.GetPosition().x), pcbnew.ToMM(p.GetPosition().y)] for p in fp.Pads()]
        parts.append(dict(ref=fp.GetReference(), val=fp.GetValue(), fp=fp.GetFPIDAsString(),
                          x=pcbnew.ToMM(fp.GetPosition().x), y=pcbnew.ToMM(fp.GetPosition().y),
                          rot=fp.GetOrientationDegrees(),
                          bb=[pcbnew.ToMM(bb.GetLeft()), pcbnew.ToMM(bb.GetTop()), pcbnew.ToMM(bb.GetRight()), pcbnew.ToMM(bb.GetBottom())],
                          p1=[pcbnew.ToMM(p1.GetPosition().x), pcbnew.ToMM(p1.GetPosition().y)] if p1 else None,
                          tht=any(p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH for p in fp.Pads()),
                          pads=pads))
    out[B] = dict(edge=[pcbnew.ToMM(e.GetLeft()), pcbnew.ToMM(e.GetTop()), pcbnew.ToMM(e.GetRight()), pcbnew.ToMM(e.GetBottom())], parts=parts)
json.dump(out, open("/tmp/asm.json", "w"))
print({k: len(v["parts"]) for k, v in out.items()}, out["main"]["edge"])
