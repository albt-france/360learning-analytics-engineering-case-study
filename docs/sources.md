# Sources

All sources were read on **26/11/2026**, downloaded once and cached (`data/raw/`, not published), with at most one
request per second and a neutral User-Agent (`analytics-engineering-case-study/1.0`). No account, form or key is needed.

| Source | URL | Used for | Licence / terms |
|---|---|---|---|
| OULAD - Open University Learning Analytics Dataset (UCI id 349) | https://archive.ics.uci.edu/dataset/349 (zip: `/static/public/349/open+university+learning+analytics+dataset.zip`, 46,748,244 bytes) | learning events, enrolments, results, assessments | CC BY 4.0. Cite: Kuzilek J., Hlosta M., Zdrahal Z. "Open University Learning Analytics dataset", *Scientific Data* 4, 170171 (2017). |
| Mon Compte Formation - formations engagées (Caisse des Dépôts, DGEFP) | https://opendata.caissedesdepots.fr/explore/dataset/moncompteformation_formations_engagees/ | French training market: files by year x delivery mode and year x training domain (server-side aggregates only) | Licence Ouverte v2.0 (Etalab) |
| Eurostat, Adult Education Survey, `trng_aes_100` | https://ec.europa.eu/eurostat/databrowser/view/trng_aes_100/ | participation of 25-64 year olds in education and training, 2022, France and EU27 | Eurostat reuse policy (free reuse with acknowledgement) |
| Nager.Date public holidays | https://date.nager.at/api/v3/PublicHolidays/{2013,2014,2015}/GB | holiday weeks in the OULAD calendar | open API |
| SIRENE (recherche-entreprises.api.gouv.fr) | https://recherche-entreprises.api.gouv.fr/search?q=360learning | company facts (SIREN, size band, activity code) | Licence Ouverte |
| Job posting (company ATS) | https://jobs.lever.co/360learning/1ea40e82-5e2c-4b83-8f20-bbcddf62640d | the role's missions and requirements | read only |

## What was not loaded
- From OULAD `studentInfo`: demographic columns were not loaded. Staging selects an explicit list of columns.
- No data from the company's website or product.

## Pitfalls met (and handled)
- OULAD missing values are coded `?` or empty: files are read as text and cast with `try_cast`.
- `studentVle` (454 MB) is read by DuckDB, never loaded whole in pandas.
- CPF rows are already aggregated: always `SUM(nb_dossiers)`; `jjmmaa_valid2` is a date (filtered with `year()`).
- Eurostat JSON-stat: the flat index combines the `id` and `size` arrays; `trng_lfs_4w` is no longer published.
