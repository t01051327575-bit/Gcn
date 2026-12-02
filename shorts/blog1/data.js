/* 아이가 말하는 뉴스 1호 · 쇼츠 장면 데이터
   headline / narr 에서 *별표* 로 감싼 단어는 강조(핑크) 색으로 표시됩니다.
   \n 은 그 자리에서 줄을 바꿉니다(어절 중간 줄바꿈 없음). */
window.SHORTS_DATA = {
  series: "아이가 말하는 뉴스",
  episode: "1호",
  brand: "분당 굿모닝펫동물병원",
  brandSub: "goodpet",
  scenes: [
    {
      n: 1,
      badge: "아이가 말하는 뉴스 1호",
      headline: "엄마, 나 오늘도\n*발이* 간질간질해요",
      img: "img/scene1.jpg",
      body: { type: "quote", a: "밤마다 앞발을 핥고, 귀를 긁는 아이", b: "벌써 두 달째예요" },
      narr: "엄마, 나 오늘도 발이 간질간질해요. 자꾸 앞발을 핥게 돼요."
    },
    {
      n: 2,
      badge: "아이의 고민",
      headline: "그냥 버릇이 아니라\n*몸이 보내는* 신호예요",
      img: "img/scene2.jpg",
      body: { type: "chips", chips: ["발 핥기", "귀 긁기", "밤에 자주 깨기"], note: "2주 넘게 이어지면 진료가 필요해요" },
      narr: "그냥 버릇이 아니라, 몸이 보내는 신호예요."
    },
    {
      n: 3,
      badge: "오늘의 새 소식",
      headline: "미국에서 허가된\n*75일* 알레르기 주사",
      img: "img/scene3.jpg",
      body: { type: "stat", big: "4~8주 → *75일*", label: "같은 계열 주사의 간격이 길어졌어요", src: "Cytopoint Plus · 2026.11.11 USDA 허가" },
      narr: "미국에선 75일짜리 알레르기 주사가 허가됐어요."
    },
    {
      n: 4,
      badge: "꼭 함께 보세요",
      headline: "미국 허가와\n*국내 허가*는 다릅니다",
      img: "img/scene4.jpg",
      body: {
        type: "compare",
        rows: [
          { k: "미국", v: "알레르기 피부염 허가 완료", tone: "us" },
          { k: "한국", v: "허가·출시 확인 안 됨 (12.1 기준)", tone: "kr" }
        ]
      },
      narr: "다만 국내 허가와 출시는 별개예요."
    },
    {
      n: 5,
      badge: "굿모닝펫에서는",
      headline: "원인부터 끝까지\n*한 원장님*이 봅니다",
      img: "img/scene5.jpg",
      body: {
        type: "cta",
        line1: "분당 굿모닝펫동물병원 · 장봉환 원장 1:1 평생주치의",
        line2: "1년 예약 마감 · 카톡 GoodPet 문의",
        note: "정확한 원인 감별부터 관리까지, 같은 원장님이 이어서 봅니다"
      },
      narr: "원인부터 끝까지, 장봉환 원장님이 직접 봅니다. 카톡 굿펫으로 문의하세요."
    }
  ]
};
