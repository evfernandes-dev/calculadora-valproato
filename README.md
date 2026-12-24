# Valproate Calculator

[![tests](https://github.com/evfernandes-dev/calculadora-valproato/actions/workflows/tests.yml/badge.svg)](https://github.com/evfernandes-dev/calculadora-valproato/actions/workflows/tests.yml)

Python desktop app that helps plan valproate dispensing in a public pharmacy. It calculates sealed boxes and remaining tablets, and stores patient and dispensing history in MySQL.

Used daily by 4 people at the public pharmacy where I work in Recife. It cut dispensing planning from 20 to 5 minutes.

> It is not a diagnostic or prescribing tool. This repository contains only the code; no patient data is stored here.

## Stack

Python · CustomTkinter · MySQL · mysql-connector-python

## How it works

- Each box contains 50 tablets and cannot be split.
- Tablets per month = tablets per day × 30. A monthly value typed by hand is kept.
- The app shows how many boxes to dispense and the remaining balance.

## Patient records

- The app never picks a patient on its own. If the search is partial or finds more than one record, the person chooses from a list with the document and the last dispensing date.
- Editing the name or the document unloads the patient, so saving cannot rename someone or record the dispensing under the wrong person.
- CPF (11 digits) and SUS card (15 digits) go to separate columns. Older records have the same number in both and are still found.
- If MySQL fails, the app shows the error. A failure never looks like "leftover 0" or "patient not found".

## Known limits

- `cp_por_dia` is an integer column, so 75 tablets a month is stored as 2 a day. The exact monthly amount is `(sobra_inicial + total_caixas * 50 - sobra_final) / meses`.
- The app does not rename a patient or replace a registered document. That has to be fixed in the database.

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

The tests use mocks: they never open a window or connect to MySQL.
