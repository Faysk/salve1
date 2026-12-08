import json,pathlib,datetime,sys
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).resolve().parents[1]
path=root/'docs/live-decades-audit.json'
report=json.loads(path.read_text(encoding='utf-8')) if path.exists() else {'version':'0.26','environment':'Single Windows Chromium connection. Brief playback start check using official YouTube iframe. Not full-length or region-wide validation.','results':{}}
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    page=browser.new_page(viewport={'width':1440,'height':900})
    page.set_default_timeout(7000)
    page.goto('https://salve1.faysk.dev/',wait_until='domcontentloaded')
    page.wait_for_selector('.track')
    assert page.locator('meta[name=salve1-release]').get_attribute('content')=='0.26'
    for year in map(int,sys.argv[1:]):
        result={'year':year}
        try:
            page.locator('#yearSelect').select_option(str(year))
            track=page.locator('.track').filter(has=page.locator('.play:enabled')).first
            result['title']=track.locator('h3').inner_text()
            track.locator('.play').click()
            result['iframe']=track.locator('iframe').count()==1
            try:page.wait_for_function("active?.player?.getPlayerState?.()===1",timeout=6000)
            except Exception:pass
            result.update(page.evaluate("""()=>({state:active?.player?.getPlayerState?.()??null,duration:active?.player?.getDuration?.()??null,status:active?.status?.textContent??null})"""))
        except Exception as e:result['error']=str(e)[:250]
        finally:page.evaluate("()=>stopPreview()")
        report['results'][str(year)]=result
        print(json.dumps(result,ensure_ascii=True),flush=True)
    browser.close()
report['date']=datetime.datetime.now(datetime.timezone.utc).isoformat()
path.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')