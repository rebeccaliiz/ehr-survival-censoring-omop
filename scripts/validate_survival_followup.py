"""
validate_survival_followup.py

Validation code for the EHR Survival Censoring OMOP Skill.

This script checks whether a derived survival follow-up dataset is internally
consistent and whether censoring patterns should be flagged for researcher review.

The validation logic is intentionally transparent and reviewable.
"""

from __future__ import annotations

from typing import Any, Dict, Iterable, Optional

import pandas as pd


REQUIRED_COLUMNS = [
    "person_id",
    "index_date",
    "followup_end_date",
    "days_followup",
    "event_indicator",
    "censoring_reason",
]


def _require_columns(df: pd.DataFrame, required: Iterable[str], table_name: str) -> list[str]:
    """Return a list of missing required columns."""
    return [col for col in required if col not in df.columns]


def _coerce_date_columns(df: pd.DataFrame, columns: Iterable[str]) -> pd.DataFrame:
    """Return a copy of df with selected columns converted to datetime."""
    out = df.copy()
    for col in columns:
        if col in out.columns:
            out[col] = pd.to_datetime(out[col], errors="coerce")
    return out


def validate_survival_followup(
    followup: pd.DataFrame,
    group_col: Optional[str] = "exposure_group",
) -> Dict[str, Any]:
    """
    Validate a derived survival follow-up dataset.

    Parameters
    ----------
    followup:
        DataFrame produced by derive_survival_followup.py.

    group_col:
        Optional column used to summarize censoring rates by exposure or subgroup.

    Returns
    -------
    Dictionary with:
        errors
        warnings
        summary
        censoring_reason_counts
        group_summary
    """
    errors: list[str] = []
    warnings: list[str] = []

    missing = _require_columns(followup, REQUIRED_COLUMNS, "followup")
    if missing:
        errors.append(f"Missing required columns: {missing}")
        return {
            "errors": errors,
            "warnings": warnings,
            "summary": {},
            "censoring_reason_counts": {},
            "group_summary": None,
        }

    df = _coerce_date_columns(
        followup,
        [
            "index_date",
            "event_date",
            "death_date",
            "last_activity_date",
            "competing_event_date",
            "censor_date",
            "followup_end_date",
        ],
    )

    # Check one row per person.
    duplicate_persons = df["person_id"].duplicated().sum()
    if duplicate_persons > 0:
        errors.append(f"Found {duplicate_persons} duplicate person_id rows.")

    # Missing key dates.
    missing_index = df["index_date"].isna().sum()
    if missing_index > 0:
        errors.append(f"{missing_index} rows have missing index_date.")

    missing_followup_end = df["followup_end_date"].isna().sum()
    if missing_followup_end > 0:
        errors.append(f"{missing_followup_end} rows have missing followup_end_date.")

    # Follow-up end before index.
    invalid_followup_order = (
        df["followup_end_date"].notna()
        & df["index_date"].notna()
        & (df["followup_end_date"] < df["index_date"])
    )
    if invalid_followup_order.any():
        errors.append(
            f"{invalid_followup_order.sum()} rows have followup_end_date before index_date."
        )

    # Negative follow-up time.
    if "days_followup" in df.columns:
        negative_followup = pd.to_numeric(df["days_followup"], errors="coerce") < 0
        if negative_followup.any():
            errors.append(f"{negative_followup.sum()} rows have negative days_followup.")

    # Event indicator must be 0 or 1.
    invalid_event_indicator = ~df["event_indicator"].isin([0, 1])
    if invalid_event_indicator.any():
        errors.append(
            f"{invalid_event_indicator.sum()} rows have event_indicator outside [0, 1]."
        )

    # Event date should not be after follow-up end when event_indicator = 1.
    if "event_date" in df.columns:
        event_after_followup = (
            (df["event_indicator"] == 1)
            & df["event_date"].notna()
            & df["followup_end_date"].notna()
            & (df["event_date"] > df["followup_end_date"])
        )
        if event_after_followup.any():
            errors.append(
                f"{event_after_followup.sum()} rows count an event after followup_end_date."
            )

        event_indicator_without_event_date = (
            (df["event_indicator"] == 1) & df["event_date"].isna()
        )
        if event_indicator_without_event_date.any():
            errors.append(
                f"{event_indicator_without_event_date.sum()} rows have event_indicator=1 but missing event_date."
            )

    # Death before index.
    if "death_date" in df.columns:
        death_before_index = (
            df["death_date"].notna()
            & df["index_date"].notna()
            & (df["death_date"] < df["index_date"])
        )
        if death_before_index.any():
            warnings.append(
                f"{death_before_index.sum()} rows have death_date before index_date and should be reviewed."
            )

    # Activity after death.
    if "death_date" in df.columns and "last_activity_date" in df.columns:
        activity_after_death = (
            df["last_activity_date"].notna()
            & df["death_date"].notna()
            & (df["last_activity_date"] > df["death_date"])
        )
        if activity_after_death.any():
            warnings.append(
                f"{activity_after_death.sum()} rows have last_activity_date after death_date."
            )

    # Censoring reason present for every row.
    missing_censoring_reason = df["censoring_reason"].isna().sum()
    if missing_censoring_reason > 0:
        errors.append(f"{missing_censoring_reason} rows have missing censoring_reason.")

    # Censoring reason counts should reconcile to row count.
    censoring_reason_counts = df["censoring_reason"].value_counts(dropna=False).to_dict()
    if sum(censoring_reason_counts.values()) != len(df):
        errors.append("Censoring reason counts do not reconcile to cohort size.")

    # Follow-up summary.
    followup_numeric = pd.to_numeric(df["days_followup"], errors="coerce")
    summary = {
        "n_patients": int(len(df)),
        "n_events": int((df["event_indicator"] == 1).sum()),
        "n_censored_or_no_event": int((df["event_indicator"] == 0).sum()),
        "event_rate": float((df["event_indicator"] == 1).mean()) if len(df) > 0 else None,
        "median_days_followup": float(followup_numeric.median()) if followup_numeric.notna().any() else None,
        "min_days_followup": float(followup_numeric.min()) if followup_numeric.notna().any() else None,
        "max_days_followup": float(followup_numeric.max()) if followup_numeric.notna().any() else None,
    }

    # Group-level summary.
    group_summary = None
    if group_col is not None and group_col in df.columns:
        group_summary = (
            df.groupby(group_col)
            .agg(
                n_patients=("person_id", "count"),
                n_events=("event_indicator", "sum"),
                median_days_followup=("days_followup", "median"),
            )
            .reset_index()
        )
        group_summary["event_rate"] = group_summary["n_events"] / group_summary["n_patients"]

        # Flag large differences in event or censoring patterns by group.
        if group_summary["event_rate"].max() - group_summary["event_rate"].min() > 0.20:
            warnings.append(
                "Event rates differ by more than 20 percentage points across groups; review whether this is expected."
            )

        censoring_by_group = (
            df.assign(censored=(df["event_indicator"] == 0).astype(int))
            .groupby(group_col)
            .agg(censoring_rate=("censored", "mean"))
            .reset_index()
        )

        if censoring_by_group["censoring_rate"].max() - censoring_by_group["censoring_rate"].min() > 0.20:
            warnings.append(
                "Censoring rates differ by more than 20 percentage points across groups; evaluate potential informative censoring."
            )

        group_summary = group_summary.merge(censoring_by_group, on=group_col, how="left")

    return {
        "errors": errors,
        "warnings": warnings,
        "summary": summary,
        "censoring_reason_counts": censoring_reason_counts,
        "group_summary": group_summary,
    }


def compare_followup_outputs(
    primary: pd.DataFrame,
    alternative: pd.DataFrame,
    label_primary: str = "primary",
    label_alternative: str = "alternative",
) -> pd.DataFrame:
    """
    Compare two follow-up datasets produced under different censoring assumptions.

    This is useful for sensitivity analysis.
    """
    required = ["person_id", "followup_end_date", "days_followup", "event_indicator", "censoring_reason"]

    missing_primary = _require_columns(primary, required, "primary")
    missing_alternative = _require_columns(alternative, required, "alternative")

    if missing_primary or missing_alternative:
        raise ValueError(
            f"Missing columns. primary: {missing_primary}; alternative: {missing_alternative}"
        )

    p = primary[required].copy()
    a = alternative[required].copy()

    p = p.rename(
        columns={
            "followup_end_date": f"followup_end_date_{label_primary}",
            "days_followup": f"days_followup_{label_primary}",
            "event_indicator": f"event_indicator_{label_primary}",
            "censoring_reason": f"censoring_reason_{label_primary}",
        }
    )

    a = a.rename(
        columns={
            "followup_end_date": f"followup_end_date_{label_alternative}",
            "days_followup": f"days_followup_{label_alternative}",
            "event_indicator": f"event_indicator_{label_alternative}",
            "censoring_reason": f"censoring_reason_{label_alternative}",
        }
    )

    comparison = p.merge(a, on="person_id", how="outer")

    comparison["days_followup_difference"] = (
        pd.to_numeric(comparison[f"days_followup_{label_alternative}"], errors="coerce")
        - pd.to_numeric(comparison[f"days_followup_{label_primary}"], errors="coerce")
    )

    comparison["event_indicator_changed"] = (
        comparison[f"event_indicator_{label_primary}"]
        != comparison[f"event_indicator_{label_alternative}"]
    )

    comparison["censoring_reason_changed"] = (
        comparison[f"censoring_reason_{label_primary}"]
        != comparison[f"censoring_reason_{label_alternative}"]
    )

    return comparison


def print_validation_report(validation_result: Dict[str, Any]) -> None:
    """Print a simple human-readable validation report."""
    print("Validation Report")
    print("=================")

    print("\nSummary")
    for key, value in validation_result.get("summary", {}).items():
        print(f"- {key}: {value}")

    print("\nCensoring Reason Counts")
    for key, value in validation_result.get("censoring_reason_counts", {}).items():
        print(f"- {key}: {value}")

    print("\nErrors")
    errors = validation_result.get("errors", [])
    if errors:
        for error in errors:
            print(f"- ERROR: {error}")
    else:
        print("- None")

    print("\nWarnings")
    warnings = validation_result.get("warnings", [])
    if warnings:
        for warning in warnings:
            print(f"- WARNING: {warning}")
    else:
        print("- None")

    group_summary = validation_result.get("group_summary")
    if group_summary is not None:
        print("\nGroup Summary")
        print(group_summary.to_string(index=False))


def example_usage() -> None:
    """
    Demonstrate validation using the example data from derive_survival_followup.py.
    """
    from derive_survival_followup import example_usage as derive_example

    followup = derive_example()
    validation_result = validate_survival_followup(followup, group_col="exposure_group")
    print_validation_report(validation_result)


if __name__ == "__main__":
    example_usage()