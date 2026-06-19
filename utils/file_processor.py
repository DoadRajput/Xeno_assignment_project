import pandas as pd


def get_clean_dataframe(df, all_errors):

    invalid_rows = set()

    for error in all_errors:
        invalid_rows.add(error["Row"] - 1)

    clean_df = df.copy()

    if invalid_rows:
        clean_df = clean_df.drop(
            index=list(invalid_rows)
        )

    return clean_df,invalid_rows


def split_dataframe(df, chunk_size=5000):

    chunks = []

    for i in range(0, len(df), chunk_size):

        chunks.append(
            df.iloc[i:i + chunk_size]
        )

    return chunks