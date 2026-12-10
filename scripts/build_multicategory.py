"""Assemble the portal and the existing public Games preview without deploying."""
import argparse,hashlib,json,shutil
from pathlib import Path
from build_games_public_preview import build
from build_shared_nav import apply as apply_shared_nav
from build_battle import apply as apply_battle
from PIL import Image,ImageDraw,ImageFont,ImageOps

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,s):p.write_text(s,encoding="utf-8",newline="\n")
def og(path):
 im=Image.new("RGB",(1200,630),"#11131a");d=ImageDraw.Draw(im)
 def font(size,bold=False):
  for name in (("arialbd.ttf","DejaVuSans-Bold.ttf") if bold else ("arial.ttf","DejaVuSans.ttf")):
   try:return ImageFont.truetype(name,size)
   except OSError:pass
  return ImageFont.load_default(size=size)
 d.text((70,53),"salve1.",font=font(54,True),fill="#f0d47a")
 d.text((70,147),"Escolha o que salvar",font=font(64,True),fill="#f8f6f1")
 d.text((72,250),"Uma escolha por ano. Uma coleção que é só sua.",font=font(32),fill="#a9aab4")
 for i,(label,bg,fg) in enumerate([("Músicas","#432c35","#f3a570"),("Games","#20323d","#8edbcf"),("Filmes","#392d4e","#d7bbff"),("Animes","#422b46","#f8b8ce")]):
  x=70+i*270;art=ImageOps.fit(Image.open(path.parent/(["music","games","movies","anime"][i]+"-art.webp")),(250,146));im.paste(art,(x,320));d.rounded_rectangle((x,460,x+250,540),radius=12,fill=bg);d.text((x+16,478),label,font=font(36,True),fill="#f8f6f1")
 im.save(path,optimize=True)
def assemble(out):
 build(out)
 p=out/"public";src=Path.cwd()/"public"/"home";home=p/"home";shutil.copytree(src,home)
 old=(p/"index.html").read_text(encoding="utf-8")
 music=p/"musicas";music.mkdir()
 old=old.replace('rel="canonical" href="https://salve1.faysk.dev/"','rel="canonical" href="https://salve1.faysk.dev/musicas/"').replace('property="og:url" content="https://salve1.faysk.dev/"','property="og:url" content="https://salve1.faysk.dev/musicas/"')
 write(music/"index.html",old)
 # Keep the original application scripts and historic share pages byte-identical.
 shutil.move(home/"index.html",p/"index.html")
 og(home/"og-home.png")
 shutil.copytree(Path.cwd()/"public"/"animes",p/"animes")
 games=p/"games"/"index.html"
 html=games.read_text(encoding="utf-8")
 assert '<a href="/">Músicas</a>' in html
 write(games,html.replace('<a href="/">Músicas</a>','<a href="/musicas/">Músicas</a>'))
 # Reflect the changed Games navigation in its own manifest.
 gp=p/"games"/"release.json";g=json.loads(gp.read_text(encoding="utf-8"));g["files"]["index.html"]=sha(games);write(gp,json.dumps(g,indent=2)+"\n")
 # Music manifest remains the baseline engine release; portal manifest covers moved and new documents.
 paths=["index.html","musicas/index.html","games/index.html","games/release.json","release.json",*[x.relative_to(p).as_posix() for x in sorted(home.iterdir())]]
 paths.extend(x.relative_to(p).as_posix() for x in sorted((p/"animes").iterdir()) if x.is_file())
 manifest={"version":"home-8-panorama","music_version":g["music_version"],"games_mode":g["mode"],"files":{name:sha(p/name) for name in paths}}
 write(p/"portal-release.json",json.dumps(manifest,indent=2)+"\n")
 apply_shared_nav(p)
 apply_battle(p)
 print("PASS assembled portal, music and Games preview",flush=True)
if __name__=="__main__":
 parser=argparse.ArgumentParser();parser.add_argument("--out",type=Path,required=True);a=parser.parse_args();assemble(a.out)
