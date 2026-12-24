import os
from playwright.sync_api import sync_playwright
D=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(D,"../../cards/2026-12-24")
os.makedirs(OUT,exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":1080,"height":1350})
    pg.goto("file://"+os.path.join(D,"photo_cards.html")); pg.wait_for_timeout(800)
    els=pg.query_selector_all(".card")
    for i,e in enumerate(els,1):
        e.screenshot(path=f"{OUT}/newwave_1224_{i:02d}.jpg",type="jpeg",quality=92)
        # overflow check
        ov=pg.evaluate("(el)=>{let r=[];el.querySelectorAll('div').forEach(d=>{if(d.scrollWidth>d.clientWidth+2||d.scrollHeight>d.clientHeight+2)r.push(d.textContent.slice(0,20))});return r}",e)
        if ov: print(i,"overflow?",ov)
    b.close()
print("done")
