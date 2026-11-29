#!/usr/bin/env python3
"""온천 아틀라스·온천 가이드 2편 만들기 (tools/onsen/)

하는 일 (여러 번 돌려도 결과가 같다)
  1) baths/hot-spring-atlas/  : 행정안전부 「2026 전국 온천 현황」(2025-12-31 기준) 438곳 전부.
     2025년 이용객이 있었던 235곳은 카드로(수온·수질·pH·이용객, 거르기·정렬·검색), 나머지는 접어 둔 표로.
     권역별 이용객 막대, 가장 뜨거운 곳·가장 붐빈 곳, 수질 분포. 8개 언어.
  2) guide/hot-spring-water/  : 온천 물 읽는 법(수온·성분 표기·pH·보양온천). 8개 언어.
  3) guide/hot-spring-trips/  : 서울·부산·대전에서 가는 온천 여행(기차·지하철·버스). 8개 언어.
  4) 온천 지도(baths/hot-springs/) 위쪽에 세 페이지로 가는 묶음, 가이드 목록에 카드 2장(+아틀라스),
     sitemap.xml, llms.txt, 공유 그림(og/…).

원자료
  raw_a~d.txt  「2026 전국 온천 현황」 09. 지역별 온천 세부 현황 (시도|시군구|이름|소재지|주성분|최고온도|심도|양수량|이용시설|이용인원(천명)|pH)
               시·도 합계와 지역 수를 원문 요약표와 맞춰 확인했다(경기 이용객 합만 원문 요약표보다 약 90만 명 적음, 원문 그대로).
  names.txt    화면 이름(한글·로마자)과 종류(d=온천지구, f=시설)
  i18n/<언어>.json      화면 글
  guides/<글>/<언어>.html  가이드 본문 (첫 줄 <!--meta {...} --> 에 제목·설명)

사용법 (저장소 맨 위에서):  python3 tools/onsen/build.py          바꾸기
                             python3 tools/onsen/build.py --check  바뀔 파일만 보기
                             python3 tools/onsen/build.py --og     공유 그림도 다시 만들기
순서: tools/media/build.py → tools/cat/build.py → tools/onsen/build.py → tools/seo/build.py
"""
import datetime, html, json, os, re, statistics, sys, urllib.parse
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from load import load            # noqa: E402
from roman import rname          # noqa: E402

CHECK = '--check' in sys.argv
ONLY = [a.split('=', 1)[1].split(',') for a in sys.argv if a.startswith('--only=')]
SITE = 'https://hantang.kr/'
LANGS = [('en', ''), ('ja', 'ja'), ('zh-Hant', 'zh-hant'), ('zh-Hans', 'zh-hans'), ('vi', 'vi'), ('th', 'th'), ('ru', 'ru'), ('ko', 'ko')]
CODE = {'en': 'en', 'ja': 'ja', 'zh-Hant': 'zh-hant', 'zh-Hans': 'zh-hans', 'vi': 'vi', 'th': 'th', 'ru': 'ru', 'ko': 'ko'}
TODAY = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).strftime('%Y-%m-%d')
ATLAS = 'hot-spring-atlas'
GUIDES = ['hot-spring-water', 'hot-spring-trips']
REPORT_URL = 'https://hotspring.or.kr/board_data/data/1782952538_2053.pdf'
MOIS_URL = 'https://www.mois.go.kr/frt/bbs/type001/commonSelectBoardArticle.do?bbsId=BBSMSTR_000000000015&nttId=127581'

e = lambda s: html.escape(str(s), quote=True)
def rd(p): return open(os.path.join(ROOT, p), encoding='utf-8').read()
def txt(h): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', h or ''))).strip()

# ───────────────────────── 자료 ─────────────────────────
SIDO = {'서울': 'seoul', '부산': 'busan', '대구': 'daegu', '인천': 'incheon', '광주': 'jeonnam-gwangju', '대전': 'daejeon', '울산': 'ulsan',
        '세종': 'sejong', '경기': 'gyeonggi', '강원': 'gangwon', '충북': 'chungbuk', '충남': 'chungnam', '전북': 'jeonbuk',
        '전남': 'jeonnam-gwangju', '경북': 'gyeongbuk', '경남': 'gyeongnam', '제주': 'jeju'}
# 원문 요약표(02. 지역별 온천 현황): 시·도 → (온천지역 수, 이용시설 수, 연간 이용인원 천명)
SUMMARY = {'서울': (8, 5, 638), '부산': (49, 65, 10450), '대구': (16, 14, 2442), '인천': (10, 2, 250), '광주': (2, 2, 154), '대전': (4, 55, 1700),
           '울산': (13, 16, 1142), '세종': (3, 3, 2), '경기': (43, 38, 3855), '강원': (55, 45, 3091), '충북': (18, 42, 2105), '충남': (25, 60, 9092),
           '전북': (16, 17, 3418), '전남': (15, 26, 1381), '경북': (99, 96, 13539), '경남': (47, 74, 6252), '제주': (15, 6, 691)}
NATIONAL = dict(visits=60202, found=438, biz=566, wells=1111, wells_used=550)
# 보양온천(9곳)·온천도시·자연용출: 원문 08. 보양온천 세부현황, 행정안전부 발표
NHS = {'강원|동해시|망상온천(동해보양온천)', '강원|속초시|설악한화프라자온천', '충남|아산시|도고', '충남|예산군|덕산', '경북|울진군|덕구온천',
       '경남|창원시|마금산', '경남|거제시|거제도해수보양온천', '부산|해운대구|해운대', '제주|서귀포시|호근지구'}
CITY = {'충북|충주시|수안보', '충남|아산시|온양', '충남|아산시|도고', '경남|창녕군|부곡', '부산|동래구|동래'}
NATURAL = {'경북|울진군|덕구온천'}
# 한탕 안의 자세한 페이지 (지점 상세가 있으면 그쪽, 없으면 온천 지도 카드)
LINK = {'서울|관악구|봉일스파랜드': 'baths/hot-springs/#seoul-bongil', '서울|노원구|서울하계/서울온천사우나': 'baths/hot-springs/#seoul-oncheon',
        '서울|광진구|우리유황온천': 'baths/hot-springs/#seoul-uri', '경기|이천시|신갈(테르메덴)': 'baths/p/termeden/',
        '강원|속초시|척산온천': 'baths/p/cheoksan-oncheon/', '강원|동해시|망상온천(동해보양온천)': 'baths/hot-springs/#donghae',
        '강원|양양군|오색온천': 'baths/hot-springs/#osaek', '강원|속초시|설악한화프라자온천': 'baths/hot-springs/#seorak-waterpia',
        '대전|유성구|유성온천지구': 'baths/hot-springs/#yuseong', '충북|충주시|능암': 'baths/hot-springs/#angseong', '충북|충주시|중원': 'baths/hot-springs/#angseong',
        '충북|충주시|수안보': 'baths/hot-springs/#suanbo', '충남|예산군|덕산': 'baths/hot-springs/#deoksan', '충남|아산시|도고': 'baths/hot-springs/#dogo',
        '충남|아산시|온양': 'baths/hot-springs/#onyang', '부산|해운대구|해운대': 'baths/hot-springs/#haeundae', '부산|동래구|동래': 'baths/hot-springs/#dongnae',
        '부산|수영구|광안온천/호텔아쿠아펠리스': 'baths/p/aqua-palace/', '부산|해운대구|부산센텀': 'baths/p/spaland-centum/',
        '부산|영도구|태종대온천': 'baths/p/taejongdae-oncheon/', '울산|울주군|등억': 'baths/hot-springs/#deungeok', '대구|달성군|스파밸리': 'baths/p/spa-valley-daegu/',
        '경북|울진군|백암온천': 'baths/hot-springs/#baegam', '경북|경주시|보문': 'baths/hot-springs/#bomun', '경북|울진군|덕구온천': 'baths/p/deokgu-oncheon/',
        '경남|창녕군|부곡': 'baths/hot-springs/#bugok', '경남|거창군|가조': 'baths/hot-springs/#gajo-foot', '경남|거제시|거제도해수보양온천': 'baths/hot-springs/#geoje',
        '경남|창원시|마금산': 'baths/hot-springs/#mageumsan', '전남|화순군|도곡온천지구': 'baths/hot-springs/#dogok', '전남|구례군|지리산온천': 'baths/hot-springs/#jirisan',
        '제주|서귀포시|호근지구': 'baths/hot-springs/#oreb', '제주|서귀포시|사계지구(산방산탄산온천)': 'baths/p/sanbangsan-oncheon/',
        '경북|경주시|양남(양남해수온천랜드)': 'baths/p/yangnam-haesu-oncheon/'}

def load_names():
    out = {}
    for l in open(os.path.join(HERE, 'names.txt'), encoding='utf-8'):
        if l.startswith('#') or not l.strip(): continue
        p = l.rstrip('\n').split('|')
        out['|'.join(p[:3])] = dict(ko=p[3] or p[2], lat=p[4], kind=p[5])
    return out

PLACES_D = json.load(open(os.path.join(ROOT, 'data', 'places.min.json'), encoding='utf-8'))['d']
def city_en(r):
    reg = SIDO[r['sido']]; d = PLACES_D.get(reg, {}); s = r['sgg']
    if r['sido'] == '광주': return 'Gwangju ' + d.get(s, s)
    if s in d: return d[s]
    for k, v in d.items():
        if k.startswith(s + ' '): return v.split(' · ')[0]
    if s == '세종': return 'Sejong'
    return rname(s)

def dataset():
    R = load(); N = load_names()
    for r in R:
        key = '%s|%s|%s' % (r['sido'], r['sgg'], r['name'])
        r['key'] = key; r['reg'] = SIDO[r['sido']]
        nm = N.get(key)
        if nm is None:
            base = re.sub(r'\(온천발견신고\)', '', r['name']).strip()
            short = len(re.sub(r'[^가-힣]', '', base)) <= 3 and '온천' not in base
            nm = dict(ko=base + ('온천' if short else ''), lat=rname(base), kind='d' if short else 'f')
            if short: nm['ko'] = base
        r['ko'] = nm['ko']; r['lat'] = nm['lat']; r['kind'] = nm['kind']
        r['city'] = city_en(r)
        r['nhs'] = key in NHS; r['hcity'] = key in CITY; r['natural'] = key in NATURAL
        r['link'] = LINK.get(key, '')
        r['use'] = r['V'] > 0
    return R

def ko_name(r):
    k = r['ko']
    if r['kind'] == 'd' and '온천' not in k:
        k = re.sub(r'^([^(]+?)\s*(\(.*\))$', r'\1온천\2', k) if '(' in k else k + '온천'
    return k

def disp_name(r, lang, U):
    if lang == 'ko': return ko_name(r)
    if r['kind'] == 'd':
        head, _, tail = r['lat'].partition(', ')
        return U['dname'].format(n=head) + ((', ' if lang not in ('ja', 'zh-Hant', 'zh-Hans') else '・') + tail if tail else '')
    return r['lat']

def fmt_k(v, lang):
    """이용객(천 명) → 언어별 표기"""
    n = int(round(v * 1000))
    if lang == 'ko':
        if n >= 10000: return ('%.1f' % (n / 10000)).rstrip('0').rstrip('.') + '만'
        return '{:,}'.format(n)
    if lang in ('ja', 'zh-Hant', 'zh-Hans'):
        u = '萬' if lang == 'zh-Hant' else '万'
        if n >= 10000: return ('%.1f' % (n / 10000)).rstrip('0').rstrip('.') + u
        return '{:,}'.format(n)
    if lang == 'vi': return '{:,}'.format(n).replace(',', '.')
    if lang == 'ru': return '{:,}'.format(n).replace(',', ' ')
    return '{:,}'.format(n)

def fmt_m(v_thousand, lang):
    """시·도 합계처럼 큰 수"""
    n = v_thousand * 1000
    if n < 100000: return fmt_k(v_thousand, lang)
    if lang == 'ko': return '{:,}'.format(int(round(n / 1e4))) + '만'
    if lang in ('ja', 'zh-Hans'): return '{:,}'.format(int(round(n / 1e4))) + '万'
    if lang == 'zh-Hant': return '{:,}'.format(int(round(n / 1e4))) + '萬'
    m = ('%.2f' % (n / 1e6)).rstrip('0').rstrip('.')
    if lang == 'ru': return m.replace('.', ',') + ' млн'
    if lang == 'vi': return m.replace('.', ',') + ' triệu'
    if lang == 'th': return m + ' ล้าน'
    return m + 'M'

def fnum(x, lang):
    s = ('%.2f' % x).rstrip('0').rstrip('.')
    return s.replace('.', ',') if lang in ('ru', 'vi') else s

# ───────────────────────── 틀(템플릿) ─────────────────────────
def lang_dir(d): return (d + '/') if d else ''
def url_of(d, path): return SITE + lang_dir(d) + path

def set_head(s, title, desc, url, og_img, alts_path, og_alt=None, hreflang_all=True):
    s = re.sub(r'<title>.*?</title>', '<title>%s</title>' % e(title), s, count=1, flags=re.S)
    for pat in (r'(<meta name="description" content=")[^"]*', r'(<meta property="og:description" content=")[^"]*', r'(<meta name="twitter:description" content=")[^"]*'):
        s = re.sub(pat, lambda m: m.group(1) + e(desc), s, count=1)
    for pat in (r'(<meta property="og:title" content=")[^"]*', r'(<meta name="twitter:title" content=")[^"]*'):
        s = re.sub(pat, lambda m: m.group(1) + e(title), s, count=1)
    s = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + url, s, count=1)
    s = re.sub(r'(<meta property="og:url" content=")[^"]*', lambda m: m.group(1) + url, s, count=1)
    for pat in (r'(<meta property="og:image" content=")[^"]*', r'(<meta name="twitter:image" content=")[^"]*'):
        s = re.sub(pat, lambda m: m.group(1) + og_img, s, count=1)
    if og_alt is not None:
        if 'og:image:alt' in s: s = re.sub(r'(<meta property="og:image:alt" content=")[^"]*', lambda m: m.group(1) + e(og_alt), s, count=1)
    # hreflang 묶음을 새로 쓴다
    s = re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*">\n?', '', s)
    alts = ''.join('<link rel="alternate" hreflang="%s" href="%s">\n' % (l, url_of(dd, alts_path)) for l, dd in LANGS)
    alts += '<link rel="alternate" hreflang="x-default" href="%s">\n' % url_of('', alts_path)
    s = re.sub(r'(<link rel="canonical" href="[^"]*">\n?)', lambda m: m.group(1) + alts, s, count=1)
    return s

CUR_D = ['']
def set_langpop(s, path, lang):
    """언어 고르기 메뉴를 이 페이지 주소로"""
    def fix(m):
        a = m.group(0)
        hl = re.search(r'hreflang="([^"]+)"', a).group(1)
        dd = dict(LANGS).get(hl, None)
        if dd is None: return a
        depth = '../../' if not CUR_D[0] else '../../../'
        href = depth + lang_dir(dd) + path
        a = re.sub(r'href="[^"]*"', 'href="%s"' % href, a, count=1)
        on = (hl == lang)
        a = re.sub(r'\s*class="on"', '', a); a = re.sub(r'\s*aria-current="page"', '', a)
        a = re.sub(r'\s*<span>✓</span>', '', a)
        if on:
            a = a.replace('role="menuitem"', 'role="menuitem"', 1)
            a = re.sub(r'(lang="[^"]+")', r'\1 class="on" aria-current="page"', a, count=1)
            a = a.replace('</a>', ' <span>✓</span></a>')
        return a
    blk = re.search(r'<div class="lang-pop" id="langPop"[^>]*>.*?</div>', s, re.S)
    if not blk: return s
    nb = re.sub(r'<a role="menuitem"[^>]*>.*?</a>', fix, blk.group(0), flags=re.S)
    return s[:blk.start()] + nb + s[blk.end():]

def set_ld(s, fn):
    def rep(m):
        try: d = json.loads(m.group(1))
        except Exception: return m.group(0)
        d = fn(d)
        if d is None: return ''
        return '<script type="application/ld+json">%s</script>' % json.dumps(d, ensure_ascii=False)
    return re.sub(r'<script type="application/ld\+json">(.*?)</script>', rep, s, flags=re.S)

# ───────────────────────── 아틀라스 ─────────────────────────
ATLAS_CSS = '''<style data-at>
  .at-hub{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin-top:22px}
  .at-hub a{display:block;border:1px solid var(--line);border-radius:16px;background:#fff;padding:16px 18px;color:var(--ink);text-decoration:none;position:relative;overflow:hidden}
  .at-hub a:hover{border-color:var(--blue)}
  .at-hub a.on{background:var(--blue-tint);border-color:#CFE2EE}
  .at-hub .eb{font-family:var(--mono);font-size:10.5px;letter-spacing:.14em;color:var(--blue)}
  .at-hub b{display:block;font-size:16.5px;line-height:1.35;margin-top:6px;word-break:keep-all}
  .at-hub span{display:block;font-size:13px;color:var(--mute);margin-top:6px;line-height:1.5}
  section.at-sec{padding:0;margin-top:46px}
  .at-sec{margin-top:46px}
  .at-sec > .sec-eyebrow{font-family:var(--mono);font-size:11px;letter-spacing:.16em;color:var(--blue)}
  .at-sec > h2{font-size:24px;margin-top:6px;line-height:1.3;word-break:keep-all}
  .at-sec > p.at-p{color:var(--mute);margin-top:8px;max-width:820px;font-size:15px;line-height:1.7}
  .at-bars{margin-top:18px;display:grid;gap:7px}
  .at-bar{display:grid;grid-template-columns:150px minmax(0,1fr) 92px;gap:12px;align-items:center;font-size:14px}
  .at-bar a{font-weight:700;color:var(--ink);text-decoration:none;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
  .at-bar a:hover{color:var(--blue)}
  .at-bar .tr{height:22px;background:var(--stone);border-radius:6px;overflow:hidden;position:relative}
  .at-bar .tr i{display:block;height:100%;background:linear-gradient(90deg,#9CC6DE,var(--blue));border-radius:6px}
  .at-bar .tr em{position:absolute;left:8px;top:2px;font-style:normal;font-family:var(--mono);font-size:11px;color:#fff;letter-spacing:.04em}
  .at-bar .tr em.out{color:var(--mute)}
  .at-bar .v{font-family:var(--mono);font-size:12.5px;text-align:right;color:var(--ink);font-weight:600}
  .at-two{display:grid;grid-template-columns:1fr 1fr;gap:18px;margin-top:18px}
  .at-two .hs2-hot li a small{display:inline;color:var(--mute);font-weight:400;margin-left:6px;font-size:12.5px}
  .hs2-hot.busy .bar i{background:linear-gradient(90deg,#9CC6DE,var(--blue))}
  .hs2-hot.busy .deg{color:var(--blue)}
  .at-stack{display:flex;height:30px;border-radius:8px;overflow:hidden;margin-top:16px;border:1px solid var(--line)}
  .at-stack i{display:block;height:100%}
  .at-legend{display:flex;flex-wrap:wrap;gap:8px 18px;margin-top:10px;font-size:13.5px}
  .at-legend span{display:inline-flex;gap:7px;align-items:center}
  .at-legend i{display:inline-block;width:12px;height:12px;border-radius:3px}
  .at-legend b{font-family:var(--mono);font-size:12px}
  .k-bicarb,.at-k span.k-bicarb{background:#5BA3C9}.k-chloride,.at-k span.k-chloride{background:#2C6E8F}.k-sulfate,.at-k span.k-sulfate{background:#D48A35}.k-none,.at-k span.k-none{background:#A9A49C}
  .at-wells{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:8px;margin-top:16px;align-items:end;height:150px}
  .at-wells div{display:flex;flex-direction:column;justify-content:flex-end;align-items:center;height:100%;gap:6px}
  .at-wells i{display:block;width:100%;border-radius:8px 8px 0 0;background:linear-gradient(180deg,#F2B880,#D9573B)}
  .at-wells b{font-family:var(--mono);font-size:12.5px}
  .at-wells span{font-size:12px;color:var(--mute);text-align:center}
  .at-wgrid{display:grid;grid-template-columns:1fr 1fr;gap:18px;margin-top:6px}
  .at-wbox{border:1px solid var(--line);border-radius:18px;background:#fff;padding:18px 20px}
  .at-wbox h3{font-size:17px}
  .at-wbox p{font-size:13.5px;color:var(--mute);margin-top:8px;line-height:1.6}
  .at-wbox a{color:var(--blue);font-weight:700}
  .at-ctl{position:sticky;top:64px;z-index:6;background:rgba(255,255,255,.96);backdrop-filter:blur(6px);padding:12px 0 10px;margin-top:14px;border-bottom:1px solid var(--line)}
  .at-ctl .rx-row{gap:8px}
  .at-ctl .rx-chips{margin-top:10px;overflow-x:auto;flex-wrap:nowrap;padding-bottom:2px;scrollbar-width:thin}
  .at-ctl .ctab{font-family:var(--sans);letter-spacing:0;font-size:13px;padding:7px 13px;color:var(--ink)}
  .at-ctl .ctab[aria-pressed=true]{background:var(--ink);border-color:var(--ink);color:#fff}
  .at-count{font-family:var(--mono);font-size:11px;letter-spacing:.12em;color:var(--mute);margin-top:14px}
  .at-list{list-style:none;margin:10px 0 0;padding:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
  .at-r{display:grid;grid-template-columns:74px minmax(0,1fr);gap:14px;border:1px solid var(--line);border-radius:16px;background:#fff;padding:14px 16px;scroll-margin-top:200px}
  .at-r[hidden]{display:none}
  .at-t{border-radius:12px;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:8px 4px;min-height:74px;color:#7A2E12}
  .at-t b{font-family:var(--serif);font-size:24px;line-height:1}
  .at-t span{font-family:var(--mono);font-size:10px;letter-spacing:.08em;margin-top:5px;opacity:.85;text-align:center;line-height:1.25}
  .at-r h3{font-size:16.5px;line-height:1.35;word-break:keep-all}
  .at-r h3 span{font-family:var(--serif);color:var(--blue);font-weight:600;font-size:14.5px;margin-left:4px}
  .at-c{font-size:13px;color:var(--mute);margin-top:3px}
  .at-k{display:flex;flex-wrap:wrap;gap:5px;margin-top:8px}
  .at-k span{font-size:11.5px;border-radius:99px;padding:3px 9px;background:var(--stone);color:var(--ink);white-space:nowrap}
  .at-k span.ty{color:#fff}
  .at-k span.nhs{background:#FDEBD8;color:#9A4A0F}
  .at-k span.hc{background:var(--blue-tint);color:var(--blue-deep)}
  .at-k span.nf{background:#E3F4EA;color:#1C6B3E}
  .at-f{display:flex;flex-wrap:wrap;gap:6px 14px;margin-top:9px;font-size:13px;align-items:center}
  .at-f .vv{font-family:var(--mono);font-size:12px;color:var(--ink)}
  .at-f .vv small{color:var(--mute);font-family:var(--sans);font-size:12px;margin-left:4px}
  .at-f a{color:var(--blue);font-weight:700;text-decoration:none}
  .at-f a:hover{text-decoration:underline}
  .at-more{margin-top:30px;border:1px solid var(--line);border-radius:16px;background:#fff}
  .at-more summary{display:block;cursor:pointer;padding:16px 18px;font-weight:700;font-size:16px;list-style:none}
  .at-more summary::-webkit-details-marker{display:none}
  .at-more summary::after{content:'＋';float:right;color:var(--blue)}
  .at-more[open] summary::after{content:'－'}
  .at-more summary small{display:block;font-weight:400;color:var(--mute);font-size:13.5px;margin-top:4px;line-height:1.55}
  .at-tbl{overflow-x:auto;padding:0 18px 18px}
  .at-tbl table{width:100%;border-collapse:collapse;font-size:13px;min-width:560px}
  .at-tbl th,.at-tbl td{text-align:left;padding:7px 8px;border-bottom:1px solid var(--line);vertical-align:top}
  .at-tbl th{font-family:var(--mono);font-size:10.5px;letter-spacing:.1em;color:var(--mute);font-weight:600}
  .at-tbl td.n{font-family:var(--mono);white-space:nowrap}
  .at-tbl tr.rg td{background:var(--stone);font-weight:700;font-size:12.5px}
  .at-src{font-size:13px;color:var(--mute);margin-top:10px;line-height:1.7}
  .at-src a{color:var(--blue)}
  @media (max-width:900px){.at-list{grid-template-columns:1fr}.at-two,.at-wgrid{grid-template-columns:1fr}}
  @media (max-width:700px){.at-hub{grid-template-columns:1fr}.at-bar{grid-template-columns:96px minmax(0,1fr) 74px;gap:8px;font-size:13px}.hs2-facts.at-f5{grid-template-columns:repeat(2,minmax(0,1fr))}.at-ctl{top:56px}}
</style>'''

ATLAS_JS = '''<script>
(function(){var L=document.getElementById('atList');if(!L)return;var items=[].slice.call(L.children),q=document.getElementById('atQ'),rg=document.getElementById('atR'),so=document.getElementById('atS'),cnt=document.getElementById('atN'),none=document.getElementById('atNone'),chips=[].slice.call(document.querySelectorAll('[data-atf]')),f='all';
function norm(s){return(s||'').toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g,'')}
function run(){var w=norm(q.value).trim(),r=rg.value,n=0;items.forEach(function(it){var ok=(r==='all'||it.dataset.r===r)&&(f==='all'||(' '+it.dataset.f+' ').indexOf(' '+f+' ')>=0)&&(!w||norm(it.dataset.s).indexOf(w)>=0);it.hidden=!ok;if(ok)n++;});cnt.textContent=cnt.dataset.t.replace('{n}',n);none.hidden=n>0;}
function sort(){var k=so.value;items.sort(function(a,b){if(k==='name')return a.dataset.o.localeCompare(b.dataset.o);var x=parseFloat(b.dataset[k]||-1),y=parseFloat(a.dataset[k]||-1);return x-y;});items.forEach(function(it){L.appendChild(it)});}
chips.forEach(function(c){c.addEventListener('click',function(){f=c.dataset.atf;chips.forEach(function(d){d.setAttribute('aria-pressed',d===c)});run();});});
document.querySelectorAll('[data-atr]').forEach(function(a){a.addEventListener('click',function(){rg.value=a.dataset.atr;run();});});q.addEventListener('input',run);rg.addEventListener('change',run);so.addEventListener('change',function(){sort();run();});
var h=location.hash.slice(1);if(h.indexOf('r-')===0){var v=h.slice(2);if(rg.querySelector('option[value="'+v+'"]')){rg.value=v;}}
run();})();
</script>'''

def temp_style(t):
    if t is None: return 'background:#EFEDE9;color:var(--mute)'
    x = max(0.0, min(1.0, (t - 25) / 45.0))
    # 25°C 옅은 살구 → 70°C 짙은 주황
    def mix(a, b): return int(a + (b - a) * x)
    c1 = (mix(0xFB, 0xF2), mix(0xEF, 0x9A), mix(0xE6, 0x6A)); c2 = (mix(0xF6, 0xD9), mix(0xDE, 0x57), mix(0xC8, 0x3B))
    fg = '#fff' if x > 0.55 else '#7A2E12'
    return 'background:linear-gradient(160deg,#%02X%02X%02X,#%02X%02X%02X);color:%s' % (c1 + c2 + (fg,))

def flags(r):
    f = [r['type'] or 'none']
    if r['T'] and r['T'] >= 40: f.append('hot40')
    if r['PH'] and r['PH'] >= 9: f.append('ph9')
    if r['sulfur']: f.append('sulfur')
    if r['co2']: f.append('co2')
    if r['nhs']: f.append('nhs')
    if r['hcity']: f.append('hcity')
    if r['natural']: f.append('natural')
    if r['silica']: f.append('silica')
    return f

def naver(r):
    q = ko_name(r) if r['kind'] == 'd' else re.sub(r'\(.*?\)', '', r['ko']).strip()
    city = re.sub(r'(시|군|구)$', '', r['sgg']) if r['sido'] not in ('서울', '부산', '대구', '인천', '광주', '대전', '울산') else r['sido']
    return 'https://map.naver.com/p/search/' + urllib.parse.quote('%s %s' % (q, city))

def card(r, lang, U, regl, root):
    name = disp_name(r, lang, U)
    h3 = e(name) if lang == 'ko' else '%s <span lang="ko">%s</span>' % (e(name), e(ko_name(r)))
    city = (r['sgg'] if lang == 'ko' else r['city'])
    city_line = '%s · %s' % (city, regl[r['reg']]) if not (lang == 'ko' and r['sido'] == '세종') else regl[r['reg']]
    if lang == 'ko': city_line = '%s %s' % (r['sido'], r['sgg']) if r['sido'] != '세종' else '세종'
    t = r['T']
    temp = ('<b>%s</b><span>°C<br>%s</span>' % (fnum(t, lang), e(U['at_src']))) if t else '<b>–</b><span>%s</span>' % e(U['no_t'])
    ks = []
    ty = r['type'] or 'none'
    ks.append('<span class="ty k-%s">%s</span>' % (ty, e(U['types'][ty])))
    for fl in ('sulfur', 'co2', 'silica'):
        if r[fl]: ks.append('<span>%s</span>' % e(U['extra'][fl]))
    if r['PH']: ks.append('<span>pH %s</span>' % e(r['ph'].replace('~', '–') if '–' in r['ph'] or '~' in r['ph'] else fnum(r['PH'], 'en')))
    if r['nhs']: ks.append('<span class="nhs">%s</span>' % e(U['tags']['nhs']))
    if r['hcity']: ks.append('<span class="hc">%s</span>' % e(U['tags']['hcity']))
    if r['natural']: ks.append('<span class="nf">%s</span>' % e(U['tags']['natural']))
    cs = re.sub(r'\s*(유황|탄산|실리카|철)\s*', ' ', r['chem']).strip()
    chem = '<span title="%s">%s</span>' % (e(U['chem_t']), e(cs)) if re.search(r'[A-Z]', cs) else ''
    if chem: ks.insert(1, chem)
    links = ['<a href="%s" target="_blank" rel="noopener" data-an="atlas-map:%s">%s</a>' % (e(naver(r)), e(r['lat']), e(U['map']))]
    if r['link']: links.append('<a href="%s%s">%s</a>' % (root, r['link'], e(U['more'])))
    vv = '<span class="vv">%s<small>%s</small></span>' % (e(fmt_k(r['V'], lang)), e(U['visits']))
    search = ' '.join([r['lat'], ko_name(r), r['ko'], r['name'], r['city'], r['sgg'], r['sido'], regl[r['reg']], name])
    return ('<li class="at-r" id="%s" data-r="%s" data-f="%s" data-temp="%s" data-v="%s" data-ph="%s" data-o="%s" data-s="%s">'
            '<div class="at-t" style="%s">%s</div><div><h3>%s</h3><div class="at-c">%s</div><div class="at-k">%s</div>'
            '<div class="at-f">%s%s</div></div></li>'
            % (anchor(r), r['reg'], ' '.join(flags(r)), t or '', r['V'], r['PH'] or '', e(name.lower() if lang != 'ko' else ko_name(r)), e(search),
               temp_style(t), temp, h3, e(city_line), ''.join(ks), vv, ''.join(links)))

def anchor(r):
    s = re.sub(r'[^a-z0-9]+', '-', (r['lat'] + ' ' + r['city']).lower()).strip('-')
    return 'hs-' + s[:60]

def build_atlas(lang, d, tpl, U, R, regl, rorder, hs_name, root):
    url = url_of(d, 'baths/%s/' % ATLAS)
    use = [r for r in R if r['use']]; rest = [r for r in R if not r['use']]
    T_use = [r['T'] for r in use if r['T']]
    st = dict(n_use=len(use), hot40=sum(1 for t in T_use if t >= 40), median=statistics.median(T_use))
    s = tpl
    title = U['title'].format(n=st['n_use']); desc = U['desc'].format(n=st['n_use'])
    s = set_head(s, title, desc, url, SITE + 'og/%sbaths-%s.jpg' % (lang_dir(d).replace('/', '-'), ATLAS), 'baths/%s/' % ATLAS, og_alt=U['h1'].format(n=st['n_use']))
    s = set_langpop(s, 'baths/%s/' % ATLAS, lang)
    # 머리글
    s = re.sub(r'(<nav class="crumbs"[^>]*>(?:(?!</nav>).)*)<span>[^<]*</span>(</nav>)',
               lambda m: m.group(1) + '<a href="%sbaths/hot-springs/">%s</a><span>›</span><span>%s</span>' % (root, e(hs_name), e(U['crumb'])) + m.group(2), s, count=1, flags=re.S)
    s = re.sub(r'(<header class="g-head">.*?<div class="eyebrow">)(.*?)(</div><h1>).*?(</h1><p class="lede">).*?(</p>)',
               lambda m: m.group(1) + e(U['eyebrow']) + m.group(3) + e(U['h1'].format(n=st['n_use'])) + m.group(4) + e(U['lede'].format(n=st['n_use'])) + m.group(5), s, count=1, flags=re.S)
    # ── 본문
    F = U['facts']
    facts = [(fmt_m(NATIONAL['visits'], lang), F['visits']), (str(st['n_use']), F['areas']), (str(st['hot40']), F['hot40']),
             ('%s°C' % fnum(st['median'], lang), F['median']), (str(NATIONAL['biz']), F['biz'])]
    facts_h = '<div class="hs2-facts at-f5">%s</div>' % ''.join('<div class="hs2-fact"><b>%s</b><span>%s</span></div>' % (e(a), e(b)) for a, b in facts)
    hub = hub_tiles(U, root, 'atlas')
    # 권역별 막대
    agg = {}
    for sd, (cnt_found, fac, vis) in SUMMARY.items():
        g = agg.setdefault(SIDO[sd], [0, 0, 0]); g[0] += vis; g[2] += cnt_found
    for r in use: agg[r['reg']][1] += 1
    mx = max(v[0] for v in agg.values())
    bars = []
    for reg, (vis, nuse, nfound) in sorted(agg.items(), key=lambda x: -x[1][0]):
        w = max(1.5, vis / mx * 100)
        lab = U['bar_n'].format(n=nuse)
        em = ('<em>%s</em>' % e(lab)) if w >= 28 else ('<em class="out" style="left:calc(%.1f%% + 8px)">%s</em>' % (w, e(lab)))
        bars.append('<div class="at-bar"><a href="#all" data-atr="%s">%s</a><div class="tr"><i style="width:%.1f%%"></i>%s</div><div class="v">%s</div></div>'
                    % (reg, e(regl[reg]), w, em, e(fmt_m(vis, lang))))
    region_sec = ('<section class="at-sec" id="regions"><div class="sec-eyebrow">%s</div><h2>%s</h2><p class="at-p">%s</p><div class="at-bars">%s</div></section>'
                  % (e(U['reg_eb']), e(U['reg_h']), e(U['reg_p']), ''.join(bars)))
    # 가장 뜨거운 곳 / 가장 붐빈 곳
    def toplist(rows, key, cls, val):
        mxv = max(key(r) for r in rows)
        li = []
        for r in rows:
            nm = disp_name(r, lang, U); city = r['sgg'] if lang == 'ko' else r['city']
            li.append('<li><a href="#%s">%s<small>%s</small></a><span class="deg">%s</span><span class="bar"><i style="width:%d%%"></i></span></li>'
                      % (anchor(r), e(nm), e(city), e(val(r)), max(4, int(key(r) / mxv * 98))))
        return '<ol>%s</ol>' % ''.join(li)
    hot = sorted([r for r in use if r['T']], key=lambda r: -r['T'])[:10]
    busy = sorted(use, key=lambda r: -r['V'])[:10]
    two = ('<div class="at-two"><div class="hs2-hot"><h2>%s</h2>%s<small>%s</small></div><div class="hs2-hot busy"><h2>%s</h2>%s<small>%s</small></div></div>'
           % (e(U['hot_h']), toplist(hot, lambda r: r['T'], '', lambda r: '%s°C' % fnum(r['T'], lang)), e(U['hot_small']),
              e(U['busy_h']), toplist(busy, lambda r: r['V'], 'busy', lambda r: fmt_k(r['V'], lang)), e(U['busy_small'])))
    top_sec = '<section class="at-sec" id="top"><div class="sec-eyebrow">%s</div><h2>%s</h2>%s</section>' % (e(U['top_eb']), e(U['top_h']), two)
    # 수질·수온 분포
    from collections import Counter
    tc = Counter(r['type'] or 'none' for r in use)
    order = ['bicarb', 'chloride', 'sulfate', 'none']
    stack = ''.join('<i class="k-%s" style="width:%.2f%%" title="%s %d"></i>' % (k, tc[k] / len(use) * 100, e(U['types'][k]), tc[k]) for k in order if tc[k])
    legend = ''.join('<span><i class="k-%s"></i>%s <b>%d</b></span>' % (k, e(U['types'][k]), tc[k]) for k in order if tc[k])
    wells = [(615, '25–30°C'), (189, '30–35°C'), (71, '35–40°C'), (65, '40–45°C'), (171, '45°C+')]
    wmx = max(w for w, _ in wells)
    wcols = ''.join('<div><b>%d</b><i style="height:%d%%"></i><span>%s</span></div>' % (w, max(4, int(w / wmx * 80)), e(l)) for w, l in wells)
    water_sec = ('<section class="at-sec" id="water"><div class="sec-eyebrow">%s</div><h2>%s</h2><div class="at-wgrid">'
                 '<div class="at-wbox"><h3>%s</h3><div class="at-stack">%s</div><div class="at-legend">%s</div><p>%s</p></div>'
                 '<div class="at-wbox"><h3>%s</h3><div class="at-wells">%s</div><p>%s</p></div></div></section>'
                 % (e(U['water_eb']), e(U['water_h']), e(U['types_h'].format(n=len(use))), stack, legend,
                    U['types_p'].replace('{guide}', '%sguide/hot-spring-water/' % root),
                    e(U['wells_h']), wcols, e(U['wells_p'])))
    # 찾아보기(카드 목록)
    order_regs = [x for x in rorder if any(r['reg'] == x for r in use)]
    opts = '<option value="all">%s</option>' % e(U['all_regions']) + ''.join('<option value="%s">%s</option>' % (x, e(regl[x])) for x in order_regs)
    chips = [('all', U['chips']['all'])] + [(k, U['chips'][k]) for k in ('hot40', 'chloride', 'sulfate', 'bicarb', 'sulfur', 'co2', 'ph9', 'nhs', 'hcity')]
    chip_h = ''.join('<button type="button" class="ctab" data-atf="%s" aria-pressed="%s">%s</button>' % (k, 'true' if k == 'all' else 'false', e(v)) for k, v in chips)
    ctl = ('<div class="at-ctl"><div class="rx-row"><input type="search" id="atQ" placeholder="%s" aria-label="%s" autocomplete="off">'
           '<select id="atR" aria-label="%s">%s</select><select id="atS" aria-label="%s"><option value="temp">%s</option><option value="v">%s</option><option value="ph">%s</option><option value="name">%s</option></select></div>'
           '<div class="rx-chips" role="group" aria-label="%s">%s</div></div>'
           % (e(U['search_ph']), e(U['search_ph']), e(U['all_regions']), opts, e(U['sort_l']), e(U['sort']['temp']), e(U['sort']['v']), e(U['sort']['ph']), e(U['sort']['name']),
              e(U['filter_l']), chip_h))
    rows = sorted(use, key=lambda r: -(r['T'] or 0))
    seen = set()
    for r in rows:   # 같은 앵커가 겹치지 않게
        a = anchor(r); i = 2
        while a in seen: r['lat'] = r['lat']; a = anchor(r) + '-%d' % i; i += 1
        seen.add(a); r['_a'] = a
    lis = ''.join(card(r, lang, U, regl, root).replace('id="%s"' % anchor(r), 'id="%s"' % r['_a'], 1) for r in rows)
    ex_sec = ('<section class="at-sec" id="all"><div class="sec-eyebrow">%s</div><h2>%s</h2><p class="at-p">%s</p>%s'
              '<div class="at-count" id="atN" data-t="%s" aria-live="polite">%s</div><ul class="at-list" id="atList">%s</ul>'
              '<div class="rx-none" id="atNone" hidden>%s</div></section>'
              % (e(U['ex_eb']), e(U['ex_h'].format(n=len(use))), e(U['ex_p']), ctl, e(U['count']), e(U['count'].replace('{n}', str(len(use)))), lis, e(U['none'])))
    # 아직 이용객이 없는 곳(접어 둠)
    trs = []
    for reg in rorder:
        rr = sorted([r for r in rest if r['reg'] == reg], key=lambda r: -(r['T'] or 0))
        if not rr: continue
        trs.append('<tr class="rg"><td colspan="5">%s</td></tr>' % e(regl[reg]))
        for r in rr:
            nm = disp_name(r, lang, U) if lang != 'ko' else ko_name(r)
            disc = U['disc'] if '온천발견신고' in r['name'] else ''
            trs.append('<tr><td>%s%s%s</td><td>%s</td><td class="n">%s</td><td>%s</td><td class="n">%s</td></tr>'
                       % (e(nm), '' if lang == 'ko' else ' <span lang="ko" style="color:var(--mute)">%s</span>' % e(ko_name(r)),
                          (' <small style="color:var(--mute)">· %s</small>' % e(disc)) if disc else '',
                          e(r['sgg'] if lang == 'ko' else r['city']), ('%s°C' % fnum(r['T'], lang)) if r['T'] else '–',
                          e(U['types'][r['type'] or 'none']), e(fnum(r['PH'], 'en')) if r['PH'] else '–'))
    more = ('<details class="at-more" id="not-open"><summary>%s<small>%s</small></summary><div class="at-tbl"><table><thead><tr><th>%s</th><th>%s</th><th>%s</th><th>%s</th><th>pH</th></tr></thead><tbody>%s</tbody></table></div></details>'
            % (e(U['rest_h'].format(n=len(rest))), e(U['rest_p']), e(U['cols'][0]), e(U['cols'][1]), e(U['cols'][2]), e(U['cols'][3]), ''.join(trs)))
    # 방법·출처
    meth = ('<section class="at-sec" id="method"><div class="sec-eyebrow">%s</div><h2>%s</h2><div class="rx-note" style="color:var(--ink)">%s</div>'
            '<p class="at-src">%s</p></section>'
            % (e(U['m_eb']), e(U['m_h']), ''.join('<p style="margin-top:%dpx">%s</p>' % (0 if i == 0 else 8, x) for i, x in enumerate(U['method'])),
               U['src'].replace('{report}', REPORT_URL).replace('{mois}', MOIS_URL)))
    main = ('<!--onsen:main-->' + ATLAS_CSS + facts_h + hub + region_sec + top_sec + water_sec + ex_sec + more + meth + ATLAS_JS + '<!--/onsen:main-->')
    a = s.index('<div class="hs2-facts">'); b = s.index('<h2 class="rx-d" style="border:0;margin-top:44px">')
    s = s[:a] + main + s[b:]
    s = re.sub(r'<!--cat:themes-->.*?<!--cat:/themes-->', '', s, flags=re.S)
    s = re.sub(r'<!--onsen:hub-->.*?<!--/onsen:hub-->', '', s, flags=re.S)
    # 구조화 데이터
    def ld(dct):
        t = dct.get('@type')
        if t == 'CollectionPage':
            dct.update(name=U['h1'].format(n=st['n_use']), url=url, description=desc)
            dct['dateModified'] = TODAY
        elif t == 'BreadcrumbList':
            it = dct['itemListElement']
            it[-1] = {'@type': 'ListItem', 'position': len(it), 'name': hs_name, 'item': url_of(d, 'baths/hot-springs/')}
            it.append({'@type': 'ListItem', 'position': len(it) + 1, 'name': U['crumb'], 'item': url})
        elif t == 'ItemList':
            dct['name'] = U['busy_h']; dct['numberOfItems'] = 20
            lst = []
            for i, r in enumerate(sorted(use, key=lambda r: -r['V'])[:20]):
                lst.append({'@type': 'ListItem', 'position': i + 1, 'item': {
                    '@type': 'TouristAttraction', 'name': ('%s %s' % (disp_name(r, lang, U), ko_name(r))) if lang != 'ko' else ko_name(r),
                    'url': url + '#' + r['_a'], 'address': {'@type': 'PostalAddress', 'addressRegion': regl[r['reg']], 'addressLocality': r['city'] if lang != 'ko' else r['sgg'], 'addressCountry': 'KR'}}})
            dct['itemListElement'] = lst
        return dct
    s = set_ld(s, ld)
    dataset_ld = {'@context': 'https://schema.org', '@type': 'Dataset', 'name': U['ds_name'], 'description': U['ds_desc'].format(n=st['n_use']),
                  'url': url, 'inLanguage': lang, 'temporalCoverage': '2025', 'spatialCoverage': {'@type': 'Place', 'name': 'South Korea'},
                  'creator': {'@type': 'Organization', 'name': 'HANTANG', 'url': SITE},
                  'isBasedOn': REPORT_URL, 'dateModified': TODAY,
                  'variableMeasured': [U['vm'][0], U['vm'][1], U['vm'][2], U['vm'][3]]}
    s = s.replace('</head>', '<script type="application/ld+json">%s</script>\n</head>' % json.dumps(dataset_ld, ensure_ascii=False), 1)
    return s

def hub_tiles(U, root, cur):
    H = U['hub']
    items = [('atlas', '%sbaths/%s/' % (root, ATLAS)), ('water', '%sguide/hot-spring-water/' % root), ('trips', '%sguide/hot-spring-trips/' % root)]
    return '<div class="at-hub">%s</div>' % ''.join(
        '<a href="%s"%s><div class="eb">%s</div><b>%s</b><span>%s</span></a>' % (href, ' class="on" aria-current="page"' if k == cur else '', e(H[k][0]), e(H[k][1]), e(H[k][2]))
        for k, href in items)

def patch_hotsprings(s, U, root):
    s = re.sub(r'<!--onsen:hub-->.*?<!--/onsen:hub-->', '', s, flags=re.S)
    css = re.search(r'<style data-at>.*?</style>', ATLAS_CSS, re.S).group(0)
    css = '<style data-at-hub>' + '\n'.join(l for l in css.split('\n') if l.strip().startswith('.at-hub')) + '\n@media (max-width:700px){.at-hub{grid-template-columns:1fr}}</style>'
    blk = '<!--onsen:hub-->%s<div style="margin-top:22px"><div style="font-family:var(--mono);font-size:11px;letter-spacing:.16em;color:var(--blue)">%s</div>%s</div><!--/onsen:hub-->' % (
        css, e(U['hub_eb']), hub_tiles(U, root, None).replace('margin-top:22px', ''))
    i = s.find('<div class="hs2-lead">')
    if i < 0: print('!! 온천 지도에서 넣을 자리를 못 찾음'); return s
    return s[:i] + blk + s[i:]

# ───────────────────────── 가이드 ─────────────────────────
GUIDE_CSS = '''<style data-og>
  .prose .og-tbl{overflow-x:auto;margin:18px 0}
  .prose .og-tbl table{margin:0}
  .og-box{border:1px solid var(--line);border-radius:16px;background:var(--stone);padding:16px 18px;margin:22px 0}
  .og-box h3{font-size:16px;margin:0 0 6px}
  .og-box p{margin:6px 0 0}
  .og-trip{border:1px solid var(--line);border-radius:16px;background:#fff;padding:16px 18px;margin:16px 0}
  .og-trip h3{margin:0;font-size:18px}
  .og-trip h3 span{font-family:var(--serif);color:var(--blue);font-weight:600;font-size:15px;margin-left:6px}
  .og-trip .og-m{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0 2px}
  .og-trip .og-m span{font-size:12px;border-radius:99px;padding:3px 10px;background:var(--stone)}
  .og-trip .og-m span.t{background:#FBE3D3;color:#7A2E12;font-family:var(--mono);font-weight:700}
  .og-trip dl{display:grid;grid-template-columns:auto minmax(0,1fr);gap:4px 12px;margin:10px 0 0;font-size:14.5px}
  .og-trip dt{font-weight:700;color:var(--blue);white-space:nowrap}
  .og-trip dd{margin:0}
  .og-hub{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;margin:22px 0}
  .og-hub a{display:block;border:1px solid var(--line);border-radius:14px;padding:12px 14px;background:#fff;text-decoration:none!important;color:var(--ink)!important}
  .og-hub a b{display:block;font-size:14.5px;line-height:1.35}
  .og-hub a span{display:block;font-size:12.5px;color:var(--mute);margin-top:4px;line-height:1.45}
  .og-hub a:hover{border-color:var(--blue)}
  @media (max-width:640px){.og-hub{grid-template-columns:1fr}.og-trip dl{grid-template-columns:1fr}.og-trip dt{margin-top:6px}}
</style>'''

def read_guide(slug, lang):
    p = os.path.join(HERE, 'guides', slug, CODE[lang] + '.html')
    raw = open(p, encoding='utf-8').read()
    m = re.match(r'\s*<!--meta\s*(\{.*?\})\s*-->\s*', raw, re.S)
    meta = json.loads(m.group(1)); body = raw[m.end():]
    return meta, body

def build_guide(slug, lang, d, tpl, U, stats):
    meta, body = read_guide(slug, lang)
    for k, v in stats.items(): body = body.replace('{{%s}}' % k, str(v))
    root = '../../'
    body = body.replace('{{HUB}}', '<div class="og-hub">%s</div>' % ''.join(
        '<a href="%s"><b>%s</b><span>%s</span></a>' % (href, e(U['hub'][k][1]), e(U['hub'][k][2]))
        for k, href in [('atlas', '%sbaths/%s/' % (root, ATLAS)), ('water' if slug != 'hot-spring-water' else 'trips', '%sguide/%s/' % (root, 'hot-spring-water' if slug != 'hot-spring-water' else 'hot-spring-trips')), ('map', '%sbaths/hot-springs/' % root)]))
    url = url_of(d, 'guide/%s/' % slug)
    s = tpl
    s = set_head(s, meta['title'], meta['desc'], url, SITE + 'og/%sguide-%s.jpg' % (lang_dir(d).replace('/', '-'), slug), 'guide/%s/' % slug)
    s = set_langpop(s, 'guide/%s/' % slug, lang)
    # 머리글
    s = re.sub(r'(<nav class="crumbs"[^>]*>(?:(?!</nav>).)*)<span>[^<]*</span>(</nav>)', lambda m: m.group(1) + '<span>%s</span>' % e(meta['eyebrow']) + m.group(2), s, count=1, flags=re.S)
    s = re.sub(r'(<header class="g-head">.*?<div class="eyebrow">)(.*?)(</div>\s*<h1>).*?(</h1>\s*<p class="lede">).*?(</p>)',
               lambda m: m.group(1) + e(meta['eyebrow']) + m.group(3) + e(meta['h1']) + m.group(4) + e(meta['lede']) + m.group(5), s, count=1, flags=re.S)
    s = re.sub(r'(<div class="g-meta">)(.*?)(</div>)', lambda m: m.group(1) + meta['gmeta'].replace('{date}', TODAY) + m.group(3), s, count=1, flags=re.S)
    # 목차
    toc = ''.join('<a href="#%s">%s</a>' % (m.group(1), txt(m.group(2))) for m in re.finditer(r'<h2 id="([^"]+)">(.*?)</h2>', body, re.S))
    s = re.sub(r'(<aside class="toc"[^>]*>\s*<h5>[^<]*</h5>).*?(<a class="toc-all")', lambda m: m.group(1) + '\n    ' + toc + '\n    ' + m.group(2), s, count=1, flags=re.S)
    # 본문·출처
    s = re.sub(r'(<article class="prose">).*?(</article>)', lambda m: m.group(1) + '\n' + GUIDE_CSS + body.strip() + '\n    ' + m.group(2), s, count=1, flags=re.S)
    srcs = ''.join('<li><a href="%s">%s</a> — %s</li>\n' % (e(u), e(t), e(w)) for t, u, w in meta['sources'])
    s = re.sub(r'(<section class="src"><h2>)(.*?)(</h2><ol>).*?(</ol></section>)', lambda m: m.group(1) + m.group(2) + m.group(3) + '\n' + srcs + m.group(4), s, count=1, flags=re.S)
    s = s.replace('data-target="guide:hot-springs"', 'data-target="guide:%s"' % slug).replace('data-target="guide:oncheon"', 'data-target="guide:%s"' % slug)
    def ld(dct):
        t = dct.get('@type')
        if t == 'Article':
            dct.update(headline=meta['h1'], description=meta['desc'], inLanguage=lang, dateModified=TODAY, mainEntityOfPage=url)
            dct['image'] = SITE + 'og/%sguide-%s.jpg' % (lang_dir(d).replace('/', '-'), slug)
        elif t == 'BreadcrumbList':
            dct['itemListElement'][-1]['name'] = meta['h1']; dct['itemListElement'][-1]['item'] = url
        elif t == 'FAQPage':
            return None
        return dct
    s = set_ld(s, ld)
    if meta.get('faq'):
        faq = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in meta['faq']]}
        s = s.replace('</head>', '<script type="application/ld+json">%s</script>\n</head>' % json.dumps(faq, ensure_ascii=False), 1)
    return s, meta

def gi_prefix(d): return '../' if not d else '../../%s/' % d
def patch_guide_index(s, lang, d, cards):
    s = re.sub(r'<!--onsen:gcard-->.*?<!--/onsen:gcard-->', '', s, flags=re.S)
    key = 'href="%sguide/%s/"' % (gi_prefix(d), 'oncheon' if lang == 'ko' else 'hot-springs')
    i = s.find(key)
    if i < 0: print('!! 가이드 목록에서 온천 카드를 못 찾음', lang); return s
    j = s.find('</a>', i) + 4
    return s[:j] + '<!--onsen:gcard-->' + cards + '<!--/onsen:gcard-->' + s[j:]

ICON = ('<svg width="30" height="30" viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M4 15.5c0 3 3.6 5 8 5s8-2 8-5" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/>'
        '<path d="M7.5 12c-1.4-1.6 1.4-2.6 0-4.4M12 12c-1.4-1.6 1.4-2.6 0-4.4M16.5 12c-1.4-1.6 1.4-2.6 0-4.4" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/></svg>')

NUSE = [0]
def gcards(lang, d, metas, U):
    pre = gi_prefix(d) + 'guide/'
    out = []
    for slug in GUIDES:
        m = metas[slug]
        out.append('<a class="art rv" href="%s%s/"><div class="art-thumb">%s</div><div class="art-body"><div class="art-tag">%s</div><h4>%s</h4><p>%s</p><div class="rt">%s</div></div></a>'
                   % (pre, slug, ICON, e(m['eyebrow']), e(m['h1']), e(m['card']), e(m['rt'])))
    apre = gi_prefix(d) + 'baths/'
    out.append('<a class="art rv" href="%s%s/"><div class="art-thumb">%s</div><div class="art-body"><div class="art-tag">%s</div><h4>%s</h4><p>%s</p><div class="rt">%s</div></div></a>'
               % (apre, ATLAS, ICON, e(U['eyebrow']), e(U['gcard_h'].format(n=NUSE[0])), e(U['gcard_p']), e(U['gcard_rt'])))
    return ''.join(out)

# ───────────────────────── 공유 그림 ─────────────────────────
def make_og(lang, tag, title, desc, out):
    import importlib.util
    spec = importlib.util.spec_from_file_location('jb', os.path.join(ROOT, 'tools', 'journal', 'build.py'))
    jb = importlib.util.module_from_spec(spec)
    old = sys.argv; sys.argv = [old[0]]
    try: spec.loader.exec_module(jb)
    finally: sys.argv = old
    ff = jb.find_font
    def find_font(names):
        r = ff(names)
        if names and names[0] == 'NotoSansCJK-Bold.ttc' and (not r or not r.endswith('.ttc')):
            r = ff(['NotoSansCJK-Black.ttc']) or r
        return r
    jb.find_font = find_font
    if lang == 'ko':
        # 저널 도구에는 한국어 글꼴 설정이 없어 일본어 설정(같은 Noto CJK 파일)에 한국어 글꼴 번호를 넣어 쓴다
        from PIL import ImageFont
        orig = ImageFont.truetype
        def tt(path, size, index=0, **kw):
            if path.endswith('.ttc') and 'CJK' in path: index = 1
            return orig(path, size, index=index, **kw)
        ImageFont.truetype = tt
        try: jb.make_og('ja', tag, title, desc, out)
        finally: ImageFont.truetype = orig
    else:
        jb.make_og(CODE[lang] if CODE[lang] in ('ja', 'zh-hans', 'zh-hant', 'vi', 'th', 'ru') else 'en', tag, title, desc, out)

# ───────────────────────── sitemap · llms ─────────────────────────
def sitemap(x, paths, changed_urls):
    for path in paths:
        for lang, d in LANGS:
            u = url_of(d, path)
            alts = ''.join('\n    <xhtml:link rel="alternate" hreflang="%s" href="%s"/>' % (l2, url_of(d2, path)) for l2, d2 in LANGS)
            alts += '\n    <xhtml:link rel="alternate" hreflang="x-default" href="%s"/>' % url_of('', path)
            pat = re.compile(r'<url>\s*<loc>%s</loc>.*?</url>' % re.escape(u), re.S)
            old = pat.search(x)
            lm = TODAY if (u in changed_urls or not old) else re.search(r'<lastmod>([^<]*)</lastmod>', old.group(0)).group(1)
            blk = '<url>\n    <loc>%s</loc>\n    <lastmod>%s</lastmod>%s\n  </url>' % (u, lm, alts)
            if old: x = x[:old.start()] + blk + x[old.end():]
            else:
                anchor_u = url_of(d, 'baths/hot-springs/') if path.startswith('baths') else url_of(d if d != 'ko' else '', 'guide/hot-springs/')
                an = re.search(r'<url>\s*<loc>%s</loc>.*?</url>' % re.escape(anchor_u), x, re.S)
                if not an: an = list(re.finditer(r'</url>', x))[-1]; pos = an.end()
                else: pos = an.end()
                x = x[:pos] + '\n  ' + blk + x[pos:]
    for u in changed_urls:
        x = re.sub(r'(<loc>%s</loc>\s*<lastmod>)[^<]*(</lastmod>)' % re.escape(u), r'\g<1>%s\g<2>' % TODAY, x)
    return x

# ───────────────────────── 실행 ─────────────────────────
def main():
    R = dataset()
    use = [r for r in R if r['use']]
    T_use = [r['T'] for r in use if r['T']]
    ph = [r for r in use if r['PH']]
    from collections import Counter
    tc = Counter(r['type'] for r in use)
    stats = dict(N_USE=len(use), N_HOT40=sum(1 for t in T_use if t >= 40), MEDIAN=statistics.median(T_use), N_PH=len(ph),
                 N_PH85=sum(1 for r in ph if r['PH'] >= 8.5), N_PH9=sum(1 for r in ph if r['PH'] >= 9), N_BIC=tc['bicarb'], N_CL=tc['chloride'],
                 N_SO4=tc['sulfate'], N_U30=sum(1 for t in T_use if t < 30), N_REST=len(R) - len(use))
    NUSE[0] = len(use)
    changed = []
    def save(rel, new):
        p = os.path.join(ROOT, rel)
        old = open(p, encoding='utf-8').read() if os.path.exists(p) else None
        if new != old:
            changed.append(rel)
            if not CHECK:
                os.makedirs(os.path.dirname(p), exist_ok=True)
                open(p, 'w', encoding='utf-8').write(new)
    og_jobs = []
    for lang, d in LANGS:
        if ONLY and CODE[lang] not in ONLY[0]: continue
        U = json.load(open(os.path.join(HERE, 'i18n', CODE[lang] + '.json'), encoding='utf-8'))
        CUR_D[0] = d
        hs_rel = os.path.join(lang_dir(d), 'baths', 'hot-springs', 'index.html')
        tpl = rd(hs_rel)
        regs = re.search(r'<div class="rx-regions">(.*?)</div>', tpl, re.S).group(1)
        regl = {}; rorder = []
        for m in re.finditer(r'<a href="[^"]*baths/([a-z-]+)/">(.*?)<span>', regs):
            regl[m.group(1)] = txt(m.group(2)); rorder.append(m.group(1))
        hs_name = txt(re.search(r'<nav class="crumbs"[^>]*>(?:(?!</nav>).)*<span>([^<]*)</span></nav>', tpl, re.S).group(1))
        root = re.search(r'<a href="([^"]*)baths/seoul/">', tpl).group(1)
        tpl_clean = re.sub(r'<!--onsen:hub-->.*?<!--/onsen:hub-->', '', tpl, flags=re.S)
        save(os.path.join(lang_dir(d), 'baths', ATLAS, 'index.html'), build_atlas(lang, d, tpl_clean, U, R, regl, rorder, hs_name, root))
        save(hs_rel, patch_hotsprings(tpl, U, root))
        gtpl = rd(os.path.join('ko', 'guide', 'oncheon', 'index.html') if lang == 'ko' else os.path.join(lang_dir(d), 'guide', 'hot-springs', 'index.html'))
        metas = {}
        for slug in GUIDES:
            st = dict(stats); st['MEDIAN'] = fnum(stats['MEDIAN'], CODE[lang])
            page, meta = build_guide(slug, lang, d, gtpl, U, st)
            metas[slug] = meta
            save(os.path.join(lang_dir(d), 'guide', slug, 'index.html'), page)
            og_jobs.append((lang, meta['eyebrow'], meta['h1'], meta['lede'], os.path.join(ROOT, 'og', '%sguide-%s.jpg' % (lang_dir(d).replace('/', '-'), slug))))
        og_jobs.append((lang, U['eyebrow'], U['h1'].format(n=len(use)), U['lede'].format(n=len(use)), os.path.join(ROOT, 'og', '%sbaths-%s.jpg' % (lang_dir(d).replace('/', '-'), ATLAS))))
        gi = os.path.join(lang_dir(d), 'guide', 'index.html')
        save(gi, patch_guide_index(rd(gi), lang, d, gcards(lang, d, metas, U)))
    # 공유 그림
    if not CHECK:
        for lang, tag, title, desc, out in og_jobs:
            if os.path.exists(out) and '--og' not in sys.argv: continue
            try:
                make_og(lang, tag, title, desc, out); changed.append(os.path.relpath(out, ROOT))
            except Exception as ex:   # noqa: BLE001
                print('!! 공유 그림 실패', os.path.basename(out), ex)
    if ONLY:
        print('일부 언어만: %d개 파일' % len(changed)); [print('  ', c) for c in changed]; return
    # sitemap
    page_paths = ['baths/%s/' % ATLAS] + ['guide/%s/' % g for g in GUIDES]
    cu = set(SITE + c.replace(os.sep, '/')[:-len('index.html')] for c in changed if c.endswith('index.html'))
    save('sitemap.xml', sitemap(rd('sitemap.xml'), page_paths, cu))
    # llms.txt
    U = json.load(open(os.path.join(HERE, 'i18n', 'en.json'), encoding='utf-8'))
    l = rd('llms.txt'); l = re.sub(r'\n- \[(Korea hot spring atlas|Korean hot spring water|Hot spring trips)[^\n]*', '', l)
    add = ''
    for slug in GUIDES:
        m, _ = read_guide(slug, 'en'); add += '\n- [%s](%s): %s' % (m['h1'], url_of('', 'guide/%s/' % slug), m['desc'])
    add = '\n- [%s](%s): %s' % (U['h1'].format(n=len(use)), url_of('', 'baths/%s/' % ATLAS), U['desc'].format(n=len(use))) + add
    i = l.find('\n', l.find('[Korean hot springs: history, culture and where to soak]'))
    if i > 0: l = l[:i] + add + l[i:]
    save('llms.txt', l)
    print('%s: 바뀐 파일 %d개' % ('확인만' if CHECK else '완료', len(changed)))
    for c in changed[:80]: print('  ', c)
    print('통계:', json.dumps(stats, ensure_ascii=False))

if __name__ == '__main__':
    main()
