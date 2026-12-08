#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GCN 상단 🔗 바로가기에 GBN 미용 · 조제care 30 두 버튼을 4개 파일에 같은 모양으로 넣는다."""
import io, sys, os

FILES = ["index.html", "gcnD.html", "gcnL.html", "gcnU.html"]

VER = "v1208-2106"
COMMENT = (
    "<!-- GCN " + VER + " | 🔗 12/8 지시 — 상단 🔗 바로가기에 두 버튼 추가: "
    "① `✂️ GBN 미용` → petmate-guide/gbn.html (미용·피부 이상 진료 연결 — 미용사 체크·사진·영상, 새 탭) "
    "② `💊 조제care 30` → petmate-guide/care30.html (투약·처치 30일 체크표 + A4 인쇄 + 카톡 문구, 새 탭) "
    "— 기존 .lnk와 같은 높이·둥근 모서리·글자 크기, 색만 구분(gbn 코랄 / gc30 인디고) · 데이터·캐시는 그대로 -->\n"
)

CSS = (
    ".lnk.gbn{border-color:#FDBA8C;background:#FFF6EF;color:#9A3412}\n"
    ".lnk.gc30{border-color:#A5B4FC;background:#EEF2FF;color:#3730A3}\n"
)

LINKS = [
    '      <a class="lnk gbn" id="lnkGbn" href="https://t01051327575-bit.github.io/petmate-guide/gbn.html" target="_blank" rel="noopener noreferrer" title="GBN · 미용·피부 이상 진료 연결 — 미용사 체크·사진·영상">✂️ GBN 미용 <span class="tag">NEW</span></a>\n',
    '      <a class="lnk gc30" id="lnkCare30" href="https://t01051327575-bit.github.io/petmate-guide/care30.html" target="_blank" rel="noopener noreferrer" title="조제care 30 · 투약·처치 30일 체크표 + A4 인쇄 + 카톡 문구">💊 조제care 30 <span class="tag">NEW</span></a>\n',
]

for fn in FILES:
    with io.open(fn, encoding="utf-8") as f:
        lines = f.readlines()

    if any("lnkGbn" in l for l in lines):
        print(fn, "-> already has buttons, skip")
        continue

    # 1) CSS — .lnk.grec 색 규칙 바로 뒤
    ci = next(i for i, l in enumerate(lines) if l.startswith(".lnk.grec{"))
    lines.insert(ci + 1, CSS)

    # 2) 버튼 — id="lnkCare" 줄 바로 뒤, 같은 들여쓰기
    hi = next(i for i, l in enumerate(lines) if 'id="lnkCare"' in l)
    indent = lines[hi][: len(lines[hi]) - len(lines[hi].lstrip())]
    newlinks = [indent + l.strip() + "\n" for l in LINKS]
    lines[hi + 1 : hi + 1] = newlinks

    # 3) 맨 위 버전 주석
    lines.insert(0, COMMENT)

    with io.open(fn, "w", encoding="utf-8") as f:
        f.writelines(lines)
    print(fn, "-> ok (css@" + str(ci + 2) + ", links@" + str(hi + 2) + ")")
