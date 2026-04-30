import streamlit as st
import yfinance as yf
import pandas as pd

st.set_page_config(page_title="Advanced DCF App", layout="wide")

st.title("📊 Advanced DCF Valuation Tool")

# -----------------------------
# STOCK INPUT
# -----------------------------
st.sidebar.header("📌 Company Selection")

ticker = st.sidebar.text_input("Enter Stock Ticker", value="AAPL")

stock = yf.Ticker(ticker)

try:
    info = stock.info
    revenue = info.get("totalRevenue", 1_000_000_000) / 1e6
    shares = info.get("sharesOutstanding", 100_000_000) / 1e6
except:
    revenue = 1000
    shares = 100

st.write(f"### Selected Company: {ticker}")

# -----------------------------
# ASSUMPTIONS (GROUPED)
# -----------------------------
st.sidebar.header("📈 Growth Assumptions")
growth_rate = st.sidebar.number_input("Revenue Growth Rate (%)", value=5.0) / 100
ebit_margin = st.sidebar.number_input("EBIT Margin (%)", value=20.0) / 100

st.sidebar.header("📉 Discounting Assumptions")
discount_rate = st.sidebar.number_input("WACC (%)", value=10.0) / 100
terminal_growth = st.sidebar.number_input("Terminal Growth (%)", value=2.5) / 100

st.sidebar.header("⚙️ Other Assumptions")
tax_rate = st.sidebar.number_input("Tax Rate (%)", value=21.0) / 100
capex_pct = st.sidebar.number_input("CapEx (% Revenue)", value=5.0) / 100
wc_pct = st.sidebar.number_input("Working Capital (% Revenue)", value=2.0) / 100
years = st.sidebar.slider("Projection Years", 3, 10, 5)
net_debt = st.sidebar.number_input("Net Debt ($M)", value=500.0)

# -----------------------------
# EDUCATION SECTION
# -----------------------------
st.header("🧠 Understanding Your Assumptions")

st.subheader("Revenue Growth")
st.write(f"""
- You chose: **{growth_rate:.1%}**
- Typical range:
  - Mature companies: 2–5%
  - Growth companies: 6–15%
- Compare to past revenue trends for accuracy
""")

st.subheader("EBIT Margin")
st.write(f"""
- You chose: **{ebit_margin:.1%}**
- Measures operating profitability
- Compare to historical margins for this company/industry
""")

st.subheader("WACC (Discount Rate)")
st.write(f"""
- You chose: **{discount_rate:.1%}**
- Typical:
  - Stable firms: 6–9%
  - Riskier firms: 10–14%
- Higher = more risk → lower valuation
""")

st.subheader("Terminal Growth")
st.write(f"""
- You chose: **{terminal_growth:.1%}**
- Should generally be close to GDP growth (~2–3%)
""")

# -----------------------------
# DCF CALCULATION
# -----------------------------
revenues = []
fcfs = []

rev = revenue

for i in range(years):
    rev *= (1 + growth_rate)
    ebit = rev * ebit_margin
    nopat = ebit * (1 - tax_rate)
    capex = rev * capex_pct
    wc = rev * wc_pct
    
    fcf = nopat - capex - wc
    
    revenues.append(rev)
    fcfs.append(fcf)

terminal_value = fcfs[-1] * (1 + terminal_growth) / (discount_rate - terminal_growth)

discounted_fcfs = [
    fcf / ((1 + discount_rate) ** (i + 1)) for i, fcf in enumerate(fcfs)
]

discounted_terminal = terminal_value / ((1 + discount_rate) ** years)

enterprise_value = sum(discounted_fcfs) + discounted_terminal
equity_value = enterprise_value - net_debt
value_per_share = equity_value / shares

# -----------------------------
# RESULTS
# -----------------------------
st.header("📈 Valuation Results")

col1, col2, col3 = st.columns(3)

col1.metric("Enterprise Value ($M)", f"{enterprise_value:,.2f}")
col2.metric("Equity Value ($M)", f"{equity_value:,.2f}")
col3.metric("Value per Share ($)", f"{value_per_share:,.2f}")

# -----------------------------
# INVESTMENT DECISION
# -----------------------------
st.header("📊 Investment Insight")

market_price = st.number_input("Current Market Price ($)", value=50.0)

if value_per_share > market_price:
    st.success("✅ Stock appears UNDERVALUED")
elif value_per_share < market_price:
    st.error("⚠️ Stock appears OVERVALUED")
else:
    st.info("Stock appears fairly valued")

# -----------------------------
# WACC INTERPRETATION
# -----------------------------
st.header("🧠 Risk Interpretation")

if discount_rate < 0.07:
    st.success("🟢 Low risk company")
elif discount_rate < 0.10:
    st.info("🟡 Moderate risk")
elif discount_rate < 0.13:
    st.warning("🟠 Elevated risk")
else:
    st.error("🔴 High risk")

# -----------------------------
# TERMINAL VALUE
# -----------------------------
tv_pct = discounted_terminal / enterprise_value

st.header("📉 Terminal Value Impact")

st.write(f"Terminal Value = **{tv_pct:.1%}** of total value")

if tv_pct > 0.75:
    st.warning("⚠️ Heavily reliant on long-term assumptions")
else:
    st.success("✅ More grounded in near-term cash flows")

# -----------------------------
# TABLE + CHART
# -----------------------------
df = pd.DataFrame({
    "Year": range(1, years+1),
    "Revenue": revenues,
    "FCF": fcfs
})

st.dataframe(df)

st.line_chart(df.set_index("Year"))
