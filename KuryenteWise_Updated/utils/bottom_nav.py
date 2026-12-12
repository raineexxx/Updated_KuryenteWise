"""Primary mobile navigation; all destinations remain available through page links."""
import streamlit as st
from utils.theme import STRETCH

MENU = (
    ("home.py", "Estimate", "Estimate", "home"),
    ("pages/1_Bill_History_and_Prediction.py", "Track", "Track", "history"),
    ("pages/2_Dashboard.py", "Save", "Save", "savings"),
    ("pages/5_Report.py", "Report", "Report", "description"),
)


def build_pages():
    return [
        st.Page("home.py", title="Estimate", default=True),
        st.Page("pages/1_Bill_History_and_Prediction.py", title="Track"),
        st.Page("pages/2_Dashboard.py", title="Save"),
        st.Page("pages/3_Savings_Advisor.py", title="Savings Advisor"),
        st.Page("pages/4_What_If_Simulator.py", title="What If Simulator"),
        st.Page("pages/5_Report.py", title="Report"),
        st.Page("pages/6_Data_and_Method.py", title="Data & Method"),
    ]


def render_bottom_nav(current_page, pages):
    primary = [pages[0], pages[1], pages[2], pages[5]]
    st.markdown("""<style>
.stApp .st-key-kw_bottom_nav{position:fixed;bottom:0;left:0;right:0;z-index:999;background:var(--secondary-background-color,#fff);border-top:1px solid var(--kw-border,#e3e8f0);padding-bottom:env(safe-area-inset-bottom,0px)}
.st-key-kw_bottom_nav{display:block;max-width:100%;margin:auto}
.st-key-kw_bottom_nav a{min-height:52px;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:4px;text-align:center}
.stApp [data-testid="stMainBlockContainer"]:has(.st-key-kw_bottom_nav){padding-bottom:calc(78px + env(safe-area-inset-bottom,0px))}
</style>""", unsafe_allow_html=True)
    with st.container(key="kw_bottom_nav"):
        cols = st.columns(4)
        for col, page, (_, label, _, icon) in zip(cols, primary, MENU):
            with col:
                st.page_link(page, label=label, icon=f":material/{icon}:", **STRETCH)
"""Primary mobile navigation; all destinations remain available through page links."""
import streamlit as st
from utils.theme import STRETCH

MENU = (
    ("home.py", "Estimate", "Estimate", "home"),
    ("pages/1_Bill_History_and_Prediction.py", "Track", "Track", "history"),
    ("pages/2_Dashboard.py", "Save", "Save", "savings"),
    ("pages/5_Report.py", "Report", "Report", "description"),
)


def build_pages():
    return [
        st.Page("home.py", title="Estimate", default=True),
        st.Page("pages/1_Bill_History_and_Prediction.py", title="Track"),
        st.Page("pages/2_Dashboard.py", title="Save"),
        st.Page("pages/3_Savings_Advisor.py", title="Savings Advisor"),
        st.Page("pages/4_What_If_Simulator.py", title="What If Simulator"),
        st.Page("pages/5_Report.py", title="Report"),
        st.Page("pages/6_Data_and_Method.py", title="Data & Method"),
    ]


def render_bottom_nav(current_page, pages):
    primary = [pages[0], pages[1], pages[2], pages[5]]
    st.markdown("""<style>
.stApp .st-key-kw_bottom_nav{position:static;z-index:5;max-width:1180px;margin:0 auto 18px;background:transparent;border:0;padding:0}
.st-key-kw_bottom_nav a{min-height:44px;display:flex;flex-direction:row;align-items:center;justify-content:center;padding:8px;text-align:center;border:1px solid var(--kw-border,#e3e8f0);border-radius:12px;background:var(--secondary-background-color,#fff)}
@media(max-width:700px){
.stApp .st-key-kw_bottom_nav{position:fixed;bottom:0;left:0;right:0;max-width:none;margin:0;z-index:999;background:var(--secondary-background-color,#fff);border-top:1px solid var(--kw-border,#e3e8f0);padding:4px 0 env(safe-area-inset-bottom,0px)}
.st-key-kw_bottom_nav a{min-height:52px;flex-direction:column;padding:4px;border:0;border-radius:8px;background:transparent}
.stApp [data-testid="stMainBlockContainer"]:has(.st-key-kw_bottom_nav){padding-bottom:calc(6.5rem + env(safe-area-inset-bottom,0px))}
}
</style>""", unsafe_allow_html=True)
    with st.container(key="kw_bottom_nav"):
        cols = st.columns(4)
        for col, page, (_, label, _, icon) in zip(cols, primary, MENU):
            with col:
                st.page_link(page, label=label, icon=f":material/{icon}:", **STRETCH)
