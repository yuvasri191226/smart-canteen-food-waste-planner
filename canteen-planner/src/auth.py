"""Demo authentication and login screen for PrepWise Canteen."""
import hashlib
import hmac
import streamlit as st
from src import ui

_SALT = "prepwise-canteen-salt"


def _hash_pw(password: str) -> str:
    return hashlib.sha256(f"{_SALT}:{password}".encode("utf-8")).hexdigest()


# Demo accounts for local/prototype use
USERS = {
    "manager": {
        "name": "Canteen Manager",
        "role": "Manager",
        "password_hash": _hash_pw("prepwise123"),
    },
    "chef": {
        "name": "Head Chef",
        "role": "Kitchen Staff",
        "password_hash": _hash_pw("kitchen123"),
    },
}


def verify_credentials(username: str, password: str) -> dict | None:
    """Return user metadata dict if credentials match, else None."""
    key = username.strip().lower()
    record = USERS.get(key)
    if not record:
        return None
    if not hmac.compare_digest(record["password_hash"], _hash_pw(password)):
        return None
    return {"username": key, "name": record["name"], "role": record["role"]}


def _render_login_page() -> None:
    ui.html(
        "<style>"
        '[data-testid="stSidebar"],[data-testid="collapsedControl"]{display:none}'
        ".login-hero{border-radius:24px;padding:28px 30px;color:#fff;margin-bottom:18px;"
        "background:linear-gradient(120deg,#2E1065 0%,#5B21B6 55%,#9D174D 100%);"
        "display:flex;justify-content:space-between;align-items:center;gap:16px;"
        "box-shadow:0 18px 40px rgba(76,29,149,.25)}"
        ".login-hero h1{font-family:'DM Serif Display',serif;color:#fff;font-size:2.3rem;margin:0;line-height:1.1}"
        ".login-hero h1 em{color:#FFD43B;font-style:normal}"
        ".demo-creds{margin-top:14px;padding:12px 14px;border-radius:14px;background:#F6F5FB;"
        "border:1px solid #E9E5F5;font-size:.84rem;color:#3E3859;line-height:1.6}"
        ".demo-creds code{background:#EDE9FE;color:#4C1D95;padding:1px 6px;border-radius:6px;font-weight:600}"
        "</style>"
    )
    _, center, _ = st.columns([1, 1.35, 1])
    with center:
        ui.html(
            '<div class="login-hero">'
            '<div><span class="chip">Synthetic demo</span>'
            '<h1>Prep<em>Wise</em></h1>'
            '<div style="opacity:.92;margin-top:6px">Smart Canteen Food Waste Planner</div></div>'
            f'<div style="display:flex;gap:8px">{ui.art("chicken_biryani", 64)}{ui.art("veg_meals", 64)}</div>'
            "</div>"
        )
        with st.container(key="card_login"):
            st.subheader("Sign in to your canteen")
            with st.form("login_form", border=False):
                username = st.text_input("Username", placeholder="e.g. manager", key="login_username")
                password = st.text_input("Password", type="password", placeholder="Enter your password", key="login_password")
                submitted = st.form_submit_button("Sign in", type="primary", use_container_width=True, icon=":material/login:")
                if submitted:
                    user = verify_credentials(username, password)
                    if user:
                        st.session_state["auth_user"] = user
                        st.rerun()
                    else:
                        st.error("Invalid username or password.")
            ui.html(
                '<div class="demo-creds">'
                "<b>Demo accounts</b><br>"
                "Manager: <code>manager</code> / <code>prepwise123</code><br>"
                "Kitchen Staff: <code>chef</code> / <code>kitchen123</code>"
                "</div>"
            )


def require_login() -> dict:
    """Gate the app behind login; stops execution if unauthenticated."""
    user = st.session_state.get("auth_user")
    if not user:
        _render_login_page()
        st.stop()
    return user


def sidebar_account(user: dict) -> None:
    """Render signed-in user info and sign-out action in the sidebar."""
    ui.html(
        '<div style="background:#2A1B52;border:1px solid #43307A;border-radius:14px;'
        'padding:10px 12px;margin:10px 0 12px;font-size:.84rem;color:#F4F1FF">'
        f'<div style="font-weight:700">{user["name"]}</div>'
        f'<div style="opacity:.75;font-size:.76rem">{user["role"]} · @{user["username"]}</div>'
        "</div>"
    )
    if st.button("Sign out", key="logout_btn", icon=":material/logout:", use_container_width=True):
        st.session_state.pop("auth_user", None)
        st.rerun()
