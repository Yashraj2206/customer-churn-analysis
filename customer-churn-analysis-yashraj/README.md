# Customer Churn Analysis (OTT Subscription Data)

An adapted customer churn analysis project for an OTT subscription dataset, using Python, SQL (SQLite), Pandas and data visualisation. This version is prepared for learning and portfolio demonstration.

## Project objective
Identify customer churn patterns, compare churn across subscription plans and states, and examine relationships among churn-related variables and customer support escalations.

## Dataset and privacy
The SQLite database contains three related tables: `db_customer`, `db_subscription`, and `db_support`. The original dataset contained 21 customer records. In this portfolio copy, customer IDs have been pseudonymised consistently across tables. Direct names, dates of birth, interests, pincodes, and free-text support comments have been removed. Other subscription and support fields are retained for analysis.

**Note:** The dataset is small (21 customers), so results are illustrative and should not be generalized to a larger customer population.

## Tools
- Python
- SQL / SQLite
- Pandas and NumPy
- Matplotlib and Seaborn
- Jupyter Notebook

## Analysis workflow
1. Load the SQLite tables into Pandas.
2. Clean and standardise data types and fields.
3. Create churn-related features.
4. Join customer, subscription, and support data.
5. Calculate churn KPIs and segment-level summaries.
6. Visualise churn by plan and state, monthly churn, and correlations.

## Charts
![Churn rate by plan](images/churn_by_plan.png)

![Churn rate by state](images/churn_by_country.png)

![Monthly churn trend](images/monthly_churn_trend.png)

![Correlation heatmap](images/correlation_heatmap.png)

## Run locally (Windows)
1. Install Python 3.11 or 3.12.
2. Open this folder in VS Code.
3. Create and activate a virtual environment:
   ```powershell
   py -3.12 -m venv .venv
   .venv\Scripts\Activate.ps1
   ```
4. Install dependencies:
   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```
5. Start Jupyter:
   ```powershell
   jupyter notebook
   ```
6. Open `churn_analysis.ipynb` and select **Kernel → Restart & Run All**.

## Project structure
```text
customer-churn-analysis-yashraj/
├── images/
├── churn_analysis.ipynb
├── customer_churn.db
├── requirements.txt
├── .gitignore
└── README.md
```

## Credits and authorship
Original project and repository: **Rajnarayan Singh Rajput** — https://github.com/Rajnarayan7773/customer-churn-analysis

Adapted portfolio version prepared by **Yashraj**, with the original author's permission. The original author is credited for the source project. Changes in this version include removal of direct personal fields and free-text support comments from the database, clearing saved notebook outputs, and portfolio documentation/setup updates. Review the source data and license/permission terms before making this repository public.
