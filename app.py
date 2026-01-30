import streamlit as st
import pandas as pd
import finance_engine as engine

# Page Config
st.set_page_config(
    page_title="Investment Analysis Dashboard",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Premium Look
st.markdown("""
<style>
    /* Global Styles */
    .main {
        background-color: #0e1117;
        color: #fafafa;
    }
    h1, h2, h3 {
        color: #00e0ff !important;
        font-family: 'Inter', sans-serif;
    }
    
    /* Metrics Styling */
    .metric-card {
        background-color: #262730;
        border: 1px solid #464b5d;
        border-radius: 10px;
        padding: 20px;
        margin-bottom: 20px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
        transition: transform 0.2s;
    }
    .metric-card:hover {
        transform: translateY(-5px);
        border-color: #00e0ff;
    }
    
    /* Table Styling */
    .dataframe {
        font-family: 'Inter', sans-serif !important;
        border-radius: 10px !important;
        overflow: hidden !important;
        border: 1px solid #464b5d !important;
    }
    
    /* Input Styling */
    .stTextInput > div > div > input {
        color: #fafafa;
        background-color: #262730;
        border: 1px solid #464b5d;
        border-radius: 8px;
    }
    
    /* Recommendation Badges */
    .rec-buy {
        background-color: #4CAF50;
        color: white;
        padding: 5px 15px;
        border-radius: 15px;
        font-weight: bold;
    }
    .rec-hold {
        background-color: #FFC107;
        color: black;
        padding: 5px 15px;
        border-radius: 15px;
        font-weight: bold;
    }
    .rec-avoid {
        background-color: #F44336;
        color: white;
        padding: 5px 15px;
        border-radius: 15px;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# Application Header
st.title("📈 Pro Investor Dashboard")
st.markdown("### Professional Financial Analysis & Logic-Driven Recommendations")

# Sidebar
st.sidebar.header("Search")
ticker_input = st.sidebar.text_input("Enter Company Ticker (e.g., AAPL, MSFT)", value="AAPL")
analyze_btn = st.sidebar.button("Generate Analysis")

if analyze_btn or ticker_input:
    with st.spinner(f"Fetching financial data for {ticker_input.upper()}..."):
        df, error = engine.get_company_data(ticker_input.upper())
        
        if error:
            st.error(f"Error: {error}")
        else:
            # Data Formatting for Display
            # Format numbers to Billions/Millions for readability
            display_df = df.copy()
            
            # Helper to format
            def format_large_num(x):
                if pd.isna(x): return "-"
                if abs(x) >= 1e9: return f"${x/1e9:.2f}B"
                if abs(x) >= 1e6: return f"${x/1e6:.2f}M"
                return f"${x:,.0f}"

            def format_percent(x):
                if pd.isna(x): return "-"
                return f"{x:.2f}%"

            # Apply formatting
            if 'Revenue' in display_df.index:
                display_df.loc['Revenue'] = display_df.loc['Revenue'].apply(format_large_num)
            if 'Net Income' in display_df.index:
                display_df.loc['Net Income'] = display_df.loc['Net Income'].apply(format_large_num)
            if 'Free Cash Flow' in display_df.index:
                display_df.loc['Free Cash Flow'] = display_df.loc['Free Cash Flow'].apply(format_large_num)
            if 'ROCE (%)' in display_df.index:
                display_df.loc['ROCE (%)'] = display_df.loc['ROCE (%)'].apply(format_percent)

            # Main Layout
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.subheader(f"Financial Pivot Table ({ticker_input.upper()})")
                st.dataframe(display_df, use_container_width=True)
                
                # Charts
                st.subheader("Trends")
                chart_data = df.T # Streamlit likes TimeSeries as rows
                chart_data = chart_data.sort_index(ascending=True) # Sort dates ascending for chart
                
                tab1, tab2 = st.tabs(["Revenue & Net Income", "ROCE & Cash Flow"])
                with tab1:
                    if 'Revenue' in chart_data.columns and 'Net Income' in chart_data.columns:
                        st.line_chart(chart_data[['Revenue', 'Net Income']])
                with tab2:
                    if 'ROCE (%)' in chart_data.columns:
                        st.line_chart(chart_data['ROCE (%)'])

            with col2:
                recommendation, reasons = engine.analyze_investment(df)
                
                st.subheader("Investment Verdict")
                
                if recommendation == "BUY":
                    st.markdown(f"<div class='metric-card'><h2 style='color:#4CAF50 !important; text-align:center;'>BUY</h2></div>", unsafe_allow_html=True)
                elif recommendation == "HOLD":
                    st.markdown(f"<div class='metric-card'><h2 style='color:#FFC107 !important; text-align:center;'>HOLD</h2></div>", unsafe_allow_html=True)
                else:
                    st.markdown(f"<div class='metric-card'><h2 style='color:#F44336 !important; text-align:center;'>AVOID</h2></div>", unsafe_allow_html=True)
                
                st.markdown("#### Reasoning")
                for reason in reasons:
                    st.markdown(f"- {reason}")
                
                st.markdown("---")
                st.caption("Auto-generated based on ROCE, Revenue Growth, and FCF trends.")

else:
    st.info("Please enter a stock ticker in the sidebar to begin analysis.")
