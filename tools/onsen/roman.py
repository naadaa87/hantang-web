"""한글 → 로마자(국어의 로마자 표기법, 단순화). 시설 이름용 외래어는 WORDS 로 먼저 바꾼다."""
import re
CHO = ['g','kk','n','d','tt','r','m','b','pp','s','ss','','j','jj','ch','k','t','p','h']
JUNG = ['a','ae','ya','yae','eo','e','yeo','ye','o','wa','wae','oe','yo','u','wo','we','wi','yu','eu','ui','i']
JONG = ['','k','k','k','n','n','n','t','l','k','m','l','l','l','p','l','m','p','p','t','t','ng','t','t','k','t','p','t']
def _syl(c):
    o = ord(c) - 0xAC00
    return o // 588, (o % 588) // 28, o % 28
def rom(word):
    out = ''; prev_j = None
    chars = list(word)
    for i, c in enumerate(chars):
        if not ('가' <= c <= '힣'):
            out += c; prev_j = None; continue
        ch, ju, jo = _syl(c)
        ini = CHO[ch]
        if prev_j is not None:
            # 받침 + 초성 연음/동화 (자주 나오는 것만)
            pj = prev_j
            if ch == 11 and pj:            # ㅇ 초성: 연음
                carry = {1:'g',4:'n',8:'r',16:'m',17:'b',19:'s',21:'ng',22:'j',27:'h',7:'d',25:'t',26:'p',24:'k',23:'ch'}.get(pj)
                if pj == 21: carry = None
                if carry is not None and pj != 21:
                    out = out[:-len(JONG[pj])] + ('' if pj==21 else '') ; ini = carry
            elif ch == 5 and pj == 8: ini = 'l'          # ㄹㄹ
            elif ch == 5 and pj in (4,):  out = out[:-1] + 'l'; ini = 'l'   # ㄴㄹ → ll
            elif ch == 2 and pj == 8: ini = 'l'          # ㄹㄴ → ll
            elif ch == 5 and pj in (16, 21): ini = 'n'   # ㅁㄹ, ㅇㄹ → n
        out += ini + JUNG[ju]
        prev_j = jo
        out += JONG[jo]
    return out
WORDS = [('스파랜드','Spa Land'),('스파월드','Spa World'),('워터파크','Waterpark'),('워터피아','Waterpia'),('관광호텔','Tourist Hotel'),
         ('호텔','Hotel'),('리조트','Resort'),('스파','Spa'),('랜드','Land'),('사우나','Sauna'),('스포렉스','Sporex'),('레포츠','Leports'),
         ('웰빙','Wellbeing'),('힐링','Healing'),('밸리','Valley'),('파크','Park'),('클럽','Club'),('센텀','Centum'),('월드','World'),
         ('해수온천','Seawater Hot Spring'),('온천','Oncheon'),('미네랄','Mineral'),('피트니스','Fitness'),('앤','&'),('에메랄드','Emerald')]
def rname(s):
    s = re.sub(r'\(온천발견신고\)', '', s).strip()
    for k, v in WORDS:
        s = s.replace(k, ' ' + v + ' ')
    parts = []
    for tok in s.split():
        if re.search('[가-힣]', tok):
            r = rom(tok); parts.append(r[:1].upper() + r[1:])
        else: parts.append(tok)
    return re.sub(r'\s+', ' ', ' '.join(parts)).replace(' ,', ',').strip()
if __name__ == '__main__':
    for w in ['봉일스파랜드','우리유황온천','수안보','동래','해운대','부곡','척산온천','마금산','온양','유성온천지구','덕산','백암온천','능암','신라','설악','한림','울산','팔공산','각산온천','석정온천','등억','칠포','왕궁온천','청도용암온천']:
        print(w, rname(w))
