import os, re
HERE = os.path.dirname(os.path.abspath(__file__))
def load():
    rows=[]
    for f in ['raw_a.txt','raw_b.txt']:
        for l in open(os.path.join(HERE, f), encoding='utf-8'):
            p=l.rstrip('\n').split('|'); rows.append(dict(sido=p[0],sgg=p[1],name=p[2],addr=p[3],chem=p[4],t=p[5],depth=p[6],yld=p[7],fac=p[8],vis=p[9],ph=p[10]))
    for f in ['raw_c.txt','raw_d.txt']:
        for l in open(os.path.join(HERE, f), encoding='utf-8'):
            p=l.rstrip('\n').split('|'); rows.append(dict(sido=p[0],sgg=p[1],name=p[2],addr=p[3],chem=p[4],t=p[5],depth='-',yld='-',fac=p[6],vis=p[7],ph=p[8]))
    for r in rows:
        r['T']=float(r['t']) if r['t'] not in '-' else None
        r['V']=float(r['vis']) if r['vis'] not in '-' else 0.0
        ph=r['ph'].replace('~','–')
        nums=[float(x) for x in re.findall(r'\d+(?:\.\d+)?',ph)]
        r['PH']=sum(nums)/len(nums) if nums else None
        c=r['chem']
        m=re.search(r'-\s*\(?([A-Za-z₀-₉0-9]+)',c)
        an=m.group(1) if m else ''
        an=an.replace('3','₃').replace('4','₄')
        if 'HCO' in an or an.startswith('CO'): typ='bicarb'
        elif an.startswith('Cl') or an.startswith('CL'): typ='chloride'
        elif an.startswith('SO'): typ='sulfate'
        elif '탄산' in c: typ='bicarb'
        else: typ=''
        r['type']=typ
        r['sulfur']='유황' in c; r['co2']='탄산' in c and '탄산수소' not in c; r['silica']='실리카' in c; r['iron']='철' in c
    return rows
