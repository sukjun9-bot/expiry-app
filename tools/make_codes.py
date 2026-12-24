#!/usr/bin/env python3
"""표준코드 목록(codes/NN.json)에 '한 통에 몇 알'을 채워 넣는 도구.

자료: 공공데이터포털 15067462 "건강보험심사평가원_약가마스터_의약품표준코드" CSV (출처표시 조건으로 자유 이용)
      https://www.data.go.kr/data/15067462/fileData.do
쓰는 법: python3 tools/make_codes.py 내려받은파일.csv

결과: codes/NN.json 의 값이  이름|규격|업체  →  이름|규격|업체|제품총수량|제형|포장|ATC  로 바뀌고 codes/meta.json 이 생겨요.
 - 이미 있는 바코드는 이름·규격·업체를 그대로 두고 뒤에 칸만 붙여요(옛 앱도 앞 세 칸만 읽어서 문제없어요).
 - 목록에 없던 바코드(새로 나온 약)는 새로 넣고, 취소된 약은 새로 넣지 않아요.
"""
import csv, io, json, os, re, sys, datetime

COL = {'name': '한글상품명', 'co': '업체명', 'spec': '약품규격', 'qty': '제품총수량', 'form': '제형구분', 'pack': '포장형태',
       'code': '표준코드', 'cancel': '취소일자', 'atc': '국제표준코드'}


def read(path):
    raw = open(path, 'rb').read()
    for enc in ('utf-8-sig', 'cp949'):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            pass
    return raw.decode('cp949', 'replace')


def clean(v):
    return re.sub(r'\s+', ' ', str(v or '').replace('|', '/')).strip()


def rows(text):
    r = csv.reader(io.StringIO(text))
    head = [clean(h).replace(' ', '') for h in next(r)]
    ix = {}
    for k, name in COL.items():
        hit = [i for i, h in enumerate(head) if h == name] or [i for i, h in enumerate(head) if h.startswith(name)]
        if not hit:
            sys.exit(f'"{name}" 칸을 찾지 못했어요. 파일의 첫 줄: {", ".join(head)}')
        ix[k] = hit[0]
    for v in r:
        if len(v) > max(ix.values()):
            yield {k: clean(v[i]) for k, i in ix.items()}


def main(path, out):
    shards = {}
    for i in range(100):
        f = os.path.join(out, f'{i:02d}.json')
        shards[f'{i:02d}'] = json.load(open(f, encoding='utf-8')) if os.path.exists(f) else {}
    old = sum(len(s) for s in shards.values())
    n = add = withq = 0
    for x in rows(read(path)):
        c = re.sub(r'\D', '', x['code'])
        if len(c) != 13:
            continue
        s = shards[c[-3:-1]]
        q = x['qty'].replace(',', '')
        q = str(int(float(q))) if re.fullmatch(r'\d+(\.0+)?', q) and float(q) > 0 else ''
        have = s.get(c)
        if have is None and x['cancel']:
            continue
        base = have.split('|')[:3] if have else [x['name'], x['spec'], x['co']]
        base += [''] * (3 - len(base))
        s[c] = '|'.join(base + [q, x['form'], x['pack'], x['atc']]).rstrip('|') if (q or x['form'] or x['pack'] or x['atc']) else '|'.join(base)
        n += 1
        add += have is None
        withq += bool(q)
    if n < 1000 and '--small' not in sys.argv:
        sys.exit(f'바코드가 {n}개밖에 없어요. 파일이 맞는지 확인하세요(저장하지 않았어요).')
    for k, s in shards.items():
        with open(os.path.join(out, k + '.json'), 'w', encoding='utf-8') as f:
            json.dump(s, f, ensure_ascii=False, separators=(',', ':'))
    json.dump({'qty': 1, 'src': '건강보험심사평가원 약가마스터 의약품표준코드(공공데이터포털 15067462)', 'made': datetime.date.today().isoformat(), 'n': n, 'withQty': withq},
              open(os.path.join(out, 'meta.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print(f'바코드 {n}개를 읽었어요 · 수량 있음 {withq} · 새로 추가 {add} · 전체 {old} → {sum(len(s) for s in shards.values())}')


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    if not a:
        sys.exit(__doc__)
    main(a[0], a[1] if len(a) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'codes'))
