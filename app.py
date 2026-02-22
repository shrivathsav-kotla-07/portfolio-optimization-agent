import streamlit as st
import numpy as np
import matplotlib.pyplot as plt

from user_portfolio import load_user_portfolio
from agent import portfolio_agent
from intent import classify_intent, extract_target_duration

# -----------------------------
# Page setup
# -----------------------------
st.set_page_config(
    page_title="OptiMarket: Autonomous Portfolio Agent",
    layout="wide"
)

st.title("OptiMarket: Autonomous Portfolio Agent")

# -----------------------------
# Initialize session portfolio
# -----------------------------
if "portfolio" not in st.session_state:
    st.session_state.portfolio = load_user_portfolio()

# Always read portfolio FROM session state
portfolio = st.session_state.portfolio

# -----------------------------
# Display current portfolio
# -----------------------------
st.subheader("Current Portfolio")
st.dataframe(portfolio, width="stretch")

# -----------------------------
# Portfolio snapshot
# -----------------------------
avg_yield = np.average(
    portfolio["market_yield"],
    weights=portfolio["weight"]
)
avg_duration = np.average(
    portfolio["maturity_years"],
    weights=portfolio["weight"]
)

col1, col2, col3 = st.columns(3)
col1.metric("Avg Portfolio Yield", f"{avg_yield*100:.2f}%")
col2.metric("Avg Duration", f"{avg_duration:.2f} yrs")
col3.metric("Convexity Risk", "LOW")

st.divider()

# -----------------------------
# Single NLI input
# -----------------------------
st.subheader("Ask the Agent")

user_query = st.text_input(
    "Example: Reduce duration to 3 years but keep yield stable"
)

# -----------------------------
# Run agent
# -----------------------------
if st.button("Run Agent", width="stretch"):

    if user_query.strip() == "":
        st.warning("Please enter a request.")
        st.stop()

    intent = classify_intent(user_query)
    target_duration = extract_target_duration(user_query)

    # Keep BEFORE weights for plotting
    before_weights = portfolio["weight"].tolist()

    with st.spinner("Agent reasoning..."):
        state = {
            "bonds": portfolio.to_dict(orient="records"),
            "target_duration": target_duration,
            "user_query": user_query,
            "intent": intent
        }

        result = portfolio_agent.invoke(state)

    st.success("Agent completed successfully")

    # -----------------------------
    # Explanation (always shown)
    # -----------------------------
    st.subheader("Agent Explanation")
    st.write(result.get("explanation", "Explanation unavailable."))

    # -----------------------------
    # Explain-only → no state change
    # -----------------------------
    if intent == "EXPLAIN_ONLY":
        st.info("No portfolio changes were made (explanation only).")
        st.stop()

    # -----------------------------
    # APPLY AGENT ACTION (THIS IS THE FIX)
    # -----------------------------
    updated_portfolio = portfolio.copy()
    updated_portfolio["weight"] = result["optimized_weights"]

    # Normalize weights (safety)
    updated_portfolio["weight"] = (
        updated_portfolio["weight"] /
        updated_portfolio["weight"].sum()
    )

    # ✅ Persist update in session state
    st.session_state.portfolio = updated_portfolio

    # ✅ Rebind local reference (CRITICAL)
    portfolio = st.session_state.portfolio

    # -----------------------------
    # Show updated portfolio
    # -----------------------------
    st.subheader("Updated Portfolio")
    st.dataframe(portfolio, width="stretch")

    # -----------------------------
    # Graph 1: Allocation Rebalancing (Trading Style)
    # -----------------------------
    st.subheader("⚖ Portfolio Rebalancing")

    before_weights = before_weights
    after_weights = portfolio["weight"].tolist()

    fig1, ax1 = plt.subplots(figsize=(7, 4))
    x = np.arange(len(portfolio))
    width = 0.35

    ax1.bar(
        x - width / 2,
        before_weights,
        width,
        label="Before",
        alpha=0.8
    )

    ax1.bar(
        x + width / 2,
        after_weights,
        width,
        label="After",
        alpha=0.8
    )

    ax1.set_xticks(x)
    ax1.set_xticklabels(portfolio["bond_name"])
    ax1.set_ylabel("Portfolio Weight")
    ax1.set_title("Allocation Before vs After Optimization")
    ax1.legend()
    ax1.grid(axis="y", linestyle="--", alpha=0.5)

    st.pyplot(fig1)

    # -----------------------------
    # Graph 2: Duration Risk Exposure
    # -----------------------------
    st.subheader("Interest Rate Risk Exposure")

    risk_exposure = [
        d * w for d, w in zip(result["durations"], portfolio["weight"])
    ]

    fig2, ax2 = plt.subplots(figsize=(7, 4))

    ax2.bar(
        portfolio["bond_name"],
        risk_exposure,
        alpha=0.85
    )

    ax2.set_ylabel("Duration × Weight")
    ax2.set_title("Contribution to Interest Rate Risk")
    ax2.grid(axis="y", linestyle="--", alpha=0.5)

    st.pyplot(fig2)

# -----------------------------
# RESET PORTFOLIO (FIXED)
# -----------------------------
st.divider()

if st.button("Reset Portfolio", width="stretch"):
    st.session_state.portfolio = load_user_portfolio()
    st.success("Portfolio reset to original state.")
    st.rerun()