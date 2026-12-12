"""KuryenteWise visual system and shared presentation helpers."""
import base64
from html import escape
from inspect import signature
import streamlit as st
from utils.i18n import ui

STRETCH = {"width": "stretch"} if "width" in signature(st.plotly_chart).parameters else {"use_container_width": True}
NAVY = "#0B1220"
YELLOW = "#FFC72C"
BLUE = "#2F6BFF"
PALETTE = [BLUE, YELLOW, "#17A2A5", "#845EF7", "#F08C35", "#64748B", "#D9485F", "#2B8A3E"]
BOLT = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 60 64"><polygon points="34,2 6,36 26,36 18,62 54,24 33,24 46,2" fill="#FFC72C"/></svg>'

def _uri(svg):
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()

def inject_css():
    from pathlib import Path
    css = Path(__file__).resolve().parents[1] / "assets" / "theme.css"
    st.markdown("<style>" + css.read_text(encoding="utf-8") + "</style>", unsafe_allow_html=True)

def landing_hero(kwh=None, bill=None, rate=None, n_apps=0):
    'Hero with a source-traceable VECO bill average or the live estimate.'
    live = kwh is not None and bill is not None
    cents = round(float(bill) * 100) if live else 476561
    kwh_t = f"{kwh:,.1f}" if live else "309.7"
    rate_t = f"{rate:,.2f}" if live and rate else "15.39"
    tag = ui("YOUR ESTIMATE", "TANTIYA MO", "IMONG BANABANA") if live else "VECO BILL AVERAGE · SEP–NOV 2026"
    sub = ui("estimated monthly bill", "tinatayang buwanang bill", "banabana nga bayranan kada bulan") if live else ui("average current bill (3 bills)", "karaniwang bill ngayon (3 bill)", "kasagarang bayranan karon (3 ka bill)")
    usage_label = ui("your monthly estimate", "tantiya mo kada buwan", "imong banabana kada bulan") if live else ui("average billed usage", "karaniwang konsumo sa bill", "kasagarang konsumo sa bill")
    with st.container(key="kw_hero"):
        left, right = st.columns([1.2, .8], gap="large")
        with left:
            st.markdown(
                f'<span class="kw-chip">{ui("ELECTRICITY ESTIMATOR FOR CEBU HOUSEHOLDS", "TANTIYA NG KURYENTE PARA SA MGA SAMBAHAYAN SA CEBU", "BANABANA SA KURYENTE PARA SA MGA PANIMALAY SA CEBU")}</span>'
                f'<div class="kw-brand"><span class="k1">Kuryente</span><img src="{_uri(BOLT)}" alt=""><span class="k2">Wise</span></div>'
                f'<div class="kw-lead">{ui("Estimate your household electricity use and monthly bill before it arrives. Try the calculator without an account.", "Tantiyahin ang konsumo at buwanang bill ng inyong bahay bago ito dumating. Subukan ang calculator nang walang account.", "Banabaya ang konsumo sa kuryente ug bayranan kada bulan sa inyong panimalay. Sulayi ang calculator nga walay account.")}</div>'
                f'<div class="kw-pills"><span>{ui("22-household convenience sample", "Sample ng 22 sambahayan", "Sample sa 22 ka panimalay")}</span><span>{ui("1 household with VECO bills", "1 sambahayang may VECO bill", "1 ka panimalay nga adunay VECO bill")}</span><span>DOE PELP</span><span>{ui("No generative AI", "Walang generative AI", "Walay generative AI")}</span></div>',
                unsafe_allow_html=True,
            )
        with right:
            st.iframe(f'''<!doctype html><html><head><meta name="viewport" content="width=device-width, initial-scale=1"><style>
            
            *{{box-sizing:border-box}} body{{margin:0;font-family:Sora,"Segoe UI",sans-serif}} .card{{position:relative;overflow:hidden;border-radius:20px;padding:24px;background:#0B1220;color:#fff;box-shadow:0 16px 42px #0b122022;animation:rise .6s ease both}}
            .card:after{{content:"";position:absolute;width:180px;height:180px;border-radius:50%;right:-70px;top:-80px;background:#FFC72C22;pointer-events:none}}
            .top,.amount,.sub,.row{{position:relative;z-index:1}} .top{{display:flex;justify-content:space-between;gap:8px;font-size:.69rem;color:#E3E9F2}} .top b{{color:#FFC72C;font-weight:600;white-space:nowrap}}
            .amount{{font-size:clamp(2rem,5vw,3rem);line-height:1.2;font-weight:800;letter-spacing:-1px;margin:13px 0 1px;color:#fff;white-space:nowrap}}
            .sub{{color:#D9E0EC;font-size:.85rem}} .row{{display:flex;gap:10px;flex-wrap:wrap;margin-top:17px}} .row div{{border-radius:12px;background:#FFFFFF12;padding:9px 12px;font-size:.72rem;color:#F4F6FB}} .row strong{{display:block;font-size:.9rem;color:#FFC72C}}
            @keyframes rise{{from{{opacity:0;transform:translateY(7px)}}to{{opacity:1;transform:translateY(0)}}}} @media(prefers-reduced-motion:reduce){{.card{{animation:none}}}} @media(max-width:420px){{.card{{padding:20px}}}}
            </style></head><body><div class="card"><div class="top"><span>{tag}</span><b>S6 · VECO bills</b></div>
            <div class="amount" id="kwBill" aria-label="PHP {cents // 100:,}.{cents % 100:02d}">PHP 0.00</div>
            <div class="sub">{sub}</div><div class="row"><div><strong>{kwh_t} kWh</strong>{usage_label}</div>
            <div><strong>PHP {rate_t}</strong>average PHP/kWh</div></div></div>
            <script>const el=document.getElementById('kwBill'),target={cents};const start=performance.now(),duration=1300;function tick(now){{const p=Math.min(1,(now-start)/duration),ease=1-Math.pow(1-p,3),v=Math.round(target*ease);el.textContent='PHP '+(v/100).toLocaleString('en-PH',{{minimumFractionDigits:2,maximumFractionDigits:2}});if(p<1)requestAnimationFrame(tick)}}requestAnimationFrame(tick)</script></body></html>''', height=214, alt="Animated bill estimate and VECO source figures")


def feature_cards():
    labels = (
        (ui("Estimate", "Tantiya", "Banabana"), ui("Choose appliances, quantities and daily hours to estimate monthly use and cost.", "Pumili ng mga appliance, dami, at oras bawat araw para tantiyahin ang buwanang konsumo at gastos.", "Pilia ang mga gamit, gidaghanon ug oras kada adlaw aron banabanaon ang konsumo ug gasto kada bulan.")),
        (ui("Forecast", "Pagtataya", "Tagna"), ui("Use your entered bill history with a classical trend method to view next month.", "Gamitin ang kasaysayan ng bill para tantiyahin ang susunod na buwan.", "Gamita ang imong mga bill kaniadto aron banabanaon ang sunod nga bulan.")),
        (ui("Save", "Magtipid", "Pagtipid"), ui("Review rule-based tips and test simple changes in What-If.", "Tingnan ang mga tip at subukan ang mga pagbabago sa What-If.", "Tan-awa ang mga tip ug sulayi ang kausaban sa What-If.")),
    )
    cards = "".join(f'<div class="kw-card"><div class="ic">{icon}</div><small>{ui("STEP", "HAKBANG", "LAKANG")} 0{i}</small><h3>{title}</h3><p>{body}</p></div>' for icon, (title, body) in zip(("🧮", "📈", "💡"), labels))
    st.markdown(f'<div class="kw-cards">{cards}</div>', unsafe_allow_html=True)

def hero(title: str, subtitle: str = "", bolt: bool = True):
    st.markdown(f'<div class="kw-page"><span class="kw-eyebrow">KURYENTEWISE</span><h1>{escape(title)}</h1><p>{escape(subtitle)}</p><div class="kw-line"></div></div>', unsafe_allow_html=True)

def style_fig(fig):
    fig.update_layout(colorway=PALETTE, template="plotly_white", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(family="Sora, sans-serif", color="#0B1220"), margin=dict(l=10,r=10,t=50,b=10))
    return fig


def section(n, title, sub=""):
    """Numbered section header for the 3-step calculator."""
    sub_html = f"<small>{escape(sub)}</small>" if sub else ""
    st.markdown(f'<div class="kw-sec"><span class="n">{n}</span><div><h2>{escape(title)}</h2>{sub_html}</div></div>', unsafe_allow_html=True)

def result_card(kwh, monthly, daily, label="Estimated monthly bill"):
    st.markdown(
        f'<div class="kw-result"><div class="lab">{escape(label)}</div><div class="amt">PHP {monthly:,.2f}</div>'
        f'<div class="row"><div><b>{kwh:,.1f}</b>kWh per month</div><div><b>PHP {monthly:,.2f}</b>per month</div>'
        f'<div><b>PHP {daily:,.2f}</b>per day</div></div></div>', unsafe_allow_html=True)

def _md_inline(text):
    import re
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", escape(text))

def tip_cards(md):
    """Turn the rule-based '- ' bullet text into cards (text is unchanged)."""
    lines = [l.strip()[2:] for l in md.splitlines() if l.strip().startswith("- ")]
    out = ['<div class="kw-tips">']
    for i, l in enumerate(lines):
        cls = "kw-tip last" if i == len(lines) - 1 else "kw-tip"
        out.append(f'<div class="{cls}">{_md_inline(l)}</div>')
    out.append("</div>")
    st.markdown("".join(out), unsafe_allow_html=True)

def empty_state(title, body):
    st.markdown(f'<div class="kw-empty"><b>{escape(title)}</b>{escape(body)}</div>', unsafe_allow_html=True)

def save_card(title, body):
    st.markdown(f'<div class="kw-save"><h3>{escape(title)}</h3><p>{escape(body)}</p></div>', unsafe_allow_html=True)

def source_cards(rows):
    out = ['<div class="kw-src">']
    for r in rows:
        link = f'<a href="{escape(r["Link"])}" target="_blank" rel="noopener">{escape(r["Link"])}</a>' if r.get("Link") else ""
        note = escape(" · ".join(x for x in (str(r.get("Copy in project", "") or ""), str(r.get("Checked", "") or "")) if x))
        out.append(f'<div><b>{escape(str(r["ID"]))}</b> {escape(str(r["Source"]))}<br>{link}<em>{note}</em></div>')
    out.append("</div>")
    st.markdown("".join(out), unsafe_allow_html=True)
