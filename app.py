
import streamlit as st
import pandas as pd
from collections import Counter

st.set_page_config(
    page_title="Splitwise Review Intelligence",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Splitwise Review Intelligence")
st.write("Turn customer reviews into actionable product insights.")

uploaded_file = st.file_uploader(
    "Upload your customer review CSV",
    type=["csv"]
)

if uploaded_file:
    df = pd.read_csv(uploaded_file)

    if "review_text" not in df.columns:
        st.error("CSV must contain a review_text column.")
        st.stop()

    df["review_text"] = df["review_text"].fillna("").astype(str)
    total_reviews = len(df)

    st.success(f"Successfully loaded {total_reviews} customer reviews.")

    st.subheader("Customer Review Overview")
    col1, col2 = st.columns(2)
    col1.metric("Total Reviews", total_reviews)
    col2.metric("Review Sources", df["source"].nunique()
                if "source" in df.columns else "Not provided")

    themes = {
        "Expense-entry limits and waiting time": [
            "limit", "wait", "waiting", "daily", "four expenses",
            "3 expenses", "add expenses", "adding expenses"
        ],
        "Subscription pricing and value": [
            "pro", "subscription", "expensive", "price",
            "pricing", "paywall", "paywall"
        ],
        "Expense management and usability": [
            "edit", "editing", "currency", "allocation",
            "member", "personal expense", "payment confirmation"
        ],
        "Notifications": [
            "notification", "notifications", "alert", "email"
        ]
    }

    results = []
    for theme, keywords in themes.items():
        matched = df[
            df["review_text"].str.lower().apply(
                lambda text: any(word in text for word in keywords)
            )
        ]
        results.append({
            "Theme": theme,
            "Matching reviews": len(matched)
        })

    results_df = pd.DataFrame(results).sort_values(
        "Matching reviews", ascending=False
    )

    st.subheader("Customer Pain Points")
    st.dataframe(results_df, use_container_width=True)

    st.subheader("Customer Review Evidence")
    for _, row in df.iterrows():
        review_id = row.get("review_id", "Review")
        with st.expander(str(review_id)):
            st.write(row["review_text"])

    st.subheader("Fee-related Observation")
    all_text = " ".join(df["review_text"]).lower()

    st.info(
        "The supplied reviews should be interpreted carefully. "
        "Complaints about free-plan limits and Pro subscriptions "
        "are subscription restrictions, not proof of a separate "
        "transaction fee for every expense."
    )

    st.subheader("Weekly Product Pulse")

    pulse = f"""WEEKLY PRODUCT PULSE — SPLITWISE

Total reviews analysed: {total_reviews}

TOP CUSTOMER THEMES:
{results_df.to_string(index=False)}

KEY OBSERVATION:
Expense entry and tracking are central to the Splitwise experience.
Free-plan restrictions may create friction in this core journey.

SUBSCRIPTION VS TRANSACTION FEES:
The review data indicates concerns about subscription restrictions
and expense-entry limits. It does not establish a separate
transaction fee for each expense.

RECOMMENDED PRODUCT ACTIONS:
1. Evaluate the free-tier expense-entry limits.
2. Explore more flexible subscription options.
3. Improve expense editing, allocation and notification controls.

Note: Automated theme matching is indicative and requires
human review before product decisions are made.
"""

    st.text_area("Generated Product Pulse", pulse, height=350)

    st.download_button(
        "Download Product Pulse",
        pulse,
        file_name="splitwise_weekly_product_pulse.txt",
        mime="text/plain"
    )

else:
    st.info("Upload your Splitwise customer review CSV to begin.")

st.caption("Splitwise AI Workflow Prototype | Human review recommended")
