
from pathlib import Path
from io import BytesIO

import pandas as pd
import streamlit as st

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer,
    Table, TableStyle
)
from reportlab.lib.styles import getSampleStyleSheet

from sqlalchemy.orm import Session
from database.connection import engine
from database.models import Dataset


def show_reports(user_id):

    with Session(engine) as db:
        datasets = db.query(Dataset).filter(
            Dataset.owner_user_id == user_id
        ).all()

        options = {
            f"{d.filename} (ID: {d.id})": d.id
            for d in datasets
        }

    if not options:
        st.info("Upload a dataset first.")
        return

    selected = st.selectbox(
        "Select dataset for report",
        list(options.keys()),
        key="report_dataset"
    )

    with Session(engine) as db:
        dataset = db.query(Dataset).filter(
            Dataset.id == options[selected],
            Dataset.owner_user_id == user_id
        ).first()

        if not dataset:
            st.error("Dataset not found.")
            return

        file_path = Path(dataset.stored_path)
        file_type = dataset.file_type

    if not file_path.is_file():
        st.error("Dataset file is missing.")
        return

    try:
        if file_type == ".csv":
            df = pd.read_csv(file_path)
        else:
            df = pd.read_excel(file_path)
    except Exception:
        st.error("Unable to read dataset.")
        return

    df.columns = df.columns.str.strip()

    if "Sales" not in df.columns:
        if {"Quantity", "Unit_Price"}.issubset(df.columns):
            df["Sales"] = (
                pd.to_numeric(df["Quantity"], errors="coerce") *
                pd.to_numeric(df["Unit_Price"], errors="coerce")
            )
        else:
            st.error("Sales or Quantity and Unit_Price are required.")
            return

    df["Sales"] = pd.to_numeric(df["Sales"], errors="coerce")
    df = df.dropna(subset=["Sales"])

    if df.empty:
        st.error("No valid sales records found.")
        return

    revenue = df["Sales"].sum()

    if "Order_ID" in df.columns:
        orders = df["Order_ID"].nunique()
    else:
        orders = len(df)

    quantity = (
        pd.to_numeric(df["Quantity"], errors="coerce").sum()
        if "Quantity" in df.columns else 0
    )

    average_order = revenue / orders if orders else 0

    st.subheader("Sales Report Summary")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Revenue", f"₹{revenue:,.2f}")
    c2.metric("Orders", f"{orders:,}")
    c3.metric("Quantity", f"{quantity:,.0f}")
    c4.metric("Average Order", f"₹{average_order:,.2f}")

    product_summary = None
    if "Product" in df.columns:
        product_summary = (
            df.groupby("Product", as_index=False)["Sales"]
            .sum()
            .sort_values("Sales", ascending=False)
        )

    category_summary = None
    if "Category" in df.columns:
        category_summary = (
            df.groupby("Category", as_index=False)["Sales"]
            .sum()
            .sort_values("Sales", ascending=False)
        )

    monthly_summary = None
    if "Order_Date" in df.columns:
        dates = pd.to_datetime(df["Order_Date"], errors="coerce")
        valid = df.loc[dates.notna()].copy()
        valid["Month"] = dates[dates.notna()].dt.to_period("M").astype(str)

        if not valid.empty:
            monthly_summary = (
                valid.groupby("Month", as_index=False)["Sales"].sum()
            )

    st.subheader("Product Performance")
    if product_summary is not None:
        st.dataframe(product_summary, use_container_width=True)

    st.subheader("Category Performance")
    if category_summary is not None:
        st.dataframe(category_summary, use_container_width=True)

    # Excel report
    excel_buffer = BytesIO()

    with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:
        pd.DataFrame({
            "Metric": [
                "Total Revenue", "Total Orders",
                "Total Quantity", "Average Order Value"
            ],
            "Value": [
                revenue, orders, quantity, average_order
            ]
        }).to_excel(writer, sheet_name="Summary", index=False)

        df.to_excel(writer, sheet_name="Sales Data", index=False)

        if product_summary is not None:
            product_summary.to_excel(
                writer, sheet_name="Products", index=False
            )

        if category_summary is not None:
            category_summary.to_excel(
                writer, sheet_name="Categories", index=False
            )

        if monthly_summary is not None:
            monthly_summary.to_excel(
                writer, sheet_name="Monthly Sales", index=False
            )

    st.download_button(
        "Download Excel Report",
        data=excel_buffer.getvalue(),
        file_name="SalesSense_AI_Report.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

    # PDF report
    pdf_buffer = BytesIO()

    document = SimpleDocTemplate(
        pdf_buffer,
        pagesize=A4
    )

    styles = getSampleStyleSheet()
    elements = [
        Paragraph("SalesSense AI - Sales Report", styles["Title"]),
        Spacer(1, 20),
        Paragraph("Sales Performance Summary", styles["Heading2"])
    ]

    summary_data = [
        ["Metric", "Value"],
        ["Total Revenue", f"Rs. {revenue:,.2f}"],
        ["Total Orders", str(orders)],
        ["Total Quantity", f"{quantity:,.0f}"],
        ["Average Order Value", f"Rs. {average_order:,.2f}"]
    ]

    summary_table = Table(summary_data)
    summary_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 8)
    ]))

    elements.append(summary_table)

    if product_summary is not None:
        elements.extend([
            Spacer(1, 20),
            Paragraph("Top Products", styles["Heading2"])
        ])

        product_data = [["Product", "Sales"]]

        for _, row in product_summary.head(10).iterrows():
            product_data.append([
                str(row["Product"])[:35],
                f"{row['Sales']:,.2f}"
            ])

        product_table = Table(product_data)
        product_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("PADDING", (0, 0), (-1, -1), 6)
        ]))

        elements.append(product_table)

    document.build(elements)

    st.download_button(
        "Download PDF Report",
        data=pdf_buffer.getvalue(),
        file_name="SalesSense_AI_Report.pdf",
        mime="application/pdf"
    )

    st.success("Your reports are ready to download!")
