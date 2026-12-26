#!/usr/bin/env python3
"""모션그래픽 릴스 렌더러 (로컬, 크레딧 0): 장면 HTML -> 1080x1920 30fps MP4 + 효과음 + 썸네일 + 점검용 이미지

사용: python3 templates/reels/render_reel.py <scene.html> <출력폴더> <파일이름(확장자 없이)>

장면 HTML 규약 (example_voucher.html 참고)
  window.render(t)  : t초 시점의 화면을 그린다 (CSS 애니메이션 쓰지 말고 t 로만 계산)
  window.DURATION   : 전체 길이(초)
  window.CUES       : 효과음 [[초, 종류, 음량, 옵션], ...]  종류: swipe(카드 긁기) receipt(영수증 출력) door(미닫이문) knock(망치 톡톡) flip(페이지 넘기기) whoosh(길이) pop(Hz) tick(Hz) thud riser(길이)  (ding 은 써도 소리가 나지 않는다)
  이미지 경로       : assets/... (저장소 assets 폴더가 연결된다)
t=0 프레임이 그대로 썸네일이 되므로 첫 장면은 처음부터 글자가 다 보여야 한다.
"""
import os, shutil, subprocess, sys, tempfile, wave
import numpy as np
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FPS, SR = 30, 48000
rng = np.random.default_rng(7)


def tt(d): return np.arange(int(SR * d)) / SR


def whoosh(d=.55):
    x = tt(d); n = rng.standard_normal(len(x)); y = np.zeros_like(n); v = 0
    a = 1 - np.exp(-2 * np.pi * (300 + 4200 * np.sin(np.pi * x / d) ** 2) / SR)
    for i in range(len(n)):
        v += a[i] * (n[i] - v); y[i] = v
    return y * np.sin(np.pi * x / d) ** 2 * .9


def pop(f=620):
    x = tt(.14); ph = 2 * np.pi * np.cumsum(f * (1 + 1.2 * np.exp(-x * 60))) / SR
    return np.sin(ph) * np.exp(-x * 32) * np.minimum(1, x * 500)


def tick(f=1900):
    x = tt(.035); return np.sin(2 * np.pi * f * x) * np.exp(-x * 140)


def ding(f=1318):
    x = tt(.9)
    return sum(a * np.sin(2 * np.pi * f * m * x) * np.exp(-x * k) for m, a, k in [(1, 1, 5), (2.01, .4, 8), (3.02, .2, 12)]) / 1.6 * np.minimum(1, x * 400)


def flip(_=None):
    """페이지 넘기는 소리: 종이가 스치는 잡음 두 번(넘기는 소리 + 살짝 내려앉는 소리)"""
    x = tt(.42); n = rng.standard_normal(len(x))
    hp = n - np.convolve(n, np.ones(20) / 20, mode="same")
    env = (1 - np.exp(-x * 400)) * np.exp(-x * 13) + .45 * np.where(x > .12, (1 - np.exp(-(x - .12) * 500)) * np.exp(-(x - .12) * 30), 0)
    return hp * env * .55


def thud(_=None):
    x = tt(.4)
    return np.sin(2 * np.pi * np.cumsum(55 + 110 * np.exp(-x * 25)) / SR) * np.exp(-x * 11) + rng.standard_normal(len(x)) * np.exp(-x * 60) * .35


def riser(d=1.5):
    x = tt(d); return np.sin(2 * np.pi * np.cumsum(220 + 660 * (x / d) ** 2) / SR) * (x / d) * np.minimum(1, (d - x) * 30)


def swipe(d=.3):
    """카드 긁는 소리: 짧고 밝게 스치는 잡음"""
    x = tt(d); n = rng.standard_normal(len(x)); hp = n - np.convolve(n, np.ones(7) / 7, mode="same")
    return hp * np.sin(np.pi * x / d) ** 1.5 * (.6 + .4 * x / d) * .5


def receipt(d=1.2):
    """영수증 출력 소리: 작게 드르륵 끊어지는 잡음"""
    x = tt(d); n = rng.standard_normal(len(x)); lp = np.convolve(n, np.ones(9) / 9, mode="same")
    return lp * (np.sin(2 * np.pi * 21 * x) > -.1) * np.minimum(1, x * 40) * np.minimum(1, (d - x) * 25) * .8


def door(d=.5):
    """미닫이문 소리: 낮게 구르는 잡음 + 끝에 살짝 닫히는 소리"""
    x = tt(d); n = rng.standard_normal(len(x)); lp = np.convolve(n, np.ones(60) / 60, mode="same") * 5
    y = lp * np.sin(np.pi * x / d) * .5
    k = x > d - .09
    y[k] += np.sin(2 * np.pi * 130 * (x[k] - d + .09)) * np.exp(-(x[k] - d + .09) * 45) * .6
    return y


def knock(f=230):
    """나무에 망치질하는 소리: 톡톡 두 번"""
    x = tt(.5); y = np.zeros_like(x)
    for a, g in ((0, 1), (.19, .8)):
        u = np.maximum(0, x - a)
        y += (x >= a) * g * (np.sin(2 * np.pi * f * u) * np.exp(-u * 38) + .4 * np.sin(2 * np.pi * f * 2.7 * u) * np.exp(-u * 70))
    return y


SOUNDS = dict(swipe=swipe, receipt=receipt, door=door, knock=knock, flip=flip, whoosh=whoosh, pop=pop, tick=tick, ding=ding, thud=thud, riser=riser)


def write_audio(cues, dur, path):
    mix = np.zeros(int(SR * dur))
    for t, kind, gain, opt in cues:
        if kind == "ding":  # 경민 요청(2026-12): "띵~" 벨소리는 어느 장면에도 넣지 않는다
            continue
        x = SOUNDS[kind]() if opt is None else SOUNDS[kind](opt)
        i = int(t * SR); n = min(len(x), len(mix) - i)
        if n > 0:
            mix[i:i + n] += x[:n] * gain
    mix *= 0.85 / max(np.max(np.abs(mix)), 1e-9)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((mix * 32767).astype(np.int16).tobytes())


def run(*a): subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *a], check=True)


def main(scene, outdir, name):
    os.makedirs(outdir, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="reel_")
    shutil.copy(scene, tmp + "/scene.html")
    os.symlink(ROOT + "/assets", tmp + "/assets")
    ph = os.path.join(os.path.dirname(os.path.abspath(scene)), "..", "photos")  # 사진형 릴스: drafts/날짜/photos (커밋하지 않음)
    if os.path.isdir(ph):
        os.symlink(os.path.abspath(ph), tmp + "/photos")
    silent, wav = tmp + "/silent.mp4", tmp + "/sfx.wav"
    mp4 = os.path.join(outdir, name + ".mp4")
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--allow-file-access-from-files"])
        pg = b.new_page(viewport={"width": 1080, "height": 1920})
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto("file://" + tmp + "/scene.html"); pg.wait_for_timeout(600)
        if errs:
            sys.exit("장면 스크립트 오류: " + "; ".join(errs))
        dur = float(pg.evaluate("window.DURATION"))
        cues = pg.evaluate("window.CUES")
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-i", "-",
                               "-c:v", "libx264", "-crf", "19", "-pix_fmt", "yuv420p", silent], stdin=subprocess.PIPE)
        for f in range(int(dur * FPS)):
            pg.evaluate("render(%f)" % (f / FPS))
            ff.stdin.write(pg.screenshot(type="jpeg", quality=94))
        ff.stdin.close()
        if ff.wait() or errs:
            sys.exit("렌더링 실패: " + "; ".join(errs))
        b.close()
    write_audio(cues, dur, wav)
    run("-i", silent, "-i", wav, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ac", "2", "-shortest", "-movflags", "+faststart", mp4)
    run("-i", mp4, "-frames:v", "1", "-q:v", "2", os.path.join(outdir, name + "_thumbnail.jpg"))
    # 점검용: 2초 간격 모음. 저장소에 넣지 않도록 임시 폴더에 둔다
    sheet = tmp + "/contact.png"
    cols = 5; rows = int(np.ceil(np.ceil(dur / 2) / cols))
    run("-i", mp4, "-vf", "fps=1/2,scale=270:480,tile=%dx%d" % (cols, rows), "-frames:v", "1", sheet)
    print("영상:", mp4, "(%.1f초)" % dur)
    print("점검 이미지(직접 열어볼 것):", sheet)


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
