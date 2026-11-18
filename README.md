# Valproate Calculator

Python desktop app that helps plan valproate dispensing in a public pharmacy. It calculates sealed boxes and remaining tablets, and stores patient and dispensing history in MySQL.

> Study project. It is not a diagnostic or prescribing tool. Use fictional data only.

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

Database credentials are set in `database.py`. Move them to environment variables before using real data.
