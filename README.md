# Valproate Calculator

This CustomTkinter app counts whole boxes of 50 tablets and carries
unused tablets into the next month. The interface assumes 30 days per month.

Use this calculator only for inventory simulations with fictional data.

## Run

Use Python 3.10+ with Tkinter in a virtual environment.

```sh
python -m pip install -r requirements.txt
python app.py
```

Calculations work offline. To save records, configure `DB_CONFIG` in
[database.py](database.py) for a local MySQL instance. The app creates
the database and tables on startup. Keep credentials out of commits.

## Tests

Run `python -m unittest -v` to check the arithmetic with synthetic inputs.
The tests require only the Python standard library.
