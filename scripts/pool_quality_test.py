import pathlib,threading,http.server,functools,json
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).resolve().parents[1]
cat=json.loads((root/'public/catalog.json').read_text(encoding='utf-8'))
pool=json.loads((root/'public/pool.json').read_text(encoding='utf-8'))
patch=json.loads((root/'public/media-overrides.json').read_text(encoding='utf-8'))
evidence=json.loads((root/'public/pool-evidence.json').read_text(encoding='utf-8'))
assert sum(len(v['matches']) for v in evidence.values())==3730
status=json.loads((root/'public/pool-media-status.json').read_text(encoding='utf-8'))
assert sum(map(len,status.values()))==sum(map(len,pool.values()))
assert sum(p.get('video','') is None for rows in patch.values() for p in rows.values())==sum(s=='no_recording' for y in status.values() for s in y.values())
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root/'public')))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}'
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    for w,h in [(390,844),(1280,720)]:
        page=browser.new_page(viewport={'width':w,'height':h},reduced_motion='reduce')
        page.set_default_timeout(6000);errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.route('https://**/*',lambda route:route.abort())
        page.goto(url);page.wait_for_selector('.track')
        page.wait_for_function('Object.keys(poolEvidence).length===77 && Object.keys(poolMediaStatus).length===77')
        r=page.evaluate("""()=>{let n=0;for(const y of years){for(let i=0;i<20;i++){const rows=sampleRound(y,true);if(rows.length!==10||new Set(rows.map(r=>r[2])).size!==10)throw Error('round '+y);if(rows.slice(5).some(r=>!eligibleRotation(y,r)))throw Error('unavailable '+y);n++}}return n}""")
        assert r==1540
        policy=page.evaluate("""()=>{const y=1950;roundBags.delete(y);roundYear=null;const rows=sampleRound(y,true);const preferred=rows[7][2];const eligible=data[y].slice(5).filter(r=>eligibleRotation(y,r));const seen=new Set(rows.slice(5).map(r=>r[2]));for(let i=0;i<100;i++)for(const r of sampleRound(y,true).slice(5))seen.add(r[2]);return {preferred:poolMediaStatus[y][preferred]==='title_match'&&Object.hasOwn(poolEvidence[y].matches,preferred),covered:eligible.every(r=>seen.has(r[2]))}}""")
        assert policy=={'preferred':True,'covered':True},policy
        for y in range(1950,2027):
            page.evaluate("y=>move(years.indexOf(y))",y)
            if not page.locator('#aboutYear').is_visible():page.locator('#yearDetailsLabel').click()
            if not page.locator('#poolPanel').evaluate('(e)=>e.open'):page.locator('#poolPanel summary').click()
            page.wait_for_function("document.querySelectorAll('.pool-row').length===data[years[index]].length")
            assert page.locator('.pool-evidence-link').count()==len(evidence[str(y)]['matches']),y
            if pool[str(y)]:assert str(len(status[str(y)]))+' de '+str(len(pool[str(y)])) in page.locator('#poolMediaSummary').inner_text(),y
        page.locator('#yearSelect').select_option('1996')
        page.locator('#poolSearch').fill('danca do bumbum')
        page.wait_for_function("document.querySelectorAll('.pool-row').length>0")
        assert page.get_by_role('button',name='Ver no jogo: A Dança do Bumbum — É o Tchan',exact=True).count()==1
        page.locator('#yearSelect').select_option('1952')
        page.locator('#poolSearch').fill('coimbra')
        assert page.get_by_role('button',name='Ver no jogo: April in Portugal — Les Baxter',exact=True).count()==1
        page.locator('#poolSearch').fill('')
        page.locator('#yearSelect').select_option('1950')
        page.locator('#poolSearch').fill('No fim da estrada')
        page.get_by_role('button',name='Ver no jogo: No fim da estrada — Jorge Goulart').click()
        card=page.locator('.track[data-vid="7EnICSVYZSk"]')
        assert card.locator('.play').is_disabled()
        assert 'results?search_query=' in card.locator('.links a').first.get_attribute('href')
        card.locator('.choose').click()
        assert page.locator('#year').inner_text()=='1951'
        page.locator('#prev').click()
        assert card.locator('.choose').get_attribute('aria-pressed')=='true'
        page.locator('#shuffleTracks').click()
        assert card.locator('.play').is_disabled()
        page.reload();page.wait_for_selector('.track')
        assert card.locator('.choose').get_attribute('aria-pressed')=='true'
        page.locator('#collection').click();page.locator('#transferButton').click()
        with page.expect_download() as d:page.locator('#linkbookExport').click()
        html=pathlib.Path(d.value.path()).read_text(encoding='utf-8')
        assert 'results?search_query=' in html and 'watch?v=7EnICSVYZSk' not in html
        page.locator('#closeTransfer').click();page.locator('#back').click()
        page.locator('#yearSelect').select_option('2023')
        page.evaluate("sampleRound(2023,true,'rTJSWmgbVwA');render()")
        card=page.locator('.track[data-vid="rTJSWmgbVwA"]')
        assert '5dqvZ86VJlI' in card.locator('.links a').first.get_attribute('href')
        assert 'Eu gosto assim' in card.locator('h3').inner_text()
        assert page.evaluate("data[1966].find(r=>r[2]==='Iky2ZiWeakU')[0]")=='Gina'
        assert page.evaluate("data[1992].find(r=>r[2]==='0AOVf9p9ht4')[0]")=='Set Adrift On Memory Bliss'
        assert page.evaluate("data[2010].find(r=>r[2]==='GvgJEznqtms')[0]")=='Like a G6'
        for y,id,v in [(1956,'0Uenuie_4ac','Xr0fEbOSAd0'),(1976,'S0HgyvqDWkk','USSEVeIHwYw'),(1984,'IMK8XhR4yl8','eGgMUZybUdY'),(1985,'aXJhDltzYVQ','uW1UIDYmYyI'),(1964,'otGz6hz-AXo','s61-e29Vr6Q'),(1983,'TMstTM01m28','fbPb9_KkI9I'),(2004,'xwyOQp2Zrwg','Vh2I2HabjEM')]:
            page.locator('#yearSelect').select_option(str(y))
            page.evaluate('(a)=>{sampleRound(a[0],true,a[1]);render()}',[y,id])
            c=page.locator('.track[data-vid="'+id+'"]')
            assert c.locator('.links a').first.get_attribute('href').endswith(v)
            assert c.locator('.play').is_enabled()
        page.locator('#yearSelect').select_option('1962')
        page.locator('#yearDetailsLabel').click()
        if not page.locator('#poolPanel').evaluate('(e)=>e.open'):page.locator('#poolPanel summary').click()
        page.locator('#poolSearch').fill('De Quem Estás Enamorado')
        item=page.locator('.pool-row').filter(has_text='De Quem Estás Enamorado')
        assert item.count()==1
        item.locator('summary').click()
        assert 'Faz Me Rir' in item.locator('.pool-recording-note p').inner_text()
        item.locator('button').click()
        assert page.locator('.track[data-vid="AEZEys-a8uo"] .play').is_disabled()
        page.evaluate("sampleRound(1962,true,'EmL0tp7_zE8');render()")
        assert page.locator('.track[data-vid="EmL0tp7_zE8"] .play').is_disabled()
        assert page.evaluate("data[1971].find(r=>r[2]==='b5EZudzb45U')[0]")=='A Festa do Santo Reis'
        assert page.evaluate("Object.keys(poolMediaStatus[1966]).length===data[1966].length-coreCatalog[1966].length")
        page.locator('#yearSelect').select_option('1955')
        review_id=next(id for id,s in status['1955'].items() if s=='review')
        page.evaluate("(id)=>{sampleRound(1955,true,id);render()}",review_id)
        assert page.locator('.track[data-vid="'+review_id+'"]').count()==1
        page.locator('.track[data-vid="'+review_id+'"] .choose').click()
        page.locator('#prev').click()
        assert page.locator('.track[data-vid="'+review_id+'"] .choose').get_attribute('aria-pressed')=='true'
        page.locator('#shuffleTracks').click()
        assert page.locator('.track[data-vid="'+review_id+'"]').count()==1
        assert not errors,errors
        print('PASS',w,'1540 random rounds; 77 evidence lists; placeholder exclusion, explicit selection, persistence, HTML; corrected recording and credits',flush=True)
        page.close()
    browser.close()
server.shutdown()