import pandas as pd
import plotly.express as px
import streamlit as st
from utils.theme import STRETCH, hero, style_fig, PALETTE, empty_state
from utils.estimator import appliance_kwh
from utils.i18n import empty_text, ui

st.set_page_config(page_title="What-If Simulator", page_icon="🎚️", layout="wide")
hero(ui("What-If Simulator", "Subukan ang mga pagbabago", "Sulayi ang kausaban"), ui("Change daily hours (e.g. aircon 2 hours less) and see the projected bill right away.", "Baguhin ang oras bawat araw (hal. bawasan ng 2 oras ang aircon) para makita agad ang tinatayang bill.", "Usba ang oras kada adlaw (pananglitan, pakunhora og 2 ka oras ang aircon) aron makita dayon ang banabana nga bayranan."))

apps = st.session_state["appliances"]
if not apps:
    empty_state("📭", empty_text("appliances") + " " + ui("You can also load demo data from Home.", "Maaari ka ring mag-load ng demo data sa Home.", "Mahimo ka usab mag-load og demo data sa Home."))
    st.stop()

rate = st.session_state["rate"]
st.caption(ui("Move the sliders to set the NEW hours per day for each appliance.", "Gamitin ang slider para itakda ang BAGONG oras bawat araw ng bawat appliance.", "Ilihok ang slider aron itakda ang BAG-ONG oras kada adlaw sa matag appliance."))

new_hours = []
cols = st.columns(2)
for i, a in enumerate(apps):
    key = f"whatif_{i}_{a['name']}"
    base_key = f"_whatif_base_{key}"
    if key not in st.session_state or st.session_state.get(base_key) != float(a["hours"]):
        st.session_state[key] = float(a["hours"])
        st.session_state[base_key] = float(a["hours"])
    h = cols[i % 2].slider(f"{a['name']} (now {a['hours']:g} h/day)", 0.0, 24.0,
                           step=0.5, key=key)
    new_hours.append(h)

rows = []
for a, h in zip(apps, new_hours):
    old_kwh = appliance_kwh(a["watts"], a["qty"], a["hours"], name=a["name"])
    new_kwh = appliance_kwh(a["watts"], a["qty"], h, name=a["name"])
    rows.append({"Appliance": a["name"], "old_kwh": old_kwh, "new_kwh": new_kwh,
                 "Current": old_kwh * rate, "Projected": new_kwh * rate})
df = pd.DataFrame(rows)

cur_bill, proj_bill = df["Current"].sum(), df["Projected"].sum()
d_kwh = df["new_kwh"].sum() - df["old_kwh"].sum()
d_bill = proj_bill - cur_bill
d_pct = (d_kwh / df["old_kwh"].sum() * 100) if df["old_kwh"].sum() else 0.0
changed = abs(d_bill) > 0.005

m = st.columns(3)
m[0].metric(ui("Current bill", "Kasalukuyang bill", "Karon nga bayranan"), f"PHP {cur_bill:,.2f}")
m[1].metric(ui("Projected bill", "Tinatayang bill", "Banabana nga bayranan"), f"PHP {proj_bill:,.2f}",
            delta=f"{d_bill:+,.2f} PHP" if changed else None, delta_color="inverse")
m[2].metric(ui("Usage change", "Pagbabago sa konsumo", "Kausaban sa konsumo"), f"{d_kwh:+,.1f} kWh",
            delta=f"{d_pct:+.1f}%" if changed else None, delta_color="inverse")

if changed and d_bill < 0:
    st.success(ui(f"Estimated savings: **PHP {-d_bill:,.2f} per month** and **PHP {-d_bill * 12:,.2f} per year**.", f"Tinatayang matitipid: **PHP {-d_bill:,.2f} bawat buwan** at **PHP {-d_bill * 12:,.2f} bawat taon**.", f"Banabana nga matipid: **PHP {-d_bill:,.2f} kada bulan** ug **PHP {-d_bill * 12:,.2f} kada tuig**."))
elif changed:
    st.warning(ui(f"This would add about **PHP {d_bill:,.2f}** to your monthly bill.", f"Madadagdagan ng humigit-kumulang **PHP {d_bill:,.2f}** ang bill mo bawat buwan.", f"Madugangan og mga **PHP {d_bill:,.2f}** ang imong bayranan kada bulan."))

long = df.melt(id_vars="Appliance", value_vars=["Current", "Projected"],
               var_name="Scenario", value_name="PHP / month")
fig = px.bar(long, x="Appliance", y="PHP / month", color="Scenario", barmode="group",
             color_discrete_sequence=PALETTE)
fig.update_layout(height=420, xaxis_title=None, legend_title_text=None)
st.plotly_chart(style_fig(fig), **STRETCH)
