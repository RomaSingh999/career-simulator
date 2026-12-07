"""
Career Choice Simulator
-----------------------
Compares two paths over a time horizon and shows how much you would have saved:
  1. Python Developer (IT) job  - steady salary, yearly raise
  2. Sales / Business Development job - lower base + incentive that depends on target achievement

Change any slider and every number and chart updates live.
Run with:  streamlit run app.py
"""

import plotly.graph_objects as go
import streamlit as st

# ---------- Page setup ----------
st.set_page_config(page_title="Career Choice Simulator", page_icon="🧭", layout="wide")

IT_COLOR = "#4F46E5"      # indigo
SALES_COLOR = "#F59E0B"   # amber
GOOD = "#10B981"          # green
BAD = "#EF4444"           # red
INK = "#1F2937"
MUTED = "#6B7280"

st.markdown(
    f"""
    <style>
    .block-container {{ padding-top: 2rem; max-width: 1250px; }}
    .hero {{
        background: linear-gradient(120deg, {IT_COLOR} 0%, #7C3AED 55%, {SALES_COLOR} 130%);
        color: white; padding: 26px 30px; border-radius: 18px; margin-bottom: 18px;
    }}
    .hero h1 {{ margin: 0; font-size: 2rem; color: white; }}
    .hero p {{ margin: 6px 0 0 0; opacity: .92; font-size: 1.02rem; }}
    .card {{
        background: white; border-radius: 16px; padding: 18px 20px;
        box-shadow: 0 2px 14px rgba(31,41,55,.08); border-top: 5px solid #ddd;
        height: 100%;
    }}
    .card .label {{ color: {MUTED}; font-size: .85rem; text-transform: uppercase; letter-spacing: .05em; }}
    .card .value {{ color: {INK}; font-size: 1.8rem; font-weight: 700; margin-top: 4px; }}
    .card .sub {{ color: {MUTED}; font-size: .85rem; margin-top: 2px; }}
    .verdict {{
        border-radius: 14px; padding: 16px 20px; margin: 6px 0 18px 0;
        font-size: 1.1rem; font-weight: 600; color: {INK};
    }}
    section[data-testid="stSidebar"] {{ background: #F5F3FF; }}
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------- Helpers ----------
def inr(x: float) -> str:
    """Format a number in Indian rupee style, e.g. -1,25,000."""
    sign = "-" if x < 0 else ""
    s = str(int(round(abs(x))))
    if len(s) > 3:
        head, tail = s[:-3], s[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:])
            head = head[:-2]
        if head:
            parts.insert(0, head)
        s = ",".join(parts) + "," + tail
    return f"{sign}₹{s}"


def monthly_pay(base: float, delay: int, raise_pct: float, month: int) -> float:
    """Pay in a given month. Zero until the job starts, then a raise every 12 months."""
    if month <= delay:
        return 0.0
    years_in_job = (month - delay - 1) // 12
    return base * (1 + raise_pct / 100) ** years_in_job


def sales_base_pay(base: float, incentive: float, ach: float, threshold_on: bool) -> float:
    """Sales monthly pay = fixed base + incentive earned at this target achievement."""
    earned = 0.0 if (threshold_on and ach < 70) else incentive * ach / 100
    return base + earned


def simulate(pay: float, delay: int, raise_pct: float, expenses: float,
             start_savings: float, horizon: int) -> list:
    """Cumulative savings at the end of each month (month 0 = starting savings)."""
    savings = [start_savings]
    for m in range(1, horizon + 1):
        savings.append(savings[-1] + monthly_pay(pay, delay, raise_pct, m) - expenses)
    return savings


# ---------- Sidebar: inputs ----------
st.sidebar.title("🎛️ Your inputs")
st.sidebar.caption("All amounts are per month, in ₹. Replace the defaults with your own numbers.")

st.sidebar.subheader("Key levers")
ach = st.sidebar.slider("Sales target achievement (%)", 0, 150, 80, 5,
                        help="How much of your monthly sales target you hit on average.")
delay_it = st.sidebar.slider("Months to land the IT job", 0, 12, 3,
                             help="Months with zero income while you search.")
expenses = st.sidebar.slider("Monthly expenses (₹)", 5_000, 80_000, 20_000, 1_000)

st.sidebar.subheader("Time & options")
horizon = st.sidebar.select_slider("Time horizon (months)", options=[6, 12, 18, 24, 36], value=24)
threshold_on = st.sidebar.toggle("Incentive only starts above 70% target", value=True,
                                 help="Many sales jobs pay no incentive below a minimum target.")

with st.sidebar.expander("More details (salary, raise, savings)"):
    it_pay = st.number_input("IT in-hand salary (₹)", 10_000, 300_000, 35_000, 1_000)
    sales_base = st.number_input("Sales fixed base (₹)", 5_000, 200_000, 22_000, 1_000)
    sales_incentive = st.number_input("Sales incentive at 100% target (₹)", 0, 200_000, 15_000, 1_000)
    delay_sales = st.slider("Months to land the Sales job", 0, 12, 1)
    raise_it = st.slider("IT yearly raise (%)", 0, 30, 10)
    raise_sales = st.slider("Sales yearly raise (%)", 0, 30, 8)
    start_savings = st.number_input("Starting savings (₹)", 0, 2_000_000, 50_000, 5_000)

# ---------- Calculations ----------
sales_pay = sales_base_pay(sales_base, sales_incentive, ach, threshold_on)
it_curve = simulate(it_pay, delay_it, raise_it, expenses, start_savings, horizon)
sales_curve = simulate(sales_pay, delay_sales, raise_sales, expenses, start_savings, horizon)
it_final, sales_final = it_curve[-1], sales_curve[-1]
diff = it_final - sales_final

# ---------- Header ----------
st.markdown(
    """
    <div class="hero">
      <h1>🧭 Career Choice Simulator</h1>
      <p>Python Developer vs Sales / Business Development. Move a slider and see how much you would
      have saved. Numbers and charts update instantly.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# Verdict banner
if abs(diff) < 1:
    verdict, bg = "It is a tie. Both paths end with the same savings.", "#E5E7EB"
elif diff > 0:
    verdict, bg = f"🏆 IT job wins by {inr(diff)} over {horizon} months.", "#E0E7FF"
else:
    verdict, bg = f"🏆 Sales job wins by {inr(-diff)} over {horizon} months.", "#FEF3C7"
st.markdown(f'<div class="verdict" style="background:{bg}">{verdict}</div>', unsafe_allow_html=True)

# Metric cards
c1, c2, c3 = st.columns(3)


def card(col, label, value, sub, color):
    col.markdown(
        f'<div class="card" style="border-top-color:{color}"><div class="label">{label}</div>'
        f'<div class="value">{value}</div><div class="sub">{sub}</div></div>',
        unsafe_allow_html=True,
    )


card(c1, f"IT savings after {horizon} months", inr(it_final),
     f"Earns {inr(it_pay)}/month once hired (after {delay_it} month search)", IT_COLOR)
card(c2, f"Sales savings after {horizon} months", inr(sales_final),
     f"Earns {inr(sales_pay)}/month at {ach}% target", SALES_COLOR)
card(c3, "Gap (IT minus Sales)", inr(diff),
     "Positive means IT is ahead", GOOD if diff >= 0 else BAD)

st.write("")

# ---------- Charts ----------
months = list(range(0, horizon + 1))
left, right = st.columns([3, 2])

with left:
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=months, y=it_curve, name="Python Developer", mode="lines",
                             line=dict(color=IT_COLOR, width=4), fill="tozeroy",
                             fillcolor="rgba(79,70,229,0.08)"))
    fig.add_trace(go.Scatter(x=months, y=sales_curve, name="Sales / BD", mode="lines",
                             line=dict(color=SALES_COLOR, width=4), fill="tozeroy",
                             fillcolor="rgba(245,158,11,0.08)"))
    fig.add_hline(y=0, line_dash="dot", line_color=MUTED)
    fig.update_layout(title="Savings over time", xaxis_title="Month", yaxis_title="Savings (₹)",
                      template="plotly_white", height=420, legend=dict(orientation="h", y=1.12),
                      margin=dict(l=10, r=10, t=60, b=10))
    st.plotly_chart(fig, width="stretch")

with right:
    bar = go.Figure(go.Bar(
        x=["Python Developer", "Sales / BD"], y=[it_final, sales_final],
        marker_color=[IT_COLOR, SALES_COLOR],
        text=[inr(it_final), inr(sales_final)], textposition="outside"))
    bar.update_layout(title=f"Final savings (month {horizon})", yaxis_title="₹",
                      template="plotly_white", height=420, margin=dict(l=10, r=10, t=60, b=10))
    st.plotly_chart(bar, width="stretch")

# ---------- Sensitivity: sales result at every achievement level ----------
ach_range = list(range(0, 151, 5))
sales_by_ach = [
    simulate(sales_base_pay(sales_base, sales_incentive, a, threshold_on),
             delay_sales, raise_sales, expenses, start_savings, horizon)[-1]
    for a in ach_range
]
break_even_ach = next((a for a, v in zip(ach_range, sales_by_ach) if v >= it_final), None)

st.subheader("🔍 What would it take for Sales to match IT?")
sens = go.Figure()
sens.add_trace(go.Scatter(x=ach_range, y=sales_by_ach, name="Sales final savings",
                          line=dict(color=SALES_COLOR, width=4)))
sens.add_hline(y=it_final, line_dash="dash", line_color=IT_COLOR,
               annotation_text="IT final savings", annotation_position="top left")
sens.add_vline(x=ach, line_dash="dot", line_color=MUTED, annotation_text="you are here")
sens.update_layout(xaxis_title="Sales target achievement (%)", yaxis_title="Final savings (₹)",
                   template="plotly_white", height=360, margin=dict(l=10, r=10, t=30, b=10))
st.plotly_chart(sens, width="stretch")

if break_even_ach is None:
    st.info("Even at 150% target achievement, Sales does not catch up with IT in this setup.")
elif break_even_ach == 0:
    st.success("Sales beats IT even with zero incentive in this setup.")
else:
    st.info(f"Sales needs about **{break_even_ach}% target achievement** to match the IT path.")

# Break-even for IT search time
it_by_delay = [simulate(it_pay, d, raise_it, expenses, start_savings, horizon)[-1] for d in range(0, 13)]
max_ok_delay = max((d for d, v in enumerate(it_by_delay) if v >= sales_final), default=None)
if max_ok_delay is None:
    st.warning("Even landing the IT job immediately would not beat Sales at the current settings.")
else:
    st.info(f"The IT path stays ahead as long as you land the job within **{max_ok_delay} months**.")

# ---------- Table ----------
with st.expander("📋 Month-by-month table"):
    rows = [
        {"Month": m,
         "IT income": inr(monthly_pay(it_pay, delay_it, raise_it, m)) if m else "-",
         "Sales income": inr(monthly_pay(sales_pay, delay_sales, raise_sales, m)) if m else "-",
         "IT savings": inr(it_curve[m]),
         "Sales savings": inr(sales_curve[m])}
        for m in months
    ]
    # Plain HTML table (no pandas needed, so it also works on locked-down computers)
    headers = list(rows[0].keys())
    th = "".join(f"<th style='text-align:right;padding:6px 10px'>{h}</th>" for h in headers)
    body = "".join(
        "<tr>" + "".join(f"<td style='text-align:right;padding:6px 10px'>{r[h]}</td>" for h in headers) + "</tr>"
        for r in rows
    )
    st.markdown(
        f"<div style='max-height:420px;overflow:auto'>"
        f"<table style='width:100%;border-collapse:collapse'>"
        f"<thead style='background:#EEF2FF;position:sticky;top:0'><tr>{th}</tr></thead>"
        f"<tbody>{body}</tbody></table></div>",
        unsafe_allow_html=True,
    )

st.caption("Simple model: income minus expenses each month, no tax changes, loans or interest. "
           "Defaut numbers are placeholders. Replace them with your own.")