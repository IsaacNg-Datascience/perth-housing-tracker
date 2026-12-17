import streamlit as st

st.title("WA Housing & Rent Affordability Tracker")
st.write("How much does rent cost across Western Australia?")

import pandas as pd

df = pd.read_csv("data/wa_suburbs_2021_model.csv")

st.write("Number of suburbs:", len(df))
st.dataframe(df)
suburb = st.selectbox("Choose a suburb", sorted(df["suburb"]))

# Find the row for the chosen suburb
row = df[df["suburb"] == suburb].iloc[0]

col1, col2, col3 = st.columns(3)

col1.metric("Weekly rent", f"${row['median_rent_weekly']:.0f}")
col2.metric("Predicted rent", f"${row['predicted_rent']:.0f}")
col3.metric("Rent-to-income", f"{row['rent_to_income_pct']}%")

st.header("Top 10 most expensive suburbs")

top10 = df.nlargest(10, "median_rent_weekly")
top10 = top10.set_index("suburb")

st.bar_chart(top10["median_rent_weekly"])

diff = row["difference"]

if diff > 30:
    st.write(f"{suburb} is **${diff:.0f}/week more expensive** than the model expected.")
elif diff < -30:
    st.write(f"{suburb} is **${abs(diff):.0f}/week cheaper** than the model expected.")
else:
    st.write(f"{suburb}'s rent is **close to** what the model expected.")

    st.header("Pricier or cheaper than expected?")
st.write("The model predicts each suburb's rent from household income, mortgage repayments "
         "and median age. These suburbs differ the most from their prediction.")

show_cols = ["suburb", "median_rent_weekly", "predicted_rent", "difference"]

left, right = st.columns(2)

left.subheader("Pricier than expected")
left.dataframe(df.nlargest(10, "difference")[show_cols], hide_index=True)

right.subheader("Cheaper than expected")
right.dataframe(df.nsmallest(10, "difference")[show_cols], hide_index=True)