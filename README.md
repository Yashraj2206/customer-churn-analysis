# ChurnScope — Customer Churn Analytics

A professional multi-page portfolio website for an OTT subscription customer churn analysis project. Built with Python, Flask, SQLite, Pandas and Chart.js.

## Features
- Home page with project overview and live sample KPIs
- About page describing the objective, data and technology stack
- Interactive dashboard with plan and state filters
- Insights page with descriptive findings from the dataset
- Methodology page with workflow and KPI definitions
- Customer explorer using pseudonymised customer IDs
- Responsive layout for desktop and mobile

## Project files
```text
.
├── app.py
├── customer_churn.db
├── churn_analysis.ipynb
├── requirements.txt
├── templates/
│   ├── base.html
│   ├── home.html
│   ├── about.html
│   ├── dashboard.html
│   ├── insights.html
│   ├── methodology.html
│   ├── customers.html
│   └── error.html
└── static/
    └── style.css
```

## Run locally (Windows PowerShell)
```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python app.py
```
Open `http://127.0.0.1:5000` in your browser.

## Deploy on Render
- Create a **Web Service** and connect this GitHub repository.
- Runtime: Python 3.
- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn app:app`

The included `customer_churn.db` is read-only input for the demo. Keep it in the same directory as `app.py` when deploying.

## Metric notes
- Churn is defined as a non-null `cancellation_date`.
- Retention is 100 minus churn rate.
- ARPU is presented as the average `monthly_charges` in the selected view.
- Revenue at risk is the sum of monthly charges for churned customers; it is not a forecast.
- Escalation rate is the share of customers with at least one escalation.
- Churn risk bands: Low < 50, Medium 50–69, High ≥ 70.

## Dataset limitations and privacy
The SQLite database contains three related tables: `db_customer`, `db_subscription`, and `db_support`. The portfolio copy contains 21 customer records and pseudonymised customer IDs. Direct names, dates of birth, interests, pincodes and free-text support comments have been removed. Findings are illustrative and should not be generalised to a larger population.

## Credits
Original project and repository: **Rajnarayan Singh Rajput** — https://github.com/Rajnarayan7773/customer-churn-analysis

Adapted portfolio website prepared by **Akshita Panwar**. The original source project is credited above; retain the required attribution and confirm applicable permission/licence terms before public distribution.
