import streamlit as st

from utils.auth import account_forms, get_current_user, sign_out
from utils.bottom_nav import build_pages, render_bottom_nav
from utils.state import autosave, init_guest, init_state
from utils.theme import inject_css
from utils.i18n import LANGS, ui

st.set_page_config(page_title="KuryenteWise", page_icon="⚡", layout="wide", initial_sidebar_state="collapsed")
st.session_state.setdefault("lang", "Bisaya")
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
        st.page_link(data_page, label=ui("About the data", "Tungkol sa datos", "Mahitungod sa datos"), icon=":material/info:")
    with auth_col:
        if user:
            with st.popover("Account", icon=":material/person:"):
                st.text(user.email)
                st.button("Log out", on_click=sign_out)
            init_state()
        else:
            with st.popover(ui("Log in / Sign up", "Mag-log in / Mag-sign up", "Log in / Pag-sign up"), icon=":material/login:"):
                st.caption(ui("Continue as a guest anytime. An account is only needed to save your appliances and bills.", "Maaari kang magpatuloy bilang bisita. Kailangan lang ng account para mai-save ang mga appliance at bill mo.", "Pwede ka magpadayon isip bisita. Kinahanglan lang og account aron ma-save ang imong mga gamit ug bill."))
                account_forms()
            init_guest()
render_bottom_nav(current_page, PAGES)
try:
    current_page.run()
finally:
    autosave()
