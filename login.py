import streamlit as st
import hashlib

# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="SMS | Login",
    page_icon="🎓",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# ---------------- DEMO USER ACCOUNTS ----------------
# Demo credentials only. Replace with a database later.

users = {
    "admin": {
        "password": "e86f78a8a3caf0b60d8e74e5942aa6d86dc150cd3c03338aef25b7d2d7e3acc7",
        "role": "Administrator"
    },
    "teacher": {
        "password": "d041c3d3ca4ed64c5b54c5d807bd9a0bd2d6ae3609ecd2d06ac383db449360e1",
        "role": "Teacher"
    },
    "student": {
        "password": "b2a1f4fd0a460606b34c8913e2981dac8d2e283d778aba586c416ee2629bfa54",
        "role": "Student"
    }
}

# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>

.stApp {
    background: linear-gradient(135deg, #071629, #102b49, #173c5b);
    color: white;
}

header, footer {
    visibility: hidden;
}

#MainMenu {
    visibility: hidden;
}

.block-container {
    padding-top: 3rem;
    max-width: 650px;
}

.login-heading {
    text-align: center;
    color: #ffffff;
    font-size: 34px;
    font-weight: 800;
    margin-bottom: 5px;
}

.login-subtitle {
    text-align: center;
    color: #c3d0df;
    font-size: 15px;
    margin-bottom: 25px;
}

.logo {
    text-align: center;
    font-size: 55px;
    margin-bottom: 5px;
}

[data-testid="stForm"] {
    background: #ffffff;
    padding: 30px;
    border-radius: 18px;
    border: 1px solid #d5b45b;
}

[data-testid="stForm"] label {
    color: #142b43 !important;
    font-weight: 600 !important;
}

[data-testid="stForm"] input {
    border-radius: 9px;
}

[data-testid="stForm"] button {
    background: #c6a34a;
    color: #071629;
    border: none;
    border-radius: 9px;
    height: 45px;
    font-weight: bold;
    width: 100%;
}

[data-testid="stForm"] button:hover {
    background: #e0bf69;
    color: #071629;
}

.footer-text {
    text-align: center;
    color: #b7c6d7;
    font-size: 12px;
    margin-top: 25px;
}

</style>
""", unsafe_allow_html=True)


# ---------------- SESSION STATE ----------------

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "username" not in st.session_state:
    st.session_state.username = ""


# ---------------- LOGIN FUNCTION ----------------

def login_user(username, password):

    username = username.strip().lower()

    if username not in users:
        return False

    entered_hash = hashlib.sha256(
        password.encode()
    ).hexdigest()

    if entered_hash == users[username]["password"]:
        st.session_state.logged_in = True
        st.session_state.username = username
        return True

    return False


# ---------------- DASHBOARD ----------------

if st.session_state.logged_in:

    username = st.session_state.username
    role = users[username]["role"]

    st.markdown(
        "<div class='logo'>🎓</div>",
        unsafe_allow_html=True
    )

    st.title("Student Management System")

    st.success(f"Welcome, {username.title()}!")

    st.write(f"**Account Role:** {role}")

    st.divider()

    st.subheader("Dashboard")

    col1, col2, col3 = st.columns(3)

    col1.metric("Students", "0")
    col2.metric("Teachers", "0")
    col3.metric("Courses", "0")

    st.info("Your login was successful. Dashboard is ready.")

    if st.button("Logout", use_container_width=True):
        st.session_state.logged_in = False
        st.session_state.username = ""
        st.rerun()


# ---------------- LOGIN PAGE ----------------

else:

    st.markdown(
        "<div class='logo'>🎓</div>",
        unsafe_allow_html=True
    )

    st.markdown(
        "<div class='login-heading'>Welcome Back!</div>",
        unsafe_allow_html=True
    )

    st.markdown(
        "<div class='login-subtitle'>"
        "STUDENT MANAGEMENT SYSTEM<br>"
        "Secure University Portal"
        "</div>",
        unsafe_allow_html=True
    )

    with st.form("login_form"):

        st.markdown(
            "<h3 style='color:#142b43;text-align:center;'>"
            "Account Login"
            "</h3>",
            unsafe_allow_html=True
        )

        username = st.text_input(
            "Username",
            placeholder="Enter your username"
        )

        password = st.text_input(
            "Password",
            placeholder="Enter your password",
            type="password"
        )

        submit = st.form_submit_button(
            "LOGIN",
            use_container_width=True
        )

    if submit:

        if not username or not password:
            st.warning("Please enter username and password.")

        elif login_user(username, password):
            st.success("Login successful!")
            st.rerun()

        else:
            st.error("Invalid username or password.")

    st.markdown(
        "<div class='footer-text'>"
        "© 2026 Student Management System<br>"
        "Professional University Administration Portal"
        "</div>",
        unsafe_allow_html=True
    )
