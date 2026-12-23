
import streamlit as st
import pandas as pd
import plotly.express as px

from pathlib import Path
from sqlalchemy.orm import Session
from datetime import timezone, timedelta
from database.connection import engine
from database.models import User, Dataset, ActivityLog


# ==========================================
# ACTIVITY LOG FUNCTION
# ==========================================

def log_activity(user_id, action, details):

    with Session(engine) as db:
        entry = ActivityLog(
            user_id=user_id,
            action=action,
            details=details
        )

        db.add(entry)
        db.commit()


# ==========================================
# ADMIN DASHBOARD
# ==========================================

def show_admin_dashboard(admin_user):

    # ======================================
    # PROFESSIONAL UI THEME
    # ======================================

    st.markdown("""
    <style>

    /* MAIN WORKSPACE */
    [data-testid="stAppViewContainer"] {
        background-color: #E9EEF5 !important;
    }

    [data-testid="stHeader"] {
        background-color: #E9EEF5;
    }

    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 1500px;
    }

    /* MAIN TEXT */
    .main h1, .main h2, .main h3 {
        color: #17243D !important;
        font-weight: 700;
    }

    .main p, .main label, .main span {
        color: #334155;
    }

    /* SIDEBAR */
    [data-testid="stSidebar"] {
        background: linear-gradient(
            180deg,
            #101B35 0%,
            #192B4D 100%
        ) !important;

        border-right: 1px solid #293B58;
    }

    [data-testid="stSidebar"] * {
        color: #F1F5F9;
    }

    [data-testid="stSidebar"] hr {
        border-color: #40516F;
    }

    /* SIDEBAR NAVIGATION */
    [data-testid="stSidebar"] [role="radiogroup"] label > div:first-child {
        display: none !important;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label {
        background: transparent;
        border-radius: 9px;
        padding: 11px 14px;
        margin: 5px 0;
        transition: 0.2s;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label:hover {
        background-color: #293D60;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
        background-color: #16A6A1;
        border-left: 4px solid white;
    }

    /* METRIC CARDS */
    [data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #D5DEEA;
        border-radius: 14px;
        padding: 20px;
        min-height: 115px;
        box-shadow: 0 4px 12px rgba(20, 40, 80, 0.07);
    }

    [data-testid="stMetricLabel"] {
        color: #52627A !important;
        font-weight: 600;
    }

    [data-testid="stMetricValue"] {
        color: #17243D !important;
        font-weight: 750;
    }

    /* BUTTONS */
    .stButton > button {
        background-color: #16A6A1;
        color: #FFFFFF !important;
        border: none;
        border-radius: 9px;
        padding: 10px 16px;
        font-weight: 600;
    }

    .stButton > button:hover {
        background-color: #11847F;
        color: #FFFFFF !important;
        border: none;
    }

    /* CONTAINERS */
    [data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #FFFFFF;
        border: 1px solid #D5DEEA;
        border-radius: 13px;
        padding: 12px;
    }

    /* INPUT FIELDS */
    .stTextInput input,
    .stSelectbox div[data-baseweb="select"],
    .stMultiSelect div[data-baseweb="select"] {
        background-color: #FFFFFF;
        color: #17243D;
        border-radius: 8px;
    }

    /* TABLES */
    [data-testid="stDataFrame"] {
        background-color: #FFFFFF;
        border: 1px solid #D5DEEA;
        border-radius: 12px;
        padding: 5px;
    }

    /* TABS */
    .stTabs [data-baseweb="tab-list"] {
        background-color: #DCE4EF;
        border-radius: 10px;
        padding: 5px;
        gap: 8px;
    }

    .stTabs [data-baseweb="tab"] {
        color: #263449 !important;
        border-radius: 8px;
    }

    .stTabs [aria-selected="true"] {
        background-color: #17243D !important;
        color: white !important;
    }

    /* DIVIDERS */
    hr {
        border-color: #CBD5E1;
    }

    </style>
    """, unsafe_allow_html=True)


    # ======================================
    # SIDEBAR
    # ======================================

    with st.sidebar:

        st.markdown("""
            <h1 style="color:#FFFFFF;">📊 SalesSense AI</h1>
            <p style="color:#B8C7DD;">Sales Intelligence Platform</p>
            <hr>
        """, unsafe_allow_html=True)

        st.markdown("### 👋 Administrator")

        st.caption(admin_user["name"])

        st.markdown(
            "<p style='color:#16C7BE; font-size:12px; "
            "font-weight:bold;'>ADMIN CONTROL CENTER</p>",
            unsafe_allow_html=True
        )

        st.divider()

        menu_options = [
            "🏠 Overview",
            "👥 User Management",
            "📁 Dataset Management",
            "📋 Activity Logs"
        ]

        if "admin_navigation" not in st.session_state:
            st.session_state.admin_navigation = "🏠 Overview"

        if st.session_state.admin_navigation not in menu_options:
            st.session_state.admin_navigation = "🏠 Overview"

        selected_page = st.radio(
            "Navigation",
            menu_options,
            key="admin_navigation",
            label_visibility="collapsed"
        )

        st.divider()

        st.caption("SYSTEM ADMINISTRATOR")

        if st.button("🚪 Logout", use_container_width=True, key="admin_logout_button"):

            st.session_state.logged_in = False
            st.session_state.user = None

            st.session_state.pop("admin_navigation", None)

            st.rerun()

        st.markdown("---")

        st.caption("SalesSense AI | Admin Panel")


    # ======================================
    # DATABASE STATISTICS
    # ======================================

    with Session(engine) as db:

        total_users = db.query(User).filter(
            User.role == "user"
        ).count()

        active_users = db.query(User).filter(
            User.role == "user",
            User.is_active == True
        ).count()

        inactive_users = total_users - active_users

        total_datasets = db.query(Dataset).count()

        total_activities = db.query(ActivityLog).count()


    # ======================================
    # OVERVIEW PAGE
    # ======================================

    if selected_page == "🏠 Overview":

        st.title("Admin Dashboard")

        st.write(
            f"Welcome back, {admin_user['name']}! "
            "Here is your platform overview."
        )

        st.divider()

        # METRIC CARDS

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                "👥 Total Users",
                total_users
            )

        with col2:
            st.metric(
                "🟢 Active Users",
                active_users
            )

        with col3:
            st.metric(
                "🔴 Inactive Users",
                inactive_users
            )

        with col4:
            st.metric(
                "📁 Total Datasets",
                total_datasets
            )

        st.markdown("## 📊 Platform Analytics")

        left, right = st.columns([1, 1])

        # USER STATUS CHART

        with left:

            user_chart = pd.DataFrame({
                "Status": ["Active", "Inactive"],
                "Users": [active_users, inactive_users]
            })

            fig = px.pie(
                user_chart,
                names="Status",
                values="Users",
                hole=0.58,
                title="User Account Status",
                color="Status",
                color_discrete_map={
                    "Active": "#16A6A1",
                    "Inactive": "#EF6475"
                }
            )

            fig.update_layout(
                paper_bgcolor="white",
                plot_bgcolor="white",
                font_color="#263449",
                margin=dict(t=55, b=15, l=15, r=15),
                legend_title_text=""
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        # PLATFORM STATISTICS CHART

        with right:

            overview = pd.DataFrame({
                "Module": [
                    "Users",
                    "Datasets",
                    "Activities"
                ],
                "Count": [
                    total_users,
                    total_datasets,
                    total_activities
                ]
            })

            fig2 = px.bar(
                overview,
                x="Module",
                y="Count",
                title="Platform Statistics",
                color="Module",
                color_discrete_sequence=[
                    "#16A6A1",
                    "#805AD5",
                    "#F59E0B"
                ]
            )

            fig2.update_layout(
                paper_bgcolor="white",
                plot_bgcolor="white",
                font_color="#263449",
                showlegend=False,
                margin=dict(t=55, b=15, l=15, r=15)
            )

            st.plotly_chart(
                fig2,
                use_container_width=True
            )

        # RECENT USERS

        st.markdown("## 👥 Recent Registered Users")

        with Session(engine) as db:

            users = db.query(User).order_by(
                User.id.desc()
            ).limit(5).all()

            recent_users = []

            for account in users:

                recent_users.append({
                    "Name": account.name,
                    "Email": account.email,
                    "Role": account.role,
                    "Status": (
                        "Active" if account.is_active
                        else "Inactive"
                    )
                })

        if recent_users:

            st.dataframe(
                pd.DataFrame(recent_users),
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("No users registered yet.")


    # ======================================
    # USER MANAGEMENT
    # ======================================

    elif selected_page == "👥 User Management":

        st.title("👥 User Management")

        st.write(
            "View, monitor and manage registered users."
        )

        st.divider()

        with Session(engine) as db:

            users = db.query(User).order_by(
                User.id.desc()
            ).all()

            regular_users = [
                account for account in users
                if account.role == "user"
            ]

            st.metric(
                "Registered Users",
                len(regular_users)
            )

            st.markdown("### All User Accounts")

            if not regular_users:

                st.info("No regular users found.")

            else:

                user_data = []

                for account in regular_users:

                    user_data.append({
                        "ID": account.id,
                        "Name": account.name,
                        "Email": account.email,
                        "Status": (
                            "Active" if account.is_active
                            else "Inactive"
                        )
                    })

                st.dataframe(
                    pd.DataFrame(user_data),
                    use_container_width=True,
                    hide_index=True
                )

                st.divider()

                st.markdown("### Manage Account")

                selected_id = st.selectbox(
                    "Select User",
                    options=[
                        account.id for account in regular_users
                    ],
                    format_func=lambda uid: next(
                        f"{account.name} ({account.email})"
                        for account in regular_users
                        if account.id == uid
                    )
                )

                selected_user = next(
                    account for account in regular_users
                    if account.id == selected_id
                )

                if selected_user.is_active:

                    st.success("🟢 This account is active.")

                    if st.button(
                        "🔴 Deactivate User",
                        use_container_width=True
                    ):

                        with Session(engine) as update_db:

                            account = update_db.query(User).filter(
                                User.id == selected_id
                            ).first()

                            if account:
                                account.is_active = False

                                log_activity(
                                    admin_user["id"],
                                    "User Deactivated",
                                    f"Deactivated account: {account.email}"
                                )

                                update_db.commit()

                        st.success("User deactivated successfully!")
                        st.rerun()

                else:

                    st.error("🔴 This account is inactive.")

                    if st.button(
                        "🟢 Activate User",
                        use_container_width=True
                    ):

                        with Session(engine) as update_db:

                            account = update_db.query(User).filter(
                                User.id == selected_id
                            ).first()

                            if account:
                                account.is_active = True

                                log_activity(
                                    admin_user["id"],
                                    "User Activated",
                                    f"Activated account: {account.email}"
                                )

                                update_db.commit()

                        st.success("User activated successfully!")
                        st.rerun()


    # ======================================
    # DATASET MANAGEMENT
    # ======================================

    elif selected_page == "📁 Dataset Management":

        st.title("📁 Dataset Management")

        st.write(
            "Monitor and manage all uploaded sales datasets."
        )

        st.divider()

        with Session(engine) as db:

            datasets = (
                db.query(Dataset, User.name, User.email)
                .join(
                    User,
                    Dataset.owner_user_id == User.id
                )
                .order_by(Dataset.id.desc())
                .all()
            )

            st.metric(
                "Total Uploaded Datasets",
                len(datasets)
            )

            if not datasets:

                st.info("No datasets have been uploaded yet.")

            else:

                st.markdown("### Uploaded Datasets")

                for dataset, owner_name, owner_email in datasets:

                    with st.container(border=True):

                        col1, col2 = st.columns([4, 1])

                        with col1:

                            st.markdown(
                                f"### 📄 {dataset.filename}"
                            )

                            st.caption(
                                f"Owner: {owner_name} ({owner_email})"
                            )

                            st.write(
                                f"**Records:** {dataset.row_count}  |  "
                                f"**Type:** {dataset.file_type}  |  "
                                f"**Status:** {dataset.status}"
                            )

                        with col2:

                            if st.button(
                                "🗑️ Delete",
                                key=f"delete_{dataset.id}"
                            ):

                                st.session_state[
                                    f"confirm_delete_{dataset.id}"
                                ] = True

                        if st.session_state.get(
                            f"confirm_delete_{dataset.id}", False
                        ):

                            st.warning(
                                f"Confirm deletion of {dataset.filename}?"
                            )

                            yes_col, no_col = st.columns(2)

                            if yes_col.button(
                                "Confirm Delete",
                                key=f"yes_{dataset.id}"
                            ):

                                upload_root = (
                                    Path(__file__).resolve().parents[1]
                                    / "storage"
                                    / "uploads"
                                ).resolve()

                                file_path = (
                                    Path(dataset.stored_path).resolve()
                                    if dataset.stored_path
                                    else None
                                )

                                if file_path:

                                    if not file_path.is_relative_to(
                                        upload_root
                                    ):

                                        st.error(
                                            "Safety check failed. "
                                            "File is outside uploads folder."
                                        )
                                        st.stop()

                                    if file_path.is_file():
                                        file_path.unlink()

                                dataset_id = dataset.id
                                filename = dataset.filename

                                db.delete(dataset)
                                db.commit()

                                log_activity(
                                    admin_user["id"],
                                    "Dataset Deleted",
                                    f"Deleted dataset #{dataset_id}: {filename}"
                                )

                                st.session_state[
                                    f"confirm_delete_{dataset_id}"
                                ] = False

                                st.success(
                                    "Dataset deleted successfully!"
                                )

                                st.rerun()

                            if no_col.button(
                                "Cancel",
                                key=f"no_{dataset.id}"
                            ):

                                st.session_state[
                                    f"confirm_delete_{dataset.id}"
                                ] = False

                                st.rerun()


    # ======================================
    # ACTIVITY LOGS
    # ======================================

    elif selected_page == "📋 Activity Logs":

        st.title("📋 Activity Logs")

        st.write(
            "Monitor all important actions performed "
            "inside SalesSense AI."
        )

        st.divider()

        with Session(engine) as db:

            logs = (
                db.query(ActivityLog, User.name)
                .outerjoin(
                    User,
                    ActivityLog.user_id == User.id
                )
                .order_by(ActivityLog.id.desc())
                .limit(100)
                .all()
            )

            st.metric(
                "Total Recorded Activities",
                db.query(ActivityLog).count()
            )

            if not logs:

                st.info("No activity has been recorded yet.")

            else:

                log_data = []

                for log, user_name in logs:

                  ist = timezone(timedelta(hours=5, minutes=30))

            log_data.append({

                 "User": user_name or "Unknown",

                  "Action": log.action,

                  "Details": log.details or "",

                 "Date": (
                    log.created_at.replace(tzinfo=timezone.utc)
                    .astimezone(ist)
                    .strftime("%d-%m-%Y %I:%M:%S %p")
                    if log.created_at else ""
                    )

                })

            st.markdown("### Recent Activities")

            st.dataframe(
                    pd.DataFrame(log_data),
                    use_container_width=True,
                    hide_index=True
                )

            st.caption("Displaying the latest 100 activities.")
