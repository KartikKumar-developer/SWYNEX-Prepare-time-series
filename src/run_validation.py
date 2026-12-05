from pathlib import Path
import tempfile
import pandas as pd
from prepare_time_series import prepare_time_series


def run_all_tests():
    results = []
    log_lines = []

    def log(msg: str):
        print(msg)
        log_lines.append(msg)

    log("=== SWYNEX Task 01: Time-Series Validation Suite ===\n")

    # T01: Normal input (supplied practice-data.csv)
    try:
        df_clean = prepare_time_series("data/raw/practice-data.csv", "data/processed/clean-series.csv")
        is_sorted = df_clean.equals(df_clean.sort_values(by=["sku", "date"]).reset_index(drop=True))
        gaps = int(df_clean["gap_detected"].sum())
        passed = (len(df_clean) == 160) and is_sorted and (gaps == 0)
        obs = f"Processed {len(df_clean)} rows; sorted_by_sku_date={is_sorted}; internal_gaps={gaps}"
        results.append({
            "test_id": "T01",
            "test_case": "Normal input",
            "expected": "160 rows sorted by (sku, date), 0 internal gaps, clean-series.csv saved",
            "observed": obs,
            "pass_fail": "PASS" if passed else "FAIL",
            "evidence": "data/processed/clean-series.csv & validation/test_logs.txt"
        })
        log(f"[T01 - Normal input] {'PASS' if passed else 'FAIL'} | {obs}")
    except Exception as e:
        log(f"[T01 - Normal input] FAIL | Unexpected error: {e}")

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)

        # T02: Missing or empty input (synthetic)
        empty_file = tmp / "synthetic_empty.csv"
        empty_file.write_text("date,sku,units,promotion\n", encoding="utf-8")
        try:
            prepare_time_series(empty_file)
            obs = "No error raised on empty input"
            passed = False
        except ValueError as e:
            obs = f"ValueError raised: {e}"
            passed = "empty" in str(e).lower()
        results.append({
            "test_id": "T02",
            "test_case": "Missing or empty input",
            "expected": "Raise ValueError for empty input without silent imputation",
            "observed": obs,
            "pass_fail": "PASS" if passed else "FAIL",
            "evidence": "validation/test_logs.txt (synthetic empty CSV)"
        })
        log(f"[T02 - Missing or empty input] {'PASS' if passed else 'FAIL'} | {obs}")

        # T03: Constraint violation (synthetic negative units)
        bad_file = tmp / "synthetic_constraint_violation.csv"
        bad_file.write_text(
            "date,sku,units,promotion\n"
            "2026-01-01,SKU-01,-5,0\n"
            "2026-01-02,SKU-01,20,1\n",
            encoding="utf-8"
        )
        try:
            prepare_time_series(bad_file)
            obs = "No error raised on negative units"
            passed = False
        except ValueError as e:
            obs = f"ValueError raised: {e}"
            passed = "negative" in str(e).lower()
        results.append({
            "test_id": "T03",
            "test_case": "Constraint violation",
            "expected": "Raise ValueError when units < 0",
            "observed": obs,
            "pass_fail": "PASS" if passed else "FAIL",
            "evidence": "validation/test_logs.txt (synthetic negative units CSV)"
        })
        log(f"[T03 - Constraint violation] {'PASS' if passed else 'FAIL'} | {obs}")

        # T04: Backward-looking gap detection (synthetic 2-day gap)
        gap_file = tmp / "synthetic_gap.csv"
        gap_file.write_text(
            "date,sku,units,promotion\n"
            "2026-01-04,SKU-01,25,0\n"
            "2026-01-01,SKU-01,20,0\n",
            encoding="utf-8"
        )
        df_gap = prepare_time_series(gap_file)
        gaps_found = int(df_gap["gap_detected"].sum())
        missing_days = int(df_gap["missing_days_before"].sum())
        passed = (gaps_found == 1) and (missing_days == 2)
        obs = f"Sorted dates; gap_detected={gaps_found}; missing_days_before={missing_days} (no future values used)"
        results.append({
            "test_id": "T04",
            "test_case": "Synthetic date gap detection",
            "expected": "Sort dates and flag 1 gap with 2 missing days using backward diff only",
            "observed": obs,
            "pass_fail": "PASS" if passed else "FAIL",
            "evidence": "validation/test_logs.txt (synthetic gap CSV)"
        })
        log(f"[T04 - Synthetic date gap detection] {'PASS' if passed else 'FAIL'} | {obs}")

    # Save updated validation-template.csv and test_logs.txt
    val_df = pd.DataFrame(results)
    val_df.to_csv("validation/validation-template.csv", index=False)

    log("\nSaved validation results to validation/validation-template.csv")
    Path("validation/test_logs.txt").write_text("\n".join(log_lines) + "\n", encoding="utf-8")
    print("Saved console log to validation/test_logs.txt")


if __name__ == "__main__":
    run_all_tests()