#!/usr/bin/env python3
"""content.json -> 카드 PNG 렌더 -> JPG(1080x1350, q92) -> cards/<날짜>/newwave_<MMDD>_NN.jpg

사용: python3 templates/build_cards.py drafts/2026-12-10/content.json
content.json 형식은 docs/RUNBOOK.md 와 templates/example_content.json 참고.
렌더링은 로컬(크레딧 0)이며 Playwright(Chromium) + 시스템 한글 폰트(Noto Sans CJK KR)를 쓴다.
"""
import json, os, subprocess, sys, tempfile
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import cardlib  # noqa: E402


def check_font():
    out = subprocess.run(["fc-match", "Noto Sans KR"], capture_output=True, text=True).stdout
    if "Noto" not in out:
        sys.exit("한글 폰트(Noto Sans CJK KR)가 없어요. `apt-get install -y fonts-noto-cjk` 후 다시 실행하세요. fc-match 결과: " + out)


def main(path):
    check_font()
    spec = json.load(open(path, encoding="utf-8"))
    date = spec["date"]                      # 예: 2026-12-10
    code = spec.get("code") or date[5:].replace("-", "")  # 예: 1210
    cards = spec["cards"]
    total = len(cards)
    out_dir = os.path.join(ROOT, "cards", date)
    os.makedirs(out_dir, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="cardhtml_")

    from playwright.sync_api import sync_playwright
    problems = []
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--allow-file-access-from-files"])
        pg = b.new_page(viewport={"width": 1080, "height": 1350})
        for i, c in enumerate(cards, 1):
            html = cardlib.render_card_html(c, i, total, spec["source"], spec.get("audience", "hq"))
            hp = os.path.join(tmp, "c%02d.html" % i)
            open(hp, "w", encoding="utf-8").write(html)
            pg.goto("file://" + hp)
            pg.wait_for_timeout(300)
            # 자동 점검: 요소가 카드 밖으로 나가거나 글자가 박스를 넘치는지
            issues = pg.evaluate("""() => {
              const bad = [];
              const root = document.body.firstElementChild;
              root.querySelectorAll('*').forEach(el => {
                const r = el.getBoundingClientRect();
                if (r.width === 0 || el.tagName === 'IMG') return;
                if (el.querySelector('[style*="rotate"]')) return; // 말풍선 꼬리(회전 요소) 오탐 제외
                if (r.right > 1081 || r.bottom > 1351 || r.left < -1 || r.top < -1)
                  bad.push('밖으로 나감: ' + (el.textContent || '').trim().slice(0, 20));
                if (el.scrollWidth > el.clientWidth + 2 && el.clientWidth > 0 && getComputedStyle(el).display !== 'inline')
                  bad.push('가로 넘침: ' + (el.textContent || '').trim().slice(0, 20));
              });
              return bad;
            }""")
            for s in issues:
                problems.append("카드 %02d %s" % (i, s))
            png = os.path.join(tmp, "c%02d.png" % i)
            pg.screenshot(path=png)
            Image.open(png).convert("RGB").save(os.path.join(out_dir, "newwave_%s_%02d.jpg" % (code, i)), quality=92)
        b.close()
    print("saved", total, "cards ->", out_dir)
    if problems:
        print("⚠ 점검 필요:")
        for s in problems:
            print("  -", s)
    else:
        print("자동 점검: 넘침/잘림 없음 (그래도 이미지를 눈으로 꼭 확인할 것)")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
