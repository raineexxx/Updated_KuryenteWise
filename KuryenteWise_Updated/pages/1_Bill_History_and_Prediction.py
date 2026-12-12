import calendar
from datetime import date
import plotly.graph_objects as go
import streamlit as st
from utils.theme import STRETCH, hero, style_fig, empty_state
from utils.estimator import total_kwh
from models.predictor import predict_next, backtest, chronological
from utils.i18n import empty_text

st.set_page_config(page_title="Bill History & Prediction", page_icon="📈", layout="wide")
hero("Bill History & Prediction", "Track bills by month and review an indicative, rule-based forecast.")

hist = chronological(st.session_state["history"])
existing = {(int(h["year"]), int(h["month"])) for h in hist}
with st.form("add_hist", clear_on_submit=True):
    c = st.columns(4)
    yr = c[0].selectbox("Year", range(2020, date.today().year + 3), index=max(0, min(date.today().year - 2020, 20)))
    mo = c[1].selectbox("Month", range(1, 13), format_func=lambda i: calendar.month_name[i])
    kwh = c[2].number_input("kWh used", min_value=1.0, value=1.0)
    bill = c[3].number_input("Bill (PHP)", min_value=0.0, value=0.0)
    if st.form_submit_button("Add month", **STRETCH):
        if (yr, mo) in existing:
            st.error("That month already exists. Edit the saved entry below instead.")
        else:
            hist.append({"year": yr, "month": mo, "kwh": kwh, "bill": bill})
            st.session_state["history"] = chronological(hist)
            st.rerun()

hist = chronological(st.session_state["history"])
if not hist:
    empty_state("📭", empty_text("history") + " Tap ‘See an example’ on Home to explore sample entries.")
    st.stop()

st.caption("Demo Data values are illustrative. Your own entries are stored locally in this session unless you sign in.")
rows = [{"Month": f"{calendar.month_abbr[h['month']]} {h['year']}", "kWh": h["kwh"], "Bill (PHP)": h["bill"]} for h in hist]
st.dataframe(rows, hide_index=True, **STRETCH)
labels = [r["Month"] for r in rows]
chosen = st.selectbox("Edit or delete a month", range(len(hist)), format_func=lambda i: labels[i], key="history_edit_index")
item = hist[chosen]
with st.form("edit_hist"):
    c = st.columns(3)
    ekwh = c[0].number_input("Update kWh", min_value=1.0, value=float(item["kwh"]), key=f"edit_kwh_{item['year']}_{item['month']}")
    ebill = c[1].number_input("Update bill (PHP)", min_value=0.0, value=float(item["bill"]), key=f"edit_bill_{item['year']}_{item['month']}")
    if c[2].form_submit_button("Save changes", **STRETCH):
        hist[chosen].update(kwh=ekwh, bill=ebill)
        st.session_state["history"] = hist
        st.rerun()
if st.button("Delete selected month", key="delete_history_entry"):
    hist.pop(chosen)
    st.session_state["history"] = hist
    st.rerun()

est = total_kwh(st.session_state["appliances"])
forecast = predict_next(hist, est)
pred = forecast["value"]
rate = st.session_state["rate"]
c = st.columns(3)
c[0].metric("Indicative next-month usage", f"{pred:,.1f} kWh", help="A statistical estimate, not a guaranteed bill.")
c[1].metric("Indicative bill", f"PHP {pred * rate:,.2f}")
c[2].metric("Appliance estimate", f"{est:,.1f} kWh")
st.caption(f"Method: {forecast['method']}. Indicative range: {forecast['low']:,.0f}–{forecast['high']:,.0f} kWh. Your next month may differ.")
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
with st.expander("Forecast methods and rolling check"):
    st.write("Forecasts use simple classical statistics. With short history, the range is deliberately broad. Seasonal naive is only considered after 12 months; one year's pattern is not strong evidence of a stable seasonal cycle.")
    st.write(backtest(hist) or "Add at least four months to compare forecast methods.")
