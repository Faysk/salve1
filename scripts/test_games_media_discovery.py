from discover_games_igdb_media import identities,records_for
from refresh_games_commons_media import parse
unique,ambiguous=identities()
assert len(unique)>1800 and not set(unique)&set(ambiguous)
batch=["a","b","c","d"]
u={k:{"id":"Q"+str(i+1),"year":2004,"title":k} for i,k in enumerate(batch)}
r=records_for(batch,[{"slug":"a","id":10,"name":"A","cover":{"image_id":"co123","width":264,"height":352}},{"slug":"b","id":11,"cover":None},{"slug":"c","id":12},{"slug":"c","id":13},{"slug":"d","id":14,"cover":{"image_id":"../bad"}}],u)
assert r["a"]["candidate_url"].endswith("/co123.jpg") and r["a"]["status"]=="needs_identity_and_rights_review"
assert r["b"]["status"]=="no_cover_returned" and r["c"]["status"]=="missing_or_ambiguous" and r["d"]["candidate_url"] is None
payload={"query":{"normalized":[{"from":"File:test_a.jpg","to":"File:Test a.jpg"}],"pages":[{"title":"File:Test a.jpg","categories":[{"title":"Category:Items with VRTS permission confirmed"},{"title":"Category:License review needed"}],"imageinfo":[{"mime":"image/jpeg","width":500,"height":700,"extmetadata":{"LicenseShortName":{"value":"CC BY-SA 4.0"},"Artist":{"value":"<b>Studio</b>"}}}]},{"title":"File:Missing.png","missing":True}]},"continue":{"clcontinue":"1"}}
c=parse(payload,["test_a.jpg","Missing.png"])
assert c["test_a.jpg"]["status"]=="blocked_review" and c["test_a.jpg"]["artist"]=="Studio" and c["test_a.jpg"]["category_truncated"]
assert c["Missing.png"]["status"]=="missing_or_unresolved"
print("PASS media discovery: exact slug dedup, absent/ambiguous/unsafe cover ID, Commons normalization and review flags")

