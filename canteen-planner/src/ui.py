"""Look and feel: CSS, cards, food illustrations and chart styling."""
import streamlit as st

PURPLE, PINK, CYAN, YELLOW, GREEN, ORANGE, BLUE = "#6D28D9", "#DB2777", "#06B6D4", "#FFD43B", "#047857", "#B45309", "#1D4ED8"

CSS = """<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
html,body,.stApp,button,input,textarea{font-family:'Plus Jakarta Sans',sans-serif}
header[data-testid="stHeader"]{background:transparent}
.block-container{max-width:1320px;padding-top:2.2rem;padding-bottom:3rem}
.hero{position:relative;overflow:hidden;border-radius:28px;padding:30px 36px;color:#fff;margin-bottom:18px;
 background:linear-gradient(120deg,#2E1065 0%,#5B21B6 55%,#9D174D 100%);display:flex;flex-wrap:wrap;gap:24px;
 justify-content:space-between;align-items:center;box-shadow:0 18px 40px rgba(76,29,149,.28)}
.hero h1{font-family:'DM Serif Display',serif;color:#fff;font-size:2.7rem;line-height:1.1;padding:8px 0;margin:0}
.hero h1 em{color:#FFD43B;font-style:normal}
.chip{display:inline-block;border:1px solid rgba(255,255,255,.4);border-radius:99px;padding:4px 12px;font-size:.78rem;margin:0 6px 6px 0}
.total{font-size:4.2rem;font-weight:800;line-height:1;color:#FFD43B}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:16px;margin-bottom:18px}
.kpi,.item{background:#fff;border:1px solid #E9E5F5;border-radius:20px;padding:18px 20px;box-shadow:0 8px 24px rgba(46,16,101,.07)}
.kpi small{display:block;color:#5B5675;font-weight:600}.kpi b{display:block;font-size:2rem;font-weight:800;margin:4px 0}
.kpi span{font-size:.78rem;color:#5B5675}
.items{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:16px;margin-bottom:18px}
.item{transition:transform .15s}.item:hover{transform:translateY(-3px)}
.item .top{display:flex;align-items:center;gap:12px;font-weight:700}
.item .qty{font-size:2.8rem;font-weight:800;color:#5B21B6;line-height:1.1;margin-top:8px}
.item .sub{font-size:.82rem;color:#5B5675}
.bar{position:relative;height:8px;border-radius:8px;background:#EEEAFB;margin:12px 0 8px}
.bar i{position:absolute;top:0;bottom:0;border-radius:8px;background:#C4B5FD}
.bar u{position:absolute;top:-4px;width:4px;height:16px;border-radius:4px;background:#5B21B6}
.pill{display:inline-block;border-radius:99px;padding:4px 12px;font-size:.76rem;font-weight:700}
.note{border-radius:16px;padding:14px 18px;margin-bottom:10px;background:#fff;border:1px solid #E9E5F5;font-size:.92rem}
[class*="st-key-card"]{background:#fff;border:1px solid #E9E5F5;border-radius:20px;padding:18px 20px;box-shadow:0 8px 24px rgba(46,16,101,.07)}
h2,h3{font-family:'DM Serif Display',serif;font-weight:400}
[data-testid="stSidebar"] [data-testid="stRadio"],[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"]{width:100%}
[data-testid="stSidebar"] [role="radiogroup"] label>div:first-child{display:none}
[data-testid="stSidebar"] [role="radiogroup"] label{width:100%;padding:10px 12px;border-radius:12px;margin-bottom:2px}
[data-testid="stSidebar"] [role="radiogroup"] label:hover{background:#2A1B52}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked){background:#43287F}
.stButton button,.stDownloadButton button,.stFormSubmitButton button{border-radius:99px;font-weight:700;padding:.5rem 1.3rem}
.brand{font:400 1.7rem 'DM Serif Display',serif;color:#fff}.brand em{color:#FFD43B;font-style:normal}
</style>"""

_PLATE = '<circle cx="50" cy="50" r="46" fill="{bg}"/><circle cx="50" cy="52" r="33" fill="#fff"/>'
_FOOD = {
    "veg_meals": ("#BBF7D0", '<path d="M30 56Q50 30 70 56Z" fill="#FDE68A"/><circle cx="35" cy="66" r="7" fill="#EA580C"/><circle cx="52" cy="68" r="7" fill="#16A34A"/><circle cx="68" cy="63" r="7" fill="#CA8A04"/>'),
    "chicken_biryani": ("#FFD43B", '<path d="M26 66Q30 34 50 34Q72 34 74 66Q50 78 26 66Z" fill="#F59E0B"/><ellipse cx="46" cy="55" rx="11" ry="8" fill="#9A3412"/><path d="M58 46q10-8 12 3q-8 5-12-3Z" fill="#16A34A"/>'),
    "variety_rice": ("#FED7AA", '<path d="M25 64Q50 24 75 64Q50 78 25 64Z" fill="#FACC15"/><circle cx="43" cy="54" r="4" fill="#DC2626"/><circle cx="57" cy="60" r="4" fill="#16A34A"/><circle cx="53" cy="46" r="4" fill="#DC2626"/>'),
    "curd_rice": ("#BAE6FD", '<path d="M24 52H76Q72 80 50 80T24 52Z" fill="#7C3AED"/><ellipse cx="50" cy="52" rx="26" ry="9" fill="#FEF9C3"/><circle cx="43" cy="50" r="2.5" fill="#166534"/><circle cx="56" cy="53" r="2.5" fill="#B91C1C"/>'),
    "veg_puff": ("#FBCFE8", '<path d="M26 62L48 34L76 58L52 74Z" fill="#D97706"/><path d="M36 60L54 42M46 66L64 50" stroke="#FDE68A" stroke-width="3" stroke-linecap="round"/>'),
    "samosa": ("#DDD6FE", '<path d="M24 70L45 34L66 70Z" fill="#D97706"/><path d="M52 72L68 46L80 72Z" fill="#F59E0B"/>'),
}

def art(item, size=56):
    bg, food = _FOOD[item]
    return f'<svg viewBox="0 0 100 100" width="{size}" height="{size}" aria-hidden="true">{_PLATE.format(bg=bg)}{food}</svg>'

def html(s):
    st.markdown(s, unsafe_allow_html=True)

def hero(title, accent, subtitle, total, chips):
    c = "".join(f'<span class="chip">{x}</span>' for x in chips)
    html(f'<div class="hero"><div>{c}<h1>{title} <em>{accent}</em></h1><div>{subtitle}</div></div>'
         f'<div style="display:flex;gap:22px;align-items:center">{art("chicken_biryani", 110)}'
         f'<div><div class="total">{total}</div><div>plates to prepare</div></div></div></div>')

def kpis(cards):
    html('<div class="kpis">' + "".join(
        f'<div class="kpi" style="border-top:5px solid {c}"><small>{t}</small><b style="color:{c}">{v}</b><span>{n}</span></div>'
        for t, v, n, c in cards) + "</div>")

TONES = {"Balanced": ("#D1FAE5", "#065F46"), "Waste risk": ("#FFEDD5", "#9A3412"),
         "Stock-out risk": ("#DBEAFE", "#1E3A8A"), "Closed": ("#E5E7EB", "#374151")}

def pill(label):
    bg, fg = TONES[label]
    return f'<span class="pill" style="background:{bg};color:{fg}">{label}</span>'

def item_cards(rows):
    """rows: dicts with id, name, qty, forecast, low, high, risk, hold."""
    top = max([max(r["high"], r["qty"]) for r in rows] + [1]) * 1.1
    out = '<div class="items">'
    for r in rows:
        out += (f'<div class="item"><div class="top">{art(r["id"])}<span>{r["name"]}</span></div>'
                f'<div class="qty">{r["qty"]}</div><div class="sub">plates · forecast {r["forecast"]}</div>'
                f'<div class="bar"><i style="left:{r["low"] / top:.0%};width:{(r["high"] - r["low"]) / top:.0%}"></i>'
                f'<u style="left:{r["qty"] / top:.0%}"></u></div>'
                f'<div class="sub" style="margin-bottom:10px">Likely {r["low"]} to {r["high"]} · hold {r["hold"]} h</div>{pill(r["risk"])}</div>')
    html(out + "</div>")

def chart(fig, height=330):
    fig.update_layout(height=height, margin=dict(l=8, r=8, t=12, b=8), paper_bgcolor="rgba(0,0,0,0)",
                      plot_bgcolor="rgba(0,0,0,0)", font=dict(family="Plus Jakarta Sans", color="#161331"),
                      legend=dict(orientation="h", y=1.14, x=0), bargap=.35)
    fig.update_xaxes(title=None, showgrid=False, automargin=True)
    fig.update_yaxes(gridcolor="#EEEAFB", automargin=True)
    st.plotly_chart(fig, theme=None, config={"displayModeBar": False})
