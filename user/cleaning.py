
from pathlib import Path
from io import BytesIO

import pandas as pd
import streamlit as st

from sqlalchemy.orm import Session
from database.connection import engine
from database.models import Dataset


def show_cleaning(user_id):

    # Fetch only the logged-in user's datasets
    with Session(engine) as db:
        datasets = db.query(Dataset).filter(
            Dataset.owner_user_id == user_id
        ).order_by(Dataset.uploaded_at.desc()).all()

        options = {
            f"{d.filename} (ID: {d.id})": d.id
            for d in datasets
        }

    if not options:
        st.info("Upload a dataset first.")
        return

    selected = st.selectbox(
        "Select dataset to clean",
        list(options.keys()),
        key="clean_dataset"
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
        st.error("Original dataset file is missing.")
        return

    try:
        if file_type == ".csv":
            df = pd.read_csv(file_path)
        else:
            df = pd.read_excel(file_path)
    except Exception:
        st.error("Unable to read this dataset.")
        return

    df.columns = df.columns.str.strip()

    st.subheader("Original Dataset Overview")

    c1, c2, c3 = st.columns(3)
    c1.metric("Total Rows", len(df))
    c2.metric("Total Columns", len(df.columns))
    c3.metric("Duplicate Rows", int(df.duplicated().sum()))

    st.subheader("Missing Values")

    missing = df.isnull().sum().reset_index()
    missing.columns = ["Column", "Missing Values"]
    st.dataframe(missing, use_container_width=True)

    st.divider()
    st.subheader("Cleaning Options")

    remove_duplicates = st.checkbox(
        "Remove duplicate rows",
        value=True
    )

    remove_missing = st.checkbox(
        "Remove rows containing missing values",
        value=False
    )

    convert_dates = st.checkbox(
        "Convert Order_Date into proper date format",
        value="Order_Date" in df.columns
    )

    convert_numbers = st.checkbox(
        "Convert common sales columns into numeric format",
        value=True
    )

    if st.button("Clean Dataset", type="primary"):

        cleaned = df.copy()

        if remove_duplicates:
            cleaned = cleaned.drop_duplicates()

        if convert_dates and "Order_Date" in cleaned.columns:
            cleaned["Order_Date"] = pd.to_datetime(
                cleaned["Order_Date"],
                errors="coerce"
            )

        if convert_numbers:
            numeric_columns = [
                "Sales", "Quantity", "Unit_Price", "Cost"
            ]

            for column in numeric_columns:
                if column in cleaned.columns:
                    cleaned[column] = pd.to_numeric(
                        cleaned[column],
                        errors="coerce"
                    )

        if remove_missing:
            cleaned = cleaned.dropna()

        cleaned = cleaned.reset_index(drop=True)

        st.session_state.cleaned_dataset = cleaned
        st.session_state.cleaning_done = True

    if st.session_state.get("cleaning_done", False):

        cleaned = st.session_state.cleaned_dataset

        st.divider()
        st.subheader("Cleaned Dataset Preview")

        c1, c2, c3 = st.columns(3)
        c1.metric("Original Rows", len(df))
        c2.metric("Cleaned Rows", len(cleaned))
        c3.metric("Removed Rows", len(df) - len(cleaned))

        st.dataframe(
            cleaned.head(50),
            use_container_width=True
        )

        st.subheader("Download Cleaned Dataset")

        csv_data = cleaned.to_csv(index=False).encode("utf-8")

        st.download_button(
            "Download CSV",
            data=csv_data,
            file_name="cleaned_sales_data.csv",
            mime="text/csv"
        )

        excel_buffer = BytesIO()

        with pd.ExcelWriter(
            excel_buffer,
            engine="openpyxl"
        ) as writer:
            cleaned.to_excel(
                writer,
                index=False,
                sheet_name="Cleaned Data"
            )

        st.download_button(
            "Download Excel",
            data=excel_buffer.getvalue(),
            file_name="cleaned_sales_data.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

        st.success(
            "Cleaning completed. Your original uploaded file remains unchanged."
        )
