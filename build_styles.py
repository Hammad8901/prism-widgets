"""Prism style generator.

Writes the 30 generated widgets, the gallery, navigation script and the
shared menu includes. Hand-made styles (Halo, Plain, Glass, Terminal) and
Rings (build_rings.py) are left alone but listed in the catalogue.

    python build_styles.py

Files are written as UTF-16 (Rainmeter's native encoding) so glyphs like the
middle dot work.
"""
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent / "Prism"
RES = ROOT / "@Resources"

# Personal touches live in prism_user.json (git-ignored), e.g.
#   {"name": "Alex", "home_city": "Berlin"}
USER = {"name": "friend", "home_city": "Local",
        "world_cities": [["DUBAI", "4"], ["LONDON", "0"], ["NEW YORK", "-5"], ["TOKYO", "9"]]}
try:
    import json as _json
    USER.update(_json.loads((Path(__file__).resolve().parent / "prism_user.json").read_text(encoding="utf-8-sig")))
except FileNotFoundError:
    pass

# --------------------------------------------------------------------------- helpers
def sc(v):
    """Scale a design value: 12 -> (12*#S#)"""
    return f"({v}*#S#)"


def rel(v, kind="R"):
    return f"({v}*#S#){kind}"


def text(name, x, y, font, size, color, txt=None, meas=(), weight=None, align=None,
         case=None, sp=None, shadow=True, inl=(), extra=(), decimals=None, autoscale=False):
    L = [f"[{name}]", "Meter=String"]
    for i, m in enumerate(meas):
        L.append(f"MeasureName{'' if i == 0 else i + 1}={m}")
    L += [f"X={x}", f"Y={y}"]
    if align:
        L.append(f"StringAlign={align}")
    if case:
        L.append(f"StringCase={case}")
    L += [f"FontFace={font}", f"FontSize=({size}*#S#)", f"FontColor={color}"]
    if weight:
        L.append(f"FontWeight={weight}")
    if decimals is not None:
        L.append(f"NumOfDecimals={decimals}")
    if autoscale:
        L.append("AutoScale=1")
    if txt is not None:
        L.append(f"Text={txt}")
    settings = []
    if sp is not None:
        settings.append((f"CharacterSpacing | ({sp}*0.45*#S#) | ({sp}*0.45*#S#)", None))
    if shadow:
        settings.append(("Shadow | 0 | (2*#S#) | (10*#S#) | #Shadow#", None))
    settings += list(inl)
    for i, (s, pat) in enumerate(settings, 1):
        k = "" if i == 1 else str(i)
        L.append(f"InlineSetting{k}={s}")
        if pat:
            L.append(f"InlinePattern{k}={pat}")
    L += list(extra)
    L.append("AntiAlias=1")
    return "\n".join(L) + "\n\n"


def shape(name, x, y, shapes, extra=(), dynamic=False):
    L = [f"[{name}]", "Meter=Shape", f"X={x}", f"Y={y}"]
    if dynamic:
        L.append("DynamicVariables=1")
    for i, s in enumerate(shapes, 1):
        if isinstance(s, tuple):  # (key, value) for gradient definitions etc.
            L.append(f"{s[0]}={s[1]}")
        else:
            L.append(f"Shape{'' if i == 1 else i}={s}")
    L += list(extra)
    return "\n".join(L) + "\n\n"


def shapes_numbered(items):
    """Number Shape lines correctly when gradients are mixed in."""
    out, n = [], 0
    for it in items:
        if isinstance(it, tuple):
            out.append(f"{it[0]}={it[1]}")
        else:
            n += 1
            out.append(f"Shape{'' if n == 1 else n}={it}")
    return out


def shape_meter(name, x, y, items, dynamic=False, extra=()):
    L = [f"[{name}]", "Meter=Shape", f"X={x}", f"Y={y}"]
    if dynamic:
        L.append("DynamicVariables=1")
    L += shapes_numbered(items)
    L += list(extra)
    return "\n".join(L) + "\n\n"


def calc(name, formula, extra=()):
    return "\n".join([f"[{name}]", "Measure=Calc", f"Formula={formula}", *extra]) + "\n\n"


def arc(name, cx, cy, r, pct_formula, colour, sw, track=True):
    """Round-capped progress arc from 12 o'clock, clockwise. pct_formula: 0..100."""
    # A full circle drawn as one dash (length = progress), rotated to start at 12
    # o'clock. Always concentric, unlike Shape=Arc whose circle depends on flags.
    # Dash lengths are in stroke widths; the round caps add one stroke width.
    out = calc(f"P{name}", f"Clamp({pct_formula}, 0, 100)")
    out += calc(f"L{name}", f"Max(0.001, 2*PI*{r}*P{name}/100/{sw} - 1)")
    items = []
    if track:
        items.append(f"Ellipse {sc(cx)},{sc(cy)},{sc(r)} | StrokeWidth {sc(sw)} | Stroke Color #TextFaint# | Fill Color 0,0,0,0")
    items.append(
        f"Ellipse {sc(cx)},{sc(cy)},{sc(r)} | StrokeWidth {sc(sw)} | Stroke Color {colour} | Fill Color 0,0,0,0"
        f" | StrokeDashes ([L{name}:]),100000 | StrokeDashCap Round | Rotate 90")
    out += shape_meter(f"Arc{name}", 0, 0, items, dynamic=True)
    return out


def header(title, info, kind, pos, update=1000, variables="", rainmeter_extra=""):
    inc = "Common.inc" if kind == "main" else "Side.inc"
    dx, dy, ax, ay = pos
    v = (f"[Variables]\nSKey=S_{title}\nS=#S_{title}#\n; default spot (right-click > Reset position)\n"
         f"DefX={dx}\nDefY={dy}\nAncX={ax}\nAncY={ay}\n")
    if kind != "main":
        v += "Placed=0\n"
    v += "@include3=#@#System.inc\n@include4=#@#Time.inc\n"
    if kind != "main":
        v += "@include5=#@#Place.inc\n"
    v += variables
    return (f"; PRISM / {title.upper()}  (generated by build_styles.py - edit that, not this)\n"
            f"; {info}\n[Rainmeter]\nUpdate={update}\n{rainmeter_extra}@include=#@#{inc}\n\n"
            f"[Metadata]\nName=Prism - {title}\nInformation={info}\n\n{v}\n")


def blink(meter):
    return calc("MBlink", "(MBlink + 1) % 2", [
        "IfCondition=MBlink = 1",
        f"IfTrueAction=[!ShowMeter {meter}][!Redraw]",
        f"IfFalseAction=[!HideMeter {meter}][!Redraw]"])


def script(name, file):
    return f"[{name}]\nMeasure=Script\nScriptFile=#@#lua\\{file}\n\n"


FONT = "Poppins"

# --------------------------------------------------------------------------- MAIN styles
def stack():
    s = text("MeterWeekday", sc(24), 0, "Bebas Neue", 30, "#Accent#", meas=["MDayName"], case="Upper", sp=6)
    s += text("MeterDayNum", sc(20), rel(-14), "Bebas Neue", 118, "#Text#", meas=["MDDs"])
    s += text("MeterMonth", rel(10), rel(44, "r"), FONT, 24, "#Text#", meas=["MMonthName"], weight=600, case="Upper", sp=2)
    s += text("MeterYear", "r", rel(-4), FONT, 24, "#TextDim#", meas=["MYYs"], weight=200, sp=10)
    s += text("MeterTime", "r", rel(2), FONT, 17, "#Accent2#", meas=["MTimeHM"], weight=300, sp=3)
    s += text("MeterSec", rel(6), rel(9, "r"), FONT, 10, "#TextDim#", meas=["MSS"], weight=300)
    bar = shape_meter("MeterBar", 0, sc(6), [
        f"Rectangle 0,0,{sc(6)},{sc(196)},{sc(3)} | StrokeWidth 0 | Fill LinearGradient G",
        ("G", "90 | #Accent# ; 0.0 | #Accent2# ; 1.0")])
    return bar + s


def outline():
    s = text("MeterHour", 0, 0, "Bebas Neue", 230, "#Accent#,95", meas=["MHH"], shadow=False)
    s += text("MeterMin", rel(-6), "r", "Bebas Neue", 230, "#Text#", meas=["MMM"])
    s += text("MeterLine", sc(10), rel(-38), FONT, 13, "#TextDim#", meas=["MDayName", "MDDs", "MMonthName"],
              txt="%1  ·  %2 %3", weight=400, case="Upper", sp=7,
              inl=[("Color | #Accent#", "·")])
    return s


def editorial():
    # "29" -> "29th" with ordered regex substitutions
    s = ("[MDayOrd]\nMeasure=Time\nFormat=%#d\nRegExpSubstitute=1\n"
         "Substitute=\"^(1|21|31)$\":\"\\1st\",\"^(2|22)$\":\"\\1nd\",\"^(3|23)$\":\"\\1rd\",\"^(\\d+)$\":\"\\1th\"\n\n")
    s += text("MeterDay", 0, 0, "DM Serif Display", 92, "#Text#", meas=["MDayName"], extra=["StringStyle=Italic"])
    s += shape_meter("MeterRule", sc(6), rel(-4), [
        f"Rectangle 0,0,{sc(420)},{sc(1)} | StrokeWidth 0 | Fill LinearGradient G",
        ("G", "0 | #Accent# ; 0.0 | #Accent#,0 ; 1.0")])
    s += text("MeterDate", sc(6), rel(12), "DM Serif Display", 22, "#TextDim#", meas=["MDayOrd", "MMonthName", "MYYs"],
              txt="the %1 of %2, %3")
    s += text("MeterTime", sc(8), rel(10), FONT, 13, "#Accent#", meas=["MTimeHM"], weight=400, sp=6)
    return s


def neon():
    s = text("MeterTime", sc(560 / 2), 0, "Monoton", 96, "#Text#", meas=["MTimeHM"], align="CenterTop", shadow=False,
             inl=[("Shadow | 0 | 0 | (26*#S#) | #Accent#", None), ("Shadow | 0 | 0 | (8*#S#) | #Accent#", None)])
    s += text("MeterDay", sc(560 / 2), rel(4), "Audiowide", 15, "#Accent#", meas=["MDayName", "MDDs", "MMonShort"],
              txt="%1  /  %2 %3", align="CenterTop", case="Upper", sp=8, shadow=False,
              inl=[("Shadow | 0 | 0 | (12*#S#) | #Accent#", None)])
    return s


def wordclock():
    s = script("MWords", "words.lua")
    s += text("MeterLead", 0, 0, FONT, 16, "#TextDim#", txt="IT'S", weight=500, sp=8, extra=["Group=Words"])
    s += text("MeterMid", sc(-2), rel(-2), FONT, 46, "#Accent#", txt=" ", weight=300, extra=["Group=Words"])
    s += text("MeterHour", sc(-4), rel(-26), FONT, 112, "#Text#", txt=" ", weight=700, extra=["Group=Words"],
              inl=[("CharacterSpacing | (-3*#S#) | (-3*#S#)", None)])
    s += text("MeterPart", sc(2), rel(-30), FONT, 16, "#TextDim#", txt=" ", weight=300, sp=2, extra=["Group=Words"])
    return s


def tall():
    s = text("MeterTop", sc(420), 0, FONT, 13, "#Accent#", meas=["MDayName"], align="RightTop", case="Upper", weight=500, sp=8)
    s += text("MeterH", sc(428), rel(-10), "Six Caps", 260, "#Text#", meas=["MHH"], align="RightTop")
    s += text("MeterM", sc(428), rel(-90), "Six Caps", 260, "#Accent#", meas=["MMM"], align="RightTop")
    s += text("MeterDate", sc(420), rel(-40), FONT, 13, "#TextDim#", meas=["MDDs", "MMonthName"], txt="%1 %2",
              align="RightTop", case="Upper", weight=400, sp=6)
    return s


def horizon():
    W = 1700
    s = text("MeterTime", 0, 0, FONT, 34, "#Text#", meas=["MTimeHM"], weight=600)
    s += text("MeterDate", rel(26), rel(20, "r"), FONT, 14, "#Text#", meas=["MDayName", "MDDs", "MMonthName", "MYYs"],
              txt="%1  ·  %2 %3 %4", weight=400, case="Upper", sp=5, inl=[("Color | #Accent#", "·")])
    s += text("MeterStats", sc(W), sc(20), FONT, 14, "#Text#", meas=["MCPU", "MGPU", "MRAM"], decimals=0,
              txt="CPU %1%   ·   GPU %2%   ·   RAM %3%", align="RightTop", weight=400, sp=4,
              inl=[("Color | #Text#", r"\d+%"), ("Color | #Accent#", "·")])
    s += shape_meter("MeterLine", 0, sc(72), [
        f"Rectangle 0,{sc(2)},{sc(W)},{sc(1.5)} | StrokeWidth 0 | Fill LinearGradient G",
        ("G", "0 | #Accent# ; 0.0 | #Accent2# ; 0.5 | #Accent2#,0 ; 1.0"),
        f"Rectangle 0,0,((MDaySec/86400*{W})*#S#),{sc(5)},{sc(2.5)} | StrokeWidth 0 | Fill Color #Accent#".replace("MDaySec", "[MDaySec:]")],
        dynamic=True)
    return s


def orbit():
    c, R = 200, 150
    s = calc("MHourPct", "((MH % 12) + MM/60) / 12 * 100")
    s += calc("MMinPct", "(MM + MS/60) / 60 * 100")
    s += calc("MSecA", "-PI/2 + 2*PI*MS/60")
    s += arc("Hour", c, c, R, "MHourPct", "#Accent#", 10)
    s += arc("Min", c, c, R - 26, "MMinPct", "#Accent2#", 6)
    s += shape_meter("MeterSecDot", 0, 0, [
        f"Ellipse (({c}+{R + 22}*cos([MSecA:]))*#S#),(({c}+{R + 22}*sin([MSecA:]))*#S#),{sc(5)} | StrokeWidth 0 | Fill Color #Text#"],
        dynamic=True)
    s += text("MeterTime", sc(c), sc(c - 40), FONT, 40, "#Text#", meas=["MTimeHM"], align="CenterTop", weight=600)
    s += text("MeterDay", sc(c), rel(-8), FONT, 10, "#TextDim#", meas=["MDayShort", "MDDs", "MMonShort"],
              txt="%1  %2  %3", align="CenterTop", case="Upper", weight=500, sp=5)
    return s


def analog():
    c, R = 175, 140
    s = calc("MHA", "((MH % 12) + MM/60) * PI/6")
    s += calc("MMA", "(MM + MS/60) * PI/30")
    s += calc("MSA", "MS * PI/30")
    ticks = []
    for i in range(60):
        a = i * math.pi / 30
        long = i % 5 == 0
        r1 = R - (16 if long else 6)
        col = "#Text#" if long else "#TextFaint2#"
        ticks.append(f"Line {sc(round(c + r1 * math.sin(a), 2))},{sc(round(c - r1 * math.cos(a), 2))},"
                     f"{sc(round(c + R * math.sin(a), 2))},{sc(round(c - R * math.cos(a), 2))}"
                     f" | StrokeWidth {sc(3 if long else 1.2)} | Stroke Color {col} | StrokeStartCap Round | StrokeEndCap Round")
    s += shape_meter("MeterFace", 0, 0, [f"Ellipse {sc(c)},{sc(c)},{sc(R + 12)} | StrokeWidth {sc(1.2)} | Stroke Color 255,255,255,40 | Fill Color #Panel#"])

    def hand(nm, ang, length, width, col, tail=14):
        return shape_meter(nm, 0, 0, [
            f"Line (({c}-{tail}*sin([{ang}:]))*#S#),(({c}+{tail}*cos([{ang}:]))*#S#),(({c}+{length}*sin([{ang}:]))*#S#),"
            f"(({c}-{length}*cos([{ang}:]))*#S#) | StrokeWidth {sc(width)} | Stroke Color {col} | StrokeStartCap Round | StrokeEndCap Round"],
            dynamic=True)
    s += text("MeterDate", sc(c), sc(c + 44), FONT, 10, "#TextDim#", meas=["MDayShort", "MDDs"], txt="%1  %2",
              align="CenterTop", case="Upper", weight=500, sp=4, shadow=False)
    s += hand("MeterHourHand", "MHA", 72, 7, "#Text#")
    s += hand("MeterMinHand", "MMA", 112, 4, "#Text#")
    s += hand("MeterSecHand", "MSA", 126, 1.6, "#Accent#", tail=24)
    s += shape_meter("MeterHub", 0, 0, [f"Ellipse {sc(c)},{sc(c)},{sc(6)} | StrokeWidth {sc(2)} | Stroke Color #Text# | Fill Color #Accent#"])
    return s


def concentric():
    c = 140
    s = calc("MHPct", "(MH + MM/60) / 24 * 100")
    s += calc("MMPct", "(MM + MS/60) / 60 * 100")
    s += calc("MSPct", "MS / 60 * 100")
    s += arc("H", c, c, 120, "MHPct", "#Accent#", 16)
    s += arc("M", c, c, 96, "MMPct", "#Accent2#", 16)
    s += arc("Sx", c, c, 72, "MSPct", "#Text#", 16)
    s += text("MeterTime", sc(310), sc(70), FONT, 54, "#Text#", meas=["MTimeHM"], weight=600)
    s += text("MeterL1", sc(314), rel(-6), FONT, 13, "#Accent#", meas=["MHH"], txt="%1  HOURS", weight=500, sp=4)
    s += text("MeterL2", sc(314), rel(4), FONT, 13, "#Accent2#", meas=["MMM"], txt="%1  MINUTES", weight=500, sp=4)
    s += text("MeterL3", sc(314), rel(4), FONT, 13, "#Text#", meas=["MSS"], txt="%1  SECONDS", weight=500, sp=4)
    return s


def greeting():
    s = calc("MGreet", "MH", [
        "IfCondition=(MGreet >= 5) && (MGreet < 12)", 'IfTrueAction=[!SetOption MeterHello Text "Good morning,"]',
        "IfCondition2=(MGreet >= 12) && (MGreet < 17)", 'IfTrueAction2=[!SetOption MeterHello Text "Good afternoon,"]',
        "IfCondition3=(MGreet >= 17) && (MGreet < 22)", 'IfTrueAction3=[!SetOption MeterHello Text "Good evening,"]',
        "IfCondition4=(MGreet >= 22) || (MGreet < 5)", 'IfTrueAction4=[!SetOption MeterHello Text "Good night,"]'])
    s += text("MeterHello", sc(4), 0, FONT, 28, "#TextDim#", txt="Hello,", weight=300)
    s += text("MeterName", 0, rel(-16), FONT, 84, "#Text#", txt="#Name#.", weight=600,
              inl=[("Color | #Accent#", r"\.$"), ("CharacterSpacing | (-2*#S#) | (-2*#S#)", None)])
    s += text("MeterNow", sc(6), rel(-14), FONT, 16, "#TextDim#", meas=["MTimeHM", "MDayName", "MDDs", "MMonthName"],
              txt="It's %1 on %2, %3 %4.", weight=300, inl=[("Color | #Accent#", r"\d\d:\d\d")])
    return s


def retro():
    W = 620
    lines = [f"Rectangle 0,{sc(y)},{sc(W)},{sc(1.2)} | StrokeWidth 0 | Fill Color 0,0,0,38" for y in range(40, 236, 4)]
    s = text("MeterLabel", sc(8), 0, "VT323", 22, "#Accent#", txt="> SYS.TIME", shadow=False,
             inl=[("Shadow | 0 | 0 | (10*#S#) | #Accent#", None)])
    s += text("MeterHH", sc(0), sc(20), "VT323", 190, "#Accent#", meas=["MHH"], shadow=False,
              inl=[("Shadow | 0 | 0 | (22*#S#) | #Accent#", None)])
    s += text("MeterColon", sc(254), sc(20), "VT323", 190, "#Accent#", txt=":", shadow=False,
              inl=[("Shadow | 0 | 0 | (22*#S#) | #Accent#", None)])
    s += text("MeterMM", sc(318), sc(20), "VT323", 190, "#Accent#", meas=["MMM"], shadow=False,
              inl=[("Shadow | 0 | 0 | (22*#S#) | #Accent#", None)])
    s += text("MeterDate", sc(8), sc(238), "VT323", 26, "#Accent#", meas=["MDayShort", "MDDs", "MMoS", "MYYs", "MSS"],
              txt="%1 %2-%3-%4   SEC %5", case="Upper", shadow=False,
              inl=[("Shadow | 0 | 0 | (8*#S#) | #Accent#", None)])
    s += shape_meter("MeterScan", 0, 0, lines)
    s += blink("MeterColon")
    return s


def pixel():
    N, pitch, size = 30, 18, 12
    blocks = [f"Rectangle {sc(i * pitch)},0,{sc(size)},{sc(size)} | StrokeWidth 0 | Fill Color #Accent#" for i in range(N)]
    track = [b.replace("#Accent#", "#TextFaint#") for b in blocks]
    s = text("MeterTime", 0, 0, "Press Start 2P", 64, "#Text#", meas=["MTimeHM"], shadow=False,
             inl=[("Shadow | (6*#S#) | (6*#S#) | 0 | #Accent#", None)])
    s += text("MeterDate", sc(4), rel(20), "Press Start 2P", 12, "#Accent2#", meas=["MDayShort", "MDDs", "MMonShort"],
              txt="%1 %2 %3", case="Upper", shadow=False, inl=[("Shadow | (2*#S#) | (2*#S#) | 0 | 0,0,0,120", None)])
    s += shape_meter("MeterTrack", sc(4), rel(22), track)
    fill = blocks + [f"Rectangle 0,0,((Ceil([MS:]/2)*{pitch})*#S#),{sc(size)} | StrokeWidth 0"]
    union = "Combine Shape | " + " | ".join(f"Union Shape{i}" for i in range(2, N + 1)) + f" | Intersect Shape{N + 1}"
    s += shape_meter("MeterFill", sc(4), "r", fill + [union], dynamic=True)
    return s


def binary():
    BITS = [2, 4, 3, 4, 3, 4]
    gx, gy, r = 56, 54, 17
    s = script("MBin", "binary.lua")
    dots_dim = []
    for c in range(6):
        for b in range(4):
            x = 20 + c * gx + (c // 2) * 22
            y = 20 + (3 - b) * gy
            if b < BITS[c]:
                dots_dim.append(f"Ellipse {sc(x)},{sc(y)},{sc(r)} | StrokeWidth {sc(1.5)} | Stroke Color #TextFaint2# | Fill Color #TextFaint#")
    s += shape_meter("MeterDots", 0, 0, dots_dim)
    for c in range(6):
        for b in range(BITS[c]):
            x = 20 + c * gx + (c // 2) * 22
            y = 20 + (3 - b) * gy
            col = "#Accent#" if c < 4 else "#Accent2#"
            s += shape_meter(f"Bit{c + 1}_{b}", 0, 0, [f"Ellipse {sc(x)},{sc(y)},{sc(r)} | StrokeWidth 0 | Fill Color {col}"],
                             extra=["Hidden=1"])
    for i, lbl in enumerate(["H", "", "M", "", "S", ""]):
        if lbl:
            x = 20 + i * gx + (i // 2) * 22 + gx / 2
            s += text(f"MeterLbl{i}", sc(x), sc(20 + 3 * gy + 26), FONT, 10, "#TextDim#", txt=lbl,
                      align="CenterTop", weight=600, sp=2, shadow=False)
    s += text("MeterTime", sc(20 + 3 * gx + 22 + gx / 2 - 4), sc(20 + 3 * gy + 52), "Space Mono", 16, "#Text#",
              meas=["MHH", "MMM", "MSS"], txt="%1 : %2 : %3", align="CenterTop")
    return s


# --------------------------------------------------------------------------- SIDE widgets
def miniclock():
    W, H = 300, 92
    s = shape_meter("MeterPill", 0, 0, [
        f"Rectangle 0,0,{sc(W)},{sc(H)},{sc(H / 2)} | StrokeWidth {sc(1)} | Stroke Color 255,255,255,40 | Fill Color #Panel#"])
    s += text("MeterTime", sc(34), sc(16), FONT, 34, "#Text#", meas=["MTimeHM"], weight=600, shadow=False)
    s += text("MeterDay", sc(W - 30), sc(26), FONT, 10, "#Accent#", meas=["MDayName"], align="RightTop",
              case="Upper", weight=600, sp=3, shadow=False)
    s += text("MeterDate", sc(W - 30), rel(2), FONT, 10, "#TextDim#", meas=["MDDs", "MMonShort"], txt="%1 %2",
              align="RightTop", case="Upper", weight=400, sp=3, shadow=False)
    return s


def progress():
    W = 300
    s = calc("MPDay", "MDaySec / 86400 * 100")
    s += calc("MPWeek", "(MWdIdx * 86400 + MDaySec) / (7*86400) * 100")
    s += calc("MDim", "MMon = 2 ? ((MYear % 4 = 0) && ((MYear % 100 <> 0) || (MYear % 400 = 0)) ? 29 : 28) : ((MMon = 4) || (MMon = 6) || (MMon = 9) || (MMon = 11) ? 30 : 31)")
    s += calc("MPMonth", "(MD - 1 + MDaySec/86400) / MDim * 100")
    s += calc("MYLen", "(MYear % 4 = 0) && ((MYear % 100 <> 0) || (MYear % 400 = 0)) ? 366 : 365")
    s += calc("MPYear", "(MYDay - 1 + MDaySec/86400) / MYLen * 100")
    rows = [("DAY", "MPDay", "#Accent#"), ("WEEK", "MPWeek", "#Accent2#"), ("MONTH", "MPMonth", "#Accent#"), ("YEAR", "MPYear", "#Accent2#")]
    s += text("MeterTitle", 0, 0, FONT, 10, "#TextDim#", txt="PROGRESS", weight=600, sp=5)
    for i, (lbl, m, col) in enumerate(rows):
        y = 34 + i * 40
        s += text(f"L{lbl}", 0, sc(y), FONT, 10, "#Text#", txt=lbl, weight=500, sp=3)
        s += text(f"V{lbl}", sc(W), sc(y), FONT, 10, "#Text#", meas=[m], decimals=0, txt="%1%", align="RightTop", weight=600)
        s += shape_meter(f"B{lbl}", 0, sc(y + 22), [
            f"Rectangle 0,0,{sc(W)},{sc(4)},{sc(2)} | StrokeWidth 0 | Fill Color #TextFaint#",
            f"Rectangle 0,0,((Max(4,[{m}:]/100*{W}))*#S#),{sc(4)},{sc(2)} | StrokeWidth 0 | Fill Color {col}"], dynamic=True)
    return s


def cpugraph():
    W, H = 300, 80
    s = text("MeterTitle", 0, 0, FONT, 10, "#TextDim#", txt="CPU", weight=600, sp=5)
    s += text("MeterVal", sc(W), sc(-6), FONT, 22, "#Text#", meas=["MCPU"], decimals=0, txt="%1%", align="RightTop", weight=600)
    s += ("[MeterHist]\nMeter=Histogram\nMeasureName=MCPU\nX=0\nY=(36*#S#)\n"
          f"W=({W}*#S#)\nH=({H}*#S#)\nPrimaryColor=#Accent#,55\nSolidColor=0,0,0,0\nAntiAlias=1\n\n")
    s += ("[MeterLine]\nMeter=Line\nMeasureName=MCPU\nX=0\nY=(36*#S#)\n"
          f"W=({W}*#S#)\nH=({H}*#S#)\nLineCount=1\nLineColor=#Accent#\nLineWidth=(2*#S#)\nSolidColor=0,0,0,0\nAntiAlias=1\n\n")
    s += shape_meter("MeterBase", 0, sc(36 + H), [f"Rectangle 0,0,{sc(W)},{sc(1)} | StrokeWidth 0 | Fill Color #TextFaint2#"])
    return s


def network():
    W, H = 300, 60
    s = ("[MNetIn]\nMeasure=NetIn\nInterface=Best\n\n[MNetOut]\nMeasure=NetOut\nInterface=Best\n\n")
    s += text("MeterTitle", 0, 0, FONT, 10, "#TextDim#", txt="NETWORK", weight=600, sp=5)
    s += text("MeterDown", 0, sc(24), FONT, 16, "#Text#", meas=["MNetIn"], autoscale=True, decimals=1,
              txt="↓ %1B/s", weight=600, inl=[("Color | #Accent#", "↓")])
    s += text("MeterUp", sc(W), sc(24), FONT, 16, "#Text#", meas=["MNetOut"], autoscale=True, decimals=1,
              txt="↑ %1B/s", align="RightTop", weight=600, inl=[("Color | #Accent2#", "↑")])
    s += ("[MeterGraph]\nMeter=Line\nMeasureName=MNetIn\nMeasureName2=MNetOut\nX=0\nY=(64*#S#)\n"
          f"W=({W}*#S#)\nH=({H}*#S#)\nLineCount=2\nLineColor=#Accent#\nLineColor2=#Accent2#\nLineWidth=(1.6*#S#)\n"
          "AutoScale=1\nSolidColor=0,0,0,0\nAntiAlias=1\n\n")
    return s


def pills():
    items = [("CPU", "MCPU", "#Accent#"), ("GPU", "MGPU", "#Accent2#"), ("RAM", "MRAM", "#Accent#"), ("DISK", "MDISK", "#Accent2#")]
    s = ""
    w, h, gap = 34, 120, 64
    for i, (lbl, m, col) in enumerate(items):
        x = i * gap
        s += shape_meter(f"Pill{lbl}", sc(x), 0, [
            f"Rectangle 0,0,{sc(w)},{sc(h)},{sc(w / 2)} | StrokeWidth {sc(1)} | Stroke Color 255,255,255,35 | Fill Color #Panel#",
            f"Rectangle {sc(4)},(({h - 4}-Max({w - 8},[{m}:]/100*{h - 8}))*#S#),{sc(w - 8)},((Max({w - 8},[{m}:]/100*{h - 8}))*#S#),{sc((w - 8) / 2)} | StrokeWidth 0 | Fill LinearGradient G{lbl}",
            (f"G{lbl}", f"90 | {col} ; 0.0 | {col},150 ; 1.0")], dynamic=True)
        s += text(f"V{lbl}", sc(x + w / 2), sc(h + 8), FONT, 10, "#Text#", meas=[m], decimals=0, txt="%1",
                  align="CenterTop", weight=600)
        s += text(f"L{lbl}", sc(x + w / 2), rel(0), FONT, 7.5, "#TextDim#", txt=lbl, align="CenterTop", weight=500, sp=2)
    return s


def bars():
    items = [("CPU", "MCPU"), ("GPU", "MGPU"), ("RAM", "MRAM"), ("DISK", "MDISK")]
    W = 260
    s = ""
    for i, (lbl, m) in enumerate(items):
        y = i * 46
        s += text(f"L{lbl}", 0, sc(y), "Bebas Neue", 20, "#Text#", txt=lbl, sp=3)
        s += text(f"V{lbl}", sc(W), sc(y), "Bebas Neue", 20, "#Accent#", meas=[m], decimals=0, txt="%1%", align="RightTop")
        s += shape_meter(f"B{lbl}", 0, sc(y + 30), [
            f"Rectangle 0,0,{sc(W)},{sc(3)} | StrokeWidth 0 | Fill Color #TextFaint#",
            f"Rectangle 0,0,((Max(3,[{m}:]/100*{W}))*#S#),{sc(3)} | StrokeWidth 0 | Fill LinearGradient G",
            ("G", "0 | #Accent# ; 0.0 | #Accent2# ; 1.0")], dynamic=True)
    return s


def weekstrip():
    col, w, h = 58, 46, 66
    s = ""
    for k in range(7):
        s += f"[D{k}]\nMeasure=Time\nTimeStamp=([MNowW:] - [MWdIdx:]*86400 + {k}*86400)\nFormat=%#d\nDynamicVariables=1\n\n"
    s = "[MNowW]\nMeasure=Time\n\n" + s
    s += shape_meter("MeterToday", 0, 0, [
        f"Rectangle (([MWdIdx:]*{col})*#S#),0,{sc(w)},{sc(h)},{sc(16)} | StrokeWidth 0 | Fill LinearGradient G",
        ("G", "90 | #Accent# ; 0.0 | #Accent2# ; 1.0")], dynamic=True)
    for k, d in enumerate(["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]):
        s += text(f"L{k}", sc(k * col + w / 2), sc(12), FONT, 8.5, "#TextDim#", txt=d, align="CenterTop", weight=500, sp=1)
        s += text(f"N{k}", sc(k * col + w / 2), sc(28), FONT, 15, "#Text#", meas=[f"D{k}"], align="CenterTop", weight=600)
    return s


def uptime():
    s = ('[MUp]\nMeasure=Uptime\nFormat="%4!i!d  %3!02i!h  %2!02i!m"\nUpdateDivider=30\n\n')
    s += text("MeterTitle", 0, 0, FONT, 10, "#TextDim#", txt="UPTIME", weight=600, sp=5)
    s += text("MeterVal", sc(-2), rel(-2), "Space Mono", 30, "#Text#", meas=["MUp"], weight=700,
              inl=[("Color | #Accent#", "[dhm]")])
    s += text("MeterSub", sc(2), rel(4), FONT, 10, "#TextDim#", txt="since last restart", weight=300, sp=1)
    return s


def disks():
    W = 300
    s = ("[MCUsed]\nMeasure=FreeDiskSpace\nDrive=C:\nInvertMeasure=1\nUpdateDivider=30\n\n"
         "[MCTot]\nMeasure=FreeDiskSpace\nDrive=C:\nTotal=1\nUpdateDivider=-1\n\n"
         "[MCFree]\nMeasure=FreeDiskSpace\nDrive=C:\nUpdateDivider=30\n\n")
    s += calc("MCPct", "MCTot > 0 ? MCUsed / MCTot * 100 : 0", ["UpdateDivider=30"])
    s += text("MeterTitle", 0, 0, FONT, 10, "#TextDim#", txt="STORAGE", weight=600, sp=5)
    for i, (d, pct, free, col) in enumerate([("C:", "MCPct", "MCFree", "#Accent#"), ("F:", "MDISK", "MDiskFree", "#Accent2#")]):
        y = 32 + i * 50
        s += text(f"L{i}", 0, sc(y), FONT, 14, "#Text#", txt=d, weight=600)
        s += text(f"V{i}", sc(W), sc(y + 3), FONT, 10, "#TextDim#", meas=[free], autoscale=True, decimals=0,
                  txt="%1B free", align="RightTop", weight=400)
        s += shape_meter(f"B{i}", 0, sc(y + 28), [
            f"Rectangle 0,0,{sc(W)},{sc(6)},{sc(3)} | StrokeWidth 0 | Fill Color #TextFaint#",
            f"Rectangle 0,0,((Max(6,[{pct}:]/100*{W}))*#S#),{sc(6)},{sc(3)} | StrokeWidth 0 | Fill Color {col}"], dynamic=True)
    return s


def secring():
    c, R = 104, 78
    ticks = []
    for i in range(60):
        a = i * math.pi / 30
        r1 = R - (10 if i % 5 == 0 else 5)
        ticks.append(f"Line {sc(round(c + r1 * math.sin(a), 2))},{sc(round(c - r1 * math.cos(a), 2))},"
                     f"{sc(round(c + R * math.sin(a), 2))},{sc(round(c - R * math.cos(a), 2))} | StrokeWidth {sc(2)}"
                     f" | Stroke Color #TextFaint2# | StrokeStartCap Round | StrokeEndCap Round")
    s = shape_meter("MeterTicks", 0, 0, ticks)
    s += calc("MSPct2", "MS / 60 * 100")
    s += arc("Sec", c, c, R + 10, "MSPct2", "#Accent#", 4, track=False)
    s += text("MeterTime", sc(c), sc(c - 26), FONT, 26, "#Text#", meas=["MTimeHM"], align="CenterTop", weight=600)
    s += text("MeterSec", sc(c), rel(-6), FONT, 10, "#Accent#", meas=["MSS"], align="CenterTop", weight=500, sp=3)
    return s


def countdown():
    W = 300
    s = calc("MYLen", "(MYear % 4 = 0) && ((MYear % 100 <> 0) || (MYear % 400 = 0)) ? 366 : 365")
    s += calc("MLeft", "MYLen - MYDay")
    s += calc("MYPct", "MYDay / MYLen * 100")
    s += text("MeterTitle", 0, 0, FONT, 10, "#TextDim#", meas=["MYYs"], txt="DAYS LEFT IN %1", weight=600, sp=5)
    s += text("MeterNum", sc(-4), rel(-10), "Bebas Neue", 96, "#Text#", meas=["MLeft"], decimals=0)
    s += shape_meter("MeterBar", 0, rel(-6), [
        f"Rectangle 0,0,{sc(W)},{sc(4)},{sc(2)} | StrokeWidth 0 | Fill Color #TextFaint#",
        f"Rectangle 0,0,(([MYPct:]/100*{W})*#S#),{sc(4)},{sc(2)} | StrokeWidth 0 | Fill LinearGradient G",
        ("G", "0 | #Accent# ; 0.0 | #Accent2# ; 1.0")], dynamic=True)
    s += text("MeterSub", 0, rel(10), FONT, 10, "#TextDim#", meas=["MYPct"], decimals=0, txt="%1% of the year is done",
              weight=300, sp=1)
    return s


def timeline():
    W, M = 900, 40
    marks = []
    for h in range(25):
        x = M + h / 24 * W
        tall_ = h % 6 == 0
        marks.append(f"Line {sc(round(x, 2))},{sc(28 if tall_ else 32)},{sc(round(x, 2))},{sc(40)} | StrokeWidth {sc(1.4)} | Stroke Color {'#TextDim#' if tall_ else '#TextFaint2#'}")
    s = shape_meter("MeterMarks", 0, 0, marks)
    pos = f"(({M}+[MDaySec:]/86400*{W})*#S#)"
    s += shape_meter("MeterFill", 0, 0, [
        f"Rectangle {sc(M)},{sc(44)},{sc(W)},{sc(3)},{sc(1.5)} | StrokeWidth 0 | Fill Color #TextFaint#",
        f"Rectangle {sc(M)},{sc(44)},(([MDaySec:]/86400*{W})*#S#),{sc(3)},{sc(1.5)} | StrokeWidth 0 | Fill LinearGradient G",
        ("G", "0 | #Accent#,0 ; 0.0 | #Accent# ; 1.0"),
        f"Ellipse {pos},{sc(45.5)},{sc(7)} | StrokeWidth {sc(3)} | Stroke Color #Accent# | Fill Color #Text#"],
        dynamic=True)
    for h in (0, 6, 12, 18, 24):
        s += text(f"T{h}", sc(M + h / 24 * W), sc(58), FONT, 9, "#TextDim#", txt=f"{h:02d}:00", align="CenterTop", weight=500, sp=1)
    s += text("MeterNow", pos, 0, FONT, 13, "#Text#", meas=["MTimeHM"],
              align="CenterTop", weight=600, extra=["DynamicVariables=1"])
    return s


# --------------------------------------------------------------------------- OTHERS
def calendar():
    W, P, cw, ch = 400, 28, 49, 40
    s = script("MCal", "calendar.lua")
    s += shape_meter("MeterCard", 0, 0, [
        f"Rectangle 0,0,{sc(W)},{sc(380)},{sc(26)} | StrokeWidth {sc(1.2)} | Stroke Color 255,255,255,45 | Fill Color #Panel#"])
    s += text("MeterMonth", sc(P), sc(24), FONT, 18, "#Text#", txt=" ", weight=600, sp=3, shadow=False)
    s += text("MeterYear", sc(W - P), sc(30), FONT, 12, "#Accent#", txt=" ", align="RightTop", weight=400, sp=3, shadow=False)
    s += shape_meter("MeterToday", 0, 0, [
        f"Rectangle (({P}+#TodayCol#*{cw})*#S#),((106+#TodayRow#*{ch})*#S#),{sc(cw - 6)},{sc(ch - 6)},{sc(10)} | StrokeWidth 0 | Fill LinearGradient G",
        ("G", "90 | #Accent# ; 0.0 | #Accent2# ; 1.0")], dynamic=True)
    for k, d in enumerate("MTWTFSS"):
        s += text(f"H{k}", sc(P + k * cw + (cw - 6) / 2), sc(76), FONT, 9, "#Accent#" if k >= 5 else "#TextDim#",
                  txt=d, align="CenterTop", weight=600, shadow=False)
    for i in range(42):
        col, row = i % 7, i // 7
        s += text(f"C{i + 1}", sc(P + col * cw + (cw - 6) / 2), sc(106 + row * ch + 6), FONT, 12, "#Text#", txt=" ",
                  align="CenterTop", weight=500, shadow=False, extra=["DynamicVariables=1"])
    return s


def quote():
    W = 640
    s = script("MQuote", "quote.lua")
    s += text("MeterMark", sc(W / 2), 0, "DM Serif Display", 60, "#Accent#", txt="“", align="CenterTop", shadow=False)
    s += text("MeterQuote", sc(W / 2), rel(-34), "DM Serif Display", 24, "#Text#", txt=" ", align="CenterTop",
              extra=[f"W=({W}*#S#)", "ClipString=2"])
    s += text("MeterAuthor", sc(W / 2), rel(14), FONT, 10, "#Accent#", txt=" ", align="CenterTop", case="Upper", weight=500, sp=5)
    return s


def worldclock():
    cities = [(USER["home_city"].upper(), "local")] + [(c, tz) for c, tz in USER["world_cities"]]
    col = 215
    s = ""
    for i, (name, tz) in enumerate(cities):
        tzline = "" if tz == "local" else f"TimeZone={tz}\nDaylightSavingTime=0\n"
        s += f"[MW{i}]\nMeasure=Time\nFormat=%H:%M\n{tzline}\n"
        s += f"[MWd{i}]\nMeasure=Time\nFormat=%a\n{tzline}\n"
        s += text(f"T{i}", sc(i * col), 0, FONT, 28, "#Text#" if i else "#Accent#", meas=[f"MW{i}"], weight=600)
        s += text(f"N{i}", sc(i * col + 2), rel(-4), FONT, 9, "#TextDim#", meas=[f"MWd{i}"], txt=f"{name}  ·  %1",
                  case="Upper", weight=500, sp=3)
    return s


def note():
    W = 360
    s = script("MNote", "note.lua")
    s += shape_meter("MeterCard", 0, 0, [
        f"Rectangle 0,0,{sc(W)},{sc(170)},{sc(22)} | StrokeWidth {sc(1.2)} | Stroke Color #Accent#,90 | Fill Color #Panel#",
        f"Rectangle {sc(24)},{sc(24)},{sc(36)},{sc(4)},{sc(2)} | StrokeWidth 0 | Fill Color #Accent#"])
    s += text("MeterTitle", sc(24), sc(38), FONT, 9, "#TextDim#", txt="NOTE", weight=600, sp=5, shadow=False)
    s += text("MeterNote", sc(24), rel(6), FONT, 15, "#Text#", txt=" ", weight=400, shadow=False,
              extra=[f"W=({W - 48}*#S#)", f"H=({96}*#S#)", "ClipString=2"])
    return s


# --------------------------------------------------------------------------- catalogue
# (name, builder, kind, (DefX, DefY, AncX, AncY), blurb)
MAIN = [
    ("Halo", None, "main", ("50%", "30%", "50%", "50%"), "Spaced weekday headline"),
    ("Plain", None, "main", ("13%", "50%", "0%", "50%"), "Oversized clock, nothing else"),
    ("Stack", stack, "main", ("13%", "40%", "0%", "50%"), "Bold stacked date"),
    ("Ghost", outline, "main", ("50%", "42%", "50%", "50%"), "Ghost hour, solid minutes"),
    ("Editorial", editorial, "main", ("13%", "62%", "0%", "50%"), "Magazine serif"),
    ("Neon", neon, "main", ("50%", "40%", "50%", "50%"), "Glowing neon tubes"),
    ("WordClock", wordclock, "main", ("13%", "45%", "0%", "50%"), "Time in words"),
    ("Tall", tall, "main", ("94%", "50%", "100%", "50%"), "Tall condensed digits"),
    ("Horizon", horizon, "main", ("50%", "90%", "50%", "100%"), "One elegant line"),
    ("Orbit", orbit, "main", ("50%", "45%", "50%", "50%"), "Orbiting arcs clock"),
    ("Analog", analog, "main", ("76%", "40%", "50%", "50%"), "Minimal analogue face"),
    ("Concentric", concentric, "main", ("50%", "45%", "50%", "50%"), "Activity-ring time"),
    ("Greeting", greeting, "main", ("13%", "45%", "0%", "50%"), "Personal greeting"),
    ("Retro", retro, "main", ("50%", "42%", "50%", "50%"), "Glowing CRT terminal"),
    ("Pixel", pixel, "main", ("50%", "42%", "50%", "50%"), "8-bit arcade"),
    ("Binary", binary, "main", ("78%", "45%", "50%", "50%"), "Binary (BCD) clock"),
    ("Glass", None, "main", ("76%", "44%", "50%", "50%"), "Frosted card"),
    ("Rings", None, "main", ("13%", "88%", "0%", "100%"), "Clock + system rings"),
    ("Terminal", None, "main", ("94%", "50%", "100%", "50%"), "Cyber HUD"),
]
SIDE = [
    ("MiniClock", miniclock, "side", ("96%", "4%", "100%", "0%"), "Clock pill"),
    ("Progress", progress, "side", ("96%", "14%", "100%", "0%"), "Day / week / month / year"),
    ("CPUGraph", cpugraph, "side", ("96%", "33%", "100%", "0%"), "CPU history graph"),
    ("Network", network, "side", ("96%", "47%", "100%", "0%"), "Down / up speed"),
    ("Pills", pills, "side", ("96%", "61%", "100%", "0%"), "Capsule gauges"),
    ("Bars", bars, "side", ("13%", "6%", "0%", "0%"), "Bold usage bars"),
    ("WeekStrip", weekstrip, "side", ("50%", "4%", "50%", "0%"), "This week"),
    ("Uptime", uptime, "side", ("13%", "25%", "0%", "0%"), "Time since restart"),
    ("Storage", disks, "side", ("13%", "36%", "0%", "0%"), "C: and F: usage"),
    ("SecondsRing", secring, "side", ("96%", "86%", "100%", "50%"), "Ticking seconds ring"),
    ("Countdown", countdown, "side", ("13%", "50%", "0%", "0%"), "Days left this year"),
    ("Timeline", timeline, "side", ("50%", "96%", "50%", "100%"), "Your day as a line"),
]
EXTRA = [
    ("Calendar", calendar, "extra", ("80%", "33%", "100%", "0%"), "Month calendar"),
    ("Quote", quote, "extra", ("50%", "72%", "50%", "50%"), "Quote of the day"),
    ("WorldClock", worldclock, "extra", ("50%", "84%", "50%", "50%"), "Five cities"),
    ("Note", note, "extra", ("13%", "70%", "0%", "0%"), "Sticky note (double-click)"),
]

EXTRA_VARS = {"Greeting": f"Name={USER['name']}\n", "Calendar": "TodayCol=0\nTodayRow=0\n"}
UPDATES = {"Analog": 1000, "Orbit": 1000}


def config_of(name, kind):
    return "Prism\\Home" if kind == "main" else ("Prism\\Side\\" + name if kind == "side" else "Prism\\More\\" + name)


def path_of(name, kind):
    if kind == "main":
        return ROOT / "Home" / f"{name}.ini"
    sub = "Side" if kind == "side" else "More"
    return ROOT / sub / name / f"{name}.ini"


def write(p, txt):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(txt, encoding="utf-16")


def build_widgets():
    n = 0
    for group in (MAIN, SIDE, EXTRA):
        for name, fn, kind, pos, blurb in group:
            if fn is None:
                continue
            extra_rm = 'LeftMouseDoubleClickAction=["notepad.exe" "#@#note.txt"]\n' if name == "Note" else ""
            body = header(name, blurb, kind, pos, UPDATES.get(name, 1000), EXTRA_VARS.get(name, ""), extra_rm) + fn()
            write(path_of(name, kind), body)
            n += 1
    return n


# --------------------------------------------------------------------------- menus, nav, gallery
BASE_TAIL = r"""; scroll to resize, middle-click to reset size
MouseScrollUpAction=[!WriteKeyValue Variables "#SKey#" "(#S#+0.05)" "#@#scales.inc"][!Refresh]
MouseScrollDownAction=[!WriteKeyValue Variables "#SKey#" "(#S#-0.05 < 0.6 ? 0.6 : #S#-0.05)" "#@#scales.inc"][!Refresh]
MiddleMouseUpAction=[!WriteKeyValue Variables "#SKey#" "#DefaultS#" "#@#scales.inc"][!Refresh]

[Variables]
@include=#@#palette.inc
@include2=#@#scales.inc

[MNav]
Measure=Script
ScriptFile=#@#lua\nav.lua
"""

RECOLOUR = f'["{ROOT.parent / ".venv" / "Scripts" / "pythonw.exe"}" "{RES / "palette.py"}"]'


def build_includes():
    common = (
        "; Included by every MAIN Prism style. Drag to move; right-click for styles.\n"
        "[Rainmeter]\nGroup=Prism\nAccurateText=1\nDynamicWindowSize=1\n"
        'ContextTitle=Next style   >\nContextAction=[!CommandMeasure MNav "go(1)"]\n'
        'ContextTitle2=Previous style   <\nContextAction2=[!CommandMeasure MNav "go(-1)"]\n'
        'ContextTitle3=Gallery (all widgets)...\nContextAction3=[!ActivateConfig "Prism\\Gallery"]\n'
        "ContextTitle4=---\n"
        'ContextTitle5=Reset position\nContextAction5=[!SetWindowPosition "#DefX#" "#DefY#" "#AncX#" "#AncY#"]\n'
        f"ContextTitle6=Recolour from wallpaper now\nContextAction6={RECOLOUR}\n" + BASE_TAIL)
    side = (
        "; Included by every SIDE / MORE Prism widget.\n"
        "[Rainmeter]\nGroup=Prism\nAccurateText=1\nDynamicWindowSize=1\n"
        'ContextTitle=Gallery (all widgets)...\nContextAction=[!ActivateConfig "Prism\\Gallery"]\n'
        'ContextTitle2=Next main style   >\nContextAction2=[!CommandMeasure MNav "go(1)"]\n'
        "ContextTitle3=---\n"
        'ContextTitle4=Reset position\nContextAction4=[!SetWindowPosition "#DefX#" "#DefY#" "#AncX#" "#AncY#"]\n'
        "ContextTitle5=Close this widget\nContextAction5=[!DeactivateConfig]\n"
        f"ContextTitle6=Recolour from wallpaper now\nContextAction6={RECOLOUR}\n" + BASE_TAIL)
    place = (
        "; first time a side widget loads: put it at its default spot, then remember that it was placed\n"
        "[MPlace]\nMeasure=Calc\nFormula=#Placed#\nUpdateDivider=-1\n"
        "IfCondition=MPlace = 0\n"
        'IfTrueAction=[!SetWindowPosition "#DefX#" "#DefY#" "#AncX#" "#AncY#"][!WriteKeyValue Variables Placed 1 "#CURRENTPATH##CURRENTFILE#"]\n')
    (RES / "Common.inc").write_text(common, encoding="utf-16")
    (RES / "Side.inc").write_text(side, encoding="utf-16")
    (RES / "Place.inc").write_text(place, encoding="utf-16")


def build_nav():
    rows = ",\n".join(f"  {{'{n}', '{p[0]}', '{p[1]}', '{p[2]}', '{p[3]}'}}" for n, _, _, p, _ in MAIN)
    lua = f"""-- Prism navigation (generated by build_styles.py): next / previous / pick a MAIN style.
local MAIN = {{
{rows}
}}
local STATE

function Initialize()
  STATE = SKIN:GetVariable('@') .. 'state.txt'
  if SKIN:GetVariable('CURRENTCONFIG') == 'Prism\\\\Home' then
    local f = io.open(STATE, 'w')
    if f then f:write(SKIN:GetVariable('CURRENTFILE')); f:close() end
  end
end

function Update() return 0 end

local function current()
  if SKIN:GetVariable('CURRENTCONFIG') == 'Prism\\\\Home' then return SKIN:GetVariable('CURRENTFILE') end
  local f = io.open(STATE, 'r')
  if f then local s = f:read('*l'); f:close(); if s then return s end end
  return 'Halo.ini'
end

local function apply(m)
  SKIN:Bang('!SetWindowPosition', m[2], m[3], m[4], m[5], 'Prism\\\\Home')
  SKIN:Bang('!ActivateConfig', 'Prism\\\\Home', m[1] .. '.ini')
end

function go(d)
  local cur, idx = current(), 1
  for i, m in ipairs(MAIN) do if m[1] .. '.ini' == cur then idx = i end end
  apply(MAIN[((idx - 1 + d) % #MAIN) + 1])
end

function pick(name)
  for _, m in ipairs(MAIN) do if m[1] == name then apply(m) end end
end
"""
    (RES / "lua" / "nav.lua").write_text(lua, encoding="utf-8")


def build_gallery():
    W, P, colw, row = 1160, 40, 360, 34
    g = ("; PRISM / GALLERY (generated). Click a MAIN style to switch, click SIDE / MORE to toggle.\n"
         "[Rainmeter]\nUpdate=-1\nGroup=Prism\nAccurateText=1\nDynamicWindowSize=1\n"
         'OnRefreshAction=[!SetWindowPosition "50%" "50%" "50%" "50%"][!ZPos 1]\n\n'
         "[Metadata]\nName=Prism - Gallery\n\n[Variables]\n@include=#@#palette.inc\n@include2=#@#scales.inc\nS=#DefaultS#\n\n"
         "[MNav]\nMeasure=Script\nScriptFile=#@#lua\\nav.lua\n\n")
    H = 130 + max(len(MAIN), len(SIDE) + len(EXTRA) + 3) * row + 40
    g += shape_meter("MeterCard", 0, 0, [
        f"Rectangle 0,0,{sc(W)},{sc(H)},{sc(28)} | StrokeWidth {sc(1.2)} | Stroke Color #Accent#,90 | Fill Color #PanelSolid#"])
    g += text("MeterTitle", sc(P), sc(32), FONT, 22, "#Text#", txt="Prism gallery", weight=600, shadow=False)
    g += text("MeterHint", sc(P), rel(0), FONT, 10, "#TextDim#",
              txt="Main = one at a time  ·  Side & More = switch on as many as you like  ·  drag any widget to move it",
              weight=400, shadow=False, inl=[("Color | #Accent#", "·")])
    g += text("MeterClose", sc(W - P), sc(30), FONT, 20, "#TextDim#", txt="✕", align="RightTop", shadow=False,
              extra=["LeftMouseUpAction=[!DeactivateConfig]",
                     "MouseOverAction=[!SetOption MeterClose FontColor #Accent#][!UpdateMeter MeterClose][!Redraw]",
                     "MouseLeaveAction=[!SetOption MeterClose FontColor #TextDim#][!UpdateMeter MeterClose][!Redraw]"])

    def item(nm, x, y, label, blurb, action):
        return text(nm, sc(x), sc(y), FONT, 12, "#Text#", txt=f"{label}   {blurb}", weight=500, shadow=False,
                    inl=[("Size | (9*#S#)", "   .*$"), ("Color | #TextDim#", "   .*$"), ("Weight | 300", "   .*$")],
                    extra=[f"LeftMouseUpAction={action}",
                           f"MouseOverAction=[!SetOption {nm} FontColor #Accent#][!UpdateMeter {nm}][!Redraw]",
                           f"MouseLeaveAction=[!SetOption {nm} FontColor #Text#][!UpdateMeter {nm}][!Redraw]",
                           "SolidColor=0,0,0,1", f"W=({colw - 20}*#S#)"])

    top = 130
    g += text("HMain", sc(P), sc(top - 30), FONT, 10, "#Accent#", txt=f"MAIN  ({len(MAIN)})", weight=600, sp=4, shadow=False)
    for i, (n, _, _, _, b) in enumerate(MAIN):
        g += item(f"IM{i}", P, top + i * row, n, b, f'[!CommandMeasure MNav "pick(\'{n}\')"]')
    x2 = P + colw + 20
    g += text("HSide", sc(x2), sc(top - 30), FONT, 10, "#Accent#", txt=f"SIDE  ({len(SIDE)})   click to show / hide",
              weight=600, sp=4, shadow=False)
    for i, (n, _, k, _, b) in enumerate(SIDE):
        g += item(f"IS{i}", x2, top + i * row, n, b, f'[!ToggleConfig "{config_of(n, k)}" "{n}.ini"]')
    y3 = top + (len(SIDE) + 2) * row
    g += text("HMore", sc(x2), sc(y3 - 30), FONT, 10, "#Accent#", txt=f"MORE  ({len(EXTRA)})", weight=600, sp=4, shadow=False)
    for i, (n, _, k, _, b) in enumerate(EXTRA):
        g += item(f"IX{i}", x2, y3 + i * row, n, b, f'[!ToggleConfig "{config_of(n, k)}" "{n}.ini"]')
    x3 = x2 + colw + 20
    tips = ["Right-click any widget for", "next / previous style,", "reset position and recolour.", "",
            "Scroll over a widget to", "resize it. Middle-click", "resets the size.", "",
            "Colours follow your", "wallpaper automatically."]
    g += text("HTips", sc(x3), sc(top - 30), FONT, 10, "#Accent#", txt="TIPS", weight=600, sp=4, shadow=False)
    for i, t in enumerate(tips):
        g += text(f"Tip{i}", sc(x3), sc(top + i * 26), FONT, 11, "#TextDim#", txt=t or " ", weight=300, shadow=False)
    write(ROOT / "Gallery" / "Gallery.ini", g)


def build_scales():
    """scales.inc (git-ignored) holds each widget's size; scrolling edits it, not the widgets."""
    p = RES / "scales.inc"
    have = {}
    if p.exists():
        for line in p.read_text(encoding="utf-16").splitlines():
            if "=" in line and not line.startswith("["):
                k, v = line.split("=", 1)
                have[k.strip()] = v.strip()
    default = str(USER.get("scale", 1.0))
    have.setdefault("DefaultS", default)
    for name, *_ in MAIN + SIDE + EXTRA:
        have.setdefault(f"S_{name}", have["DefaultS"])
    p.write_text("; widget sizes (scroll over a widget to change; middle-click resets)\n[Variables]\n"
                 + "\n".join(f"{k}={v}" for k, v in have.items()) + "\n", encoding="utf-16")


if __name__ == "__main__":
    build_scales()
    count = build_widgets()
    build_includes()
    build_nav()
    build_gallery()
    note_txt = RES / "note.txt"
    if not note_txt.exists():
        note_txt.write_text("Double-click this note to edit it.", encoding="utf-8")
    print(f"built {count} widgets, gallery, nav and menus")
    print(f"total: {len(MAIN)} main + {len(SIDE)} side + {len(EXTRA)} more = {len(MAIN) + len(SIDE) + len(EXTRA)}")
