#!/usr/bin/env python3
"""Gera a ilustração conceitual da SCCP Box (assets/prototipo_sccp_box.svg).

Uso: python3 ferramentas/figuras/gerar_prototipo.py
A figura é conceitual: dimensões e componentes dependem de validação em bancada.
"""
import math
import random
from pathlib import Path

random.seed(7)
W, H = 1400, 960
out = []
a = out.append


def leaf(cx, cy, ang, size, color):
    """Folha composta de tomateiro: ráquis com folíolos alternados."""
    g = []
    dx, dy = math.cos(ang), math.sin(ang)
    ex, ey = cx + dx * size, cy + dy * size
    g.append(f'<path d="M{cx:.1f},{cy:.1f} L{ex:.1f},{ey:.1f}" stroke="#3d6b2a" stroke-width="1.6"/>')
    n = 3
    for i in range(n):
        t = (i + 1) / (n + 1)
        px, py = cx + dx * size * t, cy + dy * size * t
        for side in (-1, 1):
            la = ang + side * 0.9
            lx = px + math.cos(la) * size * 0.22
            ly = py + math.sin(la) * size * 0.22
            rot = math.degrees(la)
            g.append(f'<ellipse cx="{lx:.1f}" cy="{ly:.1f}" rx="{size*0.2:.1f}" ry="{size*0.1:.1f}" '
                     f'transform="rotate({rot:.1f} {lx:.1f} {ly:.1f})" fill="{color}"/>')
    rot = math.degrees(ang)
    g.append(f'<ellipse cx="{ex:.1f}" cy="{ey:.1f}" rx="{size*0.22:.1f}" ry="{size*0.11:.1f}" '
             f'transform="rotate({rot:.1f} {ex:.1f} {ey:.1f})" fill="{color}"/>')
    return "\n".join(g)


def tomato(x, y, r, ripe=True):
    c1, c2 = ("#e53935", "#b71c1c") if ripe else ("#8bc34a", "#558b2f")
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#{"tr" if ripe else "tg"})" stroke="{c2}" stroke-width="0.8"/>'
            f'<ellipse cx="{x - r*0.35:.1f}" cy="{y - r*0.4:.1f}" rx="{r*0.28:.1f}" ry="{r*0.18:.1f}" fill="#fff" opacity="0.55"/>'
            f'<path d="M{x-4},{y-r+1} L{x},{y-r-3} L{x+4},{y-r+1}" stroke="#2e7d32" stroke-width="2" fill="none"/>')


def flower(x, y):
    petals = "".join(
        f'<ellipse cx="{x + math.cos(k*1.2566)*4:.1f}" cy="{y + math.sin(k*1.2566)*4:.1f}" rx="3.6" ry="1.8" '
        f'transform="rotate({k*72} {x + math.cos(k*1.2566)*4:.1f} {y + math.sin(k*1.2566)*4:.1f})" fill="#fdd835"/>'
        for k in range(5))
    return petals + f'<circle cx="{x}" cy="{y}" r="1.8" fill="#f9a825"/>'


def badge(n, x, y):
    return (f'<circle cx="{x}" cy="{y}" r="13" fill="#0f172a" stroke="#fff" stroke-width="2"/>'
            f'<text x="{x}" y="{y + 4.5}" text-anchor="middle" font-size="13" font-weight="700" fill="#fff">{n}</text>')


a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
  'font-family="Lato, \'Noto Sans\', sans-serif">')
a('''<defs>
 <linearGradient id="mylar" x1="0" y1="0" x2="1" y2="1">
  <stop offset="0" stop-color="#eef1f4"/><stop offset="0.35" stop-color="#d5dbe1"/>
  <stop offset="0.55" stop-color="#f7f9fb"/><stop offset="1" stop-color="#c9d0d7"/></linearGradient>
 <linearGradient id="luz" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="#ffd1f1" stop-opacity="0.75"/><stop offset="0.6" stop-color="#ffe9f7" stop-opacity="0.25"/>
  <stop offset="1" stop-color="#ffffff" stop-opacity="0"/></linearGradient>
 <linearGradient id="lado" x1="0" y1="0" x2="1" y2="0">
  <stop offset="0" stop-color="#cfd6dd"/><stop offset="1" stop-color="#e9edf1"/></linearGradient>
 <linearGradient id="topo" x1="0" y1="1" x2="0" y2="0">
  <stop offset="0" stop-color="#f2f4f6"/><stop offset="1" stop-color="#dfe4e9"/></linearGradient>
 <linearGradient id="vaso" x1="0" y1="0" x2="1" y2="0">
  <stop offset="0" stop-color="#b85a2c"/><stop offset="0.5" stop-color="#d9773f"/><stop offset="1" stop-color="#a64f25"/></linearGradient>
 <linearGradient id="agua" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="#7cc4f0" stop-opacity="0.75"/><stop offset="1" stop-color="#2f86c8" stop-opacity="0.85"/></linearGradient>
 <linearGradient id="tanque" x1="0" y1="0" x2="1" y2="0">
  <stop offset="0" stop-color="#ffffff" stop-opacity="0.55"/><stop offset="0.5" stop-color="#ffffff" stop-opacity="0.15"/>
  <stop offset="1" stop-color="#ffffff" stop-opacity="0.5"/></linearGradient>
 <radialGradient id="tr" cx="0.4" cy="0.35" r="0.7"><stop offset="0" stop-color="#ff6f60"/><stop offset="1" stop-color="#c62828"/></radialGradient>
 <radialGradient id="tg" cx="0.4" cy="0.35" r="0.7"><stop offset="0" stop-color="#c5e1a5"/><stop offset="1" stop-color="#689f38"/></radialGradient>
 <linearGradient id="ctrl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#37474f"/><stop offset="1" stop-color="#1c262b"/></linearGradient>
 <marker id="seta" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="8" markerHeight="8" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#e57373"/></marker>
 <marker id="setaz" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="8" markerHeight="8" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#4fa3e0"/></marker>
 <marker id="setad" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#1f4e79"/></marker>
 <filter id="sombra" x="-10%" y="-10%" width="130%" height="130%"><feDropShadow dx="6" dy="10" stdDeviation="10" flood-color="#0f172a" flood-opacity="0.18"/></filter>
</defs>''')
a(f'<rect width="{W}" height="{H}" fill="#f7f8fa"/>')
a('<ellipse cx="420" cy="915" rx="360" ry="22" fill="#0f172a" opacity="0.10"/>')

# Gabinete: topo, lateral e frente
a('<g filter="url(#sombra)">')
a('<polygon points="140,120 620,120 700,80 220,80" fill="url(#topo)" stroke="#9aa5b1" stroke-width="1.5"/>')
a('<polygon points="620,120 700,80 700,860 620,900" fill="url(#lado)" stroke="#9aa5b1" stroke-width="1.5"/>')
a('<rect x="140" y="120" width="480" height="780" fill="#e8ecf0" stroke="#9aa5b1" stroke-width="1.5"/>')
a('</g>')
a('<rect x="165" y="145" width="430" height="730" fill="url(#mylar)" stroke="#aab4be"/>')
for i in range(6):  # reflexos do mylar
    x0 = 180 + i * 75
    a(f'<polygon points="{x0},145 {x0+22},145 {x0-80},700 {x0-102},700" fill="#ffffff" opacity="0.18"/>')

# Luz do painel
a('<polygon points="205,200 555,200 595,690 165,690" fill="url(#luz)"/>')

# Painel LED (quantum board) com dissipador
a('<rect x="215" y="150" width="330" height="10" fill="#9ea7b0"/>')
for i in range(22):
    a(f'<rect x="{218 + i*15}" y="146" width="6" height="6" fill="#b8c0c8"/>')
a('<rect x="205" y="160" width="350" height="40" rx="3" fill="#1e3a2a" stroke="#0d1f15"/>')
for r in range(3):
    for c in range(28):
        x = 216 + c * 12 + (6 if r % 2 else 0)
        if x > 548:
            continue
        a(f'<circle cx="{x}" cy="{169 + r*11}" r="3.1" fill="#fff8fb" stroke="#f8bbd9" stroke-width="0.8"/>')
a('<path d="M380,146 L380,128 L640,128" stroke="#263238" stroke-width="2.5" fill="none"/>')

# Exaustor na lateral (perspectiva)
a('<g transform="translate(660,205) skewY(-26.5)">')
a('<rect x="-30" y="-34" width="60" height="68" rx="6" fill="#263238"/>')
a('<circle cx="0" cy="0" r="27" fill="#37474f" stroke="#90a4ae" stroke-width="1.5"/>')
for k in range(5):
    ang = k * 72
    a(f'<path d="M0,0 C6,-8 14,-16 4,-25 C-2,-18 -4,-8 0,0 z" fill="#b0bec5" transform="rotate({ang})"/>')
a('<circle cx="0" cy="0" r="6" fill="#cfd8dc"/>')
a('</g>')
a('<path d="M700,168 C730,150 760,150 790,165" stroke="#e57373" stroke-width="3" fill="none" marker-end="url(#seta)"/>')
a('<path d="M700,205 C735,195 765,198 795,212" stroke="#e57373" stroke-width="3" fill="none" marker-end="url(#seta)"/>')
a('<text x="728" y="140" font-size="12.5" fill="#c62828" font-weight="700">ar quente</text>')

# Entrada de ar passiva (lateral inferior)
a('<g transform="translate(660,620) skewY(-26.5)">')
a('<rect x="-28" y="-26" width="56" height="52" rx="4" fill="#cfd8dc" stroke="#78909c"/>')
for k in range(6):
    a(f'<rect x="-22" y="{-20 + k*7}" width="44" height="3" fill="#78909c"/>')
a('</g>')
a('<path d="M800,640 C770,630 745,628 712,628" stroke="#4fa3e0" stroke-width="3" fill="none" marker-end="url(#setaz)"/>')
a('<text x="744" y="660" font-size="12.5" fill="#1f6fb2" font-weight="700">ar fresco</text>')

# Sensor DHT22 na parede de fundo
a('<path d="M532,420 L532,300 L596,300" stroke="#455a64" stroke-width="2" fill="none"/>')
a('<rect x="518" y="420" width="28" height="40" rx="3" fill="#fafafa" stroke="#90a4ae"/>')
for r in range(4):
    for c in range(3):
        a(f'<rect x="{523 + c*7}" y="{426 + r*7}" width="4" height="4" fill="#cfd8dc"/>')

# Prateleira inferior (separa reservatório)
a('<rect x="165" y="700" width="430" height="16" fill="#b0bac4"/>')
a('<rect x="165" y="700" width="430" height="3" fill="#dfe5ea"/>')

# Vaso e substrato
a('<polygon points="305,566 455,566 437,694 323,694" fill="url(#vaso)"/>')
a('<rect x="297" y="552" width="166" height="16" rx="3" fill="#c96a36" stroke="#9c4a20"/>')
a('<ellipse cx="380" cy="556" rx="78" ry="7" fill="#4e342e"/>')
for i in range(40):
    x = 310 + random.random() * 140
    y = 553 + random.random() * 6
    a(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="1.3" fill="#6d4c41"/>')

# Planta (Micro-Tom): caule, ramos, folhas, flores e frutos
a('<path d="M380,556 C378,520 384,470 380,400 C378,380 382,360 379,345" stroke="#4a7c2a" stroke-width="6" fill="none" stroke-linecap="round"/>')
ramos = [((380, 520), -2.6, 70), ((381, 505), -0.5, 72), ((380, 475), -2.9, 80), ((381, 455), -0.25, 82),
         ((380, 430), -2.4, 70), ((380, 410), -0.7, 70), ((379, 385), -2.0, 58), ((380, 370), -1.1, 56),
         ((379, 350), -1.6, 40)]
greens = ["#3f8f3a", "#2f7a32", "#56a845", "#4b9a40"]
for (x, y), ang, size in ramos:
    a(leaf(x, y, ang, size, random.choice(greens)))
for (x, y), ang, size in ramos[::2]:
    a(leaf(x + 2, y - 6, ang + 0.35, size * 0.75, random.choice(greens)))
# cachos de frutos
for (x, y, r, ripe) in [(318, 470, 11, True), (337, 482, 10, True), (322, 492, 9, False),
                        (446, 452, 11, True), (430, 463, 10, True), (452, 474, 9, True),
                        (345, 412, 9, False), (420, 398, 9, True)]:
    a(f'<path d="M{x},{y-r} L{x+6},{y-r-14}" stroke="#4a7c2a" stroke-width="1.5"/>')
    a(tomato(x, y, r, ripe))
for (x, y) in [(360, 360), (402, 352), (300, 432), (462, 418)]:
    a(flower(x, y))

# Sonda capacitiva (V2) no substrato
a('<g transform="rotate(8 430 540)">')
a('<rect x="424" y="500" width="16" height="62" rx="2" fill="#111827"/>')
a('<rect x="426" y="503" width="12" height="16" fill="#e5e7eb"/>')
a('<rect x="429" y="540" width="6" height="22" fill="#374151"/>')
a('</g>')
a('<path d="M433,500 C440,470 520,470 560,470 L596,470" stroke="#1f2937" stroke-width="2" fill="none"/>')
# DS18B20 (sonda de aço) no substrato
a('<rect x="330" y="528" width="8" height="34" rx="3" fill="#cfd8dc" stroke="#78909c"/>')
a('<path d="M334,528 C330,505 300,500 250,505 C220,508 200,520 190,540" stroke="#212121" stroke-width="2.4" fill="none"/>')
# LDR na prateleira
a('<rect x="505" y="680" width="34" height="20" rx="2" fill="#1565c0"/>')
a('<circle cx="522" cy="680" r="6" fill="#fff59d" stroke="#f9a825"/>')
a('<path d="M519,680 l3,-3 l3,3 M519,683 l3,-3 l3,3" stroke="#bf360c" stroke-width="0.8" fill="none"/>')

# Reservatório, bomba, boia e mangueira
a('<rect x="200" y="738" width="280" height="130" rx="8" fill="#e3f2fd" stroke="#64a8d8" stroke-width="1.6"/>')
a('<path d="M202,778 C240,772 270,784 310,778 C350,772 390,784 430,778 C450,775 465,777 478,778 L478,866 L202,866 z" fill="url(#agua)"/>')
a('<rect x="200" y="738" width="280" height="130" rx="8" fill="url(#tanque)"/>')
a('<rect x="232" y="818" width="44" height="40" rx="6" fill="#263238"/>')
a('<rect x="240" y="808" width="10" height="12" fill="#455a64"/>')
a('<path d="M245,808 L245,726 C245,660 300,610 352,566" stroke="#1e6fb8" stroke-width="6" fill="none" stroke-linecap="round" opacity="0.85"/>')
a('<path d="M245,808 L245,726 C245,660 300,610 352,566" stroke="#bfe3ff" stroke-width="2" fill="none" opacity="0.9"/>')
a('<circle cx="352" cy="566" r="4" fill="#1e6fb8"/>')
for k in range(3):
    a(f'<ellipse cx="{356 + k*4}" cy="{575 + k*9}" rx="2.2" ry="3.2" fill="#4fa3e0"/>')
a('<rect x="440" y="752" width="4" height="70" fill="#607d8b"/>')
a('<rect x="430" y="785" width="24" height="16" rx="7" fill="#fff176" stroke="#f9a825"/>')
a('<path d="M442,752 C442,725 520,735 596,735" stroke="#455a64" stroke-width="2" fill="none"/>')
a('<path d="M262,818 C262,800 300,795 330,800 C430,812 520,760 596,760" stroke="#c62828" stroke-width="2" fill="none"/>')

# Porta de acrílico aberta (dobradiça à esquerda)
a('<polygon points="140,122 62,172 62,858 140,898" fill="#cfe8fb" fill-opacity="0.35" stroke="#7fa7c6" stroke-width="2"/>')
a('<rect x="74" y="480" width="7" height="60" rx="3" fill="#78909c"/>')
a('<polygon points="70,190 88,180 88,300 70,312" fill="#ffffff" opacity="0.4"/>')

# Feixe de cabos até o controlador (lateral)
a('<path d="M596,300 L620,300 M596,470 L620,470 M596,735 L620,735 M596,760 L620,760" stroke="#455a64" stroke-width="2"/>')
a('<path d="M700,400 C712,402 722,406 733,412" stroke="#263238" stroke-width="7" fill="none" stroke-linecap="round"/>')
a('<path d="M640,128 L700,128 L700,98" stroke="#263238" stroke-width="2.5" fill="none"/>')

# Controlador ESP32 (montado na lateral, mostrado de frente)
a('<g transform="translate(0,-130)">')
a('<g filter="url(#sombra)"><rect x="730" y="430" width="220" height="250" rx="14" fill="url(#ctrl)" stroke="#11181c"/></g>')
a('<rect x="748" y="450" width="184" height="104" rx="6" fill="#000" stroke="#455a64"/>')
oled = ["SCCP · Zona 01      AUTO", "Solo   42 %   ok", "Ar  24,5 °C  65 %", "VPD  1,07 kPa", "Luz  80 %  16h/8h", "Bomba: absorção 12 min"]
for i, t in enumerate(oled):
    a(f'<text x="758" y="{468 + i*16}" font-family="DejaVu Sans Mono, monospace" font-size="11" fill="{"#7fe3ff" if i == 0 else "#e0f7fa"}">{t}</text>')
for i, (c, lbl) in enumerate([("#43a047", "OK"), ("#ffb300", "MAN"), ("#e53935", "ALM")]):
    a(f'<circle cx="{770 + i*40}" cy="580" r="7" fill="{c}" stroke="#0b0f12"/>')
    a(f'<text x="{770 + i*40}" y="602" text-anchor="middle" font-size="10" fill="#cfd8dc">{lbl}</text>')
a('<circle cx="905" cy="586" r="15" fill="#2e7d32" stroke="#a5d6a7" stroke-width="2"/>')
a('<text x="905" y="590" text-anchor="middle" font-size="9" font-weight="700" fill="#fff">ACK</text>')
a('<text x="840" y="636" text-anchor="middle" font-size="14" font-weight="700" fill="#eceff1">SCCP · Controlador</text>')
a('<text x="840" y="655" text-anchor="middle" font-size="11" fill="#b0bec5">ESP32 · Modbus TCP · Wi-Fi</text>')
for i in range(4):
    a(f'<circle cx="{760 + i*20}" cy="690" r="6" fill="#455a64" stroke="#1c262b"/>')
# Wi-Fi
a('<g transform="translate(930,420)" stroke="#4fc3f7" stroke-width="3" fill="none" stroke-linecap="round">'
  '<path d="M-14,-6 A20,20 0 0 1 14,-6"/><path d="M-8,0 A11,11 0 0 1 8,0"/></g>'
  '<circle cx="930" cy="424" r="3" fill="#4fc3f7"/>')
a('</g>')

# Numeração dos componentes
for n, x, y in [(1, 590, 180), (2, 640, 250), (3, 640, 575), (4, 515, 400), (5, 470, 360),
                (6, 465, 515), (7, 318, 520), (8, 552, 668), (9, 372, 600), (10, 300, 805),
                (11, 466, 795), (12, 950, 340), (13, 95, 420)]:
    a(badge(n, x, y))

# Coluna de legenda
a('<text x="990" y="78" font-size="26" font-weight="900" fill="#0f172a">SCCP Box</text>')
a('<text x="990" y="104" font-size="15" fill="#334155">Protótipo conceitual · 1 tomateiro Micro-Tom</text>')
a('<text x="990" y="124" font-size="13" fill="#64748b">Caixa 40 × 40 × 60 cm · controle local + supervisão industrial</text>')
itens = [
    ("Painel LED full spectrum", "relé 2 liga · PWM dimeriza (nascer/pôr do sol)"),
    ("Exaustor 12 V", "relé 1 · histerese de temperatura e UR"),
    ("Entrada de ar passiva", "tela/filtro contra insetos"),
    ("DHT22 — ar", "temperatura e UR → cálculo de VPD"),
    ("Tomateiro Micro-Tom", "cultivar anã, vaso de 3 L"),
    ("Sonda capacitiva", "umidade relativa do substrato (ADC)"),
    ("DS18B20", "temperatura do substrato (1-Wire)"),
    ("LDR", "confirma que a luz realmente acendeu"),
    ("Gotejador", "pulsos curtos + tempo de absorção"),
    ("Reservatório 5 L + minibomba", "9 V via MOSFET (PWM)"),
    ("Boia de nível mínimo", "falta de água bloqueia a bomba"),
    ("Controlador ESP32", "OLED, botão ACK, buzzer, Modbus TCP"),
    ("Porta de acrílico", "inspeção sem desligar o sistema"),
]
for i, (t, s) in enumerate(itens):
    y = 168 + i * 44
    a(badge(i + 1, 1003, y - 5))
    a(f'<text x="1026" y="{y - 6}" font-size="14.5" font-weight="700" fill="#0f172a">{t}</text>')
    a(f'<text x="1026" y="{y + 11}" font-size="12.5" fill="#475569">{s}</text>')

# Faixa de integração
y0 = 760
a(f'<rect x="985" y="{y0}" width="395" height="150" rx="12" fill="#ffffff" stroke="#cbd5e1"/>')
a(f'<text x="1000" y="{y0 + 24}" font-size="13.5" font-weight="700" fill="#1f4e79">Integração (foco da disciplina)</text>')
boxes = [(1000, y0 + 40, "Caixa SCCP"), (1140, y0 + 40, "SCADA-LTS"), (1270, y0 + 40, "OPC UA"),
         (1140, y0 + 96, "Gateway"), (1270, y0 + 96, "MQTT · IA")]
for x, y, t in boxes:
    a(f'<rect x="{x}" y="{y}" width="100" height="34" rx="7" fill="#eaf3fb" stroke="#4f86b8"/>')
    a(f'<text x="{x + 50}" y="{y + 22}" text-anchor="middle" font-size="12.5" font-weight="700" fill="#1f4e79">{t}</text>')
a(f'<path d="M1100,{y0+57} L1138,{y0+57}" stroke="#1f4e79" stroke-width="2" marker-end="url(#setad)"/>')
a(f'<path d="M1100,{y0+66} C1120,{y0+80} 1120,{y0+110} 1138,{y0+113}" stroke="#1f4e79" stroke-width="2" fill="none" marker-end="url(#setad)"/>')
a(f'<path d="M1240,{y0+113} L1268,{y0+113}" stroke="#1f4e79" stroke-width="2" marker-end="url(#setad)"/>')
a(f'<path d="M1240,{y0+104} C1252,{y0+90} 1258,{y0+76} 1268,{y0+62}" stroke="#1f4e79" stroke-width="2" fill="none" marker-end="url(#setad)"/>')
a(f'<text x="1103" y="{y0 + 50}" font-size="10" fill="#1f4e79">Modbus</text>')
a(f'<text x="1000" y="{y0 + 142}" font-size="11" fill="#64748b">Ilustração conceitual; componentes sujeitos a validação.</text>')
a('</svg>')

dest = Path(__file__).resolve().parents[2] / "assets" / "prototipo_sccp_box.svg"
dest.write_text("\n".join(out), encoding="utf-8")
print(dest)
