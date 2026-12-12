"""Shared session state so all pages see the same data, with authenticated Supabase persistence."""
import json
from datetime import date

import streamlit as st
from utils import db
from utils.appliances import DEFAULT_RATE_PER_KWH

DEMO_APPLIANCES = [
    {"name": "Aircon (1.0 HP window)", "watts": 900, "qty": 1, "hours": 6},
    {"name": "Refrigerator", "watts": 35, "qty": 1, "hours": 24},
    {"name": "Electric fan (stand)", "watts": 55, "qty": 2, "hours": 8},
    {"name": "LED TV (32-43 in)", "watts": 60, "qty": 1, "hours": 5},
    {"name": "Rice cooker", "watts": 600, "qty": 1, "hours": 1},
    {"name": "Laptop", "watts": 65, "qty": 2, "hours": 6},
]
DEMO_HISTORY = [  # illustrative values only
    {"year": 2026, "month": m, "kwh": k, "bill": b} for m, k, b in [
        (5, 240.0, 3180.0), (6, 228.0, 3020.0), (7, 215.0, 2850.0),
        (8, 210.0, 2790.0), (9, 205.0, 2720.0), (10, 198.0, 2630.0)]
]


def init_state():
    """Load the account before any page reads its data or attempts an autosave."""
    user_id = st.session_state["user_id"]
    if st.session_state.get("_household_owner") == user_id:
        return
    try:
        data = db.load_profile(user_id) or {}
    except Exception:
        st.error("Your household could not be loaded. Check the connection and the Supabase migration, then retry.")
        st.button("Retry")
        st.stop()
    # keep what the person entered as a guest if the account is still empty
    st.session_state["appliances"] = data.get("appliances") or st.session_state.get("appliances", [])
    st.session_state["history"] = [dict(h, year=int(h.get("year", date.today().year)))
                                    for h in (data.get("history") or st.session_state.get("history", []))]
    st.session_state["rate"] = float(data.get("rate", st.session_state.get("rate", DEFAULT_RATE_PER_KWH)))
    # A guest widget value must not override the account value after sign-in.
    st.session_state.pop("rate_in", None)
    st.session_state["_household_owner"] = user_id
    st.session_state["_saved_snapshot"] = _snapshot()


def load_demo():
    st.session_state["appliances"] = [dict(a) for a in DEMO_APPLIANCES]
    st.session_state["history"] = [dict(h) for h in DEMO_HISTORY]
    st.session_state["rate"] = DEFAULT_RATE_PER_KWH
    st.session_state.pop("rate_in", None)
    for key in list(st.session_state):
        if str(key).startswith("h_") or str(key).startswith("whatif_"):
            st.session_state.pop(key, None)


def _snapshot():
    return json.dumps(
        [st.session_state["rate"], st.session_state["appliances"], st.session_state["history"]],
        sort_keys=True,
    )


def autosave():
    user_id = st.session_state.get("user_id")
    if not user_id or st.session_state.get("_household_owner") != user_id:
        return
    snapshot = _snapshot()
    if snapshot == st.session_state.get("_saved_snapshot"):
        return
    try:
        db.save_profile(user_id, st.session_state["rate"], st.session_state["appliances"], st.session_state["history"])
    except Exception:
        st.error("Your latest changes are still in this tab. Retry the save before logging out.")
        st.button("Retry save")
    else:
        st.session_state["_saved_snapshot"] = snapshot


def init_guest():
    """Guest mode: everything works without an account; nothing is saved."""
    st.session_state.setdefault("appliances", [])
    st.session_state.setdefault("history", [])
    st.session_state.setdefault("rate", DEFAULT_RATE_PER_KWH)
