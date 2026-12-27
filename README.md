# Fictional election test API

This is a synthetic test fixture, not an official election-results service.
Both API endpoints identify themselves as simulations.

## Run

```sh
pip install -r requirements.txt
gunicorn --workers 1 --bind 0.0.0.0:8000 app:app
```

Use exactly one worker and one instance: each process starts its own simulation
and request counter. Restarting the process resets both. Counts advance with
monotonic elapsed time over five minutes, regardless of request frequency.
The final fictional totals are unchanged.

## Tests

```sh
python -m unittest -v
```

The counting tests use only the Python standard library. HTTP integration
tests also run when Flask is installed.
