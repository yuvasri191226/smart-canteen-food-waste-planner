"""Smart Canteen Food Waste Planner. Run: streamlit run app.py"""
import io
from datetime import datetime
import joblib
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

from src import auth, generate, validate, train, decide, report, ui
from src.config import ITEMS, INGREDIENTS, MODELS, REPORTS, COSTS, OVERRIDES, PROCESSED, load_costs

st.set_page_config(page_title="PrepWise Canteen", page_icon=":material/restaurant:", layout="wide")
ui.html(ui.CSS)
current_user = auth.require_login()

@st.cache_resource
def load():
    if not (MODELS / "latest.joblib").exists() or not PROCESSED.exists():
        generate.generate(); df, _ = validate.run()
        train.train(df); report.figures(df); report.simulate(df, joblib.load(MODELS / "latest.joblib"))
    return pd.read_csv(PROCESSED, parse_dates=["service_date"]), joblib.load(MODELS / "latest.joblib")

df, bundle = load()
costs = load_costs()

with st.sidebar:
    ui.html('<div class="brand">Prep<em>Wise</em></div><div style="font-size:.8rem;margin-bottom:14px">Canteen intelligence · Synthetic demo data</div>')
    ICONS = {"Overview": ":material/dashboard:", "Prep Sheet": ":material/restaurant_menu:", "Analytics": ":material/monitoring:",
             "What-if": ":material/tune:", "Data Check": ":material/fact_check:", "Settings": ":material/settings:"}
    page = st.radio("Menu", list(ICONS), format_func=lambda p: f"{ICONS[p]} {p}", label_visibility="collapsed")
    st.divider()
    date = pd.Timestamp(st.date_input("Service date", decide.next_service_date(df), min_value=decide.next_service_date(df)))
    day_type = st.selectbox("Day type", ["working", "exam", "holiday"], format_func=str.title)
    event = st.toggle("College event planned")
    closed = st.toggle("Canteen closed", value=date.dayofweek == 6)
    st.divider()
    auth.sidebar_account(current_user)

fc = decide.forecast(df, bundle, date, day_type, event, closed)
rec = decide.recommend(fc, costs)
# manager overrides apply only to the selected date
over = st.session_state.setdefault("over", {}).get(str(date.date()), {})
final = rec.prepare.copy()
if not closed:
    for k, v in over.items(): final[k] = v["qty"]

TITLES = {"Overview": ("Cook smart,", "waste less.", "Your next service at a glance."),
          "Prep Sheet": ("The kitchen", "prep sheet.", "Quantities, reasons and manager decisions."),
          "Analytics": ("Know your", "numbers.", "How well the model forecasts, and where food is lost."),
          "What-if": ("Test the", "what-ifs.", "See the trade-off before you decide."),
          "Data Check": ("Trust, but", "verify.", "Validate every record before it reaches the model."),
          "Settings": ("Tune the", "assumptions.", "Costs and shelf life behind every recommendation.")}
ui.hero(*TITLES[page], int(final.sum()), [f"{date:%A, %d %B %Y}", day_type.title(), "Event day" if event else "No event",
                                          "Closed" if closed else "Open", "Synthetic demo data"])

def names(i): return ITEMS[i][0]

def sheet():
    s = rec[["item", "forecast", "low", "high", "hold_hours"]].copy()
    s["recommended"] = rec.prepare
    s["final_prepare"] = final
    s["risk"] = [decide.risk(final[i], fc["mean"][i], fc.sigma[i]) for i in s.index]
    return s

def pdf_bytes(s):
    buf, sty = io.BytesIO(), getSampleStyleSheet()
    data = [["Item", "Forecast", "Prepare", "Hold (h)", "Risk"]] + s[["item", "forecast", "final_prepare", "hold_hours", "risk"]].astype(str).values.tolist()
    t = Table(data); t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), .5, colors.grey), ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E9DDFF"))]))
    SimpleDocTemplate(buf).build([Paragraph(f"Prep sheet {date.date()} (synthetic demo data)", sty["Title"]), Spacer(1, 12), t])
    return buf.getvalue()

def cards():
    ui.item_cards([{"id": i, "name": r["item"], "qty": int(final[i]), "forecast": r.forecast, "low": r.low, "high": r.high,
                    "hold": r.hold_hours, "risk": decide.risk(final[i], fc["mean"][i], fc.sigma[i])} for i, r in rec.iterrows()])

def holdout():
    return pd.read_csv(REPORTS / "holdout_errors.csv", parse_dates=["service_date"])

def policy_chart(p):
    fig = go.Figure([go.Bar(name="Waste", x=p.index, y=p.waste_cost, marker_color=ui.PINK),
                     go.Bar(name="Lost sales", x=p.index, y=p.lost_sales_cost, marker_color=ui.PURPLE)])
    fig.update_layout(barmode="stack"); fig.update_yaxes(tickprefix="₹"); ui.chart(fig)

if page == "Overview":
    pol = decide.policies(fc, rec, costs)
    saving = pol.total["Same as last week"] - pol.total["Forecast + safety rule"]
    mae = holdout().query("stockout_flag == 0").abs_error.mean()
    ui.kpis([("Expected waste cost", f"₹{rec.waste_cost.sum():,.0f}", "this service, assumed costs", ui.ORANGE),
             ("Expected lost sales", f"₹{rec.lost_sales_cost.sum():,.0f}", "this service, assumed prices", ui.BLUE),
             ("Saving vs last week's plan", f"₹{saving:,.0f}", "this service, before overrides", ui.GREEN),
             ("Typical forecast error", f"{mae:.1f}", "plates per item, test days", ui.PURPLE)])
    st.subheader("Recommendation by item"); cards()
    a, b = st.columns([3, 2])
    with a, st.container(key="card_trend"):
        st.subheader("Last 30 services")
        t = df[df.closure_flag == 0].groupby("service_date")[["units_prepared", "units_sold"]].sum().tail(30)
        fig = go.Figure([go.Scatter(x=t.index, y=t.units_prepared, name="Prepared", line=dict(color=ui.PINK, width=2, dash="dot")),
                         go.Scatter(x=t.index, y=t.units_sold, name="Sold", fill="tozeroy", line=dict(color=ui.PURPLE, width=3),
                                    fillcolor="rgba(109,40,217,.12)")])
        ui.chart(fig)
    with b, st.container(key="card_policy"):
        st.subheader("3 policies compared"); policy_chart(pol)
    st.subheader("Needs your attention")
    last = df[df.service_date == df.service_date.max()]
    for _, r in last[last.stockout_flag == 1].iterrows():
        ui.html(f'<div class="note">{ui.pill("Stock-out risk")} &nbsp; <b>{names(r.item_id)}</b> sold out on {r.service_date:%d %b}. Real demand was probably above {r.units_sold:.0f}.</div>')
    w = holdout().query("stockout_flag == 0").nlargest(1, "abs_error").iloc[0]
    ui.html(f'<div class="note">{ui.pill("Stock-out risk" if w.units_sold > w.prediction else "Waste risk")} &nbsp; <b>Surprise day</b> {w.service_date:%d %b}: {names(w.item_id)} sold {w.units_sold:.0f}, model said {w.prediction:.0f}.</div>')
    ui.html(f'<div class="note">{ui.pill("Balanced")} &nbsp; <b>Food safety first.</b> Leftovers are never counted as stock for another day.</div>')

elif page == "Prep Sheet":
    cards(); s = sheet()
    a, b, _ = st.columns([1, 1, 3])
    a.download_button("Download CSV", s.to_csv(index=False), f"prep_{date.date()}.csv", "text/csv", icon=":material/download:")
    b.download_button("Download PDF", pdf_bytes(s), f"prep_{date.date()}.pdf", "application/pdf", icon=":material/picture_as_pdf:")
    item = st.selectbox("Choose an item to explain or override", list(ITEMS), format_func=names)
    r = rec.loc[item]
    a, b = st.columns(2)
    with a, st.container(key="card_why"):
        st.subheader("Why this quantity?")
        ui.html(ui.art(item, 96))
        st.write(f"The model expects about **{r.forecast}** plates (likely {r.low} to {r.high}). Running short is weighed against wasting a plate, "
                 f"giving a target service level of **{r.service_level:.0%}**, so the rule says **{r.prepare}**. Serve within {r.hold_hours} hours.")
    with b, st.container(key="card_override"):
        st.subheader("Manager override")
        with st.form("override", border=False):
            qty = st.number_input("Quantity", 0, 1000, int(final[item]))
            reason = st.text_input("Reason", placeholder="e.g. guest lecture at 1 pm")
            if st.form_submit_button("Save override", type="primary", disabled=closed):
                if not reason.strip():
                    st.error("Please give a reason.")
                else:
                    st.session_state.over.setdefault(str(date.date()), {})[item] = {"qty": int(qty)}
                    row = pd.DataFrame([{"saved_at": datetime.now().isoformat(timespec="seconds"), "service_date": date.date(),
                                         "item_id": item, "model_qty": int(r.prepare), "manager_qty": int(qty), "reason": reason}])
                    row.to_csv(OVERRIDES, mode="a", header=not OVERRIDES.exists(), index=False)
                    st.rerun()
    if OVERRIDES.exists():
        st.subheader("Override history")
        log = pd.read_csv(OVERRIDES, parse_dates=["service_date"]).merge(df[["service_date", "item_id", "units_sold"]], on=["service_date", "item_id"], how="left")
        st.dataframe(log, hide_index=True)
    st.subheader("Shopping list")
    need = {}
    for i, g in INGREDIENTS.items():
        for k, v in g.items(): need[k] = need.get(k, 0) + v * final[i] / 1000
    ui.kpis([(k.title(), f"{v:.1f} kg", "assumed grams per plate", ui.PURPLE) for k, v in need.items()])

elif page == "Analytics":
    res = pd.read_csv(REPORTS / "results_table.csv"); res = res[res.stockout_handling == "imputed"]
    best = res[res.model == bundle["name"]].iloc[0]; base = res[res.model == "baseline_last_week"].iloc[0]
    ui.kpis([("Model in use", bundle["name"].replace("_", " ").title(), f"version {bundle['version']}", ui.PURPLE),
             ("Test error (MAE)", f"{best.holdout_mae:.2f}", "plates per item", ui.GREEN),
             ("Last-week baseline", f"{base.holdout_mae:.2f}", "plates per item", ui.ORANGE),
             ("Error reduced by", f"{1 - best.holdout_mae / base.holdout_mae:.0%}", "synthetic test days", ui.BLUE)])
    with st.container(key="card_forecast"):
        st.subheader("Forecast vs actual")
        item = st.selectbox("Item", list(ITEMS), format_func=names)
        h = holdout().query("item_id == @item")
        fig = go.Figure([go.Scatter(x=h.service_date, y=h.units_sold, name="Sold", line=dict(color=ui.PURPLE, width=3)),
                         go.Scatter(x=h.service_date, y=h.prediction, name="Model", line=dict(color=ui.PINK, width=3)),
                         go.Scatter(x=h.service_date, y=h.baseline, name="Last week", line=dict(color="#9CA3AF", dash="dot"))])
        ui.chart(fig)
        if h.abs_error.tail(6).mean() > 1.5 * h.abs_error.mean():
            st.warning("Recent error is rising for this item. Consider retraining.")
    a, b = st.columns(2)
    with a, st.container(key="card_models"):
        st.subheader("Model leaderboard")
        m = res.sort_values("holdout_mae", ascending=False)
        fig = px.bar(m, x="holdout_mae", y=m.model.str.replace("_", " ").str.title(), orientation="h", text="holdout_mae", color_discrete_sequence=[ui.PURPLE])
        fig.update_yaxes(title=None); ui.chart(fig)
    with b, st.container(key="card_waste"):
        st.subheader("Where money is wasted (28 days)")
        d = df[df.service_date > df.service_date.max() - pd.Timedelta(days=28)]
        w = d.groupby("item_id").leftover_units.sum() * costs.unit_cost
        fig = px.pie(names=[names(i) for i in w.index], values=w.values, hole=.62,
                     color_discrete_sequence=[ui.PURPLE, ui.PINK, ui.CYAN, ui.YELLOW, "#10B981", "#F97316"])
        ui.chart(fig)
    with st.expander("Full results table"):
        st.dataframe(pd.read_csv(REPORTS / "results_table.csv"), hide_index=True)

elif page == "What-if":
    with st.container(key="card_controls"):
        a, b = st.columns(2)
        penalty = a.slider("Shortage penalty (x lost margin)", 0.25, 4.0, 1.0, 0.25)
        life = b.slider("Safe holding time (hours)", 1, 6, 4)
    flip = decide.recommend(decide.forecast(df, bundle, date, day_type, not event, closed), costs, penalty)
    new = decide.recommend(fc, costs, penalty)
    ui.kpis([("Plates to prepare", f"{new.prepare.sum()}", f"{new.prepare.sum() - rec.prepare.sum():+} vs current", ui.PURPLE),
             ("Expected waste", f"₹{new.waste_cost.sum():,.0f}", "this service", ui.ORANGE),
             ("Expected lost sales", f"₹{new.lost_sales_cost.sum():,.0f}", "this service", ui.BLUE),
             ("If event setting flips", f"{flip.prepare.sum()}", "plates", ui.GREEN)])
    if life < 4:
        st.warning(f"With a {life} h limit, cook in {2 if life >= 2 else 3} smaller batches. The tool does not judge food safety; follow canteen rules.")
    a, b = st.columns([3, 2])
    with a, st.container(key="card_compare"):
        st.subheader("Quantity by scenario")
        x = [names(i) for i in new.index]
        fig = go.Figure([go.Bar(name="Current", x=x, y=rec.prepare, marker_color="#C4B5FD"),
                         go.Bar(name="New penalty", x=x, y=new.prepare, marker_color=ui.PURPLE),
                         go.Bar(name="Event flipped", x=x, y=flip.prepare, marker_color=ui.PINK)])
        ui.chart(fig)
    with b, st.container(key="card_cost"):
        st.subheader("Cost of each policy"); policy_chart(decide.policies(fc, new, costs, penalty))

elif page == "Data Check":
    log = pd.read_csv(REPORTS / "cleaning_log.csv")
    ui.kpis([("Records", f"{len(df)}", "cleaned rows", ui.PURPLE), ("Issues corrected", f"{len(log)}", "see log below", ui.ORANGE),
             ("Sold-out rows", f"{int(df.stockout_flag.sum())}", "demand is censored", ui.BLUE),
             ("Closure rows", f"{int(df.closure_flag.sum())}", "left out of lags", ui.GREEN)])
    with st.container(key="card_upload"):
        st.subheader("Check your own file")
        st.download_button("Download sample format", df.head(12).to_csv(index=False), "sample.csv", icon=":material/download:")
        f = st.file_uploader("CSV file", type="csv")
        if f:
            try:
                cleaned, found = validate.clean(pd.read_csv(f))
                unknown = set(cleaned.item_id) - set(ITEMS)
                if unknown: raise ValueError(f"Unknown item_id: {', '.join(map(str, unknown))}")
                st.success(f"{len(cleaned)} rows checked, {len(found)} issues corrected."); st.dataframe(found, hide_index=True)
                st.download_button("Download cleaned CSV", cleaned.to_csv(index=False), "cleaned.csv")
            except Exception as e:
                st.error(f"Could not read this file: {e}")
    a, b = st.columns(2)
    with a:
        st.subheader("Cleaning log"); st.dataframe(log, hide_index=True)
    with b:
        st.subheader("Sold-out days"); st.dataframe(df[df.stockout_flag == 1][["service_date", "item_id", "units_sold"]], hide_index=True)

else:
    with st.form("costs", border=False):
        edited = costs.astype({"unit_cost": float, "price": float, "penalty_multiplier": float})
        cols = st.columns(3)
        for n, i in enumerate(ITEMS):
            c = costs.loc[i]
            with cols[n % 3], st.container(key=f"card_cost_{i}"):
                ui.html(f'<div style="display:flex;gap:12px;align-items:center;margin-bottom:8px">{ui.art(i)}<b>{names(i)}</b></div>')
                x, y = st.columns(2)
                edited.loc[i, "unit_cost"] = x.number_input("Cost ₹", 0.0, value=float(c.unit_cost), step=1.0, key=f"u_{i}")
                edited.loc[i, "price"] = y.number_input("Price ₹", 0.0, value=float(c.price), step=1.0, key=f"p_{i}")
                edited.loc[i, "penalty_multiplier"] = x.number_input("Penalty x", 0.0, value=float(c.penalty_multiplier), step=0.25, key=f"m_{i}")
                edited.loc[i, "shelf_life_hours"] = y.number_input("Hold (h)", 1, value=int(c.shelf_life_hours), key=f"h_{i}")
        if st.form_submit_button("Save assumptions", type="primary", icon=":material/save:"):
            edited.reset_index().to_csv(COSTS, index=False); st.rerun()
    with st.container(key="card_model"):
        st.subheader("Model")
        st.write(f"In use: **{bundle['name'].replace('_', ' ').title()}**, version {bundle['version']}")
        if st.button("Retrain model", icon=":material/refresh:"):
            with st.spinner("Training"):
                train.train(df); report.figures(df); report.simulate(df, joblib.load(MODELS / "latest.joblib"))
            st.cache_resource.clear(); st.rerun()
