import streamlit as st
import pandas as pd
import random
import numpy as np
import matplotlib.pyplot as plt

st.set_page_config(page_title="Purpose-Based Recommendation Dashboard", layout="wide")
st.title(" Purpose-Based Customer & Brand Recommendation Dashboard")

# ---------------------------
# Purposes & Products
# ---------------------------
purposes = {
    "Start fitness": ["Dumbbells","Yoga mat","Protein shake","Resistance bands","Fitness tracker"],
    "Weight loss": ["Treadmill","Protein shake","Yoga mat","Jump rope","Smart scale"],
    "Muscle gain": ["Dumbbells","Protein shake","Weight bench","Gym gloves","Resistance bands"],
    "New baby": ["Diapers","Baby lotion","Breast pump","Baby wipes","Baby monitor"],
    "Travel": ["Suitcase","Travel pillow","Backpack","Camera","Travel guide"],
    "School": ["Notebook","Pencil set","School bag","Calculator","Lunchbox"]
}

brands = ["BrandA","BrandB","BrandC","BrandD","BrandE","BrandF",
          "BrandG","BrandH","BrandH","BrandI","BrandJ","BrandK","BrandL"]

ratings_list = [4.0,4.1,4.2,4.3,4.4,4.5,4.6,4.7,4.8]
feedback_list = ["Excellent","Very good","Good","Average","Poor"]
prices_list = [10,20,30,40,50,60,80,100,120,150]

# ---------------------------
# Generate Data
# ---------------------------
first_names = ["Alice","Bob","Charlie","David","Eve","Frank","Grace","Hannah","Ian","Jane",
               "Kevin","Laura","Mike","Nina","Oliver","Pam","Quinn","Ryan","Sophia","Tom",
               "Uma","Victor","Wendy","Xander","Yara","Zane"]

customers_data = []

for _ in range(500):
    name = random.choice(first_names)
    purpose = random.choice(list(purposes.keys()))
    items = random.sample(purposes[purpose], k=random.randint(1, 3))

    customers_data.append({
        "Customer": name,
        "Purpose": purpose,
        "Purchased": items,
        "Price": [random.choice(prices_list) for _ in items],
        "Rating": [random.choice(ratings_list) for _ in items],
        "Feedback": [random.choice(feedback_list) for _ in items],
        "Brand": [random.choice(brands) for _ in items]
    })

df = pd.DataFrame(customers_data)

# ---------------------------
# Sidebar Filters
# ---------------------------
st.sidebar.header(" Filters")

selected_purpose = st.sidebar.selectbox(
    "Select Purpose",
    sorted(df["Purpose"].unique())
)

segment_type = st.sidebar.selectbox(
    "Select Customer Segment",
    ["All", "Budget Buyers", "Premium Buyers", "Quality Seekers"]
)

filtered_df = df[df["Purpose"] == selected_purpose]

# ---------------------------
# Customer Table
# ---------------------------
st.subheader(f"Customers for '{selected_purpose}'")

customer_table = []
for _, row in filtered_df.iterrows():
    for i, item in enumerate(row["Purchased"]):
        customer_table.append({
            "Customer": row["Customer"],
            "Item": item,
            "Price": row["Price"][i],
            "Rating": row["Rating"][i],
            "Feedback": row["Feedback"][i],
            "Brand": row["Brand"][i]
        })

cust_df = pd.DataFrame(customer_table)

# ---------------------------
# Apply Segmentation Filter
# ---------------------------
if segment_type == "Budget Buyers":
    cust_df = cust_df[cust_df["Price"] <= 40]
elif segment_type == "Premium Buyers":
    cust_df = cust_df[cust_df["Price"] >= 80]
elif segment_type == "Quality Seekers":
    cust_df = cust_df[cust_df["Rating"] >= 4.5]

st.dataframe(cust_df, use_container_width=True)

# ---------------------------
# Brand Analysis
# ---------------------------
st.subheader("Brand Analysis")

brand_group = cust_df.groupby("Brand").agg({
    "Item": "count",
    "Rating": "mean"
}).rename(columns={"Item":"Purchased Count","Rating":"Average Rating"})

st.dataframe(brand_group)
st.line_chart(brand_group)

# ---------------------------
# Brand Comparison Scatter Plot
# ---------------------------
st.subheader("Brand Comparison (Scatter Plot)")

brand_compare = cust_df.groupby("Brand").agg({
    "Price": "mean",
    "Rating": "mean"
}).reset_index()

fig_scatter, ax_scatter = plt.subplots(figsize=(2.5,2.5))
ax_scatter.scatter(brand_compare["Price"], brand_compare["Rating"])

for i in range(len(brand_compare)):
    ax_scatter.text(
        brand_compare["Price"][i] + 0.5,
        brand_compare["Rating"][i] + 0.01,
        brand_compare["Brand"][i],
        fontsize=3
    )

ax_scatter.set_xlabel("Average Price (₹)")
ax_scatter.set_ylabel("Average Rating")
ax_scatter.set_title("Brand Comparison: Price vs Rating")
st.pyplot(fig_scatter)

# ======================================================
# ✅ NEW CUSTOMER RECOMMENDATION — BEST BRANDS ONLY
# ======================================================
st.subheader("New Customer Recommendations")
st.success(f"Showing recommendations for: **{segment_type}**")

for item in purposes[selected_purpose]:
    item_df = cust_df[cust_df["Item"] == item]

    if item_df.empty:
        continue

    best_brands = (
        item_df.groupby("Brand")
        .agg(
            Avg_Rating=("Rating","mean"),
            Purchase_Count=("Brand","count")
        )
        .sort_values(by=["Avg_Rating","Purchase_Count"], ascending=False)
        .head(3)
        .index
        .tolist()
    )

    st.markdown(
        f"""
        <div style="
            background-color:#163f2a;
            padding:15px;
            border-radius:12px;
            margin-bottom:15px;
            font-size:16px;
            color:#3CFF7F;
        ">
            ✔ <b>{item}</b> — Best Brands: {", ".join(best_brands)}
        </div>
        """,
        unsafe_allow_html=True
    )

    # ---------------------------
# Best Alternatives
# ---------------------------
cust_df["ValueScore"] = cust_df["Rating"] / cust_df["Price"]

st.subheader("Best Alternatives (Cheap + Rating)")

for item in cust_df["Item"].unique():
    item_rows = cust_df[cust_df["Item"] == item]
    best_value = item_rows.sort_values("ValueScore", ascending=False).iloc[0]

    st.info(
        f"✅ {item}\n"
        f"- Best Brand: {best_value['Brand']}\n"
        f"- Price: ₹{best_value['Price']}\n"
        f"- Rating: {best_value['Rating']}"
    )


# ---------------------------
# Customer Satisfaction Pie Chart
# ---------------------------
st.subheader("Customer Satisfaction (Purpose-wise)")

satisfaction_map = {
    "Start fitness": {"Good":45,"Excellent":25,"Bad":10,"Average":7,"Poor":13},
    "Weight loss": {"Good":45,"Excellent":25,"Bad":10,"Average":7,"Poor":13},
    "Muscle gain": {"Good":33,"Excellent":40,"Bad":7,"Average":15,"Poor":5},
    "Travel": {"Good":55,"Excellent":30,"Bad":2,"Average":3,"Poor":10},
    "School": {"Good":75,"Excellent":10,"Bad":6,"Average":8,"Poor":1},
    "New baby": {"Good":62,"Excellent":22,"Bad":6,"Average":7,"Poor":3}
}

values = satisfaction_map[selected_purpose]

fig, ax = plt.subplots(figsize=(1.8,1.8))
ax.pie(
    values.values(),
    labels=values.keys(),
    autopct="%1.0f%%",
    startangle=140,
    textprops={"fontsize":6}
)
ax.axis("equal")
ax.set_title(f"{selected_purpose} – Customer Satisfaction")
st.pyplot(fig)

# ---------------------------
# Brand Improvement Trend
# ---------------------------
st.subheader("Brand Improvement Trend")

brand_feedback = cust_df.groupby("Brand")["Rating"].mean()
st.bar_chart(brand_feedback)