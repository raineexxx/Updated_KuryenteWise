"""Primary mobile navigation; all destinations remain available through page links."""
import streamlit as st
from utils.theme import STRETCH
from utils.i18n import ui

def menu():
    return (
        ("home.py", ui("Estimate", "Tantiya", "Banabana"), "Estimate", "home"),
        ("pages/1_Bill_History_and_Prediction.py", ui("Track", "Subaybayan", "Subay"), "Track", "history"),
        ("pages/2_Dashboard.py", ui("Save", "Magtipid", "Pagtipid"), "Save", "savings"),
        ("pages/5_Report.py", ui("Report", "Ulat", "Report"), "Report", "description"),
    )


def build_pages():
    return [
        st.Page("home.py", title=ui("Estimate", "Tantiya", "Banabana"), default=True),
        st.Page("pages/1_Bill_History_and_Prediction.py", title=ui("Track", "Subaybayan", "Subay")),
        st.Page("pages/2_Dashboard.py", title=ui("Dashboard", "Dashboard", "Dashboard")),
        st.Page("pages/3_Savings_Advisor.py", title=ui("Savings Advisor", "Tagapayo sa pagtitipid", "Tambag sa pagtipid")),
        st.Page("pages/4_What_If_Simulator.py", title=ui("What-If Simulator", "Subukan ang pagbabago", "Sulayi ang kausaban")),
        st.Page("pages/5_Report.py", title=ui("Report", "Ulat", "Report")),
        st.Page("pages/6_Data_and_Method.py", title=ui("Data & Method", "Datos at Paraan", "Datos ug Pamaagi")),
    ]


def render_bottom_nav(current_page, pages):
    primary = [pages[0], pages[1], pages[2], pages[5]]
    labels = menu()
    st.markdown("""<style>
.stApp .st-key-kw_bottom_nav{position:static;z-index:5;max-width:1180px;margin:0 auto 18px;background:transparent;border:0;padding:0}
.st-key-kw_bottom_nav a{min-height:44px;display:flex;flex-direction:row;align-items:center;justify-content:center;padding:8px;text-align:center;border:1px solid var(--kw-border,#e3e8f0);border-radius:12px;background:var(--secondary-background-color,#fff);color:#152238!important;opacity:1!important}
.st-key-kw_bottom_nav a *{color:#152238!important;opacity:1!important}
@media(max-width:700px){
.stApp .st-key-kw_bottom_nav{position:fixed;bottom:0;left:0;right:0;max-width:none;margin:0;z-index:999;background:var(--secondary-background-color,#fff);border-top:1px solid var(--kw-border,#e3e8f0);padding:4px 0 env(safe-area-inset-bottom,0px)}
.st-key-kw_bottom_nav a{min-height:52px;flex-direction:column;padding:4px;border:0;border-radius:8px;background:transparent}
.stApp [data-testid="stMainBlockContainer"]:has(.st-key-kw_bottom_nav){padding-bottom:calc(6.5rem + env(safe-area-inset-bottom,0px))}
}
</style>""", unsafe_allow_html=True)
    with st.container(key="kw_bottom_nav"):
        cols = st.columns(4)
        for col, page, (_, label, _, icon) in zip(cols, primary, labels):
            with col:
                st.page_link(page, label=label, icon=f":material/{icon}:", **STRETCH)
