#!/usr/bin/env python3
"""Pages Functions 공통 도구 붙이기

Cloudflare Pages 는 functions/ 아래 파일을 그대로 배포한다. 여러 파일이 같이 쓰는 도구(회원·점수, 업주 등록, 방문 통계)는
tools/fn/lib/<이름>.js 한 곳에서 고치고, 이 스크립트로 각 파일의
  // ── 공통 도구 (개발용 소스 tools/fn/lib/<이름>.js 에서 붙임) ──
줄 아래(다음 공통 도구 줄 또는 '여기부터 이 경로의 처리' 줄 전까지)를 새로 붙인다.

  python3 tools/fn/build.py          # 붙이기
  python3 tools/fn/build.py --check  # 바뀔 파일만 보여 주기
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
LIB = ROOT / 'tools' / 'fn' / 'lib'
MARK = re.compile(r'// ── 공통 도구 \(개발용 소스 (?:site/functions/_lib|tools/fn/lib)/(\w+)\.js 에서 붙임\) ──\n')
END = '// ── 여기부터 이 경로의 처리 ──'


def splice(src):
    out, pos = [], 0
    for m in MARK.finditer(src):
        if m.start() < pos:
            continue
        name = m.group(1)
        body = (LIB / f'{name}.js').read_text(encoding='utf-8')
        if not body.endswith('\n'):
            body += '\n'
        nxt = [x for x in (src.find('// ── 공통 도구 (개발용 소스', m.end()), src.find(END, m.end())) if x != -1]
        stop = min(nxt) if nxt else len(src)
        out.append(src[pos:m.start()])
        out.append(f'// ── 공통 도구 (개발용 소스 tools/fn/lib/{name}.js 에서 붙임) ──\n')
        out.append(body)
        pos = stop
    out.append(src[pos:])
    return ''.join(out)


def main():
    check = '--check' in sys.argv
    changed = []
    for f in sorted((ROOT / 'functions').rglob('*.js')):
        s = f.read_text(encoding='utf-8')
        if not MARK.search(s):
            continue
        n = splice(s)
        if n != s:
            changed.append(f.relative_to(ROOT))
            if not check:
                f.write_text(n, encoding='utf-8')
    for c in changed:
        print(('바뀔 파일: ' if check else '고침: ') + str(c))
    if not changed:
        print('바뀐 것 없음')


if __name__ == '__main__':
    main()
