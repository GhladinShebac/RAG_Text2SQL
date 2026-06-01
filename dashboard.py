import streamlit as st
import plotly.express as px

def show_dashboard(df):
    if len(df.columns) >= 2:
        fig = px.bar(df, x=df.columns[0], y=df.columns[1])
        st.plotly_chart(fig)

def export_csv(df):
    csv = df.to_csv(index=False).encode('utf-8')
    st.download_button("Download CSV", csv, "data.csv")