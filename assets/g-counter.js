/*! g-counter.js — 타병원 배포 페이지 사용량 카운터 (2026-12-08, 유희진 부원장님 요청)
 *
 *  기록하는 것: 페이지코드 · 이벤트(open / generate / copy) — 그 뿐입니다.
 *  환자 이름·보호자 연락처·입력한 진료 메모·IP·기기정보는 만들지도, 보내지도 않습니다.
 *  전송이 실패해도 페이지 기능에는 아무 영향이 없습니다(전부 try/catch, 화면에 표시 없음).
 *
 *  붙이는 법: 각 HTML 끝(</body> 앞)에
 *    <script src="assets/g-counter.js?v=20261208c" data-page="ocheon"></script>
 */
(function () {
  'use strict';

  var me = document.currentScript || (function () {
    var all = document.getElementsByTagName('script');
    return all[all.length - 1];
  })();
  var PAGE = String((me && me.getAttribute('data-page')) || 'unknown').replace(/[^0-9A-Za-z_\-]/g, '').slice(0, 20) || 'unknown';
  var ENDPOINT = 'https://script.google.com/macros/s/AKfycbwVNtk90J-EPbiPrAKkj-B1SQPJ8IQvm6C7IUkk4TV579iFrcoc4fly6NUKgvGXYm2R/exec';
  var SESSION_KEY = 'gcnt_' + PAGE;
  /* 점검용: 주소 끝에 ?gcnt=test 를 붙이면 비고 칸에 test 로 남아 요약 숫자에서 빠진다. */
  var TAG = (/[?&]gcnt=test(&|$|\b)/.test(String(location.search || '')) ? 'test' : '');
  var lastAt = {};             /* 이벤트별 마지막 전송 시각 — 중복 방지 */

  function store(key) {
    try { return window.sessionStorage.getItem(key); } catch (e) { return '__na__'; }
  }
  function keep(key) {
    try { window.sessionStorage.setItem(key, '1'); } catch (e) {}
  }

  function send(ev) {
    if (!ENDPOINT) return;
    var url = ENDPOINT +
      '?p=' + encodeURIComponent(PAGE) +
      '&e=' + encodeURIComponent(ev) +
      '&t=' + encodeURIComponent(TAG || Date.now().toString(36));
    try {
      if (navigator.sendBeacon && navigator.sendBeacon(url)) return;
    } catch (e) {}
    try {
      fetch(url, { mode: 'no-cors', keepalive: true, cache: 'no-store' })['catch'](function () {});
      return;
    } catch (e) {}
    try { (new Image()).src = url; } catch (e) {}
  }

  /* 같은 이벤트가 짧은 사이에 여러 번 잡히면 하나로 센다(예: 복사 버튼 1번 = writeText 1번 + execCommand 1번). */
  function hit(ev, gapMs) {
    var now = Date.now();
    if (lastAt[ev] && now - lastAt[ev] < (gapMs || 1500)) return;
    lastAt[ev] = now;
    send(ev);
  }

  /* ── 1. 열림: 한 방문(세션)에 한 번 ─────────────────────────── */
  try {
    if (store(SESSION_KEY) !== '1') {
      keep(SESSION_KEY);
      send('open');
    }
  } catch (e) {}

  /* ── 2. 복사: 브라우저의 복사가 실제로 성공했을 때만 ───────── */
  try {
    var clip = navigator.clipboard;
    if (clip && typeof clip.writeText === 'function' && !clip.__gcnt) {
      var original = clip.writeText;
      clip.writeText = function (text) {
        var p = original.apply(clip, arguments);
        if (p && typeof p.then === 'function') {
          p.then(function (r) { hit('copy', 1200); return r; }, function (err) { throw err; });
          return p;
        }
        hit('copy', 1200);
        return p;
      };
      clip.__gcnt = 1;
    }
  } catch (e) {}
  try {
    if (!document.__gcnt) {
      var origExec = document.execCommand;
      document.execCommand = function (cmd) {
        var ok = origExec.apply(document, arguments);
        try { if (ok && String(cmd).toLowerCase() === 'copy') hit('copy', 1200); } catch (e) {}
        return ok;
      };
      document.__gcnt = 1;
    }
  } catch (e) {}

  /* ── 3. 생성: 만들기 버튼을 눌렀고 결과가 실제로 나왔을 때 ──── */
  /*   표를 읽어 문구가 새로 만들어지는 버튼(샘플·붙여넣기 읽기)도 '생성'으로 센다. */
  var GEN_BTNS = '#makeBtn,#reportBtn,#regenBtn,#wkRegenBtn,#sampleBtn,#pasteBtn,#stmtPasteBtn,#ledgerPasteBtn,#wkSaveBtn';
  document.addEventListener('click', function (e) {
    var el = e.target;
    if (!el || !el.closest) return;
    var btn = el.closest(GEN_BTNS);
    if (!btn) return;
    if (btn.id === 'makeBtn') {
      /* 문구 만들기: 코멘트가 없으면 결과가 열리지 않으므로, 열렸을 때만 센다 */
      setTimeout(function () {
        try {
          var r = document.getElementById('result');
          if (r && !r.hasAttribute('hidden') && (r.textContent || '').trim().length > 40) hit('generate', 3000);
        } catch (err) {}
      }, 250);
    } else {
      hit('generate', 3000);
    }
  }, true);

  /* ── 4. 생성(자동): 결과 칸이 비어 있다가 채워졌을 때 ────────── */
  var OUTS = ['#result', '#reportText', '#msgText', '#wkMsg'];
  var seen = {};
  var startAt = Date.now();
  var primed = false;
  function readOut(el) {
    if (!el) return '';
    if (el.tagName === 'TEXTAREA' || el.tagName === 'INPUT') return String(el.value || '');
    if (el.hasAttribute('hidden')) return '';
    return String(el.textContent || '');
  }
  setInterval(function () {
    try {
      for (var i = 0; i < OUTS.length; i++) {
        var el = document.querySelector(OUTS[i]);
        if (!el) continue;
        var len = readOut(el).trim().length;
        var before = seen[OUTS[i]] || 0;
        seen[OUTS[i]] = len;
        /* 첫 측정값과 페이지를 연 직후에 이미 채워져 있던 문구는 '생성'이 아니다(페이지가 스스로 만든 기본 문구). */
        if (!primed) continue;
        if (Date.now() - startAt < 8000) continue;
        if (before < 30 && len > 40) hit('generate', 3000);
      }
      primed = true;
    } catch (e) {}
  }, 1500);

  window.gCount = hit;   /* 관리용: 콘솔에서 gCount('open') 처럼 직접 시험할 수 있다 */
})();
