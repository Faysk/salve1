"""Build explicitly non-production game fixtures from existing raw catalog."""
import csv,json
from pathlib import Path
base=Path("data/games/catalog")
out=Path("public/games")
version="v1-prototype"
target=out/"catalog"/version
target.mkdir(parents=True,exist_ok=True)
wanted={
1972:["Pong"],
1985:["Super Mario Bros.","Ghosts 'n Goblins","Gauntlet","Gradius","Tetris","Commando","Ice Climber"],
2004:["Grand Theft Auto: San Andreas","Half-Life 2","World of Warcraft","Halo 2","Need for Speed: Underground 2","Counter-Strike: Source","Doom 3","Far Cry","The Sims 2","Burnout 3: Takedown","Metal Gear Solid 3: Snake Eater","Fable","Rome: Total War","Paper Mario: The Thousand-Year Door","Katamari Damacy"],
2018:["Red Dead Redemption 2","God of War","Marvel's Spider-Man","Celeste","Monster Hunter: World","Assassin's Creed Odyssey","Super Smash Bros. Ultimate","Forza Horizon 4","Detroit: Become Human","Subnautica","Dead Cells","Return of the Obra Dinn","Into the Breach","Hitman 2"],
2022:["Elden Ring","God of War Ragnarök","Horizon Forbidden West","Stray","Vampire Survivors","Cult of the Lamb","A Plague Tale: Requiem","Neon White","Tunic","Sifu","The Callisto Protocol","Pentiment"]
}
index={"version":version,"prototype":True,"years":[],"counts":{}}
for y,names in wanted.items():
    with (base/f"{y}.csv").open(encoding="utf-8") as f:raw=list(csv.DictReader(f))
    rows=[]
    for title in names:
        matches=[r for r in raw if r["title"].casefold()==title.casefold()]
        if len(matches)==1:
            r=matches[0]
            rows.append({"id":r["id"],"title":r["title"],"cover":None,"reference":"https://www.wikidata.org/wiki/"+r["id"],"tier":"fixed" if len(rows)<5 else "rotation"})
        else: print(y,title,"missing/ambiguous",len(matches))
    if y==1972:
        for r in raw:
            if not any(t["id"]==r["id"] for t in rows):
                rows.append({"id":r["id"],"title":r["title"],"cover":None,"reference":"https://www.wikidata.org/wiki/"+r["id"],"tier":"rotation"})
    if not rows:continue
    index["years"].append(y);index["counts"][str(y)]=len(rows)
    (target/f"{y}.json").write_text(json.dumps(rows,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
(out/"catalog-index.json").write_text(json.dumps(index,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(index)

