/* =========================================================
   GCN · 🍚 식이상담 배지 (2026-12-30)
   GFN 식이·영양 면담을 한 아이는 GCN 카드 이름 옆에
   「🍚 식이상담 12/30」이 붙는다 → 누르면 diet.html?q=아이 (원장님·근무자 확인용)
   자료: Gcn/diet.json (+ 공유 서버가 연결되면 그 기록도)
   ========================================================= */
(function () {
  var MAP = null;
  function norm(s) {
    s = String(s == null ? '' : s).normalize('NFKC').replace(/\([^)]*\)/g, '');
    return s.replace(/[\s\/\\·.,\-_\[\]{}:;’'"~!?|@#$%^&*+=<>()]/g, '').toLowerCase();
  }
  function md(d) { var m = String(d || '').match(/\d{4}-(\d{2})-(\d{2})/); return m ? (+m[1]) + '/' + (+m[2]) : ''; }
  function add(list) {
    MAP = MAP || {};
    (list || []).forEach(function (r) {
      var k = norm(r.p) + '|' + norm(r.g);
      if (!MAP[k] || String(r.d) > String(MAP[k].d)) MAP[k] = r;
    });
  }
  function mark(root) {
    if (!MAP) return;
    [].forEach.call((root || document).querySelectorAll('.chead'), function (h) {
      if (h.querySelector('.dietb')) return;
      var nm = h.querySelector('.nm'), ow = h.querySelector('.own');
      if (!nm) return;
      var k = norm(nm.textContent) + '|' + norm(ow ? ow.textContent : '');
      var r = MAP[k];
      if (!r) return;
      var a = document.createElement('a');
      a.className = 'aflag dietb'; a.href = 'diet.html?q=' + encodeURIComponent(r.p);
      a.target = '_blank'; a.rel = 'noopener';
      a.textContent = '🍚 식이 ' + md(r.d);
      a.title = '🍚 식이상담 ' + md(r.d) + ' — 보조제·밥·간식 식단이 있는 아이 / 누르면 면담 내용과 근거를 봅니다';
      a.style.cssText = 'background:#fff3e6;color:#a8530b;border:1px solid #f3b27a;text-decoration:none;font-size:12px;white-space:nowrap';
      nm.parentNode.insertBefore(a, (ow && ow.nextSibling) || null);
    });
  }
  fetch('diet.json?v=' + Date.now(), { cache: 'no-store' }).then(function (r) { return r.json(); }).then(function (x) {
    add(x.list); mark();
  }).catch(function () {});
  var t = null;
  new MutationObserver(function () { clearTimeout(t); t = setTimeout(function () { mark(); }, 250); })
    .observe(document.documentElement, { childList: true, subtree: true });
})();
