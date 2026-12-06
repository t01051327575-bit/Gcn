#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GCN 3버전 분리 패치 생성기 (2026-12-07)

  index.html   → ① 원본(원장·부원장 전용) : 상단 3종 전환 바 + 접근 게이트
  gcnD.html    → ② 원무과(데스크)        : 게이트(원무과/원장) + 원무과 뷰 고정 + 근무자 수정
  gcnL.html    → ② 진료검사과            : 게이트(진료과/원장) + 진료·검사과 뷰 고정 + 근무자 수정 + GNIMS 바로가기
  gcnU.html    → ③ 업데이트 통합본        : 원본 + gcnU/today.json·gcnU/next.json(근무자 수정 병합본)

원본 화면(레이아웃·동작·데이터 표시)은 건드리지 않는다:
  - <body> 맨 앞에 전환 바 + 게이트 마크업을 넣고
  - 마지막 `load();` 한 줄만 게이트 통과 뒤 실행되게 바꾼다.
  - 직원 판만 S.view 기본값과 '보기' 단추를 자기 부서로 좁힌다.

사용:
  python3 tools/gcn3_patch.py --mode owner --src index.html --dst index.html
  python3 tools/gcn3_patch.py --mode desk  --src index.html --dst gcnD.html
  python3 tools/gcn3_patch.py --mode lab   --src index.html --dst gcnL.html
  python3 tools/gcn3_patch.py --mode u     --src index.html --dst gcnU.html

이미 패치된 파일에 다시 돌리면 이전 패치를 걷어내고 새로 넣는다(멱등).
"""
import argparse, hashlib, json, re, sys

SALT = "gcn3|v1|"

def h(s: str) -> str:
    return hashlib.sha256((SALT + s).encode("utf-8")).hexdigest()

# ── 계정 (배포 HTML·이 파일 모두 해시값만 갖는다. 평문 비밀번호는 저장소에 두지 않는다) ──
#   새 계정·비밀번호는:  python3 tools/gcn3_patch.py --hash <아이디> <비밀번호> <역할> <표시이름>
#   결과 줄을 아래 목록에 붙이고 다시 패치한다.
ACCOUNTS = {
    "owner": [
        {"id": "4a80fa222600085836fe725b2141fd67ae77519b05ed00f6efa72124b3651693", "pw": "dd52ae7cad9eb01f18fde59d47c5bb262b6d427735c15218f750f2eec4b39e7a", "role": "owner", "label": "장봉환 원장님"},
        {"id": "eeb2d43a25cbb1a3c5f611245f8af3a474a4170a95544dabb1f889bf076d05e9", "pw": "e261288d70bee09214b592148d4cae58e22dcb4ea2620ac61dd0f007a7a080c4", "role": "owner", "label": "유희진 부원장님"},
    ],
    "desk": [
        {"id": "3a20582ef24863db44e1d23a96523b56aea356de940833b98ce75467a4f5916e", "pw": "b53808df2bb6207ffe32c59d4ebf81a78be089786724ef2b6ddca33c65a08d03", "role": "desk", "label": "원무과"},
        {"id": "4a80fa222600085836fe725b2141fd67ae77519b05ed00f6efa72124b3651693", "pw": "dd52ae7cad9eb01f18fde59d47c5bb262b6d427735c15218f750f2eec4b39e7a", "role": "owner", "label": "장봉환 원장님"},
        {"id": "eeb2d43a25cbb1a3c5f611245f8af3a474a4170a95544dabb1f889bf076d05e9", "pw": "e261288d70bee09214b592148d4cae58e22dcb4ea2620ac61dd0f007a7a080c4", "role": "owner", "label": "유희진 부원장님"},
    ],
    "lab": [
        {"id": "b388b4a8fde7219f4d53813993d5d22176f3d8444dad445d63359c6c74508401", "pw": "5909d31a9dab1d6342c7aac7763fc2b4813a1a4cc069c0e6b6c5facc2cf5fb60", "role": "lab", "label": "진료검사과"},
        {"id": "4a80fa222600085836fe725b2141fd67ae77519b05ed00f6efa72124b3651693", "pw": "dd52ae7cad9eb01f18fde59d47c5bb262b6d427735c15218f750f2eec4b39e7a", "role": "owner", "label": "장봉환 원장님"},
        {"id": "eeb2d43a25cbb1a3c5f611245f8af3a474a4170a95544dabb1f889bf076d05e9", "pw": "e261288d70bee09214b592148d4cae58e22dcb4ea2620ac61dd0f007a7a080c4", "role": "owner", "label": "유희진 부원장님"},
    ],
}

PAGES = {
    "owner": {"role": "owner", "page": "index", "title": "① 내가 만든 GCN (원본)",
              "sub": "원장님·부원장님 전용 원본 화면입니다.",
              "need": ["owner"]},
    "u":     {"role": "owner", "page": "gcnU", "title": "③ 업데이트 통합본 (gcnU)",
              "sub": "원본 + 근무자 수정이 반영된 통합본입니다. 원장님·부원장님 전용.",
              "need": ["owner"]},
    "desk":  {"role": "desk", "page": "gcnD", "title": "② 근무자 GCN · gcnD 데스크",
              "sub": "원무과(데스크) 화면입니다. 원장님·부원장님 화면과 다른 부서 화면은 열 수 없습니다.",
              "need": ["desk", "owner"]},
    "lab":   {"role": "lab", "page": "gcnL", "title": "② 근무자 GCN · gcnL 검사/진료과",
              "sub": "진료검사과 화면입니다. 원장님·부원장님 화면과 다른 부서 화면은 열 수 없습니다.",
              "need": ["lab", "owner"]},
}

GNIMS_URL = "https://t01051327575-bit.github.io/petmate-guide/gnims_lab.html"

# ──────────────────────────────────────────────────────────── CSS
CSS = r"""
/* ===== GCN 3버전 전환 바 · 접근 게이트 · 근무자 수정 (gcn3) ===== */
#gcn3bar{display:flex;align-items:center;gap:6px;flex-wrap:wrap;padding:5px 10px;
  background:linear-gradient(90deg,#0b1220,#1e293b);color:#e5e7eb;
  font:800 .82em/1.25 'Noto Sans KR',-apple-system,'Malgun Gothic',sans-serif;
  border-bottom:1px solid #0b1220}
#gcn3bar a,#gcn3bar .g3grp{display:inline-flex;align-items:center;gap:4px;white-space:nowrap}
#gcn3bar a{color:#e5e7eb;text-decoration:none;border:1px solid rgba(255,255,255,.25);
  border-radius:999px;padding:4px 10px;line-height:1.3}
#gcn3bar a small{font-weight:600;opacity:.7;font-size:.95em}
#gcn3bar a:hover{border-color:#38bdf8}
#gcn3bar a.on{background:#22c55e;border-color:#22c55e;color:#052313}
#gcn3bar a.on small{opacity:.85}
#gcn3bar .g3grp{border:1px dashed rgba(255,255,255,.3);border-radius:999px;padding:3px 8px;gap:5px;font-weight:800}
#gcn3bar .g3dot{opacity:.45}
#gcn3bar .g3badge{margin-left:auto;background:#7f1d1d;border:1px solid #ef4444;color:#fee2e2;
  border-radius:999px;padding:4px 10px;font-size:.95em;white-space:nowrap}
#gcn3bar .g3note{opacity:.72;font-weight:700}
#gcn3bar .g3who{background:#0e7490;border:1px solid #22d3ee;color:#ecfeff;border-radius:999px;padding:3px 9px}
@media(max-width:760px){
  #gcn3bar{font-size:.74em;gap:4px;padding:5px 6px}
  #gcn3bar a{padding:4px 8px}
  #gcn3bar .g3badge{margin-left:0;width:100%;text-align:center;font-size:.95em}
  #gcn3bar .g3note{width:100%;text-align:center}
}
body.gcn3-locked{overflow:hidden}
#gcn3gate{position:fixed;inset:0;z-index:99999;display:flex;align-items:center;justify-content:center;
  padding:16px;background:radial-gradient(1200px 600px at 50% 0%,#1e293b,#0b1220 70%);
  font-family:'Noto Sans KR',-apple-system,'Malgun Gothic',sans-serif}
#gcn3gate .g3card{width:min(420px,100%);background:#fff;border-radius:18px;padding:20px 20px 16px;
  box-shadow:0 24px 60px rgba(0,0,0,.45);color:#0f172a}
#gcn3gate .g3head{display:flex;gap:10px;align-items:center;margin-bottom:6px}
#gcn3gate .g3lock{font-size:1.6em;line-height:1}
#gcn3gate h2{margin:0;font-size:1.06em;letter-spacing:-.3px}
#gcn3gate .g3sub{margin:2px 0 0;font-size:.82em;color:#64748b;font-weight:700;line-height:1.4}
#gcn3gate .g3warn{background:#fef2f2;border:1px solid #fecaca;color:#991b1b;border-radius:10px;
  padding:7px 9px;font-size:.8em;font-weight:900;margin:10px 0 12px;text-align:center}
#gcn3gate label{display:block;font-size:.78em;font-weight:900;color:#334155;margin:9px 0 4px}
#gcn3gate input[type=text],#gcn3gate input[type=password]{width:100%;box-sizing:border-box;padding:11px 12px;
  border:1.8px solid #cbd5e1;border-radius:11px;font:700 1em 'Noto Sans KR';background:#fff}
#gcn3gate input:focus{outline:none;border-color:#16a34a;box-shadow:0 0 0 3px rgba(22,163,74,.15)}
#gcn3gate .g3keep{display:flex;align-items:center;gap:7px;font-size:.78em;color:#475569;margin:11px 0 0;font-weight:700}
#gcn3gate .g3keep input{width:auto;margin:0}
#gcn3gate button{margin-top:13px;width:100%;border:0;border-radius:12px;padding:12px;
  background:#16a34a;color:#fff;font:900 1.02em 'Noto Sans KR';cursor:pointer}
#gcn3gate button:active{transform:translateY(1px)}
#gcn3gate .g3err{min-height:18px;color:#b91c1c;font-size:.8em;font-weight:900;margin-top:8px;text-align:center}
#gcn3gate .g3log{margin-top:8px;border-top:1px dashed #e2e8f0;padding-top:8px;font-size:.72em;color:#64748b;line-height:1.45}
#gcn3gate .g3log b{color:#334155}
#gcn3ustrip{margin:0 0 10px;border:2px solid #0ea5e9;background:#f0f9ff;border-radius:12px;
  padding:9px 12px;font-size:.9em;font-weight:800;color:#075985;line-height:1.45}
#gcn3ustrip .g3urow{display:flex;gap:6px;flex-wrap:wrap;margin-top:5px}
#gcn3ustrip .g3uchip{background:#fff;border:1px solid #7dd3fc;border-radius:999px;padding:2px 9px;font-size:.92em;color:#0369a1}
.g3modalmask{position:fixed;inset:0;z-index:99998;background:rgba(2,6,23,.55);display:flex;
  align-items:flex-start;justify-content:center;padding:16px;overflow:auto}
.g3modal{width:min(760px,100%);background:#fff;border-radius:14px;padding:14px;
  font-family:'Noto Sans KR',sans-serif;box-shadow:0 20px 50px rgba(0,0,0,.35)}
.g3modal h3{margin:0 0 4px;font-size:1.02em}
.g3modal .g3mhint{font-size:.78em;color:#64748b;font-weight:700;line-height:1.45;margin-bottom:10px}
.g3row{border:1px solid #e2e8f0;border-radius:10px;padding:9px 10px;margin-bottom:8px}
.g3row .g3rt{font-weight:900;font-size:.9em;margin-bottom:5px}
.g3row .g3rt span{font-weight:700;color:#64748b;font-size:.92em}
.g3row label{display:block;font-size:.74em;font-weight:900;color:#475569;margin:6px 0 3px}
.g3row textarea{width:100%;box-sizing:border-box;min-height:44px;border:1.5px solid #cbd5e1;border-radius:8px;
  padding:7px 8px;font:600 .86em/1.45 'Noto Sans KR';resize:vertical}
.g3row textarea:focus{outline:none;border-color:#16a34a}
.g3row .g3chg{font-size:.72em;color:#b45309;font-weight:800;margin-top:3px}
.g3mfoot{display:flex;gap:6px;flex-wrap:wrap;justify-content:flex-end;margin-top:6px;padding:8px 0;
  position:sticky;bottom:0;background:linear-gradient(180deg,rgba(255,255,255,.85),#fff 35%)}
.g3mfoot .btn{font-family:'Noto Sans KR'}
"""

# ──────────────────────────────────────────────────────────── 게이트 JS
GATE_JS = r"""
<script id="gcn3gate-js">
(function(){
"use strict";
var CFG = window.GCN3CFG || {};
/* sha256 (순수 JS — crypto.subtle 없는 카톡 인앱브라우저에서도 동작) */
function sha256(ascii){
  function rr(v,a){return (v>>>a)|(v<<(32-a));}
  var mp=Math.pow,maxw=mp(2,32),res='',words=[],bl=ascii.length*8;
  var hash=[],k=[],pc=0,comp={},cand;
  for(cand=2;pc<64;cand++){
    if(!comp[cand]){
      for(var d=0;d<313;d+=cand){comp[d]=cand;}
      hash[pc]=(mp(cand,.5)*maxw)|0; k[pc++]=(mp(cand,1/3)*maxw)|0;
    }
  }
  ascii+='\x80';
  while(ascii.length%64-56) ascii+='\x00';
  for(var i=0;i<ascii.length;i++){
    var j=ascii.charCodeAt(i);
    if(j>>8){return '';}
    words[i>>2]|=j<<((3-i)%4)*8;
  }
  words[words.length]=(bl/maxw)|0; words[words.length]=bl;
  for(var j2=0;j2<words.length;){
    var w=words.slice(j2,j2+=16),old=hash.slice(0,8);
    for(var i2=0;i2<64;i2++){
      var w15=w[i2-15],w2=w[i2-2],a=hash[0],e=hash[4];
      var t1=hash[7]+(rr(e,6)^rr(e,11)^rr(e,25))+((e&hash[5])^((~e)&hash[6]))+k[i2]
        +(w[i2]=(i2<16)?w[i2]:(w[i2-16]+(rr(w15,7)^rr(w15,18)^(w15>>>3))+w[i2-7]+(rr(w2,17)^rr(w2,19)^(w2>>>10)))|0);
      var t2=(rr(a,2)^rr(a,13)^rr(a,22))+((a&hash[1])^(a&hash[2])^(hash[1]&hash[2]));
      hash=[(t1+t2)|0].concat(hash); hash[4]=(hash[4]+t1)|0;
    }
    for(var i3=0;i3<8;i3++){hash[i3]=(hash[i3]+old[i3])|0;}
  }
  for(var i4=0;i4<8;i4++){
    for(var j3=3;j3+1;j3--){var b=(hash[i4]>>(j3*8))&255;res+=((b<16)?'0':'')+b.toString(16);}
  }
  return res;
}
function H(s){return sha256('gcn3|v1|'+s);}
var TOK_S='gcn3_tok_s',TOK_L='gcn3_tok_l',LOGK='gcn3_log_v1',FAILK='gcn3_fail_v1';
function jget(k,st){try{return JSON.parse((st?window[st]:localStorage).getItem(k)||'null');}catch(e){return null;}}
function jset(k,v,st){try{(st?window[st]:localStorage).setItem(k,JSON.stringify(v));}catch(e){}}
function token(){
  var t=jget(TOK_S,'sessionStorage');
  if(t&&t.exp>Date.now()) return t;
  t=jget(TOK_L);
  if(t&&t.exp>Date.now()) return t;
  return null;
}
function allowed(t){ return !!t && (CFG.need||[]).indexOf(t.role)>=0; }
function addLog(t){
  var a=jget(LOGK)||[]; if(!Array.isArray(a)) a=[];
  a.unshift({at:new Date().toISOString(),id:t.id,role:t.role,label:t.label,page:CFG.page,ua:(navigator.userAgent||'').slice(0,90)});
  jset(LOGK,a.slice(0,40));
}
function fmtDate(iso){
  try{var d=new Date(iso);return d.getFullYear()+'-'+('0'+(d.getMonth()+1)).slice(-2)+'-'+('0'+d.getDate()).slice(-2)+' '+('0'+d.getHours()).slice(-2)+':'+('0'+d.getMinutes()).slice(-2);}
  catch(e){return iso||'';}
}
function renderLog(){
  var el=document.getElementById('g3log'); if(!el) return;
  var a=(jget(LOGK)||[]).slice(0,3);
  if(!a.length){ el.innerHTML='<b>열람 기록</b> — 이 기기에서 처음 여는 화면입니다. 여는 시각·계정·화면이 이 기기에 기록됩니다.'; return; }
  el.innerHTML='<b>최근 열람 기록(이 기기)</b><br>'+a.map(function(x){
    return '· '+fmtDate(x.at)+' · '+(x.label||x.role)+' · '+(x.page||'');
  }).join('<br>');
}
function unlock(t){
  window.GCN3_TOKEN=t;
  window.GCN3_OK=true;
  document.body.classList.remove('gcn3-locked');
  var g=document.getElementById('gcn3gate'); if(g&&g.parentNode) g.parentNode.removeChild(g);
  var who=document.getElementById('gcn3who');
  if(who&&t){ who.textContent='🔓 '+(t.label||t.role); who.style.display=''; }
  if(typeof window.GCN3_RESUME==='function'){ var f=window.GCN3_RESUME; window.GCN3_RESUME=null; try{f();}catch(e){} }
  var eb=document.getElementById('g3editOpen'); if(eb){ eb.disabled=false; }
}
function failCount(){
  var f=jget(FAILK)||{n:0,at:0};
  if(Date.now()-f.at>30*60*1000){ f={n:0,at:0}; }
  return f;
}
function showGate(){
  document.body.classList.add('gcn3-locked');
  var box=document.getElementById('gcn3gate'); if(!box) return;
  var f=failCount();
  var idEl=document.getElementById('g3id'), pwEl=document.getElementById('g3pw');
  var errEl=document.getElementById('g3err'), btn=document.getElementById('g3go');
  renderLog();
  if(f.n>=5 && Date.now()-f.at<30*1000){
    var left=Math.ceil((30*1000-(Date.now()-f.at))/1000);
    btn.disabled=true; errEl.textContent='잠시 뒤 다시 시도해 주세요 ('+left+'초)';
    setTimeout(function(){ btn.disabled=false; errEl.textContent=''; },left*1000);
  }
  setTimeout(function(){ try{ if(idEl) idEl.focus(); }catch(e){} },120);
  function submit(ev){
    if(ev) ev.preventDefault();
    var id=(idEl.value||'').trim().toLowerCase(), pw=(pwEl.value||'');
    if(!id||!pw){ errEl.textContent='아이디와 비밀번호를 모두 넣어 주세요.'; return; }
    errEl.textContent='';
    var hit=null,roleHit=null;
    (CFG.accts||[]).forEach(function(a){
      if(a.id===H(id) && a.pw===H(pw)){ if((CFG.need||[]).indexOf(a.role)>=0) hit=a; else roleHit=a; }
    });
    if(!hit){
      var f2=failCount(); f2.n++; f2.at=Date.now(); jset(FAILK,f2);
      errEl.textContent= roleHit
        ? '이 계정으로는 이 화면을 열 수 없습니다. ('+(roleHit.label||'')+' 계정은 자기 부서 화면만 열립니다.)'
        : '아이디 또는 비밀번호가 맞지 않습니다.';
      pwEl.value=''; pwEl.focus();
      return;
    }
    jset(FAILK,{n:0,at:0});
    var keep=document.getElementById('g3keep');
    var dur=(keep&&keep.checked)?30:0;
    var tok={id:id,role:hit.role,label:hit.label,page:CFG.page,
             exp:Date.now()+(dur?dur*24*3600*1000:12*3600*1000),keep:!!dur};
    try{ sessionStorage.setItem(TOK_S,JSON.stringify(tok)); }catch(e){}
    if(dur){ jset(TOK_L,tok); } else { try{localStorage.removeItem(TOK_L);}catch(e){} }
    addLog(tok);
    unlock(tok);
  }
  var form=document.getElementById('g3form');
  if(form && !form.__g3){ form.__g3=1; form.addEventListener('submit',submit); }
  window.GCN3_RELOCK=function(){ try{localStorage.removeItem(TOK_L);}catch(e){} try{sessionStorage.removeItem(TOK_S);}catch(e){} location.reload(); };
  var out=document.getElementById('g3out');
  if(out && !out.__g3){ out.__g3=1; out.addEventListener('click',function(){ window.GCN3_RELOCK(); }); }
}
window.GCN3={H:H,sha256:sha256,token:token,unlock:unlock,relock:function(){window.GCN3_RELOCK&&window.GCN3_RELOCK();},
  log:function(){return jget(LOGK)||[];}};
var t=token();
if(allowed(t)){ unlock(t); } else { showGate(); }
})();
</script>
"""

# ──────────────────────────────────────────────────────────── 근무자 수정 JS (직원 판 전용)
EDITOR_JS = r"""
<script id="gcn3edit-js">
(function(){
"use strict";
var CFG=window.GCN3CFG||{};
if(!CFG.editFields) return;
var KEY='gcn3_edits_v1';
function load(){ try{ var a=JSON.parse(localStorage.getItem(KEY)||'[]'); return Array.isArray(a)?a:[]; }catch(e){ return []; } }
function save(a){ try{ localStorage.setItem(KEY,JSON.stringify(a)); }catch(e){} }
function keyOf(e){ return [e.date,e.time||'',e.pet,e.owner,e.field].join('|'); }
function idxOf(a,e){ for(var i=0;i<a.length;i++){ if(keyOf(a[i])===keyOf(e)) return i; } return -1; }
function count(){ return load().length; }
function badge(){ var n=document.getElementById('g3editN'); if(n) n.textContent=count()?'수정 '+count()+'건':''; }
function isoToday(){ var d=new Date(); var p=function(n){return ('0'+n).slice(-2);}; return d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate()); }
function curDate(){ var S=window.S||{}; return S.date || isoToday(); }
function rows(){
  var S=window.S||{}; var data=S.data||[]; var d=curDate();
  var out=[], seen={};
  data.forEach(function(r){
    if(!r['아이']) return;
    if(String(r['날짜']||'').slice(0,10)!==d) return;
    var k=[String(r['날짜']||'').slice(0,10),String(r['시각']||''),r['아이']||'',r['보호자']||''].join('|');
    if(seen[k]) return; seen[k]=1;
    out.push(r);
  });
  return out;
}
function toast(msg){
  var t=document.getElementById('g3toast');
  if(!t){ t=document.createElement('div'); t.id='g3toast'; t.style.cssText='position:fixed;left:50%;bottom:24px;transform:translateX(-50%);z-index:100001;background:#0f172a;color:#fff;padding:11px 16px;border-radius:12px;font:800 .9em \'Noto Sans KR\',sans-serif;box-shadow:0 10px 30px rgba(0,0,0,.35);max-width:92vw;text-align:center'; document.body.appendChild(t); }
  t.textContent=msg; t.style.display='block';
  clearTimeout(t.__t); t.__t=setTimeout(function(){ t.style.display='none'; },3200);
}
function openEditor(){
  var a=load();
  var mask=document.createElement('div'); mask.className='g3modalmask';
  var m=document.createElement('div'); m.className='g3modal';
  var h='<h3>✏️ 근무자 수정 — '+(CFG.deptName||'')+'</h3>'+
    '<div class="g3mhint">오늘 목록에서 고칠 내용을 적고 [저장]을 누르세요. 적은 내용은 이 기기에 남고, [수정 내역 보내기]로 파일을 만들어 희진 님께 카톡으로 보내면 통합본(gcnU)에 반영됩니다. 원본은 그대로 두고 수정본만 다음 통합본에 얹습니다.</div>';
  var list=rows();
  h+='<div class="g3mhint">'+curDate()+' · '+list.length+'건</div>';
  if(!list.length){ h+='<div class="g3mhint">이 날짜에 불러온 목록이 없습니다. [오늘]이나 날짜를 먼저 골라 주세요.</div>'; }
  list.forEach(function(r,i){
    var date=String(r['날짜']||'').slice(0,10), time=String(r['시각']||''), pet=r['아이']||'', owner=r['보호자']||'';
    h+='<div class="g3row" data-i="'+i+'"><div class="g3rt">'+(time?time+' ':'')+pet+' <span>· '+owner+' · '+date+'</span></div>';
    (CFG.editFields||[]).forEach(function(f,fi){
      var cur=String(r[f]||'');
      var k=[date,time,pet,owner,f].join('|');
      var hit=null; a.forEach(function(e){ if(keyOf(e)===k) hit=e; });
      var val=hit?hit.value:cur;
      h+='<label>'+f+'</label><textarea data-f="'+fi+'" data-field="'+f+'">'+String(val).replace(/&/g,'&amp;').replace(/</g,'&lt;')+'</textarea>';
      if(hit) h+='<div class="g3chg">✏️ '+(hit.by||'근무자')+' 수정 · '+String(hit.at||'').slice(0,16).replace('T',' ')+'</div>';
    });
    h+='</div>';
  });
  h+='<div class="g3mfoot"><button class="btn b-gray" data-act="close">닫기</button>'+
     '<button class="btn b-amber" data-act="save">저장</button></div>';
  m.innerHTML=h; mask.appendChild(m); document.body.appendChild(mask);
  // 긴 내용은 줄 수에 맞춰 높인다(글이 겹쳐 보이지 않게)
  m.querySelectorAll('textarea').forEach(function(ta){
    var n=String(ta.value||'').split('\n').length + Math.floor(String(ta.value||'').length/48);
    ta.rows=Math.max(2, Math.min(9, n));
  });
  mask.addEventListener('click',function(ev){ if(ev.target===mask) mask.remove(); });
  m.querySelector('[data-act="close"]').addEventListener('click',function(){ mask.remove(); });
  m.querySelector('[data-act="save"]').addEventListener('click',function(){
    var arr=load(), n=0, now=new Date().toISOString();
    var by=(CFG.deptName||'근무자');
    var tk=(window.GCN3_TOKEN||{}).label; if(tk && tk!==by) by=by+' '+tk;
    m.querySelectorAll('.g3row').forEach(function(rowEl){
      var r=list[+rowEl.getAttribute('data-i')]; if(!r) return;
      var date=String(r['날짜']||'').slice(0,10), time=String(r['시각']||''), pet=r['아이']||'', owner=r['보호자']||'';
      rowEl.querySelectorAll('textarea').forEach(function(ta){
        var f=ta.getAttribute('data-field'), val=ta.value;
        if(val===String(r[f]||'')){ /* 원래 값으로 되돌리면 수정 취소 */
          var k=[date,time,pet,owner,f].join('|'), ix=-1;
          arr.forEach(function(e,j){ if(keyOf(e)===k) ix=j; });
          if(ix>=0){ arr.splice(ix,1); n++; }
          return;
        }
        var e={date:date,time:time,pet:pet,owner:owner,field:f,value:val,by:by,at:now};
        var ix2=idxOf(arr,e);
        if(ix2>=0) arr[ix2]=e; else arr.push(e);
        n++;
      });
    });
    save(arr); badge(); mask.remove();
    toast('저장했습니다. ('+arr.length+'건 대기) · [수정 내역 보내기]로 파일을 만들어 희진 님께 보내 주세요.');
  });
}
function exportJson(){
  var a=load();
  if(!a.length){ toast('보낼 수정 내역이 없습니다.'); return; }
  var now=new Date();
  var p=function(n){ return ('0'+n).slice(-2); };
  var stamp=now.getFullYear()+p(now.getMonth()+1)+p(now.getDate())+'_'+p(now.getHours())+p(now.getMinutes());
  var obj={dept:(CFG.dept||'desk'),deptName:(CFG.deptName||''),exportedAt:now.toISOString(),edits:a};
  var txt=JSON.stringify(obj,null,1);
  try{
    var blob=new Blob([txt],{type:'application/json'});
    var url=URL.createObjectURL(blob);
    var aEl=document.createElement('a');
    aEl.href=url; aEl.download='gcn_edits_'+(CFG.dept||'desk')+'_'+stamp+'.json';
    document.body.appendChild(aEl); aEl.click(); aEl.remove();
    setTimeout(function(){ URL.revokeObjectURL(url); },4000);
  }catch(e){}
  var box=document.createElement('div'); box.className='g3modalmask';
  var m=document.createElement('div'); m.className='g3modal';
  m.innerHTML='<h3>📤 수정 내역 '+a.length+'건</h3><div class="g3mhint">파일이 내려받아졌습니다(<b>gcn_edits_'+(CFG.dept||'desk')+'_'+stamp+'.json</b>). 이 파일을 희진 님께 카톡으로 보내 주세요. 아래 내용을 복사해 보내도 됩니다.</div>'+
    '<textarea style="width:100%;box-sizing:border-box;min-height:180px;font:600 .8em/1.4 monospace">'+txt.replace(/</g,'&lt;')+'</textarea>'+
    '<div class="g3mfoot"><button class="btn b-gray" data-act="close">닫기</button></div>';
  box.appendChild(m); document.body.appendChild(box);
  box.addEventListener('click',function(ev){ if(ev.target===box) box.remove(); });
  m.querySelector('[data-act="close"]').addEventListener('click',function(){ box.remove(); });
}
window.GCN3EDIT={open:openEditor,exportJson:exportJson,list:load,count:count};
function wire(){
  var b=document.getElementById('g3editOpen'); if(b&&!b.__g3){ b.__g3=1; b.addEventListener('click',openEditor); }
  var s=document.getElementById('g3editSend'); if(s&&!s.__g3){ s.__g3=1; s.addEventListener('click',exportJson); }
  badge();
}
if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',wire); else wire();
setTimeout(wire,1500);
})();
</script>
"""

# ──────────────────────────────────────────────────────────── 마크업
def bar_html(mode):
    badge = '<span class="g3badge">🔒 개인정보 포함 · 외부 유출 금지 (열람 기록 관리)</span>'
    who = '<span class="g3who" id="gcn3who" style="display:none"></span>'
    if mode == "owner":
        return (
 '<div id="gcn3bar" data-gcn3="owner">'
 '<a class="on" href="index.html">① 내가 만든 GCN <small>원본 · 원장/부원장 전용</small></a>'
 '<span class="g3grp">② 근무자 GCN '
 '<a href="gcnD.html">gcnD 데스크</a><span class="g3dot">·</span><a href="gcnL.html">gcnL 검사/진료과</a></span>'
 '<a href="gcnU.html">③ 업데이트 통합본 <small>gcnU</small></a>'
 + who + badge + '</div>'
        )
    if mode == "u":
        return (
 '<div id="gcn3bar" data-gcn3="u">'
 '<a href="index.html">① 내가 만든 GCN <small>원본 · 원장/부원장 전용</small></a>'
 '<span class="g3grp">② 근무자 GCN '
 '<a href="gcnD.html">gcnD 데스크</a><span class="g3dot">·</span><a href="gcnL.html">gcnL 검사/진료과</a></span>'
 '<a class="on" href="gcnU.html">③ 업데이트 통합본 <small>gcnU</small></a>'
 + who + badge + '</div>'
        )
    # 직원 판 — 다른 화면(원본·gcnU·다른 부서)으로 가는 링크를 두지 않는다
    me = ('<span class="g3grp">② 근무자 GCN · <b>gcnD 데스크</b></span>'
          '<a class="on" href="gcnD.html">내 화면 (원무과)</a>'
          '<span class="g3note">원본·통합본·다른 부서 화면은 열 수 없습니다</span>') if mode == "desk" else \
         ('<span class="g3grp">② 근무자 GCN · <b>gcnL 검사/진료과</b></span>'
          '<a class="on" href="gcnL.html">내 화면 (진료검사과)</a>'
          '<span class="g3note">원본·통합본·다른 부서 화면은 열 수 없습니다</span>')
    return '<div id="gcn3bar" data-gcn3="%s">%s%s%s</div>' % (mode, me, who, badge)

def gate_html(mode):
    p = PAGES[mode]
    return (
 '<div id="gcn3gate" role="dialog" aria-modal="true">'
 '<form class="g3card" id="g3form" autocomplete="off">'
 '<div class="g3head"><span class="g3lock">🔒</span><div>'
 '<h2 id="g3title">%(title)s</h2><p class="g3sub">%(sub)s</p></div></div>'
 '<div class="g3warn">개인정보 포함 · 외부 유출 금지 (열람 기록 관리)</div>'
 '<label for="g3id">아이디</label>'
 '<input id="g3id" type="text" inputmode="latin" autocapitalize="none" autocorrect="off" spellcheck="false" placeholder="아이디">'
 '<label for="g3pw">비밀번호</label>'
 '<input id="g3pw" type="password" placeholder="비밀번호">'
 '<label class="g3keep"><input type="checkbox" id="g3keep" checked> 이 기기에서 30일 동안 기억하기</label>'
 '<button type="submit" id="g3go">열기</button>'
 '<div class="g3err" id="g3err"></div>'
 '<div class="g3log" id="g3log"></div>'
 '<div style="margin-top:8px;text-align:center"><a href="#" id="g3out" style="font-size:.72em;color:#94a3b8;font-weight:800;text-decoration:none">이 기기 기억 지우기 · 다시 로그인</a></div>'
 '</form></div>'
    ) % p

def edit_row_html(mode):
    dept = "원무과" if mode == "desk" else "진료검사과"
    return (
 '<div class="row" id="gcn3editrow">\n'
 '      <span class="lbl">✏️ 근무자 수정</span>\n'
 '      <button class="btn b-amber" id="g3editOpen" type="button">수정할 내용 적기</button>\n'
 '      <button class="btn b-gray" id="g3editSend" type="button">수정 내역 보내기 <span id="g3editN"></span></button>\n'
 '      <span class="ctlnote">%s에서 고친 내용은 이 기기에 남고, [수정 내역 보내기]로 파일을 만들어 희진 님께 보내면 다음 통합본(gcnU)에 반영됩니다.</span>\n'
 '    </div>\n    ' % dept
)

def cfg_json(mode):
    p = dict(PAGES[mode])
    p["accts"] = [{"id": a["id"], "pw": a["pw"], "role": a["role"], "label": a["label"]}
                  for a in ACCOUNTS["owner" if mode == "u" else mode]]
    p["dept"] = mode if mode in ("desk", "lab") else ""
    p["deptName"] = {"desk": "원무과", "lab": "진료검사과"}.get(mode, "")
    p["editFields"] = (["원무과준비", "원무과확인", "진료내용", "보호자요청", "준비①"] if mode == "desk" else
                       (["진료내용", "검사·진료", "안내②", "미용③"] if mode == "lab" else []))
    return json.dumps(p, ensure_ascii=False)

BLOCK_START = "<!-- gcn3:begin -->"
BLOCK_END = "<!-- gcn3:end -->"

def strip_prev(html):
    html = re.sub(r"<!-- gcn3:begin -->.*?<!-- gcn3:end -->\n?", "", html, flags=re.S)
    html = re.sub(r'<script id="gcn3gate-js">.*?</script>\n?', "", html, flags=re.S)
    html = re.sub(r'<script id="gcn3edit-js">.*?</script>\n?', "", html, flags=re.S)
    # 되돌리기: 게이트 호출 → 원래 load();
    html = html.replace("if(window.GCN3_OK===true){ load(); } else { window.GCN3_RESUME=load; }", "load();")
    return html

def patch(html, mode):
    html = strip_prev(html)
    body_at = html.index("<body>") + len("<body>")
    block = [BLOCK_START,
             '<style id="gcn3-style">' + CSS + '</style>',
             bar_html(mode),
             gate_html(mode),
             '<script id="gcn3cfg">window.GCN3CFG=' + cfg_json(mode) + ';</script>',
             GATE_JS.strip()]
    if mode in ("desk", "lab"):
        block.append(EDITOR_JS.strip())
    if mode == "u":
        block.append(
            '<script id="gcn3u-strip-js">(function(){function go(){'
            'fetch("gcnU/manifest.json?t="+Date.now(),{cache:"no-store"}).then(function(r){return r.ok?r.json():null;})'
            '.then(function(m){var el=document.getElementById("g3uinfo");if(!el)return;'
            'if(!m){el.textContent="아직 동기화 전입니다.";return;}'
            'var s="근무자 수정 "+((m.applied||[]).length)+"건 반영 · 마지막 동기화 "+(m.synced_at_text||m.synced_at||"-");'
            'el.textContent=s;var box=document.getElementById("g3uchips");if(!box)return;'
            '(m.applied||[]).slice(0,8).forEach(function(x){var c=document.createElement("span");c.className="g3uchip";'
            'c.textContent=(x.pet||"")+" · "+x.field;box.appendChild(c);});'
            'if((m.skipped||[]).length){var c2=document.createElement("span");c2.className="g3uchip";'
            'c2.style.borderColor="#fca5a5";c2.textContent="적용 안 됨 "+m.skipped.length+"건(원본에 행 없음)";box.appendChild(c2);}'
            '}).catch(function(){});}'
            'if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",go);else go();})();</script>')
        # 근무자 수정 누적분을 화면 위에 얹는다 — 오늘 카드·예약표 줄 어디에 있든 같은 값으로 덮어쓴다
        block.append(
            '<script id="gcn3u-overlay-js">(function(){'
            'var P="/gcnU/patches.json";'
            'function norm(s){return String(s||"").replace(/\\s+/g,"");}'
            'function match(r,e){ if(String(r["날짜"]||"").slice(0,10)!==e.date) return false;'
            ' if(String(r["아이"]||"")!==e.pet) return false;'
            ' if(e.time && r["시각"] && String(r["시각"])!==e.time) return false;'
            ' var ro=norm(r["보호자"]), eo=norm(e.owner);'
            ' if(eo && ro && ro.indexOf(eo)<0 && eo.indexOf(ro)<0) return false; return true; }'
            'function apply(d){ var eds=(d&&d.edits)||[]; if(!eds.length) return 0; var S=window.S||{}; var n=0;'
            ' var all=(S.data||[]).concat(S.inq||[]).concat(S.xdata||[]);'
            ' eds.forEach(function(e){ all.forEach(function(r){ if(match(r,e)){ r[e.field]=e.value; r._gcnU=1; n++; } }); });'
            ' if(n){ try{ if(typeof window.render==="function") window.render(); }catch(err){} } return n; }'
            'function pull(){ fetch(P+"?t="+Date.now(),{cache:"no-store"}).then(function(r){return r.ok?r.json():null;})'
            ' .then(function(d){ if(!d||!d.edits||!d.edits.length) return;'
            '   var tries=0, iv=setInterval(function(){ tries++;'
            '     if(window.S && (window.S.data&&window.S.data.length)){ clearInterval(iv); apply(d); }'
            '     else if(tries>40){ clearInterval(iv); } }, 500);'
            ' }).catch(function(){}); }'
            'function start(){ var iv=setInterval(function(){ if(window.GCN3_OK===true){ clearInterval(iv); pull(); } }, 400);'
            '  setTimeout(function(){ clearInterval(iv); }, 10*60*1000); }'
            'if(document.readyState==="loading") document.addEventListener("DOMContentLoaded",start); else start();'
            '})();</script>')
    block.append(BLOCK_END)
    html = html[:body_at] + "\n" + "\n".join(block) + "\n" + html[body_at:]

    # ① 원본 데이터 대신 병합본을 읽는다
    if mode == "u":
        html = re.sub(r"fetch\('(today|next)\.json", r"fetch('gcnU/\1.json", html)

    # ② 게이트를 통과한 뒤에만 데이터를 불러온다 (미인증 = 화면에 아무 데이터도 없음)
    need = "\nload();\n\n/* ==== 3종 카톡(GTN)"
    if need in html:
        html = html.replace(need, "\nif(window.GCN3_OK===true){ load(); } else { window.GCN3_RESUME=load; }\n\n/* ==== 3종 카톡(GTN)", 1)
    else:
        sys.exit("!! load(); 앵커를 찾지 못했습니다 — 원본 구조가 바뀌었는지 확인하세요")

    if mode in ("desk", "lab"):
        # ③ 자기 부서 뷰로 고정
        html = html.replace("view:'doc'", "view:'%s'" % ("desk" if mode == "desk" else "lab"), 1)
        # ④ 다른 부서·전체 보기 단추 제거 (자기 부서 단추만 남긴다)
        for v in ("all", "desk", "rx", "lab", "doc"):
            if v == ("desk" if mode == "desk" else "lab"):
                continue
            html = re.sub(r'\s*<button class="btn b-(?:gray|amber|green)" data-view="%s">[^<]*</button>' % v, "", html)
        # ⑤ 근무자 수정 줄
        anchor = '    <div class="row">\n      <span class="lbl">⚙️ 병원 설정</span>'
        if anchor in html:
            html = html.replace(anchor, edit_row_html(mode) + anchor, 1)
        else:
            sys.exit("!! 병원 설정 줄 앵커를 찾지 못했습니다")
        # ⑥ 제목·버전 표기
        t = {"desk": "[원무과 · gcnD] GCN · Goodmorningpet CareNet",
             "lab": "[진료검사과 · gcnL] GCN · Goodmorningpet CareNet"}[mode]
        html = re.sub(r"<title>[^<]*</title>", "<title>" + t + "</title>", html, count=1)
        if mode == "lab":
            # ⑦ 진료검사과 — GNIMS(마약류 기록·보고) 바로가기
            gn = ('      <a class="lnk gdn" id="lnkGnims" href="%s" target="_blank" rel="noopener" '
                  'title="GNIMS · 마약류 기록·보고 진료검사과 사본 (여러 로트·25칸)">🧪 GNIMS 마약류 <span class="tag">진료과</span></a>\n') % GNIMS_URL
            anchor2 = '<a class="lnk ghn" id="lnkGhn"'
            if anchor2 in html:
                html = html.replace(anchor2, gn + '      ' + anchor2, 1)
    if mode == "u":
        # ⑧ 통합본 안내 띠 (원본 마크업은 그대로 두고 .wrap 첫 자식으로만 넣는다)
        html = html.replace('<div class="wrap">\n  <div class="hero">',
            '<div class="wrap">\n  <div id="gcn3ustrip">🔄 <b>업데이트 통합본 (gcnU)</b> — 원본 + 근무자 수정 반영 · '
            '<span id="g3uinfo">불러오는 중…</span><div class="g3urow" id="g3uchips"></div></div>\n  <div class="hero">', 1)
        html = re.sub(r"<title>[^<]*</title>", "<title>[통합본 · gcnU] GCN · Goodmorningpet CareNet</title>", html, count=1)
    return html

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["owner", "desk", "lab", "u"])
    ap.add_argument("--src")
    ap.add_argument("--dst")
    ap.add_argument("--hash", nargs=4, metavar=("ID", "PW", "ROLE", "LABEL"),
                    help="계정 해시 계산: --hash wonjang sunrise-7412 owner '장봉환 원장님'")
    a = ap.parse_args()
    if a.hash:
        i, p, r, l = a.hash
        print('{"id": "%s", "pw": "%s", "role": "%s", "label": "%s"},' % (h(i), h(p), r, l))
        return
    if not (a.mode and a.src and a.dst):
        sys.exit("사용: --mode owner|desk|lab|u --src X --dst Y   (또는 --hash ID PW ROLE LABEL)")
    html = open(a.src, encoding="utf-8").read()
    out = patch(html, a.mode)
    open(a.dst, "w", encoding="utf-8").write(out)
    print("patched %s → %s (%s, %d bytes)" % (a.src, a.dst, a.mode, len(out.encode())))

if __name__ == "__main__":
    main()
