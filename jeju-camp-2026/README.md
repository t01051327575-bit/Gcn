# 2026 제주 AI 캠프 — 체크리스트 · 일정표 (공유용 웹 페이지)

- 라이브 주소: https://t01051327575-bit.github.io/Gcn/jeju-camp-2026/
- 병원 GCN 화면·메뉴와는 완전히 분리된 독립 폴더입니다. GCN 어느 화면에서도 이 폴더를 링크하지 않습니다.

## 구성

| 경로 | 내용 |
| --- | --- |
| `index.html` | 2026 제주 AI 캠프 체크리스트 ①~⑦(77항목) · 2박 3일 일정표 · 발표/참가자 메모 (단일 HTML, 체크 상태는 각자 브라우저 `localStorage`) |
| `og-image.png` | 카톡 공유 미리보기 썸네일 (1200×630) |

원본: `work/jeju_ai_camp_checklist/index.html` (보존). 이 폴더는 배포용 사본으로, OG 메타 태그·SVG 아이콘·Pretendard 웹폰트 링크만 추가했습니다.

## 나중에 3분 발표 PPT 연결하기

같은 주소 하위 경로에 두면 그대로 공개됩니다.

```
Gcn/
└─ jeju-camp-2026/
   ├─ index.html        ← 현재 페이지
   ├─ og-image.png
   └─ ppt/
      ├─ index.html     ← 발표 슬라이드 (https://t01051327575-bit.github.io/Gcn/jeju-camp-2026/ppt/)
      └─ slide-01.png   ← 슬라이드 이미지/자료
```

- `jeju-camp-2026/index.html`의 「발표·참가자 메모」 탭에 `ppt/` 링크를 넣거나, `ppt/index.html`에서 캠프 페이지로 돌아오는 링크를 달면 됩니다.
- 슬라이드를 이미지(PDF 내보내기 PNG)로 올리면 휴대폰 카톡 인앱 브라우저에서도 깨지지 않습니다.
