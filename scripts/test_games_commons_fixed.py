from discover_games_commons_fixed import classify,query,targets
t={"id":"Q123","year":1998,"title":'Game "Name"',"commons_pages":["https://commons.wikimedia.org/wiki/File:Existing.jpg"]}
m={"Existing.jpg":{"page":t["commons_pages"][0],"status":"license_lead"},"New.jpg":{"page":"https://commons.wikimedia.org/wiki/File:New.jpg","status":"permission_lead"},"Missing.jpg":{"status":"missing_or_unresolved"}}
r=classify(t,list(m),m)
assert len(r["results"])==2 and all(x["review_required"] for x in r["results"])
assert [x["new_to_catalog"] for x in r["results"]]==[False,True]
assert query(t)=='intitle:"Game  Name"'
ts=targets();assert len(ts)==len({r["id"] for r in ts}) and len(ts)==238
print("PASS discovery-only mapping, known/new split and fixed target coverage")

