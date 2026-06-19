import pandas as pd
from utils.phone_validator import validate_phone
from utils.config import allowed_payment_modes


def validate_phones(df):

    phone_errors = []

    for index, row in df.iterrows():

        country = str(row["country"]).strip()

        valid, msg = validate_phone(
            row["phone"],
            country
        )

        if not valid:

            phone_errors.append({
                "Row": index + 1,
                "Country": country,
                "Phone": row["phone"],
                "Error": msg
            })

    return phone_errors


def validate_payments(df):

    payment_errors = []

    for index, row in df.iterrows():

        payment_mode = str(
            row["payment_mode"]
        ).strip().upper()

        if payment_mode not in allowed_payment_modes:

            payment_errors.append({
                "Row": index + 1,
                "Payment Mode": payment_mode,
                "Error": "Invalid Payment Mode"
            })

    return payment_errors


def validate_amounts(df):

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

    return amount_errors


def validate_dates(df):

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

    return date_errors


def validate_products(df):

    product_errors = []

    if "quantity" not in df.columns:
        return product_errors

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

    return product_errors