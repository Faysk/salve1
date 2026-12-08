import json,pathlib,urllib.request,urllib.parse,io
from html.parser import HTMLParser
from PIL import Image
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).resolve().parents[1]
origin='https://salve1.faysk.dev'
class Meta(HTMLParser):
    def __init__(self):super().__init__();self.tags={}
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='meta' and (key:=a.get('property',a.get('name'))):self.tags[key]=a.get('content')
report=[]
for ua in ['WhatsApp/2.24.20.78','facebookexternalhit/1.1','Twitterbot/1.0','TelegramBot (like TwitterBot)']:
    for path,kind in [('/','salve1'),('/trilha','trilha'),('/escolha','escolha')]:
        with urllib.request.urlopen(urllib.request.Request(origin+path,headers={'User-Agent':ua}),timeout=10) as r:
            parser=Meta();parser.feed(r.read().decode('utf-8'));assert r.status==200
        tags=parser.tags
        assert tags['og:image']==origin+'/og-'+kind+'-v32.jpg',(ua,path,tags)
        assert tags['og:image:width']=='1200' and tags['og:image:height']=='630'
        assert tags['twitter:card']=='summary_large_image'
        with urllib.request.urlopen(urllib.request.Request(tags['og:image'],headers={'User-Agent':ua}),timeout=10) as r:
            b=r.read();assert r.status==200 and r.headers.get_content_type()=='image/jpeg'
        assert Image.open(io.BytesIO(b)).size==(1200,630)
        report.append({'agent':ua,'path':path,'title':tags['og:title'],'image_bytes':len(b)})
        print('PASS',ua,path,len(b),flush=True)
cat=json.loads((root/'public/catalog.json').read_text(encoding='utf-8'))
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True);page=browser.new_page(viewport={'width':390,'height':844})
    page.set_default_timeout(10000);page.route('https://**/*',lambda route:route.continue_() if route.request.url.startswith(origin+'/') else route.abort())
    for name,m in [('escolha',{'1950':cat['1950'][0][2]}),('trilha',{'1950':cat['1950'][0][2],'2026':cat['2026'][0][2]})]:
        link=origin+'/'+name+'.html#mix='+urllib.parse.quote(','.join(y+':'+id for y,id in m.items()),safe='')
        page.goto(link);page.wait_for_selector('#shareDialog[open]')
        assert page.locator('.mix-row').count()==len(m) and page.evaluate("localStorage.getItem('salve1:v2')")=='{}'
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        print('PASS live guest',name,page.url.split('#')[0],flush=True)
    browser.close()
(root/'docs/social-live-audit.json').write_text(json.dumps({'version':'0.32','checks':report,'limitation':'Simulated crawler user agents; no actual messaging or social app preview.'},ensure_ascii=False,indent=2),encoding='utf-8')