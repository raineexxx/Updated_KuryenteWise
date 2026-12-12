import html
import re
from datetime import date

import streamlit as st
from utils.theme import STRETCH, hero
from utils.estimator import build_table, total_kwh
from utils.advisor import _fallback_tips
from models.predictor import predict_next
from utils.i18n import empty_text, ui

st.set_page_config(page_title="Report", page_icon="📄", layout="wide")
hero(ui("Downloadable Report", "Ulat na Mada-download", "Report nga Ma-download"), ui("Summary of your usage, prediction and recommendations.", "Buod ng iyong konsumo, pagtataya, at mga rekomendasyon.", "Katingbanan sa imong konsumo, tagna ug mga rekomendasyon."))

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

apps = st.session_state["appliances"]
if not apps:
    st.info(empty_text("report") + " " + ui("You can also load demo data from Home.", "Maaari ka ring mag-load ng demo data sa Home.", "Mahimo ka usab mag-load og demo data sa Home."))
    st.stop()

rate = st.session_state["rate"]
hist = st.session_state["history"]
table = build_table(apps, rate)
kwh = total_kwh(apps)
bill = kwh * rate
top3 = table.sort_values("Cost (PHP)", ascending=False).head(3)

# prediction returns a structured result with value, range, and method.
forecast = predict_next(hist, kwh)
pred, method = forecast["value"], forecast["method"]
pred_bill = pred * rate

# tips: use tips if the user generated them on the Savings Advisor page, otherwise rule-based
tips = st.session_state.get("tips")
if tips:
    tips_source = st.session_state.get("tips_source", "Rule-based (computed from your appliance table)")
else:
    tips = _fallback_tips(table, rate)
    tips_source = "Rule-based tips (computed from your appliance table)"

today = date.today()
today_str = f"{today:%B} {today.day}, {today.year}"
biggest = ", ".join(f"{r['Appliance']} (PHP {r['Cost (PHP)']:,.0f})" for _, r in top3.iterrows())


# ---------- Markdown ----------
def build_markdown() -> str:
    L = ["# KuryenteWise Report", f"Generated: {today_str}", "",
         "## 1. Appliance usage and estimated bill", f"Electricity rate: PHP {rate:g} per kWh", "",
         "| Appliance | Watts | Qty | Hours/day | kWh/month | Cost (PHP) |", "|---|---|---|---|---|---|"]
    for _, r in table.iterrows():
        L.append(f"| {r['Appliance']} | {r['Watts']} | {r['Qty']} | {r['Hours/day']:g} | "
                 f"{r['kWh/month']} | {r['Cost (PHP)']} |")
    L += ["", f"**Estimated monthly usage:** {kwh:,.1f} kWh", f"**Estimated monthly bill:** PHP {bill:,.2f}", "",
          f"**Biggest energy consumers:** {biggest}", "", "## 2. Bill history"]
    if hist:
        L += ["", "| Month | kWh | Bill (PHP) |", "|---|---|---|"]
        L += [f"| {MONTHS[x['month'] - 1]} | {x['kwh']:,.1f} | {x['bill']:,.2f} |" for x in hist]
    else:
        L += ["", "No bill history entered."]
    L += ["", "## 3. Next-month prediction", f"Predicted usage: {pred:,.1f} kWh",
          f"Indicative range: {forecast['low']:,.1f}–{forecast['high']:,.1f} kWh",
          f"Predicted bill: PHP {pred_bill:,.2f}", f"Method: {method}", "",
          "## 4. Energy-saving recommendations", "", tips, "", f"*Source: {tips_source}*"]
    return "\n".join(L)


# ---------- HTML ----------
def inline_md(s: str) -> str:
    s = html.escape(s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    return re.sub(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)", r"<i>\1</i>", s)


def tips_to_html(md: str) -> str:
    out, in_list = [], False
    for line in md.splitlines():
        s = line.strip()
        if s.startswith(("- ", "* ")):
            if not in_list:
                out.append("<ul>")
                in_list = True
            out.append(f"<li>{inline_md(s[2:])}</li>")
        else:
            if in_list:
                out.append("</ul>")
                in_list = False
            if s:
                out.append(f"<p>{inline_md(s)}</p>")
    if in_list:
        out.append("</ul>")
    return "\n".join(out)


def build_html() -> str:
    e = html.escape
    app_rows = "".join(
        f"<tr><td>{e(str(r['Appliance']))}</td><td>{r['Watts']}</td><td>{r['Qty']}</td><td>{r['Hours/day']:g}</td>"
        f"<td>{r['kWh/month']}</td><td>{r['Cost (PHP)']}</td></tr>" for _, r in table.iterrows())
    if hist:
        hist_html = ("<table><tr><th>Month</th><th>kWh</th><th>Bill (PHP)</th></tr>" + "".join(
            f"<tr><td>{MONTHS[x['month'] - 1]}</td><td>{x['kwh']:,.1f}</td><td>{x['bill']:,.2f}</td></tr>"
            for x in hist) + "</table>")
    else:
        hist_html = "<p>No bill history entered.</p>"
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>KuryenteWise Report</title>
<style>
body{{font-family:'Segoe UI',Arial,sans-serif;max-width:820px;margin:24px auto;padding:0 16px;color:#1b2420;line-height:1.5}}
h1{{border-bottom:4px solid #2F80FF;padding-bottom:6px}} h2{{margin-top:28px;color:#0B1B3A}}
table{{border-collapse:collapse;width:100%;margin:8px 0;font-size:.95rem}}
th,td{{border:1px solid #ccd3cf;padding:6px 10px;text-align:left}} th{{background:#F4F4EE}}
.box{{background:#EAF2FF;border-left:4px solid #2F80FF;padding:8px 14px;margin:12px 0}}
.src{{color:#666;font-size:.85rem}} @media print{{body{{margin:0}}}}
</style></head><body>
<h1>KuryenteWise Report</h1><p>Generated: {today_str}</p>
<h2>1. Appliance usage and estimated bill</h2>
<p>Electricity rate: PHP {rate:g} per kWh</p>
<table><tr><th>Appliance</th><th>Watts</th><th>Qty</th><th>Hours/day</th><th>kWh/month</th><th>Cost (PHP)</th></tr>{app_rows}</table>
<div class="box"><b>Estimated monthly usage:</b> {kwh:,.1f} kWh<br><b>Estimated monthly bill:</b> PHP {bill:,.2f}</div>
<p><b>Biggest energy consumers:</b> {e(biggest)}</p>
<h2>2. Bill history</h2>{hist_html}
<h2>3. Next-month prediction</h2>
<p>Predicted usage: <b>{pred:,.1f} kWh</b><br>Indicative range: {forecast['low']:,.1f}–{forecast['high']:,.1f} kWh<br>Predicted bill: <b>PHP {pred_bill:,.2f}</b><br>Method: {e(method)}</p>
<h2>4. Energy-saving recommendations</h2>{tips_to_html(tips)}
<p class="src">Source: {e(tips_source)}</p>
</body></html>"""


md_text = build_markdown()
html_text = build_html()
csv_text = table.to_csv(index=False)

b = st.columns(3)
b[0].download_button(ui("Download report (HTML)", "I-download ang ulat (HTML)", "I-download ang report (HTML)"), html_text, "kuryentewise_report.html", "text/html",
                     type="primary", **STRETCH)
b[1].download_button(ui("Download report (Markdown)", "I-download ang ulat (Markdown)", "I-download ang report (Markdown)"), md_text, "kuryentewise_report.md", "text/markdown",
                     **STRETCH)
b[2].download_button(ui("Download appliance table (CSV)", "I-download ang talaan ng appliance (CSV)", "I-download ang talaan sa appliances (CSV)"), csv_text, "kuryentewise_appliances.csv", "text/csv",
                     **STRETCH)
st.caption(ui("Tip: open the HTML file in your browser and choose Print > Save as PDF.", "Tip: buksan ang HTML sa browser at piliin ang Print > Save as PDF.", "Tip: ablihi ang HTML sa browser ug pilia ang Print > Save as PDF."))
st.divider()

# on-screen preview
st.header(ui("KuryenteWise Report", "Ulat ng KuryenteWise", "Report sa KuryenteWise"))
st.caption(f"{ui('Generated', 'Ginawa', 'Gihimo')}: {today_str}")
st.subheader(ui("1. Appliance usage and estimated bill", "1. Konsumo ng appliance at tinatayang bill", "1. Konsumo sa gamit ug banabana nga bayranan"))
st.write(f"Electricity rate: PHP {rate:g} per kWh")
st.dataframe(table, hide_index=True, **STRETCH)
st.markdown(f"**Estimated monthly usage:** {kwh:,.1f} kWh  \n**Estimated monthly bill:** PHP {bill:,.2f}")
st.markdown(f"**Biggest energy consumers:** {biggest}")
st.subheader(ui("2. Bill history", "2. Kasaysayan ng bill", "2. Kasaysayan sa bayranan"))
if hist:
    st.dataframe([{"Month": MONTHS[x["month"] - 1], "kWh": x["kwh"], "Bill (PHP)": x["bill"]} for x in hist],
                 hide_index=True, **STRETCH)
else:
    st.info(ui("No bill history yet. Add months on the Bill History page.", "Wala pang bill history. Magdagdag ng buwan sa Bill History.", "Wala pay kasaysayan sa bayranan. Idugang ang mga bulan sa Bill History."))
st.subheader(ui("3. Next-month prediction", "3. Pagtataya sa susunod na buwan", "3. Tagna sa sunod nga bulan"))
st.markdown(f"{ui('Predicted usage', 'Tinatayang konsumo', 'Banabana nga konsumo')}: **{pred:,.1f} kWh**  \n{ui('Indicative range', 'Tinatayang saklaw', 'Banabana nga gilay-on')}: {forecast['low']:,.1f}–{forecast['high']:,.1f} kWh  \n{ui('Predicted bill', 'Tinatayang bill', 'Banabana nga bayranan')}: **PHP {pred_bill:,.2f}**  \n{ui('Method', 'Paraan', 'Pamaagi')}: {method}")
st.subheader(ui("4. Energy-saving recommendations", "4. Mga rekomendasyon sa pagtitipid ng enerhiya", "4. Mga rekomendasyon sa pagtipid sa enerhiya"))
st.markdown(tips)
st.caption(f"Source: {tips_source}")
