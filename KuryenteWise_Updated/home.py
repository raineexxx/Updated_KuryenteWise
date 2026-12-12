import streamlit as st
import pandas as pd
import plotly.express as px
from utils.appliances import ACCESSED, APPLIANCES, PRESET, VECO_AVG_RATE, source_list, source_rows
from utils.estimator import build_table, total_kwh
from utils.i18n import LANGS, t, ui
from utils.peers import compare, knn, validation
from utils.state import load_demo
from utils.theme import STRETCH, landing_hero, feature_cards, style_fig, PALETTE, empty_state, section, result_card, save_card, source_cards


def render_sources():
    with st.expander(t("src")):
        st.markdown(t("src_note"))
        st.dataframe(pd.DataFrame(source_rows()), hide_index=True, **STRETCH)
        st.markdown(f"**Document sources** (checked {ACCESSED}). Government links move; unavailable saved copies are clearly marked.")
        source_cards(source_list())


st.session_state.setdefault("lang", "Bisaya")
apps = st.session_state["appliances"]
rate = st.session_state["rate"]
if apps:
    k = total_kwh(apps)
    landing_hero(k, k * rate, rate, len(apps))
else:
    landing_hero()
feature_cards()
st.markdown(f"## {t('hook')}")
st.caption(t("sub"))
st.caption(ui("Estimate method: watts × quantity × hours/day × 30 ÷ 1,000 × duty cycle. Aircon uses the project's fitted duty-cycle assumption.", "Paraan: watts × dami × oras/araw × 30 ÷ 1,000 × duty cycle. May tinatayang duty cycle ang aircon.", "Pamaagi: watts × gidaghanon × oras/adlaw × 30 ÷ 1,000 × duty cycle. Adunay gibanabanang duty cycle ang aircon."))

# ---- Step 1: tap tiles ----
section(1, t('s1'), t('step', n=1))
top = st.columns(3)
if top[0].button(t("preset"), type="primary", **STRETCH):
    st.session_state["appliances"] = [{"name": n, "watts": APPLIANCES[n][2], "qty": q, "hours": float(APPLIANCES[n][3])} for n, q in PRESET]
    for key in list(st.session_state):
        if str(key).startswith(("h_", "whatif_", "_whatif_base_")):
            st.session_state.pop(key, None)
    st.rerun()
if top[1].button(t("demo"), **STRETCH):
    load_demo()
    st.rerun()
if top[2].button(t("clear"), **STRETCH):
    st.session_state["appliances"], st.session_state["history"] = [], []
    for key in list(st.session_state):
        if str(key).startswith(("h_", "whatif_", "_whatif_base_")):
            st.session_state.pop(key, None)
    st.session_state.pop("rate_in", None)
    st.session_state.pop("_celebrated", None)
    st.rerun()
cols = st.columns(2)
for i, (name, (emoji, short, watts, hours, _)) in enumerate(APPLIANCES.items()):
    if cols[i % 2].button(f"{emoji} {short}", key=f"tile_{i}", **STRETCH):
        found = next((a for a in apps if a["name"] == name), None)
        if found:
            found["qty"] += 1
        else:
            apps.append({"name": name, "watts": watts, "qty": 1, "hours": float(hours)})
        st.rerun()

# ---- Step 2: hours ----
section(2, t('s2'), t('step', n=2))
if not apps:
    empty_state("🔌", t("empty"))
for a in list(apps):
    emoji = APPLIANCES.get(a["name"], ("🔌",))[0]
    with st.container(border=True):
        c = st.columns([4, 1, 1, 1], vertical_alignment="center")
        c[0].markdown(f"**{emoji} {a['name']}** · {a['watts']} W")
        if c[1].button("➖", key=f"m_{a['name']}", **STRETCH):
            a["qty"] -= 1
            if a["qty"] <= 0:
                apps.remove(a)
            st.rerun()
        c[2].markdown(f"**×{a['qty']}**")
        if c[3].button("➕", key=f"p_{a['name']}", **STRETCH):
            a["qty"] += 1
            st.rerun()
        a["hours"] = st.slider(t("hrs"), 0.0, 24.0, float(a["hours"]), 0.5, key=f"h_{a['name']}")

# ---- Step 3: rate + rate checker ----
section(3, t('s3'), t('step', n=3))
st.session_state.setdefault("rate_in", float(rate))
st.caption(f"Reference: PHP {VECO_AVG_RATE:.2f}/kWh, mean of three bills from one VECO household (not a current tariff). Check the per-kWh rate on your bill; tenants can ask the landlord for the bill breakdown.")
rate = st.number_input("PHP / kWh", min_value=1.0, step=0.1, key="rate_in")
st.session_state["rate"] = rate
if rate > VECO_AVG_RATE * 1.05:
    st.warning(t("rate_hi", r=f"{rate:.2f}", d=rate - VECO_AVG_RATE, p=(rate / VECO_AVG_RATE - 1) * 100, v=VECO_AVG_RATE))
else:
    st.success(t("rate_ok", v=VECO_AVG_RATE))

# ---- Result ----
if not apps:
    render_sources()
    st.stop()
table = build_table(apps, rate)
kwh = total_kwh(apps)
monthly_bill = kwh * rate
result_card(kwh, monthly_bill, monthly_bill / 30, t("res"))
if st.checkbox(ui("Show kWh per person (include live-in helpers)", "Ipakita ang kWh bawat tao (isama ang mga kasambahay)", "Ipakita ang kWh kada tawo (apila ang mga nagpuyo nga katabang)"), value=bool(st.session_state.get("household_size")), key="show_per_person"):
    people = st.number_input(ui("People in the household", "Bilang ng tao sa bahay", "Pila ka tawo sa panimalay"), min_value=1, max_value=30,
                             value=int(st.session_state.get("household_size", 1)), step=1)
    st.session_state["household_size"] = people
    st.metric("Estimated kWh per person", f"{kwh / people:,.1f} kWh/month")
else:
    st.session_state.pop("household_size", None)
st.caption("1 kWh = 1 unit on your bill. Estimated operating cost per hour uses watts × quantity × your rate × the appliance duty assumption.")
st.dataframe(table[["Appliance", "Qty", "Hours/day", "PHP/hour", "Cost (PHP)"]].rename(columns={"Cost (PHP)": "PHP/month"}), hide_index=True, **STRETCH)
with st.expander(t("label_title")):
    st.write(t("label_body"))
    st.caption(t("label_caveat"))
    c1, c2 = st.columns(2)
    c1.link_button("DOE PELP product list", "https://pelp.eumb.ph/", **STRETCH)
    c2.link_button("Wattmatters", "https://wattmatters.org.ph/", **STRETCH)
pie = px.pie(table, names="Appliance", values="Cost (PHP)", hole=.58,
             color_discrete_sequence=PALETTE, title=ui("Share of estimated monthly cost", "Bahagi ng tinatayang buwanang gastos", "Bahagi sa banabana nga gasto kada bulan"))
pie.update_layout(height=340, legend_title_text="Appliance")
st.plotly_chart(style_fig(pie), **STRETCH)
top1 = table.sort_values("kWh/month").iloc[-1]
st.progress(min(top1["kWh/month"] / kwh, 1.0), text=f"{top1['Appliance']}: {top1['kWh/month'] / kwh * 100:.0f}%")
st.success(t("unlock", a=top1["Appliance"], v=top1["kWh/month"] * 0.2 * rate))
peer = knn(apps)
st.markdown(f"#### {t('peers')}")
near = ", ".join(f"{r.household} ({r.avg_kwh:.0f} kWh)" for r in peer["nearest"].itertuples())
st.write(t("peers_txt", x=peer["similar_avg_kwh"], names=near))
cmp_ = compare(kwh)
pct = cmp_["percentile"]  # % of our households that use LESS than your estimate
st.info(t("score", p=100 - pct, n=cmp_["n"]) if pct >= 50 else t("score_hi", p=pct, n=cmp_["n"]))
with st.expander("How accurate is the estimate? (validation on our own households)"):
    st.caption("Leave-one-out: each household is predicted from the others. MAE = average error in kWh/month (lower is better). "
               "kNN is shown only for comparison: it is less accurate than the plain appliance formula, so the bill estimate uses the formula.")
    st.dataframe(pd.DataFrame(validation()).set_index("Households"), **STRETCH)
    st.caption("Limits: 22 households, only 4 with an aircon, wattages are typical values, and most kWh come from interviews, not bill photos.")
if "user_id" not in st.session_state:
    save_card(t("cta_t"), "Log in or sign up (top right) to keep your appliances and bill history, and unlock the forecast. You can keep using the calculator as a guest.")
render_sources()
