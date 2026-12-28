# 달공학당 3차 4주차(종강수업) · 웹 슬라이드 모음

- 라이브 주소: https://t01051327575-bit.github.io/Gcn/dalgong-2026-1228/
- 2026-12-28 (월) · 달공학당 3기 4회차 종강수업 + 송년파티 · 양천공공오 2층(염창역)

| 경로 | 내용 | 라이브 |
| --- | --- | --- |
| `index.html` | 모음 인덱스 (두 강의 카드 · 원본 드라이브 링크 · 보는 법) | https://t01051327575-bit.github.io/Gcn/dalgong-2026-1228/ |
| `part1-jeong/index.html` | 1교시 · 정장식 소장님 「제미나이 노트북을 활용한 책쓰기 소스 요리법」 — 13장 | https://t01051327575-bit.github.io/Gcn/dalgong-2026-1228/part1-jeong/ |
| `part2-song/index.html` | 2교시 · 송영우 교수님 「나의 경험가게 만들기 — 習而時學之 不亦說乎」 — 13장 | https://t01051327575-bit.github.io/Gcn/dalgong-2026-1228/part2-song/ |
| `og.png` · `part1-jeong/og.png` · `part2-song/og.png` | 카톡 공유 미리보기 (1200×630) | — |

## 구성 (두 강의 공통 · 13장)

1. 표지
2. 강사님 특징 (전체 전사 근거만)
3. 1교시: 오늘의 지도 8갈래 / 2교시: 習而時學之 대비표
4. 1교시: S1 핵심 요약 / 2교시: 경험가게 컨셉
5. ~ 8. S2 구조·시연 (소스 요리법 5단계 → 복붙 프롬프트)
9. 복붙 프롬프트 (1교시 5줄 · 2교시 4종)
10. **나에게 적용** (굿모닝펫 · 유희진 부원장님 기준)
11. **같이 들으신 분 적용** (동기 · 1인 사업자 · 강사 · 전문가)
12. **복습 퀴즈 4문항** — 보기를 탭하면 정답 · 해설 · 누적 점수, `↺ 다시 풀기`
13. 정리 · 다음 단계

## 원본 (구글 드라이브)

- 1교시 3S 정리: https://docs.google.com/document/d/1CWAAncEruWqhWeEIEbI_O82X9Xk-UBvq/edit
- 1교시 전체 전사: https://drive.google.com/file/d/1kzB0_CB8KzekspirxMVo8Tje9vSjhFRl/view
- 2교시 3S 정리: https://docs.google.com/document/d/1CKSQ9o7gpjatFw1uajZAze1d8x0D251p/edit
- 2교시 전체 전사: https://drive.google.com/file/d/1Of1C6wlN2xYQFemoTey3KDcBroTip3U0/view
- 폴더: https://drive.google.com/drive/folders/1T1e8SlM9TiE9XUzVLc8cAnnHnkZBDo_u

## 보는 법 · 인쇄

- 폰(760px 이하)에서는 **세로 보기(1열 카드)** 가 기본 — 바로 읽히는 크기. 위쪽 `[가로 보기 | 세로 보기]`로 바꿀 수 있음.
- PC에서는 16:9 가로 슬라이드 — `← →` · 좌우 스와이프 · 화면 좌/우 클릭 · `F` 전체화면 · `O` 목차.
- `[🖨️ 인쇄 / PDF]`(세로 보기에도 있음) → A4 가로 · 1장=1쪽. 세로 보기에서 눌러도 인쇄 직전에 가로 레이아웃으로 바뀌어 1장=1쪽으로 찍힘.
- 복습 퀴즈는 인쇄 시 문제지처럼 보기만 정돈되고, 맨 아래 정답 한 줄이 붙음.

## 다시 만들 때

`work/dalgong_1228_build/` 의 `part1.tpl.html` · `part2.tpl.html` 을 고친 뒤:

```
cd /workspace/work/dalgong_1228_build
python3 build_pages.py     # 템플릿 → work_gcn/site/dalgong-2026-1228/{part1-jeong,part2-song}/index.html
python3 make_og.py         # OG 3장 (Playwright, LD_LIBRARY_PATH=/workspace/pwlibs:/workspace/pwlibs_dbus)
python3 check_slides.py    # 1280·390 실측 + 스크린샷 + 전수 오버플로 점검
python3 check_hub.py       # 모음 페이지 점검
python3 check_pdf.py       # PDF 13쪽 확인
```
