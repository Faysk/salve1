import json,pathlib,datetime
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).resolve().parents[1]
report=[]
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    page=browser.new_page(viewport={'width':1440,'height':900})
    page.set_default_timeout(9000)
    page.goto('https://salve1.faysk.dev/',wait_until='domcontentloaded')
    page.wait_for_selector('.track')
    for year in (1950,1985,2026):
        result={'year':year}
        try:
            page.locator('#yearSelect').select_option(str(year))
            track=page.locator('.track').first
            result['title']=track.locator('h3').inner_text()
            track.locator('.play').click()
            result['iframe']=track.locator('iframe').count()==1
            try:page.wait_for_function("active?.player?.getPlayerState?.()===1",timeout=7000)
            except Exception:pass
            result.update(page.evaluate("""()=>({state:active?.player?.getPlayerState?.()??null,time:active?.player?.getCurrentTime?.()??null,duration:active?.player?.getDuration?.()??null,status:active?.status?.textContent??null})"""))
        except Exception as e:result['error']=str(e)[:250]
        finally:
            page.evaluate("()=>stopPreview()")
        report.append(result)
        print(json.dumps(result,ensure_ascii=True),flush=True)
    browser.close()
(root/'docs/live-player-audit.json').write_text(json.dumps({'date':datetime.datetime.now(datetime.timezone.utc).isoformat(),'environment':'Windows headless Chromium, single connection; official iframe only; brief functional sample, no audio extraction or repeated playback. State 1 means playing; does not establish full-length or region-wide availability.','results':report},ensure_ascii=False,indent=2),encoding='utf-8')