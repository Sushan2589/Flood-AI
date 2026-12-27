"""Check the public player in a browser with H.264 support."""
import sys
from playwright.sync_api import sync_playwright

base = sys.argv[1] if len(sys.argv)>1 else "https://sushan2589.github.io/Flood-AI/"
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel=sys.argv[2] if len(sys.argv)>2 else None)
    for w in [1440,390]:
        page = browser.new_page(viewport={"width":w, "height":850})
        page.goto(base)
        page.locator(".tour").click()
        page.wait_for_selector("video")
        assert page.evaluate("document.body.scrollWidth <= innerWidth")
        result = page.locator("video").evaluate("""async v=>{
          v.muted=true
          await v.play()
          v.currentTime=42
          await new Promise(resolve=>v.addEventListener('seeked', resolve, {once:true}))
          return [v.videoWidth,v.videoHeight,v.duration,v.currentTime]
        }""")
        print(w,result,flush=True)
        assert result[:2] == [1920,1080] and 60 < result[2] < 180 and result[3] >= 42
        page.close()
    browser.close()
