from discover_games_commons_categories import categories
def statement(value,rank="normal"):return {"rank":rank,"mainsnak":{"datavalue":{"value":value}}}
e={"claims":{"P373":[statement("Q*Bert"),statement("Wrong","deprecated"),statement("A|B"),statement(""),statement("Category:Other")]},"sitelinks":{"commonswiki":{"title":"Category:Q*Bert"}}}
assert categories(e)==[{"category":"Category:Other","relationship":"P373"},{"category":"Category:Q*Bert","relationship":"P373"}]
assert categories({"sitelinks":{"commonswiki":{"title":"File:Unrelated.jpg"}}})==[]
assert categories({})==[]
assert categories({"sitelinks":{"commonswiki":{"title":"Category:Game"}}})==[{"category":"Category:Game","relationship":"commonswiki"}]
print("PASS exact entity category extraction, deprecated/unsafe links excluded")

