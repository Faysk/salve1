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
(root/'public/media-overrides.json').write_text(json.dumps(patch,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
print('PLACEHOLDER IDS',len(placeholders),'affected entries',sum(v.get('video','') is None for rows in patch.values() for v in rows.values()),'total corrections',sum(map(len,patch.values())))