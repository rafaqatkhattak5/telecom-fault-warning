# 📡 Telecom Fault Early Warning

![Dashboard](Screenshot_123.jpg)

## Problem
Line faults are often noticed only after a customer complains.
This app flags unusual lines early so they can be checked.

## How it works
1. Compares each line's readings with its own previous 14 days
2. Isolation Forest (unsupervised) flags unusual changes
3. A FastAPI dashboard ranks lines as High, Medium or Watch

## Input (CSV)
`line_id, day, snr, attenuation, speed, errors, disconnects`

## Results (new simulated data, counted per line per day)
- Faulty lines caught: 10/10
- Precision: 95%, Recall: 84%
- Average first alert: day 2.1 of a 7-day fault

## Run
```
pip install -r requirements.txt
uvicorn app:app
```
Open the app and upload `test_lines.csv`.

## Limitations
- All data is simulated, with one type of gradual fault
- Not yet tested on real network data
- Finds unusual behaviour, not the cause of the fault

## Tools
Python, pandas, scikit-learn, FastAPI, Google Colab
