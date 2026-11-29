"""전자책 소개·다운로드 페이지와 사이트 연결을 만듭니다.

사용: python3 tools/ebook/site.py   (build.py 로 PDF·DOCX 를 만든 뒤)
결과: {lang}/guide/hot-spring-ebook/index.html, og 이미지, 미리보기 이미지,
      가이드 목록 카드, 온천 페이지 배너, sitemap.xml, llms.txt
"""
import json, os, re, subprocess, sys, html
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
import parse  # noqa

LANGS = ['en', 'ja', 'zh-hant', 'zh-hans', 'vi', 'th', 'ru', 'ko']
NAMES = {'en': 'English', 'ja': '日本語', 'zh-hant': '繁體中文', 'zh-hans': '简体中文', 'vi': 'Tiếng Việt',
         'th': 'ภาษาไทย', 'ru': 'Русский', 'ko': '한국어'}
HREFLANG = {'en': 'en', 'ja': 'ja', 'zh-hant': 'zh-Hant', 'zh-hans': 'zh-Hans', 'vi': 'vi', 'th': 'th', 'ru': 'ru', 'ko': 'ko'}
SLUG = 'hot-spring-ebook'
PREVIEW_PAGES = {'numbers': 0, 'map': 1, 'spots': 2, 'transit': 3}  # 장 id → 순서
TODAY = date.today().isoformat()

S = {
 'en': dict(title='Free Korea Hot Spring Guidebook (PDF): History, Water, Routes & 15 Picks',
            desc='A free illustrated e-book on Korean hot springs: 1,700 years of history, how to read the water, 15 hot springs worth the trip, train and bus routes, a seasonal calendar and Korean phrases. PDF and Word, in 8 languages.',
            eyebrow='FREE E-BOOK', crumb='Hot spring e-book',
            lede='Everything we know about Korean hot springs in one illustrated book: stories, water, etiquette, 15 picks and trips by train. Free to download and share.',
            pdf='Download PDF', docx='Word file (.docx)', pages='{n} pages', inside='What is inside', langs='Read it in your language',
            preview='A look inside', why='Why this book', share='Share this book',
            why_p=['Korea has 438 hot spring sites and 60.2 million visits a year, yet most travellers have never heard of them. This book puts the government\'s 2026 figures, the history and the practical details in one place.',
                   'It is written for first-timers: what to wear (or not), how to read the sign, how to get there without a car, and what to eat afterwards. Every number has a source.'],
            note='Free to share with the HANTANG address. Figures as of 31 December 2025; transport as of late 2026.',
            card='Free e-book: hot spring history, water, 15 picks and train routes. PDF and Word, 8 languages.', banner='Free e-book: Korea Hot Spring Guidebook'),
 'ja': dict(title='無料ダウンロード：韓国温泉ガイドブック（PDF）歴史・泉質・おすすめ15選・アクセス',
            desc='韓国の温泉を一冊にまとめた無料のイラスト付き電子書籍。1,700年の歴史、湯の読み方、行く価値のある温泉15選、列車とバスのアクセス、季節カレンダー、韓国語フレーズ。PDFとWord、8か国語。',
            eyebrow='無料電子書籍', crumb='温泉電子書籍',
            lede='韓国の温泉について私たちが知っていることを、イラストとともに一冊に。物語、泉質、マナー、おすすめ15選、列車で行く旅まで。無料でダウンロード・共有できます。',
            pdf='PDFをダウンロード', docx='Wordファイル（.docx）', pages='{n}ページ', inside='この本の中身', langs='あなたの言語で読む',
            preview='中のページを少しだけ', why='この本について', share='この本をシェア',
            why_p=['韓国には温泉が438か所あり、年間6,020万人が訪れます。それでも多くの旅行者はその存在を知りません。本書は政府の2026年の数字と歴史、実用情報を一冊にまとめました。',
                   '初めての人のために書きました。何を着るか（着ないか）、案内板の読み方、車なしの行き方、湯上がりに何を食べるか。すべての数字に出典があります。'],
            note='HANTANGのアドレスを添えて自由に共有できます。数字は2025年12月31日時点、交通は2026年下半期時点。',
            card='無料電子書籍：温泉の歴史、泉質、おすすめ15選、列車で行く方法。PDF・Word、8か国語。', banner='無料電子書籍：韓国温泉ガイドブック'),
 'zh-hant': dict(title='免費下載：韓國溫泉旅遊指南（PDF）歷史、泉質、15處精選與交通',
            desc='免費圖解電子書，一本看懂韓國溫泉：1,700年歷史、看懂泉水、15處值得專程造訪的溫泉、火車與巴士交通、四季月曆與韓語會話。提供PDF與Word，共8種語言。',
            eyebrow='免費電子書', crumb='溫泉電子書',
            lede='把我們對韓國溫泉的了解，配上插圖整理成一本書：故事、泉質、禮儀、15處精選和搭火車的旅程。免費下載、自由分享。',
            pdf='下載PDF', docx='Word檔（.docx）', pages='共{n}頁', inside='書中內容', langs='用你的語言閱讀',
            preview='內頁搶先看', why='關於這本書', share='分享這本書',
            why_p=['韓國有438處溫泉、每年6,020萬人次造訪，但多數旅客從沒聽說過。本書把政府2026年的數據、歷史與實用資訊整理在一起。',
                   '專為第一次去的人而寫：該穿什麼（或不穿）、怎麼看告示牌、不開車怎麼去、泡完吃什麼。每個數字都有出處。'],
            note='附上HANTANG網址即可自由分享。數據以2025年12月31日為準，交通以2026年下半年為準。',
            card='免費電子書：溫泉歷史、泉質、15處精選與火車路線。PDF與Word，8種語言。', banner='免費電子書：韓國溫泉旅遊指南'),
 'vi': dict(title='Tải miễn phí Cẩm nang suối nước nóng Hàn Quốc (PDF): lịch sử, nước, 15 nơi nên đến',
            desc='Sách điện tử minh họa miễn phí về suối nước nóng Hàn Quốc: 1.700 năm lịch sử, cách đọc thông tin nước, 15 suối đáng đi, đường tàu và xe buýt, lịch theo mùa và câu tiếng Hàn. PDF và Word, 8 ngôn ngữ.',
            eyebrow='SÁCH ĐIỆN TỬ MIỄN PHÍ', crumb='Sách suối nước nóng',
            lede='Tất cả những gì chúng tôi biết về suối nước nóng Hàn Quốc trong một cuốn sách có minh họa: câu chuyện, nước, phép lịch sự, 15 nơi nên đến và hành trình bằng tàu. Tải và chia sẻ miễn phí.',
            pdf='Tải PDF', docx='Tệp Word (.docx)', pages='{n} trang', inside='Trong sách có gì', langs='Đọc bằng ngôn ngữ của bạn',
            preview='Xem thử vài trang', why='Về cuốn sách', share='Chia sẻ cuốn sách',
            why_p=['Hàn Quốc có 438 điểm suối nước nóng và 60,2 triệu lượt khách mỗi năm, nhưng phần lớn du khách chưa từng nghe đến. Cuốn sách gom số liệu năm 2026 của chính phủ, lịch sử và thông tin thực tế vào một chỗ.',
                   'Sách viết cho người đi lần đầu: mặc gì (hay không mặc gì), đọc bảng thông tin thế nào, đi không cần ô tô ra sao và ăn gì sau khi tắm. Con số nào cũng có nguồn.'],
            note='Chia sẻ thoải mái kèm địa chỉ HANTANG. Số liệu tính đến 31/12/2025; giao thông theo nửa cuối năm 2026.',
            card='Sách miễn phí: lịch sử, nước, 15 suối nên đến và đường tàu. PDF và Word, 8 ngôn ngữ.', banner='Sách miễn phí: Cẩm nang suối nước nóng Hàn Quốc'),
 'th': dict(title='ดาวน์โหลดฟรี คู่มือน้ำพุร้อนเกาหลี (PDF) ประวัติ น้ำ 15 แห่งแนะนำ และการเดินทาง',
            desc='อีบุ๊กพร้อมภาพประกอบแจกฟรีเรื่องน้ำพุร้อนเกาหลี ประวัติ 1,700 ปี วิธีอ่านข้อมูลน้ำ 15 น้ำพุร้อนที่ควรไป เส้นทางรถไฟและรถบัส ปฏิทินตามฤดู และประโยคภาษาเกาหลี มีทั้ง PDF และ Word 8 ภาษา',
            eyebrow='อีบุ๊กฟรี', crumb='อีบุ๊กน้ำพุร้อน',
            lede='ทุกเรื่องที่เรารู้เกี่ยวกับน้ำพุร้อนเกาหลีในหนังสือเล่มเดียวพร้อมภาพประกอบ ทั้งเรื่องเล่า น้ำ มารยาท 15 แห่งที่ควรไป และทริปด้วยรถไฟ ดาวน์โหลดและแบ่งปันได้ฟรี',
            pdf='ดาวน์โหลด PDF', docx='ไฟล์ Word (.docx)', pages='{n} หน้า', inside='ในเล่มมีอะไรบ้าง', langs='อ่านในภาษาของคุณ',
            preview='ตัวอย่างหน้าด้านใน', why='เกี่ยวกับหนังสือเล่มนี้', share='แบ่งปันหนังสือเล่มนี้',
            why_p=['เกาหลีมีน้ำพุร้อน 438 แห่งและมีผู้ใช้บริการ 60.2 ล้านครั้งต่อปี แต่นักท่องเที่ยวส่วนใหญ่ไม่เคยรู้ หนังสือเล่มนี้รวมตัวเลขปี 2026 ของรัฐบาล ประวัติศาสตร์ และข้อมูลใช้งานจริงไว้ในที่เดียว',
                   'เขียนสำหรับคนที่ไปครั้งแรก ทั้งต้องใส่อะไร (หรือไม่ใส่) อ่านป้ายอย่างไร ไปโดยไม่มีรถได้อย่างไร และกินอะไรหลังแช่น้ำ ทุกตัวเลขมีแหล่งที่มา'],
            note='แบ่งปันได้อย่างอิสระพร้อมที่อยู่ HANTANG ตัวเลข ณ 31 ธันวาคม 2025 การเดินทางตามครึ่งหลังปี 2026',
            card='อีบุ๊กฟรี ประวัติ น้ำ 15 แห่งแนะนำ และเส้นทางรถไฟ PDF และ Word 8 ภาษา', banner='อีบุ๊กฟรี: คู่มือน้ำพุร้อนเกาหลี'),
 'ru': dict(title='Бесплатный путеводитель по горячим источникам Кореи (PDF): история, вода, 15 мест',
            desc='Бесплатная иллюстрированная книга о корейских горячих источниках: 1700 лет истории, как читать данные о воде, 15 источников, маршруты на поезде и автобусе, календарь и корейские фразы. PDF и Word на 8 языках.',
            eyebrow='БЕСПЛАТНАЯ КНИГА', crumb='Книга об источниках',
            lede='Всё, что мы знаем о корейских горячих источниках, в одной иллюстрированной книге: истории, вода, этикет, 15 мест и поездки на поезде. Скачивайте и делитесь бесплатно.',
            pdf='Скачать PDF', docx='Файл Word (.docx)', pages='{n} стр.', inside='Что внутри', langs='Читайте на своём языке',
            preview='Заглянуть внутрь', why='Об этой книге', share='Поделиться книгой',
            why_p=['В Корее 438 горячих источников и 60,2 миллиона посещений в год, но большинство путешественников о них не слышали. Книга собирает в одном месте данные правительства за 2026 год, историю и практические советы.',
                   'Она написана для тех, кто едет впервые: что надеть (или не надевать), как читать табличку, как добраться без машины и что поесть после бани. У каждой цифры есть источник.'],
            note='Делитесь свободно вместе с адресом HANTANG. Цифры на 31 декабря 2025 года, транспорт — на второе полугодие 2026 года.',
            card='Бесплатная книга: история, вода, 15 источников и маршруты на поезде. PDF и Word, 8 языков.', banner='Бесплатная книга: горячие источники Кореи'),
 'ko': dict(title='무료 전자책 「한국 온천 가이드북」 PDF·Word 다운로드: 역사, 수질, 온천 15곳, 교통',
            desc='한국 온천을 한 권에 담은 무료 그림 전자책입니다. 1,700년의 역사, 온천수 읽는 법, 꼭 가 볼 온천 15곳, 기차·버스 가는 길, 계절 달력, 온천에서 쓰는 한국어까지. PDF와 Word, 8개 언어로 받을 수 있습니다.',
            eyebrow='무료 전자책', crumb='온천 전자책',
            lede='한탕이 아는 한국 온천 이야기를 그림과 함께 한 권에 담았습니다. 역사와 전설, 온천수, 예절, 꼭 가 볼 15곳, 기차로 가는 여행까지. 무료로 받고 마음껏 나눠 주세요.',
            pdf='PDF 받기', docx='Word 파일 받기 (.docx)', pages='{n}쪽', inside='이 책에 담긴 것', langs='외국인 친구에게는 그 나라 말로',
            preview='미리 보는 본문', why='이 책을 만든 이유', share='이 책 공유하기',
            why_p=['한국에는 온천이 438곳 있고 한 해 6,020만 명이 찾지만, 외국인 여행자 대부분은 그 사실을 모릅니다. 이 책은 정부의 2026년 통계와 역사, 실제로 필요한 정보를 한 권에 모았습니다.',
                   '처음 가는 사람의 눈높이로 썼습니다. 무엇을 입는지, 안내판은 어떻게 읽는지, 차 없이 어떻게 가는지, 온천 뒤에 무엇을 먹는지까지. 모든 숫자에는 출처를 달았습니다.'],
            note='한탕 누리집 주소와 함께라면 자유롭게 나눠 주세요. 통계는 2025년 12월 31일 기준, 교통은 2026년 하반기 기준입니다.',
            card='무료 전자책: 온천의 역사, 수질, 꼭 가 볼 15곳, 기차로 가는 길. PDF·Word, 8개 언어.', banner='무료 전자책 「한국 온천 가이드북」'),
}
S['zh-hans'] = None
CHIPS = {'en': ('21 infographics', '15 hot spring picks'), 'ja': ('図解21点', '温泉15選'), 'zh-hant': ('圖解21張', '精選溫泉15處'),
         'zh-hans': ('图解21张', '精选温泉15处'), 'vi': ('21 hình minh họa', '15 suối nên đến'), 'th': ('อินโฟกราฟิก 21 ภาพ', 'น้ำพุร้อน 15 แห่ง'),
         'ru': ('21 инфографика', '15 источников'), 'ko': ('그림·도표 21개', '꼭 가 볼 온천 15곳')}  # zh-hant 에서 변환


def pre(lang):
    return '' if lang == 'en' else lang + '/'


def url(lang):
    return f'https://hantang.kr/{pre(lang)}guide/{SLUG}/'


def esc(s):
    return html.escape(s, quote=True)


def fsize(p):
    n = os.path.getsize(p)
    return f'{n/1024/1024:.1f} MB'


def page_count(pdf):
    out = subprocess.run(['pdfinfo', pdf], capture_output=True, text=True).stdout
    return int(re.search(r'Pages:\s+(\d+)', out).group(1))


def find_pages(pdf):
    """장 표식이 있는 쪽 번호."""
    sys.path.insert(0, HERE)
    import build
    marks, _, _ = build.page_markers(pdf)
    return marks


def render_previews(lang, L, pdf):
    """표지와 본문 몇 쪽을 JPG 로 (사이트용)."""
    out = os.path.join(ROOT, 'ebook', 'img'); os.makedirs(out, exist_ok=True)
    marks = find_pages(pdf)
    want = [('cover', 1)] + [(k, marks[k] + (1 if k in ('numbers',) else 0)) for k in ('numbers', 'map', 'spots', 'transit') if k in marks]
    # numbers 장은 첫 쪽에 그림이 있으니 그대로
    want = [('cover', 1)] + [(k, marks[k]) for k in ('numbers', 'map', 'spots', 'transit') if k in marks]
    from PIL import Image
    files = []
    for name, pg in want:
        base = f'/tmp/ebprev-{lang}-{name}'
        subprocess.run(['pdftoppm', '-jpeg', '-r', '110' if name == 'cover' else '80', '-f', str(pg), '-l', str(pg), '-singlefile', pdf, base], check=True)
        im = Image.open(base + '.jpg').convert('RGB')
        w = 720 if name == 'cover' else 520
        im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
        fn = f'{lang}-{name}.jpg'
        im.save(os.path.join(out, fn), quality=82, optimize=True)
        files.append((name, fn))
    return files


def make_og(lang, L, s):
    """1200x630 공유 이미지: 왼쪽 제목, 오른쪽 표지."""
    from playwright.sync_api import sync_playwright
    import build
    cover = os.path.join(ROOT, 'ebook', 'img', f'{lang}-cover.jpg')
    fb = L['font_body']; fh = L['font_head']
    h = f'''<html><head><style>{build.fontfaces()} body{{margin:0;width:1200px;height:630px;background:#fff;font-family:{fb};display:flex;align-items:center;overflow:hidden}}
.l{{flex:1;padding:0 40px 0 72px}} .k{{color:#1E6E9C;font-weight:800;letter-spacing:.2em;font-size:20px;font-family:Pretendard,{fb}}}
.b{{width:70px;height:8px;background:#1E6E9C;border-radius:4px;margin:22px 0 26px}}
h1{{font-family:{fh};font-size:58px;line-height:1.15;margin:0;color:#1B1A18}} .s{{font-size:24px;color:#4C4842;margin-top:18px;line-height:1.4}}
.f{{margin-top:34px;font-size:22px;font-weight:800;color:#C13A2A}} .r{{width:400px;height:630px;background:#EAF2F7;display:flex;align-items:center;justify-content:center}}
.r img{{width:300px;box-shadow:0 18px 40px rgba(22,89,127,.28);border-radius:6px}}</style></head><body>
<div class="l"><div class="k">HANTANG · FREE E-BOOK</div><div class="b"></div><h1>{esc(L["title"])}</h1><div class="s">{esc(L["subtitle"])}</div>
<div class="f">PDF · Word · 8 languages</div></div><div class="r"><img src="file://{cover}"></div></body></html>'''
    tmp = '/tmp/ebog.html'; open(tmp, 'w', encoding='utf-8').write(h)
    dst = os.path.join(ROOT, 'og', f'{"" if lang == "en" else lang + "-"}guide-{SLUG}.jpg')
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--allow-file-access-from-files'])
        pg = br.new_page(viewport={'width': 1200, 'height': 630})
        pg.goto('file://' + tmp, wait_until='networkidle'); pg.evaluate('document.fonts.ready')
        pg.screenshot(path='/tmp/ebog.png')
        br.close()
    from PIL import Image
    Image.open('/tmp/ebog.png').convert('RGB').save(dst, quality=86)
    return dst


def og_name(lang):
    return f'{"" if lang == "en" else lang + "-"}guide-{SLUG}.jpg'


def body_html(lang, L, s, blocks, files, npages, sizes):
    p = pre(lang)
    up = '../../' if lang == 'en' else '../../../'
    fn = L['file']
    cover = dict(files)['cover']
    langs = ''.join(
        f'<a href="{up}{pre(x)}guide/{SLUG}/" hreflang="{HREFLANG[x]}" lang="{HREFLANG[x]}"{" class=on aria-current=page" if x == lang else ""}>{NAMES[x]}</a>'
        for x in LANGS)
    # 차례
    toc = ''
    for b in blocks:
        if b['t'] == 'part':
            toc += f'</ol></div><div class="eb-part"><h4>{esc(L["part"].format(n=b["n"]))} · {esc(b["title"])}</h4><ol>'
        elif b['t'] in ('chapter', 'appendix'):
            toc += f'<li><span>{esc(b["kicker"])}</span>{esc(b["title"])}</li>'
    toc = toc[len('</ol></div>'):] + '</ol></div>'
    prev = ''.join(f'<figure><img src="{up}ebook/img/{f}" alt="" width="520"></figure>' for n, f in files if n != 'cover')
    whyp = ''.join(f'<p>{esc(x)}</p>' for x in s['why_p'])
    share_url = url(lang)
    return f'''<style>
.eb-hero{{display:grid;grid-template-columns:minmax(0,300px) minmax(0,1fr);gap:40px;align-items:start;margin:34px 0 34px}} .eb-sec p{{margin:0 0 12px}}
.eb-cover img{{width:100%;height:auto;border-radius:6px;box-shadow:0 18px 40px rgba(22,89,127,.22);display:block}}
.eb-dl{{display:flex;flex-direction:column;gap:12px;max-width:420px}}
.eb-btn{{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:16px 20px;border-radius:14px;font-weight:700;text-decoration:none;border:2px solid var(--blue)}}
.eb-btn.pri{{background:var(--blue);color:#fff}} .eb-btn.sec{{background:#fff;color:var(--blue)}}
.eb-btn small{{font-weight:500;opacity:.85;font-size:13px}}
.eb-facts{{display:flex;flex-wrap:wrap;gap:8px;margin:18px 0 6px}} .eb-facts span{{background:var(--blue-tint);color:var(--blue-deep);border-radius:99px;padding:5px 12px;font-size:13.5px;font-weight:700}}
.eb-langs{{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}} .eb-langs a{{border:1px solid var(--line);border-radius:99px;padding:6px 13px;font-size:14px;color:var(--ink);text-decoration:none;background:#fff}} .eb-langs a.on{{border-color:var(--blue);color:var(--blue);font-weight:700}}
.eb-sec{{margin:36px 0;padding:0}} .eb-sec h2{{font-family:var(--serif);font-size:26px;margin:0 0 14px}}
.eb-toc{{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px}}
.eb-part{{border:1px solid var(--line);border-radius:14px;padding:16px 18px;background:#fff}} .eb-part h4{{margin:0 0 8px;color:var(--blue);font-size:15px}}
.eb-part ol{{list-style:none;margin:0;padding:0}} .eb-part li{{font-size:14.5px;padding:4px 0;border-top:1px dashed var(--line)}} .eb-part li:first-child{{border-top:0}} .eb-part li span{{color:var(--mute);font-size:12.5px;margin-right:8px}}
.eb-prev{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px}} .eb-prev figure{{margin:0}} .eb-prev img{{width:100%;height:auto;border:1px solid var(--line);border-radius:6px;display:block}}
.eb-note{{font-size:13.5px;color:var(--mute);margin-top:12px}}
@media (max-width:760px){{.eb-hero{{grid-template-columns:1fr}} .eb-cover{{max-width:240px}} .eb-prev{{grid-template-columns:repeat(2,minmax(0,1fr))}}}}
</style>
<div class="wrap" style="max-width:1040px">
<div class="eb-hero">
 <div class="eb-cover"><img src="{up}ebook/img/{cover}" alt="{esc(L["title"])}" width="300"></div>
 <div>
  <div class="eb-dl">
   <a class="eb-btn pri" href="{up}ebook/{fn}.pdf" download>{esc(s["pdf"])} <small>PDF · {sizes["pdf"]}</small></a>
   <a class="eb-btn sec" href="{up}ebook/{fn}.docx" download>{esc(s["docx"])} <small>DOCX · {sizes["docx"]}</small></a>
  </div>
  <div class="eb-facts"><span>{esc(s["pages"].format(n=npages))}</span><span>{esc(CHIPS[lang][0])}</span><span>♨ {esc(CHIPS[lang][1])}</span><span>PDF · Word</span></div>
  <h3 style="margin:22px 0 4px;font-size:16px">{esc(s["langs"])}</h3>
  <div class="eb-langs">{langs}</div>
  <p class="eb-note">{esc(s["note"])}</p>
 </div>
</div>
<div class="eb-sec"><h2>{esc(s["why"])}</h2>{whyp}</section>
<section class="eb-sec"><h2>{esc(s["inside"])}</h2><div class="eb-toc">{toc}</div></section>
<section class="eb-sec"><h2>{esc(s["preview"])}</h2><div class="eb-prev">{prev}</div></section>
</div>'''


def build_page(lang, L, s, blocks, npages, files, sizes):
    p = pre(lang)
    tpl_path = os.path.join(ROOT, p, 'guide', 'hot-spring-water', 'index.html')
    t = open(tpl_path, encoding='utf-8').read()
    t = re.sub(re.escape(HUB_MARK) + r'.*?' + re.escape(HUB_MARK.replace('<!--', '<!--/')), '', t, flags=re.S)
    hd_end = t.index('<header class="g-head">')
    head, rest = t[:hd_end], t[hd_end:]
    head = head.replace('guide/hot-spring-water/', f'guide/{SLUG}/').replace('guide-hot-spring-water.jpg', og_name(lang)).replace(og_name('en') if lang != 'en' else '@@', og_name(lang))
    head = re.sub(r'<title>.*?</title>', f'<title>{esc(s["title"])}</title>', head, flags=re.S)
    for key in ('description', 'twitter:description'):
        head = re.sub(rf'(<meta name="{key}" content=")[^"]*(")', lambda m: m.group(1) + esc(s['desc']) + m.group(2), head)
    for key in ('og:description',):
        head = re.sub(rf'(<meta property="{key}" content=")[^"]*(")', lambda m: m.group(1) + esc(s['desc']) + m.group(2), head)
    for key in ('og:title',):
        head = re.sub(rf'(<meta property="{key}" content=")[^"]*(")', lambda m: m.group(1) + esc(s['title']) + m.group(2), head)
    head = re.sub(r'(<meta name="twitter:title" content=")[^"]*(")', lambda m: m.group(1) + esc(s['title']) + m.group(2), head)
    head = re.sub(r'<script type="application/ld\+json">.*?</script>\n?', '', head, flags=re.S)
    ld_book = {"@context": "https://schema.org", "@type": "Book", "name": L['title'], "alternativeHeadline": L['subtitle'],
               "description": s['desc'], "inLanguage": HREFLANG[lang], "bookFormat": "https://schema.org/EBook", "numberOfPages": npages,
               "datePublished": "2026-12-01", "author": {"@type": "Organization", "name": "HANTANG", "url": "https://hantang.kr/"},
               "publisher": {"@type": "Organization", "name": "HANTANG"}, "isAccessibleForFree": True,
               "image": f"https://hantang.kr/og/{og_name(lang)}", "url": url(lang),
               "offers": {"@type": "Offer", "price": "0", "priceCurrency": "KRW", "availability": "https://schema.org/InStock"},
               "workExample": [{"@type": "Book", "bookFormat": "https://schema.org/EBook", "encodingFormat": "application/pdf", "url": f"https://hantang.kr/ebook/{L['file']}.pdf"},
                               {"@type": "Book", "bookFormat": "https://schema.org/EBook", "encodingFormat": "application/vnd.openxmlformats-officedocument.wordprocessingml.document", "url": f"https://hantang.kr/ebook/{L['file']}.docx"}]}
    crumbs_ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "HANTANG", "item": f"https://hantang.kr/{p}"},
        {"@type": "ListItem", "position": 2, "name": s['crumb'], "item": url(lang)}]}
    head = head.replace('</head>', '<script type="application/ld+json">' + json.dumps(ld_book, ensure_ascii=False) + '</script>\n'
                        '<script type="application/ld+json">' + json.dumps(crumbs_ld, ensure_ascii=False) + '</script>\n</head>')
    head = head.replace('<meta property="og:type" content="article">', '<meta property="og:type" content="book">')
    # 머리
    a = rest.index('<header class="g-head">'); b = rest.index('</header>', a) + len('</header>')
    old_head = rest[a:b]
    crumbs = re.search(r'<nav class="crumbs".*?</nav>', old_head, re.S).group(0)
    crumbs = re.sub(r'<span>[^<]*</span>\s*</nav>$', f'<span>{esc(s["crumb"])}</span></nav>', crumbs)
    new_head = (f'<header class="g-head">\n  <div class="wrap">\n    {crumbs}\n    <div class="eyebrow">{esc(s["eyebrow"])}</div>\n'
                f'    <h1>{esc(L["title"])}</h1>\n    <p class="lede">{esc(s["lede"])}</p>\n  </div>\n</header>')
    rest = rest[:a] + new_head + rest[b:]
    c = rest.index('<div class="g-body">'); d = rest.index('</main>', c); d = rest.index('</div>', d) + len('</div>')
    rest = rest[:c] + '<main>' + body_html(lang, L, s, blocks, files, npages, sizes) + '</main>' + rest[d:]
    rest = rest.replace('data-target="guide:hot-spring-water"', f'data-target="guide:{SLUG}"')
    dst = os.path.join(ROOT, p, 'guide', SLUG); os.makedirs(dst, exist_ok=True)
    open(os.path.join(dst, 'index.html'), 'w', encoding='utf-8').write(head + rest)
    return os.path.join(dst, 'index.html')


def zh_hans_strings():
    import t2s
    d = json.loads(t2s.conv(json.dumps(S['zh-hant'], ensure_ascii=False)))
    d['title'] = d['title'].replace('韩国温泉旅游指南', '韩国温泉旅游指南')
    return d


# ---------- 사이트 연결 ----------
GI_MARK = '<!--ebook:gcard-->'
HUB_MARK = '<!--ebook:banner-->'


def link_guide_index(lang, L, s):
    p = os.path.join(ROOT, pre(lang), 'guide', 'index.html')
    t = open(p, encoding='utf-8').read()
    t = re.sub(re.escape(GI_MARK) + r'.*?' + re.escape(GI_MARK.replace('<!--', '<!--/')), '', t, flags=re.S)
    card_href = f'{SLUG}/'
    blk = (f'{GI_MARK}<a class="eb-gcard" href="{card_href}" style="display:flex;gap:16px;align-items:center;border:2px solid var(--blue);'
           f'border-radius:16px;padding:16px 18px;margin:26px 0 0;background:var(--blue-tint);color:var(--ink);text-decoration:none">'
           f'<img src="../{"" if lang == "en" else "../"}ebook/img/{lang}-cover.jpg" alt="" width="64" style="border-radius:4px;box-shadow:0 6px 14px rgba(22,89,127,.25);flex:none">'
           f'<span><b style="color:var(--blue);display:block;font-size:13px;letter-spacing:.06em">{esc(s["eyebrow"])}</b>'
           f'<b style="font-size:18px;display:block;margin:2px 0">{esc(L["title"])}</b><span style="font-size:14px;color:var(--mute)">{esc(s["card"])}</span></span></a>'
           f'{GI_MARK.replace("<!--", "<!--/")}')
    # 본문 첫 카드 목록 앞(첫 <main> 뒤 첫 제목 다음)에 넣기
    h = t.find('</header>')
    if h < 0:
        return False
    # 머리 다음 첫 'class="wrap' 안쪽 맨 앞
    i = t.find('>', t.find('class="wrap', h)) + 1
    t = t[:i] + blk + t[i:]
    open(p, 'w', encoding='utf-8').write(t)
    return True


def link_hot_springs(lang, L, s):
    """온천 지도·총정리·가이드 페이지에 배너."""
    done = 0
    for rel in (('baths', 'hot-springs'), ('baths', 'hot-spring-atlas'), ('guide', 'hot-spring-water'), ('guide', 'hot-spring-trips')):
        p = os.path.join(ROOT, pre(lang), *rel, 'index.html')
        if not os.path.exists(p):
            continue
        t = open(p, encoding='utf-8').read()
        t = re.sub(re.escape(HUB_MARK) + r'.*?' + re.escape(HUB_MARK.replace('<!--', '<!--/')), '', t, flags=re.S)
        up = '../../' if lang == 'en' else '../../../'
        blk = (f'{HUB_MARK}<div class="wrap" style="max-width:1040px"><a href="{up}{pre(lang)}guide/{SLUG}/" style="display:flex;gap:14px;align-items:center;'
               f'border:1px solid var(--line);border-left:5px solid var(--blue);border-radius:12px;padding:12px 16px;margin:18px 0;background:#fff;color:var(--ink);text-decoration:none">'
               f'<img src="{up}ebook/img/{lang}-cover.jpg" alt="" width="46" style="border-radius:3px;flex:none">'
               f'<span><b style="color:var(--blue)">♨ {esc(s["banner"])}</b><br><span style="font-size:14px;color:var(--mute)">{esc(s["card"])}</span></span></a></div>'
               f'{HUB_MARK.replace("<!--", "<!--/")}')
        k = t.find('</header>')
        if k < 0:
            continue
        k += len('</header>')
        t = t[:k] + blk + t[k:]
        open(p, 'w', encoding='utf-8').write(t)
        done += 1
    return done


def sitemap():
    p = os.path.join(ROOT, 'sitemap.xml')
    t = open(p, encoding='utf-8').read()
    t = re.sub(r'\s*<url><loc>https://hantang\.kr/(?:[a-z-]+/)?guide/' + SLUG + r'/</loc>.*?</url>', '', t, flags=re.S)
    alts = ''.join(f'<xhtml:link rel="alternate" hreflang="{HREFLANG[x]}" href="{url(x)}"/>' for x in LANGS) + \
        f'<xhtml:link rel="alternate" hreflang="x-default" href="{url("en")}"/>'
    items = ''.join(f'\n<url><loc>{url(x)}</loc><lastmod>{TODAY}</lastmod>{alts}</url>' for x in LANGS)
    t = t.replace('</urlset>', items + '\n</urlset>')
    open(p, 'w', encoding='utf-8').write(t)


def llms():
    p = os.path.join(ROOT, 'llms.txt')
    t = open(p, encoding='utf-8').read()
    t = re.sub(r'\n## Free e-book.*?(?=\n## |\Z)', '', t, flags=re.S)
    t = t.rstrip() + ('\n\n## Free e-book\n'
                      f'- [Korea Hot Spring Guidebook]({url("en")}): free illustrated e-book (PDF and Word, 8 languages) on Korean hot springs: history, water types, 15 picks, train and bus routes, seasonal calendar.\n'
                      + ''.join(f'- [{NAMES[x]} PDF](https://hantang.kr/ebook/hantang-korea-hot-spring-guidebook-{x}.pdf)\n' for x in LANGS))
    open(p, 'w', encoding='utf-8').write(t)


def main():
    import build
    for lang in LANGS:
        L = build.load_lang(lang)
        s = S[lang] if S[lang] else zh_hans_strings()
        blocks = parse.parse(parse.read_src(lang))
        pdf = os.path.join(ROOT, 'ebook', L['file'] + '.pdf'); docx = os.path.join(ROOT, 'ebook', L['file'] + '.docx')
        npages = page_count(pdf)
        files = render_previews(lang, L, pdf)
        make_og(lang, L, s)
        sizes = {'pdf': fsize(pdf), 'docx': fsize(docx)}
        build_page(lang, L, s, blocks, npages, files, sizes)
        gi = link_guide_index(lang, L, s)
        hs = link_hot_springs(lang, L, s)
        print(lang, npages, sizes, 'guide-index' if gi else '-', 'banners', hs)
    sitemap(); llms()


if __name__ == '__main__':
    main()
