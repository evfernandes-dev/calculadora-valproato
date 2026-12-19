# Valproate Calculator

Python desktop app that helps plan valproate dispensing in a public pharmacy. It calculates sealed boxes and remaining tablets, and stores patient and dispensing history in MySQL.

Used daily by 4 people at the public pharmacy where I work in Recife. It cut dispensing planning from 20 to 5 minutes.

> It is not a diagnostic or prescribing tool. This repository contains only the code; no patient data is stored here.

## Stack

Python · CustomTkinter · MySQL · mysql-connector-python

## How it works

- Each box contains 50 tablets and cannot be split.
- Tablets per month = tablets per day × 30.
- The app shows how many boxes to dispense and the remaining balance.

## Run

Requirements: Python 3.10+ and MySQL.

```bash
pip install -r requirements.txt
python app.py
```

The database connection reads `DB_HOST`, `DB_PORT`, `DB_USER` and `DB_PASSWORD` from the environment. Without them the app connects to a local MySQL as `root` with no password, which is only acceptable on a development machine.

## Tests

```bash
python -m unittest
```
