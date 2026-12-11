import unittest
from discover_category_candidates import discover

def page(qid,title="Film",pid=1):
    return {"title":title,"pageid":pid,"pageprops":{"wikibase_item":qid}}

def fake(*responses):
    calls=[]
    def fetch(params):
        calls.append(params)
        return responses[len(calls)-1],"a"*64
    return fetch,calls

class DiscoveryTests(unittest.TestCase):
    def test_pagination(self):
        f,c=fake({"query":{"pages":[page("Q1")]},"continue":{"gcmcontinue":"next","continue":"||"}},{"query":{"pages":[page("Q2","Other",2)]}})
        r=discover(1921,3,f,lambda _:None)
        self.assertEqual(r["status"],"complete_for_category_query")
        self.assertEqual(len(r["records"]),2)
        self.assertEqual(c[1]["gcmcontinue"],"next")
    def test_partial(self):
        f,_=fake({"query":{"pages":[page("Q1")]},"continue":{"gcmcontinue":"next","continue":"||"}})
        self.assertEqual(discover(1999,1,f)["status"],"partial_category")
    def test_no_qid(self):
        f,_=fake({"query":{"pages":[page("invalid")]}})
        self.assertEqual(discover(1921,1,f)["withoutQid"],1)
    def test_duplicate_conflict(self):
        f,_=fake({"query":{"pages":[page("Q1"),page("Q1","Other",2)]}})
        with self.assertRaises(ValueError):discover(1921,1,f)
    def test_repeated_cursor(self):
        r={"continue":{"gcmcontinue":"next","continue":"||"}}
        f,_=fake(r,r)
        with self.assertRaises(ValueError):discover(1921,3,f,lambda _:None)
    def test_bounds(self):
        with self.assertRaises(ValueError):discover(1919)
        with self.assertRaises(ValueError):discover(1921,21)
if __name__=="__main__":unittest.main()
