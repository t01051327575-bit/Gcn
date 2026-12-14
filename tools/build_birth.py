#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""birth.json 생성 — surgery.html ① 수술 전 기본정보 자동 채움용(12/14 지시).

원천
 1) 차트 생일환자 목록(3년 이내 방문 962명) — 생년월일·고객번호·축종·품종·성별·연락처
    downloads/굿모닝펫_생일환자_3년이내방문_사망제외.xlsx  '1년_전체생일자(962명)'
 2) work_gcn/patient-data.json — 1,096마리 품종·연락처(생년월일은 없음) 보강

출력  site/birth.json
  {"updated":"YYYY-MM-DD","count":N,"cols":["p","g","b","no","sp","br","sx","ph","lv"],
   "rows":[["두부","양수정","2018-01-06","10358","개","말티즈","중성화 수컷","010-2947-1369","2026-11-10"], ...]}

키 매칭은 surgery.html 이 normName(공백·괄호·구두점 제거 + 소문자)으로 한다.
"""
import json, os, re, sys
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)
ROOT = os.path.dirname(SITE)                      # work_gcn
XLSX = os.path.join(os.path.dirname(ROOT), 'downloads',
                    '굿모닝펫_생일환자_3년이내방문_사망제외.xlsx')
PJSON = os.path.join(ROOT, 'patient-data.json')
OUT = os.path.join(SITE, 'birth.json')

def norm(s):
    return re.sub(r'[\s/|·ㆍ.,()\[\]]', '', str(s or '')).lower()

def korean_breed(b):
    b = str(b or '').strip()
    if not b:
        return ''
    m = re.search(r'\(([^)]*[가-힣][^)]*)\)', b)
    if m:
        return m.group(1).strip()
    b = re.sub(r'^(Canine|Feline)\s*/\s*', '', b, flags=re.I).strip()
    b = re.sub(r'\s+', ' ', b).strip(' /')
    return b

def sex_of(s):
    t = str(s or '').strip().lower()
    if 'castrated' in t:
        return '중성화 수컷'
    if 'spayed' in t:
        return '중성화 암컷'
    if t in ('male', 'm'):
        return '수컷'
    if t in ('female', 'f'):
        return '암컷'
    return ''

def species_of(s):
    t = str(s or '').strip().lower()
    if t.startswith('canine') or t == '개':
        return '개'
    if t.startswith('feline') or t == '고양이':
        return '고양이'
    return ''

def phone_of(p):
    d = re.sub(r'[^0-9]', '', str(p or ''))
    if len(d) == 11 and d.startswith('010'):
        return d[:3] + '-' + d[3:7] + '-' + d[7:]
    if len(d) == 10 and d.startswith('10'):          # 01030013202 처럼 0이 빠진 휴대폰
        return '010-' + d[2:6] + '-' + d[6:]
    if len(d) == 10 and d.startswith('02'):
        return d[:2] + '-' + d[2:6] + '-' + d[6:]
    if len(d) == 10 and d.startswith('0'):
        return d[:3] + '-' + d[3:6] + '-' + d[6:]
    if len(d) == 9 and d.startswith('02'):
        return d[:2] + '-' + d[2:5] + '-' + d[5:]
    if len(d) == 9 and d.startswith('0'):
        return d[:3] + '-' + d[3:6] + '-' + d[6:]
    return ''      # 281062·19-6881 처럼 번호가 아닌 값은 비운다(다른 자료로 보강)

def isodate(v):
    if v is None:
        return ''
    if hasattr(v, 'strftime'):
        return v.strftime('%Y-%m-%d')
    s = str(v).strip()
    m = re.match(r'^(\d{4})[-./]?(\d{2})[-./]?(\d{2})', s)
    return '%s-%s-%s' % m.groups() if m else ''

def main():
    rows = {}
    order = []

    # 1) 차트 생일환자 목록 — 생년월일이 있는 원천
    wb = openpyxl.load_workbook(XLSX, read_only=True, data_only=True)
    ws = None
    for name in wb.sheetnames:
        if name.startswith('1년_전체생일자'):
            ws = wb[name]
            break
    if ws is None:
        ws = wb.worksheets[-1]
    for r in list(ws.iter_rows(values_only=True))[1:]:
        if not r or len(r) < 10:
            continue
        birth, no, g, pet, sp_raw, br, sx, ph, lv = (isodate(r[1]), r[3], r[4], r[5],
                                                    r[6], r[7], r[8], r[9], isodate(r[10]) if len(r) > 10 else '')
        if not pet:
            continue
        key = norm(pet) + '|' + norm(g)
        if key in rows:
            continue
        rows[key] = {'p': str(pet).strip(), 'g': str(g or '').strip(), 'b': birth,
                     'no': str(no or '').strip(), 'sp': species_of(sp_raw),
                     'br': korean_breed(br), 'sx': sex_of(sx), 'ph': phone_of(ph), 'lv': lv}
        order.append(key)

    # 2) patient-data.json — 품종·연락처 보강(없는 아이는 행 추가, 생년월일은 빈칸)
    if os.path.exists(PJSON):
        data = json.load(open(PJSON, encoding='utf-8'))
        for p in data.get('patients', []):
            pet, g = p.get('name', ''), p.get('owner', '')
            if not pet:
                continue
            key = norm(pet) + '|' + norm(g)
            cur = rows.get(key)
            breed = korean_breed(p.get('breed'))
            sp = ''
            m = re.match(r'^\s*(개|고양이)\s*/', str(p.get('breed') or ''))
            if m:
                sp = m.group(1)
            if cur is None:
                rows[key] = {'p': str(pet).strip(), 'g': str(g or '').strip(), 'b': '',
                             'no': '', 'sp': sp, 'br': breed, 'sx': '',
                             'ph': phone_of(p.get('phone', '')), 'lv': isodate(p.get('lastVisit'))}
                order.append(key)
            else:
                if not cur['br'] and breed:
                    cur['br'] = breed
                if not cur['sp'] and sp:
                    cur['sp'] = sp
                if not cur['ph'] and p.get('phone'):
                    cur['ph'] = phone_of(p['phone'])
                if not cur['lv'] and p.get('lastVisit'):
                    cur['lv'] = isodate(p['lastVisit'])

    out_rows = []
    for key in order:
        r = rows[key]
        if not (r['p'] or r['b'] or r['ph']):
            continue
        out_rows.append([r['p'], r['g'], r['b'], r['no'], r['sp'], r['br'], r['sx'], r['ph'], r['lv']])

    out = {'updated': '2026-12-14', 'count': len(out_rows),
           'cols': ['p', 'g', 'b', 'no', 'sp', 'br', 'sx', 'ph', 'lv'],
           'note': 'GCN 차트 생일환자 목록(3년 이내 방문 962명) + patient-data.json — 생년월일·고객번호·축종·품종·성별·연락처·최근방문일. surgery.html ① 수술 전 기본정보 자동 채움용.',
           'rows': out_rows}
    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, separators=(',', ':'))
    nb = sum(1 for r in out_rows if r[2])
    print('rows=%d (생년월일 있음 %d / 품종 %d / 연락처 %d / 성별 %d) → %s (%.0fKB)'
          % (len(out_rows), nb,
             sum(1 for r in out_rows if r[5]), sum(1 for r in out_rows if r[7]),
             sum(1 for r in out_rows if r[6]), OUT, os.path.getsize(OUT) / 1024.0))

if __name__ == '__main__':
    main()
