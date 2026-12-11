"""Offline identity and media review fixtures."""
import unittest
from resolve_seed_identities import review, values

def claim(value,rank="normal"):
    return {"rank":rank,"mainsnak":{"snaktype":"value","datavalue":{"value":value}}}

def entity(years,classes=("Q11424",)):
    return {"id":"Q123","claims":{"P31":[claim({"id":c}) for c in classes],
            "P577":[claim({"time":f"+{y}-01-01T00:00:00Z","precision":p},r) for y,p,r in years],
            "P3383":[claim("Poster.jpg")]}}

class ReviewTests(unittest.TestCase):
    seed={"localId":"film-1999-test","year":1999,"article":"Test (1999 film)"}
    def test_matching_year_is_candidate_only(self):
        r=review(self.seed,entity([(1999,9,"normal"),(2000,11,"normal")]))
        self.assertEqual(r["status"],"candidate_review")
        self.assertEqual(r["posterStatus"],"not_reviewed")
        self.assertEqual(r["releaseYears"],[1999,2000])
    def test_earlier_date(self):
        self.assertEqual(review(self.seed,entity([(1997,11,"normal"),(1999,11,"normal")]))["status"],"earlier_date_review")
    def test_deprecated_and_coarse_dates(self):
        r=review(self.seed,entity([(1990,8,"normal"),(1998,11,"deprecated"),(1999,9,"normal")]))
        self.assertEqual(r["releaseYears"],[1999])
    def test_wrong_year(self):
        self.assertEqual(review(self.seed,entity([(1998,11,"normal")]))["status"],"year_conflict")
    def test_animated_film_class(self):
        self.assertEqual(review(self.seed,entity([(1999,11,"normal")],("Q202866",)))["status"],"candidate_review")
    def test_nonfilm_class(self):
        self.assertEqual(review(self.seed,entity([(1999,11,"normal")],("Q5",)))["status"],"class_review")
    def test_absent_claim(self):
        self.assertEqual(values({"claims":{"P345":[{"mainsnak":{"snaktype":"novalue"}}]}},"P345"),[])
if __name__=="__main__":unittest.main()
