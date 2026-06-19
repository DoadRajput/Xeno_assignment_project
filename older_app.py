import streamlit as st
import pandas as pd

country_rules = {
    "India": {
        "length": 10,
        "starts_with": ["6", "7", "8", "9"],
        "country_code": "91"
    },

    "Singapore": {
        "length": 8,
        "starts_with": ["8", "9"],
        "country_code": "65"
    },

    "USA": {
        "length": 10,
        "starts_with": None,
        "country_code": "1"
    },

    "Canada": {
        "length": 10,
        "starts_with": None,
        "country_code": "1"
    },

    "Australia": {
        "length": 9,
        "starts_with": ["4"],
        "country_code": "61"
    },

    "UK": {
        "length": 10,
        "starts_with": None,
        "country_code": "44"
    }
}

allowed_payment_modes = [
    "UPI",
    "CARD",
    "CASH",
    "NETBANKING"
]

st.set_page_config(
    page_title="Xeno Transaction Validator",
    page_icon="📊",
    layout="wide"
)
# ===== Phone Validation Function =====

def validate_phone(phone, country):

    # Missing value
    if pd.isna(phone):
        return False, "Missing Phone Number"

    phone = str(phone).strip()

    # Remove common separators
    phone = phone.replace(" ", "")
    phone = phone.replace("-", "")
    phone = phone.replace("(", "")
    phone = phone.replace(")", "")
    phone = phone.replace("+", "")

    # Country check
    if country not in country_rules:
        return False, "Unsupported Country"

    rule = country_rules[country]

    # Remove country code if present
    country_code = rule["country_code"]

    if phone.startswith(country_code):
        phone = phone[len(country_code):]

    # Numeric check
    if not phone.isdigit():
        return False, "Phone Contains Non-Numeric Characters"

    # Length check
    if len(phone) != rule["length"]:
        return False, "Invalid Phone Length"

    # Same digit repeated
    if len(set(phone)) == 1:
        return False, "Repeated Digit Pattern"

    # Common fake numbers
    fake_numbers = [
        "0123456789",
        "1234567890",
        "9876543210",
        "0000000000",
        "1111111111",
        "2222222222",
        "3333333333",
        "4444444444",
        "5555555555",
        "6666666666",
        "7777777777",
        "8888888888",
        "9999999999"
    ]

    if phone in fake_numbers:
        return False, "Known Fake Phone Number"

    # Country-specific starting digit check
    if rule["starts_with"] is not None:

        if phone[0] not in rule["starts_with"]:
            return False, "Invalid Starting Digit"

    return True, "Valid"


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

    st.subheader("Duplicate Order ID Check")

    duplicate_order_ids = df[
        df["order_id"].duplicated(keep=False)
    ]

    if len(duplicate_order_ids) > 0:
        st.warning(
            f"{len(duplicate_order_ids)} rows contain duplicate order IDs"
        )
        st.dataframe(duplicate_order_ids)
    else:
        st.success("No duplicate order IDs found")    

    # ==========================
    # Phone Validation
    # ==========================

    st.subheader("Phone Number Validation")

    phone_errors = []

    for index, row in df.iterrows():

        country = str(row["country"]).strip()

        is_valid, message = validate_phone(
                row["phone"],
                country
            )

        if not is_valid:

            phone_errors.append({
                "Row": index + 1,
                "Country": country,
                "Phone": row["phone"],
                "Error": message
            })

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

    payment_errors = []

    allowed_modes = [
        "UPI",
        "CARD",
        "CASH",
        "NETBANKING"
    ]

    for index, row in df.iterrows():

        payment_mode = str(row["payment_mode"]).strip().upper()

        if payment_mode not in allowed_modes:

            payment_errors.append({
                "Row": index + 1,
                "Payment Mode": payment_mode,
                "Error": "Invalid Payment Mode"
            })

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

    amount_errors = []

    for index, row in df.iterrows():

        try:

            amount = float(row["amount"])

            if amount <= 0:

                amount_errors.append({
                    "Row": index + 1,
                    "Amount": amount,
                    "Error": "Amount must be greater than 0"
                })

        except:

            amount_errors.append({
                "Row": index + 1,
                "Amount": row["amount"],
                "Error": "Invalid Amount"
            })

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

    date_errors = []

    for index, row in df.iterrows():

        try:
            pd.to_datetime(row["date"])

        except:

            date_errors.append({
                "Row": index + 1,
                "Date": row["date"],
                "Error": "Invalid Date"
            })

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

    product_errors = []

    if "quantity" in df.columns:

        for index, row in df.iterrows():

            try:

                if float(row["quantity"]) <= 0:

                    product_errors.append({
                        "Row": index + 1,
                        "Error": "Invalid Quantity"
                    })

            except:

                product_errors.append({
                    "Row": index + 1,
                    "Error": "Invalid Quantity"
                })

    if product_errors:

        st.warning(f"{len(product_errors)} product errors found")

        st.dataframe(pd.DataFrame(product_errors))

    # ==========================
    # Combined Error Report
    # ==========================

    all_errors = []

    all_errors.extend(phone_errors)
    all_errors.extend(payment_errors)
    all_errors.extend(amount_errors)
    all_errors.extend(date_errors)
    all_errors.extend(product_errors)

    invalid_rows = set()

    for error in all_errors:
        invalid_rows.add(error["Row"] - 1)

    clean_df = df.copy()

    if invalid_rows:
        clean_df = clean_df.drop(index=list(invalid_rows))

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

    st.subheader("Large File Splitter")

    chunk_size = 5000

    if len(clean_df) > chunk_size:

        st.info("Large file detected. Splitting into chunks...")

        for i in range(0, len(clean_df), chunk_size):

            chunk = clean_df.iloc[i:i + chunk_size]

            st.download_button(
                label=f"Download Part {i // chunk_size + 1}",
                data=chunk.to_csv(index=False),
                file_name=f"part_{i // chunk_size + 1}.csv",
                mime="text/csv"
            )

    else:
        st.success("File size is within limit. Splitting not required.")