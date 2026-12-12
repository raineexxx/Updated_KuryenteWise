import streamlit as st
import plotly.express as px
from utils.theme import STRETCH, hero, style_fig, PALETTE, empty_state
from utils.estimator import build_table
from utils.i18n import empty_text
from models.predictor import chronological
from utils.i18n import ui

st.set_page_config(page_title="Dashboard", page_icon="📊", layout="wide")
hero(ui("Dashboard", "Dashboard", "Dashboard"), ui("See which appliances drive your bill.", "Tingnan kung aling mga appliance ang nagpapalaki ng bill mo.", "Tan-awa kung unsang appliances ang dako og konsumo sa imong bayranan."))
nav_a, nav_b = st.columns(2)
nav_a.page_link("pages/3_Savings_Advisor.py", label=ui("Open savings tips", "Buksan ang mga tip sa pagtitipid", "Ablihi ang mga tip sa pagtipid"), icon=":material/lightbulb:")
nav_b.page_link("pages/4_What_If_Simulator.py", label=ui("Open What-If simulator", "Buksan ang What-If", "Ablihi ang What-If"), icon=":material/tune:")

apps = st.session_state["appliances"]
if not apps:
    empty_state("📭", empty_text("appliances") + " " + ui("You can also load demo data from Home.", "Maaari ka ring mag-load ng demo data sa Home.", "Mahimo ka usab mag-load og demo data sa Home."))
    st.stop()

table = build_table(apps, st.session_state["rate"])
c = st.columns(2)
bar = px.bar(table.sort_values("kWh/month"), x="kWh/month", y="Appliance", orientation="h",
             title=ui("Consumption per appliance (kWh/month)", "Konsumo bawat appliance (kWh/buwan)", "Konsumo kada appliance (kWh/bulan)"), color_discrete_sequence=PALETTE)
c[0].plotly_chart(style_fig(bar), **STRETCH)
pie = px.pie(table, names="Appliance", values="Cost (PHP)", title=ui("Share of monthly cost", "Bahagi ng buwanang gastos", "Bahagi sa gasto kada bulan"), hole=0.45,
             color_discrete_sequence=PALETTE)
c[1].plotly_chart(style_fig(pie), **STRETCH)
top = table.sort_values("Cost (PHP)", ascending=False).iloc[0]
st.success(ui(f"**{top['Appliance']}** is your biggest cost: PHP {top['Cost (PHP)']:,.0f} per month.", f"Pinakamalaking gastos mo ang **{top['Appliance']}**: PHP {top['Cost (PHP)']:,.0f} bawat buwan.", f"Pinakadako nimong gasto ang **{top['Appliance']}**: PHP {top['Cost (PHP)']:,.0f} kada bulan."))

hist = chronological(st.session_state["history"])
if hist:
    MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    st.subheader(ui("Monthly trend", "Buwanang trend", "Trend kada bulan"))
    labels = [f"{MONTHS[x['month'] - 1]} {x['year']}" for x in hist]
    t = st.columns(2)
    line = px.line(x=labels, y=[x["kwh"] for x in hist], markers=True, title=ui("Consumption per month (kWh)", "Konsumo bawat buwan (kWh)", "Konsumo kada bulan (kWh)"),
                   labels={"x": "", "y": "kWh"}, color_discrete_sequence=PALETTE)
    t[0].plotly_chart(style_fig(line), **STRETCH)
    bars = px.bar(x=labels, y=[x["bill"] for x in hist], title=ui("Bill per month (PHP)", "Bill bawat buwan (PHP)", "Bayranan kada bulan (PHP)"),
                  labels={"x": "", "y": "PHP"}, color_discrete_sequence=PALETTE)
    t[1].plotly_chart(style_fig(bars), **STRETCH)
else:
    st.info(empty_text("trend"))
