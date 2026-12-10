"""Build the original Games social preview. No third-party artwork."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import os
W,H=1200,630
im=Image.new("RGB",(W,H));px=im.load()
for y in range(H):
 for x in range(W):
  k=max(0,1-((x-1000)**2+(y-120)**2)**.5/920)
  px[x,y]=(int(11+14*k),int(14+28*k),int(22+20*k))
d=ImageDraw.Draw(im);green="#b9ff7b";ink="#f7f8ff";muted="#a9b5c8"
fontroot=Path(os.environ["WINDIR"])/"Fonts"
def font(size,bold=True):
 return ImageFont.truetype(str(fontroot/("segoeuib.ttf" if bold else "segoeui.ttf")),size)
for x in range(0,W,60):d.line((x,0,x,H),fill="#202a33")
for y in range(0,H,60):d.line((0,y,W,y),fill="#202a33")
d.rounded_rectangle((62,54,132,124),radius=17,fill=green)
d.rounded_rectangle((76,77,118,101),radius=11,outline="#101a0c",width=3)
d.line((87,82,87,96),fill="#101a0c",width=3);d.line((80,89,94,89),fill="#101a0c",width=3)
d.ellipse((101,83,106,88),fill="#101a0c");d.ellipse((109,91,114,96),fill="#101a0c")
d.text((149,56),"Salve 1.",font=font(44),fill=ink)
d.text((65,188),"GAMES",font=font(110),fill=ink)
d.text((69,329),"1972  /  2026",font=font(48),fill=green)
d.text((70,408),"Uma escolha por ano.",font=font(34),fill=ink)
d.text((70,458),"Qual jogo voc\u00ea salvaria?",font=font(30,False),fill=muted)
for i,(c,y) in enumerate([("#ffcb83","1970"),("#ffb1d6","1980"),("#b4c6ff","1990"),("#91f4df","2000"),("#d1bbff","2010"),("#b9ff7b","2020")]):
 x=790+(i%2)*166;top=78+(i//2)*151
 d.rounded_rectangle((x,top,x+148,top+131),radius=18,fill="#19232d",outline=c,width=2)
 d.text((x+15,top+20),y,font=font(34),fill=c)
 d.line((x+16,top+88,x+132,top+88),fill=c,width=4)
d.line((66,550,1133,550),fill="#394451",width=2)
d.text((70,568),"salve1.faysk.dev/games",font=font(25),fill=green)
im.save("public/games/og-games.png",optimize=True)
print("Generated original social preview",im.size,Path("public/games/og-games.png").stat().st_size)

