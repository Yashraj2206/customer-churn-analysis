from __future__ import annotations

import os
import sqlite3
from pathlib import Path

import pandas as pd
from flask import Flask, render_template, request

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = Path(os.getenv("DATABASE_PATH", BASE_DIR / "customer_churn.db"))

app = Flask(__name__)


def load_data():
    if not DB_PATH.exists():
        raise FileNotFoundError(f"Database not found: {DB_PATH}")

    with sqlite3.connect(DB_PATH) as conn:
        customers = pd.read_sql_query("SELECT * FROM db_customer", conn)
        subs = pd.read_sql_query("SELECT * FROM db_subscription", conn)
        support = pd.read_sql_query("SELECT * FROM db_support", conn)

    # Keep support at one row per customer before joining.
    if not support.empty:
        support["complaint_date"] = pd.to_datetime(
            support["complaint_date"], errors="coerce"
        )

        support["escalation_flag"] = (
            support["escalations"]
            .astype(str)
            .str.upper()
            .eq("Y")
            .astype(int)
        )

        support_summary = support.groupby(
            "customerid", as_index=False
        ).agg(
            complaint_count=("customerid", "size"),
            escalation_count=("escalation_flag", "sum"),
            avg_csat=("csat_score", "mean"),
        )

        support_summary["has_escalation"] = (
            support_summary["escalation_count"].gt(0).astype(int)
        )

    else:
        support_summary = pd.DataFrame(
            columns=[
                "customerid",
                "complaint_count",
                "escalation_count",
                "avg_csat",
                "has_escalation",
            ]
        )

    df = (
        subs.merge(customers, on="customerid", how="left")
        .merge(support_summary, on="customerid", how="left")
    )

    for col in [
        "subscription_start_date",
        "renewal_date",
        "cancellation_date",
    ]:
        df[col] = pd.to_datetime(df[col], errors="coerce")

    df["churn_flag"] = df["cancellation_date"].notna().astype(int)

    df["complaint_count"] = (
        df["complaint_count"].fillna(0).astype(int)
    )

    df["escalation_count"] = (
        df["escalation_count"].fillna(0).astype(int)
    )

    df["has_escalation"] = (
        df["has_escalation"].fillna(0).astype(int)
    )

    df["gender"] = df["gender"].replace(
        {"Men": "Male", "Women": "Female"}
    )

    df["churn_risk"] = pd.cut(
        df["churn_score"],
        bins=[-1, 49, 69, 100],
        labels=["Low", "Medium", "High"],
    )

    df["tenure_days"] = (
        df["cancellation_date"]
        .fillna(pd.Timestamp.today().normalize())
        - df["subscription_start_date"]
    ).dt.days

    df["cancellation_month"] = (
        df["cancellation_date"].dt.to_period("M").astype(str)
    )

    return df


def dashboard_payload(df):

    total = int(df["customerid"].nunique())

    churned = int(
        df.loc[
            df.churn_flag.eq(1), "customerid"
        ].nunique()
    )

    churn_rate = (churned / total * 100) if total else 0
    retention = 100 - churn_rate

    arpu = float(df["monthly_charges"].mean()) if total else 0

    revenue_at_risk = float(
        df.loc[
            df.churn_flag.eq(1), "monthly_charges"
        ].sum()
    )

    avg_tenure = float(df["tenure_days"].mean()) if total else 0

    escalated_customers = int(df["has_escalation"].sum())

    escalation_rate = (
        escalated_customers / total * 100 if total else 0
    )

    by_plan = (
        df.groupby("plan_type", dropna=False)
        .agg(
            customers=("customerid", "nunique"),
            churn_rate=("churn_flag", "mean"),
        )
        .reset_index()
    )

    by_plan["churn_rate"] = (
        by_plan["churn_rate"] * 100
    ).round(1)

    by_state = (
        df.groupby("state", dropna=False)
        .agg(
            customers=("customerid", "nunique"),
            churn_rate=("churn_flag", "mean"),
        )
        .reset_index()
        .sort_values("churn_rate", ascending=False)
    )

    by_state["churn_rate"] = (
        by_state["churn_rate"] * 100
    ).round(1)

    monthly = (
        df[df.churn_flag.eq(1)]
        .groupby("cancellation_month")
        .size()
        .sort_index()
    )

    reasons = (
        df[df.churn_flag.eq(1)]["cancellation_reason"]
        .fillna("Not specified")
        .value_counts()
    )

    risk = (
        df["churn_risk"]
        .astype(str)
        .value_counts()
        .reindex(["Low", "Medium", "High"], fill_value=0)
    )

    return {
        "total": total,
        "churned": churned,
        "active": total - churned,
        "churn_rate": round(churn_rate, 1),
        "retention": round(retention, 1),
        "arpu": round(arpu, 2),
        "revenue_at_risk": round(revenue_at_risk, 2),
        "avg_tenure": round(avg_tenure),
        "escalation_rate": round(escalation_rate, 1),

        "by_plan": by_plan.to_dict("records"),
        "by_state": by_state.to_dict("records"),

        "monthly_labels": monthly.index.tolist(),
        "monthly_values": monthly.astype(int).tolist(),

        "reason_labels": reasons.index.tolist(),
        "reason_values": reasons.astype(int).tolist(),

        "risk_labels": risk.index.tolist(),
        "risk_values": risk.astype(int).tolist(),
    }


# Global template variables
@app.context_processor
def inject_globals():
    return {
        "project_name": "Customer Churn Analytics",
        "author_name": "Yashraj",
    }


# Home page
@app.route("/")
def home():
    df = load_data()
    stats = dashboard_payload(df)

    return render_template(
        "home.html",
        stats=stats,
        active_page="home",
    )


# About page
@app.route("/about")
def about():
    return render_template(
        "about.html",
        active_page="about",
    )


# Dashboard page
@app.route("/dashboard")
def dashboard():

    df = load_data()

    selected_plan = request.args.get("plan", "All")
    selected_state = request.args.get("state", "All")

    filtered = df.copy()

    if selected_plan != "All":
        filtered = filtered[
            filtered.plan_type.eq(selected_plan)
        ]

    if selected_state != "All":
        filtered = filtered[
            filtered.state.eq(selected_state)
        ]

    stats = dashboard_payload(filtered)

    plans = sorted(
        df.plan_type.dropna().unique().tolist()
    )

    states = sorted(
        df.state.dropna().unique().tolist()
    )

    return render_template(
        "dashboard.html",
        stats=stats,
        plans=plans,
        states=states,
        selected_plan=selected_plan,
        selected_state=selected_state,
        active_page="dashboard",
    )


# Insights page
@app.route("/insights")
def insights():

    df = load_data()
    stats = dashboard_payload(df)

    highest_plan = (
        max(stats["by_plan"], key=lambda x: x["churn_rate"])
        if stats["by_plan"]
        else None
    )

    highest_state = (
        max(stats["by_state"], key=lambda x: x["churn_rate"])
        if stats["by_state"]
        else None
    )

    top_reason = (
        stats["reason_labels"][0]
        if stats["reason_labels"]
        else "Not available"
    )

    high_risk = int(
        (df["churn_risk"] == "High").sum()
    )

    return render_template(
        "insights.html",
        stats=stats,
        highest_plan=highest_plan,
        highest_state=highest_state,
        top_reason=top_reason,
        high_risk=high_risk,
        active_page="insights",
    )


# Methodology page
@app.route("/methodology")
def methodology():
    return render_template(
        "methodology.html",
        active_page="methodology",
    )


# Customer explorer
@app.route("/customers")
def customers():

    df = load_data().copy()

    q = request.args.get("q", "").strip().upper()

    if q:
        df = df[
            df.customerid.astype(str)
            .str.upper()
            .str.contains(q, na=False)
        ]

    rows = df[
        [
            "customerid",
            "plan_type",
            "contract_type",
            "state",
            "monthly_charges",
            "churn_flag",
            "churn_score",
            "churn_risk",
        ]
    ].copy()

    rows["status"] = rows["churn_flag"].map(
        {1: "Churned", 0: "Active"}
    )

    rows["churn_risk"] = rows["churn_risk"].astype(str)

    return render_template(
        "customers.html",
        rows=rows.to_dict("records"),
        q=q,
        active_page="customers",
    )


# Error handler
@app.errorhandler(Exception)
def handle_error(error):

    app.logger.exception(
        "Application error: %s", error
    )

    return render_template(
        "error.html",
        active_page="",
    ), 500


# Run Flask application
if __name__ == "__main__":

    port = int(os.environ.get("PORT", 5000))

    app.run(
        host="0.0.0.0",
        port=port,
        debug=False,
    )  
