import streamlit as st
import pandas as pd

st.title("Single Asset Analysis")


# Place the button next to the input using columns
col1, col2 = st.columns([3,1])
with col1:
    ticker_input = st.text_input("Enter equity ticker:", "APPL", key="ticker_input")
with col2:
    show_data = st.button("Show Data")

# Fixed DataFrame for demonstration
sample_data = {
    "Ticker": [ticker_input],
    "Current Price": [123.45],
    "Volatility": [0.18],
    "Sharpe (Month)": [1.42],
    "Sharpe (Week)": [0.88],
    "Return 7d (%)": [2.3]
}
df = pd.DataFrame(sample_data)

# Display DataFrame on button click
if show_data and ticker_input:
    st.dataframe(df)

