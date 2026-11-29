"""전자책 그림(SVG) 생성기. 글자는 i18n/<lang>.json 의 "fig" 에서 가져옵니다."""
import json, math, os, unicodedata
from html import escape

HERE = os.path.dirname(os.path.abspath(__file__))

# 한탕 색
BLUE = '#1E6E9C'; DEEP = '#16597F'; TINT = '#EAF2F7'; RED = '#C13A2A'; GREEN = '#1F9D57'
INK = '#1B1A18'; MUTE = '#79746D'; LINE = '#E6E3DD'; STONE = '#F6F5F2'; WARM = '#E9833A'
SAND = '#F3ECE0'; PALE_RED = '#FBEAE7'

W = 720


# ---------- 글자 폭과 줄바꿈 ----------
def cw(ch):
    o = ord(ch)
    if unicodedata.combining(ch) or unicodedata.category(ch) == 'Mn':
        return 0
    if (0x1100 <= o <= 0x11FF or 0x2E80 <= o <= 0x9FFF or 0xAC00 <= o <= 0xD7AF
            or 0xF900 <= o <= 0xFAFF or 0xFF00 <= o <= 0xFF60 or 0x3000 <= o <= 0x303F):
        return 1.0
    if 0x0E00 <= o <= 0x0E7F:
        return 0.56
    if ch == ' ':
        return 0.28
    if ch in 'ilI.,:;|!\'’()[]':
        return 0.3
    if ch in 'mwMW':
        return 0.85
    if ch.isupper() or ch.isdigit():
        return 0.64
    if 0x0400 <= o <= 0x04FF:
        return 0.6
    return 0.54


def tw(s, size):
    return sum(cw(c) for c in s) * size


def _clusters(word):
    out = []
    for ch in word:
        if out and (unicodedata.combining(ch) or unicodedata.category(ch) == 'Mn'):
            out[-1] += ch
        else:
            out.append(ch)
    return out


def wrap(text, width, size):
    """width(단위) 안에 들어가도록 줄을 나눕니다. '\n' 은 강제 줄바꿈."""
    lines = []
    for part in str(text).split('\n'):
        words = part.split(' ')
        cur = ''
        for w in words:
            cand = (cur + ' ' + w) if cur else w
            if tw(cand, size) <= width:
                cur = cand
                continue
            if cur:
                lines.append(cur)
                cur = ''
            if tw(w, size) <= width:
                cur = w
            else:  # 한 단어가 너무 길면 글자 단위로
                for c in _clusters(w):
                    if tw(cur + c, size) > width and cur:
                        lines.append(cur); cur = c
                    else:
                        cur += c
        lines.append(cur)
    return lines


def T(x, y, s, size=14, w=400, fill=INK, anchor='start', extra=''):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{w}" fill="{fill}" '
            f'text-anchor="{anchor}" {extra}>{escape(str(s))}</text>')


def TW(x, y, s, width, size=14, w=400, fill=INK, anchor='start', lh=1.3, maxl=9):
    """줄바꿈 글. (svg, 높이) 를 돌려줍니다."""
    ls = wrap(s, width, size)[:maxl]
    out = ''.join(T(x, y + i * size * lh, l, size, w, fill, anchor) for i, l in enumerate(ls))
    return out, len(ls) * size * lh


def svg(h, body, font):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h:.0f}" width="{W}" height="{h:.0f}" '
            f'font-family="{escape(font)}">{body}</svg>')


def num(v, L, dec=0):
    s = f'{v:,.{dec}f}'
    if L.get('decimal_comma'):
        s = s.replace(',', ' ').replace('.', ',').replace(' ', '.' if L.get('thousands_dot') else ' ')
    return s


def people(v_thousand, L):
    """이용객 표기. ko/ja/zh 는 만 단위, 나머지는 백만 단위."""
    if L['unit_style'] == 'man':
        return num(round(v_thousand / 10), L) + L['u_man']
    return num(v_thousand / 1000, L, 1) + L['u_mil']


# ---------- 자료 ----------
TREND = [(1999, 43738), (2000, 44542), (2001, 44451), (2002, 50887), (2003, 52883), (2004, 49233),
         (2005, 52251), (2006, 50084), (2007, 53415), (2008, 53927), (2009, 54379), (2010, 56088),
         (2011, 57338), (2012, 59044), (2013, 60627), (2014, 62042), (2015, 63011), (2016, 59538),
         (2017, 61528), (2018, 60930), (2019, 63817), (2020, 42190), (2021, 34356), (2022, 41207),
         (2023, 47127), (2024, 59090), (2025, 60202)]
REGIONS = [('경북', 13538), ('부산', 10449), ('충남', 9092), ('경남', 6252), ('전북', 3418), ('강원', 3091),
           ('경기', 2952.5), ('대구', 2441), ('충북', 2105), ('대전', 1700), ('전남', 1381), ('울산', 1142),
           ('제주', 691), ('서울', 638), ('인천', 250), ('광주', 154), ('세종', 2)]
TOP10 = [('온양', '충남', 3516, 54.5), ('부곡', '경남', 3006, 78), ('석정', '전북', 2730, 25.4),
         ('동래', '부산', 1959, 70.3), ('덕산', '충남', 1943, 51.4), ('보문', '경북', 1843, 35.2),
         ('유성', '대전', 1600, 56), ('원동', '경북', 1582, 41.7), ('수안보', '충북', 1482, 53),
         ('해운대', '부산', 1291, 60)]
HOT10 = [('부곡', 78), ('동래', 70.3), ('마금산', 62.4), ('해운대', 60), ('유성', 56), ('온양', 54.5),
         ('척산', 53.3), ('수안보', 53), ('덕산', 51.4), ('설악', 50.9)]
SPOTS = [  # 번호, 이름 키, 경도, 위도
    (1, '온양', 127.003, 36.781), (2, '도고', 126.885, 36.764), (3, '수안보', 127.994, 36.846),
    (4, '덕산', 126.656, 36.694), (5, '유성', 127.346, 36.355), (6, '동래', 129.083, 35.221),
    (7, '해운대', 129.166, 35.162), (8, '부곡', 128.621, 35.440), (9, '마금산', 128.609, 35.355),
    (10, '척산', 128.544, 38.187), (11, '덕구', 129.283, 37.079), (12, '백암', 129.330, 36.716),
    (13, '산방산', 126.299, 33.249), (14, '석모도', 126.312, 37.686), (15, '보문', 129.283, 35.842)]


def tint_for_temp(t):
    # 25℃ 파랑 → 80℃ 빨강
    k = max(0, min(1, (t - 25) / 55))
    a = (30, 110, 156); b = (193, 58, 42)
    c = tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))
    return '#%02X%02X%02X' % c


# ---------- 그림들 ----------
def f_stats(L, font):
    F = L['stats']
    items = F['items']  # [big, label, note]
    cols, cw_, ch_ = 3, 228, 150
    body = ''
    for k, (big, lab, note) in enumerate(items):
        x = (k % cols) * (cw_ + 18); y = (k // cols) * (ch_ + 18)
        hot = k == 5
        body += f'<rect x="{x}" y="{y}" width="{cw_}" height="{ch_}" rx="14" fill="{PALE_RED if hot else TINT}"/>'
        # 김 아이콘
        cx = x + cw_ - 34; cy = y + 30
        for d in (-8, 0, 8):
            body += (f'<path d="M{cx+d} {cy+10} q-5 -6 0 -12 q5 -6 0 -12" fill="none" '
                     f'stroke="{RED if hot else BLUE}" stroke-width="2.2" stroke-linecap="round" opacity=".45"/>')
        size = 40 if tw(big, 40) < cw_ - 80 else (32 if tw(big, 32) < cw_ - 70 else 26)
        body += T(x + 20, y + 62, big, size, 800, RED if hot else BLUE)
        t1, h1 = TW(x + 20, y + 92, lab, cw_ - 36, 15, 700, INK, maxl=2)
        t2, _ = TW(x + 20, y + 96 + h1, note, cw_ - 36, 12, 400, MUTE, maxl=2)
        body += t1 + t2
    h = 2 * ch_ + 18
    return svg(h, body, font)


def f_trend(L, font):
    F = L['trend']
    x0, x1, y0, y1 = 64, 700, 40, 300
    vmax = 70000
    def X(yr): return x0 + (yr - 1999) / 26 * (x1 - x0)
    def Y(v): return y1 - v / vmax * (y1 - y0)
    body = ''
    for g in range(0, 70001, 10000):
        body += f'<line x1="{x0}" x2="{x1}" y1="{Y(g):.1f}" y2="{Y(g):.1f}" stroke="{LINE}"/>'
        body += T(x0 - 8, Y(g) + 4, people(g, L) if g else '0', 11, 400, MUTE, 'end')
    # 코로나 구간
    body += f'<rect x="{X(2019.5):.1f}" y="{y0}" width="{X(2022.5)-X(2019.5):.1f}" height="{y1-y0}" fill="{PALE_RED}" opacity=".7"/>'
    body += T((X(2019.5) + X(2022.5)) / 2, y1 - 10, F['covid'], 11.5, 700, RED, 'middle')
    pts = ' '.join(f'{X(y):.1f},{Y(v):.1f}' for y, v in TREND)
    area = f'{X(1999):.1f},{Y(0):.1f} ' + pts + f' {X(2025):.1f},{Y(0):.1f}'
    body += f'<polygon points="{area}" fill="{BLUE}" opacity=".10"/>'
    body += f'<polyline points="{pts}" fill="none" stroke="{BLUE}" stroke-width="3" stroke-linejoin="round"/>'
    for yr in (1999, 2005, 2010, 2015, 2020, 2025):
        body += T(X(yr), y1 + 20, yr, 11.5, 400, MUTE, 'middle')
    for yr, v in TREND:
        if yr in (1999, 2019, 2021, 2025):
            c = RED if yr == 2021 else BLUE
            body += f'<circle cx="{X(yr):.1f}" cy="{Y(v):.1f}" r="5.5" fill="#fff" stroke="{c}" stroke-width="3"/>'
            dy = 26 if yr == 2021 else -14
            anc = 'start' if yr == 1999 else ('end' if yr == 2025 else 'middle')
            body += T(X(yr) + (4 if yr == 1999 else 0), Y(v) + dy, f'{yr} {people(v, L)}', 12.5, 800, c, anc)
    body += T(x0, 18, F['title'], 13, 700, INK)
    return svg(330, body, font)


def hbars(rows, L, font, title, color=BLUE, valfmt=None, label_w=150, sub=None, colors=None):
    """rows: [(label, value)]"""
    n = len(rows)
    rh = 26
    top = 30
    vmax = max(v for _, v in rows)
    x0 = label_w + 10; x1 = W - 110
    body = T(0, 16, title, 13, 700, INK) if title else ''
    for i, (lab, v) in enumerate(rows):
        y = top + i * rh
        body += T(label_w, y + 17, lab, 13, 600, INK, 'end')
        if sub:
            pass
        wbar = max(2, (v / vmax) * (x1 - x0))
        col = colors[i] if colors else color
        body += f'<rect x="{x0}" y="{y+4}" width="{wbar:.1f}" height="{rh-9}" rx="4" fill="{col}"/>'
        body += T(x0 + wbar + 8, y + 17, valfmt(v) if valfmt else v, 12.5, 700, col)
    return svg(top + n * rh + 6, body, font)


def f_regions(L, font):
    rows = [(L['sido'][k], v) for k, v in REGIONS]
    cols = [DEEP if i < 4 else BLUE if i < 10 else '#8BB6CF' for i in range(len(rows))]
    return hbars(rows, L, font, L['regions']['title'], valfmt=lambda v: people(v, L), label_w=120, colors=cols)


def f_top10(L, font):
    rows = [(f"{L['onsen'][k]}  ·  {L['sido'][s]}", v) for k, s, v, t in TOP10]
    cols = [tint_for_temp(t) for k, s, v, t in TOP10]
    return hbars(rows, L, font, L['top10']['title'], valfmt=lambda v: people(v, L), label_w=210, colors=cols)


def f_hot10(L, font):
    rows = [(L['onsen'][k], t) for k, t in HOT10]
    cols = [tint_for_temp(t) for k, t in HOT10]
    return hbars(rows, L, font, L['hot10']['title'], valfmt=lambda v: num(v, L, 1 if v % 1 else 0) + '℃',
                 label_w=130, colors=cols)


def donut(cx, cy, r0, r1, parts):
    tot = sum(v for _, v, _ in parts)
    a = -math.pi / 2
    out = ''
    for lab, v, col in parts:
        b = a + v / tot * 2 * math.pi
        large = 1 if b - a > math.pi else 0
        p = (f'M{cx + r1*math.cos(a):.2f} {cy + r1*math.sin(a):.2f} '
             f'A{r1} {r1} 0 {large} 1 {cx + r1*math.cos(b):.2f} {cy + r1*math.sin(b):.2f} '
             f'L{cx + r0*math.cos(b):.2f} {cy + r0*math.sin(b):.2f} '
             f'A{r0} {r0} 0 {large} 0 {cx + r0*math.cos(a):.2f} {cy + r0*math.sin(a):.2f} Z')
        out += f'<path d="{p}" fill="{col}" stroke="#fff" stroke-width="3"/>'
        a = b
    return out


def legend_rows(x, y, rows, width):
    """rows: [(color, title, value, desc)]"""
    out = ''
    for col, title, val, desc in rows:
        out += f'<rect x="{x}" y="{y-12}" width="16" height="16" rx="4" fill="{col}"/>'
        out += T(x + 26, y + 1, title, 15, 700, INK)
        out += T(x + width, y + 1, val, 15, 800, col, 'end')
        t, hh = TW(x + 26, y + 22, desc, width - 30, 12, 400, MUTE, maxl=3)
        out += t
        y += 34 + hh
    return out, y


def f_facilities(L, font):
    F = L['facilities']
    parts = [(F['bath'], 204, BLUE), (F['both'], 170, DEEP), (F['lodge'], 149, '#7FB0CC'), (F['other'], 43, '#C9C3B8')]
    body = donut(150, 150, 74, 128, parts)
    body += T(150, 146, '566', 32, 800, INK, 'middle') + T(150, 170, F['center'], 12, 500, MUTE, 'middle')
    rows = [(c, l, f'{v} ({v/566*100:.0f}%)', d) for (l, v, c), d in zip(parts, F['desc'])]
    lg, hh = legend_rows(330, 54, rows, 380)
    return svg(max(300, hh), body + lg, font)


def f_types(L, font):
    F = L['types']
    parts = [(F['bicarb'], 146, BLUE), (F['chloride'], 64, '#3F9F8F'), (F['sulfate'], 22, WARM), (F['unknown'], 3, '#C9C3B8')]
    body = donut(150, 150, 74, 128, parts)
    body += T(150, 146, '235', 32, 800, INK, 'middle') + T(150, 170, F['center'], 12, 500, MUTE, 'middle')
    rows = [(c, l, str(v), d) for (l, v, c), d in zip(parts[:3], F['desc'])]
    lg, hh = legend_rows(330, 54, rows, 380)
    return svg(max(300, hh), body + lg, font)


def f_wells(L, font):
    F = L['wells']
    bins = [('25–30℃', 615), ('30–35℃', 189), ('35–40℃', 71), ('40–45℃', 65), ('45℃ +', 171)]
    cols = [tint_for_temp(t) for t in (27, 32, 37, 42, 60)]
    x0, base, bw, gap = 40, 300, 104, 30
    vmax = 650
    body = T(0, 16, F['title'], 13, 700, INK)
    for i, ((lab, v), c) in enumerate(zip(bins, cols)):
        x = x0 + i * (bw + gap)
        hgt = v / vmax * 230
        body += f'<rect x="{x}" y="{base-hgt:.1f}" width="{bw}" height="{hgt:.1f}" rx="6" fill="{c}"/>'
        body += T(x + bw / 2, base - hgt - 10, f'{v}', 18, 800, c, 'middle')
        body += T(x + bw / 2, base + 22, lab, 13, 700, INK, 'middle')
        t, _ = TW(x + bw / 2, base + 42, F['use'][i], bw + 20, 11.5, 400, MUTE, 'middle', maxl=3)
        body += t
    return svg(390, body, font)


def f_thermo(L, font):
    F = L['thermo']
    x0, x1 = 40, 690
    def X(t): return x0 + (t - 0) / 85 * (x1 - x0)
    y = 150
    body = ''
    # 눈금 막대
    body += '<defs><linearGradient id="tg" x1="0" x2="1"><stop offset="0" stop-color="#8BB6CF"/><stop offset=".45" stop-color="#F2C46B"/><stop offset="1" stop-color="#C13A2A"/></linearGradient></defs>'
    body += f'<rect x="{x0}" y="{y}" width="{x1-x0}" height="16" rx="8" fill="url(#tg)"/>'
    for t in range(0, 81, 10):
        body += f'<line x1="{X(t):.1f}" x2="{X(t):.1f}" y1="{y+18}" y2="{y+24}" stroke="{MUTE}"/>' + T(X(t), y + 38, f'{t}℃', 11, 400, MUTE, 'middle')
    # 위: 원수
    body += T(x0, 22, F['raw'], 14, 800, DEEP)
    marks = [(25, F['legal'], INK), (28.5, F['median'], BLUE), (54.5, F['onyang'], WARM), (70.3, F['dongnae'], RED), (78, F['bugok'], RED)]
    levels = [52, 92, 52, 92, 52]
    for (t, lab, c), ly in zip(marks, levels):
        body += f'<line x1="{X(t):.1f}" x2="{X(t):.1f}" y1="{ly+8}" y2="{y}" stroke="{c}" stroke-dasharray="3 3"/>'
        body += f'<circle cx="{X(t):.1f}" cy="{y+8}" r="6" fill="#fff" stroke="{c}" stroke-width="3"/>'
        anc = 'end' if t >= 75 else 'middle'
        tt, _ = TW(X(t) + (6 if anc == 'end' else 0), ly - 8, lab, 150, 12, 700, c, anc, maxl=2)
        body += tt
    # 아래: 탕
    by = y + 70
    body += T(x0, by + 4, F['bath'], 14, 800, DEEP)
    body += f'<rect x="{X(40)-38:.1f}" y="{by+20}" width="76" height="30" rx="6" fill="{WARM}" opacity=".9"/>'
    body += T(X(40), by + 40, '38–42℃', 12, 800, '#fff', 'middle')
    body += f'<rect x="{X(17.5)-38:.1f}" y="{by+20}" width="76" height="30" rx="6" fill="#8BB6CF"/>'
    body += T(X(17.5), by + 40, '15–20℃', 12, 800, '#fff', 'middle')
    body += T(X(17.5), by + 68, F['cold'], 12, 600, INK, 'middle')
    body += T(X(40), by + 68, F['hot'], 12, 600, INK, 'middle')
    body += f'<line x1="{X(36.5):.1f}" x2="{X(36.5):.1f}" y1="{y+16}" y2="{by+18}" stroke="{GREEN}" stroke-width="2"/>'
    body += T(X(36.5) - 6, by + 10, F['body'], 11.5, 700, GREEN, 'end')
    # 화살표: 데움 / 식힘
    ay = by + 100
    body += '<defs><marker id="ah" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="context-stroke"/></marker></defs>'
    body += f'<path d="M{X(28.5):.1f} {ay} L{X(37.5):.1f} {ay}" stroke="{BLUE}" stroke-width="3" marker-end="url(#ah)"/>'
    body += T(X(28.5), ay + 22, F['heat'], 12, 700, BLUE)
    body += f'<path d="M{X(78):.1f} {ay} L{X(43):.1f} {ay}" stroke="{RED}" stroke-width="3" marker-end="url(#ah)"/>'
    body += T(X(78), ay + 22, F['cool'], 12, 700, RED, 'end')
    return svg(ay + 34, body, font)


def f_label(L, font):
    F = L['label']
    body = ''
    # 안내판
    body += f'<rect x="0" y="0" width="300" height="250" rx="12" fill="{SAND}" stroke="#D8CBB3"/>'
    body += f'<rect x="0" y="0" width="300" height="44" rx="12" fill="{DEEP}"/><rect x="0" y="30" width="300" height="14" fill="{DEEP}"/>'
    body += T(150, 28, F['sign'], 15, 800, '#fff', 'middle')
    rows = [(F['r_temp'], '54.5℃'), ('pH', '8.4'), (F['r_type'], 'Na-HCO₃'), (F['r_depth'], '269 m')]
    for i, (k, v) in enumerate(rows):
        yy = 80 + i * 44
        body += T(20, yy, k, 13, 600, MUTE) + T(280, yy, v, 17 if i == 2 else 15, 800, RED if i == 2 else INK, 'end')
        body += f'<line x1="20" x2="280" y1="{yy+14}" y2="{yy+14}" stroke="#E2D6C0"/>'
    # 큰 표기 풀이
    bx = 340
    body += T(bx, 40, F['read'], 13, 700, MUTE)
    body += T(bx, 92, 'Na', 46, 800, BLUE) + T(bx + 66, 92, '–', 46, 800, MUTE) + T(bx + 100, 92, 'HCO₃', 46, 800, '#3F9F8F')
    t1, h1 = TW(bx, 124, F['cation'], 150, 12.5, 600, BLUE, maxl=3)
    t2, h2 = TW(bx + 175, 124, F['anion'], 200, 12.5, 600, '#3F9F8F', maxl=3)
    body += t1 + t2
    y2 = 124 + max(h1, h2) + 26
    body += f'<rect x="{bx}" y="{y2}" width="380" height="76" rx="10" fill="{TINT}"/>'
    body += T(bx + 16, y2 + 32, 'Ca(Na)-Cl(HCO₃)', 20, 800, INK)
    t3, h3 = TW(bx + 16, y2 + 56, F['paren'], 350, 12, 500, MUTE, maxl=2)
    body += t3
    return svg(max(260, y2 + 86), body, font)


def f_ph(L, font):
    F = L['ph']
    x0, x1 = 30, 690
    def X(p): return x0 + (p - 5.5) / 5 * (x1 - x0)
    y = 130
    body = '<defs><linearGradient id="pg" x1="0" x2="1"><stop offset="0" stop-color="#E9833A"/><stop offset=".3" stop-color="#7DBB6E"/><stop offset=".55" stop-color="#5FA7C9"/><stop offset="1" stop-color="#2C4F9E"/></linearGradient></defs>'
    body += f'<rect x="{x0}" y="{y}" width="{x1-x0}" height="22" rx="11" fill="url(#pg)"/>'
    for p in (6, 7, 8, 9, 10):
        body += T(X(p), y + 42, str(p), 12, 700, MUTE, 'middle')
    body += T(X(7), y + 60, F['neutral'], 11.5, 600, MUTE, 'middle')
    body += T(X(5.6), y + 60, F['acid'], 11.5, 700, WARM)
    body += T(X(10.4), y + 60, F['alk'], 11.5, 700, '#2C4F9E', 'end')
    # 8.5 이상 띠
    body += f'<rect x="{X(8.5):.1f}" y="{y-6}" width="{X(10.5)-X(8.5):.1f}" height="34" rx="8" fill="none" stroke="#2C4F9E" stroke-width="2" stroke-dasharray="5 4"/>'
    body += T(X(9.5), y + 82, F['silky'], 12, 800, '#2C4F9E', 'middle')
    pts = [(6.05, 'hogeun'), (6.22, 'jungwon'), (7.8, 'dongnae'), (8.3, 'suanbo'), (8.6, 'bugok'), (9.12, 'sanbang'), (9.67, 'terme'), (9.96, 'yeonsu')]
    for i, (p, k) in enumerate(pts):
        up = i % 2 == 0
        ly = y - 18 - (0 if up else 44)
        body += f'<line x1="{X(p):.1f}" x2="{X(p):.1f}" y1="{ly+6}" y2="{y}" stroke="{INK}" stroke-width="1" opacity=".5"/>'
        body += f'<circle cx="{X(p):.1f}" cy="{y+11}" r="5" fill="#fff" stroke="{INK}" stroke-width="2"/>'
        body += T(X(p), ly - 14, L['onsen'][k], 12, 700, INK, 'middle') + T(X(p), ly, num(p, L, 2), 11, 600, MUTE, 'middle')
    return svg(y + 100, body, font)


def icon_person(x, y, s=1, col=BLUE):
    return (f'<g transform="translate({x},{y}) scale({s})" fill="{col}">'
            f'<circle cx="0" cy="-30" r="9"/><path d="M-14 -16 h28 q4 0 4 4 v26 h-8 v26 h-20 v-26 h-8 v-26 q0 -4 4 -4z"/></g>')


def icon_tub(x, y, col=BLUE):
    s = f'<g transform="translate({x},{y})">'
    s += f'<path d="M-46 0 h92 v8 q0 22 -22 22 h-48 q-22 0 -22 -22z" fill="{col}"/>'
    s += f'<path d="M-40 -2 q10 -8 20 0 t20 0 t20 0 t20 0" stroke="#fff" stroke-width="3" fill="none"/>'
    for d in (-16, 0, 16):
        s += f'<path d="M{d} -14 q-6 -8 0 -16 q6 -8 0 -16" stroke="{col}" stroke-width="3" fill="none" stroke-linecap="round" opacity=".6"/>'
    return s + '</g>'


def f_swim(L, font):
    F = L['swim']
    body = ''
    cards = [(F['a_title'], F['a_sub'], F['a_rule'], F['a_note'], BLUE, 'nude'),
             (F['b_title'], F['b_sub'], F['b_rule'], F['b_note'], '#3F9F8F', 'suit')]
    for i, (t1, sub, rule, note, col, kind) in enumerate(cards):
        x = i * 370
        body += f'<rect x="{x}" y="0" width="350" height="250" rx="16" fill="{TINT if i==0 else "#E6F3F0"}"/>'
        body += T(x + 24, 38, t1, 18, 800, INK)
        tt, hh = TW(x + 24, 62, sub, 300, 12.5, 500, MUTE, maxl=2)
        body += tt
        body += icon_tub(x + 90, 170, col)
        if kind == 'suit':
            body += f'<rect x="{x+75}" y="140" width="30" height="12" rx="3" fill="{WARM}"/>'
        body += f'<rect x="{x+170}" y="120" width="160" height="50" rx="25" fill="{col}"/>'
        body += T(x + 250, 152, rule, 18, 800, '#fff', 'middle')
        tn, _ = TW(x + 170, 196, note, 165, 12, 500, INK, maxl=3)
        body += tn
    # 아래: 가족탕
    body += f'<rect x="0" y="270" width="{W}" height="64" rx="14" fill="{SAND}"/>'
    body += T(24, 300, F['c_title'], 16, 800, DEEP)
    tt, _ = TW(24, 322, F['c_note'], 660, 12.5, 500, INK, maxl=1)
    body += tt
    return svg(336, body, font)


def step_icon(k, cx, cy, col):
    g = f'<g transform="translate({cx},{cy})" stroke="{col}" stroke-width="3.2" fill="none" stroke-linecap="round" stroke-linejoin="round">'
    p = {
        0: '<path d="M-22 6 h22 q6 0 10 -6 l4 -10 h6 v22 h-42z"/><path d="M-22 14 h42"/>',  # 신발
        1: '<rect x="-18" y="-14" width="36" height="26" rx="4"/><circle cx="0" cy="-1" r="5"/><path d="M0 4 v6"/>',  # 열쇠함
        2: '<path d="M-20 -14 l10 -6 h20 l10 6 l-6 10 h-4 v22 h-20 v-22 h-4z"/>',  # 옷
        3: '<path d="M-8 -20 h16 v6 h-16z"/><path d="M-12 -6 v4 M-4 -6 v8 M4 -6 v6 M12 -6 v4 M-8 6 v4 M0 8 v6 M8 6 v4"/>',  # 샤워
        4: '<path d="M-24 2 h48 v4 q0 12 -12 12 h-24 q-12 0 -12 -12z"/><path d="M-8 -6 q-4 -6 0 -12 M4 -6 q-4 -6 0 -12"/>',  # 탕
        5: '<path d="M-14 -12 a18 18 0 1 1 -4 18"/><path d="M-22 -2 l4 8 l8 -4"/>',  # 반복
        6: '<rect x="-14" y="-18" width="28" height="34" rx="8"/><path d="M-8 -8 h16 M-8 0 h16 M-8 8 h16"/>',  # 때수건
        7: '<path d="M-20 -14 h40 v30 h-40z"/><path d="M-20 -6 h40"/><path d="M-12 4 h10"/>',  # 수건
    }[k]
    return g + p + '</g>'


def f_steps(L, font):
    F = L['steps']
    body = ''
    cw_, ch_ = 168, 150
    for k, lab in enumerate(F):
        x = (k % 4) * (cw_ + 16); y = (k // 4) * (ch_ + 16)
        col = RED if k == 3 else BLUE
        body += f'<rect x="{x}" y="{y}" width="{cw_}" height="{ch_}" rx="14" fill="{PALE_RED if k==3 else TINT}"/>'
        body += f'<circle cx="{x+24}" cy="{y+24}" r="14" fill="{col}"/>' + T(x + 24, y + 29, k + 1, 14, 800, '#fff', 'middle')
        body += step_icon(k, x + cw_ / 2, y + 62, col)
        tt, _ = TW(x + cw_ / 2, y + 108, lab, cw_ - 20, 13, 700, INK, 'middle', maxl=3)
        body += tt
        if k % 4 != 3:
            body += f'<path d="M{x+cw_+3} {y+ch_/2-6} l8 6 l-8 6" stroke="{MUTE}" stroke-width="2" fill="none"/>'
    return svg(2 * ch_ + 16, body, font)


def f_etiquette(L, font):
    F = L['etiquette']
    body = ''
    for i, (head, items, col, mark) in enumerate([(F['do_t'], F['do'], GREEN, 'o'), (F['dont_t'], F['dont'], RED, 'x')]):
        x = i * 370
        body += f'<rect x="{x}" y="0" width="350" height="{60 + len(items)*58}" rx="16" fill="{"#E8F5EE" if i==0 else PALE_RED}"/>'
        body += f'<circle cx="{x+34}" cy="32" r="16" fill="{col}"/>'
        if mark == 'o':
            body += f'<circle cx="{x+34}" cy="32" r="7" fill="none" stroke="#fff" stroke-width="3"/>'
        else:
            body += f'<path d="M{x+28} 26 l12 12 M{x+40} 26 l-12 12" stroke="#fff" stroke-width="3"/>'
        body += T(x + 60, 38, head, 17, 800, col)
        for j, it in enumerate(items):
            yy = 76 + j * 58
            body += f'<line x1="{x+20}" x2="{x+330}" y1="{yy-14}" y2="{yy-14}" stroke="#fff" stroke-width="2"/>'
            tt, _ = TW(x + 24, yy + 8, it, 300, 13.5, 600, INK, maxl=2)
            body += tt
    n = max(len(F['do']), len(F['dont']))
    return svg(60 + n * 58 + 4, body, font)


def f_timeline(L, font):
    F = L['timeline']
    ev = F['events']  # [year, text, era]
    eras = {'old': ('#8E7CC3', F['eras']['old']), 'joseon': (DEEP, F['eras']['joseon']),
            'modern': (WARM, F['eras']['modern']), 'now': (GREEN, F['eras']['now'])}
    body = ''
    y = 10
    rows = []
    for yr, txt, era in ev:
        ls = wrap(txt, 520, 13.5)[:3]
        h = max(40, 14 + len(ls) * 18)
        rows.append((yr, ls, era, y, h)); y += h
    lx = 150
    body += f'<line x1="{lx}" x2="{lx}" y1="10" y2="{y}" stroke="{LINE}" stroke-width="4"/>'
    # 시대 띠
    cur = None; start = 0
    def band(era, y0, y1):
        col, name = eras[era]
        return (f'<rect x="0" y="{y0+2}" width="10" height="{y1-y0-4}" rx="5" fill="{col}"/>'
                + T(18, (y0 + y1) / 2 + 4, name, 11.5, 800, col))
    seg = []
    for r in rows:
        if r[2] != cur:
            if cur: seg.append((cur, start, r[3]))
            cur, start = r[2], r[3]
    seg.append((cur, start, y))
    for era, a, b in seg:
        body += band(era, a, b)
    for yr, ls, era, yy, h in rows:
        col = eras[era][0]
        body += f'<circle cx="{lx}" cy="{yy+14}" r="7" fill="#fff" stroke="{col}" stroke-width="3.5"/>'
        body += T(lx - 16, yy + 19, yr, 15, 800, col, 'end')
        for k, l in enumerate(ls):
            body += T(lx + 22, yy + 19 + k * 18, l, 13.5, 600 if k == 0 else 400, INK)
    return svg(y + 10, body, font)


def f_geology(L, font):
    F = L['geology']
    h = 430
    body = '<defs><linearGradient id="gd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#EFE6D6"/><stop offset=".55" stop-color="#E5C9A8"/><stop offset="1" stop-color="#D98A6A"/></linearGradient>'
    body += '<marker id="ar" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0L10 5L0 10z" fill="context-stroke"/></marker></defs>'
    body += f'<rect x="0" y="0" width="{W}" height="90" fill="#F4F9FC"/>'
    # 땅
    ground = 'M0 110 L90 70 L160 96 L230 60 L300 100 L420 104 L720 104 L720 430 L0 430Z'
    body += f'<path d="{ground}" fill="url(#gd)"/>'
    # 구름과 비
    body += f'<g fill="#C9DCE8"><circle cx="120" cy="30" r="16"/><circle cx="140" cy="24" r="20"/><circle cx="162" cy="32" r="14"/><rect x="104" y="30" width="72" height="16" rx="8"/></g>'
    for i in range(6):
        body += f'<line x1="{108+i*12}" y1="52" x2="{102+i*12}" y2="66" stroke="{BLUE}" stroke-width="2" opacity=".6"/>'
    body += T(190, 34, F['rain'], 13, 700, DEEP)
    # 틈(단층)
    body += f'<path d="M150 100 L180 190 L170 260 L230 340 L260 400" stroke="#9C7A5B" stroke-width="3" fill="none" stroke-dasharray="7 5"/>'
    body += f'<path d="M560 104 L540 190 L575 270 L520 340 L500 400" stroke="#9C7A5B" stroke-width="4" fill="none"/>'
    # 물 흐름
    body += f'<path d="M140 100 C170 170 160 250 240 340 C300 390 420 395 500 380" stroke="{BLUE}" stroke-width="4" fill="none" marker-end="url(#ar)" opacity=".85"/>'
    body += f'<path d="M505 372 C530 320 545 260 548 190 C550 150 548 125 548 112" stroke="{RED}" stroke-width="5" fill="none" marker-end="url(#ar)"/>'
    # 열
    for i in range(7):
        body += f'<path d="M{90+i*90} 425 q-6 -8 0 -16 q6 -8 0 -16" stroke="{RED}" stroke-width="2.5" fill="none" opacity=".55"/>'
    body += T(360, 418, F['heat'], 13, 800, '#7A2015', 'middle')
    # 깊이 눈금
    for d, yy in (('0', 104), ('500 m', 200), ('1 km', 296), ('1.5 km', 392)):
        body += f'<line x1="0" x2="12" y1="{yy}" y2="{yy}" stroke="{INK}" opacity=".5"/>' + T(16, yy + 4, d, 11, 600, INK)
    # 온천공과 건물
    body += f'<rect x="545" y="70" width="6" height="40" fill="{INK}"/>'
    body += f'<path d="M600 104 v-40 h80 v40z" fill="#fff" stroke="{DEEP}" stroke-width="2"/><path d="M592 66 l48 -24 l48 24z" fill="{DEEP}"/>'
    body += f'<text x="640" y="92" font-size="16" text-anchor="middle" fill="{RED}">♨</text>'
    for d in (-12, 0, 12):
        body += f'<path d="M{640+d} 38 q-5 -6 0 -12 q5 -6 0 -12" stroke="{MUTE}" stroke-width="2" fill="none" opacity=".6"/>'
    # 설명 글
    labels = [(F['seep'], 190, 170, 200, BLUE), (F['granite'], 250, 250, 210, '#6B4F36'),
              (F['rise'], 590, 196, 125, RED), (F['well'], 400, 64, 135, INK), (F['spring'], 600, 128, 120, DEEP)]
    for txt, x, y, wd, col in labels:
        tt, hh = TW(x, y, txt, wd, 12.5, 700, col, maxl=3)
        body += tt
    t, _ = TW(300, 140, F['gradient'], 230, 12, 600, '#6B4F36', maxl=3)
    body += t
    return svg(h, body, font)


def f_map(L, font):
    data = json.load(open(os.path.join(HERE, 'data', 'korea.json')))
    lon0, lon1, lat0, lat1 = 124.6, 130.4, 32.95, 38.75
    kx = math.cos(math.radians(35.8))
    sc = 600 / ((lon1 - lon0) * kx)
    hh = (lat1 - lat0) * sc
    ox = 30
    def P(lo, la): return (ox + (lo - lon0) * kx * sc, (lat1 - la) * sc)
    def path(rings):
        d = ''
        for r in rings:
            d += 'M' + ' L'.join(f'{P(x,y)[0]:.1f} {P(x,y)[1]:.1f}' for x, y in r) + 'Z'
        return d
    body = f'<defs><clipPath id="mc"><rect x="0" y="0" width="{W}" height="{hh:.0f}"/></clipPath></defs>'
    body += f'<rect x="0" y="0" width="{W}" height="{hh:.0f}" fill="#F4F9FC"/>'
    body += f'<g clip-path="url(#mc)">'
    for cid in ('408', '392'):
        body += f'<path d="{path(data[cid])}" fill="#EDEBE6" stroke="#DAD5CC" stroke-width="1"/>'
    body += f'<path d="{path(data["410"])}" fill="#FFFFFF" stroke="{BLUE}" stroke-width="1.6" stroke-linejoin="round"/>'
    body += '</g>'
    # 권역
    for lo, la, r, key in ((127.1, 36.65, 80, 'chung'), (128.9, 35.3, 68, 'se'), (129.0, 37.3, 92, 'east'), (126.45, 33.3, 40, 'jeju')):
        x, y = P(lo, la)
        body += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{BLUE}" opacity=".06"/>'
    # 도시
    coff = {'seoul': (8, -6, 'start'), 'busan': (-8, 16, 'end'), 'daejeon': (8, -8, 'start'), 'daegu': (8, -6, 'start'), 'jeju': (8, -6, 'start')}
    for key, lo, la in (('seoul', 126.98, 37.57), ('busan', 129.04, 35.12), ('daejeon', 127.38, 36.33), ('daegu', 128.6, 35.87), ('jeju', 126.53, 33.5)):
        x, y = P(lo, la)
        dx, dy, an = coff[key]
        body += f'<rect x="{x-4:.1f}" y="{y-4:.1f}" width="8" height="8" fill="{INK}"/>'
        body += T(x + dx, y + dy, L['city'][key], 12, 700, MUTE, an)
    # 온천 번호: (배지 이동 dx, dy, 글자 위치)
    lay = {1: (16, -16, 'r'), 2: (-16, 12, 'l'), 3: (0, 0, 'r'), 4: (0, 0, 'l'), 5: (0, 0, 'b'), 6: (14, -26, 'r'),
           7: (26, 10, 'r'), 8: (-6, -26, 'l'), 9: (-28, 8, 'l'), 10: (0, 0, 'r'), 11: (0, 0, 'r'), 12: (0, 0, 'r'),
           13: (0, 0, 'b'), 14: (0, 0, 'l'), 15: (0, 0, 'r')}
    names = L['spots_short']
    for n, key, lo, la in SPOTS:
        x, y = P(lo, la)
        dx, dy, side = lay[n]
        bx, by = x + dx, y + dy
        if dx or dy:
            body += f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{bx:.1f}" y2="{by:.1f}" stroke="{RED}" stroke-width="1.5"/>'
            body += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3" fill="{RED}"/>'
        body += f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="10" fill="{RED}" stroke="#fff" stroke-width="2"/>'
        body += T(bx, by + 4, n, 11, 800, '#fff', 'middle')
        tx, ty, an = {'r': (bx + 14, by + 4, 'start'), 'l': (bx - 14, by + 4, 'end'), 'b': (bx, by + 25, 'middle')}[side]
        body += T(tx, ty, names[str(n)], 12.5, 800, INK, an, extra='paint-order="stroke" stroke="#fff" stroke-width="3"')
    # 범례
    lx = 480; ly = hh - 150
    body += f'<rect x="{lx}" y="{ly}" width="220" height="132" rx="10" fill="#fff" stroke="{LINE}"/>'
    body += T(lx + 14, ly + 24, L['map']['legend'], 13, 800, INK)
    for i, k in enumerate(('chung', 'se', 'east', 'jeju')):
        body += f'<circle cx="{lx+22}" cy="{ly+46+i*22}" r="6" fill="{BLUE}" opacity=".25"/>' + T(lx + 36, ly + 50 + i * 22, L['map'][k], 12, 600, INK)
    return svg(hh, body, font)


def f_chooser(L, font):
    F = L['chooser']
    body = ''
    cw_, ch_ = 228, 124
    cols = [BLUE, '#3F9F8F', RED, GREEN, WARM, DEEP]
    for k, (q, a) in enumerate(F):
        x = (k % 3) * (cw_ + 18); y = (k // 3) * (ch_ + 16)
        c = cols[k]
        body += f'<rect x="{x}" y="{y}" width="{cw_}" height="{ch_}" rx="14" fill="#fff" stroke="{c}" stroke-width="2"/>'
        body += f'<rect x="{x}" y="{y}" width="{cw_}" height="8" rx="4" fill="{c}"/>'
        tq, hq = TW(x + 18, y + 38, q, cw_ - 32, 14.5, 800, INK, maxl=3)
        body += tq
        body += T(x + 18, y + 48 + hq, '→', 15, 800, c)
        ta, _ = TW(x + 40, y + 48 + hq, a, cw_ - 56, 13, 600, c, maxl=3)
        body += ta
    return svg(2 * ch_ + 16, body, font)


def f_transit(L, font):
    F = L['transit']
    C = L['city']; O = L['onsen']
    rows = [(C['seoul'], O['온양'], F['e_onyang'], 'rail'), (C['seoul'], O['덕산'], F['e_deoksan'], 'bus'),
            (C['pangyo'], O['수안보'], F['e_suanbo'], 'rail'), (C['daejeon'], O['유성'], F['e_yuseong'], 'rail'),
            (C['busan'], O['동래'] + ' · ' + O['해운대'], F['e_busan'], 'rail'), (C['daegu'], O['부곡'], F['e_bugok'], 'bus'),
            (C['seoul'], O['척산'], F['e_sokcho'], 'bus'), (C['busan'] + ' · ' + C['gangneung'], O['덕구'] + ' · ' + O['백암'], F['e_uljin'], 'rail')]
    rh = 52
    body = ''
    hx0, hw = 0, 150
    ox0, ow = 520, 200
    for i, (hub, spa, lab, mode) in enumerate(rows):
        y = i * rh
        col = BLUE if mode == 'rail' else WARM
        body += f'<rect x="{hx0}" y="{y+6}" width="{hw}" height="38" rx="19" fill="{INK}"/>'
        body += T(hx0 + hw / 2, y + 30, hub, 13 if tw(hub, 13) < hw - 16 else 11, 800, '#fff', 'middle')
        dash = ' stroke-dasharray="8 6"' if mode == 'bus' else ''
        body += f'<line x1="{hx0+hw}" y1="{y+25}" x2="{ox0}" y2="{y+25}" stroke="{col}" stroke-width="5"{dash}/>'
        tl = wrap(lab, 300, 12.5)[:1]
        wd = tw(tl[0], 12.5) + 40
        mx = (hx0 + hw + ox0) / 2
        body += f'<rect x="{mx-wd/2:.1f}" y="{y+12}" width="{wd:.1f}" height="26" rx="13" fill="#fff" stroke="{col}" stroke-width="2"/>'
        icon = '🚆' if mode == 'rail' else '🚌'
        body += f'<circle cx="{mx-wd/2+14:.1f}" cy="{y+25}" r="5" fill="{col}"/>'
        body += T(mx + 7, y + 30, tl[0], 12.5, 700, INK, 'middle')
        body += f'<rect x="{ox0}" y="{y+6}" width="{ow}" height="38" rx="19" fill="{PALE_RED}" stroke="{RED}" stroke-width="2"/>'
        body += T(ox0 + 22, y + 31, '♨', 14, 700, RED, 'middle')
        body += T(ox0 + 38, y + 30, spa, 13 if tw(spa, 13) < ow - 46 else 11, 800, RED)
    y = len(rows) * rh + 14
    body += f'<line x1="0" x2="40" y1="{y}" y2="{y}" stroke="{BLUE}" stroke-width="5"/>' + T(48, y + 4, F['rail'], 11.5, 600, INK)
    xx = 60 + tw(F['rail'], 11.5) + 30
    body += f'<line x1="{xx}" x2="{xx+40}" y1="{y}" y2="{y}" stroke="{WARM}" stroke-width="5" stroke-dasharray="8 6"/>' + T(xx + 48, y + 4, F['bus'], 11.5, 600, INK)
    t, _ = TW(0, y + 28, F['note'], 700, 11, 500, MUTE, maxl=2)
    return svg(y + 50, body + t, font)


def f_calendar(L, font):
    F = L['calendar']
    months = F['months']
    x0, cwm = 150, 47
    body = ''
    for m in range(12):
        x = x0 + m * cwm
        win = m in (0, 1, 11)
        body += f'<rect x="{x+1}" y="0" width="{cwm-2}" height="30" rx="6" fill="{DEEP if win else TINT}"/>'
        body += T(x + cwm / 2, 20, months[m], 12, 800, '#fff' if win else DEEP, 'middle')
    rows = F['rows']  # [label, [ [startMonth, endMonth, text, colorkey], ...]]
    colors = {'winter': BLUE, 'spring': '#D9779A', 'summer': '#3F9F8F', 'autumn': WARM, 'fest': RED}
    y = 44
    for lab, spans in rows:
        tl, hh = TW(x0 - 10, y + 20, lab, 136, 12.5, 800, INK, 'end', maxl=2)
        body += tl
        rowh = 40
        for s, e, txt, ck in spans:
            c = colors[ck]
            def seg(a, b):
                return f'<rect x="{x0 + a*cwm + 2}" y="{y+4}" width="{(b-a+1)*cwm-4}" height="{rowh-8}" rx="8" fill="{c}" opacity=".9"/>'
            if s <= e:
                body += seg(s, e); cx = x0 + (s + e + 1) / 2 * cwm; span = e - s + 1
            else:  # 해를 넘김 (12~2월)
                body += seg(s, 11) + seg(0, e); cx = x0 + (e + 1) / 2 * cwm; span = e + 1
            ls = wrap(txt, span * cwm - 10, 11.5)[:2]
            for i, l in enumerate(ls):
                body += T(cx, y + rowh / 2 + 4 - (len(ls) - 1) * 7 + i * 14, l, 11.5, 700, '#fff', 'middle')
        y += rowh + 6
    return svg(y + 4, body, font)


def f_platform(L, font):
    F = L['platform']
    cx, cy = 360, 200
    body = f'<circle cx="{cx}" cy="{cy}" r="78" fill="{BLUE}"/>'
    body += T(cx, cy - 4, 'HANTANG', 22, 800, '#fff', 'middle') + T(cx, cy + 24, '韓 湯', 16, 700, '#fff', 'middle', extra='opacity=".85"')
    items = F['items']
    n = len(items)
    for i, (t1, t2) in enumerate(items):
        a = -math.pi / 2 + i * 2 * math.pi / n
        x = cx + math.cos(a) * 250; y = cy + math.sin(a) * 160
        body += f'<line x1="{cx + math.cos(a)*80:.1f}" y1="{cy + math.sin(a)*80:.1f}" x2="{x:.1f}" y2="{y:.1f}" stroke="{BLUE}" stroke-width="2" opacity=".35"/>'
        wd = 176
        body += f'<rect x="{x-wd/2:.1f}" y="{y-30:.1f}" width="{wd}" height="60" rx="12" fill="#fff" stroke="{BLUE}" stroke-width="2"/>'
        body += T(x, y - 6, t1, 14, 800, DEEP, 'middle')
        tt, _ = TW(x, y + 13, t2, wd - 16, 11, 500, MUTE, 'middle', maxl=1)
        body += tt
    return svg(400, body, font)


FIGS = {k[2:]: v for k, v in globals().items() if k.startswith('f_')}


def make(fid, L, font):
    return FIGS[fid](L, font)
