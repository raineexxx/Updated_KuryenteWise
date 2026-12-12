import streamlit as st

from utils.auth import account_forms, get_current_user, sign_out
from utils.bottom_nav import build_pages, render_bottom_nav
from utils.state import autosave, init_guest, init_state
from utils.theme import inject_css
from utils.i18n import LANGS

st.set_page_config(page_title="KuryenteWise", page_icon="⚡", layout="wide", initial_sidebar_state="collapsed")
PAGES = build_pages()
current_page = st.navigation(PAGES, position="hidden")
inject_css()
user = get_current_user()  # guest-first: the app works without an account
with st.container(key="kw_authbar"):
    brand_col, lang_col, data_col, auth_col = st.columns([4, 2, 2, 2])
    brand_col.markdown("**⚡ KuryenteWise**")
    with lang_col:
        st.selectbox("Language", LANGS, key="lang", label_visibility="collapsed")
    with data_col:
        data_page = next(p for p in PAGES if p.title == "Data & Method")
        st.page_link(data_page, label="About the data", icon=":material/info:")
    with auth_col:
        if user:
            with st.popover("Account", icon=":material/person:"):
                st.text(user.email)
                st.button("Log out", on_click=sign_out)
            init_state()
        else:
            with st.popover("Log in / Sign up", icon=":material/login:"):
                st.caption("Continue as a guest anytime. An account is only needed to save your appliances and bills.")
                account_forms()
            init_guest()
render_bottom_nav(current_page, PAGES)
try:
    current_page.run()
finally:
    autosave()
