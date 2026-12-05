from pathlib import Path
import pandas as pd

REQUIRED_COLUMNS = ["date", "sku", "units", "promotion"]


def prepare_time_series(input_path: str | Path, output_path: str | Path | None = None) -> pd.DataFrame:
    """
    Validate, sort by (sku, date), and detect date gaps without using future values.
    Does not silently impute missing values.
    """
    df = pd.read_csv(input_path, dtype={"sku": str})

    # 1. Check schema
    missing_cols = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing_cols:
        raise ValueError(f"Missing required columns: {missing_cols}")

    # 2. Check for empty dataset
    if df.empty:
        raise ValueError("Input dataset is empty (0 rows).")

    # 3. Check for missing values (no silent imputation)
    null_counts = df[REQUIRED_COLUMNS].isnull().sum()
    cols_with_nulls = null_counts[null_counts > 0].to_dict()
    if cols_with_nulls:
        raise ValueError(f"Missing values detected (no silent imputation allowed): {cols_with_nulls}")

    # 4. Parse and validate ISO dates
    parsed_dates = pd.to_datetime(df["date"], format="%Y-%m-%d", errors="coerce")
    if parsed_dates.isnull().any():
        bad_rows = df.index[parsed_dates.isnull()].tolist()
        raise ValueError(f"Invalid ISO date format at row indices: {bad_rows}")
    df["date"] = parsed_dates

    # 5. Validate domain constraints
    if (df["units"] < 0).any():
        raise ValueError("Constraint violation: 'units' contains negative values.")

    if not df["promotion"].isin([0, 1]).all():
        raise ValueError("Constraint violation: 'promotion' must only contain 0 or 1.")

    if df.duplicated(subset=["sku", "date"]).any():
        raise ValueError("Constraint violation: duplicate (sku, date) records found.")

    # 6. Sort strictly by SKU, then date ascending
    df = df.sort_values(by=["sku", "date"], ascending=[True, True]).reset_index(drop=True)

    # 7. Backward-looking gap detection (strictly no future values used)
    df["days_since_prev"] = df.groupby("sku")["date"].diff().dt.days
    df["gap_detected"] = df["days_since_prev"] > 1
    df["missing_days_before"] = (df["days_since_prev"] - 1).where(df["gap_detected"], 0).astype(int)

    # Format date back to clean ISO string for CSV output
    df["date"] = df["date"].dt.strftime("%Y-%m-%d")

    if output_path is not None:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(output_path, index=False)

    return df


if __name__ == "__main__":
    raw_file = Path("data/raw/practice-data.csv")
    clean_file = Path("data/processed/clean-series.csv")

    clean_df = prepare_time_series(raw_file, clean_file)

    print("Time-series preparation completed successfully.")
    print(f"Total rows processed: {len(clean_df)}")
    print(f"SKUs found: {clean_df['sku'].unique().tolist()}")
    print(f"Total internal gaps detected: {int(clean_df['gap_detected'].sum())}")
    print(f"Clean series saved to: {clean_file}")