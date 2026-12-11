import json
from pathlib import Path
coverage=json.loads(Path('data/games/curation/media-coverage.json').read_text(encoding='utf-8'))
expected=coverage['totals']['fixed']-coverage['totals']['fixed_with_nonlogo']
from discover_games_rawg_media import assess,targets
t={"id":"Q123","title":"Game: Example","year":1998,"role":"fixed","flags":[]}
def row(id=1,name="Game Example",released="1998-01-01",url="https://media.rawg.io/media/games/a.jpg"):
 return {"id":id,"name":name,"slug":"game-example-"+str(id),"released":released,"background_image":url}
assert assess(t,[row()])["status"]=="exact_candidate_review"
assert assess(t,[row(),row(id=2)])["status"]=="ambiguous_identity"
assert assess(t,[row(released="2020-01-01")])["status"]=="no_exact_match"
assert assess(t,[row(name="Game Example Remastered")])["status"]=="no_exact_match"
assert assess(t,[row(url="https://media.rawg.io.evil.example/a.jpg")])["status"]=="no_image"
assert assess(t,[row(url="https://media.rawg.io/a.jpg?key=secret")])["status"]=="no_image"
assert assess(t,[row()])["selected_candidate"]["image_kind"]=="background_art_unclassified"
queue=targets();assert len({r["id"] for r in queue})==len(queue);assert sum(r["role"]=="fixed" for r in queue)==expected
print("PASS RAWG dry-run mapping, edition/year mismatch, ambiguity, URL rejection and fixed priority")

