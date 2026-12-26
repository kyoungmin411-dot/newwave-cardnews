#!/usr/bin/env python3
"""state/used.json -> 체크리스트 페이지(index.html)

사용: python3 templates/checklist/build_checklist.py <출력 index.html 경로>
- posted 항목은 미리 체크, pending 항목은 비어 있음. 체크 저장 이름(날짜-형식)은 바꾸지 말 것(경민이 한 체크가 유지된다).
- 만든 파일은 기존 아티팩트(slug 84b1f8b4-476c-4b0f-a215-59ca6bb23779)에 publish_files 로 다시 올린다.
"""
import json, html, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
d = json.load(open(os.path.join(ROOT, "state", "used.json"), encoding="utf-8"))
CAT = {"benefit": "혜택", "practical": "실전정보", "caution": "주의"}
TG = {"hq": "가맹본부", "owner": "가맹점주", "founder": "예비창업자"}
FM = {"cardnews": "카드뉴스", "reels": "릴스"}
rows = []
for st in ("posted", "pending"):
    for x in d[st]:
        rows.append(dict(date=x["date"], fmt=x.get("format") or "cardnews", cat=x.get("category", "practical"),
                         tgt=x.get("target", "owner"), title=x["topic"], done=(st == "posted")))
rows.sort(key=lambda r: (r["date"], 0 if r["fmt"] == "cardnews" else 1))
bydate = {}
for r in rows:
    bydate.setdefault(r["date"], []).append(r)
out = []
for dt, items in bydate.items():
    m, dd = dt[5:].split("-")
    out.append('<section class="day"><h2>%d월 %d일</h2>' % (int(m), int(dd)))
    seen = {}
    for r in items:
        i = "%s-%s" % (r["date"], r["fmt"])
        seen[i] = seen.get(i, 0) + 1
        if seen[i] > 1:  # 같은 날 같은 형식이 여러 편이면 두 번째부터 -2, -3 (첫 번째 이름은 그대로)
            i += "-%d" % seen[i]
        out.append('<label class="item" for="c%s"><input type="checkbox" id="c%s" data-id="%s" data-done="%d"><span class="box"></span><span class="body"><span class="tags"><b class="f %s">%s</b><i>%s</i><i>%s</i></span><span class="title">%s</span></span></label>'
                   % (i, i, i, 1 if r["done"] else 0, r["fmt"], FM[r["fmt"]], CAT.get(r["cat"], r["cat"]), TG.get(r["tgt"], r["tgt"]), html.escape(r["title"])))
    out.append("</section>")
first, last = rows[0]["date"][5:].replace("-", "/"), rows[-1]["date"][5:].replace("-", "/")
page = """<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>@getthebagworld 제작 작업물 체크리스트</title>
<meta name="claude:search" content="인스타그램 계정용으로 매일 만든 카드뉴스와 릴스 작업물을 날짜순으로 나열한 체크리스트입니다. 항목을 눌러 체크하면 완료 수가 위에 표시되고, 미체크만 모아 볼 수 있습니다. 밝은 배경에 큰 글씨의 할 일 목록 모양입니다.">
<style>
*{box-sizing:border-box}
body{margin:0;background:#f4f6fb;color:#1a1f2b;font-family:'Noto Sans KR','Noto Sans CJK KR',system-ui,sans-serif;line-height:1.5}
header{position:sticky;top:0;background:#243c83;color:#fff;padding:18px 20px 14px;z-index:5}
h1{margin:0;font-size:20px}
.sub{font-size:14px;color:#d5dcf2;margin-top:2px}
.bar{height:10px;background:rgba(255,255,255,.25);border-radius:5px;margin:12px 0 6px;overflow:hidden}
.bar div{height:10px;background:#ffc93c;width:0;transition:width .25s}
.cnt{font-size:15px;font-weight:700}
.tabs{display:flex;gap:8px;margin-top:10px}
.tabs button{flex:1;padding:10px 0;border:0;border-radius:10px;background:rgba(255,255,255,.15);color:#fff;font:inherit;font-size:15px;font-weight:700}
.tabs button.on{background:#ffc93c;color:#1a1f2b}
main{max-width:720px;margin:0 auto;padding:12px 14px 60px}
.day h2{font-size:17px;margin:22px 4px 8px;color:#243c83}
.item{display:flex;gap:14px;align-items:flex-start;background:#fff;border-radius:14px;padding:14px;margin-bottom:8px;border:2px solid transparent;cursor:pointer}
.item input{position:absolute;opacity:0;pointer-events:none}
.box{flex:none;width:30px;height:30px;border-radius:8px;border:3px solid #9aa6c8;background:#fff;margin-top:2px;position:relative}
input:checked+.box{background:#243c83;border-color:#243c83}
input:checked+.box::after{content:"";position:absolute;left:8px;top:2px;width:8px;height:15px;border:solid #ffc93c;border-width:0 4px 4px 0;transform:rotate(45deg)}
input:focus-visible+.box{outline:3px solid #ffc93c}
input:checked~.body .title{color:#7b84a0;text-decoration:line-through}
.tags{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:4px}
.tags b,.tags i{font-style:normal;font-size:13px;font-weight:700;padding:2px 9px;border-radius:999px;background:#e8ecf7;color:#3b4766}
.tags b.cardnews{background:#243c83;color:#fff}
.tags b.reels{background:#ffc93c;color:#1a1f2b}
.title{font-size:16px;font-weight:500;display:block;word-break:keep-all}
.hide{display:none}
.empty{text-align:center;color:#7b84a0;padding:40px 0}
.note{font-size:13px;color:#5d6785;margin:14px 4px}
</style></head><body>
<header><h1>제작 작업물 체크리스트</h1><div class="sub">@getthebagworld · __FIRST__ ~ __LAST__ · 카드뉴스와 릴스</div>
<div class="bar"><div id="bar"></div></div><div class="cnt" id="cnt"></div>
<div class="tabs"><button class="on" data-f="all">전체</button><button data-f="todo">체크 안 한 것</button><button data-f="done">체크한 것</button></div></header>
<main>__ITEMS__<div class="empty hide" id="empty">해당하는 작업물이 없어요</div>
<p class="note">게시를 확인한 작업물은 미리 체크해 뒀어요. 체크 상태는 이 기기의 브라우저에만 저장돼요. 12/06·12/08 카드는 예약작업 전에 만든 것일 수 있어요.</p></main>
<script>
const KEY='nw-checklist-v1';let saved={};
try{saved=JSON.parse(localStorage.getItem(KEY)||'{}')}catch(e){saved={}}
const boxes=[...document.querySelectorAll('input[type=checkbox]')];let filter='all';
boxes.forEach(b=>{const id=b.dataset.id;b.checked=id in saved?!!saved[id]:b.dataset.done==='1';b.addEventListener('change',()=>{saved[id]=b.checked;try{localStorage.setItem(KEY,JSON.stringify(saved))}catch(e){}render()});});
function render(){const n=boxes.filter(b=>b.checked).length;document.getElementById('cnt').textContent=n+' / '+boxes.length+' 체크 완료';document.getElementById('bar').style.width=(n/boxes.length*100)+'%';
 let shown=0;boxes.forEach(b=>{const it=b.closest('.item');const show=filter==='all'||(filter==='done'?b.checked:!b.checked);it.classList.toggle('hide',!show);if(show)shown++;});
 document.querySelectorAll('.day').forEach(s=>s.classList.toggle('hide',!s.querySelector('.item:not(.hide)')));
 document.getElementById('empty').classList.toggle('hide',shown>0);}
document.querySelectorAll('.tabs button').forEach(t=>t.addEventListener('click',()=>{filter=t.dataset.f;document.querySelectorAll('.tabs button').forEach(x=>x.classList.toggle('on',x===t));render();}));
addEventListener('claude:export',e=>e.detail.setRows('main',boxes.map(b=>({'체크':b.checked?'✔':'','제목':b.closest('.item').querySelector('.title').textContent,'날짜·형식':b.dataset.id}))));
render();
</script></body></html>"""
page = page.replace("__FIRST__", first).replace("__LAST__", last).replace("__ITEMS__", "".join(out))
open(sys.argv[1], "w", encoding="utf-8").write(page)
print("항목", len(rows), "->", sys.argv[1])
