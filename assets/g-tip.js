/* =========================================================
   굿모닝펫 G-시리즈 공통 — 마우스를 올리면 설명이 뜨는 기본규칙
   g-tip.js  (2026-12-16 · v20261216e)

   ▶ 기본규칙
     모든 G-시리즈 화면(GCN·petmate-guide 전 페이지)의 배지·단추·탭·아이콘·
     주요 섹션 머리에는 마우스를 올렸을 때 "무엇인지 / 누르면 무엇이 열리는지"를
     알려 주는 설명(title)이 떠야 한다.

   ▶ 쓰는 법
     ① 이 파일 한 줄만 페이지에 붙이면 끝 — 나머지는 자동입니다.
        <script src="assets/g-tip.js?v=20261216a" defer></script>
     ② 사람이 직접 쓴 설명이 더 정확한 곳은 그 자리에서 정합니다.
        <button data-tip="보호자에게 보낼 문구를 복사합니다">📋 복사</button>
        <span data-tip="none">설명을 붙이지 않을 곳</span>
     ③ 이미 title 이 적혀 있는 요소는 건드리지 않습니다(사람이 쓴 설명이 우선).
     ④ 시트 데이터로 나중에 그려지는 카드도 MutationObserver 로 같은 규칙이 적용됩니다.
     ⑤ 마우스가 닿는 순간 한 번 더 확인하므로, 그려지는 경로가 어떻든 설명은 붙습니다.

   ▶ 설명 문장 규칙
     · 무엇인지 먼저, 이어서 누르면 어떻게 되는지 — "…입니다 — 누르면 …합니다"
     · 40자 안쪽으로 짧게, 전문용어 대신 병원에서 쓰는 말 그대로
     · 되돌릴 수 없는 일(지우기·초기화)은 그 사실을 반드시 함께 적는다
   ========================================================= */
(function (w, d) {
  'use strict';
  if (w.GTIP) return;

  var V = '20261216e';

  /* ---------- 1. 글자 다듬기 ---------- */
  /* 이모지·화살표·괄호·가운뎃점을 걷어 낸 '뼈대 글자'로 사전을 찾는다.
     (사전도 같은 함수로 다듬어 두므로 '📋 문구 복사'와 '문구 복사'가 같은 항목이 된다) */
  var EMOJI = /[\u200d\u20e3\u2190-\u21ff\u2300-\u23ff\u2460-\u24ff\u25a0-\u25ff\u2600-\u27bf\u2b00-\u2bff\u3030\u303d\u3297\u3299\ufe0e\ufe0f\ud83c-\udbff\udc00-\udfff]/g;
  function norm(s) {
    s = String(s == null ? '' : s);
    s = s.replace(EMOJI, ' ');
    s = s.replace(/[「」『』\[\]\(\)\{\}<>《》"'`´“”‘’·•∙…‥:,;|/\\~\-–—+*=^#$%@!?&]/g, ' ');
    s = s.replace(/\s+/g, ' ').trim();
    return s;
  }
  function clip(s, n) {
    s = String(s || '').replace(/\s+/g, ' ').trim();
    return s.length > n ? s.slice(0, n - 1) + '…' : s;
  }

  /* ---------- 2. 사전 — 자주 나오는 말은 그 말에 맞는 설명을 그대로 준다 ---------- */
  var EXACT = {};

  /* 26종 코드 — 이름을 모르는 사람이 화면에서 바로 알 수 있게 */
  var CODES = {
    'GAN': '사입·정산(회계) — 들어온 물건·나간 돈을 맞춰 보는 칸',
    'GBN': '미용·피부 — 미용 뒤 피부 이상을 진료로 잇는 칸',
    'GCN': '진료보드 — 오늘 예약·내원·비대기·검사 대기를 한 화면에 모은 보드',
    'GDN': '검사 결과 해설 — 검사 수치를 보호자 말로 풀어 주는 칸',
    'GEN': '참관·교육 — 보호자 클래스와 참관 신청을 받는 칸',
    'GFN': '맞춤 사료 — 체중·질환에 맞는 사료와 급여량을 정하는 칸',
    'GGN': '이용 안내 — 병원 소개·오시는 길·처음 오는 보호자 안내',
    'GHN': '내원 전 건강관리표 — 보호자가 병원 오기 전에 적어 보내는 상태·질문',
    'GIN': '자료·질문 수첩 — 검사자료 정리와 보호자 질문에 근거로 답하는 칸',
    'GJN': '생일 엽서·선물 — 생일 카드와 모바일 쿠폰을 보내는 칸',
    'GKN': '처방·복약 — 처방 설명과 내복약·안약 시간표',
    'GLN': '라벨·재고 — 약봉투·제품 라벨과 품목명을 통일하는 칸',
    'GMN': '매뉴얼·온보딩 — 새 직원이 혼자 익히는 업무 매뉴얼',
    'GNN': 'AI 자동화 — 누아·피클이 대신 처리하는 일',
    'GON': '개원 스토리 — 병원이 시작된 이야기',
    'GPN': '자리 지도 — 원무·진료·검사 자리와 그날 할 일',
    'GQN': '보고 퀴즈 — 직원이 보고 배우는 확인 퀴즈',
    'GRN': '채용·면접 — 구인 공고와 면접 안내',
    'GSN': '재구매·주문 — 보호자가 쓰던 것을 다시 주문하는 칸',
    'GTN': '카톡 안내 — 진료 메모 하나로 보호자 카톡 문구를 만드는 칸',
    'GUN': '응급 대처 — 갑자기 안 좋을 때 순서대로 보는 칸',
    'GVN': '진료 신청 — 보호자가 진료를 신청하는 칸',
    'GWN': '체중·만성질환 — 체중 기록과 만성질환 관리',
    'GXN': '미내원·03 마감 — 오지 않은 아이와 마감 확인을 정리하는 칸',
    'GYN': '연간 백신·검진 — 1년 주기 예방접종·검진 일정',
    'GZN': '제로 청소 — 수술실·마감 청소 체크'
  };
  Object.keys(CODES).forEach(function (k) { EXACT[k] = CODES[k] + ' (G-시리즈 ' + k + ')'; });

  /* 코드가 이름과 함께 적힌 단추 — "건강관리표 (GHN)" 같은 것 */
  var NAME_OF = {
    'GAN': '사입·정산', 'GBN': '미용·피부', 'GCN': '진료보드', 'GDN': '검사 결과 해설',
    'GEN': '참관·교육', 'GFN': '맞춤 사료', 'GGN': '이용 안내', 'GHN': '내원 전 건강관리표',
    'GIN': '자료·질문 수첩', 'GJN': '생일 엽서·선물', 'GKN': '처방·복약', 'GLN': '라벨·재고',
    'GMN': '매뉴얼', 'GNN': 'AI 자동화', 'GON': '개원 스토리', 'GPN': '자리 지도',
    'GQN': '보고 퀴즈', 'GRN': '채용', 'GSN': '재구매·주문', 'GTN': '카톡 안내',
    'GUN': '응급 대처', 'GVN': '진료 신청', 'GWN': '체중 기록', 'GXN': '미내원·03 마감',
    'GYN': '연간 백신·검진', 'GZN': '제로 청소'
  };

  /* GCN·원무과 화면의 배지 */
  var A_TIP = '보호자 추가 내용이 있는 아이 — 혹 기록·건강관리표(GHN)·카톡 문의·사진 중 하나가 있는 아이';
  var BADGES = {
    'A 혹': '혹(종괴) 기록이 있는 아이 — 차트·건강관리표·혹 모음에 기록이 있습니다',
    'A플러스 자료': '검사자료가 있는 아이 — 보호자가 가져온 결과지·사진이 카드에 붙어 있습니다',
    '확정': '확정 예약으로 오는 아이',
    '비대기': '예약 없이 오는 아이(비대기) — 순서대로 진료합니다',
    '비예약대기': '예약 없이 오는 아이(비대기) — 순서대로 진료합니다',
    '처방': '처방만 받으러 오는 아이(진료 없음)',
    '답변': '답변용 — 오늘 진료 예약은 없고 보호자 문의에 답만 하면 되는 건',
    '답변만': '답변용 — 오늘 진료 예약은 없고 보호자 문의에 답만 하면 되는 건',
    '답변 대기': '아직 원장님 답변을 보내지 않은 문의',
    '바로 답변 필요': '지금 답해야 하는 보호자 카톡 문의',
    '답변 완료': '원장님 답변이 이미 보호자에게 나간 문의 — 기록 확인용',
    'GHN 접수': '건강관리표 접수 — 보호자가 내원 전에 적어 보낸 상태·질문(진료 전 참고용)',
    'GHN 미매칭': '예약표에 없는 건강관리표 자동 접수 — 원무과가 예약 등록 여부를 확인할 건',
    '진료 아님': '오늘 진료 예약 없이 답변만 필요한 건',
    '원장님 소견': '원장님이 남긴 소견이 붙은 건',
    '원장님 확인 필요': '원장님이 정해 주셔야 다음 준비가 되는 건',
    '오늘 약 준비 확인': '오늘 처방 방향을 정해야 내일 약 수령 준비가 되는 건',
    '답변만 필요': '오늘 진료 예약은 없고 답변만 하면 되는 문의',
    '답변 필요': '오늘 진료 예약은 없고 답변만 하면 되는 문의',
    '보호자 카톡 문의': '보호자가 카톡으로 보낸 문의',
    '차트 예약 예약표 미등록': '차트에는 예약이 있는데 예약표에 아직 올라오지 않은 줄',
    '오늘 추가 현장대기': '오늘 현장에서 추가된 줄 — 예약표에는 아직 없습니다',
    '수술': '수술 예정인 아이',
    '치과': '치과 처치가 있는 아이',
    '아포퀠': '아포퀠 복용 중 — 처방·급여를 확인할 아이',
    '혹제거': '혹 제거 수술이 있는 아이',
    '중성화': '중성화 수술이 있는 아이',
    '내시경': '내시경 검사가 있는 아이',
    '관절': '관절 처치가 있는 아이',
    '결석': '결석 처치가 있는 아이',
    '장내처치': '장내 처치(FMT 등)가 있는 아이'
  };
  Object.keys(BADGES).forEach(function (k) { EXACT[norm(k)] = BADGES[k]; });

  /* 단추·탭 — 누르면 무엇이 되는지 */
  var ACTIONS = {
    '복사': '클립보드에 복사합니다 — 카톡·문자에 그대로 붙여넣으세요',
    '문구 복사': '이 문구를 클립보드에 복사합니다 — 카톡·문자에 그대로 붙여넣으세요',
    '문구 복사하기': '이 문구를 클립보드에 복사합니다 — 카톡·문자에 그대로 붙여넣으세요',
    '카톡 문구 복사': '보호자에게 보낼 카톡 문구를 복사합니다',
    '짧은 링크': '이 페이지의 짧은 주소(is.gd)를 만들어 복사합니다 — 카톡에 붙이기 좋게',
    '링크 복사': '이 페이지 주소를 복사합니다',
    '주소 복사': '이 페이지 주소를 복사합니다',
    '카톡으로 공유': '카카오톡 공유 창을 엽니다 — 보호자에게 바로 보낼 수 있습니다',
    '카톡으로 보내기': '카카오톡 공유 창을 엽니다 — 보호자에게 바로 보낼 수 있습니다',
    '인쇄': '인쇄 화면을 엽니다',
    'A4 1장 인쇄': 'A4 한 장으로 인쇄합니다 — 보호자에게 종이로 드릴 때',
    '닫기': '닫습니다',
    '저장': '이 기기에 저장합니다 — 다음에 열 때 그대로 나옵니다',
    '이 기기에 저장': '이 기기(브라우저)에 저장합니다 — 다음에 열 때 그대로 나옵니다',
    '프로필 저장': '프로필 정보를 이 기기에 저장합니다',
    '초기화': '지금까지 입력한 내용을 모두 지웁니다 — 되돌릴 수 없습니다',
    '기본 목록으로': '직접 올린 목록을 지우고 기본 목록으로 되돌립니다',
    '연결 해제': '연결한 파일·목록을 이 기기에서 뗍니다',
    '지우기': '지웁니다 — 되돌릴 수 없습니다',
    '삭제': '지웁니다 — 되돌릴 수 없습니다',
    '모두 지우기': '전부 지웁니다 — 되돌릴 수 없습니다',
    '표 비우기': '표에 적은 내용을 모두 지웁니다',
    '결과 버리기': '지금 만든 결과를 버립니다',
    '추가': '한 칸을 더 만듭니다',
    '줄 추가': '표에 한 줄을 더 만듭니다',
    '기록 추가': '오늘 기록을 한 줄 더 남깁니다',
    '파일 올리기': '내 컴퓨터·휴대폰에서 파일을 고르는 창이 열립니다',
    '파일 선택': '내 컴퓨터·휴대폰에서 파일을 고르는 창이 열립니다',
    '불러오기': '저장해 둔 내용을 불러옵니다',
    '글 목록 불러오기': '연결한 블로그 글 목록을 새로 불러옵니다',
    '목록 붙여넣기': '복사해 둔 목록을 붙여넣어 연결합니다',
    '이 목록으로 연결': '붙여넣은 목록을 이 화면에 연결합니다',
    '열기': '새 창에서 엽니다',
    '페이지 열기': '이 칸의 페이지를 새 창에서 엽니다',
    '전체 보기': '접힌 것을 모두 펼쳐 봅니다',
    '전체 보기 펼치기': '26칸 전체를 펼쳐 봅니다',
    '지금 단계만': '지금 단계만 보이게 접습니다',
    '미리보기': '실제로 보낼 모습을 미리 봅니다',
    '펼치기': '접힌 내용을 펼칩니다',
    '접기': '펼친 내용을 접습니다',
    '다시 만들기': '같은 조건으로 다시 만듭니다',
    '새로 만들기': '처음부터 다시 만듭니다',
    '자동으로 다시 고르기': '조건에 맞는 카드·글을 다시 골라 줍니다',
    '다른 카드로 바꾸기': '이번에는 다른 카드로 바꿔 봅니다',
    '이 주제로 만들기': '이 주제로 문구를 만듭니다',
    '정답 펼치기': '정답과 해설을 펼칩니다',
    '저장하고 바로 보기': '저장한 뒤 바로 결과 화면을 엽니다',
    '이 명함 공유하기': '명함 주소를 공유합니다',
    '연락처 저장': '연락처 파일(.vcf)로 저장합니다 — 휴대폰 주소록에 들어갑니다',
    '전화': '전화를 겁니다',
    '문자': '문자를 보냅니다',
    '오늘': '오늘 날짜로 봅니다',
    '오늘로': '오늘 날짜로 돌아옵니다',
    '이전': '앞 화면으로 갑니다',
    '다음': '다음 화면으로 갑니다',
    '건강관리법 7종': '심장·신장·관절·피부·치과·체중·컨디션 7가지 관리법으로 갑니다',
    '기사': '관련 기사(외부 링크)를 엽니다',
    '전체': '전체를 한 번에 봅니다',
    '세팅': '병원 이름·슬로건·카톡·테마를 바꾸는 설정을 엽니다',
    '새로고침': '최신 자료로 다시 불러옵니다',
    '펫메이트 링크': '보호자에게 함께 보낼 펫메이트 카드뉴스',
    '슬로건 응원 한 줄 포함': '문구에 병원 슬로건·응원 한 줄이 들어갑니다',
    '400자 미만': '카톡은 400자까지 한 번에 보입니다 — 지금은 그 안에 들어갑니다',
    '앞뒤 따옴표 없이': '복사할 때 앞뒤 따옴표를 빼고 보냅니다'
  };
  Object.keys(ACTIONS).forEach(function (k) { if (!EXACT[norm(k)]) EXACT[norm(k)] = ACTIONS[k]; });

  /* 아이콘만 있는 단추 — 글자를 걷어 내면 빈 값이 되므로 기호 그대로 찾는다 */
  var ICON_RAW = {
    '×': '닫기 — 이 창을 접습니다',
    '✕': '닫기 — 이 창을 접습니다',
    '✖': '닫기 — 이 창을 접습니다',
    '＋': '추가 — 한 칸을 더 만듭니다',
    '+': '추가 — 한 칸을 더 만듭니다',
    '−': '빼기 — 한 칸 줄입니다',
    '-': '빼기 — 한 칸 줄입니다',
    '▾': '펼치기·접기',
    '▴': '펼치기·접기',
    '▼': '펼치기',
    '▶': '펼치기',
    '◀': '이전',
    '↗': '새 창에서 엽니다',
    '↺': '다시 만듭니다',
    '🔄': '새로 고칩니다',
    '⚙': '설정을 엽니다',
    '🔍': '찾기'
  };
  var ICONS = {
    '더보기': '숨은 항목을 더 봅니다'
  };
  Object.keys(ICONS).forEach(function (k) { EXACT[norm(k)] = ICONS[k]; });

  /* G-시리즈 밖에서 자주 쓰는 말 */
  var COMMON = {
    '보호자용': '보호자에게 보여 드리는 화면으로 봅니다',
    '직원용': '직원이 쓰는 화면으로 봅니다',
    '원무과': '원무과(데스크) 화면으로 봅니다',
    '진료과': '진료과 화면으로 봅니다',
    '검사실': '검사실 화면으로 봅니다',
    '원장님': '원장님이 쓰는 화면으로 봅니다',
    '강아지': '강아지용으로 봅니다',
    '고양이': '고양이용으로 봅니다',
    '건강관리표 GHN': CODES.GHN,
    '검사 해설 GDN': CODES.GDN,
    '진료보드 GCN': CODES.GCN,
    '체중 기록 GWN': CODES.GWN,
    '카톡 안내 GTN': CODES.GTN,
    'G-SOS': '아이가 안 좋을 때 보호자가 사진·영상과 4가지 문진을 올리는 칸',
    'G-SOS 문진': '상태 사진·영상 / 먹는 사료·간식·보조제 / 먹는 약·최근 변화 / 배변·증상 주기 네 가지',
    'G-30N': '하루 투약·보조제 시간표 — 식전·식후 순서까지 한 장에',
    'G-CARE7': '원장님 건강관리법 7종 — 심장·신장·관절·피부·치과·체중·컨디션',
    'CKD': '신부전(만성신장질환) — IRIS 1~4단계로 나눠 관리',
    'KRSL': '코미팜 검체 신청 — 의뢰서 작성부터 출력까지',
    'G-IN': '보험소견서 — 보험 청구에 필요한 서류 작성',
    'G-L-N': '라벨·재고 관리 — 품목명과 재고를 한 장에',
    'G-A-N': '사입·정산 — 거래명세서와 재고를 맞춰 보기',
    'G-P-N': '자리 지도 — 원무·진료·검사 자리와 그날 할 일',
    'G-T-N': '카톡 안내 — 진료 메모 하나로 400자 카톡 문구 만들기',
    '펫메이트': '펫메이트 카드뉴스를 엽니다',
    '인스타': '인스타그램에서 봅니다',
    'NEW': '새로 만든 칸입니다',
    '신규': '새로 만든 칸입니다',
    'G NET': 'A~Z 26칸 그물망 포털',
    'A Z 26 HEX': 'A부터 Z까지 26칸 벌집 — 칸을 누르면 설명과 페이지 열기가 뜹니다'
  };
  Object.keys(COMMON).forEach(function (k) { if (!EXACT[norm(k)]) EXACT[norm(k)] = COMMON[k]; });

  /* ---------- 3. 규칙 — 사전에 없는 말은 말투를 보고 문장을 만든다 ---------- */
  /* 순서가 중요하다: 위에서 먼저 걸리는 규칙이 이긴다 */
  var RULES = [
    /* 글자 수 안내 */
    { re: /^\d+\s*자(\s*\/\s*400자.*)?$|^공백 포함.*자|\d+\s*\/\s*400자/, fn: function () {
        return '지금 쓴 글자 수 — 카톡은 400자까지 한 번에 보입니다';
      } },

    /* 둘 중 하나를 고르는 단추(방식 선택) */
    { re: /./, test: function (el) { return !!(el.getAttribute && el.getAttribute('aria-pressed') !== null); },
      fn: function (el) { return clip(txt(el), 26) + ' — 누르면 이 방식으로 바뀝니다'; } },

    /* GCN — 카드 이름 앞 A 배지(보호자 추가 내용) */
    { re: /^A$/, test: function (el) { return /aflag/.test(cls(el)); },
      fn: function () { return A_TIP; } },

    /* GCN — 이름·배지·시각이 붙은 카드 머리 */
    { re: /^[\d:~\s]*$/, test: function (el) { return /(^|\s)time(\s|$)/.test(cls(el)); },
      fn: function (el) { return '예약 시각 ' + txt(el) + ' — 이 시간에 오는 아이입니다'; } },

    /* 답변 완료·대기 배지 */
    { re: /답변\s*완료/, fn: function () { return BADGES['답변 완료'] + ' — 눌러서 답변 전문을 봅니다'; } },
    { re: /답변\s*(대기|전)|아직\s*답변/, fn: function () { return BADGES['답변 대기']; } },
    { re: /바로\s*답변\s*필요/, fn: function () { return BADGES['바로 답변 필요']; } },

    /* 지난 날짜 미답변 */
    { re: /(\d{1,2}\/\d{1,2})\s*(어제|오늘|\d+일\s*전)?\s*미답변/, fn: function (el) {
        return '이 날짜에 들어온 문의 — 아직 답변 전입니다';
      } },

    /* 다음 예약 */
    { re: /^다음\s*예약/, fn: function (el) {
        return '이 아이의 다음 예약 — ' + clip(txt(el).replace(/^다음\s*예약\s*/, ''), 24) + ' (차트 기준)';
      } },
    { re: /^다음\s*예약\s*없음|다음\s*예약\s*없음/, fn: function () {
        return '차트에 오늘 이후 예약이 없는 아이 — 필요하면 원무과에 예약을 잡아 달라고 하세요';
      } },

    /* 사진·영상 개수 배지 */
    { re: /^(사진|영상|카톡)\s*\d+\s*(장|편|건)$/, fn: function (el) {
        return '보호자가 보낸 ' + txt(el) + ' — 카드를 펼치면 바로 보입니다';
      } },
    { re: /^보호자\s*(사진|영상)/, fn: function () { return '보호자가 보낸 사진·영상 — 카드를 펼치면 그 자리에서 열립니다'; } },

    /* GHN 접수 */
    { re: /^GHN\s*(접수|건강관리표)/, fn: function () { return BADGES['GHN 접수']; } },
    { re: /GHN\s*미매칭/, fn: function () { return BADGES['GHN 미매칭']; } },

    /* 예약 구분 */
    { re: /^(📅\s*)?예약$/, fn: function () { return '확정 예약으로 오는 아이'; } },
    { re: /비대기|비예약대기/, fn: function (el) {
        return '예약 없이 오는 아이(비대기)' + (/\d{1,2}:\d{2}/.test(txt(el)) ? ' — ' + txt(el).match(/\d{1,2}:\d{2}/)[0] : '');
      } },
    { re: /^💊\s*처방$|^처방$/, fn: function () { return '처방만 받으러 오는 아이(진료 없음)'; } },
    { re: /^❓\s*예약\s*확인$/, fn: function () { return '오늘 예약표에서 같은 아이를 찾지 못했습니다 — 원무과 확인이 필요합니다'; } },

    /* 오늘 추가·차트 예약 */
    { re: /^오늘\s*추가/, fn: function (el) { return '오늘 현장에서 추가된 줄 — ' + clip(txt(el).replace(/^오늘\s*추가\s*·?\s*/, ''), 20) + ' (예약표에는 아직 없음)'; } },
    { re: /^차트\s*예약/, fn: function () { return BADGES['차트 예약 예약표 미등록']; } },

    /* 수술 */
    { re: /^수술$/, fn: function () { return BADGES['수술']; } },
    { re: /^치과$/, fn: function () { return BADGES['치과']; } },

    /* 원장님 소견·확인 */
    { re: /원장님\s*(소견|확인)/, fn: function () { return '원장님이 봐 주셔야 정해지는 건'; } },

    /* 시술 체크 */
    { re: /^시술\s*체크|^\+?\s*시술/, fn: function () { return '무전을 듣고 + (했다)·− (안 했다)로 바로 남기는 칸'; } },

    /* 묶음 머리 단추 — ①②③ 번호가 없어도(🩺·📄·💳 같은 아이콘으로 시작해도)
       '누르면 이 묶음을 펼치거나 접습니다'로 알려 준다(12/16 — 카드 ④칸이 '자료 없음 — 표시입니다'로 뜸) */
    { re: /./, test: function (el) { return el.tagName === 'BUTTON' && isHead(el.parentNode); },
      fn: function (el) { return clip(txt(el).replace(/[›▸▾▴▲▼→]\s*$/, '').replace(/\s+/g, ' '), 26) + ' — 누르면 이 묶음을 펼치거나 접습니다'; } },

    /* 아코디언 머리 ①②③ */
    { re: /^[①②③④⑤⑥⑦⑧⑨⑩]\s*\S/, test: function (el) { return isHead(el); },
      fn: function (el) { return clip(txt(el).replace(/^[①②③④⑤⑥⑦⑧⑨⑩]\s*/, ''), 24) + ' — 누르면 이 묶음을 펼치거나 접습니다'; } },

    /* 26칸 벌집 */
    { re: /^[A-Z]$/, test: function (el) { return /(^|\s)(hex|cell|hx)/.test(cls(el)) || /hex/.test(cls(el.parentNode || {})); },
      fn: function (el) { return 'G-' + txt(el).trim() + ' 칸 — 누르면 이 칸의 설명과 페이지 열기가 뜹니다'; } },

    /* 조건 고르는 칩 */
    { re: /./, test: function (el) { return /(^|\s)fchip(\s|$)/.test(cls(el)); },
      fn: function (el) { return clip(txt(el), 22) + ' — 누르면 이 조건만 골라 봅니다'; } },

    /* 사진·파일 고르기 — 단추 글자가 짧은 것만(카드의 '🩺 검사결과지·임상 사진·혹 기록' 같은
       긴 묶음 머리를 '사진 고르기'로 잘못 집던 것 방지) */
    { re: /사진|갤러리|앨범/, test: function (el) { return el.tagName === 'BUTTON' && norm(txt(el)).length <= 14; },
      fn: function () { return '내 휴대폰·컴퓨터에서 사진을 고르는 창이 열립니다'; } },
    { re: /(읽기|읽어)/, test: function (el) { return el.tagName === 'BUTTON' && norm(txt(el)).length <= 16; },
      fn: function () { return '올린 표·사진을 이 링크 안에서 다시 읽어 표로 만듭니다'; } },
    { re: /(체험|샘플|예시)/, test: function (el) { return el.tagName === 'BUTTON' && norm(txt(el)).length <= 16; },
      fn: function () { return '예시 자료로 먼저 해 보는 화면이 열립니다'; } },

    /* 단추 글자 꼬리말로 하는 일반 규칙 (가장 마지막에 둔다) */
    { re: /복사|복사하기$/, fn: function () { return '클립보드에 복사합니다 — 카톡·문자에 그대로 붙여넣으세요'; } },
    { re: /공유|보내기$/, fn: function () { return '공유 창을 엽니다 — 보호자에게 바로 보낼 수 있습니다'; } },
    { re: /인쇄|출력$/, fn: function (el) { return '인쇄 화면을 엽니다' + (/A4/.test(txt(el)) ? ' — A4 한 장으로 나옵니다' : ''); } },
    { re: /저장$/, fn: function () { return '이 기기에 저장합니다 — 다음에 열 때 그대로 나옵니다'; } },
    { re: /(모두|전부)?\s*(지우기|삭제|비우기|초기화|해제)$/, fn: function () { return '지웁니다 — 되돌릴 수 없습니다'; } },
    { re: /(추가|만들기|더하기)$/, fn: function (el) { return clip(txt(el), 20) + ' — 누르면 한 칸 더 만듭니다'; } },
    { re: /(올리기|불러오기|선택)$/, fn: function () { return '내 컴퓨터·휴대폰에서 파일을 고르는 창이 열립니다'; } },
    { re: /(펼치기|펼쳐)$/, test: function (el) { return el.tagName !== 'A'; }, fn: function () { return '누르면 내용이 그 자리에서 펼쳐집니다'; } },
    { re: /(접기|닫기)$/, test: function (el) { return el.tagName !== 'A'; }, fn: function () { return '누르면 다시 접습니다'; } }
  ];

  /* 사전 찾기 순서 — 긴 말부터(「카톡 문구 복사」가 「복사」보다 먼저) */
  var EXACT_KEYS = Object.keys(EXACT).sort(function (a, b) { return b.length - a.length; });

  /* ---------- 4. 요소 읽기 도구 ---------- */
  function cls(el) { return (el && el.className && typeof el.className === 'string') ? el.className : ''; }
  function txt(el) {
    if (!el) return '';
    var t = el.getAttribute && el.getAttribute('aria-label');
    if (t && !String(el.textContent || '').trim()) return String(t).replace(/\s+/g, ' ').trim();
    return String(el.textContent || '').replace(/\s+/g, ' ').trim();
  }
  function href(el) { return (el && el.getAttribute && el.getAttribute('href')) || ''; }
  function hostOf(h) {
    try { if (!h || h.charAt(0) === '#' || h.indexOf('javascript') === 0) return ''; return new URL(h, d.baseURI).hostname.replace(/^www\./, ''); }
    catch (e) { return ''; }
  }
  function isHead(el) {
    var tag = (el && el.tagName || '').toUpperCase();
    if (/^H[1-6]$/.test(tag)) return true;
    return /(^|\s)(sec|acc|accbtn|fold|foldbtn|dept|hokttl|inqsec|anscap|head|chead)(\s|$)/.test(cls(el));
  }

  /* ---------- 5. 이 요소에 설명을 붙일지 판단 ---------- */
  var LEAF = /(^|\s)(bdg|badge|chip|chips|chipc|chipmedia|srcchip|code-chip|eng-chip|rk|tg|kind|aflag|flag|tag|tab|tabs|btn|xlsxbtn|mbtn|bpbtn|role-btn|match-btn|linkbtn|pill|svc|time|acc-?btn|accbtn|foldbtn|sec|hoklab|ansfoldbtn|count|count-badge|cnt-badge)(\s|$)/;
  var CONTAINER = /(^|\s)(badges|chips|tabs|btns|btnrow|inqbox|ansbox|card|chead|wrap|box|list|grid)(\s|$)/;

  function candidates(root) {
    var out = [], seen = 0;
    var sel = 'button,a[href],summary,[role="tab"],img[alt],h3,h4';
    var list = (root.querySelectorAll ? root.querySelectorAll(sel) : []);
    for (var i = 0; i < list.length; i++) out.push(list[i]);
    /* 사람이 쓴 data-tip */
    var dt = root.querySelectorAll ? root.querySelectorAll('[data-tip]') : [];
    for (var j = 0; j < dt.length; j++) out.push(dt[j]);
    /* 배지·탭·아이콘 — class 이름으로 */
    var all = root.querySelectorAll ? root.querySelectorAll('span,b,i,em,div,label,strong') : [];
    for (var k = 0; k < all.length && seen < 4000; k++) {
      var el = all[k], c = cls(el);
      if (!c || !LEAF.test(c)) continue;
      if (CONTAINER.test(c) && el.querySelector('button,a')) continue;   /* 묶음 칸은 건너뛴다 */
      seen++;
      out.push(el);
    }
    return out;
  }

  /* ---------- 6. 설명 만들기 ---------- */
  function tipFor(el) {
    /* ① 사람이 직접 적은 설명 */
    var own = el.getAttribute && el.getAttribute('data-tip');
    if (own) {
      own = String(own).trim();
      if (own.toLowerCase() === 'none') return null;
      return own;
    }
    /* ② 이미 title 이 있으면 그대로 둔다 */
    if (el.getAttribute && el.getAttribute('title')) return null;

    /* ②-1 안에 단추·링크가 들어 있는 묶음 칸은 설명을 만들지 않는다.
       안의 단추가 제 설명을 갖고, 묶음 칸에 설명이 붙으면 마우스를 올렸을 때
       안쪽 글자를 읽어 만든 엉뚱한 설명이 그 위에 뜬다 — 카드의
       '🩺 검사결과지·임상 사진·혹 기록' 칸이 안의 'GHN 건강관리표 결과지 열기' 링크
       글자를 읽어 '내원 전 건강관리표(GHN)' 설명이 단추에 뜨던 것(12/16 폴 카드 지적) */
    if (el.querySelector && el.querySelector('button,a[href],summary,[role="tab"]')) return null;

    var raw = txt(el);
    var n = norm(raw);
    if (!n) {
      var icon = ICON_RAW[String(raw).trim()];
      if (icon) return icon;
      return null;
    }

    /* 이미지는 alt 를 그대로 (너무 길면 줄인다) */
    if (el.tagName === 'IMG') {
      var alt = norm(el.getAttribute('alt') || '');
      return alt ? clip(alt, 60) + ' (그림)' : null;
    }

    /* ③ 코드가 들어 있는 단추 — "건강관리표 (GHN)" "G-C-N" 같은 것
       단추 글자 자체가 코드일 때만 쓴다(짧은 글자). 긴 본문 속에 코드가 섞여 있어도
       그 본문을 설명으로 쓰지 않는다 — 카드 본문에서 'GHN'을 주워 오던 오매칭 방지 */
    if (n.length <= 28) {
      var codeHit = String(raw).toUpperCase().replace(/[^A-Z0-9]/g, ' ').match(/\b(G\s?[A-Z]\s?[A-Z])\b/);
      var gm = String(raw).match(/G-?([A-Z])-?([A-Z])/i);
      if (gm) {
        var code = 'G' + gm[1].toUpperCase() + gm[2].toUpperCase();
        var name = NAME_OF[code];
        if (name) return name + ' (' + code + ') — 누르면 이 칸으로 갑니다';
      }
      if (codeHit) {
        var c2 = codeHit[1].replace(/\s/g, '');
        if (NAME_OF[c2]) return NAME_OF[c2] + ' (' + c2 + ') — 누르면 이 칸으로 갑니다';
      }
    }

    /* ④ 사전에 있는 말 — 정확히 같은 것부터, 이어 붙은 말 다음 */
    if (EXACT[n]) return EXACT[n];
    if (n.length <= 20) {
      for (var i = 0; i < EXACT_KEYS.length; i++) {
        var kk = EXACT_KEYS[i];
        if (kk.length < 4) continue;
        if (n.indexOf(kk) === 0) return EXACT[kk];
      }
    }

    /* ⑤ 규칙 */
    for (var r = 0; r < RULES.length; r++) {
      var R = RULES[r];
      if (R.test && !R.test(el)) continue;
      if (R.re.test(n) || R.re.test(raw)) {
        var out = R.fn(el, n);
        if (out) return out;
      }
    }

    /* ⑥ 마지막 — 링크는 어디로 가는지, 단추는 무엇을 하는지 */
    var h = href(el);
    var short = clip(n || raw, 24);
    /* 제목(H1~H6)은 그 자체가 설명 — 사전·규칙에 걸린 것만 */
    if (/^H[1-6]$/.test(el.tagName)) return null;
    /* 꼬리표·구분 배지는 글자 자체가 표시라 사전·규칙에 걸리지 않으면 두지 않는다 */
    if (/(^|\s)(tag|tg|kind|rk|flag|code-chip|eng-chip|srcchip)($|\s)/.test(cls(el))) return null;
    if (el.tagName === 'A' && h) {
      var host = hostOf(h);
      if (h.charAt(0) === '#') return '이 화면의 ' + short + ' 자리로 이동합니다';
      return short + (host ? ' — ' + host + ' 로 이동합니다' : ' — 누르면 열립니다');
    }
    if (el.tagName === 'BUTTON' || el.getAttribute('role') === 'tab' || /btn/i.test(cls(el))) {
      if (n.length > 40) return '누르면 이 내용이 펼쳐집니다';
      return short ? short + ' — 누르면 실행됩니다' : '누르면 실행됩니다';
    }
    if (n.length > 30) return null;
    /* 꼬리표·배지 모양의 글자는 그 자체가 표시라, 설명을 따로 만들지 않으면 두지 않는다 */
    if (/(^|\s)(bdg|badge|bdges|chip|tag|tg|svc|pill|flag|rk)($|\s)/.test(cls(el))) return null;
    return short ? short + ' — ' + kindOf(el) : null;
  }

  function kindOf(el) {
    var c = cls(el);
    if (/bdg|badge/.test(c)) return '이 아이에게 붙은 표시입니다';
    if (/chip/.test(c)) return '누르면 내용이 펼쳐집니다';
    if (/tab/.test(c)) return '누르면 이 화면으로 바뀝니다';
    if (/tag|tg/.test(c)) return '이 건에 붙은 표시입니다';
    return '표시입니다';
  }

  /* ---------- 7. 붙이기 ---------- */
  var COUNT = 0;
  function apply(root) {
    if (!root) return 0;
    var els = candidates(root === d ? d.body || d : root);
    var n = 0;
    for (var i = 0; i < els.length; i++) {
      var el = els[i];
      if (!el || el.nodeType !== 1) continue;
      if (el.getAttribute('data-gtip') === '1') continue;
      if (el.closest && el.closest('[data-tip="none"]')) continue;
      var tip = null;
      try { tip = tipFor(el); } catch (e) { tip = null; }
      if (tip) { el.setAttribute('title', tip); el.setAttribute('data-gtip', '1'); n++; }
      else el.setAttribute('data-gtip', '0');
    }
    COUNT += n;
    return n;
  }

  /* ---------- 8. 새로 그려지는 카드에도 같은 규칙 ---------- */
  var pending = null;
  function schedule(nodes) {
    if (pending) return;
    pending = setTimeout(function () {
      pending = null;
      for (var i = 0; i < nodes.length; i++) {
        var nd = nodes[i];
        if (nd && nd.nodeType === 1) { try { apply(nd); } catch (e) {} }
      }
      nodes.length = 0;
    }, 120);
  }
  var BUF = [];
  function observe() {
    if (!w.MutationObserver || !d.body) return;
    var mo = new MutationObserver(function (recs) {
      for (var i = 0; i < recs.length; i++) {
        var a = recs[i].addedNodes;
        for (var j = 0; j < a.length; j++) if (a[j].nodeType === 1) BUF.push(a[j]);
      }
      if (BUF.length) schedule(BUF);
    });
    mo.observe(d.body, { childList: true, subtree: true });
  }

  /* ---------- 9. 마우스가 닿는 순간 한 번 더 (어떤 경로로 그려졌든) ---------- */
  function onOver(e) {
    var t = e.target;
    if (!t || t.nodeType !== 1) return;
    if (t.getAttribute && t.getAttribute('title')) return;
    var el = (t.closest ? t.closest('button,a[href],summary,[role="tab"],[class*="bdg"],[class*="chip"],[class*="tag"],[class*="tab"]') : null) || t;
    if (el.getAttribute && !el.getAttribute('title')) {
      var tip = null;
      try { tip = tipFor(el); } catch (err) { tip = null; }
      if (tip) el.setAttribute('title', tip);
    }
  }

  /* ---------- 10. 시작 ---------- */
  function boot() {
    try { apply(d.body || d); } catch (e) {}
    try { observe(); } catch (e) {}
    try { d.addEventListener('mouseover', onOver, true); } catch (e) {}
    /* 시트·스크립트가 늦게 그리는 화면 — 한 번 더 훑는다 */
    setTimeout(function () { try { apply(d.body || d); } catch (e) {} }, 900);
    setTimeout(function () { try { apply(d.body || d); } catch (e) {} }, 2600);
  }

  w.GTIP = {
    version: V,
    apply: function (root) { return apply(root || d.body || d); },
    count: function () { return COUNT; },
    explain: tipFor,
    codes: CODES
  };

  if (d.readyState === 'loading') d.addEventListener('DOMContentLoaded', boot);
  else boot();
})(window, document);
