import streamlit as st
import pandas as pd

# ---------- Page settings ----------
st.set_page_config(page_title="WA Housing & Rent Affordability Tracker", layout="wide")

# ---------- Load the data ----------
@st.cache_data
def load_data():
    return pd.read_csv("data/wa_suburbs_2021_model.csv")

df = load_data()

# ---------- Title and intro ----------
st.title("WA Housing & Rent Affordability Tracker")
st.write("Explore weekly rents and affordability across Western Australian suburbs, "
         "and see where rent is higher or lower than a machine learning model expects.")
st.caption("Data: ABS 2021 Census of Population and Housing")

st.divider()

# ---------- Suburb lookup ----------
st.header("Look up a suburb")
suburb = st.selectbox("Choose a suburb", sorted(df["suburb"]))
row = df[df["suburb"] == suburb].iloc[0]

col1, col2, col3 = st.columns(3)

col1.metric("Weekly rent", f"${row['median_rent_weekly']:.0f}")
col2.metric("Predicted rent", f"${row['predicted_rent']:.0f}")
col3.metric("Rent-to-income", f"{row['rent_to_income_pct']}%")

diff = row["difference"]
if diff > 30:
    st.write(f"{suburb} is **${diff:.0f}/week more expensive** than the model expected.")
elif diff < -30:
    st.write(f"{suburb} is **${abs(diff):.0f}/week cheaper** than the model expected.")
else:
    st.write(f"{suburb}'s rent is **close to** what the model expected.")

st.divider()

# ---------- Top 10 chart ----------
st.header("Top 10 most expensive suburbs")
top10 = df.nlargest(10, "median_rent_weekly").set_index("suburb")
st.bar_chart(top10["median_rent_weekly"])

st.divider()

# ---------- ML results ----------
st.header("Pricier or cheaper than expected?")
st.write("A linear regression model predicts each suburb's rent from household income, "
         "mortgage repayments and median age. These suburbs differ the most from their prediction, "
         "often because of things the model can't see, like being near the coast.")

show_cols = ["suburb", "median_rent_weekly", "predicted_rent", "difference"]
left, right = st.columns(2)
left.subheader("Pricier than expected")
left.dataframe(df.nlargest(10, "difference")[show_cols], hide_index=True)
right.subheader("Cheaper than expected")
right.dataframe(df.nsmallest(10, "difference")[show_cols], hide_index=True)

st.divider()

# ---------- Affordability calculator ----------
st.header("What can you afford?")
income = st.number_input("Your household's weekly income ($)", min_value=0, value=1500, step=50)
max_pct = st.slider("Most you want to spend on rent (% of income)", min_value=10, max_value=50, value=30)

budget = income * max_pct / 100
st.write(f"Your rent budget: **${budget:.0f} per week**")

affordable = df[df["median_rent_weekly"] <= budget]
st.write(f"**{len(affordable)}** of {len(df)} suburbs have a median rent within your budget.")
st.dataframe(
    affordable.sort_values("median_rent_weekly", ascending=False)[["suburb", "median_rent_weekly"]],
    hide_index=True
)

st.divider()

# ---------- About the data ----------
with st.expander("About the data and model"):
    st.write("""
- **Source:** ABS 2021 Census, suburb-level medians for Western Australia.
- **Filtered out:** suburbs with fewer than 1,000 people, because medians from very small areas are unreliable.
- **Excluded from the model:** towns where rent is under 10% of income and under $300/week
  (mostly Pilbara mining towns with company-subsidised housing).
- **Rent-to-income** compares median rent with the median income of *all* households,
  including owners, so it is an indicator rather than an exact measure of rental stress.
- **Model:** linear regression, average error of about $33/week on unseen suburbs (R² = 0.64).
""")