import pathlib,re
root=pathlib.Path(__file__).resolve().parents[1]/'public'
base=(root/'index.html').read_text(encoding='utf-8')
for name,title,description in [
    ('trilha','Salve 1 — Minha trilha sonora','Veja as músicas que escolhi. Monte também a sua trilha, uma música por ano.'),
    ('escolha','Salve 1 — Eu salvaria essa música','Confira a minha escolha musical. Qual você salvaria?')
]:
    s=base
    s=re.sub(r'<title>.*?</title>',f'<title>{title}</title>',s,count=1)
    for prop in ('og:title','twitter:title'):
        s=re.sub(r'(<meta (?:property|name)="'+prop+r'" content=")[^"]*',lambda m:m[1]+title,s,count=1)
    for prop in ('og:description','twitter:description','description'):
        s=re.sub(r'(<meta (?:property|name)="'+prop+r'" content=")[^"]*',lambda m:m[1]+description,s,count=1)
    s=s.replace('og-salve1-v32.jpg',f'og-{name}-v32.jpg')
    s=s.replace('rel="canonical" href="https://salve1.faysk.dev/"',f'rel="canonical" href="https://salve1.faysk.dev/{name}"')
    s=s.replace('property="og:url" content="https://salve1.faysk.dev/"',f'property="og:url" content="https://salve1.faysk.dev/{name}"')
    (root/f'{name}.html').write_text(s,encoding='utf-8')