import streamlit as st
import requests

# Page Configuration for Smartphone Display
st.set_page_config(
    page_title="ArbScanner Mobile",
    page_icon="🛍️",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# Custom Mobile CSS
st.markdown("""
    <style>
    .stMetric { background-color: #f8f9fa; padding: 12px; border-radius: 8px; }
    .stButton>button { width: 100%; height: 3em; font-weight: bold; }
    </style>
""", unsafe_allow_html=True)

st.title("🛍️ Retail Arb Mobile")
st.caption("Target, Walmart & Home Depot Keyword Scanner + eBay Calc")

tab1, tab2 = st.tabs(["🔎 Keyword Scanner", "🧮 Margin Calculator"])

# ==========================================
# TAB 1: KEYWORD SEARCH ENGINE
# ==========================================
with tab1:
    st.subheader("Search Deals by Keyword")
    keyword = st.text_input("Product Keyword / Category", value="DeWalt 20V Clearance")
    
    selected_stores = st.multiselect(
        "Target Stores",
        ["Walmart", "Target", "Home Depot"],
        default=["Walmart", "Target", "Home Depot"]
    )
    
    api_key = st.text_input("SerpApi Key (Optional - for live Google Shopping data)", type="password")

    if st.button("🔍 Scan Stores"):
        st.info(f"Searching for **'{keyword}'** across {', '.join(selected_stores)}...")
        
        # If API key is provided, perform live search via SerpApi Google Shopping Engine
        if api_key:
            try:
                params = {
                    "engine": "google_shopping",
                    "q": keyword,
                    "api_key": api_key,
                    "gl": "us",
                    "hl": "en"
                }
                res = requests.get("https://serpapi.com/search", params=params, timeout=15)
                data = res.json()
                results = data.get("shopping_results", [])
                
                filtered_results = []
                for item in results:
                    source = item.get("source", "")
                    if any(store.lower() in source.lower() for store in selected_stores):
                        filtered_results.append({
                            "title": item.get("title"),
                            "price": item.get("extracted_price", 0.0),
                            "source": source,
                            "link": item.get("link")
                        })
                
                if filtered_results:
                    for deal in filtered_results[:8]:
                        st.write(f"**{deal['title']}**")
                        st.write(f"📍 Store: **{deal['source']}** | 💰 Retail Price: **${deal['price']:.2f}**")
                        st.markdown(f"[View Listing]({deal['link']})")
                        st.divider()
                else:
                    st.warning("No matching store listings found for this keyword.")
            except Exception as e:
                st.error(f"Search API Error: {e}")
        
        else:
            # Fallback / Preview Mode when no API key is entered
            st.warning("💡 **Demo Mode Active:** Add a free SerpApi key above for live web results. Displaying sample search structure:")
            mock_deals = [
                {"title": f"{keyword} - Standard Kit", "store": "Home Depot", "price": 24.97, "ebay_est": 65.00},
                {"title": f"{keyword} - 2 Pack Special", "store": "Walmart", "price": 19.99, "ebay_est": 52.00},
                {"title": f"{keyword} - Target Clearance", "store": "Target", "price": 14.50, "ebay_est": 45.00},
            ]
            for deal in mock_deals:
                st.write(f"**{deal['title']}**")
                st.write(f"📍 Store: **{deal['store']}** | 💰 Price: **${deal['price']:.2f}** | 📈 Target eBay: **${deal['ebay_est']:.2f}**")
                st.divider()

# ==========================================
# TAB 2: MARGIN & FEE CALCULATOR
# ==========================================
with tab2:
    st.subheader("In-Store Flip Evaluator")
    
    # Store Sourcing & Selling Inputs
    shelf_price = st.number_input("Store Shelf Price ($)", min_value=0.0, value=20.00, step=1.00)
    ebay_price = st.number_input("Target eBay Sale Price ($)", min_value=0.0, value=65.00, step=1.00)
    est_shipping = st.number_input("Estimated Outbound Shipping ($)", min_value=0.0, value=8.50, step=0.50)

    # Tax & Fees (Fixed at 6.625% local tax)
    tax_rate = 6.625
    ebay_fvf_pct = 13.6
    per_order_fee = 0.40 if ebay_price > 10.0 else 0.30

    # Math
    tax_amount = shelf_price * (tax_rate / 100.0)
    total_store_cost = shelf_price + tax_amount
    
    ebay_fees = (ebay_price * (ebay_fvf_pct / 100.0)) + per_order_fee
    net_profit = ebay_price - total_store_cost - ebay_fees - est_shipping
    roi = (net_profit / total_store_cost * 100) if total_store_cost > 0 else 0.0

    st.divider()

    # Results
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Net Cash Profit", f"${net_profit:.2f}", delta=f"{roi:.1f}% ROI")
    with col2:
        st.metric("Total Register Cost", f"${total_store_cost:.2f}")

    if net_profit >= 10.0 and roi >= 40.0:
        st.success("🟢 **BUY:** High margin item.")
    elif net_profit > 0 and roi >= 20.0:
        st.warning("🟡 **MODERATE:** Watch shipping costs.")
    else:
        st.error("🔴 **PASS:** Unprofitable flip.")

    with st.expander("📊 Complete Breakdown"):
        st.write(f"• **Store Shelf Price:** ${shelf_price:.2f}")
        st.write(f"• **Local Tax (6.625%):** ${tax_amount:.2f}")
        st.write(f"• **eBay Selling Fees (13.6% + $0.40):** ${ebay_fees:.2f}")
        st.write(f"• **Seller Shipping Cost:** ${est_shipping:.2f}")