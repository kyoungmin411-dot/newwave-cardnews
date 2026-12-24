import html, os, sys
D = os.path.dirname(os.path.abspath(__file__))
NAVY="#243c83"; INK="#1a1f2b"; YEL="#ffc93c"
FONT="'Noto Sans KR','Noto Sans CJK KR',sans-serif"
LOGO="../../assets/brand/newwave_logo.png"

def hl(s):  # {{강조}} -> yellow
    out=html.escape(s)
    return out.replace("{{",f'<span style="color:{YEL}">').replace("}}","</span>")

def tag(pos="left:36px;bottom:30px"):
    return f'<div style="position:absolute;{pos};background:{INK};color:#fff;font-size:30px;font-weight:700;padding:8px 22px;border-radius:8px">참고 이미지</div>'

def brand(color="#fff"):
    return f'<div style="font-size:26px;font-weight:700;letter-spacing:4px;color:{color}">NEWWAVE CONSULTING</div>'

def cover():
    return f'''<div class="card" style="background:{NAVY}">
<div style="position:absolute;left:0;top:0;width:1080px;height:700px;background:url(photos/cover.jpg) center 60%/cover"></div>
{tag("left:36px;top:36px")}
<div style="position:absolute;left:0;top:640px;width:1080px;height:710px;background:{NAVY};padding:56px 64px;box-sizing:border-box;color:#fff">
<div style="display:flex;justify-content:space-between;align-items:center">{brand()}<div style="font-size:30px;font-weight:700;color:{YEL}">소상공인 혜택</div></div>
<div style="margin-top:30px;font-size:96px;font-weight:900;line-height:1.2;letter-spacing:-2px">내년 온누리상품권<br>혜택이 이렇게<br>달라져요<br><span style="color:{YEL}">명절엔 최대 15%</span></div>
</div></div>'''

def body(n, sub, q, a, band, rows, tip, photo, pos="center"):
    rws="".join(f'<div style="display:flex;border-top:{"0" if i==0 else "2px solid #d8deef"}"><div style="width:360px;background:#eaeef9;padding:10px 26px;font-size:40px;font-weight:700;color:{NAVY};box-sizing:border-box;display:flex;align-items:center">{html.escape(k)}</div><div style="flex:1;padding:10px 26px;font-size:44px;font-weight:900;color:{INK};display:flex;align-items:center">{html.escape(v)}</div></div>' for i,(k,v) in enumerate(rows))
    return f'''<div class="card" style="background:#f3f5fb">
<div style="position:absolute;left:0;top:0;width:1080px;height:470px;background:url(photos/{photo}) {pos}/cover"></div>
{tag("left:36px;top:388px")}
<div style="position:absolute;right:36px;top:388px;background:{INK};color:#fff;font-size:28px;font-weight:500;padding:8px 20px;border-radius:8px">출처 중소벤처기업부 2026.12.23</div>
<div style="position:absolute;right:36px;top:30px;background:{NAVY};color:#fff;font-size:26px;font-weight:700;letter-spacing:4px;padding:8px 18px;border-radius:8px">NEWWAVE CONSULTING</div>
<div style="position:absolute;left:0;top:470px;width:1080px;height:880px;padding:26px 56px 0;box-sizing:border-box">
<div style="display:flex;align-items:center;gap:20px"><div style="width:76px;height:76px;border-radius:50%;background:{NAVY};color:#fff;font-size:38px;font-weight:900;display:flex;align-items:center;justify-content:center">{n}</div><div style="font-size:40px;font-weight:700;color:{NAVY}">{html.escape(sub)}</div></div>
<div style="font-size:92px;font-weight:900;color:{INK};line-height:1.15;margin-top:12px;letter-spacing:-2px">{html.escape(q)}</div>
<div style="font-size:42px;font-weight:500;word-break:keep-all;color:{INK};line-height:1.35;margin-top:6px">{html.escape(a)}</div>
<div style="margin-top:14px;background:{NAVY};color:#fff;font-size:50px;font-weight:900;padding:14px 28px;border-radius:14px;text-align:center">{hl(band)}</div>
<div style="margin-top:18px;background:#fff;border:2px solid #d8deef;border-radius:14px;overflow:hidden">{rws}</div>
<div style="margin-top:16px;font-size:38px;font-weight:700;color:{NAVY}">💡 {html.escape(tip)}</div>
</div></div>'''

def last():
    items=["내년 1월 시행 전 세부 공고와 일정을 확인해요","손님이 디지털 온누리로 결제할 수 있게 단말기와 QR을 점검해요","내 가게가 전통시장인지 골목상권인지 확인해요"]
    li="".join(f'<div style="display:flex;gap:18px;margin-top:20px"><div style="flex:none;width:58px;height:58px;border-radius:50%;background:{YEL};color:{INK};font-size:34px;font-weight:900;display:flex;align-items:center;justify-content:center">{i+1}</div><div style="font-size:44px;font-weight:700;word-break:keep-all;line-height:1.3">{html.escape(t)}</div></div>' for i,t in enumerate(items))
    return f'''<div class="card" style="background:{NAVY}">
<div style="position:absolute;left:0;top:0;width:1080px;height:420px;background:url(photos/c7.jpg) center 40%/cover"></div>
{tag("left:36px;top:338px")}
<div style="position:absolute;left:0;top:420px;width:1080px;height:930px;background:{NAVY};color:#fff;padding:36px 60px 0;box-sizing:border-box">
{brand()}
<div style="font-size:92px;font-weight:900;margin-top:10px;letter-spacing:-2px">사장님 <span style="color:{YEL}">체크포인트</span></div>
{li}
<div style="margin-top:18px;font-size:30px;color:#cfd7f0">※ 기사 내용이 아닌 뉴웨이브컨설팅의 제안이에요</div>
<div style="position:absolute;left:60px;right:60px;bottom:40px;background:#fff;color:{INK};border-radius:20px;padding:22px 30px;display:flex;align-items:center;justify-content:space-between">
<div><div style="font-size:34px;font-weight:700;color:{NAVY}">상담 안내</div><div style="font-size:54px;font-weight:900">www.newwav.co.kr</div></div>
<img src="{LOGO}" style="height:130px">
</div></div></div>'''

cards=[cover(),
 body("01","달라지는 점","뭐가 달라져?","전통시장에서 디지털 온누리상품권을 쓰면 소비혜택이 7%에서 10%로 늘어요.","7% → {{10%}}",[("발표","중소벤처기업부 (12.23)"),("시작","대부분 내년 1월부터"),("대상","디지털 온누리상품권")],"세부 시행일은 공고에서 꼭 확인해요","c2.jpg","center 70%"),
 body("02","10%의 구성","10%는 어떻게?","디지털로 사면 5% 할인, 전통시장에서 쓰면 5% 환급이 더해져요.","할인 5% + 환급 5% = {{10%}}",[("구매할 때","5% 할인 (내년 1월부터)"),("전통시장 사용","5% 환급"),("합계","10%")],"상품권은 디지털로 사야 할인돼요","c3.jpg","center 45%"),
 body("03","사용처별 환급","골목상권에선?","돌려받는 환급률은 쓰는 곳에 따라 달라요. 전통시장이 가장 높아요.","추가 환급 {{2~5%}}",[("전통시장","5% 환급"),("비수도권 골목상권","3% 환급"),("수도권 골목상권","2% 환급")],"구매 할인 5%는 따로 받아요","c4.jpg","center 40%"),
 body("04","설·추석 혜택","명절엔 얼마?","설·추석에는 구매 할인과 환급을 합쳐 최대 15%까지 받을 수 있어요.","명절 최대 {{15%}}",[("구매 할인","5%"),("전통시장 환급","10% (명절)"),("합계","최대 15%")],"전통시장에서 쓸 때 기준이에요","c5.jpg","center 52%"),
 body("05","알아둘 점","환전한도는?","온누리상품권을 받는 가맹점은 연간 환전한도가 30억 원으로 정해져요.","가맹점별 연 {{30억 원}}",[("한도 기준","가맹점별 연간"),("시행","내년 1월부터"),("올해 판매액","6조 1,000억 원")],"올해 판매액은 역대 최대래요","c6.jpg","center 52%"),
 last()]

page=f'''<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:x}}
body{{margin:0;background:#888;font-family:{FONT}}}
.card{{width:1080px;height:1350px;position:relative;overflow:hidden;margin:0 0 20px 0;font-family:{FONT}}}
</style></head><body>{"".join(cards)}</body></html>'''
open(os.path.join(D,"photo_cards.html"),"w",encoding="utf-8").write(page)
print(len(cards))
