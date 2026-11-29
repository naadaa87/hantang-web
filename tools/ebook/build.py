"""한탕 온천 전자책 빌드: 원고 → HTML → PDF(Chrome) + DOCX(docx-js).

사용:  python3 tools/ebook/build.py ko [en ja ...]
필요: Node 패키지(docx, qrcode, pretendard, @fontsource/hahmlet, @fontsource/noto-sans-thai)가
      EBOOK_NODE_MODULES(기본 /home/claude/ebw/node_modules)에 있어야 합니다.
결과: tools/ebook/out/<lang>/ 에 PDF·DOCX, 그리고 사이트의 ebook/ 폴더로 복사.
"""
import json, os, re, subprocess, sys, shutil, io
from html import escape

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
NODE = os.environ.get('EBOOK_NODE_MODULES', '/home/claude/ebw/node_modules')
sys.path.insert(0, HERE)
import parse, figs  # noqa

ILLUST = os.path.join(ROOT, 'assets', 'illust')
COVER_IMG = 'water-house-ananti'


def load_lang(lang):
    return json.load(open(os.path.join(HERE, 'i18n', lang + '.json'), encoding='utf-8'))


# ---------- 인라인 ----------
def inline(s):
    s = escape(s, quote=False)
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'\[([^\]]+)\]\((https?://[^)]+)\)', r'<a href="\2">\1</a>', s)
    return s


def strip_inline(s):
    s = re.sub(r'\*\*(.+?)\*\*', r'\1', s)
    return re.sub(r'\[([^\]]+)\]\((https?://[^)]+)\)', r'\1', s)


# ---------- CSS ----------
def fontfaces():
    pre = f'file://{NODE}/pretendard/dist/web/static/woff2'
    hah = f'file://{NODE}/@fontsource/hahmlet/files'
    th = f'file://{NODE}/@fontsource/noto-sans-thai/files'
    css = ''
    for w, n in ((400, 'Regular'), (500, 'Medium'), (600, 'SemiBold'), (700, 'Bold'), (800, 'ExtraBold')):
        css += f"@font-face{{font-family:'Pretendard';font-weight:{w};src:url('{pre}/Pretendard-{n}.woff2') format('woff2')}}\n"
    for w in (600, 700):
        src = open(f'{NODE}/@fontsource/hahmlet/{w}.css', encoding='utf-8').read()
        css += re.sub(r"url\(\./files/", f"url(file://{NODE}/@fontsource/hahmlet/files/", src) + '\n'
    for w in (400, 600, 700):
        css += f"@font-face{{font-family:'Noto Sans Thai';font-weight:{w};src:url('{th}/noto-sans-thai-thai-{w}-normal.woff2') format('woff2')}}\n"
    return css


CSS = r"""
@page { size: A4; }
* { box-sizing: border-box; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { margin: 0; font-family: var(--fb); font-size: 10.4pt; line-height: 1.78; color: #1B1A18; word-break: keep-all; overflow-wrap: break-word; }
body.lat { line-height: 1.62; word-break: normal; hyphens: auto; }
body.cjk { word-break: normal; line-break: strict; }
a { color: #16597F; text-decoration: none; border-bottom: 1px solid #B9D3E3; }
strong { font-weight: 700; color: #16597F; }
p { margin: 0 0 3.2mm; orphans: 2; widows: 2; text-align: justify; }
body.ko p, body.th p { text-align: left; }
.mk { display: block; height: 0; overflow: visible; font-size: 2px; line-height: 0; color: #fff; }
h1, h2, h3, h4 { font-family: var(--fh); hyphens: manual; }

/* 표지 */
.cover { height: 257mm; display: flex; flex-direction: column; break-after: page; position: relative; }
.cover .kick { font-family: 'Pretendard', var(--fb); font-size: 9pt; letter-spacing: .28em; color: #1E6E9C; font-weight: 700; margin-top: 4mm; }
.cover .bar { width: 22mm; height: 2.4mm; background: #1E6E9C; margin: 7mm 0 8mm; border-radius: 2mm; }
.cover h1 { font-size: 40pt; line-height: 1.18; margin: 0; font-weight: 700; letter-spacing: -.01em; }
.cover .sub { font-size: 14pt; color: #4C4842; margin-top: 5mm; line-height: 1.5; }
.cover .art { flex: 1; margin: 10mm 0 8mm; border-radius: 6mm; overflow: hidden; position: relative; min-height: 80mm; }
.cover .art img { width: 100%; height: 100%; object-fit: cover; display: block; }
.cover .art .badge { position: absolute; left: 6mm; bottom: 6mm; background: #fff; color: #C13A2A; font-weight: 800; border-radius: 30mm; padding: 2mm 5mm; font-size: 10pt; }
.cover .foot { display: flex; justify-content: space-between; align-items: flex-end; border-top: 1px solid #E6E3DD; padding-top: 4mm; }
.cover .brand { font-size: 15pt; font-weight: 800; color: #1B1A18; font-family: 'Pretendard', var(--fb); }
.cover .brand span { color: #1E6E9C; }
.cover .ed { font-size: 9pt; color: #79746D; text-align: right; line-height: 1.6; }

/* 차례 */
.toc { break-before: page; break-after: page; }
.toc h1 { font-size: 24pt; margin: 0 0 8mm; }
.toc .tp { display: block; border: 0; margin: 5mm 0 1.5mm; font-weight: 800; color: #1E6E9C; font-size: 10.5pt; letter-spacing: .02em; }
.toc .tc { color: inherit; border: 0; display: flex; align-items: baseline; gap: 2mm; font-size: 10.4pt; padding: .9mm 0; }
.toc .tc .k { color: #79746D; min-width: 16mm; white-space: nowrap; flex: none; font-size: 9pt; }
body.lat .toc .tc .k, body.th .toc .tc .k { min-width: 22mm; }
.toc .tc .t { flex: none; max-width: 125mm; }
.toc .tc .d { flex: 1; border-bottom: 1px dotted #C9C3B8; transform: translateY(-1.2mm); }
.toc .tc .n { flex: none; color: #16597F; font-weight: 700; font-variant-numeric: tabular-nums; }

/* 부 표지 */
.part { break-before: page; break-after: page; height: 257mm; display: flex; flex-direction: column; }
.part .pn { font-size: 11pt; color: #1E6E9C; font-weight: 800; letter-spacing: .12em; margin-top: 6mm; }
.part h1 { font-size: 32pt; margin: 3mm 0 3mm; line-height: 1.25; }
.part .ps { font-size: 13pt; color: #79746D; }
.part .art { flex: 1; margin-top: 12mm; border-radius: 6mm; overflow: hidden; }
.part .art img { width: 100%; height: 100%; object-fit: cover; display: block; }

/* 장 머리 */
.ch { break-before: page; margin-bottom: 7mm; padding-bottom: 5mm; border-bottom: 1px solid #E6E3DD; }
.ch .k { display: inline-block; font-size: 9pt; font-weight: 800; color: #fff; background: #1E6E9C; border-radius: 10mm; padding: .6mm 3.6mm; letter-spacing: .04em; font-family: var(--fb); }
.ch h1 { font-size: 24pt; line-height: 1.3; margin: 4mm 0 0; font-weight: 700; }
.ch.front .k { background: #C13A2A; }

h2 { font-size: 14.5pt; margin: 8mm 0 3mm; line-height: 1.4; break-after: avoid; padding-left: 3.6mm; border-left: 1.4mm solid #1E6E9C; }
h3 { font-size: 12pt; margin: 6mm 0 2mm; break-after: avoid; }
ul, ol { margin: 0 0 3.5mm; padding-left: 6mm; }
li { margin: 0 0 1.4mm; }
ol.steps { list-style: none; padding: 0; counter-reset: s; }
ol.steps li { counter-increment: s; position: relative; padding-left: 9mm; }
ol.steps li::before { content: counter(s); position: absolute; left: 0; top: .5mm; width: 6mm; height: 6mm; border-radius: 50%; background: #1E6E9C; color: #fff; font-size: 8.5pt; font-weight: 800; text-align: center; line-height: 6mm; }

/* 그림 */
figure { margin: 5mm 0 6mm; break-inside: avoid; }
figure.fig svg { width: 100%; height: auto; display: block; }
figure.fig .frame { border: 1px solid #ECE9E3; border-radius: 4mm; padding: 5mm; background: #fff; }
figcaption { font-size: 8.8pt; color: #79746D; margin-top: 2mm; line-height: 1.5; }
figcaption b { color: #1E6E9C; margin-right: 1.5mm; }
figure.ill img { width: 100%; height: 72mm; object-fit: cover; border-radius: 4mm; display: block; }

/* 상자 */
.box { break-inside: avoid; border-radius: 3.5mm; padding: 4.5mm 5.5mm 2mm; margin: 5mm 0 6mm; background: #EAF2F7; border-left: 1.6mm solid #1E6E9C; }
.box .bk { font-size: 8.5pt; font-weight: 800; color: #1E6E9C; letter-spacing: .05em; }
.box h4 { font-size: 11.5pt; margin: .8mm 0 2mm; }
.box p { font-size: 9.8pt; }
.box.story { background: #F3ECE0; border-color: #B98A4E; } .box.story .bk { color: #8A6431; }
.box.warn { background: #FBEAE7; border-color: #C13A2A; } .box.warn .bk { color: #C13A2A; }
.box.note { background: #F6F5F2; border-color: #79746D; } .box.note .bk { color: #5E5A54; }
.box.link { background: #fff; border: 1px solid #CFE0EB; border-left: 1.6mm solid #1E6E9C; }
.box ul.links { list-style: none; padding: 0; margin: 0 0 2.5mm; }
.box ul.links li { font-size: 9.6pt; margin: 0 0 1mm; }
.box ul.links li::before { content: '→ '; color: #1E6E9C; font-weight: 800; }
.box ul.links .u { color: #79746D; font-size: 8.2pt; margin-left: 1.5mm; }

/* 표 */
.tw { break-inside: avoid; margin: 4mm 0 6mm; }
.tw .cap { font-size: 9.2pt; font-weight: 800; color: #1B1A18; margin-bottom: 1.8mm; }
table { width: 100%; border-collapse: collapse; font-size: 9.4pt; line-height: 1.5; }
th { background: #1E6E9C; color: #fff; text-align: left; font-weight: 700; padding: 2mm 2.6mm; }
th:first-child { border-top-left-radius: 2mm; } th:last-child { border-top-right-radius: 2mm; }
td { padding: 2mm 2.6mm; border-bottom: 1px solid #E6E3DD; vertical-align: top; }
tr:nth-child(even) td { background: #FAF9F6; }

/* 온천 카드 */
.spot { break-inside: avoid; border: 1px solid #E1DDD5; border-radius: 4mm; padding: 5mm 5.5mm 2.5mm; margin: 0 0 6mm; background: #fff; }
.spot .sh { display: flex; gap: 4mm; align-items: center; margin-bottom: 3mm; }
.spot .no { flex: none; width: 11mm; height: 11mm; border-radius: 50%; background: #C13A2A; color: #fff; font-weight: 800; font-size: 13pt; display: flex; align-items: center; justify-content: center; font-family: 'Pretendard', var(--fb); }
.spot h3 { margin: 0; font-size: 14.5pt; line-height: 1.3; }
.spot .en { font-size: 9pt; color: #79746D; }
.spot .facts { display: flex; flex-wrap: wrap; gap: 1.6mm; margin: 0 0 2.4mm; }
.spot .facts span { background: #EAF2F7; color: #16597F; font-weight: 700; font-size: 8.8pt; padding: .7mm 2.6mm; border-radius: 10mm; }
.spot .facts span:first-child { background: #FBEAE7; color: #C13A2A; }
.spot .tags { font-size: 8.8pt; color: #1F9D57; font-weight: 700; margin-bottom: 2.4mm; }
.spot p { font-size: 9.9pt; margin-bottom: 2.2mm; }
.spot p.kv strong { display: inline-block; min-width: 0; margin-right: 1.6mm; color: #fff; background: #1E6E9C; font-size: 8pt; padding: .2mm 2mm; border-radius: 1.2mm; }

/* 코스 */
.route { break-inside: avoid; margin: 0 0 6mm; border-radius: 4mm; background: #F6F5F2; padding: 5mm 5.5mm 3mm; }
.route .rk { font-size: 8.5pt; color: #C13A2A; font-weight: 800; letter-spacing: .05em; }
.route h3 { margin: .5mm 0 3mm; font-size: 12.5pt; }
.route .row { display: flex; gap: 4mm; position: relative; padding-bottom: 2.2mm; }
.route .tm { flex: none; width: 19mm; font-weight: 800; color: #1E6E9C; font-size: 9.4pt; font-variant-numeric: tabular-nums; }
.route .tx { font-size: 9.7pt; border-left: 2px solid #CFE0EB; padding-left: 4mm; position: relative; }
.route .tx::before { content: ''; position: absolute; left: -1.5mm; top: 1.6mm; width: 2.4mm; height: 2.4mm; background: #fff; border: 2px solid #1E6E9C; border-radius: 50%; }

/* QR */
.qrs { display: grid; grid-template-columns: repeat(3, 1fr); gap: 4mm; margin: 4mm 0 6mm; break-inside: avoid; }
.qr { border: 1px solid #E1DDD5; border-radius: 3.5mm; padding: 3.5mm; display: flex; gap: 3mm; align-items: center; break-inside: avoid; }
.qr .q { width: 20mm; height: 20mm; flex: none; }
.qr .q svg { width: 100%; height: 100%; }
.qr .l { font-weight: 800; font-size: 9.4pt; line-height: 1.35; color: #16597F; }
.qr .d { font-size: 8pt; color: #79746D; line-height: 1.35; margin-top: .6mm; }
.qrhint { font-size: 8.4pt; color: #79746D; margin-top: -2mm; }

/* 판권 */
.colo { break-before: page; height: 250mm; display: flex; flex-direction: column; justify-content: flex-end; }
.colo .in { border-top: 2px solid #1E6E9C; padding-top: 6mm; font-size: 9.4pt; line-height: 1.8; color: #4C4842; }
.colo .in .t1 { font-family: var(--fh); font-size: 15pt; font-weight: 700; color: #1B1A18; }
.colo .in .t2 { color: #79746D; margin-bottom: 4mm; }
.colo .logo { font-family: 'Pretendard', var(--fb); font-weight: 800; font-size: 26pt; color: #1E6E9C; margin-bottom: 8mm; }
"""


def body_class(lang):
    if lang in ('en', 'vi', 'ru'):
        return 'lat'
    if lang in ('ja', 'zh-hant', 'zh-hans'):
        return 'cjk'
    return lang


# ---------- 렌더 ----------
def qr_map(urls):
    tmp_in = '/tmp/ebook_qr_in.json'; tmp_out = '/tmp/ebook_qr_out.json'
    json.dump(sorted(set(urls)), open(tmp_in, 'w'))
    subprocess.run(['node', os.path.join(HERE, 'qr.js'), tmp_in, tmp_out], check=True,
                   env={**os.environ, 'NODE_PATH': NODE})
    return json.load(open(tmp_out))


def kicker_for(b, L):
    return b.get('kicker') or ''


IMGDIR = ''


def render_html(blocks, L, lang, pages, QR):
    """pages: {id: 쪽번호} (첫 통과 때는 비어 있음)"""
    out = []
    fign = 0
    fb, fh = L['font_body'], L['font_head']
    head = (f'<!doctype html><html lang="{L["html_lang"]}"><head><meta charset="utf-8"><title>{escape(L["title"])}</title>'
            f'<style>{fontfaces()}:root{{--fb:{fb};--fh:{fh}}}{CSS}</style></head><body class="{body_class(lang)}">')
    out.append(head)
    # 표지
    cov = os.path.join(IMGDIR, COVER_IMG + '.jpg')
    out.append(f'''<section class="cover" id="mk-cover">
<div class="kick">{escape(L["cover_kicker"])}</div><div class="bar"></div>
<h1>{escape(L["title"])}</h1><div class="sub">{escape(L["subtitle"])}</div>
<div class="art"><img src="file://{cov}"><div class="badge">♨ {escape(L["cover_note"])}</div></div>
<div class="foot"><div class="brand">한탕 <span>HANTANG</span></div><div class="ed">{escape(L["edition"])}<br>hantang.kr</div></div></section>''')
    part_open = None
    for b in blocks:
        t = b['t']
        if t == 'front':
            out.append(f'<div class="ch front" id="mk-{b["id"]}"><h1>{inline(b["title"])}</h1></div>')
        elif t in ('chapter', 'appendix'):
            out.append(f'<div class="ch" id="mk-{b["id"]}"><span class="k">{escape(b["kicker"])}</span>'
                       f'<h1>{inline(b["title"])}</h1></div>')
        elif t == 'part':
            img = os.path.join(IMGDIR, b['img'] + '.jpg')
            out.append(f'<section class="part" id="mk-part{b["n"]}">'
                       f'<div class="pn">{escape(L["part"].format(n=b["n"]))}</div><h1>{inline(b["title"])}</h1>'
                       f'<div class="ps">{inline(b["sub"])}</div><div class="art"><img src="file://{img}"></div></section>')
        elif t == 'toc':
            out.append(render_toc(blocks, L, pages))
        elif t == 'h2':
            out.append(f'<h2>{inline(b["text"])}</h2>')
        elif t == 'h3':
            out.append(f'<h3>{inline(b["text"])}</h3>')
        elif t == 'p':
            out.append(f'<p>{inline(b["text"])}</p>')
        elif t == 'ul':
            out.append('<ul>' + ''.join(f'<li>{inline(x)}</li>' for x in b['items']) + '</ul>')
        elif t == 'ol':
            out.append('<ol class="steps">' + ''.join(f'<li>{inline(x)}</li>' for x in b['items']) + '</ol>')
        elif t == 'fig':
            fign += 1
            s = figs.make(b['id'], {**L, **L['fig']}, L['font_fig'])
            cap = b['cap'] or L['figcap'][b['id']]
            out.append(f'<figure class="fig"><div class="frame">{s}</div><figcaption><b>{escape(L["fig_label"])} {fign}</b>{inline(cap)}</figcaption></figure>')
        elif t == 'img':
            img = os.path.join(IMGDIR, b['id'] + '.jpg')
            out.append(f'<figure class="ill"><img src="file://{img}"><figcaption>{inline(b["cap"])}</figcaption></figure>')
        elif t == 'box':
            links = ''
            if b['links']:
                links = '<ul class="links">' + ''.join(
                    f'<li><a href="{escape(u)}">{escape(n)}</a><span class="u">{escape(u.replace("https://", ""))}</span></li>'
                    for n, u in b['links']) + '</ul>'
            out.append(f'<aside class="box {b["kind"]}"><div class="bk">{escape(L["box"][b["kind"]])}</div>'
                       f'<h4>{inline(b["title"])}</h4>' + ''.join(f'<p>{inline(p)}</p>' for p in b['paras']) + links + '</aside>')
        elif t == 'table':
            th = ''.join(f'<th>{inline(h)}</th>' for h in b['head'])
            trs = ''.join('<tr>' + ''.join(f'<td>{inline(c)}</td>' for c in r) + '</tr>' for r in b['rows'])
            cap = f'<div class="cap">{inline(b["cap"])}</div>' if b['cap'] else ''
            out.append(f'<div class="tw">{cap}<table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>')
        elif t == 'spot':
            facts = ''.join(f'<span>{inline(f)}</span>' for f in b['facts'])
            ps = ''
            for p in b['paras']:
                cls = ' class="kv"' if p.startswith('**') else ''
                ps += f'<p{cls}>{inline(p)}</p>'
            out.append(f'<div class="spot"><div class="sh"><div class="no">{b["n"]}</div><div><h3>{inline(b["name"])}</h3>'
                       f'<div class="en">{escape(b["en"])} · {escape(b["where"])}</div></div></div>'
                       f'<div class="facts">{facts}</div><div class="tags">{inline(b["tags"])}</div>{ps}</div>')
        elif t == 'route':
            rows = ''.join(f'<div class="row"><div class="tm">{escape(r[0])}</div><div class="tx">{inline(r[1])}</div></div>' for r in b['rows'])
            out.append(f'<div class="route"><div class="rk">{escape(L["route_label"])}</div><h3>{inline(b["title"])}</h3>{rows}</div>')
        elif t == 'qrs':
            cards = ''
            for u, name, desc in b['items']:
                cards += (f'<a class="qr" href="{escape(u)}" style="border-bottom:1px solid #E1DDD5"><div class="q">{QR[u]["svg"]}</div>'
                          f'<div><div class="l">{escape(name)}</div><div class="d">{escape(desc)}</div></div></a>')
            out.append(f'<div class="qrs">{cards}</div><div class="qrhint">{escape(L["qr_hint"])}</div>')
        elif t == 'colophon':
            ls = [l for l in b['lines']]
            # 첫 두 줄은 제목·부제
            body = ''.join(f'<div>{inline(l)}</div>' if l else '<div style="height:3mm"></div>' for l in ls[2:])
            out.append(f'<section class="colo" id="mk-colophon"><div class="logo">한탕 HANTANG</div><div class="in">'
                       f'<div class="t1">{inline(ls[0])}</div><div class="t2">{inline(ls[1])}</div>{body}</div></section>')
        elif t == 'pb':
            out.append('<div style="break-after:page"></div>')
    out.append('</body></html>')
    return '\n'.join(out), fign


def render_toc(blocks, L, pages):
    h = f'<section class="toc" id="mk-toc"><h1>{escape(L["toc"])}</h1>'
    for b in blocks:
        t = b['t']
        if t == 'part':
            h += f'<a class="tp" href="#mk-part{b["n"]}">{escape(L["part"].format(n=b["n"]))} · {inline(b["title"])}</a>'
        elif t in ('chapter', 'appendix', 'front'):
            n = pages.get(b['id'], '')
            k = b.get('kicker', '') if t != 'front' else ''
            h += (f'<a class="tc" href="#mk-{b["id"]}"><span class="k">{escape(k)}</span><span class="t">{inline(b["title"])}</span>'
                  f'<span class="d"></span><span class="n">{n}</span></a>')
    return h + '<a href="#mk-colophon" style="font-size:1px;color:#fff;border:0">.</a><a href="#mk-cover" style="font-size:1px;color:#fff;border:0">.</a></section>'


# ---------- PDF ----------
def footer_template(L):
    fam = {'ko': 'Noto Sans CJK KR', 'ja': 'Noto Sans CJK JP', 'zh-hant': 'Noto Sans CJK TC', 'zh-hans': 'Noto Sans CJK SC',
           'th': 'Loma'}.get(L['lang'], 'Inter')
    return (f'<div style="width:100%;font-size:7.4pt;color:#79746D;font-family:\'{fam}\',sans-serif;padding:0 18mm;'
            f'display:flex;justify-content:space-between;-webkit-print-color-adjust:exact">'
            f'<span>{escape(L["footer"])}</span><span><span class="pageNumber"></span></span></div>')


def html_to_pdf(html_path, pdf_path, L):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--allow-file-access-from-files'])
        pg = br.new_page()
        pg.goto('file://' + html_path, wait_until='networkidle')
        pg.evaluate('document.fonts.ready')
        pg.pdf(path=pdf_path, format='A4', print_background=True, display_header_footer=True,
               header_template='<div></div>', footer_template=footer_template(L),
               margin={'top': '18mm', 'bottom': '22mm', 'left': '18mm', 'right': '18mm'})
        br.close()


def page_markers(pdf_path):
    """PDF 의 이름 붙은 목적지(목차 링크)로 각 장의 쪽 번호를 찾습니다."""
    from pypdf import PdfReader
    r = PdfReader(pdf_path)
    n = len(r.pages)
    marks = {}
    for k, v in r.named_destinations.items():
        k = str(k).lstrip('/')
        if k.startswith('mk-'):
            marks[k[3:]] = r.get_destination_page_number(v) + 1
    nofoot = {marks[k] for k in marks if k.startswith('part') or k in ('cover', 'colophon')}
    return marks, nofoot, n


def whiteout_footers(pdf_path, pages):
    from pypdf import PdfReader, PdfWriter
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import A4
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    c.setFillColorRGB(1, 1, 1); c.setStrokeColorRGB(1, 1, 1)
    c.rect(0, 0, A4[0], 20 * 72 / 25.4, fill=1, stroke=0)
    c.save()
    patch = PdfReader(io.BytesIO(buf.getvalue())).pages[0]
    w = PdfWriter(clone_from=pdf_path)
    for i, pg in enumerate(w.pages):
        if i + 1 in pages:
            pg.merge_page(patch)
    r = w
    w.add_metadata({'/Title': r.metadata.get('/Title', '') if r.metadata else '', '/Author': 'HANTANG 한탕'})
    with open(pdf_path, 'wb') as f:
        w.write(f)


# ---------- DOCX 준비물 ----------
def render_pngs(svgs, outdir):
    """svgs: {name: svg} → outdir/name.png (2.4배)"""
    from playwright.sync_api import sync_playwright
    ff = fontfaces()
    sizes = {}
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--allow-file-access-from-files'])
        pg = br.new_page(device_scale_factor=2.4)
        for name, s in svgs.items():
            html = f'<html><head><style>{ff} body{{margin:0;background:#fff}} svg{{display:block}}</style></head><body>{s}</body></html>'
            tmp = os.path.join(outdir, '_tmp.html')
            open(tmp, 'w', encoding='utf-8').write(html)
            pg.goto('file://' + tmp, wait_until='networkidle')
            pg.evaluate('document.fonts.ready')
            el = pg.query_selector('svg')
            bb = el.bounding_box()
            el.screenshot(path=os.path.join(outdir, name + '.png'))
            sizes[name] = (bb['width'], bb['height'])
        br.close()
    return sizes


def build(lang, copy_site=True):
    L = load_lang(lang)
    blocks = parse.parse(parse.read_src(lang))
    out = os.path.join(HERE, 'out', lang)
    os.makedirs(os.path.join(out, 'img'), exist_ok=True)
    global IMGDIR
    IMGDIR = os.path.join(out, 'img')
    from PIL import Image
    imgs = {b['img'] for b in blocks if b['t'] == 'part'} | {b['id'] for b in blocks if b['t'] == 'img'} | {COVER_IMG}
    for name in imgs:
        im = Image.open(os.path.join(ILLUST, name + '-960.webp')).convert('RGB')
        im.save(os.path.join(IMGDIR, name + '.jpg'), quality=80, optimize=True, progressive=False)
    urls = [it[0] for b in blocks if b['t'] == 'qrs' for it in b['items']]
    QR = qr_map(urls)
    html_path = os.path.join(out, 'book.html')
    pdf_path = os.path.join(out, L['file'] + '.pdf')
    pages = {}
    for _ in range(3):
        html, nfig = render_html(blocks, L, lang, pages, QR)
        open(html_path, 'w', encoding='utf-8').write(html)
        html_to_pdf(html_path, pdf_path, L)
        marks, nofoot, n = page_markers(pdf_path)
        if marks == pages:
            break
        pages = marks
    whiteout_footers(pdf_path, nofoot)
    print(f'[{lang}] PDF {n}쪽, 그림 {nfig}개 → {pdf_path}')

    # DOCX
    svgs = {b['id']: figs.make(b['id'], {**L, **L['fig']}, L['font_fig']) for b in blocks if b['t'] == 'fig'}
    sizes = render_pngs(svgs, os.path.join(out, 'img'))
    for u, v in QR.items():
        open(os.path.join(out, 'img', 'qr-' + re.sub(r'\W+', '-', u) + '.png'), 'wb').write(__import__('base64').b64decode(v['png']))
    model = {'L': {k: v for k, v in L.items() if k != 'fig'}, 'blocks': blocks, 'figsizes': sizes,
             'imgdir': os.path.join(out, 'img'), 'cover': COVER_IMG}
    json.dump(model, open(os.path.join(out, 'model.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    docx_path = os.path.join(out, L['file'] + '.docx')
    subprocess.run(['node', os.path.join(HERE, 'docx.js'), os.path.join(out, 'model.json'), docx_path], check=True,
                   env={**os.environ, 'NODE_PATH': NODE})
    subprocess.run(['zip', '-d', docx_path, '*/'], capture_output=True)
    print(f'[{lang}] DOCX → {docx_path}')
    if copy_site:
        dst = os.path.join(ROOT, 'ebook')
        os.makedirs(dst, exist_ok=True)
        shutil.copy(pdf_path, dst)
        shutil.copy(docx_path, dst)
    return pdf_path, docx_path, n


if __name__ == '__main__':
    langs = [a for a in sys.argv[1:] if not a.startswith('--')] or ['ko']
    for lg in langs:
        build(lg, copy_site='--nosite' not in sys.argv)
