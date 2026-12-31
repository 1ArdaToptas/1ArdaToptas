"""README'deki Minecraft temali SVG'leri uretir:  python assets/generate.py"""
import random
from html import escape
from pathlib import Path

OUT = Path(__file__).parent
HEX = """0000000000 00005F0000 0007000700 147F147F14 242A7F2A12 2313086462 3649562050 0008070300
001C224100 0041221C00 2A1C7F1C2A 08083E0808 0080703000 0808080808 0000606000 2010080402
3E5149453E 00427F4000 7249494946 2141494D33 1814127F10 2745454539 3C4A494931 4121110907
3649494936 464949291E 0000140000 0040340000 0008142241 1414141414 0041221408 0201590906
3E415D594E 7C1211127C 7F49494936 3E41414122 7F4141413E 7F49494941 7F09090901 3E41415173
7F0808087F 00417F4100 2040413F01 7F08142241 7F40404040 7F021C027F 7F0408107F 3E4141413E
7F09090906 3E4151215E 7F09192946 2649494932 03017F0103 3F4040403F 1F2040201F 3F4038403F
6314081463 0304780403 6159494D43 007F414141 0204081020 004141417F 0402010204 4040404040
0003070800 2054547840 7F28444438 3844444428 384444287F 3854545418 00087E0902 18A4A49C78
7F08040478 00447D4000 2040403D00 7F10284400 00417F4000 7C04780478 7C08040478 3844444438
FC18242418 18242418FC 7C08040408 4854545424 04043F4424 3C4040207C 1C2040201C 3C4030403C
4428102844 4C9090907C 4464544C44 0008364100 0000770000""".split()


def glyph(c):
    if c == " ":
        return [0, 0, 0]
    b = list(bytes.fromhex(HEX[ord(c) - 32]))
    while b[0] == 0: b.pop(0)
    while b[-1] == 0: b.pop()
    return b


def cols(s):
    out = []
    for c in s:
        out += glyph(c) + [0]
    return out[:-1]


def width(s, k): return len(cols(s)) * k


def text(s, x, y, k, fill, shadow=None, depth=1):
    """Piksel yazi; golge Minecraft'taki gibi bir piksel sag-altta."""
    d = ""
    for i, b in enumerate(cols(s)):
        r = 0
        while r < 8:
            if b >> r & 1:
                e = r
                while e < 8 and b >> e & 1: e += 1
                d += f"M{x+i*k:g} {y+r*k:g}h{k:g}v{(e-r)*k:g}h-{k:g}z"
                r = e
            else:
                r += 1
    o = f'<path d="{d}" fill="{shadow}" transform="translate({k*depth:g} {k*depth:g})"/>' if shadow else ""
    return o + f'<path d="{d}" fill="{fill}"/>'


def rect(x, y, w, h, f, extra=""):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{f}" {extra}/>'


def shade(c, f):
    return "#" + "".join(f"{max(0,min(255,int(int(c[i:i+2],16)*f))):02x}" for i in (1, 3, 5))


def save(name, w, h, body, label, css=""):
    style = f"<style>{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>" if css else ""
    (OUT / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:g} {h:g}" width="{w:g}" height="{h:g}" '
        f'role="img" aria-label="{escape(label, quote=True)}">{style}{body}</svg>\n', encoding="utf-8")


def tile(x, y, s, pal, rnd, n=5):
    """n x n piksellik doku blogu."""
    p = s / n
    o = rect(x, y, s, s, pal[0])
    for j in range(n):
        for i in range(n):
            c = rnd.choice(pal)
            if c != pal[0]: o += rect(x + i*p, y + j*p, p, p, c)
    return o


GRASS = ["#5d9c3b", "#6cb045", "#4f8a31"]
DIRT = ["#866043", "#79553a", "#966c4a"]
STONE = ["#7d7d7d", "#747474", "#8a8a8a"]


def grass(x, y, s, rnd):
    p = s / 5
    o = tile(x, y, s, DIRT, rnd) + rect(x, y, s, p, GRASS[0])
    for i in range(5):
        o += rect(x + i*p, y, p, p * rnd.choice([1, 2, 2]), rnd.choice(GRASS))
    return o


def header():
    r = random.Random(7)
    W, H, B = 1000, 340, 20
    b = "".join(rect(0, i*34, W, 34.5, c) for i, c in enumerate(
        ["#5b93e8", "#669bea", "#71a4ec", "#7dadee", "#89b6f0", "#96bff2", "#a4c9f4", "#b2d2f6", "#c0dcf8", "#c0dcf8"]))
    b += rect(880, 26, 64, 64, "#fff3a6") + rect(888, 34, 48, 48, "#fffbe0")
    for cls, y, shapes in [("c1", 30, [(60, 140), (420, 180), (760, 100)]), ("c2", 176, [(20, 110), (330, 90), (640, 150)])]:
        g = ""
        for off in (0, W):
            for x, w in shapes:
                g += rect(x+off, y, w, 20, "#fff") + rect(x+off+20, y-10, w-50, 10, "#fff") + rect(x+off+10, y+20, w-10, 8, "#dfeafa")
        b += f'<g class="{cls}" opacity=".85">{g}</g>'
    hts = [5,5,5,4,4,4,4,3,3,3,3,3,3,2,2,2,2,2,3,3,3,3,3,3,3,2,2,2,2,2,3,3,3,3,4,4,4,4,4,5,5,5,5,4,4,4,4,5,5,5]
    ground = lambda c: H - hts[c]*B
    def tree(c):
        g, x = ground(c), c*B
        o = "".join(tile(x, g-B*(i+1), B, ["#6b5130", "#5b4427", "#7a5e39"], r) for i in range(3))
        for row, a, z in [(3, -2, 3), (4, -2, 3), (5, -1, 2)]:
            for i in range(a, z):
                o += tile(x+i*B, g-B*row, B, ["#3f7a28", "#356a20", "#4b8c30"], r)
        return o
    b += tree(4) + tree(45)
    # creeper
    cx, g = 32*B + 4, ground(32)
    cr = ["#4fae45", "#62c257", "#3f9437"]
    body = tile(cx, g-76, 32, cr, r, 8) + tile(cx+6, g-44, 20, cr, r) + tile(cx+6, g-32, 20, cr, r)
    body += tile(cx+2, g-12, 12, ["#3f9437", "#357f2e"], r, 3) + tile(cx+18, g-12, 12, ["#3f9437", "#357f2e"], r, 3)
    body += f'<g class="eye">{rect(cx+4,g-66,8,8,"#101510")}{rect(cx+20,g-66,8,8,"#101510")}</g>'
    body += rect(cx+12, g-58, 8, 12, "#101510") + rect(cx+8, g-54, 4, 12, "#101510") + rect(cx+20, g-54, 4, 12, "#101510")
    b += body
    ores = ["#5decf5", "#e8433a", "#fcee4b", "#2fe07a"]
    for c, h in enumerate(hts):
        for lvl in range(h):
            x, y = c*B, H - (h-lvl)*B
            if lvl == 0: b += grass(x, y, B, r)
            elif lvl == 1: b += tile(x, y, B, DIRT, r)
            else:
                b += tile(x, y, B, STONE, r)
                if r.random() < .22:
                    o = r.choice(ores)
                    b += rect(x+4, y+4, 4, 4, o) + rect(x+12, y+8, 4, 4, o) + rect(x+4, y+12, 8, 4, o)
    for c in (9, 15, 22, 27, 37):
        x, g = c*B+8, ground(c)
        b += rect(x, g-12, 4, 12, "#3c7a26") + rect(x-4, g-16, 12, 8, r.choice(["#e23b32", "#ffd83d"])) + rect(x, g-14, 4, 4, "#fff3a6")
    # tas logo
    k, s = 12, "Arda Toptas"
    x, y = (W - width(s, k)) / 2, 42
    for d in range(10, 0, -2): b += text(s, x, y+d, k, "#2b2b2b" if d > 6 else "#4b4b4b")
    b += text(s, x, y, k, "#d2d2d2")
    for i, col in enumerate(cols(s)):
        for q in range(8):
            if col >> q & 1:
                if not (q and col >> (q-1) & 1): b += rect(x+i*k, y+q*k, k, 3, "#f7f7f7")
                if r.random() < .3: b += rect(x+i*k+r.choice([0, 4, 8]), y+q*k+r.choice([4, 8]), 4, 4, "#a9a9a9")
    css = (".c1{animation:d 90s linear infinite}.c2{animation:d 60s linear infinite}"
           "@keyframes d{to{transform:translateX(-1000px)}}.eye{animation:e 5s steps(1) infinite}@keyframes e{0%{opacity:1}94%{opacity:0}97%{opacity:1}}")
    save("header", W, H, b, "Arda Toptas", css)


def divider():
    r = random.Random(3)
    save("divider", 1000, 20, "".join(grass(i*20, 0, 20, r) for i in range(50)), "")


def sign(name, emoji, title, k, wood):
    r = random.Random(title)
    tw = width(title, k)
    ew = 13*k
    W, H = max(tw + ew + 14*k, 90*k), 17*k
    b = rect(0, 0, W, H, shade(wood, .42)) + rect(k, k, W-2*k, H-2*k, wood)
    b += rect(k, k, W-2*k, k, shade(wood, 1.22)) + rect(k, H-2*k, W-2*k, k, shade(wood, .7))
    for y in range(2, 15):
        if y in (6, 11): b += rect(k, y*k, W-2*k, k/2, shade(wood, .68))
        for _ in range(int(W/k/22)):
            w = r.randint(3, 9)*k
            b += rect(r.randrange(k, int(W-w-k)), y*k, w, k/2, shade(wood, r.choice([.86, 1.1])))
    for x in (3*k, W-4*k):
        for y in (3*k, H-4*k): b += rect(x, y, k, k, "#3a3a3a") + rect(x, y, k/2, k/2, "#bbbbbb")
    x = (W - tw - ew) / 2
    b += f'<text x="{x:g}" y="{12*k:g}" font-size="{8*k:g}" font-family="Segoe UI Emoji,Apple Color Emoji,Noto Color Emoji,sans-serif">{emoji}</text>'
    b += text(title, x+ew, 5*k, k, "#ffffff", "#2a1c0c")
    save(name, W, H, b, f"{emoji} {title}")


def panel(w, h):
    return (rect(0, 0, w, h, "#111") + rect(3, 3, w-6, h-6, "#555") + rect(3, 3, w-9, h-9, "#fff")
            + rect(9, 9, w-18, h-18, "#c6c6c6"))


def slot(x, y, w, h, f="#8b8b8b"):
    return rect(x, y, w, h, "#fff") + rect(x, y, w-3, h-3, "#373737") + rect(x+3, y+3, w-6, h-6, f)


def wrap(s, k, maxw):
    lines = [""]
    for word in s.split(" "):
        t = (lines[-1] + " " + word).strip()
        if lines[-1] and width(t, k) > maxw: lines.append(word)
        else: lines[-1] = t
    assert all(width(l, k) <= maxw for l in lines), s
    return lines


def lines_at(s, x, cy, k, maxw):
    ls = wrap(s, k, maxw)
    y = cy - (len(ls)*10 - 3)*k/2
    return "".join(text(l, x, y+i*10*k, k, "#ffffff", "#3a3a3a") for i, l in enumerate(ls))


def about():
    rows = [("🎓", "Computer Engineering Student"), ("💻", "Interested in Software Engineering & Application Development"),
            ("🐍", "Developing with Python"), ("📊", "Interested in Data Mining, Machine Learning & Data Analysis"),
            ("🌐", "Familiar with JavaScript & React"), ("🗄️", "Interested in SQL, MySQL & Database Systems"),
            ("🔬", "Working on machine learning based software engineering research"), ("🚀", "Always learning, building and improving")]
    W, R = 900, 74
    H = R*len(rows) + 34
    b = panel(W, H)
    for i, (e, t) in enumerate(rows):
        y = 20 + i*R
        b += slot(20, y, 66, 66) + slot(94, y, W-114, 66, "#6f6f6f")
        b += f'<text x="53" y="{y+46}" font-size="36" text-anchor="middle" font-family="Segoe UI Emoji,Apple Color Emoji,Noto Color Emoji,sans-serif">{e}</text>'
        b += lines_at(t, 114, y+33, 3, W-154)
    save("about", W, H, b, " ".join(e+" "+t for e, t in rows))


def cube(cx, cy, s, c, r):
    """Izometrik blok: ust, sol, sag yuzler 4x4 piksel dokulu."""
    o, n = "", 4
    u, v = s*.87/n, s*.5/n
    for (ax, ay), (bx, by), f in [((u, -v), (u, v), 1.2), ((u, v), (0, s/n), .9), ((u, -v), (0, s/n), .65)]:
        ox, oy = {1.2: (cx-s*.87, cy-s*.5), .9: (cx-s*.87, cy-s*.5), .65: (cx, cy)}[f]
        q = lambda i, j: f"{ox+i*ax+j*bx:.1f} {oy+i*ay+j*by:.1f}"
        o += f'<path d="M{q(0,0)}L{q(n,0)}L{q(n,n)}L{q(0,n)}z" fill="{shade(c,f)}"/>'
        for i in range(n):
            for j in range(n):
                if r.random() < .4:
                    o += f'<path d="M{q(i,j)}L{q(i+1,j)}L{q(i+1,j+1)}L{q(i,j+1)}z" fill="{shade(c, f*r.choice([.86,1.13]))}"/>'
    return o


def inventory(name, items, ncol, side):
    """side=True: blok solda, yazi sagda; False: yazi blogun altinda."""
    r = random.Random(name)
    W, ch = 900, 84 if side else 122
    cw = (W-36)/ncol
    nrow = -(-len(items)//ncol)
    H = nrow*ch + 36
    b = panel(W, H)
    for i, (t, c) in enumerate(items):
        x, y = 18 + i % ncol*cw, 18 + i//ncol*ch
        b += slot(x+2, y+2, cw-4, ch-4)
        if side:
            b += cube(x+42, y+ch/2, 25, c, r) + lines_at(t, x+78, y+ch/2, 3, cw-90)
        else:
            k = 2.5 if ncol > 4 else 3
            b += cube(x+cw/2, y+46, 29, c, r) + text(t, x+(cw-width(t, k))/2, y+90, k, "#ffffff", "#3a3a3a")
    save(name, W, H, b, " ".join(t for t, _ in items))


if __name__ == "__main__":
    header(); divider(); about()
    OAK, SPRUCE = "#a8824f", "#7a5a34"
    for n, e, t in [("hi", "👋", "Hi, I'm Arda"), ("snake", "🐍", "Contribution Snake"), ("stack", "🛠️", "Tech Stack"), ("graduation", "🎓", "Graduation Project")]:
        sign("sign-"+n, e, t, 5, OAK)
    for n, e, t in [("about", "🧠", "About Me"), ("languages", "💻", "Programming Languages"), ("web", "🌐", "Web Development"), ("databases", "🗄️", "Databases"),
                    ("data", "📊", "Data & Machine Learning"), ("network", "🌐", "Network & Infrastructure"), ("defect", "🔍", "File-Level Software Defect Prediction")]:
        sign("sign-"+n, e, t, 3, SPRUCE)
    sign("sign-datasets", "📂", "Datasets", 3, "#8a6a3c")
    inventory("inv-languages", [("Python", "#3f7cac"), ("C", "#6f8fc9"), ("C#", "#8a4fb0"), ("Java", "#d9772b"), ("JavaScript", "#e3c62f")], 5, False)
    inventory("inv-web", [("HTML", "#e0562f"), ("CSS", "#2f7fd0"), ("JavaScript", "#e3c62f"), ("React", "#4cc6e0")], 4, False)
    inventory("inv-databases", [("MySQL", "#2f7a96"), ("SQLite", "#4aa3d8"), ("SQL", "#c98a3a"), ("JSON", "#5c5c5c")], 4, False)
    inventory("inv-data", list(zip(["Data Preprocessing", "Exploratory Data Analysis", "Feature Selection", "Classification", "Clustering", "Predictive Modeling", "Anomaly Detection", "Association Rule Mining"],
              ["#5decf5", "#2fc46a", "#e2c033", "#d2453c", "#3f63c9", "#b0b0b0", "#8a4fb0", "#d9772b"])), 2, True)
    inventory("inv-network", list(zip(["Cisco Packet Tracer", "IPv4/IPv6", "Subnetting", "VLAN", "DHCP", "DNS", "Routing", "Switching", "LAN/WAN"],
              ["#3aa0c9", "#5d9c3b", "#866043", "#8a8a8a", "#d2453c", "#e2c033", "#5decf5", "#8a4fb0", "#2fc46a"])), 3, True)
