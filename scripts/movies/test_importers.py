"""Offline fixture tests for both ANCINE importers."""
import csv, io, unittest
import profile_ancine as h
import profile_ancine_releases as r

def blob(rows):
    buf=io.StringIO(newline="")
    csv.writer(buf,delimiter=";").writerows(rows)
    return buf.getvalue().encode("utf-8-sig")

def releases(source, rows):
    _,_,idcol,title=r.FILES[source]
    return r.parse(blob([["Title"],["Ano de Lançamento",idcol,title,"Público acumulado","Gênero","Direção"],*rows,["Notes"]]),source)

class Tests(unittest.TestCase):
    def test_historical(self):
        row=["1","Filme; A","Dir","Prod","SP","1976","1976","1.234.567"]
        good,bad=h.parse(blob([h.HEAD,row,row]))
        self.assertEqual(len(bad),1)
        self.assertEqual(good[0]["audienceBR"],1234567)
        self.assertEqual(good[0]["titleBR"],"Filme; A")
    def test_empty(self):
        with self.assertRaises(ValueError): h.parse(blob([["junk"]]))
        with self.assertRaises(ValueError): r.parse(blob([["junk"]]),"br")
    def test_both_layouts(self):
        for source in ("br","all"):
            rows,bad,_=releases(source,[
              ["2010","B0000000000001","A","1.234","Ficção","D"],
              ["2010","B0000000000002","B","#VALOR!","Ficção","D"],
              ["2010","B0000000000003","C","ND","Ficção","D"]])
            self.assertEqual(bad,[])
            self.assertEqual([x["audienceBR"] for x in rows],[1234,None,None])
            self.assertEqual(rows[1]["audienceRaw"],"#VALOR!")
            self.assertEqual(rows[0]["certificate"],"B0000000000001")
    def test_bad_values(self):
        rows,bad,_=releases("br",[
          ["2010","???","A","10","Ficção","D"],
          ["2010","B0000000000002","B","1,5","Ficção","D"]])
        self.assertIsNone(rows[0]["certificate"])
        self.assertEqual(rows[0]["certificateRaw"],"???")
        self.assertEqual(len(bad),1)
    def test_conflicts(self):
        a,_,_=releases("br",[["2010","B0000000000001","A","100","Ficção","D"],["2010","B0000000000002","A","200","Ficção","D"]])
        b,_,_=releases("all",[["2011","B0000000000001","B","300","Ficção","D"]])
        p=r.reconcile(a+b)
        for key in ["crossSourceGroups","repeatedCertificateRows","titleVariantGroups","releaseYearVariantGroups","audienceVariantGroups"]:
            self.assertEqual(p[key],1)
        self.assertEqual(p["validCertificateGroups"],2)
    def test_normalization(self):
        self.assertEqual(r.normalized("À Espera de um Milagre!"),"a espera de um milagre")

if __name__=="__main__": unittest.main()
