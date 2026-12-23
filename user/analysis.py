
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from sqlalchemy.orm import Session
from database.connection import engine
from database.models import Dataset


def show_analytics(user_id):

    with Session(engine) as db:
        datasets = db.query(Dataset).filter(
            Dataset.owner_user_id == user_id
        ).order_by(Dataset.uploaded_at.desc()).all()

        dataset_options = {
            f"{d.filename} (ID: {d.id})": d.id
            for d in datasets
        }

    if not dataset_options:
        st.info("Upload a dataset first to view analytics.")
        return

    selected_name = st.selectbox(
        "Select dataset",
        list(dataset_options.keys())
    )

    selected_id = dataset_options[selected_name]

    with Session(engine) as db:
        dataset = db.query(Dataset).filter(
            Dataset.id == selected_id,
            Dataset.owner_user_id == user_id
        ).first()

        if not dataset:
            st.error("Dataset not found.")
            return

        file_path = Path(dataset.stored_path)

    if not file_path.is_file():
        st.error("Dataset file is missing.")
        return

    try:
        if dataset.file_type == ".csv":
            df = pd.read_csv(file_path)
        else:
            df = pd.read_excel(file_path)
    except Exception:
        st.error("Unable to read this dataset.")
        return

    df.columns = df.columns.str.strip()

    if "Sales" not in df.columns:
        if {"Quantity", "Unit_Price"}.issubset(df.columns):
            df["Sales"] = (
                pd.to_numeric(df["Quantity"], errors="coerce") *
                pd.to_numeric(df["Unit_Price"], errors="coerce")
            )
        else:
            st.error(
                "Dataset must contain Sales or both "
                "Quantity and Unit_Price columns."
            )
            return

    df["Sales"] = pd.to_numeric(df["Sales"], errors="coerce")
    df = df.dropna(subset=["Sales"])

    if df.empty:
        st.error("No valid sales values found.")
        return

    revenue = df["Sales"].sum()

    if "Order_ID" in df.columns:
        orders = df["Order_ID"].nunique()
    else:
        orders = len(df)

    if "Quantity" in df.columns:
        quantity = pd.to_numeric(
            df["Quantity"], errors="coerce"
        ).sum()
    else:
        quantity = 0

    average_order = revenue / orders if orders else 0

    st.subheader("📊 Sales Performance")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Revenue", f"₹{revenue:,.2f}")
    c2.metric("Total Orders", f"{orders:,}")
    c3.metric("Quantity Sold", f"{quantity:,.0f}")
    c4.metric("Average Order Value", f"₹{average_order:,.2f}")

    st.divider()

    if "Order_Date" in df.columns:
        df["Order_Date"] = pd.to_datetime(
            df["Order_Date"], errors="coerce"
        )

        trend = df.dropna(subset=["Order_Date"]).copy()

        if not trend.empty:
            trend["Month"] = (
                trend["Order_Date"].dt.to_period("M").astype(str)
            )

            monthly = trend.groupby(
                "Month", as_index=False
            )["Sales"].sum()

            st.subheader("📈 Monthly Sales Trend")

            fig = px.line(
                monthly,
                x="Month",
                y="Sales",
                markers=True,
                title="Monthly Revenue"
            )

            st.plotly_chart(fig, use_container_width=True)

    col1, col2 = st.columns(2)

    with col1:
        if "Product" in df.columns:
            product_sales = df.groupby(
                "Product", as_index=False
            )["Sales"].sum().sort_values(
                "Sales", ascending=False
            ).head(10)

            st.subheader("Top 10 Products")

            fig = px.bar(
                product_sales,
                x="Product",
                y="Sales",
                title="Revenue by Product"
            )

            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Product column not available.")

    with col2:
        if "Category" in df.columns:
            category_sales = df.groupby(
                "Category", as_index=False
            )["Sales"].sum()

            st.subheader("Category-wise Sales")

            fig = px.pie(
                category_sales,
                names="Category",
                values="Sales",
                title="Sales by Category"
            )

            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Category column not available.")

    st.subheader("Dataset Preview")
    st.dataframe(df.head(20), use_container_width=True)
