import os
import google.generativeai as genai

genai.configure(api_key=os.getenv("AIzaSyAsBqoMnvKzXLIbvFxsXKK9gT2Ecw9seSY"))
MODEL_NAME = "models/gemini-pro"


def deterministic_explanation(summary_before, summary_after=None):
    if summary_after is None:
        return (
            f"The portfolio has an average duration of "
            f"{summary_before['avg_duration']} years. "
            f"Approximately {int(summary_before['long_exposure']*100)}% "
            f"is in long-term bonds, making it sensitive to interest rate changes."
        )

    return (
        f"The portfolio duration was reduced from "
        f"{summary_before['avg_duration']} to "
        f"{summary_after['avg_duration']} years. "
        f"Long-term exposure decreased while short-term exposure increased, "
        f"reducing interest rate risk."
    )


def summarize_portfolio(bonds):
    total_weight = sum(b["weight"] for b in bonds)

    avg_duration = sum(
        b["maturity_years"] * b["weight"] for b in bonds
    ) / total_weight

    short_exposure = sum(
        b["weight"] for b in bonds if b["maturity_years"] <= 3
    )

    long_exposure = sum(
        b["weight"] for b in bonds if b["maturity_years"] >= 7
    )

    return {
        "avg_duration": round(avg_duration, 2),
        "short_exposure": round(short_exposure, 2),
        "long_exposure": round(long_exposure, 2),
    }


def explain_decision(state, user_query=None):
    bonds_before = state["bonds"]
    intent = state.get("intent")

    summary_before = summarize_portfolio(bonds_before)

    try:
        model = genai.GenerativeModel(MODEL_NAME)

        if intent == "EXPLAIN_ONLY":
            prompt = f"""
User request:
{user_query}

Portfolio summary:
Average duration: {summary_before['avg_duration']} years
Short-term exposure: {summary_before['short_exposure']:.0%}
Long-term exposure: {summary_before['long_exposure']:.0%}

Explain the portfolio risk in simple terms.
"""
            response = model.generate_content(prompt)
            return response.text

        # ACTION CASE
        optimized_weights = state["optimized_weights"]

        bonds_after = []
        for b, w in zip(bonds_before, optimized_weights):
            nb = b.copy()
            nb["weight"] = w
            bonds_after.append(nb)

        summary_after = summarize_portfolio(bonds_after)

        prompt = f"""
User request:
{user_query}

Before:
Avg duration: {summary_before['avg_duration']} years
Long-term exposure: {summary_before['long_exposure']:.0%}

After:
Avg duration: {summary_after['avg_duration']} years
Long-term exposure: {summary_after['long_exposure']:.0%}

Explain what changed and why.
"""
        response = model.generate_content(prompt)
        return response.text

    except Exception:
        # 🔒 HARD FALLBACK (AGENT NEVER FAILS)
        if intent == "EXPLAIN_ONLY":
            return deterministic_explanation(summary_before)

        optimized_weights = state["optimized_weights"]
        bonds_after = []
        for b, w in zip(bonds_before, optimized_weights):
            nb = b.copy()
            nb["weight"] = w
            bonds_after.append(nb)

        summary_after = summarize_portfolio(bonds_after)
        return deterministic_explanation(summary_before, summary_after)
