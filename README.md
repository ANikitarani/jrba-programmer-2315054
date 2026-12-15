# Vaigai Parcel Service Programmer Assessment

This project implements parcel algorithms, object-oriented parcel models, booking
CSV processing, route finding and billing fixes for the JRBA Software Programmer
practical assessment.

## Setup

Use Python 3.10 or newer.

```text
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m pytest -v
```

On macOS or Linux, activate the environment with `source .venv/bin/activate`.

## CLI commands

| Command | What it does | Exit codes |
|---|---|---|
| `python vps.py summary <bookings.csv>` | Print valid, rejected, charge and service totals. | 0 on success; 1 for a missing file |
| `python vps.py export <bookings.csv> <output.json>` | Write the booking report as JSON. | 0 on success; 1 for a missing file |
| `python vps.py route <from> <to> [--roads <file>]` | Print the shortest route or no-route result. | 0 on success or no route; 1 for a missing file or unknown town |
