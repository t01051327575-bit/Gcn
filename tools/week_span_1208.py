#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GCN 12/8 지시 — 주간 타임테이블을 '한 장의 긴 카드'(rowspan)로 + 달력에서 고른 미래 날짜는 차트 예약(next.json)으로.

네 파일(index·gcnD·gcnL·gcnU)에 같은 코드를 넣는다(멱등: 이미 넣었으면 건너뛴다).
"""
import io, sys

FILES = ["index.html", "gcnD.html", "gcnL.html", "gcnU.html"]
VER = "v1208-2135"

COMMENT = (
    "<!-- GCN " + VER + " | ⏱📅 12/8 지시 — ① 주간 타임테이블에서 40·50분 예약이 '위 칸 카드 + 아래 빈 칸(~09:40)'으로 끊겨 보이던 것을 "
    "**시작~끝 구간을 통째로 덮는 한 장의 긴 카드**로: 칸(td) 자체가 카드가 되고(rowspan) 카드 내용은 위에, 끝 시각(~09:40)은 칸 맨 아래 오른쪽에 "
    "— 같은 요일에서 시간이 겹치는 예약만 옆 칸(lane)으로 나눠 나란히 세우고, 같은 시각에 시작한 예약은 종전처럼 한 칸에 세로로 쌓는다 "
    "② 달력(#date)에서 미래 날짜(예: 2026-12-21)를 직접 고르면 예약표(시트)에 그 날이 없어 '예약 없음'이던 것을 next.json(차트 예약)에서 읽어 "
    "카드로 표시 ③ ⏱ 예약 구간·배지·색·클릭 상세·구분 필터는 그대로 -->\n"
)

# ── 1) CSS ─────────────────────────────────────────────────────────────
CSS_OLD = """/* ⏱ 12/4 — 예약이 이어지는 칸: 카드와 같은 색으로 채워 그 시간이 찼음을 보인다 */
.ttspan{display:block;min-height:9px;border-left:1.5px solid;border-right:1.5px solid;border-radius:0;overflow:hidden;font:900 .56em/1.05 'Noto Sans KR';text-align:center;letter-spacing:-.2px}
.ttspan.last{border-bottom:1.5px solid;border-radius:0 0 7px 7px;padding:1px 0 0}
.ttb.contin{border-bottom-left-radius:0;border-bottom-right-radius:0}
table.tt tbody tr.spanrow td.ttslot{padding:0 3px!important}
table.tt tbody tr.spanrow td.ttslot .ttin{padding:0}
.ttspan.vet{background:#EFF6FF;border-color:#93C5FD;color:#1E3A8A}
.ttspan.lab{background:#ECFDF5;border-color:#6EE7B7;color:#065F46}
.ttspan.surg{background:#FFF7ED;border-color:#FDBA74;color:#9A3412}
.ttspan.groom{background:#FDF2F8;border-color:#F9A8D4;color:#9D174D}
.ttspan.non{background:#FEFCE8;border-color:#FDE047;color:#713F12}
.ttspan.rx{background:#F5F3FF;border-color:#C4B5FD;color:#5B21B6}
"""

CSS_NEW = """/* ⏱ 12/8 지시 — 예약 구간(시작~끝)을 통째로 덮는 '한 장의 긴 카드'.
   이어지는 칸을 따로 칠하던 띠(.ttspan)를 없애고, 시작 칸의 <td>가 rowspan으로 그 구간 전체를 차지한다
   — 칸 자체가 카드(테두리·배경)이고, 카드 내용은 위, 끝 시각(~09:40)은 칸 맨 아래 오른쪽에 붙인다. */
td.ttspancell{padding:1px 3px 3px!important;vertical-align:top;position:relative;background:#fff}
td.ttin-cell{padding:2px 3px!important;vertical-align:top}
td.ttspancell.today,td.ttin-cell.today{background:#FFFDF5}
td.ttspancell.vet{background:#EFF6FF;border:1.5px solid #93C5FD;border-radius:7px;color:#1E3A8A}
td.ttspancell.lab{background:#ECFDF5;border:1.5px solid #6EE7B7;border-radius:7px;color:#065F46}
td.ttspancell.surg{background:#FFF7ED;border:1.5px solid #FDBA74;border-radius:7px;color:#9A3412}
td.ttspancell.groom{background:#FDF2F8;border:1.5px solid #F9A8D4;border-radius:7px;color:#9D174D}
td.ttspancell.non{background:#FEFCE8;border:1.5px solid #FDE047;border-radius:7px;color:#713F12}
td.ttspancell.rx{background:#F5F3FF;border:1.5px solid #C4B5FD;border-radius:7px;color:#5B21B6}
td.ttspancell .tend{position:absolute;right:4px;bottom:2px;font:900 .62em/1.1 'Noto Sans KR';opacity:.8;letter-spacing:-.2px;pointer-events:none}
.ttb.plain{background:transparent;border:0;border-radius:0;padding:0}
.ttb.plain:hover{filter:none;text-decoration:underline}
"""

# ── 2) 시간표 본문 ─────────────────────────────────────────────────────
BODY_OLD_START = "  var wrap=el('div','ttwrap');"
BODY_OLD_END = "  out.appendChild(wrap);"

BODY_NEW = r"""  var wrap=el('div','ttwrap');
  var tb=el('table','tt');
  /* 🕒 12/4 지시 — 시간 칸 30분 → 10분 단위(08:00·08:10·08:20·08:30 · 08:40·08:50 …)
     ⏱ 12/8 지시 — 카드가 시작~끝 구간을 통째로 덮는 '한 장의 긴 카드'로 이어진다(rowspan).
       · 같은 요일에서 시간이 겹치는 예약만 옆 칸(lane)으로 나눠 나란히 세우고,
         같은 시각에 시작한 예약은 종전처럼 한 칸 안에 세로로 쌓는다(그 묶음은 가장 긴 구간만큼 칸을 차지) */
  var SLOT=SLOT_MIN;
  var minT=null, maxT=null;
  days.forEach(function(ds){
    per[ds].forEach(function(e){
      e.ds=ds; e.span=slotSpan(e); e.end=endTimeOf(e);
      var m=tmin(e.t);
      if(m!==9999 && (minT===null || m<minT)) minT=m;
      var en=tmin(e.end);
      if(e.span>1 && en!==9999 && en>m && (maxT===null || en>maxT)) maxT=en;
    });
  });
  var from=Math.min(8*60, minT===null?8*60:Math.floor(minT/SLOT)*SLOT);
  var to=Math.max(19*60, maxT===null?19*60:Math.ceil((maxT+1)/SLOT)*SLOT);
  var NROW=Math.ceil((to-from)/SLOT);
  /* 📐 한 요일 배치 — 예약마다 제 시작 칸(r0)부터 끝 칸(r1)까지 차지한다.
     · 같은 시각에 시작한 예약이 여럿이면 한 칸에 위아래로 쌓되, 그중 구간이 긴 카드(40·50분)가 있으면
       그 카드는 제 칸(lane)을 따로 받아 구간 전체를 혼자 덮는다(작은 카드에 가려 끊겨 보이지 않게).
     · 시간이 겹치는 예약은 옆 칸(lane)으로 나란히 — 각자 자기 길이만큼 길게. */
  function planDay(list){
    var evs=[];
    list.forEach(function(e){
      var t=tmin(e.t); if(t===9999) return;
      var r0=Math.floor((t-from)/SLOT);
      if(r0<0) r0=0; if(r0>=NROW) return;
      var en=tmin(e.end), r1=(e.span>1 && en!==9999 && en>t)? Math.ceil((en-from)/SLOT) : r0+1;
      if(r1<=r0) r1=r0+1; if(r1>NROW) r1=NROW;
      evs.push({e:e, r0:r0, r1:r1, lng:(r1-r0)>1});
    });
    evs.sort(function(a,b){ return a.r0-b.r0 || (b.r1-b.r0)-(a.r1-a.r0); });   /* 같은 시각이면 긴 카드부터 */
    var laneEnd=[], laneAt=[], cov={}, cells={};
    evs.forEach(function(v){
      var put=-1, i, at;
      for(i=0;i<laneEnd.length;i++){
        at=laneAt[i][v.r0];
        if(at){ if(v.lng || at.lng) continue; put=i; break; }   /* 같은 시각 칸에 합류(긴 카드끼리는 옆 칸) */
        if(laneEnd[i]<=v.r0){ put=i; break; }
      }
      if(put<0){ put=laneEnd.length; laneEnd.push(0); laneAt.push({}); }
      if(v.r1>laneEnd[put]) laneEnd[put]=v.r1;
      if(!laneAt[put][v.r0]) laneAt[put][v.r0]={lng:false};
      if(v.lng) laneAt[put][v.r0].lng=true;
      var key=put+'|'+v.r0;
      if(!cells[key]) cells[key]={lane:put, r0:v.r0, r1:v.r1, list:[]};
      cells[key].list.push(v.e);
      if(v.r1>cells[key].r1) cells[key].r1=v.r1;
    });
    Object.keys(cells).forEach(function(k){
      var c=cells[k], r;
      for(r=c.r0+1;r<c.r1;r++) cov[c.lane+'|'+r]=1;   /* rowspan이 덮는 아래 칸 — td를 만들지 않는다 */
    });
    return {cells:cells, cov:cov, lanes:Math.max(1,laneEnd.length)};
  }
  var plan={}, laneTot=0;
  days.forEach(function(ds){ plan[ds]=planDay(per[ds]); laneTot+=plan[ds].lanes; });
  /* 겹치는 예약이 있는 주는 칸(lane)이 늘어난 만큼 표 폭도 넓힌다(휴대폰은 조금 좁게) */
  var narrow=(window.innerWidth||1200)<=560;
  tb.style.minWidth=((narrow?46:52) + laneTot*(narrow?96:120))+'px';

  var thead=el('thead'), trh=el('tr');
  trh.appendChild(el('th','tcol','시간'));
  days.forEach(function(ds){
    var dd=parseISO(ds), list=per[ds], st=wCounts(list);
    var th=el('th',(ds===iso(TODAY)?'today':''));
    th.colSpan=plan[ds].lanes;   /* 이 요일이 lane으로 나뉘면 머리도 그만큼 넓게 */
    var btn=el('button','tth'); btn.type='button';
    var dv=el('div','ttd');
    dv.appendChild(document.createTextNode((dd.getMonth()+1)+'/'+dd.getDate()));
    dv.appendChild(el('span','wk','('+wk(dd)+')'));
    btn.appendChild(dv);
    var cnt,cls='ttn';
    if(st.n){ cnt=st.n+'건'; }
    else if(st.chart){ cnt='차트 '+st.chart; cls='ttn chartonly'; }
    else { cnt=isClinicDay(ds)?'0건':'휴진'; cls='ttn none'; }
    btn.appendChild(el('span',cls,cnt));
    btn.appendChild(wChips(st));
    btn.addEventListener('click',function(){openDate(ds);});
    th.appendChild(btn); trh.appendChild(th);
  });
  thead.appendChild(trh); tb.appendChild(thead);

  var tbody=el('tbody');
  for(var r=0;r<NROW;r++){
    var m=from+r*SLOT;
    var tr=el('tr','ttr'+(m%60===0?' h0':(m%30===0?' h30':'')));
    tr.appendChild(el('td','tttime',pad(Math.floor(m/60))+':'+pad(m%60)));
    days.forEach(function(ds){
      var P=plan[ds], today=(ds===iso(TODAY));
      for(var l=0;l<P.lanes;l++){
        var g=P.cells[l+'|'+r];
        if(g){
          /* 한 아이가 이 구간을 통째로 차지하면 칸 자체를 카드로(긴 카드), 같은 시각 여러 아이면 종전처럼 각자 카드 */
          var one=(g.list.length===1 && (g.r1-g.r0)>1);
          var td=el('td',(one?'ttspancell '+g.list[0].cat:'ttin-cell')+(today?' today':''));
          if(g.r1-g.r0>1) td.rowSpan=g.r1-g.r0;
          var box=el('div','ttin');
          g.list.forEach(function(e){ box.appendChild(wBlock(e,ds,false,one)); });
          td.appendChild(box);
          if(one) td.appendChild(el('span','tend','~'+endTimeOf(g.list[0])));
          tr.appendChild(td);
        } else if(!P.cov[l+'|'+r]){
          tr.appendChild(el('td','ttslot'+(today?' today':'')));
        }
      }
    });
    tbody.appendChild(tr);
  }
  tb.appendChild(tbody);
  wrap.appendChild(tb);
  out.appendChild(wrap);"""

# ── 3) wBlock — 투명 카드(칸이 카드일 때) 옵션 ────────────────────────
WBLOCK_OLD = ("function wBlock(e,ds,contin){\n"
              "  var b=el('button','ttb '+e.cat+(e.chart?' ch':'')+(contin?' contin':''));")
WBLOCK_NEW = ("function wBlock(e,ds,contin,plain){\n"
              "  var b=el('button','ttb '+e.cat+(e.chart?' ch':'')+(contin?' contin':'')+(plain?' plain':''));")

# ── 4) 주간 설명문 ────────────────────────────────────────────────────
TIP_OLD = "· ⏱ 카드는 실제 예약 구간(시작~끝)만큼 아래 칸을 차지합니다 — 카드 아래로 같은 색으로 이어지는 칸은 그 예약이 진행 중인 시간이고, 마지막 칸에 끝 시각(~09:40)을 적었습니다. 끝 시각은 원무과 차트 예약데이터의 예약 종료시간을 그대로 썼습니다"
TIP_NEW = "· ⏱ 카드는 실제 예약 구간(시작~끝)을 한 장으로 덮습니다 — 09:00~09:40 예약은 09:00 칸에서 09:40 칸까지 하나로 이어진 긴 카드로 보이고, 카드 맨 아래 오른쪽에 끝 시각(~09:40)을 적었습니다. 같은 시간에 다른 예약이 겹치면 옆 칸으로 나란히 서고, 같은 시각에 시작한 예약들은 한 칸에 위아래로 쌓입니다. 끝 시각은 원무과 차트 예약데이터의 예약 종료시간을 그대로 썼습니다"

# ── 5) 달력에서 고른 차트 예약만 있는 날 ──────────────────────────────
HELPER_ANCHOR = "/* 그 아이의 GHN 건강관리표 결과 링크(자료링크에 있으면) — 없으면 접수함 주소 */"
HELPER_NEW = r"""/* 📅 예약표(시트)에 그 날이 아직 없고 차트 예약(next.json)에만 있는 날짜 — 카드로 그릴 가짜 행 목록
   (달력 #date에서 2026-12-21처럼 앞으로의 날짜를 직접 고르면 예약표엔 없어 '예약 없음'이 되던 것을 채운다) */
function chartRowsFor(ds){
  var g=chartByDate()[ds];
  if(!g) return [];
  var have={}, seen={}, out=[];
  (S.data||[]).forEach(function(r){ if(String(r['날짜']).slice(0,10)===ds) have[nzName(r['아이'])+'|'+nzOwner(r['보호자'])]=1; });
  (S.xdata||[]).forEach(function(r){ if(String(r['날짜']).slice(0,10)===ds) have[nzName(r['아이'])+'|'+nzOwner(r['보호자'])]=1; });
  (g.list||[]).forEach(function(x){
    if(/^\s*[xX]\s*\(/.test(String(x.memo||''))) return;            /* 차트에서 취소·날짜이동된 건 */
    if(/^\s*\[업체\]/.test(String(x.doctor||''))) return;             /* 업체 주문·검침 등 환자 예약이 아닌 건 */
    if(/^(진료실|미용실|검사실|대기실|처방)$/.test(String(x.name||''))) return;
    var k=nzName(x.name)+'|'+nzOwner(x.owner);
    if(have[k]||seen[k]) return;
    seen[k]=1;
    out.push(nextPseudo(x.name,x.owner,[ds,x.time,x.memo,x.kind,x.doctor,'']));
  });
  return out;
}
"""

RENDER_OLD = """    var rows=rowsFor([ds]);
    if(EMG_TOP.length) rows=rows.filter(function(r){return EMG_TOP.indexOf(r)<0;});   /* 🚨 위 응급 칸에 이미 그린 카드는 건너뛴다 */
    if(!rows.length && S.day!=='today' && S.day!=='tomorrow') return;"""
RENDER_NEW = """    var rows=rowsFor([ds]);
    if(EMG_TOP.length) rows=rows.filter(function(r){return EMG_TOP.indexOf(r)<0;});   /* 🚨 위 응급 칸에 이미 그린 카드는 건너뛴다 */
    /* 📅 달력에서 고른 날이 예약표(시트)에 아직 없으면 차트 예약(next.json)으로 카드를 세운다
       (구분 필터·보기 제한은 다른 날짜와 똑같이 적용 — 카드 수는 '지금 보기'에 나온다) */
    var crows=(!rows.length && S.day==='all')? chartRowsFor(ds) : [];
    var cshow=crows.slice();
    if(crows.length){
      /* 다른 날짜와 같은 구분 필터를 적용한다 — 원본(index)은 보기별 기본값(effFilter: 원장님 뷰=확정),
         근무자 판(gcnD·L·U)은 칩으로 고른 구분만 */
      var cef=(typeof effFilter==='function')? effFilter() : ((S.f==='확정'||S.f==='비대기'||S.f==='처방')? S.f : null);
      if(cef==='확정'||cef==='비대기'||cef==='처방') cshow=cshow.filter(function(r){return r['구분']===cef;});
      else if(S.view==='doc') cshow=cshow.filter(function(r){return r['구분']!=='처방';});
      if(S.f==='A+ 자료') cshow=cshow.filter(hasAP);
      if(S.f==='A 혹') cshow=cshow.filter(hasHok);
      if(S.f==='💳 선결제') cshow=cshow.filter(hasPrepay);
    }
    if(!rows.length && !crows.length && S.day!=='today' && S.day!=='tomorrow') return;"""

DAYALL_OLD = "    var dayAll=S.data.filter(function(r){return r['날짜']===ds;});"
DAYALL_NEW = "    var dayAll=rows.length? S.data.filter(function(r){return r['날짜']===ds;}):crows;"

FILTERBAR_OLD = "    out.appendChild(filterBar(dayAll, rows.length+(EMG_TOP.length && ds===dates[0] ? EMG_TOP.length : 0)));"
FILTERBAR_NEW = "    out.appendChild(filterBar(dayAll, rows.length+cshow.length+(EMG_TOP.length && ds===dates[0] ? EMG_TOP.length : 0)));"

CHARTNOTE_OLD = "    if(S.day!=='week' && S.day!=='next'){ var cn=chartNote(ds); if(cn) out.appendChild(cn); }"
CHARTNOTE_NEW = "    if(S.day!=='week' && S.day!=='next' && !crows.length){ var cn=chartNote(ds); if(cn) out.appendChild(cn); }   /* 차트 예약을 이미 카드로 세운 날은 안내문을 겹치지 않게 뺀다 */"

NOROWS_OLD = """    if(!rows.length){
      if(EMG_TOP.length && ds===dates[0]) return;   /* 🚨 오늘 카드는 모두 위 응급 칸에 그렸다 — '예약 없음' 문구를 띄우지 않는다 */
      out.appendChild(el('div','loading','이 날짜에 해당하는 예약이 없습니다.'));
      return;
    }"""
NOROWS_NEW = """    if(!rows.length){
      if(crows.length){
        /* 📅 예약표 업로드 전(앞으로의 날짜) — 차트 예약 카드로 보여 준다 */
        any=true;
        out.appendChild(el('div','dnote','📌 이 날은 원무과 예약표(시트)에 아직 올라오지 않았고, 차트 예약(next.json)에만 '+crows.length+'건 있습니다 — 아래 카드는 차트 예약 기준입니다'+(cshow.length!==crows.length?' (지금 보기 '+cshow.length+'건)':'')+'.'));
        cshow.forEach(function(r){ out.appendChild(cardEl(r)); });
        return;
      }
      if(EMG_TOP.length && ds===dates[0]) return;   /* 🚨 오늘 카드는 모두 위 응급 칸에 그렸다 — '예약 없음' 문구를 띄우지 않는다 */
      out.appendChild(el('div','loading','이 날짜에 해당하는 예약이 없습니다.'));
      return;
    }"""


def patch(fn):
    s = io.open(fn, encoding="utf-8").read()
    orig = s
    done = []

    if "td.ttspancell{" in s:
        done.append("css(이미)")
    else:
        assert s.count(CSS_OLD) == 1, (fn, "CSS 원문 못 찾음", s.count(CSS_OLD))
        s = s.replace(CSS_OLD, CSS_NEW)
        done.append("css")

    if "function planDay(list)" in s:
        done.append("body(이미)")
    else:
        i = s.index(BODY_OLD_START)
        j = s.index(BODY_OLD_END, i) + len(BODY_OLD_END)
        s = s[:i] + BODY_NEW + s[j:]
        done.append("body")

    if "function wBlock(e,ds,contin,plain)" in s:
        done.append("wblock(이미)")
    else:
        assert s.count(WBLOCK_OLD) == 1, (fn, "wBlock 원문 못 찾음")
        s = s.replace(WBLOCK_OLD, WBLOCK_NEW)
        done.append("wblock")

    if TIP_NEW in s:
        done.append("tip(이미)")
    else:
        assert s.count(TIP_OLD) == 1, (fn, "도움말 원문 못 찾음")
        s = s.replace(TIP_OLD, TIP_NEW)
        done.append("tip")

    if "function chartRowsFor(ds)" in s:
        done.append("chartRows(이미)")
    else:
        assert s.count(HELPER_ANCHOR) == 1, (fn, "도우미 위치 못 찾음")
        s = s.replace(HELPER_ANCHOR, HELPER_NEW + HELPER_ANCHOR)
        done.append("chartRows")

    for old, new, tag in ((RENDER_OLD, RENDER_NEW, "render"),
                          (DAYALL_OLD, DAYALL_NEW, "dayAll"),
                          (FILTERBAR_OLD, FILTERBAR_NEW, "filterBar"),
                          (CHARTNOTE_OLD, CHARTNOTE_NEW, "chartNote"),
                          (NOROWS_OLD, NOROWS_NEW, "noRows")):
        if new in s:
            done.append(tag + "(이미)")
            continue
        assert s.count(old) == 1, (fn, tag, "원문 못 찾음", s.count(old))
        s = s.replace(old, new)
        done.append(tag)

    if COMMENT in s:
        done.append("comment(이미)")
    else:
        k = s.index("<!DOCTYPE html>") if "<!DOCTYPE html>" in s else 0
        s = s[:k] + COMMENT + s[k:]
        done.append("comment")

    if s != orig:
        io.open(fn, "w", encoding="utf-8").write(s)
    print(fn, "->", ", ".join(done))


if __name__ == "__main__":
    for f in FILES:
        patch(f)
