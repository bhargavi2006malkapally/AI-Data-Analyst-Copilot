
import streamlit as st
import pandas as pd
import sqlite3
import os

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="AI Data Analyst Copilot",
    page_icon="📊",
    layout="wide"
)

st.title("📊 AI Data Analyst Copilot")
st.write("Upload your business dataset to analyze your sales.")

# ==========================================
# 2. FILE UPLOAD
# ==========================================

uploaded_file = st.file_uploader(
    "Upload your CSV file",
    type=["csv"]
)

if uploaded_file is None:
    st.info("Please upload a CSV file to begin.")

else:

    try:

        raw_df = pd.read_csv(uploaded_file)

        if raw_df.empty:
            st.warning("The uploaded CSV is empty.")

        else:

            # ==========================================
            # 3. DATASET INFORMATION
            # ==========================================

            st.subheader("Dataset Preview")
            st.dataframe(raw_df, use_container_width=True)

            st.subheader("Dataset Information")

            col1, col2 = st.columns(2)

            col1.metric("Total Rows", raw_df.shape[0])
            col2.metric("Total Columns", raw_df.shape[1])

            # ==========================================
            # 4. DATA QUALITY REPORT
            # ==========================================

            st.subheader("Data Quality Report")

            missing_values = raw_df.isnull().sum()
            duplicate_count = raw_df.duplicated().sum()

            col1, col2 = st.columns(2)

            col1.metric(
                "Total Missing Values",
                int(missing_values.sum())
            )

            col2.metric(
                "Duplicate Rows",
                int(duplicate_count)
            )

            st.write("Missing Values by Column")
            st.dataframe(missing_values)

            # ==========================================
            # 5. REQUIRED COLUMN VALIDATION
            # ==========================================

            required_columns = [
                "Product",
                "Quantity",
                "Unit_Price",
                "Discount_Percent",
                "Region",
                "Sales_Channel"
            ]

            missing_columns = [
                col for col in required_columns
                if col not in raw_df.columns
            ]

            if missing_columns:

                st.error(
                    f"Missing required columns: {missing_columns}"
                )

            else:

                # ==========================================
                # 6. DATA CLEANING
                # ==========================================

                st.subheader("Data Cleaning")

                apply_cleaning = st.checkbox(
                    "Apply automatic data cleaning"
                )

                df = raw_df.copy()

                numeric_columns = [
                    "Quantity",
                    "Unit_Price",
                    "Discount_Percent"
                ]

                for column in numeric_columns:
                    df[column] = pd.to_numeric(
                        df[column],
                        errors="coerce"
                    )

                if apply_cleaning:

                    df = df.drop_duplicates().copy()

                    for column in numeric_columns:

                        median_value = df[column].median()

                        if pd.isna(median_value):
                            median_value = 0

                        df[column] = df[column].fillna(
                            median_value
                        )

                    categorical_columns = [
                        "Product",
                        "Region",
                        "Sales_Channel"
                    ]

                    for column in categorical_columns:

                        if df[column].isnull().any():

                            mode_values = df[column].mode()

                            if not mode_values.empty:
                                fill_value = mode_values.iloc[0]
                            else:
                                fill_value = "Unknown"

                            df[column] = df[column].fillna(
                                fill_value
                            )

                    st.success("Data cleaning completed!")

                st.write("Processed Dataset")
                st.dataframe(df, use_container_width=True)

                st.write("Remaining Missing Values")
                st.dataframe(df.isnull().sum())

                # ==========================================
                # 7. REVENUE CALCULATION
                # ==========================================

                st.subheader("Business Analysis")

                df["Gross_Revenue"] = (
                    df["Quantity"] * df["Unit_Price"]
                )

                df["Discount_Amount"] = (
                    df["Gross_Revenue"]
                    * df["Discount_Percent"] / 100
                )

                df["Net_Revenue"] = (
                    df["Gross_Revenue"]
                    - df["Discount_Amount"]
                )

                st.success("Revenue calculated successfully!")

                # ==========================================
                # 8. KPI CARDS
                # ==========================================

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Total Gross Revenue",
                    f"₹{df['Gross_Revenue'].sum():,.0f}"
                )

                col2.metric(
                    "Total Net Revenue",
                    f"₹{df['Net_Revenue'].sum():,.0f}"
                )

                col3.metric(
                    "Total Units Sold",
                    f"{df['Quantity'].sum():,.0f}"
                )

                # ==========================================
                # 9. PRODUCT ANALYSIS
                # ==========================================

                st.subheader("Product Revenue Analysis")

                product_revenue = (
                    df.groupby("Product")["Net_Revenue"].sum()
                )

                if not product_revenue.empty:
                    st.bar_chart(product_revenue)

                # ==========================================
                # 10. REGIONAL ANALYSIS
                # ==========================================

                st.subheader("Regional Sales Analysis")

                region_revenue = (
                    df.groupby("Region")["Net_Revenue"].sum()
                )

                if not region_revenue.empty:

                    st.bar_chart(region_revenue)

                    st.success(
                        f"Highest Revenue Region: "
                        f"{region_revenue.idxmax()} "
                        f"(₹{region_revenue.max():,.0f})"
                    )

                # ==========================================
                # 11. INTERACTIVE FILTERS
                # ==========================================

                st.subheader("Interactive Sales Filters")

                col1, col2, col3 = st.columns(3)

                with col1:
                    selected_region = st.selectbox(
                        "Select Region",
                        ["All Regions"] +
                        sorted(
                            df["Region"].dropna().unique().tolist()
                        )
                    )

                with col2:
                    selected_product = st.selectbox(
                        "Select Product",
                        ["All Products"] +
                        sorted(
                            df["Product"].dropna().unique().tolist()
                        )
                    )

                with col3:
                    selected_channel = st.selectbox(
                        "Select Sales Channel",
                        ["All Channels"] +
                        sorted(
                            df["Sales_Channel"].dropna().unique().tolist()
                        )
                    )

                filtered_df = df.copy()

                if selected_region != "All Regions":
                    filtered_df = filtered_df[
                        filtered_df["Region"] == selected_region
                    ]

                if selected_product != "All Products":
                    filtered_df = filtered_df[
                        filtered_df["Product"] == selected_product
                    ]

                if selected_channel != "All Channels":
                    filtered_df = filtered_df[
                        filtered_df["Sales_Channel"] == selected_channel
                    ]

                st.subheader("Filtered Sales Results")

                st.dataframe(
                    filtered_df,
                    use_container_width=True
                )

                col1, col2 = st.columns(2)

                col1.metric(
                    "Filtered Net Revenue",
                    f"₹{filtered_df['Net_Revenue'].sum():,.0f}"
                )

                col2.metric(
                    "Filtered Orders",
                    filtered_df.shape[0]
                )

                # ==========================================
                # 12. BUSINESS INSIGHTS
                # ==========================================

                st.subheader("Business Insights")

                if not df.empty:

                    product_quantity = (
                        df.groupby("Product")["Quantity"].sum()
                    )

                    channel_sales = (
                        df.groupby("Sales_Channel")["Quantity"].sum()
                    )

                    st.write(
                        "Best-Selling Product:",
                        product_quantity.idxmax()
                    )

                    st.write(
                        "Highest Revenue Product:",
                        product_revenue.idxmax()
                    )

                    st.write(
                        "Best Revenue Region:",
                        region_revenue.idxmax()
                    )

                    st.write(
                        "Most Popular Sales Channel:",
                        channel_sales.idxmax()
                    )

                # ==========================================
                # 13. DOWNLOAD ANALYZED DATA
                # ==========================================

                st.subheader("Download Your Analysis")

                csv_data = df.to_csv(
                    index=False
                ).encode("utf-8")

                st.download_button(
                    label="Download Analyzed Dataset",
                    data=csv_data,
                    file_name="analyzed_sales_data.csv",
                    mime="text/csv"
                )

                # ==========================================
                # 14. SQLITE DATABASE
                # ==========================================

                st.subheader("SQL Database Integration")

                db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sales_data.db")
                conn = sqlite3.connect(db_path)

                try:

                    df.to_sql(
                        "sales",
                        conn,
                        if_exists="replace",
                        index=False
                    )

                    st.success(
                        "Data successfully saved to SQLite!"
                    )

                    sql_result = pd.read_sql_query(
                        "SELECT * FROM sales LIMIT 5",
                        conn
                    )

                    st.write("First 5 Records Retrieved Using SQL")

                    st.dataframe(
                        sql_result,
                        use_container_width=True
                    )

                finally:
                    conn.close()

               
                # ==========================================
                # 15. INTERACTIVE SQL QUERY EDITOR
                # ==========================================

                st.subheader("Write Your Own SQL Queries")

                user_query = st.text_area(
                    "Enter your SQL query",
                    value="SELECT * FROM sales LIMIT 10",
                    height=120
                )

                if st.button("Run SQL Query"):

                    query_conn = sqlite3.connect("sales_data.db")

                    try:
                        cursor = query_conn.cursor()
                        cursor.execute(user_query)

                        if cursor.description:
                            result = pd.DataFrame(
                                cursor.fetchall(),
                                columns=[
                                    column[0]
                                    for column in cursor.description
                                ]
                            )

                            st.success("SQL query executed successfully!")
                            st.dataframe(
                                result,
                                use_container_width=True
                            )

                        else:
                            query_conn.commit()
                            st.success("SQL command executed successfully!")

                    except Exception as error:
                        query_conn.rollback()
                        st.error(f"SQL Error: {error}")

                    finally:
                        query_conn.close()


                    

    except Exception as error:

        st.error(f"An error occurred: {error}")
