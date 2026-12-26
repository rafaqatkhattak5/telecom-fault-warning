# Telecom Fault Early Warning
Anomaly detection (Isolation Forest) that flags unusual telecom lines.
Built with Python, scikit-learn and FastAPI.

## Results (synthetic test data)
- Faulty lines caught: 10/10
- Precision: 95%, Recall: 84%
- Average first alert: day 2.1 of a 7-day fault

## Run
    pip install -r requirements.txt
    uvicorn app:app
Open the app and upload test_lines.csv.

Note: all data is simulated. Real line faults will be messier.
