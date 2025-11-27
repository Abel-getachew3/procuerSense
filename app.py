import streamlit as st
import pandas as pd
import requests
import json
from prompts import BASE_PROMPT
from gemini_client import call_gemini
from executor import run_with_retry
import os


st.set_page_config(page_title='ProcureSense', layout='wide')
st.title('ProcureSense — Autonomous Procurement Agent ')
st.markdown('Upload supplier data or fetch demo data for a quick demo.')

gemini_key = os.getenv("genai_key", "")


EXCH_RATE_API_KEY = os.getenv("EXCH_RATE_API_KEY", "")

@st.cache_data(ttl=3600)
def fetch_usd_to_etb_rate():
    try:
        url = f"https://v6.exchangerate-api.com/v6/{EXCH_RATE_API_KEY}/latest/USD"
        resp = requests.get(url)
        data = resp.json()
        if data.get("result") == "success":
            rate = data["conversion_rates"].get("ETB")
            if rate:
                return rate
        st.warning("Failed to get ETB rate from ExchangeRate-API, using fallback 1:1")
    except Exception as e:
        st.warning(f"Error fetching USD→ETB rate: {e}")
    return 1

usd_to_etb = fetch_usd_to_etb_rate()

data_source = st.radio('Data source', ['Demo Data', 'Upload JSON/CSV', 'Fetch FakeStoreAPI'])
df = None
response_text = ""

if data_source == 'Demo Data':
    demo_path = os.path.join(os.path.dirname(__file__), 'demo_data.json')
    with open(demo_path, 'r') as f:
        data = json.load(f)
    df = pd.DataFrame(data)

elif data_source == 'Upload JSON/CSV':
    uploaded = st.file_uploader("Upload File", type=["csv", "json"])
    if uploaded:
        try:
            if uploaded.name.endswith(".json"):
                df = pd.DataFrame(json.load(uploaded))
            else:
                df = pd.read_csv(uploaded)
        except Exception as e:
            st.error(f"Failed to load file: {e}")

else:
    try:
        resp = requests.get("https://fakestoreapi.com/products")
        if resp.ok:
            items = resp.json()
            data = []
            for i, it in enumerate(items[:10]):
                data.append({
                    "product": it.get("title"),
                    "vendor": f"Vendor_{i % 3}",
                    "price": float(it.get("price", 0)),
                    "availability": "In Stock",
                    "rating": it.get("rating", {}).get("rate")
                })
            df = pd.DataFrame(data)
        else:
            st.error("FakeStoreAPI fetch failed.")
    except Exception:
        st.error("Could not fetch FakeStoreAPI (likely no internet).")

if df is None:
    st.stop()


df["price_etb"] = df["price"] * usd_to_etb

st.subheader("Supplier Profile Preview")
st.write(df.head(5))
st.write("Column Types:")
st.write(df.dtypes.astype(str).to_dict())
st.write(f"USD → ETB conversion rate applied: 1 USD = {usd_to_etb:.2f} ETB")

st.subheader("Ask the Procurement Agent")
user_query = st.text_input('Example: "Which supplier is cheapest for laptops?"')

if st.button("Get Recommendation"):
    if not gemini_key:
        st.error("Please enter your Gemini key.")
        st.stop()

    if not user_query:
        st.warning("Please enter a question.")
        st.stop()

    columns_and_types = ", ".join(
        [f"{c}: {t}" for c, t in zip(df.columns, df.dtypes.astype(str))]
    )

    prompt = BASE_PROMPT.format(
        columns_and_types=columns_and_types,
        user_query=user_query
    )

    st.markdown("### LLM Prompt")
    st.code(prompt)

    response_text = call_gemini(prompt, gemini_key)

    st.markdown("### LLM Raw Response")
    st.code(response_text)

    globals_dict = {"pd": pd, "df": df, "__name__": "__main__"}
    result = run_with_retry(response_text, globals_dict, max_retries=1)

    if not result["ok"]:
        st.error("Execution failed:")
        st.text(result["error"])
    else:
        if result["result"] is not None:
            st.markdown("### Result")
            st.write(result["result"])

        if result["fig"] is not None:
            try:
                st.plotly_chart(result["fig"])
            except Exception:
                st.warning("Figure returned is not plotly-compatible.")

st.subheader("Sample Prompts")
try:
    with open("sample_prompts.txt", "r") as f:
        st.text(f.read())
except:
    st.info("No sample_prompts.txt found.")
