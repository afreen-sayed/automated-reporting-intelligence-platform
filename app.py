# app.py
# Run using: streamlit run app.py

import streamlit as st
import pandas as pd
import plotly.express as px

# ---------------------------------------------------
# PAGE SETTINGS
# ---------------------------------------------------
st.set_page_config(
    page_title="Retail MIS Reporting Portal",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Retail MIS Reporting & Automation Portal")
st.markdown("Upload your CSV or Excel file to generate dashboards instantly.")

# ---------------------------------------------------
# FILE UPLOADER
# ---------------------------------------------------
uploaded_file = st.file_uploader(
    "Upload CSV / Excel File",
    type=["csv", "xlsx"]
)

# ---------------------------------------------------
# MAIN LOGIC
# ---------------------------------------------------
if uploaded_file is not None:

    # ---------- READ FILE ----------
    try:
        if uploaded_file.name.endswith(".csv"):

            # For your semicolon dataset
            try:
                df = pd.read_csv(uploaded_file, sep=";", encoding="utf-8")
            except:
                uploaded_file.seek(0)
                df = pd.read_csv(uploaded_file, sep=";", encoding="latin1")

        else:
            df = pd.read_excel(uploaded_file)

        st.success("File Uploaded Successfully ✅")

    except Exception as e:
        st.error(f"Error reading file: {e}")
        st.stop()

    # ---------------------------------------------------
    # CLEAN DATA
    # ---------------------------------------------------
    df.columns = df.columns.str.strip()

    # Fix Age_Group weird symbols
    if "Age_Group" in df.columns:
        df["Age_Group"] = df["Age_Group"].astype(str)
        df["Age_Group"] = df["Age_Group"].str.replace("â€“", "-", regex=False)
        df["Age_Group"] = df["Age_Group"].str.replace("–", "-", regex=False)

    # Convert Date
    if "Date" in df.columns:
        df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

    # ---------------------------------------------------
    # SIDEBAR FILTERS
    # ---------------------------------------------------
    st.sidebar.header("🔍 Filters")

    # Category filter
    if "Product Category" in df.columns:
        category_options = sorted(df["Product Category"].dropna().unique())

        category = st.sidebar.multiselect(
            "Select Product Category",
            options=category_options,
            default=category_options
        )
    else:
        category = []

    # Gender filter
    if "Gender" in df.columns:
        gender_options = sorted(df["Gender"].dropna().unique())

        gender = st.sidebar.multiselect(
            "Select Gender",
            options=gender_options,
            default=gender_options
        )
    else:
        gender = []

    # ---------------------------------------------------
    # APPLY FILTERS
    # ---------------------------------------------------
    filtered_df = df.copy()

    if "Product Category" in df.columns:
        filtered_df = filtered_df[
            filtered_df["Product Category"].isin(category)
        ]

    if "Gender" in df.columns:
        filtered_df = filtered_df[
            filtered_df["Gender"].isin(gender)
        ]

    # ---------------------------------------------------
    # KPI SECTION
    # ---------------------------------------------------
    st.subheader("📌 Key Metrics")

    total_sales = (
        filtered_df["Total Amount"].sum()
        if "Total Amount" in filtered_df.columns else 0
    )

    total_orders = (
        filtered_df["Transaction ID"].nunique()
        if "Transaction ID" in filtered_df.columns else len(filtered_df)
    )

    total_qty = (
        filtered_df["Quantity"].sum()
        if "Quantity" in filtered_df.columns else 0
    )

    avg_bill = (
        filtered_df["Total Amount"].mean()
        if "Total Amount" in filtered_df.columns else 0
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("💰 Total Sales", f"₹{total_sales:,.0f}")
    col2.metric("🧾 Total Orders", total_orders)
    col3.metric("📦 Quantity Sold", total_qty)
    col4.metric("📈 Avg Bill", f"₹{avg_bill:,.0f}")

    # ---------------------------------------------------
    # SALES BY CATEGORY
    # ---------------------------------------------------
    if "Product Category" in filtered_df.columns and "Total Amount" in filtered_df.columns:

        st.subheader("📊 Sales by Category")

        cat_sales = filtered_df.groupby(
            "Product Category"
        )["Total Amount"].sum().reset_index()

        fig1 = px.bar(
            cat_sales,
            x="Product Category",
            y="Total Amount",
            color="Product Category",
            text_auto=True
        )

        st.plotly_chart(fig1, use_container_width=True)

    # ---------------------------------------------------
    # MONTHLY SALES TREND
    # ---------------------------------------------------
    if "Month" in filtered_df.columns and "Total Amount" in filtered_df.columns:

        st.subheader("📈 Monthly Sales Trend")

        month_sales = filtered_df.groupby(
            "Month"
        )["Total Amount"].sum().reset_index()

        fig2 = px.line(
            month_sales,
            x="Month",
            y="Total Amount",
            markers=True
        )

        st.plotly_chart(fig2, use_container_width=True)

    # ---------------------------------------------------
    # GENDER PURCHASE SHARE
    # ---------------------------------------------------
    if "Gender" in filtered_df.columns and "Total Amount" in filtered_df.columns:

        st.subheader("👥 Gender Purchase Share")

        gender_sales = filtered_df.groupby(
            "Gender"
        )["Total Amount"].sum().reset_index()

        fig3 = px.pie(
            gender_sales,
            names="Gender",
            values="Total Amount"
        )

        st.plotly_chart(fig3, use_container_width=True)

    # ---------------------------------------------------
    # AGE GROUP PERFORMANCE
    # ---------------------------------------------------
    if "Age_Group" in filtered_df.columns and "Total Amount" in filtered_df.columns:

        st.subheader("🎯 Age Group Performance")

        age_sales = filtered_df.groupby(
            "Age_Group"
        )["Total Amount"].sum().reset_index()

        fig4 = px.bar(
            age_sales,
            x="Age_Group",
            y="Total Amount",
            color="Age_Group"
        )

        st.plotly_chart(fig4, use_container_width=True)

    # ---------------------------------------------------
    # DATA TABLE
    # ---------------------------------------------------
    st.subheader("📄 Data Preview")
    st.dataframe(filtered_df)

    # ---------------------------------------------------
    # DOWNLOAD REPORT
    # ---------------------------------------------------
    csv = filtered_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="📥 Download MIS Report",
        data=csv,
        file_name="MIS_Report.csv",
        mime="text/csv"
    )

else:
    st.info("Please upload your CSV or Excel file.")