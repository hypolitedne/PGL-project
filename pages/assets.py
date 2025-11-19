import streamlit as st
import pandas as pd

st.title("Asset overview")

ticker = st.text_input("Enter ticker :")
past_date = st.slider("years of data", 0, 10)
clicked = st.button("Click me")

if clicked:
    st.write(f"Hello , in the futur here a graph of the {past_date} last years of {ticker}")


    df = pd.DataFrame({ "Sharpe ratio": [1],"volatility": [18]})

    st.dataframe(df)
    st.bar_chart(df)
