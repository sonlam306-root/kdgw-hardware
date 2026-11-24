"""Sinh sơ đồ nguyên lý KiCad 7 (kiểu nhãn net) cho mạch chính và mạch relay KD-GW.
Mỗi chân linh kiện gắn một nhãn net; cùng tên nhãn = cùng net.
"""
import copy, functools, uuid, sys
from kiutils.schematic import Schematic
from kiutils.symbol import SymbolLib
from kiutils.items.schitems import (SchematicSymbol, LocalLabel, Text,
                                    SymbolProjectInstance, SymbolProjectPath)
from kiutils.items.common import Position, Property, Effects, Font, Justify, PageSettings

LIBDIR = "/usr/share/kicad/symbols/"
FP = {
    "R": "Resistor_SMD:R_0603_1608Metric", "R8": "Resistor_SMD:R_0805_2012Metric",
    "C": "Capacitor_SMD:C_0603_1608Metric", "C8": "Capacitor_SMD:C_0805_2012Metric",
    "LED": "LED_SMD:LED_0603_1608Metric", "LED8": "LED_SMD:LED_0805_2012Metric",
    "SOT23": "Package_TO_SOT_SMD:SOT-23",
    "MC2": "Connector_Phoenix_MC:PhoenixContact_MC_1,5_2-G-3.5_1x02_P3.50mm_Horizontal",
    "MC3": "Connector_Phoenix_MC:PhoenixContact_MC_1,5_3-G-3.5_1x03_P3.50mm_Horizontal",
    "MC4": "Connector_Phoenix_MC:PhoenixContact_MC_1,5_4-G-3.5_1x04_P3.50mm_Horizontal",
    "MKDS2": "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal",
    "MKDS3": "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-3-5.08_1x03_P5.08mm_Horizontal",
    "IDC16": "Connector_IDC:IDC-Header_2x08_P2.54mm_Vertical",
}


@functools.lru_cache(None)
def lib(name):
    return SymbolLib.from_file(LIBDIR + name + ".kicad_sym")


def flat_symbol(libname, entry):
    """Lấy symbol từ thư viện, làm phẳng 'extends' để nhúng vào schematic."""
    sl = lib(libname)
    sym = next(s for s in sl.symbols if s.entryName == entry)
    if sym.extends:
        parent = flat_symbol(libname, sym.extends)
        new = copy.deepcopy(parent)
        new.entryName = entry
        for u in new.units:
            u.entryName = entry
        child_props = {p.key: p for p in sym.properties}
        for p in new.properties:
            if p.key in child_props:
                p.value = child_props[p.key].value
        new.extends = None
        sym = new
    else:
        sym = copy.deepcopy(sym)
    sym.libraryNickname = libname
    return sym


class Board:
    def __init__(self, title):
        self.title = title
        self.parts = []      # (section, ref, lib, entry, value, fp, pins)
        self.counters = {}
        self.notes = []

    def add(self, section, prefix, lib_entry, value, fp, pins, ref=None):
        if ref is None:
            n = self.counters.get(prefix, 0) + 1
            self.counters[prefix] = n
            ref = f"{prefix}{n}"
        else:
            import re as _re
            m = _re.match(r"([A-Z]+)(\d+)$", ref)
            if m:
                self.counters[m.group(1)] = max(self.counters.get(m.group(1), 0), int(m.group(2)))
        libname, entry = lib_entry.split(":")
        self.parts.append(dict(section=section, ref=ref, lib=libname, entry=entry,
                               value=value, fp=FP.get(fp, fp), pins={str(k): v for k, v in pins.items()}))
        return ref

    # tiện ích
    def R(self, sec, val, a, b, fp="R"):
        return self.add(sec, "R", "Device:R", val, fp, {1: a, 2: b})

    def C(self, sec, val, a, b, fp="C"):
        return self.add(sec, "C", "Device:C", val, fp, {1: a, 2: b})

    def CP(self, sec, val, plus, minus, fp):
        return self.add(sec, "C", "Device:C_Polarized", val, fp, {1: plus, 2: minus})

    # ---------------------------------------------------------------
    def build(self, path, project):
        sch = Schematic.create_new()
        sch.version = 20230121
        sch.generator = "eeschema"
        sch.paper = PageSettings(paperSize="A1")
        sch.titleBlock = None
        sch.uuid = str(uuid.uuid4())
        root = sch.uuid
        libs_done = {}
        x0, y0, xmax = 25.0, 35.0, 800.0
        x, y, rowh = x0, y0, 0.0
        section = None
        fnt = Effects(font=Font(height=1.27, width=1.27))
        for p in self.parts:
            key = f"{p['lib']}:{p['entry']}"
            if key not in libs_done:
                libs_done[key] = flat_symbol(p["lib"], p["entry"])
                sch.libSymbols.append(libs_done[key])
            sym = libs_done[key]
            pins = [pn for u in sym.units if u.unitId in (0, 1) and u.styleId in (0, 1) for pn in u.pins]
            xs = [pn.position.X for pn in pins] or [0]
            ys = [pn.position.Y for pn in pins] or [0]
            lab = max([len(v) for v in p["pins"].values()] + [4]) * 1.0 + 4
            w = (max(xs) - min(xs)) + 2 * lab + 12
            h = (max(ys) - min(ys)) + 16
            if p["section"] != section:
                section = p["section"]
                x = x0
                y = y + rowh + (20 if rowh else 0)
                rowh = 0
                sch.texts.append(Text(text=section, position=Position(X=x, Y=y - 8, angle=0),
                                      effects=Effects(font=Font(height=3.5, width=3.5, bold=True),
                                                      justify=Justify(horizontally="left"))))
            if x + w > xmax:
                x = x0
                y += rowh + 8
                rowh = 0
            # đặt symbol (gốc ở giữa ô)
            sx = round((x + lab + 6 - min(xs)) / 2.54) * 2.54
            sy = round((y + 6 + max(ys)) / 2.54) * 2.54
            s = SchematicSymbol()
            s.libraryNickname, s.entryName = p["lib"], p["entry"]
            s.position = Position(X=sx, Y=sy, angle=0)
            s.unit = 1
            s.inBom, s.onBoard = True, True
            s.uuid = str(uuid.uuid4())
            vertical = all(int(pn.position.angle) % 180 == 90 for pn in pins) and len(pins) <= 3
            lf = Effects(font=Font(height=1.27, width=1.27), justify=Justify(horizontally="left"))
            if vertical:
                rpos = Position(X=sx + 2.6, Y=sy - 1.0, angle=0)
                vpos = Position(X=sx + 2.6, Y=sy + 1.6, angle=0)
                ef = lf
            else:
                rpos = Position(X=sx, Y=sy - max(ys) - 3, angle=0)
                vpos = Position(X=sx, Y=sy - min(ys) + 3, angle=0)
                ef = fnt
            s.properties = [
                Property(key="Reference", value=p["ref"], id=0, position=rpos, effects=ef),
                Property(key="Value", value=p["value"], id=1, position=vpos, effects=ef),
                Property(key="Footprint", value=p["fp"], id=2,
                         position=Position(X=sx, Y=sy, angle=0),
                         effects=Effects(font=Font(height=1.27, width=1.27), hide=True)),
                Property(key="Datasheet", value="", id=3,
                         position=Position(X=sx, Y=sy, angle=0),
                         effects=Effects(font=Font(height=1.27, width=1.27), hide=True)),
            ]
            s.pins = {pn.number: str(uuid.uuid4()) for pn in pins}
            s.instances = [SymbolProjectInstance(name=project, paths=[
                SymbolProjectPath(sheetInstancePath="/" + root, reference=p["ref"], unit=1)])]
            sch.schematicSymbols.append(s)
            # nhãn net ở đầu mỗi chân
            for pn in pins:
                net = p["pins"].get(pn.number)
                if not net:
                    continue
                px, py = sx + pn.position.X, sy - pn.position.Y
                a = pn.position.angle % 360
                la, jh = {0: (180, "right"), 180: (0, "left"), 90: (270, "right"), 270: (90, "left")}[int(a)]
                sch.labels.append(LocalLabel(text=net, position=Position(X=px, Y=py, angle=la),
                                             effects=Effects(font=Font(height=1.27, width=1.27),
                                                             justify=Justify(horizontally=jh)),
                                             uuid=str(uuid.uuid4())))
            x += w
            rowh = max(rowh, h)
        for i, line in enumerate(self.notes):
            sch.texts.append(Text(text=line, position=Position(X=x0, Y=y + rowh + 25 + i * 5, angle=0),
                                  effects=Effects(font=Font(height=2.2, width=2.2, bold=(i == 0)),
                                                  justify=Justify(horizontally="left"))))
        sch.to_file(path)
