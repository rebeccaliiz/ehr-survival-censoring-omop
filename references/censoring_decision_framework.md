# Censoring Decision Framework

## Purpose

Use this file when the agent needs to classify endpoint type, determine the role of death, select endpoint-aware censoring logic, compare censoring strategies, recommend sensitivity analyses, or explain censoring assumptions for an EHR-based survival or time-to-event analysis.

This file should be consulted when:

* the endpoint type is unclear;
* the role of death is unclear;
* linked mortality data and EHR activity suggest different follow-up windows;
* death may be the endpoint, a composite endpoint component, a competing event, an intercurrent event, or a validation signal;
* the agent needs to choose a primary censoring strategy;
* the agent needs to recommend sensitivity analyses;
* the agent needs to explain censoring assumptions to a researcher.

The agent should first use this file to classify the endpoint and role of death. After that classification is made, the agent should use the endpoint-specific sections to select censoring logic and sensitivity analyses.

## How the Agent Should Use This File

Follow these steps in order:

1. Classify the endpoint type.
2. Determine the role of death.
3. Identify which observation windows apply.
4. Select endpoint-aware censoring logic.
5. Preserve why follow-up ended.
6. Recommend sensitivity analyses when assumptions are uncertain.
7. Validate censoring logic and communicate limitations.

Do not start by choosing a Kaplan-Meier model or censoring rule. Start with the research question, endpoint, estimand, and available data sources.

## Core Principle

Censoring in EHR-based research is not only a statistical operation. It is also an endpoint, estimand, data provenance, and observability decision.

The agent should ask:

* What event is being studied?
* Where can the event be observed?
* What starts follow-up?
* What ends follow-up?
* Is death the endpoint, part of a composite endpoint, a competing event, an intercurrent event, or only a validation signal?
* Does linked mortality data extend death ascertainment beyond EHR activity?
* Does the endpoint depend on captured healthcare encounters?
* What date defines the end of reliable EHR data capture?
* What date defines the end of reliable mortality capture?
* Is loss to follow-up potentially informative?
* Which assumptions require sensitivity analysis?

## Step 1: Classify the Endpoint Type

Before selecting a censoring strategy, classify the endpoint.

Common endpoint types include:

* mortality endpoint;
* encounter-dependent endpoint;
* externally ascertainable endpoint;
* composite endpoint;
* non-death endpoint affected by death.

### Mortality endpoint

Death is the event of interest.

Example:

> Time from treatment initiation to all-cause death.

For this endpoint, linked mortality data may allow death ascertainment after the patient’s last recorded EHR activity.

### Encounter-dependent endpoint

The endpoint can only be observed through captured healthcare activity.

Examples:

* time to hospitalization;
* time to lab normalization;
* time to diagnosis-based recurrence;
* time to procedure.

For this endpoint, lack of EHR activity can limit whether the endpoint can still be observed.

### Externally ascertainable endpoint

The endpoint may be captured through an external data source rather than only EHR activity.

Example:

* death from linked mortality;
* registry-confirmed outcome, if available.

The agent must understand the external source’s coverage window and provenance.

### Composite endpoint

The endpoint includes more than one event type.

Example:

> Progression-free survival, defined as time to progression or death.

Each component must be defined separately. The agent should preserve which component triggered the event.

### Non-death endpoint affected by death

Death is not the endpoint, but it may prevent the endpoint from occurring or being observed.

Example:

> Time to hospitalization after diagnosis.

If the patient dies before hospitalization, death may need to be handled as a competing event depending on the estimand.

## Step 2: Determine the Role of Death

Before selecting a censoring strategy, determine how death should be handled.

Death may be:

* the primary endpoint;
* part of a composite endpoint;
* a competing event;
* an intercurrent event;
* a validation or data-quality signal;
* not part of the endpoint, while still relevant to timeline checks.

```mermaid
flowchart TD
    A[Linked death information is available] --> B{What role does death play?}

    B -->|Primary endpoint| C[Count death as the event]
    B -->|Composite component| D[Count death as one possible event]
    B -->|Prevents the non-death endpoint| E[Handle as a competing event based on the estimand]
    B -->|Not part of the endpoint| F[Use for follow-up validation and timeline checks]

    C --> G[Use mortality coverage when defining follow-up]
    D --> G
    E --> H[Do not treat death as ordinary censoring without justification]
    F --> I[Check death before index and activity after death]
```

The same death record can have different analytic meaning depending on the endpoint and estimand. Death is the event in overall survival, one possible event in progression-free survival, a potential competing event for hospitalization, and a validation signal when death is not part of the endpoint.

## Step 3: Separate Observation Windows

Healthcare activity coverage and mortality ascertainment are separate observation processes.

### EHR activity coverage

The period during which encounter-dependent events may be observable.

### Mortality coverage

The period during which death may be externally ascertained.

### Study follow-up

The period defined by the protocol or research question.

### Applicable censoring boundary

The boundary appropriate to the endpoint, data source, and estimand.

### Examples

| Situation                                                                                        | Correct interpretation                                                                                                                                            |
| ------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Last EHR activity is March 1; linked death is recorded on September 1                            | Death remains observable after the last recorded EHR activity because linked mortality data extend beyond that date.                                              |
| No EHR activity occurs after March 1; no death is recorded through the mortality coverage cutoff | No death was observed within the available mortality data, but non-death events after March 1 remain unknown.                                                     |
| Mortality linkage ends June 30; EHR coverage ends December 31                                    | Death ascertainment should not be assumed complete after June 30, even though EHR activity may remain available through December 31.                              |
| EHR coverage ends June 30; mortality linkage ends December 31                                    | Mortality follow-up may continue through December 31, but follow-up for encounter-dependent endpoints generally should not be assumed to continue beyond June 30. |

## Step 4: Select Endpoint-Aware Censoring Logic

### Mortality Endpoint

Use when death is the event of interest.

Recommended logic:

* Use linked mortality data as the primary source for death dates when available.
* Do not automatically censor at last EHR activity if external mortality data continue beyond that date.
* Censor patients without observed death at the earliest relevant administrative boundary, such as study end date, mortality coverage end date, or applicable data cutoff.
* Validate that death dates occur on or after index date.
* Flag EHR activity after death as a data quality issue.

### Encounter-Dependent Endpoint

Use when the endpoint depends on captured healthcare activity.

Recommended logic:

* Use the event date if the endpoint is observed before censoring.
* Derive last meaningful EHR activity from selected and justified source tables.
* Consider censoring at last meaningful activity or last meaningful activity plus an inactivity gap.
* Do not assume absence of a lab, diagnosis, procedure, or visit means absence of the clinical event.
* Compare alternative activity definitions and inactivity gaps in sensitivity analysis.

### Composite Endpoint

Use when the endpoint includes multiple components, such as progression or death.

Recommended logic:

* Define each component separately.
* Compute the first date of any component event.
* If death is part of the composite endpoint, death counts as an event.
* Preserve the event component that triggered the endpoint.
* Validate component-specific event timing and source coverage.

### Non-Death Endpoint With Death as a Competing Event

Use when death may prevent the endpoint from occurring or being observed.

Recommended logic:

* Clarify the estimand before deciding whether death is censored or treated as a competing event.
* If estimating a cause-specific hazard, death may be censored with clear assumptions.
* If estimating cumulative incidence, death should generally be treated as a competing event.
* Do not treat death as ordinary loss to follow-up without explanation.

## Step 5: Define Follow-Up End Categories

Do not represent all non-events only as `event_indicator = 0`.

The agent should preserve why follow-up ended.

Recommended output fields:

* `event_indicator`;
* `event_date`;
* `event_component`;
* `followup_end_date`;
* `followup_end_type`;
* `censoring_reason`;
* `competing_event_type`;
* `exclusion_reason`.

Recommended `followup_end_type` values:

* `event`;
* `competing_event`;
* `administrative_censoring`;
* `activity_based_censoring`;
* `unresolved`;
* `excluded`.

Recommended censoring reasons:

* `database_cutoff`;
* `mortality_coverage_end`;
* `study_end`;
* `last_meaningful_activity`;
* `last_meaningful_activity_plus_gap`;
* `observation_period_end`.

Recommended exclusion reasons:

* `insufficient_baseline_observability`;
* `death_before_index`;
* `invalid_index_date`;
* `missing_required_endpoint_definition`.

## Step 6: Choose Sensitivity Analyses

Sensitivity analysis is required when the censoring rule depends on an unverified observability assumption, inactivity gap, source-coverage assumption, competing-event strategy, or treatment-discontinuation rule.

### For mortality endpoints

Consider:

* censoring at mortality coverage end date;
* censoring at study end date if earlier;
* comparing with EHR database cutoff;
* excluding versus including patients with insufficient baseline observability;
* stratifying by mortality linkage availability;
* summarizing last EHR activity among patients with and without death records.

### For encounter-dependent endpoints

Consider:

* censoring at last meaningful EHR activity;
* censoring at last activity plus 180 days;
* censoring at last activity plus 365 days;
* censoring at database cutoff;
* comparing different meaningful activity table definitions.

### For death as a competing event

Consider:

* cause-specific framing;
* competing-risk framing;
* composite endpoint framing if clinically justified.

Clearly explain that these approaches answer different questions.

## Step 7: Validate Censoring Logic

The agent should validate:

* follow-up end date is not before index date;
* event date is not after follow-up end date;
* death date is not before index date unless expected and handled;
* activity after death is flagged;
* every patient has a follow-up end type;
* censoring reasons reconcile to cohort size;
* censoring patterns are summarized by exposure group or subgroup;
* sensitivity analyses show how conclusions change under alternative assumptions.

For detailed validation checks and failure modes, use `references/validation_and_failure_modes.md`.

## Decision Matrix

| Endpoint Type               | Role of Death                 | Primary Censoring Consideration                       | Sensitivity Analyses                                        |
| --------------------------- | ----------------------------- | ----------------------------------------------------- | ----------------------------------------------------------- |
| Death                       | Event                         | Mortality coverage end date and study end date        | Compare with data cutoff; assess last EHR activity patterns |
| Lab or measurement endpoint | Death may prevent measurement | Last meaningful activity and measurement availability | Different activity tables; different inactivity gaps        |
| Hospitalization             | Death may compete             | Data source capture and competing event handling      | Cause-specific versus competing-risk framing                |
| Progression-free survival   | Death part of composite       | First of progression or death                         | Component-specific validation                               |
| Treatment discontinuation   | Death may interrupt follow-up | Drug exposure logic and observability                 | Alternative gap definitions                                 |

## Informative Censoring Considerations

Censoring may be informative if the reason follow-up stops is related to event risk.

Examples:

* very sick patients leave the health system;
* patients enter hospice outside the captured system;
* patients with poor response discontinue care;
* healthier patients stop frequent visits;
* insurance changes differ by treatment group;
* treatment groups have different care patterns or source coverage.

The agent should recommend checking:

* censoring rates by exposure group;
* censoring rates by age, sex, site, baseline utilization, and disease severity when available;
* follow-up duration distributions;
* event rates under alternative censoring definitions;
* differences in last activity patterns.

The agent must not claim that censoring is non-informative merely because the dataset passed validation checks.

## Researcher-Facing Explanation Templates

### Mortality endpoint

> The primary censoring strategy was selected based on the endpoint type and data sources. Because the endpoint is all-cause mortality and linked mortality data are available through [date], patients without observed death were censored at the earliest of the study end date or mortality coverage end date. Last EHR activity was not used as the primary censoring date because mortality may be ascertained externally after EHR activity stops. EHR activity patterns were still reviewed as a sensitivity and data quality check.

### Encounter-dependent endpoint

> Because the endpoint depends on captured healthcare activity, the absence of an event after the last meaningful EHR activity cannot be interpreted as absence of the event. The primary analysis censored patients at [last activity rule], with sensitivity analyses using alternative activity definitions and inactivity gaps.

### Death as competing event

> Because death can prevent the non-death endpoint from occurring or being observed, death was not treated as ordinary loss to follow-up. The handling of death depends on the target estimand. A cause-specific approach and competing-risk approach may answer different researcher questions and should be selected intentionally.
