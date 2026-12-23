
import streamlit as st
import plotly.express as px
import pandas as pd

def change_dashboard_page(page):
    st.session_state.dashboard_navigation = page
def show_user_dashboard(user):
        # PROFESSIONAL SALES SENSE THEME
  
    # PROFESSIONAL DARK SALES SENSE THEME
    st.markdown("""
        <style>

        /* Main application background */
        .stApp {
            background-color: #E9EEF5;
        }

        .main .block-container {
            padding-top: 2rem;
            padding-bottom: 2rem;
            max-width: 1500px;
        }

        /* Dark navy sidebar */
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #101B35, #1B2D4D);
        }

        [data-testid="stSidebar"] * {
            color: #F1F5F9;
        }

        [data-testid="stSidebar"] hr {
            border-color: #40516F;
        }

        /* Remove radio circles */
        [data-testid="stSidebar"] [role="radiogroup"] label > div:first-child {
            display: none !important;
        }

        /* Sidebar navigation items */
        [data-testid="stSidebar"] [role="radiogroup"] label {
            background: transparent;
            border-radius: 9px;
            padding: 11px 14px;
            margin: 5px 0;
            transition: 0.2s;
        }

        [data-testid="stSidebar"] [role="radiogroup"] label:hover {
            background: #293D60;
        }

        /* Highlight selected navigation */
        [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
            background: #16A6A1;
            border-left: 4px solid #FFFFFF;
        }

        /* Main headings and text */
        .main h1, .main h2, .main h3 {
            color: #17243D;
        }

        .main p, .main label, .main span {
            color: #334155;
        }

        /* Metric cards */
        [data-testid="stMetric"] {
            background: #FFFFFF;
            border: 1px solid #D5DEEA;
            border-radius: 14px;
            padding: 20px;
            box-shadow: 0 4px 12px rgba(20, 40, 80, 0.08);
        }

        [data-testid="stMetricLabel"] {
            color: #52627A !important;
        }

        [data-testid="stMetricValue"] {
            color: #14213D !important;
            font-weight: 700;
        }

        /* Buttons */
        .stButton > button {
            background: #16A6A1;
            color: white !important;
            border: none;
            border-radius: 9px;
            padding: 10px 18px;
            font-weight: 600;
        }

        .stButton > button:hover {
            background: #11847F;
            color: white !important;
        }

        /* Input fields */
        .stTextInput input,
        .stSelectbox div[data-baseweb="select"] {
            background-color: #F8FAFC;
            color: #17243D;
            border-radius: 8px;
        }

        /* Dataframes */
        [data-testid="stDataFrame"] {
            background: #FFFFFF;
            border-radius: 12px;
        }

        </style>
    """, unsafe_allow_html=True)

    # SIDEBAR
    with st.sidebar:

        st.markdown("""
            <h1 style="color:white;">📊 SalesSense AI</h1>
            <p style="color:#B8C7DD;">Sales Intelligence Platform</p>
            <hr>
        """, unsafe_allow_html=True)

        st.markdown(f"### 👋 Hello, {user['name']}")

        st.caption("USER WORKSPACE")

        menu_options = [
            "🏠 Dashboard",
            "📤 Upload Dataset",
            "📁 My Datasets",
            "📊 Sales Analytics",
            "🤖 AI Prediction",
            "🧹 Data Cleaning",
            "📄 Reports"
        ]

        if "dashboard_navigation" not in st.session_state:
            st.session_state.dashboard_navigation = "🏠 Dashboard"

        if st.session_state.dashboard_navigation not in menu_options:
            st.session_state.dashboard_navigation = "🏠 Dashboard"

        menu = st.radio(
            "Navigation",
            menu_options,
            key="dashboard_navigation",
            label_visibility="collapsed"
        )

        st.markdown("---")

        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.user = None
            st.session_state.pop("dashboard_navigation", None)
            st.rerun()

    # =====================================
    # MAIN DASHBOARD
    # =====================================

    if menu == "🏠 Dashboard":

        st.title("Sales Dashboard")

        st.write(
            f"Welcome back, {user['name']}! "
            "Here's your business overview."
        )

        st.divider()

        # SAMPLE METRICS
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("💰 Total Revenue", "₹2,45,000", "+12.5%")

        with col2:
            st.metric("🛒 Total Orders", "1,280", "+8.2%")

        with col3:
            st.metric("📦 Products Sold", "3,450", "+5.4%")

        with col4:
            st.metric("📈 Average Order", "₹1,914", "+3.8%")

        # SALES CHART
        st.markdown("### 📊 Sales Performance")

        df = pd.DataFrame({
            "Month": [
                "Jan", "Feb", "Mar", "Apr",
                "May", "Jun", "Jul"
            ],
            "Sales": [
                25000, 32000, 28000, 45000,
                39000, 52000, 64000
            ]
        })

        left, right = st.columns([2, 1])

        with left:

            fig = px.area(
                df,
                x="Month",
                y="Sales",
                title="Monthly Revenue Trend",
                markers=True,
                color_discrete_sequence=["#16A6A1"]
            )

            fig.update_layout(
                plot_bgcolor="white",
                paper_bgcolor="white",
                font_color="#263449"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        with right:

            category_df = pd.DataFrame({
                "Category": [
                    "Electronics",
                    "Accessories",
                    "Furniture",
                    "Others"
                ],
                "Sales": [45, 25, 20, 10]
            })

            fig2 = px.pie(
                category_df,
                names="Category",
                values="Sales",
                hole=0.55,
                title="Sales by Category",
                color_discrete_sequence=[
                    "#16A6A1",
                    "#805AD5",
                    "#F59E0B",
                    "#EF6475"
                ]
            )

            st.plotly_chart(
                fig2,
                use_container_width=True
            )

        # QUICK ACCESS
        st.markdown("### 🚀 Quick Access")

        q1, q2, q3 = st.columns(3)

        with q1:
             st.button(
            "📤 Upload Dataset",
             use_container_width=True,
             on_click=change_dashboard_page,
            args=("📤 Upload Dataset",)
            )

        with q2:
            st.button(
             "📊 View Analytics",
             use_container_width=True,
             on_click=change_dashboard_page,
             args=("📊 Sales Analytics",)
             )

        with q3:
             st.button(
             "🤖 Sales Prediction",
             use_container_width=True,
             on_click=change_dashboard_page,
             args=("🤖 AI Prediction",)
             )

    # =====================================
    # UPLOAD DATASET
    # =====================================

    elif menu == "📤 Upload Dataset":

        from user.upload import save_dataset

        st.header("📤 Upload Dataset")

        uploaded_file = st.file_uploader(
            "Choose your sales file",
            type=["csv", "xlsx"]
        )

        if uploaded_file and st.button("Upload Dataset"):

            success, message, preview = save_dataset(
                user["id"],
                uploaded_file
            )

            if success:
                st.success(message)
                st.dataframe(preview, use_container_width=True)

            else:
                st.error(message)

    # =====================================
    # MY DATASETS
    # =====================================

    elif menu == "📁 My Datasets":

        from sqlalchemy.orm import Session
        from database.connection import engine
        from database.models import Dataset

        st.header("📁 My Datasets")

        with Session(engine) as db:

            datasets = db.query(Dataset).filter(
                Dataset.owner_user_id == user["id"]
            ).order_by(Dataset.uploaded_at.desc()).all()

            if datasets:

                for d in datasets:

                    st.write(
                        f"📁 {d.filename} | "
                        f"{d.row_count} records | "
                        f"{d.uploaded_at}"
                    )

            else:
                st.info("No datasets uploaded yet.")

    # =====================================
    # SALES ANALYTICS
    # =====================================

    elif menu == "📊 Sales Analytics":

        from user.analysis import show_analytics

        show_analytics(user["id"])

    # =====================================
    # AI PREDICTION
    # =====================================

    elif menu == "🤖 AI Prediction":

        from user.prediction import show_prediction

        show_prediction(user["id"])

    # =====================================
    # DATA CLEANING
    # =====================================

    elif menu == "🧹 Data Cleaning":

        from user.cleaning import show_cleaning

        show_cleaning(user["id"])

    # =====================================
    # REPORTS
    # =====================================

    elif menu == "📄 Reports":

        from user.reports import show_reports

        show_reports(user["id"])
