import streamlit as st
from utils.theme import hero, tip_cards, empty_state
from utils.estimator import build_table, total_kwh
from utils.advisor import get_tips, chat_reply
from utils.i18n import empty_text
from utils.i18n import ui

st.set_page_config(page_title="Savings Advisor", page_icon="💡", layout="wide")
hero(ui("Savings Advisor", "Tagapayo sa pagtitipid", "Tambag sa pagtipid"), ui("Rule-based tips (no AI). Recommendations use your appliance table.", "Mga tip na batay sa tuntunin (walang AI), gamit ang talaan ng mga appliance mo.", "Mga tip nga gibase sa lagda (walay AI), gamit ang lista sa imong appliances."))

apps = st.session_state["appliances"]
if not apps:
    empty_state("💡", empty_text("appliances") + " " + ui("You can also load demo data from Home.", "Maaari ka ring mag-load ng demo data sa Home.", "Mahimo ka usab mag-load og demo data sa Home."))
    st.stop()

rate = st.session_state["rate"]
table = build_table(apps, rate)
pred = st.session_state.get("predicted_kwh", total_kwh(apps))

lang = st.session_state.get("lang", "English")
st.subheader(ui("Rule-based tips (no AI)", "Mga tip batay sa tuntunin (walang AI)", "Mga tip nga gibase sa lagda (walay AI)"))
if st.button(ui("Show savings tips", "Ipakita ang mga tip sa pagtitipid", "Ipakita ang mga tip sa pagtipid"), type="primary"):
    with st.spinner(ui("Calculating tips from your appliance use…", "Kinakalkula ang mga tip batay sa konsumo ng appliance mo…", "Gikalkula ang mga tip base sa paggamit sa imong appliances…")):
        tips, source = get_tips(table, rate, pred, lang)
    st.session_state["tips"], st.session_state["tips_source"] = tips, source

if st.session_state.get("tips"):
    tip_cards(st.session_state["tips"])
    st.caption(f"{ui('Source', 'Pinagmulan', 'Tinubdan')}: {st.session_state['tips_source']}")

st.divider()
st.subheader(ui("💬 Ask KuryenteWise (rule-based)", "💬 Magtanong sa KuryenteWise (batay sa tuntunin)", "💬 Pangutana sa KuryenteWise (gibase sa lagda)"))
st.caption(ui('Type a question below, e.g. "How can I lower my aircon cost?" or "Magkano ang bill next month?"', 'Magtanong dito, hal. "Paano ko babawasan ang gastos sa aircon?" o "Magkano ang bill sa susunod na buwan?"', 'Pangutana dinhi, pananglitan "Unsaon pagpaubos sa gasto sa aircon?" o "Pila ang bayranan sunod bulan?"'))
chat = st.session_state.setdefault("chat", [])
for m in chat:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])
with st.container():
    question = st.chat_input(ui("Ask about your bill, appliances, or saving tips...", "Magtanong tungkol sa bill, appliance, o pagtitipid...", "Pangutana bahin sa bayranan, appliances, o pagtipid..."))
if question:
    with st.chat_message("user"):
        st.markdown(question)
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            answer, source = chat_reply(question, table, rate, pred, chat, lang)
        st.markdown(answer)
        st.caption(f"Source: {source}")
    chat += [{"role": "user", "content": question}, {"role": "assistant", "content": answer}]
if chat and st.button(ui("Clear chat", "Burahin ang chat", "Hawani ang chat")):
    st.session_state["chat"] = []
    st.rerun()

st.info(ui('Want to test changes like "aircon 2 hours less per day"? Open **What-If** in the menu. To save your tips in a file, open **Report**.', 'Subukan ang mga pagbabago gaya ng "2 oras na mas kaunting paggamit ng aircon kada araw" sa **What-If**. Para i-save ang mga tip, buksan ang **Ulat**.', 'Sulayi ang kausaban sama sa "2 ka oras nga pagkunhod sa aircon kada adlaw" sa **What-If**. Aron ma-save ang mga tip, ablihi ang **Report**.'))
