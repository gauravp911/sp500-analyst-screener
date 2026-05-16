import streamlit as st
import os
import statistics
import sys
import time
import pandas as pd
import requests
import yfinance as yf
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, asdict
from datetime import datetime
from typing import Optional
from tqdm import tqdm

# --- Constants ---
FMP_API_KEY = os.getenv("FMP_API_KEY", "")
FINNHUB_API_KEY = os.getenv("FINNHUB_API_KEY", "")
WIKI_SP500_URL = "https://en.wikipedia.org/wiki/List_of_S%26P_500_companies"
FMP_BASE = "https://financialmodelingprep.com/api/v3"
FINNHUB_BASE = "https://finnhub.io/api/v1"
TARGET_LOOKBACK_DAYS = 90

# --- Data Fetching Logic (Minimal version for app) ---
def fetch_sp500_constituents():
    headers = {"User-Agent": "Mozilla/5.0"}
    response = requests.get(WIKI_SP500_URL, headers=headers)
    df = pd.read_html(response.text)[0]
    df = df.rename(columns={"Symbol": "ticker", "Security": "company", "GICS Sector": "sector"})
    df["ticker"] = df["ticker"].str.replace(".", "-", regex=False)
    return df[["ticker", "company", "sector"]]

def fetch_price_data(ticker):
    try:
        t = yf.Ticker(ticker)
        info = t.info
        return {"current_price": info.get("currentPrice"), "week52_high": info.get("fiftyTwoWeekHigh")}
    except: return {}

# --- Streamlit UI ---
st.set_page_config(page_title="S&P 500 Screener", layout="wide")
st.title("S&P 500 Analyst Screener")

if not FMP_API_KEY:
    st.warning("FMP API Key not found. Please add it to Streamlit Secrets.")

if st.button("Run Analysis"):
    with st.spinner("Fetching data..."):
        df = fetch_sp500_constituents().head(50) # Limit for demo
        st.success("Data Loaded!")
        st.write(df)