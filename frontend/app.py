import os
import requests
import streamlit as st
from dotenv import load_dotenv

# Load environment variables (optional BACKEND_URL)
load_dotenv()
DEFAULT_BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

st.set_page_config(page_title="Auction Price Prediction", page_icon="💰", layout="centered")
st.title("Auction Price Prediction")
st.caption("Upload an image of an item (e.g., furniture, gadget, art) to estimate its auction price range.")

backend_url = DEFAULT_BACKEND_URL
with st.expander("Settings", expanded=False):
    backend_url = st.text_input("Backend URL", value=backend_url, help="FastAPI server base URL")
    display_style = st.radio(
        "Display style",
        ["Price only", "Range + details"],
        index=1,
        help="Choose how to display predictions",
    )
    price_mode = st.radio(
        "Price output",
        ["Range", "Midpoint", "Min only", "Max only"],
        index=0,
        help="Choose whether to show a range or a single price",
    )
    show_full_response = st.checkbox(
        "Show full response JSON",
        value=True,
        help="Toggle to display the raw JSON returned by the backend",
    )

uploaded_file = st.file_uploader("Upload an image", type=["png", "jpg", "jpeg", "webp"])

# Optional text description and currency selection
description = st.text_area(
    "Short description (optional)",
    placeholder="e.g., 'Antique wooden chair from 1950s, minor scratches'",
)
currency_choice = st.selectbox(
    "Currency",
    ["USD", "USDT", "EUR", "INR", "GBP", "JPY", "CNY"],
    index=0,
    help="Preferred display currency",
)

if uploaded_file is not None:
    st.image(uploaded_file, caption="Preview", use_column_width=True)

submit = st.button("Predict Price", type="primary", disabled=(uploaded_file is None))

if submit:
    if uploaded_file is None:
        st.warning("Please upload an image first.")
    else:
        try:
            with st.spinner("Predicting auction price..."):
                file_tuple = (
                    uploaded_file.name,
                    uploaded_file.getvalue(),  # bytes
                    uploaded_file.type or "application/octet-stream",
                )
                # Send under both keys to be compatible with various backend expectations
                files = [
                    ("file", file_tuple),
                    ("image", file_tuple),
                ]
                data = {
                    "description": description or "",
                    "currency": currency_choice,
                }
                resp = requests.post(f"{backend_url}/predict", files=files, data=data, timeout=60)
                if resp.status_code != 200:
                    try:
                        detail = resp.json().get("detail")
                    except Exception:
                        detail = resp.text
                    st.error(f"Backend error ({resp.status_code}): {detail}")
                else:
                    # Try robust extraction of prediction text
                    prediction = ""
                    raw_text = resp.text
                    try:
                        data = resp.json()
                    except Exception:
                        data = None

                    # 1) Prefer simple text fields if present
                    if isinstance(data, dict):
                        for key in ("prediction", "result", "answer", "output", "text"):
                            val = data.get(key)
                            if isinstance(val, str) and val.strip():
                                prediction = val.strip()
                                break

                    # 2) If not, try to build from structured fields (min/max price etc.)
                    if not prediction and isinstance(data, dict):
                        min_price = data.get("min_price")
                        max_price = data.get("max_price")
                        currency = data.get("currency") or "USD"
                        if isinstance(min_price, (int, float)) or isinstance(max_price, (int, float)):
                            # Format nicely with thousands separators
                            def fmt(v):
                                return f"{int(v):,}" if isinstance(v, (int, float)) else "?"
                            rng = "".join([
                                fmt(min_price) if min_price is not None else "?",
                                " – ",
                                fmt(max_price) if max_price is not None else "?",
                                f" {currency}",
                            ])
                            prediction = f"Estimated auction price: {rng}"

                    # 3) Last resort: any non-empty string value from JSON
                    if not prediction and isinstance(data, dict):
                        for v in data.values():
                            if isinstance(v, str) and v.strip():
                                prediction = v.strip()
                                break

                    if prediction:
                        # If structured values exist, show prominent metrics
                        showed_metrics = False
                        if isinstance(data, dict):
                            min_price = data.get("min_price")
                            max_price = data.get("max_price")
                            currency = (data.get("currency") or "USD").upper()
                            if isinstance(min_price, (int, float)) or isinstance(max_price, (int, float)):
                                symbol_map = {
                                    "USD": "$",
                                    "USDT": "$",  # treat tether like USD symbol for display
                                    "EUR": "€",
                                    "GBP": "£",
                                    "INR": "₹",
                                    "JPY": "¥",
                                    "CNY": "¥",
                                }
                                sym = symbol_map.get(currency, "")
                                def fmt_val(v):
                                    if isinstance(v, (int, float)):
                                        return f"{sym}{v:,.0f}" if sym else f"{v:,.0f} {currency}"
                                    return "?"
                                st.success("Estimated auction price")
                                # Compute midpoint if needed
                                mid_val = None
                                if isinstance(min_price, (int, float)) and isinstance(max_price, (int, float)):
                                    mid_val = (min_price + max_price) / 2.0

                                def render_price():
                                    if price_mode == "Midpoint" and mid_val is not None:
                                        return fmt_val(mid_val)
                                    if price_mode == "Min only":
                                        return fmt_val(min_price)
                                    if price_mode == "Max only":
                                        return fmt_val(max_price)
                                    # Default: Range
                                    return f"{fmt_val(min_price)} – {fmt_val(max_price)}"

                                if display_style == "Price only":
                                    st.markdown(f"**{render_price()}**")
                                else:
                                    if price_mode == "Range":
                                        c1, c2 = st.columns(2)
                                        with c1:
                                            c1.metric("Min", fmt_val(min_price))
                                        with c2:
                                            c2.metric("Max", fmt_val(max_price))
                                    else:
                                        st.metric(price_mode, render_price())
                                showed_metrics = True
                        if not showed_metrics:
                            st.success("Prediction received:")
                            st.markdown(f"**{prediction}**")

                        # Show additional details if available and style allows
                        if isinstance(data, dict) and display_style == "Range + details":
                            extra_keys = [
                                ("Object", data.get("object_type")),
                                ("Material", data.get("material")),
                                ("Condition", data.get("condition")),
                                ("Confidence", f"{data.get('confidence')}%" if isinstance(data.get('confidence'), (int, float)) else None),
                                ("Rationale", data.get("rationale")),
                            ]
                            extras = [f"**{k}:** {v}" for k, v in extra_keys if v]
                            if extras:
                                st.markdown("<br>".join(extras), unsafe_allow_html=True)
                        
                        # Optional: show full raw JSON
                        if show_full_response and isinstance(data, dict):
                            with st.expander("Full response", expanded=False):
                                st.json(data)
                    else:
                        st.warning("No prediction text returned.")
        except requests.exceptions.RequestException as e:
            st.error(f"Request failed: {e}")

st.divider()
col1, col2 = st.columns(2)
with col1:
    if st.button("Check Backend Health"):
        try:
            resp = requests.get(f"{backend_url}/health", timeout=10)
            if resp.status_code == 200:
                st.success(f"Healthy: {resp.json()}")
            else:
                st.error(f"Health check failed: {resp.status_code}")
        except Exception as e:
            st.error(f"Health check error: {e}")
with col2:
    st.caption("Ensure the FastAPI backend is running before submitting.")