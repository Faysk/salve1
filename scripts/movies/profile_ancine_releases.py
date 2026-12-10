"""Review-only ANCINE release tables: no public writes or admissions summation."""
import argparse
import collections
import csv
import hashlib
import io
import json
import re
import unicodedata
import urllib.request
from pathlib import Path

BASE = "https://www.gov.br/ancine/pt-br/oca/publicacoes/mercado-audiovisual-brasileiro/cinema/arquivos.csv/"
FILES = {
    "br": ("listagem-de-filmes-brasileiros-lancados-1995-a-2025.csv", 1995, "Certificado de Produto Brasileiro (CPB)", "Título"),
    "all": ("listagem-de-filmes-brasileiros-e-estrangeiros-lancados-2009-a-2025r.csv", 2009, "CPB/ROE", "Título da obra"),
}
MISSING = {"", "-", "ND", "N/D", "N.A.", "NA"}

def normalized(s):
    return " ".join(re.findall(r"\w+", unicodedata.normalize("NFKD", s.casefold()).encode("ascii", "ignore").decode()))

def audience(s):
    if s.upper() in MISSING or s.upper() == "#VALOR!":
        return None
    if not re.fullmatch(r"\d+|\d{1,3}(?:\.\d{3})+", s):
        raise ValueError("invalid audience")
    return int(s.replace(".", ""))

def parse(raw, source):
    _, first, id_col, title_col = FILES[source]
    header = None
    records, rejects = [], []
    notes = 0
    for i, row in enumerate(csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline=""), delimiter=";"), 1):
        row = [x.strip() for x in row]
        if row and row[0] == "Ano de Lançamento":
            header = row
            for field in [id_col, title_col, "Público acumulado", "Gênero"]:
                if field not in header:
                    raise ValueError("missing column " + field)
            continue
        if not header:
            notes += 1
            continue
        if not row or not re.fullmatch(r"\d{4}", row[0]):
            if row and row[0].isdigit():
                rejects.append({"line": i, "reason": "malformed_year"})
            else:
                notes += 1
            continue
        try:
            d = dict(zip(header, row))
            y = int(row[0])
            if not first <= y <= 2025 or not d[title_col]:
                raise ValueError("year/title")
            ident = d[id_col].strip().upper()
            if ident in MISSING:
                ident = None
            elif not re.fullmatch(r"[BE]\d{13}", ident):
                # preserve unusual raw identifier; never silently equate it to another
                ident = None
            records.append({"source": source, "line": i, "releaseYearBR": y,
                            "titleBR": d[title_col], "certificate": ident,
                            "certificateRaw": d[id_col], "audienceBR": audience(d["Público acumulado"]),
                            "audienceRaw": d["Público acumulado"],
                            "genre": d["Gênero"], "director": d.get("Direção"),
                            "nationality": d.get("Nacionalidade da obra"), "country": d.get("País(es) produtor(es) da obra"),
                            "releaseDateBR": d.get("Data de lançamento")})
        except (ValueError, KeyError) as e:
            rejects.append({"line": i, "reason": str(e)})
    if not header or not records:
        raise ValueError("unexpected schema or empty source")
    return records, rejects, notes

def reconcile(records):
    groups = collections.defaultdict(list)
    for r in records:
        if r["certificate"]:
            groups[r["certificate"]].append(r)
    shared = [g for g in groups.values() if len({r["source"] for r in g}) > 1]
    title_conflicts = sum(len({normalized(r["titleBR"]) for r in g}) > 1 for g in groups.values())
    year_conflicts = sum(len({r["releaseYearBR"] for r in g}) > 1 for g in groups.values())
    audience_conflicts = sum(len({r["audienceBR"] for r in g if r["audienceBR"] is not None}) > 1 for g in groups.values())
    # A certificate is a candidate link, not proof of global film identity.
    return {"validCertificateGroups": len(groups), "crossSourceGroups": len(shared),
            "repeatedCertificateRows": sum(len(g)-1 for g in groups.values()),
            "missingOrUnrecognizedCertificates": sum(not r["certificate"] for r in records),
            "titleVariantGroups": title_conflicts, "releaseYearVariantGroups": year_conflicts,
            "audienceVariantGroups": audience_conflicts}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--br", type=Path)
    p.add_argument("--all", type=Path)
    p.add_argument("--out", type=Path, help="Optional review JSON; no overwrite")
    a = p.parse_args()
    if a.out and "public" in a.out.resolve().parts:
        p.error("review outputs must not go into public/")
    records, profiles = [], {}
    for key, (name, *_rest) in FILES.items():
        local = getattr(a, key)
        if local:
            raw = local.read_bytes()
        else:
            req = urllib.request.Request(BASE+name+"/@@download/file", headers={"User-Agent":"Salve1 film research (https://github.com/Faysk/salve1)"})
            with urllib.request.urlopen(req, timeout=20) as res:
                raw = res.read(20_000_001)
        if len(raw) > 20_000_000:
            raise ValueError("unexpected file size")
        rows, rejects, notes = parse(raw, key)
        records.extend(rows)
        profiles[key] = {"sha256":hashlib.sha256(raw).hexdigest(), "accepted":len(rows),
                         "rejected":len(rejects), "rejectReasons":dict(collections.Counter(r["reason"] for r in rejects)),
                         "nonDataRows":notes, "missingAudience":sum(r["audienceBR"] is None for r in rows),
                         "sourceAudienceErrors":sum(r["audienceRaw"].upper() == "#VALOR!" for r in rows),
                         "uniqueValidCertificates":len({r["certificate"] for r in rows if r["certificate"]}),
                         "years":dict(sorted(collections.Counter(r["releaseYearBR"] for r in rows).items()))}
    report = {"sources":profiles,"reconciliation":reconcile(records)}
    print(json.dumps(report, ensure_ascii=True))
    if a.out:
        a.out.parent.mkdir(parents=True, exist_ok=True)
        with a.out.open("x", encoding="utf-8") as f:
            json.dump({"report":report, "records":records}, f, ensure_ascii=False, indent=2)
    return int(any(s["rejected"] for s in profiles.values()))

if __name__ == "__main__":
    raise SystemExit(main())
