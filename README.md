# SWYNEX-Prepare-time-series

**Project:** Demand Forecasting (Simulated) — Task 01: Prepare Time Series  
**Program:** SWYNEX ML Engineer Internship  
**Data Notice:** All input and test datasets in this repository are **synthetic** practice data. No real customer, student, or production records are used.

---

## Objective
Sort daily demand records by `sku` and `date` ascending, and detect date gaps strictly without using future values (no lookahead or silent imputation).

---

## Repository Structure
```text
SWYNEX-Prepare-time-series/
├── data/
│   ├── raw/
│   │   ├── practice-data.csv        # Original supplied synthetic input (160 rows, untouched)
│   │   └── data-dictionary.csv      # Field definitions and units
│   └── processed/
│       └── clean-series.csv         # Sorted, gap-checked output series
├── src/
│   ├── prepare_time_series.py       # Core preparation and backward-looking gap detection script
│   └── run_validation.py            # Automated validation test suite (T01–T04)
├── validation/
│   ├── validation-template.csv      # Recorded expected vs. observed test results
│   └── test_logs.txt                # Console evidence log from running the test suite
├── .gitignore
└── README.md
```

---

## Tools & Setup
- **Language:** Python 3.13
- **Library:** `pandas`

### How to Reproduce
1. Install `pandas`:
   ```bash
   python -m pip install pandas
   ```
2. Generate the clean time series:
   ```bash
   python src/prepare_time_series.py
   ```
3. Run the validation suite:
   ```bash
   python src/run_validation.py
   ```

---

## Workflow (Original to Output)
1. **Schema & Input Check:** Verifies required columns (`date`, `sku`, `units`, `promotion`), preserves `sku` as text, and rejects empty files or missing values without silent imputation.
2. **Constraint Validation:** Enforces strict ISO date format (`YYYY-MM-DD`), non-negative `units`, binary `promotion` (`0` or `1`), and unique `(sku, date)` pairs.
3. **Sorting:** Sorts records strictly by `sku` ascending, then `date` ascending.
4. **Backward-Looking Gap Detection:** Computes `days_since_prev` per SKU using `date.diff().dt.days`. Any difference greater than `1` sets `gap_detected = True` and records `missing_days_before` without referencing future rows.
5. **Export:** Writes the prepared dataset to `data/processed/clean-series.csv`.

---

## Assumptions & Decisions
- **Daily Frequency:** Each SKU is expected to have daily observations.
- **No Silent Imputation:** Missing values or empty datasets raise explicit `ValueError` exceptions instead of being filled silently.
- **No Future Leakage:** Gap detection uses only past/current timestamps (`diff()`), never future values or backward-filling.
- **Trailing Coverage Difference:** In `practice-data.csv`, `SKU-01` spans `2026-01-01` to `2026-02-23` (54 days), while `SKU-02` and `SKU-03` span `2026-01-01` to `2026-02-22` (53 days). Because there are 0 internal gaps and no future dates are assumed, trailing dates are preserved as-is rather than imputed.

---

## Validation Summary
All tests were executed via `python src/run_validation.py` and logged in `validation/validation-template.csv` and `validation/test_logs.txt`:

| Test ID | Test Case | Expected | Observed | Result |
| :--- | :--- | :--- | :--- | :--- |
| **T01** | Normal input | 160 rows sorted by `(sku, date)`, 0 internal gaps, `clean-series.csv` saved | 160 rows processed; `sorted_by_sku_date=True`; `internal_gaps=0` | PASS |
| **T02** | Missing or empty input | Raise `ValueError` for empty input without silent imputation | `ValueError: Input dataset is empty (0 rows).` | PASS |
| **T03** | Constraint violation | Raise `ValueError` when `units < 0` | `ValueError: Constraint violation: 'units' contains negative values.` | PASS |
| **T04** | Synthetic date gap detection | Sort dates and flag 1 gap with 2 missing days using backward diff only | Sorted dates; `gap_detected=1`; `missing_days_before=2` | PASS |

---

## Limitations
- The supplied dataset is small (160 synthetic rows across 3 SKUs) and does not include external calendar/holiday features.
- This task covers time-series preparation and validation only; demand forecasting model training and evaluation are out of scope for Task 01.