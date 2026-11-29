"""원고(src/<lang>/*.txt)를 블록 목록으로 바꿉니다.

문법
  @front id | 제목            앞부분 꼭지(새 페이지)
  @part n | 제목 | 부제 | 그림  부 표지
  @chapter id | 제목 | 꼬리표   장 시작(새 페이지)
  @appendix id | 제목 | 꼬리표  부록(새 페이지)
  ## 소제목 / ### 작은 제목
  - 글머리 / 1. 번호
  @fig 그림id [| 캡션]
  @img 일러스트 | 캡션
  @box 종류 | 제목  ... @end      (종류: tip note story warn link)
      → 이름 | 주소                 상자 안 링크 줄
  @table | 캡션 ... @end            첫 줄은 머리글, 칸은 ' | '
  @spot n ... @end                  온천 카드
  @route 제목 ... @end              코스 (시간 | 할 일)
  @qrs ... @end                     주소 | 이름 | 설명
  @toc, @colophon
  인라인: **굵게**, [글](주소)
"""
import re, os, glob

HERE = os.path.dirname(os.path.abspath(__file__))


def read_src(lang):
    files = sorted(glob.glob(os.path.join(HERE, 'src', lang, '*.txt')))
    return '\n'.join(open(f, encoding='utf-8').read() for f in files)


def split_bar(s):
    return [x.strip() for x in s.split('|')]


def parse(text):
    lines = text.split('\n')
    blocks = []
    i = 0
    para = []

    def flush():
        if para:
            blocks.append({'t': 'p', 'text': ' '.join(para).strip()})
            para.clear()

    def take_until_end():
        nonlocal i
        out = []
        i += 1
        while i < len(lines) and lines[i].strip() != '@end':
            out.append(lines[i])
            i += 1
        return out

    while i < len(lines):
        raw = lines[i]
        s = raw.strip()
        if not s:
            flush(); i += 1; continue
        if s.startswith('@'):
            flush()
            m = re.match(r'@(\w+)\s*(.*)', s)
            kw, rest = m.group(1), m.group(2)
            if kw in ('front', 'chapter', 'appendix'):
                a = split_bar(rest)
                blocks.append({'t': kw, 'id': a[0], 'title': a[1] if len(a) > 1 else '',
                               'kicker': a[2] if len(a) > 2 else ''})
            elif kw == 'part':
                a = split_bar(rest)
                blocks.append({'t': 'part', 'n': a[0], 'title': a[1], 'sub': a[2], 'img': a[3]})
            elif kw == 'fig':
                a = split_bar(rest)
                blocks.append({'t': 'fig', 'id': a[0], 'cap': a[1] if len(a) > 1 else None})
            elif kw == 'img':
                a = split_bar(rest)
                blocks.append({'t': 'img', 'id': a[0], 'cap': a[1] if len(a) > 1 else ''})
            elif kw == 'box':
                a = split_bar(rest)
                body = take_until_end()
                paras, links, cur = [], [], []
                for b in body:
                    b = b.strip()
                    if b.startswith('→'):
                        links.append(split_bar(b[1:]))
                    elif not b:
                        if cur: paras.append(' '.join(cur)); cur = []
                    else:
                        cur.append(b)
                if cur: paras.append(' '.join(cur))
                blocks.append({'t': 'box', 'kind': a[0], 'title': a[1] if len(a) > 1 else '',
                               'paras': paras, 'links': links})
            elif kw == 'table':
                a = split_bar(rest)
                body = [b for b in take_until_end() if b.strip()]
                rows = [split_bar(b) for b in body]
                blocks.append({'t': 'table', 'cap': a[1] if len(a) > 1 else '', 'head': rows[0], 'rows': rows[1:]})
            elif kw == 'spot':
                body = take_until_end()
                sp = {'t': 'spot', 'n': rest.strip(), 'paras': [], 'facts': [], 'tags': ''}
                for b in body:
                    b = b.strip()
                    if not b: continue
                    if b.startswith('# '):
                        a = split_bar(b[2:])
                        sp['name'], sp['en'], sp['where'] = a[0], a[1], a[2]
                    elif b.startswith('facts:'):
                        sp['facts'] = split_bar(b[6:])
                    elif b.startswith('tags:'):
                        sp['tags'] = b[5:].strip()
                    else:
                        sp['paras'].append(b)
                blocks.append(sp)
            elif kw == 'route':
                body = [b for b in take_until_end() if b.strip()]
                blocks.append({'t': 'route', 'title': rest.strip(), 'rows': [split_bar(b) for b in body]})
            elif kw == 'qrs':
                body = [b for b in take_until_end() if b.strip()]
                blocks.append({'t': 'qrs', 'items': [split_bar(b) for b in body]})
            elif kw == 'colophon':
                body = take_until_end_or_eof = []
                i += 1
                while i < len(lines):
                    body.append(lines[i]); i += 1
                blocks.append({'t': 'colophon', 'lines': [b.strip() for b in body]})
                continue
            elif kw in ('toc', 'pb'):
                blocks.append({'t': kw})
            else:
                raise ValueError('알 수 없는 지시어: ' + s)
            i += 1
            continue
        if s.startswith('### '):
            flush(); blocks.append({'t': 'h3', 'text': s[4:]}); i += 1; continue
        if s.startswith('## '):
            flush(); blocks.append({'t': 'h2', 'text': s[3:]}); i += 1; continue
        if s.startswith('- '):
            flush()
            items = []
            while i < len(lines) and lines[i].strip().startswith('- '):
                items.append(lines[i].strip()[2:]); i += 1
            blocks.append({'t': 'ul', 'items': items}); continue
        if re.match(r'\d+\.\s', s):
            flush()
            items = []
            while i < len(lines) and re.match(r'\d+\.\s', lines[i].strip()):
                items.append(re.sub(r'^\d+\.\s+', '', lines[i].strip())); i += 1
            blocks.append({'t': 'ol', 'items': items}); continue
        para.append(s)
        i += 1
    flush()
    return blocks


def outline(blocks):
    """목차용: 부, 장, 부록, 앞부분."""
    out = []
    for b in blocks:
        if b['t'] in ('part', 'chapter', 'appendix', 'front'):
            out.append(b)
    return out


if __name__ == '__main__':
    import sys, json
    bl = parse(read_src(sys.argv[1] if len(sys.argv) > 1 else 'ko'))
    from collections import Counter
    print(Counter(b['t'] for b in bl))
    figs = [b['id'] for b in bl if b['t'] == 'fig']
    print(len(figs), figs)
