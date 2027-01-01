"""README'deki koyu temali animasyonlu SVG'leri uretir:  python assets/generate.py"""
import random
from html import escape
from pathlib import Path

OUT = Path(__file__).parent
BG, CARD, LINE, TEXT, ACC, WARN = "#0b1016", "#121b25", "#223241", "#e8eef2", "#56b6c2", "#f0a35e"
SANS = "'Segoe UI',-apple-system,BlinkMacSystemFont,'Helvetica Neue',Arial,sans-serif"
MONO = "ui-monospace,'Cascadia Code',Consolas,Menlo,monospace"
EMOJI = "'Segoe UI Emoji','Apple Color Emoji','Noto Color Emoji',sans-serif"

# Ortak animasyonlar
CSS = """
.trace{animation:trace 6s linear infinite}@keyframes trace{from{stroke-dashoffset:100}to{stroke-dashoffset:0}}
.ekg{animation:trace 4s linear infinite}
.scan{animation:scan 6s ease-out infinite}@keyframes scan{0%{opacity:0}4%{opacity:1}30%,100%{opacity:0}}
.flag{animation:flag 6s ease-out infinite}@keyframes flag{0%{opacity:.15}4%,70%{opacity:1}90%,100%{opacity:.15}}
"""


def rect(x, y, w, h, f, rx=0, extra=""):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{f}" {extra}/>'


def label(s, x, y, size, weight=600, fill=TEXT, anchor="start"):
    return f'<text x="{x:g}" y="{y:g}" font-family="{SANS}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{escape(s)}</text>'


def emoji(s, x, y, size, extra=""):
    return f'<text x="{x:g}" y="{y:g}" font-family="{EMOJI}" font-size="{size}" {extra}>{s}</text>'


def delay(t): return f'style="animation-delay:{t:.2f}s"'


def notch(x, y, w, h, c=10):
    """Sag ustu ve sol alti kesik cerceve."""
    return f"M{x:g} {y:g}H{x+w-c:g}L{x+w:g} {y+c:g}V{y+h:g}H{x+c:g}L{x:g} {y+h-c:g}z"


def frame(x, y, w, h):
    return f'<path d="{notch(x, y, w, h)}" fill="{CARD}" fill-opacity=".85" stroke="{LINE}"/>'


def card(x, y, w, h, d=0):
    """Kenarinda kehribar isik dolasan kart."""
    return frame(x, y, w, h) + f'<path d="{notch(x, y, w, h)}" class="trace" fill="none" stroke="{WARN}" stroke-width="2" stroke-linecap="round" pathLength="100" stroke-dasharray="14 86" {delay(d)}/>'


def lam(x, y, h, op=.06):
    """Arka plandaki silik lambda (asil cizim 320 birim yuksek)."""
    return f'<path transform="translate({x} {y}) scale({h/320:.3f})" d="M72 0H132L262 320H198L136 156L62 320H0L108 94L94 58H72z" fill="{WARN}" opacity="{op}"/>'


def ekg(xs, y, x0, x1, css_class="ekg"):
    """Nabiz cizgisi."""
    d = f"M{x0} {y}" + "".join(f"H{x}l8 -8l8 8h10l6 6l10 -34l10 44l7 -16h12l10 -10l10 10" for x in xs) + f"H{x1}"
    return (f'<path d="{d}" fill="none" stroke="{LINE}" stroke-width="2"/>'
            f'<path class="{css_class}" d="{d}" fill="none" stroke="{WARN}" stroke-width="2.5" stroke-linejoin="round" pathLength="100" stroke-dasharray="16 84"/>')


def cells(x, y, nc, nr, size, pitch, flags, r, step=.16, t0=0):
    """Soldan saga taranan modul izgarasi; flags = hatali olarak isaretlenenler."""
    o = ""
    for c in range(nc):
        base = lit = ""
        for q in range(nr):
            a = (x+c*pitch, y+q*pitch, size, size)
            if (c, q) in flags:
                o += rect(*a, WARN, 3, f'class="flag" {delay(t0+c*step-6)}')
            else:
                base += rect(*a, r.choice(["#16212c", "#1a2733", "#1f2e3b"]), 3)
                lit += rect(*a, ACC, 3, f'fill-opacity="{r.choice([.35,.6,.9])}"')
        o += base + f'<g class="scan" opacity="0" {delay(t0+c*step-6)}>{lit}</g>'
    return o


def save(name, w, h, body, alt, css="", bg=True):
    (OUT / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(alt, quote=True)}">'
        f'<style>{CSS}{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>'
        + (rect(0, 0, w, h, BG, 14) if bg else "") + body + "</svg>\n", encoding="utf-8")


def hero():
    r = random.Random(11)
    flags = {(3, 2), (5, 9), (8, 5), (10, 11), (12, 3), (14, 8), (7, 0)}
    b = brackets(1000, 360) + lam(330, 40, 280, .07) + ekg((150, 360), 302, 54, 560) + cells(612, 38, 16, 13, 16, 22, flags, r)
    b += f'<g class="beam">{rect(607, 26, 2, 308, ACC, 1)}</g>'
    b += f'<g class="name">{label("Arda Toptas", 54, 186, 78, 700, "#ffffff")}</g>'
    css = (".beam{animation:beam 6s linear infinite}@keyframes beam{0%{transform:none;opacity:1}42%{transform:translateX(352px);opacity:1}46%,100%{transform:translateX(352px);opacity:0}}"
           ".name{animation:name 1.2s cubic-bezier(.16,1,.3,1)}@keyframes name{from{opacity:0;transform:translateY(24px)}}"
           ".role{animation:role 16s linear infinite}@keyframes role{0%,24.9%{opacity:1}25%,100%{opacity:0}}"
           ".caret{animation:blink 1s steps(1) infinite}@keyframes blink{50%{opacity:0}}")
    roles = ["Computer Engineer", "Software Developer", "Data Mining & Machine Learning Enthusiast", "Building | Learning | Improving"]
    for i, s in enumerate(roles):
        n, w, t = len(s), len(s)*12.4, f'style="animation-delay:{i*4-16}s"'
        css += (f".k{i}{{transform-origin:{54+w:g}px 0;transform:scaleX(0);animation:k{i} 16s infinite}}"
                f"@keyframes k{i}{{0%{{transform:scaleX(1);animation-timing-function:steps({n})}}9%,100%{{transform:scaleX(0)}}}}"
                f".m{i}{{transform:translateX({w:g}px);animation:m{i} 16s infinite}}"
                f"@keyframes m{i}{{0%{{transform:none;animation-timing-function:steps({n})}}9%,100%{{transform:translateX({w:g}px)}}}}")
        b += (f'<g class="role" opacity="{int(i==0)}" {t}><text x="54" y="240" font-family="{MONO}" font-size="21" fill="{WARN}" textLength="{w:g}" lengthAdjust="spacingAndGlyphs">{escape(s)}</text>'
              f'<g class="k{i}" {t}>{rect(54, 216, w, 34, BG)}</g><g class="m{i}" {t}>{rect(57, 220, 3, 26, ACC, 0, "class=caret".replace("caret", chr(34)+"caret"+chr(34)))}</g></g>')
    save("hero", 1000, 360, b, "Arda Toptas — " + " · ".join(roles), css)


def heading(name, e, title, major):
    r = random.Random(title)
    H, s = (92, 38) if major else (64, 27)
    b = (lam(690, 8, H-16, .12) if major else "") + f'<path d="M12 {H-12}V12H24" fill="none" stroke="{WARN}" stroke-width="2" opacity=".7"/>' + emoji(e, 26, H/2+s*.36, s, 'class="emo"') + label(title, 26+s*1.65, H/2+s*.35, s, 700)
    nr, size, pitch = (3, 12, 17) if major else (2, 10, 15)
    nc = 9
    b += cells(974-nc*pitch, (H-nr*pitch)/2+2, nc, nr, size, pitch, {(r.randrange(nc), r.randrange(nr))}, r, .2)
    css = ".emo{animation:emo 4s ease-in-out infinite}@keyframes emo{50%{transform:translateY(-3px)}}"
    if major:
        b += rect(26, H-3, 948, 2, LINE) + f'<g class="run">{rect(26, H-3, 160, 2, WARN)}</g>'
        css += ".run{animation:run 5s ease-in-out infinite alternate}@keyframes run{to{transform:translateX(788px)}}"
    save(name, 1000, H, b, f"{e} {title}", css)


def brackets(w, h, m=12, n=26):
    """HUD tarzi kose isaretleri."""
    d = f"M{m} {m+n}V{m}H{m+n}M{w-m-n} {m}H{w-m}V{m+n}M{w-m} {h-m-n}V{h-m}H{w-m-n}M{m+n} {h-m}H{m}V{h-m-n}"
    return f'<path d="{d}" fill="none" stroke="{WARN}" stroke-width="2" opacity=".7"/>'


def about():
    """Koruyucu giysi ekranini cagristiran kehribar panel: sirayla yanan satirlar + nabiz cizgisi."""
    rows = [("🎓", "Computer Engineering Student"), ("💻", "Interested in Software Engineering & Application Development"),
            ("🐍", "Developing with Python"), ("📊", "Interested in Data Mining, Machine Learning & Data Analysis"),
            ("🌐", "Familiar with JavaScript & React"), ("🗄️", "Interested in SQL, MySQL & Database Systems"),
            ("🔬", "Working on machine learning based software engineering research"), ("🚀", "Always learning, building and improving")]
    P, T = 60, 30
    H = T + P*len(rows) + 84
    b = lam(644, 120, 320)
    b += brackets(1000, H)
    for i, (e, t) in enumerate(rows):
        y = T + i*P
        box = f"M44 {y+6}H84L92 {y+14}V{y+54}H52L44 {y+46}z"
        bar = f"M104 {y+6}H948L956 {y+14}V{y+54}H112L104 {y+46}z"
        b += f'<path d="{box}" fill="{CARD}" stroke="{LINE}"/><path d="{bar}" fill="{CARD}" fill-opacity=".55" stroke="{LINE}"/>'
        b += f'<g class="hl" opacity="0" {delay(i-8)}><path d="{box}" fill="{WARN}" fill-opacity=".16" stroke="{WARN}" stroke-width="2"/><path d="{bar}" fill="{WARN}" fill-opacity=".09" stroke="{WARN}"/></g>'
        b += f'<text x="68" y="{y+38}" font-size="23" text-anchor="middle" font-family="{EMOJI}">{e}</text>' + label(t, 126, y+38, 24, 500)
    b += ekg((114, 342, 570, 798), H-42, 44, 956)
    css = (".hl{animation:hl 8s ease-out infinite}@keyframes hl{0%,100%{opacity:0}3%,12%{opacity:1}26%{opacity:0}}")
    save("about-me", 1000, H, b, " ".join(f"{e} {t}" for e, t in rows), css)


def tiles(name, items):
    n = len(items)
    w = (1000-28-12*(n-1))/n
    b = ""
    for i, (t, c) in enumerate(items):
        x = 14+i*(w+12)
        b += card(x, 14, w, 92, -i*6/n) + label(t, x+w/2, 62, 27, 600, TEXT, "middle")
        b += rect(x+w/2-30, 80, 60, 4, LINE, 2) + f'<g class="bar" style="transform-origin:{x+w/2:g}px 0;animation-delay:{i*.35-4:.2f}s">{rect(x+w/2-30, 80, 60, 4, c, 2)}</g>'
    save(name, 1000, 120, b, " ".join(t for t, _ in items), ".bar{animation:bar 4s ease-in-out infinite}@keyframes bar{0%,100%{transform:scaleX(.2)}50%{transform:none}}")


def data():
    """Her yontem icin ne yaptigini gosteren kucuk bir animasyon (120x70 alan)."""
    r = random.Random(5)
    dot = lambda x, y, f=ACC, e="", q=4: f'<circle cx="{x:g}" cy="{y:g}" r="{q}" fill="{f}" {e}/>'
    pre = "".join(f'<g class="lvl" style="transform-origin:0 66px;--s:{s};animation-delay:{i*.08:.2f}s">{rect(6+i*19, 26, 11, 40, ACC, 2)}</g>' for i, s in enumerate([.4, 1.5, .7, 1.3, .3, 1.1]))
    eda = "".join(dot(8+i*9, 60-i*3.8+r.uniform(-9, 9), ACC, f'class="pop" {delay(i*.2-4)}') for i in range(12))
    sel = "".join(rect(6+i*19, 6, 11, 60, ACC if i in (1, 4) else "#3a5061", 2, "" if i in (1, 4) else 'class="drp"') for i in range(6))
    cla = "".join(dot(12+r.random()*36, 8+r.random()*42) for _ in range(7)) + "".join(dot(72+r.random()*36, 22+r.random()*42, WARN) for _ in range(7))
    cla += f'<path class="sep" d="M74 2L46 70" stroke="{TEXT}" stroke-width="2"/>'
    clu = ""
    for cx, cy, f in [(22, 20, ACC), (96, 22, WARN), (58, 54, "#9fb4c0")]:
        for _ in range(6):
            clu += dot(cx+r.uniform(-9, 9), cy+r.uniform(-9, 9), f, f'class="gat" style="--x:{(60-cx)*.7+r.uniform(-28,28):.0f}px;--y:{(35-cy)*.7+r.uniform(-16,16):.0f}px"')
    prd = f'<path d="M4 60L24 48L44 52L64 34" fill="none" stroke="#9fb4c0" stroke-width="3" stroke-linejoin="round"/><path class="drw" d="M64 34L84 28L116 8" fill="none" stroke="{ACC}" stroke-width="3" stroke-linejoin="round" pathLength="100" stroke-dasharray="100"/>'
    ano = "".join(dot(10+i*14, 46+r.uniform(-6, 6), "#9fb4c0") for i in range(8)) + dot(80, 14, WARN, "", 5) + f'<circle class="png" cx="80" cy="14" r="5" fill="none" stroke="{WARN}" stroke-width="2" style="transform-origin:80px 14px"/>'
    pts = [(14, 14), (14, 56), (60, 35), (106, 14), (106, 56)]
    ass = "".join(f'<path d="M{pts[a][0]} {pts[a][1]}L{pts[z][0]} {pts[z][1]}" stroke="#3a5061" stroke-width="2"/><path class="trace" d="M{pts[a][0]} {pts[a][1]}L{pts[z][0]} {pts[z][1]}" stroke="{WARN}" stroke-width="3" pathLength="100" stroke-dasharray="25 75" style="animation-duration:2s;animation-delay:{-k*.4}s"/>' for k, (a, z) in enumerate([(0, 2), (1, 2), (2, 3), (2, 4)]))
    ass += "".join(dot(x, y, ACC, "", 7) for x, y in pts)
    items = [("Data Preprocessing", pre), ("Exploratory Data Analysis", eda), ("Feature Selection", sel), ("Classification", cla),
             ("Clustering", clu), ("Predictive Modeling", prd), ("Anomaly Detection", ano), ("Association Rule Mining", ass)]
    b = ""
    for i, (t, g) in enumerate(items):
        x, y = 14 + i % 2*492, 14 + i//2*120
        b += card(x, y, 480, 108, -i*.75) + f'<g transform="translate({x+20} {y+19})">{g}</g>' + label(t, x+160, y+63, 25)
    css = (".lvl{animation:lvl 4s ease-in-out infinite}@keyframes lvl{0%,15%,100%{transform:scaleY(var(--s))}45%,75%{transform:none}}"
           ".pop{animation:pop 4s infinite}@keyframes pop{0%{opacity:0}8%,80%{opacity:1}100%{opacity:0}}"
           ".drp{animation:drp 4s ease-in-out infinite;opacity:.35}@keyframes drp{0%,20%,100%{opacity:1}50%,80%{opacity:.15}}"
           ".sep{transform-origin:60px 36px;animation:sep 4s ease-in-out infinite}@keyframes sep{0%,100%{transform:rotate(-38deg)}45%,75%{transform:none}}"
           ".gat{animation:gat 5s ease-in-out infinite}@keyframes gat{0%,10%,100%{transform:translate(var(--x),var(--y))}50%,80%{transform:none}}"
           ".drw{animation:drw 4s ease-in-out infinite}@keyframes drw{0%{stroke-dashoffset:100}50%,90%{stroke-dashoffset:0}100%{stroke-dashoffset:0;opacity:0}}"
           ".png{animation:png 2s ease-out infinite}@keyframes png{from{transform:none;opacity:1}to{transform:scale(3);opacity:0}}")
    save("data", 1000, 496, b, " · ".join(t for t, _ in items), css)


def network():
    names = ["Cisco Packet Tracer", "IPv4/IPv6", "Subnetting", "VLAN", "DHCP", "DNS", "Routing", "Switching", "LAN/WAN"]
    X, Y, w, h = [34, 365, 696], [30, 136, 242], 270, 64
    b, k = brackets(1000, 336) + lam(365, 8, 320, .07), 0
    def link(x1, y1, x2, y2):
        nonlocal b, k
        d, k = f"M{x1} {y1}L{x2} {y2}", k+1
        b += f'<path d="{d}" stroke="{LINE}" stroke-width="2"/><path class="trace" d="{d}" stroke="{WARN if k%3 else ACC}" stroke-width="4" stroke-linecap="round" pathLength="100" stroke-dasharray="16 84" style="animation-duration:{1.6+k%4*.4:.1f}s"/>'
    for j in range(3):
        for i in range(3):
            if i < 2: link(X[i]+w, Y[j]+h/2, X[i+1], Y[j]+h/2)
            if j < 2: link(X[i]+w/2, Y[j]+h, X[i]+w/2, Y[j+1])
    for i, t in enumerate(names):
        x, y = X[i % 3], Y[i//3]
        b += frame(x, y, w, h) + label(t, x+w/2, y+41, 25, 600, TEXT, "middle")
        b += f'<circle class="led" cx="{x+14}" cy="{y+14}" r="4" fill="{WARN}" {delay(-i*.37)}/>'
    save("network", 1000, 336, b, " ".join(names), ".led{animation:led 1.8s steps(1) infinite}@keyframes led{0%{opacity:1}55%{opacity:.2}70%{opacity:1}85%{opacity:.2}}")


def datasets():
    r = random.Random(21)
    b = brackets(1000, 320) + lam(30, 30, 260, .07)
    for i, t in enumerate(["CM1", "JM1", "KC1", "KC2"]):
        y = 52 + i*72
        d = f"M244 160C310 160 300 {y} 366 {y}"
        b += f'<path d="{d}" fill="none" stroke="{LINE}" stroke-width="2"/><path class="trace" d="{d}" fill="none" stroke="{WARN}" stroke-width="3" stroke-linecap="round" pathLength="100" stroke-dasharray="20 80" style="animation-duration:3s;animation-delay:{-i*.5}s"/>'
        b += frame(366, y-28, 600, 56) + label(t, 390, y+9, 26, 700)
        b += cells(490, y-17, 22, 2, 15, 21, {(r.randrange(22), r.randrange(2)) for _ in range(4)}, r, .12, i*.5)
    b += card(34, 122, 210, 76) + label("NASA MDP", 139, 170, 28, 700, TEXT, "middle")
    save("datasets", 1000, 320, b, "NASA MDP: CM1, JM1, KC1, KC2")


if __name__ == "__main__":
    hero(); about(); data(); network(); datasets()
    for n, e, t in [("hi", "👋", "Hi, I'm Arda"), ("about", "🧠", "About Me"), ("stack", "🛠️", "Tech Stack"), ("graduation", "🎓", "Graduation Project")]:
        heading("h-"+n, e, t, True)
    for n, e, t in [("languages", "💻", "Programming Languages"), ("web", "🌐", "Web Development"), ("databases", "🗄️", "Databases"), ("data", "📊", "Data & Machine Learning"),
                    ("network", "🌐", "Network & Infrastructure"), ("defect", "🔍", "File-Level Software Defect Prediction"), ("datasets", "📂", "Datasets")]:
        heading("h-"+n, e, t, False)
    tiles("languages", [("Python", "#4b8bbe"), ("C", "#7f9fd8"), ("C#", "#a06cc8"), ("Java", "#e07b39"), ("JavaScript", "#e8cf3e")])
    tiles("web", [("HTML", "#e5623a"), ("CSS", "#3b8fdc"), ("JavaScript", "#e8cf3e"), ("React", "#5fd0ea")])
    tiles("databases", [("MySQL", "#4a93ad"), ("SQLite", "#5bb0e0"), ("SQL", "#f0a35e"), ("JSON", "#9fb4c0")])
