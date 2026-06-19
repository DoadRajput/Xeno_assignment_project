import pandas as pd
from utils.config import country_rules


def validate_phone(phone, country):

    if pd.isna(phone):
        return False, "Missing Phone Number"

    phone = str(phone).strip()

    phone = phone.replace(" ", "")
    phone = phone.replace("-", "")
    phone = phone.replace("(", "")
    phone = phone.replace(")", "")
    phone = phone.replace("+", "")

    if country not in country_rules:
        return False, "Unsupported Country"

    rule = country_rules[country]

    country_code = rule["country_code"]

    if phone.startswith(country_code):
        phone = phone[len(country_code):]

    if not phone.isdigit():
        return False, "Phone Contains Non-Numeric Characters"

    if len(phone) != rule["length"]:
        return False, "Invalid Phone Length"

    if len(set(phone)) == 1:
        return False, "Repeated Digit Pattern"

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

    if rule["starts_with"]:

        if phone[0] not in rule["starts_with"]:
            return False, "Invalid Starting Digit"

    return True, "Valid"