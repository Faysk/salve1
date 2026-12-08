from PIL import Image,ImageDraw,ImageFont
import pathlib,hashlib
root=pathlib.Path(__file__).resolve().parents[1]
public=root/'public'
source=root/'docs/social-approved.png'
assert hashlib.sha256(source.read_bytes()).hexdigest()=='0c71e87023a649a1491caaeab43c5b1851255f1b8a86da2453117bac2bb74c09'
im=Image.open(source).convert('RGB')
im.resize((1200,630),Image.Resampling.LANCZOS).save(public/'og-salve1-v32.jpg',quality=86,optimize=True,progressive=False)
# The approved vinyl/play mark, simplified for readability at 16 pixels.
navy='#09243c';cream='#fff1dc';coral='#ff573f'
def mark(size):
    scale=4; n=size*scale; out=Image.new('RGBA',(n,n));d=ImageDraw.Draw(out)
    def box(a,b,c,e):return tuple(round(x*n/100) for x in (a,b,c,e))
    d.rounded_rectangle(box(0,0,100,100),radius=round(n*.22),fill=navy)
    for r in (38,30,22):
        d.arc(box(50-r,50-r,50+r,50+r),180,278,fill=cream,width=max(1,round(n*.045)))
        d.arc(box(50-r,50-r,50+r,50+r),0,98,fill='#efb7a3',width=max(1,round(n*.045)))
    d.ellipse(box(31,31,69,69),fill=coral)
    d.polygon([(round(x*n/100),round(y*n/100)) for x,y in [(45,39),(45,61),(61,50)]],fill=cream)
    return out.resize((size,size),Image.Resampling.LANCZOS)
mark(512).save(public/'icon-512.png')
mark(192).save(public/'icon-192.png')
mark(180).convert('RGB').save(public/'apple-touch-icon.png')
mark(32).save(public/'favicon-32.png')
mark(64).save(public/'favicon.ico',sizes=[(16,16),(32,32),(48,48),(64,64)])
svg='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><rect width="100" height="100" rx="22" fill="#09243c"/><g fill="none" stroke="#fff1dc" stroke-width="4.5" stroke-linecap="round"><path d="M12 50A38 38 0 0 1 55 12.3M20 50A30 30 0 0 1 54 20.3M28 50A22 22 0 0 1 53 28.2"/></g><g fill="none" stroke="#efb7a3" stroke-width="4.5" stroke-linecap="round"><path d="M88 50A38 38 0 0 1 45 87.7M80 50A30 30 0 0 1 46 79.7M72 50A22 22 0 0 1 47 71.8"/></g><circle cx="50" cy="50" r="19" fill="#ff573f"/><path d="M45 39V61L61 50Z" fill="#fff1dc"/></svg>'
(public/'favicon.svg').write_text(svg,encoding='utf-8')
# Alternate cards share the same imagery; only a short contextual heading changes.
fontdir=pathlib.Path(r'C:\Windows\Fonts')
def font(name,size):return ImageFont.truetype(str(fontdir/name),size)
for name,lines,sub in [('trilha',['Minha trilha','sonora'],'Uma música por ano.'),('escolha',['Eu salvaria','essa música.'],'Qual é a sua escolha?')]:
    canvas=Image.new('RGB',(1200,630),'#fcf1e4')
    art=im.crop((760,0,1731,909)).resize((673,630),Image.Resampling.LANCZOS)
    canvas.paste(art,(527,0))
    d=ImageDraw.Draw(canvas)
    # Clean left side, generous breathing room.
    icon=mark(76);canvas.paste(icon,(55,58),icon)
    d.text((150,66),'Salve 1',font=font('segoeuib.ttf',55),fill=navy)
    for i,line in enumerate(lines):d.text((55,226+i*79),line,font=font('segoeuib.ttf',65),fill=navy)
    d.rounded_rectangle((56,425,172,433),radius=4,fill=coral)
    d.text((55,460),sub,font=font('segoeui.ttf',29),fill=navy)
    d.text((55,551),'salve1.faysk.dev',font=font('segoeuib.ttf',24),fill=navy)
    canvas.save(public/f'og-{name}-v32.jpg',quality=85,optimize=True,progressive=False)
for f in public.glob('og-*-v32.jpg'):print(f.name,Image.open(f).size,f.stat().st_size)