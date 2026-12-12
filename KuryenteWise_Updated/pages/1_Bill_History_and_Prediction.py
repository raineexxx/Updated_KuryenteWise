import calendar
from datetime import date
import plotly.graph_objects as go
import streamlit as st
from utils.theme import STRETCH, hero, style_fig, empty_state
from utils.estimator import total_kwh
from models.predictor import predict_next, backtest, chronological
from utils.i18n import empty_text, ui

st.set_page_config(page_title="Bill History & Prediction", page_icon="📈", layout="wide")
hero(ui("Bill History & Prediction", "Kasaysayan ng Bill at Pagtataya", "Kasaysayan sa Bayranan ug Tagna"), ui("Track bills by month and review an indicative, rule-based forecast.", "Subaybayan ang mga bill bawat buwan at tingnan ang pagtataya.", "Subaya ang bayranan kada bulan ug tan-awa ang banabana."))

hist = chronological(st.session_state["history"])
existing = {(int(h["year"]), int(h["month"])) for h in hist}
with st.form("add_hist", clear_on_submit=True):
    c = st.columns(4)
    yr = c[0].selectbox(ui("Year", "Taon", "Tuig"), range(2020, date.today().year + 3), index=max(0, min(date.today().year - 2020, 20)))
    mo = c[1].selectbox(ui("Month", "Buwan", "Bulan"), range(1, 13), format_func=lambda i: calendar.month_name[i])
    kwh = c[2].number_input(ui("kWh used", "kWh na ginamit", "kWh nga gigamit"), min_value=1.0, value=1.0)
    bill = c[3].number_input(ui("Bill (PHP)", "Bill (PHP)", "Bayranan (PHP)"), min_value=0.0, value=0.0)
    if st.form_submit_button(ui("Add month", "Idagdag ang buwan", "Idugang ang bulan"), **STRETCH):
        if (yr, mo) in existing:
            st.error(ui("That month already exists. Edit the saved entry below instead.", "May entry na para sa buwang iyon. I-edit ang naka-save sa ibaba.", "Adunay na entry para nianang bulana. Usba ang na-save sa ubos."))
        else:
            hist.append({"year": yr, "month": mo, "kwh": kwh, "bill": bill})
            st.session_state["history"] = chronological(hist)
            st.rerun()

hist = chronological(st.session_state["history"])
if not hist:
    empty_state("📭", empty_text("history") + " " + ui("Tap ‘See an example’ on Home to explore sample entries.", "Pindutin ang ‘Tingnan ang halimbawa’ sa Home para makita ang sample.", "Pilia ang ‘Tan-awa ang example’ sa Home aron makita ang sample."))
    st.stop()

st.caption(ui("Demo data values are illustrative. Your entries are stored in this session unless you sign in.", "Halimbawa lamang ang demo data. Nasa session na ito ang entries mo maliban kung mag-log in ka.", "Pananglitan lamang ang demo data. Naa ra sa session ang imong entries gawas kung mag-log in ka."))
rows = [{"Month": f"{calendar.month_abbr[h['month']]} {h['year']}", "kWh": h["kwh"], "Bill (PHP)": h["bill"]} for h in hist]
st.dataframe(rows, hide_index=True, **STRETCH)
labels = [r["Month"] for r in rows]
chosen = st.selectbox(ui("Edit or delete a month", "I-edit o burahin ang buwan", "Usba o tangtanga ang bulan"), range(len(hist)), format_func=lambda i: labels[i], key="history_edit_index")
item = hist[chosen]
with st.form("edit_hist"):
    c = st.columns(3)
    ekwh = c[0].number_input(ui("Update kWh", "I-update ang kWh", "Usba ang kWh"), min_value=1.0, value=float(item["kwh"]), key=f"edit_kwh_{item['year']}_{item['month']}")
    ebill = c[1].number_input(ui("Update bill (PHP)", "I-update ang bill (PHP)", "Usba ang bayranan (PHP)"), min_value=0.0, value=float(item["bill"]), key=f"edit_bill_{item['year']}_{item['month']}")
    if c[2].form_submit_button(ui("Save changes", "I-save ang mga pagbabago", "I-save ang mga kausaban"), **STRETCH):
        hist[chosen].update(kwh=ekwh, bill=ebill)
        st.session_state["history"] = hist
        st.rerun()
if st.button(ui("Delete selected month", "Burahin ang napiling buwan", "Tangtanga ang napiling bulan"), key="delete_history_entry"):
    hist.pop(chosen)
    st.session_state["history"] = hist
    st.rerun()

est = total_kwh(st.session_state["appliances"])
forecast = predict_next(hist, est)
pred = forecast["value"]
rate = st.session_state["rate"]
c = st.columns(3)
c[0].metric(ui("Indicative next-month usage", "Tinatayang konsumo sa susunod na buwan", "Banabana nga konsumo sa sunod bulan"), f"{pred:,.1f} kWh", help=ui("A statistical estimate, not a guaranteed bill.", "Pagtataya lamang ito, hindi tiyak na bill.", "Banabana kini, dili garantiya nga bayranan."))
c[1].metric(ui("Indicative bill", "Tinatayang bill", "Banabana nga bayranan"), f"PHP {pred * rate:,.2f}")
c[2].metric(ui("Appliance estimate", "Tantiya mula sa mga appliance", "Banabana gikan sa appliances"), f"{est:,.1f} kWh")
st.caption(ui(f"Method: {forecast['method']}. Indicative range: {forecast['low']:,.0f}–{forecast['high']:,.0f} kWh. Your next month may differ.", f"Paraan: {forecast['method']}. Tinatayang saklaw: {forecast['low']:,.0f}–{forecast['high']:,.0f} kWh. Maaaring mag-iba ang susunod na buwan.", f"Pamaagi: {forecast['method']}. Banabana nga gilay-on: {forecast['low']:,.0f}–{forecast['high']:,.0f} kWh. Mahimong lahi ang sunod bulan."))
if forecast["mae"] is not None:
    st.caption(f"Past rolling forecast error for this method: about {forecast['mae']:.1f} kWh MAE.")
st.session_state["predicted_kwh"] = pred
fig = go.Figure()
fig.add_scatter(x=labels, y=[h["kwh"] for h in hist], mode="lines+markers", name="Actual kWh")
fig.add_scatter(x=[labels[-1], "Next month"], y=[hist[-1]["kwh"], pred], mode="lines+markers", name="Forecast", line=dict(dash="dash"))
fig.add_scatter(x=["Next month", "Next month"], y=[forecast["low"], forecast["high"]], mode="markers", name="Indicative range", marker=dict(size=10, symbol="line-ns-open"))
fig.update_layout(height=380, yaxis_title="kWh", xaxis_title=None)
style_fig(fig)
st.plotly_chart(fig, **STRETCH)
with st.expander(ui("Forecast methods and rolling check", "Mga paraan ng pagtataya at pagsusuri", "Mga pamaagi sa tagna ug pagsusi")):
    st.write(ui("Forecasts use simple classical statistics. With short history, the range is deliberately broad. Seasonal naive is only considered after 12 months; one year's pattern is not strong evidence of a stable seasonal cycle.", "Gumagamit ang pagtataya ng simpleng estadistika. Malawak ang saklaw kapag kaunti ang history. Isinasaalang-alang lang ang seasonal method kapag may 12 buwan nang datos.", "Gamit ang yano nga estadistika ang mga tagna. Lapad ang gilay-on kon mubo ang kasaysayan. Gamita lang ang seasonal method kon adunay 12 ka bulan nga datos."))
    st.write(backtest(hist) or ui("Add at least four months to compare forecast methods.", "Magdagdag ng hindi bababa sa apat na buwan para maikumpara ang mga paraan.", "Idugang ang labing menos upat ka bulan aron itandi ang mga pamaagi."))
