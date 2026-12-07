"""
derive_survival_followup.py

Supporting implementation code for the EHR Survival Censoring OMOP Skill.

This script demonstrates how an AI agent or analyst could derive a
survival-analysis-ready follow-up dataset from OMOP-like inputs.

Use this script when implementation code is needed to derive event dates,
death dates, last activity dates, follow-up end dates, event indicators,
and censoring reasons from OMOP-like analysis-ready extracts.

Expected input tables are simplified, analysis-ready extracts rather than
raw OMOP tables. In a real implementation, cohort, event, death, and activity
tables would be generated from OMOP concept sets and source-specific ETL logic.

Core output:
    person_id
    index_date
    event_date
    death_date
    last_activity_date
    censor_date
    followup_end_date
    days_followup
    event_indicator
    censoring_reason

This script is intentionally transparent rather than production-optimized.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Any, Dict, Iterable, Optional

import pandas as pd


@dataclass
class FollowupConfig:
    """
    Configuration values used to construct follow-up.

    In practice, these values should be populated from
    assets/analysis_config_template.yml or researcher input.
    """

    endpoint_type: str = "mortality"
    death_role: str = "primary_endpoint"
    primary_censoring_strategy: str = "mortality_coverage_end"
    database_cutoff_date: Optional[str] = None
    mortality_coverage_end_date: Optional[str] = None
    study_end_date: Optional[str] = None
    inactivity_gap_days: Optional[int] = None
    count_events_on_index_date: bool = True


def _to_datetime(value: Any) -> pd.Timestamp | pd.NaT:
    """Convert a value to pandas datetime, preserving missing values."""
    if value is None or pd.isna(value):
        return pd.NaT
    return pd.to_datetime(value)


def _coerce_date_columns(df: pd.DataFrame, columns: Iterable[str]) -> pd.DataFrame:
    """Return a copy of df with selected columns converted to datetime."""
    out = df.copy()
    for col in columns:
        if col in out.columns:
            out[col] = pd.to_datetime(out[col], errors="coerce")
    return out


def _require_columns(df: pd.DataFrame, required: Iterable[str], table_name: str) -> None:
    """Raise a clear error if required columns are missing."""
    missing = [col for col in required if col not in df.columns]
    if missing:
        raise ValueError(f"{table_name} is missing required columns: {missing}")


def _first_date_after_index(
    records: pd.DataFrame,
    cohort: pd.DataFrame,
    date_col: str,
    output_col: str,
    count_on_index: bool = True,
) -> pd.DataFrame:
    """
    Return first record date per person after index date.

    records must include person_id and date_col.
    cohort must include person_id and index_date.
    """
    if records is None or records.empty:
        return cohort[["person_id"]].assign(**{output_col: pd.NaT})

    _require_columns(records, ["person_id", date_col], "records")
    _require_columns(cohort, ["person_id", "index_date"], "cohort")

    records = _coerce_date_columns(records, [date_col])
    merged = records.merge(cohort[["person_id", "index_date"]], on="person_id", how="inner")

    if count_on_index:
        valid = merged[merged[date_col] >= merged["index_date"]]
    else:
        valid = merged[merged[date_col] > merged["index_date"]]

    first_dates = (
        valid.groupby("person_id", as_index=False)[date_col]
        .min()
        .rename(columns={date_col: output_col})
    )

    return cohort[["person_id"]].merge(first_dates, on="person_id", how="left")


def derive_last_meaningful_activity(
    cohort: pd.DataFrame,
    activity: pd.DataFrame,
    database_cutoff_date: Optional[str] = None,
) -> pd.DataFrame:
    """
    Derive last meaningful EHR activity date after index date.

    activity is expected to contain:
        person_id
        activity_date
        optional source_table
        optional activity_type

    This function assumes the activity table has already been filtered to
    activity types considered meaningful for the analysis.
    """
    _require_columns(cohort, ["person_id", "index_date"], "cohort")

    if activity is None or activity.empty:
        return cohort[["person_id"]].assign(last_activity_date=pd.NaT)

    _require_columns(activity, ["person_id", "activity_date"], "activity")

    cohort = _coerce_date_columns(cohort, ["index_date"])
    activity = _coerce_date_columns(activity, ["activity_date"])

    merged = activity.merge(cohort[["person_id", "index_date"]], on="person_id", how="inner")
    merged = merged[merged["activity_date"] >= merged["index_date"]]

    if database_cutoff_date is not None:
        cutoff = pd.to_datetime(database_cutoff_date)
        merged = merged[merged["activity_date"] <= cutoff]

    last_activity = (
        merged.groupby("person_id", as_index=False)["activity_date"]
        .max()
        .rename(columns={"activity_date": "last_activity_date"})
    )

    return cohort[["person_id"]].merge(last_activity, on="person_id", how="left")


def _derive_censor_date(row: pd.Series, config: FollowupConfig) -> pd.Timestamp | pd.NaT:
    """
    Derive a candidate censoring date based on the configured primary strategy.

    This function intentionally keeps logic explicit so an agent or reviewer
    can inspect how censoring is being assigned.
    """
    candidates: list[pd.Timestamp] = []

    database_cutoff = _to_datetime(config.database_cutoff_date)
    mortality_cutoff = _to_datetime(config.mortality_coverage_end_date)
    study_end = _to_datetime(config.study_end_date)

    if config.primary_censoring_strategy == "mortality_coverage_end":
        if pd.notna(mortality_cutoff):
            candidates.append(mortality_cutoff)
        if pd.notna(study_end):
            candidates.append(study_end)

    elif config.primary_censoring_strategy == "database_cutoff":
        if pd.notna(database_cutoff):
            candidates.append(database_cutoff)
        if pd.notna(study_end):
            candidates.append(study_end)

    elif config.primary_censoring_strategy == "study_end":
        if pd.notna(study_end):
            candidates.append(study_end)

    elif config.primary_censoring_strategy == "last_meaningful_activity":
        if pd.notna(row.get("last_activity_date", pd.NaT)):
            candidates.append(row["last_activity_date"])
        if pd.notna(study_end):
            candidates.append(study_end)
        if pd.notna(database_cutoff):
            candidates.append(database_cutoff)

    elif config.primary_censoring_strategy == "last_meaningful_activity_plus_gap":
        last_activity = row.get("last_activity_date", pd.NaT)
        if pd.notna(last_activity) and config.inactivity_gap_days is not None:
            candidates.append(last_activity + pd.Timedelta(days=config.inactivity_gap_days))
        elif pd.notna(last_activity):
            candidates.append(last_activity)

        if pd.notna(study_end):
            candidates.append(study_end)
        if pd.notna(database_cutoff):
            candidates.append(database_cutoff)

    elif config.primary_censoring_strategy == "earliest_applicable_date":
        for candidate in [database_cutoff, mortality_cutoff, study_end]:
            if pd.notna(candidate):
                candidates.append(candidate)

        last_activity = row.get("last_activity_date", pd.NaT)
        if pd.notna(last_activity):
            if config.inactivity_gap_days is not None:
                candidates.append(last_activity + pd.Timedelta(days=config.inactivity_gap_days))
            else:
                candidates.append(last_activity)

    else:
        raise ValueError(
            "Unsupported primary_censoring_strategy: "
            f"{config.primary_censoring_strategy}"
        )

    if not candidates:
        return pd.NaT

    return min(candidates)


def _choose_event_date(row: pd.Series, config: FollowupConfig) -> tuple[pd.Timestamp | pd.NaT, str | None]:
    """
    Select the event date based on endpoint type and role of death.

    Returns:
        event_date, event_component
    """
    non_death_event = row.get("non_death_event_date", pd.NaT)
    death_date = row.get("death_date", pd.NaT)

    if config.death_role == "primary_endpoint":
        return death_date, "death" if pd.notna(death_date) else None

    if config.death_role == "composite_endpoint_component":
        candidates = []
        if pd.notna(non_death_event):
            candidates.append((non_death_event, "non_death_event"))
        if pd.notna(death_date):
            candidates.append((death_date, "death"))

        if not candidates:
            return pd.NaT, None

        return min(candidates, key=lambda x: x[0])

    if config.death_role in ["competing_event", "intercurrent_event", "not_relevant"]:
        return non_death_event, "non_death_event" if pd.notna(non_death_event) else None

    raise ValueError(f"Unsupported death_role: {config.death_role}")


def derive_survival_followup(
    cohort: pd.DataFrame,
    events: Optional[pd.DataFrame] = None,
    death: Optional[pd.DataFrame] = None,
    activity: Optional[pd.DataFrame] = None,
    config: Optional[FollowupConfig] = None,
) -> pd.DataFrame:
    """
    Derive a survival-analysis-ready follow-up dataset.

    Parameters
    ----------
    cohort:
        DataFrame with at least:
            person_id
            index_date
        Optional:
            exposure_group

    events:
        DataFrame with non-death events. Expected:
            person_id
            event_date
        Optional:
            event_type

    death:
        DataFrame with death records. Expected:
            person_id
            death_date
        Optional:
            death_source, death_type_concept_id

    activity:
        DataFrame with meaningful healthcare activity. Expected:
            person_id
            activity_date
        Optional:
            source_table, activity_type

    config:
        FollowupConfig controlling endpoint and censoring logic.

    Returns
    -------
    DataFrame containing one row per cohort member with follow-up fields.
    """
    config = config or FollowupConfig()

    _require_columns(cohort, ["person_id", "index_date"], "cohort")
    cohort = _coerce_date_columns(cohort, ["index_date"]).copy()

    # Start with cohort.
    out = cohort.copy()

    # Derive non-death event date.
    if events is not None and not events.empty:
        event_dates = _first_date_after_index(
            records=events,
            cohort=cohort,
            date_col="event_date",
            output_col="non_death_event_date",
            count_on_index=config.count_events_on_index_date,
        )
    else:
        event_dates = cohort[["person_id"]].assign(non_death_event_date=pd.NaT)

    out = out.merge(event_dates, on="person_id", how="left")

    # Attach death date.
    if death is not None and not death.empty:
        _require_columns(death, ["person_id", "death_date"], "death")
        death = _coerce_date_columns(death, ["death_date"])

        # If multiple death records exist, use earliest death date and preserve one row per person.
        death_first = death.groupby("person_id", as_index=False)["death_date"].min()
    else:
        death_first = cohort[["person_id"]].assign(death_date=pd.NaT)

    out = out.merge(death_first, on="person_id", how="left")

    # Derive last meaningful activity.
    last_activity = derive_last_meaningful_activity(
        cohort=cohort,
        activity=activity if activity is not None else pd.DataFrame(),
        database_cutoff_date=config.database_cutoff_date,
    )
    out = out.merge(last_activity, on="person_id", how="left")

    # Choose event date.
    event_components = out.apply(lambda row: _choose_event_date(row, config), axis=1)
    out["event_date"] = [item[0] for item in event_components]
    out["event_component"] = [item[1] for item in event_components]

    # Derive censor date.
    out["censor_date"] = out.apply(lambda row: _derive_censor_date(row, config), axis=1)

    # Competing event date applies when death is a competing event.
    if config.death_role == "competing_event":
        out["competing_event_date"] = out["death_date"]
    else:
        out["competing_event_date"] = pd.NaT

    # Determine whether event is observed before censoring and before competing death.
    def assign_followup(row: pd.Series) -> pd.Series:
        index_date = row["index_date"]
        event_date = row.get("event_date", pd.NaT)
        censor_date = row.get("censor_date", pd.NaT)
        competing_event_date = row.get("competing_event_date", pd.NaT)

        candidates = []

        if pd.notna(event_date):
            candidates.append(("event_observed", event_date))

        if pd.notna(competing_event_date):
            candidates.append(("competing_event_observed", competing_event_date))

        if pd.notna(censor_date):
            candidates.append(("censored", censor_date))

        if not candidates:
            return pd.Series(
                {
                    "followup_end_date": pd.NaT,
                    "event_indicator": 0,
                    "censoring_reason": "unresolved_missing_required_date",
                    "days_followup": pd.NA,
                }
            )

        reason, followup_end = min(candidates, key=lambda x: x[1])

        if reason == "event_observed":
            event_indicator = 1
            censoring_reason = "event_observed"
        elif reason == "competing_event_observed":
            event_indicator = 0
            censoring_reason = "competing_event_observed"
        else:
            event_indicator = 0
            censoring_reason = _censoring_reason_from_strategy(config.primary_censoring_strategy)

        days_followup = (followup_end - index_date).days if pd.notna(index_date) else pd.NA

        return pd.Series(
            {
                "followup_end_date": followup_end,
                "event_indicator": event_indicator,
                "censoring_reason": censoring_reason,
                "days_followup": days_followup,
            }
        )

    followup_fields = out.apply(assign_followup, axis=1)
    out = pd.concat([out, followup_fields], axis=1)

    # Flag possible data quality issues.
    out["death_before_index_flag"] = (
        pd.notna(out["death_date"]) & pd.notna(out["index_date"]) & (out["death_date"] < out["index_date"])
    )
    out["activity_after_death_flag"] = (
        pd.notna(out["last_activity_date"]) & pd.notna(out["death_date"]) & (out["last_activity_date"] > out["death_date"])
    )

    # Keep output fields ordered.
    preferred_columns = [
        "person_id",
        "index_date",
        "event_date",
        "event_component",
        "non_death_event_date",
        "death_date",
        "last_activity_date",
        "competing_event_date",
        "censor_date",
        "followup_end_date",
        "days_followup",
        "event_indicator",
        "censoring_reason",
        "death_before_index_flag",
        "activity_after_death_flag",
    ]

    # Preserve optional cohort columns such as exposure_group.
    optional_columns = [col for col in out.columns if col not in preferred_columns]
    return out[preferred_columns + optional_columns]


def _censoring_reason_from_strategy(strategy: str) -> str:
    """Map primary censoring strategy to a censoring reason label."""
    mapping = {
        "mortality_coverage_end": "censored_at_mortality_coverage_end",
        "database_cutoff": "censored_at_database_cutoff",
        "study_end": "censored_at_study_end",
        "last_meaningful_activity": "censored_at_last_meaningful_activity",
        "last_meaningful_activity_plus_gap": "censored_after_inactivity_gap",
        "earliest_applicable_date": "censored_at_earliest_applicable_date",
    }
    return mapping.get(strategy, "censored_unknown_strategy")


def example_usage() -> pd.DataFrame:
    """
    Create a tiny example dataset showing the derivation logic.

    This can be replaced by loading CSVs from assets/.
    """
    cohort = pd.DataFrame(
        {
            "person_id": [1, 2, 3, 4, 5],
            "index_date": [
                "2024-01-01",
                "2024-01-01",
                "2024-01-01",
                "2024-01-01",
                "2024-01-01",
            ],
            "exposure_group": ["Drug A", "Drug A", "Drug B", "Drug B", "Drug B"],
        }
    )

    events = pd.DataFrame(
        {
            "person_id": [3],
            "event_date": ["2024-05-01"],
            "event_type": ["hospitalization"],
        }
    )

    death = pd.DataFrame(
        {
            "person_id": [1, 4],
            "death_date": ["2024-06-01", "2024-05-01"],
            "death_source": ["linked_mortality", "linked_mortality"],
        }
    )

    activity = pd.DataFrame(
        {
            "person_id": [1, 2, 3, 4, 5, 5],
            "activity_date": [
                "2024-03-01",
                "2024-04-01",
                "2024-05-01",
                "2024-02-01",
                "2024-07-01",
                "2024-12-01",
            ],
            "source_table": [
                "visit_occurrence",
                "visit_occurrence",
                "visit_occurrence",
                "visit_occurrence",
                "measurement",
                "visit_occurrence",
            ],
        }
    )

    config = FollowupConfig(
        endpoint_type="mortality",
        death_role="primary_endpoint",
        primary_censoring_strategy="mortality_coverage_end",
        database_cutoff_date="2024-12-31",
        mortality_coverage_end_date="2024-12-31",
        study_end_date="2024-12-31",
    )

    return derive_survival_followup(
        cohort=cohort,
        events=events,
        death=death,
        activity=activity,
        config=config,
    )


if __name__ == "__main__":
    result = example_usage()
    print(result.to_string(index=False))