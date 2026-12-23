
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error

from sqlalchemy.orm import Session
from database.connection import engine
from database.models import Dataset

BASE_DIR = Path(__file__).resolve().parents[1]
def show_prediction(user_id):

    # Get only this user's datasets
    with Session(engine) as db:
        datasets = db.query(Dataset).filter(
            Dataset.owner_user_id == user_id
        ).order_by(Dataset.uploaded_at.desc()).all()

        options = {
            f"{d.filename} (ID: {d.id})": d.id
            for d in datasets
        }

    if not options:
        st.info("Upload a sales dataset first.")
        return

    selected = st.selectbox(
        "Select dataset for prediction",
        list(options.keys())
    )

    dataset_id = options[selected]

    with Session(engine) as db:
        dataset = db.query(Dataset).filter(
            Dataset.id == dataset_id,
            Dataset.owner_user_id == user_id
        ).first()

        if not dataset:
            st.error("Dataset not found.")
            return

        file_path = Path(dataset.stored_path)

        if not file_path.is_absolute():
         file_path = BASE_DIR / file_path
         file_type = dataset.file_type

    if not file_path.is_file():
        st.error("Dataset file not found.")
        return

    try:
        if file_type == ".csv":
            df = pd.read_csv(file_path)
        else:
            df = pd.read_excel(file_path)
    except Exception:
        st.error("Unable to read the dataset.")
        return

    df.columns = df.columns.str.strip()

    # Validate required columns
    if "Order_Date" not in df.columns:
        st.error("Order_Date column is required.")
        return

    if "Sales" not in df.columns:
        if {"Quantity", "Unit_Price"}.issubset(df.columns):
            df["Sales"] = (
                pd.to_numeric(df["Quantity"], errors="coerce") *
                pd.to_numeric(df["Unit_Price"], errors="coerce")
            )
        else:
            st.error("Sales or Quantity and Unit_Price columns are required.")
            return

    df["Order_Date"] = pd.to_datetime(
        df["Order_Date"], errors="coerce"
    )

    df["Sales"] = pd.to_numeric(
        df["Sales"], errors="coerce"
    )

    df = df.dropna(subset=["Order_Date", "Sales"])

    if df.empty:
        st.error("No valid sales records found.")
        return

    if (df["Sales"] < 0).any():
        st.warning("Negative sales values were found. Please review your data.")

    # Calculate monthly sales
    df["Month"] = df["Order_Date"].dt.to_period("M")

    monthly_sales = (
        df.groupby("Month")["Sales"]
        .sum()
        .sort_index()
    )

    monthly_sales = monthly_sales[
        monthly_sales.index.notna()
    ]

    if len(monthly_sales) < 3:
        st.error("At least 3 months of sales history are required.")
        return

    st.subheader("📈 Historical Monthly Sales")

    historical = pd.DataFrame({
        "Month": monthly_sales.index.to_timestamp(),
        "Sales": monthly_sales.values
    })

    st.dataframe(historical, use_container_width=True)

    # Prepare model
    X = pd.DataFrame({
        "Month_Number": range(len(monthly_sales))
    })

    y = monthly_sales.values

    model = LinearRegression()
    model.fit(X, y)

    # Evaluate on recent history when enough months exist
    if len(monthly_sales) >= 5:
        split = max(3, int(len(monthly_sales) * 0.8))

        test_model = LinearRegression()
        test_model.fit(X.iloc[:split], y[:split])

        test_predictions = test_model.predict(X.iloc[split:])

        mae = mean_absolute_error(
            y[split:],
            test_predictions
        )

        st.metric("Historical Test MAE", f"₹{mae:,.2f}")

    # Predict next 3 months
    future_X = pd.DataFrame({
        "Month_Number": range(
            len(monthly_sales),
            len(monthly_sales) + 3
        )
    })

    predictions = model.predict(future_X)
    predictions = predictions.clip(min=0)

    last_month = monthly_sales.index[-1]

    future_dates = pd.date_range(
        start=last_month.to_timestamp() + pd.offsets.MonthBegin(1),
        periods=3,
        freq="MS"
    )

    forecast = pd.DataFrame({
        "Month": future_dates,
        "Predicted Sales": predictions
    })

    st.divider()
    st.subheader("🤖 AI Sales Forecast — Next 3 Months")

    st.dataframe(
        forecast.style.format({
            "Predicted Sales": "₹{:,.2f}"
        }),
        use_container_width=True
    )

    st.metric(
        "Average Predicted Monthly Sales",
        f"₹{predictions.mean():,.2f}"
    )

    # Historical and forecast chart
    historical_chart = historical.rename(
        columns={"Sales": "Amount"}
    )
    historical_chart["Type"] = "Historical Sales"

    forecast_chart = forecast.rename(
        columns={"Predicted Sales": "Amount"}
    )
    forecast_chart["Type"] = "Predicted Sales"

    chart_data = pd.concat(
        [historical_chart, forecast_chart],
        ignore_index=True
    )

    st.subheader("Historical vs Predicted Sales")

    fig = px.line(
        chart_data,
        x="Month",
        y="Amount",
        color="Type",
        markers=True,
        title="Sales Forecast"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.caption(
        "Predictions are estimates based on historical trends. "
        "They are not guaranteed future sales."
    )
