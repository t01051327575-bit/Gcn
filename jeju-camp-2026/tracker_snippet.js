/*!
 * 굿모닝펫 무료 집계 표준 스니펫 — tracker_snippet.js (2026-12-24)
 * 굿모닝펫동물병원 유희진 진심경영멘토가 만든 자료입니다.
 *
 * ■ 붙이는 법 (HTML 의 </body> 직전에 1줄)
 *   <script src=".../tracker_snippet.js" data-endpoint="https://script.google.com/macros/s/XXXX/exec"><\/script>
 *   (이 파일을 HTML 안에 직접 붙여넣을 때는 위 주석의 <\/script> 처럼 닫는 태그를 이스케이프한 채로 두세요)
 *
 * ■ 자동으로 보내는 것
 *   1) page_view  — 페이지가 열릴 때 1회
 *   2) click      — 화면의 버튼·링크 클릭 ([data-track] 이 있으면 그 라벨, 없으면 #id·aria-label·제목·글자)
 *   3) quiz_complete — 퀴즈 완료·점수.
 *        A) 페이지 스크립트에서 직접: GPTrack.quizComplete(맞힌수, 전체문항수, '라벨')   → value = 백분율(0~100)
 *        B) 또는 이벤트: document.dispatchEvent(new CustomEvent('gmp:quiz-complete', {detail:{score:8,total:10,label:'hint-quiz'}}))
 *        C) 또는 태그에 data-quiz-finish="#finishCard" 를 주면 그 결과 화면이 나타날 때 자동으로 점수 읽기
 *           (제목의 'N문항', '.fin-score' 의 '한 번에 맞힘 N개' 를 읽음. 새 페이지의 퀴즈 결과 카드에 맞게 selector만 바꾸세요)
 *
 * ■ 선택 옵션 (스크립트 태그 속성)
 *   data-page="짧은페이지이름"  — 페이지 이름을 직접 지정 (기본: 주소 경로)
 *   data-auto-click="0"         — 버튼 자동 클릭 집계 끄기
 *   data-quiz-finish="#finishCard" — 퀴즈 결과 카드 selector (자동 퀴즈 완료 집계)
 *   주소 끝에 ?gptrack=1 을 붙이면 콘솔에 보내는 내용을 찍습니다 (디버그).
 *
 * ■ 약속
 *   · 보내는 값은 ts · page · event · label · value 5개뿐 (익명 카운트만). 쿠키·실명·연락처·IP 저장 없음.
 *   · 무슨 일이 있어도 조용히 실패합니다. 페이지 동작에는 영향이 없습니다.
 */
(function () {
  'use strict';
  try {
    var W = window, D = document;
    if (W.GPTrack) return;
    var s = D.currentScript;
    if (!s) {
      var list = D.querySelectorAll('script[data-endpoint]');
      s = list.length ? list[list.length - 1] : null;
    }
    if (!s || !s.getAttribute) return;

    var endpoint = String(s.getAttribute('data-endpoint') || '').trim();
    if (!/^https:\/\/script\.google(usercontent)?\.com\//.test(endpoint)) return;

    var page = (s.getAttribute('data-page') || (location.pathname.replace(/^\/+|\/+$/g, '') || 'home')).slice(0, 120);
    var autoClick = s.getAttribute('data-auto-click') !== '0';
    var quizSel = s.getAttribute('data-quiz-finish') || '';
    var debug = /[?&]gptrack=1(&|$)/.test(location.search);
    var sent = {};

    function send(event, label, value) {
      try {
        var payload = {
          ts: new Date().toISOString(),
          page: page,
          event: String(event || 'event').slice(0, 40),
          label: (label === null || label === undefined) ? '' : String(label).slice(0, 120),
          value: (typeof value === 'number' && isFinite(value)) ? Math.round(value * 100) / 100 : ''
        };
        var body = JSON.stringify(payload);
        var ok = false;
        try {
          if (navigator.sendBeacon) {
            // text/plain Blob → CORS 사전요청(preflight) 없이 조용히 전송
            ok = navigator.sendBeacon(endpoint, new Blob([body], { type: 'text/plain;charset=utf-8' }));
          }
        } catch (e1) { ok = false; }
        if (!ok && W.fetch) {
          try {
            fetch(endpoint, {
              method: 'POST', mode: 'no-cors', keepalive: true,
              headers: { 'Content-Type': 'text/plain;charset=utf-8' }, body: body
            }).catch(function () {});
          } catch (e2) {}
        }
        if (debug) { try { console.log('[GPTrack]', payload); } catch (e3) {} }
      } catch (e) {}
    }

    function textOf(el, max) {
      var t = '';
      try {
        t = (el.getAttribute && (el.getAttribute('aria-label') || el.getAttribute('title'))) || el.textContent || '';
      } catch (e) {}
      t = String(t).replace(/\s+/g, ' ').trim();
      if (t.length > max) t = t.slice(0, max);
      return t;
    }

    // ── 1) 방문 1회
    send('page_view');

    // ── 2) 클릭: [data-track] 우선, 없으면 버튼·링크 자동 라벨
    var CLICKABLE = 'button, a[href], [role="button"], input[type="button"], input[type="submit"], summary';
    function onClick(ev) {
      try {
        var t = ev.target;
        var cur = (t && t.nodeType === 1) ? t : (t && t.parentElement);
        if (!cur || !cur.closest) return;
        var el = cur.closest('[data-track]');
        if (el) {
          var lab = el.getAttribute('data-track');
          if (lab) {
            var v = parseFloat(el.getAttribute('data-track-value'));
            send(el.getAttribute('data-track-event') || 'click', lab, isFinite(v) ? v : undefined);
            return;
          }
        }
        if (!autoClick) return;
        var hit = cur.closest(CLICKABLE);
        if (!hit) return;
        var lbl = hit.id ? ('#' + hit.id) : (textOf(hit, 32) || hit.tagName.toLowerCase());
        if (hit.tagName === 'A' && !hit.id) {
          var h = hit.getAttribute('href') || '';
          if (/^https?:/i.test(h) && !textOf(hit, 32)) lbl = 'link:' + h.replace(/^https?:\/\/(www\.)?/i, '').split('/')[0];
        }
        send('click', lbl);
      } catch (e) {}
    }
    D.addEventListener('click', onClick, true);

    // ── 3) 퀴즈 완료·점수
    function quizComplete(score, total, label) {
      try {
        var sc = Number(score), tt = Number(total);
        if (!isFinite(sc)) return;
        var val = (isFinite(tt) && tt > 0) ? Math.round((sc / tt) * 1000) / 10 : sc;
        var lab = label || ((isFinite(tt) && tt > 0) ? (sc + '/' + tt) : String(sc));
        send('quiz_complete', lab, val);
      } catch (e) {}
    }

    D.addEventListener('gmp:quiz-complete', function (ev) {
      try {
        var d = (ev && ev.detail) || {};
        quizComplete(d.score, d.total, d.label);
      } catch (e) {}
    }, false);

    // 선택: 결과 카드가 화면에 나타나면 제목의 'N문항' · '.fin-score' 의 '한 번에 맞힘 N개' 를 읽어 1회 기록
    if (quizSel && W.MutationObserver) {
      var timer = null;
      var check = function () {
        timer = null;
        try {
          var card = D.querySelector(quizSel);
          if (!card) return;
          var head = card.querySelector('h2');
          var headTxt = head ? String(head.textContent || '').replace(/\s+/g, ' ').trim() : '';
          var scoreTxt = '';
          var sc = card.querySelector('.fin-score');
          scoreTxt = sc ? String(sc.textContent || '') : '';
          var mt = headTxt.match(/(\d+)\s*문항/);
          var first = scoreTxt.match(/한\s*번에\s*맞힘\s*(\d+)/);
          var total = mt ? parseInt(mt[1], 10) : NaN;
          var score = first ? parseInt(first[1], 10) : NaN;
          if (!isFinite(score)) return;
          var name = headTxt.replace(/\s*\d+\s*문항.*$/, '').replace(/^[\s\p{Emoji_Presentation}\p{Extended_Pictographic}]+/u, '').trim();
          var sig = headTxt + '|' + first[0];
          if (sent[sig]) return;
          sent[sig] = 1;
          quizComplete(score, total, (name ? name + ' ' : '') + '한 번에 ' + score + (isFinite(total) ? '/' + total : ''));
        } catch (e) {}
      };
      var mo = new W.MutationObserver(function () {
        if (timer) return;
        timer = setTimeout(check, 250);
      });
      try { mo.observe(D.documentElement, { childList: true, subtree: true }); } catch (e) {}
    }

    W.GPTrack = {
      page: page,
      track: function (event, label, value) { send(event, label, value); },
      quizComplete: quizComplete,
      send: send
    };
  } catch (e) {}
})();
