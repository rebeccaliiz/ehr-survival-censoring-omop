# Validation and Failure Modes

## Purpose

Use this reference when the agent needs to:

* design validation checks,
* interpret validation results,
* identify edge cases,
* compare alternative censoring logic,
* decide whether an issue is a blocker, error, or warning,
* explain analysis limitations,
* determine when researcher, clinical, informatics, or statistical review is required.

This file supplements `scripts/validate_survival_followup.py`. The script demonstrates executable checks; this reference explains why the checks matter and how the agent should respond to failures.

## Validation Principle

A survival-analysis-ready dataset should not be considered valid merely because the code executed successfully.

Validation should evaluate:

1. structural correctness,
2. date and timeline consistency,
3. clinical plausibility,
4. endpoint validity,
5. death and mortality provenance,
6. observability assumptions,
7. censoring logic,
8. group-level differences,
9. sensitivity to alternative assumptions,
10. transparency of unresolved uncertainty.

## Validation Severity Levels

### Blocker

A blocker prevents the primary analysis from proceeding safely.

Examples:

* index date is undefined,
* endpoint definition is unavailable,
* role of death is unresolved,
* data cutoff is unknown,
* mortality coverage is unknown for a mortality endpoint,
* follow-up end dates cannot be derived,
* substantial numbers of patients have impossible timelines,
* comparison groups cannot be identified.

Agent response:

* stop the primary analysis,
* explain why the issue changes the analysis meaning,
* request researcher or data-owner clarification,
* do not silently substitute a default.

### Error

An error indicates that records or logic violate expected rules.

Examples:

* follow-up end before index,
* negative follow-up duration,
* event indicator equals 1 but event date is missing,
* event date occurs after follow-up end,
* duplicate person-level output rows,
* death date precedes index for an incident cohort.

Agent response:

* identify affected rows,
* prevent those rows from entering the final analysis until resolved,
* review derivation logic,
* report counts and proportions,
* document any exclusions.

### Warning

A warning may not prevent analysis but requires investigation or disclosure.

Examples:

* activity after recorded death,
* highly unequal censoring rates across groups,
* unusually short median follow-up,
* large sensitivity to inactivity-gap definitions,
* missing death provenance,
* incomplete activity tables,
* site-specific differences in data coverage.

Agent response:

* quantify the issue,
* investigate plausible explanations,
* recommend sensitivity or subgroup analysis,
* communicate the limitation.

## Validation Workflow

### 1. Validate Analysis Configuration

Confirm that the configuration includes:

* research question,
* cohort definition,
* index date rule,
* endpoint definition,
* endpoint type,
* role of death,
* data cutoff date,
* mortality coverage end date when mortality is relevant,
* meaningful healthcare activity definition,
* censoring strategy,
* sensitivity strategies,
* expected output columns.

Flag any required value that is null or ambiguous.

### 2. Validate Input Schemas

For each analysis-ready input, confirm required columns.

#### Cohort

Required:

* `person_id`
* `index_date`

Recommended:

* `exposure_group`
* cohort definition version
* source or site identifier

#### Event

Required:

* `person_id`
* `event_date`

Recommended:

* `event_type`
* source table
* phenotype version
* provenance

#### Death

Required:

* `person_id`
* `death_date`

Recommended:

* death source
* death type or provenance
* linkage availability

#### Activity

Required:

* `person_id`
* `activity_date`

Recommended:

* source table
* activity type
* meaningful activity flag

### 3. Validate Identifier Integrity

Check:

* every output `person_id` belongs to the cohort,
* every cohort member has exactly one final follow-up row,
* duplicate cohort entries are handled according to the cohort design,
* events, deaths, and activities for non-cohort people do not enter the final dataset,
* comparison groups are mutually exclusive when required.

Potential failure:

Multiple cohort entries may be legitimate for recurrent-event or episode-level designs. The agent must not automatically deduplicate without confirming the unit of analysis.

### 4. Validate Index Dates

Check:

* index date is present,
* index date falls inside the allowed study period,
* index date is not after the database cutoff,
* index date is not after mortality coverage end when mortality follow-up is required,
* index date is not after death,
* baseline observation requirements are met,
* same-day index and event handling matches the configuration.

Potential failure modes:

* treatment record used as index is only an order rather than initiation,
* diagnosis index reflects first observed record rather than disease onset,
* multiple candidate index dates exist,
* index date falls outside observation period,
* index date occurs before reliable source coverage.

### 5. Validate Event Dates

Check:

* event date is present when `event_indicator = 1`,
* event date occurs on or after index according to the same-day rule,
* first-event logic is applied when required,
* event date falls within the relevant source coverage window,
* event date precedes or equals follow-up end,
* event phenotype and source are documented,
* composite event component is preserved.

Potential failure modes:

* historical diagnosis is mistaken for an incident event,
* duplicate event records create multiple apparent events,
* documentation date is mistaken for clinical event date,
* endpoint occurs outside captured care,
* measurement threshold uses inconsistent units,
* an event is identified from a provisional concept set.

### 6. Validate Death Dates and Mortality Data

Check:

* death date is not before index unless the cohort design permits historical death data,
* death date is within plausible patient and study timelines,
* multiple death dates are reconciled,
* death source or provenance is available when possible,
* mortality coverage end date is documented,
* linkage availability is understood,
* activity after death is reviewed,
* death is handled according to its defined analytic role.

Potential failure modes:

* absence of a death record is treated as proof of survival,
* mortality linkage is not available for all sites,
* mortality coverage ends earlier than EHR coverage,
* a death date appears only in structured EHR and misses external deaths,
* conflicting death dates are silently resolved,
* death is treated as censoring when it is a competing or composite event.

### 7. Validate Healthcare Activity and Observability

Check:

* selected activity tables match the endpoint and research context,
* activity dates occur after index when used for follow-up,
* administrative records are excluded when required,
* last activity is not driven by an irrelevant record type,
* source-specific activity coverage is documented,
* observation periods are compared with raw activity,
* activity after death is flagged,
* patients with no post-index activity are summarized separately.

Potential failure modes:

* all OMOP records are treated as equally meaningful activity,
* a billing or metadata record extends follow-up,
* frequent users appear more observable than low-utilization patients,
* last EHR activity is treated as confirmed loss to follow-up,
* care outside the network is ignored,
* observation periods are treated as proof of continuous capture.

### 8. Validate Censoring Logic

Check:

* every patient has an event or censoring reason,
* censoring reason matches the selected strategy,
* censor date is not before index,
* censor date does not occur after a limiting data coverage date,
* event date takes precedence when appropriate,
* competing events are not mislabeled as ordinary censoring,
* mortality endpoints use mortality coverage appropriately,
* encounter-dependent endpoints account for EHR observability.

Potential failure modes:

* last visit is used universally,
* EHR cutoff is used beyond mortality coverage,
* mortality coverage is used for a non-death endpoint that depends on EHR activity,
* censoring strategy changes between groups,
* treatment discontinuation causes censoring without estimand justification,
* study end and source cutoff are confused.

### 9. Validate Follow-Up Fields

Required checks:

* `followup_end_date >= index_date`,
* `days_followup >= 0`,
* `followup_end_date` equals the earliest applicable event, competing event, or censoring date,
* `event_indicator` is coded consistently,
* `censoring_reason` is populated,
* event and censoring counts reconcile to cohort size.

Recommended checks:

* summarize minimum, median, mean, maximum, and selected percentiles of follow-up,
* identify zero-day follow-up,
* identify extreme follow-up values,
* compare calculated days with date differences,
* review a sample of patient timelines manually.

### 10. Validate Group-Level Patterns

For comparative analyses, summarize by treatment, exposure, site, or relevant subgroup:

* cohort size,
* event count and proportion,
* censoring count and proportion,
* median follow-up,
* distribution of censoring reasons,
* baseline activity,
* mortality linkage availability,
* missingness,
* source coverage.

Potential warning signals:

* one treatment group has substantially shorter follow-up,
* one site has little mortality linkage,
* one group has disproportionately more loss-to-follow-up censoring,
* one group has higher healthcare utilization and therefore greater endpoint detection,
* event rates change sharply after source-specific cutoff dates.

A difference does not automatically prove bias, but it should trigger investigation.

## Sensitivity Analysis Validation

The agent should compare the primary strategy with reasonable alternatives.

Potential comparisons:

* database cutoff versus mortality coverage end,
* last meaningful activity versus last activity plus 180 days,
* last meaningful activity versus last activity plus 365 days,
* source-specific observation period versus derived activity window,
* different meaningful activity table sets,
* inclusion versus exclusion of patients with no post-index activity,
* cause-specific versus competing-risk treatment of death,
* alternate composite endpoint component definitions.

For each comparison, report:

* number of patients whose follow-up end date changed,
* median change in follow-up duration,
* number whose event indicator changed,
* number whose censoring reason changed,
* change in event and censoring rates,
* change in the primary analytic conclusion when modeled.

## Manual Timeline Review

Automated checks should be supplemented with a small set of manually reviewed timelines.

Include examples such as:

1. Event observed before censoring.
2. Death observed after last EHR activity.
3. Death before a non-death endpoint.
4. No post-index activity.
5. Event on index date.
6. Event after candidate censor date.
7. Activity after death.
8. Conflicting death records.
9. Composite endpoint triggered by death.
10. Patient affected by alternative censoring assumptions.

A manual timeline may include:

```text
Index date
    ↓
Healthcare activity
    ↓
Non-death event
    ↓
Death
    ↓
Data cutoff / mortality cutoff
```

The reviewer should be able to reproduce why the final event indicator, follow-up end date, and censoring reason were assigned.

## Edge Cases

### No post-index activity

Possible interpretations:

* patient was not captured after index,
* index itself was the only activity,
* care continued elsewhere,
* data are incomplete,
* event ascertainment remains possible through external mortality.

Required response:

* do not assume the patient was event-free,
* handle according to endpoint and source coverage,
* summarize separately,
* consider exclusion or sensitivity analysis when justified.

### Death after last EHR activity

For a mortality endpoint:

* count death as the event if within reliable mortality coverage.

For an encounter-dependent endpoint:

* determine whether death is a competing event, intercurrent event, or composite component.

Do not automatically censor at last EHR activity before considering linked death.

### Activity after death

Possible explanations:

* delayed documentation,
* claims lag,
* autopsy or postmortem records,
* incorrect death date,
* incorrect activity date,
* duplicate or mismatched person records.

Required response:

* flag for review,
* preserve counts,
* do not automatically delete without understanding source conventions.

### Event and death on the same date

Required response:

* apply prespecified tie-breaking logic,
* consider time-of-day if available and meaningful,
* document whether death or the non-death event determines the endpoint,
* include sensitivity analysis if order cannot be established and affects interpretation.

### Multiple observation periods

Required response:

* determine whether index falls within one period,
* determine how gaps are interpreted,
* avoid bridging gaps without justification,
* compare with actual activity records.

### Multiple candidate death dates

Required response:

* apply documented reliability hierarchy,
* preserve source provenance,
* flag disagreement,
* assess whether the selected date changes follow-up.

### Patient belongs to both exposure groups

Required response:

* review cohort design,
* apply first-treatment, new-user, episode, or switching logic as defined,
* do not assign arbitrarily.

### Event occurs after data cutoff

Required response:

* treat as a data-quality or extract-version issue,
* do not count the event in the current analysis unless the cutoff is corrected.

### Missing mortality coverage date

For mortality endpoints, this is generally a blocker because the agent cannot determine how long death ascertainment remains reliable.

## Failure Mode Matrix

| Failure mode                             | Potential consequence            | Detection                    | Recommended response                     |
| ---------------------------------------- | -------------------------------- | ---------------------------- | ---------------------------------------- |
| Missing index date                       | Undefined time zero              | Null check                   | Block or resolve index logic             |
| Death before index                       | Invalid incident timeline        | Date ordering                | Exclude or review cohort logic           |
| Event after follow-up end                | Misclassified event              | Date comparison              | Correct derivation                       |
| No death record treated as alive         | Survival overestimation          | Logic review                 | Use coverage-aware language              |
| Last visit used universally              | Biased follow-up                 | Strategy review              | Apply endpoint-aware framework           |
| Incomplete mortality linkage             | Differential event capture       | Site/source summary          | Restrict, stratify, or disclose          |
| Administrative records count as activity | Artificially prolonged follow-up | Source-table review          | Refine activity definition               |
| Unequal censoring by group               | Possible informative censoring   | Group summaries              | Investigate and run sensitivity analysis |
| Observation period assumed complete      | Overstated observability         | ETL review                   | Treat as assumption                      |
| Event phenotype not validated            | Outcome misclassification        | Definition review            | Require researcher/clinical review       |
| Treatment switch censored automatically  | Estimand mismatch                | Protocol review              | Clarify estimand                         |
| Death censored for non-death endpoint    | Competing-risk bias              | Death-role review            | Clarify estimand and method              |
| Missing censoring reason                 | Non-auditable output             | Null/reconciliation check    | Assign or flag unresolved                |
| Activity after death ignored             | Undetected data issue            | Timeline check               | Investigate provenance                   |
| Sensitivity results differ greatly       | Fragile conclusion               | Alternative logic comparison | Report instability                       |

## Validation Report Structure

The validation output should include:

### Analysis configuration review

* required values present,
* unresolved configuration questions,
* provisional assumptions.

### Structural results

* input and output row counts,
* duplicate identifiers,
* missing required fields.

### Timeline errors

* follow-up before index,
* event after follow-up,
* death before index,
* negative follow-up.

### Data quality warnings

* activity after death,
* conflicting death dates,
* no post-index activity,
* missing provenance.

### Censoring summary

* counts by censoring reason,
* rates by comparison group,
* rates by site or subgroup,
* follow-up distributions.

### Sensitivity comparison

* changed dates,
* changed indicators,
* changed censoring reasons,
* impact on analytic conclusions.

### Required actions

* blockers to resolve,
* records to review,
* researcher decisions needed,
* limitations to communicate.

## Agent Guardrails

The agent must not:

* declare the dataset valid only because no Python exception occurred,
* silently remove invalid records,
* hide data-quality counts,
* convert warnings into exclusions without justification,
* assume equal censoring rates imply non-informative censoring,
* claim that informative censoring has been ruled out,
* recommend a competing-risk or causal method without explaining its target,
* present sensitivity analysis as a substitute for clinical or methodological judgment.

The agent should escalate to researcher or expert review when:

* endpoint validity is uncertain,
* role of death is unclear,
* mortality linkage is incomplete or differential,
* observation logic is unknown,
* censoring differs substantially across groups,
* alternative assumptions materially change conclusions,
* a causal interpretation is requested.
