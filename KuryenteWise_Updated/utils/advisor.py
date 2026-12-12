"""Rule-based savings tips. NO generative AI: every sentence comes from a fixed rule,
and every number is computed from the user's own appliance table (kWh = watts x qty x hours x 30 / 1000)."""

SOURCE = "Rule-based (computed from your appliance table)"


TIP = {
    "Bisaya": "- **{a}** kay {s:.0f}% sa imong gamit ({k} kWh/bulan). Kung 20% mas gamay ang gamit, matipid ka og **PHP {v:,.0f} kada bulan**.",
    "Tagalog": "- **{a}** ay {s:.0f}% ng gamit mo ({k} kWh/buwan). Kung 20% mas kaunti ang gamit, makakatipid ka ng **PHP {v:,.0f} kada buwan**.",
    "English": "- **{a}** is {s:.0f}% of your usage ({k} kWh/month). Using it 20% less saves about **PHP {v:,.0f} per month**.",
}
LAST = {"Bisaya": "- I-unplug ang chargers ug ayaw gamita ang wala magamit; limpyohi ang filter sa fan ug aircon.",
        "Tagalog": "- I-unplug ang chargers at mga hindi ginagamit; linisin ang filter ng fan at aircon.",
        "English": "- Unplug chargers and idle devices; clean fan and aircon filters."}
FAN_TIP = {
    "Bisaya": "- **{a}** ang pinakadako nimong gasto sa mga napili (PHP {cost:,.0f}/bulan). Kung kinahanglan ang hangin, ayaw pugsa nga patyon; limpyohi ang blades ug tan-awa ang rate sa bill o pangayo og breakdown sa landlord. Sa sunod pagpuli, ikumpara ang wattage sa label.",
    "Tagalog": "- **{a}** ang pinakamalaking gastos sa mga napili (PHP {cost:,.0f}/buwan). Kung kailangan ang bentilasyon, huwag piliting patayin; linisin ang blades at tingnan ang rate sa bill o humingi ng breakdown sa landlord. Sa susunod na bili, ikumpara ang wattage sa label.",
    "English": "- **{a}** is the largest selected cost (PHP {cost:,.0f}/month). If you need the airflow, this advice does not assume you can switch it off: clean the blades, check your bill rate or ask your landlord for a breakdown, and compare label wattage when replacing it.",
}


def _fallback_tips(table, rate, language="English"):
    total = table["kWh/month"].sum()
    tips = []
    for _, r in table.sort_values("kWh/month", ascending=False).head(3).iterrows():
        share = r["kWh/month"] / total * 100 if total else 0
        save = r["kWh/month"] * 0.2 * rate
        name = str(r["Appliance"]).lower()
        if "fan" in name:
            tips.append(FAN_TIP[language].format(a=r["Appliance"], cost=r["Cost (PHP)"]))
        elif "aircon" in name:
            hour_effect = float(r.get("PHP/hour", 0)) * 30
            tips.append({"Bisaya": "- Para komportable gihapon, isira ang pultahan ug gamita ang timer sa pagtulog. Sa What-If, tan-awa ang banabana kung usbon ang oras; usa ka oras/adlaw katumbas og mga PHP {v:,.0f}/bulan sa imong rate.",
                         "Tagalog": "- Para manatiling komportable, isara ang pinto at gumamit ng timer habang natutulog. Sa What-If, tingnan ang tantiya sa pagbabago ng oras; isang oras/araw ay humigit-kumulang PHP {v:,.0f}/buwan sa rate mo.",
                         "English": "- Keep comfort in mind: close the room door and use a sleep timer. What-If estimates the effect of changed hours; one hour/day is about PHP {v:,.0f}/month at your rate."}[language].format(v=hour_effect))
        else:
            tips.append(TIP[language].format(a=r["Appliance"], s=share, k=r["kWh/month"], v=save))
    tips.append(LAST[language])
    return "\n".join(tips)


def get_tips(table, rate, predicted_kwh, language="English"):
    return _fallback_tips(table, rate, language), SOURCE


def _fallback_chat(question, table, rate, predicted_kwh):
    q = question.lower()
    for _, r in table.iterrows():
        words = [w for w in "".join(c if c.isalnum() else " " for c in r["Appliance"].lower()).split() if len(w) > 3]
        if any(w in q for w in words) or ("aircon" in r["Appliance"].lower() and " ac" in f" {q}"):
            per_hour = r["kWh/month"] / r["Hours/day"] * rate if r["Hours/day"] else 0
            return (f"**{r['Appliance']}** uses about **{r['kWh/month']} kWh/month** (PHP {r['Cost (PHP)']:,.0f}). "
                    f"Each hour less per day saves roughly **PHP {per_hour:,.0f}/month**. Open What-If to test it.")
    if any(k in q for k in ["next month", "predict", "forecast", "magkano", "pila", "bill"]):
        return (f"Your predicted next-month usage is about **{predicted_kwh:,.0f} kWh**, roughly "
                f"**PHP {predicted_kwh * rate:,.0f}** at PHP {rate}/kWh.")
    if any(k in q for k in ["save", "tip", "reduce", "lower", "cut", "tipid", "mura", "bawas"]):
        return _fallback_tips(table, rate)
    return ("I can answer:\n- *How can I lower my aircon cost?*\n- *What is my bill next month?*\n"
            "- *Which appliance uses the most power?*")


def chat_reply(question, table, rate, predicted_kwh, history, language="English"):
    return _fallback_chat(question, table, rate, predicted_kwh), SOURCE
