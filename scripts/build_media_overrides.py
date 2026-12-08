import json,pathlib,re,unicodedata
root=pathlib.Path(__file__).resolve().parents[1]
base=json.loads((root/'public/catalog.json').read_text(encoding='utf-8'))
pool=json.loads((root/'public/pool.json').read_text(encoding='utf-8'))
audit=json.loads((root/'docs/expanded-media-audit.json').read_text(encoding='utf-8'))['videos']
def norm(s):return re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower())
placeholders={v for v,a in audit.items() if 'semvideonoyoutube' in norm(a.get('title','')) and norm(a.get('channel',''))=='maistocadas'}
patch={}
for y,rows in base.items():
    for r in rows+pool[y]:
        v=r[4].get('video',r[2]) if len(r)>4 and r[4] else r[2]
        if v in placeholders:
            patch.setdefault(y,{})[r[2]]={'video':None,'note':'A fonte usa um vídeo de aviso, não uma gravação. Procure a música pelo link externo.'}
for y,id,t,a in [('1966','Iky2ZiWeakU','Gina','Wayne Fontana'),('1992','0AOVf9p9ht4','Set Adrift On Memory Bliss','PM Dawn'),('2010','GvgJEznqtms','Like a G6','Far East Movement feat. The Cataracs & Dev')]:
    assert any(r[2]==id for r in base[y]+pool[y])
    patch.setdefault(y,{})[id]={'title':t,'artist':a,'note':'Título e intérprete invertidos na fonte; corrigidos com os metadados do vídeo.'}
patch.setdefault('2023',{})['rTJSWmgbVwA']={'video':'5dqvZ86VJlI','note':'O vídeo da fonte era de Gusttavo Lima. Áudio oficial de Gustavo Mioto e Mari Fernandez (Universal Music Group).'}
assert any(r[2]=='rTJSWmgbVwA' for r in base['2023']+pool['2023'])
for y,id,t,a,v,note in [
 ('1956','0Uenuie_4ac','Autumn Leaves','Roger Williams','Xr0fEbOSAd0','Vídeo anterior era Stardust de Nat King Cole. Edição publicada pela The Orchard, coletânea de hits de 1955.'),
 ('1976','S0HgyvqDWkk','Os Seus Botões','Roberto Carlos','USSEVeIHwYw','Áudio individual remasterizado publicado pela Sony BMG, gravação de 1976.'),
 ('1984','IMK8XhR4yl8','Bete Balanço','Barão Vermelho','eGgMUZybUdY','Vídeo anterior retornou HTTP 404. Áudio do álbum Maior Abandonado publicado pela Som Livre.')
]:
    assert any(r[2]==id for r in base[y]+pool[y])
    patch.setdefault(y,{})[id]={'title':t,'artist':a,'video':v,'note':note}
for y,id,t,a in [
 ('1950','9E5SdTb_4bo','Qui Nem Giló','Luiz Gonzaga'),
 ('1950','aPYy1eGZoZA','Cruising Down the River','Blue Barron'),
 ('1950','ng3XJnC8IN8','Some Enchanted Evening','Frank Sinatra'),
 ('1964','k3nfqH4YDDM','Love Me With All Your Heart','Ray Charles Singers'),
 ('1967','Mb3iPP-tHdA','A Whiter Shade of Pale','Procol Harum'),
 ('1970','uXRvmkQLyTc','Something','The Beatles'),
 ('1980','9PnXcP8ZI7M','Sailing','Christopher Cross'),
 ('1992','z-xBbn2ahnU','Barracos (Escombros)','Netinho'),
 ('1998','yR73Gcc10xc','Mal Acostumada','Ara Ketu')
]:
    assert any(r[2]==id for r in base[y]+pool[y])
    patch.setdefault(y,{})[id]={'title':t,'artist':a,'note':'Grafia ou título corrigido de acordo com os metadados da gravação; posição anual não confirmada por esta correção.'}
(root/'public/media-overrides.json').write_text(json.dumps(patch,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
print('PLACEHOLDER IDS',len(placeholders),'affected entries',sum(v.get('video','') is None for rows in patch.values() for v in rows.values()),'total corrections',sum(map(len,patch.values())))