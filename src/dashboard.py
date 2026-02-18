import streamlit as st
import plotly.graph_objects as go
from data_engine import get_stock_data
import streamlit_lottie as st_lottie
import requests

# --- 1. PAGE CONFIGURATION ---
st.set_page_config(
    page_title="NEON-X STOCK ENGINE", 
    layout="wide", 
    page_icon="📈",
    initial_sidebar_state="expanded"
)

# --- 2. PREMIUM CSS (3D & GLASSMORPHISM) ---
st.markdown("""
    <style>
    /* Dark Space Background */
    [data-testid="stAppViewContainer"] {
        background: radial-gradient(circle, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
    }
    
    /* Glassmorphism Cards */
    div[data-testid="stMetric"] {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(15px);
        border-radius: 20px;
        padding: 25px !important;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.5);
        transition: transform 0.3s ease;
    }
    div[data-testid="stMetric"]:hover {
        transform: translateY(-5px);
        border: 1px solid #00f2fe;
    }

    /* Professional Typography */
    h1, h2, h3 { 
        color: #00f2fe !important; 
        font-family: 'Segoe UI', sans-serif;
        text-transform: uppercase;
        letter-spacing: 2px;
    }
    
    /* Neon Sidebar */
    [data-testid="stSidebar"] {
        background-color: rgba(15, 52, 96, 0.8);
        border-right: 1px solid #00f2fe;
    }
    </style>
    """, unsafe_allow_html=True)

# --- 3. ANIMATION HELPER ---
def load_lottieurl(url):
    r = requests.get(url)
    return r.json() if r.status_code == 200 else None

lottie_stock = load_lottieurl("https://assets5.lottiefiles.com/packages/lf20_ghp9o9.json")

# --- 4. SIDEBAR ENGINE ROOM ---
st.sidebar.markdown("# ⚙️ ENGINE ROOM")
ticker = st.sidebar.text_input("ENTER TICKER", value="NVDA").upper()
period = st.sidebar.select_slider("SELECT RANGE", options=["1mo", "3mo", "6mo", "1y", "2y", "5y"], value="1y")

# --- 5. DATA PROCESSING & ERROR HANDLING ---
data = get_stock_data(ticker, period=period)

if data is not None:
    # --- HEADER SECTION ---
    col_h1, col_h2 = st.columns([3, 1])
    with col_h1:
        st.title("NEON-X STOCK ENGINE")
        st.markdown(f"#### Analyzing Real-Time Stream for: **{ticker}**")
    with col_h2:
        if lottie_stock:
            st_lottie.st_lottie(lottie_stock, height=120)

    # --- 6. THE FIX: METRICS SECTION ---
    # We use .item() to convert Pandas Series to single float values
    m1, m2, m3 = st.columns(3)
    
    current_val = data['Close'].iloc[-1].item()
    previous_val = data['Close'].iloc[-2].item()
    price_change = current_val - previous_val
    rsi_val = data['RSI'].iloc[-1].item()
    volatility = (data['High'].iloc[-1] - data['Low'].iloc[-1]).item()

    m1.metric("MARKET VALUE", f"${current_val:,.2f}", f"{price_change:+.2f}")
    m2.metric("RSI (MOMENTUM)", f"{rsi_val:.1f}")
    m3.metric("INTRADAY VOL", f"{volatility:.2f}")

    # --- 7. PROFESSIONAL 3D CHARTING ---
    st.markdown("---")
    fig = go.Figure()

    # Candlestick
    fig.add_trace(go.Candlestick(
        x=data.index, 
        open=data['Open'], 
        high=data['High'], 
        low=data['Low'], 
        close=data['Close'], 
        name="Price Action"
    ))

    # Neon Moving Averages
    fig.add_trace(go.Scatter(
        x=data.index, y=data['SMA_20'], 
        name="SMA 20 (Fast)", 
        line=dict(color='#00f2fe', width=2)
    ))
    
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        xaxis_rangeslider_visible=False,
        height=650,
        margin=dict(l=0, r=0, t=20, b=0),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )

    st.plotly_chart(fig, use_container_width=True)

    # --- 8. DATA EXPORT (Selling Point) ---
    with st.expander("📂 VIEW RAW MARKET DATA"):
        st.dataframe(data.style.format(precision=2), use_container_width=True)

else:
    st.error(f"❌ ENGINE ERROR: Ticker '{ticker}' not found. Please verify the symbol.")