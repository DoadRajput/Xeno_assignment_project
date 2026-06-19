import streamlit as st
import pandas as pd

from utils.validators import (
    validate_phones,
    validate_payments,
    validate_amounts,
    validate_dates,
    validate_products
)

from utils.file_processor import (
    get_clean_dataframe,
    split_dataframe
)


st.set_page_config(
    page_title="Xeno Transaction Validator",
    page_icon="📊",
    layout="wide"
)

st.title("Xeno Transaction Validator")

with st.expander("Validation Rules"):

    st.write("### Phone Validation")
    st.write("- India: 10 digits, starts with 6/7/8/9")
    st.write("- Singapore: 8 digits, starts with 8/9")
    st.write("- USA: 10 digits")
    st.write("- Canada: 10 digits")
    st.write("- Australia: 9 digits, starts with 4")
    st.write("- UK: 10 digits")

    st.write("### Payment Modes")
    st.write("- UPI")
    st.write("- CARD")
    st.write("- CASH")
    st.write("- NETBANKING")

    st.write("### Amount")
    st.write("- Must be greater than 0")

st.markdown("""
This application validates transaction datasets and identifies:

- Missing Values
- Duplicate Records
- Invalid Phone Numbers
- Invalid Payment Modes
- Invalid Amounts
- Invalid Dates

It also generates a cleaned dataset for download.
""")

uploaded_file = st.file_uploader(
    "Upload Transaction CSV",
    type=["csv"]
)


if uploaded_file is not None:

    df = pd.read_csv(uploaded_file, dtype={"phone": str})
    required_columns = [
        "order_id",
        "phone",
        "country",
        "payment_mode",
        "amount",
        "date"
    ]

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        st.error(
            f"Missing required columns: {', '.join(missing_columns)}"
        )
        st.stop()

    st.success("File uploaded successfully!")

    # ==========================
    # Dataset Preview
    # ==========================

    st.subheader("Dataset Preview")
    st.dataframe(df.head())

    # ==========================
    # Dataset Summary
    # ==========================

    total_rows = len(df)
    total_columns = len(df.columns)
    missing_values = df.isnull().sum().sum()
    duplicate_count = df.duplicated().sum()

    st.subheader("Dataset Summary")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Rows", total_rows)
    col2.metric("Columns", total_columns)
    col3.metric("Missing Values", missing_values)
    col4.metric("Duplicate Rows", duplicate_count)

    # ==========================
    # Missing Value Analysis
    # ==========================

    st.subheader("Missing Value Analysis")

    missing_rows_df = df[df.isnull().any(axis=1)]

    if len(missing_rows_df) > 0:
        st.warning(f"{len(missing_rows_df)} rows contain missing values")
        st.dataframe(missing_rows_df)
    else:
        st.success("No missing values found")

    # ==========================
    # Duplicate Analysis
    # ==========================

    st.subheader("Duplicate Row Analysis")

    duplicate_rows_df = df[df.duplicated()]

    if len(duplicate_rows_df) > 0:
        st.warning(f"{len(duplicate_rows_df)} duplicate rows found")
        st.dataframe(duplicate_rows_df)
    else:
        st.success("No duplicate rows found")

    # ==========================
    # Duplicate Order ID Check
    # ==========================

    # st.subheader("Duplicate Order ID Check")

    # duplicate_order_ids = df[
    #     df["order_id"].duplicated(keep=False)
    # ]

    # if len(duplicate_order_ids) > 0:
    #     st.warning(
    #         f"{len(duplicate_order_ids)} rows contain duplicate order IDs"
    #     )
    #     st.dataframe(duplicate_order_ids)
    # else:
    #     st.success("No duplicate order IDs found")    

    # ==========================
    # Phone Validation
    # ==========================

    st.subheader("Phone Number Validation")

    phone_errors = validate_phones(df)

    if phone_errors:

        phone_error_df = pd.DataFrame(phone_errors)

        st.warning(f"{len(phone_error_df)} invalid phone numbers found")
        st.dataframe(phone_error_df)

    else:
        st.success("All phone numbers are valid")

    # ==========================
    # Payment Validation
    # ==========================

    st.subheader("Payment Mode Validation")

    payment_errors = validate_payments(df)

    if payment_errors:

        payment_error_df = pd.DataFrame(payment_errors)

        st.warning(f"{len(payment_error_df)} invalid payment modes found")
        st.dataframe(payment_error_df)

    else:
        st.success("All payment modes are valid")

    # ==========================
    # Amount Validation
    # ==========================

    st.subheader("Amount Validation")

    amount_errors = validate_amounts(df)

    if amount_errors:

        amount_error_df = pd.DataFrame(amount_errors)

        st.warning(f"{len(amount_error_df)} amount issues found")
        st.dataframe(amount_error_df)

    else:
        st.success("All amounts are valid")

    # ==========================
    # Date Validation
    # ==========================

    st.subheader("Date Validation")

    date_errors = validate_dates(df)

    if date_errors:

        date_error_df = pd.DataFrame(date_errors)

        st.warning(f"{len(date_error_df)} invalid dates found")
        st.dataframe(date_error_df)

    else:
        st.success("All dates are valid")

    # ==========================
    # Product Validation
    # ==========================

    st.subheader("Product Validation")

    product_errors = validate_products(df)

    if product_errors:

        st.warning(f"{len(product_errors)} product errors found")

        st.dataframe(pd.DataFrame(product_errors))

    # ==========================
    # Combined Error Report
    # ==========================

    all_errors = (
        phone_errors +
        payment_errors +
        amount_errors +
        date_errors +
        product_errors
    )

    clean_df,invalid_rows = get_clean_dataframe(
        df,
        all_errors
    )

    # ==========================
    # Validation Summary
    # ==========================

    st.subheader("Validation Summary")

    valid_rows = len(clean_df)

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Rows", total_rows)
    col2.metric("Valid Rows", valid_rows)
    col3.metric("Invalid Rows", len(invalid_rows))

    summary_df = pd.DataFrame({
        "Error Type": [
            "Phone Errors",
            "Payment Errors",
            "Amount Errors",
            "Date Errors"
        ],
        "Count": [
            len(phone_errors),
            len(payment_errors),
            len(amount_errors),
            len(date_errors)
        ]
    })

    st.dataframe(summary_df)

    if len(df) > 0:
        quality_score = (
            len(clean_df) / len(df)
        ) * 100
    else:
        quality_score = 0

    st.metric(
        "Data Quality Score",
        f"{quality_score:.2f}%"
    )

    # ==========================
    # Final Error Report
    # ==========================

    st.subheader("Final Error Report")

    if all_errors:

        error_df = pd.DataFrame(all_errors)

        st.error(f"Total Errors Found: {len(error_df)}")

        st.dataframe(error_df)

    else:
        st.success("No validation errors found")

    # ==========================
    # Final Error Report
    # ==========================

    if all_errors:

        error_csv = error_df.to_csv(index=False)

        st.download_button(
            label="Download Error Report",
            data=error_csv,
            file_name="error_report.csv",
            mime="text/csv"
        )

    # ==========================
    # Clean Dataset
    # ==========================

    st.subheader("Clean Dataset")

    st.write(f"Valid Rows: {len(clean_df)}")

    st.dataframe(clean_df.head())

    # ==========================
    # Download Clean CSV
    # ==========================

    csv = clean_df.to_csv(index=False)

    st.download_button(
        label="Download Clean CSV",
        data=csv,
        file_name="clean_transactions.csv",
        mime="text/csv"
    )

    # ==========================
    # File Splitter
    # ==========================


    chunks = split_dataframe(clean_df)

    if len(chunks) > 1:

        st.subheader("Large File Splitter")
        for i, chunk in enumerate(chunks):

            st.download_button(
                label=f"Download Part {i+1}",
                data=chunk.to_csv(index=False),
                file_name=f"part_{i+1}.csv",
                mime="text/csv"
            )
    # else:
    #     st.success("File size is within limit. Splitting not required.")