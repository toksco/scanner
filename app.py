import streamlit as st

# Set page config for smartphone screens
st.set_page_config(
    page_title="In-Store Flip Calc",
    page_icon="🛍️",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# Custom CSS to make mobile buttons and metrics larger
st.markdown("""
    <style>
    .stMetric { background-color: #f8f9fa; padding: 12px; border-radius: 8px; }
    div[data-testid="stForm"] { border: none; }
    </style>
""", unsafe_allow_html=True)

st.title("🛍️ Retail Arb Calculator")
st.caption("In-store flip & profit evaluator for eBay")

# --- Inputs Section ---
shelf_price = st.number_input("Store Shelf Price ($)", min_value=0.0, value=15.00, step=1.00)
ebay_price = st.number_input("Target eBay Sale Price ($)", min_value=0.0, value=50.00, step=1.00)
est_shipping = st.number_input("Your Shipping Cost ($)", min_value=0.0, value=7.50, step=0.50)

# Optional Settings Expander (Defaulted to your tax rate)
with st.expander("⚙️ Settings & Tax Adjustments"):
    sales_tax_pct = st.number_input("Local Sales Tax (%)", min_value=0.0, value=6.625, step=0.1, format="%.3f")
    fvf_rate_pct = st.slider("eBay Final Value Fee (%)", min_value=0.0, max_value=20.0, value=13.6, step=0.1)

# --- Calculation Engine ---
# 1. Total out-of-pocket cost at the store register
tax_amount = shelf_price * (sales_tax_pct / 100.0)
total_sourcing_cost = shelf_price + tax_amount

# 2. eBay Fee Math (13.6% standard category FVF + $0.40 order fee)
ebay_fvf = ebay_price * (fvf_rate_pct / 100.0)
per_order_fee = 0.30 if ebay_price <= 10.0 else 0.40
total_ebay_fees = ebay_fvf + per_order_fee

# 3. Net Profit and ROI Math
net_profit = ebay_price - total_sourcing_cost - total_ebay_fees - est_shipping
roi = (net_profit / total_sourcing_cost * 100) if total_sourcing_cost > 0 else 0.0
margin = (net_profit / ebay_price * 100) if ebay_price > 0 else 0.0

st.divider()

# --- Results Summary ---
col1, col2 = st.columns(2)
with col1:
    st.metric("Net Cash Profit", f"${net_profit:.2f}", delta=f"{roi:.1f}% ROI")
with col2:
    st.metric("Register Total (+Tax)", f"${total_sourcing_cost:.2f}")

# Deal Threshold Indicator
if net_profit >= 10.0 and roi >= 40.0:
    st.success("🟢 **GREAT BUY:** Strong profit margin and high ROI!")
elif net_profit > 0 and roi >= 20.0:
    st.warning("🟡 **MODERATE BUY:** Profitable, but watch out for shipping overages.")
else:
    st.error("🔴 **PASS / DO NOT BUY:** Margin too thin or negative return.")

# --- Detailed Fee Breakdown ---
with st.expander("📊 Complete Cost Breakdown"):
    st.write(f"• **Shelf Price:** ${shelf_price:.2f}")
    st.write(f"• **Sales Tax ({sales_tax_pct}%):** ${tax_amount:.2f}")
    st.write(f"• **eBay Final Value Fee:** ${ebay_fvf:.2f}")
    st.write(f"• **eBay Per-Order Fee:** ${per_order_fee:.2f}")
    st.write(f"• **Outbound Postage (Free Shipping):** ${est_shipping:.2f}")
    st.write(f"• **Net Profit Margin:** {margin:.1f}%")