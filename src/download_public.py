"""Download the public sources once (polite: neutral User-Agent, >= 1 s between calls, disk cache in data/raw/).
Run from the repository root:  python src/download_public.py

Sources (read on 2026-11-26):
  * OULAD - Open University Learning Analytics Dataset (UCI id 349, CC BY 4.0): learning events, the main source.
  * Mon Compte Formation, formations engagées (Caisse des Dépôts, Licence Ouverte v2.0): French training market context.
    Only server-side aggregates are requested (year x delivery mode, year x training domain): no row-level export.
  * Eurostat Adult Education Survey trng_aes_100 (2022): participation in education and training, France vs EU27.
  * Nager.Date public holidays, United Kingdom 2013-2015: flags holiday weeks in the OULAD calendar.
Outputs: data/raw/oulad/*.csv (not pushed, 450 MB) and small derived tables in data/public/ (pushed).
"""
from __future__ import annotations

import io
import json
import sys
import zipfile
from urllib.parse import urlencode

import pandas as pd

from common import PUBLIC, RAW, polite_get

sys.stdout.reconfigure(encoding="utf-8")
OULAD_URL = "https://archive.ics.uci.edu/static/public/349/open+university+learning+analytics+dataset.zip"
CPF = "https://opendata.caissedesdepots.fr/api/explore/v2.1/catalog/datasets/moncompteformation_formations_engagees/exports/json"
EUROSTAT = ("https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/trng_aes_100"
            "?geo=FR&geo=EU27_2020&sex=T&age=Y25-64&lastTimePeriod=1")
HOLIDAYS = "https://date.nager.at/api/v3/PublicHolidays/{y}/GB"


def oulad() -> None:
    dest = RAW / "oulad"
    if (dest / "studentVle.csv").exists():
        print("OULAD: cached")
        return
    blob = polite_get(OULAD_URL, timeout=600)
    print(f"OULAD zip: {len(blob):,} bytes")
    dest.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        for name in z.namelist():
            if name.endswith(".csv"):
                (dest / name.split("/")[-1]).write_bytes(z.read(name))
    print("OULAD files:", sorted(p.name for p in dest.glob("*.csv")))


def cpf() -> None:
    # aggregated on the server: the rows are already aggregates, so always SUM(nb_dossiers)
    def agg(dim: str) -> pd.DataFrame:
        q = {"select": "sum(nb_dossiers) as files, sum(montant_engage) as amount_eur",
             "group_by": f"year(jjmmaa_valid2) as year, {dim} as k"}
        return pd.DataFrame(json.loads(polite_get(CPF + "?" + urlencode(q)).decode("utf-8")))
    mode = agg("modalite_presence").rename(columns={"k": "delivery_mode"})
    dom = agg("domaine_formation_nsf").rename(columns={"k": "training_domain"})
    mode.to_csv(PUBLIC / "cpf_by_year_mode.csv", index=False, encoding="utf-8")
    dom.to_csv(PUBLIC / "cpf_by_year_domain.csv", index=False, encoding="utf-8")
    y25 = mode[mode.year == 2025]
    print("CPF 2025:", dict(zip(y25.delivery_mode, y25.files)))


def eurostat() -> None:
    d = json.loads(polite_get(EUROSTAT).decode("utf-8"))
    dims, ids, size = d["dimension"], d["id"], d["size"]
    labels = {k: {v: i for i, v in enumerate(sorted(dims[k]["category"]["index"], key=dims[k]["category"]["index"].get))} for k in ids}
    rows = []
    for flat, val in d["value"].items():
        idx, rest = int(flat), []
        for k, s in zip(reversed(ids), reversed(size)):
            rest.append((k, idx % s))
            idx //= s
        pos = dict(rest)
        rows.append({k: [c for c, i in labels[k].items() if i == pos[k]][0] for k in ids} | {"value_pct": val})
    df = pd.DataFrame(rows)[["geo", "time", "training", "value_pct"]]
    df.columns = ["geo", "year", "training_type", "value_pct"]
    df.to_csv(PUBLIC / "eurostat_aes_participation.csv", index=False, encoding="utf-8")
    print("Eurostat:", df.to_dict("records"))


def holidays() -> None:
    rows = []
    for y in (2013, 2014, 2015):
        for h in json.loads(polite_get(HOLIDAYS.format(y=y)).decode("utf-8")):
            if h.get("global") or not h.get("counties") or any(c in ("GB-ENG",) for c in h.get("counties") or []):
                rows.append({"holiday_date": h["date"], "holiday_name": h["name"]})
    df = pd.DataFrame(rows).drop_duplicates("holiday_date")
    df.to_csv(PUBLIC / "uk_public_holidays.csv", index=False, encoding="utf-8")
    print("holidays (England + UK-wide):", len(df))


if __name__ == "__main__":
    PUBLIC.mkdir(parents=True, exist_ok=True)
    oulad()
    cpf()
    eurostat()
    holidays()
