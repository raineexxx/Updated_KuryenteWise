"""Bisaya / Tagalog / English text. t(key, **values) uses the language chosen in the top bar."""
import streamlit as st

LANGS = ["Bisaya", "Tagalog", "English"]


def ui(en, tl=None, bi=None):
    """Return a UI label in the selected language; English is the safe fallback."""
    language = st.session_state.get("lang", "Bisaya")
    return {"English": en, "Tagalog": tl or en, "Bisaya": bi or en}.get(language, en)


T = {'label_title': ('Unsaon pagbasa sa energy label', 'Paano basahin ang energy label', 'Reading the energy label'), 'label_body': ('1 ka bituon ang pinakagamay og episyente; 5 ka bituon ang pinakadako. Ang kWh/bulan sa label makatabang sa pagtandi. I-multiply kini sa imong PHP/kWh aron makuha ang banabana nga gasto sa enerhiya.', '1 bituin ang hindi gaanong episyente; 5 bituin ang pinakamatipid. Gamitin ang kWh/buwan sa label sa paghahambing. I-multiply sa PHP/kWh mo para tantiyahin ang gastos sa enerhiya.', '1 star is least efficient; 5 stars is most efficient. Use the label’s kWh/month to compare products, then multiply by your PHP/kWh for an estimated energy cost.'), 'label_caveat': ('Banabana lamang kini; lahi ang aktuwal nga gamit ug ang bayronon mahimong adunay buhis ug uban pang bayranan.', 'Tantiya lamang ito; maaaring magkaiba ang aktuwal na gamit at may buwis o ibang singil ang bill.', 'This is an estimate; actual use varies and bills may include taxes and other charges.'),


def t(key, **kw):
    st.session_state.setdefault("lang", "Bisaya")
    return T[key][LANGS.index(st.session_state["lang"])].format(**kw)


EMPTY_TEXT = {
    "history": ("Wala pay history. Idugang ang imong mga bayranan sa kuryente aron makita ang trend.",
                "Wala pang bill history. Magdagdag ng mga bill para makita ang trend.",
                "No bill history yet. Add bills to see your usage trend."),
    "appliances": ("Wala pay appliances. Pilia una ang mga gamit sa Home.",
                   "Wala pang appliances. Pumili muna sa Home page.",
                   "No appliances yet. Choose some on the Home page."),
    "report": ("Wala pay report kay wala pay appliances. Sugdi sa Home.",
               "Wala pang report dahil wala pang appliances. Magsimula sa Home.",
               "There is no report yet because no appliances are selected. Start on Home."),
    "trend": ("Idugang ang bill history aron makita ang monthly trend.",
              "Magdagdag ng bill history para makita ang buwanang trend.",
              "Add bill history to see the monthly trend."),
}


def empty_text(key):
    st.session_state.setdefault("lang", "Bisaya")
    return EMPTY_TEXT[key][LANGS.index(st.session_state["lang"])]
