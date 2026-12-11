"""Offline regression fixtures for the cross-batch identity gate."""
import unittest
from copy import deepcopy
from validate_identity_batch import validate

def row(lid="film-1982-new",qid="Q2",status="candidate_review",year=1982):
    return {"localId":lid,"qid":qid,"status":status,"expectedYear":year,
            "releaseYears":[year],"classIds":["Q11424"]}

def report(*rows):
    return {"records":list(rows),"batches":[{"responseSHA256":"a"*64}]}

class BatchTests(unittest.TestCase):
    def setUp(self):
        self.seeds=[{"localId":"film-1982-new","year":1982}]
        self.previous=[report(row("film-1981-old","Q1",year=1981))]
    def test_candidate(self):
        self.assertEqual(validate(self.seeds,[report(row())],self.previous)["count"],1)
    def test_retry_resolves(self):
        self.assertEqual(validate(self.seeds,[report(row(qid=None,status="unresolved_article")),report(row())],self.previous)["records"][0]["qid"],"Q2")
    def test_cross_batch_duplicate(self):
        with self.assertRaises(ValueError):validate(self.seeds,[report(row(qid="Q1"))],self.previous)
    def test_conflicting_retry(self):
        with self.assertRaises(ValueError):validate(self.seeds,[report(row()),report(row(qid="Q3"))],self.previous)
    def test_incomplete(self):
        with self.assertRaises(ValueError):validate(self.seeds,[report()],self.previous)
    def test_wrong_year(self):
        r=row();r["releaseYears"]=[1983]
        with self.assertRaises(ValueError):validate(self.seeds,[report(r)],self.previous)
    def test_anime_film_class(self):
        r=row();r["classIds"]=["Q20650540"]
        self.assertEqual(validate(self.seeds,[report(r)],self.previous)["count"],1)
    def test_nonfilm_class(self):
        r=row();r["classIds"]=["Q5"]
        with self.assertRaises(ValueError):validate(self.seeds,[report(r)],self.previous)
    def test_unexpected_identity(self):
        with self.assertRaises(ValueError):validate(self.seeds,[report(row(lid="film-other"))],self.previous)
if __name__=="__main__":unittest.main()
