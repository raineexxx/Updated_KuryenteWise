import streamlit as st
import plotly.express as px
from utils.theme import STRETCH, hero, style_fig, PALETTE, empty_state
from utils.estimator import build_table
from utils.i18n import empty_text
from models.predictor import chronological

st.set_page_config(page_title="Dashboard", page_icon="📊", layout="wide")
hero("Dashboard", "See which appliances drive your bill.")
nav_a, nav_b = st.columns(2)
nav_a.page_link("pages/3_Savings_Advisor.py", label="Open savings tips", icon=":material/lightbulb:")
nav_b.page_link("pages/4_What_If_Simulator.py", label="Open What-If simulator", icon=":material/tune:")

apps = st.session_state["appliances"]
if not apps:
    empty_state("📭", empty_text("appliances") + " You can also load demo data from Home.")
    st.stop()

table = build_table(apps, st.session_state["rate"])
c = st.columns(2)
bar = px.bar(table.sort_values("kWh/month"), x="kWh/month", y="Appliance", orientation="h",
             title="Consumption per appliance (kWh/month)", color_discrete_sequence=PALETTE)
c[0].plotly_chart(style_fig(bar), **STRETCH)
pie = px.pie(table, names="Appliance", values="Cost (PHP)", title="Share of monthly cost", hole=0.45,
             color_discrete_sequence=PALETTE)
c[1].plotly_chart(style_fig(pie), **STRETCH)
top = table.sort_values("Cost (PHP)", ascending=False).iloc[0]
st.success(f"**{top['Appliance']}** is your biggest cost: PHP {top['Cost (PHP)']:,.0f} per month.")

hist = chronological(st.session_state["history"])
if hist:
    MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    st.subheader("Monthly trend")
    labels = [f"{MONTHS[x['month'] - 1]} {x['year']}" for x in hist]
    t = st.columns(2)
    line = px.line(x=labels, y=[x["kwh"] for x in hist], markers=True, title="Consumption per month (kWh)",
                   labels={"x": "", "y": "kWh"}, color_discrete_sequence=PALETTE)
    t[0].plotly_chart(style_fig(line), **STRETCH)
    bars = px.bar(x=labels, y=[x["bill"] for x in hist], title="Bill per month (PHP)",
                  labels={"x": "", "y": "PHP"}, color_discrete_sequence=PALETTE)
    t[1].plotly_chart(style_fig(bars), **STRETCH)
else:
    st.info(empty_text("trend"))
