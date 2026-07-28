import streamlit as st
import requests
import urllib.parse

# Set page configuration for mobile browsers
st.set_page_config(
    page_title="ArbScanner Mobile",
    page_icon="🛍️",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# Custom Mobile Styling
st.markdown("""
    <style>
    .stMetric { background-color: #f8f9fa; padding: 12px; border-radius: 8px; }
    .stButton>button { width: 100%; height: 3em; font-weight: bold; }
    </style>
""", unsafe_allow_html=True)

st.title("🛍️ Retail Arb Mobile")
st.caption("Auto eBay Sold Price Lookup + Store Deal Scanner")

# --- HELPER FUNCTIONS ---

def extract_price_val(price_data):
    """Safely extracts numeric float prices from SerpApi data formats."""
    if isinstance(price_data, (int, float)):
        return float(price_data)
    if isinstance(price_data, dict):
        if "extracted" in price_data and price_data["extracted"] is not None:
            return float(price_data["extracted"])
        if "value" in price_data and price_data["value"] is not None:
            return float(price_data["value"])
        if "raw" in price_data and price_data["raw"]:
            price_str = str(price_data["raw"]).replace("$", "").replace(",", "").strip()
            try:
                return float(price_str)
            except ValueError:
                return 0.0
    if isinstance(price_data, str):
        price_str = price_data.replace("$", "").replace(",", "").strip()
        try:
            return float(price_str)
        except ValueError:
            return 0.0
    return 0.0

def fetch_ebay_sold_stats(keyword, api_key):
    """Fetches completed/sold listings from eBay via SerpApi and returns statistics."""
    if not api_key:
        return None
    try:
        params = {
            "engine": "ebay",
            "_nkw": keyword,
            "show_only": "Sold",
            "api_key": api_key
        }
        res = requests.get("https://serpapi.com/search", params=params, timeout=12)
        if res.status_code == 200:
            data = res.json()
            organic = data.get("organic_results", [])
            prices = []
            sample_items = []
            
            for item in organic:
                p = extract_price_val(item.get("price"))
                if p > 0:
                    prices.append(p)
                    sample_items.append({
                        "title": item.get("title"),
                        "price": p,
                        "link": item.get("link"),
                        "sold_date": item.get("sold_date", "Recently Sold")
                    })
            
            if prices:
                return {
                    "avg_price": sum(prices) / len(prices),
                    "min_price": min(prices),
                    "max_price": max(prices),
                    "count": len(prices),
                    "samples": sample_items[:5]
                }
    except Exception as e:
        st.error(f"eBay Auto-Fetch Error: {e}")
    return None

def get_direct_ebay_sold_url(keyword):
    """Generates direct eBay web search URL filtered specifically for Sold & Completed items."""
    encoded_kw = urllib.parse.quote_plus(keyword)
    return f"https://www.ebay.com/sch/i.html?_nkw={encoded_kw}&LH_Sold=1&LH_Complete=1"


tab1, tab2 = st.tabs(["🧮 Auto eBay Margin Calc", "🔎 Store Keyword Scanner"])

# ==========================================
# TAB 1: AUTO EBAY MARGIN CALCULATOR
# ==========================================
with tab1:
    st.subheader("In-Store Flip Evaluator")
    
    api_key = st.text_input("🔑 SerpApi Key (for auto eBay sold prices)", type="password", help="Enter key for automatic sold price lookup")
    
    item_keyword = st.text_input("Product Name / Model / Barcode", value="DeWalt 20V Drill DCD771")
    shelf_price = st.number_input("Store Shelf Price ($)", min_value=0.0, value=20.00, step=1.00)
    est_shipping = st.number_input("Estimated Outbound Shipping ($)", min_value=0.0, value=8.50, step=0.50)

    # Automated eBay Price Lookup Action
    if st.button("⚡ Auto-Fetch eBay Sold Price"):
        if api_key:
            with st.spinner(f"Fetching recent eBay sold listings for '{item_keyword}'..."):
                ebay_stats = fetch_ebay_sold_stats(item_keyword, api_key)
                if ebay_stats:
                    st.session_state["fetched_ebay_price"] = ebay_stats["avg_price"]
                    st.session_state["ebay_stats"] = ebay_stats
                    st.success(f"Found {ebay_stats['count']} recent sold listings! Average: **${ebay_stats['avg_price']:.2f}**")
                else:
                    st.warning("No sold listings found or invalid key. You can enter the eBay price manually below.")
        else:
            st.info("💡 Add your SerpApi key above to automatically fetch live eBay sold averages.")

    # Target eBay Sale Price (Defaults to auto-fetched average if available)
    default_ebay_val = st.session_state.get("fetched_ebay_price", 65.00)
    ebay_price = st.number_input("Target eBay Sale Price ($)", min_value=0.0, value=float(default_ebay_val), step=1.00)

    # Direct Web Link Fallback Button
    direct_ebay_url = get_direct_ebay_sold_url(item_keyword)
    st.link_button("🔗 View Live Sold Listings on eBay App/Web", direct_ebay_url)

    # --- Fee & Profit Math ---
    tax_rate = 6.625
    ebay_fvf_pct = 13.6
    per_order_fee = 0.40 if ebay_price > 10.0 else 0.30

    tax_amount = shelf_price * (tax_rate / 100.0)
    total_store_cost = shelf_price + tax_amount
    
    ebay_fees = (ebay_price * (ebay_fvf_pct / 100.0)) + per_order_fee
    net_profit = ebay_price - total_store_cost - ebay_fees - est_shipping
    roi = (net_profit / total_store_cost * 100) if total_store_cost > 0 else 0.0
    margin = (net_profit / ebay_price * 100) if ebay_price > 0 else 0.0

    st.divider()

    # Results Display
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Net Cash Profit", f"${net_profit:.2f}", delta=f"{roi:.1f}% ROI")
    with col2:
        st.metric("Total Register Cost", f"${total_store_cost:.2f}")

    if net_profit >= 10.0 and roi >= 40.0:
        st.success("🟢 **GREAT BUY:** Strong profit margin and high ROI!")
    elif net_profit > 0 and roi >= 20.0:
        st.warning("🟡 **MODERATE BUY:** Profitable, but watch out for shipping costs.")
    else:
        st.error("🔴 **PASS / DO NOT BUY:** Margin too thin or negative return.")

    # Display recent sold samples if fetched
    saved_stats = st.session_state.get("ebay_stats")
    if saved_stats:
        with st.expander("📈 Recent eBay Completed Sales Samples"):
            st.write(f"• **Average Price:** ${saved_stats['avg_price']:.2f}")
            st.write(f"• **Range:** ${saved_stats['min_price']:.2f} – ${saved_stats['max_price']:.2f}")
            st.write(f"• **Sample Count:** {saved_stats['count']} listings")
            st.divider()
            for s in saved_stats["samples"]:
                st.write(f"• **${s['price']:.2f}** - {s['title']} ({s['sold_date']})")

    with st.expander("📊 Complete Fee Breakdown"):
        st.write(f"• **Store Shelf Price:** ${shelf_price:.2f}")
        st.write(f"• **Local Tax (6.625%):** ${tax_amount:.2f}")
        st.write(f"• **eBay Selling Fees (13.6% + $0.40):** ${ebay_fees:.2f}")
        st.write(f"• **Outbound Shipping Cost:** ${est_shipping:.2f}")
        st.write(f"• **Profit Margin:** {margin:.1f}%")

# ==========================================
# TAB 2: KEYWORD STORE SCANNER
# ==========================================
with tab2:
    st.subheader("Search Deals Across Retailers")
    keyword = st.text_input("Store Product Keyword / Category", value="DeWalt 20V Clearance")
    
    selected_stores = st.multiselect(
        "Target Stores",
        ["Walmart", "Target", "Home Depot"],
        default=["Walmart", "Target", "Home Depot"]
    )

    if st.button("🔍 Scan Store Listings"):
        st.info(f"Searching for **'{keyword}'**...")
        
        # --- LIVE API MODE ---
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
                        direct_url = item.get("product_link") or item.get("link")
                        filtered_results.append({
                            "title": item.get("title"),
                            "price": item.get("extracted_price", 0.0),
                            "source": source,
                            "link": direct_url
                        })
                
                if filtered_results:
                    for deal in filtered_results[:8]:
                        st.write(f"**{deal['title']}**")
                        st.write(f"📍 Store: **{deal['source']}** | 💰 Retail Price: **${deal['price']:.2f}**")
                        
                        ebay_sold_url = get_direct_ebay_sold_url(deal['title'])
                        
                        c1, c2 = st.columns(2)
                        with c1:
                            if deal['link']:
                                st.link_button("🔗 Store Listing", deal['link'])
                        with c2:
                            st.link_button("📈 eBay Sold Prices", ebay_sold_url)
                        st.divider()
                else:
                    st.warning("No matching store listings found for this keyword.")
            except Exception as e:
                st.error(f"Search API Error: {e}")
        
        # --- DEMO / FALLBACK MODE ---
        else:
            st.warning("💡 **Demo Mode Active:** Add your SerpApi key on Tab 1 for live data. Displaying sample search structure:")
            
            encoded_kw = keyword.replace(' ', '+')
            mock_deals = [
                {
                    "title": f"{keyword} - Home Depot Special", 
                    "store": "Home Depot", 
                    "price": 24.97, 
                    "link": f"https://www.homedepot.com/s/{encoded_kw}"
                },
                {
                    "title": f"{keyword} - Target Clearance", 
                    "store": "Target", 
                    "price": 14.50, 
                    "link": f"https://www.target.com/s?searchTerm={encoded_kw}"
                },
                {
                    "title": f"{keyword} - Walmart Rollback", 
                    "store": "Walmart", 
                    "price": 19.99, 
                    "link": f"https://www.walmart.com/search?q={encoded_kw}"
                }
            ]
            for deal in mock_deals:
                st.write(f"**{deal['title']}**")
                st.write(f"📍 Store: **{deal['store']}** | 💰 Price: **${deal['price']:.2f}**")
                
                ebay_sold_url = get_direct_ebay_sold_url(deal['title'])
                c1, c2 = st.columns(2)
                with c1:
                    st.link_button("🔗 Store Page", deal['link'])
                with c2:
                    st.link_button("📈 eBay Sold", ebay_sold_url)
                st.divider()