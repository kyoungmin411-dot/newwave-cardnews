#!/usr/bin/env python3
"""모션그래픽 릴스 렌더러 (로컬, 크레딧 0): 장면 HTML -> 1080x1920 30fps MP4 + 효과음 + 썸네일 + 점검용 이미지

사용: python3 templates/reels/render_reel.py <scene.html> <출력폴더> <파일이름(확장자 없이)>

장면 HTML 규약 (example_voucher.html 참고)
  window.render(t)  : t초 시점의 화면을 그린다 (CSS 애니메이션 쓰지 말고 t 로만 계산)
  window.DURATION   : 전체 길이(초)
  window.CUES       : 효과음 [[초, 종류, 음량, 옵션], ...]  종류: bongo(작은 북 두 번 전환, Hz) drop(물방울, Hz) stair(계단 오르는 두 음 전환, Hz) block(블록 놓는 소리, Hz) bead(주판알, Hz) roll(또르르 전환, Hz) cork(코르크, Hz) pat(종이 묶음, Hz) glide(미끄러지는 전환, 길이) pluck(짧은 칼림바, Hz) swish(부드러운 전환, 길이) page(부드러운 종이 넘김) wood(나무 실로폰, Hz) tap(톡, Hz) knock(망치 톡톡, Hz) flip(페이지 넘기기) whoosh(길이) pop(Hz) tick(Hz) thud riser(길이)  (ding 은 써도 소리가 나지 않는다)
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


def swish(d=.5):
    """부드러운 바람 소리: 높은 잡음을 걸러 낸 조용한 전환음"""
    x = tt(d); y = rng.standard_normal(len(x))
    for n in (24, 18, 13):  # 여러 번 걸러 날카로운 고음을 없앤다
        y = np.convolve(y, np.ones(n) / n, mode="same")
    y -= np.convolve(y, np.ones(120) / 120, mode="same")  # 폰에서 안 들리는 낮은 웅웅거림도 덜어 낸다
    y /= np.max(np.abs(y))
    return y * np.sin(np.pi * x / d) ** 2 * .8


def page(_=None):
    """부드러운 종이 넘김: flip 에서 날카로운 고음을 걸러 낸 소리"""
    y = flip()
    for n in (9, 7):
        y = np.convolve(y, np.ones(n) / n, mode="same")
    return y / np.max(np.abs(y)) * .8


def wood(f=440):
    """나무 실로폰처럼 짧고 둥근 소리 (벨처럼 길게 울리지 않는다)"""
    x = tt(.28)
    return (np.sin(2 * np.pi * f * x) * np.exp(-x * 20) + .22 * np.sin(2 * np.pi * f * 3.9 * x) * np.exp(-x * 60)) * np.minimum(1, x * 350) * .8


def tap(f=260):
    """손가락으로 책상을 톡 두드리는 부드러운 소리"""
    x = tt(.16)
    return np.sin(2 * np.pi * np.cumsum(f * (1 + .5 * np.exp(-x * 70))) / SR) * np.exp(-x * 34) * np.minimum(1, x * 400) * .9


def knock(f=230):
    """나무에 망치질하는 소리: 톡톡 두 번"""
    x = tt(.5); y = np.zeros_like(x)
    for a, g in ((0, 1), (.19, .8)):
        u = np.maximum(0, x - a)
        y += (x >= a) * g * (np.sin(2 * np.pi * f * u) * np.exp(-u * 38) + .4 * np.sin(2 * np.pi * f * 2.7 * u) * np.exp(-u * 70))
    return y


def glide(d=.5):
    """미끄러지는 전환음: 잡음 없이 낮은 음이 살짝 올라갔다 사라진다"""
    x = tt(d); ph = 2 * np.pi * np.cumsum(210 + 190 * (x / d) ** 1.5) / SR
    return (np.sin(ph) + .25 * np.sin(2 * ph)) * np.sin(np.pi * x / d) ** 2 * .7


def pluck(f=330):
    """칼림바를 손끝으로 짧게 튕기는 둥근 소리 (울림을 짧게 끊어 벨처럼 들리지 않는다)"""
    x = tt(.32)
    return (np.sin(2 * np.pi * f * x) * np.exp(-x * 15) + .3 * np.sin(4 * np.pi * f * x) * np.exp(-x * 28)) * np.minimum(1, x * 300) * np.minimum(1, (.32 - x) * 25) * .85


def roll(f=262):
    """둥근 음 세 개가 또르르 구르는 전환음 (잡음 없음)"""
    x = tt(.5); y = np.zeros_like(x)
    for a, m, g in ((0, 1, .7), (.09, 1.25, .85), (.18, 1.5, 1)):
        u = np.maximum(0, x - a)
        y += (x >= a) * g * np.sin(2 * np.pi * f * m * u) * np.exp(-u * 17) * np.minimum(1, u * 250)
    return y * np.minimum(1, (.5 - x) * 20) * .7


def cork(f=300):
    """코르크 마개가 빠지는 듯한 짧고 둥근 소리"""
    x = tt(.18)
    return np.sin(2 * np.pi * np.cumsum(f * (1 + .7 * np.minimum(1, x / .05))) / SR) * np.exp(-x * 26) * np.minimum(1, x * 350) * np.minimum(1, (.18 - x) * 40) * .9


def pat(f=150):
    """두툼한 종이 묶음이 내려앉는 소리: 낮은 음 + 고음을 걸러 낸 짧은 종이 소리"""
    x = tt(.3); n = rng.standard_normal(len(x))
    for k in (40, 30, 22):
        n = np.convolve(n, np.ones(k) / k, mode="same")
    n /= np.max(np.abs(n))
    return (np.sin(2 * np.pi * np.cumsum(f * (1 + .6 * np.exp(-x * 40))) / SR) * np.exp(-x * 20) + .5 * n * np.exp(-x * 45)) * np.minimum(1, x * 400) * np.minimum(1, (.3 - x) * 30)


def stair(f=294):
    """계단을 한 칸 오르듯 둥근 음 두 개가 이어지는 전환음 (잡음 없음)"""
    x = tt(.46); y = np.zeros_like(x)
    for a, m, g in ((0, 1, .8), (.14, 1.335, 1)):
        u = np.maximum(0, x - a)
        y += (x >= a) * g * (np.sin(2 * np.pi * f * m * u) + .18 * np.sin(4 * np.pi * f * m * u)) * np.exp(-u * 13) * np.minimum(1, u * 140)
    return y * np.minimum(1, (.46 - x) * 18) * .7


def block(f=190):
    """나무 블록을 내려놓는 낮고 둥근 소리"""
    x = tt(.24)
    return (np.sin(2 * np.pi * np.cumsum(f * (1 + .35 * np.exp(-x * 55))) / SR) * np.exp(-x * 24) + .3 * np.sin(2 * np.pi * f * 2.4 * x) * np.exp(-x * 55)) * np.minimum(1, x * 350) * np.minimum(1, (.24 - x) * 30)


def bead(f=440):
    """주판알을 하나 옮기는 짧은 소리"""
    x = tt(.12)
    return (np.sin(2 * np.pi * f * x) * np.exp(-x * 42) + .25 * np.sin(2 * np.pi * f * 2.7 * x) * np.exp(-x * 90)) * np.minimum(1, x * 400) * np.minimum(1, (.12 - x) * 50) * .9


def bongo(f=180):
    """작은 북을 손으로 두 번 두드리는 둥근 전환음 (잡음 없음)"""
    x = tt(.42); y = np.zeros_like(x)
    for a, m, g in ((0, 1, .8), (.13, 1.4, 1)):
        u = np.maximum(0, x - a)
        y += (x >= a) * g * np.sin(2 * np.pi * np.cumsum(f * m * (1 + .3 * np.exp(-u * 45)) * (x >= a)) / SR) * np.exp(-u * 19) * np.minimum(1, u * 300)
    return y * np.minimum(1, (.42 - x) * 20) * .8


def drop(f=370):
    """물방울이 톡 떨어지는 짧고 둥근 소리"""
    x = tt(.16)
    return np.sin(2 * np.pi * np.cumsum(f * (1 + .55 * np.minimum(1, x / .07) ** 2)) / SR) * np.exp(-x * 28) * np.minimum(1, x * 300) * np.minimum(1, (.16 - x) * 40) * .9


SOUNDS = dict(bongo=bongo, drop=drop, stair=stair, block=block, bead=bead, roll=roll, cork=cork, pat=pat, glide=glide, pluck=pluck, swish=swish, page=page, wood=wood, tap=tap, knock=knock, flip=flip, whoosh=whoosh, pop=pop, tick=tick, ding=ding, thud=thud, riser=riser)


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
        b = p.chromium.launch(args=["--allow-file-access-from-files", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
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
