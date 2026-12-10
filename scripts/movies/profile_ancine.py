"""Download and profile ANCINE's ranked Brazilian-film CSV; review only."""
import argparse
import collections
import csv
import hashlib
import io
import json
import re
import urllib.request
from pathlib import Path

SOURCE = "https://www.gov.br/ancine/pt-br/oca/publicacoes/mercado-audiovisual-brasileiro/cinema/arquivos.csv/listagem-de-filmes-brasileiros-com-mais-de-500-000-espectadores-1970-a-2025.csv/@@download/file"
HEAD = ["#", "Título da obra", "Direção", "Empresa Produtora", "UF", "Estreia", "Ano de Lançamento", "Público"]

def parse(raw):
    rows = csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline=""), delimiter=";")
    found_header = False
    records, rejects, seen = [], [], set()
    for row in rows:
        row = [x.strip() for x in row]
        if row[:8] == HEAD:
            found_header = True
            continue
        if not found_header or not row or not row[0].isdigit():
            continue
        rank = int(row[0])
        if len(row) < 8 or not row[1] or not re.fullmatch(r"\d{4}", row[6]) or not re.fullmatch(r"\d{1,3}(?:\.\d{3})+|\d+", row[7]):
            rejects.append({"rank": rank, "reason": "invalid_fields"})
            continue
        year, audience = int(row[6]), int(row[7].replace(".", ""))
        if not 1970 <= year <= 2025 or audience < 500000 or rank in seen:
            rejects.append({"rank": rank, "reason": "range_or_duplicate_rank"})
            continue
        seen.add(rank)
        records.append({"sourceRank": rank, "titleBR": row[1], "director": row[2],
                        "releaseYearBR": year, "audienceBR": audience, "source": "ancine-br-500k-1970-2025",
                        "identityStatus": "unmatched"})
    if not found_header or not records:
        raise ValueError("Unexpected source schema or empty data")
    return records, rejects

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input", type=Path, help="Local CSV instead of network")
    p.add_argument("--out", type=Path, required=True, help="Review JSON outside public/")
    a = p.parse_args()
    if "public" in a.out.resolve().parts:
        p.error("Review data must not be written to public/")
    if a.input:
        raw = a.input.read_bytes()
    else:
        req = urllib.request.Request(SOURCE, headers={"User-Agent": "Salve1 film research (https://github.com/Faysk/salve1)"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read(20_000_001)
        if len(raw) > 20_000_000:
            raise ValueError("Unexpected source size")
    records, rejects = parse(raw)
    result = {"source": SOURCE, "sha256": hashlib.sha256(raw).hexdigest(),
              "bytes": len(raw), "accepted": len(records), "rejected": rejects,
              "countsByBrazilReleaseYear": dict(sorted(collections.Counter(r["releaseYearBR"] for r in records).items())),
              "records": records}
    a.out.parent.mkdir(parents=True, exist_ok=True)
    with a.out.open("x", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(json.dumps({k:v for k,v in result.items() if k != "records"}, ensure_ascii=False))
    return 1 if rejects else 0

if __name__ == "__main__":
    raise SystemExit(main())
