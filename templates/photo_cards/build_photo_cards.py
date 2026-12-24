#!/usr/bin/env python3
"""사진형 카드뉴스 생성기 (2026-12-24 경민 승인 양식, 12-24 피드백 반영).
사용: python3 templates/photo_cards/build_photo_cards.py drafts/<날짜>/photo_content.json
- 사진은 drafts/<날짜>/photos/ 에 두고(커밋하지 않음) JSON 에는 파일 이름만 적는다.
- 출력: drafts/<날짜>/photo_cards.html, cards/<날짜>/newwave_<code>_NN.jpg (1080x1350)
글자 크기(경민 지정): '참고 이미지' 15px, '출처 …' 20px, 'NEWWAVE CONSULTING' 18px.
마지막 장: 사진 없음, 단색 네이비, 오른쪽 아래 AI 튜터. (표지에는 튜터를 넣지 않는다)
JSON 형식은 templates/photo_cards/example_photo_content.json 참고. {{강조}} 는 노란색.
"""
import html, json, os, sys, base64
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
NAVY, INK, YEL = "#243c83", "#1a1f2b", "#ffc93c"
FONT = "'Noto Sans KR','Noto Sans CJK KR',sans-serif"

def hl(s):
    return html.escape(s).replace("{{", f'<span style="color:{YEL}">').replace("}}", "</span>")

def tag(pos):  # '참고 이미지' 15px (기존 30px 의 50%)
    return f'<div style="position:absolute;{pos};background:{INK};color:#fff;font-size:15px;font-weight:700;padding:4px 11px;border-radius:5px">참고 이미지</div>'

def brand(color="#fff"):  # 18px (기존 26px 의 약 70%)
    return f'<div style="font-size:18px;font-weight:700;letter-spacing:3px;color:{color}">NEWWAVE CONSULTING</div>'

def b64(path):
    return "data:image/png;base64," + base64.b64encode(open(path, "rb").read()).decode()

def cover(c, bg):
    return f'''<div class="card" style="background:{bg}">
<div style="position:absolute;left:0;top:0;width:1080px;height:700px;background:url(photos/{c["photo"]}) {c.get("pos","center 60%")}/cover"></div>
{tag("left:36px;top:36px")}
<div style="position:absolute;left:0;top:640px;width:1080px;height:710px;background:{bg};padding:56px 64px;box-sizing:border-box;color:#fff">
<div style="display:flex;justify-content:space-between;align-items:center">{brand()}<div style="font-size:30px;font-weight:700;color:{YEL}">{html.escape(c["label"])}</div></div>
<div style="margin-top:30px;font-size:96px;font-weight:900;line-height:1.2;letter-spacing:-2px">{"<br>".join(hl(l) for l in c["lines"])}</div>
</div></div>'''

def body(c, bg, source):
    rws = "".join(f'<div style="display:flex;border-top:{"0" if i==0 else "2px solid #d8deef"}"><div style="width:360px;background:#eaeef9;padding:10px 26px;font-size:40px;font-weight:700;color:{bg};box-sizing:border-box;display:flex;align-items:center">{html.escape(k)}</div><div style="flex:1;padding:10px 26px;font-size:44px;font-weight:900;color:{INK};display:flex;align-items:center">{html.escape(v)}</div></div>' for i, (k, v) in enumerate(c["rows"]))
    return f'''<div class="card" style="background:#f3f5fb">
<div style="position:absolute;left:0;top:0;width:1080px;height:470px;background:url(photos/{c["photo"]}) {c.get("pos","center")}/cover"></div>
{tag("left:36px;top:430px")}
<div style="position:absolute;right:36px;top:424px;background:{INK};color:#fff;font-size:20px;font-weight:500;padding:5px 14px;border-radius:6px">{html.escape(source)}</div>
<div style="position:absolute;left:36px;top:30px;background:{bg};padding:6px 14px;border-radius:6px">{brand()}</div>
<div style="position:absolute;left:0;top:470px;width:1080px;height:880px;padding:26px 56px 0;box-sizing:border-box">
<div style="display:flex;align-items:center;gap:20px"><div style="width:76px;height:76px;border-radius:50%;background:{bg};color:#fff;font-size:38px;font-weight:900;display:flex;align-items:center;justify-content:center">{c["n"]}</div><div style="font-size:40px;font-weight:700;color:{bg}">{html.escape(c["sub"])}</div></div>
<div style="font-size:92px;font-weight:900;color:{INK};line-height:1.15;margin-top:12px;letter-spacing:-2px">{html.escape(c["q"])}</div>
<div style="font-size:42px;font-weight:500;word-break:keep-all;color:{INK};line-height:1.35;margin-top:6px">{html.escape(c["a"])}</div>
<div style="margin-top:14px;background:{bg};color:#fff;font-size:50px;font-weight:900;padding:14px 28px;border-radius:14px;text-align:center">{hl(c["band"])}</div>
<div style="margin-top:18px;background:#fff;border:2px solid #d8deef;border-radius:14px;overflow:hidden">{rws}</div>
<div style="margin-top:16px;font-size:38px;font-weight:700;color:{bg}">💡 {html.escape(c["tip"])}</div>
</div></div>'''

def last(c, bg):
    li = "".join(f'<div style="display:flex;gap:18px;margin-top:22px"><div style="flex:none;width:58px;height:58px;border-radius:50%;background:{YEL};color:{INK};font-size:34px;font-weight:900;display:flex;align-items:center;justify-content:center">{i+1}</div><div style="font-size:44px;font-weight:700;word-break:keep-all;line-height:1.3">{html.escape(t)}</div></div>' for i, t in enumerate(c["items"]))
    pose = os.path.join(ROOT, "assets", "tutor", "pose%d.png" % c.get("pose", 12))
    logo = os.path.join(ROOT, "assets", "brand", "newwave_logo.png")
    return f'''<div class="card" style="background:{bg};color:#fff">
<div style="position:absolute;left:60px;top:56px">{brand()}</div>
<div style="position:absolute;left:60px;top:96px;font-size:96px;font-weight:900;letter-spacing:-2px;line-height:1.15">{hl(c["title"])}</div>
<div style="position:absolute;left:60px;top:250px;width:960px">{li}
<div style="margin-top:22px;font-size:30px;color:#cfd7f0">※ 기사 내용이 아닌 뉴웨이브컨설팅의 제안이에요</div></div>
<img src="{b64(pose)}" style="position:absolute;right:-10px;bottom:0;height:560px">
<div style="position:absolute;left:60px;bottom:50px;width:600px;background:#fff;color:{INK};border-radius:20px;padding:22px 28px;box-sizing:border-box">
<div style="font-size:34px;font-weight:700;color:{bg}">상담 안내</div><div style="font-size:50px;font-weight:900">www.newwav.co.kr</div>
<img src="{b64(logo)}" style="height:96px;margin-top:6px"></div></div>'''

def main():
    cj = os.path.abspath(sys.argv[1]); d = json.load(open(cj, encoding="utf-8"))
    D = os.path.dirname(cj)
    bg = "#1a1f2b" if d.get("audience") == "hq" else NAVY
    cards = [cover(d["cover"], bg)] + [body(c, bg, d["source_label"]) for c in d["cards"]] + [last(d["last"], bg)]
    page = f'<!doctype html><html><head><meta charset="utf-8"><style>body{{margin:0;font-family:{FONT}}}.card{{width:1080px;height:1350px;position:relative;overflow:hidden;font-family:{FONT}}}</style></head><body>{"".join(cards)}</body></html>'
    open(os.path.join(D, "photo_cards.html"), "w", encoding="utf-8").write(page)
    out = os.path.join(ROOT, "cards", d["date"]); os.makedirs(out, exist_ok=True)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1350})
        pg.goto("file://" + os.path.join(D, "photo_cards.html")); pg.wait_for_timeout(800)
        for i, e in enumerate(pg.query_selector_all(".card"), 1):
            e.screenshot(path=f"{out}/newwave_{d['code']}_{i:02d}.jpg", type="jpeg", quality=92)
        b.close()
    print("완료:", out)

if __name__ == "__main__":
    main()
