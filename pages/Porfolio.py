import streamlit as st
import pandas as pd

st.title("Porfolio managing tool")
st.header("From Romain and Hypolite")

df_portfolio = pd.DataFrame({
    "valuation": [1000],
    "Sharpe ratio": [2.8],
    "volatility": [18]
})

st.dataframe(df_portfolio)

past_date = st.slider("years of data", 0, 10)
clicked = st.button("See returns")

if clicked:
    st.write(f"Hello , in the futur here a graph of the {past_date} last years of the porfolio")
    df_returns = pd.DataFrame({
        "portfolio" : [999,995,990,998,1000],
        "asset1" : [500, 500, 490, 499, 498],
        "asset2" : [499, 495, 500, 499, 502]
    })
    st.line_chart(df_returns)
