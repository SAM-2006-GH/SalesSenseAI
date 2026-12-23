
import streamlit as st
import base64
from pathlib import Path
from database.connection import engine
from database.models import Base
from auth.authentication import register_user, login_user
from admin.dashboard import show_admin_dashboard
from dashboard.user_dashboard import show_user_dashboard

# Create database tables if they do not exist
Base.metadata.create_all(bind=engine)
# =====================================
# PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="SalesSense AI",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
[data-testid="stAppDeployButton"] {
    display: none !important;
}
</style>
""", unsafe_allow_html=True)


# =====================================
# PROFESSIONAL LOGIN PAGE CSS
# =====================================

st.markdown("""
<style>

.stApp {
    background: #F2F5FA;
}

[data-testid="stHeader"] {
    background: transparent;
}

.main .block-container {
    max-width: 1250px;
    padding-top: 3rem;
    padding-bottom: 1rem;
}

.brand-panel {
    background: linear-gradient(145deg, #081A36, #123C62);
    padding: 45px 35px;
    border-radius: 20px;
    min-height: 620px;
    height: 620px;
    box-sizing: border-box;
    color: white;
}

.brand-top {
    display: flex;
    align-items: center;
    gap: 14px;
    margin-bottom: 35px;
}

.brand-logo {
    width: 58px;
    height: 58px;
    background: #18C5BD;
    border-radius: 15px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 30px;
    flex-shrink: 0;
}

.brand-name {
    font-size: 27px;
    font-weight: 800;
    color: white;
}

.brand-tagline {
    color: #18C5BD;
    font-size: 11px;
    letter-spacing: 2px;
    font-weight: 700;
    margin-top: 4px;
}

.brand-panel h2 {
    font-size: 38px;
    font-weight: 800;
    line-height: 1.35;
    margin-top: 15px;
}

.brand-panel p {
    color: #D5E5F5;
    font-size: 15px;
    line-height: 1.8;
}

.brand-feature {
    background: rgba(255,255,255,0.08);
    border: 1px solid rgba(255,255,255,0.12);
    padding: 14px 16px;
    border-radius: 10px;
    color: white;
    font-size: 15px;
    margin-bottom: 12px;
}

.brand-accent {
    color: #18C5BD;
}

.login-heading {
    color: #102746;
    font-size: 30px;
    font-weight: 750;
}

.stTextInput input {
    background: #F8FAFC;
    border: 1px solid #D5DFEA;
    border-radius: 9px;
    height: 45px;
}

.stButton button {
    background: linear-gradient(90deg, #0DACA9, #087E91);
    color: white;
    border: none;
    border-radius: 9px;
    height: 45px;
    font-weight: 650;
}

.stButton button:hover {
    background: #087E91;
    color: white;
    border: none;
}

[data-testid="stVerticalBlockBorderWrapper"] {
    background: white;
    border: 1px solid #E0E7F0;
    border-radius: 18px;
    padding: 25px;
    box-sizing: border-box;
}

/* Mobile Responsive Design */
@media screen and (max-width: 768px) {

    .block-container {
        padding: 1rem 0.8rem !important;
        max-width: 100% !important;
    }

    h1 {
        font-size: 1.6rem !important;
    }

    h2 {
        font-size: 1.3rem !important;
    }

    h3 {
        font-size: 1.1rem !important;
    }

    [data-testid="stHorizontalBlock"] {
        flex-wrap: wrap !important;
        gap: 0.8rem !important;
    }

    [data-testid="column"] {
        min-width: 100% !important;
        flex: 1 1 100% !important;
    }

    [data-testid="stMetric"] {
        padding: 0.7rem !important;
    }

    [data-testid="stDataFrame"] {
        overflow-x: auto !important;
    }

    button {
        max-width: 100%;
    }
}

</style>
""", unsafe_allow_html=True)


# =====================================
# SESSION MANAGEMENT
# =====================================

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "user" not in st.session_state:
    st.session_state.user = None


# =====================================
# LOGIN FUNCTION
# =====================================

def handle_login(email, password, expected_role):

    if not email.strip() or not password:
        st.warning("Please enter your email and password.")
        return

    user = login_user(email.strip(), password)

    if not user:
        st.error("Invalid email or password.")
        return

    actual_role = str(user.get("role", "")).strip().lower()

    if actual_role != expected_role:
        st.error(
            f"This account is not registered as an {expected_role} account."
        )
        return

    st.session_state.logged_in = True
    st.session_state.user = user

    st.rerun()


# =====================================
# LOGIN SCREEN
# =====================================

if not st.session_state.logged_in:

    # Correct path for both local PC and Streamlit Cloud
    BASE_DIR = Path(__file__).resolve().parent
    LOGO_PATH = BASE_DIR / "assets" / "logo.png"

    left, right = st.columns([1, 1], gap="large")

    # =====================================
    # LEFT BRANDING PANEL
    # =====================================

    with left:

        if LOGO_PATH.is_file():

            with open(LOGO_PATH, "rb") as logo_file:
                logo_base64 = base64.b64encode(
                    logo_file.read()
                ).decode("utf-8")

            logo_html = f"""
                <img
                    src="data:image/png;base64,{logo_base64}"
                    style="width:190px; height:auto; object-fit:contain;"
                >
            """

        else:

            logo_html = """
                <div style="
                    color:#18C5BD;
                    font-size:28px;
                    font-weight:800;
                    margin-bottom:10px;
                ">
                    📊 SalesSense AI
                </div>
            """

        st.html(f"""
        <div class="brand-panel">

            <div style="margin-bottom:35px;">
                {logo_html}
            </div>

            <h2 style="color:white; font-size:38px;">
                Analyze.<br>
                Predict.<br>
                <span style="color:#18C5BD;">Grow.</span>
            </h2>

            <p>
                Turn your sales data into meaningful insights
                and make smarter business decisions.
            </p>

            <br>

            <div class="brand-feature">
                📈 &nbsp; Sales Performance Analytics
            </div>

            <div class="brand-feature">
                🤖 &nbsp; AI-Based Sales Prediction
            </div>

            <div class="brand-feature">
                📁 &nbsp; Smart Dataset Management
            </div>

        </div>
        """)

    # =====================================
    # RIGHT LOGIN CARD
    # =====================================

    with right:

        with st.container(border=True):

            st.markdown(
                '<div class="login-heading">Welcome Back!</div>',
                unsafe_allow_html=True
            )

            st.caption("Sign in to continue to SalesSense AI.")

            admin_tab, user_tab, register_tab = st.tabs(
                ["🔐 Admin Login", "👤 User Login", "✚ Register"]
            )

            # ADMIN LOGIN
            with admin_tab:

                st.subheader("Administrator Access")

                admin_email = st.text_input(
                    "Admin Email",
                    key="admin_email"
                )

                admin_password = st.text_input(
                    "Admin Password",
                    type="password",
                    key="admin_password"
                )

                if st.button(
                    "Login as Admin",
                    key="admin_login_button",
                    use_container_width=True
                ):
                    handle_login(
                        admin_email,
                        admin_password,
                        "admin"
                    )

            # USER LOGIN
            with user_tab:

                st.subheader("User Access")

                user_email = st.text_input(
                    "Email Address",
                    key="user_email"
                )

                user_password = st.text_input(
                    "Password",
                    type="password",
                    key="user_password"
                )

                if st.button(
                    "Login as User",
                    key="user_login_button",
                    use_container_width=True
                ):
                    handle_login(
                        user_email,
                        user_password,
                        "user"
                    )

            # REGISTRATION
            with register_tab:

                st.subheader("Create Your Account")

                name = st.text_input(
                    "Full Name",
                    key="register_name"
                )

                email = st.text_input(
                    "Email Address",
                    key="register_email"
                )

                password = st.text_input(
                    "Create Password",
                    type="password",
                    key="register_password"
                )

                if st.button(
                    "Create Account",
                    key="register_button",
                    use_container_width=True
                ):

                    if not name.strip() or not email.strip() or not password:
                        st.warning("Please fill in all fields.")

                    elif len(password) < 8:
                        st.warning(
                            "Password must contain at least 8 characters."
                        )

                    else:

                        success, message = register_user(
                            name.strip(),
                            email.strip(),
                            password
                        )

                        if success:
                            st.success(message)
                        else:
                            st.error(message)

            st.divider()

            st.caption("🔒 Secure access | SalesSense AI")


# =====================================
# DASHBOARD REDIRECTION
# =====================================

else:

    user = st.session_state.user

    if not user:

        st.session_state.logged_in = False
        st.session_state.user = None

        st.rerun()

    else:

        role = str(user.get("role", "")).strip().lower()

        if role == "admin":

            show_admin_dashboard(user)

        elif role == "user":

            show_user_dashboard(user)

        else:

            st.error("Invalid account role.")
