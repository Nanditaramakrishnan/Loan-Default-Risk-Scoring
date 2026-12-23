# Credit Decision Toolkit

> **Status: rebuild in progress.** There are no results yet.

This project uses real Lending Club loans to support credit decisions: which loan applications to approve, review or decline.

## Data

Source: [Lending Club loan data on Kaggle](https://www.kaggle.com/datasets/wordsforthewise/lending-club)

The data is not stored in this repository. To add it:

1. Download the zip from the link above (you need a Kaggle account).
2. Create the data folder from the project root:

   ```bash
   mkdir -p data/raw
   ```

3. Put these two files from the zip in `data/raw/`:
   - `accepted_2007_to_2018Q4.csv.gz`
   - `rejected_2007_to_2018Q4.csv.gz`

Leave them compressed. DuckDB and pandas can read `.gz` files directly.

## Setup

You need Python 3.11 or newer.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Folders

| Folder | Purpose |
|---|---|
| `data/raw/` | Original data files (never committed) |
| `sql/` | DuckDB queries |
| `src/` | Python scripts |
| `notebooks/` | Analysis notebooks |
| `reports/` | Charts and written findings |

## Earlier version

This repository began as an undergraduate project on a Kaggle competition dataset. That version is kept in the git history under the tag `undergrad-version`.
