"""Appliance tiles, typical wattages, the aircon duty cycle and the source register.

Method (kWh per month = watts x qty x hours/day x 30 / 1000 x duty cycle) follows the DOE PELP
Code of Practice: "Power Input x Daily Operating Hours x 30". Watts are TYPICAL values (status
"assumed") until replaced by the label of the real appliance. Every number in the app can be
traced to a row in SOURCES below; keep a saved copy of each source in docs/sources/.
"""

VECO_AVG_RATE = 15.39  # PHP/kWh: average of our main-household VECO bills, Sep-Nov 2026
DEFAULT_RATE_PER_KWH = VECO_AVG_RATE

# ---- Duty cycle: share of the time an aircon compressor really draws full power -----------------
# Fitted on OUR data (data/households.csv, 4 households with aircon: main + H1, H2, H5) by least
# squares on  actual_kWh - other_appliances_kWh = duty x aircon_kWh_at_100%.  Pooled fit = 0.47;
# the main household alone (VECO bills) gives 0.37.  Only 4 households, 3 of them derived from
# peso bills, so treat it as a rough default and replace it as soon as more aircon homes are added
# (run validate.py to refit).  Refrigerator: its 35 W is already an average (see below), so duty = 1.
AIRCON_DUTY = 0.47


def duty_for(name):
    """Duty cycle used for an appliance (1.0 = runs at full wattage the whole time)."""
    # The fitted project value is based on too few units to apply to inverter ACs.
    return AIRCON_DUTY if name and "aircon" in str(name).lower() and "inverter" not in str(name).lower() else 1.0


# ---- Source register ------------------------------------------------------------------------------
# status: what the team has actually checked.  "copy" = file saved in this project (docs/sources/).
ACCESSED = "Dec 11, 2026"
SOURCES = [
    {"id": "S1", "source": "DOE, PELP Implementing Guidelines presentation v2 (5.25.21): Code of Practice, "
                            "monthly kWh = power input x daily operating hours x 30",
     "url": "https://doe.gov.ph/sites/default/files/pdf/pelp/PELP%20IG%20Presentation%20Version%202%20Final%205.25.21.pdf",
     "copy": "", "status": "formula text seen " + ACCESSED + "; old DOE link no longer opens: save a copy or use the Wayback Machine"},
    {"id": "S2", "source": "DOE Philippine Energy Labeling Program (PELP), official portal (replaces the old pelp.doe.gov.ph, "
                            "retired Nov 2025 per the portal's advisories)",
     "url": "https://pelp.eumb.ph", "copy": "", "status": "opened " + ACCESSED},
    {"id": "S3", "source": "DOE-EUMB, National Energy Efficiency and Conservation Plan and Roadmap 2023-2050 (May 2023), p. 14: "
                            "household use = cooling and refrigeration 56%, appliances 18%, lighting 11%; PELP covers aircon, "
                            "refrigerators, TVs, lighting",
     "url": "https://prod-cms.doe.gov.ph/documents/d/eppb/neecp_and_roadmap_2023-2050_final_31_may_2023_final",
     "copy": "docs/sources/NEECP_and_Roadmap_2023-2050_Final_31_May_2023_FINAL.pdf", "status": "downloaded and read " + ACCESSED},
    {"id": "S4", "source": "CLASP (Dubytz & Kelpsaite), From Informational to Comparative: The New Philippine Energy Label, "
                            "30 Nov 2022, pp. 3-6: survey findings, label comprehension and consumer recommendations",
     "url": "https://www.clasp.ngo/wp-content/uploads/2023/01/PELP-Final-Report.pdf",
     "copy": "docs/sources/PELP-Final-Report.pdf", "status": "downloaded and read " + ACCESSED},
    {"id": "S5", "source": "DOE PELP refrigerating appliances list (Biannual Jul-Dec 2024): typical ~25 kWh/month, used as ~35 W average",
     "url": "https://legacy.doe.gov.ph/sites/default/files/pdf/pelp/4.%20Biannual%20%28July%201%20to%20Demeber%2031%2C%202024%29%20-%20Refrigerating%20Appliances.pdf",
     "copy": "", "status": "read earlier on " + ACCESSED + "; legacy.doe.gov.ph no longer resolves: save a copy"},
    {"id": "S6", "source": "VECO bills Sep-Nov 2026 (rate schedule V02-R-20), main household: source of the PHP 15.39/kWh average",
     "url": "", "copy": "kept by the team (bills)", "status": "primary document"},
    {"id": "S7", "source": "Our own dataset: 22 households, Cebu (Excel + data/households.csv). Data quality is labeled per household",
     "url": "", "copy": "docs/data/KuryenteWise_real_household_data.xlsx", "status": "own data"},
    {"id": "S8", "source": "Sahakian & Steinberger (2011), 'Staying Cool in Metro Manila', Journal of Industrial Ecology 15(1), pp. 171-186. Table 1: national cooling use (2004); pp. 14, 20: fan use and limits on individual choice in selected Tondo homes",
     "url": "https://doi.org/10.1111/j.1530-9290.2010.00305.x", "copy": "docs/sources/Sahakian_Steinberger_2011_Staying_Cool_Metro_Manila.pdf", "status": "provided PDF copied; page references checked"},
    {"id": "S9", "source": "Bensel & Remedio (1995), 'Residential energy use patterns in Cebu City, Philippines', Energy 20(3), pp. 173-187. Historical survey of 603 Cebu households (1992); appliance patterns, income and household energy context",
     "url": "https://doi.org/10.1016/0360-5442(94)00071-A", "copy": "docs/sources/Bensel_Remedio_1995_Residential_Energy_Cebu.pdf", "status": "provided PDF copied; 1992 data treated as historical context"},
]

# name: (emoji, short label, typical watts, default hours/day, source id of the watts value or "")
APPLIANCES = {
    "Aircon (1.0 HP window)": ("❄️", "Aircon", 900, 6, ""),            # hours default: S4 (61% run >6 h/day)
    "Aircon (1.5 HP inverter)": ("❄️", "Aircon inverter", 1100, 6, ""),
    "Refrigerator": ("🧊", "Ref", 35, 24, "S5"),  # ~25 kWh/month => ~35 W average over 24 h
    "Electric fan (stand)": ("🌀", "Fan", 55, 8, ""),
    "Ceiling fan": ("🌀", "Ceiling fan", 75, 8, ""),
    "LED TV (32-43 in)": ("📺", "TV", 60, 5, ""),
    "Rice cooker": ("🍚", "Rice cooker", 600, 1, ""),
    "Washing machine": ("🧺", "Washing machine", 400, 1, ""),
    "Electric iron": ("👔", "Iron", 1000, 0.5, ""),
    "Water dispenser": ("🚰", "Water dispenser", 100, 8, ""),
    "Laptop": ("💻", "Laptop", 65, 5, ""),
    "Desktop computer": ("🖥️", "Desktop", 200, 5, ""),
    "LED light bulb": ("💡", "Light", 9, 5, ""),
    "Phone charger": ("📱", "Phone charger", 10, 2, ""),
    "Microwave oven": ("♨️", "Microwave", 1000, 0.25, ""),
    "Electric kettle": ("☕", "Kettle", 1500, 0.25, ""),
    "Water heater (shower)": ("🚿", "Water heater", 3500, 0.3, ""),
}
COMMON_APPLIANCES = {n: v[2] for n, v in APPLIANCES.items()}
PRESET = [("Refrigerator", 1), ("Ceiling fan", 1), ("LED light bulb", 3), ("LED TV (32-43 in)", 1),
          ("Rice cooker", 1), ("Phone charger", 2)]

DOE_BASED = {"Refrigerator"}  # watts taken from a DOE list; the rest stay "assumed" until the label is read


def source_rows():
    """One row per appliance: where its watts and duty cycle come from."""
    rows = []
    for n, v in APPLIANCES.items():
        duty = duty_for(n)
        if n in DOE_BASED:
            status, src = "DOE list (average of ~25 kWh/month)", "S5"
        elif duty < 1:
            status, src = f"typical watts (assumed); duty {duty:.2f} fitted on our 4 aircon households", "S7"
        else:
            status, src = "typical watts (assumed): replace with your appliance label", "-"
        rows.append({"Appliance": n, "Watts": v[2], "Duty cycle": duty, "Status": status, "Source": src})
    return rows


def source_list():
    """The document register (for the 'Where is this from?' table)."""
    return [{"ID": s["id"], "Source": s["source"], "Link": s["url"] or None,
             "Copy in project": s["copy"] or "NOT YET saved", "Checked": s["status"]} for s in SOURCES]

