"""뉴웨이브컨설팅 'AI 튜터' 카드뉴스 레이아웃 라이브러리 (1080x1350).

content.json 의 각 카드(layout 이름 + 필드)를 HTML 문자열로 바꿔준다.
텍스트 표기 규칙: {{강조}} -> 노란 강조, 줄바꿈은 \n 또는 <br>.
"""
import os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
POSE_DIR = os.path.join(ROOT, "assets", "tutor")

DARK = "#1a1f2b"   # 가맹본부(본사) 대상 카드 배경
BLUE = "#243c83"   # 메인 브랜드 / 가맹점주 대상 카드 배경
YEL = "#ffc93c"    # 강조 · 포인트 (배경으로도 사용 가능)
SUB_DARK = "#b8bfd0"
SUB_BLUE = "#d5dcf2"

PAGE = """<!doctype html><html lang="ko"><head><meta charset="utf-8"><style>body{margin:0}</style></head><body>
<div style="width:1080px;height:1350px;box-sizing:border-box;background:__BG__;color:__FG__;font-family:'Noto Sans KR','Noto Sans CJK KR',sans-serif;position:relative;overflow:hidden">
__TUTOR__
<div style="position:absolute;left:80px;right:80px;top:80px;display:flex;justify-content:space-between;align-items:center">
<div style="display:flex;align-items:center;gap:14px">
<div style="width:16px;height:16px;background:__DOT__"></div>
<div style="font-size:26px;font-weight:700;letter-spacing:4px">NEWWAVE CONSULTING</div>
</div>
<div style="font-size:24px;font-weight:500;letter-spacing:3px;color:__SUB__">FRANCHISE ISSUE</div>
</div>
__BODY__
<div style="position:absolute;left:80px;bottom:__FB__px;width:__FW__px;display:flex;justify-content:space-between;align-items:center;border-top:1px solid rgba(255,255,255,0.25);padding-top:24px">
<div style="font-size:24px;color:__SUB__">출처 | __SOURCE__</div>
<div style="font-size:26px;font-weight:700;letter-spacing:2px">__NUM__ / __TOTAL__</div>
</div>
</div>
</body></html>
"""


def fmt(s):
    """{{강조}} -> span, 줄바꿈 -> <br>"""
    s = str(s).replace("\n", "<br>")
    while "{{" in s and "}}" in s:
        s = s.replace("{{", '<span style="color:#ffc93c">', 1).replace("}}", "</span>", 1)
    return s


def top(inner, top_px=176):
    return '<div style="position:absolute;left:80px;top:%dpx;width:920px">%s</div>' % (top_px, inner)


def label(text):
    return '<div style="font-size:28px;font-weight:700;letter-spacing:4px;color:#ffc93c;margin-bottom:28px">%s</div>' % text


def h1(text, size=96):
    return '<h1 style="margin:0;font-size:%dpx;font-weight:900;line-height:1.22;letter-spacing:-2px">%s</h1>' % (size, fmt(text))


def bubble(text, top_px=850, w=420):
    return ('<div style="position:absolute;left:80px;top:%dpx;width:%dpx;box-sizing:border-box;background:#ffffff;color:#1a1f2b;'
            'border-radius:28px;padding:28px 34px;font-size:34px;font-weight:700;line-height:1.45">%s'
            '<div style="position:absolute;right:-14px;top:56px;width:30px;height:30px;background:#ffffff;transform:rotate(45deg)"></div></div>') % (top_px, w, fmt(text))


ARROW_R = ('<svg width="340" height="40" viewBox="0 0 340 40" fill="none" stroke="#ffc93c" stroke-width="5" '
           'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 20h324M310 6l20 14-20 14"/></svg>')
LINE = "rgba(255,255,255,0.25)"


# ---------------------------------------------------------------- layouts
def cover(c):
    kicker = c.get("kicker", "오늘의 프랜차이즈 이슈")
    return (top('<div style="display:inline-block;background:#F26B1D;color:#1a1f2b;font-size:30px;font-weight:700;padding:12px 28px;margin-bottom:36px">%s</div>' % kicker
                + h1(c["title"], c.get("title_size", 100)))
            + bubble(c.get("bubble", "오늘은 이 이슈를\n소개할게요!"), 850, 400)
            + '<div style="position:absolute;left:80px;top:1046px;width:420px;font-size:32px;line-height:1.5;font-weight:500;color:#e4e8f2">%s</div>' % fmt(c.get("sub", "")))


def facts(c):
    fact = ('<div style="display:flex;align-items:center;gap:28px;padding:20px 0;border-bottom:1px solid ' + LINE + '">'
            '<div style="width:190px;flex:none;border:3px solid #ffc93c;color:#ffc93c;font-size:30px;font-weight:700;padding:8px 0;text-align:center">%s</div>'
            '<div style="font-size:40px;font-weight:700;line-height:1.3">%s</div></div>')
    rows = "".join(fact % (t, fmt(x)) for t, x in c["rows"])
    return (top(label(c.get("label", "WHAT HAPPENED")) + h1(c["title"], c.get("title_size", 80)))
            + '<div style="position:absolute;left:80px;top:500px;width:920px;display:flex;flex-direction:column;border-top:1px solid %s">%s</div>' % (LINE, rows)
            + bubble(c["bubble"], 850, 420))


def flow(c):
    box = ('<div style="box-sizing:border-box;width:260px;flex:none;border:4px solid #ffffff;padding:30px 12px;font-size:42px;'
           'font-weight:900;text-align:center;background:%s;color:%s;line-height:1.3">%s</div>')
    return (top(label(c.get("label", "ISSUE POINT")) + h1(c["title"], c.get("title_size", 96)))
            + '<div style="position:absolute;left:80px;top:524px;width:920px;display:flex;align-items:center;justify-content:space-between">'
            + box % (BLUE, "#ffffff", fmt(c["left"]))
            + '<div style="display:flex;flex-direction:column;align-items:center;gap:8px">%s<div style="font-size:30px;line-height:1.4;text-align:center;font-weight:500">%s</div></div>' % (ARROW_R, fmt(c["arrow_text"]))
            + box % (YEL, DARK, fmt(c["right"])) + '</div>'
            + '<div style="position:absolute;left:80px;top:724px;width:920px;font-size:36px;font-weight:500;line-height:1.4">%s</div>' % fmt(c["note"])
            + bubble(c["bubble"], 850, 420))


def steps(c):
    step = ('<div style="box-sizing:border-box;width:260px;flex:none;background:rgba(255,255,255,0.12);padding:26px 24px;min-height:190px">'
            '<div style="font-size:34px;font-weight:700;line-height:1.35">%s</div>'
            '<div style="margin-top:12px;font-size:27px;line-height:1.5;color:#eef1fb">%s</div></div>')
    arrow = '<div style="width:50px;flex:none;display:flex;align-items:center;justify-content:center;font-size:44px;font-weight:900;color:#ffc93c">›</div>'
    inner = arrow.join(step % (fmt(t), fmt(d)) for t, d in c["steps"])
    return (top(label(c.get("label", "WHY IT MATTERS")) + h1(c["title"], c.get("title_size", 96)))
            + '<div style="position:absolute;left:80px;top:500px;width:920px;display:flex;align-items:stretch">%s</div>' % inner
            + '<div style="position:absolute;left:80px;top:760px;width:920px;font-size:24px;line-height:1.5;color:#d5dcf2">%s</div>' % fmt(c.get("footnote", ""))
            + bubble(c["bubble"], 850, 420))


def structure(c):
    row = ('<div style="display:flex;align-items:center;gap:20px;padding:18px 0;border-bottom:1px solid ' + LINE + '">'
           '<div style="width:14px;height:14px;background:#ffc93c;flex:none"></div><div style="font-size:34px;font-weight:500;line-height:1.4">%s</div></div>')
    chip = '<div style="border:3px solid #ffc93c;color:#ffffff;font-size:30px;font-weight:700;padding:12px 20px;text-align:center;line-height:1.4">%s</div>'
    rows = "".join(row % fmt(x) for x in c["rows"])
    chips = "".join(chip % fmt(x) for x in c.get("chips", []))
    return (top(label(c.get("label", "STRUCTURAL ISSUE")) + h1(c["title"], c.get("title_size", 96)))
            + '<div style="position:absolute;left:80px;top:520px;width:560px;display:flex;flex-direction:column;border-top:1px solid %s">%s</div>' % (LINE, rows)
            + '<div style="position:absolute;left:690px;top:540px;width:310px;display:flex;flex-direction:column;gap:14px">%s</div>' % chips
            + bubble(c["bubble"], 850, 420))


def unclear(c):
    def unk(t):
        main, _, sub = t.partition("|")
        subhtml = ' <span style="font-size:28px;font-weight:500;color:#b8bfd0">· %s</span>' % fmt(sub) if sub else ""
        return ('<div style="display:flex;align-items:center;gap:26px;padding:20px 0;border-bottom:1px solid ' + LINE + '">'
                '<div style="width:44px;height:44px;box-sizing:border-box;border-radius:22px;border:4px solid #ffc93c;flex:none"></div>'
                '<div style="font-size:38px;font-weight:700;line-height:1.35">%s%s</div></div>') % (fmt(main), subhtml)
    return (top(label(c.get("label", "STILL UNCLEAR")) + h1(c["title"], c.get("title_size", 96)))
            + '<div style="position:absolute;left:80px;top:520px;width:920px;display:flex;flex-direction:column;border-top:1px solid %s">%s</div>' % (LINE, "".join(unk(x) for x in c["items"]))
            + bubble(c["bubble"], 850, 420))


def checklist(c):
    item = ('<div style="display:flex;align-items:center;gap:28px;padding:16px 0;border-bottom:1px solid ' + LINE + '">'
            '<div style="font-size:60px;font-weight:900;color:#ffc93c;line-height:1;width:96px;flex:none">%02d</div>'
            '<div style="font-size:38px;font-weight:500;line-height:1.4">%s</div></div>')
    rows = "".join(item % (i + 1, fmt(x)) for i, x in enumerate(c["items"]))
    cta = c.get("cta", "창업·가맹계약 상담은\n뉴웨이브컨설팅과 함께")
    return (top(label(c.get("label", "NEWWAVE CHECK POINT")) + h1(c["title"], c.get("title_size", 96)))
            + '<div style="position:absolute;left:80px;top:520px;width:920px;display:flex;flex-direction:column;border-top:1px solid %s">%s</div>' % (LINE, rows)
            + ('<div style="position:absolute;left:80px;top:850px;width:420px;box-sizing:border-box;background:#ffc93c;color:#1a1f2b;padding:28px">'
               '<div style="font-size:30px;font-weight:900;line-height:1.45">%s</div>'
               '<div style="margin-top:12px;font-size:26px;font-weight:700">www.newwav.co.kr</div></div>') % fmt(cta)
            + '<div style="position:absolute;left:80px;top:1100px;width:420px;font-size:24px;line-height:1.5;color:#b8bfd0">%s</div>'
            % fmt(c.get("footnote", "※ 체크포인트는 기사 내용이\n아닌 뉴웨이브컨설팅 제안입니다.")))


# ---------------------------------------------------------------- 튜터 없는 전면 레이아웃 (모바일 가독성 우선)
def _head(c, default_label):
    return top(label(c.get("label", default_label)) + h1(c["title"], c.get("title_size", 88)))


def _note(c, top_px=1060):
    """하단 한 줄 요약 박스 + 작은 주석 (둘 다 선택)"""
    out = ""
    if c.get("note"):
        out += ('<div style="position:absolute;left:80px;top:%dpx;width:920px;box-sizing:border-box;background:#ffffff;color:#1a1f2b;'
                'border-radius:24px;padding:22px 34px;font-size:40px;font-weight:700;line-height:1.4">%s</div>') % (top_px, fmt(c["note"]).replace("#ffc93c", BLUE))
    if c.get("footnote"):
        out += '<div style="position:absolute;left:80px;top:1186px;width:920px;font-size:30px;color:#b8bfd0">%s</div>' % fmt(c["footnote"])
    return out


def bignum(c):
    """큰 숫자 1개: number, unit(선택), caption"""
    return (_head(c, "KEY NUMBER")
            + '<div style="position:absolute;left:80px;top:540px;width:920px;text-align:center;font-size:%dpx;font-weight:900;color:#ffc93c;line-height:1.1;letter-spacing:-6px;white-space:nowrap">%s<span style="font-size:90px;letter-spacing:0">%s</span></div>'
            % (c.get("number_size", 230), c["number"], c.get("unit", ""))
            + '<div style="position:absolute;left:80px;top:850px;width:920px;text-align:center;font-size:48px;font-weight:700;line-height:1.45">%s</div>' % fmt(c.get("caption", ""))
            + _note(c))


def bars(c):
    """가로 막대 비교: items=[[이름, 값(숫자), 표시문구], ...] 2~4개. 막대 길이는 0부터 값에 비례"""
    peak = max(float(v) for _, v, _t in c["items"])
    rows = "".join(
        '<div style="margin-bottom:34px"><div style="display:flex;justify-content:space-between;align-items:flex-end;font-size:40px;font-weight:700;margin-bottom:12px">'
        '<span>%s</span><span style="font-size:52px;font-weight:900;color:#ffc93c">%s</span></div>'
        '<div style="height:48px;background:rgba(255,255,255,0.12)"><div style="height:48px;width:%.2f%%;background:#ffc93c"></div></div></div>'
        % (fmt(n), t, 100 * float(v) / peak) for n, v, t in c["items"])
    return (_head(c, "BY THE NUMBERS")
            + '<div style="position:absolute;left:80px;top:500px;width:920px">%s</div>' % rows
            + _note(c))


def donut(c):
    """비율 1개: percent(0~100), center(선택), caption"""
    r, pct = 210, float(c["percent"])
    circ = 2 * 3.14159265 * r
    svg = ('<svg width="520" height="520" viewBox="0 0 520 520"><circle cx="260" cy="260" r="%d" fill="none" stroke="rgba(255,255,255,0.12)" stroke-width="76"/>'
           '<circle cx="260" cy="260" r="%d" fill="none" stroke="#ffc93c" stroke-width="76" stroke-dasharray="%.1f %.1f" transform="rotate(-90 260 260)"/></svg>'
           % (r, r, circ * pct / 100, circ))
    return (_head(c, "RATIO")
            + '<div style="position:absolute;left:280px;top:480px;width:520px;height:520px">%s'
              '<div style="position:absolute;left:0;top:205px;width:520px;text-align:center;font-size:90px;font-weight:900">%s</div></div>' % (svg, c.get("center", "%g%%" % pct))
            + '<div style="position:absolute;left:80px;top:1015px;width:920px;text-align:center;font-size:44px;font-weight:700;line-height:1.4">%s</div>' % fmt(c.get("caption", ""))
            + ('<div style="position:absolute;left:80px;top:1186px;width:920px;font-size:30px;color:#b8bfd0">%s</div>' % fmt(c["footnote"]) if c.get("footnote") else ""))


# points 에 "icons": ["store", "basket", "phone"] 를 주면 일반 아이콘 + 큰 이름으로 그린다 (브랜드 로고 아님)
ICONS = {
    "store": '<path d="M14 42L22 16h76l8 26a15 13 0 0 1-31 0a15 13 0 0 1-30 0a15 13 0 0 1-31 0z"/><path d="M22 58v46h76V58M48 104V76h24v28"/>',
    "basket": '<path d="M12 48h96l-12 54H24zM36 48l18-32M84 48L66 16M44 66v18M60 66v18M76 66v18"/>',
    "phone": '<rect x="32" y="10" width="56" height="100" rx="12"/><path d="M50 94h20"/>',
}


def points(c):
    """큰 글씨 목록: items=[[소제목, 설명], ...] 2~4개. icons(선택)는 items 와 같은 개수"""
    if c.get("icons"):
        rows = "".join(
            '<div style="display:flex;align-items:center;gap:36px;box-sizing:border-box;height:200px;background:rgba(255,255,255,0.12);padding:0 36px;margin-bottom:24px">'
            '<svg width="120" height="120" viewBox="0 0 120 120" style="flex:none" fill="none" stroke="#ffc93c" stroke-width="7" stroke-linecap="round" stroke-linejoin="round">%s</svg>'
            '<div><div style="font-size:64px;font-weight:900;color:#ffc93c;line-height:1.2">%s</div>'
            '<div style="font-size:40px;font-weight:700;line-height:1.3;margin-top:8px">%s</div></div></div>'
            % (ICONS[k], fmt(a), fmt(b)) for k, (a, b) in zip(c["icons"], c["items"]))
    else:
        rows = "".join(
            '<div style="box-sizing:border-box;border-left:10px solid #ffc93c;background:rgba(255,255,255,0.12);padding:22px 34px;margin-bottom:22px">'
            '<div style="font-size:38px;font-weight:700;color:#ffc93c">%s</div><div style="font-size:48px;font-weight:700;line-height:1.35;margin-top:4px">%s</div></div>'
            % (fmt(a), fmt(b)) for a, b in c["items"])
    return (_head(c, "KEY POINTS")
            + '<div style="position:absolute;left:80px;top:490px;width:920px">%s</div>' % rows
            + _note(c))


LAYOUTS = dict(cover=cover, facts=facts, flow=flow, steps=steps, structure=structure, unclear=unclear, checklist=checklist,
               bignum=bignum, bars=bars, donut=donut, points=points)
TUTOR_ONLY = ("cover", "facts", "flow", "steps", "structure", "unclear", "checklist")  # 말풍선/CTA가 튜터 자리를 전제한 레이아웃


def pose_info(n):
    path = os.path.join(POSE_DIR, "pose%d.png" % n)
    w, h = Image.open(path).size
    return "file://" + path, int(round(538 * w / h))


def render_card_html(card, num, total, source, default_audience="hq"):
    """card dict -> 완성된 HTML 문자열"""
    body = LAYOUTS[card["layout"]](card)
    aud = card.get("audience", default_audience)
    bg = {"hq": DARK, "owner": BLUE, "yellow": YEL}[aud]
    fg, sub, dot = "#ffffff", SUB_DARK, YEL
    if aud == "owner":
        body = body.replace(SUB_DARK, SUB_BLUE)
        sub = SUB_BLUE
    if aud == "yellow":  # #ffc93c 배경 카드: 글자 어둡게, 강조는 브랜드 블루
        for a, b in [("#ffc93c", BLUE), ("rgba(255,255,255,0.25)", "rgba(26,31,43,0.28)"), ("rgba(255,255,255,0.12)", "rgba(36,60,131,0.12)"),
                     ("color:#ffffff", "color:#1a1f2b"), (SUB_DARK, "#3a4260"), (SUB_BLUE, "#3a4260"), ("#eef1fb", "#1a1f2b"),
                     ("background:#243c83;color:#1a1f2b;padding:28px", "background:#243c83;color:#ffffff;padding:28px")]:
            body = body.replace(a, b)
        fg, sub, dot = "#1a1f2b", "#3a4260", BLUE
    pose = card.get("pose")  # pose 를 빼면 튜터 없는 카드
    tutor, fw, fb = "", 920, 50
    if pose:
        url, w = pose_info(pose)
        tutor = '<img src="%s" alt="뉴웨이브 AI 튜터" style="position:absolute;right:-16px;bottom:0;width:%dpx;height:538px">' % (url, w)
        fw, fb = 420, 80
    html = (PAGE.replace("__BG__", bg).replace("__FG__", fg).replace("__SUB__", sub).replace("__DOT__", dot)
            .replace("__TUTOR__", tutor).replace("__FW__", str(fw)).replace("__FB__", str(fb)).replace("__BODY__", body)
            .replace("__SOURCE__", source).replace("__NUM__", "%02d" % num).replace("__TOTAL__", "%02d" % total))
    return html
