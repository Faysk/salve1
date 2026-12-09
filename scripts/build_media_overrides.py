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
# Explicitly reviewed credit/title variants; identity is year + original ID.
for y,id,t,a in [
 ('1954','8czNUd1cx5Q','Sh-Boom','The Crew Cuts'),
 ('1955','TFdd7vGl2KA','Mister Sandman','The Four Aces'),
 ('1957','DYYkJ0kwNss','Banana Boat (Day-O)','Harry Belafonte'),
 ('1969','mjZtRAoITP0','You\'ve Made Me So Very Happy','Blood, Sweat & Tears'),
 ('1971','-ggFIeg5u1M','Me and Bobby McGee','Janis Joplin'),
 ('1975','E7zmRvhFEYo','You\'re the First, the Last, My Everything','Barry White'),
 ('1984','nKVPpa-ow8c','Eva','Radio Taxi'),
 ('2005','6-Cogvcs87c','Amor Demais','Edson & Hudson'),
 ('2009','hInemT7ofII','Down','Jay Sean feat. Lil Wayne'),
 ('2022','D-HLUqfp2Wc','Nem Namorado e Nem Ficante','Israel & Rodolffo, Maiara & Maraisa'),
 ('2025','aCP-5pzJq9A','A Noite','Gusttavo Lima'),
 ('2025','n5wxZ_OBUXk','Coração Partido','Grupo Menos é Mais')
]:
    assert any(r[2]==id for r in base[y]+pool[y])
    patch.setdefault(y,{})[id]={'title':t,'artist':a,'note':'Título ou crédito normalizado conforme os metadados; a posição anual e a edição exata não foram confirmadas por esta correção.'}
# A source video with unrelated generic title cannot be identified as the requested recording.
patch.setdefault('1962',{})['WCfnFpvf_7U']={'video':None,'note':'O vídeo da fonte é identificado como Meu Filme, sem confirmação de Las secretarias por Harold Nicholas. Mantida a busca externa.'}
assert any(r[2]=='WCfnFpvf_7U' for r in pool['1962'])
for y,id,t,a,v,note in [
 ('1985','aXJhDltzYVQ','Purple Rain','Prince & The Revolution','uW1UIDYmYyI','A fonte inverteu título e artista e apontou para Let\'s Go Crazy. Substituído por vídeo do canal oficial de Prince.'),
 ('1964','otGz6hz-AXo','The Girl From Ipanema','Stan Getz & Astrud Gilberto','s61-e29Vr6Q','Vídeo oficial de Stan Getz com Astrud Gilberto; a edição exata da parada não foi confirmada.')
]:
    assert any(r[2]==id for r in pool[y])
    patch.setdefault(y,{})[id]={'title':t,'artist':a,'video':v,'note':note}
for y,id,t,a in [
 ('1952','pwF_rLKeN_M','April in Portugal','Les Baxter'),
 ('1953','Cc0TTrTIMi8','Terry\'s Theme','Frank Chacksfield'),
 ('1965','rG2DJwrtkLs','Michael (Row the Boat Ashore)','Trini Lopez'),
 ('1966','pBmWxXcv-Bo','Primeiro Amor','Renato e Seus Blue Caps'),
 ('1994','r0H3-0U-jvU','Shoop','Salt-N-Pepa'),
 ('1996','IfwqAqd94iE','A Dança do Bumbum','É o Tchan'),
 ('1997','9rWdDlaNRu4','Minha Gioconda','Chrystian & Ralf feat. Agnaldo Rayol')
]:
    assert any(r[2]==id for r in pool[y])
    patch.setdefault(y,{})[id]={'title':t,'artist':a,'note':'Título ou crédito normalizado conforme os metadados; a posição anual e a edição exata não foram confirmadas por esta correção.'}
# v0.33: credit variants and two verified replacement videos.
for y,id,t,a in [
 ('1955','tdPaxriToHE','Adeus Querido','Ângela Maria'),
 ('1959','Cw1wNt3ALOk','Come Prima','Umberto Marcato'),
 ('1963','YAGHI13lCqI','Babysitter Boogie','Ralf Bendix'),
 ('1969','bxmvPpmHi4s','As Flores do Jardim de Nossa Casa','Roberto Carlos'),
 ('1972','bJ5Fjtyd08A','Vou Tirar Você Desse Lugar','Odair José'),
 ('1976','pYWiBZlK_VE','More, More, More','Andrea True Connection'),
 ('1984','3oKC-XZN7L4','Say Say Say','Paul McCartney and Michael Jackson'),
 ('1987','Ql1A2rfBRxY','Sábado','José Augusto'),
 ('1987','fnjEzlmGTvk','Me Perdoe Poeta','Leci Brandão'),
 ('2003','OUpyl83-OOo','Tua Sombra em Meu Caminho','Leonardo'),
 ('2006','sYCTbb3Wn4U','Seu Amor É Tudo o Que Eu Quero','Guilherme e Santiago'),
 ('2009','IjEUs54tevw','Love Sex Magic','Ciara feat. Justin Timberlake'),
 ('2022','MUQdLEBUQlQ','Só Não Marca Nóis','Luccas Fernandes, Guilherme e Benuto'),
 ('2024','TvgHPioJqAY','Entregador de Flor','Diego & Victor Hugo')
]:
    assert any(r[2]==id for r in pool[y]),(y,id)
    patch.setdefault(y,{})[id]={'title':t,'artist':a,'note':'Título ou crédito normalizado conforme os metadados; posição anual e edição exata não confirmadas.'}
for y,id,v,note in [
 ('1983','TMstTM01m28','fbPb9_KkI9I','O vídeo anterior era Puttin on the Ritz, de Taco. Substituído pelo áudio oficial de Patti Austin com James Ingram, publicado por Craft Recordings.'),
 ('2004','xwyOQp2Zrwg','Vh2I2HabjEM','O vídeo anterior era My Band, de D12. Substituído pelo clipe oficial de My Place, de Nelly com Jaheim.')
]:
    assert any(r[2]==id for r in pool[y]),(y,id)
    patch.setdefault(y,{})[id]={'video':v,'note':note}
# v0.34: reviewed title variants; preserve the original selection IDs.
for y,id,t,a in [
 ('1951','KliUUMShTGI','Rio de Janeiro','Dalva de Oliveira'),
 ('1951','FJbj5jAwI1A','Tennessee Waltz','Patti Page'),
 ('1965','pDBK9Wb9-jQ','Isabelle','Charles Aznavour'),
 ('1965','unMdQcqsdqA','Meu Bem Lollipop (My Boy Lollipop)','Wanderléa'),
 ('1967','g2lwNQCQ_Qg','Garota do Roberto','Waldirene'),
 ('1967','b7mdTMXfcv8','Não Presto Mas Te Amo','Demétrius'),
 ('1970','ZO3g5hMX0Iw','Paixão de Um Homem','Waldick Soriano'),
 ('1971','b5EZudzb45U','A Festa do Santo Reis','Tim Maia'),
 ('1975','PyzrT7Rcm70',"I'll Be Holding On",'Al Downing'),
 ('1975','qxLS_r_Ahsk','Filho da Véia','Luiz Américo'),
 ('1979','ydczMo1z8Rg','Toda Menina Baiana','Gilberto Gil'),
 ('1987','IXdtTwx5hwM','You Got It All','The Jets'),
 ('1995','pxlO6h5Tamc','Demorou Para Abalar','Grupo Pirraça'),
 ('1996','qaFh3apgyKQ','Felicidade Saudade de Você','Zezé Di Camargo & Luciano'),
 ('2000','cpp69ghR1IM','Şımarık','Tarkan'),
 ('2010','QmavRQnV_bc','Famosa (Billionaire)','Claudia Leitte'),
 ('2021','Iogt8_afP5w','1 Hora e Meia','Zezé Di Camargo & Luciano'),
 ('2022','yLoojM5UooE','Postadores de Mentira','Pixote'),
 ('2025','6lRcuB9xCKI','Metamorfose Ambulante / Ana Julia','Michel Teló')
]:
    assert any(r[2]==id for r in pool[y]),(y,id)
    patch.setdefault(y,{})[id]={'title':t,'artist':a,'note':'Variante de título ou crédito conforme metadados. O vídeo pode ser ao vivo, regravado ou de outra edição; ano e gravação exata não confirmados.'}
for y,id,note in [
 ('1962','AEZEys-a8uo','O vídeo da fonte é Faz Me Rir, não De Quem Estás Enamorado. Mantida busca externa.'),
 ('1962','EmL0tp7_zE8','A fonte aponta para um álbum completo, não para a faixa isolada. Mantida busca externa.')
]:
    assert any(r[2]==id for r in pool[y]),(y,id)
    patch.setdefault(y,{})[id]={'video':None,'note':note}
# v0.35: confirmed title variants; preserve the selection identities.
for y,id,t,a in [
 ('1951','kp2CU6x3Ewk','Aladim','Isaura Garcia'),
 ('1956','A5FETSuHHcw','Ventura Distante','Carlos Gonzaga'),
 ('1956','5LfAoz4bGjo','Tomo y Obligo','Albertinho Fortuna'),
 ('1965','5YvYOaSIGpw','Carro do Papai','Ed Wilson'),
 ('1971','N9N1ymZObCg','É Impossível Acreditar Que Perdi Você','Márcio Greyck'),
 ('1974','DUM0BbrdwTE','Disritmia','Martinho da Vila'),
 ('1978','xjt9Naoh4is',"I'm Sagittarius",'Roberta Kelly'),
 ('2011','JVHaN0FGFEc',"I'm Into You",'Jennifer Lopez feat. Lil Wayne'),
 ('2022','zhaTkKdovgM','50%','Naiara Azevedo feat. Marília Mendonça')
]:
    assert any(r[2]==id for r in pool[y]),(y,id)
    patch.setdefault(y,{})[id]={'title':t,'artist':a,'note':'Variante de título ou crédito conforme metadados. O vídeo pode ser ao vivo ou de outra edição; ano e gravação exata não confirmados.'}
(root/'public/media-overrides.json').write_text(json.dumps(patch,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
print('PLACEHOLDER IDS',len(placeholders),'affected entries',sum(v.get('video','') is None for rows in patch.values() for v in rows.values()),'total corrections',sum(map(len,patch.values())))