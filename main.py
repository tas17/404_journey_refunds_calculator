import pandas as pd

# TODO: use that url to auto fetch?
sheet_url = "https://docs.google.com/spreadsheets/d/1vQCdsnOGZ8ISPAYn8W75dKdQ4Cv6SncrpvfgBkyieiI/edit?gid=0#gid=0"


def calculate_journey_refunds_df(csv_file_path):
    """
    Calculate journey refunds based on the following logic:
    - For each journey (column), calculate mean Mc for non-Paris people with non-zero values
    - For each person's value v in that column, calculate max(0, v - Mc)
    """
    # Skip the first row if it's a header description and use the second row as column names
    df = pd.read_csv(csv_file_path, skiprows=1)

    # Set the first column as index (person names)
    df = df.set_index(df.columns[0])

    # Remove empty columns (those with all NaN or empty values)
    df = df.dropna(axis=1, how="all")
    df = df.loc[:, df.columns != ""]

    # Convert string numbers with commas to float
    for col in df.columns:
        df[col] = df[col].astype(str).str.replace(",", ".").replace("", "0")
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    # Create a copy for results
    refunds_df = df.copy()

    print("Main table:")
    print(df)
    print("\n" + "=" * 100 + "\n")

    # Process each journey (column)
    for column in df.columns:
        # Identify non-Paris people (those without "(PARIS)" in their name)
        non_paris_mask = ~df.index.str.contains(r"\(PARIS\)", case=False, na=False)

        # Get values for non-Paris people that are not 0
        non_paris_non_zero_values = df.loc[non_paris_mask, column]
        non_paris_non_zero_values = non_paris_non_zero_values[non_paris_non_zero_values != 0]
        print(non_paris_non_zero_values)

        # Calculate mean Mc for this journey
        if len(non_paris_non_zero_values) > 0:
            Mc = non_paris_non_zero_values.mean()
        else:
            Mc = 0

        print(f"Journey: {column}")
        print(
            f"  Non-Paris people with non-zero values: {non_paris_non_zero_values.index.tolist()}"
        )
        if len(non_paris_non_zero_values) > 0:
            print(f"  Their values: {non_paris_non_zero_values.tolist()}")
        print(f"  Mean (Mc): {Mc:.2f}")

        # Calculate refunds: max(0, v - Mc) for each person
        refunds_df[column] = df[column].apply(lambda v: max(0, v - Mc))

        # Paris people never get a refund, even if their value is above Mc
        refunds_df.loc[~non_paris_mask, column] = 0

        print("  Refunds calculated\n")

    return refunds_df.round(2)


def main():
    # Use the actual CSV file in the directory
    csv_file_path = "Couts_trajets_404B.csv"

    print("Calculating refunds from CSV file...\n")
    refunds_df = calculate_journey_refunds_df(csv_file_path)

    print("=" * 100)
    print("\nRefunds DataFrame:")
    print(refunds_df)

    # Transform the n lines m columns df into a n lines 2 columns df, the second columns containing the sum of all the others
    refunds_summary_df = refunds_df.copy()
    refunds_summary_df["Total Refund"] = refunds_summary_df.sum(axis=1)
    refunds_summary_df = refunds_summary_df[["Total Refund"]]
    print(refunds_summary_df)

    # Save to CSV
    refunds_df.to_csv("journey_refunds_calculated.csv")
    print("\nRefunds saved to 'journey_refunds_calculated.csv'")


if __name__ == "__main__":
    main()
