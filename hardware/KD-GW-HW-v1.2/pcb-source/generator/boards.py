"""Định nghĩa mạch chính và mạch relay (netlist bằng code)."""
from gen_sch import Board

G, V3, V5, V12 = "GND", "+3V3", "+5V", "+12V"


def main_board():
    b = Board("KD-GW main")
    S = "1. NGUỒN 12V -> 5V -> 3V3"
    b.add(S, "J", "Connector:Barrel_Jack_Switch", "DC 5.5x2.5 >=5A",
          "Connector_BarrelJack:BarrelJack_Horizontal", {1: "+12V_IN", 2: G}, ref="J1")
    b.add(S, "J", "Connector:Screw_Terminal_01x02", "FUSE (gia cau chi 5A tren vach)", "MKDS2",
          {1: "+12V_IN", 2: "+12V_F"}, ref="J2")
    b.add(S, "D", "Device:D_Schottky", "SS54 (chong cam nguoc)", "Diode_SMD:D_SMC", {1: V12, 2: "+12V_F"})
    b.add(S, "D", "Device:D_TVS", "SMBJ15CA", "Diode_SMD:D_SMB", {1: V12, 2: G})
    b.CP(S, "220uF/35V", V12, G, "Capacitor_SMD:CP_Elec_10x10.5")
    b.C(S, "100nF", V12, G)
    b.add(S, "U", "Regulator_Switching:LM2596S-5", "LM2596S-5.0",
          "Package_TO_SOT_SMD:TO-263-5_TabPin3", {1: V12, 2: "SW5", 3: G, 4: V5, 5: G})
    b.add(S, "D", "Diode:SS34", "SS34", "Diode_SMD:D_SMA", {1: "SW5", 2: G})
    b.add(S, "L", "Device:L", "33uH 3A", "Inductor_SMD:L_12x12mm_H8mm", {1: "SW5", 2: V5})
    b.CP(S, "330uF/10V", V5, G, "Capacitor_SMD:CP_Elec_6.3x7.7")
    b.C(S, "100nF", V5, G)
    b.add(S, "U", "Regulator_Linear:AMS1117-3.3", "AMS1117-3.3",
          "Package_TO_SOT_SMD:SOT-223-3_TabPin2", {1: G, 2: V3, 3: V5})
    b.C(S, "10uF", V5, G, "C8")
    b.C(S, "22uF", V3, G, "C8")
    b.R(S, "1k", V3, "LED_PWR")
    b.add(S, "D", "Device:LED", "LED xanh (nguon)", "LED", {1: G, 2: "LED_PWR"})

    S = "2. ESP32 DEVKIT 38 CHAN + W5500"
    b.add(S, "J", "Connector_Generic:Conn_01x19", "ESP32 DevKit - hang trai",
          "Connector_PinSocket_2.54mm:PinSocket_1x19_P2.54mm_Vertical",
          {1: "ESP_3V3", 2: "EN", 3: "AI5", 4: "AI6", 5: "AI3", 6: "AI4", 7: "AI1", 8: "AI2",
           9: "HX_DOUT", 10: "HX_SCK", 11: "DIF", 12: "SERVO_S", 13: "BUZ", 14: G, 15: "W_INT", 19: V5},
          ref="J4")
    b.add(S, "J", "Connector_Generic:Conn_01x19", "ESP32 DevKit - hang phai",
          "Connector_PinSocket_2.54mm:PinSocket_1x19_P2.54mm_Vertical",
          {1: G, 2: "MOSI", 3: "SCL", 6: "SDA", 7: G, 8: "MISO", 9: "SCK", 10: "W_CS",
           11: "RS_TX", 12: "RS_RX", 13: "OW", 15: "PWR1_G", 16: "PWR2_G"}, ref="J5")
    b.add(S, "J", "Connector_Generic:Conn_02x05_Odd_Even", "W5500 module xanh 2x5 (chan cam up xuong)",
          "Connector_PinSocket_2.54mm:PinSocket_2x05_P2.54mm_Vertical",
          {1: "SCK", 3: "W_CS", 5: "MOSI", 7: "MISO", 2: G, 4: "W_INT", 6: "EN", 8: G, 10: V5}, ref="J6")
    for i in range(1, 5):
        b.add(S, "H", "Mechanical:MountingHole_Pad", "M3", "MountingHole:MountingHole_3.2mm_M3_Pad_Via", {1: G})

    S = "3. I2C: MCP23017 x2 + I2C-EXT"
    b.R(S, "4.7k", "SDA", V3)
    b.R(S, "4.7k", "SCL", V3)
    b.R(S, "10k", "MCP_RST", V3)
    mcp = {9: V3, 10: G, 12: "SCL", 13: "SDA", 18: "MCP_RST"}
    pa = {21 + i: f"RA_IN{i+1}" for i in range(8)}
    pb = {1 + i: f"DI{i+1}" for i in range(8)}
    b.add(S, "U", "Interface_Expansion:MCP23017_SO", "MCP23017 @0x20",
          "Package_SO:SOIC-28W_7.5x17.9mm_P1.27mm", {**mcp, 15: G, 16: G, 17: G, **pa, **pb})
    b.C(S, "100nF", V3, G)
    pa = {21 + i: f"RB_IN{i+1}" for i in range(8)}
    b.add(S, "U", "Interface_Expansion:MCP23017_SO", "MCP23017 @0x21",
          "Package_SO:SOIC-28W_7.5x17.9mm_P1.27mm", {**mcp, 15: V3, 16: G, 17: G, **pa})
    b.C(S, "100nF", V3, G)
    b.add(S, "J", "Connector_Generic:Conn_01x04", "I2C-EXT (Qwiic: GND 3V3 SDA SCL)",
          "Connector_JST:JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal",
          {1: G, 2: V3, 3: "SDA", 4: "SCL"})

    S = "4. DIEU KHIEN RELAY: ULN2803A -> IDC 2x8"
    for grp in "AB":
        pins = {i + 1: f"R{grp}_IN{i+1}" for i in range(8)}
        pins.update({18 - i: f"R{grp}{i+1}" for i in range(8)})
        pins.update({9: G, 10: V5})
        b.add(S, "U", "Transistor_Array:ULN2803A", "ULN2803A", "Package_SO:SOIC-18W_7.5x11.6mm_P1.27mm", pins)
        b.C(S, "100nF", V5, G)
        idc = {i + 1: f"R{grp}{i+1}" for i in range(8)}
        idc.update({9: V5, 11: V5, 13: V5, 10: G, 12: G, 14: G})
        b.add(S, "J", "Connector_Generic:Conn_02x08_Odd_Even", f"RELAY-{grp} (IDC 2x8)", "IDC16", idc)

    S = "5. NGO VAO SO DI1-8 + THANH NGUON / DI-FAST / RS485"
    pins = {1: "DI1_IN", 2: "DI2_IN", 3: "DI3_IN", 4: "DI4_IN", 5: G,
            6: "DI5_IN", 7: "DI6_IN", 8: "DI7_IN", 9: "DI8_IN", 10: G}
    b.add(S, "J", "Connector_Generic:Conn_01x10", "DI1 DI2 DI3 DI4 GND DI5 DI6 DI7 DI8 GND",
          "Connector_Phoenix_MC:PhoenixContact_MC_1,5_10-G-3.5_1x10_P3.50mm_Horizontal", pins)
    for i in range(1, 9):
        b.R(S, "1k", f"DI{i}_IN", f"DI{i}")
        b.R(S, "10k", f"DI{i}", V3)
    b.add(S, "J", "Connector_Generic:Conn_01x09", "3V3 5V GND | DI-FAST | RS485 A B GND",
          "Connector_Phoenix_MC:PhoenixContact_MC_1,5_9-G-3.5_1x09_P3.50mm_Horizontal",
          {1: V3, 2: V5, 3: G, 4: V3, 5: "DIF_IN", 6: G, 7: "RS_A", 8: "RS_B", 9: G})

    S = "6. ANALOG AI1-6 + 1-WIRE"
    for grp, rng in (("AI1..AI3", range(1, 4)), ("AI4..AI6", range(4, 7))):
        pins = {}
        for k, i in enumerate(rng):
            pins.update({3 * k + 1: V3, 3 * k + 2: f"AI{i}_IN", 3 * k + 3: G})
        b.add(S, "J", "Connector_Generic:Conn_01x09", f"{grp} (3V3,SIG,GND)x3",
              "Connector_Phoenix_MC:PhoenixContact_MC_1,5_9-G-3.5_1x09_P3.50mm_Horizontal", pins)
    for i in range(1, 7):
        b.R(S, "1k", f"AI{i}_IN", f"AI{i}")
        b.C(S, "100nF", f"AI{i}", G)
    b.add(S, "J", "Connector_Generic:Conn_01x07", "OW: 3V3 DQ GND | LOAD: E+ E- A- A+",
          "Connector_Phoenix_MC:PhoenixContact_MC_1,5_7-G-3.5_1x07_P3.50mm_Horizontal",
          {1: V3, 2: "OW", 3: G, 4: "HX_AVDD", 5: G, 6: "HX_A-", 7: "HX_A+"})
    b.R(S, "4.7k", "OW", V3)

    S = "7. CAN: HX711"
    b.add(S, "U", "Analog_ADC:HX711", "HX711", "Package_SO:SOP-16_3.9x9.9mm_P1.27mm",
          {1: V5, 2: "HX_BASE", 3: "HX_AVDD", 4: "HX_VFB", 5: G, 6: "HX_VBG", 7: "HX_A-", 8: "HX_A+",
           9: G, 10: G, 11: "HX_SCK", 12: "HX_DOUT", 14: G, 15: G, 16: V3})
    b.add(S, "Q", "Device:Q_PNP_BEC", "SS8550", "SOT23", {1: "HX_BASE", 2: V5, 3: "HX_AVDD"})
    b.R(S, "20k", "HX_AVDD", "HX_VFB")
    b.R(S, "8.2k", "HX_VFB", G)
    b.C(S, "10uF", "HX_AVDD", G, "C8")
    b.C(S, "100nF", "HX_AVDD", G)
    b.C(S, "100nF", "HX_VBG", G)
    b.C(S, "100nF", V5, G)
    b.C(S, "100nF", V3, G)

    S = "8. RS485 (MAX3485, tu dao chieu) + DI-FAST"
    b.add(S, "U", "Interface_UART:MAX3485", "MAX3485", "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm",
          {1: "RS_RX", 2: "RS_DE", 3: "RS_DE", 4: G, 5: G, 6: "RS_A", 7: "RS_B", 8: V3})
    b.add(S, "Q", "Transistor_FET:2N7002", "2N7002", "SOT23", {1: "RS_TX", 2: G, 3: "RS_DE"})
    b.R(S, "10k", "RS_DE", V3)
    b.R(S, "680", "RS_A", V3)
    b.R(S, "680", "RS_B", G)
    b.R(S, "120", "RS_A", "RS_TERM")
    b.add(S, "JP", "Jumper:SolderJumper_2_Open", "TERM 120R",
          "Jumper:SolderJumper-2_P1.3mm_Open_RoundedPad1.0x1.5mm", {1: "RS_TERM", 2: "RS_B"})
    b.C(S, "100nF", V3, G)
    b.R(S, "1k", "DIF_IN", "DIF")
    b.R(S, "10k", "DIF", V3)
    b.add(S, "D", "Diode:BAT54S", "BAT54S", "SOT23", {1: G, 2: V3, 3: "DIF"})

    S = "9. NGO RA PWR1-2 (12V PWM), SERVO, COI"
    for i in (1, 2):
        b.add(S, "Q", "Transistor_FET:AO3400A", "AO3400A", "SOT23", {1: f"PWR{i}_GG", 2: G, 3: f"PWR{i}_D"})
        b.R(S, "100", f"PWR{i}_G", f"PWR{i}_GG")
        b.R(S, "10k", f"PWR{i}_G", G)
        b.add(S, "D", "Diode:SS34", "SS34", "Diode_SMD:D_SMA", {1: V12, 2: f"PWR{i}_D"})
    b.add(S, "J", "Connector_Generic:Conn_01x04", "PWR1: +12V OUT | PWR2: +12V OUT", "MC4",
          {1: V12, 2: "PWR1_D", 3: V12, 4: "PWR2_D"})
    b.R(S, "330", "SERVO_S", "SERVO_OUT")
    b.add(S, "J", "Connector_Generic:Conn_01x03", "SERVO: S + -",
          "Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Horizontal", {1: "SERVO_OUT", 2: V5, 3: G})
    b.add(S, "Q", "Transistor_BJT:MMBT3904", "MMBT3904", "SOT23", {1: "BUZ_B", 2: G, 3: "BZ_N"})
    b.R(S, "1k", "BUZ", "BUZ_B")
    b.R(S, "10k", "BUZ", G)
    b.add(S, "BZ", "Device:Buzzer", "Coi ap dien SMD 9x9 (PKMCS0909E) - PWM", "Buzzer_Beeper:Buzzer_Murata_PKMCS0909E", {1: V5, 2: "BZ_N"})
    b.R(S, "1k", V5, "BZ_N")
    b.notes = [
        "GHI CHU / CAN DOI CHIEU TRUOC KHI DAT MACH",
        "1. J6 W5500 (module xanh 2x5, da doi chieu anh mat sau): hang truoc GND INT RST GND 5V, hang sau SCLK SCS MOSI MISO 3V3(de trong). Han lai hang chan cua module chia xuong duoi.",
        "2. J4/J5 ESP32 DevKit 38 chan: khoang cach 2 hang chan 25.4 mm (DevKitC). Do lai board thuc te (co loai 22.86 mm).",
        "3. W5500 RST noi chung EN cua ESP32 (reset cung luc). PWR1/PWR2 dung GPIO2/15 co keo xuong; coi ap dien SMD dung GPIO12 (PWM) co keo xuong.",
        "4. MCP23017 -> ULN2803A -> IDC: muc 1 tu MCP = relay DONG (ULN keo IN xuong). Luc khoi dong MCP o trang thai input -> relay TAT.",
        "5. RS485 tu dao chieu: DE/RE = NOT(TX) qua 2N7002; dung toc do <= 19200 baud.",
        "6. Silkscreen: KHONG in ten mach; chi in 'Arden' o goc duoi, MAT DUOI.",
    ]
    return b


def relay_board():
    b = Board("KD-GW relay 8ch")
    S = "1. DAU VAO IDC 2x8 + NGUON"
    idc = {i + 1: f"IN{i+1}" for i in range(8)}
    idc.update({9: "VCC", 11: "VCC", 13: "VCC", 10: G, 12: G, 14: G})
    b.add(S, "J", "Connector_Generic:Conn_02x08_Odd_Even", "IDC 2x8 tu mach chinh", "IDC16", idc, ref="J1")
    b.add(S, "J", "Connector:Screw_Terminal_01x02", "JD-VCC ngoai (5V)", "Connector_Phoenix_MC:PhoenixContact_MCV_1,5_2-G-3.5_1x02_P3.50mm_Vertical", {1: "JDVCC", 2: G}, ref="J2")
    b.add(S, "JP", "Connector_Generic:Conn_01x03", "Jumper VCC-JDVCC",
          "Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical", {1: "VCC", 2: "JDVCC", 3: G}, ref="JP1")
    b.R(S, "1k", "VCC", "LED_PWR", "R8")
    b.add(S, "D", "Device:LED", "LED nguon", "LED8", {1: G, 2: "LED_PWR"})
    b.CP(S, "100uF/10V", "JDVCC", G, "Capacitor_SMD:CP_Elec_6.3x7.7")
    for i in range(1, 5):
        b.add(S, "H", "Mechanical:MountingHole_Pad", "M3", "MountingHole:MountingHole_3.2mm_M3_Pad_Via", {1: G})
    for k in range(1, 9):
        S = f"KENH {k}"
        b.R(S, "10k", f"IN{k}", "VCC", "R8")
        b.R(S, "1k", "VCC", f"OA{k}", "R8")
        b.add(S, "U", "Isolator:PC817", "PC817", "Package_DIP:DIP-4_W7.62mm",
              {1: f"OA{k}", 2: f"IN{k}", 3: f"OE{k}", 4: "JDVCC"})
        b.R(S, "1k", f"OE{k}", f"QB{k}", "R8")
        b.R(S, "10k", f"QB{k}", G, "R8")
        b.add(S, "Q", "Device:Q_NPN_BEC", "SS8050", "SOT23", {1: f"QB{k}", 2: G, 3: f"COIL{k}"})
        b.add(S, "D", "Diode:1N4148W", "1N4148W", "Diode_SMD:D_SOD-123", {1: "JDVCC", 2: f"COIL{k}"})
        b.R(S, "1k", "JDVCC", f"LA{k}", "R8")
        b.add(S, "D", "Device:LED", f"LED kenh {k}", "LED8", {1: f"COIL{k}", 2: f"LA{k}"})
        b.add(S, "K", "Relay:SANYOU_SRD_Form_C", "SRD-05VDC-SL-C",
              "Relay_THT:Relay_SPDT_SANYOU_SRD_Series_Form_C",
              {1: f"COM{k}", 2: f"COIL{k}", 3: f"NO{k}", 4: f"NC{k}", 5: "JDVCC"})
        b.add(S, "J", "Connector:Screw_Terminal_01x03", f"RLY{k}: NC COM NO", "MKDS3",
              {1: f"NC{k}", 2: f"COM{k}", 3: f"NO{k}"})
    b.notes = [
        "GHI CHU / CAN DOI CHIEU",
        "1. Relay SRD: chan 1 COM, 2-5 cuon day; chan 3/4 = NO/NC theo thu vien KiCad - do kiem bang dong ho truoc khi in nhan.",
        "2. IN active-LOW, tro keo len 10k: relay TAT khi chua cap tin hieu. JP1 noi VCC-JDVCC khi dung nguon tu day be.",
        "3. Silkscreen: KHONG in ten mach; chi in 'Arden' o goc duoi, MAT DUOI.",
    ]
    return b


if __name__ == "__main__":
    import os
    os.makedirs("main", exist_ok=True)
    os.makedirs("relay", exist_ok=True)
    main_board().build("main/kdgw_main.kicad_sch", "kdgw_main")
    relay_board().build("relay/kdgw_relay.kicad_sch", "kdgw_relay")
    print("ok")
