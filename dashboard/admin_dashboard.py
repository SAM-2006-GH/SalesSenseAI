
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path
from sqlalchemy.orm import Session

from database.connection import engine
from database.models import User, Dataset, ActivityLog


# ==========================================
# ACTIVITY LOG FUNCTION
# ==========================================

def log_activity(db, user_id, action, details):
    activity = ActivityLog(
        user_id=user_id,
        action=action,
        details=details
    )
    db.add(activity)


# ==========================================
# ADMIN DASHBOARD
# ==========================================

def show_admin_dashboard(admin_user):

    # ======================================
    # PROFESSIONAL ADMIN THEME
    # ======================================

    st.markdown("""
    <style>

    /* MAIN BACKGROUND */
    .stApp {
        background-color: #F3F6FB;
    }

    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 1500px;
    }

    /* NAVY SIDEBAR */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #101B35, #1B2D4D);
    }

    [data-testid="stSidebar"] * {
        color: #F1F5F9;
    }

    [data-testid="stSidebar"] hr {
        border-color: #40516F;
    }

    /* SIDEBAR RADIO NAVIGATION */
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
        background: #293D60;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
        background: #16A6A1;
        border-left: 4px solid white;
    }

    /* HEADINGS */
    .main h1, .main h2, .main h3 {
        color: #17243D !important;
        font-weight: 700;
    }

    .main p {
        color: #52627A;
    }

    /* METRIC CARDS */
    [data-testid="stMetric"] {
        background: white;
        border: 1px solid #DCE4EF;
        border-radius: 14px;
        padding: 20px;
        box-shadow: 0 4px 12px rgba(20,40,80,0.06);
    }

    [data-testid="stMetricLabel"] {
        color: #52627A !important;
    }

    [data-testid="stMetricValue"] {
        color: #14213D !important;
        font-weight: 700;
    }

    /* BUTTONS */
    .stButton > button {
        background: #16A6A1;
        color: white !important;
        border: none;
        border-radius: 9px;
        font-weight: 600;
        padding: 10px 15px;
    }

    .stButton > button:hover {
        background: #11847F;
        color: white !important;
    }

    /* TABLES */
    [data-testid="stDataFrame"] {
        background: white;
        border-radius: 12px;
    }

    /* INPUTS */
    .stTextInput input,
    .stSelectbox div[data-baseweb="select"] {
        background-color: white;
        color: #17243D;
    }

    /* DIVIDERS */
    .main hr {
        border-color: #DCE4EF;
    }

    </style>
    """, unsafe_allow_html=True)

    # ======================================
    # SIDEBAR NAVIGATION
    # ======================================

    with st.sidebar:

        st.markdown("""
        <h1 style="color:white; font-size:25px;">
            📊 SalesSense AI
        </h1>
        <p style="color:#B8C7DD;">
            Admin Control Center
        </p>
        <hr>
        """, unsafe_allow_html=True)

        st.markdown(f"### 👋 {admin_user['name']}")
        st.caption("ADMINISTRATOR")

        menu_options = [
            "🏠 Dashboard",
            "👥 Manage Users",
            "📁 Dataset Management",
            "📋 Activity Logs"
        ]

        if "admin_navigation" not in st.session_state:
            st.session_state.admin_navigation = "🏠 Dashboard"

        if st.session_state.admin_navigation not in menu_options:
            st.session_state.admin_navigation = "🏠 Dashboard"

        menu = st.radio(
            "Admin Navigation",
            menu_options,
            key="admin_navigation",
            label_visibility="collapsed"
        )

        st.markdown("---")

        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.user = None
            st.session_state.pop("admin_navigation", None)
            st.rerun()

    # ======================================
    # DATABASE INFORMATION
    # ======================================

    with Session(engine) as db:

        total_users = db.query(User).filter(
            User.role == "user"
        ).count()

        active_users = db.query(User).filter(
            User.role == "user",
            User.is_active == True
        ).count()

        inactive_users = db.query(User).filter(
            User.role == "user",
            User.is_active == False
        ).count()

        total_datasets = db.query(Dataset).count()

        total_activities = db.query(ActivityLog).count()

        # ==================================
        # DASHBOARD OVERVIEW
        # ==================================

        if menu == "🏠 Dashboard":

            st.title("Admin Dashboard")

            st.write(
                f"Welcome back, {admin_user['name']}! "
                "Here's your platform overview."
            )

            st.divider()

            # STATISTICS CARDS

            c1, c2, c3, c4 = st.columns(4)

            with c1:
                st.metric("👥 Total Users", total_users)

            with c2:
                st.metric("🟢 Active Users", active_users)

            with c3:
                st.metric("🔴 Inactive Users", inactive_users)

            with c4:
                st.metric("📁 Total Datasets", total_datasets)

            st.markdown("### 📊 Platform Overview")

            left, right = st.columns(2)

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
                    hole=0.55,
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
                    margin=dict(t=55, b=20, l=20, r=20)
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
                    margin=dict(t=55, b=20, l=20, r=20)
                )

                st.plotly_chart(
                    fig2,
                    use_container_width=True
                )

            # QUICK ACCESS

            st.markdown("### ⚡ Quick Access")

            q1, q2, q3 = st.columns(3)

            with q1:
                st.button(
                    "👥 Manage Users",
                    use_container_width=True,
                    on_click=lambda: setattr(
                        st.session_state,
                        "admin_navigation",
                        "👥 Manage Users"
                    )
                )

            with q2:
                st.button(
                    "📁 Manage Datasets",
                    use_container_width=True,
                    on_click=lambda: setattr(
                        st.session_state,
                        "admin_navigation",
                        "📁 Dataset Management"
                    )
                )

            with q3:
                st.button(
                    "📋 Activity Logs",
                    use_container_width=True,
                    on_click=lambda: setattr(
                        st.session_state,
                        "admin_navigation",
                        "📋 Activity Logs"
                    )
                )

        # ==================================
        # MANAGE USERS
        # ==================================

        elif menu == "👥 Manage Users":

            st.title("👥 User Management")

            st.write(
                "View and manage registered platform users."
            )

            users = db.query(User).order_by(
                User.id.desc()
            ).all()

            if users:

                user_data = []

                for u in users:
                    user_data.append({
                        "ID": u.id,
                        "Name": u.name,
                        "Email": u.email,
                        "Role": u.role,
                        "Status": (
                            "Active" if u.is_active
                            else "Inactive"
                        )
                    })

                st.dataframe(
                    pd.DataFrame(user_data),
                    use_container_width=True,
                    hide_index=True
                )

                st.divider()

                st.markdown("### Manage an Account")

                manageable_users = [
                    u for u in users
                    if u.role == "user"
                ]

                if manageable_users:

                    selected_id = st.selectbox(
                        "Select User",
                        options=[u.id for u in manageable_users],
                        format_func=lambda uid: next(
                            f"{u.name} ({u.email})"
                            for u in manageable_users
                            if u.id == uid
                        )
                    )

                    selected_user = next(
                        u for u in manageable_users
                        if u.id == selected_id
                    )

                    status = (
                        "Active" if selected_user.is_active
                        else "Inactive"
                    )

                    st.info(f"Current status: {status}")

                    if selected_user.is_active:

                        if st.button(
                            "🔴 Deactivate User",
                            use_container_width=True
                        ):

                            selected_user.is_active = False

                            log_activity(
                                db,
                                admin_user["id"],
                                "User Deactivated",
                                f"Deactivated user: {selected_user.email}"
                            )

                            db.commit()

                            st.success(
                                "User deactivated successfully!"
                            )
                            st.rerun()

                    else:

                        if st.button(
                            "🟢 Activate User",
                            use_container_width=True
                        ):

                            selected_user.is_active = True

                            log_activity(
                                db,
                                admin_user["id"],
                                "User Activated",
                                f"Activated user: {selected_user.email}"
                            )

                            db.commit()

                            st.success(
                                "User activated successfully!"
                            )
                            st.rerun()

                else:
                    st.info(
                        "No regular users available to manage."
                    )

            else:
                st.info("No registered users found.")

        # ==================================
        # DATASET MANAGEMENT
        # ==================================

        elif menu == "📁 Dataset Management":

            st.title("📁 Dataset Management")

            st.write(
                "View and manage all uploaded datasets."
            )

            datasets = db.query(Dataset).order_by(
                Dataset.uploaded_at.desc()
            ).all()

            users = db.query(User).all()

            user_lookup = {
                u.id: u.name for u in users
            }

            if datasets:

                dataset_data = []

                for d in datasets:
                    dataset_data.append({
                        "ID": d.id,
                        "Filename": d.filename,
                        "Owner": user_lookup.get(
                            d.owner_user_id,
                            "Unknown"
                        ),
                        "File Type": d.file_type,
                        "Records": d.row_count,
                        "Status": d.status,
                        "Uploaded": str(d.uploaded_at)
                    })

                st.dataframe(
                    pd.DataFrame(dataset_data),
                    use_container_width=True,
                    hide_index=True
                )

                st.divider()

                st.markdown("### 🗑️ Delete Dataset")

                selected_dataset_id = st.selectbox(
                    "Select Dataset",
                    options=[d.id for d in datasets],
                    format_func=lambda did: next(
                        f"{d.filename} (ID: {d.id})"
                        for d in datasets
                        if d.id == did
                    )
                )

                confirm_delete = st.checkbox(
                    "I confirm that I want to delete this dataset."
                )

                if st.button(
                    "Delete Selected Dataset",
                    disabled=not confirm_delete
                ):

                    selected_dataset = db.query(Dataset).filter(
                        Dataset.id == selected_dataset_id
                    ).first()

                    if selected_dataset:

                        if not selected_dataset.stored_path:
                            st.error(
                                "Dataset file path is missing. "
                                "The database record was not deleted."
                            )
                            st.stop()

                        upload_root = (
                            Path(__file__).resolve().parents[1]
                            / "storage"
                            / "uploads"
                        ).resolve()

                        stored_path = Path(
                            selected_dataset.stored_path
                        )

                        if not stored_path.is_absolute():
                            stored_path = (
                                Path(__file__).resolve().parents[1]
                                / stored_path
                            )

                        stored_path = stored_path.resolve()

                        if stored_path.is_relative_to(upload_root):

                            if stored_path.is_file():
                                stored_path.unlink()

                            elif stored_path.exists():
                                st.error(
                                    "Selected path is not a file. "
                                    "Database record was not deleted."
                                )
                                st.stop()

                        else:
                            st.error(
                                "Safety check failed. "
                                "The file is outside the uploads folder."
                            )
                            st.stop()

                        deleted_filename = selected_dataset.filename

                        db.delete(selected_dataset)

                        log_activity(
                            db,
                            admin_user["id"],
                            "Dataset Deleted",
                            f"Deleted dataset: {deleted_filename}"
                        )

                        db.commit()

                        st.success(
                            "Dataset deleted successfully!"
                        )

                        st.rerun()

            else:
                st.info("No datasets uploaded yet.")

        # ==================================
        # ACTIVITY LOGS
        # ==================================

        elif menu == "📋 Activity Logs":

            st.title("📋 Activity Logs")

            st.write(
                "Monitor important actions performed on the platform."
            )

            activities = db.query(ActivityLog).order_by(
                ActivityLog.created_at.desc()
            ).limit(100).all()

            if activities:

                activity_data = []

                for a in activities:

                    activity_user = (
                        db.query(User).filter(
                            User.id == a.user_id
                        ).first()
                        if a.user_id else None
                    )

                    activity_data.append({
                        "ID": a.id,
                        "User": (
                            activity_user.name
                            if activity_user else "System"
                        ),
                        "Action": a.action,
                        "Details": a.details,
                        "Date": str(a.created_at)
                    })

                st.dataframe(
                    pd.DataFrame(activity_data),
                    use_container_width=True,
                    hide_index=True
                )

                st.caption(
                    "Showing the latest 100 activities."
                )

            else:
                st.info("No activity logs available yet.")
