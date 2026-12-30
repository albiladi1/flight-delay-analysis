# Flight Delay Analysis

An end-to-end Python data analytics portfolio project exploring airline performance, flight delays, cancellations, and delay recovery using the 2015 U.S. flight dataset.

## Business questions
- How frequently are flights delayed, cancelled, or diverted?
- Which airlines have lower average arrival delays?
- How strongly are departure delays associated with arrival delays?
- How much delay do flights recover between departure and arrival?
- How do delays vary by scheduled departure hour?
- What are the main reported delay causes?

## Dataset
Download the **2015 Flight Delays and Cancellations** dataset from Kaggle:
https://www.kaggle.com/datasets/usdot/flight-delays

The large CSV is intentionally excluded from Git. Place the main flight records CSV in the repository root and name it **flights.csv**.

## Installation
Python 3.10+ is recommended.

    git clone https://github.com/albiladi1/flight-delay-analysis.git
    cd flight-delay-analysis
    python -m venv .venv

Activate the environment:
- Windows PowerShell: .venv\Scripts\Activate.ps1
- macOS/Linux: source .venv/bin/activate

Install packages:

    python -m pip install -r requirements.txt

## Run the analysis

    python src/analysis.py

## Launch the dashboard

    streamlit run src/app.py

## Run automated tests

    pytest

## Dashboard features
- KPI cards for flight volume, cancellation and diversion rates, and delay metrics.
- Filters for airline, origin airport, and month.
- Airline arrival-delay comparison.
- Departure/arrival delay relationship and correlation.
- Delay recovery comparison by airline.
- Reported delay-cause totals.
- Delay patterns by scheduled departure hour.
- Filtered records table and CSV export.

## Metric definitions
| Metric | Definition |
|---|---|
| Arrival delay rate | Operated flights arriving more than 0 minutes late / operated flights |
| Departure delay rate | Operated flights departing more than 0 minutes late / operated flights |
| Cancellation rate | Cancelled flights / all loaded records |
| Diversion rate | Diverted flights / all loaded records |
| Delay recovery | Arrival delay minus departure delay, for late departures only; negative values indicate time recovered |

Cancelled and diverted flights are excluded from delay averages and airline performance calculations. Cancellation and diversion rates use all loaded records.

## Repository structure

- src/analysis.py — data loading, validation, feature engineering, and KPI summaries.
- src/app.py — interactive Streamlit dashboard.
- tests/test_analysis.py — automated tests.
- requirements.txt — dependencies.

## Technology
Python, Pandas, NumPy, Streamlit, and Pytest.

## Limitations
This is historical descriptive analysis, not a predictive model. Reported delay-cause fields may be incomplete and should not be treated as a complete causal explanation. Delay recovery is descriptive and does not establish intent or operational causality.

## Author
**Albaraa Albiladi** · https://github.com/albiladi1
